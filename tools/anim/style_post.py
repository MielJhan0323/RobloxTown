"""Post for the fast-cut anime-Roblox style: per-shot grade, manga frames, impact flash/shake, comic captions.

python tools/anim/style_post.py spec.json out.mp4
spec = {"fps": 30, "size": [540, 960], "shots": [
  {"src": "shot_1.mp4", "grade": "vivid|gray|manga", "words": ["THEY", "CALL", "ME"],
   "flash": [frame, ...], "shake": [[f0, f1, px], ...]}, ...]}
Captions: Bangers (OFL, tools/fonts), white with a thick black outline, one word at a time, centre-low, pop-in.
"""
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
FONT = ROOT / "tools" / "fonts" / "Bangers-Regular.ttf"


def frames(src, w, h, fps):
    cmd = ["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 3)
    a = np.frombuffer(raw, np.uint8)[: n * w * h * 3].reshape(n, h, w, 3)
    return [Image.fromarray(x) for x in a]


def vivid(im):
    im = ImageEnhance.Color(im).enhance(1.6)
    im = ImageEnhance.Contrast(im).enhance(1.1)
    return ImageEnhance.Brightness(im).enhance(1.04)


def gray(im):
    g = ImageOps.grayscale(im)
    g = ImageEnhance.Contrast(g).enhance(1.25)
    return g.convert("RGB")


def manga(im, i, rng):
    w, h = im.size
    g = np.asarray(ImageOps.grayscale(im), np.float32)
    ink = (g < 170).astype(np.uint8) * 255                       # character -> solid ink
    edge = np.asarray(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.FIND_EDGES), np.float32)
    out = np.full((h, w), 255, np.uint8)
    out[ink > 0] = 0
    out[(edge > 40) & (g >= 170)] = 0
    # keep the bright eye/face highlights inside the ink
    out[(g > 235) & (ink == 0)] = 255
    o = Image.fromarray(out).convert("RGB")
    d = ImageDraw.Draw(o)
    cx, cy = w * 0.5, h * 0.45
    r = random.Random(i * 7 + 3)
    for k in range(90):                                          # radial speed lines, re-drawn every frame
        a = r.uniform(0, 2 * math.pi)
        r0 = r.uniform(0.32, 0.5) * h
        r1 = h * 1.2
        wdt = r.uniform(1.5, 7)
        p0 = (cx + math.cos(a) * r0, cy + math.sin(a) * r0)
        p1 = (cx + math.cos(a) * r1, cy + math.sin(a) * r1)
        n = (-math.sin(a) * wdt, math.cos(a) * wdt)
        d.polygon([p0, (p1[0] + n[0], p1[1] + n[1]), (p1[0] - n[0], p1[1] - n[1])], fill=(0, 0, 0))
    return o


def shake(im, px, rng):
    dx, dy = rng.randint(-px, px), rng.randint(-px, px)
    w, h = im.size
    big = im.resize((w + 2 * px, h + 2 * px))
    return big.crop((px + dx, px + dy, px + dx + w, px + dy + h))


def caption(im, word, age):
    w, h = im.size
    size = int(w * 0.135)
    pop = 1.0 + 0.3 * max(0, 3 - age) / 3
    f = ImageFont.truetype(str(FONT), int(size * pop))
    d = ImageDraw.Draw(im)
    x, y = w / 2, h * 0.6
    d.text((x + 4, y + 6), word, font=f, anchor="mm", fill=(0, 0, 0), stroke_width=int(size * 0.1),
           stroke_fill=(0, 0, 0))
    d.text((x, y), word, font=f, anchor="mm", fill=(255, 255, 255), stroke_width=int(size * 0.09),
           stroke_fill=(10, 10, 10))
    return im


def main(spec_path, out):
    spec = json.loads(Path(spec_path).read_text())
    fps = spec.get("fps", 30)
    w, h = spec.get("size", [540, 960])
    base = Path(spec_path).parent
    tmp = base / "_post_frames"
    tmp.mkdir(exist_ok=True)
    for p in tmp.glob("*.png"):
        p.unlink()
    rng = random.Random(1)
    k = 0
    for shot in spec["shots"]:
        fr = frames(base / shot["src"], w, h, fps)
        words = shot.get("words", [])
        per = max(1, len(fr) // max(1, len(words))) if words else 0
        flashes = set(shot.get("flash", []))
        for i, im in enumerate(fr):
            g = shot.get("grade", "vivid")
            im = vivid(im) if g == "vivid" else gray(im) if g == "gray" else manga(im, i, rng) if g == "manga" else im
            for f0, f1, px in shot.get("shake", []):
                if f0 <= i <= f1:
                    im = shake(im, px, rng)
            if i in flashes or (i - 1) in flashes:
                im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), 0.85 if i in flashes else 0.4)
            if words:
                wi = min(len(words) - 1, i // per)
                im = caption(im, words[wi], i - wi * per)
            im.save(tmp / f"{k:05d}.png")
            k += 1
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(tmp / "%05d.png"),
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(out)], check=True)
    print("->", out, k, "frames")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
