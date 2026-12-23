"""match-kids: 1:1 recreation of the kids-story reference's school frames (warm day, rich set, close camera).
1 = wide school front with kids (ref 'said')   2 = close-up hero in front of the school (ref 'didn't')"""
import math
import os
import random

os.environ.setdefault("ITT_FACES", "ref")
import bpy
from mathutils import Vector

import kit
import props
import rblx
import looks
from cast import place
from stories.shadow_ahead import allow
from stories.nothing_happens import text

V = Vector
R = math.radians
X0, Y0 = 0.0, -3400.0
BRICK = (0.62, 0.27, 0.18)
TRIM = (0.95, 0.9, 0.8)


def window(x, y, z, w=2.6, h=2.4):
    props.box((w + 0.3, 0.25, h + 0.3), (x, y - 0.05, z), kit.mat("wtrim", TRIM, 0.5), 0.04)
    props.box((w, 0.2, h), (x, y - 0.12, z), kit.mat("glass", (0.55, 0.75, 0.95), 0.08, metal=0.2), 0.02)
    props.box((0.12, 0.25, h), (x, y - 0.16, z), kit.mat("wtrim", TRIM, 0.5), 0)
    props.box((w, 0.25, 0.12), (x, y - 0.16, z), kit.mat("wtrim", TRIM, 0.5), 0)


def school(y=Y0 + 17):
    """Brick school: wide two-storey block, centre entrance with SCHOOL sign + clock tower, flag pole."""
    brick = props.tex("brick", BRICK, 1.6)
    props.box((46, 10, 11), (X0, y + 5, 5.5), brick, 0.05)                     # main block
    props.box((47, 10.6, 0.6), (X0, y + 5, 11.2), kit.mat("cornice", TRIM, 0.5), 0.05)
    props.box((12, 11.5, 14), (X0, y + 4.5, 7), brick, 0.05)                    # entrance block
    props.box((12.6, 12, 0.6), (X0, y + 4.5, 14.2), kit.mat("cornice", TRIM, 0.5), 0.05)
    props.box((9, 0.4, 1.8), (X0, y - 1.4, 10.6), kit.mat("signbg", (0.12, 0.2, 0.42), 0.5), 0.05)
    props.box((9.4, 0.3, 2.2), (X0, y - 1.25, 10.6), kit.mat("signtr", TRIM, 0.5), 0.05)
    text("SCHOOL", (X0, y - 1.7, 10.1), size=1.35, color=(0.97, 0.95, 0.9))
    props.box((4.2, 0.5, 4.6), (X0, y - 1.3, 2.3), kit.mat("door", (0.15, 0.4, 0.35), 0.5), 0.05)   # doors
    props.box((0.12, 0.6, 4.4), (X0, y - 1.5, 2.3), kit.mat("wtrim", TRIM, 0.5), 0)
    for k in range(3):                                                         # steps
        props.box((7 - k, 1.0, 0.35), (X0, y - 2.2 + k * 0.5, 0.17 + k * 0.35), props.tex("concrete", (0.75, 0.73, 0.7)), 0.02)
    # clock tower
    props.box((5, 5, 5), (X0, y + 5, 16.8), brick, 0.05)
    props.box((5.6, 5.6, 0.5), (X0, y + 5, 19.5), kit.mat("cornice", TRIM, 0.5), 0.05)
    kit.cyl(1.6, 0.3, (X0, y + 2.4, 17), kit.mat("clock", (0.97, 0.96, 0.92), 0.4), rot=(R(90), 0, 0))
    kit.cyl(1.75, 0.25, (X0, y + 2.45, 17), kit.mat("clockrim", (0.2, 0.25, 0.4), 0.4), rot=(R(90), 0, 0))
    props.box((0.12, 0.1, 1.1), (X0, y + 2.2, 17.4), kit.mat("ink", (0.05, 0.05, 0.08)), 0)
    props.box((0.8, 0.1, 0.12), (X0 + 0.35, y + 2.2, 17), kit.mat("ink", (0.05, 0.05, 0.08)), 0)
    roof = kit.mat("roof", (0.25, 0.42, 0.45), 0.6)
    me = bpy.data.meshes.new("spire")
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=3.6, radius2=0.1, depth=3.5)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("spire", me)
    bpy.context.scene.collection.objects.link(o)
    o.location = (X0, y + 5, 21.5)
    o.rotation_euler = (0, 0, R(45))
    me.materials.append(roof)
    for row, z in ((0, 3.2), (1, 8.0)):                                        # windows
        for k in range(4):
            for sx in (-1, 1):
                window(X0 + sx * (9 + k * 4), y - 0.05, z)
    for sx in (-1, 1):
        window(X0 + sx * 3.5, y - 1.25, 7.6, 2.0, 2.2)
    # flag pole
    kit.cyl(0.12, 16, (X0 - 15, y - 6, 8), kit.mat("pole", (0.85, 0.85, 0.88), 0.3, metal=0.6))
    props.box((3.2, 0.06, 1.9), (X0 - 13.3, y - 6, 15), kit.mat("flag", (0.85, 0.2, 0.2), 0.7), 0)
    props.box((1.4, 0.07, 1.0), (X0 - 14.2, y - 6, 15.45), kit.mat("flagb", (0.2, 0.3, 0.65), 0.7), 0)


