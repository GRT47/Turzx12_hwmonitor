"""theme.html을 AIDA64 패널 파일(.spzip: 설정 텍스트 + PNG)로 내보낸다. 애니메이션 없음.

형식은 AIDA64에 들어 있는 sensorpanel_default.spzip을 기준으로 했다.
"""
import io
import json
import os
import sys
import zipfile

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "aida64")
BAHN = r"C:\Windows\Fonts\bahnschrift.ttf"
_f = TTFont(BAHN)
ASC = _f["OS/2"].usWinAscent / _f["head"].unitsPerEm

AIDA = {  # 화면 키: AIDA64 항목
    "HOUR": "SHOUR24", "MIN": "SMIN", "DATE": "SDATE", "CPULOAD": "SCPUUTI", "CPUTEMP": "TCPUDIO", "CPUCLOCK": "SCPUCLK",
    "CPUPWR": "PCPUPKG", "CPUFAN": "FCPU", "GPULOAD": "SGPU1UTI", "GPUTEMP": "TGPU1", "HOT": "TGPU1HOT",
    "VTEMP": "TGPU1MEM", "GPUCLOCK": "SGPU1CLK", "GPUPWR": "PGPU1", "VLOAD": "SVMEMUSAGE", "VUSED": "SUSEDVMEM",
    "RAMLOAD": "SMEMUTI", "RUSED": "SUSEDMEM", "DRVLOAD": "SDRVCUTI", "HDDTEMP": "THDD1",
    "DOWN": "SNIC2DLRATE", "UP": "SNIC2ULRATE",
}
UNIT = {k: "%" for k in ("CPULOAD", "GPULOAD", "RAMLOAD", "VLOAD", "DRVLOAD")}
UNIT.update({k: "°C" for k in ("CPUTEMP", "GPUTEMP", "HOT", "VTEMP", "RTEMP", "HDDTEMP")})
SAMPLE = dict(CPULOAD=47, CPUTEMP=66, CPUCLOCK=4600, CPUPWR=98.25, CPUFAN=1280, GPULOAD=72, GPUTEMP=66, HOT=79, VTEMP=82,
              GPUCLOCK=1860, GPUPWR=265.4, HOUR="15", MIN="37", VLOAD=71, VUSED=7270, RAMLOAD=58, RUSED=18960, RTEMP=44, DRVLOAD=73, HDDTEMP=46, DOWN=860.2, UP=142.5)


def bgr(c):
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(x * 2 for x in c)
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    return b << 16 | g << 8 | r


def patched_html(theme):
    h = open(os.path.join(HERE, "tools", "theme_aida.html"), encoding="utf8").read()

    def rep(a, b):
        nonlocal h
        assert h.count(a) == 1, (a, h.count(a))
        h = h.replace(a, b)

    rep("live(e,'수치',", "e.dataset.k=k;e.dataset.unit=o.unit!==false?1:0;live(e,'수치',")
    rep("s.live(g,'단계 게이지',()=>{const m=Math.round(pct(k)*N);ps.forEach((p,i)=>{p.setAttribute", "g.dataset.k=k;g._set=m=>ps.forEach((p,i)=>p.setAttribute('fill',i<m?(o.tip&&i>=12?o.tip:o.c):o.bg));s.live(g,'단계 게이지',()=>{const m=Math.round(pct(k)*N);ps.forEach((p,i)=>{p.setAttribute")
    rep("live(g,'그래프',", "g.dataset.k=k;g.dataset.max=o.max||100;g.dataset.line=o.line;live(g,'그래프',")
    rep("s.live(g,'경고등',", "g.dataset.k=k;g.dataset.th=th;s.live(g,'경고등',")
    cfg = {"theme": theme, "fps": 1, "rotate": 0, "animate": False, "weather": False, "vram": 10240, "ram": 32690}
    return h.replace("<!--CFG-->", f"<script>window.CFG={json.dumps(cfg)}</script>")


COLLECT = """()=>[...document.querySelectorAll('[data-w]')].map((e,i)=>{e.id='it'+i;const b=e._box;const c=getComputedStyle(e);
 return {id:e.id,w:e.dataset.w,k:e.dataset.k,unit:e.dataset.unit,box:b||null,x:+e.getAttribute('x'),y:+e.getAttribute('y'),size:+e.getAttribute('font-size'),
  fill:e.getAttribute('fill'),anchor:e.getAttribute('text-anchor'),weight:c.fontWeight,max:e.dataset.max,line:e.dataset.line,th:e.dataset.th}})"""


