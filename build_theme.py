"""src/*.js를 묶어 theme.html을 만든다."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
parts = []
for name in ("core.js", "parts.js", "fx.js", "themes.js"):
    with open(os.path.join(HERE, "src", name), encoding="utf8") as f:
        parts.append(f.read())
parts.append("window.THEMES={h5:themeH5,h6:themeH6,h6d:themeH6D,f9:themeF9};\n"
             "window.registerTheme=(id,fn)=>{if(typeof fn==='function')window.THEMES[id]=fn};")
lib_js = "\n".join(parts)
with open(os.path.join(HERE, "src", "run.js"), encoding="utf8") as f:
    run_js = f.read()
css = """*{margin:0;padding:0}html,body{width:100%;height:100%;overflow:hidden;background:#000}
:root{--din:Bahnschrift,sans-serif;--dinc:Bahnschrift,sans-serif}
svg text{font-variant-numeric:tabular-nums}
svg{position:absolute;left:0;top:0;width:1920px;height:720px;transform-origin:0 0}"""
out = f'<!doctype html>\n<html lang="ko"><meta charset="utf-8"><title>panel</title><style>{css}</style><body>\n<!--CFG-->\n<script>{lib_js}</script>\n<!--THEME_JS-->\n<script>{run_js}</script>\n'
with open(os.path.join(HERE, "theme.html"), "w", encoding="utf8") as f:
    f.write(out)
print("theme.html", len(out))
