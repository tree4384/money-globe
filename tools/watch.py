# 自動チェック(.github/workflows/watch.yml が毎日 日本時間 7:23・14:23 に動かす)
# 公開ページ(GitHub Pages)と main のファイルを読み、データの更新が止まっていないかを見る。
# 異常があったときだけ、要望の受け取り口(index.html の <script id="ds-yb"> の YB_URL)へ1回だけ送る
# (持ち主の Gmail に「【アプリへの要望】お金の流れ」として届く)。異常が無ければ何も送らない。
# 送れなかったときは終了コード 1(ワークフローが失敗になり、GitHub からも失敗のメールが行く)。
#
# 使い方: python3 -I tools/watch.py        … 調べて、異常があれば送る
#         python3 -I tools/watch.py --dry  … 調べて、送る文を表示するだけ(送らない)
import datetime, functools, json, os, re, sys, time, urllib.error, urllib.request

REPO = "tree4384/money-globe"
PAGES = "https://tree4384.github.io/money-globe/"
RAW = "https://raw.githubusercontent.com/" + REPO + "/main/"
API = "https://api.github.com/repos/" + REPO + "/"
JST = datetime.timezone(datetime.timedelta(hours=9))
NOW = datetime.datetime.now(JST)
UA = "data-fetch-tools"
H30 = 30  # 毎日更新されるもののしきい値(時間)。GitHub の予定実行の遅れ・1回の抜けを見込んで甘めにする


def get(url, tries=3, timeout=40, headers=None):
    """(状態コード, 中身の文字列)。つながらないときは (0, 理由)。一時的な失敗は少し待って読み直す。"""
    h = {"User-Agent": UA, "Cache-Control": "no-cache"}
    h.update(headers or {})
    last = (0, "")
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            last = (e.code, "HTTP %d" % e.code)
            if e.code in (404, 410): return last
        except Exception as e:
            last = (0, type(e).__name__)
        time.sleep(3 + 5 * k)
    return last


def get_json(url, **kw):
    st, t = get(url, **kw)
    if st != 200: return None, (t or "HTTP %d" % st)
    try: return json.loads(t), ""
    except ValueError: return None, "形が壊れています"


def api(path):
    h = {"Accept": "application/vnd.github+json"}
    tok = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if tok: h["Authorization"] = "Bearer " + tok
    d, _ = get_json(API + path, headers=h)
    return d


def when(s):
    """ISO の日時 → JST の datetime(読めなければ None)"""
    try:
        t = datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        if t.tzinfo is None: t = t.replace(tzinfo=JST)
        return t.astimezone(JST)
    except (ValueError, TypeError):
        return None


