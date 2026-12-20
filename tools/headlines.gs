// お金の流れアプリの「ニュース」用: ヤフーニュース・トピックス(主要・国内・国際・経済・エンタメ・スポーツ・IT・科学・地域)の今の見出しを返す(2026-12-20)。
// GitHub の予定実行が何時間も遅れることがあるため、アプリを開いたとき・更新のときにここから最新を取る。
// 入れるのは 見出し・記事のURL・時刻・代表写真のURL・コメント数だけ(本文は入れない)。同じ結果を5分覚えて、取りに行く回数を増やさない。
// 入れ方(iPhone でも可): script.google.com →「新しいプロジェクト」→ 元からある myFunction の下にこのファイルの中身を全部貼る(myFunction は消さなくてよい)
//   → 保存 → デプロイ → 新しいデプロイ → 種類「ウェブアプリ」、実行ユーザー「自分」、アクセスできるユーザー「全員」→ デプロイ → 出た URL を Claude に送る。

function doGet() { return headlines(); }
function headlines() {
  const cache = CacheService.getScriptCache();
  const hit = cache.get('hl3');
  if (hit) return json(hit);
  const CATS = ['top-picks', 'domestic', 'world', 'business', 'entertainment', 'sports', 'it', 'science', 'local'];
  const opt = u => ({ url: u, muteHttpExceptions: true, followRedirects: true });
  const iso = d => Utilities.formatDate(d, 'UTC', "yyyy-MM-dd'T'HH:mm") + '+00:00';
  const rss = UrlFetchApp.fetchAll(CATS.map(k => opt('https://news.yahoo.co.jp/rss/topics/' + k + '.xml')));
  const cats = {}, all = [];
  CATS.forEach((k, i) => {
    if (rss[i].getResponseCode() !== 200) return;
    try {
      const ch = XmlService.parse(rss[i].getContentText('UTF-8')).getRootElement().getChild('channel');
      cats[k] = ch.getChildren('item').map(it => {
        const t = (it.getChildText('title') || '').trim(), u = (it.getChildText('link') || '').trim().replace(/\?source=rss$/, '');
        let d = new Date(it.getChildText('pubDate') || ''); if (isNaN(d)) d = new Date();
        return { t: t.slice(0, 80), u: u, d: iso(d), img: '' };
      }).filter(x => x.t && /^https:\/\/news\.yahoo\.co\.jp\//.test(x.u)).slice(0, 20);
      cats[k].forEach(x => all.push(x));
    } catch (err) { delete cats[k]; }
  });
  if (!Object.keys(cats).length) return json(JSON.stringify({ ok: false }));
  // トピックのページから 代表写真 と コメント数(同じ記事は1回だけ)
  const us = Array.from(new Set(all.map(x => x.u)));
  let pages = [];
  try { pages = UrlFetchApp.fetchAll(us.map(opt)); } catch (err) { pages = []; }
  const info = {};
  pages.forEach((r, i) => {
    if (r.getResponseCode() !== 200) return;
    const h = r.getContentText('UTF-8');
    const m = h.match(/<meta[^>]+property="og:image"[^>]+content="(https:\/\/[^"]+)"/);
    const c = h.match(/"totalCommentCount":(\d+)/) || h.match(/コメント(?:<!-- -->)?(\d+)(?:<!-- -->)?件/);
    info[us[i]] = { img: m ? m[1].replace(/&amp;/g, '&') : '', n: c ? Number(c[1]) : null };
  });
  all.forEach(x => { const o = info[x.u]; if (!o) return; x.img = o.img; if (o.n != null) x.n = o.n; });
  const s = JSON.stringify({ ok: true, live: 1, updated: iso(new Date()), src: 'Yahoo!ニュース・トピックス', cats: cats });
  if (s.length < 99000) cache.put('hl3', s, 300);
  return json(s);
}
function json(s) { return ContentService.createTextOutput(s).setMimeType(ContentService.MimeType.JSON); }
