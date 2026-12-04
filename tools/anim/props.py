"""Detailed, textured set pieces built in Blender (no imported assets).

Materials are procedural (brick, planks, tiles, asphalt, concrete, grass, plaster, fabric) and mapped in world units,
so a texture keeps its size on any box. Builders: shopfront(), street_block(), lamp(), tree(), bench(), planter()...
"""
import math
import random

import bpy
from mathutils import Vector

import kit
from stories.nothing_happens import text

R = math.radians
V = Vector
_cache = {}


# ---------------------------------------------------------------- materials
def _coords(nt):
    """World-unit 2D coords that follow the face: walls facing X use (y,z), facing Y use (x,z), floors use (x,y)."""
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep_p.inputs[0])
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep_n.inputs[0])

    def absn(i):
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "ABSOLUTE"
        nt.links.new(sep_n.outputs[i], a.inputs[0])
        return a
    ax, ay, az = absn(0), absn(1), absn(2)
    # vectors for the three projections
    def comb(u, v):
        c = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(u, c.inputs[0]); nt.links.new(v, c.inputs[1])
        return c
    vx = comb(sep_p.outputs[1], sep_p.outputs[2])     # wall facing X
    vy = comb(sep_p.outputs[0], sep_p.outputs[2])     # wall facing Y
    vz = comb(sep_p.outputs[0], sep_p.outputs[1])     # floor / ceiling
    gt_xy = nt.nodes.new("ShaderNodeMath"); gt_xy.operation = "GREATER_THAN"
    nt.links.new(ax.outputs[0], gt_xy.inputs[0]); nt.links.new(ay.outputs[0], gt_xy.inputs[1])
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "VECTOR"
    nt.links.new(gt_xy.outputs[0], m1.inputs["Factor"])
    nt.links.new(vy.outputs[0], m1.inputs[4]); nt.links.new(vx.outputs[0], m1.inputs[5])
    flo = nt.nodes.new("ShaderNodeMath"); flo.operation = "GREATER_THAN"
    nt.links.new(az.outputs[0], flo.inputs[0]); flo.inputs[1].default_value = 0.7
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "VECTOR"
    nt.links.new(flo.outputs[0], m2.inputs["Factor"])
    nt.links.new(m1.outputs[1], m2.inputs[4]); nt.links.new(vz.outputs[0], m2.inputs[5])
    return m2.outputs[1]


def _shade(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c)


