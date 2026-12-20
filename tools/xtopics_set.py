#!/usr/bin/env python3
"""xtopics.json(けさ X(旧Twitter)で話題になっていること。毎朝の予定タスクが報道の記事で確かめて入れる)を書きかえる。
使い方: python3 -I tools/xtopics_set.py xtopics.json <新しい話題の JSON ファイル>
新しい話題のファイルは配列: [{"t":"話題(40字まで)", "s":"何が起きているかを自分の言葉で一言(90字まで)", "src":"記事の媒体名", "u":"https://…(その話題を伝える報道の記事)"}, …]
- 毎朝まるごと入れかえる(前の日の分は残さない)。6件まで。0件(=[])なら空にする。
- 形の合わないもの・https でないもの・同じ話題は入れない(理由を出す)。
"""
import json, re, sys, datetime
def main():
    path, add = sys.argv[1], sys.argv[2]
    new = json.load(open(add, encoding='utf-8'))
    if isinstance(new, dict): new = new.get('items') or []
    out, skip, seen = [], [], set()
    for d in new if isinstance(new, list) else []:
        if not isinstance(d, dict): skip.append(('?', '形が変')); continue
        t = re.sub(r'\s+', ' ', str(d.get('t') or '')).strip(); s = re.sub(r'\s+', ' ', str(d.get('s') or '')).strip()
        src = re.sub(r'\s+', ' ', str(d.get('src') or '')).strip(); u = str(d.get('u') or '').strip()
        why = None
        if not t or len(t) > 40: why = '話題が空か40字より長い'
        elif len(s) > 90: why = '一言が90字より長い'
        elif not src or len(src) > 30: why = '媒体名が空か長い'
        elif not re.match(r'^https://[^\s"<>]+$', u) or len(u) > 500: why = '記事のURLが https でない'
        elif re.search(r'(^|\.)(x\.com|twitter\.com|t\.co)(/|$)', re.sub(r'^https://', '', u).split('/')[0] + '/'): why = 'X の投稿ではなく報道の記事のURLにする'
        elif t in seen or u in {x['u'] for x in out}: why = '同じ話題'
        elif len(out) >= 6: why = '6件まで'
        if why: skip.append((t[:20], why)); continue
        seen.add(t); x = {'t': t, 'src': src, 'u': u}
        if s: x['s'] = s
        out.append(x)
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
    json.dump({'date': now.strftime('%Y-%m-%d'), 'at': now.isoformat(timespec='minutes'), 'items': out}, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('入れた', len(out), '見送り', skip)
main()
