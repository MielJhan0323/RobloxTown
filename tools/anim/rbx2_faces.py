"""Face decals for rbx2 characters: big painted anime eyes, blush, simple mouths (reference Shorts style).
python tools/anim/rbx2_faces.py  ->  output/models/rbx2/faces/<iris>/<expr>.png  (512x512 RGBA)
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "models" / "rbx2" / "faces"
S = 1024          # supersample, saved at 512
IRIS = {"green": (60, 170, 130), "blue": (70, 130, 220), "brown": (140, 90, 50),
        "amber": (215, 140, 40), "violet": (140, 90, 210), "grey": (110, 125, 140)}
EXPRS = ["neutral", "smile", "happy", "laugh", "shocked", "sad", "crying", "angry", "smirk", "scared",
         "blink", "determined"]
INK = (34, 26, 30, 255)


def eye(d, cx, cy, iris, look=(0, 0), lid=0.0, small=1.0, shine=True):
    """lid: 0 open .. 1 shut (upper lid comes down)."""
    rx, ry = 0.118 * S * small, 0.15 * S * small
    if lid >= 0.95:
        d.arc([cx - rx, cy - ry * 0.4, cx + rx, cy + ry * 0.6], 200, 340, fill=INK, width=int(S * 0.016))
        return
    box = [cx - rx, cy - ry, cx + rx, cy + ry]
    d.ellipse(box, fill=(255, 255, 255, 255))
    ix, iy = cx + look[0] * rx * 0.25, cy + look[1] * ry * 0.2 + ry * 0.08
    irx, iry = rx * 0.78, ry * 0.8
    # iris with darker top (gradient rings)
    for k in range(12):
        t = k / 11
        c = tuple(int(iris[j] * (0.55 + 0.6 * t)) if j < 3 else 255 for j in range(3)) + (255,)
        c = tuple(min(255, v) for v in c)
        sc = 1 - t * 0.55
        d.ellipse([ix - irx * sc, iy - iry * sc + (1 - sc) * iry * 0.35,
                   ix + irx * sc, iy + iry * sc + (1 - sc) * iry * 0.35], fill=c)
    d.ellipse([ix - irx * 0.42, iy - iry * 0.42, ix + irx * 0.42, iy + iry * 0.42], fill=(20, 16, 22, 255))
    if shine:
        d.ellipse([ix - irx * 0.62, iy - iry * 0.72, ix - irx * 0.1, iy - iry * 0.2], fill=(255, 255, 255, 255))
        d.ellipse([ix + irx * 0.2, iy + iry * 0.25, ix + irx * 0.45, iy + iry * 0.5], fill=(255, 255, 255, 230))
    # eyelid (skin-coloured cut-out handled by drawing ink lid line + transparent cover above)
    if lid > 0:
        top = cy - ry + lid * 2 * ry * 0.75
        d.rectangle([cx - rx * 1.1, cy - ry * 1.2, cx + rx * 1.1, top], fill=(0, 0, 0, 0))
        d.line([cx - rx * 1.05, top, cx + rx * 1.05, top], fill=INK, width=int(S * 0.02))
    else:
        d.arc([cx - rx * 1.06, cy - ry * 1.04, cx + rx * 1.06, cy + ry * 1.0], 195, 345, fill=INK,
              width=int(S * 0.022))
        # little outer lash flick
        a = math.radians(345 if cx > S / 2 else 195)
        x0, y0 = cx + math.cos(a) * rx * 1.06, cy + math.sin(a) * ry * 1.02
        dx = 1 if cx > S / 2 else -1
        d.line([x0, y0, x0 + dx * rx * 0.28, y0 - ry * 0.18], fill=INK, width=int(S * 0.018))


def brow(d, cx, cy, tilt=0.0, up=0.0):
    w = 0.075 * S
    y = cy - 0.2 * S - up * S * 0.03
    dx = 1 if cx > S / 2 else -1
    d.line([cx - w, y + tilt * dx * S * 0.025, cx + w, y - tilt * dx * S * 0.025], fill=(60, 40, 30, 255),
           width=int(S * 0.018))


def mouth(d, kind, cy=0.74):
    cx, y = S / 2, S * cy
    w = int(S * 0.014)
    if kind in ("smile", "neutral_smile"):
        d.arc([cx - S * 0.07, y - S * 0.05, cx + S * 0.07, y + S * 0.04], 20, 160, fill=INK, width=w)
    elif kind == "open":
        d.chord([cx - S * 0.075, y - S * 0.04, cx + S * 0.075, y + S * 0.08], 0, 180, fill=(120, 30, 40, 255))
        d.ellipse([cx - S * 0.04, y + S * 0.015, cx + S * 0.04, y + S * 0.07], fill=(235, 110, 120, 255))
        d.rectangle([cx - S * 0.06, y - S * 0.002, cx + S * 0.06, y + S * 0.012], fill=(255, 255, 255, 255))
        d.arc([cx - S * 0.075, y - S * 0.04, cx + S * 0.075, y + S * 0.08], 0, 180, fill=INK, width=w)
        d.line([cx - S * 0.075, y + S * 0.0, cx + S * 0.075, y + S * 0.0], fill=INK, width=w)
    elif kind == "o":
        d.ellipse([cx - S * 0.035, y - S * 0.02, cx + S * 0.035, y + S * 0.06], fill=(110, 30, 40, 255),
                  outline=INK, width=w)
    elif kind == "flat":
        d.line([cx - S * 0.045, y, cx + S * 0.045, y], fill=INK, width=w)
    elif kind == "frown":
        d.arc([cx - S * 0.06, y, cx + S * 0.06, y + S * 0.08], 200, 340, fill=INK, width=w)
    elif kind == "smirk":
        d.arc([cx - S * 0.05, y - S * 0.06, cx + S * 0.09, y + S * 0.03], 30, 120, fill=INK, width=w)
    elif kind == "grit":
        d.rounded_rectangle([cx - S * 0.06, y - S * 0.015, cx + S * 0.06, y + S * 0.035], radius=8,
                            fill=(255, 255, 255, 255), outline=INK, width=w)
        d.line([cx - S * 0.06, y + S * 0.01, cx + S * 0.06, y + S * 0.01], fill=INK, width=max(2, w // 2))


def blush(img, strength=110):
    b = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    for cx in (S * 0.27, S * 0.73):
        d.ellipse([cx - S * 0.075, S * 0.63, cx + S * 0.075, S * 0.69], fill=(255, 120, 130, strength))
    img.alpha_composite(b.filter(ImageFilter.GaussianBlur(S * 0.012)))


def tears(d):
    for cx in (S * 0.32, S * 0.68):
        d.ellipse([cx - S * 0.02, S * 0.56, cx + S * 0.02, S * 0.62], fill=(140, 200, 255, 230))
        d.polygon([(cx - S * 0.018, S * 0.575), (cx, S * 0.53), (cx + S * 0.018, S * 0.575)],
                  fill=(140, 200, 255, 230))


def face(expr, iris):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    L, R, Y = S * 0.31, S * 0.69, S * 0.46
    if expr in ("laugh", "happy_closed"):
        for cx in (L, R):
            d.arc([cx - S * 0.07, Y - S * 0.03, cx + S * 0.07, Y + S * 0.09], 200, 340, fill=INK,
                  width=int(S * 0.022))
        brow(d, L, Y, up=0.6); brow(d, R, Y, up=0.6)
        mouth(d, "open"); blush(img, 150)
        return img
    if expr == "blink":
        for cx in (L, R):
            eye(d, cx, Y, iris, lid=1.0)
        brow(d, L, Y); brow(d, R, Y)
        mouth(d, "smile"); blush(img)
        return img
    cfg = {
        "neutral": dict(look=(0, 0), lid=0.0, mouth="smile", brow=(0, 0)),
        "smile": dict(look=(0, 0), lid=0.0, mouth="smile", brow=(0, 0.3)),
        "happy": dict(look=(0, 0), lid=0.0, mouth="open", brow=(0, 0.6)),
        "shocked": dict(look=(0, 0), lid=0.0, mouth="o", brow=(0, 1.2), small=1.06, shine=True),
        "sad": dict(look=(0, 0.5), lid=0.25, mouth="frown", brow=(-1.0, 0.4)),
        "crying": dict(look=(0, 0.5), lid=0.2, mouth="frown", brow=(-1.0, 0.4), tears=True),
        "angry": dict(look=(0, 0), lid=0.3, mouth="grit", brow=(1.4, -0.4)),
        "smirk": dict(look=(0.6, 0), lid=0.35, mouth="smirk", brow=(0.5, 0.2)),
        "scared": dict(look=(-0.5, 0), lid=0.0, mouth="flat", brow=(-0.8, 1.0), small=0.92),
        "determined": dict(look=(0, 0), lid=0.25, mouth="flat", brow=(1.0, 0)),
    }[expr]
    for cx in (L, R):
        eye(d, cx, Y, iris, look=cfg["look"], lid=cfg["lid"], small=cfg.get("small", 1.0))
        brow(d, cx, Y, tilt=cfg["brow"][0], up=cfg["brow"][1])
    mouth(d, cfg["mouth"])
    blush(img, 90 if expr not in ("angry", "scared") else 50)
    if cfg.get("tears"):
        tears(d)
    return img


def main():
    for name, col in IRIS.items():
        (OUT / name).mkdir(parents=True, exist_ok=True)
        for e in EXPRS:
            face(e, col).resize((512, 512), Image.LANCZOS).save(OUT / name / f"{e}.png")
    print("faces ->", OUT)


if __name__ == "__main__":
    main()
