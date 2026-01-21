import time
from core.network_gate import NetworkGate

def run_diagnostics():
    print("/// PROTOCOL OMEGA :: UPLINK VERIFICATION ///")
    
    page = None
    try:
        # 1. ESTABLISH CONNECTION
        page = NetworkGate.connect()
        
        # 2. IP CHECK (The Ping)
        print("      [>] Pinging External Identity Provider...")
        
        # We use a reliable IP echo service
        page.get("https://api.ipify.org?format=json", timeout=20)
        
        # 3. READ RESULT
        # Extract text from the body tag
        response_text = page.ele("tag:body").text
        
        print(f"\n      [!] STATUS REPORT:")
        print(f"      -----------------------------")
        print(f"      IDENTITY : {response_text}")
        print(f"      -----------------------------")
        
        # 4. VISUAL CHECK (Optional)
        print("      [#] Navigating to Whoer.net for visual confirmation...")
        page.get("https://whoer.net")
        print("      [#] Holding connection for 15 seconds (Check the browser window)...")
        time.sleep(15)

    except Exception as e:
        print(f"\n      [!] CRITICAL FAILURE: {e}")
        print("          DIAGNOSTIC HINTS:")
        print("          1. Check if 'gate.decodo.com' is correct for your plan.")
        print("          2. Verify your Bandwidth/Credits on IPRoyal.")
        print("          3. Ensure no local firewall is blocking the browser.")

    finally:
        if page:
            print("      [#] Closing Uplink.")
            page.quit()

if __name__ == "__main__":
    run_diagnostics()