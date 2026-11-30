import os, re
S = "../23. 1113-01 추수감사절 전 냉동고 정리 3가지"
# ---------- make_motion ----------
m = open(f"{S}/make_motion_1113.py", encoding="utf-8").read()
m = m.replace('EP = "1113-01"', 'EP = "1116-01"').replace("BAND = (1158 / 1080)", "BAND = (1090 / 1080)")
m = m.replace("# 1113-01 이미지 전용 연출 (make_motion_1111.py 기반) — 추수감사절 전 냉동고 정리 3가지", "# 1116-01 이미지 전용 연출 (make_motion_1113.py 기반) — 난방비 줄이는 설정 3가지")
m = m.replace("조립 스크립트는 가운데 띠(CROP_Y=381)만 씀", "조립 스크립트는 가운데 띠(CROP_Y=415, 높이 1090 — 2026-11-15 새 배치)만 씀").replace("make_motion_1113.py", "make_motion_1116.py").replace("1113-01_vh.mp4", "1116-01_vh.mp4")
a = m.index("# 화살표 좌표(원본 그림 기준"); b = m.index("def render(key):")
new = r'''# 화살표·라벨 좌표(원본 그림 1536x2752 기준, 채택한 그림을 격자로 보고 정함 — 2026-11-15)
make_arrow("a_s1a", (300, 560), (330, 800), (575, 925))         # 온도조절기 다이얼 테두리(왼쪽 위)
make_arrow("a_s2b", (1260, 560), (1150, 800), (868, 878))       # 선풍기 몸통 옆 스위치
make_arrow("a_s3b", (135, 1420), (120, 1720), (428, 1842))      # 온수기 아래쪽 빨간 다이얼
make_label("l_s3b", "120°F", 555, 1380)                    # 온수기 몸통 빈 면

def _has(n): return any(os.path.exists(os.path.join(HERE, f"{EP}_{n}{e}")) for e in (".jpg", ".png"))
def _bl(n, ta, tb): return [(n, n + "_bl", None, ta, tb)] if _has(n + "_bl") else []     # 눈 감은 그림이 있을 때만 깜빡임

SEG["vh"] = dict(
    dur=3.0,
    shots=[(0.0, 1.5, "hcu", "room"), (1.5, 1.9, "hcub", "room"), (1.9, 2.3, "hcu", "room"), (2.3, 3.0, "hcub", "room")],
    cams={"room": [(0.0, 768, 1380, 1536), (0.45, 800, 1380, 1420), (3.0, 815, 1380, 1370)]},
    fx={"hcu": _D, "hcub": _D},
    blinks=[],
    punch=[1.5, 2.3],
    shake=[(0.0, 0.35, 9.0), (1.5, 0.2, 5.0), (2.3, 0.2, 5.0)],
)

# STEP 1: 0.5~2.7초는 아이콘(온도조절기 68→60)이 화면을 덮음 → 화살표는 그 뒤에
SEG["v1"] = dict(
    dur=8.0,
    shots=[(0.0, 4.0, "s1a", "room"), (4.0, 6.6, "s1b", "room"), (6.6, 8.0, "s1c", "room")],
    cams={"room": [(0.0, 800, 1400, 1536), (4.0, 820, 1350, 1400), (6.6, 840, 1330, 1320), (8.0, 840, 1320, 1280)]},
    fx={"s1a": _D, "s1b": _D, "s1c": _D},
    blinks=_bl("s1c", 7.35, 7.45),
    marks=[("s1a", 2.75, 3.95, "a_s1a")],
    punch=[4.0, 6.6],
    shake=[],
)

SEG["v2"] = dict(
    dur=8.0,
    shots=[(0.0, 2.9, "s2a", "fan"), (2.9, 5.6, "s2b", "fan"), (5.6, 8.0, "s2c", "sofa")],
    cams={"fan": [(0.0, 780, 1180, 1420), (2.9, 800, 1110, 1260), (5.6, 800, 1080, 1200)],
          "sofa": [(5.6, 800, 1250, 1536), (8.0, 820, 1280, 1400)]},
    fx={"s2a": _D, "s2b": _D, "s2c": _D},
    blinks=_bl("s2c", 7.30, 7.40),
    marks=[("s2b", 3.15, 5.5, "a_s2b")],
    punch=[2.9, 5.6],
    shake=[],
)

SEG["v3"] = dict(
    dur=11.0,                           # 0~8초 STEP 3, 8~11초 마무리(e1)
    shots=[(0.0, 3.8, "s3a", "room"), (3.8, 6.4, "s3b", "room"), (6.4, 8.0, "s3c", "room"), (8.0, 11.0, "e1", "end")],
    cams={"room": [(0.0, 768, 1500, 1536), (3.8, 760, 1560, 1400), (6.4, 780, 1560, 1340), (8.0, 790, 1560, 1300)],
          "end":  [(8.0, 800, 1500, 1420), (11.0, 880, 1560, 1240)]},
    fx={"s3a": _D, "s3b": _D, "s3c": _D, "e1": _D},
    blinks=_bl("s3c", 7.45, 7.55),
    marks=[("s3b", 4.05, 6.3, "a_s3b"), ("s3b", 4.6, 6.4, "l_s3b")],
    punch=[3.8, 6.4, 8.0],
    shake=[(0.0, 0.25, 5.0)],
)

'''
open("make_motion_1116.py", "w", encoding="utf-8").write(m[:a] + new + m[b:])