def tex(kind, color, scale=1.0, color2=None, rough=0.8, name=None):
    """Procedural textured material. kind: brick | plank | tile | asphalt | concrete | grass | plaster | fabric |
    wood | gravel | shingle | stripes."""
    key = (kind, tuple(color), scale, tuple(color2) if color2 else None, rough)
    if key in _cache:
        return _cache[key]
    m = bpy.data.materials.new(name or f"tex_{kind}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    uv = _coords(nt)
    c2 = color2 or _shade(color, 0.72)

    def noise(sc, detail=4):
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = sc
        n.inputs["Detail"].default_value = detail
        nt.links.new(uv, n.inputs["Vector"])
        return n

    def ramp(fac, a, bb, p0=0.35, p1=0.65):
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = p0, p1
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*a, 1), (*bb, 1)
        nt.links.new(fac, r.inputs[0])
        return r.outputs[0]

    def bump(height, strength=0.25):
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = strength
        nt.links.new(height, bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])

    if kind in ("brick", "tile", "plank", "shingle"):
        br = nt.nodes.new("ShaderNodeTexBrick")
        nt.links.new(uv, br.inputs["Vector"])
        mortar = {"brick": (0.82, 0.8, 0.76), "tile": (0.85, 0.85, 0.82), "plank": _shade(color, 0.45),
                  "shingle": _shade(color, 0.4)}[kind]
        br.inputs["Color1"].default_value = (*color, 1)
        br.inputs["Color2"].default_value = (*c2, 1)
        br.inputs["Mortar"].default_value = (*mortar, 1)
        if kind == "brick":
            br.inputs["Scale"].default_value = 1.0 * scale
            br.inputs["Brick Width"].default_value = 1.0
            br.inputs["Row Height"].default_value = 0.4
            br.inputs["Mortar Size"].default_value = 0.035
            br.offset = 0.5
        elif kind == "tile":
            br.inputs["Scale"].default_value = 0.5 * scale
            br.inputs["Brick Width"].default_value = 1.0
            br.inputs["Row Height"].default_value = 1.0
            br.inputs["Mortar Size"].default_value = 0.03
            br.offset = 0.0
        elif kind == "plank":
            br.inputs["Scale"].default_value = 0.35 * scale
            br.inputs["Brick Width"].default_value = 6.0
            br.inputs["Row Height"].default_value = 1.0
            br.inputs["Mortar Size"].default_value = 0.02
            br.offset = 0.37
        else:  # shingle
            br.inputs["Scale"].default_value = 1.4 * scale
            br.inputs["Brick Width"].default_value = 0.8
            br.inputs["Row Height"].default_value = 0.5
            br.inputs["Mortar Size"].default_value = 0.04
            br.offset = 0.5
        n = noise(6 * scale, 3)
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 0.25
        nt.links.new(br.outputs["Color"], mix.inputs[6]); nt.links.new(n.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        bump(br.outputs["Fac"], 0.35)
    elif kind in ("asphalt", "concrete", "gravel", "plaster", "fabric", "grass"):
        sc = {"asphalt": 9, "concrete": 4, "gravel": 14, "plaster": 2.5, "fabric": 30, "grass": 7}[kind] * scale
        n = noise(sc, 6)
        lo, hi = {"asphalt": (0.3, 0.7), "concrete": (0.25, 0.75), "gravel": (0.3, 0.7), "plaster": (0.15, 0.85),
                  "fabric": (0.3, 0.7), "grass": (0.3, 0.7)}[kind]
        if kind in ("plaster", "concrete") and color2 is None:
            c2 = _shade(color, 0.93)
        nt.links.new(ramp(n.outputs["Fac"], c2, color, lo, hi), b.inputs["Base Color"])
        bump(n.outputs["Fac"], {"asphalt": 0.25, "concrete": 0.12, "gravel": 0.6, "plaster": 0.06, "fabric": 0.15,
                                "grass": 0.3}[kind])
    elif kind == "wood":
        w = nt.nodes.new("ShaderNodeTexWave")
        w.inputs["Scale"].default_value = 2.5 * scale
        w.inputs["Distortion"].default_value = 6
        w.inputs["Detail"].default_value = 3
        nt.links.new(uv, w.inputs["Vector"])
        nt.links.new(ramp(w.outputs["Fac"], c2, color, 0.2, 0.8), b.inputs["Base Color"])
        bump(w.outputs["Fac"], 0.08)
    elif kind == "stripes":
        w = nt.nodes.new("ShaderNodeTexWave")
        w.wave_type = "BANDS"
        w.bands_direction = "X"
        w.wave_profile = "SAW"
        w.inputs["Scale"].default_value = 1.0 * scale
        nt.links.new(uv, w.inputs["Vector"])
        mth = nt.nodes.new("ShaderNodeMath"); mth.operation = "GREATER_THAN"; mth.inputs[1].default_value = 0.5
        nt.links.new(w.outputs["Fac"], mth.inputs[0])
        nt.links.new(ramp(mth.outputs[0], color, c2, 0.49, 0.51), b.inputs["Base Color"])
    _cache[key] = m
    return m


def glass(tint=(0.6, 0.75, 0.85), glow=None):
    """Shop/house window: slightly reflective glass; glow=(r,g,b) makes a lit interior behind it."""
    key = ("glass", tint, glow)
    if key in _cache:
        return _cache[key]
    m = kit.mat("glass%s%s" % (str(tint), str(glow)), tint, rough=0.08, metal=0.2,
                emit=1.4 if glow else 0.0, emit_color=glow)
    _cache[key] = m
    return m


def box(size, loc, m, bevel=0.03, rot=None):
    o = kit.box(size, loc, None, bevel)
    o.data.materials.append(m)
    if rot:
        o.rotation_euler = tuple(R(a) for a in rot)
    return o


# ---------------------------------------------------------------- street furniture
def lamp(x, y, z=0.6, facing=1, lit=True):
    iron = kit.mat("lampiron", (0.12, 0.13, 0.15), rough=0.4, metal=0.6)
    kit.cyl(0.32, 0.5, (x, y, z + 0.25), iron, verts=12)
    kit.cyl(0.13, 6.8, (x, y, z + 3.9), iron, verts=10)
    box((1.6, 0.12, 0.12), (x + 0.75 * facing, y, z + 7.2), iron, 0.02)
    kit.cyl(0.32, 0.5, (x + 1.5 * facing, y, z + 6.9), iron, verts=8, r2=0.18)
    g = kit.sphere(0.26, (x + 1.5 * facing, y, z + 6.62),
                   kit.mat("lampglow", (1, 0.85, 0.55), emit=6 if lit else 0.3, emit_color=(1, 0.8, 0.5)), seg=10)
    return g


def tree(x, y, z=0.0, s=1.0, palette=None, seed=0):
    """Low-poly leafy tree: bark trunk + a cluster of faceted foliage blobs."""
    rnd = random.Random(seed)
    palette = palette or [(0.95, 0.45, 0.12), (0.9, 0.28, 0.12), (0.98, 0.68, 0.18)]
    bark = tex("wood", (0.4, 0.26, 0.15), 3.0, rough=0.9)
    t = kit.cyl(0.32 * s, 3.4 * s, (x, y, z + 1.7 * s), None, verts=8, r2=0.22 * s)
    t.data.materials.append(bark)
    for k in range(6):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.4, 1.1) * s
        h = rnd.uniform(3.6, 5.2) * s
        rad = rnd.uniform(1.0, 1.5) * s
        col = palette[k % len(palette)]
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rad, location=(x + math.cos(a) * r, y + math.sin(a) * r, z + h))
        o = bpy.context.object
        o.data.materials.append(kit.mat("leaf%d" % (k % len(palette)) + str(col), col, rough=0.85))
        o.rotation_euler = (rnd.random(), rnd.random(), rnd.random())


