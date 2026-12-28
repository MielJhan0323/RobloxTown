"""ZERO Ep 1 remake in the reference style: R6Kid cast (traced R6 base + our designs), big cartoon decal faces,
dressed sets, lively acting, and ~1 s in-shot camera cuts (alternating sizes). Shot numbers and lengths follow
edits/zero-1.json (the voice timing). Render: render_shot.py -- zero-r6 <n> <frames> <out> ...
"""
import math
import random

import bpy
from mathutils import Vector

import rbx2
import town4
import town5
from town4 import m, box, cyl, ball
from r6kid import R6Kid
from rbx2 import piv, attach
from stories.r6_test import cam

R = math.radians
rbx2.FACES = rbx2.ROOT / "output" / "models" / "r6" / "faces"
EXPRS = ("neutral", "smile", "grin", "laugh", "shocked", "scared", "angry", "sad", "cry", "smirk", "squint",
         "determined", "blink", "yell", "power")


# ------------------------------------------------------------------ camera
HEAD_DROP = 0.38      # heads are now true R6 size (smaller, lower): close-up framing drops to match


def _hd(loc, tgt, lens):
    loc, tgt = Vector(loc), Vector(tgt)
    if lens >= 34 and 3.6 < tgt.z < 7.5:
        loc.z -= HEAD_DROP
        tgt.z -= HEAD_DROP
        loc = tgt + (loc - tgt) * 0.88          # a touch closer: the head is smaller now
    return loc, tgt


def cuts(keys, fstop=4.0):
    """keys = [(frame, cam_loc, target, lens), ...]: hard cuts between angles (constant interpolation),
    each angle drifting slightly toward the next key's start so it is never dead still."""
    keys = [(f, *_hd(l, t_, ln), ln) for f, l, t_, ln in keys]
    f0, loc, tgt, lens = keys[0]
    c, t = cam(loc, tgt, lens=lens, fstop=fstop)
    for i, (f, loc, tgt, lens) in enumerate(keys):
        nxt = keys[i + 1][0] - 1 if i + 1 < len(keys) else None
        c.location = loc; t.location = tgt; c.data.lens = lens
        c.keyframe_insert("location", frame=f); t.keyframe_insert("location", frame=f)
        c.data.keyframe_insert("lens", frame=f)
        if nxt:
            push = (Vector(tgt) - Vector(loc)).normalized() * 0.6
            c.location = Vector(loc) + push
            c.keyframe_insert("location", frame=nxt)
    for ob in (c, t, c.data):
        ad = ob.animation_data
        if not ad or not ad.action:
            continue
        for fc in ad.action.fcurves:
            pts = fc.keyframe_points
            for k in pts:
                k.interpolation = "LINEAR"
            # a cut: hold-jump between the drift end of one angle and the next angle
            for i in range(len(pts) - 1):
                if pts[i + 1].co.x - pts[i].co.x <= 1.01:
                    pts[i].interpolation = "CONSTANT"
    return c, t


def push(loc0, loc1, tgt, lens, F, fstop=4.0):
    loc0, _ = _hd(loc0, tgt, lens)
    loc1, tgt = _hd(loc1, tgt, lens)
    c, t = cam(loc0, tgt, lens=lens, fstop=fstop)
    c.keyframe_insert("location", frame=1)
    c.location = loc1
    c.keyframe_insert("location", frame=F)
    return c, t


# ------------------------------------------------------------------ cast
def kai(loc=(0, 0, 0), yaw=0):
    k = R6Kid("kai", top=(0.08, 0.08, 0.11), pants=(0.08, 0.08, 0.1), hair=(0.9, 0.92, 0.98), hair_style="cap_spiky",
              iris="decal_cyan", neon=(0.3, 0.9, 1.0), shoes=(0.95, 0.95, 0.97), seed=3,
              coat=(0.1, 0.1, 0.13), coat_trim=(0.25, 0.85, 1.0), exprs=EXPRS)
    k.place(1, loc, yaw)
    return k


def milo(loc=(0, 0, 0), yaw=0):
    k = R6Kid("milo", top=(0.5, 0.64, 0.35), pants=(0.38, 0.26, 0.14), hair=(0.37, 0.14, 0.1), hair_style="pomp",
              iris="decal_blue", knit=True, scarf=(0.79, 0.23, 0.17), top_kind="sweater",
              shoes=(0.3, 0.2, 0.12), seed=4, exprs=EXPRS)
    k.place(1, loc, yaw)
    return k


LOOKS = [dict(top=(0.2, 0.42, 0.9), hair=(0.12, 0.1, 0.1), hair_style="curly", skin=(0.62, 0.42, 0.3)),
         dict(top=(0.95, 0.8, 0.2), hair=(0.35, 0.2, 0.1), hair_style="bowl"),
         dict(top=(0.85, 0.25, 0.3), hair=(0.9, 0.6, 0.3), hair_style="long"),
         dict(top=(0.55, 0.35, 0.8), hair=(0.15, 0.12, 0.1), hair_style="spiky", skin=(0.85, 0.65, 0.48)),
         dict(top=(0.3, 0.7, 0.7), hair=(0.5, 0.3, 0.15), hair_style="long", skin=(0.95, 0.78, 0.62)),
         dict(top=(0.95, 0.55, 0.2), hair=(0.1, 0.1, 0.1), hair_style="bowl", skin=(0.5, 0.34, 0.24))]


def extra(i, loc=(0, 0, 0), yaw=0, name=None):
    k = R6Kid(name or f"x{i}", iris=["decal_brown", "decal_green", "decal_amber", "decal_violet"][i % 4],
              seed=40 + i, exprs=EXPRS, **LOOKS[i % len(LOOKS)])
    k.place(1, loc, yaw)
    return k


def hunter(i, loc=(0, 0, 0), yaw=0):
    k = R6Kid(f"hunter{i}", skin=(0.1, 0.1, 0.12), hair=(0.08, 0.08, 0.1), top=(0.07, 0.07, 0.09),
              pants=(0.06, 0.06, 0.08), shoes=(0.1, 0.1, 0.12), sole=(0.3, 0.05, 0.05), accent=(0.9, 0.1, 0.15),
              hair_style="bowl", iris="decal_red", seed=60 + i, exprs=("neutral", "blink"), head_scale=1.5)
    hz = 4.86
    mask = rbx2.rbox((1.5, 0.12, 1.3), (0, -0.98, hz), m("mask", (0.95, 0.95, 0.93), 0.4), k.neck, 0.12)
    for sx in (-0.33, 0.33):
        ball(0.13, (sx, -1.06, hz + 0.1), m("hunteye", (1.0, 0.1, 0.1), 0.3, emit=8.0), 1)
        attach(bpy.context.object, k.neck)
    k.place(1, loc, yaw)
    return k


