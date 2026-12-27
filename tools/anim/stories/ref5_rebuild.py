"""Shot-for-shot rebuild of the first 5 s of the 'everyone has a colour' reference (camera, framing, movement
and cut timing), with our R6Kid cast and our own words. 30 fps, 150 frames over 5 shots:
  1 (45f) ground-level camera dollying back as 3 kids sprint at it, colour trails streaming behind them
  2 (30f) the yellow kid runs into the lens; a yellow ribbon wipes the frame (transition)
  3 (25f) drone over a dense rainbow-roof town, river in front, clock tower behind
  4 (20f) flat front shot: baker behind a counter, arms kneading
  5 (30f) dad walks toward camera across the lawn in front of his house
"""
import math
import random

import bpy

import rbx2
import town4
import town5
from r6kid import R6Kid
from stories.r6_test import cam

R = math.radians


def ribbon(points, colour, width=1.6, f0=1, f1=40, name="rib"):
    """Flat glowing trail along points, growing from the first point to the last between f0 and f1."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.extrude = width / 2
    cu.bevel_depth = 0.0
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(town4.m(f"rib{colour}", colour, 0.4, emit=0.35))
    cu.bevel_factor_start = 0.0
    cu.bevel_factor_end = 0.0
    cu.keyframe_insert("bevel_factor_end", frame=f0)
    cu.bevel_factor_end = 1.0
    cu.keyframe_insert("bevel_factor_end", frame=f1)
    for fc in cu.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    return ob


def runner(name, top, hair, style, iris, x, y0, y1, F, seed, expr="happy"):
    k = R6Kid(name, top=top, hair=hair, hair_style=style, iris=iris, seed=seed, pants=(0.25, 0.32, 0.6),
              exprs=(expr, "laugh", "smile", "blink"))
    k.walk(1, F, (x, y0, 0.3), (x, y1, 0.3), run=True)
    k.set_face(1, expr)
    return k


def s01(kit, F):
    town5.overcast()
    town4.build(("lane",))
    kids = [("yel", (0.98, 0.82, 0.18), (0.95, 0.75, 0.25), "curly", "brown", 0.0, 24),
            ("red", (0.9, 0.18, 0.18), (0.85, 0.3, 0.15), "spiky", "green", -3.2, 30),
            ("blu", (0.2, 0.4, 0.95), (0.15, 0.3, 0.85), "spiky", "blue", 3.0, 28)]
    for i, (n, top, hair, st, iris, x, y0) in enumerate(kids):
        y1 = y0 - 26
        runner(n, top, hair, st, iris, x, y0, y1, F, i, "laugh" if i == 0 else "happy")
        # trail: starts far up the lane, follows the runner's path at chest height, swirls a little
        pts = [(x + math.sin(t * 2.2 + i) * 0.6, y0 + 30 - t * (30 + 26) / 6, 3.0 + math.sin(t * 1.7) * 0.4)
               for t in range(7)]
        ribbon(pts, top, 1.9, 1, F, f"rib_{n}")
    c, t = cam((0.4, -1.0, 1.1), (0.0, 20, 3.2), lens=16, fstop=8)
    c.keyframe_insert("location", frame=1)
    c.location = (0.3, -6.5, 1.0)
    c.keyframe_insert("location", frame=F)
    c.rotation_mode = "XYZ"
    return None


def s02(kit, F):
    town5.overcast()
    town4.build(("lane",))
    k = runner("yel", (0.98, 0.82, 0.18), (0.95, 0.75, 0.25), "curly", "brown", 0.0, 10, -6, F, 0, "laugh")
    k.set_face(int(F * 0.45), "happy")
    ribbon([(0, 40, 3), (0.3, 25, 3.1), (-0.2, 12, 3.0), (0, 2, 3.2), (0.5, -4, 3.4)],
           (0.98, 0.82, 0.18), 2.2, 1, F)
    # yellow wipe sweeping across the lens in the last third
    w = town4.box((12, 0.3, 30), (-14, -9.6, 4), town4.m("wipe", (0.98, 0.82, 0.18), 0.4, emit=0.4), 0)
    w.keyframe_insert("location", frame=int(F * 0.6))
    w.location.x = 2.0
    w.keyframe_insert("location", frame=F)
    c, t = cam((0.2, -3.5, 3.6), (0.0, 6, 4.0), lens=22, fstop=2.8)
    c.keyframe_insert("location", frame=1)
    c.location = (0.2, -10, 3.4)
    c.keyframe_insert("location", frame=F)
    t.keyframe_insert("location", frame=1)
    t.location = (0.0, -2, 4.2)
    t.keyframe_insert("location", frame=F)
    return None


ROOFC = [(0.95, 0.2, 0.25), (0.2, 0.45, 0.95), (0.98, 0.8, 0.15), (0.3, 0.8, 0.35), (0.95, 0.45, 0.8),
         (0.6, 0.3, 0.9), (0.2, 0.8, 0.9), (0.98, 0.55, 0.15), (0.95, 0.95, 0.95)]


def rainbow_town(seed=3):
    r = random.Random(seed)
    town4.box((900, 900, 1), (0, 0, -0.55), town4.m("g5", (0.45, 0.8, 0.3), 0.9, "grass", scale=0.3), 0)
    # river in front, main street up the middle, clock tower at the end
    town4.box((600, 26, 0.4), (0, -40, -0.1), town4.m("river", (0.25, 0.7, 0.95), 0.08), 0)
    town4.box((10, 26, 1.2), (0, -40, 0.6), town4.m("bridge", (0.92, 0.9, 0.85), 0.7), 0.1)
    town4.box((9, 300, 0.3), (0, 120, 0.05), town4.m("lanecobble", (0.86, 0.76, 0.74), 0.75, "cobble"), 0)
    # one mesh per colour (wall + roof), linked duplicates for hundreds of houses
    meshes = []
    for ci, col in enumerate(ROOFC):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
        body = bpy.context.object
        body.scale = (8, 8, 6); body.location.z = 3
        bpy.ops.object.transform_apply(location=True, scale=True)
        body.data.materials.append(town4.m(f"hw{ci}", tuple(0.75 + 0.25 * c for c in col), 0.8))
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=6.6, depth=5, location=(0, 0, 8.5),
                                        rotation=(0, 0, R(45)))
        roof = bpy.context.object
        roof.scale = (1.0, 1.0, 1.0)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        roof.data.materials.append(town4.m(f"hr{ci}", col, 0.55))
        bpy.ops.object.select_all(action="DESELECT")
        body.select_set(True); roof.select_set(True)
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.join()
        meshes.append(body.data)
        bpy.data.objects.remove(body)
    for gx in range(-14, 15):
        for gy in range(-2, 30):
            if abs(gx) < 1:
                continue
            x = gx * 11 + r.uniform(-1.2, 1.2) + (4 if gx > 0 else -4)
            y = gy * 11 + r.uniform(-1.2, 1.2)
            o = bpy.data.objects.new("h", r.choice(meshes))
            bpy.context.collection.objects.link(o)
            o.location = (x, y, 0)
            o.rotation_euler.z = R(r.choice([0, 90]))
            s = r.uniform(0.8, 1.15)
            o.scale = (s, s, s * r.uniform(0.9, 1.4))
    for k in range(60):
        town4.tree(r.uniform(-170, 170), r.uniform(-25, 330), r, r.uniform(1.0, 1.6))
    town4.cyl(5, 60, (0, 335, 30), town4.m("towerw", (0.95, 0.94, 0.9), 0.7), 16)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=6, depth=14, location=(0, 335, 67))
    bpy.context.object.data.materials.append(town4.m("towerr", (0.25, 0.45, 0.9), 0.5))
    town4.hills(r)


def s03(kit, F):
    town5.overcast()
    rainbow_town()
    c, t = cam((0, -95, 95), (0, 120, 0), lens=30, fstop=32)
    c.keyframe_insert("location", frame=1)
    c.location = (0, -75, 82)
    c.keyframe_insert("location", frame=F)
    return None


def s04(kit, F):
    town5.overcast()
    town4.box((60, 2, 30), (0, 6, 15), town4.m("bwall", (0.75, 0.22, 0.2), 0.85, "brick", scale=0.6), 0)
    town4.box((60, 60, 1), (0, 0, -0.5), town4.m("tilef", (0.85, 0.82, 0.78), 0.8), 0)
    # shop front: awning, arched yellow door, counter with dough
    for k in range(14):
        col = (0.9, 0.15, 0.15) if k % 2 == 0 else (0.98, 0.98, 0.98)
        town4.box((1.5, 3.0, 0.2), (-10.5 + k * 1.5, 3.8, 10.5), town4.m(f"awn{k%2}", col, 0.7), 0.02, rotx=R(-22))
    town4.box((5, 0.6, 8), (-9, 4.8, 4), town4.m("ydoor", (0.98, 0.78, 0.2), 0.6), 0.2)
    town4.box((18, 3, 3.6), (0, -1.2, 1.8), town4.m("counter", (0.98, 0.98, 0.98), 0.6), 0.08)
    for i in range(8):
        col = (0.95, 0.35, 0.4) if i % 2 else (0.98, 0.95, 0.92)
        town4.ball(0.8, (-5.6 + i * 1.6, -1.2, 4.0), town4.m(f"dough{i%2}", col, 0.7), 2, scale=(1, 1, 0.5))
    b = R6Kid("baker", top=(0.97, 0.97, 0.97), pants=(0.9, 0.15, 0.15), hair=(0.2, 0.15, 0.12),
              hair_style="bowl", iris="brown", seed=8, exprs=("smile", "happy", "blink"))
    b.place(1, (0, 1.2, 0), 180)
    town4.cyl(1.0, 1.6, (0, 1.2, 8.4), town4.m("chefhat", (1, 1, 1), 0.7), 16)
    for f in range(1, F + 1, 5):
        up = (f // 5) % 2
        b.pose(f, arm_l=(-55 if up else -35, 0, 8), arm_r=(-35 if up else -55, 0, 8), el_l=20, el_r=20,
               chest=(4, 0, 4 if up else -4), head=(0, 0, 6 if up else -6))
    b.set_face(1, "smile")
    c, t = cam((0, -16, 5.0), (0, 2, 5.0), lens=30, fstop=11)
    return None


def s05(kit, F):
    town5.overcast()
    r = random.Random(5)
    town4.box((300, 300, 1), (0, 0, -0.5), town4.m("lawn5", (0.42, 0.82, 0.25), 0.9, "grass", scale=0.3), 0)
    town4.grass_tufts(-14, 14, -10, 10, 260, r)
    town4.cottage(0, 16, R(0), r)
    town4.picket(-14, 4, -4, 4)
    town4.picket(4, 4, 14, 4)
    d = R6Kid("dad", top=(0.97, 0.97, 0.97), pants=(0.45, 0.28, 0.15), hair=(0.15, 0.85, 0.3),
              hair_style="curly", iris="green", seed=9, exprs=("neutral", "smile", "blink"))
    d.walk(1, F, (0, 6, 0), (0, -2, 0), cadence=14)
    d.set_face(1, "neutral"); d.set_face(int(F * 0.6), "smile")
    c, t = cam((0.5, -9, 4.2), (0, 3, 4.4), lens=26, fstop=5)
    c.keyframe_insert("location", frame=1)
    c.location = (0.4, -8.0, 4.3)
    c.keyframe_insert("location", frame=F)
    return None


SHOTS = {1: s01, 2: s02, 3: s03, 4: s04, 5: s05}
FRAMES = {1: 45, 2: 30, 3: 25, 4: 20, 5: 30}
