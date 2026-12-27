"""Real R6 avatars (Studio export, with their catalog hair/hats) in a bright Roblox neighborhood, lively acting.
Sets are built here in studs (avatar ~5.2 tall, door 7, house wall 12)."""
import math
import random

import bpy
from mathutils import Vector

import rblx
import rbx2
from rbx2 import srgb

R = math.radians


def m(name, c, rough=0.55, tex=None):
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
    if tex == "grass":     # Roblox grass: subtle blotchy variation
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.35
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].color = (*srgb((c[0] * 0.8, c[1] * 0.85, c[2] * 0.8)), 1)
        r.color_ramp.elements[1].color = (*srgb((min(1, c[0] * 1.15), min(1, c[1] * 1.1), c[2])), 1)
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    if tex == "brick":
        br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 0.9
        br.inputs["Color1"].default_value = (*srgb(c), 1)
        br.inputs["Color2"].default_value = (*srgb(tuple(x * 0.85 for x in c)), 1)
        br.inputs["Mortar"].default_value = (*srgb((0.85, 0.82, 0.78)), 1)
        br.inputs["Mortar Size"].default_value = 0.03
        nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    if tex == "tile":
        ch = nt.nodes.new("ShaderNodeTexChecker"); ch.inputs["Scale"].default_value = 0.5
        ch.inputs["Color1"].default_value = (*srgb(c), 1)
        ch.inputs["Color2"].default_value = (*srgb(tuple(x * 0.9 for x in c)), 1)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], ch.inputs["Vector"])
        nt.links.new(ch.outputs["Color"], b.inputs["Base Color"])
    return mt


def box(size, loc, mt, bevel=0.08, rot=None):
    o = rbx2.rbox(size, loc, mt, None, bevel, 2)
    if rot:
        o.rotation_euler = rot
    return o


def prism(w, d, h, loc, mt):
    """Gable roof: triangular prism along y."""
    x, y, z = loc
    v = [(x - w / 2, y - d / 2, z), (x + w / 2, y - d / 2, z), (x, y - d / 2, z + h),
         (x - w / 2, y + d / 2, z), (x + w / 2, y + d / 2, z), (x, y + d / 2, z + h)]
    f = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    me = bpy.data.meshes.new("roof"); me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new("roof", me); bpy.context.collection.objects.link(o); o.data.materials.append(mt)
    return o


WALLS = [(0.98, 0.74, 0.78), (0.62, 0.84, 0.98), (1.0, 0.88, 0.52), (0.72, 0.92, 0.66), (0.86, 0.74, 0.98),
         (1.0, 0.68, 0.48), (0.55, 0.9, 0.86)]
ROOFS = [(0.86, 0.22, 0.24), (0.22, 0.42, 0.86), (0.36, 0.26, 0.6), (0.2, 0.62, 0.4), (0.95, 0.5, 0.15)]
WHITE = (0.97, 0.97, 0.95)


def house(x, y, rng, face=-1, w=18, d=16):
    """Colourful Roblox house facing -y (face=-1) or +y (face=1)."""
    wall = m("wall", rng.choice(WALLS), 0.6)
    roof = m("roof", rng.choice(ROOFS), 0.5)
    trim = m("trim", WHITE, 0.4)
    H = 12
    box((w, d, H), (x, y, H / 2), wall, 0.1)
    prism(w + 1.6, d + 1.6, 7, (x, y, H), roof)
    fy = y + face * d / 2
    box((4.4, 0.6, 7.6), (x, fy, 3.8), trim)
    box((3.6, 0.8, 7.0), (x, fy, 3.5), m("door", rng.choice([(0.55, 0.32, 0.18), (0.2, 0.45, 0.8), (0.85, 0.2, 0.25)]), 0.4))
    box((0.5, 1.0, 0.5), (x + 1.2, fy + face * 0.4, 3.6), m("knob", (0.95, 0.8, 0.3), 0.3))
    glass = m("glass", (0.6, 0.82, 0.98), 0.08)
    for sx in (-1, 1):
        wx = x + sx * w * 0.3
        box((4.6, 0.5, 4.6), (wx, fy, 6.5), trim)
        box((3.8, 0.7, 3.8), (wx, fy, 6.5), glass)
        box((0.3, 0.8, 3.8), (wx, fy, 6.5), trim)
        box((4.8, 1.6, 1.0), (wx, fy + face * 0.9, 3.9), m("planter", (0.55, 0.32, 0.18), 0.6))
        for k in range(5):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(wx - 1.8 + k * 0.9, fy + face * 0.9, 4.6))
            bpy.context.object.data.materials.append(m("flower", rng.choice([(1, 0.3, 0.5), (1, 0.85, 0.2), (0.6, 0.4, 1), (1, 1, 1)]), 0.5))
    # chimney
    box((1.8, 1.8, 5), (x + w * 0.25, y, H + 5), m("chim", (0.7, 0.35, 0.28), 0.7, "brick"))


