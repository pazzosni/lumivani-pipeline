# 사용: python3 _mark.py hcu hcub ...  → Flow프롬프트.txt의 해당 그림에 (생성함) 표시
import sys,re,os
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'1119-01_Flow프롬프트.txt'); s=open(p,encoding='utf-8').read()
for n in sys.argv[1:]:
    s=re.sub(rf'^(\d+\) 1119-01_{n}\.jpg(?!.*\(생성함\)).*)$', r'\1   ✅ (생성함)', s, flags=re.M)
    s=re.sub(rf'^(\s*\d+\s+{n}\s+(?:새로 생성|편집)\s+(?!.*\(생성함\)).*)$', r'\1   ✅ (생성함)', s, flags=re.M)
open(p,'w',encoding='utf-8').write(s)
