# 国連 UN Comtrade 公開プレビューAPI(キー不要)から、主要16か国それぞれの
# 「全部の相手国への輸出(X)」と「全部の相手国からの輸入(M)」を年ごとに取る。
# partners_build.py がこれを裏返して、主要16か国以外の国の線(partners.json)を作る。
# 途中で止まっても続きから取れる(1件取るごとに保存し、もう取ったものは飛ばす)。
# 使い方: python3 tools/partners_fetch.py <生データを置くフォルダ>   (Y0・Y1 で年をしぼれる)
import json, os, sys, time, random, urllib.request, urllib.error
OUT = sys.argv[1] if len(sys.argv) > 1 else "partners_raw"
Y0, Y1 = int(os.environ.get("Y0", "2000")), int(os.environ.get("Y1", "2025"))
REP = [156, 842, 276, 392, 528, 410, 484, 124, 826, 699, 380, 251, 702, 36, 76, 344]
BASE = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"
UA = "money-globe-tools/1.0 (https://github.com/tree4384/money-globe)"
os.makedirs(OUT, exist_ok=True)
DONE = os.path.join(OUT, "done.json")  # 取り終えた「年-国-向き」(データが無かったものも入れる)
done = json.load(open(DONE)) if os.path.exists(DONE) else {}

def get(q):
    url = BASE + "?" + q
    for i in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90)
            return json.loads(r.read())
        except urllib.error.HTTPError as e:
            print("HTTP", e.code, q, flush=True)
            if e.code == 403 and i >= 1: raise SystemExit("403 が続いたので止める(続きは、もう一度動かせば取れる)")
            time.sleep(20 * (i + 1))
        except Exception as e:
            print("ERR", e, q, file=sys.stderr, flush=True); time.sleep(8 * (i + 1))
    return None

KEEP = ("refYear", "reporterCode", "flowCode", "partnerCode", "primaryValue", "isAggregate")
n = 0
for y in range(Y1, Y0 - 1, -1):  # 新しい年から
    for r in REP:
        for fl in ("X", "M"):
            key = f"{y}-{r}-{fl}"
            if key in done: continue
            d = get(f"period={y}&reporterCode={r}&cmdCode=TOTAL&flowCode={fl}&partner2Code=0&customsCode=C00&motCode=0")
            if d is None: print("取れなかった", key, flush=True); continue  # done に入れない(次に動かしたときにやり直す)
            rows = [{k: x.get(k) for k in KEEP} for x in d.get("data", [])]
            if d.get("error"): print("error", key, d["error"], flush=True); continue
            json.dump(rows, open(os.path.join(OUT, key + ".json"), "w"))
            done[key] = len(rows); json.dump(done, open(DONE, "w"))
            n += 1; print(key, len(rows), flush=True)
            time.sleep(random.uniform(2, 4))
print("おわり 今回", n, "件 / 全部", len(done), "件", flush=True)
