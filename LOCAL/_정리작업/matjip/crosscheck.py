import json, re, csv
from collections import Counter
S = json.load(open('shops42.json', encoding='utf-8'))
KM = json.load(open('kakao_mobile.json', encoding='utf-8'))
KD = json.load(open('kakao_desktop.json', encoding='utf-8'))
G = json.load(open('google.json', encoding='utf-8'))
D = json.load(open('dc_raw.json', encoding='utf-8'))
DAYS = '월화수목금토일'

def ntime(t):
    t = t.strip().replace(' ', '')
    return t
def nrange(a, b):
    a, b = a.strip(), b.strip()
    if a in ('00:00',) and b in ('24:00',): return '24시간'
    if b == '24:00': b = '00:00'
    return f'{a}~{b}'
def ndigits(p): return re.sub(r'\D', '', p or '')
def valid_tel(p):
    return bool(re.fullmatch(r'(02|0\d\d|010|0507|070|050\d?|1\d{3})\d{3,8}', ndigits(p))) and not ndigits(p).startswith('04')
def fmt_tel(p):
    d = ndigits(p)
    if d.startswith('0507') and len(d) == 12: return f'{d[:4]}-{d[4:8]}-{d[8:]}'
    return p.strip()

def parse_days(spec):
    spec = spec.strip()
    if spec.startswith('매일'): return list(range(7))
    m = re.fullmatch(r'([월화수목금토일])~([월화수목금토일])', spec)
    if m:
        a, b = DAYS.index(m.group(1)), DAYS.index(m.group(2))
        return list(range(a, b + 1)) if a <= b else list(range(a, 7)) + list(range(0, b + 1))
    ds = [DAYS.index(x.strip()[0]) for x in spec.split(',') if x.strip() and x.strip()[0] in DAYS]
    return ds

def kakao_week(txt):
    """첫 줄만 보이는 카카오 목록 → {day: (range, bt, lo)}"""
    out = {}
    if not txt: return out
    parts = [p.strip() for p in txt.split('·')]
    m = re.match(r'(.+?)\s(\d\d:\d\d)\s~\s(\d\d:\d\d)$', parts[0])
    if not m: return out
    days = parse_days(m.group(1)); rng = nrange(m.group(2), m.group(3))
    bt = lo = ''
    for p in parts[1:]:
        mm = re.match(r'(휴게시간|라스트오더)\s(.+?)\s(\d\d:\d\d)(?:\s~\s(\d\d:\d\d))?$', p)
        if not mm: continue
        if mm.group(1) == '휴게시간': bt = f'{mm.group(3)}~{mm.group(4)}'
        else: lo = mm.group(3)
    for d in days: out[d] = (rng, bt, lo)
    return out

def google_week(g):
    out = {}
    if not g: return out
    cells = g[3].split('|')
    if not any(cells): return out
    for i, c in enumerate(cells):
        if not c: continue
        if c == '휴무일': out[i] = ('휴무', '', ''); continue
        if c == '24시간영업': out[i] = ('24시간', '', ''); continue
        segs = c.split(',')
        if len(segs) == 2:  # 점심·저녁 두 타임 → 시작~끝 + 휴게
            a1, b1 = segs[0].split('~'); a2, b2 = segs[1].split('~')
            out[i] = (nrange(a1, b2), f'{b1}~{a2}', '')
        else:
            a, b = segs[0].split('~'); out[i] = (nrange(a, b), '', '')
    return out

def dc_week(d):
    out = {}
    if not d or not d[3]: return out
    def one(s):
        if '휴무' in s: return ('휴무', '', '')
        bits = s.split('/')
        a, b = bits[0].split(' - '); bt = lo = ''
        for x in bits[1:]:
            if x.startswith('BT'): p, q = x[3:].split(' - '); bt = f'{p}~{q}'
            if x.startswith('LO'): lo = x[3:].strip()
        return (nrange(a, b), bt, lo)
    out[1] = one(d[3])  # 오늘(화)
    for item in d[4].split(';'):
        if not item: continue
        k, v = item.split('=', 1); out[DAYS.index(k[1])] = one(v)
    return out

def group_days(week):
    """{day: text} → '월~금 11:00 – 21:00 · 토 …'"""
    res = []; i = 0
    while i < 7:
        if i not in week: i += 1; continue
        j = i
        while j + 1 < 7 and (j + 1) in week and week[j + 1] == week[i]: j += 1
        lab = '매일' if (i == 0 and j == 6) else (DAYS[i] if i == j else f'{DAYS[i]}~{DAYS[j]}')
        res.append(f'{lab} {week[i]}'); i = j + 1
    return ' · '.join(res)

