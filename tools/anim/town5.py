"""town5: a grounded Roblox town street (like a real Studio-built map): two-lane road with dashed lines,
kerbs and sidewalks, continuous rows of gabled houses + shops (no gaps, no floating), a second row of roofs
behind, a closing building at the far end, street trees, globe lamps, bins, hydrants, parked cars, birds.
Soft overcast light (not high contrast). Street along +y, road centred on x=0.
"""
import math
import random

import bpy

import town4 as T4
from town4 import m, box, cyl, ball, Group, R

ROAD = 14.0
WALK = 6.0
FRONT = ROAD / 2 + WALK


def overcast(sun=2.4, sky=(0.28, 0.5, 0.9), strength=1.0, exposure=0.0):
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Filmic"
    sc.view_settings.look = "Medium Contrast"
    sc.view_settings.exposure = exposure
    ee = sc.eevee
    ee.use_gtao = True; ee.gtao_distance = 3.0; ee.gtao_factor = 1.0
    ee.use_soft_shadows = True
    ee.use_ssr = True; ee.use_ssr_refraction = False
    ee.use_bloom = True; ee.bloom_intensity = 0.02
    ee.use_motion_blur = True; ee.motion_blur_shutter = 0.5
    ee.volumetric_start = 5; ee.volumetric_end = 300
    w = bpy.data.worlds.new("overcast"); sc.world = w; w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    # sky: blue at the top fading to a pale blue horizon (view-direction gradient)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*T4.srgb((0.72, 0.84, 0.97)), 1)
    ramp.color_ramp.elements[1].position = 0.35
    ramp.color_ramp.elements[1].color = (*T4.srgb(sky), 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    mp = nt.nodes.new("ShaderNodeMapRange")
    mp.inputs["From Min"].default_value = 0.0; mp.inputs["From Max"].default_value = 0.6
    nt.links.new(sep.outputs["Z"], mp.inputs["Value"])
    nt.links.new(mp.outputs["Result"], ramp.inputs["Fac"])
    # camera sees the blue sky; the scene is lit by a soft neutral-warm ambient (no blue cast on skin)
    bg.inputs["Color"].default_value = (*T4.srgb((0.86, 0.85, 0.83)), 1)
    bg.inputs["Strength"].default_value = 0.85 * strength
    bg2 = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(ramp.outputs["Color"], bg2.inputs["Color"])
    bg2.inputs["Strength"].default_value = strength
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bg.outputs["Background"], mix.inputs[1])
    nt.links.new(bg2.outputs["Background"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], nt.nodes["World Output"].inputs["Surface"])
    # light haze only near the ground (distance fade), not over the sky
    sc.view_settings.look = "Medium High Contrast"
    bpy.ops.object.light_add(type="SUN")
    s = bpy.context.object
    s.data.energy = sun
    s.data.angle = math.radians(12)
    s.data.color = (1.0, 0.95, 0.88)
    s.rotation_euler = (math.radians(50), 0, math.radians(35))


WALLS = [(0.96, 0.85, 0.55), (0.82, 0.86, 0.95), (0.95, 0.93, 0.88), (0.86, 0.72, 0.62), (0.75, 0.82, 0.78),
         (0.92, 0.8, 0.82), (0.72, 0.78, 0.9)]
ROOFS = [(0.3, 0.34, 0.42), (0.55, 0.3, 0.26), (0.36, 0.4, 0.5), (0.48, 0.3, 0.24)]


