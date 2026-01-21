# FILE: modules/inspector_diagnostic.py
import time
import random
import os
import re
from DrissionPage import ChromiumPage
from core.models import TargetBusiness
from modules.visual_cortex import VisualCortex
from modules.scroll_engine import ScrollEngine
import config

class InspectorDiagnostic:
    """
    PROTOCOL OMEGA: DIAGNOSTIC INSPECTOR (GLASS BOX)
    - Role: A drop-in replacement for Inspector that performs deep forensics on failure.
    - Features: DOM Snapshots, Element Census, Scroll Container Hunting.
    """

    def __init__(self, page: ChromiumPage):
        self.page = page
        self.cortex = VisualCortex(page)
        self.scroll_engine = ScrollEngine(page)
        self.output_dir = getattr(config, 'OUTPUT_DIR', 'output')

    def inspect_queue(self, targets: list[TargetBusiness], ledger):
        print(f"      [*] DIAGNOSTIC MODE: Processing {len(targets)} targets...")
        
        for i, target in enumerate(targets):
            print(f"\n    >>> [TARGET {i+1}/{len(targets)}] {target.name}")
            
            try:
                # 1. NAVIGATE
                self.page.get(target.gmaps_url)
                time.sleep(random.uniform(3.0, 5.0)) # Extra patience for diagnostics
                
                # 2. ENGAGE REVIEW FEED (With Forensics)
                if self._enter_review_mode_with_diagnostics(target):
                    
                    # 3. SORT BY LOWEST (With Logging)
                    self._attempt_sort_lowest_diagnostic()

                    # 4. SCROLL & SCAN
                    print("      [+] Feed Verified. Handing off to Scroll Engine.")
                    self.scroll_engine.drive(target, self.cortex)
                    
                    # 5. ARCHIVE
                    ledger.record_visit(target)
                    print(f"      [+] AUDIT COMPLETE. One-Stars: {target.one_star_count}")
                    
                else:
                    print("      [!] FAILURE: Review feed unreachable.")
                    # THE AUTOPSY IS TRIGGERED AUTOMATICALLY INSIDE _enter_review_mode
            
            except Exception as e:
                print(f"      [!] CRITICAL ERROR: {e}")
                self._perform_autopsy(target, "CRITICAL_EXCEPTION")
                import traceback
                traceback.print_exc()

    def _enter_review_mode_with_diagnostics(self, target) -> bool:
        """
        Attempts to open reviews. If it fails, triggers a Crime Scene Investigation.
        """
        print("      [?] DIAGNOSTIC: Attempting to access feed...")

        # A. Check if already there
        if self.page.ele("css:div[role='feed']", timeout=1):
            print("      [+] Already in feed.")
            return True

        # B. The Click List
        selectors = [
            "css:button[aria-label='Reviews']",      
            "css:div[role='tab'][aria-label='Reviews']", 
            "text:Reviews",                          
            "css:button[aria-label*='Reviews']",     
            "text:More reviews"                      
        ]
        
        clicked_something = False
        
        for selector in selectors:
            ele = self.page.ele(selector, timeout=1)
            if ele:
                print(f"      [i] Found selector '{selector}'. Clicking...")
                try:
                    ele.click()
                    clicked_something = True
                    break
                except:
                    print(f"      [!] Click failed on '{selector}'. Trying JS...")
                    self.page.run_js("arguments[0].click();", ele)
                    clicked_something = True
                    break
        
        if not clicked_something:
            print("      [!] NO REVIEW BUTTON FOUND.")
            self._perform_autopsy(target, "NO_BUTTON_FOUND")
            return False

        # C. The Verification (Extended Patience)
        print("      [.] Waiting for feed hydration (10s max)...")
        if self.page.wait.ele_displayed("css:div[role='feed']", timeout=10):
            print("      [+] Feed Hydrated.")
            return True
        
        # D. FAILURE DETECTED -> RUN AUTOPSY
        print("      [!] TIMEOUT: Feed did not appear.")
        self._perform_autopsy(target, "FEED_TIMEOUT")
        return False

    def _perform_autopsy(self, target, reason):
        """
        Dumps the state of reality to disk for analysis.
        """
        print(f"\n      [!!!] AUTOPSY INITIATED: {reason}")
        timestamp = int(time.time())
        safe_name = re.sub(r'[^a-zA-Z0-9]', '_', target.name)
        
        # 1. SCREENSHOT
        shot_path = f"{self.output_dir}/DEBUG_{safe_name}_{timestamp}.png"
        try:
            self.page.get_screenshot(path=shot_path, full_page=True)
            print(f"      [+] Evidence: {shot_path}")
        except: print("      [!] Screenshot failed.")

        # 2. HTML DUMP
        html_path = f"{self.output_dir}/DEBUG_{safe_name}_{timestamp}.html"
        try:
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(self.page.html)
            print(f"      [+] Forensic Dump: {html_path}")
        except: pass

        # 3. BUTTON CENSUS
        print("      [?] CENSUS: Scanning for 'Reviews' elements...")
        try:
            candidates = self.page.eles("text:Reviews") + self.page.eles("css:[aria-label*='Reviews']")
            for c in candidates:
                try:
                    vis = c.states.is_displayed
                    loc = c.rect.location
                    tag = c.tag
                    txt = c.text[:20]
                    print(f"          - <{tag}> '{txt}' | Visible: {vis} | Loc: {loc}")
                except: pass
        except: pass

        # 4. FEED HUNTER (The Critical Check)
        print("      [?] FEED HUNTER: Scanning for scrollable containers...")
        js_hunt = """
        var scrollables = [];
        var all = document.querySelectorAll('div');
        for (var i=0; i<all.length; i++) {
            var s = window.getComputedStyle(all[i]);
            if (s.overflowY === 'scroll' || s.overflowY === 'auto') {
                var rect = all[i].getBoundingClientRect();
                if (rect.height > 50) {
                    scrollables.push({
                        'tag': all[i].tagName,
                        'id': all[i].id,
                        'class': all[i].className,
                        'role': all[i].getAttribute('role'),
                        'aria': all[i].getAttribute('aria-label'),
                        'height': rect.height
                    });
                }
            }
        }
        return scrollables;
        """
        try:
            results = self.page.run_js(js_hunt)
            if results:
                for r in results:
                    print(f"          - FOUND: <{r['tag']}> ID='{r['id']}' Class='{r['class']}' Role='{r['role']}'")
            else:
                print("          - NO SCROLLABLE CONTAINERS FOUND.")
        except Exception as e:
            print(f"          - JS Error: {e}")

    def _attempt_sort_lowest_diagnostic(self):
        print("      [.] Diagnostic Sort...", end="", flush=True)
        # Simplified sort attempt just to see if menu opens
        btn = self.page.ele("text:Sort", timeout=2)
        if btn:
            print(" Button Found.", end="")
            btn.click()
            time.sleep(1)
            if self.page.ele("text:Lowest rating"):
                print(" Menu Verified.")
            else:
                print(" Menu Failed.")
        else:
            print(" Button Missing.")