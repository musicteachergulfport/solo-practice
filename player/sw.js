// Keeps the page on the device: it opens from the saved copy at once, online or offline, and fetches any newer
// version in the background. When one has been saved, open pages are told, and they offer an Update button.
const C = 'duet-v2';
const stamp = r => (r.headers.get('etag') || r.headers.get('last-modified') || '').replace(/^W\//, '');
const same = (a, b) => { if (a.byteLength !== b.byteLength) return false; const x = new Uint8Array(a), y = new Uint8Array(b); for (let i = 0; i < x.length; i++) if (x[i] !== y[i]) return false; return true; };
let busy = null;
const fresh = key => busy ||= look(key).finally(() => { busy = null; });
async function look(key) {
  const c = await caches.open(C), old = await c.match(key);
  if (old && stamp(old)) { const h = await fetch(key, { method: 'HEAD', cache: 'no-store' }); if (!h.ok || stamp(h) === stamp(old)) return; } // nothing new: no big download
  const r = await fetch(new Request(key, { cache: 'no-cache' }));
  if (!r.ok) return;
  const changed = old && !same(await old.arrayBuffer(), await r.clone().arrayBuffer());
  await c.put(key, r);
  if (changed) for (const p of await self.clients.matchAll({ type: 'window', includeUncontrolled: true })) p.postMessage('new version');
}
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(fresh(self.registration.scope)); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('duet-') && k !== C).map(k => caches.delete(k)))).then(() => clients.claim())));
self.addEventListener('message', e => { if (e.data === 'check') e.waitUntil(fresh(self.registration.scope).catch(() => {})); });
self.addEventListener('fetch', e => {
  if (e.request.mode !== 'navigate') return;
  const key = self.registration.scope;
  e.respondWith(caches.match(key).then(hit => { if (!hit) return fetch(e.request); e.waitUntil(fresh(key).catch(() => {})); return hit; }));
});
