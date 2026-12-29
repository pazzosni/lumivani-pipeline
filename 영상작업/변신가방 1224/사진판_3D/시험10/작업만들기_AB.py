import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
V = {j["name"]: j for j in json.load(open("영상.json", encoding="utf-8"))}
G = "사진판_3D/시험10/고른것/"
no = " No people, no hands, no fingers, nobody touches the parts, only the machine moves by itself."
def w(f, o): json.dump(o, open(f, "x", encoding="utf-8"), ensure_ascii=False, indent=1)
w("영상_A.json", [
 {"name": "w1", "a": G+"h1.png", "b": G+"h2.png", "f": 49, "n": 2, "p": "The man walks briskly toward the camera at a natural everyday pace, rolling the suitcase along beside him by its handle, takes the last steps and stops next to the suitcase, then looks down at the handle. The coat moves, the four wheels roll on the asphalt, the suitcase stays rigid and keeps its shape. Real-time speed, live-action footage on an overcast day."},
 {"name": "w2", "a": G+"h2.png", "f": 33, "n": 2, "p": "The man stands still beside the suitcase, bows his head to look at the handle and presses his thumb down on it. The suitcase stays still and rigid. The camera slowly moves closer. Real-time speed, live-action footage on an overcast day."}])
w("영상_w3b.json", [{**V["w3"], "n": 2}])
w("영상_B.json", [{**V[k], "n": 2, "p": V[k]["p"] + no} for k in ("e1", "e2", "c1")])
T = json.load(open("문장10.json", encoding="utf-8")); T["NEG"] += "，人，手，手指，手臂"
w("문장10_손없음.json", T)
s = open("t10.py", encoding="utf-8").read(); assert '"문장10.json"' in s
open("t10_손없음.py", "x", encoding="utf-8").write(s.replace('"문장10.json"', '"문장10_손없음.json"'))
print("ok")
