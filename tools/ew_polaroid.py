"""Ellie's Wedding: put the posing frame into the green polaroids of the Studio recording.
python tools/ew_polaroid.py  -> output/cache/ellies-wedding/polaroid_<start>.mp4 (same size/fps as the recording)"""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
POSE_REC = "/mnt/user-data/uploads/111d8309-ec6e-473c-b110-af3c74206b9c/Screen Recording 2027-01-01 at 2.55.06 PM.mov"  # first take: both posing
REC = "/mnt/user-data/uploads/377896ee-dfef-466b-93c8-246843b74ea1/Screen Recording 2027-01-01 at 7.18.30 PM.mov"    # re-shoot
W, H, FPS = 798, 1384, 60
POSE_T, POSE_BOX = 35.8, (40, 380, 740, 1080)      # the POV photo pose, cropped square around both of them
SEGS = [(68.9, 70.9), (305.8, 308.2)]              # recording ranges that show a green polaroid
OUT = ROOT / "output" / "cache" / "ellies-wedding"


def frames(t0, dur, src=REC):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", src, "-an", "-r", str(FPS),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def green_mask(f):
    f = f.astype(np.int16)
    d = f[..., 1] - np.maximum(f[..., 0], f[..., 2])
    return np.clip((d - 18) / 50.0, 0, 1)          # soft: pale green (fading to white) gives a faint mask


def composite(f, pose):
    m = green_mask(f)
    ys, xs = np.where(m > 0.5)
    if len(xs) < 400:
        return f
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    p = np.asarray(pose.resize((x1 - x0, y1 - y0), Image.LANCZOS), np.float32)
    out = f.astype(np.float32)
    mm = m[y0:y1, x0:x1, None]
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - mm) + p * mm
    return out.astype(np.uint8)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pose = Image.fromarray(frames(POSE_T, 0.02, POSE_REC)[0]).crop(POSE_BOX)
    for a, b in SEGS:
        fs = frames(a, b - a)
        dst = OUT / f"polaroid_{a:.1f}.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
        for f in fs:
            p.stdin.write(composite(f, pose).tobytes())
        p.stdin.close(); p.wait()
        g = composite(fs[len(fs) // 2], pose)
        assert green_mask(g).mean() < green_mask(fs[len(fs) // 2]).mean() * 0.2, "green not replaced"   # self-check
        print(dst, len(fs), "frames")


if __name__ == "__main__":
    main()
