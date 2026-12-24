# 国の基本データ(2000年〜)を取り、stats.js を作る。キーは不要。
#   世界銀行 API: 人口・GDP・1人あたりGDP・実質経済成長率(台湾は世界銀行に無いので IMF)
#   IMF datamapper(World Economic Outlook): 物価上昇率・失業率・政府債務(GDP比)。実行した年より先の予測は入れない(今年・去年は推計を含む)
#   BIS(国際決済銀行)WS_CBPOL: 政策金利。年ごとの値は各年12月(無ければその年の最後の月)、最新は日次データの最新日の値
# 使い方: python3 tools/wb_stats.py   (リポジトリの一番上で実行)
import calendar, csv, io, json, re, time, urllib.request
IND = {"p": "SP.POP.TOTL", "g": "NY.GDP.MKTP.CD", "pc": "NY.GDP.PCAP.CD", "gr": "NY.GDP.MKTP.KD.ZG"}
Y0 = 2000
YNOW = int(time.strftime("%Y"))
ISO = json.load(open("tools/iso3.json", encoding="utf-8"))      # ISO3 → 数字
ISO2 = json.load(open("tools/iso2.json", encoding="utf-8"))     # ISO2 → ISO3(世界銀行の国一覧から作った表。台湾 TW は手で足した)
NJ = json.load(open("tools/names_ja.json", encoding="utf-8"))   # 数字 → 日本名
UA = {"User-Agent": "Mozilla/5.0 (compatible; data-fetch-tools)"}
def ja3(iso3):
    n = ISO.get(iso3)
    return NJ.get(str(n)) if n is not None else None
def fetch(u, headers=UA, tries=6):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=headers), timeout=120).read()
        except Exception as e:
            print("ERR", u, e, flush=True); time.sleep(5 * (i + 1))
    raise SystemExit(1)

# ---- 世界銀行 ----
raw = {}
def get(code, page):
    u = f"https://api.worldbank.org/v2/country/all/indicator/{code}?date={Y0}:2030&format=json&per_page=1000&page={page}"
    return json.loads(fetch(u, {"User-Agent": "data-fetch-tools"}))
for key, code in IND.items():
    first = get(code, 1); pages = first[0]["pages"]
    for p in range(1, pages + 1):
        d = first if p == 1 else get(code, p)
        for r in d[1] or []:
            iso, v = r.get("countryiso3code"), r.get("value")
            if v is None or iso not in ISO: continue
            ja = ja3(iso)
            if ja: raw.setdefault(ja, {}).setdefault(key, {})[int(r["date"])] = v
        print(code, p, "/", pages, flush=True); time.sleep(0.3)
    print(code, "ok", flush=True)
ywb = max(y for c in raw.values() for s in c.values() for y in s)

# ---- IMF(国を付けても全部の国が返る)----
def imf(code):
    d = json.loads(fetch(f"https://www.imf.org/external/datamapper/api/v1/{code}/JPN", dict(UA, Accept="application/json")))
    return d["values"][code]
# 台湾は世界銀行に無いので IMF から(人口は百万人、GDP は十億ドル)
TW = {"p": ("LP", 1e6), "g": ("NGDPD", 1e9), "pc": ("NGDPDPC", 1), "gr": ("NGDP_RPCH", 1)}
imf_tw = []
for key, (code, mul) in TW.items():
    try:
        t = imf(code)["TWN"]
        raw.setdefault("台湾", {})[key] = {int(y): v * mul for y, v in t.items() if v is not None and Y0 <= int(y) <= ywb}
        imf_tw.append(key)
    except Exception as e:
        print("IMF ERR", code, e, flush=True)
# 物価上昇率(消費者物価、前年比%)・失業率(%)・政府債務(GDP比%)
IMF = {"cp": "PCPIPCH", "ue": "LUR", "db": "GGXWDG_NGDP"}
for key, code in IMF.items():
    vals = imf(code); n = 0
    for iso, t in vals.items():
        ja = ja3(iso)
        if not ja: continue
        s = {int(y): v for y, v in t.items() if v is not None and Y0 <= int(y) <= YNOW}
        if s: raw.setdefault(ja, {})[key] = s; n += 1
    print(code, "ok", n, flush=True)