def bench(x, y, z=0.6, yaw=0):
    wood = tex("plank", (0.6, 0.38, 0.2), 2.5)
    iron = kit.mat("benchiron", (0.1, 0.1, 0.12), metal=0.6, rough=0.4)
    root = kit.empty((x, y, z), name="bench")
    parts = [box((3.2, 0.35, 0.12), (x, y - 0.35, z + 1.0), wood), box((3.2, 0.35, 0.12), (x, y + 0.05, z + 1.0), wood),
             box((3.2, 0.12, 0.35), (x, y + 0.4, z + 1.5), wood), box((3.2, 0.12, 0.35), (x, y + 0.4, z + 1.95), wood)]
    for dx in (-1.4, 1.4):
        parts += [box((0.12, 0.9, 1.0), (x + dx, y, z + 0.5), iron, 0.01), box((0.12, 0.12, 1.2), (x + dx, y + 0.42, z + 1.6), iron, 0.01)]
    for p in parts:
        p.parent = root
        p.matrix_parent_inverse = root.matrix_world.inverted()
    root.rotation_euler = (0, 0, R(yaw))


def planter(x, y, z=0.6, flowers=((0.95, 0.3, 0.4), (1, 0.85, 0.2), (0.6, 0.4, 0.95))):
    box((2.2, 1.0, 0.9), (x, y, z + 0.45), tex("brick", (0.55, 0.3, 0.22), 2.0))
    box((2.0, 0.8, 0.1), (x, y, z + 0.88), tex("gravel", (0.3, 0.2, 0.12), rough=1))
    for k in range(7):
        fx = x - 0.8 + k * 0.27
        kit.sphere(0.2, (fx, y + (0.15 if k % 2 else -0.15), z + 1.1), kit.mat("flower%d" % (k % 3), flowers[k % 3]), seg=6)
        kit.sphere(0.22, (fx + 0.1, y, z + 0.98), kit.mat("fleaf", (0.25, 0.55, 0.2)), seg=6)