def gray_coat(loc=(0, 0, 0), yaw=0):
    k = R6Kid("gray", top=(0.12, 0.12, 0.14), pants=(0.15, 0.15, 0.17), hair=(0.08, 0.08, 0.1), hair_style="swept",
              iris="decal_red", coat=(0.45, 0.46, 0.5), coat_trim=(0.3, 0.3, 0.34), shoes=(0.12, 0.12, 0.13),
              seed=70, exprs=("deadpan", "neutral", "blink"), scale=1.12)
    k.place(1, loc, yaw)
    return k


# ------------------------------------------------------------------ fx
def aura(ch, f0, f1, col=(0.45, 0.9, 1.0), n=18, z=3.5):
    """Orbiting glowing shards + rising specks + a coloured rim light around a character."""
    hub = piv((0, 0, z), ch.root, f"{ch.name}_aura")
    r = random.Random(7)
    gm = m("auraglow", col, 0.3, emit=12.0)
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r.uniform(1.8, 2.6)
        b = box((0.18, 0.18, r.uniform(0.5, 1.2)), (math.cos(a) * rr, math.sin(a) * rr, r.uniform(-2.5, 2.0)), gm, 0.02)
        attach(b, hub)
    hub.scale = (0.01, 0.01, 0.01); hub.keyframe_insert("scale", frame=max(1, f0 - 1))
    hub.scale = (1, 1, 1); hub.keyframe_insert("scale", frame=f0 + 6)
    hub.keyframe_insert("scale", frame=f1)
    hub.rotation_euler.z = 0; hub.keyframe_insert("rotation_euler", frame=f0)
    hub.rotation_euler.z = R(3.2 * (f1 - f0)); hub.keyframe_insert("rotation_euler", frame=f1)
    bpy.ops.object.light_add(type="POINT", location=(0, -1.2, 4.5))
    L = bpy.context.object
    L.data.color = col; L.data.shadow_soft_size = 1.5
    L.data.energy = 0; L.data.keyframe_insert("energy", frame=max(1, f0 - 1))
    L.data.energy = 1800; L.data.keyframe_insert("energy", frame=f0 + 4)
    attach(L, ch.root)
    return hub


def spark(pos, f, col=(1, 1, 1)):
    """The memory spark: a little white star leaves the head and fades upward."""
    s = ball(0.22, pos, m("spark", col, 0.2, emit=20.0), 2)
    s.scale = (0.01,) * 3; s.keyframe_insert("scale", frame=f - 1)
    s.scale = (1.3,) * 3; s.keyframe_insert("scale", frame=f + 3)
    s.location = pos; s.keyframe_insert("location", frame=f + 3)
    s.location = (pos[0] + 1.2, pos[1], pos[2] + 3.5); s.keyframe_insert("location", frame=f + 18)
    s.scale = (0.01,) * 3; s.keyframe_insert("scale", frame=f + 18)
    return s


def speed_lines(center, n=30, F=60, axis="z"):
    r = random.Random(2)
    gm = m("speedline", (1, 1, 1), 0.2, emit=3.0)
    for i in range(n):
        x = center[0] + r.uniform(-14, 14)
        y = center[1] + r.uniform(4, 20)
        z = center[2] + r.uniform(-12, 12)
        b = box((0.08, 0.08, r.uniform(4, 9)), (x, y, z), gm, 0)
        b.keyframe_insert("location", frame=1)
        b.location.z += 60
        b.keyframe_insert("location", frame=F)
        for fc in b.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


def text3d(body, loc, size, col, emit=1.0, rot=(R(90), 0, 0)):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.object
    t.data.body = body; t.data.size = size
    t.data.align_x = "CENTER"; t.data.align_y = "CENTER"
    t.data.extrude = 0.02
    t.data.materials.append(m(f"txt{body[:4]}", col, 0.4, emit=emit))
    return t


# ------------------------------------------------------------------ sets
def dusk():
    town5.overcast(sun=1.4, sky=(0.95, 0.55, 0.42), strength=0.9)
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.color = (1.0, 0.72, 0.5)
            o.rotation_euler = (R(76), 0, R(-30))


def night():
    town5.overcast(sun=0.15, sky=(0.04, 0.07, 0.22), strength=0.6, exposure=-0.2)
    bpy.ops.object.light_add(type="AREA", location=(-20, -30, 40))
    L = bpy.context.object
    L.data.energy = 9000; L.data.size = 30; L.data.color = (0.55, 0.65, 1.0)
    L.rotation_euler = (-L.location).to_track_quat("-Z", "Y").to_euler()


def rooftop(x=0, y=20, z=24):
    box((22, 22, 1.0), (x, y, z - 0.5), m("roofdeck", (0.45, 0.45, 0.5), 0.8), 0.05)
    rail = m("rail", (0.25, 0.25, 0.28), 0.5)
    for sx in (-1, 1):
        box((0.3, 22, 1.4), (x + sx * 11, y, z + 0.7), rail, 0.02)
    box((22, 0.3, 1.4), (x, y + 11, z + 0.7), rail, 0.02)
    box((4, 3, 2.4), (x + 6, y + 6, z + 1.2), m("ac", (0.8, 0.8, 0.82), 0.5), 0.15)
    cyl(2.0, 4.5, (x - 6, y + 7, z + 3.5), m("tank", (0.55, 0.38, 0.25), 0.7, "plank"), 16)
    box((22, 22, z), (x, y, z / 2 - 0.5), m("bldg", (0.78, 0.72, 0.66), 0.85, "brick", scale=0.8), 0)


