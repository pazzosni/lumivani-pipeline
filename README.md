# LUMIVANI — AI 숏폼 영상 제작 자동화 파이프라인

영어권 정보형 세로 숏폼(1080×1920, 30~40초) 채널 **LUMIVANI**를 운영하면서 만든 제작 코드 모음입니다.
AI로 장면 이미지·영상 클립을 만들고, 나레이션·자막·연출 효과·배경음 조립은 Python 코드로 처리해
유튜브 쇼츠·인스타 릴스·페이스북 릴스·틱톡에 같은 날 올립니다.

## 파이프라인

```
주제 선정 ── 주간 조회수 TOP3 수집(YouTube Data API v3 + Apify)
   │
장면 생성 ── 이미지: Google Flow / 영상 클립: Seedance(Dreamina)
   │          └ 프롬프트 txt 자동 생성 (make_series_txt.py)
   │
후처리 ──── 생성 이미지 워터마크 제거 (wm_clean.py, OpenCV inpaint)
   │
조립 ────── 나레이션 TTS(Kokoro ONNX) → 자막·컷 편집·아이콘 연출·효과음·BGM 믹싱 → mp4
   │          └ 편마다 build_*.py / icon_fx.py, 공용 build_drama.py · drama_fx_common.py
   │
업로드 ──── 플랫폼별 업로드 정보 txt 자동 생성 (make_upload_txt.py), 썸네일 생성(make_thumb_*.py)
```

## 폴더 구조

| 위치 | 내용 |
|---|---|
| `영상작업/<번호. 주제>/` | 한 편의 조립 코드 (build·motion·icon_fx·thumb) |
| `영상작업/*.py` | 여러 편이 함께 쓰는 공용 코드 |
| `주간영상조회수파악/` | 지역별(영어권·인도권) 주간 숏폼 조회수 TOP3 수집기 |

이미지·영상·음성 등 생성 결과물과 API 키(.env)는 저장소에 포함하지 않습니다.

## 주요 기술

- **영상 합성**: NumPy·Pillow로 프레임 직접 그리기, FFmpeg 인코딩
- **음성**: Kokoro ONNX TTS(목소리 두 개 혼합), 코드로 만든 효과음, BGM 덕킹 없이 일정 음량 믹싱·루프 페이드
- **이미지 처리**: OpenCV inpaint로 워터마크 제거, 블러 배경 아이콘 팝업 연출
- **데이터 수집**: YouTube Data API v3, Apify 액터(틱톡·인스타·페이스북)로 주간 조회수 집계
- **운영 데이터 기반 개선**: 조회수 원인 진단 → 연출 기법(루프, A/B 퀴즈, 미니 드라마, 잔소리 꽁트) 실험

## 실행 환경

Windows + Anaconda(Python 3.13), FFmpeg. 필요한 패키지와 버전 고정은 `영상작업/29. 바니 잔소리 쇼핑 계정 3가지/setup_notebook.bat` 참고.
