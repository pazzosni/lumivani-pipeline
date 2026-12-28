import re
s=open('build.py',encoding='utf-8').read()
# 뒤쪽 장면 번호 +1 (One/Two/Three/마무리)
def shift(name_old,name_new,body,d):
    body=body.replace(f"def {name_old}(",f"def {name_new}(")
    body=re.sub(r"\bcap\((\d+)",lambda m:f"cap({int(m[1])+d}",body); body=re.sub(r"\bST\[(\d+)\]",lambda m:f"ST[{int(m[1])+d}]",body)
    return re.sub(r"\bzz\(t, (\d+)",lambda m:f"zz(t, {int(m[1])+d}",body)
def cutf(n,end):
    a=s.index(f"def {n}("); b=s.index(end,a); return s[a:b]
s3=shift('s3','s5',cutf('s3','@lru_cache'),2)
tail=s[s.index("def s7("):s.index("SC = [")]
for o in (11,10,9,8,7): tail=tail.replace(f"def s{o}(",f"def s{o+1}(")
tail=shift('zzz','zzz',tail,1)
head=s[:s.index("# ---------------- 장면")]
pre=s[s.index("# ---------------- 장면"):s.index("def s0(")].replace("BT = 1.0 ","BT = .50 ")
g=lambda n:s[s.index("@lru_cache(None)\ndef "+n):][:s[s.index("@lru_cache(None)\ndef "+n):].index("\n",40 if n!='bub' else 0)+1]
def block(n,end):
    a=s.index("@lru_cache(None)\ndef "+n); return s[a:s.index(end,a)]
sets=block("setsim","@lru_cache(None)\ndef soldim"); sold=block("soldim","@lru_cache(None)\ndef dcard"); dc=block("dcard","def s2("); bub=block("bub","XG = (")
xr=s[s.index("XG = ("):s.index("def s4(")]; mag=block("magnet","def s5("); ni=block("noinj","@lru_cache(None)\ndef tmr"); tm=block("tmr","@lru_cache(None)\ndef tonight"); tn=block("tonight","def s7(")
new=open('scenes4.txt',encoding='utf-8').read()
mixs=open('mix4.txt',encoding='utf-8').read()
s4="\n".join([head.rstrip(),pre.rstrip(),sets.rstrip(),sold.rstrip(),dc.rstrip(),bub.rstrip(),s3.rstrip(),xr.rstrip(),mag.rstrip(),ni.rstrip(),tm.rstrip(),tn.rstrip(),new.rstrip(),tail.rstrip(),mixs])
open('build.py','w',encoding='utf-8').write(s4)
c=open('core.py',encoding='utf-8').read()
c=c.replace('GIC BALL','GIC BALL').replace('SETS   •   CHECK','SETS   •   NO INJURIES REPORTED SO FAR   •   CHECK')
c=c.replace('os.path.join(FIN, ep + "_final.mp4")','os.path.join(FIN, "1224-01_final_v4.mp4")').replace('os.path.join(FIN, ep + "_mobile.mp4")','os.path.join(FIN, "1224-01_mobile_v4.mp4")')
assert c.count('_v4.mp4')==2 and 'NO INJURIES' in c
open('core.py','w',encoding='utf-8').write(c)
