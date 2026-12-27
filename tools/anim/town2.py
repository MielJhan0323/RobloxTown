"""town2: a dense, lived-in Roblox-style street (reference Shorts look).

Pastel gabled houses with white trim and shop fronts on both sides of a road, sidewalks with curbs,
lamp posts with globe lights, low-poly faceted trees, planters, bunting across the street, puffy
clouds, flying gulls and a walking crowd. The street runs along +Y; the road is centred on x=0.
"""
import math
import random

import bpy
from mathutils import Vector

import rbx2
from rbx2 import mat, rbox, cyl, sph

ROAD_W = 10.0
WALK_W = 5.0
HOUSE_X = ROAD_W / 2 + WALK_W          # house fronts at |x| = 10
WALLS = [(0.96, 0.86, 0.62), (0.70, 0.82, 0.95), (0.95, 0.72, 0.68), (0.82, 0.92, 0.80), (0.98, 0.95, 0.90),
         (0.80, 0.74, 0.92), (0.98, 0.80, 0.55), (0.72, 0.88, 0.90)]
ROOFS = [(0.30, 0.33, 0.42), (0.62, 0.25, 0.20), (0.25, 0.35, 0.55), (0.45, 0.30, 0.22)]
AWN = [((0.92, 0.25, 0.25), (1, 1, 1)), ((0.20, 0.45, 0.85), (1, 1, 1)), ((0.25, 0.65, 0.35), (1, 1, 1)),
       ((0.95, 0.70, 0.20), (1, 1, 1))]
SIGNS = ["BAKERY", "BOOKS", "CAFE", "TOYS", "FLOWERS", "PIZZA", "SWEETS", "MUSIC", "ARCADE", "DINER"]


def glow(name, color, s=3.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = s
    return m


def glass_mat():
    m = bpy.data.materials.new("glass")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.55, 0.72, 0.88, 1)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Emission Color"].default_value = (0.75, 0.85, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 0.25
    return m


