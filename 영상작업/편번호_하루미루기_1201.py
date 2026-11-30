# 편번호 하루 미루기 (2026-11-30 사용자 지시)
#   빵낚시 풍덩 부부꽁트(1130-02)를 11/30 업로드 → 1130-01
#   미니드라마 EP2~EP6은 하루씩 뒤로: 1130-01→1201-01, 1201-01→1202-01, 1202-01→1203-01, 1203-01→1204-01, 1204-01→1205-01
# PC:     python 편번호_하루미루기_1201.py pc       (폴더·파일 이름 + 글 안의 편번호·업로드 날짜 + 영상작업 바로 아래 글까지)
# 노트북: python 편번호_하루미루기_1201.py          (sync.sh start 뒤에 실행 — 옛 이름 폴더를 새 이름 폴더로 합침. 이미 있는 파일은 덮어쓰지 않음)
# 여러 번 실행해도 안전(옛 이름 폴더가 없으면 아무것도 안 함). delete 폴더 안은 이름·내용을 그대로 둠.
import os, re, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
FOLDERS = [
    ("33. 1130-01 미니드라마 EP2 인증코드", "34. 1201-01 미니드라마 EP2 인증코드"),
    ("34. 1201-01 미니드라마 EP3 가짜기부", "35. 1202-01 미니드라마 EP3 가짜기부"),
    ("35. 1202-01 미니드라마 EP4 가짜쇼핑몰", "36. 1203-01 미니드라마 EP4 가짜쇼핑몰"),
    ("36. 1203-01 미니드라마 EP5 기프트카드", "37. 1204-01 미니드라마 EP5 기프트카드"),
    ("37. 1204-01 미니드라마 EP6 계정점검", "38. 1205-01 미니드라마 EP6 계정점검"),
    ("38. 빵낚시 풍덩 부부꽁트", "33. 1130-01 빵낚시 풍덩 부부꽁트"),
]
CODES = [("1130-01", "1201-01"), ("1201-01", "1202-01"), ("1202-01", "1203-01"),
         ("1203-01", "1204-01"), ("1204-01", "1205-01"), ("1130-02", "1130-01")]
DATES = [
    ("2026-11-30(월, 미국 사이버먼데이)", "2026-12-01(화)"),
    ("2026-12-01(화, 미국 기빙 튜즈데이)", "2026-12-02(수)"),
    ("2026-12-02(수)", "2026-12-03(목)"),
    ("2026-12-03(목)", "2026-12-04(금)"),
    ("2026-12-04(금, 시즌 1 끝)", "2026-12-05(토, 시즌 1 끝)"),
    ("11/30(월, 사이버먼데이)", "12/1(화)"),
    ("12/1(화, 기빙 튜즈데이)", "12/2(수)"),
    ("12/2(수)", "12/3(목)"),
    ("12/3(목)", "12/4(금)"),
    ("12/4(금, 시즌 끝)", "12/5(토, 시즌 끝)"),
    ("(업로드 11/30 사이버먼데이)", "(업로드 12/1)"),
    ("(업로드 12/1 기빙 튜즈데이)", "(업로드 12/2)"),
    ("(업로드 12/2)", "(업로드 12/3)"),
    ("(업로드 12/3)", "(업로드 12/4)"),
    ("(업로드 12/4, 시즌 1 끝)", "(업로드 12/5, 시즌 1 끝)"),
    ("EP.3 TOMORROW(12/1 기빙 튜즈데이 — 가짜 기부)", "EP.3 TOMORROW(12/2 — 가짜 기부)"),
    ("같은 날(11/30) 업로드", "같은 날(12/1) 업로드"),
]
BREAD_NOTE = re.compile(r"※ 편번호 1130-02 — [^\n]*")
BREAD_NEW = "※ 편번호 1130-01 — 처음엔 1130-02였으나 2026-11-30 사용자 지시로 빵낚시를 11/30에 올리고 미니드라마 EP2~EP6을 하루씩 미룸(EP2=1201-01)"
PAIRS = FOLDERS + DATES + CODES          # 한 번에 바꿈(바꾼 글자를 다시 바꾸지 않음), 긴 것부터
PAT = re.compile("|".join(re.escape(a) for a, _ in sorted(PAIRS, key=lambda p: -len(p[0]))))
MAP = dict(PAIRS)
TEXT_EXT = (".txt", ".py", ".md", ".json", ".sh", ".bat")

def fix_text(s):
    s = BREAD_NOTE.sub(lambda m: "\x00BREAD\x00", s)
    s = PAT.sub(lambda m: MAP[m.group(0)], s)
    return s.replace("\x00BREAD\x00", BREAD_NEW)

def fix_file(path):
    if not path.lower().endswith(TEXT_EXT): return False
    try: raw = open(path, "rb").read(); s = raw.decode("utf-8")
    except Exception: return False
    t = fix_text(s)
    if t != s: open(path, "wb").write(t.encode("utf-8")); return True
    return False

def new_name(name):
    return re.sub("|".join(re.escape(a) for a, _ in CODES), lambda m: dict(CODES)[m.group(0)], name)

def move_folder(old, new):
    src, dst = os.path.join(HERE, old), os.path.join(HERE, new)
    if not os.path.isdir(src): return 0, 0
    if not os.path.exists(dst):          # 새 이름 폴더가 아직 없으면 폴더째 이름만 바꾼 뒤 안쪽 파일 이름·글을 고침
        os.rename(src, dst); n = 0
        for root, dirs, files in os.walk(dst):
            dirs[:] = [d for d in dirs if d != "delete"]
            for f in files:
                a = os.path.join(root, f); b = os.path.join(root, new_name(f))
                if b != a and not os.path.exists(b): os.rename(a, b)
                fix_file(b if os.path.exists(b) else a); n += 1
        return n, 0
    moved = skipped = 0
    for root, dirs, files in os.walk(src):
        rel = os.path.relpath(root, src)
        in_delete = "delete" in rel.split(os.sep)
        for f in files:
            nf = f if in_delete else new_name(f)
            a = os.path.join(root, f); b = os.path.normpath(os.path.join(dst, rel, nf))
            if os.path.exists(b): skipped += 1; continue
            os.makedirs(os.path.dirname(b), exist_ok=True)
            shutil.move(a, b)
            if not in_delete: fix_file(b)
            moved += 1
    shutil.rmtree(src, ignore_errors=True)
    return moved, skipped

if __name__ == "__main__":
    pc = len(sys.argv) > 1 and sys.argv[1] == "pc"
    # 겹치는 번호가 있어 임시 이름을 거치지 않아도 됨(제목까지 포함한 이름이 모두 다름)
    for old, new in FOLDERS:
        m, k = move_folder(old, new)
        if m or k: print(f"{old}  ->  {new}   (옮김 {m}, 이미 있어 건너뜀 {k})")
    if pc:
        for f in ["make_series_txt.py", "make_upload_txt.py", "BGM_순서.txt", "LUMIVANI_PC노트북_동기화_설명서_1130.txt"]:
            p = os.path.join(HERE, f)
            if os.path.exists(p) and fix_file(p): print("글 고침:", f)
    print("끝")
