import sys,os
s=open('r12.py',encoding='utf-8').read(); s=s[:s.index('for f_ in FR_:')]
s+='''
zC=[];zR=[]
RO=[o for o in OBS if nm_(o)=="rim" and any(m and m.name.split(".")[0]=="cy" for m in o.data.materials)]
for f in range(33,605):
    i=max(j for j in range(len(CN)) if f>=F0[j]); pose9(f,i)
    if any(not x[0].hide_render for x in CHIP): zC.append(f)
    if any(not x.hide_render for x in RO): zR.append(f)
def rg(L):
    o=[]
    for x in L:
        if o and x==o[-1][1]+1: o[-1][1]=x
        else: o.append([x,x])
    return o
print("ZZ chip",rg(zC),"rim",rg(zR))
'''
sys.argv=['r12.py','base','hd11','1080','[300]','0','1']; __file__=os.path.abspath('r12.py'); exec(compile(s,'r12.py','exec'))
