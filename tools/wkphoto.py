# 国のカードの Wikipedia のページに出す「その国の代表の写真」と「国旗」を前もって選び、wkphoto.json に書く(2026-12-21)。
# 使い方(リポジトリの一番上で): SSL_CERT_FILE=/root/.ccr/ca-bundle.crt python3 -I tools/wkphoto.py   … 数分。年に1回くらい作り直せばよい
#         --dry をつけると wkphoto.json を書かずに、選んだ結果と外した理由だけ出す
# 選び方:
#   1. ウィキデータに1回だけたずねる(SPARQL)。アプリの国(data.js の WORLD_TOT.c と index.html の EN の国名
#      → tools/names_ja.json・tools/iso3.json で ISO3)ごとに、P298(ISO3)を持つ項目の P18(画像)と P41(国旗の画像)。
#      同じ ISO3 の項目が2つ以上あるときは、日本語版の記事名がアプリの記事名(WKT の読みかえ → 国名)と同じもの、無ければ番号の小さいもの。
#   2. Wikimedia Commons の API(imageinfo・extmetadata)で、作者・決まりの名前・決まりの URL・縮小画像の URL を 50件ずつまとめて取る。
#   3. 自由な決まり(CC BY / CC BY-SA / CC0 / パブリックドメイン)だけ。分からないもの・フェアユース・作者の分からない CC BY は外す。
#   4. P18 が地図・国旗・紋章・衛星写真・人の顔写真・絵・図のとき(ファイル名と Commons の分類で見る)、写真の形式(JPEG・PNG・WebP)でないとき・合成写真(montage・collage)のとき、
#      小さい(幅 640px 未満)・縦長(幅÷高さ 0.9 未満)のときは使わない。そのときは ALT(日本語版の記事に載っている写真から選んだもの)、
#      それも無ければ首都(P36)の P18、国・首都の空撮(P8592)・夜景(P3451)の順に、同じ確かめ方で試す(国の P18 は地図が多いため)。どれもだめなら写真なし(国旗だけ)。
#   5. 縮小画像は Wikimedia の決まった幅(500px・960px。この幅以外は断られることがある)の URL を入れ、画像そのものはアプリに置かない。
# Wikimedia には正直な User-Agent で、2秒ずつ間をあけて取りにいく(断られたら Retry-After より長く待つ)。
import json, re, sys, time, html, datetime, urllib.request, urllib.parse, urllib.error

UA = {"User-Agent": "money-globe-tools/1.0 (https://github.com/tree4384/money-globe)"}
OUT = "wkphoto.json"
IDX = open("index.html", encoding="utf-8").read()
D = open("data.js", encoding="utf-8").read()

def grab_obj(src, start):  # src の start("var X={" など)から始まる { … } を JSON として読む
    i = src.index(start) + len(start) - 1; d = 0
    for j in range(i, len(src)):
        if src[j] == "{": d += 1
        elif src[j] == "}":
            d -= 1
            if d == 0: return json.loads(src[i:j + 1])
WKT = grab_obj(IDX, "WKT={")
EN = grab_obj(IDX, "var EN={")
i = D.index("var WORLD_TOT={"); j = D.index("\nc:", i) + 3; k = D.index("\n", j)
NAMES = list(json.loads(D[j:k].rstrip(",")).keys())
for n in EN:
    if n not in NAMES: NAMES.append(n)
NUM = {v: int(k) for k, v in json.load(open("tools/names_ja.json", encoding="utf-8")).items()}  # 日本名 → 数字
A3 = {v: k for k, v in json.load(open("tools/iso3.json", encoding="utf-8")).items()}           # 数字 → ISO3
ISO = {n: A3[NUM[n]] for n in NAMES if n in NUM and NUM[n] in A3}

# P18 が使えない国だけ、その国の日本語版 Wikipedia の記事に載っている写真から選んだもの(ファイル名。決まり・大きさの確かめは P18 と同じ)
ALT = {
    "日本": "Kiyomizu.jpg",                                          # P18 は衛星写真。記事の「文化」の節の清水寺
    "オーストラリア": "Sydney_Opera_House_Close_up_HDR_Sydney_Australia.jpg",  # P18 は衛星写真
    "インド": "The_Golden_Temple_of_Amrithsar_7.jpg",                # 記事の「宗教」の節の黄金寺院
}

