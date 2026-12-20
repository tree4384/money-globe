# 世界銀行 API(キー不要)から、国ごとの人口・GDP・1人あたりGDP・経済成長率(2000年〜)を取り、stats.js を作る。
# 使い方: python3 tools/wb_stats.py   (リポジトリの一番上で実行)
import json, time, urllib.request
IND = {"p": "SP.POP.TOTL", "g": "NY.GDP.MKTP.CD", "pc": "NY.GDP.PCAP.CD", "gr": "NY.GDP.MKTP.KD.ZG"}
Y0 = 2000
ISO = json.load(open("tools/iso3.json", encoding="utf-8"))
NJ = json.load(open("tools/names_ja.json", encoding="utf-8"))
def get(code, page):
    u = f"https://api.worldbank.org/v2/country/all/indicator/{code}?date={Y0}:2030&format=json&per_page=1000&page={page}"
    for i in range(6):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "money-globe"}), timeout=90).read())
        except Exception as e:
            print("ERR", code, page, e, flush=True); time.sleep(5 * (i + 1))
    raise SystemExit(1)
raw = {}
for key, code in IND.items():
    first = get(code, 1); pages = first[0]["pages"]
    for p in range(1, pages + 1):
        d = first if p == 1 else get(code, p)
        for r in d[1] or []:
            iso, v = r.get("countryiso3code"), r.get("value")
            if v is None or iso not in ISO: continue
            ja = NJ.get(str(ISO[iso]))
            if ja: raw.setdefault(ja, {}).setdefault(key, {})[int(r["date"])] = v
        print(code, p, "/", pages, flush=True); time.sleep(0.3)
    print(code, "ok", flush=True)
ylast = max(y for c in raw.values() for s in c.values() for y in s)
# 台湾は世界銀行に無いので IMF(World Economic Outlook)から足す(人口は百万人、GDP は十億ドル)
IMF = {"p": ("LP", 1e6), "g": ("NGDPD", 1e9), "pc": ("NGDPDPC", 1), "gr": ("NGDP_RPCH", 1)}
imf = []
for key, (code, mul) in IMF.items():
    try:
        u = f"https://www.imf.org/external/datamapper/api/v1/{code}/TWN"
        d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; money-globe)", "Accept": "application/json"}), timeout=90).read())
        t = d["values"][code]["TWN"]
        raw.setdefault("台湾", {})[key] = {int(y): v * mul for y, v in t.items() if v is not None and Y0 <= int(y) <= ylast}
        imf.append(key)
    except Exception as e:
        print("IMF ERR", code, e, flush=True)
def rnd(key, v):
    if key == "p": return int(round(v))
    if key == "g": return int(round(v / 1e6))          # 百万ドル
    if key == "pc": return int(round(v))
    return round(v, 1)
out = {}
for ja, c in sorted(raw.items()):
    out[ja] = {k: [rnd(k, s[y]) if y in s else None for y in range(Y0, ylast + 1)] for k, s in c.items()}
if len(out) < 150: raise SystemExit("too few countries: %d" % len(out))
src = {"name": "世界銀行 World Development Indicators", "url": "https://data.worldbank.org/", "got": time.strftime("%Y-%m-%d"), "imf": ["台湾"] if imf else []}
js = "/* 国の基本データ(人口・GDP 百万ドル・1人あたりGDP ドル・実質経済成長率 %)。tools/wb_stats.py で作る。 */\nvar CSTAT=" + json.dumps({"y0": Y0, "src": src, "c": out}, ensure_ascii=False, separators=(",", ":")) + ";\n"
try:
    old = open("stats.js", encoding="utf-8").read()
    import re
    if re.sub(r'"got":"[0-9-]+"', '', old) == re.sub(r'"got":"[0-9-]+"', '', js):
        js = old
except FileNotFoundError:
    pass
open("stats.js", "w", encoding="utf-8").write(js)
print("countries", len(out), "years", Y0, "-", ylast, "bytes", len(js.encode()))
