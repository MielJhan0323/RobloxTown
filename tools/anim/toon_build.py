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
def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[k:k + 2], 16) / 255 for k in (0, 2, 4))


CAST = {
    # Milo: the guide's reference palette (green knit, red scarf, auburn sculpted hair)
    "Narrator": dict(skin=hx("E3B07F"), top="hoodie", top_c=hx("4F6FA8"), pants=hx("3E5C8C"), shoes=hx("F2F2EE"),
                     hair="messy", hair_c=hx("5A3520"), stripe=hx("D93A30")),
    # Kai / Zero: untouchable hero look - silver swept-up spikes, black high-collar jacket, white tee, all black + gold
    "Kai": dict(skin=hx("C98B5E"), top="jacket", top_c=hx("15161F"), top2=hx("F2F2F2"), pants=hx("1A1A22"),
                shoes=hx("F2F2EE"), hair="spiky", hair_c=hx("DCDFE8"), stripe=hx("E4BB49")),
    "Crowd3": dict(skin=hx("E3B07F"), top="stripes", top_c=hx("2E5FB8"), top2=hx("EFE6CF"), pants=hx("8A8A86"),
                   shoes=hx("F2F2EE"), hair="quiff", hair_c=hx("3A7BE8"), stripe=hx("F2C230")),
    "Smallkid": dict(skin=hx("F3D9BC"), top="hoodie", top_c=hx("F08CB3"), pants=hx("5B4C8E"), shoes=hx("F2F2EE"),
                     hair="bob", hair_c=hx("8B4A22"), scale=0.8, stripe=hx("E4BB49")),
    "Prey1": dict(skin=hx("C88A5E"), top="chunky", top_c=hx("E2A72E"), pants=hx("2B3A66"), shoes=hx("F2F2EE"),
                  hair="bun", hair_c=hx("2A1A12"), stripe=hx("C93A2B")),
    "Prey2": dict(skin=hx("E3B07F"), top="hoodie", top_c=hx("5A1FB0"), pants=hx("26262E"), shoes=hx("D93A30"),
                  hair="short", hair_c=hx("1E1410")),
    "Prey3": dict(skin=hx("F6E2D2"), top="hoodie", top_c=hx("EEEEF2"), pants=hx("B9BBC6"), shoes=hx("F2F2EE"),
                  hair="long", hair_c=hx("E6E6EE"), stripe=hx("8A2BFF")),
    "Crowd2": dict(skin=hx("9A5236"), top="sweater", top_c=hx("5C7A44"), pants=hx("4A3A2C"), shoes=hx("4A3020"),
                   hair="bun", hair_c=hx("9C9C9C")),
    "Crowd1": dict(skin=hx("F3D9BC"), top="sweater", top_c=hx("D9706B"), pants=hx("3A4A70"), shoes=hx("F2F2EE"),
                   hair="long", hair_c=hx("6E3A1C")),
    "Cousin": dict(skin=hx("C88A5E"), top="jacket", top_c=hx("2F6B70"), top2=hx("EDE6D8"), pants=hx("5A3A22"),
                   shoes=hx("F2F2EE"), hair="short", hair_c=hx("16100C")),
    "Crowd4": dict(skin=hx("F3D9BC"), top="sweater", top_c=hx("8A4F8A"), pants=hx("55555E"), shoes=hx("5A4436"),
                   hair="curly", hair_c=hx("C8C8CE")),
}

bpy.ops.wm.read_factory_settings(use_empty=True)
CUR = {}


def lin(c):
    return tuple(v ** 2.2 for v in c)


for _spec in CAST.values():
    for _k in ("skin", "top_c", "top2", "pants", "shoes", "hair_c", "scarf", "belt", "boots", "stripe"):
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


