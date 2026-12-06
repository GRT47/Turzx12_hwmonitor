"""B-Lifecare (com.lges.blc 1.9.7) 전기차 배터리 REST API 클라이언트 및 백그라운드 폴러.

B-Lifecare 1.9.7 REST API 규격을 기반으로:
- RSA/ECB/PKCS1Padding(X.509 SPKI DER 공개키) 비밀번호 암호화 (순수 파이썬 구현)
- C200 / F500 로그인 세션 처리 및 C401 / T005 / HTTP 401 시 refreshToken 자동 재시도
- L005(비밀번호 오류) / L003 수신 시 계정 잠금 방지를 위해 자동 재시도 즉시 중단
- 데모 모드(아이오닉 5 롱레인지 AWD) 및 백그라운드 주기 갱신(fast/slow 분리)
"""
import base64
import json
import secrets
import threading
import time
import urllib.error
import urllib.request

API_BASE = "https://prodrestfulapi.batterylifecare.com/api/"
ROOT_BASE = "https://prodrestfulapi.batterylifecare.com"
UA = "PanelTheme/1.0 (B-Lifecare)"
FAST_POLL_SEC = 15 * 60   # 차량 SoC·주행 상태 조회 간격 (15분 영구 고정)
SLOW_POLL_SEC = 30 * 60   # BMS·인증서·배터리 케어 상세 갱신 간격 (30분 유지)


class BlcError(RuntimeError):
    """사용자에게 그대로 보여 줄 수 있는 안전한 오류 메시지 (비밀번호/토큰 미포함)."""


class BlcAuthError(BlcError):
    """인증 오류(L005 비밀번호 불일치, L003 등). 계정 잠금 방지를 위해 자동 재시도하지 않는다."""


def generate_uuid():
    """Android android_id 길이와 동일한 16자리 소문자 hex 기기 UUID."""
    return secrets.token_hex(8)


# ---- 순수 파이썬 ASN.1 / X.509 SPKI RSAES-PKCS1-V1_5 암호화 ----
def _read_der_tlv(buf, pos):
    if pos >= len(buf):
        raise ValueError("DER truncated")
    tag = buf[pos]
    pos += 1
    if pos >= len(buf):
        raise ValueError("DER length missing")
    lb = buf[pos]
    pos += 1
    if lb & 0x80:
        num = lb & 0x7F
        if num == 0 or pos + num > len(buf):
            raise ValueError("DER invalid length")
        length = int.from_bytes(buf[pos:pos + num], "big")
        pos += num
    else:
        length = lb
    end = pos + length
    if end > len(buf):
        raise ValueError("DER bounds exceeded")
    return tag, buf[pos:end], end


def _parse_spki_rsa(public_key_b64):
    clean = (
        (public_key_b64 or "")
        .replace("-----BEGIN PUBLIC KEY-----", "")
        .replace("-----END PUBLIC KEY-----", "")
    )
    clean = "".join(clean.split())
    if not clean:
        raise ValueError("빈 공개키")
    der = base64.b64decode(clean)
    tag, spki, _ = _read_der_tlv(der, 0)
    if tag != 0x30:
        raise ValueError("SPKI SEQUENCE 아님")
    t_alg, _, p = _read_der_tlv(spki, 0)
    if t_alg != 0x30:
        raise ValueError("AlgorithmIdentifier 아님")
    t_bit, bit_val, _ = _read_der_tlv(spki, p)
    if t_bit != 0x03 or not bit_val or bit_val[0] != 0x00:
        raise ValueError("SPKI BIT STRING 오류")
    t_rsa, rsa_seq, _ = _read_der_tlv(bit_val[1:], 0)
    if t_rsa != 0x30:
        raise ValueError("RSA 공개키 SEQUENCE 아님")
    t_n, n_bytes, p2 = _read_der_tlv(rsa_seq, 0)
    t_e, e_bytes, _ = _read_der_tlv(rsa_seq, p2)
    if t_n != 0x02 or t_e != 0x02:
        raise ValueError("RSA INTEGER 파싱 오류")
    return int.from_bytes(n_bytes, "big"), int.from_bytes(e_bytes, "big")


