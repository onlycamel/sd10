# FILE: modules/ledger.py
import csv
import os
import time

class Ledger:
    """
    PROTOCOL OMEGA: THE ARCHIVIST (V16.0 - CLEAN DATA)
    - Persists audit data to CSV.
    - Schema: Business Identity + Star Histogram (1-5) + Toxic Forensics + Screenshots.
    - Update: Removed Media_URLs. Fixed Data Mapping. Added Auto-Sum for Total Reviews.
    """
    
    def __init__(self, filename: str, keyword: str = "Unknown"):
        self.filename = filename
        self.keyword = keyword
        self._ensure_file()

    def _ensure_file(self):
        """Creates the CSV file with headers if it doesn't exist."""
        if not os.path.exists(self.filename):
            with open(self.filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    "BusinessName", "Email", "Phone", "WebsiteURL", "Gmaps_URL",
                    "Rating", "Reviews",
                    # HISTOGRAM (Absolute Counts)
                    "1 Star Reviews", "2 Star Reviews", "3 Star Reviews", "4 Star Reviews", "5 Star Reviews",
                    # FORENSICS (Toxic Media)
                    "1 Star Reviews w/ Media", "2 Star Reviews w/ Media",
                    "Screenshot_Path", "Audit_Timestamp"
                ])

    def record_kill(self, data: dict):
        """Writes a full audit record to the CSV."""
        try:
            row = [
                data.get("BusinessName", "Unknown"),
                data.get("Email", "N/A"),
                data.get("Phone", "N/A"),
                data.get("WebsiteURL", "N/A"),
                data.get("Gmaps_URL", "N/A"),
                data.get("Rating", 0.0),
                data.get("Reviews", 0),
                # Histogram
                data.get("1 Star Reviews", 0),
                data.get("2 Star Reviews", 0),
                data.get("3 Star Reviews", 0),
                data.get("4 Star Reviews", 0),
                data.get("5 Star Reviews", 0),
                # Forensics
                data.get("1 Star Reviews w/ Media", 0),
                data.get("2 Star Reviews w/ Media", 0),
                
                data.get("Screenshot_Path", "N/A"),
                time.strftime('%Y-%m-%d %H:%M:%S')
            ]
            
            with open(self.filename, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(row)
            print(f"      [+] LEDGER: Kill recorded for '{data.get('BusinessName')}'")
            
        except Exception as e:
            print(f"      [!] LEDGER WRITE ERROR: {e}")

    def record(self, target):
        """
        Maps the TargetBusiness object to the CSV dictionary format.
        CRITICAL FIX: Explicitly maps counters to dictionary keys to prevent '0' data loss.
        """
        # Auto-Calculate Total Reviews if missing (Sum of Histogram)
        total_reviews = target.reviews_count
        if total_reviews == 0:
            total_reviews = (
                target.one_star_count + 
                target.two_star_count + 
                target.three_star_count + 
                target.four_star_count + 
                target.five_star_count
            )

        data_payload = {
            "BusinessName": target.name,
            "Email": target.email,
            "Phone": target.phone,
            "WebsiteURL": target.website_url,
            "Gmaps_URL": target.gmaps_url,
            "Rating": target.rating,
            "Reviews": total_reviews,
            
            # Histogram Mapping
            "1 Star Reviews": target.one_star_count,
            "2 Star Reviews": target.two_star_count,
            "3 Star Reviews": target.three_star_count,
            "4 Star Reviews": target.four_star_count,
            "5 Star Reviews": target.five_star_count,
            
            # Forensics Mapping
            "1 Star Reviews w/ Media": target.one_star_media_count,
            "2 Star Reviews w/ Media": target.two_star_media_count,
            
            "Screenshot_Path": target.screenshot_source
        }
        
        self.record_kill(data_payload)