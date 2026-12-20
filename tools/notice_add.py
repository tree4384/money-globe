#!/usr/bin/env python3
"""持ち主からの「速報」を notice.json に足す(ニュースの画面の分類ボタンの上を、1行で右から左へ流れる)。前の速報は log に残す(履歴)。
使い方: python3 -I tools/notice_add.py notice.json "文" [出しておく時間(はじめ0=次に入れかえるまで)] [https のリンク]
文を "" にすると、今出ているお知らせを全部消す。公開ページなので、名前・連絡先などは書かない。"""
import json,sys,datetime
def main():
    if len(sys.argv)<3: sys.exit(__doc__)
    path,text=sys.argv[1],sys.argv[2].strip()
    hours=int(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3] else 0
    link=sys.argv[4].strip() if len(sys.argv)>4 else ""
    try: d=json.load(open(path,encoding="utf-8"))
    except Exception: d={}
    items=[x for x in d.get("items",[]) if isinstance(x,dict)]
    if not text:
        json.dump({"items":[],"log":d.get("log",[])},open(path,"w",encoding="utf-8"),ensure_ascii=False,indent=1);print("お知らせを消した(履歴は残す)");return
    if len(text)>300: sys.exit("見送り: 文が長い(300文字まで)")
    if not 0<=hours<=168: sys.exit("見送り: 時間は0(次に入れかえるまで)〜168")
    if link and not link.startswith("https://"): sys.exit("見送り: リンクは https:// だけ")
    it={"t":text,"at":datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),"h":hours}
    if link: it["u"]=link
    items=[it]  # 1行しか流れないので、前の速報は入れかえる
    log=[x for x in d.get("log",[]) if isinstance(x,dict) and x.get("t")]
    log=([{"t":text,"at":it["at"]}]+log)[:50]  # 履歴(ニュースの「速報」を押すと出る。新しい順に50件まで)
    json.dump({"items":items,"log":log},open(path,"w",encoding="utf-8"),ensure_ascii=False,indent=1);print("足した:",text,f"({hours}時間)" if hours else "(次に入れかえるまで)")
main()
