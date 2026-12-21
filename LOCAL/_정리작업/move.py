# labels.csv 판정대로 사진_원본의 파일을 옮긴다 (지우지 않음). 모든 이동은 moved_log.csv 에 기록.
#   영상                          -> delete\
#   개인정보 사진                 -> delete\
#   음식 아님(N)                  -> delete\
#   제외(travel/home/delivery/work/unknown=가게 이름 확인 불가) -> delete\제외_여행_집밥_배달_직장\
#   판단보류(food ? 또는 exclude ?) -> 사진_원본\_확인필요\
#   가게 후보 사진                -> 그대로 둠
# 실행: python move.py        (미리보기, 옮기지 않음)
#       python move.py --go   (실제로 옮김)
# 되돌리기: python undo_moves.py
import csv, os, re, shutil, sys
from datetime import datetime

SRC = r"H:\LUMIVANI\LOCAL\사진_원본"
OUT = r"H:\LUMIVANI\LOCAL\_정리작업"
DEL = r"H:\LUMIVANI\LOCAL\delete"
EXC = os.path.join(DEL, "제외_여행_집밥_배달_직장")
CHK = os.path.join(SRC, "_확인필요")
VID = {".mp4", ".mov", ".m4v", ".avi", ".3gp", ".mkv", ".webm"}
PERSONAL = re.compile(r"개인정보|이메일|명찰")
GO = "--go" in sys.argv

def read(name):
    with open(os.path.join(OUT, name), newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

photos = {p["id"]: p for p in read("photos.csv")}
labels = {r["id"]: r for r in read("labels.csv")}

plan = []
for root, dirs, names in os.walk(SRC):
    dirs[:] = [d for d in dirs if not d.startswith("_")]
    for n in names:
        if os.path.splitext(n)[1].lower() in VID:
            plan.append((os.path.join(root, n), DEL, "영상", ""))
for i, p in photos.items():
    full = os.path.join(SRC, p["file"])
    if not os.path.exists(full):
        continue
    r = labels.get(i)
    if r is None:
        continue  # 아직 판정 안 된 사진은 그대로
    if PERSONAL.search(r.get("note", "")):
        plan.append((full, DEL, "개인정보", i))
    elif r["food"] == "N":
        plan.append((full, DEL, "음식아님", i))
    elif r.get("exclude") in ("travel", "home", "delivery", "work", "unknown"):
        plan.append((full, EXC, r["exclude"], i))
    elif r["food"] == "?" or r.get("exclude") == "?":
        plan.append((full, CHK, "판단보류", i))

def target(folder, name):
    stem, ext = os.path.splitext(name)
    dst, n = os.path.join(folder, name), 1
    while os.path.exists(dst):
        dst = os.path.join(folder, f"{stem}_{n}{ext}"); n += 1
    return dst

counts = {}
for _, _, why, _ in plan:
    counts[why] = counts.get(why, 0) + 1
print("미리보기" if not GO else "이동", counts, "합계", len(plan))
if GO:
    log = os.path.join(OUT, "moved_log.csv")
    new = not os.path.exists(log)
    with open(log, "a", newline="", encoding="utf-8-sig" if new else "utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["original", "new", "reason", "id", "moved_at"])
        if new:
            w.writeheader()
        for src, folder, why, i in plan:
            os.makedirs(folder, exist_ok=True)
            if os.path.getsize(src) == 0:
                print("0바이트라 건너뜀", src); continue
            dst = target(folder, os.path.basename(src))
            shutil.move(src, dst)
            w.writerow({"original": src, "new": dst, "reason": why, "id": i,
                        "moved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
            f.flush()
    left = sum(len(fs) for r_, d_, fs in os.walk(SRC) if "_확인필요" not in r_)
    print("사진_원본에 남은 파일(_확인필요 제외)", left)
