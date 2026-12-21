# ---------------------------------------------------------------- 1) 클립 잇기 (보간본 → 1080x1920)
def base():
    out = os.path.join(WORK, "base.mp4")
    ins, f = [], ""
    for i, (c, s0, _) in enumerate(CLIPS):
        src = os.path.join(WORK, f"보간_{c}.mp4")
        if not os.path.exists(src):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, f"{EP}_{c}.mp4"), "-vf",
                            "minterpolate=fps=32:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,setpts=N/30/TB",
                            "-r", "30", "-an", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", src], check=True)
        ins += ["-i", src]
        f += (f"[{i}:v]fps=30,trim=start_frame={round(s0 * 32)},setpts=PTS-STARTPTS,tpad=start_mode=clone:start_duration={FZ.get(c, 0)}:stop_mode=clone:stop_duration=1,"
              f"trim=end_frame={NF[c]},setpts=PTS-STARTPTS,scale={W}:{H}:flags=lanczos,setsar=1[v{i}];")
    n = len(CLIPS); f += "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1[v]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", f, "-map", "[v]", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", out], check=True)
    return out

