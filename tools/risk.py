#!/usr/bin/env python3
"""外務省 海外安全情報オープンデータから、国ごとの危険レベル・感染症危険レベルを risk.json に入れる。
使い方: python3 -I tools/risk.py risk.json
- 国コードは tools/mofa_codes.json(アプリの国名 → 外務省の国コード)。
- 国ごとのファイル(…/opendata/country/<コード>L.xml)は大きいので、先頭(危険レベルが入っている所)だけ読む。
- 取れなかった国は前の値を残す。取れた国が半分より少ないときは書きかえない。
出典: 外務省 海外安全情報オープンデータ(https://www.ezairyu.mofa.go.jp/html/opendata/index.html)。政府標準利用規約(第2.0版)。"""
import json,re,sys,time,html,urllib.request,datetime,os
BASE="https://www.ezairyu.mofa.go.jp/opendata/country/%sL.xml"
HEAD=24000
def head(cd):
    rq=urllib.request.Request(BASE%cd,headers={"User-Agent":"money-globe-risk/1.0","Range":"bytes=0-%d"%(HEAD-1)})
    with urllib.request.urlopen(rq,timeout=40) as r:
        return r.read(HEAD).decode("utf-8","replace")
def tag(s,t):
    m=re.search(r"<%s(?: [^>]*)?>(.*?)</%s>"%(t,t),s,re.S)
    return html.unescape(m.group(1)).strip() if m else ""
def parse(s):
    top=s.split("<wideareaSpot>")[0].split("<mail>")[0]
    if "<riskLevel1>" not in top: return None
    lv=[n for n in (1,2,3,4) if tag(top,"riskLevel%d"%n)=="1"]
    inf=[n for n in (1,2,3,4) if tag(top,"infectionLevel%d"%n)=="1"]
    o={"lv":lv,"inf":inf}
    d=tag(top,"riskLeaveDate")[:10].replace("/","-")
    if re.match(r"^\d{4}-\d\d-\d\d$",d): o["d"]=d
    u=tag(top,"riskUrl")
    if u.startswith("https://www.anzen.mofa.go.jp/"): o["u"]=u
    m=re.search(r"<lastModified>|lastModified=\"([^\"]+)\"",s)
    return o
def main(out):
    here=os.path.dirname(os.path.abspath(__file__))
    codes=json.load(open(os.path.join(here,"mofa_codes.json"),encoding="utf-8"))
    try: old=json.load(open(out,encoding="utf-8"))
    except Exception: old={"c":{}}
    c={};ok=0;cache={}
    for name,cd in codes.items():
        try:
            if cd not in cache:
                cache[cd]=parse(head(cd));time.sleep(0.4)
            v=cache[cd]
        except Exception as e:
            print("NG",name,cd,e,file=sys.stderr);v=None
        if v is not None: c[name]=v;ok+=1
        elif name in old.get("c",{}): c[name]=old["c"][name]
    if ok<len(codes)/2:
        print("取れた国が少ないので書きかえません",ok,len(codes),file=sys.stderr);return 1
    if c==old.get("c"):
        print("変わりなし",ok);return 0
    now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d")
    json.dump({"got":now,"src":"外務省 海外安全情報オープンデータ","url":"https://www.ezairyu.mofa.go.jp/html/opendata/index.html","c":c},open(out,"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
    print("書きました",ok,len(codes));return 0
if __name__=="__main__": sys.exit(main(sys.argv[1]))
