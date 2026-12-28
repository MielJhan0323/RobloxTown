"""Expressive cartoon/anime decal faces (thick lash lines, big glossy eyes with a coloured iris ring and two
highlights, chunky brows, pink mouths, tears / sweat / anger marks / sparkle stars), drawn in the spirit of a
classic Roblox face-decal sheet.
python tools/anim/decal_faces.py -> output/models/r6/faces/decal_<iris>/<expr>.png (512 RGBA)
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "models" / "r6" / "faces"
S = 1024
K = (22, 18, 22, 255)
W = (255, 255, 255, 255)
LW = int(S * 0.026)
TONGUE = (240, 105, 125, 255)
MOUTH = (110, 22, 34, 255)
TEAR = (110, 195, 255, 235)
IRIS = {"cyan": (40, 200, 255), "green": (70, 185, 90), "brown": (140, 85, 45), "blue": (70, 110, 230),
        "amber": (235, 160, 40), "violet": (150, 90, 220), "red": (230, 40, 50), "grey": (120, 125, 140)}
EXPRS = ["neutral", "smile", "grin", "laugh", "shocked", "scared", "angry", "sad", "cry", "smirk", "squint",
         "determined", "blink", "yell", "power", "dizzy", "tongue", "wink", "deadpan", "worried"]
L, R, Y = S * 0.31, S * 0.69, S * 0.45


def star(d, cx, cy, r, col=W):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.22
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=col)


def eye(d, cx, cy, iris, kind="open", look=(0, 0), lid=0.0, size=1.0):
    """kind: open | wide | small | bean | closed | happy | squeeze | x | power | spiral."""
    rx, ry = S * 0.135 * size, S * 0.155 * size
    sx = 1 if cx < S / 2 else -1
    if kind == "closed":
        d.arc([cx - rx, cy - ry * 0.5, cx + rx, cy + ry * 0.9], 200, 340, fill=K, width=int(LW * 1.2))
        return
    if kind == "happy":
        d.arc([cx - rx, cy - ry * 0.1, cx + rx, cy + ry * 1.5], 195, 345, fill=K, width=int(LW * 1.3))
        return
    if kind == "squeeze":
        d.line([cx - sx * rx, cy - ry * 0.6, cx + sx * rx * 0.7, cy, cx - sx * rx, cy + ry * 0.6], fill=K,
               width=int(LW * 1.2), joint="curve")
        return
    if kind == "x":
        for a, b in (((-1, -1), (1, 1)), ((-1, 1), (1, -1))):
            d.line([cx + a[0] * rx * 0.7, cy + a[1] * ry * 0.6, cx + b[0] * rx * 0.7, cy + b[1] * ry * 0.6], fill=K,
                   width=int(LW * 1.3))
        return
    if kind == "bean":
        d.rounded_rectangle([cx - rx * 0.42, cy - ry * 0.85, cx + rx * 0.42, cy + ry * 0.75], radius=int(rx * 0.4), fill=K)
        d.ellipse([cx - rx * 0.25, cy - ry * 0.65, cx - rx * 0.02, cy - ry * 0.35], fill=W)
        return
    k = {"wide": 1.18, "small": 1.1, "power": 1.0}.get(kind, 1.0)
    box = [cx - rx * k, cy - ry * k, cx + rx * k, cy + ry * k]
    d.ellipse(box, fill=W, outline=K, width=LW)
    if kind == "spiral":
        for i in range(5):
            r = rx * (0.2 + i * 0.17)
            d.arc([cx - r, cy - r, cx + r, cy + r], i * 70, i * 70 + 280, fill=K, width=LW // 2)
        return
    pr = rx * {"small": 0.3, "wide": 0.5}.get(kind, 0.62)
    px, py = cx + look[0] * rx * 0.3, cy + look[1] * ry * 0.3 + ry * 0.08
    col = IRIS[iris] if kind != "power" else IRIS["cyan"]
    if kind != "small":
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(*col, 255))
        d.ellipse([px - pr * 0.82, py - pr * 0.25, px + pr * 0.82, py + pr * 0.95],
                  fill=(*tuple(min(255, int(c * 1.25 + 30)) for c in col), 255))
    d.ellipse([px - pr * 0.55, py - pr * 0.55, px + pr * 0.55, py + pr * 0.55], fill=K)
    d.ellipse([px - pr * 0.7, py - pr * 0.75, px - pr * 0.05, py - pr * 0.1], fill=W)
    d.ellipse([px + pr * 0.25, py + pr * 0.25, px + pr * 0.5, py + pr * 0.5], fill=W)
    if kind == "power":
        star(d, px - pr * 0.35, py - pr * 0.4, pr * 1.0)
    # upper lash line (thick), half-lid
    top = cy - ry * k
    if lid > 0:
        d.chord([box[0] - LW, top - LW - ry * 0.2, box[2] + LW, top + ry * 2 * lid * k], 180, 360, fill=(0, 0, 0, 0))
        d.rectangle([box[0] - LW, top - LW * 2, box[2] + LW, top + ry * 2 * lid * k - ry * 0.25], fill=(0, 0, 0, 0))
        d.line([box[0], top + ry * 2 * lid * k - ry * 0.2, box[2], top + ry * 2 * lid * k - ry * 0.2], fill=K,
               width=int(LW * 1.5))
    else:
        d.arc(box, 195, 345, fill=K, width=int(LW * 1.6))
    # lash flick at the outer corner
    ox = cx - sx * rx * k
    d.line([ox + sx * rx * 0.15, cy - ry * 0.55, ox - sx * rx * 0.25, cy - ry * 0.85], fill=K, width=int(LW * 1.1))


def brows(d, ang=0.0, up=0.0, thick=1.0):
    """ang > 0 angry (inner ends down), ang < 0 worried (inner ends up)."""
    for cx in (L, R):
        sx = 1 if cx < S / 2 else -1
        w = S * 0.1
        y = Y - S * 0.25 - up * S * 0.045
        inner = (cx + sx * w, y + ang * S * 0.055)
        outer = (cx - sx * w, y - ang * S * 0.015)
        d.line([outer, inner], fill=K, width=int(LW * 1.45 * thick))


def mouth(d, kind, cx=S / 2, cy=S * 0.76):
    _mouth(d, kind, cx, cy)


def _mouth(d, kind, cx, cy, S=S * 1.3):
    if kind == "line":
        d.line([cx - S * 0.06, cy, cx + S * 0.06, cy], fill=K, width=LW)
    elif kind == "smile":
        d.arc([cx - S * 0.12, cy - S * 0.1, cx + S * 0.12, cy + S * 0.05], 25, 155, fill=K, width=LW)
    elif kind in ("grin", "laugh"):
        h = 0.11 if kind == "grin" else 0.16
        d.chord([cx - S * 0.15, cy - S * 0.05 - S * h, cx + S * 0.15, cy - S * 0.05 + S * h], 0, 180, fill=MOUTH,
                outline=K, width=LW)
        d.chord([cx - S * 0.135, cy - S * 0.05 - S * 0.02, cx + S * 0.135, cy - S * 0.05 + S * 0.05], 0, 180, fill=W)
        d.chord([cx - S * 0.08, cy - S * 0.05 + S * h * 0.3, cx + S * 0.08, cy - S * 0.05 + S * h * 1.05], 180, 360,
                fill=TONGUE)
    elif kind == "o":
        d.ellipse([cx - S * 0.04, cy - S * 0.03, cx + S * 0.04, cy + S * 0.06], fill=MOUTH, outline=K, width=LW)
    elif kind == "yell":
        d.ellipse([cx - S * 0.11, cy - S * 0.07, cx + S * 0.11, cy + S * 0.13], fill=MOUTH, outline=K, width=LW)
        d.chord([cx - S * 0.1, cy - S * 0.07, cx + S * 0.1, cy - S * 0.0], 180, 360, fill=W)
        d.chord([cx - S * 0.065, cy + S * 0.04, cx + S * 0.065, cy + S * 0.13], 180, 360, fill=TONGUE)
    elif kind == "frown":
        d.arc([cx - S * 0.09, cy, cx + S * 0.09, cy + S * 0.1], 205, 335, fill=K, width=LW)
    elif kind == "wobble":
        pts = [(cx - S * 0.11 + i * S * 0.0367, cy + (S * 0.018 if i % 2 else -S * 0.012)) for i in range(7)]
        d.line(pts, fill=K, width=LW, joint="curve")
    elif kind == "smirk":
        d.arc([cx - S * 0.13, cy - S * 0.1, cx + S * 0.09, cy + S * 0.04], 20, 115, fill=K, width=LW)
        d.line([cx - S * 0.11, cy - S * 0.015, cx - S * 0.14, cy - S * 0.04], fill=K, width=LW)
    elif kind == "teeth":
        d.rounded_rectangle([cx - S * 0.12, cy - S * 0.04, cx + S * 0.12, cy + S * 0.05], radius=int(S * 0.03),
                            fill=W, outline=K, width=LW)
        d.line([cx - S * 0.12, cy + S * 0.005, cx + S * 0.12, cy + S * 0.005], fill=K, width=LW // 2)
        for i in range(1, 4):
            x = cx - S * 0.12 + i * S * 0.06
            d.line([x, cy - S * 0.04, x, cy + S * 0.05], fill=K, width=LW // 3)
    elif kind == "tongue":
        d.arc([cx - S * 0.11, cy - S * 0.08, cx + S * 0.11, cy + S * 0.04], 25, 155, fill=K, width=LW)
        d.chord([cx + S * 0.0, cy - S * 0.0, cx + S * 0.08, cy + S * 0.09], 0, 180, fill=TONGUE, outline=K, width=LW // 2)


def face(expr, iris):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    E = {  # eye kind, look, lid, brow ang, brow up, mouth
        "neutral": ("open", (0, 0), 0, 0, 0, "smile"), "smile": ("open", (0, 0), 0, -0.1, 0.2, "smile"),
        "grin": ("open", (0, 0), 0, -0.1, 0.3, "grin"), "laugh": ("happy", (0, 0), 0, -0.2, 0.4, "laugh"),
        "shocked": ("small", (0, 0), 0, -0.2, 1.1, "o"), "scared": ("small", (0, 0.3), 0, -0.8, 0.9, "wobble"),
        "angry": ("open", (0, 0.1), 0.25, 1.0, -0.4, "teeth"), "sad": ("open", (0, 0.4), 0.18, -0.8, 0.4, "frown"),
        "cry": ("open", (0, 0.4), 0.1, -0.9, 0.5, "wobble"), "smirk": ("open", (0.4, 0), 0.38, 0.4, 0, "smirk"),
        "squint": ("squeeze", (0, 0), 0, 0.3, 0, "teeth"), "determined": ("open", (0, 0), 0.32, 0.9, -0.3, "line"),
        "blink": ("closed", (0, 0), 0, 0, 0, "smile"), "yell": ("squeeze", (0, 0), 0, 1.0, -0.3, "yell"),
        "power": ("power", (0, 0), 0.4, 0.8, -0.2, "smirk"), "dizzy": ("x", (0, 0), 0, 0, 0.3, "wobble"),
        "tongue": ("open", (0.3, -0.2), 0, -0.2, 0.3, "tongue"), "wink": ("open", (0, 0), 0, 0.2, 0.2, "grin"),
        "deadpan": ("bean", (0, 0), 0, 0, 0, "line"), "worried": ("open", (0, 0.2), 0, -0.9, 0.6, "wobble")}
    kind, look, lid, ang, up, mk = E[expr]
    for i, cx in enumerate((L, R)):
        k = kind
        if expr == "wink" and i == 1:
            k = "happy"
        eye(d, cx, Y, iris, k, look, lid)
    brows(d, ang, up)
    mouth(d, mk)
    if expr in ("cry", "sad"):
        for cx in (L, R):
            n = 3 if expr == "cry" else 1
            for j in range(n):
                y0 = Y + S * 0.13 + j * S * 0.07
                d.ellipse([cx - S * 0.025, y0, cx + S * 0.025, y0 + S * 0.055], fill=TEAR)
                d.polygon([(cx - S * 0.021, y0 + S * 0.015), (cx, y0 - S * 0.02), (cx + S * 0.021, y0 + S * 0.015)],
                          fill=TEAR)
    if expr in ("scared", "worried"):
        x, y = R + S * 0.17, Y - S * 0.12
        d.ellipse([x - S * 0.03, y, x + S * 0.03, y + S * 0.07], fill=TEAR)
        d.polygon([(x - S * 0.026, y + S * 0.02), (x, y - S * 0.035), (x + S * 0.026, y + S * 0.02)], fill=TEAR)
    if expr == "angry":
        x, y = R + S * 0.17, Y - S * 0.25
        for a in (0, 90, 180, 270):
            ra = math.radians(a + 45)
            d.arc([x - S * 0.05 + math.cos(ra) * S * 0.035, y - S * 0.05 + math.sin(ra) * S * 0.035,
                   x + S * 0.05 + math.cos(ra) * S * 0.035, y + S * 0.05 + math.sin(ra) * S * 0.035],
                  a + 135, a + 225, fill=(230, 40, 50, 255), width=LW)
    if expr in ("laugh", "grin", "smile", "squint", "wink", "tongue", "power", "neutral"):
        for cx in (L, R):
            d.ellipse([cx - S * 0.075, S * 0.62, cx + S * 0.075, S * 0.665], fill=(255, 120, 135, 130))
    if expr == "power":
        star(d, L - S * 0.16, Y - S * 0.2, S * 0.05)
        star(d, R + S * 0.17, Y - S * 0.17, S * 0.035)
    return img


def main():
    for iris in IRIS:
        out = OUT / f"decal_{iris}"
        out.mkdir(parents=True, exist_ok=True)
        for e in EXPRS:
            face(e, iris).resize((512, 512), Image.LANCZOS).save(out / f"{e}.png")
    sheet = Image.new("RGBA", (10 * 200, 2 * 200), (235, 205, 170, 255))
    for i, e in enumerate(EXPRS):
        im = face(e, "cyan").resize((200, 200), Image.LANCZOS)
        sheet.alpha_composite(im, ((i % 10) * 200, (i // 10) * 200))
    sheet.save(OUT / "decal_sheet.png")
    print("faces ->", OUT)


if __name__ == "__main__":
    main()
