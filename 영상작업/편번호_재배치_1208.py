# 편번호 재배치 (2026-12-08 10:52 사용자 지시: "일단 목요일까지는 회의대로 진행. 금요일만 꽁트영상 제작.")
#   뉴스 3팁 첫 편(왓츠앱)        1209-01 -> 1208-01  (12/8 화 업로드)
#   선물상자 깜짝쇼 부부꽁트       1208-01 -> 1211-01  (12/11 금 업로드)
# 사용(Git Bash, 노트북):  cd /c/LUMIVANI/영상작업 && python 편번호_재배치_1208.py
#   폴더 이름·파일 이름·글 파일 안의 편번호와 날짜를 바꿈. 여러 번 실행해도 안전.
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
TEXT_EXT = (".txt", ".py", ".md", ".json", ".sh", ".bat")

JOBS = [  # 꽁트에서 1208-01을 먼저 떼어 낸 뒤 뉴스에 1208-01을 붙임
    (["39. 1208-01 선물상자 깜짝쇼 부부꽁트"], "39. 1211-01 선물상자 깜짝쇼 부부꽁트",
     [("1208-01", "1211-01")], [("2026-12-08(화)", "2026-12-11(금)")]),
    (["40. 1209-01 왓츠앱 구형아이폰 로그아웃 3가지"], "40. 1208-01 왓츠앱 구형아이폰 로그아웃 3가지",
     [("1209-01", "1208-01")], [("2026-12-09(수)", "2026-12-08(화)")]),
]

def fix_text(path, pairs):
    if not path.lower().endswith(TEXT_EXT): return
    try: s = open(path, "rb").read().decode("utf-8")
    except Exception: return
    t = s
    for a, b in pairs: t = t.replace(a, b)
    if t != s: open(path, "wb").write(t.encode("utf-8"))

def merge(old, new):
    src, dst = os.path.join(HERE, old), os.path.join(HERE, new)
    if os.path.isdir(src) and not os.path.exists(dst): os.rename(src, dst)
    elif os.path.isdir(src):
        for root, _, files in os.walk(src):
            for f in files:
                b = os.path.join(dst, os.path.relpath(root, src), f)
                if not os.path.exists(b): os.makedirs(os.path.dirname(b), exist_ok=True); shutil.move(os.path.join(root, f), b)
        shutil.rmtree(src, ignore_errors=True)

def rename_inside(dst, codes, texts):
    for root, _, files in os.walk(dst):
        for f in files:
            a = os.path.join(root, f); nf = f
            for x, y in codes: nf = nf.replace(x, y)
            b = os.path.join(root, nf)
            if b != a:
                if os.path.exists(b): os.remove(a); continue
                os.rename(a, b)
            fix_text(b, codes + texts)

if __name__ == "__main__":
    for olds, new, codes, texts in JOBS:
        for old in olds: merge(old, new)
        dst = os.path.join(HERE, new)
        if not os.path.isdir(dst): print("폴더 없음:", new); continue
        rename_inside(dst, codes, texts); print(f"{' / '.join(olds)}  ->  {new}")
    # 뉴스편 썸네일을 final 폴더에도 둠(업로드할 때 한곳에서 고르게)
    n = os.path.join(HERE, "40. 1208-01 왓츠앱 구형아이폰 로그아웃 3가지")
    a, b = os.path.join(n, "1208-01_thumb.jpg"), os.path.join(n, "final", "1208-01_thumb.jpg")
    if os.path.exists(a) and not os.path.exists(b): shutil.copy2(a, b); print("썸네일 복사: final\\1208-01_thumb.jpg")
    p = os.path.join(HERE, "BGM_순서.txt")
    if os.path.exists(p):
        s = open(p, "rb").read().decode("utf-8")
        t = s.replace(" 1209-01  5번 summers-here   (기본 12dB, 2026-12-07 조립 — 뉴스 3팁 첫 편(12/9로 미룸)",
                      " 1208-01  5번 summers-here   (기본 12dB, 2026-12-07 조립 — 뉴스 3팁 첫 편(12/8 업로드)")
        if t != s: open(p, "wb").write(t.encode("utf-8")); print("글 고침: BGM_순서.txt")
    print("끝")
