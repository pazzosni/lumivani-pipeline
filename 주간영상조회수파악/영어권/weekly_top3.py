# -*- coding: utf-8 -*-
"""
주간 숏폼 조회수 TOP 3 수집기 (영어권 / 인도권)

- 같은 파일을 '영어권' 폴더와 '인도권' 폴더에 각각 두면 폴더 이름을 보고 자동으로 해당 조사를 함
  (직접 지정: python weekly_top3.py --profile 인도권)
- 유튜브 쇼츠: YouTube Data API v3 (무료, 공식)
- 틱톡 / 인스타 릴스 / 페이스북 릴스: Apify 액터 (무료 크레딧 범위 내로 수집량 제한)
- 키 파일(.env 등)은 스크립트 폴더 → 상위 폴더 순서로 찾음 (상위 폴더에 하나만 두면 두 조사가 같이 사용)
- 집계 기간 지정: python weekly_top3.py --start 2026-10-26 --end 2026-11-01  (한국시간, 끝 날짜 포함)
  생략하면 실행 시점 기준 최근 7일
- 저장 폴더 지정: --out 1101  → reports/1101/ 에 저장
- 매주 월요일 루틴: python weekly_top3.py --last-week  → 지난주 월~일 집계, reports/<일요일 mmdd>/ 에 저장

결과: 스크립트 폴더의 reports/ 에
  - 주간TOP3_<권역>_보고글_YYYYMMDD.txt    (카페 게시용)
  - 주간TOP3_<권역>_비공개메모_YYYYMMDD.txt (본인 확인용)
  - 주간TOP3_<권역>_원본_YYYYMMDD.json, 원본응답_<권역>_<플랫폼>_YYYYMMDD.json (검증·진단용)
"""

import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

try:
    from apify_client import ApifyClient
except ImportError:
    ApifyClient = None

try:
    from langdetect import detect, DetectorFactory
    DetectorFactory.seed = 0
except ImportError:
    detect = None

# ============================================================
# 공통 설정
# ============================================================
DAYS = 7          # 최근 며칠 이내 업로드만 집계
TOP_N = 3         # 플랫폼별 상위 몇 개
YT_QUERIES = ["#shorts", "shorts"]
YT_MAX_SECONDS = 180            # 쇼츠 최대 길이(3분)
YT_VERIFY_SHORTS_URL = True     # youtube.com/shorts/ 주소로 실제 쇼츠인지 확인

TIKTOK_ACTOR = "clockworks/tiktok-scraper"
TIKTOK_PER_HASHTAG = 30
INSTA_ACCOUNT_ACTOR = "apify/instagram-reel-scraper"
INSTA_PER_ACCOUNT = 15
FB_ACTOR = "apify/facebook-reels-scraper"
FB_PER_PAGE = 15

APIFY_TIMEOUT_SECS = 900
APIFY_MAX_USD_PER_ACTOR = 0.5   # 플랫폼 1회 실행당 최대 과금액(달러) — 무료 크레딧 보호용

# 인도 관련 단서 (영어권에서는 제외 기준, 인도권에서는 포함 단서로 사용)
INDIA_KEYWORDS = {
    "navratri", "kanjak", "diwali", "holi", "desi", "bollywood", "hindi", "bhojpuri", "punjabi",
    "tamil", "telugu", "ytshorts", "trending_shorts", "viralshort", "urdu", "chhath", "dussehra",
    "ganpati", "indian", "india", "bharat", "cricket", "ipl", "bhai", "yaar",
}
INDIC_LANGS = {"hi", "bn", "ta", "te", "mr", "gu", "kn", "ml", "pa", "ur", "or", "as", "bho", "ne"}
INDIC_SCRIPT = re.compile(r"[ऀ-෿]")   # 데바나가리·벵골·타밀 등 인도 문자

