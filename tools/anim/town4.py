"""town4: a bright Roblox toy town (built in studs; R6 avatar ~5.2 tall).

Zones (build only what a shot needs):
  lane   - cobble lane along +y (x=0, y -40..20), cottages with shingle roofs, lawns with grass tufts,
           picket fences + gates, flower boxes, mailboxes, round trees
  plaza  - cobble square around (0, 45): clock tower, fountain, market stalls with fruit crates,
           brick/plaster townhouses with arched windows, striped awnings, shop signs, lamps, bunting,
           a church with stained glass at the far end
  park   - west of the lane (x -70..-35): grass, winding path, benches, flowerbeds, pond, trees
Always: grass ground, rolling hills with tiny houses, puffy clouds.
"""
import math
import random

import bpy
from mathutils import Vector

import rbx2
from rbx2 import srgb

R = math.radians
_MAT = {}


def m(name, c, rough=0.55, tex=None, emit=0.0, scale=1.0):
    key = (name, tuple(round(x, 3) for x in c), tex, emit, scale)
    if key in _MAT:
        return _MAT[key]
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    nt = mt.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(c), 1)
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.35
    except KeyError:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if tex == "grass":
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.08 * scale
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].color = (*srgb(tuple(x * 0.82 for x in c)), 1)
        r.color_ramp.elements[1].color = (*srgb(tuple(min(1, x * 1.12) for x in c)), 1)
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    elif tex in ("brick", "cobble", "shingle", "plank"):
        br = nt.nodes.new("ShaderNodeTexBrick")
        sc, mort, sq = {"brick": (0.9, 0.025, 2.0), "cobble": (0.3, 0.06, 1.3), "shingle": (0.7, 0.03, 1.4),
                        "plank": (0.45, 0.012, 6.0)}[tex]
        br.inputs["Scale"].default_value = sc * scale
        br.inputs["Mortar Size"].default_value = mort
        br.squash = 1.0
        br.inputs["Row Height"].default_value = 0.25 if tex != "plank" else 0.25
        br.inputs["Brick Width"].default_value = 0.25 * sq
        br.inputs["Color1"].default_value = (*srgb(c), 1)
        br.inputs["Color2"].default_value = (*srgb(tuple(x * (0.72 if tex == "cobble" else 0.86) for x in c)), 1)
        mc = {"brick": (0.86, 0.83, 0.78), "cobble": tuple(x * 0.7 for x in c), "shingle": tuple(x * 0.6 for x in c),
              "plank": tuple(x * 0.6 for x in c)}[tex]
        br.inputs["Mortar"].default_value = (*srgb(mc), 1)
        br.inputs["Bias"].default_value = 0.0
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
        bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.35 if tex != "plank" else 0.15
        nt.links.new(br.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(c), 1)
        b.inputs["Emission Strength"].default_value = emit
    _MAT[key] = mt
    return mt


def box(size, loc, mt, bevel=0.06, rotz=0.0, roty=0.0, rotx=0.0):
    o = rbx2.rbox(size, loc, mt, None, bevel, 1)
    for p in o.data.polygons:
        p.use_smooth = False
    o.rotation_euler = (rotx, roty, rotz)
    return o


def cyl(r, h, loc, mt, v=24, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v, location=loc, rotation=rot)
    o = bpy.context.object
    o.data.materials.append(mt)
    return o


