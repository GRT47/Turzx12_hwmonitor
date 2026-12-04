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
import json
import os
import re
import shutil
import subprocess
import sys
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


def build(v):
    dist = os.path.join(OUT, "build")
    shutil.rmtree(dist, ignore_errors=True)
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_exe.py"), os.path.relpath(dist, ROOT)], check=True, cwd=ROOT)
    app = os.path.join(dist, "PanelTheme")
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


def upload(v, notes, zpath):
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    sums = os.path.join(OUT, "SHA256SUMS.txt")
    if not token:
        print(f"\nGITHUB_TOKEN이 없어 올리지 않았습니다. 웹에서 올리려면:\n"
              f"  https://github.com/{version.REPO}/releases/new\n"
              f"  태그 v{v}, 첨부 파일: {zpath} 와 {sums}")
        return
    api = f"https://api.github.com/repos/{version.REPO}"
    hdr = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "PanelTheme-release"}
    req = urllib.request.Request(f"{api}/releases", data=json.dumps({"tag_name": f"v{v}", "name": f"v{v}", "body": notes}).encode(), headers=hdr, method="POST")
    rel = json.load(urllib.request.urlopen(req))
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