# ============================================================
# 권역별 설정 (계정·페이지·해시태그는 여기서 수정)
# ============================================================
PROFILES = {
    "영어권": {
        "lang_filter": "en",                       # 영어 영상만
        "yt_regions": ["US", "GB", "CA", "AU"],
        "yt_relevance": ["en"],
        "yt_allowed_countries": {"US", "GB", "CA", "AU", "NZ", "IE"},
        "yt_unset_country_rule": "exclude_india",  # 국가 미설정 채널: 인도 단서 있으면 제외
        "tiktok_enabled": True,
        "tiktok_hashtags": ["fyp", "viral", "foryou", "trending"],
        "insta_accounts": ["9gag", "ladbible", "unilad", "dailymail", "nowthis", "buzzfeedtasty", "5.min.crafts"],
        "fb_pages": [
            "https://www.facebook.com/9gag/reels/",
            "https://www.facebook.com/ladbible/reels/",
            "https://www.facebook.com/UNILAD/reels/",
            "https://www.facebook.com/NowThisNews/reels/",
            "https://www.facebook.com/buzzfeedtasty/reels/",
            "https://www.facebook.com/5minutecrafts/reels/",
        ],
    },
    "인도권": {
        "lang_filter": None,                       # 힌디어·영어·지역어 혼용이라 언어로 거르지 않음
        "yt_regions": ["IN"],
        "yt_relevance": ["hi", "en"],
        "yt_allowed_countries": {"IN"},
        "yt_unset_country_rule": "require_india",  # 국가 미설정 채널: 인도 단서 있어야 포함
        "tiktok_enabled": False,
        "tiktok_disabled_note": "인도 내 틱톡 서비스 금지(2020년~)로 집계 제외",
        "tiktok_hashtags": [],
        # ※ 아래 계정·페이지는 초기 후보 — 수집 실패 시 비공개 메모에 표시되니 확인 후 교체
        "insta_accounts": ["pinkvilla", "filmygyan", "scoopwhoop", "viralbhayani", "indiatoday",
                           "bollywoodbubble", "instantbollywood"],
        "fb_pages": [
            "https://www.facebook.com/indiatoday/reels/",
            "https://www.facebook.com/ScoopWhoop/reels/",
            "https://www.facebook.com/FilmyGyan/reels/",
            "https://www.facebook.com/pinkvilla/reels/",
            "https://www.facebook.com/viralbhayani/reels/",
        ],
    },
}
# ============================================================

KST = timezone(timedelta(hours=9))
BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "reports"
NOW = datetime.now(timezone.utc)
SINCE = NOW - timedelta(days=DAYS)   # 집계 시작(UTC)
UNTIL = NOW                          # 집계 끝(UTC) — --end 지정 시 그 날 23:59:59 KST

PROFILE_NAME = "영어권"
P = PROFILES[PROFILE_NAME]

warnings = []     # 비공개 메모로 갈 경고
costs = {}        # 플랫폼별 Apify 사용액
drop_stats = {}   # 플랫폼별 제외 사유 집계


def choose_profile(argv):
    """--profile 인자 → 폴더 이름 → 기본값(영어권) 순서로 권역 결정"""
    global PROFILE_NAME, P
    name = None
    if "--profile" in argv:
        i = argv.index("--profile")
        if i + 1 < len(argv):
            name = argv[i + 1]
    if not name:
        path_text = str(BASE_DIR)
        for key in PROFILES:
            if key in path_text:
                name = key
        if not name and "인도" in path_text:
            name = "인도권"
    name = name or "영어권"
    if name not in PROFILES:
        sys.exit(f"알 수 없는 권역: {name} (가능: {', '.join(PROFILES)})")
    PROFILE_NAME, P = name, PROFILES[name]
    print(f"조사 권역: {PROFILE_NAME}")


def choose_window(argv):
    """--start YYYY-MM-DD [--end YYYY-MM-DD] (한국시간, 끝 날짜 포함) → 집계 기간 고정.
    둘 다 없으면 기존처럼 실행 시점 기준 최근 DAYS일."""
    global SINCE, UNTIL
    def _arg(flag):
        if flag in argv:
            i = argv.index(flag)
            if i + 1 < len(argv):
                return argv[i + 1]
        return None
    start, end = _arg("--start"), _arg("--end")
    if "--last-week" in argv and not start and not end:
        # 실행일(KST) 기준 지난주 월요일 00:00 ~ 일요일 23:59:59 (월요일에 실행하면 바로 전 주)
        today = NOW.astimezone(KST).date()
        last_mon = today - timedelta(days=today.weekday() + 7)
        start, end = last_mon.strftime("%Y-%m-%d"), (last_mon + timedelta(days=6)).strftime("%Y-%m-%d")
    if not start and not end:
        return
    try:
        if start:
            SINCE = datetime.strptime(start, "%Y-%m-%d").replace(tzinfo=KST).astimezone(timezone.utc)
        if end:
            UNTIL = (datetime.strptime(end, "%Y-%m-%d").replace(tzinfo=KST)
                     + timedelta(days=1) - timedelta(seconds=1)).astimezone(timezone.utc)
        elif start:
            UNTIL = SINCE + timedelta(days=DAYS) - timedelta(seconds=1)
        if not start:
            SINCE = UNTIL - timedelta(days=DAYS) + timedelta(seconds=1)
    except ValueError:
        sys.exit("날짜 형식은 YYYY-MM-DD 입니다. 예: --start 2026-10-26 --end 2026-11-01")
    if UNTIL <= SINCE:
        sys.exit("--end 가 --start 보다 앞입니다.")
    if UNTIL > NOW:
        UNTIL = NOW
    print(f"집계 기간: {SINCE.astimezone(KST):%Y-%m-%d %H:%M} ~ {UNTIL.astimezone(KST):%Y-%m-%d %H:%M} KST")


