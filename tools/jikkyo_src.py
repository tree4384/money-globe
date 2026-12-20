#!/usr/bin/env python3
"""実況(jikkyo.json)のチャンネルの入れかえ。毎朝の予定タスクが使う。
使い方: python3 -I tools/jikkyo_src.py jikkyo.json <chg.json>
chg.json: {"add":[{"t":"ch"|"pl","id":"UC…/PL…","n":"出す名前(30文字まで)"}],"remove":["id",…]}
- 足すのは1回に2つまで、外すのは1回に2つまで。全部で45まで。
- 足す前に YouTube の公式の新着フィードを読み、読めないもの・動画が無いもの・ショートしか無いものは足さない。
- ch は UC で始まる24文字、pl は PL で始まるものだけ。src だけを書きかえる(動画の取り直しは tools/jikkyo.py)。
"""
import json, re, sys, time, urllib.request, xml.etree.ElementTree as ET
NS = {'a': 'http://www.w3.org/2005/Atom'}
def feed(t, i):
    u = 'https://www.youtube.com/feeds/videos.xml?' + ('playlist_id=' if t == 'pl' else 'channel_id=') + i
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'feed-reader'}), timeout=30) as r:
                return ET.fromstring(r.read())
        except Exception:
            time.sleep(3 + 4 * k)
    return None
def clean(x, n):
    return re.sub(r'\s+', ' ', re.sub(r'[\x00-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069<>]', ' ', str(x or ''))).strip()[:n]
def main():
    p, c = sys.argv[1], sys.argv[2]
    cur = json.load(open(p, encoding='utf-8')); chg = json.load(open(c, encoding='utf-8'))
    src = list(cur.get('src') or []); ids = {x['id'] for x in src}
    rm = [str(i) for i in (chg.get('remove') or []) if str(i) in ids][:2]
    src = [x for x in src if x['id'] not in rm]; ids -= set(rm)
    for i in rm: print('外した', i)
    n = 0
    for a in (chg.get('add') or []):
        if n >= 2 or len(src) >= 45: print('見送り(数の上限)', a); continue
        if not isinstance(a, dict): continue
        t, i, nm = a.get('t'), str(a.get('id') or ''), clean(a.get('n'), 30)
        ok = (t == 'ch' and re.fullmatch(r'UC[\w-]{22}', i)) or (t == 'pl' and re.fullmatch(r'PL[\w-]{8,62}', i))
        if not ok or not nm: print('見送り(形)', a); continue
        if i in ids: print('見送り(もうある)', i); continue
        r = feed(t, i)
        if r is None: print('見送り(フィードが読めない)', i); continue
        es = r.findall('a:entry', NS)
        long_ = [e for e in es if '/shorts/' not in (e.find('a:link', NS).get('href') or '')]
        if not long_: print('見送り(ふつうの動画が無い)', i); continue
        src.append({'t': t, 'id': i, 'n': nm}); ids.add(i); n += 1
        print('足した', i, nm, '| フィードの名前:', clean(r.findtext('a:title', '', NS), 40), '| いちばん新しい:', (long_[0].findtext('a:published', '', NS) or '')[:10])
    cur['src'] = src
    json.dump(cur, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    print('チャンネル・再生リスト', len(src))
if __name__ == '__main__': main()
