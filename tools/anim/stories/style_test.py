"""Fast-cut anime-Roblox style test (ZERO): extreme angles, saturated town, gray mood, beams, ink, landing.
Each shot ~1 s. Grading / manga frame / captions are done in post (tools/anim/style_post.py)."""
import math
import random

import bpy
from mathutils import Vector

import rbx2
import rbx3
import town3 as T3
from stories.rbx2_test import daylight, camera


def kai(loc=(0, 0, 0.3), yaw=0.0, exprs=("calm", "determined", "shocked", "power", "angry", "blink")):
    return rbx3.Hero("kai", loc, yaw, skin=(1.0, 0.8, 0.64), hair=(0.92, 0.94, 0.98), shirt=(0.10, 0.10, 0.12),
                     coat=(0.10, 0.11, 0.14), coat_inner=(0.15, 0.6, 0.9), pants=(0.10, 0.10, 0.12), iris="cyan",
                     hair_style="wild", exprs=exprs, seed=3, neon=(0.2, 0.85, 1.0))


def look(F):
    daylight()
    sc = bpy.context.scene
    sc.eevee.use_motion_blur = True
    sc.eevee.motion_blur_shutter = 0.6
    sc.view_settings.exposure = -0.15
    sun = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    for s in sun:
        s.data.energy = 4.0


def town():
    return T3.street(y0=-25, y1=95, near_until=45)


def keycam(cam, f, loc, tgt=None):
    cam.location = loc
    cam.keyframe_insert("location", frame=f)


X = T3.ROAD / 2 + 2.2


def s01(k, F):
    """Aerial: the whole town, fast dive toward Kai on the sidewalk."""
    look(F); town()
    h = kai((X, 14, 0.3)); h.walk(1, F, (X, 14, 0.3), (X, 10, 0.3))
    tgt = rbx2.piv((X, 12, 0), name="t")
    cam = camera((X - 6, -18, 70), (X, 20, 0), lens=30, fstop=16, focus=tgt)
    keycam(cam, 1, (X - 6, -18, 70)); keycam(cam, F, (X - 1, 2, 22))


def s02(k, F):
    """Worm's-eye: boots stepping right over the camera."""
    look(F); town()
    h = kai((X, 8, 0.3)); h.walk(1, F, (X, 8, 0.3), (X, 2.6, 0.3), cadence=16)
    h.set_face(1, "determined")
    tgt = rbx2.piv((X, 2.5, 1), name="t")
    cam = camera((X + 0.4, -0.6, 0.45), (X, 6, 5.5), lens=16, fstop=2.8, focus=tgt)
    keycam(cam, 1, (X + 0.4, -0.6, 0.45)); keycam(cam, F, (X + 0.3, -0.2, 0.4))


def s03(k, F):
    """Face close-up: calm, then SNAP to shocked with a punch-in."""
    look(F); town()
    h = kai((X, 6, 0.3), yaw=math.radians(-15))
    h.set_face(1, "calm"); h.blinks(1, 10)
    h.set_face(12, "shocked")
    h.pose(1, head=(0, 0, 0)); h.pose(12, head=(-8, 0, 6), chest=(-4, 0, 0))
    tgt = rbx2.piv((X, 6, 6.4), name="t")
    cam = camera((X - 2.0, -2.5, 6.6), (X, 6, 6.3), lens=42, fstop=1.8, focus=tgt)
    keycam(cam, 1, (X - 2.0, -2.5, 6.6)); keycam(cam, 11, (X - 1.9, -2.0, 6.6)); keycam(cam, 14, (X - 1.4, 0.6, 6.5))
    keycam(cam, F, (X - 1.35, 0.9, 6.5))


def s04(k, F):
    """Drained town (graded gray in post): slow aerial over the rooftops."""
    look(F); town()
    tgt = rbx2.piv((0, 40, 0), name="t")
    cam = camera((-25, -5, 32), (0, 40, 0), lens=26, fstop=16, focus=tgt)
    keycam(cam, 1, (-25, -5, 32)); keycam(cam, F, (-18, 4, 30))


def _beam(base, top, F, f0, colors=((1, 1, 1), (0.3, 0.9, 1.0), (0.9, 0.4, 1.0))):
    base, top = Vector(base), Vector(top)
    d = top - base
    L = d.length
    objs = []
    for i, c in enumerate(colors):
        r = (0.25, 0.6, 1.0)[i]
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=L, vertices=24, location=base + d / 2)
        o = bpy.context.object
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        m = bpy.data.materials.new("beam")
        m.use_nodes = True
        m.blend_method = "BLEND"
        m.shadow_method = "NONE"
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Emission Color"].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = (30, 12, 6)[i]
        b.inputs["Alpha"].default_value = (1.0, 0.55, 0.3)[i]
        o.data.materials.append(m)
        o.scale = (0.01, 0.01, 1)
        o.keyframe_insert("scale", frame=f0)
        o.scale = (1.3, 1.3, 1)
        o.keyframe_insert("scale", frame=f0 + 4)
        o.scale = (1, 1, 1)
        o.keyframe_insert("scale", frame=f0 + 8)
        objs.append(o)
    bpy.ops.object.light_add(type="POINT", location=base + Vector((0, -1.5, 2)))
    L_ = bpy.context.object
    L_.data.color = (0.5, 0.9, 1.0); L_.data.shadow_soft_size = 2
    L_.data.energy = 0; L_.data.keyframe_insert("energy", frame=f0)
    L_.data.energy = 6000; L_.data.keyframe_insert("energy", frame=f0 + 4)
    return objs


