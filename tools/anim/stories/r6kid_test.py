"""R6Kid (traced R6 base + our designs) on the town5 street, soft overcast light."""
import math

import bpy

import rbx2
import town5
from r6kid import R6Kid
from stories.r6_test import cam

R = math.radians


def cast():
    milo = R6Kid("milo", skin=(1.0, 0.86, 0.72), hair=(0.95, 0.72, 0.3), top=(0.98, 0.55, 0.15),
                 pants=(0.2, 0.3, 0.62), iris="green", hair_style="spiky", seed=2,
                 exprs=("smile", "happy", "laugh", "shocked", "neutral", "blink"))
    kai = R6Kid("kai", skin=(1.0, 0.86, 0.74), hair=(0.12, 0.12, 0.16), top=(0.25, 0.25, 0.42),
                pants=(0.22, 0.22, 0.36), shoes=(0.12, 0.12, 0.14), sole=(0.9, 0.9, 0.9), iris="brown",
                hair_style="bowl", top_kind="suit", tie=(0.85, 0.15, 0.2), seed=4,
                exprs=("shocked", "neutral", "smile", "blink"))
    return milo, kai


def s01(k, F):
    town5.overcast()
    town5.street()
    town5.birds(F)
    milo, kai = cast()
    milo.walk(1, F, (1.5, 26, 0.3), (1.5, 14, 0.3))
    kai.walk(1, F, (-2.5, 29, 0.3), (-2.5, 17, 0.3), cadence=16)
    milo.set_face(1, "smile"); milo.blinks(1, F)
    kai.set_face(1, "shocked")
    extra = []
    looks = [dict(top=(0.4, 0.75, 0.7), hair=(0.4, 0.25, 0.15), hair_style="long", iris="blue"),
             dict(top=(0.95, 0.85, 0.3), hair=(0.15, 0.12, 0.1), hair_style="curly", iris="brown"),
             dict(top=(0.6, 0.4, 0.8), hair=(0.85, 0.6, 0.3), hair_style="bowl", iris="amber"),
             dict(top=(0.85, 0.3, 0.3), hair=(0.2, 0.15, 0.12), hair_style="spiky", iris="grey")]
    for i, lk in enumerate(looks):
        sx = -1 if i % 2 else 1
        x = sx * (town5.ROAD / 2 + 3)
        y0 = 30 + i * 9
        p = R6Kid(f"bg{i}", exprs=("neutral", "smile", "blink"), seed=10 + i, **lk)
        d = -1 if i % 3 else 1
        p.walk(1, F, (x, y0, 0.55), (x, y0 + d * 0.09 * F, 0.55), cadence=16)
        p.blinks(1, F)
    tgt = rbx2.piv((1.5, 15, 4.5), name="t")
    c, t = cam((0.6, 4.0, 4.4), (0.0, 22, 5.0), lens=34, fstop=4.0, focus=tgt)
    c.keyframe_insert("location", frame=1)
    c.location = (0.5, 5.5, 4.3); c.keyframe_insert("location", frame=F)
    return None


SHOTS = {1: s01}
