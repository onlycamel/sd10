# FILE: modules/visual_cortex.py
import json
import re
import time
import os
import csv
from typing import List, Optional
from DrissionPage.items import ChromiumElement
from core.models import TargetBusiness
import config

class VisualCortex:
    """
    PROTOCOL OMEGA: THE BRAIN (V26.0 - AVATAR SHIELD)
    - Role: Scans for evidence.
    - Fix: 'Avatar Exclusion' (p-k-no) + Geometry Filters.
    """

    def __init__(self, page):
        self.page = page
        self.output_dir = getattr(config, 'OUTPUT_DIR', 'output')
        self.seen_reviews = set()
        
        self.debug_dir = "Debug"
        if not os.path.exists(self.debug_dir): os.makedirs(self.debug_dir)
        self.census_file = f"{self.debug_dir}/debug_census.csv"
        
        if not os.path.exists(self.census_file):
            with open(self.census_file, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(["Timestamp", "Scroll_ID", "Review_ID", "Rating", "Media_Found", "Action"])

        self.scroll_id = 0 
        self.last_visible_ratings = [] 

    def increment_scroll_id(self):
        self.scroll_id += 1
        self.last_visible_ratings = []

    def get_visible_ratings(self) -> List[int]:
        return self.last_visible_ratings

    def scan_hydration(self, target: TargetBusiness):
        self.seen_reviews.clear()
        try:
            html_source = self.page.html
            match = re.search(r'window\.APP_INITIALIZATION_STATE\s*=\s*(\[.+?\]);', html_source)
            if match:
                blob = json.loads(match.group(1))
                self._recursive_ghost_hunt(blob, target)
        except: pass

    def _recursive_ghost_hunt(self, data, target: TargetBusiness):
        if isinstance(data, list):
            # [FILTER] AVATAR EXCLUSION
            if len(data) > 0 and isinstance(data[0], str) and "googleusercontent.com" in data[0]:
                if "p-k-no" not in data[0]: 
                    self._inject_evidence(target, data[0], source="LEECH")
            for item in data:
                self._recursive_ghost_hunt(item, target)
        elif isinstance(data, dict):
            for key, value in data.items():
                self._recursive_ghost_hunt(value, target)

    def scan_viewport(self, target: TargetBusiness):
        self.last_visible_ratings = []
        try:
            cards = self.page.eles('css:div[data-review-id]', timeout=0.1)
            if not cards: return

            suspects = []
            for card in cards:
                review_id = card.attr('data-review-id') or "unknown"
                if review_id in self.seen_reviews: continue
                self.seen_reviews.add(review_id)

                rating = self._extract_rating(card)
                if rating != -1: self.last_visible_ratings.append(rating)
                
                if rating != -1 and rating <= 2:
                    suspects.append((card, rating, review_id))
                else:
                    self._log_census(review_id, rating, False, "SKIP")

            if suspects: time.sleep(0.1)
            
            for card, rating, review_id in suspects:
                if self._deep_probe(card, rating, target):
                    self._log_census(review_id, rating, True, "HIT")
                else:
                    self._log_census(review_id, rating, False, "CLEAN")

        except: pass

    def _extract_rating(self, card: ChromiumElement) -> int:
        try:
            star_el = card.ele('css:*[aria-label*="star"]', timeout=0.05)
            if star_el: 
                aria = star_el.attr('aria-label')
                parts = aria.replace(',', '').split()
                if parts and parts[0].isdigit(): return int(parts[0])
        except: pass
        return -1

    def _deep_probe(self, card: ChromiumElement, rating: int, target: TargetBusiness) -> bool:
        evidence_found = False
        
        # 1. IMAGES (With Avatar Filter)
        imgs = card.eles('css:img[src*="googleusercontent.com"]', timeout=0.1)
        for img in imgs:
            src = img.attr('src')
            if src and "p-k-no" not in src:
                if self._is_meaningful_size(img) and self._inject_evidence(target, src, "RETINA-IMG"):
                    evidence_found = True

        # 2. BACKGROUNDS
        if not evidence_found:
            bg_els = card.eles('css:*[style*="background-image"]', timeout=0.1)
            for el in bg_els:
                url = self._extract_url_from_string(el.attr('style'))
                if url and "p-k-no" not in url:
                    if self._is_meaningful_size(el) and self._inject_evidence(target, url, "RETINA-BG"):
                        evidence_found = True

        if evidence_found:
            if rating == 1: target.one_star_media_count += 1
            elif rating == 2: target.two_star_media_count += 1
            target.toxic_media_found = True
            if not target.screenshot_source: target.screenshot_source = "VOID_MODE_LOG"
            print(f"      [O] CORTEX HIT: {rating}* evidence secured.")

        return evidence_found

    def _is_meaningful_size(self, element: ChromiumElement) -> bool:
        try:
            # [FILTER] GEOMETRY CHECK (>20px) to skip tiny icons/avatars
            rect = element.rect
            width, height = rect.size
            if width < 20 and height < 20: return False 
            return True
        except: return False

    def _log_census(self, review_id, rating, media_found, action):
        try:
            with open(self.census_file, "a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow([time.time(), self.scroll_id, review_id, rating, media_found, action])
        except: pass

    def _extract_url_from_string(self, text: str) -> Optional[str]:
        if not text: return None
        match = re.search(r'url\((?:["\'])?(.+?)(?:["\'])?\)', text)
        if match: return match.group(1)
        return None

    def _inject_evidence(self, target: TargetBusiness, raw_url: str, source: str) -> bool:
        if not raw_url or "googleusercontent.com" not in raw_url: return False
        if "p-k-no" in raw_url: return False # Final Safety Net
        
        clean_url = re.sub(r'=.*$', '=s0', raw_url)
        if clean_url not in target.media_urls:
            target.media_urls.append(clean_url)
            return True
        return False