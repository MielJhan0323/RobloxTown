"""Rebuild of the reference's opening (camera, cuts, acting, set dressing) with our R6Kid in our own living room.
Shots (30 fps): 1 spin-to-camera (24f), 2 jump V (18f), 3 push-in close-up with face swaps (30f),
4 medium sway (16f), 5 low angle run at camera (22f).
"""
import math
import random

import bpy

import rbx2
import town4
from town4 import m, box, cyl, ball
from r6kid import R6Kid
from stories.r6_test import cam

R = math.radians
BULBS = [(1.0, 0.2, 0.2), (0.2, 1.0, 0.3), (0.25, 0.5, 1.0), (1.0, 0.85, 0.2), (1.0, 0.4, 0.9)]


def light_setup():
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Filmic"
    sc.view_settings.look = "Medium High Contrast"
    ee = sc.eevee
    ee.use_gtao = True; ee.gtao_distance = 2.5
    ee.use_soft_shadows = True
    ee.use_bloom = True; ee.bloom_intensity = 0.06; ee.bloom_threshold = 0.9
    ee.use_motion_blur = True; ee.motion_blur_shutter = 0.25
    w = bpy.data.worlds.new("room"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.42, 0.36, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    for loc, e, col, size in [((-6, -14, 14), 3200, (1.0, 0.86, 0.7), 10), ((9, -10, 10), 1200, (0.85, 0.88, 1.0), 8),
                              ((0, 6, 14), 900, (1.0, 0.8, 0.6), 6)]:
        bpy.ops.object.light_add(type="AREA", location=loc)
        L = bpy.context.object
        L.data.energy = e; L.data.color = col; L.data.size = size
        d = -L.location
        L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def garland(x0, x1, y, z, sag=0.6, n=26):
    wire = m("wire", (0.1, 0.25, 0.12), 0.6)
    for i in range(n):
        t = i / (n - 1)
        x = x0 + (x1 - x0) * t
        zz = z - sag * math.sin(math.pi * t)
        box((abs(x1 - x0) / n + 0.05, 0.08, 0.08), (x, y, zz), wire, 0)
        c = BULBS[i % len(BULBS)]
        ball(0.26, (x, y - 0.1, zz - 0.3), m(f"bulb{i % 5}", c, 0.3, emit=6.0), 1, scale=(1, 1, 1.4))


def xmas_tree(x, y, s=1.0):
    r = random.Random(4)
    cyl(0.4 * s, 1.5 * s, (x, y, 0.75 * s), m("trunk", (0.4, 0.25, 0.12), 0.8), 10)
    g = m("pine", (0.12, 0.42, 0.2), 0.8)
    for k, (rad, z) in enumerate([(3.0, 2.6), (2.4, 4.4), (1.8, 6.0), (1.1, 7.4)]):
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=rad * s, depth=2.6 * s, location=(x, y, z * s))
        bpy.context.object.data.materials.append(g)
        for j in range(7):
            a = r.uniform(0, 2 * math.pi)
            rr = rad * s * 0.75
            ball(0.26 * s, (x + math.cos(a) * rr, y + math.sin(a) * rr, (z - 0.7) * s),
                 m(f"orn{j % 4}", [(0.9, 0.1, 0.15), (0.95, 0.75, 0.2), (0.2, 0.4, 0.95), (0.95, 0.95, 0.95)][j % 4],
                   0.15, emit=0.3), 2)
    bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.6 * s, radius2=0.0, depth=0.25 * s, location=(x, y - 0.1, 8.9 * s),
                                    rotation=(R(90), 0, 0))
    bpy.context.object.data.materials.append(m("star", (1.0, 0.85, 0.2), 0.3, emit=5.0))


def present(x, y, w, h, col, ribbon):
    box((w, w, h), (x, y, h / 2), m(f"pres{col}", col, 0.5), 0.05)
    rb = m(f"rib{ribbon}", ribbon, 0.4)
    box((w + 0.04, 0.25, h + 0.04), (x, y, h / 2), rb, 0)
    box((0.25, w + 0.04, h + 0.04), (x, y, h / 2), rb, 0)


