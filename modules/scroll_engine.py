# FILE: modules/scroll_engine.py
import time
import random
from DrissionPage import ChromiumPage

class ScrollEngine:
    """
    PROTOCOL OMEGA: KINETIC SCROLL ENGINE (V26.0 - UTILITY)
    - Role: Provides physics maneuvers for the Inspector.
    - Status: Passive (Called by Inspector).
    """

    def __init__(self, page: ChromiumPage):
        self.page = page

    def semantic_drift(self, anchor_element):
        """
        Executes a 'Force Scroll':
        1. Snaps the element to center.
        2. Manually locates the scroll container and forces it down.
        3. Jitters mouse.
        """
        if not anchor_element: return False

        try:
            # 1. THE SNAP
            self.page.run_js("arguments[0].scrollIntoView({block: 'center', inline: 'center'});", anchor_element)
            
            # 2. THE SHOVE (Direct Container Manipulation)
            js_shove = """
            var el = arguments[0];
            var parent = el.parentElement;
            while (parent) {
                var style = window.getComputedStyle(parent);
                if (style.overflowY === 'auto' || style.overflowY === 'scroll') {
                    parent.scrollTop += 600; 
                    return true;
                }
                parent = parent.parentElement;
            }
            return false;
            """
            self.page.run_js(js_shove, anchor_element)

            # 3. THE DECOY
            self._neutral_zone_jitter()
            return True

        except: return False

    def pump_fake(self, up_anchor, down_anchor):
        """Recovery maneuver: Scroll Up, Wait, Scroll Down."""
        try:
            print(" [PUMP]", end="")
            if up_anchor:
                self.page.run_js("arguments[0].scrollIntoView({block: 'center'});", up_anchor)
                time.sleep(1.0)
            if down_anchor:
                self.page.run_js("arguments[0].scrollIntoView({block: 'center'});", down_anchor)
                self._neutral_zone_jitter()
            return True
        except: return False

    def _neutral_zone_jitter(self):
        """Moves mouse to screen center + noise."""
        try:
            vp = self.page.run_js("return {w: window.innerWidth, h: window.innerHeight};") or {'w': 1024, 'h': 768}
            mid_x, mid_y = vp['w'] / 2, vp['h'] / 2
            
            target_x = mid_x + random.randint(-50, 50)
            target_y = mid_y + random.randint(-50, 50)
            
            self.page.run_cdp("Input.dispatchMouseEvent", type="mouseMoved", x=target_x, y=target_y)
            time.sleep(random.uniform(0.1, 0.3))
        except: pass