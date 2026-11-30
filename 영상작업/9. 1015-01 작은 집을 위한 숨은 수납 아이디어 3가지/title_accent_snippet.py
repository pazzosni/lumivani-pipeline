# -*- coding: utf-8 -*-
"""
상단 제목 강조색 — build_1015부터 모든 편에 넣는 코드 (2026-10-15 사용자 결정)

규칙
- 상단 제목은 레퍼런스 쇼츠처럼 '궁금증을 만드는 문장'으로 쓰고, 궁금증의 핵심 부분을 *별표*로 감싸 노란색으로 칠한다
  예) TITLE = "YOUR APPS KNOW|*MORE THAN YOU THINK*"
      TITLE = "WHY YOUR *SMALL HOME*|FEELS *EVEN SMALLER*"
- 색: 노랑 TITLE_ACCENT = (255, 214, 0) — 자막·배지·체크의 청록(ACCENT)과 역할을 나눔(제목 = 시선 끌기, 청록 = 정보 강조)
- 과장 금지 규칙은 그대로: "무조건·100%·이것만 하면" 같은 표현 없이, 영상이 실제로 답하는 질문만 던진다
- 강조는 한 제목에 1~2곳, 전체의 절반 이하

build 스크립트에 넣는 법
1) 상단 상수에 추가:   TITLE_ACCENT = (255, 214, 0)
2) 아래 두 함수를 parse_marked() 정의 뒤에 붙여 넣는다
3) make_bars() 안의 제목 그리는 부분(lines = ... 부터 for l in lines: ... y += lh 까지)을  draw_title(d)  한 줄로 바꾼다
"""


def title_runs(line):
    """'YOUR APPS KNOW *MORE THAN YOU THINK*' → [(글자, 강조여부), ...] (단어 사이 공백 포함)"""
    runs = []
    for wi, wd in enumerate(parse_marked(line.strip())):
        if wi:
            runs.append((" ", runs[-1][1] and wd[0][1]))
        runs += wd
    return runs


def draw_title(d):
    # 상단 제목: *별표* 사이는 노란 강조(TITLE_ACCENT) — 궁금증을 만드는 부분에 색 (2026-10-15)
    lines = [title_runs(l) for l in TITLE.split("|")]
    plain = ["".join(t for t, _ in l) for l in lines]
    size = 66
    while size > 40 and max(font(FONT_XB, P(size)).getlength(p) for p in plain) > P(640):
        size -= 1
    f = font(FONT_XB, P(size))
    lh = int(P(size) * 1.18)
    y = (TOP - lh * len(lines)) / 2 + P(6)
    for l, p in zip(lines, plain):
        x = (W - f.getlength(p)) / 2
        for t, acc in l:
            d.text((x, y), t, font=f, fill=(TITLE_ACCENT if acc else (255, 255, 255)) + (255,))
            x += f.getlength(t)
        y += lh