def room(w=40, d=30, h=16, wall=(0.92, 0.88, 0.78), floor=("tilef", (0.86, 0.84, 0.8), None), ceiling_lights=True):
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Filmic"
    sc.view_settings.look = "Medium High Contrast"
    ee = sc.eevee
    ee.use_gtao = True; ee.gtao_distance = 2.5
    ee.use_soft_shadows = True
    ee.use_bloom = True; ee.bloom_intensity = 0.04
    ee.use_motion_blur = True; ee.motion_blur_shutter = 0.3
    wd = bpy.data.worlds.new("room"); sc.world = wd; wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.5, 0.45, 1)
    wd.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.4
    fn, fc, ft = floor
    box((w, d, 1), (0, 0, -0.5), m(fn, fc, 0.6, ft, scale=0.6), 0)
    wm = m("wall", wall, 0.85)
    box((w, 1, h), (0, d / 2, h / 2), wm, 0)
    for sx in (-1, 1):
        box((1, d, h), (sx * w / 2, 0, h / 2), wm, 0)
    box((w, d, 1), (0, 0, h + 0.5), m("ceil", (0.95, 0.95, 0.93), 0.8), 0)
    box((w, 1.1, 1.6), (0, d / 2 - 0.05, 0.8), m("skirt", (0.6, 0.45, 0.3), 0.6), 0)
    panels = []
    if ceiling_lights:
        for x in (-w / 4, w / 4):
            for y in (-d / 4, d / 6):
                panels.append(box((5, 2, 0.2), (x, y, h - 0.1), m("panel", (1, 1, 0.97), 0.3, emit=6.0), 0))
    for loc, e, col, size in [((-8, -16, h - 2), 3000, (1.0, 0.9, 0.78), 12), ((10, -12, h - 3), 1500, (0.9, 0.92, 1.0), 10),
                              ((0, 6, h - 1), 1200, (1.0, 0.92, 0.82), 14)]:
        bpy.ops.object.light_add(type="AREA", location=loc)
        L = bpy.context.object
        L.data.energy = e; L.data.color = col; L.data.size = size
        L.rotation_euler = (-L.location + Vector((0, 0, 3))).to_track_quat("-Z", "Y").to_euler()
    return panels


def windows_left(w, d, h, sky=(0.5, 0.75, 0.98), emit=1.5):
    for y in (-d / 4, d / 6):
        box((0.4, 7, 6), (-w / 2 + 0.6, y, h * 0.55), m("winsky", sky, 0.2, emit=emit), 0)
        for z in (h * 0.55 - 3, h * 0.55 + 3):
            box((0.6, 7.4, 0.35), (-w / 2 + 0.8, y, z), m("wtrim", (0.97, 0.97, 0.95), 0.5), 0.03)


def classroom():
    room(wall=(0.62, 0.78, 0.72))
    windows_left(40, 30, 16)
    box((14, 0.4, 5.5), (0, 14.4, 8.5), m("board", (0.97, 0.97, 0.97), 0.3), 0.05)
    box((14.6, 0.5, 6.1), (0, 14.5, 8.5), m("boardrim", (0.5, 0.35, 0.2), 0.6), 0.05)
    text3d("Welcome!", (0, 14.1, 9.2), 1.3, (0.2, 0.35, 0.8), 0.1)
    cyl(1.1, 0.25, (11, 14.4, 12), m("clockf", (0.98, 0.96, 0.9), 0.5), 32, (R(90), 0, 0))
    for i, x in enumerate((-15, -11, 11, 15)):
        box((3, 0.2, 2.2), (x, 14.4, 11), m(f"poster{i}", [(0.95, 0.4, 0.3), (0.3, 0.6, 0.95), (0.95, 0.8, 0.25),
                                                         (0.5, 0.8, 0.4)][i], 0.7), 0.03)
    for row, y in enumerate((-8, -2, 4)):
        for x in (-9, -3, 3, 9):
            desk(x, y)


def desk(x, y):
    box((4.2, 2.6, 0.3), (x, y, 2.9), m("desktop", (0.78, 0.6, 0.38), 0.6, "plank"), 0.04)
    for sx in (-1.8, 1.8):
        box((0.25, 0.25, 2.8), (x + sx, y, 1.4), m("deskleg", (0.3, 0.3, 0.33), 0.5), 0)
    box((2.4, 2.2, 0.25), (x, y - 2.4, 1.95), m("chair", (0.2, 0.45, 0.8), 0.6), 0.04)
    box((2.4, 0.25, 2.2), (x, y - 3.5, 3.1), m("chair", (0.2, 0.45, 0.8), 0.6), 0.04)


def cafeteria():
    panels = room(w=56, d=40, h=18, wall=(0.96, 0.9, 0.72), floor=("cafl", (0.85, 0.8, 0.7), "cobble"))
    windows_left(56, 40, 18)
    # double doors at the back
    for sx in (-1, 1):
        dr = box((4, 0.5, 9), (sx * 2.1, 19.4, 4.5), m("cafdoor", (0.75, 0.2, 0.2), 0.6), 0.08)
        dr.name = f"door{sx}"
    box((9, 0.4, 9.6), (0, 19.7, 4.8), m("doorlight", (1, 0.97, 0.9), 0.2, emit=4.0), 0)
    for k in range(10):
        col = [(0.95, 0.3, 0.3), (0.3, 0.6, 0.95), (0.95, 0.8, 0.25), (0.4, 0.8, 0.45)][k % 4]
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.8, depth=0.1, location=(-20 + k * 4.5, 19.3, 14),
                                        rotation=(R(90), 0, R(180)))
        bpy.context.object.data.materials.append(m(f"pen{k % 4}", col, 0.6))
    for y in (-8, 2):
        for x in (-13, 13):
            box((18, 4, 0.3), (x, y, 2.9), m("table", (0.9, 0.9, 0.88), 0.5), 0.05)
            for sy in (-3.2, 3.2):
                box((18, 1.4, 0.3), (x, y + sy, 1.9), m("bench", (0.35, 0.55, 0.8), 0.6), 0.04)
            for t in range(4):
                tx = x - 6 + t * 4
                box((2.2, 1.6, 0.15), (tx, y - 0.9, 3.1), m("tray", (0.95, 0.6, 0.25), 0.5), 0.03)
                ball(0.35, (tx, y - 0.9, 3.4), m("food", (0.95, 0.85, 0.5), 0.7), 1)
    return panels


def hallway():
    room(w=26, d=60, h=15, wall=(0.92, 0.9, 0.84), floor=("hallf", (0.8, 0.78, 0.74), "cobble"))
    cols = [(0.25, 0.45, 0.85), (0.85, 0.25, 0.25)]
    for sx in (-1, 1):
        for k in range(14):
            y = -18 + k * 2.6
            box((1.4, 2.4, 7.5), (sx * 12, y, 3.9), m(f"locker{(k + (sx > 0)) % 2}", cols[(k + (sx > 0)) % 2], 0.4), 0.05)
            box((0.1, 0.2, 0.8), (sx * 11.25, y + 0.7, 4.2), m("handle", (0.8, 0.8, 0.82), 0.3), 0)
            for v in range(3):
                box((0.08, 1.6, 0.12), (sx * 11.25, y, 6.6 - v * 0.35), m("vent", (0.1, 0.1, 0.12), 0.5), 0)


