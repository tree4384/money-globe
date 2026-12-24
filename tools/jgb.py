# 財務省「国債金利情報」(英語版CSV)から 2年・10年の利回りを取り、jgb.json に書く
import csv, io, json, urllib.request
BASE = "https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/"
def rows(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 data-fetch-tools"})
    t = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    out = []
    for r in csv.reader(io.StringIO(t)):
        if len(r) > 10 and r[0][:4].isdigit() and "/" in r[0]:
            try: out.append((r[0], float(r[2]), float(r[10])))
            except ValueError: pass
    return out
data = rows(BASE + "jgbcme.csv")
if len(data) < 2:  # 月初めは前月分も見る
    data = rows(BASE + "historical/jgbcme_all.csv")[-5:] + data
data = sorted(set(data), key=lambda r: tuple(int(x) for x in r[0].split("/")))  # 日付の数字で並べる(文字のままだと 12/9 が 12/17 より後になる)
(d1, a2, a10), (d0, b2, b10) = data[-1], data[-2]
json.dump({"date": d1, "prev": d0, "y2": a2, "y10": a10, "p2": b2, "p10": b10,
           "src": "財務省 国債金利情報", "url": "https://www.mof.go.jp/jgbs/reference/interest_rate/index.htm"},
          open("jgb.json", "w"), ensure_ascii=False)
print(d1, a2, a10)
