# moved_log.csv 를 거꾸로 따라가 옮긴 파일을 원래 자리로 되돌린다 (덮어쓰지 않음).
# 실행: python undo_moves.py        (미리보기)
#       python undo_moves.py --go   (되돌림)
import csv, os, shutil, sys
LOG = r"H:\LUMIVANI\LOCAL\_정리작업\moved_log.csv"
rows = list(csv.DictReader(open(LOG, newline="", encoding="utf-8-sig")))
ok = [r for r in reversed(rows) if os.path.exists(r["new"]) and not os.path.exists(r["original"])]
print("되돌릴 수 있는 파일", len(ok), "/", len(rows))
if "--go" in sys.argv:
    for r in ok:
        os.makedirs(os.path.dirname(r["original"]), exist_ok=True)
        shutil.move(r["new"], r["original"])
    print("되돌림 완료")
