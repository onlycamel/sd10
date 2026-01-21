# FILE: modules/inspector.py
import time
import random
from DrissionPage import ChromiumPage
from core.models import TargetBusiness
from modules.visual_cortex import VisualCortex
from modules.scroll_engine import ScrollEngine
from modules.ledger import Ledger
from modules.human import Human

class Inspector:
    """
    PROTOCOL OMEGA: THE INSPECTOR (V26.0 - KINETIC RESTORATION)
    - Role: Controls the audit loop (The Driver).
    - Method: 'Kinetic Pump' (Scroll -> Scan -> Drift).
    - Logic: Content-First Hydration (Waits for data, not containers).
    """

    def __init__(self, page: ChromiumPage):
        self.page = page
        self.cortex = VisualCortex(page)
        self.scroller = ScrollEngine(page)
        self.ledger = None

    def inspect_queue(self, targets: list[TargetBusiness], ledger: Ledger):
        self.ledger = ledger
        print(f"      [*] INSPECTOR: Processing {len(targets)} targets (KINETIC MODE)...")
        
        for i, target in enumerate(targets):
            print(f"\n    >>> [TARGET {i+1}/{len(targets)}] {target.name}")
            
            try:
                # 1. NAVIGATE
                self.page.get(target.gmaps_url)
                
                # 2. ENTRY & HYDRATION
                if self._enter_review_mode():
                    
                    # 3. SORT (Lowest)
                    self._attempt_sort_lowest()
                    
                    # 4. LEECH SCAN (Memory)
                    self.cortex.scan_hydration(target)
                    
                    # 5. KINETIC PUMP (The Main Loop)
                    self._kinetic_data_pump(target)
                    
                    # 6. ARCHIVE (CRITICAL FIX)
                    self.ledger.record(target)
                    print(f"      [+] AUDIT COMPLETE. One-Stars: {target.one_star_count} | Media: {len(target.media_urls)}")
                    
                else:
                    print("      [!] FAILURE: Reviews not accessible.")
            
            except Exception as e:
                print(f"      [!] INSPECTOR ERROR: {e}")
                import traceback
                traceback.print_exc()

    def _enter_review_mode(self) -> bool:
        """
        Clicks 'Reviews' and waits for CONTENT (data-review-id) to appear.
        """
        # 1. Click 'Reviews'
        clicked = False
        selectors = [
            "css:button[aria-label='Reviews']",      
            "css:div[role='tab'][aria-label='Reviews']", 
            "text:Reviews",                          
            "text:More reviews"                      
        ]
        
        for s in selectors:
            btn = self.page.ele(s, timeout=1)
            if btn:
                try:
                    btn.click()
                    clicked = True
                    break
                except:
                    self.page.run_js("arguments[0].click();", btn)
                    clicked = True
                    break
        
        # 2. Wait for Hydration (The "Smart Wait")
        return self._wait_for_reviews_to_load()

    def _wait_for_reviews_to_load(self):
        print("      [.] Verifying Hydration...", end="", flush=True)
        # We poll for the actual content cards, ignoring the container structure
        for i in range(40): # 20 seconds max (Void mode is slow)
            if self.page.ele("css:div[data-review-id]", timeout=0.5):
                print(" Hydrated.")
                return True
            time.sleep(0.5)
            if i % 10 == 0: print(".", end="", flush=True)
        print(" Timeout.")
        return False

    def _kinetic_data_pump(self, target):
        print("      [~] KINETIC PUMP: Engaged...", end="", flush=True)
        
        # 1. ACQUIRE SCROLL CONTAINER (Heuristic)
        container_sel = self._find_scroll_container() or "window"
        
        max_scrolls = 60
        stagnation_limit = 6
        stagnation_count = 0
        last_review_count = 0
        
        for i in range(max_scrolls):
            self.cortex.increment_scroll_id()
            
            # A. SCAN
            self.cortex.scan_viewport(target)
            
            # B. CHECK STAGNATION
            current_count = len(self.cortex.seen_reviews)
            if current_count == last_review_count:
                stagnation_count += 1
                if stagnation_count >= stagnation_limit:
                    print(" [!] STALL. Drift Maneuver...", end="")
                    # Attempt Semantic Drift on the last visible card
                    last_card = self.page.ele("css:div[data-review-id]:last-of-type", timeout=1)
                    if self.scroller.semantic_drift(last_card):
                        print(" Success.", end="")
                        stagnation_count = 0 # Reset
                    else:
                        print(" Failed. Aborting.")
                        break
            else:
                stagnation_count = 0
                last_review_count = current_count

            # C. SENTINEL CHECK
            if self.page.ele("text:You've reached the end of the list", timeout=0.1):
                print(" [!] SENTINEL.")
                break

            # D. SCROLL ACTION
            print(f" {i+1}...", end="", flush=True)
            self._smooth_scroll(container_sel, random.randint(500, 800))
            
            # E. LATENCY
            time.sleep(random.uniform(2.0, 3.0))

        print(" Pump Complete.")

    def _find_scroll_container(self):
        """
        REVERSE LOOKUP: Finds the first ancestor of a review card that scrolls.
        """
        try:
            js_script = """
                let card = document.querySelector('div[data-review-id]');
                if (!card) return null;
                let parent = card.parentElement;
                while (parent) {
                    let style = window.getComputedStyle(parent);
                    if (style.overflowY === 'scroll' || style.overflowY === 'auto') {
                        if (!parent.id) parent.id = 'vector_scroll_target';
                        return '#' + parent.id;
                    }
                    parent = parent.parentElement;
                }
                return null;
            """
            return self.page.run_js(js_script)
        except: return None

    def _smooth_scroll(self, selector, pixels):
        try:
            if selector == "window":
                self.page.scroll.down(pixels)
            else:
                self.page.run_js(f"""
                    let el = document.querySelector('{selector}');
                    if (el) {{ el.scrollBy({{ top: {pixels}, behavior: 'smooth' }}); }}
                """)
        except: pass

    def _attempt_sort_lowest(self):
        try:
            btn = self.page.ele("text:Sort", timeout=2) or self.page.ele("css:button[aria-label='Sort reviews']", timeout=2)
            if btn:
                self._failsafe_click(btn)
                time.sleep(0.5)
                lowest = self.page.ele("text:Lowest rating", timeout=2) or self.page.ele("text:Lowest", timeout=2)
                if lowest:
                    self._failsafe_click(lowest)
                    time.sleep(2.5) # Wait for re-sort
                    print("      [.] Sorted by Lowest.")
        except: pass

    def _failsafe_click(self, ele):
        try:
            ele.click()
        except:
            self.page.run_js("arguments[0].click();", ele)