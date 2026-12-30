"""새 열쇠 11장만 시험14와 같은 방법(comp12.do_align)으로 맞춘 뒤 keyok_처음·고른열쇠.json 에 넣는다. 작업 폴더 _맞춤"""
import os,shutil,json,glob,comp12 as c
F=(252,263,274,286,297,308,309,321,333,345,357); H=c.H; D=os.path.join(H,'_맞춤')
for d in('key','그림12','ps','keyok'): os.makedirs(os.path.join(D,d),exist_ok=True)
for p in glob.glob(D+'/그림12/*'): os.remove(p)
shutil.copy2(H+'/ps/names.txt',D+'/ps')
for f in F:
    shutil.copy2(f'{H}/key/{f:04d}.png',D+'/key')
    for e in('exr','npz'): shutil.copy2(f'{H}/ps/{f:04d}.{e}',D+'/ps')
    for p in glob.glob(f'{H}/그림12/k{f:03d}_*.png'): shutil.copy2(p,D+'/그림12')
c.H=D; c.do_align()
N=json.load(open(D+'/keyok/고른열쇠.json',encoding='utf-8')); L=json.load(open(H+'/keyok/고른열쇠.json',encoding='utf-8'))
for f in F: shutil.copy2(f'{D}/keyok/{f:04d}.png',f'{H}/keyok_처음/{f:04d}.png'); L[str(f)]=N[str(f)]; print(f,N[str(f)]['file'],round(N[str(f)]['score'],3),N[str(f)]['use'])
json.dump(L,open(H+'/keyok/고른열쇠.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); shutil.copy2(D+'/열쇠점검.jpg',H+'/열쇠점검15.jpg')
