# 国のカードの「最新の月・四半期」の指標を取り、macro.json を作る。キーは不要。毎日 GitHub Actions(stats.yml)で動かす。
#   cp 物価上昇率(前年同月比%)   … IMF CPI(各国の消費者物価)。EU の国などは Eurostat HICP が新しければそちら
#   ue 失業率(%)                 … OECD(季節調整済み)。無い国は ILO(月次 → 四半期)
#   gr 経済成長率(実質GDP 前年同期比%) … OECD 四半期。無い EU の国は Eurostat
#   lt 長期金利(10年国債 %)      … OECD
#   ms マネーストック(広義 前年同月比%) … OECD(M3 などの指数から計算)。ユーロ圏の国はユーロ圏全体
#   mb マネタリーベース(前年同月比%) … IMF(中央銀行の統計)。ユーロ圏の国は ECB(銀行券+当座預金+預金ファシリティ、週次)
#   dep 預金金利(%)              … ユーロ圏の国は ECB(家計の定期・新規)、英国は BoE、ほかは IMF
# 1つのデータ元が取れなくても、ほかの分は作る(取れなかった分は前の macro.json の値を残す)。
# 使い方: python3 tools/macro.py   (リポジトリの一番上で実行)
import csv, io, json, time, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (compatible; data-fetch-tools)"}
ISO = json.load(open("tools/iso3.json", encoding="utf-8"))
ISO2 = json.load(open("tools/iso2.json", encoding="utf-8"))
NJ = json.load(open("tools/names_ja.json", encoding="utf-8"))
NOW = time.gmtime()
Y = NOW.tm_year
EURO = ["AT", "BE", "DE", "ES", "FI", "FR", "IE", "IT", "LU", "NL", "PT", "GR", "SI", "CY", "MT", "SK", "EE", "LV", "LT", "HR", "BG"]
RANGE = {"cp": (-50, 1000), "ue": (0, 60), "gr": (-40, 40), "lt": (-2, 100), "ms": (-60, 500), "mb": (-80, 400), "dep": (-2, 200)}
MAXAGE = 12   # これより古い期の値は出さない(か月)

def ja3(i3):
    n = ISO.get(i3)
    return NJ.get(str(n)) if n is not None else None
def ja2(i2):
    return ja3(ISO2.get({"EL": "GR", "UK": "GB"}.get(i2, i2), ""))
def fetch(u, h=None, tries=4):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **(h or {}))), timeout=150).read().decode("utf-8", "replace")
        except Exception as e:
            print("ERR", u[:120], e, flush=True); time.sleep(5 * (i + 1))
    raise RuntimeError("fetch failed")
def rows(t):
    return list(csv.DictReader(io.StringIO(t)))
def per(p):
    # "2026-M06" → "2026-06"、"2026-Q3" はそのまま
    p = p.strip()
    return p[:5] + p[6:] if len(p) == 8 and p[5] == "M" else p
def age(p):
    # 期の終わりから今までのおおよその月数
    y = int(p[:4])
    m = int(p[6]) * 3 if p[5] == "Q" else int(p[5:7])
    return (Y - y) * 12 + NOW.tm_mon - m