LAST = [0.0]
GAP = 2.0  # 1回ごとにあける秒
def get(url, data=None, accept="application/json", tries=8):
    for t in range(tries):
        w = GAP - (time.time() - LAST[0])
        if w > 0: time.sleep(w)
        LAST[0] = time.time()
        try:
            h = dict(UA, Accept=accept)
            rq = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None, headers=h)
            with urllib.request.urlopen(rq, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):  # 回数が多すぎるときは、言われた秒(Retry-After)より長く待つ
                ra = e.headers.get("Retry-After") or ""
                time.sleep(max(int(ra) if ra.isdigit() else 0, 10 * (t + 1)) + 1); continue
            raise
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5 * (t + 1))
    raise RuntimeError("取得失敗 " + url[:80])

def fname(u):  # http://commons.wikimedia.org/wiki/Special:FilePath/xxx → xxx(空白は _)
    return urllib.parse.unquote(u.rsplit("/", 1)[-1]).replace(" ", "_")

def wikidata():
    codes = sorted(set(ISO.values()))
    q = """SELECT ?code ?item ?img ?flag ?cimg ?vimg ?cvimg ?ja ?end WHERE { VALUES ?code {%s} ?item wdt:P298 ?code .
      OPTIONAL{?item wdt:P18 ?img} OPTIONAL{?item wdt:P41 ?flag} OPTIONAL{?item wdt:P576 ?end}
      OPTIONAL{?item wdt:P36 ?cap . ?cap wdt:P18 ?cimg} OPTIONAL{?item wdt:P8592|wdt:P3451 ?vimg}
      OPTIONAL{?item wdt:P36 ?cap2 . ?cap2 wdt:P8592|wdt:P3451 ?cvimg}
      OPTIONAL{?s schema:about ?item; schema:isPartOf <https://ja.wikipedia.org/>; schema:name ?ja} }""" % " ".join('"%s"' % c for c in codes)
    j = get("https://query.wikidata.org/sparql", {"query": q, "format": "json"}, "application/sparql-results+json")
    it = {}  # ISO3 → {Q: {img:[], flag:[], ja, end}}
    for b in j["results"]["bindings"]:
        v = lambda x: b[x]["value"] if x in b else None
        q = v("item").rsplit("/", 1)[-1]
        e = it.setdefault(v("code"), {}).setdefault(q, {"img": [], "flag": [], "cap": [], "view": [], "ja": v("ja"), "end": v("end")})
        for key, x in (("img", "img"), ("flag", "flag"), ("cap", "cimg"), ("view", "vimg"), ("view", "cvimg")):
            f = v(x)
            if f and fname(f) not in e[key]: e[key].append(fname(f))
    return it

def pick_item(k, items):
    if not items: return None
    want = {WKT.get(k, k), k}
    live = {q: e for q, e in items.items() if not e["end"]} or items
    for q, e in sorted(live.items(), key=lambda x: int(x[0][1:])):
        if e["ja"] in want: return q, e
    q = min(live, key=lambda x: int(x[1:])); return q, live[q]

def text(h):  # HTML を文字だけに
    t = re.sub(r"<[^>]+>", " ", h or ""); t = html.unescape(t)
    return re.sub(r"\s+", " ", t).strip()

def commons(files, width):  # 50件ずつ imageinfo。ファイル名(_ つき) → imageinfo
    r = {}
    files = list(dict.fromkeys(files))
    for i in range(0, len(files), 50):
        q = "|".join("File:" + f for f in files[i:i + 50])
        j = get("https://commons.wikimedia.org/w/api.php", {"action": "query", "format": "json", "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata", "iiurlwidth": str(width), "titles": q})
        qq = (j or {}).get("query") or {}
        back = {}
        for n in qq.get("normalized", []): back[n["to"]] = n["from"]
        for p in qq.get("pages", {}).values():
            ii = (p.get("imageinfo") or [None])[0]
            if not ii: continue
            nm = back.get(p["title"], p["title"]); nm = re.sub(r"^File:", "", nm).replace(" ", "_")
            r[nm] = ii; r[re.sub(r"^File:", "", p["title"]).replace(" ", "_")] = ii
    return r