def playground():
    props.box((140, 120, 0.2), (X0, Y0, -0.1), props.tex("asphalt", (0.16, 0.17, 0.2), 1.0), 0)
    cols = [(0.2, 0.45, 0.85), (0.95, 0.7, 0.15), (0.2, 0.65, 0.35), (0.85, 0.22, 0.2)]
    for k, c in enumerate(cols):                                               # four-square / hopscotch
        props.box((3.4, 3.4, 0.03), (X0 + 4 + (k % 2) * 3.5, Y0 - 2 + (k // 2) * 3.5, 0.02), kit.mat(f"sq{k}", c, 0.7), 0)
    for k in range(5):
        text(str(k + 1), (X0 + 4 + (k % 2) * 3.5, Y0 - 2 + (k // 2) * 3.5, 0.06), rot=(0, 0, 0), size=0.9, color=(1, 1, 1))
    kit.sphere(0.45, (X0 + 7.5, Y0 + 2.8, 0.45), kit.mat("ball", (0.9, 0.15, 0.15), 0.4))
    rnd = random.Random(2)
    for k, (x, y) in enumerate(((-24, 18), (24, 20), (-30, 8), (30, 6), (-20, 38), (22, 40))):
        props.tree(X0 + x, Y0 + y, 0.0, 1.5, palette=[(0.25, 0.55, 0.2), (0.3, 0.62, 0.24), (0.2, 0.48, 0.18)], seed=k)
    for k, sx in enumerate((-1, 1)):                                           # houses at the sides
        props.box((10, 9, 7), (X0 + sx * 34, Y0 + 30, 3.5), props.tex("plaster", (0.95, 0.75, 0.8) if sx < 0 else (0.98, 0.9, 0.6)), 0.05)
    for k in range(4):                                                         # backpacks + kid stuff
        kit.box((0.9, 0.6, 1.1), (X0 - 3 + k * 1.3, Y0 - 6 + (k % 2), 0.55), kit.mat(f"bag{k}", cols[k], 0.6), bevel=0.15)


def stage():
    S = rblx.Stage("toon", "day", sets=())
    S.allow_close = set()
    sc = bpy.context.scene
    looks._render_common(0.0)
    for o in bpy.data.objects:                                                 # warm afternoon sun, soft shadows
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.rotation_euler = (R(58), 0, R(-35))
            o.data.color = (1.0, 0.9, 0.76)
            o.data.energy = 4.2
            o.data.angle = R(4)
    looks._world((0.3, 0.5, 0.9), 0.75, top=(0.08, 0.25, 0.75))
    return S


def kids(S):
    out = []
    for n, (x, y), yaw in (("Milo", (-4.5, -3), 30), ("Rio", (-6.5, 1.5), 40), ("Juno", (-1.5, 2.5), -10), ("Dev", (2, 4), -30)):
        out.append(place(S, n, (X0 + x, Y0 + y), yaw, "smile"))
    allow(S, *[c.name for c in out])
    return out


def s01(k, F):
    S = stage()
    school()
    playground()
    kids(S)
    S.cam_at(V((X0 + 8, Y0 - 9, 1.6)), V((X0 - 0.5, Y0 + 8, 7.5)), lens=20, fstop=6.0, allow_close=True)
    return S


def s02(k, F):
    S = stage()
    school()
    playground()
    c = place(S, "Milo", (X0 - 1, Y0 - 4), 15, os.environ.get("TT_EXPR", "laugh"))
    allow(S, c.name)
    sh = c.meta["shoulder"] * c.root.scale.z
    head = c.world((0, 0, sh + 0.8))
    S.cam_at(c.world((0.8, 4.6, sh + 0.2)), head + V((0, 0, -0.4)), lens=26, fstop=2.0, allow_close=True)
    return S


SHOTS = {1: s01, 2: s02}
