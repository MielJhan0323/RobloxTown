"""Inside Blender: build our OWN Roblox-style characters (no exported Roblox models) into a posable pack.

xvfb-run -a blender -b --factory-startup -P tools/anim/toon_build.py -- output/models/toon/assets.blend [--sets output/models/alpha-mark/assets.blend]

Look target: the reference story shorts - classic blocky R6 avatars, but with soft bevelled edges, real fabric
(ribbed knit hoodies, twill denim, cotton tees), skin hands, sneakers, and chunky sculpted hair made of many
tapered clumps. Same rig layout as rblx_build.py, so every story works unchanged:
  collection CH_<Name>: <Name>_root (feet) > _body (hips) > _neck > head ; _armL/_armR ; _legL/_legR
  head has a "FACE" image node (faces drawn by rblx_faces.py --style ref) and the custom prop "is_head".
"""
import json
import math
import random
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(argv[0])
SETS_SRC = argv[argv.index("--sets") + 1] if "--sets" in argv else None

# ---------------------------------------------------------------- cast (same model names the stories use)
# top: hoodie | tee | jacket | sweater ; hair: messy | spiky | long | short | bob | bun | curly
CAST = {
    "Narrator": dict(skin=(0.96, 0.78, 0.62), top="hoodie", top_c=(0.55, 0.56, 0.6), pants=(0.22, 0.3, 0.5),
                     shoes=(0.95, 0.95, 0.94), hair="messy", hair_c=(0.33, 0.17, 0.09)),
    "Kai": dict(skin=(0.6, 0.38, 0.24), top="jacket", top_c=(0.78, 0.12, 0.12), top2=(0.92, 0.92, 0.9),
                pants=(0.08, 0.08, 0.09), shoes=(0.15, 0.15, 0.16), hair="spiky", hair_c=(0.05, 0.04, 0.04)),
    "Crowd3": dict(skin=(0.93, 0.74, 0.58), top="tee", top_c=(0.15, 0.65, 0.55), pants=(0.55, 0.55, 0.52),
                   shoes=(0.95, 0.4, 0.2), hair="messy", hair_c=(0.25, 0.55, 0.95)),
    "Smallkid": dict(skin=(0.97, 0.8, 0.66), top="hoodie", top_c=(0.95, 0.55, 0.7), pants=(0.35, 0.3, 0.55),
                     shoes=(0.98, 0.98, 0.98), hair="bob", hair_c=(0.55, 0.3, 0.15), scale=0.8),
    "Prey1": dict(skin=(0.78, 0.55, 0.38), top="tee", top_c=(0.98, 0.8, 0.2), pants=(0.25, 0.32, 0.55),
                  shoes=(0.95, 0.95, 0.95), hair="bun", hair_c=(0.12, 0.07, 0.05)),
    "Prey2": dict(skin=(0.9, 0.7, 0.55), top="hoodie", top_c=(0.45, 0.22, 0.68), pants=(0.2, 0.2, 0.25),
                  shoes=(0.9, 0.2, 0.2), hair="short", hair_c=(0.1, 0.07, 0.05)),
    "Prey3": dict(skin=(0.97, 0.84, 0.74), top="hoodie", top_c=(0.93, 0.93, 0.95), pants=(0.75, 0.75, 0.8),
                  shoes=(0.95, 0.95, 0.95), hair="long", hair_c=(0.92, 0.92, 0.95)),
    "Crowd2": dict(skin=(0.7, 0.48, 0.34), top="sweater", top_c=(0.45, 0.55, 0.35), pants=(0.3, 0.25, 0.2),
                   shoes=(0.3, 0.2, 0.12), hair="bun", hair_c=(0.55, 0.55, 0.55)),
    "Crowd1": dict(skin=(0.95, 0.76, 0.6), top="sweater", top_c=(0.85, 0.45, 0.45), pants=(0.25, 0.3, 0.45),
                   shoes=(0.95, 0.95, 0.95), hair="long", hair_c=(0.45, 0.25, 0.12)),
    "Cousin": dict(skin=(0.82, 0.6, 0.45), top="jacket", top_c=(0.2, 0.42, 0.45), top2=(0.93, 0.9, 0.84),
                   pants=(0.32, 0.2, 0.12), shoes=(0.95, 0.95, 0.92), hair="short", hair_c=(0.08, 0.06, 0.05)),
    "Crowd4": dict(skin=(0.95, 0.8, 0.68), top="sweater", top_c=(0.55, 0.3, 0.55), pants=(0.35, 0.35, 0.4),
                   shoes=(0.4, 0.3, 0.25), hair="curly", hair_c=(0.75, 0.75, 0.78)),
}

