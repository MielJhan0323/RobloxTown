"""3-panel manga-style 16:9 thumbnail (jagged slanted dividers + speech bubbles) from video frames.
python tools/thumb_panels.py out.png frame1 "TEXT1" frame2 "TEXT2" frame3 "TEXT3"
"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1920, 1080
FONT = "tools/fonts/Bangers-Regular.ttf"
random.seed(7)


def jag(p0, p1, n=28, amp=10):
    """points along p0->p1 with small random zig-zag (the torn panel edge)"""
    pts = []
    for i in range(n + 1):
        t = i / n
        x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
        if 0 < i < n: x += random.uniform(-amp, amp)
        pts.append((x, y))
    return pts


def bubble(d, cx, cy, rx, ry, spikes=26):
    pts = []
    for i in range(spikes * 2):
        a = math.pi * 2 * i / (spikes * 2)
        r = 1.0 if i % 2 == 0 else random.uniform(0.86, 0.94)
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    return pts


def main():
    out, f1, t1, f2, t2, f3, t3 = sys.argv[1:8]
    canvas = Image.new("RGB", (W, H), "black")
    # divider lines (top x, bottom x): slanted like the reference
    cuts = [(0, 0), (690, 560), (1300, 1180), (W, W)]
    for k, (fr, txt) in enumerate([(f1, t1), (f2, t2), (f3, t3)]):
        im = Image.open(fr).convert("RGB")
        im = ImageEnhance.Contrast(im).enhance(1.15); im = ImageEnhance.Color(im).enhance(1.2)
        (xt0, xb0), (xt1, xb1) = cuts[k], cuts[k + 1]
        pw = max(xt1, xb1) - min(xt0, xb0) + 40
        sc = max(pw / im.width, H / (im.height * 0.78))      # use the top ~78% (captions live below)
        im = im.resize((int(im.width * sc), int(im.height * sc)))
        x0 = min(xt0, xb0) - 20
        ox = (im.width - pw) // 2
        crop = im.crop((ox, int(im.height * 0.06), ox + pw, int(im.height * 0.06) + H))
        poly = jag((xt0, 0), (xb0, H)) + list(reversed(jag((xt1, 0), (xb1, H))))
        mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon(poly, fill=255)
        layer = Image.new("RGB", (W, H)); layer.paste(crop, (x0, 0))
        canvas.paste(layer, (0, 0), mask)
    d = ImageDraw.Draw(canvas)
    for (xt, xb) in cuts[1:-1]:                              # thick black torn dividers
        d.line(jag((xt, -10), (xb, H + 10), amp=12), fill="black", width=26, joint="curve")
    d.rectangle((0, 0, W - 1, H - 1), outline="black", width=18)
    # speech bubbles: (cx, cy, rx, ry) per panel
    spots = [(345, 235, 310, 165), (1060, 840, 200, 140), (1660, 230, 200, 140)]
    for (cx, cy, rx, ry), txt in zip(spots, [t1, t2, t3]):
        pts = bubble(d, cx, cy, rx, ry)
        d.polygon([(x + 6, y + 6) for x, y in pts], fill="black")
        d.polygon(pts, fill="white", outline="black", width=7)
        lines = txt.split("|")
        size = 96
        while size > 30:
            f = ImageFont.truetype(FONT, size)
            wmax = max(d.textlength(l, font=f) for l in lines)
            if wmax < rx * 1.45 and size * 1.05 * len(lines) < ry * 1.5: break
            size -= 4
        y = cy - size * 1.02 * len(lines) / 2
        for l in lines:
            d.text((cx, y), l, font=f, fill="black", anchor="ma"); y += size * 1.02
    canvas.save(out)
    # self-check: right size, the panels are not all black
    chk = Image.open(out); assert chk.size == (W, H)
    assert sum(chk.convert("L").resize((3, 1)).getdata()) > 60
    print("->", out)


if __name__ == "__main__":
    main()
