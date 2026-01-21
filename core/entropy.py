# FILE: core/entropy.py
import random
from dataclasses import dataclass, field
from typing import Dict, Any, List

@dataclass
class BrowserProfile:
    """
    PROTOCOL OMEGA: IDENTITY DNA
    - Role: Defines WHO we are (Identity) and HOW we see (Engine Flags).
    - Strategy: 'The Grey Man' (Corporate/Standard profiles only).
    """
    name: str
    user_agent: str
    ua_metadata: Dict[str, Any]
    width: int
    height: int
    scale_factor: float
    cores: int
    memory: int  # GB
    gpu_vendor: str
    gpu_renderer: str
    platform: str
    platform_version: str

    def get_chromium_args(self) -> List[str]:
        """
        THE BLINDFOLD PROTOCOL (TOTAL BLACKOUT):
        Returns launch arguments that strictly enforce NO MEDIA.
        """
        return [
            # IDENTITY
            f"--user-agent={self.user_agent}",
            f"--window-size={self.width},{self.height}",
            
            # THE KILL SWITCH (Engine Level)
            # Since Camera is dead, we kill the image decoder entirely.
            "--blink-settings=imagesEnabled=false", 
            
            # STEALTH & PERFORMANCE
            "--disable-remote-fonts",       # No fonts.
            "--disable-reading-from-canvas", # Anti-fingerprinting.
            "--disable-webgl-image-chromium", # Kill WebGL textures.
            "--lang=en-US",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-networking",
            "--force-color-profile=srgb",
        ]

    def get_injection_script(self) -> str:
        """
        THE MASK:
        Generates the JS payload to align the DOM with the 'Lite' cover story.
        """
        return f"""
        (function() {{
            // [VECTOR] PROTOCOL OMEGA: IDENTITY INJECTION
            
            // 1. HARDWARE CONCURRENCY & MEMORY
            try {{
                Object.defineProperty(navigator, 'hardwareConcurrency', {{ get: () => {self.cores} }});
                Object.defineProperty(navigator, 'deviceMemory', {{ get: () => {self.memory} }});
            }} catch (e) {{}}

            // 2. NETWORK SPOOFING (The Cover Story)
            // We report 'saveData: true' to explain why we aren't loading anything.
            try {{
                const conn = {{
                    effectiveType: '4g',
                    saveData: true,
                    rtt: 150,
                    downlink: 5.5,
                    onChange: null
                }};
                Object.defineProperty(navigator, 'connection', {{ get: () => conn }});
                Object.defineProperty(navigator, 'mozConnection', {{ get: () => conn }});
                Object.defineProperty(navigator, 'webkitConnection', {{ get: () => conn }});
            }} catch (e) {{}}

            // 3. GPU SPOOFING (WebGL Vendor/Renderer)
            try {{
                const getParameterProxy = WebGLRenderingContext.prototype.getParameter;
                WebGLRenderingContext.prototype.getParameter = function(parameter) {{
                    if (parameter === 37445) return '{self.gpu_vendor}';
                    if (parameter === 37446) return '{self.gpu_renderer}';
                    return getParameterProxy.apply(this, arguments);
                }};
            }} catch (e) {{}}

            // 4. REMOVE AUTOMATION TELLS
            try {{
                Object.defineProperty(navigator, 'webdriver', {{ get: () => undefined }});
                const originalQuery = navigator.permissions.query;
                navigator.permissions.query = (parameters) => (
                    parameters.name === 'notifications' ?
                    Promise.resolve({{ state: Notification.permission }}) :
                    originalQuery(parameters)
                );
            }} catch (e) {{}}

            console.log("[Ω] IDENTITY ACTIVE: {self.name} | VISUALS: TERMINATED");
        }})();
        """

class Entropy:
    """
    THE GENETIC LAB:
    Generates consistent 'ThinkPad/Corporate' identities.
    """
    
    # "THE FLEET" - Common corporate hardware.
    ARCHETYPES = {
        "ThinkPad_T14": {
            "gpus": [
                ("Google Inc. (Intel)", "ANGLE (Intel, Intel(R) Iris(R) Xe Graphics Direct3D11 vs_5_0 ps_5_0, D3D11)"),
                ("Google Inc. (Intel)", "ANGLE (Intel, Intel(R) UHD Graphics 620 Direct3D11 vs_5_0 ps_5_0, D3D11)")
            ],
            "screens": [(1920, 1080)],
            "platform": "Windows",
            "cores": [4, 8],
            "mem": [8, 16]
        },
        "Latitude_5420": {
             "gpus": [
                ("Google Inc. (Intel)", "ANGLE (Intel, Intel(R) UHD Graphics 630 Direct3D11 vs_5_0 ps_5_0, D3D11)")
            ],
            "screens": [(1366, 768), (1920, 1080)],
            "platform": "Windows",
            "cores": [4],
            "mem": [8]
        }
    }

    # Chrome 118-119 (Stable, Enterprise Standard)
    CHROME_VERSIONS = [
        ("119.0.6045.105", "119"),
        ("118.0.5993.89", "118"),
        ("117.0.5938.132", "117")
    ]

    @classmethod
    def synthesize(cls) -> BrowserProfile:
        """Constructs a coherent 'Grey Man' identity."""
        archetype_name = random.choice(list(cls.ARCHETYPES.keys()))
        data = cls.ARCHETYPES[archetype_name]
        
        width, height = random.choice(data["screens"])
        gpu_vendor, gpu_renderer = random.choice(data["gpus"])
        cores = random.choice(data["cores"])
        mem = random.choice(data["mem"])
        
        version_full, version_major = random.choice(cls.CHROME_VERSIONS)
        
        ua_string = (
            f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            f"AppleWebKit/537.36 (KHTML, like Gecko) "
            f"Chrome/{version_full} Safari/537.36"
        )

        ua_metadata = {
            "brands": [
                {"brand": "Chromium", "version": version_major},
                {"brand": "Google Chrome", "version": version_major},
                {"brand": "Not=A?Brand", "version": "99"}
            ],
            "fullVersion": version_full,
            "platform": "Windows",
            "platformVersion": "10.0.0",
            "architecture": "x86",
            "model": "",
            "mobile": False
        }

        return BrowserProfile(
            name=archetype_name,
            user_agent=ua_string,
            ua_metadata=ua_metadata,
            width=width,
            height=height,
            scale_factor=1.0,
            cores=cores,
            memory=mem,
            gpu_vendor=gpu_vendor,
            gpu_renderer=gpu_renderer,
            platform="Windows",
            platform_version="10.0.0"
        )