bpy.ops.wm.read_factory_settings(use_empty=True)
CUR = {}


def lin(c):
    return tuple(v ** 2.2 for v in c)


for _spec in CAST.values():
    for _k in ("skin", "top_c", "top2", "pants", "shoes", "hair_c"):
        if _k in _spec:
            _spec[_k + "_srgb"] = _spec[_k]
            _spec[_k] = lin(_spec[_k])


# ---------------------------------------------------------------- materials (object-space so they never swim)
def _bsdf(m):
    m.use_nodes = True
    return m.node_tree, m.node_tree.nodes["Principled BSDF"]


def _bump(nt, bsdf, height_socket, strength):
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = 0.02
    nt.links.new(height_socket, b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])


def _varied(nt, bsdf, color, amount=0.08, scale=4.0):
    """Base colour with a soft blotchy variation (fabric dye isn't perfectly flat)."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[c * (1 - amount) for c in color], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + amount)) for c in color], 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return tc


def mat_knit(name, color):
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    tc = _varied(nt, b, color, 0.07)
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Sheen Weight" if "Sheen Weight" in b.inputs else "Sheen"].default_value = 0.6
    wv = nt.nodes.new("ShaderNodeTexWave")                 # vertical ribs
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 14.0
    nz = nt.nodes.new("ShaderNodeTexNoise")                # yarn fuzz
    nz.inputs["Scale"].default_value = 90.0
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], add.inputs[0])
    nt.links.new(nz.outputs["Fac"], add.inputs[1])
    _bump(nt, b, add.outputs[0], 0.35)
    return m


def mat_twill(name, color, scale=40.0, strength=0.3):
    """Denim / canvas: fine diagonal twill lines + noise."""
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    tc = _varied(nt, b, color, 0.1, 3.0)
    b.inputs["Roughness"].default_value = 0.85
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = "DIAGONAL"
    wv.inputs["Scale"].default_value = scale
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 120.0
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], add.inputs[0])
    nt.links.new(nz.outputs["Fac"], add.inputs[1])
    _bump(nt, b, add.outputs[0], strength)
    return m


def mat_cotton(name, color):
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    tc = _varied(nt, b, color, 0.06)
    b.inputs["Roughness"].default_value = 0.88
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 140.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    _bump(nt, b, nz.outputs["Fac"], 0.18)
    return m


def mat_skin(name, color):
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.55
    sw = "Subsurface Weight" if "Subsurface Weight" in b.inputs else "Subsurface"
    b.inputs[sw].default_value = 0.08
    if "Subsurface Radius" in b.inputs:
        b.inputs["Subsurface Radius"].default_value = (0.3, 0.12, 0.08)
    return m


def mat_plain(name, color, rough=0.5):
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def mat_hair(name, color):
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")                 # strand streaks along each clump
    wv.wave_type = "BANDS"
    wv.inputs["Scale"].default_value = 30.0
    wv.inputs["Distortion"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[c * 0.7 for c in color], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, c * 1.2 + 0.02) for c in color], 1)
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.38
    _bump(nt, b, wv.outputs["Fac"], 0.25)
    return m


def mat_face(name, skin):
    m = mat_skin(name, skin)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = "FACE"
    tex.interpolation = "Linear"
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- geometry helpers
def link(o):
    CUR["coll"].objects.link(o)
    return o


def soft_box(name, size, loc, mat, bevel=0.14, seg=4):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(size) * 0.45), segments=seg, affect="EDGES",
                    profile=0.5)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    o.location = loc
    me.materials.append(mat)
    smooth(o)
    return o


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True
    if hasattr(o.data, "use_auto_smooth"):
        o.data.use_auto_smooth = True
        o.data.auto_smooth_angle = math.radians(50)


def empty(name, loc, parent=None):
    e = link(bpy.data.objects.new(name, None))
    e.empty_display_size = 0.4
    e.location = loc
    bpy.context.view_layer.update()
    if parent:
        e.parent = parent
        e.matrix_parent_inverse = parent.matrix_world.inverted()
    return e


def parent_keep(o, p):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = p
    o.matrix_parent_inverse = p.matrix_world.inverted()
    o.matrix_world = mw


def head_mesh(name, w, h, d, mat):
    """Classic rounded Roblox head: a squat cylinder with soft, rounded caps. Face UV = front arc."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.5, radius2=0.5, depth=1.0)
    bm.normal_update()
    rim = [e for e in bm.edges if len(e.link_faces) == 2 and
           (abs(e.link_faces[0].normal.z) > 0.9) != (abs(e.link_faces[1].normal.z) > 0.9)]
    bmesh.ops.bevel(bm, geom=rim, offset=0.2, segments=6, affect="EDGES", profile=0.55)
    for v in bm.verts:
        v.co = Vector((v.co.x * w, v.co.y * d, v.co.z * h))
    uv = bm.loops.layers.uv.new()
    span = math.radians(68)                                   # half-width of the face arc
    for f in bm.faces:
        for lp in f.loops:
            co = lp.vert.co
            ang = math.atan2(co.x, co.y)                       # 0 = facing +Y (front during build)
            u = 0.53 - ang / (2 * span) * 0.9                 # rblx_faces draws the face centred at 0.53
            v = 0.5 + co.z / h
            lp[uv].uv = (u, v)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    me.materials.append(mat)
    smooth(o)
    o["is_head"] = True
    return o


