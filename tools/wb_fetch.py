# 世界銀行 API(キー不要)から、各国の対内直接投資(純流入、国際収支ベース、米ドル)を2000年から取る → out/fdi.json
import json, os, time, urllib.request
os.makedirs("out", exist_ok=True)
URL = "https://api.worldbank.org/v2/country/all/indicator/BX.KLT.DINV.CD.WD?date=2000:2030&format=json&per_page=20000"
for i in range(5):
    try:
        d = json.loads(urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "money-globe"}), timeout=120).read())
        rows = [{"iso3": r["countryiso3code"], "year": int(r["date"]), "v": r["value"]} for r in d[1] if r.get("value") is not None and r.get("countryiso3code")]
        json.dump(rows, open("out/fdi.json", "w")); print("fdi rows", len(rows), "last year", max(r["year"] for r in rows)); break
    except Exception as e:
        print("ERR", e, flush=True); time.sleep(20 * (i + 1))
