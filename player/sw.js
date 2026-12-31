// Keeps the app on the device: it opens from the saved copy at once, online or offline, and fetches anything newer in the
// background. Sounds never change, so they are kept for good; pieces are kept once opened.
const C = 'solo-v1', SOUND = 'solo-sound-1';
const stamp = r => (r.headers.get('etag') || r.headers.get('last-modified') || '').replace(/^W\//, '');
const same = (a, b) => { if (a.byteLength !== b.byteLength) return false; const x = new Uint8Array(a), y = new Uint8Array(b); for (let i = 0; i < x.length; i++) if (x[i] !== y[i]) return false; return true; };
const busy = new Map();
const fresh = key => { if (!busy.has(key)) busy.set(key, look(key).finally(() => busy.delete(key))); return busy.get(key); };
async function look(key) {
  const c = await caches.open(C), old = await c.match(key);
  if (old && stamp(old)) { const h = await fetch(key, { method: 'HEAD', cache: 'no-store' }); if (!h.ok || stamp(h) === stamp(old)) return; } // nothing new: no big download
  const r = await fetch(new Request(key, { cache: 'no-cache' }));
  if (!r.ok) return;
  const changed = old && key === home() && !same(await old.arrayBuffer(), await r.clone().arrayBuffer());
  await c.put(key, r);
  if (changed) for (const p of await self.clients.matchAll({ type: 'window', includeUncontrolled: true })) p.postMessage('new version');
}
const home = () => self.registration.scope;
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(Promise.all([fresh(home()), ...['find.json', 'about.json', 'titles.json', 'sets.json'].map(f => fresh(home() + f).catch(() => {}))])); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('solo-') && k !== C && k !== SOUND).map(k => caches.delete(k)))).then(() => clients.claim())));
self.addEventListener('message', e => { if (e.data === 'check') e.waitUntil(fresh(home()).catch(() => {})); });
const saved = async (e, key) => { const hit = await (await caches.open(C)).match(key); if (hit) { e.waitUntil(fresh(key).catch(() => {})); return hit; } const r = await fetch(e.request.mode === 'navigate' ? key : e.request); if (r.ok) { const k = r.clone(); e.waitUntil(caches.open(C).then(c => c.put(key, k))); } return r; };
const forever = async (e, key) => { const c = await caches.open(SOUND), hit = await c.match(key); if (hit) return hit; const r = await fetch(e.request); if (r.ok) { const k = r.clone(); e.waitUntil(c.put(key, k)); } return r; };
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url), root = new URL(home());
  if (e.request.method !== 'GET' || u.origin !== root.origin || !u.pathname.startsWith(root.pathname)) return;
  const f = u.pathname.slice(root.pathname.length);
  if (e.request.mode === 'navigate') { if (f === '' || f === 'index.html') e.respondWith(saved(e, home())); }
  else if (/^piano\/|^(drums|ear)\.json$/.test(f)) e.respondWith(forever(e, home() + f));
  else if (/^pieces\/|\.json$/.test(f)) e.respondWith(saved(e, home() + f));
});
