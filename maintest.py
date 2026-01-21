# FILE: maintest.py
import time
import sys
import os

# [VECTOR PATCH] PATH HOIST
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.network_gate import NetworkGate
from core.models import TargetBusiness
from modules.inspector import Inspector
from modules.ledger import Ledger
import config

def main():
    print(f"\n" + "="*60)
    print(f"/// PROTOCOL OMEGA :: CAMACHO'S DIAGNOSTIC (V15 - HYBRID) ///")
    print(f"/// TARGET: Camacho's Tires (Raleigh) ///")
    print(f"/// CONFIG: V13 Inspector (Analog) + V14 Cortex (Star Gazer) ///")
    print("="*60 + "\n")
    
    # 1. SETUP TARGET
    # Control URL provided by user
    search_url = "https://www.google.com/maps/search/Camacho's+Tires+and+Car+Care+Raleigh"
    
    target = TargetBusiness(
        name="Camacho's Tires (Diagnostic)",
        gmaps_url=search_url, 
        rating=4.0,       
        reviews_count=0 
    )
    
    # 2. OUTPUT CONFIG
    output_dir = getattr(config, 'OUTPUT_DIR', 'output')
    if not os.path.exists(output_dir): os.makedirs(output_dir)
    # [V15] Updated filename to separate this run from previous failures
    filename = f"{output_dir}/CAMACHO_DEBUG_V15.csv"

    page = None
    
    try:
        # 3. CONNECT
        print("[*] Engaging Network Gate...")
        page = NetworkGate.connect()
        
        # 4. NAVIGATE & INTELLIGENT HANDOFF
        print(f"[>] Navigating to Signal: {search_url}")
        page.get(search_url)
        
        print("    [~] Stabilizing (5s)...")
        time.sleep(5) 
        
        current_url = page.url
        print(f"    [i] Landed on: {current_url[:60]}...")
        
        # LOGIC: Check if we are already there OR need to click a result
        if "/maps/place/" in current_url:
             print("    [+] DIRECT HIT. We are on the Place Page.")
             target.gmaps_url = current_url
        else:
             print("    [?] Search List Detected. Attempting to acquire target...")
             first_result = page.ele("css:a[href*='/maps/place/']", timeout=5)
             if first_result:
                 print("    [+] Clicking first result...")
                 first_result.click()
                 time.sleep(5)
                 target.gmaps_url = page.url
             else:
                 print("    [!] WARNING: No Place URL found. Inspector might miss hydration.")

        # 5. INITIALIZE INSPECTOR (V15 HYBRID)
        ledger = Ledger(filename, keyword="DIAGNOSTIC")
        inspector = Inspector(page)
        
        # 6. EXECUTE
        print("[*] Deploying Inspector V15 (Hybrid Suite)...")
        inspector.inspect_queue([target], ledger)
        
    except Exception as e:
        print(f"[!] SYSTEM FAILURE: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        print("\n[*] FINAL DIAGNOSTIC DUMP...")
        if page:
            try:
                debug_file = "debug_maintest_final_v15.html"
                with open(debug_file, "w", encoding="utf-8") as f:
                    f.write(page.html)
                print(f"    [i] HTML saved to {debug_file}")
            except: pass
            
            print("[*] Shutting down...")
            try: page.quit()
            except: pass

if __name__ == "__main__":
    main()