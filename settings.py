"""설정(config.json)과 인증키(Windows DPAPI 암호화) 저장."""
import json
import os
import secrets
import sys

import win32crypt

from kma import DEFAULT_REGION

APP = "PanelTheme"
# 실행 파일(exe)이면 exe 옆, 소스 실행이면 이 폴더
HOME = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HOME, "config.json")
KEYFILE = os.path.join(os.environ.get("APPDATA", HOME), APP, "weather.key")
BLC_KEYFILE = os.path.join(os.environ.get("APPDATA", HOME), APP, "blc.cred")
RES = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))

THEMES_DIR = os.path.join(HOME, "themes")
BUILTIN_THEMES = {
    "h5": {"name": "섀도 아머", "order": 10, "photo": False, "description": "다크 메탈 & 오렌지 섀도 아머"},
    "h6": {"name": "텔레메트리", "order": 20, "photo": False, "description": "라이트 4컬럼 텔레메트리"},
    "h6d": {"name": "텔레메트리 다크", "order": 30, "photo": False, "description": "다크 4컬럼 텔레메트리"},
    "f9": {"name": "프로미스나인", "order": 40, "photo": True, "description": "fromis_9 · flover 포토 & 네온 에디션"},
}
THEMES = {k: v["name"] for k, v in BUILTIN_THEMES.items()}
DEFAULT = {"theme": "h5", "animate": True, "fps": 30, "quality": 92, "rotate": 90, "number_interval": 2, "smooth": 0.4, "autorun_panel": False,
           "weather": {"enabled": True, "provider": "datago", "region": dict(DEFAULT_REGION)},
           "photo": {"path": "", "interval": 15},
           "blc": {"mode": "demo", "user_id": ""},
           "update": {"auto_check": True, "skip": ""}}


def _safe_theme_path(base_dir, rel_path):
    """Return resolved path inside base_dir if it exists, otherwise empty string."""
    if not isinstance(rel_path, str) or not rel_path.strip():
        return ""
    try:
        base = os.path.realpath(base_dir)
        target = os.path.realpath(os.path.join(base, rel_path.strip()))
        if os.path.commonpath([base, target]) != base:
            return ""
        if os.path.isfile(target):
            return target
    except (OSError, ValueError):
        pass
    return ""


def discover_themes():
    """Discover built-in fallback themes and external themes under THEMES_DIR."""
    items = {}
    for tid, info in BUILTIN_THEMES.items():
        p = os.path.join(RES, "preview", f"{tid}.png")
        items[tid] = {
            "id": tid,
            "name": info["name"],
            "order": float(info["order"]),
            "photo": bool(info["photo"]),
            "description": info["description"],
            "entry_type": "builtin",
            "entry_path": "",
            "dir": "",
            "preview_path": p if os.path.isfile(p) else "",
            "default_photo": "",
            "vehicle": False,
            "external": False,
        }

    if os.path.isdir(THEMES_DIR):
        try:
            subdirs = sorted(os.listdir(THEMES_DIR), key=str.lower)
        except OSError:
            subdirs = []
        for tid in subdirs:
            if tid.startswith(".") or tid.startswith("_"):
                continue
            tdir = os.path.join(THEMES_DIR, tid)
            if not os.path.isdir(tdir):
                continue

            raw = {}
            meta_file = os.path.join(tdir, "theme.json")
            if os.path.isfile(meta_file):
                try:
                    with open(meta_file, encoding="utf-8-sig") as f:
                        loaded = json.load(f)
                    if isinstance(loaded, dict):
                        raw = loaded
                except (OSError, ValueError):
                    raw = {}

            entry_path = ""
            entry_type = ""
            entry_spec = raw.get("entry")
            if isinstance(entry_spec, str) and entry_spec.strip():
                cand = _safe_theme_path(tdir, entry_spec)
                if not cand:
                    continue
                ext = os.path.splitext(cand)[1].lower()
                if ext in (".html", ".htm"):
                    entry_type = "html"
                elif ext == ".js":
                    entry_type = "js"
                else:
                    continue
                entry_path = cand
            else:
                for fname, etype in (("index.html", "html"), ("theme.js", "js")):
                    cand = _safe_theme_path(tdir, fname)
                    if cand:
                        entry_path = cand
                        entry_type = etype
                        break
                if not entry_path:
                    continue

            prev = _safe_theme_path(tdir, raw.get("preview"))
            if not prev:
                for pname in ("preview.png", "preview.jpg", "preview.jpeg", "preview.webp"):
                    prev = _safe_theme_path(tdir, pname)
                    if prev:
                        break
            if not prev and tid in items:
                prev = items[tid]["preview_path"]

            base_info = BUILTIN_THEMES.get(tid, {})
            name = raw.get("name")
            if not isinstance(name, str) or not name.strip():
                name = base_info.get("name", tid)
            order_val = raw.get("order")
            try:
                order = float(order_val) if order_val is not None else float(base_info.get("order", 100))
            except (TypeError, ValueError):
                order = float(base_info.get("order", 100))
            photo = raw.get("photo")
            if not isinstance(photo, bool):
                photo = bool(base_info.get("photo", False))
            vehicle = raw.get("vehicle")
            if not isinstance(vehicle, bool):
                vehicle = bool(base_info.get("vehicle", False))
            desc = raw.get("description")
            if not isinstance(desc, str):
                desc = base_info.get("description", "")

            items[tid] = {
                "id": tid,
                "name": name.strip(),
                "order": order,
                "photo": photo,
                "description": desc.strip(),
                "entry_type": entry_type,
                "entry_path": entry_path,
                "dir": tdir,
                "preview_path": prev,
                "default_photo": _safe_theme_path(tdir, raw.get("default_photo")),
                "vehicle": vehicle,
                "external": True,
            }

    ordered = sorted(items.items(), key=lambda kv: (kv[1]["order"], kv[1]["name"].lower(), kv[0].lower()))
    return dict(ordered)


