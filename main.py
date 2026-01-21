# FILE: main.py
import time
import sys
import os
import glob
import shutil

# [VECTOR PATCH] PATH HOIST
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.network_gate import NetworkGate
from modules.scout import Scout
from modules.inspector import Inspector
from modules.ledger import Ledger
import config

def verify_uplink_silent(page):
    """
    SILENT SENTINEL: Checks connectivity without spamming the console.
    Reports strictly on the connection state.
    """
    try:
        # [VECTOR] Use a lightweight endpoint to test the tunnel.
        # Don't burn a Google hit just to check if the cable is plugged in.
        page.get("https://example.com", timeout=10)
        if "Example Domain" in page.title:
            return True
    except: pass
    return False

def clean_workspace():
    """
    FORENSIC CLEANER:
    Removes debug files AND the temporary auth extensions created by Entropy/Gate.
    """
    print("      [i] WORKSPACE: Clearing old forensics...", end="", flush=True)
    count = 0
    
    # 1. REMOVE DEBUG FILES
    patterns = ["debug_*.html", "debug_census.csv"]
    for pattern in patterns:
        for f in glob.glob(pattern):
            try: os.remove(f); count += 1
            except: pass

    # 2. REMOVE TEMP DIRECTORIES (Auth Extensions & Sessions)
    # The Gate creates 'temp/proxy_auth_XYZ' and 'temp/session_XYZ'
    temp_dir = getattr(config, 'TEMP_DIR', 'temp')
    if os.path.exists(temp_dir):
        for item in os.listdir(temp_dir):
            item_path = os.path.join(temp_dir, item)
            if item.startswith("proxy_auth_") or item.startswith("session_"):
                try: 
                    shutil.rmtree(item_path)
                    count += 1
                except: pass

    print(f" Cleaned {count} items.")

def main():
    print(f"\n" + "="*60)
    print(f"/// PROTOCOL OMEGA V20.0 :: PRODUCTION SUITE (VOID EDITION) ///")
    print(f"/// TARGET: {getattr(config, 'DEFAULT_KEYWORD', 'Unknown')} in {getattr(config, 'DEFAULT_CITY', 'Unknown')} ///")
    print("="*60 + "\n")
    
    # 0. PRE-FLIGHT CLEANUP
    clean_workspace()
    
    industry = getattr(config, 'DEFAULT_KEYWORD', 'Mechanic')
    city = getattr(config, 'DEFAULT_CITY', 'Raleigh')
    output_dir = getattr(config, 'OUTPUT_DIR', 'output')
    if not os.path.exists(output_dir): os.makedirs(output_dir)
    
    attempts = 0
    max_attempts = 3
    
    while attempts < max_attempts:
        attempts += 1
        print(f"[*] MISSION ATTEMPT {attempts}/{max_attempts}")
        
        page = None
        mission_success = False 
        
        try:
            # 1. ESTABLISH UPLINK (ENTROPY + BLINDFOLD ACTIVE)
            page = NetworkGate.connect()
            
            # 2. VERIFY TUNNEL
            if not verify_uplink_silent(page):
                print("      [!] PROXY DEAD. Retrying connection...")
                page.quit()
                continue
            
            print("      [+] UPLINK CONFIRMED. (Visuals: TERMINATED)")

            # 3. ENGAGE SCOUT (THE HARVESTER)
            scout = Scout(page)
            targets = scout.hunt(industry, city)
            
            if not targets:
                print("\n      [!] SCOUT REPORT: 0 Targets. Retrying.")
                page.quit()
                continue
                
            print(f"\n      [*] SCOUT REPORT: {len(targets)} Targets Acquired.")
            print("      [*] ENGAGING INSPECTOR.")
            
            # 4. PREPARE LEDGER (THE ARCHIVIST)
            industry_clean = industry.replace(" ", "_")
            city_clean = city.replace(" ", "_")
            filename = f"{output_dir}/{city_clean}_{industry_clean}-{time.strftime('%Y-%m-%d')}.csv"
            
            print(f"      [#] LEDGER: {filename}")
            ledger = Ledger(filename, keyword=industry)
            
            # 5. ENGAGE INSPECTOR (THE DRIVER)
            # [VECTOR] Ensure Inspector knows we are in VOID mode (No screenshots)
            inspector = Inspector(page)
            inspector.inspect_queue(targets, ledger)
            
            mission_success = True

        except Exception as e:
            print(f"[!] CRITICAL MISSION FAILURE: {e}")
            import traceback
            traceback.print_exc()
        finally:
            print("[*] Shutting down session...")
            if page:
                try: page.quit()
                except: pass
        
        if mission_success:
            break
                
    print("\n/// SYSTEM OFFLINE ///")

if __name__ == "__main__":
    main()