def living_room():
    light_setup()
    # floor, rug, back wall, side wall
    box((60, 40, 1), (0, 0, -0.5), m("wood", (0.55, 0.36, 0.22), 0.6, "plank", scale=0.6), 0)
    cyl(7, 0.08, (0, -2, 0.04), m("rug", (0.75, 0.12, 0.15), 0.9), 32)
    cyl(5.5, 0.1, (0, -2, 0.05), m("rug2", (0.95, 0.85, 0.7), 0.9), 32)
    box((60, 1, 24), (0, 8, 12), m("wallp", (0.55, 0.62, 0.45), 0.85), 0)
    box((60, 1.1, 2.0), (0, 7.9, 1.0), m("skirting", (0.95, 0.93, 0.88), 0.6), 0)
    box((60, 2, 1.0), (0, 7.5, 16.5), m("beam", (0.45, 0.28, 0.15), 0.7, "plank"), 0)
    # brick chimney with fireplace and stockings
    box((8, 2.4, 24), (-15, 6.6, 12), m("brickc", (0.62, 0.22, 0.17), 0.85, "brick", scale=2.5), 0.05)
    box((5, 1, 4), (-15, 5.4, 2), m("hearth", (0.08, 0.06, 0.05), 0.9), 0)
    box((9, 1.4, 0.6), (-15, 5.2, 4.5), m("mantel", (0.95, 0.93, 0.88), 0.6), 0.05)
    for i, sx in enumerate((-17, -13)):
        box((1.3, 0.5, 2.2), (sx, 4.6, 3.2), m(f"stock{i}", (0.9, 0.1, 0.12), 0.8), 0.15)
        box((1.5, 0.6, 0.6), (sx, 4.55, 4.2), m("fur", (0.98, 0.98, 0.98), 0.9), 0.15)
    # night window with moon and red curtains
    box((8, 0.4, 7), (3, 7.4, 9), m("night", (0.05, 0.1, 0.35), 0.3, emit=0.6), 0)
    ball(0.9, (4.6, 7.1, 10.6), m("moon", (1, 1, 0.95), 0.3, emit=4), 2)
    trim = m("wtrim", (0.97, 0.97, 0.95), 0.5)
    for zz in (5.4, 12.6):
        box((8.6, 0.6, 0.4), (3, 7.1, zz), trim, 0.03)
    for xx in (-1.1, 3, 7.1):
        box((0.35, 0.6, 7.4), (xx, 7.1, 9), trim, 0.03)
    box((8.6, 0.6, 0.35), (3, 7.1, 9), trim, 0.03)
    for sx in (-1.9, 7.9):
        box((1.4, 0.6, 9), (sx, 6.9, 8.6), m("curtain", (0.75, 0.08, 0.1), 0.9), 0.3)
    # clock, framed picture, hanging stars, garlands
    cyl(1.3, 0.25, (11, 7.3, 11), m("clockrim", (0.5, 0.35, 0.15), 0.5), 32, (R(90), 0, 0))
    cyl(1.1, 0.27, (11, 7.25, 11), m("clockf", (0.98, 0.96, 0.9), 0.5), 32, (R(90), 0, 0))
    box((3.5, 0.3, 2.6), (12, 7.4, 6.5), m("frame", (0.35, 0.22, 0.12), 0.6), 0.05)
    box((3.0, 0.32, 2.1), (12, 7.35, 6.5), m("pic", (0.4, 0.65, 0.85), 0.7), 0)
    for i, (x, z) in enumerate([(-3, 14.5), (1, 15), (6, 14.2), (9, 15)]):
        bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.5, radius2=0, depth=0.15, location=(x, 6.5, z),
                                        rotation=(R(90), 0, 0))
        bpy.context.object.data.materials.append(m("gstar", (1.0, 0.8, 0.2), 0.3, emit=2.0))
    garland(-14, 14, 7.1, 13.6)
    garland(-19, -11, 5.0, 5.2, 0.3, 12)
    # tree and presents, ornaments on the floor
    xmas_tree(-6.2, 4.0, 0.95)
    for x, y, w, h, c, rb in [(-4.2, 2.0, 1.6, 1.3, (0.2, 0.45, 0.9), (0.95, 0.95, 0.95)),
                              (-8.0, 1.8, 1.3, 1.0, (0.9, 0.15, 0.15), (0.95, 0.8, 0.2)),
                              (-5.8, 0.8, 1.1, 0.9, (0.2, 0.7, 0.35), (0.9, 0.15, 0.2)),
                              (9, 2, 1.8, 1.4, (0.95, 0.8, 0.2), (0.9, 0.15, 0.2)),
                              (11, 1, 1.2, 1.0, (0.9, 0.15, 0.15), (0.95, 0.95, 0.95))]:
        present(x, y, w, h, c, rb)
    for i, (x, y) in enumerate([(-3, -6), (3.5, -5), (1.5, -7.5)]):
        ball(0.3, (x, y, 0.3), m(f"orn{i}", [(0.9, 0.1, 0.15), (0.95, 0.75, 0.2), (0.2, 0.4, 0.95)][i], 0.15), 2)


def kid():
    rbx2.FACES = rbx2.ROOT / "output" / "models" / "r6" / "faces"      # big cartoon decal eyes (reference look)
    k = R6Kid("ethan", skin=(1.0, 0.86, 0.72), hair=(0.38, 0.22, 0.12), top=(0.85, 0.08, 0.1),
              pants=(0.12, 0.2, 0.48), shoes=(0.95, 0.95, 0.95), hair_style="spiky", iris="toon", seed=3,
              exprs=("grin", "laugh", "shocked", "yell", "scared", "squint", "smile", "blink"))
    return k


