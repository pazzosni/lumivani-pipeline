import sys,json
# 사용: rev.py 고침.json 라벨  - 컷 앞부분만 바꾸고 옛 문장은 주석으로 남긴다
p="1_그림프롬프트.txt"; new=json.load(open(sys.argv[1],encoding="utf-8")); T=" Live-action science fiction film still,"
out=[]
for l in open(p,encoding="utf-8").read().splitlines():
    k=l.split(" | ")[0]
    if k in new and not l.startswith("#"):
        head,tail=l.split(T,1); out.append("# [이전 문장, %s에서 바꿈] %s"%(sys.argv[2],head)); l="%s | bg | %s%s%s"%(k,new[k],T,tail)
    out.append(l)
open(p,"w",encoding="utf-8").write("\n".join(out)+"\n")
