"""look-ref: 1:1 rebuilds of two reference shots, to match the look (lighting, fabrics, framing, faces).

1: sunny sidewalk - camera on the ground, the giant kid's leg + hand in the left foreground, tiny dad mid-frame waving.
2: living room at night - teary close-up of the kid, tiny dad standing on his hand, warm lamp, red curtain, dark window.
"""
import math
import os

os.environ.setdefault("ITT_FACES", "ref")      # reference-style faces (faces_ref/)

import bpy
from mathutils import Vector

import kit
import props
import rblx
from cast import place
from rblx import attach, kf
from stories.shadow_ahead import _char_objs, allow
from stories.zero_1 import bright

R = math.radians
V = Vector
PACK = os.environ.get("ITT_PACK", "toon")       # toon = our own Blender-built characters
LIV = V((-3400.0, -3505.0, 0))


def stage(light="day", sets=()):
    S = rblx.Stage(PACK, light, sets=sets)
    S.allow_close = set()
    bright(S)
    return S


# ---------------------------------------------------------------- fabrics (the "design" of the reference avatars)
def knit(color):
    """Chunky ribbed knit: vertical ribs + fine noise, soft and slightly fuzzy."""
    m = bpy.data.materials.new("knit%s" % str(color))
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Sheen Weight"].default_value = 0.6 if "Sheen Weight" in b.inputs else 0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.bands_direction = "X"
    w.inputs["Scale"].default_value = 28
    w.inputs["Distortion"].default_value = 1.5
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 120
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.35
    mix.inputs[6].default_value = (*color, 1)
    nt.links.new(w.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    nt.links.new(w.outputs["Fac"], add.inputs[0]); nt.links.new(n.outputs["Fac"], add.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5
    nt.links.new(add.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def denim():
    m = bpy.data.materials.new("denim")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.bands_direction = "DIAGONAL"
    w.inputs["Scale"].default_value = 90
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (0.12, 0.2, 0.38, 1)
    r.color_ramp.elements[1].color = (0.32, 0.42, 0.62, 1)
    nt.links.new(w.outputs["Fac"], r.inputs[0])
    nt.links.new(r.outputs[0], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3
    nt.links.new(w.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def hoodie_kid(S, c, color=(0.42, 0.2, 0.62), skin=(0.95, 0.72, 0.52)):
    if PACK == "toon":
        return                                       # our own characters already wear real fabric
    """Dress a character like the reference kid: knit hoodie (torso + sleeves), denim legs, skin hands,
    ribbed cuffs, white drawstrings, white sneakers."""
    hood, jeans = knit(color), denim()
    skin_m = kit.mat("skinhand", skin, rough=0.6)
    cuff = knit(tuple(v * 0.85 for v in color))
    sh = c.meta["shoulder"]
    al = c.meta["arm_len"]

    def dress():
        heads = set(c.heads.values()) | {c.head}
        legset = set()
        for s2 in "LR":
            legset |= set(_desc(c.legs[s2]))
        for o in _char_objs(c):
            if o in heads or o.name.startswith(("Hair", "hair", "Handle")) or not o.material_slots:
                continue
            if o.name.startswith(("dress_",)):
                continue
            if any(col.name.startswith("CH_") and col.name != "CH_" + c.name for col in o.users_collection):
                continue                                   # another character riding on him (tiny dad)
            m = jeans if o in legset else hood
            for sl in o.material_slots:
                sl.link = "OBJECT"
                sl.material = m
    S.post = getattr(S, "post", []) + [dress]
    for s2, x in (("L", -1.5), ("R", 1.5)):
        hand = kit.box((1.07, 1.07, 0.9), tuple(c.world((x, 0, sh - al + 0.42))), skin_m, 0.12)
        hand.name = "dress_hand"
        cf = kit.box((1.11, 1.11, 0.3), tuple(c.world((x, 0, sh - al + 1.0))), cuff, 0.05)
        cf.name = "dress_cuff"
        for o in (hand, cf):
            attach(o, c.arms[s2])
    for dx in (-0.25, 0.25):
        st = kit.box((0.07, 0.07, 0.9), tuple(c.world((dx, 0.52, sh - 0.6))), kit.mat("string", (0.95, 0.95, 0.95)), 0.02)
        st.name = "dress_string"
        attach(st, c.body)
    for s2, x in (("L", -0.5), ("R", 0.5)):
        sn = kit.box((1.05, 1.15, 0.35), tuple(c.world((x, 0.05, 0.18))), kit.mat("sneaker", (0.96, 0.96, 0.95), rough=0.5), 0.08)
        sn.name = "dress_shoe"
        attach(sn, c.legs[s2])


def lift_hair(c, dz):
    """Push the exported hair up off the eyes so the face reads (reference kids show both eyes)."""
    bpy.context.view_layer.update()
    for o in c.head.children:
        if o.name.startswith("Handle"):
            mw = o.matrix_world.copy()
            mw.translation.z += dz
            o.matrix_world = mw


def dad_outfit(S, c):
    if PACK == "toon":
        return
    """Reference dad: teal canvas jacket over a white tee, brown trousers, dark hair."""
    jacket = props.tex("fabric", (0.2, 0.42, 0.45))
    pants = props.tex("fabric", (0.32, 0.2, 0.12))
    hair = kit.mat("dadhair", (0.06, 0.04, 0.03), rough=0.45)
    sh = c.meta["shoulder"]

    def dress():
        heads = set(c.heads.values()) | {c.head}
        legset = set()
        for s2 in "LR":
            legset |= set(_desc(c.legs[s2]))
        for o in _char_objs(c):
            if o in heads or not o.material_slots or o.name.startswith("dress_"):
                continue
            if any(col.name.startswith("CH_") and col.name != "CH_" + c.name for col in o.users_collection):
                continue
            if o.name.startswith(("Hair", "hair", "Handle")):
                m = hair
            else:
                m = pants if o in legset else jacket
            for sl in o.material_slots:
                sl.link = "OBJECT"
                sl.material = m
    S.post = getattr(S, "post", []) + [dress]
    bpy.context.view_layer.update()                                    # tee + lapels sized off the (scaled) torso
    pts = [c.body.matrix_world @ V(q) for q in c.body.bound_box]
    fwd = (c.world((0, 1, 0)) - c.pos).normalized()
    rgt = (c.world((1, 0, 0)) - c.pos).normalized()
    ctr = sum(pts, V()) / 8
    depth = max((p - ctr).dot(fwd) for p in pts)
    wid = max((p - ctr).dot(rgt) for p in pts) * 2
    hgt = max(p.z for p in pts) - min(p.z for p in pts)
    yaw = math.atan2(fwd.y, fwd.x) - math.pi / 2
    for dx, w, col, nm in ((0, 0.42, (0.93, 0.9, 0.84), "dress_tee"), (-0.36, 0.16, (0.16, 0.36, 0.39), "dress_lapel"),
                           (0.36, 0.16, (0.16, 0.36, 0.39), "dress_lapel")):
        pos = ctr + fwd * (depth + 0.01 * hgt) + rgt * (dx * wid)
        b = kit.box((w * wid, 0.03 * hgt, 0.92 * hgt), tuple(pos), props.tex("fabric", col), 0.01)
        b.rotation_euler = (0, 0, yaw)
        b.name = nm
        attach(b, c.body)


def _desc(o):
    out = [o]
    for ch in o.children:
        out += _desc(ch)
    return out


def post_hook(S):
    for fn in getattr(S, "post", []):
        fn()


_orig = rblx.Stage.hide_unused


def _hu(self):
    _orig(self)
    if not getattr(self, "_lookref_done", False):
        self._lookref_done = True


rblx.Stage.hide_unused = _hu


# ---------------------------------------------------------------- shot 1: the sidewalk
def s01(k, F):
    S = stage("day")
    props.street_block(lamps=[-3600, -3576, -3488, -3464, -3440])
    S.ground = lambda x, y, z0=200.0: 0.6 if abs(x) >= 8.0 else 0.2
    x, y = 10.6, -3530.0
    brick = props.tex("brick", (0.72, 0.33, 0.22), 1.0)
    props.box((7, 5, 16), (x - 4.2, y + 7.5, 8.6), brick, 0)                       # warm brick building, left
    props.box((7.4, 5.4, 0.6), (x - 4.2, y + 7.5, 16.8), props.tex("concrete", (0.85, 0.82, 0.78)), 0.05)
    for wz in (5.0, 10.5):                                                          # its windows
        props.box((2.2, 0.2, 2.8), (x - 2.6, y + 4.95, wz), props.glass() if hasattr(props, "glass") else kit.mat("win", (0.3, 0.45, 0.6)), 0)
        props.box((2.6, 0.3, 0.3), (x - 2.6, y + 4.9, wz - 1.55), props.tex("concrete", (0.9, 0.88, 0.85)), 0.03)
    props.tree(x + 5.5, y + 17, 0.6, 1.9, palette=[(0.2, 0.55, 0.2), (0.25, 0.6, 0.22), (0.18, 0.5, 0.2)], seed=2)
    sky = props.box((160, 0.5, 80), (x, y + 70, 30), kit.mat("skycard", (0.3, 0.5, 0.85), emit=0.6, emit_color=(0.32, 0.52, 0.88)), 0)
    kit.sphere(0.45, (x - 0.8, y - 1.0, 1.05), kit.mat("ball", (0.9, 0.25, 0.3), rough=0.4), seg=16)
    kid = place(S, "Milo", (x - 1.9, y - 5.2), 0, "smile")               # giant, foreground left (only leg + hand)
    kid.root.scale = (1.6, 1.6, 1.6)
    hoodie_kid(S, kid)
    dad = place(S, "Dad", (x + 0.4, y - 0.6), 0, "smile")                 # tiny, mid-frame, close to camera
    dad.root.scale = (0.5, 0.5, 0.5)
    dad_outfit(S, dad)
    dad.walk(1, F, (x + 0.4, y - 1.6), stride=6, bob=0.06, lean=4)
    for j, f in enumerate(range(1, F, 9)):
        dad.arm("L", f, 0, 150 + (15 if j % 2 else -15))
    dad.face(1, "laugh")
    allow(S, "Narrator", "Cousin")
    S.cam_at(V((x + 0.6, y - 9.5, 1.0)), V((x + 0.3, y - 1.0, 2.0)), lens=58, fstop=1.8, allow_close=True)
    S.post = getattr(S, "post", [])
    return S


# ---------------------------------------------------------------- shot 2: living room close-up
def living_room():
    x, y = LIV.x, LIV.y
    wood = props.tex("plank", (0.62, 0.45, 0.3), 1.0)
    wall = props.tex("plaster", (0.86, 0.76, 0.6))
    props.box((22, 22, 0.3), (x, y, -0.15), wood, 0)
    props.box((22, 0.6, 12), (x, y + 9.3, 6), wall, 0)
    for wx in (-11.3, 11.3):
        props.box((0.6, 22, 12), (x + wx, y, 6), wall, 0)
    props.box((22.6, 22, 0.4), (x, y, 12.2), wood, 0)
    for bx in (-6, 0, 6):                                             # ceiling beams
        props.box((0.8, 22, 0.9), (x + bx, y, 11.6), props.tex("wood", (0.4, 0.27, 0.17), 2.0), 0.03)
    # big night window + red curtain + plant + framed picture + lamp
    props.box((7, 0.1, 5), (x + 2.5, y + 8.95, 6.5), kit.mat("nightwin", (0.02, 0.03, 0.1), emit=0.12, emit_color=(0.04, 0.06, 0.2)), 0)
    for dz in (4.0, 9.0):
        props.box((7.4, 0.3, 0.25), (x + 2.5, y + 8.85, dz), props.tex("wood", (0.95, 0.9, 0.85), 2.0), 0)
    props.box((0.25, 0.3, 5.2), (x + 2.5, y + 8.85, 6.5), props.tex("wood", (0.95, 0.9, 0.85), 2.0), 0)
    props.box((1.8, 0.3, 7.5), (x - 2.0, y + 8.7, 6.3), props.tex("fabric", (0.62, 0.2, 0.13)), 0.1)
    props.box((9, 0.12, 0.12), (x + 1.5, y + 8.75, 10.1), kit.mat("rod", (0.75, 0.6, 0.35), metal=0.8), 0)
    kit.cyl(0.5, 0.8, (x + 5.8, y + 8.2, 4.4), kit.mat("pot", (0.75, 0.4, 0.25)), verts=12)
    for k2 in range(5):
        lf = props.box((0.15, 0.6, 1.4), (x + 5.8, y + 8.2, 5.3), kit.mat("plantleaf", (0.25, 0.55, 0.25)), 0.05)
        lf.rotation_euler = (R(20), 0, R(k2 * 72))
    props.box((1.6, 0.15, 1.3), (x - 5, y + 8.9, 7.5), props.tex("wood", (0.35, 0.22, 0.12), 2.0), 0.03)
    props.box((1.3, 0.16, 1.0), (x - 5, y + 8.85, 7.5), kit.mat("pic", (0.6, 0.75, 0.5)), 0)
    kit.cyl(0.12, 6, (x - 6.5, y + 6, 3), kit.mat("lamppole", (0.15, 0.15, 0.15), metal=0.6), verts=8)
    kit.cyl(1.3, 1.6, (x - 6.5, y + 6, 6.6), kit.mat("lampshade", (1, 0.95, 0.85), emit=2.0, emit_color=(1, 0.85, 0.6)), verts=20, r2=0.8)
    kit.point((x - 6.5, y + 6, 6.2), (1, 0.7, 0.4), 1100, 1.5)
    props.box((9, 3, 2.4), (x + 1, y + 7.0, 1.2), props.tex("fabric", (0.72, 0.5, 0.3)), 0.25)   # couch back, behind
    kit.point((x + 1, y - 4, 7), (1, 0.78, 0.52), 700, 6.0)


def s02(k, F):
    S = stage("night")
    living_room()
    kid = place(S, "Milo", (LIV.x, LIV.y + 0.5), 0, "crying")
    hoodie_kid(S, kid)
    kid.arm("L", 1, 55, 10)                       # left hand held out in front of the chest
    kid.look(1, 14, -24)
    kid.face(kf(F * 0.55), "smile")
    kid.look(kf(F * 0.55), 12, -12)
    dad = place(S, "Dad", (0, 0, 0), 0, "smile")
    dad.root.scale = (0.2, 0.2, 0.2)
    dad_outfit(S, dad)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    hand = next(o for o in kid.arms["L"].children if o.name.startswith(("dress_hand", "Narrator_handL")))
    pts = [hand.matrix_world @ V(c) for c in hand.bound_box]
    top = max(p.z for p in pts)                                        # top of the hand block itself
    ctr = hand.matrix_world.translation
    dad.root.location = V((ctr.x, ctr.y, top - 0.05))
    attach(dad.root, kid.arms["L"])
    for j, f in enumerate(range(1, F, 12)):
        dad.arm("L", f, 0, 140 + (15 if j % 2 else -15))
    allow(S, "Narrator", "Cousin")
    hp = kid.head_pt()
    cam = kid.world((-2.3, 9.8, kid.meta["shoulder"] + 0.9))
    S.cam_at(cam, kid.world((-0.5, 0.8, kid.meta["shoulder"] - 0.1)), lens=66, fstop=2.4, allow_close=True)
    return S


SHOTS = {1: s01, 2: s02}
