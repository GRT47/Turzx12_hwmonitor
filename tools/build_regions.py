"""기상청 날씨누리의 시도/시군구/동 목록을 받아 regions.json으로 저장한다. (개발할 때 한 번만 실행)

출력: [[행정동코드, 시도, 시군구, 동, nx, ny, 위도, 경도], ...]
"""
import json
import os
import time
import urllib.parse
import urllib.request

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "regions.json")
URL = "https://www.weather.go.kr/w/rest/zone/dong.do?"


def get(**q):
    for n in range(4):
        try:
            req = urllib.request.Request(URL + urllib.parse.urlencode(q), headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except Exception:
            if n == 3:
                raise
            time.sleep(2)


rows = []
for w in get(type="WIDE"):
    cities = get(type="CITY", wideCode=w["code"])
    for c in cities:
        time.sleep(0.15)
        for d in get(type="DONG", wideCode=w["code"], cityCode=c["code"]):
            rows.append([d["code"], w["name"], c["name"], d["name"], int(d["x"]), int(d["y"]), round(float(d["lat"]), 4), round(float(d["lon"]), 4)])
    print(w["name"], len(cities), len(rows), flush=True)
json.dump(rows, open(OUT, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print("저장", len(rows), os.path.getsize(OUT) // 1024, "KB")
