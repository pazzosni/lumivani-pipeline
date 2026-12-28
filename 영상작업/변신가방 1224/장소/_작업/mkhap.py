import json,sys
CAR=json.load(open("작업2_%s.json"%sys.argv[1],encoding="utf-8"))[0]["mask"]; b=[0,560,928,1264]
json.dump([{"base":sys.argv[2],"img":f"{sys.argv[1]}_빈_{i}.png","out":f"후보/{sys.argv[1]}_빈합침_{i}.png","box":b,"poly":CAR,"f":10} for i in sys.argv[3].split(",")],open(f"합치기_{sys.argv[1]}.json","w",encoding="utf-8"),ensure_ascii=False)