def fence(x0, x1, y, mt):
    box((x1 - x0, 0.3, 0.4), (0.5 * (x0 + x1), y, 2.0), mt, 0.05)
    box((x1 - x0, 0.3, 0.4), (0.5 * (x0 + x1), y, 1.0), mt, 0.05)
    xx = x0
    while xx <= x1:
        box((0.7, 0.35, 3.0), (xx, y, 1.5), mt, 0.12)
        xx += 1.4


def tree(x, y, rng, s=1.0):
    box((1.2 * s, 1.2 * s, 7 * s), (x, y, 3.5 * s), m("trunk", (0.5, 0.33, 0.2), 0.8), 0.1)
    leaf = m("leaf", rng.choice([(0.3, 0.72, 0.28), (0.4, 0.8, 0.3), (0.25, 0.62, 0.3)]), 0.7)
    for k in range(4):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rng.uniform(2.6, 3.4) * s,
                                             location=(x + rng.uniform(-1.6, 1.6) * s, y + rng.uniform(-1.6, 1.6) * s,
                                                       (8 + rng.uniform(-0.5, 2.0)) * s))
        o = bpy.context.object; o.data.materials.append(leaf)
        for p in o.data.polygons:
            p.use_smooth = True


def cloud(x, y, z, rng):
    cm = m("cloud", (1, 1, 1), 0.9)
    for k in range(5):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rng.uniform(5, 8), location=(x + k * 6 - 12, y, z + rng.uniform(-1, 2)))
        o = bpy.context.object; o.scale.z = 0.6; o.data.materials.append(cm)
        mm = cm.node_tree.nodes["Principled BSDF"]
        mm.inputs["Emission Color"].default_value = (1, 1, 1, 1); mm.inputs["Emission Strength"].default_value = 0.4


def neighborhood(seed=3):
    """Lawns + houses both sides of a cobble lane (y along the lane), fences, trees, hills, clouds."""
    rng = random.Random(seed)
    grass = m("grass", (0.36, 0.78, 0.25), 0.85, "grass")
    box((600, 600, 1), (0, 0, -0.5), grass, 0)
    box((14, 400, 0.3), (0, 60, 0.05), m("lane", (0.82, 0.78, 0.72), 0.75, "tile"), 0)
    path = m("path", (0.9, 0.86, 0.78), 0.7, "tile")
    pick = m("picket", WHITE, 0.45)
    for side in (-1, 1):
        for k in range(7):
            y = -20 + k * 26
            hx = side * 34
            before = set(bpy.data.objects)
            house(0, 0, rng, face=-1)
            new = [o for o in bpy.data.objects if o not in before]
            for o in new:
                v = o.location.copy()
                ang = R(90) if side < 0 else R(-90)
                o.location = (hx + v.x * math.cos(ang) - v.y * math.sin(ang), y + v.x * math.sin(ang) + v.y * math.cos(ang), v.z)
                o.rotation_euler.z += ang
            box((7, 4, 0.32), (side * 18.5, y, 0.08), path, 0)
        for k in range(14):
            yy = -30 + k * 13
            if k % 2:
                tree(side * 12.5, yy, rng, 0.8)
        # picket fences along the lawn edge, gaps at the paths
        for k in range(7):
            y = -20 + k * 26
            for y0, y1 in ((y - 12.5, y - 3), (y + 3, y + 12.5)):
                xx = side * 9.5
                g_ = m("picket", WHITE, 0.45)
                box((0.3, y1 - y0, 0.4), (xx, 0.5 * (y0 + y1), 2.0), g_, 0.05)
                box((0.3, y1 - y0, 0.4), (xx, 0.5 * (y0 + y1), 1.0), g_, 0.05)
                yy = y0
                while yy <= y1:
                    box((0.35, 0.7, 3.0), (xx, yy, 1.5), g_, 0.12)
                    yy += 1.4
    for k in range(9):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rng.uniform(40, 70), location=(rng.uniform(-200, 200), 260 + rng.uniform(0, 60), -20))
        o = bpy.context.object; o.scale.z = 0.5; o.data.materials.append(m("hill", (0.42, 0.78, 0.36), 0.9))
    for k in range(8):
        cloud(rng.uniform(-120, 120), rng.uniform(120, 220), rng.uniform(50, 80), rng)
    return rng


