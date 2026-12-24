# partners_fetch.py で取った「主要16か国の、全部の相手国との輸出・輸入」を裏返して、
# 主要16か国以外の国ごとの線のデータ partners.json を作る(鏡のデータ。相手国の側から見た数字)。
#   x = その国 → 主要国 の輸出(= 主要国が報告したその国からの輸入)
#   m = 主要国 → その国 の輸出(= 主要国が報告したその国への輸出。その国の輸入)
# 形(軽くするため): {"p":[主要16か国],"y":[年],"c":{国:["x,x,…|m,m,…"(年ごと。p の順、単位 億ドル、空=0。報告が無い年は "")]}}
#   sw.js は partners.json を別の入れ物(KEEPC)に1回だけ入れるので、作り直したら sw.js の KEEP_V を上げる。
# 使い方: python3 -I tools/partners_build.py <生データのフォルダ> [出力 partners.json]
import json, os, sys, glob, gzip, re
RAW = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else "partners.json"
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

P = list(MAJOR.values()); YS = sorted(V); C = {}
def r3(v):  # 億ドル。上から3けた、小数は1けたまで
    v /= 1e8; r = round(float("%.3g" % v), 1); return str(int(r)) if r == int(r) else str(r)
def enc(d, i):
    a = [r3(d[k][i]) if k in d else "0" for k in P]
    a = ["" if v == "0" else v for v in a]
    while a and not a[-1]: a.pop()
    return ",".join(a)
for ja in sorted({k for y in YS for k in V[y]}):
    a = [(enc(V[y][ja], 0) + "|" + enc(V[y][ja], 1)) if ja in V[y] else "" for y in YS]
    a = ["" if v == "|" else v for v in a]
    if any(a): C[ja] = a
s = json.dumps({"p": P, "y": YS, "c": C}, ensure_ascii=False, separators=(",", ":"))
open(OUT, "w", encoding="utf-8").write(s)
raw, gz = len(s.encode()), len(gzip.compress(s.encode(), 9))
print(f"partners.json: {raw/1024:.0f}KB / gzip {gz/1024:.0f}KB, 年 {len(YS)}, 国 {len(C)}")
for y in sorted(reps_by_year): print(y, "報告", len(reps_by_year[y]), "か国", "相手", len(V.get(y, {})), "か国",
                                     "足りない:", ",".join(MAJOR[c] for c in MAJOR if c not in reps_by_year[y]) or "なし")
print("名前の無い番号(集計の地域など):", ",".join(str(k) for k, _ in sorted(nomap.items(), key=lambda t: -t[1])[:40]))
print("アプリの国名に無い国:", ",".join(f"{k}({v/1e8:.0f})" for k, v in sorted(notapp.items(), key=lambda t: -t[1])))