# ---- BIS 政策金利 ----
# ユーロ圏の国はユーロを導入した年からユーロ圏(XM)の値。それより前はその国自身の値(BIS に無ければ空)
EURO = {"AT": 1999, "BE": 1999, "DE": 1999, "ES": 1999, "FI": 1999, "FR": 1999, "IE": 1999, "IT": 1999, "LU": 1999, "NL": 1999, "PT": 1999,
        "GR": 2001, "SI": 2007, "CY": 2008, "MT": 2008, "SK": 2009, "EE": 2011, "LV": 2014, "LT": 2015, "HR": 2023, "BG": 2026}
def bis(freq, start):
    t = fetch(f"https://stats.bis.org/api/v1/data/WS_CBPOL/{freq}./all?startPeriod={start}&format=csv", dict(UA, Accept="text/csv")).decode("utf-8")
    out = {}
    for r in csv.DictReader(io.StringIO(t)):
        v = r.get("OBS_VALUE")
        try: v = float(v)
        except (TypeError, ValueError): continue
        if v != v: continue                      # NaN(休みの日)
        out.setdefault(r["REF_AREA"], {})[r["TIME_PERIOD"]] = v
    return out
# BIS が止まっている日(2026-12-23・24 は 503)は、政策金利だけ前の stats.js の値を使い、ほかの数字はふつうに新しくする
KEEP = None
try:
    bm = bis("M", f"{Y0}-01")
except SystemExit:
    bm = {}
    KEEP = json.loads(re.search(r"var CSTAT=(\{.*\});", open("stats.js", encoding="utf-8").read(), re.S).group(1))
    print("::warning::BIS から政策金利を取れなかったので、前の値を使います", flush=True)
t0 = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 120 * 86400))
try:
    bd = bis("D", t0) if KEEP is None else {}
except SystemExit:
    bd = {}
print("BIS", len(bm), "areas (monthly),", len(bd), "areas (daily)", flush=True)
def yearly(m):
    o = {}
    for per, v in m.items():
        y, mo = int(per[:4]), int(per[5:7])
        if Y0 <= y <= YNOW and (y not in o or mo > o[y][0]): o[y] = (mo, v)
    return {y: v for y, (mo, v) in o.items()}
# 政策金利ではない値を除く(BIS の COMPILATION 欄で確かめた)
#   HR: ユーロ導入(2023年)より前は銀行間の市場金利なので入れない(2023年からは ECB の値)
#   AR: 2009年9月より前は中身が不明、2025年7月10日からは政策金利が無いので、2009〜2024年だけ
NOOWN = {"HR"}
RANGE = {"AR": (2009, 2024)}
STALE = 45   # 最新値の日付が取得日よりこれ以上古ければ「最新」として出さない(BIS の更新が止まった国。年ごとの値を出す)
def latest(area):
    m, d = bm.get(area, {}), bd.get(area, {})
    best = None
    if d:
        k = max(d); best = (k, d[k], k)
    if m:
        k = max(m); y, mo = int(k[:4]), int(k[5:7])
        end = f"{k}-{calendar.monthrange(y, mo)[1]:02d}"
        if not best or end > best[0]: best = (end, m[k], k)   # 日次より月次(月末)の方が新しいとき
    if not best: return None
    if time.time() - calendar.timegm(time.strptime(best[0], "%Y-%m-%d")) > STALE * 86400: return None
    return {"v": best[1], "d": best[2]}
