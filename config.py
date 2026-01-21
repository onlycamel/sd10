import os

# /// SYSTEM IDENTITY ///
DEV_MODE = True 

# /// TARGET DEFAULT PARAMETERS ///
DEFAULT_CITY = "Raleigh"
DEFAULT_KEYWORD = "Mechanic"

# /// NETWORK LAYER (IPROYAL RESIDENTIAL) ///
PROXY_HOST_FULL = "geo.iproyal.com:12321"

# AUTHENTICATION
PROXY_USER = "nICeFjnGVaKQpMQT"
# [VECTOR FINAL] Pass + Geo-Targeting ONLY. 
# DO NOT add _session or _lifetime here. The Bridge does that.
PROXY_PASS = "4dWrDHL6Y9XWglPm_country-us_city-raleigh"

# /// SIDECAR CONFIGURATION ///
LOCAL_BRIDGE_PORT = 9090

# /// PATHING ///
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_DIR = os.path.join(BASE_DIR, "temp")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)