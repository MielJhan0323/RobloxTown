"""town3: a believable blocky city street (shonen tone, Roblox charm).

A main street with two lanes + parking, sidewalks, an intersection with traffic lights and a crosswalk,
3-6 storey buildings (brick / plaster / concrete) with real windows, shop fronts, awnings and signs,
rooftop water tanks and AC units, a bus stop, cafe tables, parked + driving cars, street trees,
overhead wires, a skyline of towers, a landmark tower and mountains behind.
People are placed with a purpose (waiting, sitting, shopping, walking past), never in the road.
Street runs along +Y, road centred on x = 0.
"""
import math
import random

import bpy
from mathutils import Vector

import rbx2
import rbx3
from rbx2 import mat, rbox, cyl, sph, srgb

ROAD = 12.0            # 2 lanes + parking each side
WALK = 5.5
FRONT = ROAD / 2 + WALK
BRICK = [(0.62, 0.30, 0.24), (0.55, 0.34, 0.28), (0.70, 0.42, 0.30)]
PLASTER = [(0.92, 0.86, 0.74), (0.80, 0.86, 0.90), (0.90, 0.78, 0.66), (0.78, 0.82, 0.74), (0.86, 0.80, 0.88)]
CONCRETE = [(0.70, 0.70, 0.72), (0.58, 0.60, 0.64)]
SHOPS = [("RAMEN", (0.85, 0.2, 0.2)), ("CAFE", (0.35, 0.22, 0.14)), ("BOOKS", (0.2, 0.35, 0.6)),
         ("ARCADE", (0.5, 0.2, 0.7)), ("BAKERY", (0.9, 0.6, 0.2)), ("PHARMACY", (0.2, 0.6, 0.4)),
         ("GAMES", (0.15, 0.15, 0.2)), ("FLOWERS", (0.85, 0.4, 0.6)), ("DELI", (0.3, 0.5, 0.25))]


def emit(name, color, s):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(color), 1)
    b.inputs["Emission Color"].default_value = (*srgb(color), 1)
    b.inputs["Emission Strength"].default_value = s
    return m


def glass(lit=0.15):
    m = bpy.data.materials.new("glass3")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb((0.45, 0.58, 0.72)), 1)
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Metallic"].default_value = 0.3
    b.inputs["Emission Color"].default_value = (*srgb((1.0, 0.85, 0.6)), 1)
    b.inputs["Emission Strength"].default_value = lit
    return m


def text(body, loc, size, rot, m, extrude=0.05):
    bpy.ops.object.text_add(location=loc)
    t = bpy.context.object
    t.data.body = body
    t.data.size = size
    t.data.align_x = "CENTER"
    t.data.align_y = "CENTER"
    t.data.extrude = extrude
    t.rotation_euler = rot
    t.data.materials.append(m)
    return t