def cam(loc, tgt, lens=28, fstop=4.0, focus=None):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object
    t = bpy.data.objects.new("camtgt", None); bpy.context.collection.objects.link(t); t.location = tgt
    con = c.constraints.new("TRACK_TO"); con.target = t; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    c.data.lens = lens
    c.data.dof.use_dof = True
    c.data.dof.aperture_fstop = fstop
    c.data.dof.focus_object = focus or t
    bpy.context.scene.camera = c
    return c, t


def ease_back(obj):
    """Overshoot easing on all keys: snappy cartoon motion."""
    ad = obj.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path.startswith("rotation"):
                for kp in fc.keyframe_points:
                    kp.interpolation = "BACK"
                    kp.easing = "EASE_OUT"
                    kp.back = 1.4


def stage():
    S = rblx.Stage("alpha-mark", light="day", sets=())
    sc = bpy.context.scene
    sc.eevee.use_soft_shadows = True
    sc.eevee.use_motion_blur = True
    sc.eevee.motion_blur_shutter = 0.5
    return S


def s01(k, F):
    """Lawn: Milo sprints across the grass toward camera, skids, throws his arms up, laughs."""
    S = stage(); neighborhood()
    c = S.char("Narrator", (-22, 30, 0), yaw=R(160), expr="smile")
    stop = int(F * 0.55)
    c.walk(1, stop, (-20.5, 6, 0), swing=65, stride=6, bob=0.35, lean=16)
    c.face(stop - 6, "shocked")
    c.lean(stop + 2, -14); c.squash(stop, 1.15, 0.86); c.squash(stop + 5, 0.92, 1.1); c.squash(stop + 9, 1, 1)
    c.jump(stop + 10, height=2.6, dur=14)
    c.face(stop + 10, "laugh")
    tgt = rbx2.piv((-20.5, 7, 3.2), name="t")
    cm, t = cam((-16.5, -6, 3.2), (-21, 10, 3.6), lens=30, fstop=3.5, focus=tgt)
    cm.keyframe_insert("location", frame=1)
    cm.location = (-17.5, -2.5, 2.6); cm.keyframe_insert("location", frame=F)
    return S


def s02(k, F):
    """Front-yard close-up: Kai turns, sees something, BIG take (jolt back, arms out), then determined."""
    S = stage(); neighborhood()
    c = S.char("Kai", (-21, 10, 0), yaw=R(200), expr="neutral")
    c.look(1, 30); c.look(10, -5); c.look(14, 0)
    c.take(14, "shocked", height=1.0)
    c.face(int(F * 0.7), "determined")
    for sd in "LR":
        c.arm(sd, int(F * 0.72), -20, 12)
    c.lean(int(F * 0.72), 8)
    tgt = rbx2.piv((-21, 10, 5), name="t")
    cm, t = cam((-18.4, 1.0, 5.4), (-21, 10, 5.0), lens=48, fstop=2.0, focus=tgt)
    cm.keyframe_insert("location", frame=1)
    cm.location = (-18.8, 2.4, 5.2); cm.keyframe_insert("location", frame=13)
    cm.location = (-19.2, 3.4, 5.1); cm.keyframe_insert("location", frame=17)
    return S