def encrypt_password_rsa(password, public_key_b64):
    """LL7/p::getEncryptStringRSA 동일 규격: trim -> UTF-8 -> RSA/ECB/PKCS1Padding -> Base64."""
    n, e = _parse_spki_rsa(public_key_b64)
    k = (n.bit_length() + 7) // 8
    msg = (password or "").strip().encode("utf-8")
    ps_len = k - len(msg) - 3
    if ps_len < 8:
        raise ValueError("비밀번호가 RSA 키 길이에 비해 너무 깁니다.")
    ps = bytes(secrets.randbelow(255) + 1 for _ in range(ps_len))
    em = b"\x00\x02" + ps + b"\x00" + msg
    c = pow(int.from_bytes(em, "big"), e, n)
    return base64.b64encode(c.to_bytes(k, "big")).decode("ascii")


# ---- HTTP & 토큰 세션 ----
def _build_url(path):
    if path.startswith("/api/"):
        return f"{ROOT_BASE}{path}"
    return f"{API_BASE}{path.lstrip('/')}"


def _raw_request(method, path, access_token="", body=None, timeout=15):
    url = _build_url(path)
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": UA,
    }
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"
    data = None
    if body is not None and method not in ("GET", "HEAD"):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            http_status = resp.status
    except urllib.error.HTTPError as err:
        raw = err.read()
        http_status = err.code
    except OSError as err:
        raise BlcError(f"B-Lifecare 서버 연결 실패: {type(err).__name__}") from None

    try:
        parsed = json.loads(raw.decode("utf-8", "replace"))
    except ValueError:
        raise BlcError(f"B-Lifecare 응답 파싱 오류 (HTTP {http_status})") from None
    if not isinstance(parsed, dict):
        raise BlcError(f"B-Lifecare 비정상 응답 (HTTP {http_status})")
    return http_status, parsed


def login(user_id, password, uuid):
    """공개키 발급 -> RSA 암호화 로그인 -> 세션 dict 반환."""
    uid = (user_id or "").strip()
    pwd = (password or "").strip()
    dev = (uuid or "").strip() or generate_uuid()
    if not uid or not pwd:
        raise BlcAuthError("B-Lifecare 아이디와 비밀번호를 입력하세요.")

    _, key_res = _raw_request("POST", "guest/user/key", body={
        "userId": uid,
        "uuid": dev,
        "signupFlag": False,
    })
    pub_key = (key_res.get("data") or {}).get("publicKey") if isinstance(key_res.get("data"), dict) else None
    if not pub_key:
        code = key_res.get("code") or ""
        msg = key_res.get("message") or "RSA 공개키를 발급받지 못했습니다."
        if code == "L003":
            raise BlcAuthError(msg)
        raise BlcError(f"공개키 조회 실패 ({code or 'ERR'}): {msg}")

    try:
        enc_pw = encrypt_password_rsa(pwd, pub_key)
    except ValueError as err:
        raise BlcError(f"비밀번호 암호화 실패: {err}") from None

    _, login_res = _raw_request("POST", "login", body={
        "userId": uid,
        "password": enc_pw,
        "mobileUuid": dev,
        "mobileOsType": 0,
        "mobileModel": "PanelTheme",
        "fcmToken": "",
        "pwFlag": True,
    })
    code = str(login_res.get("code") or "")
    data = login_res.get("data") if isinstance(login_res.get("data"), dict) else {}
    tok = data.get("tokenInfo") if isinstance(data.get("tokenInfo"), dict) else {}
    access = tok.get("accessToken") or ""

    if code in ("C200", "F500") and access:
        return {
            "user_id": uid,
            "uuid": dev,
            "access_token": access,
            "refresh_token": tok.get("refreshToken") or "",
            "expires_at": tok.get("accessTokenExpiredTime") or (time.time() + 3600) * 1000,
        }

    if code == "L005":
        cnt = data.get("loginErrorCnt")
        cnt_txt = f" ({int(cnt)}/5회)" if isinstance(cnt, (int, float)) else ""
        raise BlcAuthError(f"비밀번호가 일치하지 않습니다{cnt_txt}. 5회 오류 시 계정이 잠깁니다.")
    if code == "L003":
        raise BlcAuthError(login_res.get("message") or "계정 정보를 찾을 수 없습니다.")
    raise BlcError(login_res.get("message") or f"로그인 실패 ({code or 'ERR'})")


