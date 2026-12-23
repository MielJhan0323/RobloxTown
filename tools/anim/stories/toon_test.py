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
import looks

V = Vector
R = math.radians
NAMES = ["Milo", "Kai", "Rio", "Pip", "Juno", "Dev", "Wren", "Dad"]


def stage():
    S = rblx.Stage("toon", "day", sets=())
    S.allow_close = set()
    bright(S)
    for o in bpy.data.objects:                       # key light from front-left, high: faces get form + shadow side
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.rotation_euler = (R(52), 0, R(-38))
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


def s04(k, F):                     # reference group shot: 4 kids in a row, brick wall behind, slightly low camera
    S = stage()
    x0, y0 = 0.0, -3400.0
    props.box((60, 30, 0.2), (x0, y0, -0.1), props.tex("asphalt", (0.35, 0.35, 0.37), 1.0), 0)
    props.box((60, 0.6, 20), (x0, y0 + 7, 10), props.tex("brick", (0.72, 0.33, 0.22), 1.0), 0)
    for i, n in enumerate(["Rio", "Milo", "Kai", "Juno"]):
        place(S, n, (x0 + (i - 1.5) * 3.6, y0 + (0.6 if i % 2 else 0)), 0, "smile")
    allow(S, *[c.name for c in S.chars.values()])
    S.cam_at(V((x0, y0 - 10.5, 2.6)), V((x0, y0, 3.7)), lens=40, fstop=3.2, allow_close=True)
    return S


def s05(k, F):                     # head close-up like the reference living-room shot
    S = stage()
    x0, y0 = 0.0, -3400.0
    props.box((60, 30, 0.2), (x0, y0, -0.1), props.tex("plank", (0.55, 0.38, 0.25), 1.0), 0)
    props.box((60, 0.6, 20), (x0, y0 + 6, 10), props.tex("plaster", (0.62, 0.52, 0.4)), 0)
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.energy *= 0.35
    lamp = bpy.data.lights.new("lampkey", "AREA")
    lamp.energy, lamp.size, lamp.color = 480, 2.5, (1.0, 0.78, 0.55)
    lo = bpy.data.objects.new("lampkey", lamp)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = (x0 - 4, y0 - 3.5, 6.5)
    lo.rotation_euler = (R(60), 0, R(-50))
    c = place(S, "Milo", (x0, y0), 0, os.environ.get("TT_EXPR", "crying"))
    allow(S, c.name)
    sh = c.meta["shoulder"]
    S.cam_at(c.world((-1.3, 5.2, sh + 0.9)), c.world((-0.2, 0, sh + 0.55)), lens=55, fstop=2.4, allow_close=True)
    return S


def s06(k, F):                     # full body, aura reference framing: moody blue night, warm key, rim light
    S = stage()
    x0, y0 = 0.0, -3400.0
    props.box((60, 30, 0.2), (x0, y0, -0.1), props.tex("cobble", (0.32, 0.3, 0.36), 1.0) if hasattr(props, "tex") else None, 0)
    props.box((60, 0.6, 20), (x0, y0 + 9, 10), kit.mat("nightwall", (0.04, 0.05, 0.14), emit=0.25), 0)
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.energy *= 0.45
            o.data.color = (0.75, 0.8, 1.0)
    for loc, col, en in (((x0 - 5, y0 - 4, 6), (1.0, 0.8, 0.6), 700), ((x0 + 4, y0 + 4, 5), (0.45, 0.5, 1.0), 900)):
        L = bpy.data.lights.new("k", "AREA")
        L.energy, L.size, L.color = en, 3, col
        lo = bpy.data.objects.new("k", L)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = (V(loc) - V((x0, y0, 3))).to_track_quat("Z", "Y").to_euler()
    a = place(S, "Milo", (x0 - 1.6, y0), 0, os.environ.get("TT_EXPR", "smile"))
    b = place(S, "Dev", (x0 + 1.8, y0 + 0.3), 0, "smile")
    allow(S, a.name, b.name)
    S.cam_at(V((x0 - 0.5, y0 - 10, 3.4)), V((x0, y0, 3.2)), lens=45, fstop=3.0, allow_close=True)
    return S


def bare_stage():
    S = rblx.Stage("toon", "day", sets=())
    S.allow_close = set()
    return S


def s07(k, F):                     # Mode B line-up: plain navy wall, white floor, full body, camera at chest height
    S = bare_stage()
    x0, y0 = 0.0, -3400.0
    props.box((60, 30, 0.2), (x0, y0, -0.1), kit.mat("whitefloor", (0.8, 0.8, 0.82), rough=0.9), 0)
    props.box((60, 0.6, 30), (x0, y0 + 6, 12), kit.mat("navywall", looks.hx("203975"), rough=0.9), 0)
    names = ["Milo", "Kai", "Rio", "Juno", "Dev"]
    for i, n in enumerate(names):
        place(S, n, (x0 + (i - 2) * 4.3, y0), 0, "smile")
    allow(S, *[c.name for c in S.chars.values()])
    S.cam_at(V((x0, y0 - 27, 3.0)), V((x0, y0, 2.9)), lens=55, fstop=8.0, allow_close=True)
    looks.mode_b(S, (x0, y0, 3.0))
    return S


def s08(k, F):                     # Mode A close-up: head fills most of the frame, warm/cool split, rim, neon
    S = bare_stage()
    x0, y0 = 0.0, -3400.0
    props.box((80, 60, 0.2), (x0, y0, -0.1), kit.mat("cobbleA", (0.05, 0.05, 0.08), rough=0.7), 0)
    c = place(S, os.environ.get("TT_WHO", "Milo"), (x0, y0), 0, os.environ.get("TT_EXPR", "smirk"))
    allow(S, c.name)
    c.look(1, 8, -6)
    sh = c.meta["shoulder"] * c.root.scale.z
    head = c.world((0, 0, sh + 0.75))
    S.cam_at(c.world((-0.9, 6.5, sh + 0.85)), head, lens=70, fstop=2.0, allow_close=True)
    looks.mode_a(S, head, side=-1, dist=5.5, key=650)
    return S


SHOTS = {1: s01, 2: s02, 3: s03, 4: s04, 5: s05, 6: s06, 7: s07, 8: s08}
