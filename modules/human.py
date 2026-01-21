import time
import random

class Human:
    """
    PROTOCOL OMEGA: HUMAN PHYSICS ENGINE (V2 - VELOCITY OPTIMIZED)
    - Optimization: Reduced default latency in reaction times.
    - Architecture: 'Sleep After' is now opt-in to prevent loop dragging.
    - Physics: Implemented 'Momentum Scrolling' (Variable chunks, higher speed).
    """

    # Global Speed Multiplier (Lower = Faster)
    # 0.7 = Run at 142% speed of 'normal' human behavior
    VELOCITY_MATRIX = 0.7 

    @classmethod
    def _t(cls, min_s: float, max_s: float) -> float:
        """Internal velocity scaler."""
        return random.uniform(min_s, max_s) * cls.VELOCITY_MATRIX

    @classmethod
    def sleep(cls, min_seconds: float = 0.5, max_seconds: float = 1.5):
        """
        Micro-sleeps optimized for high-frequency operations.
        Reduced max cap from 3.0s to 1.5s for efficiency.
        """
        time.sleep(cls._t(min_seconds, max_seconds))

    @classmethod
    def wait_and_click(cls, element, sleep_after=False):
        """
        Surgical Click.
        - Pre-click hesitation: Preserved (Stealth).
        - Post-click sleep: DISABLED by default (Velocity).
        """
        if not element: return
        
        # 1. Approach (Hover) - CDP action
        try: element.hover()
        except: pass
        
        # 2. Hesitation (Reaction Time)
        # Reduced from (0.3, 0.7) to (0.1, 0.4)
        time.sleep(cls._t(0.1, 0.4))
        
        # 3. Strike
        try: element.click()
        except: pass # Fail gracefully if element detached
        
        # 4. Recovery (Optional)
        # Only use this if you expect a page reload/transition
        if sleep_after:
            time.sleep(cls._t(0.8, 1.5))

    @classmethod
    def zen_scroll(cls, element, amount: int = 500):
        """
        Momentum Scroll.
        - Larger chunks (100-300px) mimic 'fast reading' or 'flick' gestures.
        - Reduced inter-scroll latency.
        """
        if not element: return
        remaining = amount
        
        while remaining > 0:
            # Physics: Larger variance = more organic, less robotic repetition
            chunk = random.randint(100, 300)
            if chunk > remaining: chunk = remaining
            
            try: element.scroll.down(chunk)
            except: pass
            
            remaining -= chunk
            
            # Physics: Micro-pauses (0.05s) instead of full pauses (0.3s)
            # This maintains 'scroll events' without blocking the thread.
            if remaining > 0:
                time.sleep(cls._t(0.05, 0.15))