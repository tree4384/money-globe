/* 端末にしまったファイルの出し方(持ち主「地図の読み込みに時間がかかる」2026-12-21 で見直し)。
   - 国境・ライブラリ・アイコン・書体(KEEP)は別の入れ物 KEEPC に入れ、端末の分をすぐ出す(ネットを待たない)。
     中身を変えたときは KEEP_V を上げる(入れ物の名前が変わり、入れ直しのときにネットから取り直す)。CACHE を上げるだけでは取り直さない。
   - 画面とコード(./・index.html・*.js・manifest.json): ネット優先(cache:"no-cache" で毎回新しいか確かめる。新しい版をすぐ見せるため)。
     ただし画面を開くとき(navigate)に WAIT ミリ秒たってもネットから届かなければ端末の分を出し、その画面のあいだはコードも端末の分にそろえる
     (古い index.html と新しい news.js などが混ざらないように)。ネットの分はあとで届けば端末にしまい、次に開いたときに出る。
   - データ(*.json): ネット優先、WAIT ミリ秒たっても届かず端末に前の分があればそれを先に出す。
   - つながらないときは、どれも端末の分を出す。 */
const CACHE = "money-globe-191";
const KEEP_V = "k1";
const KEEPC = "money-globe-keep-" + KEEP_V;
const KEEP = ["countries.topo.json","vendor/d3.min.js","vendor/topojson-client.min.js","icon-192.png","icon-512.png","icon-180.png","fonts/title2.woff2","fonts/num.woff2"];
// はじめて使うときに入れて、そのあとは端末の分を使う(最初には入れない)。中身を変えたら KEEP_V を上げる
const LAZY = ["partners.json"];
const FILES = ["./","index.html","data.js","stats.js","news.js","jgb.json","news.json","weekly.json","policy.json","macro.json","notice.json","risk.json","videos.json","jikkyo.json","travel.json","wx.json","wkphoto.json","manifest.json"];
const WAIT = 1800;
const SCOPE = self.registration.scope;
const keepSet = new Set(KEEP.concat(LAZY).map(f => new URL(f, SCOPE).pathname));
const fromCache = new Set(); // 端末の分で開いた画面(clientId)
self.addEventListener("install", e => {
  self.skipWaiting();
  e.waitUntil(Promise.all([
    caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(new URL(f, SCOPE).href, { cache: "no-cache" })))),
    caches.open(KEEPC).then(c => Promise.all(KEEP.map(f => { const u = new URL(f, SCOPE).href; return c.match(u).then(r => r || c.add(new Request(u, { cache: "reload" }))); })))
  ]));
});
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && k !== KEEPC).map(k => caches.delete(k))))
  .then(() => caches.open(KEEPC)).then(c => c.keys().then(q => Promise.all(q.filter(r => !keepSet.has(new URL(r.url).pathname)).map(r => c.delete(r)))))); self.clients.claim(); }); // KEEP から外したファイルも消す
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (u.origin !== location.origin || e.request.method !== "GET") return;
  if (u.pathname.endsWith("/sw.js")) return; // 版の番号を見るとき(news.js の upChk)は、いつもネットの分
  const key = u.origin + u.pathname;
  if (keepSet.has(u.pathname)) {
    e.respondWith(caches.open(KEEPC).then(c => c.match(key).then(r => r || fetch(e.request.url).then(n => { if (n.ok) c.put(key, n.clone()); return n; }))));
    return;
  }
  const save = r => { if (r.ok) { const c = r.clone(); caches.open(CACHE).then(x => x.put(key, c)); } return r; };
  const kept = () => caches.open(CACHE).then(c => c.match(key)).then(r => r || caches.match(e.request, { ignoreSearch: true }));
  const nav = e.request.mode === "navigate";
  const data = u.pathname.endsWith(".json") && !u.pathname.endsWith("manifest.json");
  // 端末の分で開いた画面のコードは、端末の分にそろえる(ネットの分はしまうだけ)
  if (!nav && !data && fromCache.has(e.clientId)) {
    const n = fetch(e.request.url, { cache: "no-cache" }).then(save);
    e.waitUntil(n.catch(() => {}));
    e.respondWith(kept().then(r => r || n));
    return;
  }
  const n = fetch(e.request.url, { cache: "no-cache" }).then(save);
  e.waitUntil(n.catch(() => {}));
  if (!nav && !data) { e.respondWith(n.catch(() => kept().then(r => r || Response.error()))); return; }
  e.respondWith(new Promise(res => {
    let done = false;
    const give = (r, c) => { if (done || !r) return; done = true; if (c && nav && e.resultingClientId) fromCache.add(e.resultingClientId); res(r); };
    const t = setTimeout(() => kept().then(r => give(r, true)), WAIT);
    n.then(r => { clearTimeout(t); give(r, false); }).catch(() => { clearTimeout(t); kept().then(r => { if (r) give(r, true); else if (!done) { done = true; res(Response.error()); } }); });
  }));
});
