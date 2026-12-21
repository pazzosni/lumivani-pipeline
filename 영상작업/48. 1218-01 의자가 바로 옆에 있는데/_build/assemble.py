# build_1218.py 조립: _build/p_*.py + 원래 부품(parts_*.py) + 설정(cfg.py)
import sys
B="_build/"
r=lambda f:open(B+f,encoding="utf-8").read()
cfg={}; exec(r("cfg.py"),cfg)
s=r("p_head.py")+r("p_base.py")+r("parts_tag.py")+"\n"+r("parts_bub.py")+"\n"+r("p_over.py")+r("parts_sfx.py")+"\n"+r("p_audio.py")+r("parts_meas.py")+"\n"+r("p_main.py")
for k in ("CLIPS","SP","FZ","BUBBLES","BANI","DOT","SFX"):
    s=s.replace(f"__{k}__",cfg[k])
s=s.replace("SFX_SPEC = ","CRICKET_T0 = "+cfg["CRICKET"]+"\nSFX_SPEC = ")
open("build_1218.py","w",encoding="utf-8").write(s); print("written")