def refresh(session):
    """refreshToken 호출로 access_token 갱신."""
    status, res = _raw_request("POST", "refreshToken", body={
        "accessToken": session["access_token"],
        "refreshToken": session["refresh_token"],
    })
    data = res.get("data") if isinstance(res.get("data"), dict) else {}
    new_access = data.get("accessToken") or ""
    if status == 401 or res.get("status") != 200 or not new_access:
        raise BlcError(res.get("message") or "세션이 만료되어 재로그인이 필요합니다.")
    session["access_token"] = new_access
    if data.get("refreshToken"):
        session["refresh_token"] = data["refreshToken"]
    if data.get("tokenExpiredTime"):
        session["expires_at"] = data["tokenExpiredTime"]
    return session


def api_request(session, method, path, body=None):
    """Bearer 토큰 요청 (HTTP 401 / C401 / T005 시 refresh 후 1회 재시도)."""
    status, res = _raw_request(method, path, access_token=session["access_token"], body=body)
    code = str(res.get("code") or "")
    if status == 401 or code in ("C401", "T005"):
        refresh(session)
        status, res = _raw_request(method, path, access_token=session["access_token"], body=body)
        code = str(res.get("code") or "")
    if status >= 400 or (code and code not in ("C200", "F500")):
        raise BlcError(res.get("message") or f"API 오류 ({code or status})")
    return res.get("data")


# ---- 데이터 정규화 & 데모 스냅샷 ----
def _fnum(val):
    if isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _inum(val):
    v = _fnum(val)
    return int(round(v)) if v is not None else None


def demo_snapshot():
    """B-Lifecare 오프라인 데모 차량 (아이오닉 5 롱레인지 AWD, 개인정보 제외)."""
    return {
        "connected": True,
        "demo": True,
        "status": "데모 데이터",
        "updated": time.strftime("%H:%M"),
        "vehicle": {
            "brand": "현대",
            "model": "아이오닉 5 롱레인지 AWD",
            "nickname": "데일리 EV",
            "year": 2024,
            "odometer": 28450,
            "obd": True,
        },
        "soc": 78,
        "range_km": 378,
        "eff_avg": 5.8,
        "eff_weekly": 5.8,
        "eff_last": 6.0,
        "last_odo_diff": 54.0,
        "chrg_status": 0,
        "key_status": False,
        "alarm_min_soc": 25,
        "alarm_target_soc": 80,
        "weather_eff": 92,
        "sohc": 96.4,
        "sohc_status": "최상",
        "energy_kwh": 74.6,
        "energy_spec_kwh": 77.4,
        "life_score": 88.4,
        "rank_per": 14.2,
        "stress_total": 22.5,
        "stress_chg": 19.2,
        "stress_drv": 25.8,
        "slow_cnt": 40,
        "fast_cnt": 12,
        "regen_eff": 24.6,
        "pack_v": 698.4,
        "cell_max_v": 3.924,
        "cell_min_v": 3.912,
        "cell_diff_mv": 12,
        "temp_max": 24.5,
        "temp_min": 21.0,
        "isolation_kohm": 4850,
        "dtc_cnt": 0,
        "rul": [[1, 97.6], [3, 94.1], [5, 91.0], [8, 86.4], [10, 83.2]],
        "tip": "완속 충전 비율 76.9%로 배터리 스트레스 지수가 양호합니다.",
        "last_charge": {
            "type": "급속",
            "kwh": 29.4,
            "soc_start": 41,
            "soc_diff": 39,
        },
    }