def bin_(x, y, z=0.6):
    kit.cyl(0.45, 1.3, (x, y, z + 0.65), kit.mat("bin", (0.2, 0.4, 0.25), rough=0.5), verts=14)
    kit.cyl(0.5, 0.12, (x, y, z + 1.33), kit.mat("binlid", (0.12, 0.25, 0.15)), verts=14)


def hydrant(x, y, z=0.6):
    red = kit.mat("hydrant", (0.85, 0.12, 0.1), rough=0.4)
    kit.cyl(0.34, 1.1, (x, y, z + 0.55), red, verts=12)
    kit.sphere(0.36, (x, y, z + 1.15), red, seg=10)
    box((0.9, 0.22, 0.22), (x, y, z + 0.8), red, 0.05)


def mailbox(x, y, z=0.6):
    blue = kit.mat("mailbox", (0.15, 0.3, 0.75), rough=0.4)
    for dx in (-0.3, 0.3):
        box((0.12, 0.12, 0.9), (x + dx, y, z + 0.45), kit.mat("mbleg", (0.1, 0.1, 0.12)), 0.01)
    box((1.0, 0.9, 1.2), (x, y, z + 1.5), blue, 0.08)
    kit.cyl(0.45, 0.9, (x, y, z + 2.1), blue, verts=16, rot=(90, 0, 0))


def bike_rack(x, y, z=0.6, n=3):
    iron = kit.mat("rack", (0.6, 0.62, 0.65), metal=0.8, rough=0.3)
    for k in range(n):
        kit.cyl(0.6, 0.1, (x, y + k * 1.0, z + 0.6), iron, verts=16, rot=(90, 0, 90))


