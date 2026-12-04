"""gui.py를 실행 파일(dist/PanelTheme/PanelTheme.exe)로 묶는다."""
import os
import shutil
import sys
import tempfile

import PyInstaller.__main__

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
# 사용자 설정과 사용자 추가 테마는 다시 묶어도 유지한다
# 실행 중이라 덮어쓸 수 없을 때: python tools/build_exe.py dist_new
DIST = os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else "dist")
APP_DIR = os.path.join(DIST, "PanelTheme")
conf = os.path.join(APP_DIR, "config.json")
saved = open(conf, "rb").read() if os.path.exists(conf) else None

src_themes = os.path.join(ROOT, "themes")
dst_themes = os.path.join(APP_DIR, "themes")
builtin_entries = set(os.listdir(src_themes)) if os.path.isdir(src_themes) else set()
custom_bak = None
if os.path.isdir(dst_themes):
    custom_names = [n for n in os.listdir(dst_themes) if n not in builtin_entries]
    if custom_names:
        custom_bak = tempfile.mkdtemp(prefix="paneltheme_themes_bak_")
        for n in custom_names:
            sp = os.path.join(dst_themes, n)
            dp = os.path.join(custom_bak, n)
            if os.path.isdir(sp):
                shutil.copytree(sp, dp)
            else:
                shutil.copy2(sp, dp)

work = os.path.join(ROOT, "build")
try:
    args = ["gui.py", "--noconfirm", "--windowed", "--name", "PanelTheme", "--collect-all", "libusb_package", "--workpath", work, "--specpath", work, "--distpath", DIST]
    for src, dst in (("theme.html", "."), ("regions.json", "."), ("preview", "preview")):
        args += ["--add-data", f"{os.path.join(ROOT, src)}{os.pathsep}{dst}"]
    for m in ("playwright", "numpy", "tkinter", "matplotlib", "pandas", "scipy", "av", "PySide6.QtWebEngineCore", "PySide6.QtQml", "PySide6.QtQuick"):
        args += ["--exclude-module", m]
    PyInstaller.__main__.run(args)
    shutil.rmtree(work, ignore_errors=True)
    if os.path.isdir(src_themes):
        if os.path.exists(dst_themes):
            shutil.rmtree(dst_themes)
        shutil.copytree(src_themes, dst_themes, ignore=shutil.ignore_patterns(".git", ".gitignore"))
        # 테마 폴더가 themes 브랜치(git worktree)면 출처 커밋을 기록해 테마 업데이트가 비교할 수 있게 한다
        try:
            import json
            import subprocess
            sha = subprocess.run(["git", "-C", src_themes, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
            date = subprocess.run(["git", "-C", src_themes, "log", "-1", "--format=%cI"], capture_output=True, text=True, check=True).stdout.strip()
            with open(os.path.join(dst_themes, ".theme_source.json"), "w", encoding="utf8") as f:
                json.dump({"sha": sha, "date": date}, f)
        except (OSError, subprocess.CalledProcessError):
            pass
    if custom_bak:
        os.makedirs(dst_themes, exist_ok=True)
        for n in os.listdir(custom_bak):
            sp = os.path.join(custom_bak, n)
            dp = os.path.join(dst_themes, n)
            if not os.path.exists(dp):
                if os.path.isdir(sp):
                    shutil.copytree(sp, dp)
                else:
                    shutil.copy2(sp, dp)
    if saved:
        open(conf, "wb").write(saved)
finally:
    if custom_bak:
        shutil.rmtree(custom_bak, ignore_errors=True)
