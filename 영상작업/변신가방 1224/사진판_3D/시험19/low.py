"""python low.py 프로그램 인자...  : 우선순위를 '보통 아래'로 낮춰 실행(자식도 물려받는다)"""
import sys,subprocess,ctypes
k=ctypes.windll.kernel32; k.GetCurrentProcess.restype=ctypes.c_void_p; assert k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()),0x4000)
sys.exit(subprocess.call(sys.argv[1:],stdin=subprocess.DEVNULL))
