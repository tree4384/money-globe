#!/usr/bin/env python3
"""jikkyo.json(アプリの「実況」のページ。持ち主が選んだ YouTube のチャンネル・再生リストの動画)を新しくする。
使い方: python3 -I tools/jikkyo.py jikkyo.json
- jikkyo.json の src が持ち主の選んだもの: [{"t":"ch","id":"UC…(チャンネルID)","n":"表示名"}, {"t":"pl","id":"PL…(再生リストID)","n":"表示名"}]
- YouTube の公式の新着フィード(https://www.youtube.com/feeds/videos.xml)だけを読む(1つにつき新しい15本)。画面は読み取らない。
- 前に取った動画は残して足していく(1つにつき MAX 本まで、新しい順)。ショート動画は入れない。
- 取れなかった src は前の分をそのまま残す。アプリは videos.json と同じ形(g・s)で読む。動画は YouTube の公式の埋め込みで再生する。
"""
import json, re, sys, time, urllib.request, xml.etree.ElementTree as ET
MAX = 60
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015', 'm': 'http://search.yahoo.com/mrss/'}
NOTE = 'YouTube の動画を、YouTube の公式の再生画面(埋め込み)でそのまま再生します。動画・題名・画像はそれぞれの投稿者のものです。一覧は YouTube の公式の新着フィードから、1日1回新しくしています。'
def feed(t, i):
    u = 'https://www.youtube.com/feeds/videos.xml?' + ('playlist_id=' if t == 'pl' else 'channel_id=') + i
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'feed-reader'}), timeout=30) as r:
                return ET.fromstring(r.read())
        except Exception as e:
            err = e; time.sleep(3 + 4 * k)
    print('取れない', t, i, repr(err)[:100]); return None
def clean(x, n):
    return re.sub(r'\s+', ' ', re.sub(r'[\x00-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069]', ' ', str(x or ''))).strip()[:n]
def main():
    path = sys.argv[1]
    cur = json.load(open(path, encoding='utf-8'))
    src = [x for x in (cur.get('src') or []) if isinstance(x, dict) and x.get('t') in ('ch', 'pl') and re.fullmatch(r'[\w-]{10,64}', str(x.get('id') or ''))]
    old = {s.get('k'): s for s in (cur.get('s') or []) if isinstance(s, dict)}
    S = []
    for n, x in enumerate(src):
        k = x['t'] + ':' + x['id']; name = clean(x.get('n'), 30)
        prev = old.get(k) or {}; eps = {e['yt']: e for e in (prev.get('ep') or []) if re.fullmatch(r'[\w-]{11}', str(e.get('yt') or ''))}
        root = feed(x['t'], x['id'])
        if root is not None:
            if not name: name = clean(root.findtext('a:title', '', NS), 30)
            for en in root.findall('a:entry', NS):
                vid = en.findtext('yt:videoId', '', NS); link = (en.find('a:link', NS).get('href') if en.find('a:link', NS) is not None else '')
                if not re.fullmatch(r'[\w-]{11}', vid) or '/shorts/' in link: continue
                d = (en.findtext('a:published', '', NS) or '')[:10]; t = clean(en.findtext('a:title', '', NS), 120)
                if not t or not re.fullmatch(r'\d{4}-\d\d-\d\d', d): continue
                eps[vid] = {'t': t, 'd': d, 'yt': vid}
        ep = sorted(eps.values(), key=lambda e: (e['d'], e['yt']), reverse=True)[:MAX]
        if not name: name = prev.get('n') or ('チャンネル' + str(n + 1))
        u = ('https://www.youtube.com/playlist?list=' if x['t'] == 'pl' else 'https://www.youtube.com/channel/') + x['id']
        S.append({'k': k, 'n': name, 'sn': name, 'g': 'c' + str(n), 'ep': ep, 'w': [{'n': 'YouTube', 'u': u}]})
        time.sleep(1)
    G = [{'k': s['g'], 'n': s['n']} for s in S]
    if S:  # いちばん左に「ミックス」(アプリが全部のチャンネルからまぜて出す。ここの ep は古いアプリ用の新着)
        allv = sorted([dict(e, c=s['n']) for s in S for e in s['ep']], key=lambda e: (e['d'], e['yt']), reverse=True)[:40]
        S.insert(0, {'k': 'all', 'n': 'ミックス', 'sn': 'ミックス', 'g': 'all', 'ep': allv, 'w': []}); G.insert(0, {'k': 'all', 'n': 'ミックス\nいろいろ'})
    out = {'src': cur.get('src') or [], 'note': NOTE, 'g': G, 's': S}
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('チャンネル・再生リスト', len(src), '動画', sum(len(s['ep']) for s in S if s['k'] != 'all'))
main()
