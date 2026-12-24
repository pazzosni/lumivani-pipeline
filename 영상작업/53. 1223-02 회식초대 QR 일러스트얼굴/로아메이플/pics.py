# -*- coding: utf-8 -*-
"""배경·몸 그림 뽑기 (Z-Image-Turbo). 다른 작업이 대기열·프로세스에 없을 때만 한 장씩 넣는다.  python pics.py [이름,이름] [장수] [최대대기분]"""
import os, sys, json, time, random, shutil, subprocess
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "후보")
G = " Photorealistic, natural soft studio lighting, the whole background is one flat solid pure chroma key green color, no shadows on the background, no text, no logo, no printed letters on clothes."
BG = " Photorealistic photograph, shallow depth of field, soft blurred background, no people, no text, no letters, no signs, no logos."
HB = " The person has a completely shaved bald head."
A, Bm, C, D, E, F = ("a slim young Korean man in a plain heather gray hoodie", "a young Korean man in a plain navy blue varsity jacket with cream sleeves over a white t-shirt", "a Korean man in a plain black blazer over a plain burnt orange t-shirt",
  "a Korean man in a plain royal blue suit jacket over a plain white t-shirt", "a young Korean woman in a plain mustard yellow knit sweater", "a young Korean man in a plain dark red flannel shirt over a white t-shirt")
J = {
 # ---- 배경 (1152x1088) ----
 "bg1": (1152, 1088, "Inside a modern Korean PC bang internet cafe, rows of gaming desks with monitors glowing in soft plain blue and purple light, black gaming chairs, ambient ceiling LED lights, eye level view." + BG),
 "bg2": (1152, 1088, "Inside a gloomy dark Korean PC bang internet cafe at night, most monitors turned off, cold gray desaturated tones, empty, dim light, melancholic mood, eye level view." + BG),
 "bg3": (1152, 1088, "A dark nearly abandoned Korean PC bang internet cafe, wide central aisle leading to a bright exit door in the distance, many empty black gaming chairs on both sides, monitors off, cold bluish gray tones." + BG),
 "bg4": (1152, 1088, "A bright sunny maple forest path in autumn, brilliant red and orange maple leaves, warm golden sunlight, fallen leaves covering the wide path, cheerful." + BG),
 "bg5": (1152, 1088, "A large theater stage at a big show, warm orange and amber stage lights and light beams, one huge blank plain glowing pale orange rectangular screen at the back center of the stage, light haze, viewed from the front rows." + BG),
 "bg7": (1152, 1088, "A large theater stage at a big show, deep blue stage lights, one strong white spotlight beam shining down on the empty center of the stage, light haze, dramatic, viewed from the front." + BG),
 "bg8": (1152, 1088, "Inside a dark concert arena filled with blue light, thousands of tiny glowing blue light sticks as soft bokeh dots in the far background, blue light beams, haze." + BG),
 "bg9": (1152, 1088, "Inside a bright cheerful modern Korean PC bang internet cafe, warm bright daylight lighting, rows of gaming desks with monitors glowing in plain light blue, colorful LED lights, lively and clean, eye level view." + BG),
 "part": (1152, 768, "A low black office cubicle partition wall with a smooth metal top edge spanning the full width of the image, straight front view, the partition fills the lower half of the image, empty flat green above it." + G),
 # ---- 몸 ----
 "A_back": (1024, 1024, f"Back view of {A} sitting in a black gaming chair, seen directly from behind, head and shoulders and upper back, centered." + HB + G),
 "A_back2": (1024, 1024, f"Back view of {A}, standing, seen directly from behind, head and shoulders and upper back, centered." + HB + G),
 "B_peek": (1024, 1024, f"Front view of {Bm}, waist up, leaning forward excitedly toward the camera, both hands raised beside the chest with open palms, facing the camera." + HB + G),
 "A_type": (1152, 960, f"Straight front view of {A} sitting behind a wide black desk, both hands typing on a black keyboard that lies on the desk, facing the camera, waist up, the desk spans the full width at the bottom." + HB + G),
 "F_back": (768, 1280, f"Full body back view of {F} and jeans, wearing a plain black backpack, walking away from the camera, seen directly from behind." + HB + G),
 "E_back": (768, 1280, f"Full body back view of {E} and jeans, wearing a plain beige backpack, walking away from the camera, seen directly from behind." + HB + G),
 "B_back": (768, 1280, f"Full body back view of {Bm} and black pants, wearing a plain gray backpack, walking away from the camera, seen directly from behind." + HB + G),
 "F_walk": (768, 1280, f"Full body front view of {F} and jeans, happily walking toward the camera, both fists raised at chest height in excitement." + HB + G),
 "E_walk": (768, 1280, f"Full body front view of {E} and jeans, happily walking toward the camera, one arm raised high waving." + HB + G),
 "B_walk": (768, 1280, f"Full body front view of {Bm} and black pants, happily walking toward the camera, one fist raised up in the air." + HB + G),
 "C_mic": (1024, 1024, f"Front view of {C}, waist up, giving a presentation, holding a black microphone in one hand at chest height, the other hand open in a welcoming gesture, facing the camera." + HB + G),
 "D_mic": (1024, 1024, f"Front view of {D}, waist up, holding a black microphone in one hand at chest height, the other hand in a firm fist at chest height, facing the camera." + HB + G),
 "E_phone": (1024, 1024, f"Front view of {E}, waist up, holding a black smartphone with both hands at chest height, facing the camera." + HB + G),
 "F_cheer": (1024, 1024, f"Front view of {F}, waist up, cheering at a concert, one arm raised holding a glowing blue light stick, facing the camera." + HB + G),
 "E_cheer": (1024, 1024, f"Front view of {E}, waist up, cheering at a concert, one arm raised holding a glowing blue light stick, facing the camera." + HB + G),
 "A_cheer": (1024, 1024, f"Front view of {A}, waist up, cheering at a concert, one arm raised holding a glowing blue light stick, facing the camera." + HB + G),
 "B_thumb": (1024, 1024, f"Front view of {Bm}, waist up, giving a thumbs up with one hand at chest height, facing the camera." + HB + G),
 "C_arms": (1024, 1024, f"Front view of {C}, waist up, arms crossed confidently, facing the camera." + HB + G),
 "D_arms": (1024, 1024, f"Front view of {D}, waist up, arms crossed confidently, facing the camera." + HB + G),
 "A_pop": (1024, 1024, f"Front view of {A}, waist up, holding a plain red and white striped popcorn bucket full of popcorn with both hands at chest height, facing the camera." + HB + G),
 "B_pop": (1024, 1024, f"Front view of {Bm}, waist up, holding a large plain solid red bucket with a completely blank smooth surface, full of popcorn, with both hands at chest height, facing the camera." + HB + G),
}
def busy():
    try: q = gen.api("/queue", timeout=60)
    except OSError: return "ComfyUI 응답 없음"
    if q["queue_running"] or q["queue_pending"]: return f"대기열 {len(q['queue_running'])}+{len(q['queue_pending'])}"
    r = subprocess.run(["powershell", "-NoProfile", "-c", "Get-CimInstance Win32_Process -Filter \"name like 'python%'\" | %{ $_.CommandLine }"], capture_output=True, text=True, errors="replace").stdout
    o = [l for l in r.splitlines() if any(k in l for k in ("vid2.py", "gen.py", "sceneedit.py", "fixface.py", "train"))]
    return "다른 작업 " + o[0][-60:] if o else None
