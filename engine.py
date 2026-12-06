"""테마를 그려 패널로 보내는 엔진. GUI와 명령줄이 함께 쓴다.

보이지 않는 Chrome/Edge가 theme.html을 그리고, 화면 프레임(JPEG)을 그대로 USB로 보낸다.
"""
import asyncio
import base64
import concurrent.futures
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.parse

import usb.core
import websockets
from PIL import Image, ImageEnhance, ImageOps

import blc
import settings
from kma import Weather
from panel import HEIGHT, WIDTH, Panel, PanelBusy
from sensors import Sensors

PHOTO_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}


def _photo_signature(path_str):
    """Return a lightweight signature for a photo file or folder to detect changes."""
    if not path_str or not os.path.exists(path_str):
        return ("", None)
    try:
        if os.path.isfile(path_str):
            return ("file", path_str, os.path.getmtime(path_str))
        if os.path.isdir(path_str):
            entries = []
            for name in sorted(os.listdir(path_str), key=str.lower):
                if os.path.splitext(name)[1].lower() in PHOTO_EXTS:
                    fp = os.path.join(path_str, name)
                    if os.path.isfile(fp):
                        entries.append((name, os.path.getmtime(fp)))
                    if len(entries) >= 50:
                        break
            return ("dir", path_str, tuple(entries))
    except OSError:
        pass
    return ("err", path_str)


def _ambient_hex(rgb, base=(13, 8, 28), mix_ratio=0.30):
    r = max(0, min(255, int(base[0] * (1 - mix_ratio) + rgb[0] * mix_ratio)))
    g = max(0, min(255, int(base[1] * (1 - mix_ratio) + rgb[1] * mix_ratio)))
    b = max(0, min(255, int(base[2] * (1 - mix_ratio) + rgb[2] * mix_ratio)))
    return f"#{r:02x}{g:02x}{b:02x}"


def prepare_photos(path_str, out_dir, max_count=50, width=448, height=560):
    """Crop/resize static photos to 4:5 JPEGs, preserve animated GIF/WebP, and extract palettes."""
    for name in os.listdir(out_dir):
        if name.startswith("photo_") or name.startswith("aura_"):
            try:
                os.remove(os.path.join(out_dir, name))
            except OSError:
                pass
    if not path_str or not os.path.exists(path_str):
        return []
    files = []
    if os.path.isfile(path_str):
        if os.path.splitext(path_str)[1].lower() in PHOTO_EXTS:
            files = [path_str]
    elif os.path.isdir(path_str):
        for name in sorted(os.listdir(path_str), key=str.lower):
            if os.path.splitext(name)[1].lower() in PHOTO_EXTS:
                fp = os.path.join(path_str, name)
                if os.path.isfile(fp):
                    files.append(fp)
                if len(files) >= max_count:
                    break
    out = []
    target = width / height
    for idx, fp in enumerate(files):
        try:
            ext = os.path.splitext(fp)[1].lower()
            stem = os.path.splitext(os.path.basename(fp))[0]
            with Image.open(fp) as im:
                is_anim = bool(getattr(im, "is_animated", False) and getattr(im, "n_frames", 1) > 1)
                if is_anim:
                    w, h = im.size
                    if w <= 0 or h <= 0:
                        continue
                    f0 = im.convert("RGB")
                    tiny = ImageEnhance.Color(f0.resize((3, 3), Image.Resampling.BILINEAR)).enhance(1.4)
                    pal = [_ambient_hex(tiny.getpixel(pt)) for pt in ((0, 0), (1, 1), (2, 2))]
                    align = "xMidYMin slice" if (h > w * 1.30) else "xMidYMid slice"
                    fname = f"photo_{idx}{ext}"
                    dst = os.path.join(out_dir, fname)
                    shutil.copyfile(fp, dst)
                    out.append({"src": pathlib.Path(dst).resolve().as_uri(), "pal": pal, "name": stem, "anim": True, "align": align})
                    continue
                im = ImageOps.exif_transpose(im).convert("RGB")
                w, h = im.size
                if w <= 0 or h <= 0:
                    continue
                if w / h > target:
                    cw = min(w, int(round(h * target)))
                    left = (w - cw) // 2
                    cropped = im.crop((left, 0, left + cw, h))
                else:
                    ch = min(h, int(round(w / target)))
                    top = int((h - ch) * 0.22) if h > ch else 0
                    cropped = im.crop((0, top, w, top + ch))
                resized = cropped.resize((width, height), Image.Resampling.LANCZOS)
                fname = f"photo_{idx}.jpg"
                dst = os.path.join(out_dir, fname)
                resized.save(dst, "JPEG", quality=92)
                tiny = ImageEnhance.Color(resized.resize((3, 3), Image.Resampling.BILINEAR)).enhance(1.4)
                pal = [_ambient_hex(tiny.getpixel(pt)) for pt in ((0, 0), (1, 1), (2, 2))]
                out.append({"src": pathlib.Path(dst).resolve().as_uri(), "pal": pal, "name": stem})
        except Exception:
            continue
    return out


