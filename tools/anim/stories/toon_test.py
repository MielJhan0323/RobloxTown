"""toon-test: model turntable for our own Blender-built characters (pack 'toon')."""
import math
import os

os.environ.setdefault("ITT_FACES", "ref")
import bpy
from mathutils import Vector

import kit
import props
import rblx
from cast import place
from rblx import kf
from stories.shadow_ahead import allow
from stories.zero_1 import bright

V = Vector
R = math.radians
NAMES = ["Milo", "Kai", "Rio", "Pip", "Juno", "Dev", "Wren", "Dad"]


def stage():
    S = rblx.Stage("toon", "day", sets=())
    S.allow_close = set()
    bright(S)
    return S


def lineup(k, F, names, expr="smile", dist=14.0, lens=50, z=3.4):
    S = stage()
    x0, y0 = 0.0, -3400.0
    props.box((60, 30, 0.2), (x0, y0, -0.1), props.tex("plank", (0.62, 0.45, 0.3), 1.0), 0)
    props.box((60, 0.4, 20), (x0, y0 + 6, 10), props.tex("plaster", (0.86, 0.78, 0.66)), 0)
    gap = 4.2
    for i, n in enumerate(names):
        c = place(S, n, (x0 + (i - (len(names) - 1) / 2) * gap, y0), 0, expr)
    allow(S, *[c.name for c in S.chars.values()])
    S.cam_at(V((x0, y0 - dist, z)), V((x0, y0, z)), lens=lens, fstop=4.0, allow_close=True)
    return S


def s01(k, F):
    return lineup(k, F, NAMES[:4], "smile", 13, 45, 3.3)


def s02(k, F):
    return lineup(k, F, NAMES[4:], "smile", 13, 45, 3.3)


def s03(k, F):                     # head close-up, 3/4
    S = lineup(k, F, ["Milo"], "sad", 6, 60, 5.0)
    c = list(S.chars.values())[0]
    S.cam_at(c.world((-1.6, 6.0, 5.3)), c.world((0, 0, 4.9)), lens=60, fstop=2.4, allow_close=True)
    return S


SHOTS = {1: s01, 2: s02, 3: s03}