def apartment(lights_on=True):
    room(w=34, d=28, h=15, wall=(0.55, 0.6, 0.78), floor=("aptwood", (0.55, 0.36, 0.22), "plank"),
         ceiling_lights=False)
    bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    # big night window with city lights
    box((14, 0.4, 8), (2, 13.4, 8), m("nightwin", (0.05, 0.08, 0.25), 0.3, emit=0.5), 0)
    r = random.Random(3)
    for i in range(40):
        box((0.35, 0.3, 0.45), (2 + r.uniform(-6.5, 6.5), 13.15, r.uniform(4.5, 9.5)),
            m(f"citylight{i % 3}", [(1, 0.85, 0.5), (1, 0.95, 0.8), (0.6, 0.8, 1)][i % 3], 0.3, emit=6), 0)
    ball(0.8, (6.5, 13.1, 10.8), m("moon", (1, 1, 0.95), 0.3, emit=5), 2)
    trim = m("wtrim", (0.97, 0.97, 0.95), 0.5)
    for zz in (4, 12):
        box((14.6, 0.6, 0.4), (2, 13.1, zz), trim, 0.03)
    for xx in (-5.1, 2, 9.1):
        box((0.35, 0.6, 8.4), (xx, 13.1, 8), trim, 0.03)
    # bed, desk with lamp, poster, small table with cake, backpack, rug
    box((7, 11, 1.6), (-11, 5, 1.6), m("bedframe", (0.5, 0.32, 0.2), 0.6, "plank"), 0.1)
    box((6.6, 10.4, 1.0), (-11, 5, 2.8), m("blanket", (0.25, 0.35, 0.7), 0.9), 0.3)
    box((5, 2, 1.0), (-11, 9.4, 3.4), m("pillow", (0.97, 0.97, 0.97), 0.9), 0.4)
    box((6, 3, 0.3), (12, 10, 3.2), m("deskw", (0.7, 0.5, 0.3), 0.6, "plank"), 0.04)
    cyl(0.25, 2.5, (13.5, 10.5, 4.6), m("lampp", (0.2, 0.2, 0.22), 0.5), 10)
    cyl(0.9, 1.0, (13.5, 10.5, 6.0), m("lampshade", (1, 0.9, 0.7), 0.6, emit=3.0), 16)
    box((3, 0.2, 4), (8, 13.4, 8.5), m("poster", (0.95, 0.4, 0.2), 0.7), 0.02)
    cyl(6, 0.08, (0, 0, 0.04), m("rug", (0.8, 0.75, 0.6), 0.9), 32)
    if lights_on:
        bpy.ops.object.light_add(type="POINT", location=(13.5, 9.5, 6))
        L = bpy.context.object
        L.data.energy = 1500; L.data.color = (1, 0.8, 0.55); L.data.shadow_soft_size = 1.0


def cake(x, y, z):
    cyl(1.6, 0.2, (x, y, z), m("plate", (0.97, 0.97, 0.97), 0.4), 24)
    cyl(1.2, 1.2, (x, y, z + 0.7), m("cake", (0.98, 0.85, 0.9), 0.6), 24)
    cyl(1.22, 0.3, (x, y, z + 1.35), m("icing", (0.95, 0.4, 0.55), 0.5), 24)
    for i in range(5):
        a = 2 * math.pi * i / 5
        cyl(0.07, 0.7, (x + math.cos(a) * 0.7, y + math.sin(a) * 0.7, z + 1.85), m("candle", (0.9, 0.9, 1.0), 0.5), 8)


def backpack(x, y, z=0.0):
    b = box((2.2, 1.4, 2.8), (x, y, z + 1.4), m("bag", (0.85, 0.25, 0.2), 0.7), 0.3)
    box((1.6, 0.4, 1.2), (x, y - 0.8, z + 1.0), m("bagpocket", (0.7, 0.2, 0.15), 0.7), 0.2)
    return b


def street(kind="day", y0=-40, y1=150):
    {"day": town5.overcast, "dusk": dusk, "night": night}[kind]()
    town5.street(y0, y1)
    if kind != "night":
        town5.birds(90)


def sit(ch, f, seat_z=1.95):
    p = ch.root.location
    ch._k(ch.root, f, loc=(p.x, p.y, seat_z - 2.0 + 0.25))
    ch.pose(f, leg_l=-85, leg_r=-85, kn_l=85, kn_r=85, arm_l=(-35, 0, 6), arm_r=(-35, 0, 6), el_l=30, el_r=30)


# ------------------------------------------------------------------ shots
def s01(kit, F):
    """In this town, everyone gets a superpower on their thirteenth birthday."""
    street("dusk")
    rooftop(0, 30, 24)
    girl = extra(2, (-3, 30, 24), 0)
    boy = extra(3, (4, 28, 24), -20)
    girl.place(1, (-3, 30, 24.2)); girl.place(F, (-3, 30, 27.5))
    girl.pose(1, arm_l=(0, 0, 60), arm_r=(0, 0, 60), leg_l=-10, leg_r=10)
    girl.set_face(1, "grin")
    aura(girl, 1, F, (1.0, 0.6, 0.95), 12)
    boy.pose(1, arm_r=(-100, 0, 10), el_r=10)
    boy.pose(F, arm_r=(-110, 0, 10), el_r=10)
    boy.set_face(1, "smirk")
    fl = ball(0.7, (5.2, 25.6, 28.0), m("flame", (1.0, 0.55, 0.15), 0.3, emit=25), 2, scale=(1, 1, 1.6))
    attach(fl, boy.root)
    half = F // 2
    cuts([(1, (0, -40, 60), (0, 40, 22), 26), (half, (-9, 18, 27), (-2, 30, 27), 34)], fstop=8)


def s02(kit, F):
    """But every time you use it, you forget something."""
    street("day")
    h = extra(0, (1.5, 20, 0.3), 0, "hero2")
    h.pose(1, arm_r=(-90, 0, 5))
    h.pose(8, arm_r=(-100, 0, 5), el_r=0)
    h.set_face(1, "determined")
    ball(0.5, (2.4, 18.2, 3.8), m("handglow", (1.0, 0.85, 0.3), 0.3, emit=20), 2)
    spark((1.5, 20, 6.4), int(F * 0.35))
    h.set_face(int(F * 0.5), "shocked")
    h.pose(int(F * 0.5), arm_r=(0, 0, 8), head=(0, 10, 15))
    h.set_face(int(F * 0.75), "squint")
    push((1.0, 8, 4.8), (1.2, 12.5, 5.2), (1.5, 20, 5.4), 36, F)


