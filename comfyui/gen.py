# -*- coding: utf-8 -*-
"""루미·바니 컷 자동 생성기 (ComfyUI API). 사용법: 사용법_gen.txt"""
import argparse, json, os, random, re, shutil, subprocess, sys, time, urllib.request, urllib.error, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
WF = os.path.join(HERE, "workflows")
URL = "http://127.0.0.1:8188"
COMFY = r"D:\AI\ComfyUI_windows_portable"
MODELS = os.path.join(COMFY, "ComfyUI", "models")
OUTROOT = r"H:\AI\output"
SHEETS = r"H:\LUMIVANI\영상작업\44. 1214-01 가짜 연말 알바 공고 3가지"
LUMI = os.path.join(SHEETS, "1214-01_sheet_lumi_real.png")
BANI = os.path.join(SHEETS, "1214-01_sheet_bani_real.png")

TXT = json.load(open(os.path.join(HERE, "공통문장.json"), encoding="utf-8"))

def api(path, data=None, timeout=30):
    req = urllib.request.Request(URL + path, data=None if data is None else json.dumps(data).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read() or b"{}")

def alive():
    try:
        api("/system_stats", timeout=5); return True
    except (urllib.error.URLError, OSError):
        return False

def ensure_server():
    if alive(): return
    print("ComfyUI가 꺼져 있어 run_lumivani.bat 로 켭니다…", flush=True)
    subprocess.Popen(["cmd", "/c", "run_lumivani.bat"], cwd=COMFY, creationflags=subprocess.CREATE_NEW_CONSOLE)
    for _ in range(90):
        time.sleep(2)
        if alive(): return
    sys.exit("3분 안에 ComfyUI가 켜지지 않았습니다.")

def upload(path):
    """그림을 ComfyUI input 폴더로 올리고 이름을 돌려준다."""
    b = uuid.uuid4().hex
    name = "lumivani_%s%s" % (re.sub(r"[^A-Za-z0-9_-]", "", os.path.splitext(os.path.basename(path))[0]) or "img",
                              os.path.splitext(path)[1])
    body = (("--%s\r\nContent-Disposition: form-data; name=\"image\"; filename=\"%s\"\r\n"
             "Content-Type: application/octet-stream\r\n\r\n") % (b, name)).encode() + open(path, "rb").read() \
         + ("\r\n--%s--\r\n" % b).encode()
    req = urllib.request.Request(URL + "/upload/image", data=body,
                                 headers={"Content-Type": "multipart/form-data; boundary=" + b})
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    return (r.get("subfolder") + "/" if r.get("subfolder") else "") + r["name"]

def load(n):
    p = os.path.join(WF, n)
    if not os.path.exists(p): sys.exit("워크플로가 없습니다: " + p)
    return json.load(open(p, encoding="utf-8"))

def edit_prompt(who, scene):
    """장면 앞에 'close:' = 얼굴 클로즈업, 'free:' = 앉기·눕기 (둘 다 '두 발로 서서' 문장을 뺀다)."""
    t = TXT; scene = scene.strip(); shot = "stand"
    for k in ("close", "free"):
        if scene.lower().startswith(k + ":"): shot, scene = k, scene[len(k) + 1:].strip()
    head = {"lumi": t["루미_앞"], "bani": t["바니_단독_앞"], "both": t["루미_앞"] + " " + t["바니_동반_추가"]}[who]
    if shot != "stand": head = head.replace(t["서있음"], "")
    if shot == "close": return " ".join([t["클로즈업"], head, "Scene: " + scene, t["클로즈업_뒤"]])
    return " ".join([head, "Scene: " + scene, t["공통_뒤"]])

def build_edit(who, scene, seed, mode, w, h, prefix):
    g = load("qwen_edit_api.json")
    refs = {"lumi": [LUMI], "bani": [BANI], "both": [LUMI, BANI]}[who]
    g["image1"]["inputs"]["image"] = upload(refs[0])
    if len(refs) == 2:
        g["image2"] = {"class_type": "LoadImage", "inputs": {"image": upload(refs[1])}}
        for n in ("positive", "negative"): g[n]["inputs"]["image2"] = ["image2", 0]
    g["positive"]["inputs"]["prompt"] = edit_prompt(who, scene)
    g["latent"]["inputs"].update(width=w, height=h)
    k = g["sampler"]["inputs"]; k["seed"] = seed
    if mode == "quality": k.update(model=["cfgnorm", 0], steps=40, cfg=4.0)
    g["save"]["inputs"]["filename_prefix"] = prefix
    return g

def build_bg(prompt, seed, w, h, prefix):
    g = load("zimage_api.json")
    g["positive"]["inputs"]["text"] = prompt
    g["latent"]["inputs"].update(width=w, height=h)
    g["sampler"]["inputs"]["seed"] = seed
    g["save"]["inputs"]["filename_prefix"] = prefix
    return g

def build_video(image, prompt, seed, mode, w, h, frames, prefix):
    g = load("wan22_i2v_api.json")
    need = [("diffusion_models", g[n]["inputs"]["unet_name"]) for n in ("unet_high", "unet_low")]
    need += [("text_encoders", g["clip"]["inputs"]["clip_name"]), ("vae", g["vae"]["inputs"]["vae_name"])]
    if mode == "fast": need += [("loras", g[n]["inputs"]["lora_name"]) for n in ("lora_high", "lora_low")]
    miss = [os.path.join(*x) for x in need if not os.path.exists(os.path.join(MODELS, *x))]
    if miss: raise RuntimeError("Wan 2.2 모델 파일이 없습니다: " + ", ".join(miss))
    g["image"]["inputs"]["image"] = upload(image)
    g["positive"]["inputs"]["text"] = prompt
    g["i2v"]["inputs"].update(width=w, height=h, length=frames)
    g["sampler_high"]["inputs"]["noise_seed"] = seed
    if mode == "quality":
        g["shift_high"]["inputs"]["model"] = ["unet_high", 0]; g["shift_low"]["inputs"]["model"] = ["unet_low", 0]
        g["sampler_high"]["inputs"].update(steps=20, cfg=3.5, end_at_step=10)
        g["sampler_low"]["inputs"].update(steps=20, cfg=3.5, start_at_step=10, end_at_step=20)
    g["save"]["inputs"]["filename_prefix"] = prefix
    return g