if __name__ == "__main__":
    ks = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] != "all" else list(J); n = int(sys.argv[2]) if len(sys.argv) > 2 else 3; lim = float(sys.argv[3]) if len(sys.argv) > 3 else 60
    t0 = time.time(); log = open(os.path.join(H, "후보", "기록.txt"), "a", encoding="utf-8")
    def idle(first):
        ok = 0
        while ok < (3 if first else 1):
            b = busy()
            if b:
                if (time.time() - t0) / 60 > lim: sys.exit("시간 초과, 아직 사용 중: " + b)
                print(time.strftime("%H:%M"), "대기:", b, flush=True); ok = 0; time.sleep(300 if first and lim > 5 else 20)
            else: ok += 1; time.sleep(5 if first else 0)
    idle(True); print(time.strftime("%H:%M"), "시작", flush=True)
    for r in range(n):
        for k in ks:
            if r: pass
            idle(False); w, h, p = J[k]; sd = random.randrange(2 ** 48)
            try: fs, sec = gen.run(gen.build_bg(p, sd, w, h, "lumivani/1223-02_loamaple/" + k))
            except Exception as e: print("실패", k, str(e)[:200], flush=True); continue
            dst = gen.unused(OUT, k, ".png"); shutil.copy2(fs[0], dst); log.write(f"{os.path.basename(dst)} seed={sd}\n"); log.flush(); print(os.path.basename(dst), f"{sec:.1f}초", flush=True)
