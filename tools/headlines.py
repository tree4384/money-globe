# ヤフーニュース・トピックス(主要・国内・国際・経済・エンタメ・スポーツ・IT・科学・地域。2026-12-20 に全分類へ)の見出しを取り、headlines.json を作る(GitHub Actions「ニュースの見出し」が1時間ごとに実行)。
# 使い方: python3 tools/headlines.py <前回の headlines.json(なければ {} のファイル)> <出力先>
# 入れるのは 見出し・記事のURL・時刻・代表写真のURL・コメント数(n) だけ(本文や説明文は入れない)。前回から48時間以内の見出しは残す(1分類40件まで。2026-12-20 主要をコメント順・2日分にしたため)。
import json, sys, re, time, html, urllib.request, email.utils, datetime
from xml.etree import ElementTree as ET
CATS = [("top-picks", "主要"), ("domestic", "国内"), ("world", "国際"), ("business", "経済"), ("entertainment", "エンタメ"),
        ("sports", "スポーツ"), ("it", "IT"), ("science", "科学"), ("local", "地域")]
UA = {"User-Agent": "Mozilla/5.0 (compatible; money-globe-headlines)"}
prev_path, out_path = sys.argv[1], sys.argv[2]
try: prev = json.load(open(prev_path, encoding="utf-8"))
except Exception: prev = {}
pimg = {x["u"]: x.get("img", "") for c in (prev.get("cats") or {}).values() for x in c if isinstance(x, dict) and x.get("u")}
pn = {x["u"]: x["n"] for c in (prev.get("cats") or {}).values() for x in c if isinstance(x, dict) and x.get("u") and isinstance(x.get("n"), int)}
def get(url, n=600000):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        return r.read(n)
def page_info(url):
    """トピックのページから 代表写真のURL と コメント数 を読む(読めなければ None)"""
    try:
        t = get(url, 600000).decode("utf-8", "replace")
    except Exception: return None, None
    m = re.search(r'<meta[^>]+property="og:image"[^>]+content="(https://[^"]+)"', t)
    c = re.search(r'"totalCommentCount":(\d+)', t) or re.search(r'コメント(?:<!-- -->)?(\d+)(?:<!-- -->)?件', t)
    return (html.unescape(m.group(1)) if m else ""), (int(c.group(1)) if c else None)
now = datetime.datetime.now(datetime.timezone.utc)
cats, ok, info = {}, 0, {}
for key, _ in CATS:
    items = []
    try:
        root = ET.fromstring(get(f"https://news.yahoo.co.jp/rss/topics/{key}.xml"))
        for it in root.iter("item"):
            t = (it.findtext("title") or "").strip(); u = (it.findtext("link") or "").strip()
            u = re.sub(r"\?source=rss$", "", u)
            if not t or not re.match(r"^https://news\.yahoo\.co\.jp/", u): continue
            try: d = email.utils.parsedate_to_datetime(it.findtext("pubDate")).astimezone(datetime.timezone.utc)
            except Exception: d = now
            # コメント数は毎回読み直す(写真もまだ無ければここで入れる)
            if u not in info: info[u] = page_info(u); time.sleep(0.5)
            img, n = info[u]
            if img is None: img = pimg.get(u) or ""
            elif not img: img = pimg.get(u) or ""
            if n is None: n = pn.get(u)
            x = {"t": t[:80], "u": u, "d": d.isoformat(timespec="minutes"), "img": img}
            if isinstance(n, int): x["n"] = n
            items.append(x)
        ok += 1
    except Exception as e:
        print(key, "取得できませんでした", e)
    seen = {x["u"] for x in items}
    for x in (prev.get("cats") or {}).get(key, []):
        try: old = now - datetime.datetime.fromisoformat(x["d"]) > datetime.timedelta(hours=48)
        except Exception: old = True
        if x.get("u") not in seen and not old: items.append(x); seen.add(x["u"])
    items.sort(key=lambda x: x["d"], reverse=True)
    cats[key] = items[:40]
if ok == 0: sys.exit("どの分類も取得できなかったため書きかえません")
json.dump({"updated": now.isoformat(timespec="minutes"), "src": "Yahoo!ニュース・トピックス", "cats": cats},
          open(out_path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print({k: len(v) for k, v in cats.items()})