def curve_clump(name, pts, r0, mat, r_tip=0.05):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r0
    cu.bevel_resolution = 3
    cu.resolution_u = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    n = len(pts)
    for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = 1.0 - (1.0 - r_tip) * (i / (n - 1)) ** 1.3
    o = link(bpy.data.objects.new(name, cu))
    cu.materials.append(mat)
    return o


def build_hair(name, style, hc, top, w, d, mat, seed):
    """Chunky sculpted hair: a scalp cap + many tapered clumps flowing from the crown."""
    rnd = random.Random(seed)
    parts = []
    cap_me = bpy.data.meshes.new(name + "_cap")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.5)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.05], context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * w * 1.06, v.co.y * d * 1.06, v.co.z * 0.9))
    bm.to_mesh(cap_me)
    bm.free()
    cap = link(bpy.data.objects.new(name + "_cap", cap_me))
    cap.location = (hc.x, hc.y - d * 0.04, top - 0.3)
    cap_me.materials.append(mat)
    smooth(cap)
    parts.append(cap)
    if style == "bun":
        b = soft_box(name + "_bun", (0.6, 0.6, 0.55), (hc.x, hc.y - d * 0.35, top + 0.18), mat, 0.27, 6)
        parts.append(b)
    n = {"messy": 80, "spiky": 34, "long": 90, "short": 60, "bob": 80, "bun": 50, "curly": 70}[style]
    for i in range(n):
        phi = rnd.uniform(0, 2 * math.pi)
        th = rnd.uniform(0.0, 1.15)                             # angle from the crown
        dirv = Vector((math.sin(th) * math.sin(phi), math.sin(th) * math.cos(phi), math.cos(th)))
        root = Vector((hc.x + dirv.x * w * 0.5, hc.y - d * 0.04 + dirv.y * d * 0.5, top - 0.3 + dirv.z * 0.42))
        front = dirv.y > 0.25                                   # +Y is the face during build
        out = Vector((dirv.x, dirv.y, 0)).normalized() if th > 0.05 else Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized()
        if style == "spiky":
            tip = root + dirv * rnd.uniform(0.55, 0.85) + Vector((0, -0.15, 0.25))
            mid = (root + tip) / 2 + out * 0.05
            parts.append(curve_clump(f"{name}_c{i}", [root, mid, tip], rnd.uniform(0.17, 0.24), mat, 0.02))
            continue
        length = {"messy": 0.75, "long": 1.9, "short": 0.45, "bob": 1.0, "bun": 0.5, "curly": 0.5}[style] * rnd.uniform(0.75, 1.15)
        if front and style in ("messy", "bob", "short", "long"):          # fringe falls over the forehead
            length = min(length, {"messy": 0.75, "bob": 0.6, "short": 0.35, "long": 0.65}[style])
            fall = Vector((rnd.uniform(-0.3, 0.3), 0.55, -0.45))
            length *= 0.55
        else:
            fall = out * 0.25 + Vector((0, -0.08, -1.0))
        mid = root + out * 0.16 + Vector((0, 0, 0.06)) + fall.normalized() * length * 0.4
        tip = root + out * 0.2 + fall.normalized() * length
        if style == "messy":
            tip += Vector((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), rnd.uniform(0.0, 0.2)))
        if style == "curly":
            mid += Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 0.15))
        r = {"messy": 0.22, "long": 0.2, "short": 0.19, "bob": 0.22, "bun": 0.19, "curly": 0.24}[style] * rnd.uniform(0.85, 1.15)
        parts.append(curve_clump(f"{name}_c{i}", [root, mid, tip], r, mat, 0.12 if style != "curly" else 0.5))
    return parts


