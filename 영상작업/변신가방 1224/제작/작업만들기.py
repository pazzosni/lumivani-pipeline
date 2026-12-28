# -*- coding: utf-8 -*-
"""장소별 영상 작업 파일을 만든다. python 작업만들기.py  → 2x_장소_영상.json"""
import json
TR=" Hard titanium panels slide, flip and lock into place mechanically, the body expands outward and settles on the ground with weight. Rigid metal parts, no melting, no liquid. The man on the left stands still, people far in the background move naturally. Fixed camera, one continuous shot, quick, snappy, real-time speed."
HD="，两个提手，多个把手，复制的箱子"; LT="，白光，强光，光球，光晕，曝光过度，闪光"; CL="，颜色变化，变色，箱子变色，反光闪烁"
WALK="The man walks toward the camera at a normal brisk everyday pace, carrying the dark titanium briefcase in his right hand. The briefcase keeps exactly the same dark gray color all the time. %s The camera moves back with him, steady. Real-time speed."
PUT="The man quickly bends down and sets the briefcase down on the ground in one brisk everyday movement. The briefcase stays rigid and keeps the same dark titanium color. Real-time speed. Fixed camera."
BTN="The index finger presses the glowing orange button on top of the briefcase once, quickly, in half a second, the button clicks down, then the hand pulls away out of the picture. The orange line on the briefcase lights up brightly. The camera holds still."
C3="The briefcase rapidly unfolds by itself into a half-open machine: its single handle folds flat into the top, then the case opens layer by layer."+TR
def common(d,x,bg,walk=True):
    o=[dict(name=x+"_c3",a=d+"/A_m.png",b=d+"/B_m.png",p=C3,neg=HD,f=25,n=3,mode="mix")]
    if walk: o+=[dict(name=x+"_c1",a=d+"/walk.png",p=WALK%bg,neg=CL,f=49,n=2,mode="fast"),dict(name=x+"_put",a=d+"/put.png",b=d+"/put1.png",p=PUT,neg=CL,f=25,n=2,mode="mix",cfgh=3.5)]
    return o+[dict(name=x+"_c2",a=d+"/btn.png",p=BTN,f=33,n=1,mode="mix")]
def car(d,x):
    return [dict(name=x+"_c4a",a=d+"/B_m.png",b=d+"/B2_m.png",p="The boxy machine rapidly unfolds further into a car frame, front wheels swing forward."+TR,f=17,n=2,mode="mix"),
    dict(name=x+"_c4b",a=d+"/B2_m.png",b=d+"/C_m.png",p="The open car body rapidly closes: side panels fold in, wheels retract under the fenders, the body becomes a smooth finished supercar."+TR,f=17,n=2,mode="mix")]
def go(d,x):
    return [dict(name=x+"_c4z",a=d+"/C_m.png",b=d+"/D_m.png",p="The man quickly walks around to the driver's side of the supercar, opens the door, gets in and sits behind the steering wheel, the door closes. The car stays parked, the same shape. Normal brisk everyday pace, real-time speed. Fixed camera.",neg=LT,f=49,n=1,mode="mix",cfgh=3.5),
    dict(name=x+"_c5",a=d+"/D_m.png",b=d+"/E_m.png",p="The supercar accelerates quickly toward the camera, drives past it on the left side and leaves the picture, wheels spinning, the driver holds the steering wheel. The empty place stays behind. Natural light, no glow, no flash. Fixed camera, real-time speed.",neg=LT,f=41,n=2,mode="mix",cfgh=3.5)]
