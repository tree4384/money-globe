# UN Comtrade 公開プレビューAPI(キー不要)から貿易データを取る。GitHub Actions で動かす。
# A: 全報告国の 世界全体への輸出・世界全体からの輸入(年ごと)  B: 主要16か国の相手国別の輸出(年ごと)
import json, os, sys, time, urllib.request, urllib.error
os.makedirs("out", exist_ok=True); json.dump([], open("out/totals.json", "w")); json.dump([], open("out/pairs.json", "w"))
Y0, Y1 = int(os.environ.get("Y0", "2000")), int(os.environ.get("Y1", "2026"))
REP = [156,842,276,392,528,410,484,124,826,699,380,251,702,36,76,344]
PART = "0,156,344,392,410,490,702,704,699,36,842,124,484,76,276,251,826,528,380,784"
BASE = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"
os.makedirs("out", exist_ok=True)
def get(q):
    url = BASE + "?" + q
    for i in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "data-fetch-tools"}), timeout=90)
            return json.loads(r.read())
        except urllib.error.HTTPError as e:
            print("HTTP", e.code, q, flush=True)
            if e.code == 403 and i >= 1: raise SystemExit(0)  # 断られたら、そこまでの分を保存して終わる
            time.sleep(20 * (i + 1))
        except Exception as e:
            print("ERR", e, q, file=sys.stderr); time.sleep(8 * (i + 1))
    return None
def keep(d):
    return [{k: r.get(k) for k in ("refYear","reporterCode","reporterISO","reporterDesc","flowCode","partnerCode","primaryValue","isAggregate")} for r in (d or {}).get("data", [])]
# 1件取るごとに保存する(途中で止まっても、そこまでの分が残る)
PY1 = int(os.environ.get("PY1", str(Y1)))  # 相手国別はこの年まで(2015年以降は手元にある)
tot, pair = [], []
for y in range(Y0, Y1 + 1):
    for fl in ("X", "M"):
        d = get(f"period={y}&cmdCode=TOTAL&flowCode={fl}&partnerCode=0&partner2Code=0&customsCode=C00&motCode=0")
        rs = keep(d); tot += rs; print(y, fl, "tot", len(rs), flush=True); json.dump(tot, open("out/totals.json", "w")); time.sleep(4)
for y in range(Y0, PY1 + 1):
    for r in REP:
        d = get(f"period={y}&reporterCode={r}&cmdCode=TOTAL&flowCode=X&partner2Code=0&customsCode=C00&motCode=0&partnerCode={PART}")
        rs = keep(d); pair += rs; print(y, r, "pair", len(rs), flush=True); json.dump(pair, open("out/pairs.json", "w")); time.sleep(4)
