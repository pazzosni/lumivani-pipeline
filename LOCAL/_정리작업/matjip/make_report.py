import json, csv, html, re, shutil
R = json.load(open('crosscheck.json', encoding='utf-8'))
O = r"H:\LUMIVANI\LOCAL\_정리작업"
SITE = r"H:\LUMIVANI\LOCAL\맛집북_임시"
cols = [('no','No'),('name','가게'),('addr','사이트 주소'),('site_tel','사이트 전화'),('site_hours','사이트 영업시간'),('site_off','사이트 휴무'),
        ('k_tel','카카오 전화'),('k_hours','카카오 영업시간(목록 첫 줄)'),
        ('g_name','구글 이름/주소'),('g_tel','구글 전화'),('g_hours','구글 영업시간'),
        ('d_name','다이닝코드 이름/주소'),('d_tel','다이닝코드 전화'),('d_hours','다이닝코드 영업시간'),
        ('tel_st','전화 판정'),('tel_val','전화 제안'),('h_st','영업시간 판정'),('bad_days','서로 다른 요일'),('single_days','한 곳만 있는 요일'),('maj','요일별 다수 값'),('h_val','영업시간 제안'),('off_val','휴무 제안')]
with open(f"{O}\\전화_영업시간_조사_1222.csv", 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow([c[1] for c in cols]+['네이버'])
    for r in R: w.writerow([r[c[0]] for c in cols]+['이 PC 브라우저에서 접속 차단 — 조사 못 함'])
E = lambda x: html.escape(str(x or ''))
badge = lambda s: f'<span class="b b-{ {"확인":"ok","일부 확인":"part","불일치":"bad","1곳만":"one","없음":"none"}.get(s,"none") }">{E(s)}</span>'
trs = []
for r in R:
    trs.append(f"""<tr><td>{E(r['no'])}</td><td><b>{E(r['name'])}</b><div class=s>{E(r['addr'])}</div></td>
<td>{E(r['site_tel'])}<div class=s>{E(r['site_hours'])}</div><div class=s>휴무: {E(r['site_off'])}</div></td>
<td>{E(r['k_tel']) or '—'}<div class=s>{E(r['k_hours']) or '—'}</div></td>
<td>{E(r['g_tel']) or '—'}<div class=s>{E(r['g_hours']) or '—'}</div><div class=t>{E(r['g_name'])}</div></td>
<td>{E(r['d_tel']) or '—'}<div class=s>{E(r['d_hours']) or '—'}</div><div class=t>{E(r['d_name'])}</div></td>
<td>전화 {badge(r['tel_st'])}<br>시간 {badge(r['h_st'])}{('<div class=s>다른 요일: '+E(r['bad_days'])+'</div>') if r['bad_days'] else ''}{('<div class=s>한 곳만: '+E(r['single_days'])+'</div>') if r['single_days'] else ''}</td>
<td>{E(r['tel_val']) or '—'}<div class=s>{E(r['h_val']) or ('(반영 안 함) 다수 값: '+E(r['maj']) if r['maj'] else '—')}</div><div class=s>휴무: {E(r['off_val']) or '—'}</div></td></tr>""")
from collections import Counter
ct, ch = Counter(r['tel_st'] for r in R), Counter(r['h_st'] for r in R)
page = f"""<!DOCTYPE html><html lang=ko><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>맛집북 전화·영업시간 조사 (2026-12-22)</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:16px;color:#222}}table{{border-collapse:collapse;width:100%;font-size:13px}}th,td{{border:1px solid #ddd;padding:6px;vertical-align:top}}th{{background:#f3efe8;position:sticky;top:0}}
.s{{color:#555;font-size:12px;margin-top:3px}}.t{{color:#999;font-size:11px;margin-top:3px}}.b{{padding:1px 6px;border-radius:8px;font-size:12px;color:#fff}}.b-ok{{background:#2e7d32}}.b-part{{background:#7cb342}}.b-bad{{background:#c62828}}.b-one{{background:#ef6c00}}.b-none{{background:#888}}
.note{{background:#fff8e1;border:1px solid #f0d58a;padding:10px;border-radius:6px;font-size:13px;line-height:1.6}}</style></head><body>
<h2>맛집북 42곳 전화·영업시간 조사 <small>(2026-12-22)</small></h2>
<div class=note>
출처: <b>카카오맵</b>(검색 목록: 전화번호, 오늘이 들어간 요일 묶음 한 줄 — 12/21 목록 값도 함께 씀), <b>구글지도</b>(요일별), <b>다이닝코드</b>(요일별·휴게·라스트오더, 네이버 플레이스 안심번호 0507이 함께 보임).<br>
<b>네이버지도</b>는 이 PC의 브라우저에서 접속이 막혀 직접 조사하지 못했어요.<br>
판정: 두 곳 이상 같으면 <b>확인</b>, 요일마다 두 곳 이상 같고 한 곳만 있는 요일이 섞이면 <b>일부 확인</b>, 서로 다르면 <b>불일치</b>, 한 곳만 있으면 <b>1곳만</b>, 못 찾으면 <b>없음</b>.<br>
전화 0507-… 은 네이버 안심번호(가상번호)라 가게 일반번호와 달라도 둘 다 쓸 수 있는 번호예요. 그래도 숫자가 다르면 '불일치'로 뒀어요.<br>
집계 — 전화: {', '.join(f'{k} {v}' for k,v in ct.most_common())} / 영업시간: {', '.join(f'{k} {v}' for k,v in ch.most_common())}<br>
미리보기(맛집북_임시\\index_전화시간_미리보기.html)에는 <b>확인</b> 항목만 넣었어요. 실제 사이트·게시본은 바꾸지 않았어요.
</div><br>
<table><thead><tr><th>No</th><th>가게</th><th>현재 사이트</th><th>카카오맵</th><th>구글지도</th><th>다이닝코드</th><th>판정</th><th>제안 값</th></tr></thead><tbody>
{''.join(trs)}</tbody></table></body></html>"""
open(f"{O}\\전화_영업시간_조사_1222.html", 'w', encoding='utf-8').write(page)
# 미리보기: '확인' 항목만
src = open(f"{SITE}\\index.html", encoding='utf-8').read()
n_tel = n_h = n_off = 0
for r in R:
    m = re.search(r"\{id:([\"'])[^\"']+\1,no:'%s'" % r['no'], src)
    a = m.start(); b = src.index("\n {id:", a) if "\n {id:" in src[a+5:] else len(src)
    b = src.find("\n {id:", a + 5); b = len(src) if b < 0 else b
    blk = src[a:b]
    if r['tel_st'] == '확인':
        blk, k = re.subn(r"tel:(['\"])[^'\"]*\1", lambda _: "tel:" + json.dumps(r['tel_val'], ensure_ascii=False), blk, count=1); n_tel += k
    if r['h_st'] == '확인':
        blk, k = re.subn(r"hours:(['\"])[^'\"]*\1", lambda _: "hours:" + json.dumps(r['h_val'], ensure_ascii=False), blk, count=1); n_h += k
        if r['off_val']:
            blk, k = re.subn(r"off:(['\"])[^'\"]*\1", lambda _: "off:" + json.dumps(r['off_val'], ensure_ascii=False), blk, count=1); n_off += k
    src = src[:a] + blk + src[b:]
open(f"{SITE}\\index_전화시간_미리보기.html", 'w', encoding='utf-8').write(src)
print('미리보기 반영: 전화', n_tel, '영업시간', n_h, '휴무', n_off)
