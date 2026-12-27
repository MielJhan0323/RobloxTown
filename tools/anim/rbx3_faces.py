"""Shonen-style face decals for rbx3 heroes: sharp almond eyes, ringed irises, angled brows.
python tools/anim/rbx3_faces.py -> output/models/rbx3/faces/<iris>/<expr>.png (512x512 RGBA)
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "models" / "rbx3" / "faces"
S = 1024
INK = (24, 18, 24, 255)
IRIS = {"blue": (40, 120, 230), "cyan": (30, 190, 220), "red": (210, 50, 50), "gold": (230, 170, 40),
        "green": (50, 170, 100), "brown": (130, 80, 45), "violet": (140, 80, 220), "grey": (120, 130, 145)}
EXPRS = ["calm", "determined", "angry", "shocked", "smirk", "sad", "smile", "laugh", "pain", "blink",
         "power", "cry"]


def almond(cx, cy, w, h, tilt, open_=1.0, droop=0.0):
    """Polygon of a sharp almond eye. tilt>0 raises the outer corner. side from cx."""
    side = 1 if cx > S / 2 else -1
    pts_top, pts_bot = [], []
    for i in range(25):
        t = i / 24
        x = cx + (t - 0.5) * w * side          # inner -> outer
        lift = tilt * h * (t - 0.5)
        top = cy - h * open_ * math.sin(math.pi * (t ** 0.85)) * (1 - droop * t) - lift
        bot = cy + h * 0.55 * open_ * math.sin(math.pi * t) - lift * 0.6
        pts_top.append((x, top))
        pts_bot.append((x, bot))
    return pts_top, pts_bot


def eye(img, cx, cy, iris, tilt=0.35, open_=1.0, look=(0, 0), droop=0.0, power=False, small_iris=False):
    w, h = S * 0.21, S * 0.12
    top, bot = almond(cx, cy, w, h, tilt, open_, droop)
    poly = top + bot[::-1]
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon(poly, fill=(250, 250, 252, 255))
    ir = h * (0.55 if small_iris else 0.8)
    ix, iy = cx + look[0] * w * 0.18, cy + look[1] * h * 0.3 - h * 0.05
    for k in range(10):
        t = k / 9
        c = tuple(min(255, int(iris[j] * (0.45 + 0.75 * t))) for j in range(3)) + (255,)
        rr = ir * (1 - 0.5 * t)
        d.ellipse([ix - rr, iy - rr + (1 - t) * ir * 0.1, ix + rr, iy + rr + (1 - t) * ir * 0.1], fill=c)
    d.ellipse([ix - ir, iy - ir, ix + ir, iy + ir], outline=(15, 15, 25, 255), width=int(S * 0.008))
    pr = ir * (0.28 if power else 0.42)
    d.ellipse([ix - pr, iy - pr, ix + pr, iy + pr], fill=(10, 10, 16, 255))
    d.ellipse([ix - ir * 0.6, iy - ir * 0.7, ix - ir * 0.15, iy - ir * 0.25], fill=(255, 255, 255, 255))
    if power:   # glowing ring
        d.ellipse([ix - ir * 0.75, iy - ir * 0.75, ix + ir * 0.75, iy + ir * 0.75], outline=(255, 255, 255, 220),
                  width=int(S * 0.006))
    # shade under the upper lid
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sh).line(top, fill=(40, 30, 60, 110), width=int(S * 0.05))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(S * 0.01)))
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
    img.alpha_composite(layer)
    d2 = ImageDraw.Draw(img)
    d2.line(top, fill=INK, width=int(S * 0.026), joint="curve")
    # sharp outer flick
    side = 1 if cx > S / 2 else -1
    ox, oy = top[-1]
    d2.polygon([(ox, oy - S * 0.012), (ox + side * S * 0.05, oy - S * 0.03), (ox, oy + S * 0.012)], fill=INK)
    d2.line(bot[6:22], fill=(60, 40, 50, 200), width=int(S * 0.008))


def closed(img, cx, cy, smile=True):
    d = ImageDraw.Draw(img)
    w = S * 0.18
    if smile:
        d.arc([cx - w / 2, cy - S * 0.05, cx + w / 2, cy + S * 0.06], 200, 340, fill=INK, width=int(S * 0.024))
    else:
        d.line([cx - w / 2, cy, cx + w / 2, cy + S * 0.008], fill=INK, width=int(S * 0.022))


def brow(d, cx, cy, angle=0.0, up=0.0, thick=1.0):
    side = 1 if cx > S / 2 else -1
    w = S * 0.11
    y = cy - S * 0.13 - up * S * 0.035
    inner = (cx - side * w * 0.55, y + angle * S * 0.035)
    outer = (cx + side * w * 0.6, y - angle * S * 0.01 - S * 0.012)
    t = S * 0.03 * thick
    d.polygon([inner, (outer[0], outer[1] - t * 0.25), (outer[0], outer[1] + t * 0.35),
               (inner[0], inner[1] + t)], fill=(40, 28, 26, 255))


def mouth(d, kind, cy=0.73):
    cx, y = S / 2, S * cy
    w = int(S * 0.012)
    if kind == "flat":
        d.line([cx - S * 0.05, y, cx + S * 0.05, y], fill=INK, width=w)
    elif kind == "smirk":
        d.line([cx - S * 0.04, y + S * 0.006, cx + S * 0.05, y - S * 0.014], fill=INK, width=w)
    elif kind == "smile":
        d.arc([cx - S * 0.06, y - S * 0.04, cx + S * 0.06, y + S * 0.025], 25, 155, fill=INK, width=w)
    elif kind == "open":
        d.chord([cx - S * 0.065, y - S * 0.02, cx + S * 0.065, y + S * 0.08], 0, 180, fill=(110, 25, 35, 255),
                outline=INK, width=w)
        d.line([cx - S * 0.065, y + S * 0.0, cx + S * 0.065, y], fill=INK, width=w)
    elif kind == "shout":
        d.polygon([(cx - S * 0.07, y - S * 0.02), (cx + S * 0.07, y - S * 0.02), (cx + S * 0.045, y + S * 0.07),
                   (cx - S * 0.045, y + S * 0.07)], fill=(110, 25, 35, 255), outline=INK)
        d.rectangle([cx - S * 0.06, y - S * 0.02, cx + S * 0.06, y + S * 0.0], fill=(255, 255, 255, 255))
    elif kind == "o":
        d.ellipse([cx - S * 0.03, y - S * 0.01, cx + S * 0.03, y + S * 0.055], fill=(100, 25, 35, 255),
                  outline=INK, width=w)
    elif kind == "frown":
        d.arc([cx - S * 0.05, y, cx + S * 0.05, y + S * 0.06], 200, 340, fill=INK, width=w)
    elif kind == "grit":
        d.rectangle([cx - S * 0.06, y - S * 0.015, cx + S * 0.06, y + S * 0.03], fill=(255, 255, 255, 255),
                    outline=INK, width=w)
        d.line([cx - S * 0.06, y + S * 0.008, cx + S * 0.06, y + S * 0.008], fill=INK, width=max(2, w // 2))


def face(expr, iris):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    L, R, Y = S * 0.3, S * 0.7, S * 0.47
    C = {   # tilt, open, look, droop, brow angle, brow up, mouth, extra
        "calm": (0.35, 0.85, (0, 0), 0.0, 0.2, 0.0, "flat"),
        "determined": (0.45, 0.75, (0, 0), 0.0, 0.9, -0.2, "flat"),
        "angry": (0.6, 0.65, (0, 0.1), 0.0, 1.6, -0.6, "grit"),
        "shocked": (0.2, 1.25, (0, 0), 0.0, -0.4, 1.2, "o"),
        "smirk": (0.45, 0.7, (0.4, 0), 0.25, 0.5, 0.0, "smirk"),
        "sad": (0.0, 0.8, (0, 0.5), 0.2, -1.2, 0.5, "frown"),
        "cry": (0.0, 0.75, (0, 0.6), 0.2, -1.2, 0.5, "frown"),
        "smile": (0.3, 0.8, (0, 0), 0.0, 0.0, 0.3, "smile"),
        "pain": (0.5, 0.45, (0, 0.2), 0.0, -1.0, 0.0, "grit"),
        "power": (0.55, 0.9, (0, 0), 0.0, 1.2, -0.3, "flat"),
    }
    if expr in ("laugh", "blink"):
        closed(img, L, Y, smile=expr == "laugh")
        closed(img, R, Y, smile=expr == "laugh")
        brow(d, L, Y, 0.0, 0.4)
        brow(d, R, Y, 0.0, 0.4)
        mouth(d, "open" if expr == "laugh" else "flat")
        return img
    tilt, op, look, droop, ba, bu, mk = C[expr]
    for cx in (L, R):
        eye(img, cx, Y, iris, tilt, op, look, droop, power=expr == "power", small_iris=expr == "shocked")
    d = ImageDraw.Draw(img)
    for cx in (L, R):
        brow(d, cx, Y, ba, bu)
    mouth(d, mk)
    if expr == "cry":
        for cx in (L, R):
            d.line([cx + S * 0.04, Y + S * 0.07, cx + S * 0.05, Y + S * 0.22], fill=(150, 210, 255, 220),
                   width=int(S * 0.018))
    if expr in ("smile", "laugh"):
        b = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        for cx in (L, R):
            bd.ellipse([cx - S * 0.07, S * 0.6, cx + S * 0.07, S * 0.65], fill=(255, 120, 130, 70))
        img.alpha_composite(b.filter(ImageFilter.GaussianBlur(S * 0.012)))
    return img


def main():
    for name, col in IRIS.items():
        (OUT / name).mkdir(parents=True, exist_ok=True)
        for e in EXPRS:
            face(e, col).resize((512, 512), Image.LANCZOS).save(OUT / name / f"{e}.png")
    print("faces ->", OUT)


if __name__ == "__main__":
    main()
