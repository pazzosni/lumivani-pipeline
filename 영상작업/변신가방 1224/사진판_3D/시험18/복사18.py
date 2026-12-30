import os,shutil,sys
from concurrent.futures import ThreadPoolExecutor
S=os.path.abspath('../시험17'); D=os.path.abspath('.')
R=list(range(78,107))+list(range(197,202)); X=list(range(78,111))+list(range(178,241))
if sys.argv[1]=='code':
    for n in os.listdir(S):
        p=os.path.join(S,n)
        if os.path.isfile(p) and not n.lower().endswith(('.mp4','.zip','.log','.jpg','.flag')) and not n.startswith('점검'): shutil.copy2(p,os.path.join(D,n))
    for n in ('terms13.py','fx13.py'): shutil.copy2(os.path.join(D,'새파일',n),os.path.join(D,n))
    os.makedirs('hd11',exist_ok=True); os.makedirs('ps',exist_ok=True)
else:
    J=[]
    for d,e,sk in (('key','key',[]),('keyok','keyok',[]),('smoke','smoke',R),('hd12','hd12',R),('hd17g','hd18g',X),('ps','ps',range(197,202)),('ps_old','ps_old',[])):
        os.makedirs(e,exist_ok=True); sk={'%04d'%f for f in sk}
        J+=[(os.path.join(S,d,n),os.path.join(D,e,n)) for n in os.listdir(os.path.join(S,d)) if n[:4] not in sk and not (d=='ps' and n=='names.txt')]
    def c(j):
        if not os.path.exists(j[1]) or os.path.getsize(j[1])!=os.path.getsize(j[0]): shutil.copy2(*j)
    with ThreadPoolExecutor(4) as p: list(p.map(c,J))
    print('복사끝',len(J))
