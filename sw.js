/* 新しい版をすぐ見せるため、まずネットから取り、つながらないときだけ端末にしまった版を出す。
   GitHub Pages はブラウザに10分ほど古い版を持たせるので、cache:"no-cache" で毎回サーバーに新しいか確かめる */
const CACHE = "money-globe-146";
const FILES = ["./","index.html","data.js","stats.js","countries.json","vendor/d3.min.js","jgb.json","news.js","news.json","weekly.json","policy.json","macro.json","notice.json","xtopics.json","risk.json","videos.json","jikkyo.json","travel.json","manifest.json","icon-192.png","icon-512.png","icon-180.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))); self.clients.claim(); });
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (u.origin !== location.origin || e.request.method !== "GET") return;
  e.respondWith(fetch(e.request.url, { cache: "no-cache" }).then(r => { if (r.ok) { const c = r.clone(); caches.open(CACHE).then(x => x.put(u.origin + u.pathname, c)); } return r; }).catch(() => caches.match(e.request, { ignoreSearch: true })));
});
