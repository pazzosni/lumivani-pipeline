SFX_SPEC = __SFX__        # (클립, 원본 초, 소리) — 0.125초 검수 시트에서 본 실제 동작 시각
def audio(path):
    import soundfile as sf
    n = int(TOTAL * SR); fx = np.zeros(n)
    allfx = [(T(c, s), x) for c, s, x in SFX_SPEC] + [(t0 + .02, s_pop(.3)) for t0, *_ in BUB] + [(T(BANI[0], BANI[1]) + .02, s_pop(.3))]
    allfx += [(ST["c1"] + GLOW_T0 + k * GLOW_PER, s_ding(.2, 1975 * (1.0 + .05 * k))) for k in range(GLOW_N)]
    allfx += [(ST["c3"] + .1, s_ding(.35, 2640)), (ST["c3"] + .1, s_pop(.3))]     # v7 "!" 띵!
    for t0, s in allfx:
        i = int(t0 * SR); s = s[:n - i]; fx[i:i + len(s)] += s
    c0 = int(CRICKET_T0 * SR); cr = s_crickets(TOTAL - CRICKET_T0, .13); fx[c0:c0 + len(cr)] += cr[:n - c0]   # 끝 정적: 귀뚜라미
    fx[:int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))
    sf.write(path, np.stack([fx, fx], 1).astype(np.float32), SR, subtype="FLOAT")