def _log(msg):
    """Append a timestamped line to paneltheme.log with 256KB size cap."""
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n"
    for path in (
        os.path.join(settings.HOME, "paneltheme.log"),
        os.path.join(os.environ.get("APPDATA", settings.HOME), settings.APP, "paneltheme.log"),
    ):
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            if os.path.exists(path) and os.path.getsize(path) > 256 * 1024:
                with open(path, "rb") as f:
                    f.seek(-64 * 1024, os.SEEK_END)
                    tail = f.read()
                nl = tail.find(b"\n")
                if nl >= 0:
                    tail = tail[nl + 1:]
                with open(path, "wb") as f:
                    f.write(tail)
            with open(path, "a", encoding="utf8") as f:
                f.write(line)
            return
        except OSError:
            continue


def _cleanup_old_temp(max_age_sec=86400):
    """Best-effort removal of stale paneltheme_* temp directories older than 24h."""
    tmp = tempfile.gettempdir()
    cutoff = time.time() - max_age_sec
    try:
        for name in os.listdir(tmp):
            if not name.startswith("paneltheme_"):
                continue
            p = os.path.join(tmp, name)
            try:
                if os.path.isdir(p) and os.path.getmtime(p) < cutoff:
                    shutil.rmtree(p, ignore_errors=True)
            except OSError:
                pass
    except OSError:
        pass