def s03(kit, F):
    """Little powers cost little things. Your locker code."""
    hallway()
    dev = extra(1, (8.5, 0, 0), 90, "dev")
    pen = cyl(0.08, 1.2, (6.5, 0, 3.0), m("pencil", (1.0, 0.8, 0.2), 0.5), 8, (0, R(90), 0))
    pen.keyframe_insert("location", frame=1)
    pen.location.z = 6.0; pen.keyframe_insert("location", frame=int(F * 0.4))
    pen.location.z = 0.2; pen.keyframe_insert("location", frame=int(F * 0.5))
    dev.pose(1, arm_r=(-80, 0, 10))
    dev.set_face(1, "determined")
    spark((8.5, 0, 6.4), int(F * 0.42))
    dev.pose(int(F * 0.55), arm_r=(-70, 0, 8), arm_l=(-70, 0, 8), el_l=20, el_r=20, head=(0, 0, -20))
    dev.set_face(int(F * 0.55), "shocked")
    dev.set_face(int(F * 0.8), "sad")
    half = int(F * 0.5)
    cuts([(1, (0, -12, 5), (8, 0, 4.5), 30), (half, (4.0, -7, 5.2), (10.5, 1, 4.6), 32)])


def s04(kit, F):
    """What you had for lunch."""
    cafeteria()
    rio = extra(0, (-13, -4.8, 0), 0, "rio")
    sit(rio, 1)
    rio.set_face(1, "squint")
    rio.set_face(int(F * 0.5), "sad")
    rio.look(1, 0, -25) if hasattr(rio, "look") else None
    rio.pose(int(F * 0.5), leg_l=-85, leg_r=-85, kn_l=85, kn_r=85, head=(25, 0, 0))
    cyl(0.4, 1.0, (-11.8, -7.4, 3.5), m("icecup", (0.5, 0.85, 1.0), 0.1, emit=2.0), 16)
    cuts([(1, (-12.4, -12.5, 6.0), (-13, -4.8, 5.3), 40)], fstop=2.8)


def s05(kit, F):
    """Big powers cost big things."""
    street("day")
    fl = extra(4, (0, 30, 14), 0, "flyer")
    fl.place(1, (-6, 34, 12)); fl.place(F, (6, 26, 18))
    fl.pose(1, arm_l=(-170, 0, 10), arm_r=(-170, 0, 10), leg_l=10, leg_r=-5, chest=(-25, 0, 0))
    fl.set_face(1, "yell")
    aura(fl, 1, F, (1.0, 0.85, 0.3), 16, 3.0)
    for i in range(int(F / 3)):
        spark((-6 + 12 * i / (F / 3), 34 - 8 * i / (F / 3), 18 + 6 * i / (F / 3)), 1 + i * 3, (1.0, 0.95, 0.7))
    push((-1, 12, 3), (0, 15, 3.5), (2, 30, 15), 26, F, fstop=8)


def s06(kit, F):
    """Mine is the biggest anyone's ever seen. They call me Zero."""
    street("dusk")
    rooftop(0, 20, 24)
    k = kai((0, 20, 24), 180)
    k.place(int(F * 0.25), None, 120)
    k.place(int(F * 0.45), None, 0)
    k.pose(1, arm_l=(0, 0, 8), arm_r=(0, 0, 8))
    k.pose(int(F * 0.45), arm_l=(10, 0, 22), arm_r=(10, 0, 22), head=(-6, 0, 0), chest=(-4, 0, 0))
    k.set_face(1, "neutral"); k.set_face(int(F * 0.45), "smirk"); k.set_face(int(F * 0.7), "power")
    aura(k, int(F * 0.3), F)
    a = int(F * 0.55)
    cuts([(1, (3, 7, 24.6), (0, 20, 28.5), 22), (a, (0.3, 14.2, 29.6), (0, 20, 29.0), 50)], fstop=3.2)


def plane(x, y, z):
    pm = m("plane", (0.95, 0.95, 0.97), 0.3)
    hub = piv((x, y, z), None, "plane")
    for size, loc, mt in [((3, 22, 3), (0, 0, 0), pm), ((26, 4, 0.4), (0, 1, 0), pm), ((8, 2, 0.3), (0, 10, 0.5), pm),
                          ((0.3, 2.4, 4), (0, 10, 2.2), m("tail", (0.2, 0.35, 0.8), 0.4))]:
        attach(box(size, (x + loc[0], y + loc[1], z + loc[2]), mt, 0.4), hub)
    for i in range(6):
        attach(box((0.1, 1.0, 0.8), (x + 1.55, y - 7 + i * 2.6, z + 0.6), m("planewin", (0.2, 0.3, 0.45), 0.1), 0), hub)
    return hub


def s07(kit, F):
    """I've caught a falling plane."""
    town5.overcast()
    for i in range(12):
        r = random.Random(i)
        ball(r.uniform(5, 9), (r.uniform(-60, 60), r.uniform(40, 120), r.uniform(-30, 10)),
             m("cloudw", (1, 1, 1), 0.9), 2, scale=(1.6, 1, 0.7))
    p = plane(0, 20, 9)
    p.rotation_euler = (R(-12), R(8), 0)
    k = kai((0, 18.5, 2.3), 0)
    k.pose(1, arm_l=(0, 0, 165), arm_r=(0, 0, 165), el_l=10, el_r=10, leg_l=-8, leg_r=12, head=(-20, 0, 0))
    k.set_face(1, "determined")
    aura(k, 1, F)
    speed_lines((0, 20, 5), 40, F)
    push((5, 3, 1.5), (4.5, 6, 2.0), (0, 20, 7), 22, F, fstop=8)


def s08(kit, F):
    """I've stopped a flood with one hand."""
    street("day")
    water = box((14, 3, 18), (0, 22, 9), m("water", (0.25, 0.6, 0.95), 0.05, emit=0.2), 0.8)
    water.keyframe_insert("location", frame=1)
    water.location.y = 18.5; water.keyframe_insert("location", frame=8)
    water.location.y = 18.3; water.keyframe_insert("location", frame=F)
    for i in range(14):
        r = random.Random(i)
        ball(r.uniform(0.3, 0.8), (r.uniform(-7, 7), 16.5, r.uniform(1, 17)), m("foam", (0.9, 0.97, 1.0), 0.3), 1)
    k = kai((0, 13, 0.3), 180)
    k.pose(1, arm_r=(-90, 0, 0), el_r=0, leg_l=-15, leg_r=15, chest=(6, 0, 0))
    k.set_face(1, "determined")
    aura(k, 1, F)
    push((4, -3, 1.0), (3.5, -0.5, 1.2), (0, 15, 7), 20, F, fstop=8)