def gable_roof(x0, x1, y0, y1, z, rise, m, side):
    """Ridge runs along Y (parallel to the street) for side houses; overhang 0.5."""
    o = 0.5
    xa, xb = x0 - o, x1 + o
    ya, yb = y0 - o, y1 + o
    xm = (x0 + x1) / 2
    verts = [(xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), (xm, ya, z + rise), (xm, yb, z + rise)]
    faces = [(0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (2, 3, 5)]
    me = bpy.data.meshes.new("roof")
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new("roof", me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(m)
    sol = ob.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.35
    return ob


def gable_front(x0, x1, y, z, rise, m, depth=0.3):
    """Triangular gable wall facing the street (for houses whose ridge is perpendicular to the street)."""
    xm = (x0 + x1) / 2
    verts = [(x0, y, z), (x1, y, z), (xm, y, z + rise)]
    me = bpy.data.meshes.new("gable")
    me.from_pydata(verts, [], [(0, 1, 2)])
    ob = bpy.data.objects.new("gable", me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(m)
    sol = ob.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = depth
    return ob


def window(x, y, z, side, w=1.6, h=2.0, gm=None, trim=None):
    """side=+1: house on +x, window faces -x."""
    fx = x - side * 0.05
    rbox((0.2, w + 0.35, h + 0.35), (fx, y, z), trim, None, 0.04)
    rbox((0.22, w, h), (fx - side * 0.03, y, z), gm, None, 0.0)
    rbox((0.26, 0.12, h), (fx - side * 0.05, y, z), trim, None, 0.0)
    rbox((0.26, w, 0.12), (fx - side * 0.05, y, z), trim, None, 0.0)
    rbox((0.5, w + 0.5, 0.18), (fx - side * 0.15, y, z - h / 2 - 0.2), trim, None, 0.04)


def house(y0, side, width, rng, gm, trim, shop=True):
    """A house whose front faces the street. side +1 = east (+x) side, -1 = west."""
    depth = 9.0
    h = rng.choice([7.5, 8.5, 9.5, 11.0])
    wall = mat("wall", rng.choice(WALLS), 0.85, kind="cloth")
    roofm = mat("roof", rng.choice(ROOFS), 0.7)
    xf = side * HOUSE_X
    xc = xf + side * depth / 2
    y1 = y0 + width
    yc = (y0 + y1) / 2
    rbox((depth, width - 0.1, h), (xc, yc, h / 2), wall, None, 0.05)
    # corner boards + cornice
    for yy in (y0 + 0.15, y1 - 0.15):
        rbox((0.35, 0.3, h), (xf, yy, h / 2), trim, None, 0.03)
    rbox((0.5, width + 0.1, 0.35), (xf, yc, h), trim, None, 0.05)
    # roof: alternate ridge orientation for a varied skyline
    if rng.random() < 0.5:
        gable_roof(min(xf, xf + side * depth), max(xf, xf + side * depth), y0, y1, h, 3.2, roofm, side)
    else:
        rise = width * 0.42
        gable_front(xf, xf + 0.001, 0, 0, 0, wall)   # placeholder (keeps object counts even)
        verts = [(xf, y0 - 0.4, h), (xf, y1 + 0.4, h), (xf, yc, h + rise),
                 (xf + side * depth, y0 - 0.4, h), (xf + side * depth, y1 + 0.4, h), (xf + side * depth, yc, h + rise)]
        faces = [(0, 2, 5, 3), (1, 4, 5, 2)]
        me = bpy.data.meshes.new("roof2")
        me.from_pydata(verts, [], faces)
        ob = bpy.data.objects.new("roof2", me)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(roofm)
        ob.modifiers.new("sol", "SOLIDIFY").thickness = 0.35
        g_verts = [(xf, y0, h), (xf, y1, h), (xf, yc, h + rise - 0.2)]
        me2 = bpy.data.meshes.new("gab")
        me2.from_pydata(g_verts, [], [(0, 1, 2)])
        g = bpy.data.objects.new("gab", me2)
        bpy.context.collection.objects.link(g)
        g.data.materials.append(wall)
        g.modifiers.new("sol", "SOLIDIFY").thickness = 0.4
        window(xf, yc, h + rise * 0.38, side, 1.0, 1.0, gm, trim)
    # upper windows
    n = max(1, int(width // 3.2))
    for i in range(n):
        wy = y0 + (i + 0.5) * width / n
        window(xf, wy, h - 2.4, side, 1.4, 1.9, gm, trim)
        if h > 10:
            window(xf, wy, h - 5.0, side, 1.4, 1.9, gm, trim)
    # ground floor: shop front with awning + sign, or a front door
    if shop:
        ac, bc = rng.choice(AWN)
        rbox((0.25, width - 1.4, 2.8), (xf - side * 0.06, yc, 1.75), gm, None, 0.0)
        rbox((0.32, width - 1.0, 0.25), (xf - side * 0.08, yc, 3.2), trim, None, 0.03)
        # striped awning (slanted)
        nst = int((width - 1.0) / 0.6)
        for k in range(nst):
            yy = y0 + 0.5 + (k + 0.5) * (width - 1.0) / nst
            m_ = mat("awn", ac if k % 2 == 0 else bc, 0.7, kind="cloth")
            b = rbox((1.9, (width - 1.0) / nst + 0.01, 0.12), (xf - side * 0.85, yy, 3.55), m_, None, 0.0)
            b.rotation_euler.y = math.radians(-side * 24)
        sign = rng.choice(SIGNS)
        bpy.ops.object.text_add(location=(xf - side * 0.2, yc, 4.25))
        t = bpy.context.object
        t.data.body = sign
        t.data.size = 0.75
        t.data.align_x = "CENTER"
        t.data.align_y = "CENTER"
        t.data.extrude = 0.04
        t.rotation_euler = (math.pi / 2, 0, -side * math.pi / 2)
        t.data.materials.append(mat("signtxt", (0.12, 0.14, 0.22), 0.5))
        rbox((0.15, min(width - 1.5, len(sign) * 0.6 + 0.8), 1.0), (xf - side * 0.1, yc, 4.25),
             mat("signbg", (0.98, 0.96, 0.9), 0.6), None, 0.05)
        # shop interior glow
        bpy.ops.object.light_add(type="POINT", location=(xf + side * 1.2, yc, 2.0))
        l = bpy.context.object
        l.data.energy = 60
        l.data.color = (1, 0.85, 0.6)
        l.data.shadow_soft_size = 1.0
        l.data.use_shadow = False
    else:
        door = mat("door", rng.choice([(0.55, 0.3, 0.2), (0.2, 0.35, 0.6), (0.2, 0.5, 0.35)]), 0.5)
        rbox((0.25, 1.4, 2.6), (xf - side * 0.06, yc, 1.3), door, None, 0.04)
        rbox((0.3, 1.8, 0.2), (xf - side * 0.08, yc, 2.7), trim, None, 0.03)
        window(xf, yc - 2.2, 1.9, side, 1.4, 1.6, gm, trim)
        window(xf, yc + 2.2, 1.9, side, 1.4, 1.6, gm, trim)
        rbox((1.2, 1.8, 0.3), (xf - side * 0.6, yc, 0.15), mat("step", (0.75, 0.74, 0.72), 0.8), None, 0.03)


def lowpoly_tree(x, y, s=1.0, rng=None):
    rng = rng or random
    trunk = mat("trunk", (0.42, 0.28, 0.18), 0.8)
    cyl(0.22 * s, 2.6 * s, (x, y, 1.3 * s + 0.3), trunk)
    greens = [(0.30, 0.62, 0.25), (0.38, 0.70, 0.28), (0.25, 0.55, 0.22)]
    for i in range(5):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(0.9, 1.3) * s,
                                              location=(x + rng.uniform(-0.8, 0.8) * s,
                                                        y + rng.uniform(-0.8, 0.8) * s,
                                                        (3.2 + rng.uniform(-0.3, 1.2)) * s))
        o = bpy.context.object
        o.data.materials.append(mat("leaf", rng.choice(greens), 0.75))
        for p in o.data.polygons:
            p.use_smooth = False


def cone_tree(x, y, s=1.0):
    cyl(0.18 * s, 1.0 * s, (x, y, 0.8), mat("trunk", (0.42, 0.28, 0.18), 0.8))
    for i, (r, z) in enumerate(((1.1, 1.6), (0.85, 2.5), (0.6, 3.3))):
        bpy.ops.mesh.primitive_cone_add(radius1=r * s, radius2=0.1, depth=1.3 * s, vertices=10,
                                        location=(x, y, z * s))
        o = bpy.context.object
        o.data.materials.append(mat("leaf2", (0.28, 0.58, 0.32), 0.7))


def lamp(x, y):
    pole = mat("pole", (0.12, 0.13, 0.16), 0.4)
    cyl(0.12, 5.2, (x, y, 2.9), pole)
    rbox((0.15, 1.6, 0.12), (x, y, 5.4), pole, None, 0.03)
    gm = glow("globe", (1.0, 0.96, 0.85), 2.5)
    for dy in (-0.75, 0.75):
        sph(0.33, (x, y + dy, 5.1), gm)


def planter(x, y):
    rbox((1.4, 1.4, 0.7), (x, y, 0.65), mat("plant_box", (0.55, 0.35, 0.22), 0.8), None, 0.05)
    for c in ((0.95, 0.3, 0.45), (1, 0.85, 0.2), (0.6, 0.4, 0.95), (1, 1, 1)):
        sph(0.22, (x + random.uniform(-0.4, 0.4), y + random.uniform(-0.4, 0.4), 1.15),
            mat("flower", c, 0.6))
    sph(0.6, (x, y, 1.0), mat("bush", (0.3, 0.6, 0.28), 0.8), scale=(1, 1, 0.6))


def bunting(y, z=8.5, sag=1.2, n=22):
    pts = []
    x0, x1 = -HOUSE_X + 0.3, HOUSE_X - 0.3
    cols = [(0.95, 0.3, 0.3), (1, 0.85, 0.25), (0.3, 0.7, 0.95), (0.4, 0.8, 0.4), (1, 1, 1), (0.95, 0.55, 0.8)]
    for i in range(n):
        t = (i + 0.5) / n
        x = x0 + (x1 - x0) * t
        zz = z - sag * 4 * t * (1 - t)
        verts = [(x - 0.35, y, zz), (x + 0.35, y, zz), (x, y, zz - 0.75)]
        me = bpy.data.meshes.new("flag")
        me.from_pydata(verts, [], [(0, 1, 2)])
        ob = bpy.data.objects.new("flag", me)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat("flag", cols[i % len(cols)], 0.7))
        pts.append((x, y, zz))
    cv = bpy.data.curves.new("rope", "CURVE")
    cv.dimensions = "3D"
    cv.bevel_depth = 0.025
    sp = cv.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, yy, zz) in zip(sp.points, pts):
        p.co = (x, yy, zz + 0.02, 1)
    ob = bpy.data.objects.new("rope", cv)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat("rope", (0.2, 0.2, 0.2), 0.6))


def clouds(n=12, seed=3, y=150, spread=140):
    r = random.Random(seed)
    cm = bpy.data.materials.new("cloud")
    cm.use_nodes = True
    b = cm.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    b.inputs["Emission Strength"].default_value = 0.85
    b.inputs["Roughness"].default_value = 1.0
    for i in range(n):
        cx, cz = r.uniform(-spread, spread), r.uniform(35, 80)
        cy = y + r.uniform(-20, 40)
        for k in range(r.randint(4, 7)):
            sph(r.uniform(5, 10), (cx + r.uniform(-10, 10), cy, cz + r.uniform(-2, 4)), cm,
                scale=(1.4, 0.8, 0.8))


def gulls(frames, n=5, seed=5):
    r = random.Random(seed)
    body_m = mat("gull", (0.92, 0.93, 0.96), 0.6)
    wing_m = mat("gullw", (0.55, 0.6, 0.7), 0.6)
    for i in range(n):
        g = rbx2.piv((r.uniform(-25, 25), r.uniform(25, 60), r.uniform(14, 26)), name="gull")
        sph(0.35, g.location, body_m, g, scale=(0.6, 1.5, 0.6))
        for sgn in (-1, 1):
            w = rbx2.piv(g.location + Vector((sgn * 0.2, 0, 0.05)), g, "wing")
            rbox((1.6, 0.6, 0.06), g.location + Vector((sgn * 1.0, 0, 0.05)), wing_m, w, 0.02)
            for f in range(1, frames + 1, 6):
                w.rotation_euler.y = math.radians(sgn * (28 if (f // 6) % 2 == 0 else -18))
                w.keyframe_insert("rotation_euler", frame=f)
        vx = r.uniform(-0.12, 0.12)
        g.keyframe_insert("location", frame=1)
        g.location += Vector((vx * frames, r.uniform(-0.05, 0.05) * frames, r.uniform(-1, 1)))
        g.keyframe_insert("location", frame=frames)
        g.rotation_euler.z = math.atan2(-vx, 0.1)
        for fc in g.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def street(y0=-30, y1=140, seed=11):
    """Build the whole street. Returns nothing; camera sits on the road near y=0 looking +Y."""
    rng = random.Random(seed)
    random.seed(seed)
    road = mat("road", (0.32, 0.34, 0.40), 0.8, kind="cloth")
    walk = mat("walk", (0.72, 0.72, 0.74), 0.85, kind="cloth")
    curb = mat("curb", (0.85, 0.85, 0.86), 0.7)
    line = mat("line", (0.96, 0.96, 0.96), 0.6)
    L = y1 - y0
    rbox((ROAD_W, L, 0.1), (0, (y0 + y1) / 2, 0.0), road, None, 0.0)
    for sgn in (-1, 1):
        rbox((WALK_W, L, 0.35), (sgn * (ROAD_W / 2 + WALK_W / 2), (y0 + y1) / 2, 0.17), walk, None, 0.0)
        rbox((0.35, L, 0.4), (sgn * ROAD_W / 2, (y0 + y1) / 2, 0.2), curb, None, 0.04)
        # paving joints
        for yy in range(int(y0), int(y1), 3):
            rbox((WALK_W, 0.05, 0.02), (sgn * (ROAD_W / 2 + WALK_W / 2), yy, 0.36),
                 mat("joint", (0.6, 0.6, 0.63), 0.9), None, 0.0)
    for yy in range(int(y0), int(y1), 6):
        rbox((0.25, 2.6, 0.02), (0, yy, 0.06), line, None, 0.0)
    rbox((400, 400, 0.1), (0, 0, -0.1), mat("ground", (0.45, 0.62, 0.38), 0.9), None, 0.0)
    gm = glass_mat()
    trim = mat("trim", (0.97, 0.97, 0.97), 0.6)
    for sgn in (-1, 1):
        y = y0
        while y < y1:
            w = rng.choice([8.0, 9.0, 10.0, 11.0])
            house(y, sgn, w, rng, gm, trim, shop=rng.random() < 0.65)
            y += w + rng.choice([0.0, 0.0, 1.5])
        for yy in range(int(y0) + 4, int(y1), 14):
            lamp(sgn * (ROAD_W / 2 + 0.8), yy)
        for yy in range(int(y0) + 10, int(y1), 18):
            if rng.random() < 0.6:
                lowpoly_tree(sgn * (ROAD_W / 2 + 2.6), yy, rng.uniform(0.9, 1.2), rng)
            else:
                cone_tree(sgn * (ROAD_W / 2 + 2.6), yy, rng.uniform(1.0, 1.3))
        for yy in range(int(y0) + 7, int(y1), 22):
            planter(sgn * (ROAD_W / 2 + 4.0), yy)
    for yy in (18, 42, 70):
        bunting(yy)
    # houses closing the far end of the street + hills
    for i in range(-3, 4):
        rbox((9, 8, rng.choice([8, 9, 10])), (i * 10, y1 + 6, 4.5), mat("farwall", rng.choice(WALLS), 0.85), None, 0.05)
    clouds()


def crowd(frames, n=12, seed=21, y_range=(8, 60), skip_center=True):
    """Background people walking along the sidewalks and across the road, plus a few standing and chatting."""
    r = random.Random(seed)
    kids = []
    for i in range(n):
        look = rbx2.random_look(seed * 100 + i)
        look.pop("seed")
        side = r.choice([-1, 1])
        lane = side * (ROAD_W / 2 + r.uniform(1.0, 3.8)) if r.random() < 0.7 else r.uniform(-3.5, 3.5)
        y = r.uniform(*y_range)
        k = rbx2.Kid(f"crowd{i}", (lane, y, 0.35 if abs(lane) > ROAD_W / 2 else 0.0), exprs=("neutral", "smile", "blink"),
                     seed=seed * 7 + i, scale=r.uniform(0.85, 1.0), **look)
        z = 0.35 if abs(lane) > ROAD_W / 2 else 0.0
        if r.random() < 0.8:
            d = r.choice([-1, 1]) * r.uniform(0.07, 0.11) * frames
            k.walk(1, frames, (lane, y, z), (lane + r.uniform(-0.5, 0.5), y + d, z), cadence=r.choice([14, 16, 18]))
        else:
            k.idle(1, frames)
        k.blinks(1, frames)
        kids.append(k)
    return kids


# ====================================================================== power scenes (2nd reference)
def epic_sky(strength=1.0):
    """Swirling orange-magenta sunset sky with a dark violet top (anime power-scene backdrop)."""
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    # height ramp
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.49, (1.0, 0.42, 0.12, 1)
    els[1].position, els[1].color = 0.62, (0.10, 0.04, 0.22, 1)
    e = els.new(0.54); e.color = (0.75, 0.16, 0.32, 1)
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    # swirl streaks
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 8
    noise.inputs["Distortion"].default_value = 3.0
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 6.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "OVERLAY"
    mix.inputs["Fac"].default_value = 0.65
    nt.links.new(ramp.outputs["Color"], mix.inputs["Color1"])
    nt.links.new(noise.outputs["Color"], mix.inputs["Color2"])
    nt.links.new(mix.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def window_mat(name, wall=(0.10, 0.11, 0.22), lit=(1.0, 0.78, 0.45), scale=0.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.25
    br.inputs["Color1"].default_value = (*lit, 1)
    br.inputs["Color2"].default_value = (lit[0] * 0.15, lit[1] * 0.15, lit[2] * 0.2, 1)
    br.inputs["Mortar"].default_value = (*rbx2.srgb(wall), 1)
    br.offset = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "MULTIPLY_ADD"
    inv.inputs[1].default_value = -3.0
    inv.inputs[2].default_value = 3.0          # 3 on window panes, 0 on the wall between them
    nt.links.new(br.outputs["Fac"], inv.inputs[0])
    nt.links.new(br.outputs["Color"], b.inputs["Emission Color"])
    nt.links.new(inv.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Base Color"].default_value = (*rbx2.srgb(wall), 1)
    b.inputs["Roughness"].default_value = 0.6
    return m


def neon_mat(color, s=6.0):
    g = bpy.data.materials.new("neonx")
    g.use_nodes = True
    b = g.node_tree.nodes["Principled BSDF"]
    lc = rbx2.srgb(color)
    b.inputs["Base Color"].default_value = (*lc, 1)
    b.inputs["Emission Color"].default_value = (*lc, 1)
    b.inputs["Emission Strength"].default_value = s
    return g


def rooftop_city(seed=7):
    """A glossy wet rooftop at dusk with lit towers all around, floating rocks and neon edges."""
    r = random.Random(seed)
    floor = bpy.data.materials.new("wetroof")
    floor.use_nodes = True
    b = floor.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.05, 0.05, 0.09, 1)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Metallic"].default_value = 0.2
    rbox((40, 40, 0.4), (0, 0, -0.2), floor, None, 0.05)
    edge = neon_mat((0.2, 0.9, 1.0), 4)
    for sx, sy, w, d in ((0, -20, 40, 0.2), (0, 20, 40, 0.2), (-20, 0, 0.2, 40), (20, 0, 0.2, 40)):
        rbox((w, d, 0.15), (sx, sy, 0.05), edge, None, 0.0)
    rbox((2, 2, 0.05), (6, 8, 0.02), neon_mat((0.2, 0.9, 1.0), 2.5), None, 0.0)
    wm = window_mat("win")
    wm2 = window_mat("win2", (0.14, 0.10, 0.25), (0.6, 0.85, 1.0), 0.6)
    for i in range(70):
        a = r.uniform(0, 2 * math.pi)
        dist = r.uniform(42, 120)
        x, y = math.cos(a) * dist, math.sin(a) * dist
        if y < -5 and abs(x) < 25:
            continue
        w = r.uniform(6, 14)
        h = r.uniform(12, 60) * (0.6 if dist < 45 else 1.0)
        rbox((w, w, h), (x, y, h / 2 - 10), r.choice([wm, wm, wm2]), None, 0.1)
    for i in range(9):   # floating low-poly rocks
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r.uniform(2, 4),
                                              location=(r.uniform(-40, 40), r.uniform(50, 90), r.uniform(28, 55)))
        o = bpy.context.object
        o.data.materials.append(rbx2.mat("rock", (0.45, 0.16, 0.18), 0.8))
        o.rotation_euler = (r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3))


def lightning(top, bottom, frames, color=(0.35, 0.75, 1.0), bolts=5, seed=3):
    """Flickering lightning column between two points (emissive jagged curves)."""
    r = random.Random(seed)
    g = neon_mat(color, 12)
    top, bottom = Vector(top), Vector(bottom)
    for k in range(bolts):
        cv = bpy.data.curves.new("bolt", "CURVE")
        cv.dimensions = "3D"
        cv.bevel_depth = r.uniform(0.08, 0.22)
        sp = cv.splines.new("POLY")
        n = 26
        sp.points.add(n - 1)
        for i, p in enumerate(sp.points):
            t = i / (n - 1)
            q = top.lerp(bottom, t)
            j = 0 if i in (0, n - 1) else 3.0 * (1 - t) + 0.5
            p.co = (q.x + r.uniform(-j, j), q.y + r.uniform(-j, j), q.z, 1)
        ob = bpy.data.objects.new("bolt", cv)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(g)
        for f in range(1, frames + 1, 3):
            ob.hide_render = r.random() < 0.35
            ob.keyframe_insert("hide_render", frame=f)
    bpy.ops.object.light_add(type="POINT", location=bottom + Vector((0, 0, 3)))
    l = bpy.context.object
    l.data.energy = 4000
    l.data.color = rbx2.srgb(color)
    l.data.shadow_soft_size = 2
