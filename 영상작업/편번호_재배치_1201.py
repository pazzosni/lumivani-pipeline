# 편번호 재배치 (2026-12-01 00:04 사용자 지시)
#   요일이 내용에 들어간 편은 그날 그대로: EP2 1130-01(사이버먼데이), EP3 1201-01(기빙 튜즈데이)
#   요일이 없는 편부터 하루씩 밀고 그 앞에 콩트: 빵낚시 1202-01(수), EP4 1203-01(목), EP5 1204-01(금), EP6 1205-01(토)
# PC:     python 편번호_재배치_1201.py pc
# 노트북: sync.sh start 뒤  python 편번호_재배치_1201.py   (옛 이름 폴더를 새 이름 폴더로 합침, 있는 파일은 덮어쓰지 않음. 여러 번 실행해도 안전)
import os, re, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
FOLDERS = [   # 옛 이름 → 새 이름 (요일 없는 편만)
    ("37. 1204-01 미니드라마 EP6 계정점검", "38. 1205-01 미니드라마 EP6 계정점검"),
    ("36. 1203-01 미니드라마 EP5 기프트카드", "37. 1204-01 미니드라마 EP5 기프트카드"),
    ("35. 1202-01 미니드라마 EP4 가짜쇼핑몰", "36. 1203-01 미니드라마 EP4 가짜쇼핑몰"),
    ("38. 빵낚시 풍덩 부부꽁트", "35. 1202-01 빵낚시 풍덩 부부꽁트"),
]
# 11/30 밤 '하루 미루기'(커밋 c91a26f) 때만 있던 이름 — 노트북에 남아 있으면 정리
STALE = {"33. 1130-01 빵낚시 풍덩 부부꽁트": "35. 1202-01 빵낚시 풍덩 부부꽁트",
         "34. 1201-01 미니드라마 EP2 인증코드": "33. 1130-01 미니드라마 EP2 인증코드",
         "35. 1202-01 미니드라마 EP3 가짜기부": "34. 1201-01 미니드라마 EP3 가짜기부"}
CODES = [("1202-01", "1203-01"), ("1203-01", "1204-01"), ("1204-01", "1205-01"), ("1130-02", "1202-01")]
DATES = [
    ("2026-12-02(수)", "2026-12-03(목)"), ("2026-12-03(목)", "2026-12-04(금)"),
    ("2026-12-04(금, 시즌 1 끝)", "2026-12-05(토, 시즌 1 끝)"),
    ("12/2(수)", "12/3(목)"), ("12/3(목)", "12/4(금)"), ("12/4(금, 시즌 끝)", "12/5(토, 시즌 끝)"),
    ("(업로드 12/2)", "(업로드 12/3)"), ("(업로드 12/3)", "(업로드 12/4)"),
    ("(업로드 12/4, 시즌 1 끝)", "(업로드 12/5, 시즌 1 끝)"),
]
BREAD_NOTE = re.compile(r"※ 편번호 1130-02 — [^\n]*")
BREAD_NEW = ("※ 편번호 1202-01 — 처음엔 1130-02(11/30)였으나 2026-12-01 사용자 지시로, 요일이 내용에 들어간 "
             "EP2(사이버먼데이)·EP3(기빙 튜즈데이)는 그날 올리고 빵낚시는 12/2(수)에 올림(EP4~6은 하루씩 뒤로)")
PAIRS = FOLDERS + DATES + CODES
PAT = re.compile("|".join(re.escape(a) for a, _ in sorted(PAIRS, key=lambda p: -len(p[0]))))
MAP = dict(PAIRS)
CPAT = re.compile("|".join(re.escape(a) for a, _ in CODES)); CMAP = dict(CODES)
TEXT_EXT = (".txt", ".py", ".md", ".json", ".sh", ".bat")

def fix_text(s):
    s = BREAD_NOTE.sub("\x00B\x00", s)
    return PAT.sub(lambda m: MAP[m.group(0)], s).replace("\x00B\x00", BREAD_NEW)

def fix_file(path, extra=None):
    if not path.lower().endswith(TEXT_EXT): return False
    try: s = open(path, "rb").read().decode("utf-8")
    except Exception: return False
    t = fix_text(s)
    if extra: t = extra(t)
    if t != s: open(path, "wb").write(t.encode("utf-8")); return True
    return False

def new_name(n): return CPAT.sub(lambda m: CMAP[m.group(0)], n)

def move_folder(old, new):
    src, dst = os.path.join(HERE, old), os.path.join(HERE, new)
    if not os.path.isdir(src): return None
    if not os.path.exists(dst):
        try:
            os.rename(src, dst); n = 0
            for root, dirs, files in os.walk(dst):
                dirs[:] = [d for d in dirs if d != "delete"]
                for f in files:
                    a = os.path.join(root, f); b = os.path.join(root, new_name(f))
                    if b != a and not os.path.exists(b): os.rename(a, b)
                    fix_file(b if os.path.exists(b) else a); n += 1
            return n, 0
        except PermissionError:
            os.makedirs(dst, exist_ok=True)
    moved = skipped = 0
    for root, dirs, files in os.walk(src):
        rel = os.path.relpath(root, src); in_delete = "delete" in rel.split(os.sep)
        for f in files:
            b = os.path.normpath(os.path.join(dst, rel, f if in_delete else new_name(f)))
            if os.path.exists(b): skipped += 1; continue
            os.makedirs(os.path.dirname(b), exist_ok=True); shutil.move(os.path.join(root, f), b)
            if not in_delete: fix_file(b)
            moved += 1
    shutil.rmtree(src, ignore_errors=True)
    return moved, skipped

if __name__ == "__main__":
    pc = len(sys.argv) > 1 and sys.argv[1] == "pc"
    for old, new in FOLDERS:          # 번호가 큰 편부터 옮김(EP6→38 먼저)
        r = move_folder(old, new)
        if r: print(f"{old}  ->  {new}   (옮김 {r[0]}, 이미 있어 건너뜀 {r[1]})")
    if not pc:
        for old, new in STALE.items():
            p = os.path.join(HERE, old)
            if os.path.isdir(p):
                shutil.rmtree(p, ignore_errors=True); print(f"정리(11/30 밤 미루기 때 이름): {old}  — PC판은 {new}")
    else:
        bgm = lambda t: t if "1202-01  BGM 없음" in t else t.replace(" 다음 편(1201-01)",
              " 1202-01  BGM 없음   (빵낚시 풍덩 부부꽁트 — 자연음만, 돌려 쓰기 순서에 넣지 않음)\n 다음 편(1201-01)", 1)
        for f in ["make_series_txt.py", "make_upload_txt.py", "BGM_순서.txt"]:
            p = os.path.join(HERE, f)
            if os.path.exists(p) and fix_file(p, bgm if f == "BGM_순서.txt" else None): print("글 고침:", f)
        for f in ["편번호_되돌리기_1130.py"]:
            p = os.path.join(HERE, f)
            if os.path.exists(p):
                try: os.remove(p); print("지움:", f)
                except Exception: pass
    print("끝")
