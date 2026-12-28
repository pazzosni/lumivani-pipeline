# -*- coding: utf-8 -*-
"""카드뉴스 그림체 화면 뽑기 (창 없는 Edge). render.py sheet 이름 t,t,.. 칸수 너비 | render.py make → _build/v.mp4"""
import sys, os, json, asyncio, base64, subprocess, tempfile, time, io
import aiohttp
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(os.path.dirname(os.path.dirname(H))); T = json.load(open(os.path.join(H, "timeline.json"), encoding="utf-8")); NF = round(T["total"] * 30); EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
html = '<meta charset="utf-8"><style>@font-face{font-family:I;src:url("file:///%s")}*{margin:0}body{width:1080px;height:1920px;overflow:hidden}text{font-family:I;font-weight:800}</style><svg id="v" xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"></svg><script>const T=%s;</script><script>%s</script>' % (os.path.join(UP, "fonts", "Inter-ExtraBold.otf").replace("\\", "/").replace(" ", "%20"), json.dumps(T, ensure_ascii=False), open(os.path.join(H, "scene.js"), encoding="utf-8").read())
page = os.path.join(H, "_build", "p.html"); open(page, "w", encoding="utf-8").write(html)
bad = []
async def worker(k, idx, port, sink):
    tmp = tempfile.mkdtemp(); p = subprocess.Popen([EDGE, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", "--allow-file-access-from-files", "--force-device-scale-factor=1", "--window-size=1080,1920", f"--remote-debugging-port={port}", "--user-data-dir=" + tmp, "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        async with aiohttp.ClientSession() as s:
            for _ in range(60):
                try: tabs = await (await s.get(f"http://127.0.0.1:{port}/json")).json(); ws = [x for x in tabs if x["type"] == "page"][0]["webSocketDebuggerUrl"]; break
                except Exception: await asyncio.sleep(.25)
            async with s.ws_connect(ws, max_msg_size=0) as c:
                n = 0
                async def call(m, **a):
                    nonlocal n; n += 1; await c.send_json(dict(id=n, method=m, params=a))
                    while True:
                        r = json.loads((await c.receive()).data)
                        if r.get("id") == n:
                            if "error" in r or r["result"].get("exceptionDetails"): raise RuntimeError(json.dumps(r)[:800])
                            return r["result"]
                await call("Emulation.setDeviceMetricsOverride", width=1080, height=1920, deviceScaleFactor=1, mobile=False); await call("Page.navigate", url="file:///" + page.replace("\\", "/").replace(" ", "%20")); await asyncio.sleep(1.2)
                await call("Runtime.evaluate", expression="document.fonts.load('80px I').then(()=>document.fonts.ready).then(()=>1)", awaitPromise=True)
                for i in idx:
                    await call("Runtime.evaluate", expression=f"draw({i / 30:.5f});1"); 
                    for _ in range(12):                                  # 가끔 화면 아래에 다른 카드가 겹쳐 찍힘 → 맨 아래 띠가 배경색일 때만 통과
                        r = await call("Page.captureScreenshot", format="jpeg", quality=96); b = base64.b64decode(r["data"])
                        z = Image.open(io.BytesIO(b)).convert("RGB"); e = z.crop((0, 1835, 1080, 1920)).getextrema()
                        if z.size == (1080, 1920) and all(x[0] > 220 for x in e): break
                        bad.append(i); await asyncio.sleep(.03)
                    else: raise RuntimeError(f"{i}장 화면이 계속 깨짐")
                    await asyncio.to_thread(sink, k, i, b)
                try: await call("Browser.close")
                except Exception: pass
    finally: p.terminate()
async def go(jobs, sink): await asyncio.gather(*[worker(k, j, 9340 + k, sink) for k, j in enumerate(jobs) if j])
if sys.argv[1] == "sheet":
    ts = [float(x) for x in sys.argv[3].split(",")]; c = int(sys.argv[4]); w = int(sys.argv[5]); h = round(w * 16 / 9); o = Image.new("RGB", (c * w, -(-len(ts) // c) * h)); ix = [min(NF - 1, round(t * 30)) for t in ts]; got = {}
    asyncio.run(go([ix[k::4] for k in range(4)], lambda k, i, b: got.__setitem__(i, b)))
    for j, i in enumerate(ix): o.paste(Image.open(io.BytesIO(got[i])).convert("RGB").resize((w, h), Image.LANCZOS), (j % c * w, j // c * h))
    o.save(os.path.join(H, "preview", sys.argv[2]), quality=90)
else:
    N = 8; ed = [round(NF * k / N) for k in range(N + 1)]; t0 = time.time(); B = os.path.join(H, "_build")
    ps = [subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", "30", "-c:v", "mjpeg", "-i", "-", "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", "2", "-preset", "medium", "-crf", "15", "-r", "30", "-color_range", "tv", os.path.join(B, f"p{k}.mp4")], stdin=subprocess.PIPE) for k in range(N)]
    asyncio.run(go([list(range(ed[k], ed[k + 1])) for k in range(N)], lambda k, i, b: ps[k].stdin.write(b)))
    for p in ps: p.stdin.close(); assert p.wait() == 0
    open(os.path.join(B, "l.txt"), "w").write("".join(f"file 'p{k}.mp4'\n" for k in range(N))); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(B, "l.txt"), "-c", "copy", os.path.join(B, "v.mp4")], check=True); print("다시 찍은 장", sorted(set(bad))); print("화면 완성 %.0f초" % (time.time() - t0))
