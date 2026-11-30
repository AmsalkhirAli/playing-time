// Bump this version whenever you change index.html, so phones pick up the update.
const CACHE = 'playing-time-v24';
const FONTS = 'playing-time-fonts';
const SHELL = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png', './apple-touch-icon.png', './icon-maskable-512.png'];

// Fetch past the browser's HTTP cache (GitHub Pages lets browsers keep files for 10 minutes),
// so a new version is picked up right away.
const fresh = url => fetch(new Request(url, { cache: 'no-cache' }));

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE)
      .then(c => Promise.all(SHELL.map(u => fresh(u).then(r => { if (!r.ok) throw new Error(u + ' ' + r.status); return c.put(u, r); }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE && k !== FONTS).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // App files: serve from cache instantly (works offline), refresh in the background.
  if (url.origin === self.location.origin) {
    e.respondWith(caches.open(CACHE).then(async c => {
      const key = req.mode === 'navigate' ? './index.html' : req;
      const hit = await c.match(key, { ignoreSearch: true });
      const net = fresh(req.mode === 'navigate' ? './index.html' : req.url)
        .then(r => { if (r && r.ok) c.put(key, r.clone()); return r; })
        .catch(() => null);
      if (hit) { e.waitUntil(net); return hit; }
      return (await net) || new Response('Offline', { status: 503 });
    }));
    return;
  }

  // Google Fonts: cache after first load so they also work offline.
  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com') {
    e.respondWith(caches.open(FONTS).then(async c => {
      const hit = await c.match(req);
      if (hit) return hit;
      try { const r = await fetch(req); c.put(req, r.clone()); return r; }
      catch (err) { return Response.error(); }
    }));
  }
});
