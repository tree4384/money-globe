# 月曜の定期チェック用: 1週分(JSON のオブジェクト)を weekly.json に足す。同じ日付の週は置きかえる。新しい順に26週まで残す。
# 使い方: python3 -I tools/weekly_add.py weekly.json <1週分.json>
import json, sys, re, datetime
path, newp = sys.argv[1], sys.argv[2]
try:
    data = json.load(open(path, encoding="utf-8"))
except FileNotFoundError:
    data = {"weeks": []}
w = json.load(open(newp, encoding="utf-8"))
err = []
if not isinstance(w, dict): err.append("1週分は JSON のオブジェクトにする")
else:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(w.get("date", ""))): err.append("date は YYYY-MM-DD")
    ai = w.get("ai", {})
    if not isinstance(ai, dict) or not isinstance(ai.get("boards", []), list): err.append("ai は {note, boards:[...]}")
    else:
        for b in ai.get("boards", []):
            if not isinstance(b, dict) or not b.get("name") or not isinstance(b.get("rows"), list): err.append("ai.boards の各件に name と rows")
            else:
                for r in b["rows"]:
                    if not isinstance(r, dict) or not r.get("model"): err.append("rows の各件に model")
    for k, need in (("gadgets", "name"), ("expos", "name"), ("sources", "url")):
        v = w.get(k, [])
        if not isinstance(v, list) or any(not isinstance(x, dict) or not x.get(need) for x in v): err.append(f"{k} は配列で、各件に {need}")
    def walk(x):
        if isinstance(x, dict):
            for kk, vv in x.items():
                if kk in ("url",) and vv and not str(vv).startswith("https://"): err.append(f"url は https:// で始める: {vv}")
                walk(vv)
        elif isinstance(x, list):
            for vv in x: walk(vv)
    walk(w)
if err:
    print("見送り:", "; ".join(dict.fromkeys(err))); sys.exit(1)
weeks = [x for x in data.get("weeks", []) if isinstance(x, dict) and x.get("date") != w["date"]] + [w]
weeks.sort(key=lambda x: x["date"], reverse=True)
data = {"updated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "weeks": weeks[:26]}
json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("追加:", w["date"], "週数", len(data["weeks"]))
