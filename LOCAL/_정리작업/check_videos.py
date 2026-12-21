# moved_videos.csv 의 영상이 delete 폴더에 온전히 있는지 확인 (읽기만 함)
import csv, subprocess, os
FF = r"C:\Users\kms10\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin"
rows = list(csv.DictReader(open(r"H:\LUMIVANI\LOCAL\_정리작업\moved_videos.csv", encoding="utf-8-sig")))
out = []
for r in rows:
    p = r["new"]; res = {"original": r["original"], "new": p, "moved_at": r["moved_at"]}
    if not os.path.exists(p):
        res.update(size="", duration="", status="없음"); out.append(res); continue
    res["size"] = os.path.getsize(p)
    pr = subprocess.run([FF + r"\ffprobe.exe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    res["duration"] = pr.stdout.strip()
    tail = subprocess.run([FF + r"\ffmpeg.exe", "-v", "error", "-sseof", "-3", "-i", p, "-f", "null", "-"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    err = (pr.stderr + tail.stderr).strip()
    if res["size"] == 0: res["status"] = "0바이트"
    elif not res["duration"] or err: res["status"] = "이상: " + err.splitlines()[0][:120] if err else "이상: 길이 못 읽음"
    else: res["status"] = "정상"
    out.append(res)
with open(r"H:\LUMIVANI\LOCAL\_정리작업\moved_videos_check.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["original", "new", "moved_at", "size", "duration", "status"]); w.writeheader(); w.writerows(out)
print("total", len(out), "ok", sum(o["status"] == "정상" for o in out))
for o in out:
    if o["status"] != "정상": print(os.path.basename(o["new"]), o["size"], o["status"])
print("delete_folder_files", len(os.listdir(r"H:\LUMIVANI\LOCAL\delete")))
