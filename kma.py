"""기상청 날씨.

1) 정식 API: 단기예보 조회서비스(VilageFcstInfoService_2.0). 공공데이터포털 또는 기상청 API허브의 무료 인증키 필요
2) 인증키가 없을 때: 날씨누리 동네예보 RSS. 2025-03-31 중단 공지된 서비스라 예고 없이 끊길 수 있다
"""
import datetime as dt
import json
import math
import os
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

BASES = {
    "datago": ("https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/", "serviceKey"),
    "apihub": ("https://apihub.kma.go.kr/api/typ02/openApi/VilageFcstInfoService_2.0/", "authKey"),
}
RSS = "https://www.weather.go.kr/w/rss/dfs/hr1-forecast.do?zone="
KST = dt.timezone(dt.timedelta(hours=9))
UA = {"User-Agent": "Mozilla/5.0"}
DEFAULT_REGION = {"code": "1114055000", "sido": "서울특별시", "sigungu": "중구", "dong": "명동", "nx": 60, "ny": 127, "lat": 37.5636, "lon": 126.9857}


class WeatherError(RuntimeError):
    """사용자에게 그대로 보여줄 수 있는 오류. 인증키를 담지 않는다."""


# ---- 지역 ----
def _res(name):
    return os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), name)


def load_regions():
    keys = ("code", "sido", "sigungu", "dong", "nx", "ny", "lat", "lon")
    with open(_res("regions.json"), encoding="utf8") as f:
        return [dict(zip(keys, r)) for r in json.load(f)]


def region_name(r):
    parts = [r["sido"]] + ([r["sigungu"]] if r["sigungu"] != r["sido"] else []) + [r["dong"]]
    return " ".join(parts)


def search_regions(regions, text, limit=60):
    words = text.split()
    if not words:
        return []
    hit = []
    for r in regions:
        full = region_name(r)
        if all(w in full for w in words):
            # 동 이름이 검색어로 시작하면 먼저
            hit.append((not r["dong"].startswith(words[-1]), len(r["dong"]), full, r))
    hit.sort(key=lambda h: h[:3])
    return [h[3] for h in hit[:limit]]


# ---- 공통 ----
def is_day(lat, lon, now=None):
    """태양 고도로 낮/밤 판단."""
    t = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
    g = 2 * math.pi / 365 * (t.timetuple().tm_yday - 1 + (t.hour - 12) / 24)
    decl = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g)
    eq = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    ha = math.radians((t.hour * 60 + t.minute + eq + 4 * lon) / 4 - 180)
    la = math.radians(lat)
    return math.sin(la) * math.sin(decl) + math.cos(la) * math.cos(decl) * math.cos(ha) > -0.0145


# 강수형태 -> (아이콘용 코드, 표시 글자)
PTY = {1: (61, "비"), 2: (61, "비/눈"), 3: (73, "눈"), 4: (80, "소나기"), 5: (51, "빗방울"), 6: (51, "빗방울/눈날림"), 7: (77, "눈날림")}
SKY = {1: (0, "맑음"), 3: (2, "구름많음"), 4: (3, "흐림")}


def _result(region, temp, sky, pty, reh, pop, source):
    code, text = PTY.get(pty) or SKY.get(sky) or (3, "흐림")
    return {"temp": temp, "code": code, "text": text, "day": is_day(region["lat"], region["lon"]), "reh": reh, "pop": pop, "source": source}


def _get(url, timeout=12):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise WeatherError("인증키가 거부되었습니다. 키와 제공처를 확인하고, 발급 직후라면 잠시 뒤 다시 시도하세요.") from None
        raise WeatherError(f"기상청 서버 오류 ({e.code})") from None
    except OSError:
        raise WeatherError("인터넷에 연결할 수 없거나 기상청이 응답하지 않습니다.") from None


# ---- 정식 API ----
_CODES = {"03": "데이터가 없습니다. 잠시 뒤 다시 시도합니다.", "20": "이 키로는 접근할 수 없습니다. 단기예보 조회서비스 활용신청을 확인하세요.", "22": "오늘 요청 한도를 넘었습니다.",
          "30": "등록되지 않은 인증키입니다.", "31": "기한이 지난 인증키입니다."}


def _api(provider, key, op, base, region, rows):
    root, param = BASES[provider]
    q = {"pageNo": 1, "numOfRows": rows, "dataType": "JSON", "base_date": base.strftime("%Y%m%d"), "base_time": base.strftime("%H%M"),
         "nx": region["nx"], "ny": region["ny"], param: urllib.parse.unquote(key.strip())}
    raw = _get(root + op + "?" + urllib.parse.urlencode(q))
    try:
        res = json.loads(raw)["response"]
        code = str(res["header"]["resultCode"])
        if code not in ("00", "0"):
            raise WeatherError(_CODES.get(code, f"기상청 API 오류 ({code})"))
        return res["body"]["items"]["item"]
    except (ValueError, KeyError, TypeError):
        text = raw.decode("utf8", "replace")
        if "SERVICE_KEY" in text or "SERVICE KEY" in text or "인증" in text or "authKey" in text:
            raise WeatherError("등록되지 않았거나 잘못된 인증키입니다.") from None
        raise WeatherError("기상청 응답을 읽을 수 없습니다.") from None


