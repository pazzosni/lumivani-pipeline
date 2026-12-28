A=/d/AI/ai-toolkit/env/python.exe; S=$(seq -s, 0 80)
$A -X utf8 코드/부분.py 4a _보류/4a얼룩 $S ".29,.42,.66,.72;0,.38,.2,.58;.84,.38,1,.54"; echo 4a끝
$A -X utf8 코드/부분.py 6b _보류/6b고리 $S ".30,.32,1,.72"; echo 6b끝
mkdir -p _보류/6a고리; cp _작업/6a/*.png _보류/6a고리/
$A -X utf8 코드/부분.py 6a _보류/6a고리 $S ".22,.30,.70,.56"; echo 6a끝
$A -X utf8 코드/문닫힘.py 1 그림/3_탄뒤끝.png 그림/3_닫힘끝.png all; echo 3b끝
