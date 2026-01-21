# FILE: core/models.py
from pydantic import BaseModel, Field
from typing import Optional, List

class TargetBusiness(BaseModel):
    # IDENTITY
    name: str = Field(..., description="Business Name")
    gmaps_url: str = Field(..., description="Direct Google Maps URL")
    website_url: str = ""
    email: str = "" 
    phone: str = ""

    # METRICS
    rating: float = 0.0
    reviews_count: int = 0
    
    # HISTOGRAM
    one_star_count: int = 0
    two_star_count: int = 0
    three_star_count: int = 0 
    four_star_count: int = 0 
    five_star_count: int = 0 

    # FORENSICS
    one_star_media_count: int = 0
    two_star_media_count: int = 0
    screenshot_source: str = "" 
    
    # [V17 RESTORATION] URL HARVESTER (Transient Storage)
    # Restored to prevent 'AttributeError' in Leech/Wiretap modules.
    media_urls: List[str] = [] 
    
    # SYSTEM STATUS
    toxic_media_found: bool = False
    
    class Config:
        strict = False