def find_browser():
    roots = [os.environ.get(k, "") for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
    for tail in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe"):
        for r in roots:
            p = os.path.join(r, tail)
            if r and os.path.exists(p):
                return p
    raise RuntimeError("Chrome 또는 Edge를 찾을 수 없습니다.")


class Browser:
    """창 없는 브라우저와 최소한의 DevTools 연결"""

    def __init__(self, on_frame):
        self.on_frame, self.n, self.wait, self.events = on_frame, 0, {}, {}
        self.proc = self.ws = self.session = self.reader = None
        self._preload_id = None
        self._current_url = None
        _cleanup_old_temp()
        self.dir = tempfile.mkdtemp(prefix="paneltheme_")

    async def start(self):
        self.proc = subprocess.Popen(
            [find_browser(), "--headless=new", "--remote-debugging-port=0", "--user-data-dir=" + os.path.join(self.dir, "p"), "--no-first-run",
             "--no-default-browser-check", "--disable-extensions", "--disable-background-networking", "--disable-sync", "--disable-component-update",
             "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--hide-scrollbars", "--force-device-scale-factor=1",
             f"--window-size={WIDTH},{HEIGHT}", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
        portfile = os.path.join(self.dir, "p", "DevToolsActivePort")
        for _ in range(250):
            if os.path.exists(portfile):
                try:
                    lines = open(portfile, encoding="utf8").read().split()
                    if len(lines) >= 2:
                        break
                except OSError:
                    pass
            if self.proc.poll() is not None:
                raise RuntimeError("브라우저가 시작되지 않았습니다.")
            await asyncio.sleep(0.1)
        else:
            raise RuntimeError("브라우저 응답이 없습니다.")
        self.ws = await websockets.connect(f"ws://127.0.0.1:{lines[0]}{lines[1]}", max_size=2**24, ping_interval=None)
        self.session = None
        self.reader = asyncio.create_task(self._read())
        target = next(t for t in (await self.cmd("Target.getTargets"))["targetInfos"] if t["type"] == "page")
        self.session = (await self.cmd("Target.attachToTarget", targetId=target["targetId"], flatten=True))["sessionId"]
        await self.cmd("Page.enable")
        await self.cmd("Network.enable")
        await self.cmd("Network.setCacheDisabled", cacheDisabled=True)
        await self.cmd("Emulation.setDeviceMetricsOverride", width=WIDTH, height=HEIGHT, deviceScaleFactor=1, mobile=False)

    async def _read(self):
        try:
            async for raw in self.ws:
                m = json.loads(raw)
                if "id" in m:
                    f = self.wait.pop(m["id"], None)
                    if f and not f.done():
                        f.set_result(m)
                elif m.get("method") == "Page.screencastFrame":
                    self.on_frame(base64.b64decode(m["params"]["data"]))
                    await self.send("Page.screencastFrameAck", sessionId=m["params"]["sessionId"])
                elif m.get("method") in self.events:
                    self.events[m["method"]].set()
        except (websockets.ConnectionClosed, OSError):
            pass
        finally:
            for f in self.wait.values():
                if not f.done():
                    f.set_exception(ConnectionError("브라우저 연결이 끊겼습니다."))

    async def send(self, method, **params):
        self.n += 1
        msg = {"id": self.n, "method": method, "params": params}
        if self.session:
            msg["sessionId"] = self.session
        await self.ws.send(json.dumps(msg))
        return self.n

    async def cmd(self, method, **params):
        f = asyncio.get_running_loop().create_future()
        mid = self.n + 1
        self.wait[mid] = f
        try:
            await self.send(method, **params)
            m = await asyncio.wait_for(f, 20)
        finally:
            self.wait.pop(mid, None)
        if "error" in m:
            raise RuntimeError(f"{method}: {m['error'].get('message')}")
        return m["result"]

    async def call(self, expr):
        r = await self.cmd("Runtime.evaluate", expression=expr)
        if "exceptionDetails" in r:
            raise RuntimeError("화면 오류: " + r["exceptionDetails"].get("text", ""))

    async def _clear_preload(self):
        if self._preload_id is not None:
            try:
                await self.cmd("Page.removeScriptToEvaluateOnNewDocument", identifier=self._preload_id)
            except Exception:
                pass
            self._preload_id = None

    async def load(self, html):
        await self._clear_preload()
        path = os.path.join(self.dir, "page.html")
        with open(path, "w", encoding="utf8") as f:
            f.write(html)
        url = "file:///" + urllib.parse.quote(path.replace("\\", "/"), safe="/:")
        self._current_url = url
        done = self.events["Page.loadEventFired"] = asyncio.Event()
        await self.cmd("Page.navigate", url=url)
        await asyncio.wait_for(done.wait(), 20)

    async def load_file(self, path, preload_js=None):
        await self._clear_preload()
        if preload_js:
            res = await self.cmd("Page.addScriptToEvaluateOnNewDocument", source=preload_js)
            self._preload_id = res.get("identifier")
        url = pathlib.Path(path).resolve().as_uri()
        done = self.events["Page.loadEventFired"] = asyncio.Event()
        if url == self._current_url:
            await self.cmd("Page.reload", ignoreCache=True)
        else:
            self._current_url = url
            await self.cmd("Page.navigate", url=url)
        await asyncio.wait_for(done.wait(), 20)

    async def close(self):
        if self.ws is not None:
            try:
                self.session = None
                await asyncio.wait_for(self.cmd("Browser.close"), 3)
            except Exception:
                pass
            try:
                await asyncio.wait_for(self.ws.close(), 2)
            except Exception:
                pass
        if self.proc is not None and self.proc.poll() is None:
            try:
                await asyncio.to_thread(self.proc.wait, 3)
            except Exception:
                try:
                    self.proc.kill()
                    await asyncio.to_thread(self.proc.wait, 2)
                except Exception:
                    pass
        for _ in range(10):
            shutil.rmtree(self.dir, ignore_errors=True)
            if not os.path.exists(self.dir):
                break
            await asyncio.sleep(0.2)


class Sender(threading.Thread):
    """가장 최근 프레임만 보낸다. 패널이 빠지거나 사용 중이면 3초마다 다시 연결한다."""

    def __init__(self):
        super().__init__(daemon=True)
        self.cv, self.frame, self.stop = threading.Condition(), None, False
        self.sent = self.errors = 0
        self.state = "패널 연결 중"

    def push(self, data):
        with self.cv:
            self.frame = data
            self.cv.notify()

    def _sleep(self, sec):
        end = time.monotonic() + sec
        while not self.stop and time.monotonic() < end:
            time.sleep(0.1)

    def run(self):
        panel = None
        con_err = 0
        while not self.stop:
            if panel is None:
                try:
                    panel = Panel()
                    panel.sync()
                    if con_err:
                        _log(f"panel reconnected after {con_err} error(s)")
                    else:
                        _log("panel connected")
                    con_err = 0
                    self.state = "연결됨"
                except Exception as e:
                    if panel:
                        panel.close(reset=True)
                        panel = None
                    con_err += 1
                    if isinstance(e, (PanelBusy, usb.core.USBError)):
                        self.state = "다른 프로그램이 사용 중 (AIDA64 Turing 출력, TURZX 앱 확인)"
                    else:
                        self.state = str(e) or "패널 오류"
                    if con_err == 1 or con_err % 10 == 0:
                        _log(f"panel connect error (#{con_err}): {e}")
                    self._sleep(3)
                    continue
            with self.cv:
                if self.frame is None:
                    self.cv.wait(0.3)
                data, self.frame = self.frame, None
            if data is None:
                continue
            try:
                panel.jpeg(data)
                self.sent += 1
            except (OSError, ValueError, usb.core.USBError) as e:
                self.errors += 1
                self.state = "전송 오류, 다시 연결 중"
                if self.errors == 1 or self.errors % 10 == 0:
                    _log(f"panel send error (#{self.errors}): {e}")
                panel.close(reset=True)
                panel = None
                self._sleep(1)
        if panel:
            try:  # 마지막 화면이 남지 않게 검은 화면으로
                b = io.BytesIO()
                Image.new("RGB", (WIDTH, HEIGHT)).save(b, "JPEG")
                panel.jpeg(b.getvalue())
            except Exception:
                pass
            panel.close()
        self.state = "꺼짐"


class Engine:
    """start()/stop()/configure()는 어느 스레드에서나 부를 수 있다."""

    def __init__(self, use_panel=True):
        self.use_panel = use_panel
        self.thread, self.loop, self.quit, self.reload = None, None, None, None
        self.lock = threading.Lock()
        self._stop_req = threading.Event()
        self._sender = None
        self.cfg, self.key, self.blc_cred = settings.load(), settings.load_key(), settings.load_blc_cred()
        self.last_frame, self.status = None, {"running": False, "panel": "꺼짐", "aida": None, "weather": "", "blc": "", "fps": 0.0, "error": ""}

    @property
    def running(self):
        return self.thread is not None and self.thread.is_alive()

    def start(self):
        with self.lock:
            if self.running:
                return
            self._stop_req.clear()
            self.status.update(running=True, error="", panel="패널 연결 중")
            self.thread = threading.Thread(target=self._main, daemon=True)
            self.thread.start()

    def stop(self, timeout=12):
        self._stop_req.set()
        if self._sender:
            self._sender.stop = True
        t = self.thread
        if t and t.is_alive():
            if self.loop and self.quit:
                try:
                    self.loop.call_soon_threadsafe(self.quit.set)
                except RuntimeError:
                    pass
            t.join(timeout)

    def configure(self, cfg, key, blc_cred=None):
        self.cfg, self.key = json.loads(json.dumps(cfg)), key
        if blc_cred is not None:
            self.blc_cred = dict(blc_cred)
        if self.running and self.loop and self.reload:
            try:
                self.loop.call_soon_threadsafe(self.reload.set)
            except RuntimeError:
                pass

    def _main(self):
        backoff = 3
        try:
            while not self._stop_req.is_set():
                started = time.monotonic()
                try:
                    asyncio.run(self._run())
                    break
                except Exception as e:
                    if self._stop_req.is_set():
                        break
                    if time.monotonic() - started > 60:
                        backoff = 3
                    msg = str(e) or type(e).__name__
                    _log(f"engine error (retry in {backoff}s): {msg}")
                    self.last_frame = None
                    self.status.update(error=msg, panel=f"오류 복구 중 ({backoff}초 후 재시도): {msg}", fps=0.0)
                    if self._stop_req.wait(backoff):
                        break
                    backoff = min(30, backoff * 2)
        finally:
            self.loop = None
            self._sender = None
            self.last_frame = None
            self.status.update(running=False, panel="꺼짐", aida=None, weather="", blc="", fps=0.0)

    def _page(self, d, photos=None, meta=None):
        c = self.cfg
        p = c.get("photo", {})
        base = pathlib.Path(meta["dir"]).resolve().as_uri().rstrip("/") + "/" if meta and meta.get("dir") else ""
        page = {k: c[k] for k in ("theme", "fps", "rotate", "animate", "number_interval", "smooth")}
        page.update(weather=c["weather"]["enabled"], vehicle=bool(meta and meta.get("vehicle")),
                    vram=round(d.get("VTOTAL", 10240)), ram=round(d.get("RTOTAL", 0)),
                    photos=photos or [], photo_interval=max(3, int(p.get("interval", 15))), base=base)
        cfg_json = json.dumps(page, ensure_ascii=False).replace("</", "<\\/")
        if meta and meta.get("entry_type") == "html" and os.path.isfile(meta.get("entry_path", "")):
            return ("file", meta["entry_path"], f"window.CFG={cfg_json};")
        with open(os.path.join(settings.RES, "theme.html"), encoding="utf8") as f:
            html = f.read().replace("<!--CFG-->", f"<script>window.CFG={cfg_json};</script>")
        if meta and meta.get("entry_type") == "js" and os.path.isfile(meta.get("entry_path", "")):
            with open(meta["entry_path"], encoding="utf-8-sig") as f:
                code = re.sub(r"</(script)", r"<\/\1", f.read(), flags=re.I)
            html = html.replace("<!--THEME_JS-->", f"<script>(()=>{{\n{code}\n}})();</script>")
        else:
            html = html.replace("<!--THEME_JS-->", "")
        return ("html", html, "")

    async def _run(self):
        self.loop, self.quit, self.reload = asyncio.get_running_loop(), asyncio.Event(), asyncio.Event()
        pool = concurrent.futures.ThreadPoolExecutor(1)  # psutil은 스레드마다 첫 CPU 값이 0이라 항상 같은 스레드에서 읽는다
        frames = 0
        last_frame_at = time.monotonic()

        def on_frame(data):
            nonlocal frames, last_frame_at
            frames += 1
            last_frame_at = time.monotonic()
            self.last_frame = data
            if sender:
                sender.push(data)

        sensors = await self.loop.run_in_executor(pool, Sensors)
        sender, weather, blc_svc = None, None, None
        browser = Browser(on_frame)
        try:
            await asyncio.sleep(0.6)
            d = await self.loop.run_in_executor(pool, sensors.read)
            await browser.start()
            if self.use_panel:
                sender = Sender()
                self._sender = sender
                sender.start()
            self.reload.set()
            t, f0, cast_key, photo_sig, photos, last_blc_json = time.monotonic(), 0, None, None, [], None
            last_frame_at = time.monotonic()
            while not self.quit.is_set() and not self._stop_req.is_set():
                if self.reload.is_set():
                    self.reload.clear()
                    w = self.cfg["weather"]
                    if w["enabled"]:
                        if weather is None:
                            weather = Weather(w["region"], w["provider"], self.key)
                            weather.start()
                        else:
                            weather.configure(w["region"], w["provider"], self.key)
                    elif weather:
                        weather.stop()
                        weather = None
                    themes = settings.discover_themes()
                    tid = self.cfg.get("theme", "h5")
                    meta = themes.get(tid) or themes.get("h5") or next(iter(themes.values()), None)
                    bcfg = self.cfg.get("blc", {})
                    bmode = bcfg.get("mode", "demo")
                    want_blc = bool(meta and meta.get("vehicle")) and bmode in ("live", "demo")
                    if want_blc:
                        bcred = self.blc_cred or {}
                        bargs = (bmode, bcfg.get("user_id", ""), bcred.get("password", ""), bcred.get("uuid", ""), w["region"])
                        if blc_svc is None:
                            blc_svc = blc.BlifeCare(*bargs)
                            blc_svc.start()
                        else:
                            blc_svc.configure(*bargs)
                    elif blc_svc:
                        blc_svc.stop()
                        blc_svc = None
                        last_blc_json = None
                    photo_path = settings.photo_source(self.cfg, meta)
                    sig = _photo_signature(photo_path)
                    photo_changed = sig != photo_sig
                    if photo_changed:
                        photos = await self.loop.run_in_executor(pool, prepare_photos, photo_path, browser.dir)
                        photo_sig = sig
                    tsig = settings.theme_signature(meta)
                    mode, payload, preload_js = self._page(d, photos, meta)
                    new_key = (mode, payload, preload_js, tsig)
                    if new_key != cast_key or photo_changed:
                        cast_key = new_key
                        last_blc_json = None
                        try:
                            await browser.cmd("Page.stopScreencast")
                        except RuntimeError:
                            pass
                        if mode == "file":
                            await browser.load_file(payload, preload_js)
                        else:
                            await browser.load(payload)
                        await browser.cmd("Page.startScreencast", format="jpeg", quality=self.cfg["quality"], maxWidth=WIDTH, maxHeight=HEIGHT, everyNthFrame=1)
                        last_frame_at = time.monotonic()
                        _log(f"loaded theme '{tid}' ({meta['entry_type'] if meta else 'builtin'})")
                try:
                    d = await self.loop.run_in_executor(pool, sensors.read)
                except Exception as e:
                    _log(f"sensor read error: {e}")
                if weather:
                    await browser.call(f"window.setWeather&&window.setWeather({json.dumps(weather.current())})")
                if blc_svc:
                    cur_blc = json.dumps(blc_svc.current(), ensure_ascii=False)
                    if cur_blc != last_blc_json:
                        await browser.call(f"window.setVehicle&&window.setVehicle({cur_blc})")
                        last_blc_json = cur_blc
                await browser.call(f"window.feed&&window.feed({json.dumps(d)})")
                now = time.monotonic()
                if now - t >= 1:
                    self.status.update(fps=(frames - f0) / (now - t), error="")
                    t, f0 = now, frames
                self.status.update(panel=sender.state if sender else "미리보기만", aida=sensors.aida_ok,
                                   weather=weather.message if weather else "사용 안 함",
                                   blc=blc_svc.message if blc_svc else "사용 안 함")
                waits = [asyncio.create_task(self.quit.wait()), asyncio.create_task(self.reload.wait())]
                await asyncio.wait(waits, timeout=1, return_when=asyncio.FIRST_COMPLETED)
                for x in waits:
                    x.cancel()
                if browser.proc and browser.proc.poll() is not None:
                    raise RuntimeError("그리기용 브라우저가 종료되어 다시 시작합니다.")
                if self.cfg.get("animate", True) and time.monotonic() - last_frame_at > 20:
                    raise RuntimeError("화면 프레임이 20초간 멈춰 브라우저를 재시작합니다.")
        finally:
            if blc_svc:
                blc_svc.stop()
            if weather:
                weather.stop()
            if sender:
                sender.stop = True
                await asyncio.to_thread(sender.join, 5)
            self._sender = None
            await browser.close()
            pool.shutdown(wait=False)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="GUI 없이 실행")
    ap.add_argument("--theme", choices=list(settings.discover_themes()))
    ap.add_argument("--seconds", type=float, default=0)
    ap.add_argument("--no-panel", action="store_true")
    ap.add_argument("--shot")
    a = ap.parse_args()
    e = Engine(not a.no_panel)
    if a.theme:
        e.cfg["theme"] = a.theme
    e.start()
    t = time.monotonic()
    try:
        while e.running and (not a.seconds or time.monotonic() - t < a.seconds):
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    print(e.status)
    if a.shot and e.last_frame:
        Image.open(io.BytesIO(e.last_frame)).transpose(Image.Transpose.ROTATE_90 if e.cfg["rotate"] == 90 else Image.Transpose.ROTATE_270).save(a.shot)
    e.stop()
    print("종료", e.status["error"])