def s01(kit, F):
    living_room()
    k = kid()
    k.place(1, (0, 0, 0), 180)        # facing away
    k.place(10, None, 70)
    k.place(16, None, -12)
    k.place(F, None, 0)               # facing camera (overshoot then settle)
    k.pose(1, arm_l=(0, 0, 10), arm_r=(0, 0, 10))
    k.pose(12, arm_l=(-20, 0, 70), arm_r=(-20, 0, 70), chest=(0, 0, 10))
    k.pose(F, arm_l=(-10, 0, 55), arm_r=(-10, 0, 55), leg_l=-6, leg_r=6, chest=(-6, 0, 0), head=(-8, 0, 6))
    k.set_face(1, "smile"); k.set_face(14, "grin")
    cam((0.5, -10.5, 4.6), (0, 2, 4.4), lens=36, fstop=4)
    return None


def s02(kit, F):
    living_room()
    k = kid()
    k.place(1, (0, 0, 0), 0)
    k.place(4, (0, 0, -0.35), 0)
    k.place(10, (0, 0, 2.2), 0)
    k.place(F, (0, 0, 1.6), 0)
    k.pose(1, arm_l=(-10, 0, 55), arm_r=(-10, 0, 55))
    k.pose(4, arm_l=(20, 0, 20), arm_r=(20, 0, 20), kn_l=30, kn_r=30, leg_l=-25, leg_r=-25, chest=(18, 0, 0))
    k.pose(9, arm_l=(-170, 0, 35), arm_r=(-170, 0, 35), leg_l=-10, leg_r=10, chest=(-8, 0, 0), head=(-12, 0, 0))
    k.pose(F, arm_l=(-165, 0, 40), arm_r=(-165, 0, 40), leg_l=-14, leg_r=14)
    k.set_face(1, "grin"); k.set_face(5, "yell")
    cam((0.5, -11, 4.8), (0, 2, 5.4), lens=34, fstop=4)
    return None


def s03(kit, F):
    living_room()
    k = kid()
    k.place(1, (0, 0, 0), 0)
    for f in range(1, F + 1, 8):
        s = 1 if (f // 8) % 2 else -1
        k.pose(f, arm_l=(-30, 0, 60), arm_r=(-30, 0, 60), chest=(0, s * 7, s * 5), head=(0, s * 10, s * 6))
    k.set_face(1, "grin"); k.set_face(11, "squint"); k.set_face(21, "scared")
    c, t = cam((0.3, -15, 5.6), (0, 0, 5.5), lens=40, fstop=2.8)
    c.keyframe_insert("location", frame=1)
    c.location = (0.2, -6.6, 6.0)
    c.keyframe_insert("location", frame=8)
    c.location = (0.15, -6.0, 6.0)
    c.keyframe_insert("location", frame=F)
    return None


def s04(kit, F):
    living_room()
    k = kid()
    k.place(1, (0, -1, 0), 0)
    for f in range(1, F + 1, 4):
        s = 1 if (f // 4) % 2 else -1
        k.pose(f, arm_l=(-15, 0, 60 + 15 * s), arm_r=(-15, 0, 60 - 15 * s), leg_l=-4 * s, leg_r=4 * s,
               chest=(0, s * 10, 0), head=(0, s * 14, 0))
    k.set_face(1, "shocked")
    cam((1.5, -10.5, 4.4), (0, 1, 4.8), lens=34, fstop=4)
    return None


def s05(kit, F):
    living_room()
    k = kid()
    k.walk(1, F, (0, 4, 0), (0, -8, 0), run=True)
    for f in range(2, F, 4):
        a = 60 if (f // 4) % 2 else -60
        k.pose(f, arm_l=(-150 + a, 0, 40), arm_r=(-150 - a, 0, 40), leg_l=-35 if a > 0 else 35,
               leg_r=35 if a > 0 else -35, kn_l=25, kn_r=25, chest=(12, 0, 0))
    k.set_face(1, "scared")
    c, t = cam((0.0, -14, 1.2), (0, 0, 5.0), lens=20, fstop=4)
    c.keyframe_insert("location", frame=1)
    c.location = (0.0, -12.5, 1.6)
    c.keyframe_insert("location", frame=F)
    t.keyframe_insert("location", frame=1)
    t.location = (0, -8, 5.2)
    t.keyframe_insert("location", frame=F)
    return None


SHOTS = {1: s01, 2: s02, 3: s03, 4: s04, 5: s05}
FRAMES = {1: 24, 2: 18, 3: 30, 4: 16, 5: 22}
