#!/usr/bin/env python3
"""持ち主からの「速報」を notice.json に足す(ニュースの画面の分類ボタンの上を、1行で右から左へ流れる)。履歴は残さない(公開ファイルに前の文を残さないため。2026-12-21)。
使い方: python3 -I tools/notice_add.py notice.json "文" [出しておく時間(はじめ0=次に入れかえるまで)] [https のリンク]
文を "" にすると、今出ているお知らせを全部消す。
今出ている速報の言い回しを直すだけのときは、最後に fix を付けてもよい(今は履歴がないので、付けても付けなくても同じ)。
  例: python3 -I tools/notice_add.py notice.json "直した文" 0 "" fix
公開ページなので、名前・連絡先などは書かない。"""
import json,sys,datetime
def main():
    if len(sys.argv)<3: sys.exit(__doc__)
    path,text=sys.argv[1],sys.argv[2].strip()
    hours=int(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3] else 0
    link=sys.argv[4].strip() if len(sys.argv)>4 else ""
    fix=len(sys.argv)>5 and sys.argv[5].strip()=="fix"
    try: d=json.load(open(path,encoding="utf-8"))
    except Exception: d={}
    items=[x for x in d.get("items",[]) if isinstance(x,dict)]
    if not text:
        json.dump({"items":[]},open(path,"w",encoding="utf-8"),ensure_ascii=False,indent=1);print("お知らせを消した");return
    if len(text)>300: sys.exit("見送り: 文が長い(300文字まで)")
    if not 0<=hours<=168: sys.exit("見送り: 時間は0(次に入れかえるまで)〜168")
    if link and not link.startswith("https://"): sys.exit("見送り: リンクは https:// だけ")
    it={"t":text,"at":datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),"h":hours}
    if link: it["u"]=link
    items=[it]  # 1行しか流れないので、前の速報は入れかえる
    json.dump({"items":items},open(path,"w",encoding="utf-8"),ensure_ascii=False,indent=1);print("足した:",text,f"({hours}時間)" if hours else "(次に入れかえるまで)")
main()
