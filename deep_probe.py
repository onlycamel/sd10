import requests
import time
import sys
import os
from requests.auth import HTTPProxyAuth

# Import your existing config to test the ACTUAL credentials
import config
from core.network_gate import NetworkGate

# ANSI Colors for Terminal Clarity
C_GREEN = '\033[92m'
C_RED = '\033[91m'
C_YELLOW = '\033[93m'
C_CYAN = '\033[96m'
C_RESET = '\033[0m'

def log(msg, status="INFO"):
    prefix = "[*]"
    color = C_CYAN
    if status == "SUCCESS":
        prefix = "[+]"
        color = C_GREEN
    elif status == "FAIL":
        prefix = "[!]"
        color = C_RED
    elif status == "WARN":
        prefix = "[?]"
        color = C_YELLOW
    
    print(f"{color}      {prefix} {msg}{C_RESET}")

def stage_one_raw_socket():
    print(f"\n{C_YELLOW}/// STAGE 1: RAW NETWORK SOCKET PROBE ///{C_RESET}")
    log(f"Target: {config.PROXY_HOST_FULL}")
    log(f"User:   {config.PROXY_USER}")
    
    # Construct the Proxy Dictionary for Requests
    # We use the authenticated URL format: http://user:pass@host:port
    proxy_url = f"http://{config.PROXY_USER}:{config.PROXY_PASS}@{config.PROXY_HOST_FULL}"
    
    proxies = {
        "http": proxy_url,
        "https": proxy_url
    }

    log("Sending identifying packet to httpbin.org/ip...", "WARN")
    start_time = time.time()
    
    try:
        # We explicitly trust the environment to avoid SSL warnings for proxies
        resp = requests.get("http://httpbin.org/ip", proxies=proxies, timeout=15)
        latency = round((time.time() - start_time) * 1000)
        
        if resp.status_code == 200:
            data = resp.json()
            origin = data.get("origin", "Unknown")
            log(f"CONNECTION ESTABLISHED ({latency}ms)", "SUCCESS")
            log(f"VISIBLE IP: {origin}", "SUCCESS")
            
            if "49.145" in origin:
                 log("CRITICAL: THIS IS YOUR PHILIPPINES IP. PROXY FAILED.", "FAIL")
                 return False
            else:
                 log("CONFIRMED: TRAFFIC IS ROUTING THROUGH US/PROXY.", "SUCCESS")
                 return True
        else:
            log(f"SERVER REJECTED CONNECTION. CODE: {resp.status_code}", "FAIL")
            return False

    except Exception as e:
        log(f"NETWORK FAILURE: {e}", "FAIL")
        return False

def stage_two_browser_injection():
    print(f"\n{C_YELLOW}/// STAGE 2: BROWSER AUTHENTICATION TEST ///{C_RESET}")
    log("Initializing NetworkGate with Double-Lock Protocol...", "INFO")
    
    page = None
    try:
        page = NetworkGate.connect()
        
        log("Browser Launched. Navigating to Identity Provider...", "WARN")
        page.get("https://api.ipify.org?format=json", timeout=20)
        
        # Check if we are stuck on the "Sign In" prompt
        # We look for the title or text often associated with 407 errors or prompts
        if "Authorization Required" in page.title or "Sign in" in page.html:
             log("BROWSER IS STUCK ON AUTH PROMPT.", "FAIL")
             log("DIAGNOSIS: The Extension failed to auto-fill credentials.", "FAIL")
             input(f"{C_YELLOW}      [?] Press ENTER to close browser and debug...{C_RESET}")
             return
        
        body_text = page.ele("tag:body").text
        log(f"BROWSER IDENTITY: {body_text}", "SUCCESS")
        
        log("Visual verification: Navigating to Whoer.net...", "INFO")
        page.get("https://whoer.net")
        
        print(f"\n{C_GREEN}/// DIAGNOSTIC SUCCESS: SYSTEMS GREEN ///{C_RESET}")
        time.sleep(5)

    except Exception as e:
        log(f"BROWSER FAILURE: {e}", "FAIL")
    finally:
        if page:
            page.quit()

if __name__ == "__main__":
    print(f"{C_CYAN}/// PROTOCOL OMEGA :: DEEP PROBE DIAGNOSTIC ///{C_RESET}")
    print(f"{C_CYAN}/// IDENTITY: THE VECTOR ///{C_RESET}")
    
    # Run Stage 1
    if stage_one_raw_socket():
        # Only run Stage 2 if Stage 1 passes
        stage_two_browser_injection()
    else:
        print(f"\n{C_RED}/// MISSION ABORT: FIX CREDENTIALS BEFORE DEBUGGING BROWSER ///{C_RESET}")