rows = []
for s in S:
    no = s['no']
    km = (KM.get(no) or [[None, '', None]])[0]
    k_tel = km[1] if km[0] else ''
    g = G.get(no); d = D.get(no)
    g_tel = g[1] if g else ''
    d_tel = d[1] if (d and valid_tel(d[1])) else ''
    tels = [(n, fmt_tel(t)) for n, t in (('카카오', k_tel), ('구글', g_tel), ('다이닝코드', d_tel)) if t]
    cnt = Counter(ndigits(t) for _, t in tels)
    if not tels: tel_st, tel_val = '없음', ''
    else:
        top, c = cnt.most_common(1)[0]
        tel_val = next(t for _, t in tels if ndigits(t) == top)
        if c >= 2: tel_st = '확인'
        elif len(tels) == 1: tel_st = '1곳만'
        else: tel_st, tel_val = '불일치', ''
    # 영업시간
    kw = kakao_week(KD.get(no, ''))
    if int(no) >= 6 and s['hours'] not in ('확인 중', ''):
        t = s['hours'].replace('·', ', ').replace(' – ', ' ~ ')
        t = re.sub(r'\s*\(휴게 (\d\d:\d\d) ~ (\d\d:\d\d)\)', r' · 휴게시간 x \1 ~ \2', t)
        t = re.sub(r'\s*\(라스트오더 (\d\d:\d\d)\)', r' · 라스트오더 x \1', t)
        t = t.replace('매일 24시간', '매일 00:00 ~ 24:00')
        for k2, v2 in kakao_week(t).items():
            if k2 in kw and kw[k2][0] != v2[0]: kw[k2] = ('?', '', '')
            elif k2 not in kw: kw[k2] = v2
        kw = {k2: v2 for k2, v2 in kw.items() if v2[0] != '?'}
    gw, dw = google_week(g), dc_week(d)
    week, bad, single = {}, [], []
    for day in range(7):
        vals = [w[day][0] for w in (kw, gw, dw) if day in w]
        if not vals: continue
        top, c = Counter(vals).most_common(1)[0]
        if c >= 2: week[day] = top
        elif len(vals) >= 2: bad.append(day)
        else: single.append(day)
    nsrc = sum(1 for w in (kw, gw, dw) if w)
    if nsrc == 0: h_st = '없음'
    elif nsrc == 1: h_st = '1곳만'
    elif len(week) == 7 and not bad: h_st = '확인'
    elif not bad: h_st = '일부 확인' if week else '1곳만'
    else: h_st = '불일치'
    # 휴게·라스트오더: 카카오·다이닝코드 둘이 같을 때만
    extra = []
    for key, lab in ((1, '휴게'), (2, '라스트오더')):
        kv = {kw[x][key] for x in kw if kw[x][key]}; dv = {dw[x][key] for x in dw if dw[x][key] and dw[x][0] != '휴무'}
        gv = {gw[x][key] for x in gw if gw[x][key]} if key == 1 else set()
        both = (kv & dv) | (kv & gv) | (dv & gv)
        if len(both) == 1: extra.append(f'{lab} {next(iter(both)).replace("~", " – ")}')
    def show(day_v):
        if day_v in ('휴무', '24시간'): return day_v
        return re.sub(r'~00:00$', '~24:00', day_v).replace('~', ' – ')
    open_week = {k: show(v) for k, v in week.items() if v != '휴무'}
    offs = [DAYS[k] for k, v in week.items() if v == '휴무']
    h_val = (group_days(open_week) + (' (' + ', '.join(extra) + ')' if extra else '')) if h_st == '확인' else ''
    off_val = ('·'.join(offs) + '요일') if (h_st == '확인' and offs) else ('없음(매일 영업)' if h_st == '확인' else '')
    def wtxt(w):
        if not w: return ''
        return group_days({k: show(v[0]) + (f' 휴게 {v[1]}' if v[1] else '') + (f' LO {v[2]}' if v[2] else '') for k, v in w.items()})
    rows.append(dict(no=no, name=s['name'], addr=s['addr'],
        site_tel=s['tel'] or '(비어 있음)', site_hours=s['hours'], site_off=s['off'],
        k_tel=k_tel, g_tel=g_tel, d_tel=(d[1] if d else ''),
        k_hours=KD.get(no, ''), g_hours=wtxt(gw), d_hours=wtxt(dw),
        g_name=(g[0] + ' / ' + g[2]) if g else '', d_name=(d[0] + ' / ' + d[2]) if d else '',
        tel_st=tel_st, tel_val=tel_val, h_st=h_st, h_val=h_val, off_val=off_val,
        bad_days=''.join(DAYS[x] for x in bad), single_days=''.join(DAYS[x] for x in single),
        maj=group_days({k: show(v) for k, v in week.items()})))
json.dump(rows, open('crosscheck.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(Counter(r['tel_st'] for r in rows), Counter(r['h_st'] for r in rows))
for r in rows:
    print(r['no'], r['name'], '| 전화', r['tel_st'], r['tel_val'], '| 시간', r['h_st'], r['h_val'] or r['maj'], '| 휴무', r['off_val'], '| 안맞는요일', r['bad_days'], '| 한곳만요일', r['single_days'])