# ---------------------------------------------------------------- buildings
def shopfront(x0, x1, y, depth=12, height=16, side=1, wall=(0.75, 0.35, 0.25), wall_kind="brick",
              trim=(0.95, 0.93, 0.88), awning=((0.9, 0.2, 0.2), (0.98, 0.95, 0.9)), sign=None, sign_color=(1, 0.85, 0.4),
              glow=(1.0, 0.78, 0.45), floors=2, seed=0, roof=True):
    """A shop building whose front faces the street. side=+1: front at y, building extends toward +y? No -
    buildings line the street along Y: the facade is the plane x = x0 (side=+1, building to +x) or x = x1 (side=-1).
    (x0, x1) here are the Y extent; `y` is the facade X position. Kept generic: facade plane X = y."""
    rnd = random.Random(seed)
    fx, (ya, yb) = y, (x0, x1)
    w = yb - ya
    cy = (ya + yb) / 2
    d = depth * side
    wm = tex(wall_kind, wall, 1.0)
    tm = tex("plaster", trim, 1.0, _shade(trim, 0.9), rough=0.6)
    # body (front wall split around the shop window so we can see inside a little)
    box((depth, w, height), (fx + d / 2, cy, 0.6 + height / 2), wm, 0.02)
    face = fx - 0.02 * side
    gf = 5.6        # ground floor height
    # shop window + door
    win_w = w * 0.55
    wy = cy - w * 0.12
    box((0.1, win_w, 3.4), (face, wy, 0.6 + 2.4), glass(glow=glow), 0.0)
    for zz, hh in ((0.6 + 0.55, 0.3), (0.6 + 4.2, 0.3)):
        box((0.3, win_w + 0.4, hh), (face - 0.1 * side, wy, zz), tm, 0.03)
    for dyy in (-win_w / 2, 0, win_w / 2):
        box((0.3, 0.22, 3.6), (face - 0.1 * side, wy + dyy, 0.6 + 2.4), tm, 0.02)
    dy = cy + w * 0.33
    box((0.12, 2.2, 4.0), (face, dy, 0.6 + 2.0), tex("wood", (0.35, 0.22, 0.14), 2.0), 0.02)
    box((0.12, 1.4, 1.6), (face - 0.02 * side, dy, 0.6 + 2.9), glass(glow=glow), 0.0)
    box((0.3, 2.7, 0.3), (face - 0.1 * side, dy, 0.6 + 4.15), tm, 0.02)
    kit.sphere(0.12, (face - 0.18 * side, dy - 0.75, 0.6 + 2.0), kit.mat("knob", (0.85, 0.7, 0.3), metal=0.8), seg=8)
    # interior glimpse: a back shelf + counter behind the glass
    box((0.4, win_w, 2.2), (fx + 3.0 * side, wy, 0.6 + 1.6), kit.mat("shelfin", (0.55, 0.35, 0.2), emit=0.4, emit_color=glow), 0.02)
    # awning: striped, sloped, with a short valance
    box((1.7, w * 0.88, 0.1), (face - 0.8 * side, cy, 0.6 + gf - 0.15),
        tex("stripes", awning[0], 2.4, awning[1], rough=0.7), 0.02, rot=(0, 20 * side, 0))
    box((0.08, w * 0.88, 0.45), (face - 1.6 * side, cy, 0.6 + gf - 0.65), tex("stripes", awning[0], 2.4, awning[1], rough=0.7), 0.01)
    # sign board
    if sign:
        box((0.25, min(w * 0.8, len(sign) * 1.0 + 1.6), 1.5), (face - 0.12 * side, cy, 0.6 + gf + 0.95),
            kit.mat("signboard", (0.12, 0.1, 0.14), rough=0.5), 0.05)
        text(sign, (face - 0.3 * side, cy, 0.6 + gf + 0.5), rot=(90, 0, -90 if side == 1 else 90), size=1.0,
             color=sign_color, emit=2.5)
    # band between floors + upper windows with frames, sills, shutters
    box((0.35, w + 0.1, 0.35), (face - 0.12 * side, cy, 0.6 + gf + 1.9), tm, 0.03)
    n = max(2, int(w / 4.2))
    for f in range(floors):
        zc = 0.6 + gf + 2.0 + 2.6 + f * 4.6
        if zc + 1.6 > 0.6 + height - 1.0:
            break
        for i in range(n):
            yy = ya + (i + 0.5) * w / n
            lit = rnd.random() < 0.35
            box((0.1, 1.7, 2.3), (face, yy, zc), glass((0.35, 0.45, 0.6), glow=(1, 0.8, 0.5) if lit else None), 0)
            box((0.25, 2.1, 0.22), (face - 0.08 * side, yy, zc + 1.25), tm, 0.02)
            box((0.45, 2.2, 0.2), (face - 0.18 * side, yy, zc - 1.25), tm, 0.02)
            box((0.25, 0.18, 2.5), (face - 0.08 * side, yy, zc), tm, 0.01)
            if rnd.random() < 0.5:
                sh = tex("plank", rnd.choice([(0.2, 0.45, 0.35), (0.25, 0.3, 0.55), (0.55, 0.2, 0.2)]), 4.0)
                for s2 in (-1, 1):
                    box((0.12, 0.6, 2.4), (face - 0.1 * side, yy + s2 * 1.25, zc), sh, 0.02)
    # cornice + roof details
    box((0.8, w + 0.4, 0.6), (face - 0.25 * side, cy, 0.6 + height + 0.1), tm, 0.04)
    if roof:
        box((depth, w, 0.2), (fx + d / 2, cy, 0.6 + height + 0.1), tex("gravel", (0.35, 0.35, 0.37)), 0)
        if rnd.random() < 0.6:
            box((1.8, 1.4, 1.0), (fx + d * 0.6, cy + w * 0.2, 0.6 + height + 0.7), kit.mat("ac", (0.75, 0.77, 0.8), metal=0.3), 0.05)
        if rnd.random() < 0.6:
            box((1.0, 1.0, 2.4), (fx + d * 0.75, cy - w * 0.3, 0.6 + height + 1.3), tex("brick", (0.5, 0.25, 0.2), 2.0), 0.02)