def s09(kit, F):
    """Last week, I moved a mountain three feet to the left. It was in the way."""
    town5.overcast()
    box((900, 900, 1), (0, 0, -0.5), m("lawn5", (0.42, 0.75, 0.28), 0.9, "grass", scale=0.3), 0)
    town4.hills(random.Random(2))
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=60, depth=70, location=(10, 160, 34))
    mt = bpy.context.object
    mt.data.materials.append(m("mount", (0.45, 0.5, 0.58), 0.9))
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=16, depth=19, location=(10, 160, 60))
    cap = bpy.context.object
    cap.data.materials.append(m("snowcap", (0.97, 0.97, 1.0), 0.8))
    for o in (mt, cap):
        o.keyframe_insert("location", frame=int(F * 0.2))
        o.location.x -= 30
        o.keyframe_insert("location", frame=int(F * 0.5))
    k = kai((0, 10, 0), 180)
    k.pose(1, arm_r=(-90, 0, 0))
    k.pose(int(F * 0.2), arm_r=(-90, 0, 35), el_r=0)
    k.pose(int(F * 0.28), arm_r=(-90, 0, -10), el_r=0)
    k.set_face(1, "neutral")
    k.place(int(F * 0.6), None, 180)
    k.place(int(F * 0.66), None, 0)
    k.set_face(int(F * 0.66), "neutral"); k.set_face(int(F * 0.85), "smirk")
    a = int(F * 0.6)
    cuts([(1, (-6, -6, 3.5), (5, 120, 25), 24), (a, (0.4, 4.4, 5.3), (0, 10, 5.0), 48)], fstop=5)


def s10(kit, F):
    """I don't remember my birthday."""
    apartment()
    box((4, 4, 0.3), (0, 2, 2.9), m("tablew", (0.7, 0.5, 0.3), 0.6, "plank"), 0.05)
    cyl(0.25, 2.8, (0, 2, 1.4), m("tableleg", (0.4, 0.28, 0.16), 0.6), 10)
    cake(-1.5, 1.6, 3.1)
    box((1.8, 1.8, 1.9), (0, 5.2, 0.95), m("stool", (0.45, 0.3, 0.18), 0.6, "plank"), 0.1)
    k = kai((0, 5.2, 0), 0)
    sit(k, 1)
    k.set_face(1, "sad")
    k.pose(int(F * 0.5), leg_l=-85, leg_r=-85, kn_l=85, kn_r=85, head=(18, 0, 0), arm_l=(-50, 0, 6), arm_r=(-50, 0, 6))
    push((2.0, -9, 7.5), (1.8, -7, 7.2), (0, 5, 4.8), 34, F, fstop=3.5)


def s11(kit, F):
    """Or my mom's voice. Or my dog's name."""
    apartment()
    k = kai((0, 0, 0), 0)
    k.pose(1, arm_l=(-70, 0, 10), arm_r=(-70, 0, 10), el_l=40, el_r=40, head=(20, 0, 0))
    k.set_face(1, "sad"); k.set_face(int(F * 0.55), "cry")
    fr = box((2.6, 0.2, 2.0), (0, -2.6, 3.2), m("photoframe", (0.45, 0.3, 0.18), 0.6), 0.05)
    attach(fr, k.chest)
    ph = box((2.2, 0.22, 1.6), (0, -2.65, 3.2), m("photo", (0.8, 0.82, 0.85), 0.9, emit=0.15), 0)
    attach(ph, k.chest)
    a = int(F * 0.5)
    cuts([(1, (0.3, -6.0, 4.4), (0, -2.6, 3.4), 50), (a, (0.4, -6.8, 5.2), (0, 0, 4.9), 46)], fstop=2.2)


def s12(kit, F):
    """Heroes pay. That's the deal."""
    apartment(lights_on=False)
    k = kai((2, 11, 0), 180)
    k.pose(1, arm_l=(0, 0, 4), arm_r=(0, 0, 4), head=(-4, 0, 0))
    push((1.0, -6, 5.5), (1.2, -3.5, 5.6), (2, 12, 5.5), 30, F, fstop=4)


def s13(kit, F):
    """Then, one morning, I woke up..."""
    apartment(lights_on=False)
    for o in bpy.data.objects:
        if o.name.startswith("nightwin") or (o.data and getattr(o.data, "materials", None) and False):
            pass
    k = kai((-11, 1.5, 3.2), 0)
    k.root.rotation_euler.x = R(-90); k.root.keyframe_insert("rotation_euler", frame=1)
    k.root.keyframe_insert("rotation_euler", frame=int(F * 0.35))
    k.root.rotation_euler.x = 0; k.root.keyframe_insert("rotation_euler", frame=int(F * 0.6))
    k.place(1, (-11, 4.5, 3.4)); k.place(int(F * 0.6), (-11, 2.5, 1.3))
    k.pose(int(F * 0.6), leg_l=-85, leg_r=-85, arm_l=(-20, 0, 30), arm_r=(-20, 0, 30))
    k.set_face(1, "blink"); k.set_face(int(F * 0.4), "squint"); k.set_face(int(F * 0.7), "neutral")
    push((-2, -6, 5.5), (-3, -4.5, 5.2), (-11, 3, 3.6), 32, F, fstop=4)


def s14(kit, F):
    """and my power was gone."""
    apartment()
    k = kai((0, 0, 0), 0)
    k.pose(1, arm_l=(-20, 0, 30), arm_r=(-20, 0, 30), el_l=60, el_r=60, chest=(-4, 0, 0))
    k.set_face(1, "determined")
    k.set_face(int(F * 0.5), "shocked")
    k.pose(int(F * 0.5), arm_l=(-60, 0, 20), arm_r=(-60, 0, 20), el_l=20, el_r=20, chest=(8, 0, 0), head=(14, 0, 0))
    a = int(F * 0.45)
    cuts([(1, (0.5, -11, 4.8), (0, 0, 4.4), 32), (a, (0.2, -6.2, 5.2), (0, 0, 4.9), 44)], fstop=3)