def export(page, theme, name):
    page.set_content(patched_html(theme))
    page.evaluate("d=>feed(d)", SAMPLE)
    items = page.evaluate(COLLECT)
    files, lines = {}, []
    out = []
    for it in items:
        if it["k"] == "RTEMP":
            continue
        if it["k"] == "TIME":
            f = ImageFont.truetype(BAHN, round(it["size"]))
            f.set_variation_by_axes([600, 87.5])
            w, c = f.getlength("00"), f.getlength(":")
            colon = (it["x"] + w, it["y"], f, it["fill"])
            out.append({**it, "k": "HOUR", "x": it["x"] + w, "anchor": "end"})
            out.append({**it, "k": "MIN", "x": it["x"] + w + c})
        else:
            out.append(it)
    items = out
    clip = lambda b: {"x": b[0], "y": b[1], "width": b[2], "height": b[3]}
    # 배경: 움직이는 항목을 모두 숨긴다
    page.add_style_tag(content="html,body{background:transparent!important}.only svg>*{visibility:hidden!important}.only svg .pick,.only svg .pick *{visibility:visible!important}")
    page.evaluate("()=>{document.querySelectorAll('[data-w]').forEach(e=>e.style.visibility='hidden')}")
    ref = page.screenshot(clip=clip((0, 0, 1920, 720)))
    im = Image.open(io.BytesIO(ref)).convert("RGB")
    ImageDraw.Draw(im).text(colon[:2], ":", font=colon[2], fill=colon[3], anchor="ls")
    buf = io.BytesIO()
    im.save(buf, "PNG")
    ref = files["bg.png"] = buf.getvalue()
    lines.append("<SPVER>200</SPVER><SWVER>8.40</SWVER>")
    lines.append("<SPWIDTH>1920</SPWIDTH><SPHEIGHT>720</SPHEIGHT><SPBGCOLOR>0</SPBGCOLOR>")
    lines.append("<ID>IMG</ID><BGIMG>1</BGIMG><ITMX>0</ITMX><ITMY>0</ITMY><IMGFIL>bg.png</IMGFIL>")
    page.evaluate("()=>{document.querySelectorAll('[data-w]').forEach(e=>e.style.visibility='');document.documentElement.classList.add('only')}")
    states, n = [], 0
    for it in items:
        if it["w"] not in ("단계 게이지", "경고등"):
            continue
        x, y, w, hh = it["box"]
        pad = 2
        box = (x - pad, y - pad, w + 2 * pad, hh + 2 * pad)
        names, imgs = [], []
        page.evaluate("id=>document.getElementById(id).classList.add('pick')", it["id"])
        for m in range(16):
            fn = f"g{n:02d}_{m:02d}.png"
            if it["w"] == "경고등":
                on = m == 15
                page.evaluate("([id,on])=>{const e=document.getElementById(id);e.setAttribute('opacity',1);e.classList.toggle('pick',on)}", [it["id"], on])
            else:
                page.evaluate("([id,m])=>{const e=document.getElementById(id);e._set(m)}", [it["id"], m])
            files[fn] = page.screenshot(clip=clip(box), omit_background=True)
            names.append(fn)
            imgs.append(files[fn])
        page.evaluate("id=>document.getElementById(id).classList.remove('pick')", it["id"])
        lo, hi = (0, 100) if it["w"] != "경고등" else (int(it["th"]) - 75, int(it["th"]) + 5)
        lines.append(f"<ID>[GAUGE]{AIDA[it['k']]}</ID><LBL>{it['k']}</LBL><TYP>Custom</TYP><SIZ>S</SIZ><RESIZW>{round(box[2])}</RESIZW><RESIZH>{round(box[3])}</RESIZH>"
                     f"<MINVAL>{lo}</MINVAL><MAXVAL>{hi}</MAXVAL><SHWICO>0</SHWICO><SHWVAL>0</SHWVAL><TXTSIZ>12</TXTSIZ><FNTNAM>Segoe UI</FNTNAM><VALCOL>16777215</VALCOL><VALBI>00</VALBI>"
                     f"<ITMX>{round(box[0])}</ITMX><ITMY>{round(box[1])}</ITMY><STAFLS>{'|'.join(names)}</STAFLS>")
        states.append((it, box, imgs, lo, hi))
        n += 1
    for it in items:
        if it["w"] == "그래프":
            x, y, w, hh = it["box"]
            lines.append(f"<ID>[GRAPH]{AIDA[it['k']]}</ID><LBL>{it['k']}</LBL><TYP>LG</TYP><WID>{w}</WID><HEI>{hh}</HEI><GPHSTP>8</GPHSTP><GPHTCK>4</GPHTCK><GRDDNS>10</GRDDNS>"
                         f"<MINVAL>0</MINVAL><MAXVAL>{it['max']}</MAXVAL><AUTSCL>0</AUTSCL><GRDCOL>0</GRDCOL><GPHCOL>{bgr(it['line'])}</GPHCOL><BGCOL>{bgr('#13131d' if theme == 'h6d' else '#eeeef7')}</BGCOL><FRMCOL>0</FRMCOL><GPHBFG>000</GPHBFG>"
                         f"<SHWSCL>0</SHWSCL><TXTSIZ>10</TXTSIZ><FNTNAM>Segoe UI</FNTNAM><SCLCOL>0</SCLCOL><SCLBI>000</SCLBI><ITMX>{x}</ITMX><ITMY>{y}</ITMY>")
    for it in items:
        if it["w"] == "수치":
            font = "Bahnschrift SemiBold SemiConden" if int(it["weight"]) >= 600 else "Bahnschrift SemiCondensed"
            right = it["anchor"] == "end"
            assert it["anchor"] in ("start", "end"), it
            u = UNIT.get(it["k"], "") if it["unit"] == "1" else ""
            lines.append(f"<ID>[SIMPLE]{AIDA[it['k']]}</ID><TXTSIZ>{round(it['size'] * 0.75)}</TXTSIZ><FNTNAM>{font}</FNTNAM><TXTCOL>{bgr(it['fill'])}</TXTCOL><TXTBIR>00{int(right)}</TXTBIR>"
                         f"<SHWLBL>0</SHWLBL><LBL>{it['k']}</LBL><SHWUNT>{int(bool(u))}</SHWUNT><UNT>{u}</UNT><ITMX>{round(it['x'])}</ITMX><ITMY>{round(it['y'] - ASC * it['size'])}</ITMY>")
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".spzip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(name + ".sp2", ("\r\n".join(lines) + "\r\n").encode("utf-16"))
        for k, v in files.items():
            z.writestr(k, v)
    # 배치 확인용 미리보기: AIDA64 좌표만으로 다시 합성
    im = Image.open(io.BytesIO(ref)).convert("RGBA")
    for it, box, imgs, lo, hi in states:
        s = max(0, min(15, int((SAMPLE[it["k"]] - lo) / (hi - lo) * 15 + 0.5)))
        im.alpha_composite(Image.open(io.BytesIO(imgs[s])).convert("RGBA"), (round(box[0]), round(box[1])))
    dr = ImageDraw.Draw(im)
    for it in items:
        if it["w"] != "수치":
            continue
        f = ImageFont.truetype(BAHN, round(round(it["size"] * 0.75) / 0.75))
        f.set_variation_by_axes([600 if int(it["weight"]) >= 600 else 400, 87.5])
        v = "2026-11-29" if it["k"] == "DATE" else str(SAMPLE[it["k"]])
        v += UNIT.get(it["k"], "") if it["unit"] == "1" else ""
        dr.text((it["x"], it["y"]), v, font=f, fill=it["fill"], anchor="rs" if it["anchor"] == "end" else "ls")
    im.convert("RGB").save(os.path.join(OUT, name + "_preview.png"))
    print(name, "항목", len(lines) - 2, "이미지", len(files), f"{os.path.getsize(path) // 1024}KB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for theme, name in (("h5", "H5_ShadowArmor"), ("h6", "H6_Telemetry"), ("h6d", "H6_Telemetry_Dark")):
            pg = b.new_page(viewport={"width": 1920, "height": 720})
            pg.on("pageerror", lambda e: print("화면 오류:", e))
            export(pg, theme, name)
            pg.close()
        b.close()