def building(y0, width, side, rng, gl, gl_lit, frame, near=True):
    """A city building whose front faces the street at |x| = FRONT."""
    floors = rng.randint(3, 6)
    fh = 3.4
    h = 4.6 + (floors - 1) * fh
    depth = 12
    kind = rng.choice(["brick", "brick", "plaster", "plaster", "concrete"])
    col = rng.choice({"brick": BRICK, "plaster": PLASTER, "concrete": CONCRETE}[kind])
    wm = mat(f"bld_{kind}", col, 0.85, kind="cloth")
    xf = side * FRONT
    yc = y0 + width / 2
    rbox((depth, width - 0.15, h), (xf + side * depth / 2, yc, h / 2), wm, None, 0.04)
    trim = mat("btrim", (0.92, 0.92, 0.9) if kind != "concrete" else (0.45, 0.46, 0.5), 0.7)
    # parapet + cornice
    rbox((0.6, width, 0.45), (xf - side * 0.05, yc, h + 0.1), trim, None, 0.05)
    rbox((depth, width, 0.6), (xf + side * depth / 2, yc, h + 0.3), wm, None, 0.04)
    # floor bands
    for k in range(1, floors):
        rbox((0.3, width - 0.1, 0.22), (xf - side * 0.05, yc, 4.6 + (k - 1) * fh), trim, None, 0.03)
    # windows (real geometry on near buildings, a lit glass band on far ones)
    n = max(2, int(width // 2.6))
    if not near:
        for k in range(1, floors):
            z = 4.6 + (k - 1) * fh + fh * 0.52
            rbox((0.15, width - 1.0, 1.7), (xf - side * 0.05, yc, z), gl_lit if rng.random() < 0.3 else gl, None, 0.0)
    for k in (range(1, floors) if near else ()):
        z = 4.6 + (k - 1) * fh + fh * 0.52
        for i in range(n):
            wy = y0 + (i + 0.5) * width / n
            lit = rng.random() < 0.25
            rbox((0.18, 1.5, 2.0), (xf - side * 0.04, wy, z), frame, None, 0.03)
            rbox((0.2, 1.25, 1.75), (xf - side * 0.07, wy, z), gl_lit if lit else gl, None, 0.0)
            rbox((0.24, 0.08, 1.75), (xf - side * 0.09, wy, z), frame, None, 0.0)
            rbox((0.5, 1.7, 0.14), (xf - side * 0.18, wy, z - 1.05), trim, None, 0.03)
            if near and rng.random() < 0.15:   # balcony plant / AC unit under window
                rbox((0.7, 1.0, 0.6), (xf - side * 0.4, wy + 0.2, z - 1.45), mat("ac", (0.85, 0.86, 0.86), 0.5), None, 0.05)
    # shop front
    name, scol = rng.choice(SHOPS)
    rbox((0.3, width - 1.2, 3.0), (xf - side * 0.08, yc, 1.8), gl_lit, None, 0.0)
    rbox((0.4, width - 0.8, 0.3), (xf - side * 0.1, yc, 3.4), frame, None, 0.03)
    for yy in (y0 + 0.5, y0 + width - 0.5):
        rbox((0.45, 0.4, 3.6), (xf - side * 0.1, yy, 1.9), wm, None, 0.03)
    rbox((0.35, 1.3, 2.6), (xf - side * 0.15, yc - width * 0.3, 1.55), mat("sdoor", (0.25, 0.2, 0.18), 0.5), None, 0.03)
    # awning or sign board
    if rng.random() < 0.6:
        aw = rbox((2.0, width - 0.9, 0.14), (xf - side * 1.0, yc, 3.75), mat("awn3", scol, 0.7, kind="cloth"), None, 0.03)
        aw.rotation_euler.y = math.radians(-side * 18)
        rbox((0.08, width - 0.9, 0.35), (xf - side * 1.95, yc, 3.45), mat("awn3", scol, 0.7, kind="cloth"), None, 0.0)
    sb = rbox((0.25, min(width - 1.2, len(name) * 0.75 + 1.0), 1.0), (xf - side * 0.3, yc, 4.25),
              mat("signb", scol, 0.5), None, 0.06)
    text(name, (xf - side * 0.45, yc, 4.25), 0.72, (math.pi / 2, 0, -side * math.pi / 2), emit("signt", (1, 0.97, 0.9), 1.5))
    # projecting blade sign on some
    if rng.random() < 0.4:
        rbox((1.6, 0.15, 2.2), (xf - side * 0.9, y0 + 0.9, 7.0), mat("blade", rng.choice(SHOPS)[1], 0.5), None, 0.05)
    # roof clutter
    if rng.random() < 0.5:
        x = xf + side * rng.uniform(3, 8)
        cyl(1.2, 2.2, (x, yc, h + 2.0), mat("tank", (0.45, 0.32, 0.22), 0.8))
        for a in range(4):
            cyl(0.08, 1.2, (x + math.cos(a * 1.57) * 0.9, yc + math.sin(a * 1.57) * 0.9, h + 0.6),
                mat("tankleg", (0.2, 0.2, 0.2), 0.5))
    for k in range(rng.randint(0, 3)):
        rbox((1.4, 1.2, 0.9), (xf + side * rng.uniform(2, 10), y0 + rng.uniform(1, width - 1), h + 0.9),
             mat("ac", (0.85, 0.86, 0.86), 0.5), None, 0.05)
    return h


def car(loc, yaw=0.0, color=(0.8, 0.2, 0.2), kind="hatch"):
    root = rbx2.piv(loc, name="car")
    body = mat("carbody", color, 0.25)
    dark = mat("tyre", (0.05, 0.05, 0.06), 0.8)
    win = mat("carwin", (0.12, 0.16, 0.22), 0.05)
    L = 4.4 if kind != "van" else 5.0
    rbox((2.0, L, 1.0), (loc[0], loc[1], loc[2] + 0.75), body, root, 0.2)
    ch = 0.9 if kind != "van" else 1.3
    rbox((1.8, L * (0.55 if kind != "van" else 0.8), ch), (loc[0], loc[1] + 0.2, loc[2] + 1.25 + ch / 2), body, root, 0.25)
    rbox((1.84, L * (0.5 if kind != "van" else 0.75), ch * 0.7), (loc[0], loc[1] + 0.2, loc[2] + 1.3 + ch / 2), win, root, 0.12)
    for sx in (-0.95, 0.95):
        for sy in (-L * 0.32, L * 0.32):
            cyl(0.45, 0.35, (loc[0] + sx, loc[1] + sy, loc[2] + 0.45), dark, root, rot=(0, math.pi / 2, 0))
    for sx in (-0.65, 0.65):
        rbox((0.4, 0.06, 0.22), (loc[0] + sx, loc[1] - L / 2, loc[2] + 0.95), emit("headl", (1, 0.97, 0.85), 1.5), root, 0.03)
        rbox((0.4, 0.06, 0.2), (loc[0] + sx, loc[1] + L / 2, loc[2] + 0.95), emit("taill", (0.9, 0.1, 0.1), 1.0), root, 0.03)
    root.rotation_euler.z = yaw
    return root


def traffic_light(x, y, facing=1):
    pole = mat("tlpole", (0.18, 0.2, 0.22), 0.4)
    cyl(0.12, 5.5, (x, y, 2.75), pole)
    rbox((0.6, 0.5, 1.7), (x, y - facing * 0.3, 5.0), mat("tlbox", (0.1, 0.1, 0.12), 0.5), None, 0.08)
    for k, (c, on) in enumerate((((0.9, 0.1, 0.1), False), ((1, 0.8, 0.1), False), ((0.1, 0.9, 0.4), True))):
        sph(0.17, (x, y - facing * 0.56, 5.5 - k * 0.5), emit("tl", c, 4 if on else 0.15))


def street_tree(x, y, rng):
    rbox((1.6, 1.6, 0.3), (x, y, 0.45), mat("treebed", (0.3, 0.22, 0.16), 0.9), None, 0.04)
    cyl(0.22, 7.0, (x, y, 3.9), mat("trunk3", (0.38, 0.27, 0.18), 0.8))
    for i in range(6):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(1.1, 1.5),
                                              location=(x + rng.uniform(-0.7, 0.4) * (1 if x < 0 else -1) * -1,
                                                        y + rng.uniform(-0.9, 0.9), 9.0 + rng.uniform(-0.3, 1.3)))
        o = bpy.context.object
        o.data.materials.append(mat("leaf3", rng.choice([(0.32, 0.55, 0.25), (0.42, 0.62, 0.28), (0.85, 0.55, 0.2)]), 0.8))


def street_lamp(x, y, side):
    pole = mat("lpole", (0.15, 0.16, 0.18), 0.4)
    cyl(0.12, 6.5, (x, y, 3.6), pole)
    rbox((0.15, 0.15, 1.6), (x - side * 0.75, y, 6.8), pole, None, 0.03).rotation_euler.y = math.radians(90)
    rbox((0.8, 0.5, 0.2), (x - side * 1.5, y, 6.7), emit("lamph", (1, 0.95, 0.85), 2.0), None, 0.05)


def bus_stop(x, y, side):
    frame = mat("busf", (0.25, 0.28, 0.32), 0.4)
    for dy in (-2.2, 2.2):
        cyl(0.08, 3.0, (x + side * 1.0, y + dy, 1.85), frame)
    rbox((2.4, 5.0, 0.15), (x + side * 0.4, y, 3.35), frame, None, 0.04)
    rbox((0.08, 4.4, 2.2), (x + side * 1.2, y, 1.75), glass(0.0), None, 0.0)
    rbox((0.9, 3.6, 0.15), (x + side * 0.7, y, 0.95), mat("busbench", (0.55, 0.38, 0.22), 0.7), None, 0.04)
    rbox((0.2, 1.2, 1.6), (x - side * 0.6, y - 2.6, 2.6), emit("busad", (0.95, 0.9, 0.6), 0.6), None, 0.04)
    cyl(0.06, 3.0, (x - side * 0.7, y + 2.8, 1.85), frame)
    rbox((0.1, 0.9, 0.9), (x - side * 0.7, y + 2.8, 3.3), mat("bussign", (0.2, 0.45, 0.85), 0.5), None, 0.05)


def cafe_tables(x, y, n=2):
    for k in range(n):
        yy = y + k * 3.0
        cyl(0.7, 0.08, (x, yy, 1.45), mat("ctop", (0.95, 0.95, 0.95), 0.4))
        cyl(0.07, 1.1, (x, yy, 0.9), mat("cleg", (0.2, 0.2, 0.22), 0.4))
        cyl(0.05, 3.0, (x, yy, 2.0), mat("cleg", (0.2, 0.2, 0.22), 0.4))
        bpy.ops.mesh.primitive_cone_add(radius1=1.8, radius2=0.1, depth=0.7, vertices=8, location=(x, yy, 3.6))
        bpy.context.object.data.materials.append(mat("umb", (0.9, 0.3, 0.25) if k % 2 else (0.95, 0.9, 0.8), 0.7, kind="cloth"))


def skyline(rng, y0=150, n=40):
    far = mat("far", (0.62, 0.68, 0.78), 0.9)
    far2 = mat("far2", (0.55, 0.6, 0.72), 0.9)
    for i in range(n):
        x = rng.uniform(-160, 160)
        if abs(x) < 25:
            continue
        w = rng.uniform(10, 22)
        h = rng.uniform(25, 75)
        rbox((w, w, h), (x, y0 + rng.uniform(0, 80), h / 2), rng.choice([far, far2]), None, 0.1)
    # landmark tower
    tm = mat("tower", (0.85, 0.35, 0.25), 0.6)
    cyl(1.8, 70, (35, y0 + 40, 35), tm)
    cyl(5, 4, (35, y0 + 40, 60), mat("towerdeck", (0.92, 0.92, 0.94), 0.5))
    cyl(0.3, 25, (35, y0 + 40, 82), tm)
    # mountains
    for i in range(7):
        bpy.ops.mesh.primitive_cone_add(radius1=rng.uniform(60, 110), radius2=0, depth=rng.uniform(45, 80),
                                        vertices=6, location=(rng.uniform(-250, 250), y0 + 260, 15))
        bpy.context.object.data.materials.append(mat("mtn", (0.52, 0.6, 0.75), 0.95))


def wires(y, z=8.0):
    for dx in (-0.4, 0.4):
        cv = bpy.data.curves.new("wire", "CURVE")
        cv.dimensions = "3D"
        cv.bevel_depth = 0.03
        sp = cv.splines.new("POLY")
        sp.points.add(10)
        for i, p in enumerate(sp.points):
            t = i / 10
            p.co = (-FRONT + 2 * FRONT * t, y + dx, z - 1.2 * 4 * t * (1 - t), 1)
        ob = bpy.data.objects.new("wire", cv)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat("wirem", (0.1, 0.1, 0.1), 0.6))


