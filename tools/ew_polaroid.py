"""Ellie's Wedding: fill the green polaroids in the Studio recording with real moments from the footage.
Each green square is filled on its own (the bedroom wall has 8). On a still camera the box is locked for the whole
segment, so the picture never jumps; the soft green mask still lets confetti/hands pass in front.
python tools/ew_polaroid.py  -> output/cache/ellies-wedding/polaroid_<start>.mp4 (same size/fps as the recording)"""
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
POSE_REC = "/mnt/user-data/uploads/111d8309-ec6e-473c-b110-af3c74206b9c/Screen Recording 2027-01-01 at 2.55.06 PM.mov"  # first take: both posing
REC = "/mnt/user-data/uploads/377896ee-dfef-466b-93c8-246843b74ea1/Screen Recording 2027-01-01 at 7.18.30 PM.mov"    # re-shoot
W, H, FPS = 798, 1384, 60
POSE = (POSE_REC, 35.8, (40, 380, 740, 1080))      # the POV photo pose, cropped square around both of them
WALL = [(REC, t) for t in (14.0, 22.0, 34.0, 44.5, 49.0, 52.0, 62.5, 72.5)]   # summer moments for the bedroom wall
# (start, end, static camera?, pictures) - end 307.5 stops before the fade to white
SEGS = [(68.9, 70.9, False, "pose"), (94.8, 98.4, False, "wall"), (305.8, 307.5, True, "pose")]
OUT = ROOT / "output" / "cache" / "ellies-wedding"
MIN_AREA = 300


def frames(t0, dur, src=REC):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", src, "-an", "-r", str(FPS),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def green_mask(f):
    f = f.astype(np.int16)
    d = f[..., 1] - np.maximum(f[..., 0], f[..., 2])
    return np.clip((d - 18) / 50.0, 0, 1)


def boxes(m):
    lab, n = ndimage.label(ndimage.binary_closing(m > 0.5, np.ones((25, 25))))   # join squares split by the string lights
    out = []
    for sl in ndimage.find_objects(lab):
        y, x = sl
        if (y.stop - y.start) * (x.stop - x.start) >= MIN_AREA:
            out.append((x.start, y.start, x.stop, y.stop))
    return sorted(out, key=lambda b: (b[1] // 60, b[0]))     # rows top to bottom, then left to right


def square(src, t, box=None):
    im = Image.fromarray(frames(t, 0.02, src)[0])
    if box:
        return im.crop(box)
    s = min(im.size) - 60
    cx, cy = im.size[0] // 2, im.size[1] // 2
    return im.crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2))


def composite(f, bxs, pics):
    m = green_mask(f)
    out = f.astype(np.float32)
    for k, (x0, y0, x1, y1) in enumerate(bxs):
        p = np.asarray(pics[k % len(pics)].resize((x1 - x0, y1 - y0), Image.LANCZOS), np.float32)
        mm = m[y0:y1, x0:x1, None]
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - mm) + p * mm
    return out.astype(np.uint8)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pose = [square(POSE[0], POSE[1], POSE[2])]
    wall = [square(s, t) for s, t in WALL]
    for a, b, static, kind in SEGS:
        fs = frames(a, b - a)
        pics = pose if kind == "pose" else wall
        # locked boxes from the frame with the most green, grown 2 px to hide the green edge
        ref = max(range(len(fs)), key=lambda i: green_mask(fs[i]).sum())
        lock = [(max(0, x0 - 2), max(0, y0 - 2), min(W, x1 + 2), min(H, y1 + 2)) for x0, y0, x1, y1 in boxes(green_mask(fs[ref]))]
        dst = OUT / f"polaroid_{a:.1f}.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
        prev = None
        for f in fs:
            bx = lock if static else boxes(green_mask(f))
            if not static and prev and len(prev) == len(bx):        # smooth the moving boxes so pictures don't shake
                bx = [tuple(int(round(0.6 * q + 0.4 * o)) for q, o in zip(b, pb)) for b, pb in zip(bx, prev)]
            prev = bx
            p.stdin.write(composite(f, bx, pics).tobytes())
        p.stdin.close(); p.wait()
        g = composite(fs[ref], lock if static else boxes(green_mask(fs[ref])), pics)
        assert green_mask(g).mean() < green_mask(fs[ref]).mean() * 0.2, "green not replaced"   # self-check
        print(dst, len(fs), "frames,", len(lock), "photos")


if __name__ == "__main__":
    main()
