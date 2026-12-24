# 日経平均VI と 日経平均の値動きから「この先1か月に実際にどれだけ動きそうか」を予想し、vi.json を作る。
# GitHub Actions「日経平均VIの予想」が取引時間中15分ごとと引け後に実行し、vi-data ブランチへ置く。アプリは先端技術ウォッチの画面の上に出す。
# 使い方: python3 tools/vi_har.py <出力先>
#
# 予想のしかた(VI は保険料の分だけ実際の変動より高めに出るので、過去の実際の値動きと組み合わせて補正する。候補をくらべて一番当たるものを使う):
#   予想(次の22営業日の実際の変動率) = b0 + b1×VI + b2×昨日の変動 + b3×直近1週の変動 + b4×直近1か月の変動
#   変動率はすべて年率の %(日々の対数収益率の2乗の平均 × 252 の平方根)。b は過去の全期間で最小二乗法。
#   検証: 22営業日ごとに「その日までに答えが出ている分」で決めなおすウォークフォワード。候補(HAR・対数HAR・加重・比例・VIそのまま)の誤差をくらべる。
#
# 日経の CSV は日経の著作物で転載できないので、公開する vi.json には元の時系列を入れない(計算結果と今の値・出典だけ)。
import csv, io, json, math, re, sys, html, datetime, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (compatible; data-fetch-tools)"}
BASE = "https://indexes.nikkei.co.jp/nkave"
JST = datetime.timezone(datetime.timedelta(hours=9))
H = 22  # 予想する期間(営業日)


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def series(name):
    """ヒストリカルCSV → {日付: 終値}"""
    raw = get(f"{BASE}/historical/{name}")
    for enc in ("cp932", "utf-8-sig", "utf-8"):
        try:
            t = raw.decode(enc); break
        except UnicodeDecodeError:
            continue
    out = {}
    for row in csv.reader(io.StringIO(t)):
        if len(row) < 2 or not re.match(r"^\d{4}/\d{2}/\d{2}$", row[0].strip()): continue
        try: out[row[0].strip().replace("/", "-")] = float(row[1].replace(",", ""))
        except ValueError: pass
    return out


def live(idx):
    """プロフィルのページから 今の値・日時 を読む(読めなければ None)"""
    try:
        t = get(f"{BASE}/index/profile?idx={idx}").decode("utf-8", "replace")
    except Exception as e:
        print(idx, "ページを読めませんでした", e); return None
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"\s+", " ", t)
    m = re.search(r"([\d,]+\.\d+)\s*(?:[^\d\s]{0,6}\s*)?([+\-−]?[\d.]+)\s*%\s*(?:[^\d\s]{0,6}\s*)?([+\-−]?[\d,.]+)\s*(\d{4})\.(\d{2})\.(\d{2})\s*\(\s*(?:(\d{1,2}):(\d{2})|[^)]{0,12})\s*\)", t)
    if not m:
        k = re.search(r"\d{4}\.\d{2}\.\d{2}", t)
        print(idx, "値の場所が見つかりません:", t[max(0, k.start() - 90):k.end() + 10] if k else t[:100]); return None
    v = float(m.group(1).replace(",", ""))
    # 引けたあとは時刻の代わりに「*大引」などと出る → 15:30 とする
    hh, mm = (int(m.group(7)), int(m.group(8))) if m.group(7) else (15, 30)
    d = datetime.datetime(int(m.group(4)), int(m.group(5)), int(m.group(6)), hh, mm, tzinfo=JST)
    return {"v": v, "t": d.isoformat(timespec="minutes")}


def solve(A, b):
    n = len(b); M = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[p][c]) < 1e-12: raise ValueError("特異")
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [M[r][k] - f * M[c][k] for k in range(n + 1)]
    return [M[i][n] / M[i][i] for i in range(n)]


def ols(X, y):
    k = len(X[0])
    A = [[sum(x[i] * x[j] for x in X) for j in range(k)] for i in range(k)]
    b = [sum(x[i] * yy for x, yy in zip(X, y)) for i in range(k)]
    return solve(A, b)


def dot(b, x): return sum(p * q for p, q in zip(b, x))
def vol(rs): return 100 * math.sqrt(252 * sum(r * r for r in rs) / len(rs))
def rmse(e): return math.sqrt(sum(x * x for x in e) / len(e))


def feats(r, vi, i):
    """i 日目の終わりに分かること → [1, VI, 昨日, 1週, 1か月]"""
    return [1.0, vi, vol(r[i:i + 1]), vol(r[i - 4:i + 1]), vol(r[i - 21:i + 1])]