def _empty_snapshot(status_text="연동 대기 중"):
    return {
        "connected": False,
        "demo": False,
        "status": status_text,
        "updated": "",
        "vehicle": {"brand": "", "model": "차량 미연결", "nickname": "", "year": None, "odometer": None, "obd": False},
        "soc": None,
        "range_km": None,
        "eff_avg": None,
        "eff_weekly": None,
        "eff_last": None,
        "last_odo_diff": None,
        "chrg_status": 0,
        "key_status": False,
        "alarm_min_soc": None,
        "alarm_target_soc": 80,
        "weather_eff": None,
        "sohc": None,
        "sohc_status": "",
        "energy_kwh": None,
        "energy_spec_kwh": None,
        "life_score": None,
        "rank_per": None,
        "stress_total": None,
        "stress_chg": None,
        "stress_drv": None,
        "slow_cnt": None,
        "fast_cnt": None,
        "regen_eff": None,
        "pack_v": None,
        "cell_max_v": None,
        "cell_min_v": None,
        "cell_diff_mv": None,
        "temp_max": None,
        "temp_min": None,
        "isolation_kohm": None,
        "dtc_cnt": None,
        "rul": [],
        "tip": "",
        "last_charge": None,
    }


def fetch_snapshot(session, lat=37.5636, lon=126.9857, include_slow=True, prev_slow=None):
    """B-Lifecare 실시간 데이터 수집 후 테마용 평면 dict 반환."""
    snap = json.loads(json.dumps(prev_slow)) if isinstance(prev_slow, dict) else _empty_snapshot("연결됨")

    main = api_request(session, "POST", "member/main", body={"latitude": float(lat), "longitude": float(lon)})
    main = main if isinstance(main, dict) else {}
    vi = main.get("vehicleInfo") if isinstance(main.get("vehicleInfo"), dict) else None
    if not vi:
        st = api_request(session, "GET", "member/user/main/vehicleStatus")
        vi = st if isinstance(st, dict) else {}

    snap["connected"] = True
    snap["demo"] = False
    snap["status"] = "실시간 연동"
    snap["updated"] = time.strftime("%H:%M")

    if vi:
        if vi.get("socDisplay") is not None:
            snap["soc"] = _fnum(vi.get("socDisplay"))
        if vi.get("drivingDistance") is not None:
            snap["range_km"] = _inum(vi.get("drivingDistance"))
        if vi.get("electricEfficiencyAvg") is not None:
            snap["eff_avg"] = _fnum(vi.get("electricEfficiencyAvg"))
        if vi.get("chrgStatus") is not None:
            snap["chrg_status"] = _inum(vi.get("chrgStatus")) or 0
        if vi.get("keyStatus") is not None:
            snap["key_status"] = bool(vi.get("keyStatus"))
        if vi.get("alarmMinSoc") is not None:
            snap["alarm_min_soc"] = _inum(vi.get("alarmMinSoc"))
        if vi.get("alarmTargetSoc") is not None:
            snap["alarm_target_soc"] = _inum(vi.get("alarmTargetSoc"))

    w_cur = ((main.get("weatherList") or {}).get("current")) if isinstance(main.get("weatherList"), dict) else None
    if isinstance(w_cur, dict) and w_cur.get("batteryEfficiencyCurrent") is not None:
        snap["weather_eff"] = _inum(w_cur.get("batteryEfficiencyCurrent"))

    recs = main.get("recommendationMessageList")
    if isinstance(recs, list) and recs and isinstance(recs[0], str):
        snap["tip"] = recs[0]

    certs = main.get("certificationList") if isinstance(main.get("certificationList"), list) else []

    if include_slow:
        # 1) 대표 차량 정보
        try:
            vinfo = api_request(session, "GET", "member/user/getVehicleInfo")
            if not isinstance(vinfo, dict) or not vinfo.get("repCarClassNm"):
                vlist = api_request(session, "GET", "member/mypage/vehicle/list")
                if isinstance(vlist, list) and vlist:
                    vinfo = next((x for x in vlist if isinstance(x, dict) and x.get("curVehicle")), vlist[0])
            if isinstance(vinfo, dict):
                snap["vehicle"] = {
                    "brand": vinfo.get("brandNm") or "",
                    "model": vinfo.get("repCarClassNm") or vinfo.get("vehicleModel") or "전기차",
                    "nickname": vinfo.get("vehicleNickNm") or "",
                    "year": _inum(vinfo.get("yearType") or vinfo.get("promotionYearType")),
                    "odometer": _inum(vinfo.get("userInputOdometer")),
                    "obd": bool(vinfo.get("isObdInstall")),
                }
        except BlcError:
            pass

        # 2) 배터리 케어 (수명 점수, 스트레스, RUL, 충·방전 통계)
        try:
            bc = api_request(session, "GET", "member/batteryCareInfo")
            if isinstance(bc, dict):
                sc = bc.get("batteryCareScoreInfo") if isinstance(bc.get("batteryCareScoreInfo"), dict) else {}
                rk = bc.get("batteryCareRankInfo") if isinstance(bc.get("batteryCareRankInfo"), dict) else {}
                cs = bc.get("batteryCareChargeStatisticsInfo") if isinstance(bc.get("batteryCareChargeStatisticsInfo"), dict) else {}
                if sc.get("lifeScore") is not None:
                    snap["life_score"] = _fnum(sc.get("lifeScore"))
                if sc.get("lifeScoreRankPer") is not None:
                    snap["rank_per"] = _fnum(sc.get("lifeScoreRankPer"))
                elif rk.get("totalRankPer") is not None:
                    snap["rank_per"] = _fnum(rk.get("totalRankPer"))
                snap["stress_total"] = _fnum(sc.get("stressTotalScore"))
                snap["stress_chg"] = _fnum(sc.get("stressChgScore"))
                snap["stress_drv"] = _fnum(sc.get("stressDrvScore"))
                if not snap.get("tip") and sc.get("lifeScoreRecommendationMessage"):
                    snap["tip"] = str(sc["lifeScoreRecommendationMessage"])
                snap["slow_cnt"] = _inum(cs.get("normalChargeCnt"))
                snap["fast_cnt"] = _inum(cs.get("rapidChargeCnt"))
                snap["regen_eff"] = _fnum(cs.get("regenDrivingEfficiency"))
                rlist = bc.get("batteryCareRulList")
                if isinstance(rlist, list):
                    pts = []
                    for r in rlist:
                        if isinstance(r, dict) and r.get("year") is not None and r.get("rul") is not None:
                            pts.append([int(r["year"]), round(float(r["rul"]), 1)])
                    if pts:
                        snap["rul"] = pts[:6]
        except BlcError:
            pass

        # 3) 주행 / 전비 요약
        try:
            dr = api_request(session, "POST", "v1_1/driveInfo", body={"latitude": float(lat), "longitude": float(lon)})
            if isinstance(dr, dict):
                if dr.get("currentDriveDistance") is not None:
                    snap["range_km"] = _inum(dr.get("currentDriveDistance"))
                ld = dr.get("lastDriveInfo") if isinstance(dr.get("lastDriveInfo"), dict) else {}
                wk = dr.get("weeklyElectricEfficiencyInfo") if isinstance(dr.get("weeklyElectricEfficiencyInfo"), dict) else {}
                snap["eff_last"] = _fnum(ld.get("electricEfficiency"))
                snap["last_odo_diff"] = _fnum(ld.get("odoDiff"))
                snap["eff_weekly"] = _fnum(wk.get("weeklyElectricEfficiencyAvg"))
                if ld.get("odoMeter") is not None and not snap["vehicle"].get("odometer"):
                    snap["vehicle"]["odometer"] = _inum(ld.get("odoMeter"))
        except BlcError:
            pass

        # 4) 충전 습관 요약
        try:
            ch = api_request(session, "GET", "analysis/charge/record/summary")
            if isinstance(ch, dict):
                if snap.get("slow_cnt") is None:
                    snap["slow_cnt"] = _inum(ch.get("stSlowChgCount") or ch.get("slowChargeCount"))
                if snap.get("fast_cnt") is None:
                    snap["fast_cnt"] = _inum(ch.get("stFastChgCount"))
                rec = ch.get("chargeRecord") if isinstance(ch.get("chargeRecord"), dict) else {}
                if rec:
                    ctype = rec.get("chargeStatusType") or ("급속" if rec.get("chargeStatus") == 1 else "완속")
                    snap["last_charge"] = {
                        "type": str(ctype),
                        "kwh": _fnum(rec.get("powerDiff")),
                        "soc_start": _inum(rec.get("socStart")),
                        "soc_diff": _inum(rec.get("socDiff")),
                    }
        except BlcError:
            pass

        # 5) 인증서 & BMS 상세 (SOHC, 팩/셀 전압, 온도, 절연저항, DTC)
        try:
            if not certs:
                cm = api_request(session, "GET", "member/certification/main")
                if isinstance(cm, dict) and isinstance(cm.get("certificationList"), list):
                    certs = cm["certificationList"]
            chosen = next((c for c in certs if isinstance(c, dict) and c.get("isCertificationEnable")), None)
            if not chosen and certs and isinstance(certs[0], dict):
                chosen = certs[0]
            cnum = chosen.get("certificationNumber") if chosen else None
            if cnum:
                det = api_request(session, "POST", "v2/member/certification/detail", body={"certificationNumber": cnum})
                if isinstance(det, dict):
                    perf = det.get("performanceInfo") if isinstance(det.get("performanceInfo"), dict) else {}
                    bms = det.get("bmsInfo") if isinstance(det.get("bmsInfo"), dict) else {}
                    diag = det.get("diagInfo") if isinstance(det.get("diagInfo"), dict) else {}
                    snap["sohc"] = _fnum(perf.get("sohc"))
                    snap["sohc_status"] = str(perf.get("sohcStatus") or "")
                    snap["energy_kwh"] = _fnum(perf.get("batteryEnergy"))
                    snap["energy_spec_kwh"] = _fnum(perf.get("batteryEnergySpec"))
                    snap["pack_v"] = _fnum(bms.get("packVoltage"))
                    cmax = _fnum(bms.get("cellVoltageMax"))
                    cmin = _fnum(bms.get("cellVoltageMin"))
                    snap["cell_max_v"] = cmax
                    snap["cell_min_v"] = cmin
                    if cmax is not None and cmin is not None:
                        snap["cell_diff_mv"] = int(round((cmax - cmin) * 1000))
                    snap["temp_max"] = _fnum(bms.get("batteryTemperatureMax"))
                    snap["temp_min"] = _fnum(bms.get("batteryTemperatureMin"))
                    snap["isolation_kohm"] = _inum(bms.get("isolationResistance"))
                    snap["dtc_cnt"] = _inum(diag.get("errorCodeCnt"))
        except BlcError:
            pass

    return snap


