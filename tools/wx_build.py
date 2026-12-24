#!/usr/bin/env python3
"""天気のページで使う対応表 wx.json を作る(気象庁の地域の区分が変わったときだけ作り直す。ふだんは動かさない)。
使い方(リポジトリの一番上で): python3 -I tools/wx_build.py wx.json
もと: 気象庁 https://www.jma.go.jp/bosai/ の area.json(予報の区域)・forecast_area.json(気温の地点)・予報ページの天気コードの表(TELOPS)
  c: 予報の区域 → [名前, 予報ファイルの番号, 気温の地点の番号, 都道府県など]
  t: 天気コード → 言葉"""
import json,re,sys,urllib.request
B="https://www.jma.go.jp/bosai/"
def get(u):
    with urllib.request.urlopen(urllib.request.Request(B+u,headers={"User-Agent":"data-fetch-tools/1.0"}),timeout=40) as r:return r.read().decode("utf-8")
A=json.loads(get("common/const/area.json"));F=json.loads(get("forecast/const/forecast_area.json"))
am={x["class10"]:x["amedas"][0] for v in F.values() for x in v}
FILE={"014030":"014100","460040":"460100"}  # 予報のファイルがほかと一緒の所
ST={"380020":"73141"}  # 東予: 表は今治だが、予報に入っているのは新居浜
c={}
for k,v in A["class10s"].items():
    o=v["parent"];c[k]=[v["name"],FILE.get(o,o),ST.get(k) or am.get(k,""),A["offices"][o]["name"]]
s=get("forecast/");i=s.index("R.TELOPS={");t={}
for a in re.finditer(r'(\d{3}):\["[^"]*","[^"]*","\d+","((?:\\u[0-9A-Fa-f]{4}|[^"])*)"',s[i:i+40000]):t[a.group(1)]=json.loads('"'+a.group(2)+'"')
if len(c)<130 or len(t)<100:sys.exit("数が足りない %d %d"%(len(c),len(t)))
json.dump({"c":c,"t":t},open(sys.argv[1],"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
print(len(c),len(t))