def main(out):
    p = series("nikkei_stock_average_daily_jp.csv")
    v = series("nikkei_stock_average_vi_daily_jp.csv")
    days = sorted(d for d in p if d in v)
    if len(days) < 300: sys.exit(f"データが少なすぎます({len(days)}日)")
    P = [p[d] for d in days]; V = [v[d] for d in days]
    r = [0.0] + [math.log(P[i] / P[i - 1]) for i in range(1, len(P))]
    rows = [(i, feats(r, V[i], i), vol(r[i + 1:i + 1 + H])) for i in range(22, len(days) - H)]
    X = [x for _, x, _ in rows]; Y = [y for _, _, y in rows]

    # 予想のしかたの候補。毎日の運用と同じく「その日までに答えが出ている分だけで決めなおす」検証(ウォークフォワード)で、
    # いちばん誤差が小さいものを使う(VI をそのまま使うほうが良ければ、正直にそれを出す)
    lg = lambda x: [1.0, math.log(x[1]), math.log(x[2] + 1), math.log(x[3]), math.log(x[4])]
    M = {
        "har": ("HAR回帰(VI+前日・1週・1か月の変動)", lambda X, Y: ols(X, Y), lambda b, x: dot(b, x)),
        "loghar": ("対数HAR回帰", lambda X, Y: ols([lg(x) for x in X], [math.log(y) for y in Y]), lambda b, x: math.exp(dot(b, lg(x)))),
        "mix": ("VIと直近1か月の変動の加重", lambda X, Y: ols([[x[1], x[4]] for x in X], Y), lambda b, x: b[0] * x[1] + b[1] * x[4]),
        "scale": ("VIの比例縮小", lambda X, Y: ols([[x[1]] for x in X], Y), lambda b, x: b[0] * x[1]),
        "vi": ("VIそのまま", lambda X, Y: [], lambda b, x: x[1]),
    }
    st = 250; wf = {k: [] for k in M}; cur = {}
    for t in range(st, len(rows)):
        if (t - st) % 22 == 0:
            k_ = t - H  # 答えが出ている行だけ
            cur = {k: f[1](X[:k_], Y[:k_]) for k, f in M.items()}
        for k, f in M.items():
            wf[k].append(Y[t] - f[2](cur[k], X[t]))
    score = {k: round(rmse(e), 2) for k, e in wf.items()}
    best = min(score, key=score.get)
    b = M[best][1](X, Y); pred = lambda x: M[best][2](b, x)
    my = sum(Y) / len(Y)
    r2 = 1 - sum((y - pred(x)) ** 2 for x, y in zip(X, Y)) / sum((y - my) ** 2 for y in Y)
    oos = {"n": len(rows) - st, "from": days[rows[st][0]], "score": score}
    # 直近1年(250営業日)だけの誤差も出す
    oos["recent"] = {k: round(rmse(e[-250:]), 2) for k, e in wf.items()}

    # 今: ライブの値があり、CSV の最後の日より新しければ今日の分として足す
    lv, ln = live("nk225vi"), live("nk225")
    rr, VV, last, mode = r[:], V[-1], days[-1], "close"
    if lv and ln and abs(lv["v"] / V[-1] - 1) < 0.8 and abs(ln["v"] / P[-1] - 1) < 0.2:
        ld = lv["t"][:10]
        if ld > days[-1] and ln["t"][:10] == ld:
            rr.append(math.log(ln["v"] / P[-1])); VV = lv["v"]
            # 15:30 より前なら取引中の値、あとならその日の終値(CSV に入る前)
            mode, last = ("live", lv["t"]) if ln["t"][11:16] < "15:30" else ("close", ld)
        elif ld == days[-1]:
            VV = lv["v"]
    xi = feats(rr, VV, len(rr) - 1)
    fc = pred(xi)
    now = {"mode": mode, "at": last, "vi": round(VV, 2), "fc": round(fc, 2), "prem": round(VV - fc, 2),
           "rv_m": round(xi[4], 2), "rv_w": round(xi[3], 2), "move": round(fc / math.sqrt(12), 2)}
    if ln: now["n225"] = ln["v"]; now["n225_at"] = ln["t"]
    else: now["n225"] = P[-1]

    # 直近60営業日の「予想」と、答えが出ている日は「実際」(元の VI・株価の時系列は入れない)
    hist = []
    for i in range(max(22, len(days) - 60), len(days)):
        h = {"d": days[i], "fc": round(pred(feats(r, V[i], i)), 2)}
        if i + H < len(days): h["rv"] = round(vol(r[i + 1:i + 1 + H]), 2)
        hist.append(h)

    j = {"updated": datetime.datetime.now(JST).isoformat(timespec="minutes"),
         "now": now,
         "model": {"kind": best, "name": M[best][0], "b": [round(x, 4) for x in b], "n": len(rows), "from": days[rows[0][0]], "to": days[rows[-1][0]],
                   "r2": round(r2, 3), "oos": oos, "h": H},
         "hist": hist,
         "src": "日経平均プロフィル(日本経済新聞社)の日経平均株価・日経平均ボラティリティー・インデックスから計算"}
    json.dump(j, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(json.dumps({k: j[k] for k in ("now", "model")}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
