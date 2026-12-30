"""r12.py 와 같되 움직임 흐림만 끈다. python ab15.py base 폴더 1080 장목록 0 1 gpu"""
import os
H0=os.path.dirname(os.path.abspath(__file__)); s=open(os.path.join(H0,'r12.py'),encoding='utf-8').read()
t="src=src[:src.rindex('if __name__==\"__main__\":')]"; assert t in s
s=s.replace(t,t+".replace('use_motion_blur=True','use_motion_blur=False')"); exec(compile(s,'r12.py','exec'))
