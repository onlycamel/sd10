# FILE: modules/scout.py
import time
import random
import urllib.parse
import re
import os
from DrissionPage import ChromiumPage
from core.models import TargetBusiness
import config

class Scout:
    """
    PROTOCOL OMEGA: THE HARVESTER (STANDARD WEB EDITION)
    - URL: https://www.google.com/maps/search/ (The Real Deal).
    - Selectors: Updated for 2025 Modern Maps UI (div.Nv2PK).
    - Parsing: Extracts Rating from 'aria-label' or 'span.MW4etd'.
    """

    def __init__(self, page: ChromiumPage):
        self.page = page
        print("      [i] SCOUT: Standard Web Protocol Loaded.")

    def _parse_rating(self, card):
        """Extracts float rating from the Modern Maps Card."""
        try:
            # 1. Try the visible text rating (e.g. "4.8")
            # Class 'MW4etd' is common for the numeric rating text
            rating_text_ele = card.ele("css:span.MW4etd", timeout=0.1)
            if rating_text_ele:
                return float(rating_text_ele.text.strip())

            # 2. Try the star icon aria-label (e.g. "4.8 stars 100 Reviews")
            star_ele = card.ele("css:span[role='img'][aria-label*='stars']", timeout=0.1)
            if star_ele:
                aria = star_ele.attr("aria-label")
                match = re.search(r'(\d+(?:\.\d+)?)', aria)
                if match: return float(match.group(1))
                
        except: pass
        return 0.0

    def hunt(self, industry: str, location: str) -> list[TargetBusiness]:
        # 1. CONSTRUCT OFFICIAL SEARCH URL
        query = f"{industry} in {location}"
        encoded_query = urllib.parse.quote_plus(query)
        # [FIX] No more googleusercontent. Use the real thing.
        search_url = f"https://www.google.com/maps/search/{encoded_query}"
        
        print(f"      [*] SCOUT: Hunting '{industry}' in '{location}'...")
        print(f"      [>] Navigating to: {search_url}")
        
        targets = []
        seen_urls = set()

        try:
            self.page.get(search_url)
            
            # 2. CONSENT & LOAD CHECK
            if self.page.ele("text:Accept all", timeout=3):
                self.page.ele("text:Accept all").click()
                time.sleep(2)

            print("      [?] SCOUT: Acquiring Feed Vector...")
            
            # Modern Maps Feed Container (role='feed')
            feed = self.page.wait.ele_displayed("css:div[role='feed']", timeout=15)
            
            if not feed:
                print("      [!] SCOUT FAILURE: Feed container not found.")
                # EMERGENCY DEBUG DUMP
                with open("debug_scout_fail.html", "w", encoding="utf-8") as f:
                    f.write(self.page.html)
                print("      [!] DUMPED HTML to 'debug_scout_fail.html'")
                return []
            
            print("      [+] SCOUT: Feed Acquired. Engaging Scroll.")

            scroll_attempts = 0
            max_scrolls = 20
            
            while scroll_attempts < max_scrolls:
                # A. SCRAPE VISIBLE CARDS
                # In modern maps, cards are often div.Nv2PK or a.hfpxzc
                # We look for the anchor that links to the place
                cards = self.page.eles("css:a[href*='/maps/place/']")
                new_count = 0
                
                for card in cards:
                    try:
                        url = card.attr("href")
                        if not url or url in seen_urls: continue
                        
                        name = card.attr("aria-label") 
                        if not name: name = "Unknown"
                        
                        # Find the parent container to scope our rating search
                        container = card.parent(2) # Heuristic jump up
                        
                        # PARSE RATING
                        rating = self._parse_rating(container)
                        
                        # FILTER LOGIC (2.5 to 4.6 Stars)
                        if 2.5 <= rating <= 4.6:
                            t = TargetBusiness(
                                name=name, 
                                gmaps_url=url, 
                                rating=rating, 
                                reviews_count=0 
                            )
                            targets.append(t)
                            new_count += 1
                            print(f"      [!] HIT: {name[:30]}... ({rating}*)")
                        elif rating > 0:
                            # print(f"      [-] REJECT: {name[:20]} ({rating}*)")
                            pass
                        
                        seen_urls.add(url)
                    except: continue

                if new_count > 0:
                    print(f"      [+] BATCH: {new_count} added (Total: {len(targets)})")

                # B. SCROLL EXECUTION
                try:
                    feed.run_js(f"this.scrollBy(0, {random.randint(300, 700)})")
                    time.sleep(random.uniform(2.0, 3.5)) 
                    
                    if scroll_attempts % 3 == 0:
                        feed.run_js("this.scrollTo(0, this.scrollHeight)")
                        time.sleep(1.5)

                    if self.page.ele("text:You've reached the end of the list", timeout=0.5):
                        print("      [i] SCOUT: End of list detected.")
                        break
                except: break
                
                scroll_attempts += 1
            
            return targets

        except Exception as e:
            print(f"      [!] SCOUT CRASH: {e}")
            return targets