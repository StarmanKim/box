self.addEventListener('install', e => e.waitUntil(self.skipWaiting()));
self.addEventListener('activate', e => e.waitUntil((async () => {
  const scope = self.registration.scope;
  for (const name of await caches.keys()) {
    if (!/^(sf-app-|science-final-)/.test(name)) continue;
    const cache = await caches.open(name);
    for (const request of await cache.keys()) if (request.url.startsWith(scope)) await cache.delete(request);
  }
  await self.clients.claim();
  await self.registration.unregister();
})()));
