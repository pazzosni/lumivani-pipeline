# 편번호 재배치 (2026-12-07 22:11 사용자 지시: "뉴스편을 뒤로 미룰거야 에피6까진 올라가야하는 거니까")
#   미니 드라마 EP.6   1205-01 -> 1207-01  (12/7 월 업로드, 시즌 1 끝)
#   뉴스 3팁 첫 편     1207-01 -> 1209-01  (12/9 수 업로드로 미룸)
#   선물상자 깜짝쇼 부부꽁트  1207-01 -> 1208-01  (12/8 화)  — 22:14 사용자 지정
# 사용(Git Bash, 노트북):  cd /c/LUMIVANI/영상작업 && python 편번호_재배치_1207.py
#   폴더 이름·파일 이름·글 파일 안의 편번호와 날짜를 바꿈. 여러 번 실행해도 안전.
import os, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
TEXT_EXT = (".txt", ".py", ".md", ".json", ".sh", ".bat")

JOBS = [  # (옛 폴더들, 새 폴더, [(옛 편번호, 새 편번호)], [(옛 글, 새 글)])
    (["40. 1207-01 왓츠앱 구형아이폰 로그아웃 3가지", "40. 1208-01 왓츠앱 구형아이폰 로그아웃 3가지"], "40. 1209-01 왓츠앱 구형아이폰 로그아웃 3가지",
     [("1207-01", "1209-01"), ("1208-01", "1209-01")], [("2026-12-07(월)", "2026-12-09(수)"), ("2026-12-08(화)", "2026-12-09(수)")]),
    (["39. 1207-01 선물상자 깜짝쇼 부부꽁트"], "39. 1208-01 선물상자 깜짝쇼 부부꽁트",
     [("1207-01", "1208-01")], [("2026-12-07(월)", "2026-12-08(화)")]),
    (["38. 1205-01 미니드라마 EP6 계정점검"], "38. 1207-01 미니드라마 EP6 계정점검",
     [("1205-01", "1207-01"), ("1207-02", "1207-01")], [("(업로드 12/5, 시즌 1 끝)", "(업로드 12/7, 시즌 1 끝)")]),
]

def fix_text(path, pairs):
    if not path.lower().endswith(TEXT_EXT): return
    try: s = open(path, "rb").read().decode("utf-8")
    except Exception: return
    t = s
    for a, b in pairs: t = t.replace(a, b)
    if t != s: open(path, "wb").write(t.encode("utf-8"))

def run(olds, new, codes, texts):
    for old in olds: merge(old, new)
    dst = os.path.join(HERE, new)
    if not os.path.isdir(dst): print("폴더 없음:", new); return
    rename_inside(dst, codes, texts); print(f"{' / '.join(olds)}  ->  {new}")

def merge(old, new):
    src, dst = os.path.join(HERE, old), os.path.join(HERE, new)
    if os.path.isdir(src) and not os.path.exists(dst): os.rename(src, dst)
    elif os.path.isdir(src):   # 둘 다 있으면 옛 폴더 내용을 새 폴더로 합침(있는 파일은 그대로)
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
                if os.path.exists(b): os.remove(a); continue   # 1207-02_* 같은 중복 사본은 지움
                os.rename(a, b)
            fix_text(b, codes + texts)

if __name__ == "__main__":
    for job in JOBS: run(*job)   # 뉴스·꽁트에서 1207-01을 먼저 떼어 낸 뒤 EP.6에 1207-01을 붙임
    p = os.path.join(HERE, "BGM_순서.txt")
    if os.path.exists(p):
        s = open(p, "rb").read().decode("utf-8")
        t = s.replace(" 1208-01  5번 summers-here   (기본 12dB, 2026-12-07 조립 — 뉴스 3팁 첫 편(12/8로 미룸)",
                      " 1209-01  5번 summers-here   (기본 12dB, 2026-12-07 조립 — 뉴스 3팁 첫 편(12/9로 미룸)")
        t = t.replace(" 1207-01  5번 summers-here   (기본 12dB, 2026-12-07 조립 — 뉴스 3팁 첫 편",
                      " 1209-01  5번 summers-here   (기본 12dB, 2026-12-07 조립 — 뉴스 3팁 첫 편(12/9로 미룸)")
        t = t.replace(" 1205-01  4번 owies-ukulele   (18dB — 미니 드라마 EP.6, ep.py 기준)",
                      " 1207-01  4번 owies-ukulele   (18dB, 2026-12-07 조립 — 미니 드라마 EP.6, 그림 훅 1.6초 동안은 BGM 없이)")
        if t != s: open(p, "wb").write(t.encode("utf-8")); print("글 고침: BGM_순서.txt")
    print("끝")
