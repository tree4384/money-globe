#!/usr/bin/env python3
"""外務省 海外安全情報オープンデータから、国ごとの危険レベル・感染症危険レベルを risk.json に入れる。
使い方: python3 -I tools/risk.py risk.json
- 国コードは tools/mofa_codes.json(アプリの国名 → 外務省の国コード)。
- 国ごとのファイル(…/opendata/country/<コード>L.xml)は大きいので、先頭(危険レベルが入っている所)だけ読む。
- 取れなかった国は前の値を残す。取れた国が半分より少ないときは書きかえない。
- 国ごとの「最近のお知らせ」(大使館の領事メール・スポット情報・広域情報・危険情報の見出し)は、全部の国の一覧 …/opendata/area/00L.xml を1回だけ読み、60日以内・同じ見出しは1件・窓口や手続きのお知らせは除いて、新しい順に4件まで c[国].n=[[日付,見出し,URL],…] に入れる。
出典: 外務省 海外安全情報オープンデータ(https://www.ezairyu.mofa.go.jp/html/opendata/index.html)。政府標準利用規約(第2.0版)。"""
import json,re,sys,time,html,urllib.request,datetime,os,unicodedata,difflib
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
ALL="https://www.ezairyu.mofa.go.jp/opendata/area/00L.xml"
NT={"R10","R20","C30","C31","C50","C51","T40","T81"}
ADM=re.compile(r"休館|窓口|在外選挙|選挙人名簿|領事出張|出張サービス|巡回|旅券|パスポート|証明|マイナンバー|健康相談|電話|メールアドレス|説明会|連絡協議会|領事サービス|開館|業務時間|たびレジ|在留届|メールマガジン|試験|募集|ご案内|アンケート|講演|セミナー|閉館|移転|要回答|ご協力|お願い|大使館メール|メール送受信|海外安全対策情報【")
WIDE={"C50","C51","T81"}  # 広域(いくつもの国に同じ文)。その国だけのお知らせを先に出す
def nkey(t):
    t=unicodedata.normalize("NFKC",t);t=re.sub(r"[(【\[][^)】\]]*[)】\]]","",t);t=re.sub(r"第\d+報|訂正|再送|等|注意喚起|に関する|について|における|に伴う|による|からの|の可能性があるもの","",t)
    return re.sub(r"[\s「」『』、。・:]","",t)
def news(codes,days=60):
    rq=urllib.request.Request(ALL,headers={"User-Agent":"money-globe-risk/1.0"})
    with urllib.request.urlopen(rq,timeout=120) as r: s=r.read().decode("utf-8","replace")
    lim=(datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))-datetime.timedelta(days=days)).strftime("%Y/%m/%d")
    byc={}
    for m in re.finditer(r"<(mail|wideareaSpot|spot|hazard|[a-zA-Z]+Info)>(.*?)</\1>",s,re.S):
        b=m.group(2);t=tag(b,"infoType")
        if t not in NT: continue
        d=tag(b,"leaveDate")[:10]
        if not re.match(r"^\d{4}/\d\d/\d\d$",d) or d<lim: continue
        ti=re.sub(r"\s+"," ",tag(b,"title")).strip()
        if not ti or ADM.search(ti): continue
        u=tag(b,"infoUrl")
        if not u.startswith("https://www.anzen.mofa.go.jp/"): u=""
        for cd in re.findall(r"<country[^>]*>\s*<cd>(\d+)</cd>",b):
            byc.setdefault(cd,[]).append((d,tag(b,"leaveDate"),ti,u,t in WIDE))
    out={}
    for name,cd in codes.items():
        a=sorted(byc.get(cd,[]),key=lambda x:x[1],reverse=True);a=[x for x in a if not x[4]]+[x for x in a if x[4]];ks=[];L=[]
        for d,_,ti,u,w in a:
            k=nkey(ti)
            def dup(q):
                m=difflib.SequenceMatcher(None,k,q[0])
                return k==q[0] or m.ratio()>0.72 or (q[1]==d and m.find_longest_match(0,len(k),0,len(q[0])).size>=4)
            if not k or any(dup(q) for q in ks): continue
            ks.append((k,d));L.append([d.replace("/","-"),ti[:90],u])
            if len(L)>=4: break
        L.sort(key=lambda x:x[0],reverse=True)
        out[name]=L
    return out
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
    try:
        nw=news(codes)
        for name in c:
            if nw.get(name): c[name]=dict(c[name],n=nw[name])
            else: c[name]={k:v for k,v in c[name].items() if k!="n"}
    except Exception as e:
        print("お知らせを取れませんでした(前のまま)",e,file=sys.stderr)
        for name in c:
            if "n" not in c[name] and old.get("c",{}).get(name,{}).get("n"): c[name]=dict(c[name],n=old["c"][name]["n"])
    if ok<len(codes)/2:
        print("取れた国が少ないので書きかえません",ok,len(codes),file=sys.stderr);return 1
    if c==old.get("c"):
        print("変わりなし",ok);return 0
    now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d")
    json.dump({"got":now,"src":"外務省 海外安全情報オープンデータ","url":"https://www.ezairyu.mofa.go.jp/html/opendata/index.html","c":c},open(out,"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
    print("書きました",ok,len(codes));return 0
if __name__=="__main__": sys.exit(main(sys.argv[1]))