FREE = re.compile(r"^(cc[ -]by(-sa)?[ -]\d(\.\d)?( [a-z]{2,3})?|cc[ -]by(-sa)?|cc0( 1\.0)?|public domain|pd|attribution|fal)$", re.I)  # Attribution・FAL(自由芸術ライセンス)も作者を出す自由な決まり
NG_NAME = re.compile(r"flag|coat[ _]of[ _]arms|emblem|seal[ _]of|\bmap\b|locator|location|orthographic|relief|topograph|globe|"
                     r"satellite|from[ _]space|landsat|modis|seawifs|\biss\d|\biss\b|blue[ _]marble|portrait|president|minister|"
                     r"montage|collage|stamps?\b|armed|convoy|army|navy|military|soldier|\bwar\b|wedding|bride|quarantine|cuarentena|construction|autobahnbau|^@|"
                     r"国旗|国章|紋章|地図|衛星", re.I)
NG_CAT = re.compile(r"\bflags?\b|coats? of arms|\bmaps?\b|locator|satellite (pictures|images|photographs)|images from space|"
                    r"photographs taken on the iss|portraits?\b|headshots|official photographs of|politicians|presidents of|"
                    r"prime ministers|monarchs|paintings|drawings|diagrams|charts|logos|postage stamps|military|soldiers|weddings|brides|"
                    r"monks|(women|men|people|children) at work|construction sites", re.I)

def lic(ii, flag=False):  # 決まりの確かめ。だめなら (None, 理由)
    m = ii.get("extmetadata") or {}
    g = lambda x: text((m.get(x) or {}).get("value", ""))
    ln = g("LicenseShortName")
    if g("NonFree").lower() in ("true", "1") or re.search(r"fair use|non-free", ln, re.I): return None, "自由な決まりでない(" + ln + ")"
    if not FREE.match(ln): return None, "決まりが分からない・対象外(" + (ln or "なし") + ")"
    pd = bool(re.match(r"public domain|pd|cc0", ln, re.I))
    a = g("Artist")
    a = re.sub(r"^(photo:\s*|this image or media was taken or created by\s+|(the )?original uploader was\s+)", "", a, flags=re.I)
    a = re.split(r"\s+\.\s|\s+\(|\s+at [a-z]+[ .]wikipedia", a, maxsplit=1, flags=re.I)[0]  # 「 . 」「 (トーク…」「 at English Wikipedia」より後は外す
    a = re.sub(r"\s+\.?$", "", a).strip()
    if re.match(r"no machine-readable author|not provided|unknown|https?://", a, re.I): a = ""  # 作者の欄が読めない・URL だけのもの
    if not a and not pd and not flag: return None, "作者が分からない(" + ln + ")"  # 国旗だけは、作者の欄が空でもファイルのページ(履歴に作者)へのリンクで出す
    if len(a) > 60: a = a[:59].rstrip() + "…"
    lu = g("LicenseUrl")
    return {"a": a, "l": ln, "lu": lu if lu.startswith("https://") or lu.startswith("http://") else "",
            "f": ii.get("descriptionurl") or "", "cr": 0 if pd else 1, "cats": g("Categories")}, ""

def thumb(ii):
    u = (ii.get("thumburl") or ii.get("url") or "").split("?")[0]
    return u if re.match(r"https://(upload|thumb)\.wikimedia\.org/", u) else ""

# Commons の作者の欄が読み取れない・長すぎる・作者でない文のときに、ファイルのページで確かめた値で上書きする(2026-12-21)
FIX = {
    "Flag_of_Liberia.svg": {"a": "Government of Liberia", "l": "Public domain", "lu": "", "cr": 0},
    "Flag_of_the_French_Southern_and_Antarctic_Lands.svg": {"a": "Académie de Grenoble", "l": "Public domain", "lu": "", "cr": 0},
    "Flag_of_Saint_Barthélemy_(local).svg": {"a": "Hoshie(紋章: Manassas)"},
    "Gitega.JPG": {"a": "Tequendamia"},
    "South_Tarawa_from_the_air.jpg": {"a": "Government of Kiribati"},
    "Amsterdam_airphoto.jpg": {"a": "gemeente Amsterdam bMA"},
}

