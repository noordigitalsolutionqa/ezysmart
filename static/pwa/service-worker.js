
const CACHE_NAME = 'ezy-shop-static-v1';

const OFFLINE_URL = '/static/pwa/offline.html';

const CORE_ASSETS = [
    OFFLINE_URL,
    '/static/pwa/icons/icon-192.png',
    '/static/pwa/icons/icon-512.png',
    '/static/pwa/icons/maskable-512.png'
];

const SAFE_STATIC_ASSETS = new Set([
    ...CORE_ASSETS,
    '/static/css/store.css',
    '/static/css/assistant.css',
    '/static/css/pwa.css',
    '/static/js/smart-search.js',
    '/static/js/assistant.js',
    '/static/js/pwa.js'
]);

self.addEventListener('install', event => {

    event.waitUntil(
        caches.open(CACHE_NAME).then(cache => {
            return cache.addAll(CORE_ASSETS);
        })
    );

});

self.addEventListener('activate', event => {

    event.waitUntil(
        caches.keys().then(keys => {

            return Promise.all(

                keys.filter(key =>

                    key.startsWith('ezy-shop-static-')
                    && key !== CACHE_NAME

                ).map(key => caches.delete(key))

            );

        }).then(() => self.clients.claim())
    );

});

self.addEventListener('fetch', event => {

    const request = event.request;

    const url = new URL(request.url);

    if(request.method !== 'GET') return;

    if(url.origin !== self.location.origin) return;

    // Never cache dynamic HTML or customer information.

    if(request.mode === 'navigate'){

        event.respondWith(

            fetch(request).catch(async () => {

                return (
                    await caches.match(OFFLINE_URL)
                ) || new Response(
                    'Internet connection required.',
                    {
                        status:503,
                        headers:{
                            'Content-Type':'text/plain'
                        }
                    }
                );

            })

        );

        return;

    }

    // Only explicitly approved public static files.

    if(
        SAFE_STATIC_ASSETS.has(url.pathname)
        && !url.search
    ){

        event.respondWith(

            fetch(request).then(async response => {

                if(response.ok && response.type === 'basic'){

                    const cache = await caches.open(
                        CACHE_NAME
                    );

                    await cache.put(
                        request,
                        response.clone()
                    );

                }

                return response;

            }).catch(async () => {

                return (
                    await caches.match(request)
                ) || Response.error();

            })

        );

    }

});

self.addEventListener('message', event => {

    if(event.data?.type === 'SKIP_WAITING'){

        self.skipWaiting();

    }

});

