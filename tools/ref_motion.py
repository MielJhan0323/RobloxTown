"""Per-shot motion/lighting map of a video: camera pan/tilt/zoom (global flow), subject motion (residual flow),
brightness, warmth, saturation, contrast. usage: motion.py video cuts.txt|auto out.csv"""
import sys, csv, subprocess
import numpy as np, cv2
vid, cutsf, out = sys.argv[1:4]
cap = cv2.VideoCapture(vid)
fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); dur = n / fps
frames = []
step = 3                                    # 10 samples / s
i = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    if i % step == 0:
        frames.append((i / fps, cv2.resize(fr, (216, 384))))
    i += 1
if cutsf == "auto":
    cuts = []
    prev = None
    for t, f in frames:
        h = cv2.calcHist([cv2.cvtColor(f, cv2.COLOR_BGR2HSV)], [0, 1], None, [16, 16], [0, 180, 0, 256])
        h = cv2.normalize(h, h).flatten()
        if prev is not None and cv2.compareHist(prev, h, cv2.HISTCMP_BHATTACHARYYA) > 0.45:
            cuts.append(t)
        prev = h
else:
    cuts = [float(x) for x in open(cutsf).read().split()]
bounds = [0.0] + cuts + [dur]
yy, xx = np.mgrid[0:384, 0:216]
cx, cy = 108, 192
rx, ry = (xx - cx).astype(np.float32), (yy - cy).astype(np.float32)
rn = np.sqrt(rx ** 2 + ry ** 2) + 1e-3
rows = []
for si in range(len(bounds) - 1):
    a, b = bounds[si], bounds[si + 1]
    fs = [f for t, f in frames if a + 0.05 <= t < b - 0.05]
    pan = tilt = zoom = subj = 0.0
    k = 0
    for f0, f1 in zip(fs, fs[1:]):
        g0, g1 = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY), cv2.cvtColor(f1, cv2.COLOR_BGR2GRAY)
        fl = cv2.calcOpticalFlowFarneback(g0, g1, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mx, my = np.median(fl[..., 0]), np.median(fl[..., 1])
        z = np.median((fl[..., 0] * rx + fl[..., 1] * ry) / rn)
        res = np.sqrt((fl[..., 0] - mx) ** 2 + (fl[..., 1] - my) ** 2)
        pan += abs(mx); tilt += abs(my); zoom += z; subj += float(np.percentile(res, 90)); k += 1
    k = max(k, 1)
    mid = fs[len(fs) // 2] if fs else frames[0][1]
    hsv = cv2.cvtColor(mid, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(mid, cv2.COLOR_BGR2LAB)
    bgr = mid.reshape(-1, 3).astype(float)
    rows.append(dict(shot=si + 1, start=round(a, 2), dur=round(b - a, 2),
                     pan=round(pan / k, 2), tilt=round(tilt / k, 2), zoom=round(zoom / k, 2), subj=round(subj / k, 2),
                     bright=round(float(lab[..., 0].mean()) / 2.55, 1),
                     contrast=round(float(lab[..., 0].std()) / 2.55, 1),
                     warm=round(float(bgr[:, 2].mean() - bgr[:, 0].mean()), 1),
                     sat=round(float(hsv[..., 1].mean()) / 2.55, 1)))
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, rows[0].keys()); w.writeheader(); w.writerows(rows)
A = lambda key: np.array([r[key] for r in rows], float)
print(f"{vid}: {len(rows)} shots, median {np.median(A('dur')):.2f}s, mean {A('dur').mean():.2f}s")
for key in ("pan", "tilt", "zoom", "subj", "bright", "contrast", "warm", "sat"):
    v = A(key); print(f"  {key:8s} median {np.median(v):6.2f}  p25 {np.percentile(v,25):6.2f}  p75 {np.percentile(v,75):6.2f}")
cam_moving = np.mean((A('pan') + A('tilt') + np.abs(A('zoom'))) > 0.6)
print(f"  shots with clear camera move: {cam_moving*100:.0f}%")
