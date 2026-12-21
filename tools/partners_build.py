# partners_fetch.py で取った「主要16か国の、全部の相手国との輸出・輸入」を裏返して、
# 主要16か国以外の国ごとの線のデータ partners.json を作る(鏡のデータ。相手国の側から見た数字)。
#   x = その国 → 主要国 の輸出(= 主要国が報告したその国からの輸入)
#   m = 主要国 → その国 の輸出(= 主要国が報告したその国への輸出。その国の輸入)
# 使い方: python3 -I tools/partners_build.py <生データのフォルダ> [出力 partners.json] [上位の数 8]
import json, os, sys, glob, gzip, re
RAW = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else "partners.json"
TOP = int(sys.argv[3]) if len(sys.argv) > 3 else 8
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
NAMES = {int(k): v for k, v in json.load(open(os.path.join(HERE, "names_ja.json"), encoding="utf-8")).items()}
# 国連の番号で ISO と違うもの(build_data.py と同じ)
FIX = {842: 840, 699: 356, 251: 250, 757: 756, 579: 578, 490: 158, 711: 710, 58: 56}
MAJOR = {156: "中国", 842: "米国", 276: "ドイツ", 392: "日本", 528: "オランダ", 410: "韓国", 484: "メキシコ", 124: "カナダ",
         826: "英国", 699: "インド", 380: "イタリア", 251: "フランス", 702: "シンガポール", 36: "オーストラリア", 76: "ブラジル", 344: "香港"}
MAJ_JA = set(MAJOR.values())
# アプリで使っている国名(全世界の数字 WORLD_TOT.c・地図の国 countries.topo.json・線の位置 PLACES)
D = open(os.path.join(ROOT, "data.js"), encoding="utf-8").read()
def grab(var, key):
    i = D.index("var " + var + "={"); j = D.index("\n" + key + ":", i) + len(key) + 2
    return json.loads(D[j:D.index("\n", j)].rstrip(","))
APP = set(grab("WORLD_TOT", "c"))
topo = json.load(open(os.path.join(ROOT, "countries.topo.json")))
MAPN = {NAMES[g["properties"]["i"]] for g in topo["objects"]["c"]["geometries"] if g["properties"].get("i") in NAMES}
m = re.search(r"var PLACES=\{(.*?)\n\};", D, re.S)
PLACES = set(re.findall(r'"([^"]+)"\s*:', m.group(1))) if m else set()
OK = APP | MAPN | PLACES

V = {}  # 年 → 相手国 → 主要国 → [x, m](ドル)
nomap, notapp, years_got, reps_by_year = {}, {}, set(), {}
for f in sorted(glob.glob(os.path.join(RAW, "*-*-*.json"))):
    for r in json.load(open(f)):
        y, rep, fl, p, v = r["refYear"], r["reporterCode"], r["flowCode"], r["partnerCode"], r.get("primaryValue")
        if rep not in MAJOR or not v or v <= 0 or p == 0 or p == rep: continue
        reps_by_year.setdefault(y, set()).add(rep); years_got.add(y)
        num = FIX.get(p, p)
        if num not in NAMES: nomap[p] = nomap.get(p, 0) + v; continue  # 「地域・その他」などの集計の番号
        ja = NAMES[num]
        if ja in MAJ_JA: continue
        if ja not in OK: notapp[ja] = notapp.get(ja, 0) + v; continue
        e = V.setdefault(y, {}).setdefault(ja, {}).setdefault(MAJOR[rep], [0.0, 0.0])
        e[0 if fl == "M" else 1] += v

out = {"src": "国連 UN Comtrade(主要16か国が報告した輸出・輸入。相手国の側から見た数字)", "unit": "億ドル",
       "years": {}}
for y in sorted(V, reverse=True):
    Y = {}
    for ja, d in sorted(V[y].items()):
        rows = [[k, round(x / 1e8, 1), round(mm / 1e8, 1)] for k, (x, mm) in d.items()]
        rows = [r for r in rows if r[1] > 0 or r[2] > 0]
        rows.sort(key=lambda r: -(r[1] + r[2]))
        if rows: Y[ja] = rows[:TOP]
    out["years"][str(y)] = Y
s = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
open(OUT, "w", encoding="utf-8").write(s)
raw, gz = len(s.encode()), len(gzip.compress(s.encode(), 9))
print(f"partners.json: {raw/1024:.0f}KB / gzip {gz/1024:.0f}KB, 年 {len(out['years'])}, 上位 {TOP}")
for y in sorted(reps_by_year): print(y, "報告", len(reps_by_year[y]), "か国", "相手", len(out["years"].get(str(y), {})), "か国",
                                     "足りない:", ",".join(MAJOR[c] for c in MAJOR if c not in reps_by_year[y]) or "なし")
print("名前の無い番号(集計の地域など):", ",".join(str(k) for k, _ in sorted(nomap.items(), key=lambda t: -t[1])[:40]))
print("アプリの国名に無い国:", ",".join(f"{k}({v/1e8:.0f})" for k, v in sorted(notapp.items(), key=lambda t: -t[1])))
