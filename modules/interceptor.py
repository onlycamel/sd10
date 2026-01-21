# FILE: modules/interceptor.py
import json
import time
from typing import List, Dict, Any, Optional

class Interceptor:
    """
    PROTOCOL OMEGA: SIGNAL INTELLIGENCE (V8.0 - HISTOGRAM HEIST)
    - Role: Parses 'listugcposts' packets.
    - Upgrade: Performs 'The Heist' (Extracts Rating Histogram).
    """

    def __init__(self, page):
        self.page = page
        self.target_signature = "listugcposts"

    def start(self):
        self.page.listen.start(self.target_signature)
        print(f"      [+] INTERCEPTOR: Wiretap active. Listening for '{self.target_signature}'...")

    def stop(self):
        self.page.listen.stop()

    def intercept(self) -> Dict[str, Any]:
        """
        Returns a dictionary containing:
        - 'payloads': List of toxic reviews (1-2 stars w/ media).
        - 'min_stars_seen': The lowest star rating encountered.
        - 'histogram': Dictionary of star counts {5: x, 4: x...} (The Heist).
        """
        toxic_payloads = []
        min_stars_seen = None
        histogram_data = None
        
        # Non-blocking check
        for packet in self.page.listen.steps(timeout=0.1):
            try:
                raw_body = packet.response.body
                if not raw_body: continue

                # 1. DECRYPT
                if isinstance(raw_body, str) and raw_body.startswith(")]}'"):
                    clean_json = raw_body.lstrip(")]}'\n ")
                    try:
                        data = json.loads(clean_json)
                    except: continue

                    # 2. THE HISTOGRAM HEIST (Priority Scan)
                    # We scan the RAW data block before diving into reviews
                    if not histogram_data:
                        histogram_data = self._perform_histogram_heist(data)
                        if histogram_data:
                            print(f"      [!] HEIST SUCCESS: Captured Rating Distribution.")

                    # 3. NAVIGATE TO REVIEWS
                    if not (isinstance(data, list) and len(data) > 2): continue
                    reviews = data[2]
                    if not isinstance(reviews, list): continue

                    # 4. REVIEW EXTRACTION
                    for review in reviews:
                        rating = self._extract_rating(review)
                        if rating:
                            if min_stars_seen is None or rating < min_stars_seen:
                                min_stars_seen = rating

                        media_urls = self._extract_media(review)

                        # FILTER: Toxic only (1-2 Stars + Media)
                        if rating and rating <= 2 and media_urls:
                            author_name = "Unknown"
                            try: author_name = review[1][5][0]
                            except: pass
                            
                            toxic_payloads.append({
                                "name": author_name,
                                "stars": rating,
                                "media_urls": media_urls
                            })
                            print(f"      [!] INTERCEPTOR HIT: {rating}* by {author_name}")
                            
            except Exception: continue
                
        return {
            "payloads": toxic_payloads,
            "min_stars_seen": min_stars_seen,
            "histogram": histogram_data 
        }

    def _perform_histogram_heist(self, data: Any) -> Optional[Dict[int, int]]:
        """
        The Heist: Recursively scans JSON for the 5-integer bar chart array.
        Google pattern: [count_5, count_4, count_3, count_2, count_1] 
        embedded in a summary block.
        """
        try:
            # We look for a list of 5 integers that are typically associated with ratings
            # This is a heuristic scan.
            found_dist = []
            
            def recursive_scan(obj):
                if found_dist: return # Stop if found
                
                if isinstance(obj, list):
                    # PATTERN MATCH: List of 5 Integers?
                    # Google often sends histogram as [5star, 4star, 3star, 2star, 1star]
                    # We check if it's a list of 5 ints, and at least one is > 0
                    if len(obj) == 5 and all(isinstance(x, int) for x in obj):
                        # Sanity check: Total reviews usually > 0
                        if sum(obj) > 0:
                            # Verify context (Hard to do blindly, but this is the best signal)
                            # Often usually followed by the total count or rating average
                            found_dist.append(obj)
                            return
                    
                    for item in obj: recursive_scan(item)
                    
                elif isinstance(obj, dict):
                    for k, v in obj.items(): recursive_scan(v)

            recursive_scan(data)
            
            if found_dist:
                # Assuming the first matching vector is the main histogram
                # Google Maps usually orders them 5 -> 1
                dist = found_dist[0] 
                return {
                    5: dist[0],
                    4: dist[1],
                    3: dist[2],
                    2: dist[3],
                    1: dist[4]
                }
        except: pass
        return None

    def _extract_rating(self, review: list) -> int:
        try:
            if len(review) > 2:
                content_block = review[2]
                if isinstance(content_block, list) and len(content_block) > 0:
                    val = content_block[0][0]
                    if isinstance(val, int) and 1 <= val <= 5: return val
        except: pass
        return None

    def _extract_media(self, review: list) -> List[str]:
        found = []
        try:
            if len(review) > 1:
                def scan(obj):
                    if isinstance(obj, list):
                        for i in obj: scan(i)
                    elif isinstance(obj, str):
                        if "googleusercontent.com" in obj and "p-k-no" not in obj:
                            found.append(obj)
                scan(review[1])
        except: pass
        return [f"{u.split('=')[0]}=s0" for u in set(found)]