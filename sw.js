const CACHE_PREFIX = `touch-type-trainer:${self.registration.scope}:`;
const CACHE_VERSION = 'v1';
const CACHE_NAME = `${CACHE_PREFIX}${CACHE_VERSION}`;
const APP_FILES = [
    './', './index.html', './style.css', './script.js', './pwa.js',
    './manifest.webmanifest', './resources/lexicons.js', './resources/quotes.js',
    './resources/icon-192.png', './resources/icon-512.png',
    './resources/apple-touch-icon.png'
];

self.addEventListener('install', event => {
    event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll(APP_FILES)));
});

self.addEventListener('activate', event => {
    event.waitUntil((async () => {
        const names = await caches.keys();
        await Promise.all(names.filter(name =>
            name.startsWith(CACHE_PREFIX) && name !== CACHE_NAME
        ).map(name => caches.delete(name)));
        await self.clients.claim();
    })());
});

self.addEventListener('message', event => {
    if (event.data === 'SKIP_WAITING') self.skipWaiting();
});

self.addEventListener('fetch', event => {
    if (event.request.method !== 'GET') return;
    const url = new URL(event.request.url);
    if (!url.href.startsWith(self.registration.scope)) return;
    event.respondWith((async () => {
        const cache = await caches.open(CACHE_NAME);
        const cached = await cache.match(event.request, { ignoreSearch: true });
        if (cached) return cached;
        if (event.request.mode === 'navigate') {
            return await cache.match('./index.html') || fetch(event.request);
        }
        return fetch(event.request);
    })());
});
