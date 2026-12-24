import json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mkjobs as m
b=dict(mode="mix",vl=1,cfgh=5)
o=[dict(name="l4",a="1224-02_l4.png",p="Within the first third of a second the orange cat slams the round lid down hard onto the metal can with both paws, bang, the can and the table jolt. Then he keeps both paws on the lid and firmly shakes his head no, left and right, quickly, while speaking a few words, determined face."+m.K+m.T,neg=m.E+"，胸口黑斑，黑色污渍",f=29,**b) for _ in range(2)]
json.dump(o,open('jobs3.json','w',encoding='utf-8'),ensure_ascii=False)
