#!/bin/bash
# cv2·numpy는 blender_bpy, scipy·PIL은 ComfyUI 파이썬 것을 빌려 쓴다 (설치 없음)
export PYTHONDONTWRITEBYTECODE=1
exec /d/AI/blender_bpy/Scripts/python.exe -X utf8 -c "import sys,runpy,os; sys.path[0]=os.getcwd(); sys.path.append(r'D:\AI\ComfyUI_windows_portable\python_embeded\Lib\site-packages'); sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0],run_name='__main__')" "$@"
