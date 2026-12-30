"""부품 번호를 고친 뒤 열쇠별 평균색과 색 맞춤값(shift)만 다시 계산한다. 고른 사진·점수·use 는 그대로."""
import json,shutil,numpy as np,comp12 as c
p='keyok/고른열쇠.json'; shutil.copy(p,'keyok/고른열쇠_번호고치기전.json'); L={int(k):v for k,v in json.load(open(p,encoding='utf-8')).items()}
for f in L:
    if f<273: continue
    a=c.ps(f); m=(a["oid"]>0)&~a["emi"]; L[f]["mean"]=c.rd(f'keyok_처음/{f:04d}.png')[...,:3][m].mean(0).tolist(); L[f]["rmean"]=c.rd(f'key/{f:04d}.png')[...,:3][m].mean(0).tolist()
for i in range(12):
    ks=[k for k in L if c.cutof(k)==i and L[k]["use"]]
    if not ks or max(ks)<273: continue
    d=np.median([np.array(L[k]["mean"])-L[k]["rmean"] for k in ks],0)
    for k in ks: s=(np.array(L[k]["rmean"])+d-L[k]["mean"]).clip(-14,14); print(k,np.round(L[k]["shift"],1),'->',s.round(1)); L[k]["shift"]=s.tolist()
json.dump(L,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