def _swirl(center, F, n=10, color=(0.4, 0.95, 1.0), seed=1):
    r = random.Random(seed)
    g = rbx3.glow_mat(color, 12)
    for i in range(n):
        cv = bpy.data.curves.new("arc", "CURVE")
        cv.dimensions = "3D"
        cv.bevel_depth = r.uniform(0.03, 0.07)
        sp = cv.splines.new("POLY")
        m = 14
        sp.points.add(m - 1)
        rad = r.uniform(1.8, 3.2)
        z0 = r.uniform(0.5, 6.5)
        a0 = r.uniform(0, 6.28)
        for j, p in enumerate(sp.points):
            a = a0 + j * 0.16
            p.co = (math.cos(a) * rad, math.sin(a) * rad, z0 + j * 0.05, 1)
        ob = bpy.data.objects.new("arc", cv)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(g)
        ob.location = center
        sp_ = r.uniform(0.25, 0.45) * (1 if i % 2 else -1)
        ob.rotation_euler = (0, 0, 0)
        ob.keyframe_insert("rotation_euler", frame=1)
        ob.rotation_euler = (0, 0, sp_ * F)
        ob.keyframe_insert("rotation_euler", frame=F)
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def s05(k, F):
    """Power: Kai powers up in the street, a beam shoots into the sky, light ribbons swirl. Low orbit."""
    look(F); town()
    h = kai((X - 4, 20, 0.3), yaw=math.radians(10))
    h.set_face(1, "determined"); h.set_face(10, "power")
    h.power_up(1, 10)
    h.pose(12, arm_r=(0, 0, 165), el_r=10, arm_l=(12, 0, 30), el_l=35, head=(-18, 0, 0), chest=(-8, 0, 0),
           leg_l=-10, leg_r=10, kn_l=12, kn_r=12)
    h.cloth(1, F, wind=2.0, speed=0.6)
    _beam((X - 4 + 1.2, 20, 8.5), (X - 4 + 3, 26, 90), F, 10)
    _swirl((X - 4, 20, 0.3), F)
    tgt = rbx2.piv((X - 4, 20, 5), name="t")
    cam = camera((X - 1, 9, 1.0), (X - 4, 20, 6.5), lens=20, fstop=2.8, focus=tgt)
    keycam(cam, 1, (X - 1, 9, 1.0)); keycam(cam, F, (X - 8.5, 10.5, 1.4))


def s06(k, F):
    """Manga frame source: power pose against white (thresholded to black ink + speed lines in post)."""
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("white"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    bpy.ops.object.light_add(type="SUN"); bpy.context.object.data.energy = 0.0
    h = kai((0, 0, 0), exprs=("power", "blink"))
    h.set_face(1, "power")
    h.pose(1, arm_r=(-70, 0, 20), el_r=20, arm_l=(20, 0, 40), el_l=60, head=(-10, 0, -10), chest=(4, 0, -20),
           leg_l=-25, leg_r=20, kn_l=25, kn_r=10)
    h.pose(F, arm_r=(-85, 0, 18), el_r=5, arm_l=(25, 0, 45), el_l=70, head=(-12, 0, -12), chest=(6, 0, -24),
           leg_l=-28, leg_r=22, kn_l=28, kn_r=10)
    h.cloth(1, F, wind=2.5, speed=1.0)
    tgt = rbx2.piv((0, 0, 4), name="t")
    cam = camera((-2.5, -12, 2.0), (0, 0, 4.4), lens=28, fstop=22, focus=tgt)
    keycam(cam, 1, (-2.5, -12, 2.0)); keycam(cam, F, (-2.0, -10.5, 1.9))


def _tentacle(base, tip, F, f0, f1, seed, thick=0.35):
    r = random.Random(seed)
    cv = bpy.data.curves.new("ink", "CURVE")
    cv.dimensions = "3D"
    cv.bevel_depth = thick
    cv.bevel_resolution = 3
    cv.use_fill_caps = True
    sp = cv.splines.new("NURBS")
    n = 9
    sp.points.add(n - 1)
    base, tip = Vector(base), Vector(tip)
    for j, p in enumerate(sp.points):
        t = j / (n - 1)
        q = base.lerp(tip, t)
        q += Vector((math.sin(t * 7 + seed) * 1.4, math.cos(t * 5 + seed) * 0.8, math.sin(t * 3) * 1.2)) * t
        p.co = (*q, 1)
        p.radius = 1.0 - 0.85 * t
    sp.use_endpoint_u = True
    sp.order_u = 4
    ob = bpy.data.objects.new("ink", cv)
    bpy.context.collection.objects.link(ob)
    m = bpy.data.materials.new("inkm")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.01, 0.01, 0.015, 1)
    b.inputs["Roughness"].default_value = 0.12
    ob.data.materials.append(m)
    cv.bevel_factor_end = 0.0
    cv.keyframe_insert("bevel_factor_end", frame=f0)
    cv.bevel_factor_end = 1.0
    cv.keyframe_insert("bevel_factor_end", frame=f1)
    return ob