def fetch_api(provider, key, region):
    now = dt.datetime.now(KST)
    b = (now - dt.timedelta(minutes=15)).replace(minute=0)
    obs = {i["category"]: i["obsrValue"] for i in _api(provider, key, "getUltraSrtNcst", b, region, 20)}
    b = (now - dt.timedelta(minutes=46)).replace(minute=30)
    sky = min((i for i in _api(provider, key, "getUltraSrtFcst", b, region, 80) if i["category"] == "SKY"), key=lambda i: i["fcstDate"] + i["fcstTime"], default=None)
    t = now - dt.timedelta(minutes=15)
    b = t.replace(minute=0) - dt.timedelta(hours=(t.hour - 2) % 3)
    cur = now.strftime("%Y%m%d%H00")
    pop = min((i for i in _api(provider, key, "getVilageFcst", b, region, 200) if i["category"] == "POP" and i["fcstDate"] + i["fcstTime"] >= cur), key=lambda i: i["fcstDate"] + i["fcstTime"], default=None)
    temp = float(obs["T1H"])
    if temp < -90 or temp > 60:
        raise WeatherError("관측값이 아직 없습니다.")
    return _result(region, temp, int(sky["fcstValue"]) if sky else 1, int(float(obs.get("PTY", 0))), round(float(obs["REH"])), int(pop["fcstValue"]) if pop else None, "기상청 API")


# ---- RSS (인증키 없음) ----
def fetch_rss(region):
    raw = _get(RSS + region["code"])
    try:
        root = ET.fromstring(raw)
        tm = dt.datetime.strptime(root.find(".//header/tm").text.strip(), "%Y%m%d%H%M").replace(tzinfo=KST)
        now = dt.datetime.now(KST)
        best = None
        for d in root.iter("data"):
            day = tm.replace(hour=0, minute=0) + dt.timedelta(days=int(d.findtext("day")))
            at = day + dt.timedelta(hours=int(d.findtext("hour")))
            gap = abs((at - now).total_seconds())
            if best is None or gap < best[0]:
                best = (gap, d)
        if best is None or best[0] > 3 * 3600:
            raise WeatherError("동네예보 RSS에 현재 시각 자료가 없습니다. 인증키 사용을 권장합니다.")
        d = best[1]
        # RSS의 강수 코드는 단기예보와 같다(0~4)
        return _result(region, float(d.findtext("temp")), int(float(d.findtext("sky"))), int(float(d.findtext("pty"))), round(float(d.findtext("reh"))), int(float(d.findtext("pop"))), "동네예보 RSS")
    except (ET.ParseError, AttributeError, TypeError, ValueError):
        raise WeatherError("동네예보 RSS를 읽을 수 없습니다. 서비스가 종료되었을 수 있으니 인증키를 등록하세요.") from None


def fetch(region, provider="datago", key=""):
    return fetch_api(provider, key, region) if key else fetch_rss(region)


class Weather(threading.Thread):
    """10분마다 갱신, 실패하면 1분 뒤 재시도. 2시간 넘게 못 받으면 화면에서 값을 비운다."""

    def __init__(self, region, provider="datago", key=""):
        super().__init__(daemon=True)
        self.args = (region, provider, key)
        self.value, self.at, self.message, self.gen = None, None, "날씨 받는 중", 0
        self.wake, self.stopped = threading.Event(), False

    def configure(self, region, provider, key):
        if (region, provider, key) != self.args:
            self.args = (region, provider, key)
            self.value, self.at, self.message = None, None, "날씨 받는 중"
            self.gen += 1
            self.wake.set()

    def stop(self):
        self.stopped = True
        self.wake.set()

    def current(self):
        """화면(theme.html)의 setWeather에 넘길 값"""
        r = self.args[0]
        city, v = r["dong"], self.value
        if v is None or self.at is None or time.monotonic() - self.at > 7200:
            return {"temp": None, "code": None, "day": True, "text": "", "sub": "", "city": city}
        sub = " ".join(([f"강수 {v['pop']}%"] if v["pop"] is not None else []) + [f"습도 {v['reh']}%"])
        return {"temp": v["temp"], "code": v["code"], "day": is_day(r["lat"], r["lon"]), "text": v["text"], "sub": sub, "city": city}

    def run(self):
        while not self.stopped:
            gen, args = self.gen, self.args
            try:
                v = fetch(*args)
                if gen == self.gen:
                    self.value, self.at = v, time.monotonic()
                    self.message = f"{v['text']} {v['temp']:.0f}° · {v['source']} · {time.strftime('%H:%M')}"
                wait = 600
            except WeatherError as e:
                if gen == self.gen:
                    self.message = str(e)
                wait = 60
            except Exception as e:  # 예상 못 한 응답이어도 화면은 멈추지 않는다
                if gen == self.gen:
                    self.message = f"날씨 처리 오류: {type(e).__name__}"
                wait = 60
            if gen == self.gen:
                self.wake.wait(wait)
            self.wake.clear()


if __name__ == "__main__":
    rs = load_regions()
    print(len(rs), [region_name(r) for r in search_regions(rs, "강남 역삼")], [region_name(r) for r in search_regions(rs, "세종 한솔")])
    print(fetch(DEFAULT_REGION))