def row_house(x, y0, w, side, rng, shop=None):
    """House whose front faces the road at |x| = FRONT; w along the street."""
    yc = y0 + w / 2
    depth = 14
    floors = rng.choice([2, 2, 3])
    H = 4.5 + floors * 5.8
    col = rng.choice(WALLS)
    with Group((side * FRONT, yc, 0), R(-90) if side > 0 else R(90)):
        # local: front at y=0 facing -y, body extends +y
        box((w, depth, H), (0, depth / 2, H / 2), m("rwall", col, 0.8), 0.04)
        trim = m("trim", T4.WHITE, 0.5)
        for zz in (0.5, H):
            box((w + 0.2, 0.6, 0.45), (0, -0.1, zz), trim, 0.04)
        for sx in (-1, 1):
            box((0.6, 0.7, H), (sx * (w / 2 - 0.3), -0.05, H / 2), trim, 0.04)
        rf = m("rroof", rng.choice(ROOFS), 0.7, "shingle")
        with Group((0, depth / 2, 0), R(90)):
            T4.roof_gable(depth, w, 6.5, H, rf, overhang=0.8)
        for f in range(1, floors):
            z = 4.5 + f * 5.8 - 2.6
            n = 2 if w < 12 else 3
            for k in range(n):
                T4.window(-w / 2 + (k + 0.5) * w / n, -0.02, z, 2.6, 3.4, -1, shutters=None)
        if shop:
            name, sc = shop
            box((w - 2.0, 0.6, 4.2), (0, -0.05, 2.6), m("shopglass", (0.62, 0.72, 0.8), 0.06, emit=0.25))
            n = int(w / 1.4)
            for k in range(n):
                c = sc if k % 2 == 0 else T4.WHITE
                box((w / n + 0.02, 2.8, 0.18), (-w / 2 + (k + 0.5) * w / n, -1.3, 5.3), m("awn", c, 0.7), 0.02,
                    rotx=R(-20))
            box((min(w - 2, len(name) * 1.0 + 1.6), 0.5, 1.4), (0, -0.3, 6.6), m("sign", sc, 0.6), 0.06)
            bpy.ops.object.text_add(location=(0, -0.58, 6.6), rotation=(R(90), 0, 0))
            t = bpy.context.object
            t.data.body = name; t.data.size = 1.0; t.data.align_x = "CENTER"; t.data.align_y = "CENTER"
            t.data.extrude = 0.04
            t.data.materials.append(m("signtext", T4.WHITE, 0.4, emit=0.3))
        else:
            T4.door(-w * 0.25, -0.02, -1, rng.choice([(0.2, 0.35, 0.6), (0.5, 0.3, 0.2), (0.25, 0.45, 0.35)]))
            T4.window(w * 0.2, -0.02, 3.2, 3.0, 3.0, -1)
            if rng.random() < 0.6:
                T4.flowerbox(w * 0.2, -0.9, 1.2, 3.6, rng)
        if rng.random() < 0.5:
            box((1.6, 1.6, 4), (w * 0.25, depth * 0.6, H + 5), m("chim", (0.6, 0.34, 0.28), 0.8, "brick"))


def glob_lamp(x, y):
    k = m("iron", (0.15, 0.16, 0.18), 0.4)
    cyl(0.4, 0.6, (x, y, 0.6), k, 12)
    cyl(0.15, 8.5, (x, y, 4.6), k, 10)
    for dx in (-1.1, 1.1):
        box((2.4, 0.15, 0.15), (x + dx * 0.5, y, 8.8), k, 0.02)
        ball(0.55, (x + dx, y, 8.6), m("globe", (1.0, 0.98, 0.94), 0.3, emit=1.5), 2)


def parked_car(x, y, rng):
    col = rng.choice([(0.8, 0.2, 0.2), (0.2, 0.35, 0.7), (0.9, 0.9, 0.9), (0.15, 0.15, 0.17), (0.95, 0.75, 0.25)])
    body = m("car", col, 0.25)
    box((3.4, 7.0, 1.6), (x, y, 1.3), body, 0.3)
    box((3.0, 3.8, 1.4), (x, y + 0.3, 2.8), body, 0.3)
    box((3.04, 3.4, 1.0), (x, y + 0.3, 2.85), m("carwin", (0.15, 0.18, 0.24), 0.05), 0.15)
    tyre = m("tyre", (0.06, 0.06, 0.07), 0.8)
    for sx in (-1.55, 1.55):
        for sy in (-2.3, 2.3):
            cyl(0.75, 0.5, (x + sx, y + sy, 0.75), tyre, 16, (0, R(90), 0))