def street(y0=-25, y1=130, seed=12, intersection_y=60, near_until=50):
    rng = random.Random(seed)
    random.seed(seed)
    road = mat("road3", (0.28, 0.29, 0.32), 0.85, kind="cloth")
    walk = mat("walk3", (0.68, 0.67, 0.66), 0.85, kind="cloth")
    curb = mat("curb3", (0.8, 0.8, 0.8), 0.7)
    paint = mat("paint3", (0.95, 0.95, 0.93), 0.6)
    ypaint = mat("ypaint3", (0.95, 0.8, 0.2), 0.6)
    L = y1 - y0
    rbox((ROAD, L, 0.1), (0, (y0 + y1) / 2, 0.0), road, None, 0.0)
    rbox((600, 600, 0.1), (0, 0, -0.15), mat("ground3", (0.42, 0.5, 0.36), 0.9), None, 0.0)
    for sgn in (-1, 1):
        rbox((WALK, L, 0.3), (sgn * (ROAD / 2 + WALK / 2), (y0 + y1) / 2, 0.15), walk, None, 0.0)
        rbox((0.3, L, 0.34), (sgn * ROAD / 2, (y0 + y1) / 2, 0.17), curb, None, 0.03)
        for yy in range(int(y0), int(y1), 2):
            rbox((WALK, 0.04, 0.02), (sgn * (ROAD / 2 + WALK / 2), yy, 0.31), mat("joint3", (0.55, 0.55, 0.56), 0.9), None, 0)
        # parking bay lines
        for yy in range(int(y0), int(y1), 6):
            rbox((2.2, 0.12, 0.02), (sgn * (ROAD / 2 - 1.1), yy, 0.06), paint, None, 0)
    for yy in range(int(y0), int(y1), 5):
        if abs(yy - intersection_y) > 8:
            rbox((0.2, 2.6, 0.02), (-0.15, yy, 0.06), ypaint, None, 0)
            rbox((0.2, 2.6, 0.02), (0.15, yy, 0.06), ypaint, None, 0)
    # crosswalk + cross street
    rbox((300, 10, 0.1), (0, intersection_y, 0.0), road, None, 0)
    for k in range(-5, 6):
        rbox((0.8, 3.0, 0.02), (k * 1.1, intersection_y - 6.5, 0.07), paint, None, 0)
    gl, gl_lit, frame = glass(0.05), glass(1.2), mat("frame3", (0.92, 0.92, 0.9), 0.5)
    for sgn in (-1, 1):
        y = y0
        while y < y1:
            if abs(y + 5 - intersection_y) < 9:
                y = intersection_y + 5.5
                continue
            w = rng.choice([8.0, 10.0, 12.0, 14.0])
            building(y, w, sgn, rng, gl, gl_lit, frame, near=y < near_until)
            y += w
        for yy in range(int(y0) + 6, int(y1), 16):
            if abs(yy - intersection_y) > 8 and not (sgn > 0 and -6 < yy < 24):
                street_tree(sgn * (ROAD / 2 + 1.4), yy, rng)
        for yy in range(int(y0) + 14, int(y1), 22):
            if abs(yy - intersection_y) > 8:
                street_lamp(sgn * (ROAD / 2 + 0.6), yy, sgn)
        traffic_light(sgn * (ROAD / 2 + 0.8), intersection_y - 8, 1)
    for yy in (20, 44, 90):
        wires(yy)
    # parked cars (both kerbs, gaps) + one driving car
    cols = [(0.85, 0.2, 0.2), (0.2, 0.4, 0.8), (0.92, 0.92, 0.92), (0.15, 0.15, 0.18), (0.95, 0.75, 0.2),
            (0.3, 0.6, 0.45)]
    for sgn in (-1, 1):
        for yy in range(int(y0) + 3, int(y1), 7):
            if abs(yy - intersection_y) > 12 and rng.random() < 0.55:
                car((sgn * (ROAD / 2 - 1.15), yy, 0.0), 0 if sgn > 0 else math.pi, rng.choice(cols),
                    rng.choice(["hatch", "hatch", "van"]))
    skyline(rng)
    return rng


