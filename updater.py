"""GitHub Releases 자동 업데이트.

1. check(): 최신 릴리스(vX.Y.Z)를 확인한다.
2. download(): PanelTheme-vX.Y.Z-win64.zip을 받아 SHA256SUMS.txt와 대조한다.
3. stage(): 임시 폴더에 푼다.
4. launch_apply(): 별도 PowerShell 프로세스가 프로그램 종료를 기다렸다가 파일을 바꾸고 다시 실행한다.
   실패하면 이전 파일로 되돌린다. config.json, 로그, 사용자가 추가한 테마는 건드리지 않는다.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile

import version

API = os.environ.get("PANELTHEME_UPDATE_API", "https://api.github.com")  # 시험용으로만 바꾼다
UA = {"User-Agent": "PanelTheme-updater", "Accept": "application/vnd.github+json"}
ASSET_RE = re.compile(r"^PanelTheme-v?[\d.]+-win64\.zip$", re.I)
APP_DIR = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
KEEP = {"config.json", "config.json.tmp", "paneltheme.log", "update.log"}


class UpdateError(RuntimeError):
    """사용자에게 그대로 보여 줄 수 있는 오류"""


def parse_version(s):
    m = re.match(r"^\s*v?(\d+)(?:\.(\d+))?(?:\.(\d+))?", s or "")
    if not m:
        return None
    return tuple(int(x or 0) for x in m.groups())


def current():
    return version.__version__


def can_update():
    """(가능 여부, 이유)"""
    if not getattr(sys, "frozen", False):
        return False, "소스로 실행 중입니다. 실행 파일(PanelTheme.exe)에서만 자동 업데이트를 씁니다."
    probe = os.path.join(APP_DIR, ".write_test")
    try:
        with open(probe, "w") as f:
            f.write("ok")
        os.remove(probe)
    except OSError:
        return False, "프로그램 폴더에 쓸 수 없습니다. Program Files 대신 문서나 D:\\ 같은 곳으로 옮겨 주세요."
    return True, ""


def _get(url, timeout=15):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise UpdateError("아직 올라온 릴리스가 없습니다.") from None
        if e.code == 403:
            raise UpdateError("GitHub 요청 한도를 넘었습니다. 1시간 뒤 다시 확인합니다.") from None
        raise UpdateError(f"GitHub 오류 ({e.code})") from None
    except OSError:
        raise UpdateError("GitHub에 연결할 수 없습니다. 인터넷 연결을 확인하세요.") from None


class Release:
    def __init__(self, d):
        self.tag = d.get("tag_name", "")
        self.version = ".".join(map(str, parse_version(self.tag) or (0, 0, 0)))
        self.notes = (d.get("body") or "").strip()
        self.page = d.get("html_url", "")
        assets = {a["name"]: a for a in d.get("assets", [])}
        zips = [a for n, a in assets.items() if ASSET_RE.match(n)]
        self.asset = zips[0] if zips else None
        self.sums = assets.get("SHA256SUMS.txt")


def check():
    """새 릴리스가 있으면 Release, 최신이면 None"""
    d = json.loads(_get(f"{API}/repos/{version.REPO}/releases/latest"))
    rel = Release(d)
    new, cur = parse_version(rel.tag), parse_version(current())
    if not new or new <= cur:
        return None
    if not rel.asset:
        raise UpdateError(f"v{rel.version} 릴리스에 설치 파일이 없습니다.")
    return rel


def download(rel, progress=None):
    """zip을 받아 해시를 확인하고 경로를 돌려준다."""
    if not rel.sums:
        raise UpdateError("릴리스에 SHA256SUMS.txt가 없어 파일을 확인할 수 없습니다.")
    sums = {}
    for line in _get(rel.sums["browser_download_url"]).decode("utf8", "replace").splitlines():
        parts = line.strip().split()
        if len(parts) >= 2:
            sums[parts[-1].lstrip("*")] = parts[0].lower()
    want = sums.get(rel.asset["name"])
    if not want:
        raise UpdateError("SHA256SUMS.txt에 설치 파일의 해시가 없습니다.")
    out_dir = tempfile.mkdtemp(prefix="paneltheme_update_")
    path = os.path.join(out_dir, rel.asset["name"])
    h, got, total = hashlib.sha256(), 0, rel.asset.get("size") or 0
    try:
        req = urllib.request.Request(rel.asset["browser_download_url"], headers={"User-Agent": UA["User-Agent"]})
        with urllib.request.urlopen(req, timeout=30) as r, open(path, "wb") as f:
            while True:
                b = r.read(1 << 16)
                if not b:
                    break
                f.write(b)
                h.update(b)
                got += len(b)
                if progress:
                    progress(got, total)
    except OSError:
        shutil.rmtree(out_dir, ignore_errors=True)
        raise UpdateError("내려받는 중 연결이 끊겼습니다.") from None
    if h.hexdigest() != want:
        shutil.rmtree(out_dir, ignore_errors=True)
        raise UpdateError("내려받은 파일이 손상되었습니다(해시 불일치). 다시 시도하세요.")
    return path


def stage(zip_path):
    """압축을 풀고 PanelTheme.exe가 있는 폴더를 돌려준다."""
    root = os.path.join(os.path.dirname(zip_path), "staged")
    try:
        with zipfile.ZipFile(zip_path) as z:
            for n in z.namelist():  # 폴더 밖으로 나가는 경로 차단
                t = os.path.realpath(os.path.join(root, n))
                if os.path.commonpath([os.path.realpath(root), t]) != os.path.realpath(root):
                    raise UpdateError("설치 파일 안에 잘못된 경로가 있습니다.")
            z.extractall(root)
    except zipfile.BadZipFile:
        raise UpdateError("설치 파일을 풀 수 없습니다.") from None
    for dirpath, _, files in os.walk(root):
        if "PanelTheme.exe" in files and os.path.isdir(os.path.join(dirpath, "_internal")):
            return dirpath
    raise UpdateError("설치 파일에 PanelTheme.exe가 없습니다.")


PS1 = r"""
param([int]$WaitPid, [string]$Src, [string]$Dst, [string]$RunArgs, [string]$Log, [string]$Cleanup)
$ErrorActionPreference = 'Stop'
function L($m) { Add-Content -LiteralPath $Log -Value ("[{0}] {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $m) -Encoding UTF8 }
$keep = @('config.json', 'config.json.tmp', 'paneltheme.log', 'update.log')
$bak = Join-Path $Dst '_update_backup'
L "update start: $Src -> $Dst"
try { Wait-Process -Id $WaitPid -Timeout 60 -ErrorAction SilentlyContinue } catch {}
Start-Sleep -Milliseconds 800
$moved = @()
try {
  if (Test-Path -LiteralPath $bak) { Remove-Item -LiteralPath $bak -Recurse -Force }
  New-Item -ItemType Directory -Path $bak | Out-Null
  # 이전 프로그램 파일을 옆으로 옮긴다 (실패하면 되돌리기 위해)
  foreach ($n in @('_internal', 'PanelTheme.exe')) {
    $p = Join-Path $Dst $n
    if (Test-Path -LiteralPath $p) {
      for ($i = 0; $i -lt 20; $i++) { try { Move-Item -LiteralPath $p -Destination $bak -Force; break } catch { Start-Sleep -Milliseconds 500; if ($i -eq 19) { throw } } }
      $moved += $n
    }
  }
  Copy-Item -LiteralPath (Join-Path $Src '_internal') -Destination $Dst -Recurse -Force
  Copy-Item -LiteralPath (Join-Path $Src 'PanelTheme.exe') -Destination $Dst -Force
  # 내장 테마는 새것으로 덮고, 사용자가 추가한 테마 폴더는 그대로 둔다
  $st = Join-Path $Src 'themes'
  if (Test-Path -LiteralPath $st) {
    $dt = Join-Path $Dst 'themes'
    if (-not (Test-Path -LiteralPath $dt)) { New-Item -ItemType Directory -Path $dt | Out-Null }
    Get-ChildItem -LiteralPath $st | ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $dt -Recurse -Force }
  }
  Get-ChildItem -LiteralPath $Src -File | Where-Object { $keep -notcontains $_.Name -and $_.Name -ne 'PanelTheme.exe' } | ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $Dst -Force }
  Remove-Item -LiteralPath $bak -Recurse -Force -ErrorAction SilentlyContinue
  L "update ok"
} catch {
  L ("update failed, rolling back: " + $_.Exception.Message)
  foreach ($n in $moved) {
    $p = Join-Path $Dst $n
    if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Recurse -Force -ErrorAction SilentlyContinue }
    Move-Item -LiteralPath (Join-Path $bak $n) -Destination $Dst -Force -ErrorAction SilentlyContinue
  }
  if (-not (Get-ChildItem -LiteralPath $bak -Force -ErrorAction SilentlyContinue)) { Remove-Item -LiteralPath $bak -Force -ErrorAction SilentlyContinue }
}
$exe = Join-Path $Dst 'PanelTheme.exe'
if ($RunArgs) { Start-Process -FilePath $exe -ArgumentList $RunArgs -WorkingDirectory $Dst } else { Start-Process -FilePath $exe -WorkingDirectory $Dst }
# 내려받은 임시 폴더만 지운다 (이름 확인)
if ($Cleanup -and ((Split-Path -Leaf $Cleanup) -like 'paneltheme_update_*')) { Remove-Item -LiteralPath $Cleanup -Recurse -Force -ErrorAction SilentlyContinue }
"""


def launch_apply(staged, run_args=""):
    """교체 작업을 시작한다. 호출한 뒤 프로그램은 곧바로 종료해야 한다."""
    ok, why = can_update()
    if not ok:
        raise UpdateError(why)
    cleanup = staged
    while cleanup and not os.path.basename(cleanup).startswith("paneltheme_update_"):
        parent = os.path.dirname(cleanup)
        cleanup = "" if parent == cleanup else parent
    script = os.path.join(cleanup or tempfile.gettempdir(), "apply_update.ps1")
    with open(script, "w", encoding="utf-8-sig") as f:
        f.write(PS1)
    log = os.path.join(APP_DIR, "update.log")
    cmd = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File", script,
           "-WaitPid", str(os.getpid()), "-Src", staged, "-Dst", APP_DIR, "-RunArgs", run_args or "", "-Log", log, "-Cleanup", cleanup]
    # DETACHED_PROCESS를 주면 PowerShell이 실행되지 않는다. 창만 숨기고, 가능하면 작업 개체(Job) 밖에서 실행한다
    base = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
    try:
        subprocess.Popen(cmd, creationflags=base | 0x01000000, close_fds=True)  # CREATE_BREAKAWAY_FROM_JOB
    except OSError:
        subprocess.Popen(cmd, creationflags=base, close_fds=True)


# ---- 테마 업데이트 (themes 브랜치) ----
CODELOAD = os.environ.get("PANELTHEME_UPDATE_CODELOAD", "https://codeload.github.com")  # 시험용으로만 바꾼다
THEME_BRANCH = "themes"
THEME_STAMP = ".theme_source.json"


def themes_dir():
    import settings
    return settings.THEMES_DIR


def theme_local():
    """설치된 테마의 출처 커밋 {"sha", "date"} (모르면 빈 dict)"""
    try:
        with open(os.path.join(themes_dir(), THEME_STAMP), encoding="utf8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def can_update_themes():
    d = themes_dir()
    if os.path.exists(os.path.join(d, ".git")):
        return False, "테마 폴더가 git 작업 폴더입니다. git pull로 갱신하세요."
    try:
        os.makedirs(d, exist_ok=True)
        probe = os.path.join(d, ".write_test")
        with open(probe, "w") as f:
            f.write("ok")
        os.remove(probe)
    except OSError:
        return False, "테마 폴더에 쓸 수 없습니다."
    return True, ""


def theme_check():
    """themes 브랜치에 새 커밋이 있으면 {"sha", "date", "message"}, 최신이면 None"""
    d = json.loads(_get(f"{API}/repos/{version.REPO}/commits/{THEME_BRANCH}"))
    sha = d.get("sha", "")
    if not sha:
        raise UpdateError("테마 정보를 읽을 수 없습니다.")
    if sha == theme_local().get("sha"):
        return None
    c = d.get("commit", {})
    return {"sha": sha, "date": (c.get("committer") or {}).get("date", ""), "message": (c.get("message") or "").splitlines()[0][:80]}


def theme_install(info):
    """테마를 받아 설치하고 (바뀐 테마 목록, 건너뛴 테마와 이유)를 돌려준다.

    받은 파일로 덮어쓰기만 하고 지우지는 않는다: 직접 만든 테마와 default_photo 같은 로컬 파일은 남는다.
    theme.json의 "min_app"이 현재 버전보다 높으면 그 테마는 건너뛴다.
    """
    ok, why = can_update_themes()
    if not ok:
        raise UpdateError(why)
    data = _get(f"{CODELOAD}/{version.REPO}/zip/{info['sha']}", timeout=60)
    tmp = tempfile.mkdtemp(prefix="paneltheme_update_themes_")
    try:
        zpath = os.path.join(tmp, "themes.zip")
        with open(zpath, "wb") as f:
            f.write(data)
        src_root = os.path.join(tmp, "x")
        try:
            with zipfile.ZipFile(zpath) as z:
                for n in z.namelist():
                    t = os.path.realpath(os.path.join(src_root, n))
                    if os.path.commonpath([os.path.realpath(src_root), t]) != os.path.realpath(src_root):
                        raise UpdateError("테마 파일 안에 잘못된 경로가 있습니다.")
                z.extractall(src_root)
        except zipfile.BadZipFile:
            raise UpdateError("테마 파일을 풀 수 없습니다.") from None
        tops = os.listdir(src_root)
        src = os.path.join(src_root, tops[0]) if len(tops) == 1 and os.path.isdir(os.path.join(src_root, tops[0])) else src_root
        dst = themes_dir()
        os.makedirs(dst, exist_ok=True)
        done, skipped, cur = [], [], parse_version(current())
        for name in sorted(os.listdir(src)):
            sp = os.path.join(src, name)
            if name.startswith(".") or name.startswith("_"):
                continue
            if os.path.isfile(sp):
                if name.lower().endswith(".md"):
                    shutil.copy2(sp, os.path.join(dst, name))
                continue
            if not any(os.path.isfile(os.path.join(sp, f)) for f in ("theme.js", "index.html", "theme.json")):
                continue
            try:
                with open(os.path.join(sp, "theme.json"), encoding="utf-8-sig") as f:
                    need = parse_version(str(json.load(f).get("min_app", "")))
            except (OSError, ValueError, AttributeError):
                need = None
            if need and need > cur:
                skipped.append((name, f"프로그램 v{'.'.join(map(str, need))} 이상 필요"))
                continue
            shutil.copytree(sp, os.path.join(dst, name), dirs_exist_ok=True)
            done.append(name)
        with open(os.path.join(dst, THEME_STAMP), "w", encoding="utf8") as f:
            json.dump({"sha": info["sha"], "date": info.get("date", "")}, f)
        return done, skipped
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