def ball(r, loc, mt, sub=2, smooth=True, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.object
    o.scale = scale
    o.data.materials.append(mt)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


class Group:
    """Collect objects made inside a `with`, then rotate/move them as one (build at origin facing -y)."""

    def __init__(self, loc, yaw=0.0):
        self.loc, self.yaw = Vector(loc), yaw

    def __enter__(self):
        self.before = set(bpy.data.objects)
        return self

    def __exit__(self, *a):
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        for o in bpy.data.objects:
            if o in self.before or o.parent is not None:
                continue
            v = o.location.copy()
            o.location = (self.loc.x + v.x * c - v.y * s, self.loc.y + v.x * s + v.y * c, self.loc.z + v.z)
            o.rotation_euler.z += self.yaw


WALLS = [(0.99, 0.85, 0.55), (0.98, 0.74, 0.78), (0.62, 0.84, 0.98), (0.72, 0.92, 0.66), (0.86, 0.76, 0.98),
         (1.0, 0.7, 0.5), (0.98, 0.95, 0.88)]
ROOFS = [(0.95, 0.75, 0.2), (0.86, 0.25, 0.25), (0.25, 0.45, 0.85), (0.4, 0.3, 0.62), (0.25, 0.6, 0.42),
         (0.95, 0.5, 0.2)]
WHITE = (0.97, 0.97, 0.95)
FLOWERS = [(1, 0.3, 0.5), (1, 0.85, 0.2), (0.6, 0.4, 1), (1, 1, 1), (1, 0.5, 0.2)]


# ------------------------------------------------------------------ small props
def flowerbox(x, y, z, w, rng):
    box((w, 1.3, 0.9), (x, y, z), m("planter", (0.62, 0.38, 0.2), 0.6, "plank"))
    box((w - 0.2, 1.1, 0.2), (x, y, z + 0.5), m("soil", (0.3, 0.2, 0.12), 0.9))
    for k in range(int(w / 0.8)):
        ball(0.42, (x - w / 2 + 0.5 + k * 0.8, y + rng.uniform(-0.2, 0.2), z + 0.85), m("fl", rng.choice(FLOWERS), 0.5), 1)
        box((0.15, 0.15, 0.5), (x - w / 2 + 0.5 + k * 0.8, y, z + 0.55), m("stem", (0.25, 0.6, 0.2), 0.6), 0)


def window(x, y, z, w, h, face, arched=False, glass_c=(0.62, 0.84, 0.98), shutters=None):
    """Window on a wall whose outward normal is face*y."""
    trim = m("trim", WHITE, 0.4)
    glass = m("glass", glass_c, 0.06)
    box((w + 0.6, 0.5, h + 0.6), (x, y, z), trim)
    box((w, 0.6, h), (x, y + face * 0.05, z), glass)
    box((0.2, 0.7, h), (x, y + face * 0.08, z), trim, 0)
    box((w, 0.7, 0.2), (x, y + face * 0.08, z + (0.15 if not arched else -h * 0.15)), trim, 0)
    box((w + 1.0, 0.9, 0.3), (x, y + face * 0.25, z - h / 2 - 0.35), trim)
    if arched:
        cyl(w / 2 + 0.3, 0.5, (x, y, z + h / 2), trim, 24, (R(90), 0, 0))
        cyl(w / 2, 0.6, (x, y + face * 0.05, z + h / 2), glass, 24, (R(90), 0, 0))
    if shutters:
        sm = m("shut", shutters, 0.5, "plank", scale=2.0)
        for sx in (-1, 1):
            box((w * 0.45, 0.35, h + 0.4), (x + sx * (w * 0.75 + 0.4), y + face * 0.1, z), sm)


def door(x, y, face, color, arched=True):
    trim = m("trim", WHITE, 0.4)
    box((4.6, 0.5, 7.4), (x, y, 3.7), trim)
    box((3.8, 0.7, 6.8), (x, y + face * 0.05, 3.4), m("door", color, 0.45, "plank", scale=2.0))
    if arched:
        cyl(2.3, 0.5, (x, y, 7.4), trim, 24, (R(90), 0, 0))
        cyl(1.9, 0.7, (x, y + face * 0.05, 6.8), m("door", color, 0.45, "plank", scale=2.0), 24, (R(90), 0, 0))
    ball(0.25, (x + 1.3, y + face * 0.5, 3.4), m("knob", (0.95, 0.8, 0.3), 0.25), 1)
    box((5.0, 2.2, 0.5), (x, y + face * 1.2, 0.25), m("step", (0.8, 0.78, 0.74), 0.7, "cobble"))


def roof_gable(w, d, h, z, mt, overhang=1.2):
    """Shingled gable roof along y (ridge along y), built at x=0,y=0."""
    hw = w / 2 + overhang
    ang = math.atan2(h, hw)
    L = math.hypot(hw, h)
    for sx in (-1, 1):
        box((L, d + 2 * overhang, 0.6), (sx * hw / 2, 0, z + h / 2), mt, 0.05, roty=sx * ang)
    v = [(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (0, -d / 2, z + h * (w / 2) / hw)]
    tri = m("gable", WHITE, 0.6)
    for yy in (-d / 2, d / 2):
        me = bpy.data.meshes.new("gable")
        me.from_pydata([(a, yy, c) for a, _b, c in v], [], [(0, 1, 2)])
        me.update()
        o = bpy.data.objects.new("gable", me)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(tri)
    box((0.8, d + 2 * overhang + 0.2, 0.8), (0, 0, z + h + 0.1), mt, 0.15)


def grass_tufts(x0, x1, y0, y1, n, rng, color=(0.3, 0.72, 0.2)):
    """Low-poly 3D grass tufts scattered over an area (linked duplicates of one tuft mesh)."""
    if "tuft" not in bpy.data.meshes:
        verts, faces = [], []
        for k in range(5):
            a = k / 5 * 2 * math.pi + 0.3
            dx, dy = math.cos(a), math.sin(a)
            px, py = -dy * 0.12, dx * 0.12
            base = len(verts)
            verts += [(-px, -py, 0), (px, py, 0), (dx * 0.35, dy * 0.35, 1.0)]
            faces.append((base, base + 1, base + 2))
        me = bpy.data.meshes.new("tuft")
        me.from_pydata(verts, [], faces)
        me.update()
        me.materials.append(m("tuftm", color, 0.7))
    me = bpy.data.meshes["tuft"]
    for i in range(n):
        o = bpy.data.objects.new("tuft", me)
        bpy.context.collection.objects.link(o)
        o.location = (rng.uniform(x0, x1), rng.uniform(y0, y1), 0.0)
        s = rng.uniform(0.6, 1.1)
        o.scale = (s, s, s * rng.uniform(0.8, 1.3))
        o.rotation_euler.z = rng.uniform(0, 6.28)


def tree(x, y, rng, s=1.0):
    box((1.2 * s, 1.2 * s, 7 * s), (x, y, 3.5 * s), m("trunk", (0.52, 0.34, 0.2), 0.8, "plank", scale=2.0), 0.1)
    leaf = m("leaf", rng.choice([(0.32, 0.74, 0.28), (0.42, 0.82, 0.3), (0.26, 0.64, 0.3)]), 0.7)
    for k in range(5):
        ball(rng.uniform(2.4, 3.2) * s, (x + rng.uniform(-1.8, 1.8) * s, y + rng.uniform(-1.8, 1.8) * s,
                                          (8.2 + rng.uniform(-0.6, 2.2)) * s), leaf, 1, smooth=False)


def picket(x0, y0, x1, y1, gap=None):
    """Picket fence from (x0,y0) to (x1,y1); optional gate gap (t0,t1) in 0..1."""
    pm = m("picket", WHITE, 0.45)
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.atan2(y1 - y0, x1 - x0)
    n = int(L / 1.3)
    for i in range(n + 1):
        t = i / max(1, n)
        if gap and gap[0] < t < gap[1]:
            continue
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        box((0.7, 0.3, 3.0), (px, py, 1.5), pm, 0.08, rotz=ang)
        box((0.5, 0.3, 0.5), (px, py, 3.1), pm, 0.0, rotz=ang, roty=0, rotx=0).rotation_euler.y = R(45)
    segs = [(0, 1)] if not gap else [(0, gap[0]), (gap[1], 1)]
    for a, b in segs:
        cx, cy = x0 + (x1 - x0) * (a + b) / 2, y0 + (y1 - y0) * (a + b) / 2
        for z in (1.0, 2.2):
            box((L * (b - a), 0.25, 0.35), (cx, cy, z), pm, 0.04, rotz=ang)


def lamp(x, y):
    k = m("iron", (0.12, 0.13, 0.15), 0.35)
    cyl(0.45, 0.6, (x, y, 0.3), k, 12)
    cyl(0.18, 8.0, (x, y, 4.3), k, 10)
    box((1.3, 1.3, 1.6), (x, y, 9.0), m("lanternglass", (1.0, 0.92, 0.7), 0.2, emit=1.2), 0.1)
    box((1.6, 1.6, 0.3), (x, y, 9.9), k)
    bpy.ops.mesh.primitive_cone_add(radius1=0.9, depth=0.6, vertices=4, location=(x, y, 10.3))
    bpy.context.object.data.materials.append(k)


def bench(x, y, yaw=0.0):
    wood = m("benchwood", (0.62, 0.38, 0.2), 0.6, "plank", scale=3.0)
    k = m("iron", (0.12, 0.13, 0.15), 0.35)
    with Group((x, y, 0), yaw):
        for dy in (-0.45, 0, 0.45):
            box((5.0, 0.38, 0.22), (0, dy, 1.6), wood, 0.04)
        for dz in (2.3, 2.8):
            box((5.0, 0.22, 0.38), (0, 0.75, dz), wood, 0.04)
        for sx in (-2.1, 2.1):
            box((0.25, 1.6, 1.5), (sx, 0.1, 0.8), k, 0.03)


def mailbox(x, y, yaw=0.0):
    with Group((x, y, 0), yaw):
        box((0.35, 0.35, 3.4), (0, 0, 1.7), m("post", (0.6, 0.4, 0.22), 0.7))
        box((1.0, 1.6, 0.9), (0, 0, 3.6), m("mbox", (0.2, 0.45, 0.85), 0.4))
        box((0.1, 0.5, 0.6), (0.55, 0.3, 4.1), m("flag", (0.9, 0.15, 0.2), 0.4), 0)


def bunting(p0, p1, sag=1.4, rng=None):
    rng = rng or random.Random(5)
    p0, p1 = Vector(p0), Vector(p1)
    cv = bpy.data.curves.new("rope", "CURVE")
    cv.dimensions = "3D"; cv.bevel_depth = 0.04
    sp = cv.splines.new("POLY"); sp.points.add(12)
    pts = []
    for i, p in enumerate(sp.points):
        t = i / 12
        q = p0.lerp(p1, t); q.z -= sag * 4 * t * (1 - t)
        p.co = (*q, 1); pts.append(q)
    ob = bpy.data.objects.new("rope", cv); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(m("rope", (0.9, 0.9, 0.9), 0.6))
    d = (p1 - p0).normalized()
    n = int((p1 - p0).length / 1.6)
    for i in range(1, n):
        t = i / n
        q = p0.lerp(p1, t); q.z -= sag * 4 * t * (1 - t)
        me = bpy.data.meshes.new("flag")
        a = q - d * 0.6; b = q + d * 0.6; c = q - Vector((0, 0, 1.3))
        me.from_pydata([tuple(a), tuple(b), tuple(c)], [], [(0, 1, 2)]); me.update()
        o = bpy.data.objects.new("flag", me); bpy.context.collection.objects.link(o)
        o.data.materials.append(m("bunt", [(0.95, 0.25, 0.3), (0.2, 0.5, 0.95), (1, 0.85, 0.2), (0.3, 0.8, 0.4),
                                          (0.9, 0.4, 0.9)][i % 5], 0.6))


# ------------------------------------------------------------------ buildings
def cottage(x, y, yaw, rng, w=18, d=14):
    """One-storey cottage with a shingled gable roof, built facing -y then turned by yaw."""
    wallc = rng.choice(WALLS)
    with Group((x, y, 0), yaw):
        box((w + 0.8, d + 0.8, 1.2), (0, 0, 0.6), m("found", (0.7, 0.68, 0.64), 0.8, "cobble"))
        box((w, d, 11), (0, 0, 6.6), m("wall", wallc, 0.65))
        for zz in (1.4, 12.0):
            box((w + 0.3, d + 0.3, 0.5), (0, 0, zz), m("trim", WHITE, 0.4))
        roof_gable(w, d, 7.5, 12.1, m("shingle", rng.choice(ROOFS), 0.55, "shingle", scale=1.0))
        door(0, -d / 2, -1, rng.choice([(0.55, 0.32, 0.18), (0.2, 0.45, 0.8), (0.85, 0.2, 0.25), (0.25, 0.6, 0.4)]))
        sh = rng.choice([(0.25, 0.45, 0.8), (0.25, 0.6, 0.4), (0.85, 0.25, 0.25), None])
        for sx in (-1, 1):
            window(sx * w * 0.3, -d / 2, 6.6, 3.6, 4.0, -1, shutters=sh)
            flowerbox(sx * w * 0.3, -d / 2 - 0.9, 3.9, 4.4, rng)
        box((2.0, 2.0, 6), (w * 0.28, d * 0.15, 17.5), m("chim", (0.72, 0.36, 0.28), 0.7, "brick"))


def townhouse(x, y, yaw, rng, w=14, floors=3, shop=None, brick=None):
    """Plaza townhouse: brick or plaster, arched windows, cornice, optional shopfront + striped awning."""
    H = 5 + floors * 6
    brick = rng.random() < 0.45 if brick is None else brick
    col = rng.choice([(0.72, 0.3, 0.24), (0.66, 0.36, 0.3)]) if brick else rng.choice(WALLS)
    wm = m("tbrick" if brick else "tplaster", col, 0.7, "brick" if brick else None)
    with Group((x, y, 0), yaw):
        box((w, 12, H), (0, 6, H / 2), wm, 0.05)
        trim = m("trim", WHITE, 0.4)
        box((w + 0.6, 1.0, 0.8), (0, -0.2, H - 0.2), trim)
        box((w + 1.0, 1.4, 0.5), (0, -0.3, H + 0.4), trim)
        for f in range(1, floors):
            z = 5 + f * 6
            box((w + 0.3, 0.7, 0.35), (0, -0.1, z - 3.3), trim)
            for k in range(2 if w < 13 else 3):
                n = 2 if w < 13 else 3
                window(-w / 2 + (k + 0.5) * w / n, -0.05, z - 0.4, 2.4, 3.6, -1, arched=True,
                       shutters=None)
        if shop:
            name, sc = shop
            box((w - 1.5, 0.6, 5.0), (0, -0.1, 3.0), m("shopglass", (0.7, 0.86, 0.95), 0.06, emit=0.15))
            box((0.5, 0.8, 5.6), (-w / 2 + 0.8, -0.2, 3.0), trim)
            box((0.5, 0.8, 5.6), (w / 2 - 0.8, -0.2, 3.0), trim)
            box((3.4, 0.9, 5.2), (w / 2 - 3.2, -0.25, 2.8), m("sdoor", (0.45, 0.28, 0.16), 0.5, "plank", scale=2.0))
            # striped awning
            n = int(w / 1.4)
            for k in range(n):
                c = sc if k % 2 == 0 else WHITE
                box((w / n + 0.02, 3.2, 0.2), (-w / 2 + (k + 0.5) * w / n, -1.5, 6.6), m("awn", c, 0.6), 0.02,
                    rotx=R(-22))
                ball(w / n / 2, (-w / 2 + (k + 0.5) * w / n, -3.0, 6.0), m("awn", c, 0.6), 1, scale=(1, 0.35, 0.9))
            box((min(w - 2, len(name) * 1.1 + 1.6), 0.5, 1.6), (0, -0.4, 8.2), m("sign", sc, 0.5), 0.08)
            bpy.ops.object.text_add(location=(0, -0.72, 8.2), rotation=(R(90), 0, 0))
            t = bpy.context.object
            t.data.body = name; t.data.size = 1.15; t.data.align_x = "CENTER"; t.data.align_y = "CENTER"
            t.data.extrude = 0.05
            t.data.materials.append(m("signtext", WHITE, 0.4, emit=0.3))
        else:
            door(0, -0.05, -1, rng.choice([(0.2, 0.45, 0.8), (0.55, 0.32, 0.18), (0.3, 0.55, 0.35)]))
            for sx in (-1, 1):
                window(sx * w * 0.32, -0.05, 4.2, 2.4, 3.4, -1)


def church(x, y, yaw):
    st = m("stone", (0.93, 0.92, 0.9), 0.75, "brick", scale=0.7)
    with Group((x, y, 0), yaw):
        box((22, 30, 18), (0, 15, 9), st, 0.05)
        roof_gable(22, 30, 9, 18, m("churchroof", (0.25, 0.45, 0.85), 0.5, "shingle"))
        box((9, 9, 34), (0, -2, 17), st, 0.05)
        bpy.ops.mesh.primitive_cone_add(radius1=6.6, depth=12, vertices=4, location=(0, -2, 40), rotation=(0, 0, R(45)))
        bpy.context.object.data.materials.append(m("churchroof", (0.25, 0.45, 0.85), 0.5, "shingle"))
        cyl(3.0, 0.5, (0, -6.6, 27), m("clockface", WHITE, 0.3, emit=0.2), 32, (R(90), 0, 0))
        box((0.25, 0.2, 2.4), (0, -6.9, 27.8), m("hand", (0.1, 0.1, 0.1), 0.4), 0)
        box((1.8, 0.2, 0.25), (0.8, -6.9, 27), m("hand", (0.1, 0.1, 0.1), 0.4), 0)
        door(0, -6.55, -1, (0.5, 0.3, 0.18))
        cols = [(0.95, 0.2, 0.2), (1, 0.6, 0.1), (1, 0.9, 0.2), (0.3, 0.8, 0.3), (0.2, 0.5, 0.95), (0.6, 0.3, 0.9)]
        for k in range(5):
            for sx in (-1, 1):
                gx = sx * 11
                yy = 4 + k * 5.5
                box((0.6, 2.4, 6), (gx, yy, 8.5), m("stained", cols[(k + (sx > 0)) % 6], 0.1, emit=0.8), 0.02,
                    rotz=0)
                cyl(1.2, 0.6, (gx, yy, 11.5), m("stained", cols[(k + 2) % 6], 0.1, emit=0.8), 16, (0, R(90), 0))


def clock_tower(x, y):
    st = m("towerst", (0.95, 0.93, 0.88), 0.7, "brick", scale=0.8)
    box((6, 6, 3), (x, y, 1.5), m("towerbase", (0.75, 0.73, 0.7), 0.7, "cobble"))
    box((5, 5, 26), (x, y, 16), st, 0.05)
    for sy in (-1, 1):
        cyl(1.9, 0.4, (x, y + sy * 2.6, 24), m("clockface", WHITE, 0.3, emit=0.2), 32, (R(90), 0, 0))
        box((0.18, 0.15, 1.5), (x, y + sy * 2.85, 24.5), m("hand", (0.1, 0.1, 0.1), 0.4), 0)
        box((1.1, 0.15, 0.18), (x + 0.45, y + sy * 2.85, 24), m("hand", (0.1, 0.1, 0.1), 0.4), 0)
    box((6, 6, 0.8), (x, y, 29.4), m("trim", WHITE, 0.4))
    bpy.ops.mesh.primitive_cone_add(radius1=4.2, depth=7, vertices=4, location=(x, y, 33.3), rotation=(0, 0, R(45)))
    bpy.context.object.data.materials.append(m("towerroof", (0.86, 0.25, 0.25), 0.5, "shingle"))


def fountain(x, y):
    st = m("fstone", (0.85, 0.84, 0.82), 0.6, "cobble")
    water = m("water", (0.35, 0.7, 0.95), 0.05)
    cyl(6, 1.6, (x, y, 0.8), st, 32)
    cyl(5.3, 0.4, (x, y, 1.45), water, 32)
    cyl(0.9, 4.5, (x, y, 3.0), st, 16)
    cyl(2.6, 0.6, (x, y, 5.2), st, 24)
    cyl(2.2, 0.3, (x, y, 5.45), water, 24)
    ball(0.8, (x, y, 6.2), water, 2)


def stall(x, y, yaw, rng, color):
    wood = m("stallwood", (0.65, 0.42, 0.24), 0.65, "plank", scale=2.0)
    with Group((x, y, 0), yaw):
        box((9, 3.2, 3.2), (0, 0, 1.6), wood, 0.06)
        for sx in (-4.2, 4.2):
            for sy in (-1.4, 1.4):
                box((0.4, 0.4, 8), (sx, sy, 4), wood, 0.04)
        for k in range(7):
            c = color if k % 2 == 0 else WHITE
            box((1.32, 4.6, 0.2), (-4.0 + k * 1.33, -0.3, 8.0), m("awn", c, 0.6), 0.02, rotx=R(-12))
        fruit = [(0.95, 0.2, 0.2), (1, 0.6, 0.1), (0.4, 0.8, 0.2), (1, 0.85, 0.2), (0.6, 0.25, 0.6)]
        for k in range(4):
            cx = -3.2 + k * 2.1
            box((1.9, 1.6, 0.8), (cx, -0.6, 3.6), wood, 0.04)
            c = fruit[(k + rng.randint(0, 4)) % 5]
            for j in range(6):
                ball(0.36, (cx - 0.6 + (j % 3) * 0.6, -0.9 + (j // 3) * 0.6, 4.25), m("fruit", c, 0.35), 1)
        box((3.0, 0.3, 1.4), (0, -1.7, 9.4), m("sign", color, 0.5), 0.06)
        cyl(0.9, 2.0, (5.6, -0.8, 1.0), wood, 14)


def hills(rng):
    for k in range(12):
        x = rng.uniform(-260, 260)
        o = ball(rng.uniform(45, 80), (x, rng.choice([-1, 1]) * rng.uniform(170, 260) + 50, -22), m("hill", (0.4, 0.78, 0.34), 0.9),
                 3, scale=(1.2, 1.0, 0.55))
    for k in range(40):                      # tiny far houses
        a = rng.uniform(0, 6.28)
        rr = rng.uniform(120, 200)
        hx, hy = math.cos(a) * rr, math.sin(a) * rr + 40
        s = rng.uniform(2.5, 4)
        box((s * 2, s * 2, s * 1.6), (hx, hy, s * 0.8 + 2), m("farwall", rng.choice(WALLS), 0.7), 0.1)
        bpy.ops.mesh.primitive_cone_add(radius1=s * 1.6, depth=s * 1.4, vertices=4, location=(hx, hy, s * 2.3 + 2),
                                        rotation=(0, 0, R(45)))
        bpy.context.object.data.materials.append(m("farroof", rng.choice(ROOFS), 0.6))
    cm = m("cloud", (1, 1, 1), 0.9, emit=0.35)
    for k in range(10):
        cx, cy, cz = rng.uniform(-150, 150), rng.uniform(140, 240), rng.uniform(55, 85)
        for j in range(5):
            ball(rng.uniform(5, 8), (cx + j * 6 - 12, cy, cz + rng.uniform(-1, 2)), cm, 2, scale=(1, 1, 0.6))


# ------------------------------------------------------------------ zones
def lane(rng):
    box((12, 90, 0.3), (0, -10, 0.05), m("lanecobble", (0.86, 0.76, 0.74), 0.75, "cobble"), 0)
    for sx in (-1, 1):
        box((0.8, 90, 0.6), (sx * 6.2, -10, 0.2), m("curb", (0.92, 0.9, 0.86), 0.7), 0.05)
    for k, y in enumerate((-36, -16, 4, 24)):
        for sx in (-1, 1):
            cottage(sx * 22, y + (5 if sx > 0 else 0), R(-90) if sx < 0 else R(90), rng)
            box((3.6, 13, 0.3), (sx * 11.6, y, 0.08),
                m("path", (0.9, 0.86, 0.8), 0.7, "cobble"), 0, rotz=R(90))
            picket(sx * 8.0, y - 9.5, sx * 8.0, y + 9.5, gap=(0.42, 0.58))
            picket(sx * 8.0, y - 9.5, sx * 14.5, y - 9.5)
            grass_tufts(min(sx * 8.5, sx * 14.5), max(sx * 8.5, sx * 14.5), y - 9, y + 9, 70, rng)
            mailbox(sx * 7.0, y + 3.0, R(90) * -sx)
            tree(sx * 13.5, y + 12.5, rng, 0.8)
    for y in (-24, 0, 16):
        lamp(-6.9, y); lamp(6.9, y + 6)


def plaza(rng):
    cy = 45
    box((64, 52, 0.3), (0, cy, 0.05), m("plazacobble", (0.82, 0.8, 0.78), 0.75, "cobble", scale=0.9), 0)
    fountain(0, cy - 4)
    clock_tower(0, cy + 12)
    shops = [("BAKERY", (0.92, 0.3, 0.3)), ("BOOKS", (0.25, 0.45, 0.85)), ("TOYS", (0.95, 0.6, 0.15)),
             ("CAFE", (0.3, 0.65, 0.4)), ("FLOWERS", (0.9, 0.4, 0.7)), ("CANDY", (0.6, 0.35, 0.85))]
    k = 0
    for sx in (-1, 1):
        for i, yy in enumerate((cy - 18, cy - 4, cy + 10)):
            townhouse(sx * 27, yy, R(-90) if sx < 0 else R(90), rng, w=14, floors=rng.choice([2, 3]),
                      shop=shops[k % len(shops)] if i < 2 else None)
            k += 1
    church(0, cy + 30, 0)
    stall(-13, cy - 14, R(15), rng, (0.92, 0.3, 0.3))
    stall(13, cy - 14, R(-15), rng, (0.25, 0.45, 0.85))
    for sx in (-1, 1):
        for yy in (cy - 20, cy, cy + 18):
            lamp(sx * 22, yy)
        bench(sx * 17, cy + 2, R(90) if sx < 0 else R(-90))
        for yy in (cy - 10, cy + 14):
            box((3, 3, 1.4), (sx * 22, yy, 0.7), m("planter2", (0.85, 0.82, 0.78), 0.6, "cobble"))
            ball(1.6, (sx * 22, yy, 2.0), m("bush", (0.3, 0.7, 0.3), 0.7), 1, smooth=False)
    for yy in (cy - 16, cy - 6, cy + 4):
        bunting((-25, yy, 13), (25, yy + 2, 13), sag=2.0, rng=rng)


CLEAR = []   # (x, y, r) circles kept free of trees / flowerbeds (camera + action), set by a shot before build()


def _clear(x, y):
    return all(math.hypot(x - cx, y - cy) > r for cx, cy, r in CLEAR)


def park(rng):
    box((40, 70, 0.1), (-55, 10, 0.02), m("parkgrass", (0.38, 0.8, 0.27), 0.85, "grass"), 0)
    grass_tufts(-74, -36, -24, 44, 380, rng)
    pts = [(-40, -20), (-48, -5), (-58, 5), (-52, 20), (-44, 32)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        box((4, L + 3, 0.25), ((x0 + x1) / 2, (y0 + y1) / 2, 0.06), m("parkpath", (0.92, 0.85, 0.7), 0.8, "cobble"), 0,
            rotz=math.atan2(x0 - x1, y1 - y0))
    cyl(9, 0.3, (-64, 18, 0.1), m("pond", (0.3, 0.65, 0.92), 0.05), 40)
    cyl(9.6, 0.6, (-64, 18, 0.15), m("pondrim", (0.82, 0.8, 0.76), 0.7, "cobble"), 40)
    for k, (x, y) in enumerate([(-45, -14), (-50, 26), (-41, 30)]):
        if _clear(x, y):
            bench(x, y, R(rng.uniform(-30, 30)))
    for k in range(14):
        x, y = rng.uniform(-72, -38), rng.uniform(-22, 42)
        if _clear(x, y):
            tree(x, y, rng, rng.uniform(0.8, 1.1))
    for k in range(8):
        x, y = rng.uniform(-70, -40), rng.uniform(-20, 40)
        if not _clear(x, y):
            continue
        cyl(2.2, 0.8, (x, y, 0.4), m("bed", (0.55, 0.35, 0.2), 0.8), 16)
        for j in range(8):
            a = j / 8 * 6.28
            ball(0.45, (x + math.cos(a) * 1.4, y + math.sin(a) * 1.4, 1.1), m("fl", rng.choice(FLOWERS), 0.5), 1)


def build(zones=("lane", "plaza"), seed=7):
    rng = random.Random(seed)
    box((800, 800, 1), (0, 0, -0.5), m("ground", (0.38, 0.79, 0.27), 0.85, "grass", scale=0.3), 0)
    if "lane" in zones:
        lane(rng)
    if "plaza" in zones:
        plaza(rng)
    if "park" in zones:
        park(rng)
    hills(rng)
    return rng
