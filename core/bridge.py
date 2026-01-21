import sys
import os

# PATH HOIST
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import socket
import threading
import select
import base64
import config 

class SidecarBridge:
    """
    PROTOCOL OMEGA: TROJAN BRIDGE (RESTORED)
    - Intercepts 'Proxy-Authorization' from Client (Chrome Extension).
    - Rewrites it to Real IPRoyal Auth.
    - Verified working with test_proxy.py.
    """

    def __init__(self):
        self.host = '127.0.0.1'
        self.port = getattr(config, 'LOCAL_BRIDGE_PORT', 9090)
        
        # Upstream Resolution
        self.upstream_host = getattr(config, 'PROXY_HOST', getattr(config, 'IPROYAL_HOST', 'geo.iproyal.com'))
        if getattr(config, 'PROXY_HOST_FULL', None):
            parts = config.PROXY_HOST_FULL.split(':')
            self.upstream_host = parts[0]
            self.upstream_port = int(parts[1])
        else:
            self.upstream_port = int(getattr(config, 'PROXY_PORT', getattr(config, 'IPROYAL_PORT', 12321)))
        
        print(f"      [?] BRIDGE CONFIG: {self.upstream_host}:{self.upstream_port}", flush=True)
        self.buffer_size = 8192

    def start(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            server.bind((self.host, self.port))
            server.listen(100)
            print(f"/// PROTOCOL OMEGA :: SIDECAR BRIDGE (TROJAN MODE) ///", flush=True)
            print(f"      [+] LISTENING: {self.host}:{self.port}", flush=True)
            
            while True:
                client_sock, addr = server.accept()
                thread = threading.Thread(target=self.handle_client, args=(client_sock,))
                thread.daemon = True
                thread.start()
                
        except Exception as e:
            print(f"      [!] BRIDGE STARTUP FAILED: {e}", flush=True)
        finally:
            server.close()

    def handle_client(self, client_sock):
        upstream_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        try:
            request = client_sock.recv(self.buffer_size)
            if not request:
                client_sock.close()
                return

            # 1. PARSE TROJAN AUTH
            session_id = None
            headers = request.split(b'\r\n')
            auth_line = next((h for h in headers if h.lower().startswith(b'proxy-authorization:')), None)
            
            if auth_line:
                try:
                    b64_token = auth_line.split(b' ')[2]
                    decoded = base64.b64decode(b64_token).decode('ascii')
                    # format: session-XYZ:nop
                    dummy_user, _ = decoded.split(':', 1)
                    if "session-" in dummy_user:
                        session_id = dummy_user.replace("session-", "")
                        print(f"      [i] INJECTING SESSION: {session_id}", flush=True)
                except: pass

            # 2. CONSTRUCT REAL AUTH
            real_user = getattr(config, 'PROXY_USER', '').strip()
            real_pass_base = getattr(config, 'PROXY_PASS', '').strip()
            
            final_password = real_pass_base
            if session_id:
                final_password = f"{real_pass_base}_session-{session_id}_lifetime-10m"
            
            real_auth_str = f"{real_user}:{final_password}"
            real_b64 = base64.b64encode(real_auth_str.encode('ascii')).decode('ascii')
            real_auth_header = f"Proxy-Authorization: Basic {real_b64}".encode('ascii')

            # 3. REWRITE HEADER
            if auth_line:
                request = request.replace(auth_line, real_auth_header)
            elif b'\r\n\r\n' in request:
                # If no auth sent, inject it (Fallback)
                auth_insert = real_auth_header + b'\r\n'
                request = request.replace(b'\r\n\r\n', b'\r\n' + auth_insert + b'\r\n', 1)

            # 4. CONNECT
            try:
                upstream_sock.connect((self.upstream_host, self.upstream_port))
                upstream_sock.sendall(request)
            except Exception as e:
                print(f"      [!] UPSTREAM REFUSED: {e}", flush=True)
                client_sock.close()
                return

            self.pipe_sockets(client_sock, upstream_sock)

        except Exception: pass
        finally:
            client_sock.close()
            upstream_sock.close()

    def pipe_sockets(self, client, upstream):
        sockets = [client, upstream]
        while True:
            try:
                r, _, _ = select.select(sockets, [], [], 10)
                if not r: break
                for s in r:
                    data = s.recv(self.buffer_size)
                    if not data: return
                    if s is client: upstream.sendall(data)
                    else: client.sendall(data)
            except: break

if __name__ == "__main__":
    bridge = SidecarBridge()
    bridge.start()