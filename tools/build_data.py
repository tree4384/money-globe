# 毎月の自動更新: out/totals.json・out/pairs.json(国連 UN Comtrade から取ったばかりの直近の年)を
# data.js の WORLD_TOT(全世界の輸出・輸入)と WORLD_TRADE.years(主要16か国の相手国別)に足す。
# おかしい数字は取り込まない(チェックに通らなければ data.js を書きかえずに終わる)。
import json, re, sys, datetime
D = open("data.js", encoding="utf-8").read()
def grab(var, key):  # data.js の「key:{...}」の行(1行のJSON)を取り出す
    i = D.index("var " + var + "={"); j = D.index("\n" + key + ":", i) + len(key) + 2
    k = D.index("\n", j); s = D[j:k].rstrip(",")
    return j, k, json.loads(s)
NAMES = {int(k): v for k, v in json.load(open("tools/names_ja.json", encoding="utf-8")).items()}
FIX = {842: 840, 699: 356, 251: 250, 757: 756, 579: 578, 490: 158, 711: 710, 58: 56}
# 国境は countries.topo.json(TopoJSON。2026-12-21 に countries.json から置きかえ)。使うのは国の名前(n)と ISO 番号(i)だけ
POLY = {g["properties"].get("i"): g["properties"]["n"] for g in json.load(open("countries.topo.json"))["objects"]["c"]["geometries"] if g["properties"].get("i") is not None}
tot_raw = json.load(open("out/totals.json")); pair_raw = json.load(open("out/pairs.json"))
_, _, years = grab("WORLD_TOT", "years")
_, _, C = grab("WORLD_TOT", "c")
_, _, P = grab("WORLD_TRADE", "years")
log, bad = [], []
# --- 全世界 ---
new = {}
for r in tot_raw:
    num = FIX.get(r["reporterCode"], r["reporterCode"])
    if r["partnerCode"] != 0 or num not in NAMES or r.get("primaryValue") is None: continue
    new.setdefault(r["refYear"], {}).setdefault(NAMES[num], {})["x" if r["flowCode"] == "X" else "m"] = round(r["primaryValue"] / 1e8, 3)
for y in sorted(new):
    if y > datetime.date.today().year - 1: log.append(f"{y}年はまだ年が終わっていないので入れない"); continue
    if y not in years:
        if len(new[y]) < 100: log.append(f"{y}年は報告国が{len(new[y])}か国でまだ少ないので入れない"); continue
        years.append(y); [c["x"].append(None) or c["m"].append(None) for c in C.values()]; log.append(f"{y}年を新しく追加")
    i = years.index(y); before = sum(c["x"][i] or 0 for c in C.values())
    for ja, v in new[y].items():
        c = C.setdefault(ja, {"n": None, "x": [None] * len(years), "m": [None] * len(years)})
        for f in ("x", "m"):
            if f not in v: continue
            old = c[f][i]; nv = v[f]
            if nv <= 0 and old: bad.append(f"{ja} {y} {f}: {old}→{nv}(0以下)"); continue
            if old and old > 10 and not (0.5 <= nv / old <= 2): bad.append(f"{ja} {y} {f}: {old}→{nv}(前の値と大きくちがう)"); continue
            c[f][i] = nv  # 報告のない国は前の値のまま(取りそこねで消えないように)
    after = sum(c["x"][i] or 0 for c in C.values())
    if before and after < before * 0.9: bad.append(f"{y}年の輸出の合計が減りすぎ {before:.0f}→{after:.0f}")
    log.append(f"{y}年: 報告 {len(new[y])}か国、輸出合計 {before/1e4:.2f}→{after/1e4:.2f}兆ドル")
for ja, c in C.items():
    if not c.get("n"):
        for num, n in POLY.items():
            if NAMES.get(num) == ja: c["n"] = n
# --- 主要16か国の相手国別 ---
JA16 = {156:"中国",344:"香港",392:"日本",410:"韓国",490:"台湾",702:"シンガポール",704:"ベトナム",699:"インド",36:"オーストラリア",842:"米国",124:"カナダ",484:"メキシコ",76:"ブラジル",276:"ドイツ",251:"フランス",826:"英国",528:"オランダ",380:"イタリア",784:"アラブ首長国連邦"}
Y = {}
for r in pair_raw:
    if r["reporterCode"] in JA16 and (r["partnerCode"] in JA16 or r["partnerCode"] == 0) and r.get("primaryValue"):
        Y.setdefault(r["refYear"], {}).setdefault(r["reporterCode"], {})[r["partnerCode"]] = r["primaryValue"]
for y, CT in sorted(Y.items()):
    ys = str(y)
    if y not in years: continue
    if ys not in P and len(CT) < 14: log.append(f"{y}年の相手国別は{len(CT)}か国だけなので待つ"); continue
    cur = P.get(ys, {"tot": {}, "flows": []}); fl = {(f[0], f[1]): f[2] for f in cur["flows"]}; tt = dict(cur["tot"])
    for rep, d in CT.items():
        a = JA16[rep]
        if 0 in d:
            nv = round(d[0] / 1e8); old = tt.get(a)
            if old and not (0.5 <= nv / old <= 2): bad.append(f"{a} {y} 相手国別の合計 {old}→{nv}"); continue
            tt[a] = nv
        for p, v in d.items():
            if p in (0, rep): continue
            fl[(a, JA16[p])] = round(v / 1e8, 1)
    P[ys] = {"tot": tt, "flows": sorted([[k[0], k[1], v] for k, v in fl.items()], key=lambda x: -x[2])}
years_ok = [y for y in years if str(y) in P]
if years_ok != years:
    log.append("相手国別がそろっていない年はまだ年のゲージに出さない: " + ",".join(str(y) for y in years if str(y) not in P))
print("\n".join(log))
if bad:
    print("★チェックに通らなかった数字(取り込まない):\n" + "\n".join(bad))
if len(bad) > 20:
    print("★おかしい数字が多すぎるので、今回は data.js を書きかえない"); sys.exit(1)
# 年のゲージは相手国別がそろった年まで(全世界の年もそろえる)
keep = [i for i, y in enumerate(years) if str(y) in P]
years2 = [years[i] for i in keep]
for c in C.values():
    c["x"] = [c["x"][i] for i in keep]; c["m"] = [c["m"][i] for i in keep]
P = {str(y): P[str(y)] for y in years2}
def put(var, key, val):
    global D
    j, k, _ = grab(var, key)
    D = D[:j] + json.dumps(val, ensure_ascii=False, separators=(",", ":")) + ("," if D[k - 1] == "," else "") + D[k:]
put("WORLD_TOT", "years", years2); put("WORLD_TOT", "c", C); put("WORLD_TRADE", "years", P)
last = years2[-1]; n_last = sum(1 for c in C.values() if c["x"][-1] is not None)
D = re.sub(r'period:"2000〜\d{4}年\(毎年、各1年間\)"', f'period:"2000〜{last}年(毎年、各1年間)"', D)
D = re.sub(r"(\d{4})年は報告済みの\d+か国。\d{4}年分はまだ公表されていません", f"{last}年は報告済みの{n_last}か国。{last+1}年分はまだ公表されていません", D)
D = re.sub(r"取得: \d{4}年\d{1,2}月", "取得: " + datetime.date.today().strftime("%Y年%-m月"), D)
open("data.js", "w", encoding="utf-8").write(D)
print("data.js を更新しました")