def photo(f, ii):
    if not ii: return None, "Commons に無い"
    if ii.get("mime") not in ("image/jpeg", "image/png", "image/webp"): return None, "写真の形式でない(" + str(ii.get("mime")) + ")"
    if NG_NAME.search(f.replace("_", " ")): return None, "地図・国旗・衛星写真・人など(ファイル名)"
    w, h = ii.get("width") or 0, ii.get("height") or 0
    if w < 640 or not h: return None, "小さい"
    if w / h < 0.9: return None, "縦長"
    m, why = lic(ii)
    if not m: return None, why
    if NG_CAT.search(m["cats"].replace("|", " ")): return None, "地図・国旗・衛星写真・人など(Commons の分類)"
    u = thumb(ii)
    if not u or not m["f"]: return None, "画像の URL が無い"
    o = {"u": u, "w": ii.get("thumbwidth") or 960, "h": ii.get("thumbheight") or round(960 * h / w)}
    if "/960px-" in u: o["u2"] = u.replace("/960px-", "/500px-")  # 500px(スマホ1倍・2倍)と 960px(3倍・パソコン)
    m.pop("cats"); o.update(m); o.update(FIX.get(f, {})); return o, ""

def flag(f, ii):
    if not ii: return None, "Commons に無い"
    m, why = lic(ii, True)
    if not m: return None, why
    u = thumb(ii)
    if not u or not m["f"]: return None, "画像の URL が無い"
    m.pop("cats")
    o = {"u": u, "w": ii.get("thumbwidth") or 120, "h": ii.get("thumbheight") or 80}; o.update(m); o.update(FIX.get(f, {})); return o, ""

def main():
    dry = "--dry" in sys.argv
    wd = wikidata()
    sel, log = {}, []
    for k in NAMES:
        p = pick_item(k, wd.get(ISO.get(k), {}))
        sel[k] = p[1] if p else {"img": [], "flag": [], "cap": [], "view": []}
        if not p: log.append(f"{k}\tウィキデータに ISO3 {ISO.get(k)} の項目が無い")
    ph = commons([f for e in sel.values() for f in e["img"] + e["cap"] + e["view"]] + list(ALT.values()), 960)
    fl = commons([f for e in sel.values() for f in e["flag"]], 120)
    res = {}
    np_ = nf = 0
    for k in NAMES:
        e, r = sel[k], {}
        why = []
        for f in e["img"] + ([ALT[k]] if k in ALT else []) + e["cap"] + e["view"]:
            o, w = photo(f, ph.get(f))
            if o: r["p"] = o; break
            why.append(f"{f}: {w}")
        if "p" not in r: log.append(f"{k}\t写真なし\t" + (" / ".join(why) or "P18 なし"))
        elif why: log.append(f"{k}\t写真は {r['p']['f'].rsplit(':', 1)[-1]}\t外したもの: " + " / ".join(why))
        wf = []
        for f in e["flag"]:
            o, w = flag(f, fl.get(f))
            if o: r["g"] = o; break
            wf.append(f"{f}: {w}")
        if "g" not in r: log.append(f"{k}\t国旗なし\t" + (" / ".join(wf) or "P41 なし"))
        if r: res[k] = r
        np_ += "p" in r; nf += "g" in r
    print("\n".join(log))
    print(f"写真 {np_} / 国旗 {nf} / 国 {len(NAMES)}")
    if dry: return
    with open(OUT, "w", encoding="utf-8") as f:
        f.write('{"got":"' + datetime.date.today().isoformat() + '","src":"Wikidata P18・P41 / Wikimedia Commons","c":{\n'
                + ",\n".join(json.dumps(k, ensure_ascii=False) + ":" + json.dumps(v, ensure_ascii=False, separators=(",", ":")) for k, v in res.items())
                + "\n}}\n")

if __name__ == "__main__":
    main()