def photo_source(cfg, meta=None):
    """테마에 쓸 사진: 사용자가 고른 파일/폴더가 있으면 그것, 없으면 테마에 들어 있는 기본 사진"""
    p = (cfg.get("photo", {}).get("path") or "").strip()
    if p and os.path.exists(p):
        return p
    return (meta or {}).get("default_photo", "") if (meta or {}).get("photo") else ""


def theme_signature(meta):
    """Return a hashable file signature for hot-reloading edited external themes."""
    if not meta or not meta.get("external") or not meta.get("dir") or not os.path.isdir(meta["dir"]):
        return ("builtin", meta["id"] if meta else "")
    tdir = meta["dir"]
    entries = []
    try:
        for root, dirs, files in os.walk(tdir):
            dirs[:] = sorted(d for d in dirs if not d.startswith("."))
            for fn in sorted(files):
                fp = os.path.join(root, fn)
                rel = os.path.relpath(fp, tdir).replace("\\", "/")
                try:
                    st = os.stat(fp)
                    entries.append((rel, st.st_mtime_ns, st.st_size))
                except OSError:
                    pass
                if len(entries) >= 200:
                    break
            if len(entries) >= 200:
                break
    except OSError:
        pass
    entries.sort()
    return ("ext", meta["id"], meta.get("entry_type", ""), tuple(entries))


def load():
    cfg = json.loads(json.dumps(DEFAULT))
    try:
        with open(CONFIG, encoding="utf8") as f:
            user = json.load(f)
        w = user.pop("weather", {})
        p = user.pop("photo", {})
        b = user.pop("blc", {})
        u = user.pop("update", {})
        cfg.update({k: v for k, v in user.items() if k in DEFAULT})
        if isinstance(w, dict):
            cfg["weather"].update({k: v for k, v in w.items() if k in DEFAULT["weather"]})
        if isinstance(p, dict):
            cfg["photo"].update({k: v for k, v in p.items() if k in DEFAULT["photo"]})
        if isinstance(b, dict):
            cfg["blc"].update({k: v for k, v in b.items() if k in DEFAULT["blc"]})
        if isinstance(u, dict):
            cfg["update"].update({k: v for k, v in u.items() if k in DEFAULT["update"]})
    except (OSError, ValueError):
        pass
    themes = discover_themes()
    if cfg["theme"] not in themes:
        cfg["theme"] = "h5" if "h5" in themes else next(iter(themes), "h5")
    return cfg


def save(cfg):
    tmp = CONFIG + ".tmp"
    with open(tmp, "w", encoding="utf8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    os.replace(tmp, CONFIG)


def load_key():
    try:
        with open(KEYFILE, "rb") as f:
            return win32crypt.CryptUnprotectData(f.read(), None, None, None, 0)[1].decode("utf8")
    except Exception:
        return ""


def save_key(key):
    key = key.strip()
    if not key:
        if os.path.exists(KEYFILE):
            os.remove(KEYFILE)
        return
    os.makedirs(os.path.dirname(KEYFILE), exist_ok=True)
    with open(KEYFILE, "wb") as f:
        f.write(win32crypt.CryptProtectData(key.encode("utf8"), APP, None, None, None, 0))


def load_blc_cred():
    """DPAPI로 암호화된 B-Lifecare 자격(비밀번호 + 기기 UUID) 복호화."""
    try:
        with open(BLC_KEYFILE, "rb") as f:
            raw = win32crypt.CryptUnprotectData(f.read(), None, None, None, 0)[1].decode("utf8")
        obj = json.loads(raw)
        if isinstance(obj, dict):
            return {"password": str(obj.get("password") or ""), "uuid": str(obj.get("uuid") or "")}
    except Exception:
        pass
    return {"password": "", "uuid": ""}


def save_blc_cred(password, uuid=""):
    """B-Lifecare 비밀번호와 기기 UUID를 DPAPI로 암호화 저장."""
    pwd = (password or "").strip()
    dev = (uuid or "").strip()
    if not dev:
        prev = load_blc_cred()
        dev = prev.get("uuid") or secrets.token_hex(8)
    if not pwd:
        if os.path.exists(BLC_KEYFILE):
            os.remove(BLC_KEYFILE)
        return {"password": "", "uuid": dev}
    os.makedirs(os.path.dirname(BLC_KEYFILE), exist_ok=True)
    payload = json.dumps({"password": pwd, "uuid": dev}, ensure_ascii=False).encode("utf8")
    with open(BLC_KEYFILE, "wb") as f:
        f.write(win32crypt.CryptProtectData(payload, APP, None, None, None, 0))
    return {"password": pwd, "uuid": dev}
