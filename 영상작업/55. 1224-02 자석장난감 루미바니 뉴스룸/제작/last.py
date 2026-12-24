# 마지막 줄만 같은 목소리로 새로 뽑아 끼움 (voice.py 의 함수 그대로 사용)
import re,json,math,sys,os
import numpy as np
n=int(sys.argv[-1]); H=os.getcwd()
p='script.json'; s=open(p,encoding='utf-8').read(); s2=re.sub(r'Stay safe\. Stay smart\|\*with Lumivani\.\*','Stay safe.|*Stay smart.*',s); s2=re.sub(r'(?i)stay smart,? with lumivani\.?','Stay smart.',s2); assert s!=s2; open(p,'w',encoding='utf-8').write(s2)
src=open('voice.py',encoding='utf-8').read().split('t, L = .05')[0]; g={'__file__':os.path.join(H,'voice.py')}; exec(src,g); S=g['S']; l=S['lines'][n]; parts=l['cap'].replace('*','').split('|'); w=l['who']; sp=l.get('speed',S['voices'][w]['speed'])
print(l)
a,sr=g['say'](' '.join(parts),w,sp); ws=[len(g['say'](x,w,sp)[0]) for x in parts]; d=len(a)/sr
cut=np.cumsum([0]+ws)/sum(ws)*d; hop=int(.01*sr); e=np.array([np.sqrt(np.mean(a[j:j+hop]**2)) for j in range(0,len(a)-hop,hop)]); e=np.convolve(e,np.ones(3)/3,'same')
for j in range(1,len(cut)-1): q=max(0,int((cut[j]-.14)*100)); cut[j]=(q+int(np.argmin(e[q:q+28])))/100
g['sf'].write(f'_build/l{n}.wav',a,sr); T=json.load(open('timeline.json',encoding='utf-8')); L=T['lines'][n]; t=L['start']
L['dur']=round(d,3); L['caps']=[[c,round(t+x,3),round(t+y,3)] for c,x,y in zip(l['cap'].split('|'),cut,cut[1:])]
v=np.abs(a); end=t+np.max(np.nonzero(v>.02))/sr; T['total']=math.floor((end+.27)*30)/30; json.dump(T,open('timeline.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print(L,'말 끝',round(end,2),'전체',T['total'])