def daylife(F, rng, exclude=None, near_y=(6, 45)):
    """Purposeful background people: waiting at the bus stop, at the cafe, walking along the sidewalks."""
    people = []
    bus_y = 30
    bus_stop(-(ROAD / 2 + 1.6), bus_y, -1)
    cafe_tables(ROAD / 2 + 3.6, 38, 2)
    looks = [dict(hair=(0.12, 0.1, 0.1), shirt=(0.85, 0.4, 0.3), coat=None, pants=(0.2, 0.25, 0.4), scarf=None,
                  hair_style="short", iris="brown"),
             dict(hair=(0.85, 0.7, 0.4), shirt=(0.4, 0.5, 0.75), coat=(0.6, 0.45, 0.3), pants=(0.25, 0.25, 0.3),
                  hair_style="long", iris="green"),
             dict(hair=(0.3, 0.2, 0.14), shirt=(0.9, 0.85, 0.7), coat=None, pants=(0.35, 0.3, 0.25), scarf=(0.3, 0.5, 0.8),
                  hair_style="short", iris="grey"),
             dict(hair=(0.6, 0.25, 0.15), shirt=(0.3, 0.55, 0.4), coat=(0.2, 0.22, 0.3), pants=(0.15, 0.15, 0.18),
                  hair_style="swept", iris="gold"),
             dict(hair=(0.1, 0.1, 0.12), shirt=(0.75, 0.75, 0.78), coat=None, pants=(0.4, 0.4, 0.45), hair_style="long",
                  iris="violet")]
    # 2 waiting at the bus stop (idle, look down the road)
    for k, dy in enumerate((-1.2, 1.4)):
        p = rbx3.Hero(f"bus{k}", (-(ROAD / 2 + 2.4), bus_y + dy, 0.3), yaw=math.radians(90),
                      exprs=("calm", "blink"), seed=40 + k, **looks[k])
        p.idle(1, F, 0.6); p.blinks(1, F); people.append(p)
    # 2 at the cafe tables
    for k in range(2):
        p = rbx3.Hero(f"cafe{k}", (ROAD / 2 + 3.6 + (1.1 if k else -1.1), 38 + k * 3.0, 0.3),
                      yaw=math.radians(-90 if k == 0 else 90), exprs=("smile", "calm", "blink"), seed=50 + k, **looks[2 + k])
        p.set_face(1, "smile"); p.idle(1, F, 0.8); p.blinks(1, F); people.append(p)
    # walkers on the sidewalks, both directions
    for k in range(4):
        sgn = -1 if k % 2 else 1
        x = sgn * (ROAD / 2 + rng.uniform(2.3, 4.2))
        y = rng.uniform(*near_y)
        d = (1 if rng.random() < 0.5 else -1) * 0.075 * F
        p = rbx3.Hero(f"walk{k}", (x, y, 0.3), exprs=("calm", "blink"), seed=60 + k, **looks[(k + 1) % 5])
        p.walk(1, F, (x, y, 0.3), (x, y + d, 0.3), cadence=rng.choice([16, 18]))
        p.blinks(1, F)
        people.append(p)
    return people


def drive(F, lane_x=2.6, y_start=-20, y_end=90, color=(0.95, 0.75, 0.2)):
    c = car((lane_x, y_start, 0.0), 0, color)
    c.keyframe_insert("location", frame=1)
    c.location = (lane_x, y_end, 0.0)
    c.keyframe_insert("location", frame=F)
    for fc in c.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    return c
