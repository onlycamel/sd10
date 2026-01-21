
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
        