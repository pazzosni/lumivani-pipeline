# ---------------------------------------------------------------- 실행
if __name__ == "__main__":
    os.makedirs(WORK, exist_ok=True); os.makedirs(FIN, exist_ok=True)
    print("길이 %.3f초 / 시작:" % TOTAL, {c: round(ST[c], 3) for c in ST})
    b = os.path.join(WORK, "base.mp4")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        if not os.path.exists(b) or (len(sys.argv) > 3 and sys.argv[3] == "rebase"): base()
        os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
        for t in map(float, sys.argv[2].split(",")):
            r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", b, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            overlay(Image.frombytes("RGB", (W, H), r), t).save(os.path.join(HERE, "preview", f"t{t:05.2f}.jpg"), quality=88)
        sys.exit()
    b = base(); wav = os.path.join(WORK, "mix.wav"); audio(wav)
    vid = os.path.join(WORK, "v.mp4")
    rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", b, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    i = 0
    while True:
        fr = rd.stdout.read(W * H * 3)
        if len(fr) < W * H * 3: break
        wr.stdin.write(overlay(Image.frombytes("RGB", (W, H), fr), i / FPS).tobytes()); i += 1
    wr.stdin.close(); wr.wait(); print("frames", i)
    out = os.path.join(FIN, f"{EP}_final.mp4"); g2 = LUFS - measure(wav)[0]
    for _ in range(6):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", f"volume={g2:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000",
                        "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out], check=True)
        I, P = measure(out)
        if abs(I - LUFS) < .25: break
        g2 += LUFS - I
    print(f"음량 {I:.1f} LUFS / 최대 {P:.1f} dBTP"); print("done", out)
