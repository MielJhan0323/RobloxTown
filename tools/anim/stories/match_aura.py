"""match-aura: 1:1 recreations of two frames of the aura reference, to tune the look before an episode.
1 = two kids on cobblestones at night, low camera (ref 0:01)   2 = sparkle-eye close-up (ref 0:09)"""
import math
import os
import random

os.environ.setdefault("ITT_FACES", "aura")
import bpy
from mathutils import Vector

import kit
import props
import rblx
import looks
from cast import place
from stories.shadow_ahead import allow

V = Vector
R = math.radians
X0, Y0 = 0.0, -3400.0


def emit(name, hexc, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*looks.hx(hexc), 1)
    b.inputs["Emission Color"].default_value = (*looks.hx(hexc), 1)
    b.inputs["Emission Strength"].default_value = strength
    return m


def night_set(S):
    """Cobblestone square at night: blue-grey pavers, dark navy depth, neon arcs + bokeh behind."""
    props.box((120, 120, 0.2), (X0, Y0, -0.1), props.tex("brick", (0.09, 0.09, 0.14), 1.0, rough=0.75), 0)
    rnd = random.Random(3)
    for k in range(18):                                    # blurred glowing orbs / arcs far behind (dof turns to bokeh)
        hexc = rnd.choice(["8A2BFF", "8A2BFF", "2A45C0", "5A1FB0", "E0303A"])
        r = rnd.uniform(0.4, 1.6)
        me = bpy.data.meshes.new("orb")
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=r)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new("orb", me)
        bpy.context.scene.collection.objects.link(o)
        o.location = (X0 + rnd.uniform(-22, 22), Y0 + rnd.uniform(25, 45), rnd.uniform(2, 20))
        me.materials.append(emit("orb_" + hexc, hexc, rnd.uniform(4, 12)))
    for k in range(6):                                     # dark looming shapes (buildings) for depth
        props.box((rnd.uniform(8, 14), 6, rnd.uniform(14, 30)), (X0 - 30 + k * 12, Y0 + 55, 10),
                  kit.mat("bldg", (0.03, 0.03, 0.07), rough=0.9), 0)


def stage():
    S = rblx.Stage("toon", "night", sets=())
    S.allow_close = set()
    return S


def s01(k, F):
    S = stage()
    night_set(S)
    a = place(S, "Milo", (X0 - 1.9, Y0), 0, "smirk")
    b = place(S, "Rio", (X0 + 1.9, Y0), 0, "smile")
    allow(S, a.name, b.name)
    for c, s in ((a, 1), (b, -1)):                         # stand easy: arms down, slight turn toward each other
        c.root.rotation_euler.z += R(8 * s)
    S.cam_at(V((X0, Y0 - 11, 1.2)), V((X0, Y0, 3.4)), lens=32, fstop=2.0, allow_close=True)
    looks.mode_a(S, V((X0, Y0, 4.5)), side=-1, dist=8, key=1500)
    L = bpy.data.lights.new("backspot", "SPOT")              # strong light behind them: long shadows toward camera
    L.energy, L.color, L.spot_size, L.shadow_soft_size = 9000, (1.0, 0.85, 0.7), R(70), 0.4
    o = bpy.data.objects.new("backspot", L)
    bpy.context.scene.collection.objects.link(o)
    o.location = (X0 + 3, Y0 + 14, 9)
    o.rotation_euler = (V((X0, Y0 - 4, 0)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return S


def s02(k, F):
    S = stage()
    night_set(S)
    c = place(S, "Milo", (X0, Y0), 0, os.environ.get("TT_EXPR", "aura"))
    allow(S, c.name)
    c.root.rotation_euler.z += R(-14)
    sh = c.meta["shoulder"] * c.root.scale.z
    head = c.world((0, 0, sh + 0.75))
    S.cam_at(c.world((-1.2, 6.0, sh + 0.55)), head + V((0, 0, -0.15)), lens=60, fstop=1.8, allow_close=True)
    looks.mode_a(S, head, side=-1, dist=5.0, key=520)
    return S


SHOTS = {1: s01, 2: s02}
