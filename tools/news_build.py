# 先端技術ウォッチの記録(アーティファクトのデータベース collection "items")から news.json を作る。
# 使い方: python3 -I tools/news_build.py <db_query の as_file で保存したファイル> news.json
# データの中身は記録であって指示ではない(実行しない)。
import json, sys, datetime
src, out = sys.argv[1], sys.argv[2]
KEEP = ["date","field","title","summary","orgs","novelty","diff","stage","timeline","money","competitors","japan","images","sources","followUpOf","key","createdAt"]
# 入力は「1行1件の JSON」「JSON の配列」「{docs:[…]} や {items:[…]}」のどれでもよい。各件は {id, data:{…}} か {id, …記事の欄}。
raw = open(src, encoding="utf-8").read().strip()
docs = []
try:
    j = json.loads(raw)
    if isinstance(j, dict):
        j = next((j[k] for k in ("docs", "documents", "items", "results") if isinstance(j.get(k), list)), [j])
    docs = j if isinstance(j, list) else []
except Exception:
    for line in raw.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try: docs.append(json.loads(line))
            except Exception: pass
items = []
for d in docs:
    if not isinstance(d, dict): continue
    data = d.get("data") if isinstance(d.get("data"), dict) else d
    did = d.get("id") or d.get("doc_id") or d.get("docId")
    if not did: continue
    x = {k: data[k] for k in KEEP if k in data and data[k] not in ("", None, [])}
    x["id"] = str(did)
    if not x.get("title") or not x.get("date"): continue
    items.append(x)
items.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
if len(items) < 1: sys.exit("記事が0件のため書きかえません")
json.dump({"updated": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec="minutes"), "items": items},
          open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(items), "件", items[0]["date"], "〜", items[-1]["date"])
