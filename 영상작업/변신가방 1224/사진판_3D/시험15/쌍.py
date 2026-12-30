"""용어 켠 장/끈 장 짝. python 쌍.py [gpu]  → 용어쌍\<글자>_켬|끔\장.png"""
import os,sys,subprocess
H=os.path.dirname(os.path.abspath(__file__))
for c,f in(("N",199),("B",170),("R",240),("A",300),("H",48),("D",300),("W",300),("S",48),("P",199),("P",79),("V",79),("V",560)):
    for t in("끔","켬"): subprocess.run([sys.executable,"r12.py","base",f"용어쌍/{c}_{t}","1080",f"[{f}]","0","1"]+sys.argv[1:],cwd=H,env={**os.environ,"OFF":c if t=="끔" else ""})
