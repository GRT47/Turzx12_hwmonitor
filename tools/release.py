"""새 버전 릴리스 파일을 만든다.

사용: python tools/release.py 1.0.1 [--notes "바뀐 점"] [--upload]

1. version.py의 버전을 바꾼다.
2. 사용자 설정이 없는 깨끗한 폴더(release/build)에 실행 파일을 만든다.
3. release/PanelTheme-v1.0.1-win64.zip 과 release/SHA256SUMS.txt 를 만든다.
4. --upload: 환경 변수 GITHUB_TOKEN이 있으면 GitHub 릴리스를 만들고 두 파일을 올린다.
   없으면 GitHub 웹에서 올리는 방법을 알려 준다.
"""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.error
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import version  # noqa: E402

OUT = os.path.join(ROOT, "release")
SKIP = {"config.json", "config.json.tmp", "paneltheme.log", "update.log"}


def set_version(v):
    p = os.path.join(ROOT, "version.py")
    with open(p, encoding="utf8") as f:
        s = f.read()
    s = re.sub(r'__version__ = "[^"]*"', f'__version__ = "{v}"', s)
    with open(p, "w", encoding="utf8") as f:
        f.write(s)


def themes_from_branch(dst):
    """릴리스에는 themes 브랜치에 커밋된 테마만 넣는다 (로컬 사진 등이 섞이지 않게)"""
    try:
        data = subprocess.run(["git", "-C", ROOT, "archive", "--format=tar", "themes"], capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        sys.exit("themes 브랜치를 읽을 수 없습니다. git worktree add themes themes 를 먼저 하세요.")
    shutil.rmtree(dst, ignore_errors=True)
    os.makedirs(dst)
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        t.extractall(dst, filter="data")
    for n in (".gitignore",):
        p = os.path.join(dst, n)
        if os.path.exists(p):
            os.remove(p)
    sha = subprocess.run(["git", "-C", ROOT, "rev-parse", "themes"], capture_output=True, text=True, check=True).stdout.strip()
    date = subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%cI", "themes"], capture_output=True, text=True, check=True).stdout.strip()
    with open(os.path.join(dst, ".theme_source.json"), "w", encoding="utf8") as f:
        json.dump({"sha": sha, "date": date}, f)


def build(v):
    dist = os.path.join(OUT, "build")
    shutil.rmtree(dist, ignore_errors=True)
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_exe.py"), os.path.relpath(dist, ROOT)], check=True, cwd=ROOT)
    app = os.path.join(dist, "PanelTheme")
    themes_from_branch(os.path.join(app, "themes"))
    zpath = os.path.join(OUT, f"PanelTheme-v{v}-win64.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for dp, dirs, files in os.walk(app):
            dirs[:] = [d for d in dirs if not d.startswith("_update")]
            for fn in files:
                if fn in SKIP:
                    continue
                full = os.path.join(dp, fn)
                z.write(full, os.path.join("PanelTheme", os.path.relpath(full, app)))
    h = hashlib.sha256()
    with open(zpath, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    with open(os.path.join(OUT, "SHA256SUMS.txt"), "w", encoding="utf8", newline="\n") as f:
        f.write(f"{h.hexdigest()}  {os.path.basename(zpath)}\n")
    return zpath


def github_token():
    """GITHUB_TOKEN, 없으면 Git 로그인 관리자에 저장된 GitHub 로그인 (화면에 출력하지 않는다)"""
    t = os.environ.get("GITHUB_TOKEN", "").strip()
    if t:
        return t
    try:
        r = subprocess.run(["git", "credential", "fill"], input="protocol=https
host=github.com

", capture_output=True, text=True, timeout=120,
                           env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
        for line in r.stdout.splitlines():
            if line.startswith("password="):
                return line[len("password="):].strip()
    except (OSError, subprocess.TimeoutExpired):
        pass
    return ""


def upload(v, notes, zpath):
    token = github_token()
    sums = os.path.join(OUT, "SHA256SUMS.txt")
    if not token:
        print(f"\nGITHUB_TOKEN이 없어 올리지 않았습니다. 웹에서 올리려면:\n"
              f"  https://github.com/{version.REPO}/releases/new\n"
              f"  태그 v{v}, 첨부 파일: {zpath} 와 {sums}")
        return
    api = f"https://api.github.com/repos/{version.REPO}"
    hdr = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "PanelTheme-release"}
    req = urllib.request.Request(f"{api}/releases", data=json.dumps({"tag_name": f"v{v}", "target_commitish": "main", "name": f"v{v}", "body": notes}).encode(), headers=hdr, method="POST")
    try:
        rel = json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        sys.exit(f"릴리스를 만들지 못했습니다 ({e.code}): {e.read().decode('utf8', 'replace')[:300]}")
    up = rel["upload_url"].split("{")[0]
    for p, ctype in ((zpath, "application/zip"), (sums, "text/plain")):
        with open(p, "rb") as f:
            data = f.read()
        r = urllib.request.Request(f"{up}?name={os.path.basename(p)}", data=data, headers=dict(hdr, **{"Content-Type": ctype}), method="POST")
        urllib.request.urlopen(r).read()
    print("릴리스 완료:", rel["html_url"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("version")
    ap.add_argument("--notes", default="")
    ap.add_argument("--upload", action="store_true")
    a = ap.parse_args()
    if not re.fullmatch(r"\d+\.\d+\.\d+", a.version):
        sys.exit("버전은 1.2.3 형식으로 적어 주세요.")
    os.makedirs(OUT, exist_ok=True)
    set_version(a.version)
    zpath = build(a.version)
    print("만듦:", zpath, f"{os.path.getsize(zpath) // 2**20}MB")
    if a.upload:
        upload(a.version, a.notes, zpath)


if __name__ == "__main__":
    main()