def num(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return v if v == v else None

OUT = {}
def put(k, ja, p, v, s, over=False):
    # over=False: 期が新しいときだけ入れる。over=True: 同じ期か新しければ入れる(優先するデータ元)
    if not ja or v is None: return
    lo, hi = RANGE[k]
    if not (lo <= v <= hi) or age(p) > MAXAGE: return
    c = OUT.setdefault(ja, {}); o = c.get(k)
    def key(q): return (q[:4], int(q[6]) * 3 if q[5] == "Q" else int(q[5:7]))
    if o and (key(p) < key(o["d"]) or (key(p) == key(o["d"]) and not over)): return
    c[k] = {"v": round(v, 2), "d": p, "s": s}
def latest(rs, area, val, perk="TIME_PERIOD"):
    best = {}
    for r in rs:
        v = num(r.get(val)); a = r.get(area)
        if v is None or not a: continue
        p = per(r[perk])
        if a not in best or p > best[a][0]: best[a] = (p, v)
    return best
OK = {}
def step(name, f):
    try:
        f(); OK[name] = True; print(name, "ok", flush=True)
    except Exception as e:
        OK[name] = False; print(name, "FAILED", e, flush=True)

IMFH = {"Accept": "application/vnd.sdmx.data+csv;version=2.0.0"}
IMF = "https://api.imf.org/external/sdmx/3.0/data/dataflow/IMF.STA/"
OECD = "https://sdmx.oecd.org/public/rest/data/"
EST = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"

def jsonstat(t):
    # Eurostat JSON-stat 2.0 → {geo: (期, 値)} の最新
    d = json.loads(t); ids = d["id"]; sz = d["size"]; val = d["value"]
    gi, ti = ids.index("geo"), ids.index("time")
    geos = {v: k for k, v in d["dimension"]["geo"]["category"]["index"].items()}
    tims = {v: k for k, v in d["dimension"]["time"]["category"]["index"].items()}
    best = {}
    for k, v in val.items():
        k = int(k); idx = []
        for s in reversed(sz): idx.append(k % s); k //= s
        idx.reverse()
        g, tm = geos[idx[gi]], tims[idx[ti]]
        if v is None: continue
        if g not in best or tm > best[g][0]: best[g] = (tm.replace("M", "-") if "M" in tm and "-" not in tm else tm, v)
    return best

def cp():
    t = fetch(IMF + f"CPI/+/*.CPI._T.YOY_PCH_PA_PT.M?c%5BTIME_PERIOD%5D=ge:{Y-1}-M01&attributes=none", IMFH)
    for a, (p, v) in latest(rows(t), "COUNTRY", "OBS_VALUE").items(): put("cp", ja3(a), p, v, "IMF")
    t = fetch(IMF + f"CPI/+/AUS+NZL.CPI._T.YOY_PCH_PA_PT.Q?c%5BTIME_PERIOD%5D=ge:{Y-1}-Q1&attributes=none", IMFH)
    for a, (p, v) in latest(rows(t), "COUNTRY", "OBS_VALUE").items(): put("cp", ja3(a), p, v, "IMF")
def hicp():
    b = jsonstat(fetch(EST + "prc_hicp_minr?coicop18=TOTAL&unit=RCH_A&lastTimePeriod=2"))
    for g, (p, v) in b.items():
        if len(g) == 2: put("cp", ja2(g), p, v, "Eurostat")
def ue():
    t = fetch(OECD + f"OECD.SDD.TPS,DSD_LFS@DF_IALFS_UNE_M,1.0/..._Z.Y._T.Y_GE15..M?startPeriod={Y-1}-01&format=csvfile")
    for a, (p, v) in latest(rows(t), "REF_AREA", "OBS_VALUE").items(): put("ue", ja3(a), p, v, "OECD", True)
def ilo():
    for f in ("M", "Q"):
        t = fetch(f"https://sdmx.ilo.org/rest/data/ILO,DF_UNE_DEAP_SEX_AGE_RT/.{f}.UNE_DEAP_RT.SEX_T.AGE_YTHADULT_YGE15?startPeriod={Y-1}-01&format=csv")
        for a, (p, v) in latest(rows(t), "REF_AREA", "OBS_VALUE").items():
            j = ja3(a)
            if j and "ue" not in OUT.get(j, {}): put("ue", j, p, v, "ILO")
def gr():
    t = fetch(OECD + f"OECD.SDD.NAD,DSD_NAMAIN1@DF_QNA_EXPENDITURE_GROWTH_OECD,/Q...S1..B1GQ......GY.?startPeriod={Y-1}-Q1&format=csvfile")
    rs = rows(t)
    for adj in ("N", "Y"):   # 季節調整済み(Y)を優先(あとから上書き)
        for a, (p, v) in latest([r for r in rs if r.get("ADJUSTMENT") == adj], "REF_AREA", "OBS_VALUE").items():
            if a not in ("EA20", "EU27_2020", "OECD", "G20", "G7"): put("gr", ja3(a), p, v, "OECD", True)
def gr_eu():
    b = jsonstat(fetch(EST + "namq_10_gdp?unit=CLV_PCH_SM&s_adj=SCA&na_item=B1GQ&lastTimePeriod=2"))
    for g, (p, v) in b.items():
        if len(g) == 2: put("gr", ja2(g), p, v, "Eurostat")
def lt():
    t = fetch(OECD + f"OECD.SDD.STES,DSD_STES@DF_FINMARK,/.M.IRLT.PA.....?startPeriod={Y-1}-01&format=csvfile")
    for a, (p, v) in latest(rows(t), "REF_AREA", "OBS_VALUE").items(): put("lt", ja3(a), p, v, "OECD")
def ms():
    t = fetch(OECD + f"OECD.SDD.STES,DSD_STES@DF_MONAGG,/.M.MABM.IX._Z.N._Z._Z.N?startPeriod={Y-2}-01&format=csvfile")
    s = {}
    for r in rows(t):
        v = num(r.get("OBS_VALUE"))
        if v: s.setdefault(r["REF_AREA"], {})[r["TIME_PERIOD"]] = v
    for a, m in s.items():
        p = max(m); q = f"{int(p[:4]) - 1}{p[4:]}"
        if q not in m: continue
        yoy = (m[p] / m[q] - 1) * 100
        if a == "EA20":
            for e in EURO: put("ms", ja2(e), p, yoy, "OECD(ユーロ圏)")
        else:
            put("ms", ja3(a), p, yoy, "OECD")
def mb():
    t = fetch(IMF + f"MFS_CBS/+/*.S121_L_MB_XDC_CBS.PCH_CP_A_PT.M?c%5BTIME_PERIOD%5D=ge:{Y-1}-M01&attributes=none", IMFH)
    eu = {ja2(e) for e in EURO}
    for a, (p, v) in latest(rows(t), "COUNTRY", "OBS_VALUE").items():
        j = ja3(a)
        if j not in eu: put("mb", j, p, v, "IMF")   # ユーロ圏の国の中央銀行の値はユーロ圏全体ではないので使わない
def mb_ecb():
    t = fetch("https://data-api.ecb.europa.eu/service/data/ILM/W.U2.C.L010000+L020100+L020200.Z5+U2.EUR?format=csvdata&lastNObservations=60&detail=dataonly")
    s = {}
    for r in rows(t):
        v = num(r.get("OBS_VALUE"))
        if v is not None: s.setdefault(r["TIME_PERIOD"], {})[r["BS_ITEM"]] = v
    full = {w: sum(x.values()) for w, x in s.items() if len(x) == 3}
    if not full: raise RuntimeError("no ILM")
    w = max(full); prev = f"{int(w[:4]) - 1}{w[4:]}"
    if prev not in full: raise RuntimeError("no last-year week " + prev)
    yoy = (full[w] / full[prev] - 1) * 100
    # 週(2026-W50)は、その週の月で期を出す
    d = time.strftime("%Y-%m", time.strptime(w + "-4", "%Y-W%W-%w"))
    for e in EURO: put("mb", ja2(e), d, yoy, "ECB", True)
def dep_ecb():
    t = fetch("https://data-api.ecb.europa.eu/service/data/MIR/M..B.L22.F.R.A.2250.EUR.N?format=csvdata&lastNObservations=1&detail=dataonly")
    for r in rows(t):
        a = r.get("REF_AREA")
        if a in EURO: put("dep", ja2(a), r["TIME_PERIOD"], num(r.get("OBS_VALUE")), "ECB", True)
def dep_imf():
    t = fetch(IMF + f"MFS_IR/+/*.MFS135_RT_PT_A_PT.M?c%5BTIME_PERIOD%5D=ge:{Y-1}-M01&attributes=none", IMFH)
    eu = {ja2(e) for e in EURO}
    for a, (p, v) in latest(rows(t), "COUNTRY", "OBS_VALUE").items():
        j = ja3(a)
        if j not in eu: put("dep", j, p, v, "IMF")
def dep_boe():
    t = fetch(f"https://www.bankofengland.co.uk/boeapps/database/_iadb-fromshowcolumns.asp?csv.x=yes&Datefrom=01/Jan/{Y-1}&Dateto=now&CSVF=TN&UsingCodes=Y&VPD=Y&VFD=N&SeriesCodes=CFMHSDE")
    b = None
    for r in rows(t):
        v = num(r.get("CFMHSDE"))
        if v is None: continue
        p = time.strftime("%Y-%m", time.strptime(r["DATE"].strip(), "%d %b %Y"))
        if not b or p > b[0]: b = (p, v)
    if b: put("dep", "英国", b[0], b[1], "BoE", True)
def dep_boj():
    # 日本銀行 時系列統計データ検索サイトの API(1日1回だけ)。定期預金(300万円未満・1年)とマネタリーベース平均残高の前年比
    t = json.loads(fetch(f"https://www.stat-search.boj.or.jp/api/v1/getDataCode?format=json&lang=jp&db=IR02&startDate={Y-1}01&code=DLDR43TL61YN"))
    for r in t.get("RESULTSET", []):
        vs = r["VALUES"]
        for d, v in sorted(zip(vs["SURVEY_DATES"], vs["VALUES"]), reverse=True):
            if num(v) is not None:
                d = str(d); put("dep", "日本", d[:4] + "-" + d[4:6], num(v), "日本銀行(定期預金1年・300万円未満)", True); break
    time.sleep(2)
    t = json.loads(fetch(f"https://www.stat-search.boj.or.jp/api/v1/getDataCode?format=json&lang=jp&db=MD01&startDate={Y-1}01&code=MABS1AN11@"))
    for r in t.get("RESULTSET", []):
        vs = r["VALUES"]
        for d, v in sorted(zip(vs["SURVEY_DATES"], vs["VALUES"]), reverse=True):
            if num(v) is not None:
                d = str(d); put("mb", "日本", d[:4] + "-" + d[4:6], num(v), "日本銀行", True); break

for n, f in [("cp", cp), ("hicp", hicp), ("ue", ue), ("ilo", ilo), ("gr", gr), ("gr_eu", gr_eu), ("lt", lt), ("ms", ms),
             ("mb", mb), ("mb_ecb", mb_ecb), ("dep_ecb", dep_ecb), ("dep_imf", dep_imf), ("dep_boe", dep_boe), ("dep_boj", dep_boj)]:
    step(n, f)

# 取れなかったデータ元の分は、前の macro.json の値を残す
try:
    old = json.load(open("macro.json", encoding="utf-8"))
except Exception:
    old = {"c": {}}
SRCOF = {"cp": ["cp", "hicp"], "ue": ["ue", "ilo"], "gr": ["gr", "gr_eu"], "lt": ["lt"], "ms": ["ms"], "mb": ["mb", "mb_ecb", "dep_boj"], "dep": ["dep_ecb", "dep_imf", "dep_boe", "dep_boj"]}
for ja, c in old.get("c", {}).items():
    for k, o in c.items():
        if k in SRCOF and not all(OK.get(n) for n in SRCOF[k]) and k not in OUT.get(ja, {}):
            try:
                if age(o["d"]) <= MAXAGE: OUT.setdefault(ja, {})[k] = o
            except Exception:
                pass
n = {k: sum(1 for c in OUT.values() if k in c) for k in RANGE}
print("counts", n, flush=True)
if n["cp"] < 40 and not old.get("c"):
    raise SystemExit("too few")
res = {"got": time.strftime("%Y-%m-%d"), "c": {k: OUT[k] for k in sorted(OUT)}}
s = json.dumps(res, ensure_ascii=False, separators=(",", ":"))
if old.get("c") == res["c"]:
    print("変化なし"); raise SystemExit(0)
open("macro.json", "w", encoding="utf-8").write(s + "\n")
print("countries", len(OUT), "bytes", len(s.encode()))