# ---------------------------------------------------------------- build each character
meta = {}
for k, (name, spec) in enumerate(CAST.items()):
    coll = bpy.data.collections.new("CH_" + name)
    bpy.context.scene.collection.children.link(coll)
    CUR["coll"] = coll
    cx, cy = 50.0 + k * 8, -3000.0
    sk = spec["skin"]
    skin = mat_skin(name + "_skin", sk)
    top_c = spec["top_c"]
    if spec["top"] == "hoodie":
        top = mat_knit(name + "_top", top_c)
    elif spec["top"] == "sweater":
        top = mat_knit(name + "_top", top_c)
    elif spec["top"] == "jacket":
        top = mat_twill(name + "_top", top_c, 30.0, 0.25)
    else:
        top = mat_cotton(name + "_top", top_c)
    pants = mat_twill(name + "_pants", spec["pants"])
    shoes = mat_plain(name + "_shoes", spec["shoes"], 0.55)
    hairm = mat_hair(name + "_hair", spec["hair_c"])
    # R6 proportions (studs): legs 2 tall, torso 2x2x1, arms 1x2x1, big rounded head
    LEG_H, TOR_H, TOR_W, DEP = 2.0, 2.0, 2.0, 1.0
    root = empty(f"{name}_root", (cx, cy, 0))
    body = empty(f"{name}_body", (cx, cy, LEG_H), root)
    neck = empty(f"{name}_neck", (cx, cy, LEG_H + TOR_H), body)
    torso = soft_box(f"{name}_torso", (TOR_W, DEP, TOR_H), (cx, cy, LEG_H + TOR_H / 2), top, 0.16)
    parent_keep(torso, body)
    extras = []
    if spec["top"] == "hoodie":                     # hood rolled at the neck, front pocket, drawstrings
        hood = soft_box(f"{name}_hood", (1.7, 1.15, 0.45), (cx, cy - 0.05, LEG_H + TOR_H + 0.08), top, 0.2, 5)
        pocket = soft_box(f"{name}_pocket", (1.25, 0.1, 0.6), (cx, cy + DEP / 2 + 0.02, LEG_H + 0.55), top, 0.04, 2)
        extras += [hood, pocket]
        for dx in (-0.22, 0.22):
            extras.append(soft_box(f"{name}_string", (0.07, 0.07, 0.75), (cx + dx, cy + DEP / 2 + 0.06, LEG_H + TOR_H - 0.5),
                                   mat_plain(name + "_str", lin((0.95, 0.95, 0.95)), 0.6), 0.03, 2))
    elif spec["top"] == "jacket":                   # open jacket: tee panel + lapels
        tee = mat_cotton(name + "_tee", spec.get("top2", (0.95, 0.95, 0.95)))
        extras.append(soft_box(f"{name}_tee", (0.8, 0.06, TOR_H - 0.1), (cx, cy + DEP / 2 + 0.01, LEG_H + TOR_H / 2), tee, 0.02, 2))
        for dx in (-0.55, 0.55):
            extras.append(soft_box(f"{name}_lapel", (0.32, 0.08, TOR_H - 0.15), (cx + dx, cy + DEP / 2 + 0.03, LEG_H + TOR_H / 2 + 0.03), top, 0.03, 2))
        extras.append(soft_box(f"{name}_collar", (2.0, 1.1, 0.25), (cx, cy, LEG_H + TOR_H - 0.02), top, 0.1, 3))
    elif spec["top"] == "sweater":
        extras.append(soft_box(f"{name}_neckrib", (1.1, 0.75, 0.18), (cx, cy, LEG_H + TOR_H + 0.02), top, 0.08, 3))
    extras.append(soft_box(f"{name}_hem", (TOR_W + 0.04, DEP + 0.04, 0.22), (cx, cy, LEG_H + 0.11),
                           top if spec["top"] != "jacket" else mat_twill(name + "_hem", [c * 0.85 for c in top_c]), 0.08, 3))
    for e in extras:
        parent_keep(e, torso)
    rigs = {}
    for side, sx in (("L", -1), ("R", 1)):          # build faces +Y, so +X is the character's right
        ax = cx + sx * (TOR_W / 2 + 0.5)
        sh = empty(f"{name}_arm{side}", (ax, cy, LEG_H + TOR_H - 0.5), body)
        sleeve = soft_box(f"{name}_sleeve{side}", (0.98, 0.98, 1.55), (ax, cy, LEG_H + TOR_H - 0.775), top, 0.15)
        cuff = soft_box(f"{name}_cuff{side}", (1.02, 1.02, 0.22), (ax, cy, LEG_H + 0.5), top, 0.08, 3)
        hand = soft_box(f"{name}_hand{side}", (0.9, 0.9, 0.5), (ax, cy, LEG_H + 0.2), skin, 0.18)
        for o in (sleeve, cuff, hand):
            parent_keep(o, sh)
        hp = empty(f"{name}_leg{side}", (cx + sx * 0.5, cy, LEG_H), body)
        leg = soft_box(f"{name}_pant{side}", (0.98, 0.98, 1.75), (cx + sx * 0.5, cy, LEG_H - 0.875), pants, 0.12)
        shoe = soft_box(f"{name}_shoe{side}", (1.02, 1.22, 0.38), (cx + sx * 0.5, cy + 0.1, 0.19), shoes, 0.14)
        sole = soft_box(f"{name}_sole{side}", (1.04, 1.24, 0.1), (cx + sx * 0.5, cy + 0.1, 0.05),
                        mat_plain(name + "_sole", lin((0.96, 0.96, 0.95)), 0.7), 0.04, 2)
        for o in (leg, shoe, sole):
            parent_keep(o, hp)
    HW, HH, HD = 1.62, 1.32, 1.45
    hz = LEG_H + TOR_H + HH / 2 + 0.05
    head = head_mesh(f"{name}_head", HW, HH, HD, mat_face(name + "_face", sk))
    head.location = (cx, cy, hz)
    parent_keep(head, neck)
    for o in build_hair(f"HairToon_{name}", spec["hair"], Vector((cx, cy, hz)), hz + HH / 2, HW, HD, hairm, k + 3):
        parent_keep(o, head)
    root.rotation_euler.z = math.pi                 # face -Y (yaw 0 = facing a camera at -Y)
    s = spec.get("scale", 1.0)
    root.scale = (s, s, s)
    meta[name] = {"home": [cx, cy, 0.0], "height": (hz + HH / 2) * s, "head_top": (hz + HH / 2 + 0.3) * s,
                  "shoulder": LEG_H + TOR_H, "arm_len": 2.0, "skin": list(spec["skin_srgb"]), "atlas": None, "face_uv": [0, 1, 0, 1]}

# keep the Studio-built town sets (not characters) so shots that use them still work
if SETS_SRC:
    with bpy.data.libraries.load(SETS_SRC, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == "SETS"]
    for c in dst.collections:
        if c:
            bpy.context.scene.collection.children.link(c)

for o in list(bpy.context.scene.collection.objects):
    bpy.context.scene.collection.objects.unlink(o)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.with_suffix(".json").write_text(json.dumps(meta, indent=1))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
print("BUILT", list(meta))
