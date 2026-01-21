
        chrome.webRequest.onAuthRequired.addListener(
            function(details) {
                return {authCredentials: {username: "session-nkvwdaf9", password: "nop"}};
            },
            {urls: ["<all_urls>"]},
            ["blocking"]
        );
        