def test_connection(mode, user_id, password, region, uuid=""):
    """GUI '연결 테스트'용 단발 확인. 성공 시 요약 문자열 반환, 실패 시 BlcError."""
    if mode == "demo":
        d = demo_snapshot()
        return f"데모 모드 · {d['vehicle']['model']} (SoC {d['soc']}%, {d['range_km']} km, SOHC {d['sohc']}%)"
    if mode != "live":
        return "차량 배터리 연동이 꺼져 있습니다."
    sess = login(user_id, password, uuid)
    lat = float((region or {}).get("lat", 37.5636))
    lon = float((region or {}).get("lon", 126.9857))
    snap = fetch_snapshot(sess, lat, lon, include_slow=True)
    model = snap["vehicle"].get("model") or "전기차"
    soc = f"{snap['soc']:.0f}%" if snap.get("soc") is not None else "--%"
    rng = f"{snap['range_km']} km" if snap.get("range_km") is not None else "-- km"
    sohc = f", SOHC {snap['sohc']:.1f}%" if snap.get("sohc") is not None else ""
    return f"{model} · SoC {soc}, 주행가능 {rng}{sohc}"


class BlifeCare(threading.Thread):
    """백그라운드 B-Lifecare 폴러. 오류 시에도 테마 엔진을 멈추지 않는다."""

    def __init__(self, mode="demo", user_id="", password="", uuid="", region=None):
        super().__init__(daemon=True)
        self.args = (mode, (user_id or "").strip(), (password or "").strip(), uuid or "", dict(region or {}))
        self.value = demo_snapshot() if mode == "demo" else None
        self.at = time.monotonic() if mode == "demo" else None
        self.message = "데모 데이터 사용 중" if mode == "demo" else ("연결 중" if mode == "live" else "사용 안 함")
        self.gen = 0
        self._session = None
        self._last_slow_at = 0.0
        self.wake, self.stopped = threading.Event(), False

    def configure(self, mode, user_id, password, uuid, region):
        nxt = (mode, (user_id or "").strip(), (password or "").strip(), uuid or "", dict(region or {}))
        if nxt == self.args:
            return
        cred_changed = nxt[:4] != self.args[:4]
        self.args = nxt
        if cred_changed:
            self._session = None
            self._last_slow_at = 0.0
        if mode == "demo":
            self.value = demo_snapshot()
            self.at = time.monotonic()
            self.message = "데모 데이터 사용 중"
        elif mode == "live":
            if cred_changed:
                self.value = None
                self.at = None
            self.message = "B-Lifecare 연결 중"
        else:
            self.value = None
            self.at = None
            self.message = "사용 안 함"
        self.gen += 1
        self.wake.set()

    def stop(self):
        self.stopped = True
        self.wake.set()

    def current(self):
        mode = self.args[0]
        if mode == "demo":
            return demo_snapshot()
        if mode != "live":
            return _empty_snapshot("차량 연동 꺼짐")
        if self.value is None or self.at is None or time.monotonic() - self.at > 7200:
            return _empty_snapshot(self.message)
        return self.value

    def run(self):
        while not self.stopped:
            gen, (mode, uid, pwd, dev, region) = self.gen, self.args
            if mode != "live":
                self.wake.wait(60)
                self.wake.clear()
                continue
            wait = FAST_POLL_SEC
            try:
                if not uid or not pwd:
                    raise BlcAuthError("설정 → 차량 배터리에서 B-Lifecare 계정을 입력하세요.")
                if self._session is None:
                    self._session = login(uid, pwd, dev)
                now = time.monotonic()
                need_slow = (now - self._last_slow_at >= SLOW_POLL_SEC) or self.value is None
                lat = float(region.get("lat", 37.5636))
                lon = float(region.get("lon", 126.9857))
                snap = fetch_snapshot(self._session, lat, lon, include_slow=need_slow, prev_slow=self.value)
                if gen == self.gen:
                    self.value = snap
                    self.at = time.monotonic()
                    if need_slow:
                        self._last_slow_at = self.at
                    soc = f"{snap['soc']:.0f}%" if snap.get("soc") is not None else "--%"
                    self.message = f"{snap['vehicle'].get('model', 'EV')} {soc} · {time.strftime('%H:%M')}"
            except BlcAuthError as err:
                if gen == self.gen:
                    self.message = str(err)
                    self._session = None
                # 계정 잠금 방지를 위해 설정 변경 전까지 재시도하지 않고 대기
                if gen == self.gen:
                    self.wake.wait()
                    self.wake.clear()
                continue
            except BlcError as err:
                if gen == self.gen:
                    self.message = str(err)
                wait = 120
            except Exception as err:
                if gen == self.gen:
                    self.message = f"차량 데이터 오류: {type(err).__name__}"
                wait = 120
            if gen == self.gen:
                self.wake.wait(wait)
            self.wake.clear()
