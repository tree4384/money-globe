#!/usr/bin/env python3
"""天気のページで使う対応表 wx.json を作る(気象庁の地域の区分が変わったときだけ作り直す。ふだんは動かさない)。
使い方(リポジトリの一番上で): python3 -I tools/wx_build.py wx.json
もと: 気象庁 https://www.jma.go.jp/bosai/ の area.json(市町村→予報の区域)・forecast_area.json(気温の地点)・予報ページの天気コードの表(TELOPS)
  m: 市区町村コード5けた → [予報の区域, 名前]。国土地理院の住所変換(muniCd)と合わせる。政令市は市の番号だけなので、区の番号からはアプリが市の番号へたどる
  c: 予報の区域 → [名前, 予報ファイルの番号, 気温の地点の番号, 都道府県など]
  t: 天気コード → 言葉"""
import json,re,sys,urllib.request
B="https://www.jma.go.jp/bosai/"
def get(u):
    with urllib.request.urlopen(urllib.request.Request(B+u,headers={"User-Agent":"money-globe-tools/1.0"}),timeout=40) as r:return r.read().decode("utf-8")
A=json.loads(get("common/const/area.json"));F=json.loads(get("forecast/const/forecast_area.json"))
# 2つの区域にまたがる市町村は、役所のあるほう
MAIN={"01208":"013020","01346":"017010","04100":"040010","04213":"040010","04215":"040010","04421":"040010","07203":"070010","07344":"070010","20215":"200020","23211":"230010","25201":"250010","29207":"290010","42202":"420020","42212":"420010"}
am={x["class10"]:x["amedas"][0] for v in F.values() for x in v}
FILE={"014030":"014100","460040":"460100"}  # 予報のファイルがほかと一緒の所
ST={"380020":"73141"}  # 東予: 表は今治だが、予報に入っているのは新居浜
c={}
for k,v in A["class10s"].items():
    o=v["parent"];c[k]=[v["name"],FILE.get(o,o),ST.get(k) or am.get(k,""),A["offices"][o]["name"]]
m={}
for k,v in sorted(A["class20s"].items()):
    p=A["class15s"][v["parent"]]["parent"];q=k[:5]
    if q in m:
        if m[q][0]!=p and q not in MAIN:sys.exit("2つの区域にまたがる市町村が増えた: "+q)
        a=m[q][1];b=v["name"];i=0
        while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
        m[q][1]=a[:i] or a
    else:m[q]=[p,v["name"]]
    if q in MAIN:m[q][0]=MAIN[q]
s=get("forecast/");i=s.index("R.TELOPS={");t={}
for a in re.finditer(r'(\d{3}):\["[^"]*","[^"]*","\d+","((?:\\u[0-9A-Fa-f]{4}|[^"])*)"',s[i:i+40000]):t[a.group(1)]=json.loads('"'+a.group(2)+'"')
if len(m)<1700 or len(c)<130 or len(t)<100:sys.exit("数が足りない %d %d %d"%(len(m),len(c),len(t)))
json.dump({"m":m,"c":c,"t":t},open(sys.argv[1],"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
print(len(m),len(c),len(t))