def s15(kit, F):
    """No glow. No spark. I couldn't even lift my backpack."""
    apartment()
    backpack(0.6, -1.6)
    k = kai((0, 0.8, 0), 0)
    for f in range(1, F + 1, 6):
        s = (f // 6) % 2
        k.pose(f, arm_l=(-35, 0, 8), arm_r=(-35, 0, 8), el_l=10, el_r=10, chest=(20 if s else 24, 0, 3 if s else -3),
               leg_l=-20, leg_r=10, kn_l=20, kn_r=20, head=(-15, 0, 0))
    k.set_face(1, "determined"); k.set_face(int(F * 0.45), "angry"); k.set_face(int(F * 0.75), "yell")
    a = int(F * 0.5)
    cuts([(1, (4, -11, 3.8), (0, 0, 3.0), 30), (a, (1.0, -5.5, 5.2), (0, 0.5, 5.4), 42)], fstop=3.2)


def s16(kit, F):
    """In the crowd that day, a man in a long gray coat was watching me."""
    street("day")
    k = kai((9.5, 14, 0.55), 0)
    k.walk(1, F, (9.5, 16, 0.55), (9.5, 12, 0.55))
    for i in range(10):
        sx = 1 if i % 2 else -1
        x = sx * 9.5 + random.Random(i).uniform(-1.5, 1.5)
        y0 = 6 + i * 4
        p = extra(i, (x, y0, 0.55), 0)
        p.walk(1, F, (x, y0, 0.55), (x, y0 + (2.5 if i % 3 else -2.5), 0.55))
    gray_coat((-10, 52, 0.55), 0)
    a = int(F * 0.6)
    cuts([(1, (0, 2, 4.5), (5, 30, 4.5), 30), (a, (-1, 36, 5.2), (-10, 52, 5.2), 60)], fstop=4)


def s17(kit, F):
    """When I looked again, he was gone."""
    street("day")
    k = kai((9.5, 14, 0.55), 160)
    k.place(int(F * 0.3), None, 210)
    k.set_face(1, "neutral"); k.set_face(int(F * 0.4), "shocked")
    a = int(F * 0.5)
    cuts([(1, (8.4, 9.6, 5.2), (9.5, 14, 5.2), 42), (a, (-1, 36, 5.2), (-10, 52, 5.2), 60)], fstop=4)


def s18(kit, F):
    """And the second the world found out Zero was weak,"""
    street("day")
    for i, (x, z) in enumerate([(-4.2, 3.0), (0, 3.0), (4.2, 3.0), (-2.1, 6.4), (2.1, 6.4)]):
        box((4, 2.4, 3.2), (x, 1.5, z), m("tvbox", (0.12, 0.12, 0.14), 0.5), 0.15)
        box((3.4, 0.1, 2.6), (x, 0.25, z), m("tvscreen", (0.2, 0.35, 0.8), 0.3, emit=2.5), 0)
        text3d("ZERO\nMISSING?", (x, 0.15, z), 0.55, (1, 1, 1), 3.0)
    box((14, 1, 10), (0, 3.2, 4.5), m("shopback", (0.3, 0.25, 0.22), 0.8), 0)
    push((0, -8, 4.6), (0, -6.5, 4.6), (0, 2, 4.6), 36, F, fstop=5)


def s19(kit, F):
    """everyone I'd ever beaten came looking."""
    street("night")
    rooftop(0, 30, 24)
    for i, x in enumerate((-6, -2, 2, 6)):
        h = hunter(i, (x, 30 + (i % 2) * 3, 34), 0)
        land = 4 + i * 4
        h.place(land, (x, 30 + (i % 2) * 3, 24.2))
        h.pose(1, arm_l=(0, 0, 40), arm_r=(0, 0, 40))
        h.pose(land, kn_l=50, kn_r=50, leg_l=-40, leg_r=-40, chest=(25, 0, 0), arm_l=(-30, 0, 30), arm_r=(-30, 0, 30))
        h.pose(land + 8, arm_l=(0, 0, 15), arm_r=(0, 0, 15))
    push((0, 14, 26), (0, 17, 26.5), (0, 31, 27.5), 30, F, fstop=8)


def s20(kit, F):
    """So I did the only thing left. I disappeared."""
    street("night")
    k = kai((11, 10, 0.55), 180)
    k.walk(int(F * 0.35), F, (11, 10, 0.55), (11, 18, 0.55))
    hood = rbx2.sph(1.05, (0, 0.1, 5.0), m("hoodup", (0.1, 0.11, 0.16), 0.85), None, scale=(1.0, 1.0, 0.95))
    attach(hood, k.neck)
    hood.scale = (0.01,) * 3; hood.keyframe_insert("scale", frame=int(F * 0.2))
    hood.scale = (1.0, 1.0, 0.95); hood.keyframe_insert("scale", frame=int(F * 0.3))
    k.pose(1, arm_l=(-150, 0, 20), arm_r=(-150, 0, 20), el_l=60, el_r=60)
    k.pose(int(F * 0.3), arm_l=(0, 0, 6), arm_r=(0, 0, 6))
    push((5, 2, 4.5), (5.5, 3.5, 4.5), (11, 13, 4.6), 30, F, fstop=4)


def s21(kit, F):
    """New name. New school. Back row, middle seat."""
    classroom()
    k = kai((3, -10.4, 0), 180)
    sit(k, 1)
    k.pose(int(F * 0.5), leg_l=-85, leg_r=-85, kn_l=85, kn_r=85, chest=(-12, 0, 0), arm_l=(0, 0, 10), arm_r=(0, 0, 10))
    k.set_face(1, "neutral")
    for i, (x, y) in enumerate([(-9, -4.4), (-3, -4.4), (3, -4.4), (9, -4.4), (-9, 1.6), (3, 1.6)]):
        e = extra(i, (x, y, 0), 180)
        sit(e, 1)
        e.set_face(1, ["smile", "neutral", "grin", "smirk", "neutral", "smile"][i])
    mi = milo((9, -10.4, 0), 180)
    sit(mi, 1); mi.set_face(1, "smile")
    a = int(F * 0.5)
    cuts([(1, (2, 13, 10), (2, -6, 3.5), 24), (a, (4.6, -4.4, 6.0), (3, -10.4, 4.4), 38)], fstop=5)


def s22(kit, F):
    """The kid next to me asked if I was new. I said I was nobody."""
    classroom()
    k = kai((3, -10.4, 0), 180)
    sit(k, 1); k.set_face(1, "neutral")
    mi = milo((9, -10.4, 0), 220)
    sit(mi, 1)
    mi.pose(int(F * 0.15), leg_l=-85, leg_r=-85, kn_l=85, kn_r=85, chest=(10, -14, 0), head=(0, 0, 20))
    mi.set_face(1, "smile"); mi.set_face(int(F * 0.2), "grin")
    k.pose(int(F * 0.55), leg_l=-85, leg_r=-85, kn_l=85, kn_r=85, arm_l=(-30, 0, 45), arm_r=(-30, 0, 45), el_l=60, el_r=60)
    k.set_face(int(F * 0.55), "squint")
    a = int(F * 0.5)
    cuts([(1, (6, -3.2, 5.6), (6, -10.4, 4.4), 32), (a, (3.3, -5.4, 5.6), (3, -10.4, 5.1), 46)], fstop=3)


def s23(kit, F):
    """He said, "Cool. Me too." His name was Milo."""
    classroom()
    mi = milo((9, -10.4, 0), 220)
    sit(mi, 1)
    mi.pose(int(F * 0.4), leg_l=-85, leg_r=-85, kn_l=85, kn_r=85, arm_r=(-90, 0, -20), el_r=0, chest=(6, -10, 0))
    mi.set_face(1, "grin"); mi.set_face(int(F * 0.6), "laugh")
    kai((3, -10.4, 0), 180)
    cuts([(1, (7.2, -5.6, 5.8), (9, -10.4, 5.2), 44)], fstop=2.8)


def s24(kit, F):
    """For a week, it worked."""
    cafeteria()
    k = kai((-13, -4.8, 0), 0)
    mi = milo((-9, -4.8, 0), 0)
    r = extra(0, (-17, -4.8, 0), 0, "rio")
    for c in (k, mi, r):
        sit(c, 1)
    mi.set_face(1, "laugh"); r.set_face(1, "laugh"); k.set_face(1, "smile")
    for f in range(1, F, 6):
        s = (f // 6) % 2
        mi.pose(f, leg_l=-85, leg_r=-85, kn_l=85, kn_r=85, chest=(-8 if s else 4, 0, 0), arm_l=(-40, 0, 20), arm_r=(-40, 0, 20))
        r.pose(f, leg_l=-85, leg_r=-85, kn_l=85, kn_r=85, chest=(4 if s else -8, 0, 0))
    a = int(F * 0.5)
    cuts([(1, (-13, -16, 5), (-13, -6, 4.2), 30), (a, (-13.2, -10.5, 5.4), (-13, -4.8, 5.4), 50)], fstop=3)


def s25(kit, F):
    """Then, at lunch, every light in the cafeteria flickered."""
    panels = cafeteria()
    k = kai((-13, -4.8, 0), 0)
    mi = milo((-9, -4.8, 0), 0)
    for c in (k, mi):
        sit(c, 1)
    for i in range(4):
        e = extra(i, (13 - 6 + i * 4, -4.8, 0), 0)
        sit(e, 1)
        e.pose(int(F * 0.4), leg_l=-85, leg_r=-85, kn_l=85, kn_r=85, head=(-30, 0, 0))
        e.set_face(int(F * 0.4), "scared")
    for c in (k, mi):
        c.pose(int(F * 0.4), leg_l=-85, leg_r=-85, kn_l=85, kn_r=85, head=(-30, 0, 0))
        c.set_face(int(F * 0.4), "shocked")
    for p in panels:
        mt = p.data.materials[0].copy()
        p.data.materials[0] = mt
        em = mt.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        for f, v in [(1, 6), (8, 0.2), (11, 6), (15, 0.1), (17, 6), (22, 0.2), (26, 6), (F, 6)]:
            em.default_value = v
            em.keyframe_insert("default_value", frame=f)
    cuts([(1, (0, -19, 12), (0, 4, 3), 22), (int(F * 0.5), (-11, -12, 4.2), (-11, -4.8, 5.6), 34)], fstop=6)


def s26(kit, F):
    """The doors slammed open."""
    cafeteria()
    d1 = bpy.data.objects.get("door-1"); d2 = bpy.data.objects.get("door1")
    for i, x in enumerate((-3, 0, 3)):
        h = hunter(i, (x, 22.5, 0), 0)
        h.walk(int(F * 0.4), F, (x, 22.5, 0), (x, 17.5, 0))
    for d, sx in ((d1, -1), (d2, 1)):
        if d is None:
            continue
        piv_ = piv((sx * 4.1, 19.4, 0), None, f"hinge{sx}")
        attach(d, piv_)
        piv_.rotation_euler.z = 0; piv_.keyframe_insert("rotation_euler", frame=3)
        piv_.rotation_euler.z = R(sx * 100); piv_.keyframe_insert("rotation_euler", frame=8)
        piv_.rotation_euler.z = R(sx * 88); piv_.keyframe_insert("rotation_euler", frame=14)
    push((0.5, 4, 0.8), (0.4, 6, 1.0), (0, 20, 6), 22, F, fstop=6)


def s27(kit, F):
    """They weren't looking for a kid. They were looking for Zero."""
    cafeteria()
    for i, x in enumerate((-3, 0, 3)):
        h = hunter(i, (x, 12, 0), 0)
        h.place(1, (x, 12, 0), (-25 if i == 0 else 25 if i == 2 else 0))
        h.place(int(F * 0.6), None, (25 if i == 0 else -25 if i == 2 else 0))
    k = kai((-13, -4.8, 0), 0)
    sit(k, 1)
    k.pose(int(F * 0.5), leg_l=-85, leg_r=-85, kn_l=85, kn_r=85, head=(28, 0, 0), chest=(14, 0, 0))
    k.set_face(1, "scared"); k.set_face(int(F * 0.6), "sad")
    mi = milo((-9, -4.8, 0), 0)
    sit(mi, 1)
    mi.set_face(1, "scared")
    a = int(F * 0.45)
    cuts([(1, (0, -16, 6), (0, 12, 5), 30), (a, (-13.3, -12.5, 4.6), (-13, -4.8, 4.0), 34)], fstop=3)
    bpy.context.scene.camera.data.keyframe_insert("lens", frame=F - 1)


def s28(kit, F):
    """And Milo stood up in front of me."""
    cafeteria()
    k = kai((-9, -4.8, 0), 0)
    sit(k, 1); k.set_face(1, "shocked")
    mi = milo((-5.6, -4.8, 0), 0)
    sit(mi, 1)
    up = int(F * 0.25)
    mi.place(up, (-5.6, -4.8, 0.2))
    mi.place(up + 8, (-2.4, -2.6, 0), 180)
    mi.pose(up + 8, arm_l=(0, 0, 80), arm_r=(0, 0, 80), leg_l=-10, leg_r=10, chest=(-6, 0, 0))
    mi.set_face(up, "determined"); mi.set_face(int(F * 0.7), "angry")
    for i, (x, y) in enumerate([(-2.8, 7), (0.4, 8.5), (2.8, 7)]):
        hunter(i, (x, y, 0), 0)
    a = int(F * 0.45)
    cuts([(1, (-16, -15, 6.5), (-5, -3, 4.6), 30), (a, (-1.6, 2.6, 2.4), (-2.4, -2.6, 5.0), 26)], fstop=4)


SHOTS = {i: globals()[f"s{i:02d}"] for i in range(1, 29)}
