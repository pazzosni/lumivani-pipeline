import json, re
R = json.load(open(r'H:\LUMIVANI\LOCAL\_정리작업\matjip\crosscheck.json', encoding='utf-8'))
P = r'H:\LUMIVANI\LOCAL\맛집북_임시'
src = open(P + r'\index_전화시간_미리보기.html', encoding='utf-8').read()
TEL = {'035': '031-571-1141', '036': '031-571-2286', '039': '031-572-9908', '042': '02-910-9540'}
HRS = {'007': ('화~일 15:00 – 24:00', '월요일')}
log = []
def setf(blk, f, v):
    return re.sub(f + r":(['\"])[^'\"]*\1", lambda _: f + ':' + json.dumps(v, ensure_ascii=False), blk, count=1)
for r in R:
    no = r['no']
    a = re.search(r"\{id:([\"'])[^\"']+\1,no:'%s'" % no, src).start()
    b = src.find("\n {id:", a + 5); b = len(src) if b < 0 else b
    blk = src[a:b]
    if no in TEL: blk = setf(blk, 'tel', TEL[no]); log.append(f'{no} tel {TEL[no]}')
    elif r['tel_st'] != '확인': blk = setf(blk, 'tel', ''); log.append(f'{no} tel 비움')
    if no in HRS: blk = setf(setf(blk, 'hours', HRS[no][0]), 'off', HRS[no][1]); log.append(f'{no} hours {HRS[no]}')
    elif r['h_st'] != '확인': blk = setf(setf(blk, 'hours', '확인 중'), 'off', '확인 중'); log.append(f'{no} hours 확인 중')
    src = src[:a] + blk + src[b:]
open(P + r'\index.html', 'w', encoding='utf-8').write(src)
print('\n'.join(log))