def s03(k, F):
    """Lane party: six avatars each doing something big - cheering, laughing, waving, running past."""
    S = stage(); neighborhood()
    who = [("Cousin", (-3, 14, 0), 200), ("Crowd1", (3.5, 16, 0), 160), ("Crowd2", (-6, 22, 0), 190),
           ("Crowd3", (6, 24, 0), 170), ("Smallkid", (0, 11, 0), 180), ("Prey1", (-1, 28, 0), 180)]
    cs = [S.char(n, p, yaw=R(y), expr="smile") for n, p, y in who]
    a, b, c_, d, e, f_ = cs
    for i in range(0, F, 14):                                  # Cousin: cheering jumps
        a.jump(6 + i, height=1.6, dur=10)
    a.face(1, "laugh")
    b.face(1, "laugh"); b.laugh_bounce(1, F) if hasattr(b, "laugh_bounce") else None
    for t in range(1, F, 10):                                   # Crowd1: big wave
        b.arm("R", t, 170, 25 if (t // 10) % 2 else 55)
    c_.walk(1, F, (8, 20, 0), swing=40, stride=8, bob=0.2, lean=6); c_.face(1, "smile")
    d.point(6, "R", up=10) if hasattr(d, "point") else None; d.face(1, "shocked")
    e.walk(1, F, (-9, 7, 0), swing=65, stride=5, bob=0.35, lean=18); e.face(1, "laugh")
    for t in range(1, F, 8):                                    # Prey1: dance arms
        f_.arm("L", t, 160 if (t // 8) % 2 else 40, 30); f_.arm("R", t, 40 if (t // 8) % 2 else 160, 30)
        f_.lean(t, 0, 10 if (t // 8) % 2 else -10)
    f_.face(1, "laugh")
    for ch in cs:
        ease_back(ch.root)
    tgt = rbx2.piv((0, 16, 3), name="t")
    cm, t = cam((-3, 2, 3.2), (0, 18, 3.4), lens=24, fstop=5, focus=tgt)
    cm.keyframe_insert("location", frame=1)
    cm.location = (2.5, 4, 2.8); cm.keyframe_insert("location", frame=F)
    return S


SHOTS = {1: s01, 2: s02, 3: s03}


def s04(k, F):
    """Cottage lane: Milo bursts out of his front gate and runs down the cobble lane, neighbours watch."""
    import town4
    S = stage(); town4.build(("lane",))
    c = S.char("Narrator", (-12, 6, 0), yaw=R(-90), expr="grin")
    c.walk(1, int(F * 0.45), (-2.5, 6, 0), swing=65, stride=6, bob=0.35, lean=16)
    c.walk(int(F * 0.45) + 1, F, (-2.5, -12, 0), swing=65, stride=6, bob=0.35, lean=16)
    n1 = S.char("Crowd2", (13, -10, 0), yaw=R(90), expr="smile")
    for t in range(1, F, 12):
        n1.arm("R", t, 165, 30 if (t // 12) % 2 else 60)
    n2 = S.char("Prey2", (-13, -16, 0), yaw=R(-60), expr="shocked")
    n2.look(1, 20); n2.look(int(F * 0.5), -30)
    tgt = rbx2.piv((-2.5, 0, 3), name="t")
    cm, t = cam((4, -24, 5.0), (-3, 8, 4.5), lens=22, fstop=6, focus=tgt)
    cm.keyframe_insert("location", frame=1)
    cm.location = (3, -21, 4.2); cm.keyframe_insert("location", frame=F)
    return S


def s05(k, F):
    """Market plaza: fountain, clock tower, stalls; shoppers buy fruit, kids chase around the fountain."""
    import town4
    S = stage(); town4.build(("plaza",))
    a = S.char("Cousin", (-12, 27.5, 0), yaw=R(15), expr="smile")
    for t in range(1, F, 10):
        a.arm("R", t, 80 if (t // 10) % 2 else 50, 10)
    b = S.char("Crowd1", (13, 27.5, 0), yaw=R(-15), expr="grin")
    b.laugh_bounce(1, F) if hasattr(b, "laugh_bounce") else None
    k1 = S.char("Smallkid", (-8, 34, 0), yaw=R(90), expr="laugh")
    k1.walk(1, F, (6, 34, 0), swing=65, stride=5, bob=0.35, lean=16)
    k2 = S.char("Prey3", (-14, 33, 0), yaw=R(90), expr="grin")
    k2.walk(1, F, (1, 33.5, 0), swing=65, stride=5, bob=0.35, lean=16)
    tgt = rbx2.piv((0, 36, 4), name="t")
    cm, t = cam((-6, 12, 4.5), (2, 50, 9), lens=18, fstop=8, focus=tgt)
    cm.keyframe_insert("location", frame=1)
    cm.location = (-3, 15, 4.0); cm.keyframe_insert("location", frame=F)
    return S


def s06(k, F):
    """Park: Milo and Kai sit on a bench by the pond; Milo laughs, Kai smirks."""
    import town4
    S = stage()
    town4.CLEAR[:] = [(-50, 2, 9), (-47, -8, 7)]
    town4.build(("park", "lane"))
    town4.bench(-50, 2, 0)
    a = S.char("Narrator", (-51.3, 1.9, -0.3), yaw=R(180), expr="laugh")
    b = S.char("Kai", (-48.7, 1.9, -0.3), yaw=R(180), expr="smirk")
    for ch in (a, b):
        ch.sit(1, seat_z=-0.25)
        ch.arm("L", 1, 30, 5); ch.arm("R", 1, 30, 5)
    for t in range(1, F, 8):
        a.lean(t, -8 if (t // 8) % 2 else 2)
        a.arm("R", t, 60 if (t // 8) % 2 else 30, 10)
    b.look(1, 15); b.look(int(F * 0.5), -25); b.look(int(F * 0.8), -25, 6)
    tgt = rbx2.piv((-50, 2, 3), name="t")
    cm, t = cam((-46.5, -9, 3.6), (-50, 2, 3.2), lens=32, fstop=4, focus=tgt)
    cm.keyframe_insert("location", frame=1)
    cm.location = (-47.5, -7, 3.4); cm.keyframe_insert("location", frame=F)
    return S


SHOTS.update({4: s04, 5: s05, 6: s06})