def choose_outdir(argv):
    """--out 1101 → reports/1101 에 저장 (하위 폴더명). 없으면 reports/ 바로 아래."""
    global OUT_DIR
    if "--out" in argv:
        i = argv.index("--out")
        if i + 1 < len(argv):
            OUT_DIR = BASE_DIR / "reports" / argv[i + 1]
    elif "--last-week" in argv:
        # 지정 없으면 집계 끝 날짜(일요일) mmdd 폴더 (예: 1101, 1108)
        OUT_DIR = BASE_DIR / "reports" / UNTIL.astimezone(KST).strftime("%m%d")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"저장 폴더: {OUT_DIR}")


# ---------------- 공통 유틸 ----------------
ENV_CANDIDATES = [".env", ".env.txt", "env.txt", "env_예시.txt", "env_예시.txt.txt"]


def load_env():
    """스크립트 폴더 → 상위 폴더 순서로 키 파일을 찾아 환경변수로 읽음"""
    for folder in (BASE_DIR, BASE_DIR.parent):
        for name in ENV_CANDIDATES:
            env_path = folder / name
            if not env_path.exists():
                continue
            raw = env_path.read_bytes()
            text = None
            for enc in ("utf-8-sig", "utf-16", "cp949"):
                try:
                    text = raw.decode(enc)
                    if "=" in text:
                        break
                except Exception:
                    continue
            if not text:
                continue
            for line in text.splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip().strip('"').strip("'")
                if v and not os.environ.get(k):
                    os.environ[k] = v
            print(f"키 파일 읽음: {env_path}")
            return
    print("※ 키 파일을 찾지 못했습니다. 스크립트 폴더나 그 상위 폴더에 .env 파일을 두세요.")
    print(f"   스크립트 폴더: {BASE_DIR}")


def pick(d, *paths, default=None):
    """여러 후보 키 중 처음 존재하는 값. 'a.b' 형태로 중첩 키 지원"""
    for p in paths:
        cur = d
        ok = True
        for key in p.split("."):
            if isinstance(cur, dict) and key in cur and cur[key] not in (None, ""):
                cur = cur[key]
            else:
                ok = False
                break
        if ok:
            return cur
    return default


