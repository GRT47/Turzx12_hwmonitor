"""패널 전송 속도 측정: 화면 시안 PNG를 JPEG 프레임으로 반복 전송한다."""
import io
import os
import sys
import time

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from panel import Panel, PanelBusy

HERE = os.path.dirname(os.path.abspath(__file__))


def encode(img, q, sub=2):
    b = io.BytesIO()
    img.transpose(Image.Transpose.ROTATE_270).save(b, "JPEG", quality=q, subsampling=sub)
    return b.getvalue()


def main():
    base = Image.open(os.path.join(HERE, sys.argv[1])).convert("RGB")
    assert base.size == (1920, 720), base.size
    font = ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", 60)
    try:
        p = Panel()
    except PanelBusy as e:
        print("BUSY", e)
        return 2
    print("EP", hex(p.out.bEndpointAddress), p.out.wMaxPacketSize, hex(p.inp.bEndpointAddress), "speed", p.dev.speed)
    print("sync", p.sync()[:16].hex())
    for q in (70, 85, 95):
        frames = []
        for i in range(30):
            im = base.copy()
            d = ImageDraw.Draw(im)
            x = 60 + i * 58
            d.rectangle((x, 0, x + 60, 26), fill=(255, 47, 47))
            d.text((40, 320), f"q{q} #{i:02d}", font=font, fill=(0, 0, 0))
            frames.append(encode(im, q))
        lat, t0 = [], time.perf_counter()
        for r in range(3):
            for f in frames:
                t = time.perf_counter()
                resp = p.jpeg(f)
                lat.append(time.perf_counter() - t)
        dt = time.perf_counter() - t0
        lat.sort()
        print(f"q{q}: {len(frames[0]) // 1024}KB {90 / dt:.1f}fps  median {lat[45] * 1000:.1f}ms  p95 {lat[85] * 1000:.1f}ms  resp {resp[:12].hex()}")
    p.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
