# 先端技術ウォッチ: 新しい記事を news.json に足す(毎朝の予定タスクが使う)。
# 使い方: python3 -I tools/news_add.py news.json <新しい記事の JSON ファイル> [--checked 件数]
#   新しい記事のファイルは記事の配列(各件 {id:"YYYYMMDD-NN", date, field, title, summary, ...})。0件なら [] 。
#   同じ id、または同じ key の記事は足さない(上書きもしない)。記事の数が減る書きかえはしない。
#   最後のチェックの日時と件数を news.json の checked に入れる(アプリの「最終チェック」)。
import json, sys, datetime, re
nf, add = sys.argv[1], sys.argv[2]
KEEP = ["date","field","title","summary","orgs","novelty","diff","stage","timeline","money","competitors","japan","images","sources","followUpOf","key","createdAt"]
FIELDS = {"space","defense","energy","ai","robotics","datacenter","semi","quantum","network","xr","security","fintech","digital","emerging"}
cur = json.load(open(nf, encoding="utf-8"))
items = cur.get("items") or []
ids = {x["id"] for x in items}; keys = {x.get("key") for x in items if x.get("key")}
new = json.load(open(add, encoding="utf-8"))
if isinstance(new, dict): new = new.get("items") or []
added, skipped = [], []
for d in new:
    if not isinstance(d, dict): continue
    i = str(d.get("id") or "")
    x = {k: d[k] for k in KEEP if k in d and d[k] not in ("", None, [])}
    ok = re.fullmatch(r"\d{8}-\d{2}", i) and x.get("title") and re.fullmatch(r"\d{4}-\d{2}-\d{2}", x.get("date","")) and x.get("field") in FIELDS
    if not ok: skipped.append((i, "欄が足りない・形が違う")); continue
    if i in ids or (x.get("key") and x["key"] in keys): skipped.append((i, "記録済み")); continue
    x["id"] = i; items.append(x); ids.add(i); keys.add(x.get("key")); added.append(i)
items.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec="minutes")
cur["items"] = items
cur["checked"] = {"at": now, "count": len(added)}
if added: cur["updated"] = now
json.dump(cur, open(nf, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("追加", len(added), added, "見送り", skipped, "合計", len(items))
