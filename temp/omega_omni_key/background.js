
        var config = {
            mode: "fixed_servers",
            rules: {
                singleProxy: {
                    scheme: "http",
                    host: "geo.iproyal.com",
                    port: parseInt(12321)
                },
                bypassList: ["localhost"]
            }
        };

        // 1. SET THE PROXY (Routing)
        chrome.proxy.settings.set({value: config, scope: "regular"}, function() {});

        // 2. ANSWER THE CHALLENGE (Auth)
        chrome.webRequest.onAuthRequired.addListener(
            function(details) {
                return {
                    authCredentials: {
                        username: "nICeFjnGVaKQpMQT",
                        password: "4dWrDHL6Y9XWglPm_country-us_city-raleigh_session-u9MLSrSk_lifetime-30m"
                    }
                };
            },
            {urls: ["<all_urls>"]},
            ["blocking"]
        );
        