def run(graph, limit=3600):
    """대기열에 넣고 끝날 때까지 기다린다. (파일목록, 실행초)"""
    try:
        pid = api("/prompt", {"prompt": graph, "client_id": "lumivani-gen"})["prompt_id"]
    except urllib.error.HTTPError as e:
        raise RuntimeError("ComfyUI가 거절: " + e.read().decode("utf-8", "replace")[:1500])
    t0 = time.time()
    while time.time() - t0 < limit:
        time.sleep(1)
        h = api("/history/" + pid).get(pid)
        if not h: continue
        st = h["status"]; ts = {m[0]: m[1].get("timestamp") for m in st["messages"]}
        if st["status_str"] != "success":
            raise RuntimeError(json.dumps(st["messages"][-1], ensure_ascii=False)[:1500])
        sec = (ts["execution_success"] - ts["execution_start"]) / 1000
        files = [os.path.join(OUTROOT, f["subfolder"], f["filename"]) for o in h["outputs"].values()
                 for v in o.values() if isinstance(v, list) for f in v if isinstance(f, dict) and f.get("type") == "output"]
        return files, sec
    raise RuntimeError("시간 초과 (대기열에는 남아 있을 수 있음): " + pid)

def unused(outdir, base, ext):
    """이미 있는 파일은 절대 덮어쓰지 않고 다음 후보 번호를 쓴다."""
    n = 1
    while os.path.exists(os.path.join(outdir, "%s_%02d%s" % (base, n, ext))): n += 1
    return os.path.join(outdir, "%s_%02d%s" % (base, n, ext))

def read_jobs(p):
    raw = open(p, encoding="utf-8-sig").read()
    if p.lower().endswith(".json"):
        d = json.loads(raw); return d["cuts"] if isinstance(d, dict) else d
    out = []
    for i, line in enumerate(raw.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"): continue
        a = [x.strip() for x in line.split("|")]
        if len(a) < 3: sys.exit("%d번째 줄 형식 오류 (컷 | 종류 | 내용): %s" % (i, line))
        c = {"cut": a[0], "type": a[1], "scene": a[-1]}
        if a[1] == "video":
            if len(a) != 4: sys.exit("%d번째 줄: video 는 '컷 | video | 그림경로 | 움직임'" % i)
            c["image"] = a[2]
        out.append(c)
    return out

def main():
    ap = argparse.ArgumentParser(description="루미·바니 컷 생성")
    ap.add_argument("jobs", help="프롬프트 파일 (.txt 또는 .json)")
    ap.add_argument("--ep", required=True, help="편번호, 예: 1216-01")
    ap.add_argument("--out", required=True, help="저장할 편 폴더")
    ap.add_argument("-n", type=int, default=2, help="컷마다 후보 수 (기본 2)")
    ap.add_argument("--quality", action="store_true", help="품질판 (느림). 없으면 빠른판")
    ap.add_argument("--cuts", help="이 컷만, 예: 01,05")
    ap.add_argument("--size", default=None, help="가로x세로. 기본 그림 768x1344, 영상 720x1280")
    ap.add_argument("--frames", type=int, default=81, help="영상 프레임 수 (81=약 5초)")
    ap.add_argument("--seed", type=int, help="시드 고정 (후보마다 +1)")
    ap.add_argument("--dry-run", action="store_true", help="만들지 않고 프롬프트만 보기")
    a = ap.parse_args()
    jobs = read_jobs(a.jobs); mode = "quality" if a.quality else "fast"
    if a.cuts:
        keep = {c.strip() for c in a.cuts.split(",")}; jobs = [j for j in jobs if str(j["cut"]) in keep]
    for j in jobs:
        if j["type"] not in ("lumi", "bani", "both", "bg", "video"): sys.exit("모르는 종류: %s (컷 %s)" % (j["type"], j["cut"]))
    if a.dry_run:
        for j in jobs: print(j["cut"], j["type"], "→", j["scene"] if j["type"] in ("bg", "video") else edit_prompt(j["type"], j["scene"]))
        return
    ensure_server(); os.makedirs(a.out, exist_ok=True); fails = 0
    for j in jobs:
        kind = j["type"]; base = "%s_%s" % (a.ep, j["cut"]); prefix = "lumivani/%s/%s" % (a.ep, j["cut"])
        w, h = map(int, (a.size or ("720x1280" if kind == "video" else "768x1344")).lower().split("x"))
        for i in range(int(j.get("n", a.n))):
            seed = (a.seed + i) if a.seed is not None else random.randrange(2**48)
            try:
                if kind == "video": g = build_video(j["image"], j["scene"], seed, mode, w, h, a.frames, prefix)
                elif kind == "bg": g = build_bg(j["scene"], seed, w, h, prefix)
                else: g = build_edit(kind, j["scene"], seed, mode, w, h, prefix)
                files, sec = run(g)
                for f in files:
                    dst = unused(a.out, base, os.path.splitext(f)[1]); shutil.copy2(f, dst)
                    print("완료 %s  %.1f초  seed=%d" % (dst, sec, seed), flush=True)
            except Exception as e:
                fails += 1; print("실패 컷 %s: %s" % (j["cut"], e), flush=True)
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
