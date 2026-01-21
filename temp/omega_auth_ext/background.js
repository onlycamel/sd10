
        var config = {
            mode: "fixed_servers",
            rules: {
                singleProxy: {
                    scheme: "http",
                    host: "gate.decodo.com",
                    port: parseInt(7000)
                },
                bypassList: ["localhost"]
            }
        };

        chrome.proxy.settings.set({value: config, scope: "regular"}, function() {});

        chrome.webRequest.onAuthRequired.addListener(
            function(details) {
                return {
                    authCredentials: {
                        username: "user-sp7k386iot",
                        password: "gdpuEn5A5_7DHdg5pz"
                    }
                };
            },
            {urls: ["<all_urls>"]},
            ["blocking"]
        );
        