STREET_Y0, STREET_Y1 = -3640.0, -3420.0


def street_block(seed=3, lamps=True):
    """Main Street, built from scratch: asphalt road (x -8..8, top z 0.2) with markings + crosswalk, raised sidewalks
    with curbs (|x| 8..14, top 0.6), and a row of detailed shops on both sides from y STREET_Y0 to STREET_Y1."""
    rnd = random.Random(seed)
    L = STREET_Y1 - STREET_Y0
    cy = (STREET_Y0 + STREET_Y1) / 2
    box((16, L, 0.4), (0, cy, 0.0), tex("asphalt", (0.22, 0.22, 0.24), 1.0, (0.15, 0.15, 0.17), rough=0.85), 0)
    line = kit.mat("roadline", (0.95, 0.85, 0.3), rough=0.6)
    y = STREET_Y0
    while y < STREET_Y1:
        box((0.25, 3.0, 0.02), (0, y + 1.5, 0.21), line, 0)
        y += 6.0
    white = kit.mat("crosswalk", (0.95, 0.95, 0.95), rough=0.6)
    for k in range(7):
        box((1.4, 4.0, 0.02), (-6 + k * 2, -3470, 0.21), white, 0)
    side = tex("tile", (0.78, 0.76, 0.72), 1.0, (0.7, 0.68, 0.65), rough=0.7)
    curb = tex("concrete", (0.7, 0.7, 0.68))
    for sx in (-1, 1):
        box((6, L, 0.6), (sx * 11, cy, 0.3), side, 0)
        box((0.4, L, 0.65), (sx * 8.15, cy, 0.32), curb, 0.03)
    palettes = [((0.75, 0.32, 0.25), "brick"), ((0.55, 0.65, 0.78), "plaster"), ((0.95, 0.85, 0.6), "plaster"),
                ((0.5, 0.42, 0.62), "brick"), ((0.62, 0.78, 0.6), "plaster"), ((0.85, 0.55, 0.35), "brick")]
    awnings = [((0.9, 0.2, 0.2), (0.98, 0.95, 0.9)), ((0.2, 0.45, 0.85), (0.98, 0.95, 0.9)),
               ((0.2, 0.6, 0.35), (0.98, 0.95, 0.9)), ((0.95, 0.6, 0.15), (0.98, 0.95, 0.9))]
    signs = {1: ["BAKERY", "COMICS", "ARCADE", "BOOKS", "TOYS", "CAFE", "MUSIC", "DINER"],
             -1: ["PIZZA", "FLOWERS", "GAMES", "ICE CREAM", "PETS", "SHOES", "TAILOR", "DONUTS"]}
    for sx in (1, -1):
        y = STREET_Y0
        i = 0
        while y < STREET_Y1:
            w = rnd.choice((14, 16, 18, 20))
            col, kind = palettes[(i + (0 if sx == 1 else 3)) % len(palettes)]
            shopfront(y, y + w, 14.0 * sx, depth=12, height=rnd.choice((14, 16, 19)), side=sx, wall=col, wall_kind=kind,
                      awning=awnings[(i + (1 if sx == 1 else 0)) % len(awnings)], sign=signs[sx][i % len(signs[sx])],
                      sign_color=[(1, 0.85, 0.4), (0.5, 0.9, 1.0), (1, 0.55, 0.75), (0.6, 1, 0.6)][i % 4],
                      floors=2, seed=seed * 100 + i * 7 + (sx > 0))
            y += w + 0.2
            i += 1
    if lamps:
        for y in lamps if isinstance(lamps, (list, tuple)) else range(int(STREET_Y0) + 9, int(STREET_Y1), 24):
            for sx in (-1, 1):
                lamp(sx * 8.7, y, 0.6, facing=-sx)