def ago(t):
    h = (NOW - t).total_seconds() / 3600
    if h < 48: return "%d時間前" % max(0, round(h))
    return "%d日前" % int(h // 24)


def md(t):
    return "%d/%d" % (t.month, t.day)


# ---- 日本の祝日(国債金利の「営業日」を数えるため。2007年以降の祝日法。春分・秋分は1980〜2099年の近似式) ----
def nth_monday(y, m, n):
    d = datetime.date(y, m, 1)
    return d + datetime.timedelta(days=(7 - d.weekday()) % 7 + 7 * (n - 1))


def jp_holidays(y):
    f = lambda m, d: datetime.date(y, m, d)
    k = (y - 1980) // 4
    hs = {f(1, 1), nth_monday(y, 1, 2), f(2, 11), f(2, 23), f(3, int(20.8431 + 0.242194 * (y - 1980) - k)),
          f(4, 29), f(5, 3), f(5, 4), f(5, 5), nth_monday(y, 7, 3), f(8, 11), nth_monday(y, 9, 3),
          f(9, int(23.2488 + 0.242194 * (y - 1980) - k)), nth_monday(y, 10, 2), f(11, 3), f(11, 23)}
    for d in sorted(hs):  # 振替休日(日曜の祝日のあと、最初の祝日でない日)
        if d.weekday() == 6:
            x = d + datetime.timedelta(days=1)
            while x in hs: x += datetime.timedelta(days=1)
            hs.add(x)
    for d in sorted(hs):  # 国民の休日(祝日にはさまれた日)
        x = d + datetime.timedelta(days=2)
        if x in hs and (d + datetime.timedelta(days=1)).weekday() != 6: hs.add(d + datetime.timedelta(days=1))
    return hs


def bizday(d):
    """国債の取引がある日(土日・祝日・12/31〜1/3 を除く)"""
    if d.weekday() >= 5: return False
    if (d.month, d.day) in ((12, 31), (1, 1), (1, 2), (1, 3)): return False
    return d not in jp_holidays(d.year)


# ---- ファイルを読む(公開ページと main の両方) ----
def both(name):
    """{"pages": (データ, 理由), "main": (データ, 理由)}"""
    return {"pages": get_json(PAGES + name), "main": get_json(RAW + name)}


def judge(name, label, mark, limit, what, problems, newer=None):
    """mark(データ) → JST の時刻。main と公開ページの両方を見て、古ければ problems に足す。
    newer() があれば、ファイルの印が古いときに GitHub の記録(最後のコミット・更新の実行)で確かめ直す。"""
    r = both(name)
    t = {}
    for k, (d, why) in r.items():
        if d is not None:
            try: t[k] = mark(d)
            except Exception: t[k] = None
    if not t:
        problems.append("%s(%s)を公開ページからも main からも読めませんでした(%s)" % (name, label, r["main"][1] or r["pages"][1]))
        return
    tm = t.get("main") or t.get("pages")
    if tm is None:
        problems.append("%s(%s)の%sが読めませんでした(形が変わったかもしれません)" % (name, label, what))
        return
    if NOW - tm > limit:
        alt = newer() if newer else None
        if alt is not None and NOW - alt <= limit:
            tm = alt  # 中身は変わっていないが、更新の処理は動いている(変わったときだけ書くファイル)
        else:
            extra = "" if alt is not None or not newer else "(GitHub の記録も読めませんでした)"
            problems.append("%s(%s)の%sが%s(%s)のままです%s" % (name, label, what, ago(tm), md(tm), extra))
            return
    tp = t.get("pages")
    if "pages" not in t:
        problems.append("公開ページの %s が読めませんでした(%s)" % (name, r["pages"][1]))
    elif tp is not None and t.get("main") and NOW - tp > limit and tp < t["main"]:
        problems.append("%s は main では新しいのに、公開ページは%sのままです(GitHub Pages の反映を確認してください)" % (name, ago(tp)))


@functools.lru_cache(maxsize=None)
def gh_fresh(path, wf):
    """そのファイルの最後のコミットと、そのワークフローでデータを取れた最後の実行の、新しいほう(JST)。どちらも読めなければ None。
    データを取る所で失敗しても実行は成功になる(失敗のメールを出さないため)ので、「取れました」の段まで進んだ実行だけを数える。"""
    ts = []
    c = api("commits?sha=main&per_page=1&path=" + path)
    if isinstance(c, list) and c:
        ts.append(when(c[0].get("commit", {}).get("committer", {}).get("date")))
    w = api("actions/workflows/%s/runs?status=success&per_page=8" % wf)
    for r in (w.get("workflow_runs") if isinstance(w, dict) else None) or []:
        j = api("actions/runs/%s/jobs" % r.get("id"))
        st = {s.get("name"): s.get("conclusion") for x in (j.get("jobs") if isinstance(j, dict) else None) or [] for s in x.get("steps") or []}
        if st.get("取れました", "success") == "success":  # この段が無い前の実行は、成功=取れた
            ts.append(when(r.get("updated_at")))
            break
    ts = [x for x in ts if x]
    return max(ts) if ts else None


def check():
    P = []
    lim = datetime.timedelta(hours=H30)

    st, _ = get(PAGES)
    if st != 200: P.append("公開ページ(index.html)が開けません(%s)" % ("HTTP %d" % st if st else "つながりません"))

    # 先端技術(毎朝の予定タスク A が checked を入れる)
    judge("news.json", "先端技術", lambda d: when(d["checked"]["at"]), lim, "最終チェック", P)
    # 政策金利: updated は値が変わったときだけ書かれる(据え置きの日は変わらない)。
    # 毎朝の予定タスクが動いているかは news.json の checked で見るので、ここは「ずっと変わっていない」ときだけ念のため。
    judge("policy.json", "政策金利", lambda d: when(d["updated"]), datetime.timedelta(days=35), "最後の更新", P)
    # 今週のAI・ガジェット(月曜の予定タスク C)
    judge("weekly.json", "AI・ガジェット", lambda d: datetime.datetime.combine(
        datetime.date.fromisoformat(max(w["date"] for w in d["weeks"])), datetime.time(5, 45), JST),
        datetime.timedelta(days=8), "いちばん新しい週", P)
    # 実況・映像: ファイルの中に更新の印が無いので、GitHub の記録(コミット・更新の実行)で見る
    judge("jikkyo.json", "映像(YouTube)", lambda d: gh_fresh("jikkyo.json", "jikkyo.yml"), lim, "最後の更新", P)
    judge("videos.json", "プレミア(NHK)", lambda d: gh_fresh("videos.json", "videos.yml"), lim, "最後の更新", P)
    # 渡航の危険レベル: got(日付)は中身が変わったときだけ書かれるので、古ければ更新の実行の記録で確かめ直す
    judge("risk.json", "渡航の危険レベル", lambda d: datetime.datetime.combine(
        datetime.date.fromisoformat(d["got"]), datetime.time(23, 59), JST), lim, "確認日",
        P, newer=lambda: gh_fresh("risk.json", "risk.yml"))

    # 国の基本データ: 週に1回ほどしか変わらない。取れた実行が4日無ければ知らせる(政策金利の BIS だけが止まっているときは、前の値で続けるので数えない)
    g = gh_fresh("stats.js", "stats.yml")
    if g is not None and NOW - g > datetime.timedelta(days=4): P.append("stats.js(国の基本データ)が%s(%s)から取れていません" % (ago(g), md(g)))

    # 国債金利: 前営業日の値。取引のある日のあいだに2営業日以上ぬけていたら知らせる
    r = both("jgb.json")
    d = r["main"][0] or r["pages"][0]
    if d is None:
        P.append("jgb.json(国債金利)を公開ページからも main からも読めませんでした(%s)" % r["main"][1])
    else:
        try:
            jd = datetime.date(*map(int, d["date"].split("/")))
            today = NOW.date()
            miss = [jd + datetime.timedelta(days=i) for i in range(1, (today - jd).days)]
            miss = [x for x in miss if bizday(x)]
            if bizday(today) and (today - jd).days > 4 and len(miss) >= 2:
                P.append("jgb.json(国債金利)が%sの値のままです(そのあと取引のあった日が%d日あります)" % (md(jd), len(miss)))
        except Exception:
            P.append("jgb.json(国債金利)の日付が読めませんでした")
        if r["pages"][0] is None: P.append("公開ページの jgb.json が読めませんでした(%s)" % r["pages"][1])

    # ニュースの見出し(news.js の HL_LIVE の Google Apps Script)
    st, js = get(RAW + "news.js")
    if st != 200: st, js = get(PAGES + "news.js")
    m = re.search(r'const HL_LIVE\s*=\s*"(https://script\.google\.com/[^"]+)"', js or "")
    if not m:
        P.append("news.js からニュースの見出しの送り先(HL_LIVE)が読めませんでした")
    else:
        h, why = get_json(m.group(1), timeout=90)
        n = sum(len(v) for v in (h or {}).get("cats", {}).values() if isinstance(v, list)) if isinstance(h, dict) else 0
        if not (isinstance(h, dict) and h.get("ok") is True and n > 0):
            P.append("ニュースの見出し(Google Apps Script)が見出しを返しません(%s)" % (why or "ok=%s・見出し%d件" % (h.get("ok") if isinstance(h, dict) else "?", n)))

    # 毎朝の予定タスクの手順
    st, _ = get(RAW + "tools/ROUTINE.md")
    if st != 200: P.append("毎朝の予定タスクの手順 tools/ROUTINE.md が main にありません(%s)" % ("HTTP %d" % st if st else "つながりません"))
    return P


def send_info():
    """(送り先 URL, アプリの版)。どちらも main のファイルから読む(URL を二重に書かない)。"""
    st, html = get(RAW + "index.html")
    if st != 200: st, html = get(PAGES + "index.html")
    m = re.search(r'<script id="ds-yb">.*?</script>', html or "", re.S)
    u = m and re.search(r"YB_URL='(https://script\.google\.com/[^']+)'", m.group(0))
    st, sw = get(RAW + "sw.js")
    if st != 200: st, sw = get(PAGES + "sw.js")
    v = re.search(r'const CACHE\s*=\s*"([^"]+)"', sw or "")
    return (u.group(1) if u else None), (v.group(1) if v else "")


def main():
    dry = "--dry" in sys.argv[1:]
    P = check()
    print("時刻:", NOW.strftime("%Y-%m-%d %H:%M JST"))
    if not P:
        print("異常なし(何も送りません)")
        return 0
    s = os.environ.get("GITHUB_SERVER_URL"); rp = os.environ.get("GITHUB_REPOSITORY"); rid = os.environ.get("GITHUB_RUN_ID")
    link = "%s/%s/actions/runs/%s" % (s, rp, rid) if s and rp and rid else "(手元で実行)"
    msg = "【自動チェック】\n" + "\n".join("- " + p for p in P) + "\n確認: " + link
    url, ver = send_info()
    body = {"app": "お金の流れ", "msg": msg[:3000], "name": "自動チェック", "ver": ver, "ua": "github-actions", "hp": ""}
    print("送る文:\n" + msg)
    print("版:", ver or "(読めず)", "/ 送り先:", "読めました" if url else "読めませんでした")
    if dry:
        print("--dry なので送りません")
        return 0
    if not url:
        print("送り先(ds-yb の YB_URL)が読めないので送れません", file=sys.stderr)
        return 1
    req = urllib.request.Request(url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "text/plain;charset=utf-8", "User-Agent": UA})
    try:  # 送るのは1回だけ(受け取り側に1時間の上限があるため、失敗しても送り直さない)
        with urllib.request.urlopen(req, timeout=90) as r:
            res = json.loads(r.read().decode("utf-8", "replace") or "{}")
    except Exception as e:
        print("送れませんでした:", e, file=sys.stderr)
        return 1
    if res.get("ok") is not True:
        print("受け取り側に断られました:", res, file=sys.stderr)
        return 1
    print("送りました")
    return 0


if __name__ == "__main__":
    sys.exit(main())