def w(n,o): json.dump(o,open(n,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
if __name__=="__main__":
    d="옥상"; o=common(d,"옥","Two technicians stand far in the background.")
    w("14_옥상_영상.json",[o[0],
    dict(name="옥_c4a",a=d+"/B_m.png",b=d+"/B2_m.png",p="The boxy machine rapidly unfolds further into an open helicopter cabin on landing skids, a tail boom slides out to the back, a bundle of folded black rotor blades rises straight up from the top."+TR,f=17,n=2,mode="mix"),
    dict(name="옥_c4b",a=d+"/B2_m.png",b=d+"/C_m.png",p="The bundle of folded rotor blades swings down and spreads out into four long horizontal rotor blades, the cabin panels and the door close, the body becomes a smooth finished helicopter."+TR,f=21,n=2,mode="mix"),
    dict(name="옥_c5",a=d+"/D_m.png",b=d+"/E_m.png",p="The rotor blades start spinning fast and blur into a disc, then the helicopter lifts off straight up from the deck and rises into the air, the pilot inside holds the controls. The painted letter H on the deck stays sharp and unchanged. Fixed camera, real-time speed.",neg=LT,f=49,n=2,mode="mix",cfgh=3.5),
    dict(name="옥_c6",a=d+"/F.png",p="The helicopter flies away from the camera over the city toward the sun, quickly getting smaller in the distance, rotor spinning fast. The city streets move below. Smooth aerial shot, real-time speed.",neg=LT,f=49,n=2,mode="mix",cfgh=3.5),
    dict(name="옥_c4z",a=d+"/C_m.png",b=d+"/D_m.png",p="The man quickly walks to the helicopter, opens the cockpit door, climbs in and sits in the pilot seat, the door closes. The helicopter stays parked, the same shape, rotor still. Normal brisk everyday pace, real-time speed. Fixed camera.",neg=LT,f=49,n=2,mode="mix",cfgh=3.5)]+o[1:])
    for d,x,bg in (("호텔","호","A doorman and hotel guests stand in the background."),("골목","골","Pedestrians walk by in front of the restaurant.")):
        o=common(d,x,bg); w("3_%s_영상.json"%d, o[:1]+car(d,x)+o[1:]+go(d,x))
    d,x="백화점","백"; o=common(d,x,"",walk=False)
    w("3_%s_영상.json"%d, o[:1]+car(d,x)+[
      dict(name="백_arr",a=d+"/E_m.png",b=d+"/D_m.png",p="A dark titanium supercar drives into the picture from the right side at normal city speed and stops in the center in front of the department store, front wheels turning, the driver holds the steering wheel. The shoppers stay in the background. Fixed camera, real-time speed.",neg=LT,f=41,n=2,mode="mix",cfgh=3.5),
      dict(name="백_out",a=d+"/D_m.png",b=d+"/C_m.png",p="The driver opens the car door, gets out of the supercar, closes the door and walks quickly around the front of the car to the left side, where he stops and looks at the car. The car stays parked, the same shape. Normal brisk everyday pace, real-time speed. Fixed camera.",neg=LT,f=49,n=2,mode="mix",cfgh=3.5),
      dict(name="백_c2",a=d+"/btn.png",p="The index finger presses the glowing orange button on the car body once, quickly, in half a second, the button clicks down, then the hand pulls away out of the picture. The button lights up brightly. The camera holds still.",f=33,n=1,mode="mix"),
      dict(name="백_put",a=d+"/put.png",b=d+"/put1.png",p=PUT,neg=CL,f=25,n=1,mode="mix",cfgh=3.5),
      dict(name="백_in",a=d+"/in.png",p="The man walks away from the camera at a normal brisk everyday pace and enters the glass revolving door of the department store, carrying the dark titanium briefcase in his right hand. Shoppers walk by. The revolving door turns. Fixed camera, real-time speed.",neg=CL,f=49,n=2,mode="fast")])
    d,x="공항","공"; o=common(d,x,"Travelers with suitcases walk by in the background."); v=o[:1]+car(d,x)+o[1:-1]+go(d,x)
    for j in v:
        for k in "ab":
            if k in j: j[k]=j[k].replace("_m.png","_v2.png")
    w("3_공항_영상.json",v)
