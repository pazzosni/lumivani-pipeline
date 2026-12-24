import json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mkjobs as m
p="In a third of a second the lid of the gift box flies straight up out of the picture, and dark red light and paper confetti burst up from the box. The orange cat behind the box flinches and jumps back away from it, both paws up beside his cheeks, eyes wide open, frightened, small round open mouth, no teeth, head and face keep the exact same shape and size. Dim red light, the face is clearly visible, not overexposed."
b=dict(mode="mix",vl=1,cfgh=5)
o=[dict(name="k2n",a="1224-02_h1.png",p=p+m.T,neg=m.E+"，过曝，大嘴，张大嘴，变形的脸",f=21,**b) for _ in range(2)]
o.append(dict(name="l2b",a="1224-02_l2b.png",p="The frightened orange cat quickly lowers both open paws a little and shakes them in alarm while speaking fast to the camera, quick small head shakes."+m.K+m.T,neg=m.E,f=29,**b))
json.dump(o,open('jobs2.json','w',encoding='utf-8'),ensure_ascii=False)
