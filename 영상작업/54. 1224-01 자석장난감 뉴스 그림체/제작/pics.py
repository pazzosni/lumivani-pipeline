# -*- coding: utf-8 -*-
"""배경·몸 그림 뽑기 (Z-Image-Turbo). 다른 작업이 대기열·프로세스에 없을 때만 한 장씩 넣는다.  python pics.py [이름,이름] [장수] [최대대기분]"""
import os, sys, json, time, random, shutil, subprocess
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "후보")
G = " Photorealistic, natural soft studio lighting, the whole background is one flat solid pure chroma key green color, no shadows on the background, no text, no logo, no printed letters on clothes."
BG = " Photorealistic photograph, shallow depth of field, soft blurred background, no people, no text, no letters, no signs, no logos."
HB = " The person has a completely shaved bald head."
A = "a slim Korean man in his thirties in a plain cozy cream cable knit sweater"
C = "a Korean man news anchor in a well fitted plain dark navy suit jacket, white dress shirt and plain dark red necktie"
D = "a Korean man doctor in a clean plain white doctor coat over a light blue shirt, black stethoscope around the neck"
E = "a young Korean woman news reporter in a plain camel beige trench coat over a black turtleneck"
W = "Front view of %s, waist up, %s, facing the camera." 
J = {
 "bg_studio": (1088, 1920, "Vertical photo inside a modern television news studio, large curved dark blue video wall with soft abstract blue light patterns and thin red accent light strips, glossy dark floor, studio spotlights on the ceiling, dramatic, eye level view." + BG),
 "bg_store": (1088, 1920, "Vertical photo on a city sidewalk at night in winter in front of a big bright toy store window full of colorful toys, teddy bears and toy blocks and gift boxes, small Christmas lights, wet pavement reflections, eye level view." + BG),
 "bg_living": (1088, 1920, "Vertical photo of a cozy living room at night with a decorated Christmas tree with glowing lights and many wrapped gift boxes under the tree on the right side, sofa, eye level view." + BG),
 "bg_hosp": (1088, 1920, "Vertical photo inside a modern clean hospital consultation room, cool white and teal light, medical equipment, eye level view." + BG),
 "bg_er": (1088, 1920, "Vertical photo of a hospital emergency entrance at night, wide glass automatic doors, bright white light inside, an ambulance with glowing red lights parked at the right, wet ground reflecting red light, eye level view." + BG),
 "desk": (1152, 768, "A modern television news anchor desk, straight front view, glossy dark navy blue front panel with one thin glowing red light strip and a silver edge, white glossy flat table top, the desk spans the full width of the image, completely plain without any letters." + G),
 "C_clasp": (1024, 1024, W % (C, "both hands folded together in front of the stomach") + HB + G),
 "C_show": (1024, 1024, W % (C, "one arm raised to the side at shoulder height with an open palm presenting something beside, the other arm down") + HB + G),
 "C_stop": (1024, 1024, W % (C, "one hand raised in front of the chest with an open palm toward the camera like a warning, the other arm down") + HB + G),
 "E_mic": (1024, 1024, W % (E, "holding a plain black microphone in one hand at chest height, the other arm down") + HB + G),
 "E_mic2": (1024, 1024, W % (E, "holding a plain black microphone in one hand at chest height, the other hand raised to the side with an open palm presenting something") + HB + G),
 "A_ball": (1024, 1024, W % (A, "holding one small smooth matte purple ball the size of a grape between thumb and finger of one hand raised at chest height, the other arm down") + HB + G),
 "D_show": (1024, 1024, W % (D, "one arm raised to the side at shoulder height with an open palm presenting something beside, the other arm down") + HB + G),
 "D_stop": (1024, 1024, W % (D, "one hand raised in front of the chest with an open palm toward the camera like a warning, the other arm down") + HB + G),
}
def busy():
    try: q = gen.api("/queue", timeout=60)
    except OSError: return "ComfyUI 응답 없음"
    if q["queue_running"] or q["queue_pending"]: return f"대기열 {len(q['queue_running'])}+{len(q['queue_pending'])}"
    r = subprocess.run(["powershell", "-NoProfile", "-c", "Get-CimInstance Win32_Process -Filter \"name like 'python%'\" | %{ $_.CommandLine }"], capture_output=True, text=True, errors="replace").stdout
    o = [l for l in r.splitlines() if any(k in l for k in ("vid2.py", " gen.py", "sceneedit.py", "fixface.py", "train_", "eval_lora"))]
    return "다른 작업 " + o[0][-60:] if o else None
if __name__ == "__main__":
    ks = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] != "all" else list(J); n = int(sys.argv[2]) if len(sys.argv) > 2 else 3; lim = float(sys.argv[3]) if len(sys.argv) > 3 else 60
    t0 = time.time(); log = open(os.path.join(H, "후보", "기록.txt"), "a", encoding="utf-8")
    def idle(first):
        ok = 0
        while ok < 1:
            b = busy()
            if b:
                if (time.time() - t0) / 60 > lim: sys.exit("시간 초과, 아직 사용 중: " + b)
                print(time.strftime("%H:%M"), "대기:", b, flush=True); ok = 0; time.sleep(20)
            else: ok += 1; time.sleep(5 if first else 0)
    idle(True); print(time.strftime("%H:%M"), "시작", flush=True)
    for r in range(n):
        for k in ks:
            if r: pass
            idle(False); w, h, p = J[k]; sd = random.randrange(2 ** 48)
            try: fs, sec = gen.run(gen.build_bg(p, sd, w, h, "lumivani/1224-01/" + k))
            except Exception as e: print("실패", k, str(e)[:200], flush=True); continue
            dst = gen.unused(OUT, k, ".png"); shutil.copy2(fs[0], dst); log.write(f"{os.path.basename(dst)} seed={sd}\n"); log.flush(); print(os.path.basename(dst), f"{sec:.1f}초", flush=True)