rate_n = 0
areas = set(bm) | set(EURO) if KEEP is None else set()
if KEEP is not None:
    for ja, o in KEEP["c"].items():
        if not o.get("r"): continue
        raw.setdefault(ja, {})["r"] = {KEEP["y0"] + i: v for i, v in enumerate(o["r"]) if v is not None}
        lt = o.get("rl")
        if lt and time.time() - calendar.timegm(time.strptime((lt["d"] + "-28")[:10], "%Y-%m-%d")) <= STALE * 86400: raw[ja]["rl"] = lt
        rate_n += 1
for a2 in sorted(areas):
    if a2 == "XM": continue
    ja = ja3(ISO2.get(a2, ""))
    if not ja: continue
    own = {} if a2 in NOOWN else yearly(bm.get(a2, {})); s = {}
    if a2 in RANGE: own = {y: v for y, v in own.items() if RANGE[a2][0] <= y <= RANGE[a2][1]}
    ey = EURO.get(a2); xm = yearly(bm.get("XM", {}))
    for y in range(Y0, YNOW + 1):
        if ey and y >= ey:
            if y in xm: s[y] = xm[y]
        elif y in own: s[y] = own[y]
    if not s: continue
    raw.setdefault(ja, {})["r"] = s
    lt = None if a2 in RANGE else latest("XM" if ey and ey <= YNOW else a2)
    if lt: raw[ja]["rl"] = lt
    rate_n += 1
print("policy rates", rate_n, flush=True)

ylast = max(y for c in raw.values() for k, s in c.items() if k != "rl" for y in s)
def rnd(key, v):
    if key == "p": return int(round(v))
    if key == "g": return int(round(v / 1e6))          # 百万ドル
    if key == "pc": return int(round(v))
    if key == "r": return round(v, 3)                 # 政策金利(米国は誘導目標の中央値 4.125 など。表示で末尾の0を落とす)
    return round(v, 1)
out = {}
for ja, c in sorted(raw.items()):
    o = {}
    for k, s in c.items():
        if k == "rl": o[k] = {"v": round(s["v"], 3), "d": s["d"]}; continue
        arr = [rnd(k, s[y]) if y in s else None for y in range(Y0, ylast + 1)]
        while arr and arr[-1] is None: arr.pop()
        if arr: o[k] = arr
    out[ja] = o
if len(out) < 150: raise SystemExit("too few countries: %d" % len(out))
if rate_n < 30: raise SystemExit("too few policy rates: %d" % rate_n)
got = time.strftime("%Y-%m-%d")
src = {"name": "世界銀行 World Development Indicators", "url": "https://data.worldbank.org/", "got": got, "imf": ["台湾"] if imf_tw else [],
       "imfw": {"name": "IMF World Economic Outlook(直近は推計を含む)", "url": "https://www.imf.org/external/datamapper/", "est": YNOW - 1},
       "bis": {"name": "BIS 中央銀行政策金利", "url": "https://data.bis.org/topics/CBPOL"}}
js = ("/* 国の基本データ。tools/wb_stats.py で作る。y0 からの年ごとの配列。\n"
      "   p 人口(人)・g GDP(百万ドル)・pc 1人あたりGDP(ドル)・gr 実質経済成長率(%) … 世界銀行(台湾は IMF)\n"
      "   cp 物価上昇率(消費者物価 前年比%)・ue 失業率(%)・db 政府債務(GDP比%) … IMF WEO(est 年以降は推計を含む)\n"
      "   r 政策金利(%、各年12月 無ければその年の最後の月)・rl 最新の政策金利 {v,d 日付} … BIS */\n"
      "var CSTAT=" + json.dumps({"y0": Y0, "src": src, "c": out}, ensure_ascii=False, separators=(",", ":")) + ";\n")
try:
    old = open("stats.js", encoding="utf-8").read()
    if re.sub(r'"got":"[0-9-]+"', '', old) == re.sub(r'"got":"[0-9-]+"', '', js):
        js = old
except FileNotFoundError:
    pass
open("stats.js", "w", encoding="utf-8").write(js)
print("countries", len(out), "years", Y0, "-", ylast, "bytes", len(js.encode()))