# ---------- build ----------
s = open(f"{S}/build_1113.py", encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) >= 1, a
    s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
rep('EP = "1113-01"', 'EP = "1116-01"'); rep("build_1113.py", "build_1116.py", 0)
rep("TOP, AREA_H = 280, 1158", "TOP, AREA_H = 410, 1090          # 2026-11-15 새 배치: 폰에서 위아래가 잘려도 제목이 보이게(유튜브 검색 150, 인스타 100+계정 이름 130)")
rep("SUB_TOP, SUB_BOT = TOP + AREA_H, 1608", "SUB_TOP, SUB_BOT = TOP + AREA_H, 1670\nTITLE_Y = 234                       # 제목 첫 줄 시작(글자 윗변 약 245)")
rep('CROP_Y = {"vh": 381, "v1": 381, "v2": 381, "v3": 381}', 'CROP_Y = {"vh": 415, "v1": 415, "v2": 415, "v3": 415}')
rep('''TITLE = [("THE TURKEY WON'T FIT", False), ("IN YOUR FREEZER", True)]''', '''TITLE = [("YOUR HEATER IS", False), ("BURNING MONEY", True)]''')
rep("BANI_H, BANI_FEET_Y, BANI_CX = 330, 1600, 108", "BANI_H, BANI_FEET_Y, BANI_CX = 330, 1662, 108")
rep("lh = int(size * 1.25); y = (TOP - lh * len(TITLE)) / 2 + 4", "lh = int(size * 1.25); y = TITLE_Y")
a = s.index("LINES = ["); b = s.index("KNOCKS = []")
s = s[:a] + '''LINES = [
    ("hook", 0.15,  "Your heating bill is *way too high.*"),
    ("hook", 1.75,  "Change *three settings* today."),
    ("s1",   3.20,  "One. *Your thermostat.*"),
    ("s1",   5.75,  "*Sixty-eight* while you're awake."),
    ("s1",   7.60,  "Then *seven to ten degrees lower* for eight hours."),
    ("s2",   11.20, "Two. *Your ceiling fan.*"),
    ("s2",   13.75, "Turn it off, flip the switch, then run it *clockwise* on low."),
    ("s2",   17.10, "It pushes *warm air* back down."),
    ("s3",   19.20, "Three. *Your water heater.*"),
    ("s3",   21.75, "Many are set to *one forty.*"),
    ("s3",   23.60, "Turn the dial to *one twenty.* Most homes don't need more."),
    ("end",  27.45, "*Send this* to whoever pays the heating bill."),
]
# 아이콘 팝업(2026-11-15): 대사 번호 → 아이콘. 대사가 시작하고 ICON_LEAD초 뒤("One." 다음)에 뜸. 길이 2.2초(icon_fx.DUR)
ICONS = {2: "thermostat", 5: "fan", 8: "heater"}
ICON_LEAD, ICON_SFX_GAIN = 0.30, 0.55
''' + s[b:]
rep("BGM_BELOW_DB = 12.0       # BGM을 나레이션보다 몇 dB 아래로 둘지(기본 12). 5번 summers-here", "BGM_BELOW_DB = 12.0       # BGM을 나레이션보다 몇 dB 아래로 둘지(기본 12). 1번 bridge-n")
rep('SUMMARY = ["Pull it all out", "Flat bags, dated", "Leave room, 0°F"]', 'SUMMARY = ["68°F awake, lower asleep", "Fan clockwise, low", "Water heater 120°F"]')
rep('''            area = Image.fromarray(arr).convert("RGBA")
''', '''            area = Image.fromarray(arr).convert("RGBA")
            for l in lines:                              # 아이콘 팝업: 배경 흐림 + 가운데 아이콘(바뀌는 모습)
                if l["i"] in ICONS:
                    area = icon_fx.popup(area, ICONS[l["i"]], t - (l["start"] + ICON_LEAD))
''')
rep('''    track = np.clip(track, -0.97, 0.97)
''', '''    for l in lines:                                      # 아이콘 효과음(팝·틱틱틱·딩)
        if l["i"] in ICONS:
            fx = icon_fx.sfx(sr) * ICON_SFX_GAIN; i0 = int((l["start"] + ICON_LEAD) * sr); fx = fx[:len(track) - i0]
            track[i0:i0 + len(fx)] += fx
    track = np.clip(track, -0.97, 0.97)
''')
i = s.index("\nW, H, FPS = 1080, 1920, 24"); s = s[:i] + "\nsys.path.insert(0, HERE); import icon_fx" + s[i:]
open("build_1116.py", "w", encoding="utf-8").write(s)
# ---------- thumb ----------
t = open(f"{S}/make_thumb_1113.py", encoding="utf-8").read().replace("1113-01", "1116-01").replace("make_thumb_1113.py", "make_thumb_1116.py")
t = t.replace('''LINES = [("THE TURKEY WON'T FIT", (255, 255, 255)), ("IN YOUR FREEZER", (255, 214, 0))]''', '''LINES = [("YOUR HEATER IS", (255, 255, 255)), ("BURNING MONEY", (255, 214, 0))]''')
open("make_thumb_1116.py", "w", encoding="utf-8").write(t)
print("scripts written")
