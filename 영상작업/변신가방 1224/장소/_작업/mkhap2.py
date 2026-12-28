import json
m=json.load(open("작업2_골목.json",encoding="utf-8"))[0]["mask"]
json.dump([{"base":"후보/골목고정_02_임시차.png","img":"골목2_빈_02.png","out":"후보/골목_빈합침.png","box":[0,560,928,1264],"poly":m,"f":10}],open("합치기_골목.json","w",encoding="utf-8"),ensure_ascii=False)
json.dump({"up":"후보/골목_빈합침.png","ground":[[0,886],[100,866],[200,853],[300,860],[420,872],[928,874],[928,1664],[0,1664]],"lev":4,"blur":[[742,642,812,698,7]]},open("설정_골목.json","w",encoding="utf-8"),ensure_ascii=False)