def to_int(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return int(v)
    s = str(v).strip().upper().replace(",", "")
    m = re.match(r"^([\d.]+)\s*([KMB]?)$", s)
    if not m:
        return None
    num = float(m.group(1))
    mult = {"": 1, "K": 1e3, "M": 1e6, "B": 1e9}[m.group(2)]
    return int(num * mult)


def to_dt(v):
    """유닉스초/밀리초/ISO 문자열 → UTC datetime"""
    if v is None or v == "":
        return None
    try:
        if isinstance(v, (int, float)) or str(v).isdigit():
            n = float(v)
            if n > 1e12:
                n /= 1000
            return datetime.fromtimestamp(n, tz=timezone.utc)
        s = str(v).replace("Z", "+00:00")
        dt = datetime.fromisoformat(s)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        return None


EN_WORDS = set("""the a an and or but to of in on at for with is are was were be this that it you your
i my me we our they he she his her what when why how who not no do does did can will just so if
from by up out all have has get got when wait watch day time new best""".split())
# 스페인어·포르투갈어·힌디어(로마자)·인도네시아어 등에서 흔한 단어
OTHER_WORDS = set("""el la los las una uno de del que y en es por para con su muy mas pero como hoy
o os um uma do da dos das em não nao voce você é
ke ka ki hai hain nahi aur se ko mein bhi kya ye wo ghar
yang dan di ini itu tidak aku kamu""".split())


def is_english(text, lang_hint=None):
    """True / False / None(판별 불가)"""
    if lang_hint:
        return str(lang_hint).lower().startswith("en")
    if not text:
        return None
    clean = re.sub(r"https?://\S+|[#@]\w+", " ", text)
    letters = [c for c in clean if c.isalpha()]
    if len(letters) < 8:
        return None
    if detect:
        try:
            return detect(clean) == "en"
        except Exception:
            pass
    ascii_ratio = sum(1 for c in letters if c.isascii()) / len(letters)
    if ascii_ratio < 0.9:
        return False
    words = re.findall(r"[a-zA-Z']+", clean.lower())
    en = sum(w in EN_WORDS for w in words)
    other = sum(w in OTHER_WORDS for w in words)
    if en == 0 and other == 0:
        return None
    if len(words) >= 4:
        return en > other
    return None if en == 0 else en >= other


def has_india_signal(title, *langs):
    words = set(re.findall(r"[a-z]+", (title or "").lower()))
    if words & INDIA_KEYWORDS or INDIC_SCRIPT.search(title or ""):
        return True
    return any(l and l.lower().split("-")[0] in INDIC_LANGS for l in langs)


def finalize(platform, items):
    """7일 필터 → (영어권이면) 영어 필터 → 중복 제거 → 조회수 정렬 → TOP N"""
    seen, kept = set(), []
    stats = {"수집": len(items), "링크 없음": 0, "조회수 없음": 0, "중복": 0,
             "업로드일 없음": 0, "기간 이전": 0, "기간 이후": 0, "영어 아님": 0, "언어 판별 불가": 0}
    english_only = P["lang_filter"] == "en"
    exclude_unknown = english_only and platform == "인스타"
    for it in items:
        if it.get("excluded_reason"):
            stats[it["excluded_reason"]] = stats.get(it["excluded_reason"], 0) + 1
            continue
        if not it.get("url"):
            stats["링크 없음"] += 1
            continue
        if it.get("views") is None:
            stats["조회수 없음"] += 1
            continue
        if it["url"] in seen:
            stats["중복"] += 1
            continue
        if not it.get("published"):
            stats["업로드일 없음"] += 1
            continue
        if it["published"] < SINCE:
            stats["기간 이전"] += 1
            continue
        if it["published"] > UNTIL:
            stats["기간 이후"] += 1
            continue
        if english_only:
            eng = is_english(it.get("title", ""), it.get("lang"))
            if eng is False:
                stats["영어 아님"] += 1
                continue
            if eng is None:
                stats["언어 판별 불가"] += 1
                if exclude_unknown:
                    continue
                it["lang_unknown"] = True
        seen.add(it["url"])
        kept.append(it)
    kept.sort(key=lambda x: x["views"], reverse=True)
    stats["최종 후보"] = len(kept)
    drop_stats[platform] = stats
    if len(kept) < TOP_N:
        warnings.append(f"[{platform}] 집계 기간 내 후보가 {len(kept)}개뿐 — 위 제외 사유 참고")
    return kept, kept[:TOP_N]


def save_raw(platform, raw):
    """Apify 원본 응답 저장 (문제 진단용)"""
    try:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        tag = NOW.astimezone(KST).strftime("%Y%m%d")
        path = OUT_DIR / f"원본응답_{PROFILE_NAME}_{platform}_{tag}.json"
        path.write_text(json.dumps(raw, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    except Exception as e:
        warnings.append(f"[{platform}] 원본 저장 실패: {e}")


def _run_field(run, camel, snake):
    """apify-client 구버전(dict)·신버전(객체) 모두에서 값 꺼내기"""
    if isinstance(run, dict):
        return run.get(camel, run.get(snake))
    val = getattr(run, snake, None)
    if val is None:
        val = getattr(run, camel, None)
    return val


def run_apify(client, platform, actor_id, run_input):
    print(f"  · Apify 실행: {actor_id}")
    actor = client.actor(actor_id)
    try:
        # apify-client 2.x 이상
        from decimal import Decimal
        run = actor.call(run_input=run_input,
                         run_timeout=timedelta(seconds=APIFY_TIMEOUT_SECS),
                         max_total_charge_usd=Decimal(str(APIFY_MAX_USD_PER_ACTOR)))
    except TypeError:
        # apify-client 1.x
        run = actor.call(run_input=run_input, timeout_secs=APIFY_TIMEOUT_SECS)
    if not run:
        raise RuntimeError("액터 실행 결과 없음")

    usd = _run_field(run, "usageTotalUsd", "usage_total_usd")
    if usd is not None:
        costs[platform] = costs.get(platform, 0) + float(usd)
    status = str(_run_field(run, "status", "status") or "")
    if "SUCCEEDED" not in status.upper():
        warnings.append(f"[{platform}] 액터 상태 {status} — 부분 결과일 수 있음 (비용 상한 도달 포함)")
    dataset_id = _run_field(run, "defaultDatasetId", "default_dataset_id")
    raw = list(client.dataset(dataset_id).iterate_items())
    save_raw(platform, raw)
    print(f"  · 원본 {len(raw)}건 받음")
    return raw


# ---------------- 유튜브 ----------------
def iso_duration_to_sec(s):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    if not m:
        return None
    h, mi, se = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mi * 60 + se


def is_real_short(video_id):
    """쇼츠면 /shorts/ 주소가 200, 일반 영상이면 watch로 리다이렉트(3xx)"""
    try:
        r = requests.head(f"https://www.youtube.com/shorts/{video_id}",
                          allow_redirects=False, timeout=10,
                          headers={"User-Agent": "Mozilla/5.0"})
        return r.status_code == 200
    except Exception:
        return True   # 확인 실패 시 제외하지 않음


def fetch_youtube(api_key):
    ids = set()
    published_after = SINCE.strftime("%Y-%m-%dT%H:%M:%SZ")
    published_before = UNTIL.strftime("%Y-%m-%dT%H:%M:%SZ")
    for region in P["yt_regions"]:
        for rel in P["yt_relevance"]:
            for q in YT_QUERIES:
                params = {
                    "part": "id", "type": "video", "maxResults": 50,
                    "order": "viewCount", "videoDuration": "short",
                    "publishedAfter": published_after, "publishedBefore": published_before,
                    "regionCode": region,
                    "relevanceLanguage": rel, "q": q, "key": api_key,
                }
                r = requests.get("https://www.googleapis.com/youtube/v3/search", params=params, timeout=30)
                if r.status_code != 200:
                    warnings.append(f"[유튜브] 검색 실패({region}/{rel}/{q}): {r.status_code} {r.text[:150]}")
                    continue
                for it in r.json().get("items", []):
                    vid = it.get("id", {}).get("videoId")
                    if vid:
                        ids.add(vid)

    items = []
    id_list = list(ids)
    for i in range(0, len(id_list), 50):
        params = {"part": "snippet,statistics,contentDetails",
                  "id": ",".join(id_list[i:i + 50]), "key": api_key}
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", params=params, timeout=30)
        if r.status_code != 200:
            warnings.append(f"[유튜브] 상세 조회 실패: {r.status_code}")
            continue
        for v in r.json().get("items", []):
            sec = iso_duration_to_sec(v["contentDetails"].get("duration"))
            if sec is None or sec > YT_MAX_SECONDS:
                continue
            sn = v["snippet"]
            items.append({
                "platform": "유튜브",
                "id": v["id"],
                "channel_id": sn.get("channelId"),
                "title": sn.get("title", ""),
                "author": sn.get("channelTitle", ""),
                "views": to_int(v.get("statistics", {}).get("viewCount")),
                "published": to_dt(sn.get("publishedAt")),
                "url": f"https://www.youtube.com/shorts/{v['id']}",
                "lang": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage"),
            })

    # 채널 국가·언어 조회 (50개당 1단위)
    channels = {}
    ch_ids = list({it["channel_id"] for it in items if it.get("channel_id")})
    for i in range(0, len(ch_ids), 50):
        r = requests.get("https://www.googleapis.com/youtube/v3/channels",
                         params={"part": "snippet", "id": ",".join(ch_ids[i:i + 50]), "key": api_key},
                         timeout=30)
        if r.status_code != 200:
            warnings.append(f"[유튜브] 채널 국가 조회 실패: {r.status_code}")
            continue
        for ch in r.json().get("items", []):
            sn = ch.get("snippet", {})
            channels[ch["id"]] = (sn.get("country"), sn.get("defaultLanguage"))

    allowed = P["yt_allowed_countries"]
    rule = P["yt_unset_country_rule"]
    for it in items:
        c, ch_lang = channels.get(it.get("channel_id"), (None, None))
        it["country"] = c
        india = has_india_signal(it.get("title"), it.get("lang"), ch_lang)
        if c:
            if c.upper() not in allowed:
                it["excluded_reason"] = "채널 국가 제외"
        elif rule == "exclude_india":
            if ch_lang and not ch_lang.lower().startswith("en"):
                it["excluded_reason"] = "채널 언어 제외"
            elif india:
                it["excluded_reason"] = "인도 단서 제외"
        elif rule == "require_india" and not india:
            it["excluded_reason"] = "인도 단서 없음"

    all_kept, _ = finalize("유튜브", items)
    if YT_VERIFY_SHORTS_URL:
        verified = []
        for it in all_kept:
            if is_real_short(it["id"]):
                verified.append(it)
            if len(verified) >= TOP_N:
                break
        return all_kept, verified
    return all_kept, all_kept[:TOP_N]


# ---------------- 틱톡 ----------------
def fetch_tiktok(client):
    raw = run_apify(client, "틱톡", TIKTOK_ACTOR, {
        "hashtags": P["tiktok_hashtags"],
        "resultsPerPage": TIKTOK_PER_HASHTAG,
        "shouldDownloadVideos": False,
        "shouldDownloadCovers": False,
        "shouldDownloadSubtitles": False,
        "shouldDownloadSlideshowImages": False,
    })
    items = []
    for d in raw:
        if d.get("isSlideshow"):
            continue
        items.append({
            "platform": "틱톡",
            "title": pick(d, "text", "desc", default=""),
            "author": pick(d, "authorMeta.name", "authorUniqueId", "author.uniqueId", default=""),
            "views": to_int(pick(d, "playCount", "stats.playCount")),
            "published": to_dt(pick(d, "createTimeISO", "createTime")),
            "url": pick(d, "webVideoUrl", "url"),
            "lang": pick(d, "textLanguage"),
        })
    return finalize("틱톡", items)


# ---------------- 인스타 ----------------
def fetch_instagram(client):
    raw = run_apify(client, "인스타", INSTA_ACCOUNT_ACTOR, {
        "username": P["insta_accounts"],
        "resultsLimit": INSTA_PER_ACCOUNT,
    })
    items, got = [], {}
    for d in raw:
        if d.get("error"):
            warnings.append(f"[인스타] 계정 수집 실패: {str(d)[:150]}")
            continue
        if d.get("type") and str(d["type"]).lower() not in ("video", "reel", "clips"):
            continue
        sc = pick(d, "shortCode", "shortcode")
        url = pick(d, "url", "postUrl")
        if sc:
            url = f"https://www.instagram.com/reel/{sc}/"
        owner = pick(d, "ownerUsername", "owner.username", "username", default="")
        got[owner.lower()] = got.get(owner.lower(), 0) + 1
        items.append({
            "platform": "인스타",
            "title": pick(d, "caption", default=""),
            "author": owner,
            "views": to_int(pick(d, "videoPlayCount", "videoViewCount", "playCount", "views", "viewCount")),
            "published": to_dt(pick(d, "timestamp", "takenAt", "takenAtTimestamp")),
            "url": url,
            "lang": None,
        })
    for acc in P["insta_accounts"]:
        if not got.get(acc.lower()):
            warnings.append(f"[인스타] @{acc} 에서 릴스가 오지 않음 (계정 이름 확인 필요)")
    return finalize("인스타", items)


# ---------------- 페이스북 ----------------
def fetch_facebook(client):
    raw = run_apify(client, "페이스북", FB_ACTOR, {
        "startUrls": [{"url": u} for u in P["fb_pages"]],
        "resultsLimit": FB_PER_PAGE,
    })
    items = []
    page_errors, ok_pages = {}, {}
    for d in raw:
        # 페이지 단위 오류 응답 (예: not_available, no_items)
        if d.get("error"):
            page_errors[d.get("url") or d.get("inputUrl") or "?"] = \
                f"{d['error']} — {str(d.get('errorDescription', ''))[:80]}"
            continue
        text = pick(d, "text", "message", "caption", "description", default="")
        author = pick(d, "video_owner.name", "pageName", "ownerName", "owner.name", default="")
        item = {
            "platform": "페이스북",
            "title": text,
            "author": author,
            "views": to_int(pick(d, "playCountRounded", "play_count_reduced", "playCount", "play_count",
                                 "videoViewCount", "viewsCount")),
            "published": to_dt(pick(d, "time", "timestamp", "creation_time", "publishedAt")),
            # topLevelUrl은 깨진 주소(.../posts/undefined/)라 사용하지 않음
            "url": pick(d, "shareable_url", "topLevelReelUrl", "reelUrl", "postUrl"),
            # 이 액터는 캡션을 비워서 주므로, 권역 페이지만 수집한다는 전제로 처리
            "lang": None if text else P["lang_filter"],
        }
        # 수집 페이지와 무관한 이상 응답 제외 (예: 'Developer Test Page')
        if author and "test page" in author.lower():
            item["excluded_reason"] = "이상 응답"
        else:
            src = d.get("inputUrl") or d.get("facebookUrl")
            ok_pages[src] = ok_pages.get(src, 0) + 1
        items.append(item)
    for page, err in page_errors.items():
        warnings.append(f"[페이스북] 페이지 수집 실패 {page} : {err} (페이지 릴스 주소 확인 필요)")
    for page in P["fb_pages"]:
        if page not in page_errors and not ok_pages.get(page):
            warnings.append(f"[페이스북] {page} 에서 정상 릴스가 오지 않음 (페이지 주소 확인 필요)")
    return finalize("페이스북", items)


# ---------------- 보고서 ----------------
def short_title(t, n=70):
    t = re.sub(r"\s+", " ", t or "").strip()
    return (t[:n] + "…") if len(t) > n else (t or "(캡션 미제공 — 링크에서 확인)")


def criteria_lines(period, stamp):
    en = P["lang_filter"] == "en"
    lines = [
        "■ 집계 기준",
        f"- 기간: {period} 사이 업로드된 영상",
        f"- 조회수: 수집 시점({stamp:%Y-%m-%d %H:%M} KST) 기준",
        f"- 유튜브: YouTube Data API 검색 (지역 {', '.join(P['yt_regions'])} / {YT_MAX_SECONDS}초 이하 쇼츠)",
    ]
    if en:
        lines.append(f"  · 영어 영상만 / 채널 국가가 설정된 경우 {', '.join(sorted(P['yt_allowed_countries']))}만 포함"
                     " (미설정 채널은 채널 언어·인도 관련 단서로 추가 확인)")
    else:
        lines.append("  · 인도 크리에이터 영상 (채널 국가 인도, 또는 국가 미설정 채널 중 인도 언어·문자·키워드 단서가 있는 영상)")
    if P["tiktok_enabled"]:
        lines.append(f"- 틱톡: 해시태그 {', '.join('#' + h for h in P['tiktok_hashtags'])} 인기 영상"
                     + (" 중 영어 캡션" if en else ""))
    else:
        lines.append(f"- 틱톡: {P.get('tiktok_disabled_note', '집계 제외')}")
    lines.append(f"- 인스타: {PROFILE_NAME} 계정 {len(P['insta_accounts'])}곳"
                 f"({', '.join('@' + a for a in P['insta_accounts'])}) 릴스" + (" 중 영어 캡션" if en else ""))
    lines.append(f"- 페이스북: {PROFILE_NAME} 페이지 {len(P['fb_pages'])}곳 릴스 (페이스북 표기 조회수는 반올림 값)")
    return lines


def write_reports(results):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = NOW.astimezone(KST)
    tag = stamp.strftime("%Y%m%d")
    period = f"{SINCE.astimezone(KST):%Y-%m-%d} ~ {UNTIL.astimezone(KST):%Y-%m-%d}"

    lines = [f"[주간 {PROFILE_NAME} 숏폼 조회수 TOP {TOP_N}]  {period} (한국시간)", ""]
    sources = []
    order = ["유튜브", "틱톡", "인스타", "페이스북"]
    label = {"유튜브": "유튜브 쇼츠", "틱톡": "틱톡", "인스타": "인스타그램 릴스", "페이스북": "페이스북 릴스"}
    for p in order:
        lines.append(f"■ {label[p]}")
        r = results.get(p, {})
        top = r.get("top", [])
        if r.get("skipped"):
            lines.append(f"  ({r['skipped']})")
        elif not top:
            lines.append("  (이번 주 수집 결과 없음)")
        for rank, it in enumerate(top, 1):
            lines += [
                f"{rank}위. {short_title(it['title'])}",
                f"   - 계정: {it['author'] or '-'}",
                f"   - 조회수: {it['views']:,}회",
                f"   - 업로드: {it['published'].astimezone(KST):%Y-%m-%d}",
                f"   - 링크: {it['url']}",
            ]
            sources.append(f"{label[p]} {rank}위 — {it['url']}")
        lines.append("")

    lines += criteria_lines(period, stamp) + ["", "[출처]"] + [f"{i}. {s}" for i, s in enumerate(sources, 1)]
    report = OUT_DIR / f"주간TOP3_{PROFILE_NAME}_보고글_{tag}.txt"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")

    memo = [f"[비공개 메모] 주간 {PROFILE_NAME} TOP3 수집 현황 — {stamp:%Y-%m-%d %H:%M} KST", ""]
    for p in order:
        r = results.get(p, {})
        if r.get("skipped"):
            memo.append(f"- {p}: {r['skipped']}")
            continue
        memo.append(f"- {p}: 기간 내 후보 {r.get('count', 0)}개 중 TOP {len(r.get('top', []))} 선정"
                    + (f" / 오류: {r['error']}" if r.get("error") else ""))
    memo.append("")
    if costs:
        memo.append("■ 이번 실행 Apify 사용액(추정)")
        for p, c in costs.items():
            memo.append(f"- {p}: ${c:.3f}")
        memo.append(f"- 합계: ${sum(costs.values()):.3f}  (월 무료 크레딧 한도는 Apify 콘솔 Billing에서 확인)")
        memo.append("")
    if drop_stats:
        memo.append("■ 플랫폼별 제외 사유 (수집 → 최종 후보)")
        for p in order:
            s = drop_stats.get(p)
            if not s:
                continue
            detail = ", ".join(f"{k} {v}" for k, v in s.items() if k not in ("수집", "최종 후보") and v)
            memo.append(f"- {p}: 수집 {s['수집']} → 최종 {s['최종 후보']}" + (f"  ({detail})" if detail else ""))
        memo.append("")
    memo.append("■ 확인 필요")
    flagged = []
    for p in order:
        for it in results.get(p, {}).get("top", []):
            if it.get("lang_unknown"):
                flagged.append(f"- 언어 판별 불가로 포함됨: [{p}] {it['url']}")
            if p == "유튜브" and not it.get("country"):
                flagged.append(f"- 채널 국가 미설정({PROFILE_NAME} 채널인지 직접 확인): [{p}] {it['author']} {it['url']}")
    memo += flagged + [f"- {w}" for w in warnings]
    if not flagged and not warnings:
        memo.append("- 없음")
    memo_path = OUT_DIR / f"주간TOP3_{PROFILE_NAME}_비공개메모_{tag}.txt"
    memo_path.write_text("\n".join(memo) + "\n", encoding="utf-8-sig")

    raw = {p: [{**it, "published": it["published"].isoformat()} for it in r.get("all", [])]
           for p, r in results.items()}
    (OUT_DIR / f"주간TOP3_{PROFILE_NAME}_원본_{tag}.json").write_text(
        json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
    return report, memo_path


# ---------------- 실행 ----------------
def main():
    args = sys.argv[1:]
    choose_profile(args)
    choose_window(args)
    choose_outdir(args)
    load_env()
    yt_key = os.environ.get("YOUTUBE_API_KEY")
    apify_token = os.environ.get("APIFY_TOKEN")
    # 예: python weekly_top3.py youtube instagram   (--profile/--start/--end/--out 값은 플랫폼 이름에서 제외)
    skip_next, only = False, set()
    for a in args:
        if skip_next:
            skip_next = False
            continue
        if a in ("--profile", "--start", "--end", "--out"):
            skip_next = True
            continue
        if a == "--last-week":
            continue
        only.add(a.lower())

    jobs = [
        ("유튜브", "youtube", lambda: fetch_youtube(yt_key), bool(yt_key), "YOUTUBE_API_KEY"),
        ("틱톡", "tiktok", lambda: fetch_tiktok(client), bool(apify_token), "APIFY_TOKEN"),
        ("인스타", "instagram", lambda: fetch_instagram(client), bool(apify_token), "APIFY_TOKEN"),
        ("페이스북", "facebook", lambda: fetch_facebook(client), bool(apify_token), "APIFY_TOKEN"),
    ]
    client = None
    if apify_token:
        if ApifyClient is None:
            sys.exit("apify-client가 설치되지 않았습니다:  pip install apify-client")
        client = ApifyClient(apify_token)

    results = {}
    for name, key, fn, ready, need in jobs:
        if only and key not in only:
            continue
        if key == "tiktok" and not P["tiktok_enabled"]:
            results[name] = {"top": [], "all": [], "count": 0,
                             "skipped": P.get("tiktok_disabled_note", "집계 제외")}
            print(f"[{name}] 건너뜀 — {results[name]['skipped']}")
            continue
        print(f"[{name}] 수집 중…")
        if not ready:
            results[name] = {"top": [], "all": [], "count": 0, "error": f"{need} 없음"}
            warnings.append(f"[{name}] {need}가 키 파일에 없어 건너뜀")
            continue
        try:
            all_items, top = fn()
            results[name] = {"top": top, "all": all_items, "count": len(all_items)}
            print(f"  → 후보 {len(all_items)}개, TOP {len(top)}")
        except Exception as e:
            results[name] = {"top": [], "all": [], "count": 0, "error": str(e)[:200]}
            warnings.append(f"[{name}] 수집 실패: {str(e)[:200]}")
            print(f"  → 실패: {e}")

    report, memo = write_reports(results)
    print(f"\n완료!\n  보고글: {report}\n  메모:   {memo}")


if __name__ == "__main__":
    main()
