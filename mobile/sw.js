// Service worker: deja la app disponible sin conexión y recibe archivos de "Compartir"
const VERSION = 'ultra-v9';
const SHELL = [
  './', 'index.html', 'manifest.webmanifest', 'css/app.css',
  'js/app.js', 'js/util.js', 'js/store.js', 'js/i18n.js', 'js/compress.js',
  'js/ui-compress.js', 'js/ui-recents.js', 'js/ui-reconv.js', 'js/ui-audio.js', 'js/ui-video.js', 'js/ui-extra.js', 'js/ui-scan.js', 'js/ui-clean.js', 'js/gif.js', 'js/metadata.js', 'js/more-formats.js', 'js/worker-7z.js', 'js/worker-avif.js', 'js/ui-docs.js',
  'vendor/fflate.js', 'vendor/fzstd.js', 'vendor/pdf-lib.esm.min.js', 'vendor/pdf.min.mjs', 'vendor/pdf.worker.min.mjs',
  'vendor/mediabunny.min.mjs', 'vendor/mammoth.browser.min.js',
  'icons/icon.svg', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png',
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== VERSION && k !== 'ultra-shared') await caches.delete(k);
    await self.clients.claim();
  })());
});

async function receiveShare(request) {
  try {
    const form = await request.formData();
    const cache = await caches.open('ultra-shared');
    let i = 0;
    for (const f of form.getAll('files')) {
      if (!(f instanceof File)) continue;
      await cache.put(`shared/${Date.now()}-${i++}`, new Response(f, {
        headers: { 'content-type': f.type || 'application/octet-stream', 'x-file-name': encodeURIComponent(f.name || 'archivo') },
      }));
    }
  } catch { /* si falla, se abre la app vacía */ }
  return Response.redirect('./index.html?shared=1', 303);
}

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  if (e.request.method === 'POST' && url.pathname.endsWith('/share-target')) {
    e.respondWith(receiveShare(e.request));
    return;
  }
  if (e.request.method !== 'GET') return;
  // Red primero (para recibir actualizaciones); sin conexión, lo guardado
  e.respondWith((async () => {
    const cache = await caches.open(VERSION);
    try {
      const res = await fetch(e.request);
      if (res.ok) cache.put(e.request, res.clone());
      return res;
    } catch {
      return (await cache.match(e.request, { ignoreSearch: true })) || (await cache.match('index.html')) || Response.error();
    }
  })());
});
