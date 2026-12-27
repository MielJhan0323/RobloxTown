"""Cartoon Roblox decal faces for R6 avatars (thick black outlines, big white eyes).
python tools/anim/r6_faces.py -> output/models/r6/faces/<style>/<expr>.png  (512 RGBA)
Styles: "toon" (white eyes + black pupils), "dot" (classic black oval eyes).
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "models" / "r6" / "faces"
S = 1024
K = (15, 12, 14, 255)
W = (255, 255, 255, 255)
LW = int(S * 0.028)
EXPRS = ["neutral", "smile", "grin", "laugh", "shocked", "scared", "angry", "sad", "cry", "smirk", "squint",
         "determined", "blink", "yell", "power"]


def eye(d, cx, cy, kind, look=(0, 0), style="toon", rx=0.105, ry=0.12):
    rx, ry = S * rx, S * ry
    if kind == "closed":
        d.arc([cx - rx, cy - ry * 0.6, cx + rx, cy + ry * 0.8], 200, 340, fill=K, width=LW)
        return
    if kind == "happy":            # ^ ^
        d.arc([cx - rx, cy - ry * 0.2, cx + rx, cy + ry * 1.4], 200, 340, fill=K, width=LW)
        return
    if kind == "squeeze":          # > <
        sx = 1 if cx < S / 2 else -1
        d.line([cx - sx * rx, cy - ry * 0.7, cx + sx * rx * 0.7, cy, cx - sx * rx, cy + ry * 0.7], fill=K, width=LW,
               joint="curve")
        return
    if style == "dot":
        d.ellipse([cx - rx * 0.45, cy - ry * 0.7, cx + rx * 0.45, cy + ry * 0.7], fill=K)
        d.ellipse([cx - rx * 0.2, cy - ry * 0.5, cx + rx * 0.05, cy - ry * 0.15], fill=W)
        return
    big = kind in ("wide", "power")
    k = 1.25 if big else 1.0
    d.ellipse([cx - rx * k, cy - ry * k, cx + rx * k, cy + ry * k], fill=W, outline=K, width=LW)
    pr = rx * (0.28 if big else 0.42)
    px, py = cx + look[0] * rx * 0.35, cy + look[1] * ry * 0.3
    if kind == "power":
        d.ellipse([px - pr * 1.6, py - pr * 1.6, px + pr * 1.6, py + pr * 1.6], fill=(40, 200, 255, 255))
    d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=K)
    d.ellipse([px - pr * 0.75, py - pr * 0.8, px - pr * 0.1, py - pr * 0.15], fill=W)


def brow(d, cx, cy, ang=0.0, up=0.0):
    sx = 1 if cx < S / 2 else -1
    w = S * 0.1
    y = cy - S * 0.17 - up * S * 0.04
    d.line([cx - w, y - sx * ang * S * 0.0 + (ang * S * 0.04 if sx > 0 else 0) * 0 - ang * S * 0.03 * sx * -1 * 0,
            cx + w, y], fill=K, width=int(LW * 1.15))
    if ang:
        d.line([cx - w, y + (ang * S * 0.05 if sx > 0 else -ang * S * 0.05 * 0), cx + w, y + (0 if sx > 0 else ang * S * 0.05)],
               fill=K, width=int(LW * 1.15))


def mouth(d, kind):
    cx, cy = S / 2, S * 0.7
    if kind == "line":
        d.line([cx - S * 0.07, cy, cx + S * 0.07, cy], fill=K, width=LW)
    elif kind == "smile":
        d.arc([cx - S * 0.13, cy - S * 0.1, cx + S * 0.13, cy + S * 0.06], 20, 160, fill=K, width=LW)
    elif kind in ("grin", "laugh", "yell"):
        h = {"grin": 0.12, "laugh": 0.17, "yell": 0.2}[kind]
        top = cy - S * 0.04
        if kind == "yell":
            d.ellipse([cx - S * 0.1, top, cx + S * 0.1, top + S * h], fill=(120, 20, 30, 255), outline=K, width=LW)
            d.chord([cx - S * 0.06, top + S * h * 0.55, cx + S * 0.06, top + S * h * 1.0], 180, 360, fill=(240, 110, 120, 255))
            return
        d.chord([cx - S * 0.15, top - S * h, cx + S * 0.15, top + S * h], 0, 180, fill=(120, 20, 30, 255), outline=K,
                width=LW)
        d.rectangle([cx - S * 0.13, top + LW * 0.5, cx + S * 0.13, top + S * 0.04], fill=W)
        if kind == "laugh":
            d.chord([cx - S * 0.07, top + S * h * 0.45, cx + S * 0.07, top + S * h * 0.95], 180, 360, fill=(240, 110, 120, 255))
    elif kind == "o":
        d.ellipse([cx - S * 0.05, cy - S * 0.04, cx + S * 0.05, cy + S * 0.08], fill=(120, 20, 30, 255), outline=K, width=LW)
    elif kind == "frown":
        d.arc([cx - S * 0.1, cy, cx + S * 0.1, cy + S * 0.12], 200, 340, fill=K, width=LW)
    elif kind == "wobble":
        pts = [(cx - S * 0.12 + i * S * 0.04, cy + (S * 0.02 if i % 2 else -S * 0.01)) for i in range(7)]
        d.line(pts, fill=K, width=LW, joint="curve")
    elif kind == "smirk":
        d.arc([cx - S * 0.12, cy - S * 0.1, cx + S * 0.08, cy + S * 0.05], 20, 110, fill=K, width=LW)
    elif kind == "teeth":
        d.rectangle([cx - S * 0.11, cy - S * 0.03, cx + S * 0.11, cy + S * 0.05], fill=W, outline=K, width=LW)
        d.line([cx - S * 0.11, cy + S * 0.01, cx + S * 0.11, cy + S * 0.01], fill=K, width=LW // 2)


def face(expr, style):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    L, R, Y = S * 0.34, S * 0.66, S * 0.45
    E = {"neutral": ("open", (0, 0), 0, 0, "line"), "smile": ("open", (0, 0), 0, 0.2, "smile"),
         "grin": ("open", (0, 0), 0, 0.3, "grin"), "laugh": ("happy", (0, 0), 0, 0.4, "laugh"),
         "shocked": ("wide", (0, 0), 0, 1.0, "o"), "scared": ("wide", (0, 0.4), -0.6, 0.8, "wobble"),
         "angry": ("open", (0, 0.2), 1, -0.4, "teeth"), "sad": ("open", (0, 0.5), -0.7, 0.4, "frown"),
         "cry": ("closed", (0, 0), -0.7, 0.4, "frown"), "smirk": ("open", (0.5, 0), 0.4, 0, "smirk"),
         "squint": ("squeeze", (0, 0), 0, 0, "grin"), "determined": ("open", (0, 0), 0.8, -0.3, "line"),
         "blink": ("closed", (0, 0), 0, 0, "line"), "yell": ("squeeze", (0, 0), 1, -0.3, "yell"),
         "power": ("power", (0, 0), 0.8, -0.2, "line")}
    kind, look, ang, up, mk = E[expr]
    for cx in (L, R):
        eye(d, cx, Y, kind, look, style)
    if style == "toon" or expr in ("angry", "determined", "sad", "power", "yell"):
        for cx in (L, R):
            sx = 1 if cx < S / 2 else -1
            w = S * 0.09
            y = Y - S * 0.2 - up * S * 0.04
            inner = (cx + sx * w, y + ang * S * 0.05)
            outer = (cx - sx * w, y - ang * S * 0.01)
            d.line([outer, inner], fill=K, width=int(LW * 1.2))
    mouth(d, mk)
    if expr == "cry":
        for cx in (L, R):
            d.ellipse([cx - S * 0.03, Y + S * 0.08, cx + S * 0.03, Y + S * 0.2], fill=(120, 200, 255, 230))
    if expr in ("laugh", "grin", "smile", "squint"):
        for cx in (L, R):
            d.ellipse([cx - S * 0.08, S * 0.58, cx + S * 0.08, S * 0.63], fill=(255, 130, 140, 120))
    return img


def main():
    for st in ("toon", "dot"):
        (OUT / st).mkdir(parents=True, exist_ok=True)
        for e in EXPRS:
            face(e, st).resize((512, 512), Image.LANCZOS).save(OUT / st / f"{e}.png")
    print("faces ->", OUT)


if __name__ == "__main__":
    main()
