# -*- coding: utf-8 -*-
"""이 PC에서 편 스크립트를 돌리는 실행기: kokoro 폴더를 연결하고 스크립트를 실행. 예) python.exe -X utf8 run.py build_1216.py tts"""
import os, runpy, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, r"H:\LUMIVANI\tools\kokoro_py"); sys.path.insert(0, H)
sys.argv = sys.argv[1:]; runpy.run_path(os.path.join(H, sys.argv[0]), run_name="__main__")
