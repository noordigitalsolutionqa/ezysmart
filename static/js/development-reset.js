(async function () {

    if ("serviceWorker" in navigator) {

        const registrations =
            await navigator.serviceWorker.getRegistrations();

        for (const registration of registrations) {

            await registration.unregister();

            console.log(
                "Development service worker removed"
            );
        }
    }

    if ("caches" in window) {

        const keys = await caches.keys();

        for (const key of keys) {

            if (key.startsWith("ezy-")) {

                await caches.delete(key);

                console.log(
                    "Development cache removed:", key
                );
            }
        }
    }

})();