def s07(k, F):
    """Ink: black tentacles burst out of the street toward Kai; he braces."""
    look(F); town()
    h = kai((X - 3, 14, 0.3), yaw=math.radians(180), exprs=("angry", "shocked", "blink"))
    h.set_face(1, "shocked"); h.set_face(14, "angry")
    h.fight_stance(1); h.fight_stance(F)
    h.cloth(1, F, wind=1.8, speed=0.8)
    r = random.Random(4)
    for i in range(9):
        a = -1.2 + i * 0.3
        _tentacle((X - 3 + math.sin(a) * 9, 26 + r.uniform(-2, 3), 0), (X - 3 + math.sin(a) * 1.5, 15.5, 3 + r.uniform(0, 4)),
                  F, 1 + i, 14 + i * 2, seed=i, thick=r.uniform(0.3, 0.55))
    tgt = rbx2.piv((X - 3, 14, 5), name="t")
    cam = camera((X - 4.5, 6, 3.2), (X - 3, 22, 4.5), lens=22, fstop=4, focus=tgt)
    keycam(cam, 1, (X - 4.5, 6, 3.2)); keycam(cam, F, (X - 4.0, 8.5, 2.8))


def s08(k, F):
    """Landing: Kai drops from the sky, slams down in a crouch, dust ring, stands. Low medium."""
    look(F); town()
    h = kai((X - 4, 12, 30), exprs=("determined", "smirk", "blink"))
    h.set_face(1, "determined"); h.set_face(int(F * 0.7), "smirk")
    rbx2.Kid._k(h.root, 1, loc=(X - 4, 12, 30))
    rbx2.Kid._k(h.root, 9, loc=(X - 4, 12, 0.3))
    h.pose(1, arm_l=(-20, 0, 40), arm_r=(-20, 0, 40), el_l=30, el_r=30, leg_l=-10, leg_r=10)
    h.pose(9, kn_l=70, kn_r=70, leg_l=-60, leg_r=-25, arm_l=(20, 0, 50), arm_r=(-40, 0, 20), el_l=40, el_r=70,
           chest=(25, 0, 0), head=(10, 0, 0))
    rbx2.Kid._k(h.root, 10, loc=(X - 4, 12, -0.9))
    rbx2.Kid._k(h.root, 20, loc=(X - 4, 12, -0.9))
    h.pose(20, kn_l=70, kn_r=70, leg_l=-60, leg_r=-25, arm_l=(20, 0, 50), arm_r=(-40, 0, 20), el_l=40, el_r=70,
           chest=(25, 0, 0), head=(-5, 0, 0))
    rbx2.Kid._k(h.root, 30, loc=(X - 4, 12, 0.3))
    h.pose(30, head=(-4, 0, -6), arm_l=(0, 0, 8), arm_r=(0, 0, 8))
    h.cloth(1, F, wind=1.2, speed=0.8)
    dm = bpy.data.materials.new("dust"); dm.use_nodes = True; dm.blend_method = "BLEND"
    db = dm.node_tree.nodes["Principled BSDF"]
    db.inputs["Base Color"].default_value = (0.85, 0.85, 0.85, 1); db.inputs["Alpha"].default_value = 0.6
    for i in range(14):
        a = i / 14 * 6.28
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.6, location=(X - 4, 12, 0.6))
        d = bpy.context.object; d.data.materials.append(dm)
        d.scale = (0.01,) * 3; d.keyframe_insert("scale", frame=9); d.keyframe_insert("location", frame=9)
        d.scale = (1.6,) * 3; d.location = (X - 4 + math.cos(a) * 4.5, 12 + math.sin(a) * 4.5, 0.9)
        d.keyframe_insert("scale", frame=22); d.keyframe_insert("location", frame=22)
        d.scale = (0.01,) * 3; d.keyframe_insert("scale", frame=34)
    tgt = rbx2.piv((X - 4, 12, 3), name="t")
    cam = camera((X - 1.5, 2.5, 1.6), (X - 4, 12, 3.0), lens=24, fstop=3.5, focus=tgt)
    keycam(cam, 1, (X - 1.5, 2.5, 1.6)); keycam(cam, 9, (X - 1.5, 2.5, 1.6)); keycam(cam, 11, (X - 1.4, 3.0, 1.4))
    keycam(cam, F, (X - 1.8, 4.2, 1.8))


SHOTS = {1: s01, 2: s02, 3: s03, 4: s04, 5: s05, 6: s06, 7: s07, 8: s08}