def birds(F, n=4, seed=3):
    r = random.Random(seed)
    gm = m("bird", (0.55, 0.58, 0.65), 0.6)
    for i in range(n):
        x, y, z = r.uniform(-15, 15), r.uniform(20, 60), r.uniform(18, 28)
        b = ball(0.6, (x, y, z), gm, 1, scale=(1, 1.6, 0.7))
        wings = []
        for sx in (-1, 1):
            wg = box((2.2, 0.8, 0.1), (x + sx * 1.2, y, z), gm, 0.02)
            wings.append((wg, sx))
        dx = r.uniform(-0.3, 0.3)
        for o in [b] + [w for w, _ in wings]:
            o.keyframe_insert("location", frame=1)
            o.location.x += dx * F; o.location.y -= 0.25 * F
            o.keyframe_insert("location", frame=F)
        for wg, sx in wings:
            for f in range(1, F + 1, 4):
                wg.rotation_euler.y = sx * math.radians(30 if (f // 4) % 2 else -20)
                wg.keyframe_insert("rotation_euler", frame=f)


def street(y0=-40, y1=150, seed=11):
    rng = random.Random(seed)
    box((900, 900, 1), (0, 0, -0.55), m("ground5", (0.42, 0.62, 0.3), 0.9, "grass", scale=0.3), 0)
    L = y1 - y0
    box((ROAD, L + 60, 0.3), (0, (y0 + y1) / 2, 0.0), m("asphalt", (0.33, 0.35, 0.39), 0.38), 0)
    paint = m("paint", (0.95, 0.95, 0.93), 0.6)
    for yy in range(int(y0), int(y1) + 20, 7):
        box((0.35, 3.5, 0.04), (0, yy, 0.16), paint, 0)
    for sx in (-1, 1):
        box((0.3, L + 60, 0.04), (sx * (ROAD / 2 - 0.8), (y0 + y1) / 2, 0.16), paint, 0)
        box((WALK, L + 60, 0.5), (sx * (ROAD / 2 + WALK / 2), (y0 + y1) / 2, 0.25), m("pave", (0.78, 0.77, 0.75), 0.8, "cobble", scale=1.8), 0)
        box((0.5, L + 60, 0.55), (sx * (ROAD / 2 + 0.25), (y0 + y1) / 2, 0.27), m("kerb", (0.88, 0.87, 0.85), 0.7), 0.04)
        # behind the rows: back yards (ground plates) + a second row of roofs
        box((60, L + 60, 0.2), (sx * (FRONT + 14 + 30), (y0 + y1) / 2, 0.02), m("yard", (0.45, 0.62, 0.32), 0.9, "grass"), 0)
    shops = [("BAKERY", (0.85, 0.3, 0.3)), ("CAFE", (0.3, 0.55, 0.4)), ("BOOKS", (0.25, 0.4, 0.75)),
             ("FLOWERS", (0.85, 0.45, 0.65)), ("TOYS", (0.95, 0.6, 0.2)), ("DELI", (0.5, 0.35, 0.25))]
    k = 0
    for sx in (-1, 1):
        y = y0
        while y < y1:
            w = rng.choice([10, 12, 12, 14])
            row_house(sx * 1, y, w, sx, rng, shop=shops[k % 6] if rng.random() < 0.35 else None)
            k += 1
            y += w
        # second row (roofs seen over the first)
        y = y0
        while y < y1:
            w = rng.choice([12, 14, 16])
            hx = sx * (FRONT + 32)
            h = rng.uniform(14, 22)
            box((14, w - 0.4, h), (hx, y + w / 2, h / 2), m("rwall2", rng.choice(WALLS), 0.85), 0.04)
            with Group((hx, y + w / 2, 0), 0):
                T4.roof_gable(14, w - 0.4, 6, h, m("rroof2", rng.choice(ROOFS), 0.75, "shingle"), overhang=0.6)
            y += w
        for yy in range(int(y0) + 8, int(y1), 18):
            T4.tree(sx * (ROAD / 2 + 1.6), yy, rng, 0.75)
        for yy in range(int(y0) + 17, int(y1), 18):
            glob_lamp(sx * (ROAD / 2 + 1.0), yy)
        for yy in range(int(y0) + 4, int(y1), 23):
            if rng.random() < 0.6:
                parked_car(sx * (ROAD / 2 - 2.4), yy, rng)
    # closing building across the far end + hills behind
    with Group((0, y1 + 8, 0), 0):
        box((ROAD + 2 * WALK + 30, 14, 26), (0, 7, 13), m("hall", (0.92, 0.9, 0.84), 0.8, "brick", scale=0.8), 0.04)
        box((ROAD + 2 * WALK + 31, 15, 1.2), (0, 7, 26.6), m("trim", T4.WHITE, 0.5), 0.05)
        for k in range(6):
            T4.window(-15 + k * 6, -0.02, 9, 3.0, 4.5, -1, arched=True)
        T4.door(0, -0.02, -1, (0.45, 0.28, 0.16))
        cyl(3.2, 0.5, (0, -0.3, 18), m("clockface", T4.WHITE, 0.3, emit=0.2), 32, (R(90), 0, 0))
    T4.hills(rng)
    return rng
