# cmp.sh s3  : 후보 셋을 한 장에
bash 로그/sheet.sh sf-test_$1_0[123].mp4
ffmpeg -y -loglevel error -i 로그/프레임_sf-test_$1_01.jpg -i 로그/프레임_sf-test_$1_02.jpg -i 로그/프레임_sf-test_$1_03.jpg -filter_complex vstack=3,scale=1500:-1 -q:v 3 로그/$1_비교.jpg
