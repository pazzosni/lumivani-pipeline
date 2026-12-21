# worklist.csv 칸마다 카카오맵에서 찾을 키워드를 정하고, 묶음(카드)별 검색 URL 목록을 만든다
import csv, urllib.parse, json
MAP = [("PC방","PC방"),("곱창","곱창"),("막창","곱창"),("양꼬치","양꼬치"),("마라","마라탕"),("훠궈","샤브샤브"),("샤브","샤브샤브"),
 ("회전초밥","초밥"),("초밥","초밥"),("이자카야","이자카야"),("일식주점","이자카야"),("오코노미","이자카야"),("라멘","일식"),("소바","일식"),("일식","일식"),("덮밥","일식"),
 ("횟집","횟집"),("물회","횟집"),("연어","횟집"),("회","횟집"),("전복","횟집"),
 ("닭갈비","닭갈비"),("부대찌개","부대찌개"),("족발","족발"),("보쌈","족발"),("삼계탕","삼계탕"),("국밥","국밥"),("해장국","국밥"),("설렁탕","국밥"),
 ("칼국수","칼국수"),("콩국수","국수"),("국수","국수"),("냉면","냉면"),("돈까스","돈까스"),("포케","포케"),("태국","태국음식"),("멕시칸","멕시칸"),("도시락","도시락"),("생선구이","생선구이"),
 ("뷔페","뷔페"),("치킨","치킨"),("햄버거","햄버거"),("버거","햄버거"),("패스트푸드","햄버거"),("샌드위치","샌드위치"),
 ("아이스크림","아이스크림"),("빙수","카페"),("카페","카페"),("커피","카페"),("빵","베이커리"),("디저트","카페"),("와플","카페"),
 ("칵테일","칵테일바"),("펍","펍"),("술집","술집"),("하이볼","술집"),("안주","술집"),
 ("중식","중식"),("짜장","중식"),("짬뽕","중식"),("깐풍","중식"),
 ("파스타","양식"),("스테이크","양식"),("피자","양식"),("리조또","양식"),("그라탕","양식"),("양식","양식"),("레스토랑","양식"),("경양식","양식"),
 ("분식","분식"),("김밥","분식"),("떡볶이","분식"),("라면","분식"),("토스트","분식"),
 ("정육","고기"),("고깃집","고기"),("삼겹살","고기"),("고기","고기"),("갈비","고기"),("육회","고기"),("구이","고기"),("바베큐","고기"),
 ("찌개","한식"),("전골","한식"),("한식","한식"),("한정식","한식"),("비빔밥","한식"),("제육","한식"),("주먹밥","한식"),("파전","한식"),("식당","한식"),("갈비찜","한식")]
def kws(place, dishes):
    out = []
    for text in [place, dishes]:
        for part in [p.strip() for p in text.split(",") if p.strip()]:
            for w, k in MAP:
                if w in part:
                    if k not in out: out.append(k)
                    break
    return out[:3] or ["음식점"]
def wc(lat, lon):
    x = -27436106.54335256 + 220093.93048097708*lon - 418.5801503401664*lat
    y = -9356785.720568938 + 483.67035494631216*lon + 277508.68728794076*lat
    return round(x), round(y)
rows = list(csv.DictReader(open("worklist.csv", encoding="utf-8-sig")))
cands = {r["cluster"]+r["sub"]: r for r in csv.DictReader(open("store_candidates.csv", encoding="utf-8-sig"))}
plan = {}
for r in rows:
    if r["pre"]: continue
    r["kws"] = " ".join(kws(r["place"], r["dishes"]))
    plan.setdefault(r["cluster"], [])
    for k in r["kws"].split():
        if k not in plan[r["cluster"]]: plan[r["cluster"]].append(k)
urls = []
for key, ks in plan.items():
    c = cands[key]; x, y = wc(float(c["lat"]), float(c["lon"]))
    for k in ks:
        urls.append((key, k, f"https://map.kakao.com/?urlX={x}&urlY={y}&urlLevel=1&name={key}&q=" + urllib.parse.quote(k)))
with open("identify/search_urls.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["card","kw","url"]); w.writerows(urls)
print(len(urls), "searches over", len(plan), "cards")
print(" | ".join(f"{k}:{'/'.join(v)}" for k, v in plan.items()))