def _pattern(nt, b, color, fac, depth=0.25, var=0.07):
    """Base colour = dye variation x pattern (grooves darker), so fabric reads even from far away."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    r1 = nt.nodes.new("ShaderNodeValToRGB")
    r1.color_ramp.elements[0].color = (*[c * (1 - var) for c in color], 1)
    r1.color_ramp.elements[1].color = (*[min(1, c * (1 + var)) for c in color], 1)
    nt.links.new(nz.outputs["Fac"], r1.inputs["Fac"])
    r2 = nt.nodes.new("ShaderNodeValToRGB")
    r2.color_ramp.elements[0].color = (1 - depth, 1 - depth, 1 - depth, 1)
    r2.color_ramp.elements[1].color = (1, 1, 1, 1)
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(r1.outputs["Color"], mul.inputs[6])
    nt.links.new(r2.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    return tc, r2


def _waves(nt, tc, scale, direction="X", kind="BANDS", profile="SIN", distort=0.0):
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = kind
    if kind == "BANDS":
        wv.bands_direction = direction
    else:
        wv.rings_direction = direction
    wv.wave_profile = profile
    wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = distort
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    return wv


def mat_knit(name, color, rib="X", scale=5.0, cable=False):
    """Chunky knit: vertical ribs (or horizontal for cuffs/hems), optional cable twist, yarn fuzz."""
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Sheen Weight" if "Sheen Weight" in b.inputs else "Sheen"].default_value = 0.8
    tc, r2 = _pattern(nt, b, color, None, 0.42)
    wv = _waves(nt, tc, scale, rib, distort=4.0 if cable else 0.0)
    if cable:
        wv.inputs["Detail Scale"].default_value = 2.0
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 160.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    nt.links.new(nz.outputs["Fac"], add.inputs[0])
    add.inputs[1].default_value = 0.25
    nt.links.new(wv.outputs["Fac"], add.inputs[2])
    nt.links.new(wv.outputs["Fac"], r2.inputs["Fac"])
    _bump(nt, b, add.outputs[0], 0.9)
    return m


def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for k, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[k].default_value = v
        else:
            nt.links.new(v, n.inputs[k])
    return n.outputs[0]


def mat_chunky(name, color, density=4.6, color2=None, stripe=0.0):
    """Knit per STYLE_GUIDE s6: stacked V stitches in vertical columns (guide's knitHeight), real bump depth,
    gaps = darker same colour, sheen fuzz. KNIT_DENSITY = columns per stud (Mode B ~4.6 = 9 across the torso,
    Mode A ~12.5 = 25 across); looks.py sets it per shot. Optional colour stripes (rows) with color2."""
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Sheen Weight" if "Sheen Weight" in b.inputs else "Sheen"].default_value = 0.35
    if "Sheen Tint" in b.inputs and b.inputs["Sheen Tint"].type == "RGBA":
        b.inputs["Sheen Tint"].default_value = (1, 1, 1, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    dens = nt.nodes.new("ShaderNodeValue")
    dens.name = dens.label = "KNIT_DENSITY"
    dens.outputs[0].default_value = density
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    jit = nt.nodes.new("ShaderNodeTexNoise")                     # slight irregularity (shows in Mode A)
    jit.inputs["Scale"].default_value = 2.5
    nt.links.new(tc.outputs["Object"], jit.inputs["Vector"])
    jj = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", jit.outputs["Fac"], 0.5), 0.12)
    U = _math(nt, "ADD", _math(nt, "MULTIPLY", _math(nt, "ADD", sep.outputs[0], sep.outputs[1]), dens.outputs[0]), jj)
    V_ = _math(nt, "ADD", _math(nt, "MULTIPLY", sep.outputs[2], _math(nt, "MULTIPLY", dens.outputs[0], 1.3)), jj)
    u = _math(nt, "FRACT", U)
    v = _math(nt, "FRACT", V_)
    x = _math(nt, "MULTIPLY", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", u, 0.5)), 2.0)          # 0 centre .. 1 edge
    f = _math(nt, "FRACT", _math(nt, "ADD", v, _math(nt, "MULTIPLY", x, 0.6)))                    # slanted strand
    t = _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", f, 2.0), 1.0)
    across = _math(nt, "SQRT", _math(nt, "MAXIMUM", _math(nt, "SUBTRACT", 1.0, _math(nt, "MULTIPLY", t, t)), 0.0))
    t2 = _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", x, 2.0), 1.0)
    along = _math(nt, "POWER", _math(nt, "MAXIMUM", _math(nt, "SUBTRACT", 1.0, _math(nt, "MULTIPLY", t2, t2)), 0.0), 0.35)
    h = _math(nt, "MULTIPLY", across, along)
    # base colour (+ optional row stripes) x (0.45 + 0.55 h)
    base = nt.nodes.new("ShaderNodeMix")
    base.data_type = "RGBA"
    base.inputs[6].default_value = (*color, 1)
    base.inputs[7].default_value = (*(color2 or color), 1)
    if color2 and stripe:
        row = _math(nt, "FLOOR", _math(nt, "DIVIDE", V_, stripe))
        nt.links.new(_math(nt, "MODULO", row, 2.0), base.inputs["Factor"])
    else:
        base.inputs["Factor"].default_value = 0.0
    shade = _math(nt, "MULTIPLY_ADD", h, 0.55)
    shade.node.inputs[2].default_value = 0.45
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(base.outputs[2], mul.inputs[6])
    sh = nt.nodes.new("ShaderNodeCombineXYZ")
    for k in range(3):
        nt.links.new(shade, sh.inputs[k])
    nt.links.new(sh.outputs[0], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    fz = nt.nodes.new("ShaderNodeTexNoise")                      # yarn fuzz
    fz.inputs["Scale"].default_value = 140.0
    nt.links.new(tc.outputs["Object"], fz.inputs["Vector"])
    hb = _math(nt, "MULTIPLY_ADD", fz.outputs["Fac"], 0.12)
    nt.links.new(h, hb.node.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 1.0
    nt.links.new(_math(nt, "DIVIDE", hb, dens.outputs[0]), bump.inputs["Height"])   # depth scales with stitch size
    bump.inputs["Distance"].default_value = 0.35
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_leather(name, color):
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    b.inputs["Roughness"].default_value = 0.6
    tc, r2 = _pattern(nt, b, color, None, 0.15, 0.12)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], r2.inputs["Fac"])
    _bump(nt, b, nz.outputs["Fac"], 0.25)
    return m


def mat_stripes(name, c1, c2, scale=3.2):
    """Striped cotton tee (horizontal stripes)."""
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    b.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = _waves(nt, tc, scale, "Z", profile="SAW")
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    nt.links.new(wv.outputs["Fac"], gt.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(gt.outputs[0], mix.inputs["Factor"])
    mix.inputs[6].default_value = (*c1, 1)
    mix.inputs[7].default_value = (*c2, 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 140.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    _bump(nt, b, nz.outputs["Fac"], 0.25)
    return m


def mat_twill(name, color, scale=40.0, strength=0.6):
    """Denim / canvas: diagonal twill lines (visible as colour), fades + noise."""
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    b.inputs["Roughness"].default_value = 0.88
    tc, r2 = _pattern(nt, b, color, None, 0.22, 0.14)
    wv = _waves(nt, tc, scale, "DIAGONAL")
    nt.links.new(wv.outputs["Fac"], r2.inputs["Fac"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 120.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(wv.outputs["Fac"], add.inputs[0])
    nt.links.new(nz.outputs["Fac"], add.inputs[1])
    _bump(nt, b, add.outputs[0], strength)
    return m


def mat_cotton(name, color):
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    b.inputs["Roughness"].default_value = 0.88
    tc, r2 = _pattern(nt, b, color, None, 0.08)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 140.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], r2.inputs["Fac"])
    _bump(nt, b, nz.outputs["Fac"], 0.3)
    return m


def mat_skin(name, color):
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.45                  # smooth matte vinyl, no pores (guide s6)
    sw = "Subsurface Weight" if "Subsurface Weight" in b.inputs else "Subsurface"
    b.inputs[sw].default_value = 0.04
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
    b.inputs["Roughness"].default_value = 0.3
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = 0.25
        b.inputs["Coat Roughness"].default_value = 0.2
    tc, r2 = _pattern(nt, b, color, None, 0.35, 0.05)
    geo = nt.nodes.new("ShaderNodeAttribute")                    # baked convexity: grooves darker, ridges lighter
    geo.attribute_name = "curv"
    nt.links.new(geo.outputs["Fac"], r2.inputs["Fac"])
    r2.color_ramp.elements[0].position = 0.3
    r2.color_ramp.elements[1].position = 0.7
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 18.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    _bump(nt, b, nz.outputs["Fac"], 0.08)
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
    """Reference head: a rounded box (soft corners, flat-ish sides) - not a cylinder.
    Face UV = straight-on projection of the front; sides and back map to plain skin."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * w, v.co.y * d, v.co.z * h))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=w * 0.2, segments=8, affect="EDGES", profile=0.5)
    bm.normal_update()
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        back = f.normal.y < -0.2
        for lp in f.loops:
            co = lp.vert.co
            if back:
                lp[uv].uv = (0.02, 0.02)                     # skin corner of the face texture
            else:
                lp[uv].uv = (0.5 + co.x / w * 0.66, 0.56 + co.z / h * 0.66)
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


def fuse(name, parts, mat, voxel=0.028):
    """Join hair pieces into one sculpted clay-like mesh (guide s5): voxel remesh + smooth.
    Where pieces met, a soft valley stays - those are the flowing grooves."""
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in parts:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    for o in parts:
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    me.materials.append(mat)
    rm = ob.modifiers.new("remesh", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = voxel
    sm = ob.modifiers.new("smooth", "SMOOTH")
    sm.factor, sm.iterations = 0.5, 1                 # keep the valleys between locks = sculpted grooves
    dg = bpy.context.evaluated_depsgraph_get()
    fused = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = fused
    bpy.data.meshes.remove(old)
    fused.materials.clear()
    fused.materials.append(mat)
    for p in fused.polygons:
        p.use_smooth = True
    # bake convexity (Eevee has no Pointiness): grooves dark, ridges light -> attribute "curv"
    bm = bmesh.new()
    bm.from_mesh(fused)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(fused)
    bm.normal_update()
    cv = []
    for v in bm.verts:
        nb = [e.other_vert(v).co for e in v.link_edges]
        if not nb:
            cv.append(0.5)
            continue
        avg = sum(nb, Vector()) / len(nb)
        cv.append((v.co - avg).dot(v.normal) / max(voxel, 1e-4))
    bm.free()
    lo, hi = sorted(cv)[len(cv) // 20], sorted(cv)[-len(cv) // 20]
    at = fused.color_attributes.new("curv", "FLOAT_COLOR", "POINT")
    for k, c in enumerate(cv):
        t = min(1.0, max(0.0, (c - lo) / max(hi - lo, 1e-6)))
        at.data[k].color = (t, t, t, 1.0)
    return ob


def ball(name, r, loc, mat, scale=(1, 1, 1)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    o.location = loc
    me.materials.append(mat)
    smooth(o)
    return o


def build_hair(name, style, hc, top, w, d, mat, seed):
    """Reference hair: a compact sculpted shell that sits ON the head (forehead and face stay clear),
    plus the style's shapes on top - combed lobes, curls, spikes, a bun, side panels."""
    rnd = random.Random(seed)
    P = []
    # shell over the top/back, front edge stopping at the hairline
    P.append(soft_box(name + "_shell", (w + 0.12, d + 0.08, 0.62), (hc.x, hc.y - 0.06, top - 0.05), mat, 0.28, 6))
    P.append(soft_box(name + "_back", (w + 0.1, 0.32, 0.95), (hc.x, hc.y - d / 2 - 0.02, top - 0.45), mat, 0.14, 5))
    for sx in (-1, 1):                                       # side mass down to the ears
        P.append(soft_box(name + "_side", (0.12, d * 0.62, 0.5), (hc.x + sx * (w / 2 + 0.02), hc.y - 0.2, top - 0.32), mat, 0.05, 3))
    if style in ("messy", "quiff"):                          # swept mass: strands from the crown, falling forward/down
        crown = Vector((hc.x, hc.y - d * 0.2, top + 0.28))
        for k in range(26):
            ang = -2.3 + 4.6 * k / 25 + rnd.uniform(-0.08, 0.08)          # around the head, front = 0
            sx, sy = math.sin(ang), math.cos(ang)
            front = sy > 0.35
            tip = Vector((hc.x + sx * w * 0.58, hc.y + sy * d * 0.6, top - (0.02 if front else 0.5) + rnd.uniform(-0.05, 0.05)))
            if front and style == "messy":
                tip += Vector((sx * 0.12 + rnd.uniform(-0.05, 0.05), 0.1, 0.06))
            if front and style == "quiff":
                tip.z = top + 0.18
            mid = (crown + tip) / 2 + Vector((sx * w * 0.22, sy * d * 0.22, 0.2))
            P.append(curve_clump(f"{name}_strand{k}", [crown + Vector((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), 0)), mid, tip],
                                 0.26 + rnd.uniform(0, 0.05), mat, 0.06))
        if style == "messy":                                 # a few tufts sticking up at the crown
            for k in range(4):
                b0 = crown + Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.2, 0.15), 0.05))
                P.append(curve_clump(f"{name}_tuft{k}", [b0, b0 + Vector((rnd.uniform(-0.1, 0.1), -0.05, 0.18)),
                                                          b0 + Vector((rnd.uniform(-0.2, 0.2), -0.12, 0.3))], 0.1, mat, 0.01))
    elif style == "pomp":                                    # reference hero: big wavy mass swept up and back-right
        P.append(ball(name + "_skull", 0.5, (hc.x, hc.y - 0.12, top - 0.22), mat, (w * 1.1, d * 1.12, 0.7)))
        P.append(ball(name + "_back", 0.5, (hc.x, hc.y - d * 0.42, top - 0.55), mat, (w * 1.08, 0.5, 0.75)))
        for k in range(7):                                    # thick waves from the forehead line, back over the top
            fx = -0.42 + k * 0.14
            s0 = Vector((hc.x + w * fx, hc.y + d * 0.53, top - 0.2))
            m1 = Vector((hc.x + w * (fx + 0.12), hc.y + d * 0.2, top + 0.32 - abs(fx) * 0.25))
            e1 = Vector((hc.x + w * (fx + 0.25), hc.y - d * 0.4, top + 0.05))
            P.append(curve_clump(f"{name}_w{k}", [s0, m1, e1], 0.24, mat, 0.5))
        for k, sx in enumerate((-1, 1)):                     # sides swept back over the ears
            s0 = Vector((hc.x + sx * w * 0.5, hc.y + d * 0.35, top - 0.3))
            e1 = Vector((hc.x + sx * w * 0.52, hc.y - d * 0.45, top - 0.5))
            P.append(curve_clump(f"{name}_side{k}", [s0, (s0 + e1) / 2 + Vector((sx * 0.06, 0, 0.12)), e1], 0.24, mat, 0.5))
        for k, (dx, dy, dz) in enumerate(((0.55, -0.5, -0.3), (0.3, -0.62, -0.1), (-0.45, -0.58, -0.35))):  # tufts
            b0 = Vector((hc.x + w * dx * 0.8, hc.y + d * dy * 0.75, top + dz))
            tip = b0 + Vector((w * 0.12 * (1 if dx > 0 else -1), -0.25, -0.25))
            P.append(curve_clump(f"{name}_tuft{k}", [b0, (b0 + tip) / 2, tip], 0.17, mat, 0.03))
    elif style == "curly":
        k = 0
        for ring, (rr, z, n) in enumerate(((0.0, 0.42, 1), (0.3, 0.36, 7), (0.52, 0.18, 12), (0.6, -0.12, 12))):
            for j in range(n):
                phi = 2 * math.pi * (j + 0.5 * (ring % 2)) / n + rnd.uniform(-0.15, 0.15)
                if ring == 3 and math.sin(phi) > 0.35:          # no curls over the face
                    continue
                P.append(ball(f"{name}_curl{k}", rnd.uniform(0.24, 0.3),
                              (hc.x + math.cos(phi) * rr * w, hc.y - 0.06 + math.sin(phi) * rr * d * (1.02 if ring < 3 else 1.1),
                               top + z + rnd.uniform(-0.04, 0.04)), mat))
                k += 1
    elif style == "spiky":
        for k in range(16):
            phi = rnd.uniform(0, 2 * math.pi)
            rr = rnd.uniform(0.0, 0.42)
            base = Vector((hc.x + math.cos(phi) * rr * w, hc.y - 0.05 + math.sin(phi) * rr * d, top + 0.05))
            tipv = base + Vector((math.cos(phi) * rr * 0.7, math.sin(phi) * rr * 0.7 - 0.25, rnd.uniform(0.85, 1.25)))
            P.append(curve_clump(f"{name}_spike{k}", [base, (base + tipv) / 2, tipv], rnd.uniform(0.26, 0.32), mat, 0.06))
    elif style == "bun":
        P.append(ball(name + "_bun", 0.3, (hc.x, hc.y - d * 0.25, top + 0.28), mat))
    elif style in ("bob", "long"):
        L = 0.9 if style == "bob" else 1.9
        for sx in (-1, 1):
            P.append(soft_box(name + "_panel", (0.22, d * 0.85, L), (hc.x + sx * (w / 2 + 0.08), hc.y - 0.08, top - 0.25 - L / 2 + 0.2), mat, 0.1, 4))
        P.append(soft_box(name + "_backlong", (w + 0.15, 0.3, L), (hc.x, hc.y - d / 2 - 0.08, top - 0.25 - L / 2 + 0.2), mat, 0.1, 4))
        P.append(soft_box(name + "_fringe", (w * 0.9, 0.2, 0.3), (hc.x, hc.y + d / 2 - 0.02, top - 0.12), mat, 0.1, 4))
    elif style == "short":
        P.append(soft_box(name + "_fringe", (w * 0.85, 0.18, 0.22), (hc.x, hc.y + d / 2 - 0.02, top - 0.04), mat, 0.08, 4))
    return P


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
    if spec["top"] == "hoodie":                     # kids reference: soft fleece hoodie, ribbed cuffs
        top = mat_cotton(name + "_top", top_c)
    elif spec["top"] in ("sweater", "chunky", "tee"):
        top = mat_chunky(name + "_top", top_c)
    elif spec["top"] == "stripes":
        top = mat_chunky(name + "_top", top_c, color2=spec.get("top2", lin((0.95, 0.93, 0.86))), stripe=2.0)
    elif spec["top"] == "jacket":
        top = mat_twill(name + "_top", top_c, 30.0, 0.25)
    else:
        top = mat_cotton(name + "_top", top_c)
    pants = mat_twill(name + "_pants", spec["pants"])
    rib = mat_knit(name + "_rib", [c * 0.92 for c in top_c], "Z", 14.0) if spec["top"] != "jacket" else top
    if spec.get("gloves"):
        handm = mat_cotton(name + "_glove", lin((0.95, 0.95, 0.93)))
    else:
        handm = skin
    sock = mat_stripes(name + "_sock", lin((0.96, 0.96, 0.95)), spec.get("stripe", lin((0.85, 0.2, 0.2))), 4.5)
    shoes = mat_plain(name + "_shoes", spec["shoes"], 0.55)
    hairm = mat_hair(name + "_hair", spec["hair_c"])
    # R6 proportions (studs): legs 2 tall, torso 2x2x1, arms 1x2x1, big rounded head
    LEG_H, TOR_H, TOR_W, DEP = 2.0, 2.0, 2.0, 1.0
    root = empty(f"{name}_root", (cx, cy, 0))
    body = empty(f"{name}_body", (cx, cy, LEG_H), root)
    neck = empty(f"{name}_neck", (cx, cy, LEG_H + TOR_H), body)
    torso = soft_box(f"{name}_torso", (TOR_W, DEP, TOR_H), (cx, cy, LEG_H + TOR_H / 2), top, 0.08)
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
                           rib if spec["top"] != "jacket" else mat_twill(name + "_hem", [c * 0.85 for c in top_c]), 0.08, 3))
    if spec.get("belt"):
        bl = mat_leather(name + "_belt", spec["belt"])
        extras.append(soft_box(f"{name}_belt", (TOR_W + 0.06, DEP + 0.06, 0.26), (cx, cy, LEG_H + 0.2), bl, 0.05, 2))
        extras.append(soft_box(f"{name}_buckle", (0.32, 0.08, 0.24), (cx, cy + DEP / 2 + 0.04, LEG_H + 0.2),
                               mat_plain(name + "_gold", lin(hx("E4BB49")), 0.3), 0.03, 2))
    if spec.get("scarf"):
        scm = mat_chunky(name + "_scarf", spec["scarf"])
        extras.append(soft_box(f"{name}_scarf", (1.75, 1.3, 0.5), (cx, cy + 0.02, LEG_H + TOR_H + 0.1), scm, 0.24, 5))
        extras.append(soft_box(f"{name}_tail", (0.5, 0.22, 1.0), (cx - 0.3, cy + DEP / 2 + 0.12, LEG_H + TOR_H - 0.5), scm, 0.1, 3))
        extras[-1].rotation_euler = (0, math.radians(14), 0)
        extras.append(ball(f"{name}_pom", 0.2, (cx - 0.42, cy + DEP / 2 + 0.2, LEG_H + TOR_H - 1.05), scm))
    for e in extras:
        parent_keep(e, torso)
    rigs = {}
    for side, sx in (("L", -1), ("R", 1)):          # build faces +Y, so +X is the character's right
        ax = cx + sx * (TOR_W / 2 + 0.5)
        sh = empty(f"{name}_arm{side}", (ax, cy, LEG_H + TOR_H - 0.5), body)
        sleeve = soft_box(f"{name}_sleeve{side}", (0.98, 0.98, 1.55), (ax, cy, LEG_H + TOR_H - 0.775), top, 0.08)
        cuff = soft_box(f"{name}_cuff{side}", (1.03, 1.03, 0.26), (ax, cy, LEG_H + 0.52), rib, 0.08, 3)
        hand = soft_box(f"{name}_hand{side}", (0.92, 0.92, 0.52), (ax, cy, LEG_H + 0.2), handm, 0.16 if spec.get("gloves") else 0.12)
        for o in (sleeve, cuff, hand):
            parent_keep(o, sh)
        hp = empty(f"{name}_leg{side}", (cx + sx * 0.5, cy, LEG_H), body)
        leg = soft_box(f"{name}_pant{side}", (0.98, 0.98, 1.25), (cx + sx * 0.5, cy, LEG_H - 0.625), pants, 0.07)
        roll = soft_box(f"{name}_roll{side}", (1.04, 1.04, 0.22), (cx + sx * 0.5, cy, LEG_H - 1.22), pants, 0.06, 3)
        sockb = soft_box(f"{name}_sock{side}", (0.86, 0.86, 0.36), (cx + sx * 0.5, cy, 0.52), sock, 0.05, 2)
        shoe = soft_box(f"{name}_shoe{side}", (1.04, 1.3, 0.42), (cx + sx * 0.5, cy + 0.14, 0.21), shoes, 0.16)
        sole = soft_box(f"{name}_sole{side}", (1.04, 1.24, 0.1), (cx + sx * 0.5, cy + 0.1, 0.05),
                        mat_plain(name + "_sole", lin((0.96, 0.96, 0.95)), 0.7), 0.04, 2)
        stripe = soft_box(f"{name}_stripe{side}", (1.04, 1.24, 0.07), (cx + sx * 0.5, cy + 0.1, 0.16),
                          mat_plain(name + "_stripe", spec.get("stripe", lin((0.85, 0.2, 0.2))), 0.5), 0.02, 2)
        parts = [leg, roll, sockb, shoe, sole, stripe]
        if spec.get("boots"):
            for o in (roll, sockb, shoe, stripe):
                o.hide_render = o.hide_viewport = True
                bpy.data.objects.remove(o)
            bm_ = mat_leather(name + "_boot", spec["boots"])
            boot = soft_box(f"{name}_boot{side}", (1.06, 1.08, 0.85), (cx + sx * 0.5, cy + 0.02, 0.48), bm_, 0.12, 4)
            toe = soft_box(f"{name}_toe{side}", (1.04, 1.3, 0.42), (cx + sx * 0.5, cy + 0.14, 0.22), bm_, 0.18, 4)
            top_ = soft_box(f"{name}_bootcuff{side}", (1.1, 1.12, 0.14), (cx + sx * 0.5, cy + 0.02, 0.88), bm_, 0.05, 2)
            parts = [leg, sole, boot, toe, top_]
        for o in parts:
            parent_keep(o, hp)
    HW, HH, HD = 1.45, 1.38, 1.38
    hz = LEG_H + TOR_H + HH / 2 + 0.02
    head = head_mesh(f"{name}_head", HW, HH, HD, mat_face(name + "_face", sk))
    head.location = (cx, cy, hz)
    parent_keep(head, neck)
    for sx in (-1, 1):                              # small ears, like the reference
        ear = ball(f"{name}_ear{'LR'[sx > 0]}", 0.17, (cx + sx * (HW / 2 - 0.02), cy - 0.08, hz - 0.06), skin, (0.35, 0.7, 0.95))
        parent_keep(ear, head)
    hparts = build_hair(f"HairToon_{name}", spec["hair"], Vector((cx, cy, hz)), hz + HH / 2, HW, HD, hairm, k + 3)
    parent_keep(fuse(f"HairToon_{name}", hparts, hairm), head)
    root.rotation_euler.z = math.pi                 # face -Y (yaw 0 = facing a camera at -Y)
    s = spec.get("scale", 1.0)
    root.scale = (s, s, s)
    meta[name] = {"home": [cx, cy, 0.0], "height": (hz + HH / 2) * s, "head_top": (hz + HH / 2 + 0.3) * s,
                  "shoulder": LEG_H + TOR_H, "arm_len": 2.0, "skin": list(spec["skin_srgb"]), "hair": list(spec["hair_c_srgb"]), "atlas": None, "face_uv": [0, 1, 0, 1]}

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
