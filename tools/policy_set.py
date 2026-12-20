#!/usr/bin/env python3
"""policy.json(中央銀行の発表から入れた最新の政策金利)に、新しい値を入れる。
使い方: python3 tools/policy_set.py policy.json 変更.json
変更.json は {"国名 または ユーロ圏": {"v":数値, "dec":"YYYY-MM-DD", "eff":"YYYY-MM-DD", "bank":"日本銀行", "src":"https://…", "range":"4.00-4.25"(任意)}, …}
- 値の範囲・日付・https の出典を確かめ、合わないものは入れない(理由を出す)。
- 今入っているものより実施日が古いものは入れない。
- 1つでも入れたら updated を今の時刻にして書き出し、「更新 n件」と出す。何も変わらなければ「変更なし」で終了コード 1。
"""
import json, re, sys, datetime
D = re.compile(r'^\d{4}-\d{2}-\d{2}$')
def ok(k, x):
    if not isinstance(k, str) or not k or len(k) > 20: return '国名が変'
    if not isinstance(x, dict): return '形が変'
    v = x.get('v')
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not (-2 <= v <= 200): return '値が変'
    for f in ('dec', 'eff'):
        if not D.match(str(x.get(f, ''))): return f + ' の日付が変'
        datetime.date.fromisoformat(x[f])
    if x['eff'] < x['dec']: return '実施日が決定日より前'
    if not re.match(r'^https://[^\s"<>]+$', str(x.get('src', ''))): return '出典が https でない'
    if not isinstance(x.get('bank'), str) or not x['bank'] or len(x['bank']) > 40: return '中央銀行名が変'
    if 'range' in x and not re.match(r'^-?\d+(\.\d+)?-\d+(\.\d+)?$', str(x['range'])): return '範囲が変'
    return None
def main():
    path, ch = sys.argv[1], sys.argv[2]
    try: cur = json.load(open(path, encoding='utf-8'))
    except FileNotFoundError: cur = {'updated': '', 'rates': {}}
    new = json.load(open(ch, encoding='utf-8'))
    n = 0
    for k, x in new.items():
        why = ok(k, x)
        if why: print('入れない:', k, why); continue
        old = cur['rates'].get(k)
        if old and old.get('eff', '') > x['eff']: print('入れない:', k, '今のほうが新しい'); continue
        y = {f: x[f] for f in ('v', 'dec', 'eff', 'bank', 'src', 'range') if f in x}
        if old == y: continue
        cur['rates'][k] = y; n += 1; print('更新:', k, y['v'], y['eff'])
    if not n: print('変更なし'); sys.exit(1)
    cur['updated'] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec='minutes')
    cur['rates'] = dict(sorted(cur['rates'].items()))
    with open(path, 'w', encoding='utf-8') as f: json.dump(cur, f, ensure_ascii=False, indent=1); f.write('\n')
    print('更新', n, '件')
main()
