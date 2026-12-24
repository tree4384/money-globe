# 世界銀行 API(キー不要)から、各国の対内直接投資(純流入、国際収支ベース、米ドル)を2000年から取る → out/fdi.json
# 一度に全部だと 502 になるので、1ページ1000件ずつ取る
import json, os, time, urllib.request
os.makedirs("out", exist_ok=True)
BASE = "https://api.worldbank.org/v2/country/all/indicator/BX.KLT.DINV.CD.WD?date=2000:2030&format=json&per_page=1000&page="
def get(page):
    for i in range(6):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(BASE + str(page), headers={"User-Agent": "data-fetch-tools"}), timeout=90).read())
        except Exception as e:
            print("ERR", page, e, flush=True); time.sleep(10 * (i + 1))
    raise SystemExit(1)
first = get(1); pages = first[0]["pages"]; rows = []
for p in range(1, pages + 1):
    d = first if p == 1 else get(p)
    rows += [{"iso3": r["countryiso3code"], "year": int(r["date"]), "v": r["value"]} for r in d[1] if r.get("value") is not None and r.get("countryiso3code")]
    print("page", p, "/", pages, flush=True); time.sleep(1)
json.dump(rows, open("out/fdi.json", "w")); print("fdi rows", len(rows), "last year", max(r["year"] for r in rows))
