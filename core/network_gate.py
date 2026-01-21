# FILE: core/network_gate.py
import random
import string
import time
import os
import shutil
import json
from DrissionPage import ChromiumPage, ChromiumOptions
from core.entropy import Entropy # [VECTOR] IMPORT THE GENETIC LAB
import config

class NetworkGate:
    """
    PROTOCOL OMEGA: NETWORK GATE (V3 - TOTAL BLACKOUT)
    - Architecture: Localhost Bridge -> IPRoyal Rotator.
    - Role: Enforces 'The Void' (Traffic Sanitization).
    - Status: NO CAMERA. NO IMAGES. PURE DATA.
    """

    @classmethod
    def _generate_session_id(cls, length=8):
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

    @classmethod
    def _create_auth_extension(cls, session_id):
        # [STANDARD] AUTH INJECTION LOGIC
        ext_dir = os.path.join(config.TEMP_DIR, f"proxy_auth_{session_id}")
        if os.path.exists(ext_dir): shutil.rmtree(ext_dir)
        os.makedirs(ext_dir)

        manifest_data = {
            "version": "1.0.0",
            "manifest_version": 2,
            "name": "Vector Auth Shield",
            "permissions": ["proxy", "tabs", "unlimitedStorage", "storage", "<all_urls>", "webRequest", "webRequestBlocking"],
            "background": {"scripts": ["background.js"]},
            "minimum_chrome_version": "22.0.0"
        }

        background_js = f"""
        chrome.webRequest.onAuthRequired.addListener(
            function(details) {{
                return {{authCredentials: {{username: "session-{session_id}", password: "nop"}}}};
            }},
            {{urls: ["<all_urls>"]}},
            ["blocking"]
        );
        """

        with open(os.path.join(ext_dir, "manifest.json"), "w") as f:
            json.dump(manifest_data, f, indent=4)
        with open(os.path.join(ext_dir, "background.js"), "w") as f:
            f.write(background_js)
        return ext_dir

    @classmethod
    def connect(cls):
        # 1. SYNTHESIZE IDENTITY (The DNA)
        identity = Entropy.synthesize()
        session_id = cls._generate_session_id()
        
        print(f"      [#] GATE: Securing Uplink -> Session {session_id} | Profile: {identity.name}")
        
        # 2. PROFILE ISOLATION
        session_path = os.path.join(config.TEMP_DIR, f"session_{session_id}")
        if not os.path.exists(session_path):
            os.makedirs(session_path)

        ext_path = cls._create_auth_extension(session_id)
        
        # 3. CONSTRUCT OPTIONS (The Blindfold)
        co = ChromiumOptions()
        
        # [A] Apply Entropy Args (THE KILL SWITCH)
        # Includes "--blink-settings=imagesEnabled=false"
        for arg in identity.get_chromium_args():
            co.set_argument(arg)
            
        # [B] Apply Bridge & Auth
        co.set_argument(f'--proxy-server=http://127.0.0.1:{config.LOCAL_BRIDGE_PORT}')
        co.add_extension(ext_path)
        co.set_argument(f'--user-data-dir={session_path}')
        co.auto_port()

        # [C] Visual Config (Headless False for stability, but content is invisible)
        co.headless(False) 
        co.set_argument('--force-device-scale-factor=1')
        co.set_argument('--start-maximized')
        co.set_argument('--password-store=basic')

        try:
            # 4. LAUNCH (Blind & Muted)
            page = ChromiumPage(addr_or_opts=co)
            
            # 5. INJECT IDENTITY (The Mask)
            page.run_cdp('Page.addScriptToEvaluateOnNewDocument', 
                         source=identity.get_injection_script())

            # 6. DOMAIN BLOCKADE (The Void)
            # Since Camera is dead, we BLOCK EVERYTHING visual.
            blocked_patterns = [
                # MAPS DATA
                '*maps.googleapis.com/maps/vt*', 
                '*maps.google.com/maps/vt*',
                
                # MEDIA & FONTS
                '*.woff', '*.woff2',
                '*.mp4', '*.webm', '*.avi',
                '*.gif',
                
                # IMAGES (TOTAL LOCKDOWN)
                '*.jpg', '*.jpeg', '*.png', '*.webp',
                '*googleusercontent.com*', 
                '*ggpht.com*',             
                
                # ADS & TRACKING
                '*googleads.g.doubleclick.net*',
                '*youtube.com*',
                '*adservice.google.com*',
                '*play.google.com*',
                '*google-analytics.com*',
                '*stats.g.doubleclick.net*'
            ]
            
            page.run_cdp('Network.enable')
            page.run_cdp('Network.setBlockedURLs', urls=blocked_patterns)
            
            return page

        except Exception as e:
            print(f"      [!] GATE FAILURE: {e}")
            raise e