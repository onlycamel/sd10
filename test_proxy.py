import requests
import random
import string
import time
import sys
import os
import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import config

LOG_FILE = "network_report.log"

def log(message):
    print(message)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{datetime.datetime.now()} {message}\n")
    except: pass

def generate_session_id():
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))

def test_uplink():
    log("/// NETWORK DIAGNOSTIC PROBE (TROJAN MODE) ///")
    log(f"Targeting Bridge: 127.0.0.1:{config.LOCAL_BRIDGE_PORT}")
    target_url = "https://api.ipify.org?format=json"
    
    for i in range(1, 4):
        log(f"\n[*] PROBE {i}/3")
        session_id = generate_session_id()
        log(f"    Session ID: {session_id}")
        
        # TROJAN HORSE: Send Session ID as the Proxy Username
        # The Bridge will intercept this and swap it for the Real Auth
        trojan_auth = f"session-{session_id}:nop"
        
        proxies = {
            "http": f"http://{trojan_auth}@127.0.0.1:{config.LOCAL_BRIDGE_PORT}",
            "https": f"http://{trojan_auth}@127.0.0.1:{config.LOCAL_BRIDGE_PORT}",
        }
        
        try:
            start_time = time.time()
            # No custom headers needed anymore!
            response = requests.get(target_url, proxies=proxies, timeout=15, verify=False)
            latency = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    ip = data.get("ip")
                    log(f"    [+] SUCCESS | IP: {ip} | Latency: {latency:.0f}ms")
                except:
                    log(f"    [!] PARSE ERROR: {response.text}")
            else:
                log(f"    [!] HTTP ERROR: {response.status_code}")
                
        except Exception as e:
            log(f"    [!] CONNECTION FAILED: {e}")

if __name__ == "__main__":
    import urllib3
    urllib3.disable_warnings()
    test_uplink()