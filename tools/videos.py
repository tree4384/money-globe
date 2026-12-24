#!/usr/bin/env python3
"""映像のページ(videos.json)に NHK の新しい回を足す。毎日 GitHub Actions で動く(.github/workflows/videos.yml)。
NHK ONE の公開データ(api.web.nhk の番組の回の一覧)から、まだ入っていない回を足す。
放送前の回は nx:1(「次回」)として先に入れ、放送が済んだら nx を外す。回の番号は今の最大の番号の次。
画像は NHK のサイトの画像の名前(eyecatch・eyecatchList)だけを持つ。取れなかったときは今の videos.json をそのまま残す。
使い方: python3 tools/videos.py videos.json
"""
import json, re, sys, time, urllib.request, datetime

SERIES = {  # videos.json の番組名 → NHK ONE の番組ID
    "映像の世紀バタフライエフェクト": ("9N81M92LXV", "https://www.web.nhk/tv/an/butterfly/pl/series-tep-9N81M92LXV/ep/"),
    "新プロジェクトX〜挑戦者たち〜": ("P1124VMJ6R", "https://www.web.nhk/tv/pl/series-tep-P1124VMJ6R/ep/"),
    # 朝ドラ(連続テレビ小説)は回の名前の頭の「(65)」が回の番号。番号の無い回は土曜の1週間ダイジェスト。
    # 次の朝ドラ(2027年度前期「巡るスワン」、2027年3月末から)が始まったら、ここと videos.json に足す(g:"asa")。
    "連続テレビ小説「ブラッサム」": ("R769G71XJ6", "https://www.web.nhk/tv/an/blossom/pl/series-tep-R769G71XJ6/ep/"),
}
JST = datetime.timezone(datetime.timedelta(hours=9))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "data-fetch-tools/1.0"})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            print("retry", url, e)
            time.sleep(5 * (i + 1))
    raise RuntimeError("取れませんでした: " + url)


def img_name(o, eid):
    o = o or {}
    for size in ("small", "medium", "main"):
        u = (o.get(size) or {}).get("url") or ""
        m = re.match(r"https://imgu\.web\.nhk/static/assets/images/tvepisode/te/([^/]+)/([^/]+)$", u)
        if m and m.group(1) == eid:
            return m.group(2)
    return ""


def episodes(sid):
    url, out, n = f"https://api.web.nhk/r8/l/tvepisode/pl/series-tep-{sid}.json", [], 0
    while url and n < 60:
        n += 1
        d = get(url)
        out += d.get("result") or []
        url = d.get("nextUrl")
        time.sleep(0.3)
    return out


def main(path):
    v = json.load(open(path, encoding="utf-8"))
    now = datetime.datetime.now(JST)
    changed = 0
    for se in v["s"]:
        if se["n"] not in SERIES:
            continue
        sid, base = SERIES[se["n"]]
        try:
            api = episodes(sid)
        except Exception as e:  # noqa: BLE001
            print("skip", se["n"], e)
            continue
        have = {}
        for e in se["ep"]:
            m = re.search(r"/ep/([A-Za-z0-9]+)$", e.get("u", ""))
            if m:
                have[m.group(1)] = e
        nums = [int(e["no"]) for e in se["ep"] if str(e.get("no", "")).isdigit()]
        nxt = max(nums) + 1 if nums else 1
        latest = max((e.get("d", "") for e in se["ep"] if not e.get("nx")), default="")
        new = []
        asa = se.get("g") == "asa"
        byno = {e["no"]: e for e in se["ep"] if asa and e.get("no")}  # 朝ドラは同じ回が別の id で2件来ることがある(BS と総合)
        seen = set()
        for x in api:
            eid, rel = x.get("id"), (x.get("releasedEvent") or {}).get("startDate") or ""
            if not eid or not rel:
                continue
            try:
                t = datetime.datetime.fromisoformat(rel)
            except ValueError:
                continue
            d = t.astimezone(JST).strftime("%Y-%m-%d")
            i = img_name(x.get("eyecatch"), eid)
            p = [f for f in (img_name(o, eid) for o in x.get("eyecatchList") or []) if f]
            seen.add(eid)
            if eid in have:  # 入っている回: 写真の名前を今のものに合わせ、「次回」の印を外すだけ(題名・番号は変えない)
                e = have[eid]
                if e.get("nx") and e.get("d") != d:  # 放送予定の日がずれたら合わせる
                    e["d"] = d; changed += 1
                if e.get("nx") and t <= now:
                    e.pop("nx", None); e["d"] = d; changed += 1
                # 写真は、NHK が差しかえると前の名前では読めなくなる(返事が来ない)。いつも今の名前に合わせる
                if i and e.get("i") != i:
                    e["i"] = i; changed += 1
                if p and e.get("p") != p:
                    e["p"] = p; changed += 1
                continue
            if d < latest:  # 古い回(再放送の一覧のずれなど)は足さない
                continue
            nm = (x.get("name") or "").strip()
            m = re.match(r"^\((\d+)\)\s*(.*)$", nm)
            no = None
            if se.get("g") == "asa":
                if m:
                    no, nm = m.group(1), m.group(2)
                elif "ダイジェスト" not in nm and "週" in nm:
                    nm = "1週間ダイジェスト " + nm
            ep = {"t": nm, "d": d, "u": base + eid}
            if not ep["t"]:
                continue
            if no:
                ep = {"no": no, **ep}
                old = byno.get(no)
                if old is not None:  # 同じ番号の回がもうある: 画像のある方だけ入れかえ、無ければ足さない
                    if i and not old.get("i"):
                        old.clear(); old.update(ep)
                        if p: old["p"] = p
                        old["i"] = i
                        if t > now: old["nx"] = 1
                        changed += 1
                    continue
                byno[no] = ep
            if i: ep["i"] = i
            if p: ep["p"] = p
            if t > now: ep["nx"] = 1
            new.append((t, ep))
        # NHK の一覧から消えた放送予定の回は外す(id の付け替え・放送の取りやめ)。一覧が取れたときだけ
        if api:
            gone = [e for e in se["ep"] if e.get("nx") and (re.search(r"/ep/([A-Za-z0-9]+)$", e.get("u", "")) or [None, None])[1] not in seen]
            for e in gone:
                se["ep"].remove(e); changed += 1
                print("drop", se["n"], e.get("no", "-"), e.get("t"), e.get("d"))
        for t, ep in sorted(new, key=lambda z: z[0]):
            if se.get("g") != "asa":  # 朝ドラは名前の番号を使い、ダイジェストには番号を付けない
                ep = {"no": str(nxt), **ep}; nxt += 1
            se["ep"].append(ep); changed += 1
            print("add", se["n"], ep.get("no", "-"), ep["t"], ep["d"], "次回" if ep.get("nx") else "")
        se["ep"].sort(key=lambda e: (e.get("d", ""), int(e["no"]) if str(e.get("no", "")).isdigit() else 0), reverse=True)
    if changed:
        v["note"] = re.sub(r"\d{4}年\d{1,2}月\d{1,2}日 確認", now.strftime("%Y年") + str(now.month) + "月" + str(now.day) + "日 確認", v["note"])
        json.dump(v, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("changed", changed)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "videos.json")
