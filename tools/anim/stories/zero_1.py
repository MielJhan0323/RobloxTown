"""zero-1 ("ZERO", Episode 1) - In this town, everyone gets a superpower at 13, but every use makes you forget something.

Kai ("Zero") narrates. Aura farming: slow hero turns, glow + orbiting particles, glowing eyes.
The cost is always shown: a little white "memory spark" leaves the head and fades.
Sets: rooftop over a glowing city (built here), Main Street (props.street_block), Kai's apartment + classroom
(built here), the school canteen (alpha_mark). The gray coat appears ONCE, far away, unexplained.
"""
import math
import random

import bpy
from mathutils import Vector

import kit
import props
import rblx
from cast import place
from rblx import attach, kf
from stories.alpha_mark import CANTEEN, canteen as _canteen
from stories.nothing_happens import text
from stories.shadow_ahead import _char_objs, allow, face, walker, yaw_to

R = math.radians
V = Vector
PACK = __import__("os").environ.get("ITT_PACK", "toon")   # toon = our own Blender-built characters
ROOF = V((-2200.0, -3505.0, 0))
APT = V((-2500.0, -3505.0, 0))
CLS = V((-2800.0, -3505.0, 0))
FIELD = V((-3100.0, -3505.0, 0))
SX = 10.6                                  # Main Street right sidewalk


# ---------------------------------------------------------------- stage + effects
def stage(light="day", sets=()):
    S = rblx.Stage(PACK, light, sets=sets)
    S.allow_close = set()
    cinematic(S)
    return S


RIMS = [(0.35, 0.65, 1.0), (1.0, 0.35, 0.75), (0.55, 0.45, 1.0)]


LOOK = __import__("os").environ.get("ZERO_LOOK", "bright")
if LOOK == "bright":
    __import__("os").environ.setdefault("ITT_FACES", "ref")   # reference-style faces (small dark eyes, thin brows)


def ref_characters(S):
    """Reference look on every character: hair lifted off the eyes, woven-fabric bump on clothes."""
    done = set()
    bpy.context.view_layer.update()
    for c in S.chars.values():
        for o in c.head.children:
            if o.name.startswith("Handle"):
                mw = o.matrix_world.copy()
                mw.translation.z += 0.3 * c.root.scale.z
                o.matrix_world = mw
        heads = set(c.heads.values()) | {c.head}
        for o in _char_objs(c):
            if o in heads or o.name.startswith(("Handle", "Hair", "hair")):
                continue
            for sl in o.material_slots:
                m = sl.material
                if not m or not m.use_nodes or m.name in done:
                    continue
                done.add(m.name)
                bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if not bsdf or bsdf.inputs["Normal"].links:
                    continue
                nt = m.node_tree
                tc = nt.nodes.new("ShaderNodeTexCoord")
                wv = nt.nodes.new("ShaderNodeTexWave")
                wv.inputs["Scale"].default_value = 18.0
                wv.inputs["Distortion"].default_value = 2.0
                nz = nt.nodes.new("ShaderNodeTexNoise")
                nz.inputs["Scale"].default_value = 60.0
                mix = nt.nodes.new("ShaderNodeMath")
                mix.operation = "ADD"
                bump = nt.nodes.new("ShaderNodeBump")
                bump.inputs["Strength"].default_value = 0.25
                nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
                nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
                nt.links.new(wv.outputs["Fac"], mix.inputs[0])
                nt.links.new(nz.outputs["Fac"], mix.inputs[1])
                nt.links.new(mix.outputs[0], bump.inputs["Height"])
                nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
                bsdf.inputs["Roughness"].default_value = max(bsdf.inputs["Roughness"].default_value, 0.75)


def cinematic(S):
    if LOOK == "bright":
        return bright(S)
    return dark_cinematic(S)


def bright(S):
    """Reference look (bright Roblox story shorts): warm sun + soft sky fill, soft shadows, AO,
    gentle bloom, light background blur, warm grade. Readable faces first."""
    sc = bpy.context.scene
    ee = sc.eevee
    ee.use_soft_shadows = True
    ee.shadow_cube_size = "2048"
    ee.shadow_cascade_size = "4096"
    ee.use_gtao = True
    ee.gtao_distance = 3.0
    ee.gtao_factor = 1.4
    ee.use_bloom = True
    ee.bloom_intensity = 0.05
    ee.bloom_threshold = 1.0
    sc.view_settings.exposure = -0.3                # keep white walls from blowing out
    sc.view_settings.gamma = 0.95
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.energy *= 1.15
            o.data.color = (1.0, 0.93, 0.82)
            o.data.angle = R(6)                  # soft shadow edges
    nt = sc.node_tree
    comp = nt.nodes.get("Composite")
    if comp and comp.inputs["Image"].links:
        src = comp.inputs["Image"].links[0].from_socket
        cb = nt.nodes.new("CompositorNodeColorBalance")
        cb.correction_method = "LIFT_GAMMA_GAIN"
        cb.lift = (1.02, 1.0, 0.98)
        cb.gain = (1.06, 1.02, 0.96)
        nt.links.new(src, cb.inputs["Image"])
        nt.links.new(cb.outputs["Image"], comp.inputs["Image"])
    S.post = getattr(S, "post", []) + [lambda: _bright_cam(S), lambda: ref_characters(S)]


def _bright_cam(S):
    cam = getattr(S, "camera", None)
    if cam is None:
        return
    d = cam.data
    d.dof.use_dof = True
    d.dof.aperture_fstop = 2.2
    if d.dof.focus_object is None:
        d.dof.focus_object = next((con.target for con in cam.constraints if con.type == "TRACK_TO"), None)
    # soft warm key from the camera side so faces are always lit
    tgt = d.dof.focus_object.matrix_world.translation if d.dof.focus_object else cam.matrix_world.translation
    side = (cam.matrix_world.translation - tgt)
    kit.point(tuple(tgt + side * 0.5 + V((2.5, 0, 3.0))), (1, 0.9, 0.78), 400, 4.0)


def dark_cinematic(S):
    """Anime-edit look: moodier light, deep blue shadows, strong bloom/glow, colour grade.
    Rim lights + shallow depth of field are added once the camera exists (post hook)."""
    sc = bpy.context.scene
    bg = sc.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[1].default_value *= 0.55
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.energy *= 0.55
    sc.eevee.use_bloom = True
    sc.eevee.bloom_intensity = 0.16
    sc.eevee.bloom_radius = 7.0
    sc.eevee.bloom_threshold = 0.6
    nt = sc.node_tree
    comp = nt.nodes.get("Composite")
    if comp and comp.inputs["Image"].links:
        src = comp.inputs["Image"].links[0].from_socket
        cb = nt.nodes.new("CompositorNodeColorBalance")
        cb.correction_method = "LIFT_GAMMA_GAIN"
        cb.lift = (0.9, 0.93, 1.12)                  # blue-purple shadows
        cb.gain = (1.08, 1.02, 0.95)                 # warm highlights
        gl = nt.nodes.new("CompositorNodeGlare")
        gl.glare_type = "FOG_GLOW"
        gl.quality = "MEDIUM"
        gl.threshold = 0.75
        gl.mix = -0.55
        nt.links.new(src, cb.inputs["Image"])
        nt.links.new(cb.outputs["Image"], gl.inputs["Image"])
        nt.links.new(gl.outputs["Image"], comp.inputs["Image"])
    S.post = getattr(S, "post", []) + [lambda: _rim_and_dof(S)]


def _rim_and_dof(S):
    cam = getattr(S, "camera", None)
    if cam is None:
        return
    bpy.context.scene.frame_set(1)
    cpos = cam.matrix_world.translation.copy()
    for i, c in enumerate(S.chars.values()):
        if c.root.hide_render or bpy.data.collections["CH_" + c.name].hide_render:
            continue
        p = c.pos + V((0, 0, 4.0))
        if (p - cpos).length > 45:
            continue
        away = (p - cpos)
        away.z = 0
        away = away.normalized() if away.length > 1e-3 else V((0, 1, 0))
        col = RIMS[i % len(RIMS)]
        L = kit.spot(tuple(p + away * 5 + V((0, 0, 3.5))), tuple(p), col, 2200, 50, 0.4, 0.3)
        L.parent = c.root
        L.matrix_parent_inverse = c.root.matrix_world.inverted()
    d = cam.data
    d.dof.use_dof = True
    d.dof.aperture_fstop = 1.4
    if d.dof.focus_object is None:
        tgt = next((con.target for con in cam.constraints if con.type == "TRACK_TO"), None)
        d.dof.focus_object = tgt


_orig2 = rblx.Stage.hide_unused


def _hide_unused2(self):
    _orig2(self)
    for fn in getattr(self, "post", []):
        fn()


rblx.Stage.hide_unused = _hide_unused2


def street(light="sunset"):
    S = stage(light)
    props.street_block(lamps=[-3600, -3576, -3488, -3464, -3440])
    S.ground = lambda x, y, z0=200.0: 0.6 if abs(x) >= 8.0 else 0.2
    for k2, y in enumerate((-3560, -3538, -3518, -3500)):
        props.tree(-11.8, y, 0.6, 1.15, seed=k2)
    return S


def aura(S, c, f0=1, f1=None, color=(0.45, 0.8, 1.0), power=900, n=14):
    """Glow around a character: a coloured light + a ring of glowing motes orbiting and rising."""
    f1 = f1 or 10 ** 6
    piv = kit.empty(tuple(c.pos), name="aura_" + c.name)
    attach(piv, c.root)
    m = kit.mat("auramote%s" % str(color), color, emit=14, emit_color=color)
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 2.0 + 0.5 * (i % 3)
        o = kit.sphere(0.12 + 0.05 * (i % 2), (c.pos.x + math.cos(a) * r, c.pos.y + math.sin(a) * r,
                                               c.pos.z + 0.6 + (i * 0.37) % 5), m, seg=6)
        attach(o, piv)
        S.show(o, 1, f0 <= 1)
        S.show(o, f0, True)
    for f, z in ((1, 0), (240, 720)):
        piv.rotation_euler = (0, 0, R(z))
        piv.keyframe_insert("rotation_euler", frame=f)
    for fc in piv.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    halo_m = kit.mat("halo", (1.0, 0.6, 0.2), emit=16, emit_color=(1.0, 0.6, 0.2))
    bpy.ops.mesh.primitive_torus_add(major_radius=1.25, minor_radius=0.05, location=tuple(c.head_pt() + V((0, 0, 0.6))))
    halo = bpy.context.object
    halo.data.materials.append(halo_m)
    halo.rotation_euler = (R(80), 0, c.root.rotation_euler.z)
    attach(halo, c.neck)
    S.show(halo, 1, f0 <= 1)
    S.show(halo, f0, True)
    for j in range(3):                                   # swirling ribbons of light
        cu = bpy.data.curves.new("ribbon", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.05
        sp = cu.splines.new("POLY")
        pts = 24
        sp.points.add(pts - 1)
        for i2 in range(pts):
            t = i2 / (pts - 1)
            a = 2 * math.pi * (1.4 * t + j / 3)
            r = 2.4 + 0.6 * math.sin(6 * t + j)
            sp.points[i2].co = (math.cos(a) * r, math.sin(a) * r, 0.5 + 5.5 * t, 1)
        cu.bevel_factor_start = 0.0
        ob = bpy.data.objects.new("ribbon", cu)
        bpy.context.scene.collection.objects.link(ob)
        col = [(1, 1, 1), (1, 0.35, 0.3), (0.5, 0.85, 1)][j]
        ob.data.materials.append(kit.mat("ribbon%d" % j, col, emit=10, emit_color=col))
        ob.location = tuple(c.pos)
        attach(ob, piv)
        S.show(ob, 1, f0 <= 1)
        S.show(ob, f0, True)
    L = kit.point(tuple(c.pos + V((0, 0, 3.2))), color, 0, 6.0)
    attach(L, c.root)
    for f, e in ((1, power if f0 <= 1 else 0), (max(1, f0), power)):
        L.data.energy = e
        L.data.keyframe_insert("energy", frame=f)
    return piv


def glow_eyes(S, c, f_on=1, color=(0.5, 0.9, 1.0)):
    h = c.head
    bb = [V(v) for v in h.bound_box]
    lo = V((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    hi = V((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    w, ht = hi.x - lo.x, hi.y - lo.y
    for sx in (-0.105, 0.105):
        e = kit.sphere(0.07, (0, 0, 0), kit.mat("eyeglow%s" % str(color), color, emit=12, emit_color=color), seg=10)
        e.parent = h
        e.location = V(((lo.x + hi.x) / 2 + sx * w, hi.y - 0.32 * ht, lo.z - 0.02))
        e.scale = (1, 1, 0.4)
        S.show(e, 1, f_on <= 1)
        S.show(e, f_on, True)


def memory_spark(c, f, life=18):
    """The cost of a power: a small white spark leaves the head, drifts up and fades."""
    p = c.head_pt() + V((0, 0, 1.2))
    s = kit.sphere(0.22, tuple(p), kit.mat("mspark", (1, 1, 1), emit=18, emit_color=(0.9, 0.95, 1)), seg=8)
    kit.key(s, 1, loc=tuple(p), scale=(0.001, 0.001, 0.001))
    kit.key(s, max(1, f - 1), loc=tuple(p), scale=(0.001, 0.001, 0.001))
    kit.key(s, f, loc=tuple(p), scale=(1, 1, 1))
    kit.key(s, f + life, loc=tuple(p + V((0.6, 0.3, 3.2))), scale=(0.001, 0.001, 0.001))
    kit.sparkle_particles(tuple(p + V((0, 0, 1))), n=8, radius=0.6, frames=life + f, color=(0.9, 0.95, 1))


def hero_wind(c, f0, f1):
    """Hair/body sway like wind in a hero shot."""
    for j, f in enumerate(range(f0, f1, 8)):
        c.lean(f, 0, 4 if j % 2 else -4)


def hunter(S, model, xy, yaw=0):
    """Masked power hunter: dark-clad adult + a white mask over the face."""
    c = place(S, {"Cousin": "Dad", "Crowd4": "Parker", "Crowd1": "Mom", "Crowd2": "Odessa"}[model], xy, yaw, "angry")
    dark = kit.mat("hunterdark", (0.06, 0.06, 0.08), rough=0.6)

    def paint():
        heads = set(c.heads.values()) | {c.head}
        objs = set(_char_objs(c)) | {o for o in bpy.data.collections["CH_" + c.name].all_objects if o.type in ("MESH", "CURVE")}
        for o in objs:
            if o not in heads and not o.name.startswith(("mask", "Mask")) and o.active_material and \
                    not o.active_material.name.startswith(("mask", "maskeye")):
                for sl in o.material_slots:
                    sl.link = "OBJECT"
                    sl.material = dark
    S.hunters = getattr(S, "hunters", []) + [paint]
    hp = c.head_pt()
    bpy.context.view_layer.update()
    hb = [c.head.matrix_world @ V(q) for q in c.head.bound_box]          # fit the mask to the real head
    hctr = sum(hb, V()) / 8
    fwd = -(c.world((0, 1, 0)) - c.pos).normalized()                  # the face side of the toon head
    front = max((q - hctr).dot(fwd) for q in hb)
    hh = max(q.z for q in hb) - min(q.z for q in hb)
    yaw = math.atan2(fwd.y, fwd.x) - math.pi / 2
    mask = kit.box((hh * 1.05, 0.15, hh * 0.85), tuple(hctr + fwd * (front + 0.04)), kit.mat("mask", (0.95, 0.95, 0.92)), 0.15)
    mask.rotation_euler = (0, 0, yaw)
    attach(mask, c.neck)
    rgt = (c.world((1, 0, 0)) - c.pos).normalized()
    for sx in (-0.25, 0.25):
        e = kit.box((hh * 0.2, 0.05, hh * 0.09), tuple(hctr + fwd * (front + 0.12) + rgt * (sx * hh) + V((0, 0, hh * 0.1))),
                    kit.mat("maskeye", (0.02, 0.02, 0.02)), 0)
        e.rotation_euler = (0, 0, yaw)
        attach(e, c.neck)
    return c


_orig = rblx.Stage.hide_unused


def _hide_unused(self):
    _orig(self)
    for fn in getattr(self, "hunters", []):
        fn()


rblx.Stage.hide_unused = _hide_unused


def gray_coat(S, xy, yaw=0):
    """The man in the long gray coat: tall, still, hat brim low. Never explained."""
    c = place(S, "Odessa", xy, yaw, "neutral")
    coat = kit.mat("graycoat", (0.42, 0.43, 0.45), rough=0.8)
    cb = kit.box((2.6, 1.4, 4.6), tuple(c.world((0, 0, 2.4))), coat, 0.1)
    attach(cb, c.body)
    hat = kit.cyl(1.0, 0.25, tuple(c.head_pt() + V((0, 0, 0.75))), kit.mat("hat", (0.25, 0.25, 0.27)), verts=16)
    top = kit.cyl(0.62, 0.7, tuple(c.head_pt() + V((0, 0, 1.15))), kit.mat("hat", (0.25, 0.25, 0.27)), verts=16)
    for o in (hat, top):
        attach(o, c.neck)
    return c


# ---------------------------------------------------------------- sets
def skyline(cx, cy, r0=70, r1=140, n=34, seed=2):
    rnd = random.Random(seed)
    wall = props.tex("concrete", (0.25, 0.27, 0.35))
    lit = kit.mat("winlit", (1, 0.82, 0.45), emit=3, emit_color=(1, 0.78, 0.4))
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.05, 0.05)
        r = rnd.uniform(r0, r1)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        w, h = rnd.uniform(8, 16), rnd.uniform(25, 80)
        props.box((w, w, h), (x, y, h / 2 - 20), wall, 0)
        for k in range(rnd.randint(6, 14)):
            props.box((1.2, 1.2, 1.6), (x - math.cos(a) * (w / 2 + 0.05), y - math.sin(a) * (w / 2 + 0.05),
                                         rnd.uniform(-15, h - 22)), lit, 0)


def rooftop(S):
    x, y = ROOF.x, ROOF.y
    props.box((40, 40, 1.0), (x, y, -0.5), props.tex("concrete", (0.5, 0.5, 0.52)), 0)
    for dx, dy, sx, sy in ((0, 20, 40, 1), (0, -20, 40, 1), (20, 0, 1, 40), (-20, 0, 1, 40)):
        props.box((sx, sy, 1.6), (x + dx, y + dy, 0.8), props.tex("brick", (0.55, 0.3, 0.25)), 0.02)
    props.box((3, 2.5, 2.2), (x + 12, y + 10, 1.1), kit.mat("ac", (0.75, 0.77, 0.8), metal=0.3), 0.05)
    kit.cyl(2.6, 4, (x - 12, y + 12, 6), props.tex("wood", (0.45, 0.3, 0.2), 2.0), verts=16)
    for dx in (-1.8, 1.8):
        props.box((0.3, 0.3, 4), (x - 12 + dx, y + 12, 2), kit.mat("tpost", (0.3, 0.3, 0.32)), 0)
    props.box((0.25, 0.25, 9), (x + 15, y - 14, 4.5), kit.mat("antenna", (0.6, 0.6, 0.62), metal=0.8), 0)
    kit.sphere(0.35, (x + 15, y - 14, 9.1), kit.mat("blink", (1, 0.1, 0.1), emit=10, emit_color=(1, 0.1, 0.1)), seg=8)
    skyline(x, y)


def checker_mat(name, c1, c2, scale):
    fm = bpy.data.materials.new(name)
    fm.use_nodes = True
    nt = fm.node_tree
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = scale
    ch.inputs["Color1"].default_value = (*c1, 1)
    ch.inputs["Color2"].default_value = (*c2, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], ch.inputs["Vector"])
    nt.links.new(ch.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
    return fm


def apartment(S):
    S.interior = True
    """Kai's small room, dressed like the kids reference: wood floor, teal walls over wood wainscot, big window
    with checker curtains + moon, bookshelf, posters, clock, chunky bed with checker quilt, lamp, rug, cake table."""
    x, y = APT.x, APT.y
    wood = props.tex("wood", (0.55, 0.36, 0.22), 2.0)
    props.box((18, 16, 0.3), (x, y, -0.15), props.tex("plank", (0.6, 0.4, 0.25), 1.0), 0)
    wall = props.tex("plaster", (0.22, 0.42, 0.42))
    wain = props.tex("plank", (0.5, 0.33, 0.22), 1.4)
    for (sx, sy, cx, cy) in ((18, 0.6, x, y + 8.3), (0.6, 16, x - 9.3, y), (0.6, 16, x + 9.3, y), (18.6, 0.6, x, y - 8.3)):
        props.box((sx, sy, 11), (cx, cy, 5.5), wall, 0)
    props.box((17.8, 0.3, 3.0), (x, y + 7.9, 1.5), wain, 0.03)                    # wainscot + rail
    props.box((17.8, 0.45, 0.25), (x, y + 7.85, 3.05), wood, 0.05)
    for wx in (-9.0, 9.0):
        props.box((0.3, 15.6, 3.0), (x + wx, y, 1.5), wain, 0.03)
    props.box((18.6, 16.6, 0.4), (x, y, 11.2), kit.mat("aceil", (0.85, 0.8, 0.72)), 0)
    for bx in (-6, 0, 6):                                                          # ceiling beams
        props.box((0.6, 16, 0.6), (x + bx, y, 10.7), wood, 0.06)
    # window: night sky, moon, stars, far city glow; chunky frame + cross mullions; checker curtains
    wx0, wz = x - 1, 6.2
    props.box((7, 0.1, 5), (wx0, y + 8.05, wz), kit.mat("aptsky", (0.04, 0.07, 0.2), emit=1.0, emit_color=(0.08, 0.14, 0.4)), 0)
    kit.cyl(0.7, 0.05, (wx0 + 1.8, y + 7.98, wz + 1.2), kit.mat("moon", (1, 0.96, 0.8), emit=6, emit_color=(1, 0.95, 0.75)), verts=24, rot=(90, 0, 0))
    rnd = random.Random(7)
    for k in range(26):
        props.box((0.07, 0.03, 0.07), (wx0 - 3.2 + rnd.uniform(0, 6.4), y + 7.98, wz - 1 + rnd.uniform(0, 3.3)),
                  kit.mat("star", (1, 1, 1), emit=6, emit_color=(1, 1, 1)), 0)
    for k in range(18):
        props.box((0.22, 0.03, 0.3), (wx0 - 3.2 + rnd.uniform(0, 6.4), y + 7.98, wz - 2.3 + rnd.uniform(0, 0.8)),
                  kit.mat("citylite", (1, 0.85, 0.5), emit=5, emit_color=(1, 0.8, 0.45)), 0)
    frame = kit.mat("wframe", (0.95, 0.92, 0.85), rough=0.6)
    for dz in (-2.6, 2.6):
        props.box((7.6, 0.5, 0.35), (wx0, y + 7.85, wz + dz), frame, 0.06)
    for dx in (-3.6, 3.6):
        props.box((0.35, 0.5, 5.5), (wx0 + dx, y + 7.85, wz), frame, 0.06)
    props.box((0.2, 0.4, 5), (wx0, y + 7.9, wz), frame, 0.03)
    props.box((7, 0.4, 0.2), (wx0, y + 7.9, wz), frame, 0.03)
    props.box((8.2, 1.0, 0.3), (wx0, y + 7.5, wz - 2.85), wood, 0.06)              # sill + plant
    kit.cyl(0.35, 0.6, (wx0 - 2.5, y + 7.4, wz - 2.4), kit.mat("pot", (0.75, 0.35, 0.22)), verts=12)
    kit.sphere(0.55, (wx0 - 2.5, y + 7.4, wz - 1.8), kit.mat("leafp", (0.25, 0.55, 0.25), 0.8), seg=10)
    cur = checker_mat("curtain", (0.82, 0.2, 0.18), (0.96, 0.92, 0.85), 3.0)
    for dx in (-4.5, 4.5):
        props.box((1.6, 0.35, 6.6), (wx0 + dx, y + 7.6, wz - 0.3), cur, 0.15)
    props.box((10.5, 0.2, 0.2), (wx0, y + 7.6, wz + 3.1), wood, 0.03)
    # bookshelf with colourful books (left of the window)
    bx = x - 7.0
    props.box((3.2, 1.2, 7), (bx, y + 7.3, 3.5), wood, 0.06)
    cols = [(0.85, 0.25, 0.2), (0.2, 0.45, 0.85), (0.95, 0.75, 0.2), (0.3, 0.7, 0.4), (0.6, 0.35, 0.75), (0.95, 0.55, 0.25)]
    for r, z in enumerate((1.0, 2.8, 4.6, 6.2)):
        props.box((3.0, 1.0, 0.12), (bx, y + 7.1, z - 0.55), wood, 0.01)
        xx = bx - 1.3
        while xx < bx + 1.2:
            bw = rnd.uniform(0.18, 0.32)
            bh = rnd.uniform(0.9, 1.3)
            props.box((bw, 0.8, bh), (xx + bw / 2, y + 7.0, z - 0.5 + bh / 2), kit.mat("book%d" % rnd.randrange(6), rnd.choice(cols), 0.7), 0.02)
            xx += bw + 0.03
    # posters + clock on the right of the window
    for k2, (px, pz, col) in enumerate(((x + 5.2, 6.8, (0.95, 0.75, 0.25)), (x + 7.4, 5.6, (0.35, 0.6, 0.9)))):
        props.box((1.8, 0.1, 2.4), (px, y + 7.95, pz), kit.mat("apost%d" % k2, col, 0.8), 0.03)
        props.box((1.2, 0.05, 1.2), (px, y + 7.88, pz + 0.2), kit.mat("apost%db" % k2, (0.95, 0.95, 0.92), 0.8), 0.02)
    kit.cyl(0.75, 0.2, (x + 6.3, y + 7.9, 8.8), kit.mat("aclock", (0.96, 0.95, 0.9)), verts=24, rot=(90, 0, 0))
    kit.cyl(0.85, 0.15, (x + 6.3, y + 7.95, 8.8), kit.mat("aclockrim", (0.8, 0.3, 0.2)), verts=24, rot=(90, 0, 0))
    # bed: chunky wooden frame, mattress, checker quilt, pillow; nightstand + lamp
    props.box((5.4, 7.8, 1.0), (x + 5.5, y + 2, 0.5), wood, 0.12)
    props.box((5.6, 0.6, 3.0), (x + 5.5, y + 6.0, 1.5), wood, 0.12)
    props.box((5.0, 7.3, 0.8), (x + 5.5, y + 2, 1.35), props.tex("fabric", (0.93, 0.92, 0.9)), 0.2)
    props.box((5.2, 4.8, 0.35), (x + 5.5, y + 0.6, 1.85), checker_mat("quilt", (0.25, 0.4, 0.75), (0.95, 0.85, 0.35), 2.0), 0.15)
    props.box((3.4, 1.4, 0.7), (x + 5.5, y + 4.9, 2.0), props.tex("fabric", (0.98, 0.97, 0.95)), 0.3)
    props.box((1.6, 1.6, 1.8), (x + 1.8, y + 5.6, 0.9), wood, 0.1)
    kit.cyl(0.25, 1.0, (x + 1.8, y + 5.6, 2.3), kit.mat("lampbase", (0.9, 0.85, 0.75)), verts=12)
    kit.cyl(0.7, 0.8, (x + 1.8, y + 5.6, 3.1), kit.mat("lampshade", (1.0, 0.85, 0.6), emit=2.5, emit_color=(1, 0.75, 0.45)), verts=16, r2=0.45)
    kit.point((x + 1.8, y + 5.6, 3.0), (1, 0.72, 0.42), 450, 0.4)
    # rug + cake table with checker cloth + chair
    kit.cyl(3.4, 0.06, (x - 1, y - 1, 0.03), checker_mat("rug", (0.8, 0.45, 0.25), (0.92, 0.8, 0.55), 1.5), verts=32)
    props.box((3.2, 2.2, 0.25), (x - 4, y - 2, 2.4), wood, 0.05)
    props.box((3.3, 2.3, 0.08), (x - 4, y - 2, 2.55), checker_mat("cloth", (0.85, 0.2, 0.2), (0.97, 0.95, 0.9), 4.0), 0.02)
    for dx in (-1.3, 1.3):
        for dy in (-0.8, 0.8):
            props.box((0.25, 0.25, 2.3), (x - 4 + dx, y - 2 + dy, 1.15), wood, 0.03)
    kit.cyl(0.7, 0.8, (x - 4, y - 2, 3.0), kit.mat("cake", (0.95, 0.9, 0.85)), verts=20)
    kit.cyl(0.72, 0.12, (x - 4, y - 2, 3.35), kit.mat("icing", (0.95, 0.5, 0.65)), verts=20)
    kit.cyl(0.05, 0.4, (x - 4, y - 2, 3.6), kit.mat("candle", (0.4, 0.6, 0.95)), verts=8)
    kit.sphere(0.07, (x - 4, y - 2, 3.85), kit.mat("flame", (1, 0.8, 0.3), emit=12, emit_color=(1, 0.7, 0.3)), seg=6)
    kit.point((x - 4, y - 2, 4.0), (1, 0.7, 0.35), 60, 0.1)
    props.box((1.4, 0.9, 1.8), (x + 1.5, y - 4, 0.9), kit.mat("backpack", (0.8, 0.25, 0.2), rough=0.7), 0.3)
    props.box((1.6, 1.6, 0.2), (x - 6.5, y - 2, 1.6), wood, 0.05)                    # chair
    props.box((1.6, 0.2, 1.8), (x - 6.5, y - 2.7, 2.5), wood, 0.05)
    kit.point((x, y + 1, 9.5), (1, 0.85, 0.65), 160, 2.0)                             # warm ceiling bulb
    kit.area((wx0, y + 6.5, wz), (x, y - 4, 2), (0.6, 0.7, 1.0), 260, 5.0) if hasattr(kit, "area") else None


def checker_floor(size, xy, c1, c2, scale):
    fm = bpy.data.materials.new("checker")
    fm.use_nodes = True
    nt = fm.node_tree
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = scale
    ch.inputs["Color1"].default_value = (*c1, 1)
    ch.inputs["Color2"].default_value = (*c2, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], ch.inputs["Vector"])
    nt.links.new(ch.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
    fl = kit.box((size[0], size[1], 0.3), (xy[0], xy[1], -0.15), None, bevel=0)
    fl.data.materials.append(fm)
    return fl


def classroom(S):
    S.interior = True
    x, y = CLS.x, CLS.y
    back_wall_dress()
    wall = props.tex("plaster", (0.62, 0.82, 0.86))
    checker_floor((24, 20), (x, y), (0.96, 0.82, 0.3), (0.3, 0.55, 0.9), 10)
    from stories.shadow_ahead import bunting
    for by in (y - 4, y + 3):
        bunting(by, z=10.3, x0=x - 11.5, x1=x + 11.5)
    for k2, (px, col) in enumerate(((x - 9, (0.95, 0.4, 0.35)), (x + 8, (0.4, 0.75, 0.45)), (x + 10.5, (0.98, 0.8, 0.3)))):
        props.box((2.2, 0.1, 2.8), (px, y + 9.9, 6.0), kit.mat("poster%d" % k2, col, rough=0.8), 0.02)
    props.box((24, 0.6, 11), (x, y + 10.3, 5.5), wall, 0)
    for wx in (-12.3, 12.3):
        props.box((0.6, 20, 11), (x + wx, y, 5.5), wall, 0)
    props.box((24.6, 0.6, 11), (x, y - 10.3, 5.5), wall, 0)
    props.box((24.6, 20.6, 0.4), (x, y, 11.2), kit.mat("cceil", (0.92, 0.92, 0.9)), 0)
    props.box((12, 0.2, 4), (x, y + 9.9, 5.8), kit.mat("chalk", (0.15, 0.3, 0.22), rough=0.9), 0.03)
    text("ZERO MISSING?", (x - 2, y + 9.75, 6.2), rot=(90, 0, 180), size=0.7, color=(0.95, 0.95, 0.9), emit=0.4)
    for k in range(4):                                         # windows along the left wall, afternoon sun
        props.box((0.1, 3.4, 4), (x - 12.0, y - 6 + k * 4.2, 6), kit.mat("cwin", (0.9, 0.85, 0.6), emit=1.2, emit_color=(1, 0.9, 0.6)), 0)
    desk = props.tex("wood", (0.7, 0.5, 0.3), 2.0)
    for r in range(3):
        for col in range(3):
            dx, dy = x - 6 + col * 6, y + 4 - r * 5
            props.box((3.6, 2.2, 0.25), (dx, dy, 2.6), desk, 0.03)
            for lx in (-1.6, 1.6):
                props.box((0.2, 0.2, 2.5), (dx + lx, dy, 1.25), kit.mat("deskleg", (0.3, 0.3, 0.32), metal=0.5), 0)
    kit.spot((x - 22, y, 12), (x, y, 0), (1, 0.9, 0.65), 4000, 45, 0.6, 0.3)
    kit.point((x, y - 5, 9), (1, 0.95, 0.85), 260, 6.0)


def school_kids(S):
    """Back row middle seat = Kai; Milo to his right; Rio, Juno, Dev in front."""
    kai = place(S, "Kai", (CLS.x, CLS.y - 6.2, 0.35), 180, "neutral")
    milo = place(S, "Milo", (CLS.x + 3.3, CLS.y - 6.2, 0.35), 180, "smile")
    for c in (kai, milo):
        c.sit(1)
    rio = place(S, "Rio", (CLS.x - 7, CLS.y - 1.2, 0.35), 180, "smile")       # front row kept out of the
    juno = place(S, "Juno", (CLS.x - 10, CLS.y - 1.2, 0.35), 180, "neutral")  # close-up two-shot's line
    dev = place(S, "Dev", (CLS.x + 9, CLS.y - 1.2, 0.35), 180, "smile")
    for c in (rio, juno, dev):
        c.sit(1)
    return kai, milo


def airplane(loc, yaw=0):
    root = kit.empty(loc, name="plane")
    body = kit.mat("planebody", (0.92, 0.93, 0.95), rough=0.35)
    stripe = kit.mat("planestripe", (0.2, 0.4, 0.85))
    x, y, z = loc
    parts = [kit.cyl(1.6, 18, (x, y, z), body, verts=20, rot=(90, 0, 0)),
             kit.sphere(1.6, (x, y - 9, z), body, scale=(1, 1.4, 1), seg=16),
             props.box((22, 3.5, 0.35), (x, y - 1, z - 0.4), body, 0.05),
             props.box((7, 2, 0.3), (x, y + 8, z + 0.5), body, 0.05),
             props.box((0.3, 2.4, 3.5), (x, y + 8.4, z + 2.2), stripe, 0.05),
             props.box((3.3, 16, 0.4), (x, y, z + 0.2), stripe, 0)]
    for k in range(7):
        parts.append(props.box((0.1, 0.8, 0.6), (x + 1.58, y - 6 + k * 1.8, z + 0.5), glass_mat(), 0))
    for p in parts:
        attach(p, root)
    root.rotation_euler = (0, 0, R(yaw))
    return root


def glass_mat():
    return kit.mat("planewin", (0.2, 0.3, 0.45), rough=0.1)


def field(S):
    x, y = FIELD.x, FIELD.y
    props.box((300, 300, 0.4), (x, y, -0.2), props.tex("grass", (0.4, 0.6, 0.28)), 0)
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=38, radius2=4, depth=44, location=(x, y + 70, 21))
    m = bpy.context.object
    m.data.materials.append(props.tex("concrete", (0.45, 0.5, 0.42), 0.3))
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=10, radius2=1, depth=9, location=(x, y + 70, 41))
    snow = bpy.context.object
    snow.data.materials.append(kit.mat("snow", (0.95, 0.96, 1)))
    attach(snow, m)
    for k2, (tx, ty) in enumerate(((-20, 20), (18, 26), (-34, 40), (30, 44))):
        props.tree(x + tx, y + ty, 0, 1.4, palette=[(0.25, 0.55, 0.25), (0.3, 0.6, 0.2), (0.2, 0.45, 0.2)], seed=k2)
    return m


# ---------------------------------------------------------------- shots
def s01(k, F):  # In this town, everyone gets a superpower on their thirteenth birthday.
    S = stage("dusk")
    rooftop(S)
    girl = place(S, "Juno", (ROOF.x - 5, ROOF.y + 2, 0), 0, "laugh")
    girl.key_root(1, (girl.pos.x, girl.pos.y, 0))
    girl.key_root(F, (girl.pos.x, girl.pos.y, 2.5))
    aura(S, girl, 1, color=(1, 0.6, 0.9), power=500, n=10)
    boy = place(S, "Dev", (ROOF.x + 4, ROOF.y + 1, 0), 0, "laugh")
    boy.arm("R", 1, 120)
    fl = kit.sphere(0.6, tuple(boy.world((1.0, -1.2, 5.3))), kit.mat("flame", (1, 0.5, 0.1), emit=20, emit_color=(1, 0.45, 0.1)), seg=10)
    kit.point(tuple(boy.world((1.0, -1.5, 5.3))), (1, 0.5, 0.15), 500, 0.5)
    allow(S, "Prey1", "Prey2")
    S.drone([(1, V((ROOF.x, ROOF.y - 18, 12)), V((ROOF.x, ROOF.y + 1, 2.5))),
             (F, V((ROOF.x + 2, ROOF.y - 10, 5)), V((ROOF.x, ROOF.y + 1, 3.5)))], lens=26)
    return S


def s02(k, F):  # But every time you use it, you forget something.
    S = street()
    hero = place(S, "Rio", (SX, -3530), 0, "determined")
    hero.arm("R", kf(F * 0.2), 100)
    beam = props.box((0.5, 0.5, 8), tuple(hero.world((1.4, -4.5, 3.5))), kit.mat("beam", (0.5, 0.85, 1), emit=10, emit_color=(0.5, 0.85, 1)), 0)
    beam.rotation_euler = (R(90), 0, hero.root.rotation_euler.z)
    rblx.Stage.show(S, beam, 1, False)
    rblx.Stage.show(S, beam, kf(F * 0.22), True)
    rblx.Stage.show(S, beam, kf(F * 0.4), False)
    memory_spark(hero, kf(F * 0.45))
    hero.face(kf(F * 0.55), "worried")
    hero.look(kf(F * 0.55), 25, 10)
    closeup(S, hero, F, side=3.2)
    return S


def s03(k, F):  # Little powers cost little things. Your locker code.
    S = stage("day")
    classroom(S)
    dev = place(S, "Dev", (CLS.x + 9, CLS.y + 7, 0), 0, "smirk")
    for k2 in range(4):                                         # lockers on the back wall
        props.box((1.8, 1.0, 6), (CLS.x + 6 + k2 * 2, CLS.y + 9.4, 3), kit.mat("locker%d" % (k2 % 2), [(0.25, 0.45, 0.8), (0.2, 0.35, 0.7)][k2 % 2], metal=0.3), 0.04)
    pen = props.box((0.15, 1.0, 0.15), tuple(dev.world((0.8, -1.6, 3.5))), kit.mat("pencil", (1, 0.8, 0.2)), 0.02)
    kit.key(pen, 1, loc=tuple(pen.location))
    kit.key(pen, kf(F * 0.35), loc=tuple(pen.location + V((0, 0, 1.8))))
    memory_spark(dev, kf(F * 0.4))
    dev.arm("R", kf(F * 0.55), 90)
    dev.face(kf(F * 0.65), "worried")
    dev.look(kf(F * 0.65), 0, 15)
    closeup(S, dev, F, side=-1.5)
    return S


def s04(k, F):  # What you had for lunch.
    S = stage("day")
    canteen(S)
    rio = place(S, "Rio", (CANTEEN[0] + 2, CANTEEN[1] - 2), 0, "smile")
    memory_spark(rio, kf(F * 0.2))
    rio.face(kf(F * 0.45), "worried")
    rio.look(kf(F * 0.45), 0, -35)
    closeup(S, rio, F, side=-1.0)
    return S


def s05(k, F):  # Big powers cost big things.
    S = stage("sunset")
    rooftop(S)
    hero = place(S, "Mom", (ROOF.x, ROOF.y, 0), 0, "determined")
    hero.key_root(1, (ROOF.x, ROOF.y + 8, 14))
    hero.key_root(F, (ROOF.x, ROOF.y - 6, 9))
    hero.lean(1, 40)
    for sd in "LR":
        hero.arm(sd, 1, 170, 10)
    aura(S, hero, 1, color=(1, 0.85, 0.4), power=600)
    for f in (kf(F * 0.2), kf(F * 0.45), kf(F * 0.7)):
        memory_spark(hero, f, 14)
    S.cam_at(V((ROOF.x + 4, ROOF.y - 16, 2)), V((ROOF.x, ROOF.y, 11)), lens=26)
    return S


def closeup(S, c, F, side=-1.2, dist=9.5, dz=0.4, lens=50, push=0.8, aim=(0.0, 0.5)):
    """Reference-style close-up: camera at eye level in front of the face (slightly to one side),
    long lens + shallow focus, with a slow push-in over the shot."""
    sh = c.meta["shoulder"] * c.root.scale.z
    tgt = c.world((side * 0.12 + aim[0], 0.3, sh + aim[1]))
    S.drone([(1, c.world((side * 1.08, dist + push, sh + dz)), tgt),
             (F, c.world((side, dist, sh + dz)), tgt)], lens=lens, fstop=2.0, allow_close=True)


def kai_hero(S, xy, z=0, yaw=0, expr="smirk"):
    kai = place(S, "Kai", (xy[0], xy[1], z), yaw, expr)
    aura(S, kai, 1)
    glow_eyes(S, kai, 1)
    return kai


def s06(k, F):  # Mine is the biggest anyone's ever seen. They call me Zero.
    S = stage("dusk")
    rooftop(S)
    kai = kai_hero(S, (ROOF.x, ROOF.y - 4), 0, 180)
    turn = kf(F * 0.35)
    kai.key_root(turn, yaw=180)
    kai.key_root(turn + 14, yaw=0)
    hero_wind(kai, 1, F)
    kai.arm("R", turn + 14, 20, 30)
    S.drone([(1, V((ROOF.x + 3, ROOF.y - 13, 1.4)), V((ROOF.x, ROOF.y - 4, 4.5))),
             (F, V((ROOF.x - 2, ROOF.y - 11.5, 1.6)), V((ROOF.x, ROOF.y - 4, 4.6)))], lens=24, allow_close=True)
    return S


def s07(k, F):  # I've caught a falling plane.
    S = stage("sunset")
    rooftop(S)
    pl = airplane((ROOF.x, ROOF.y + 20, 60), yaw=90)
    kit.key(pl, 1, loc=(ROOF.x, ROOF.y + 20, 70))
    kit.key(pl, kf(F * 0.45), loc=(ROOF.x, ROOF.y + 20, 33))
    kit.key(pl, F, loc=(ROOF.x, ROOF.y + 20, 31.5))
    kai = kai_hero(S, (ROOF.x, ROOF.y + 20), 26, 0, "determined")
    for sd in "LR":
        kai.arm(sd, 1, 175, 15)
    kai.squash(kf(F * 0.45), 1.15, 0.85)
    kai.squash(kf(F * 0.6), 1, 1)
    memory_spark(kai, kf(F * 0.5))
    S.cam_at(V((ROOF.x + 18, ROOF.y - 6, 18)), V((ROOF.x, ROOF.y + 20, 30)), lens=26)
    return S


def s08(k, F):  # I've stopped a flood with one hand.
    S = street("sunset")
    kai = kai_hero(S, (2, -3530), 0.2, 180, "determined")
    kai.arm("R", 1, 95)
    water = props.box((16, 4, 12), (0, -3518, 6), kit.mat("water", (0.15, 0.45, 0.75), rough=0.05, alpha=0.75), 0.2)
    foam = props.box((16.5, 4.2, 0.8), (0, -3518, 12.2), kit.mat("foam", (0.9, 0.95, 1), emit=0.4, emit_color=(0.9, 0.95, 1)), 0.3)
    for o in (water, foam):
        kit.key(o, 1, loc=(o.location.x, -3505, o.location.z))
        kit.key(o, kf(F * 0.4), loc=(o.location.x, -3522, o.location.z))
        kit.key(o, F, loc=(o.location.x, -3523, o.location.z))
    memory_spark(kai, kf(F * 0.45))
    S.cam_at(V((-5, -3545, 2.0)), V((1, -3525, 6)), lens=24)
    return S


def s09(k, F):  # Last week, I moved a mountain three feet to the left. It was in the way.
    S = stage("day")
    mtn = field(S)
    kai = kai_hero(S, (FIELD.x, FIELD.y), 0, 180, "neutral")
    flick = kf(F * 0.3)
    kai.arm("R", flick - 4, 90, 10)
    kai.arm("R", flick, 90, -25)
    kit.key(mtn, 1, loc=tuple(mtn.location))
    kit.key(mtn, flick + 2, loc=tuple(mtn.location))
    kit.key(mtn, flick + 26, loc=tuple(mtn.location + V((-9, 0, 0))))
    memory_spark(kai, flick + 4)
    kai.key_root(kf(F * 0.7), yaw=180)
    kai.key_root(kf(F * 0.7) + 10, yaw=0)
    kai.face(kf(F * 0.75), "neutral")
    S.drone([(1, V((FIELD.x + 6, FIELD.y - 12, 3)), V((FIELD.x, FIELD.y + 60, 18))),
             (F, V((FIELD.x + 2, FIELD.y - 7, 3.2)), V((FIELD.x, FIELD.y, 3.8)))], lens=26, allow_close=True)
    return S


def s10(k, F):  # I don't remember my birthday.
    S = stage("night")
    apartment(S)
    kai = place(S, "Kai", (APT.x - 4, APT.y - 5.2, 0), 0, "sad")
    face(kai, (APT.x - 4, APT.y - 2))
    closeup(S, kai, F, side=-3.0, dist=6.0, dz=1.4, lens=40)
    return S


def s11(k, F):  # Or my mom's voice. Or my dog's name.
    S = stage("night")
    apartment(S)
    kai = place(S, "Kai", (APT.x + 1, APT.y - 5.2, 0), 0, "sad")
    face(kai, (APT.x - 1.5, APT.y + 2))
    bpy.context.view_layer.update()
    kai.arm("R", 1, 55)
    kai.arm("L", 1, 55)
    kai.look(1, 0, -18)
    photo = props.box((1.1, 0.08, 0.85), (0, 0, 0), kit.mat("photoframe", (0.95, 0.93, 0.88)), 0.03)
    blur = props.box((0.9, 0.09, 0.65), (0, 0, 0), kit.mat("photoblur", (0.6, 0.55, 0.6), rough=1.0), 0.02)
    for o, dy in ((photo, 0.0), (blur, 0.05)):
        o.location = kai.world((0, 1.35 + dy, 2.1))
        o.rotation_euler = (R(60), 0, kai.root.rotation_euler.z)
    S.drone([(1, V((APT.x - 2.4, APT.y + 1.6, 4.6)), V((APT.x + 1, APT.y - 5.2, 2.9))),
             (F, V((APT.x - 2.0, APT.y + 1.0, 4.5)), V((APT.x + 1, APT.y - 5.2, 2.9)))], lens=38, fstop=2.0, allow_close=True)
    return S


def s12(k, F):  # Heroes pay. That's the deal.
    S = stage("night")
    apartment(S)
    kai = place(S, "Kai", (APT.x - 1, APT.y + 5.5, 0), 180, "sad")
    S.cam_at(V((APT.x + 0.5, APT.y - 2.5, 4.2)), V((APT.x - 1, APT.y + 6, 4.4)), lens=45, allow_close=True)
    return S


def s13(k, F):  # Then, one morning, I woke up...
    S = stage("morning")
    apartment(S)
    kai = place(S, "Kai", (APT.x + 5.5, APT.y + 4.2, 1.15), 180, "tired")
    kai.lie(1, face_down=False)
    kai.key_root(kf(F * 0.45), tilt=5)
    kai.key_root(kf(F * 0.6), tilt=5)
    kai.squash(kf(F * 0.6), 0.95, 1.05)
    kai.squash(kf(F * 0.7), 1, 1)
    S.cam_at(V((APT.x + 1.5, APT.y - 3.5, 5.2)), V((APT.x + 5.5, APT.y + 3.0, 2.0)), lens=32, allow_close=True)
    return S


def s14(k, F):  # and my power was gone.
    S = stage("morning")
    apartment(S)
    kai = place(S, "Kai", (APT.x + 2, APT.y - 1), 0, "determined")
    for sd in "LR":
        kai.arm(sd, kf(F * 0.15), 60, 40)
    kai.squash(kf(F * 0.15), 1.05, 0.95)
    kai.take(kf(F * 0.45), "shocked", 0.5)
    closeup(S, kai, F, side=-1.0, dist=5.2, lens=36)
    return S


def s15(k, F):  # No glow. No spark. I couldn't even lift my backpack.
    S = stage("morning")
    apartment(S)
    kai = place(S, "Kai", (APT.x + 1.5, APT.y - 2.4), 0, "determined")
    kai.lean(1, 35)
    for j, f in enumerate(range(1, F, 6)):
        kai.arm("R", f, 25 if j % 2 else 15, -10)
        kai.squash(f, 1.04 if j % 2 else 0.98, 0.96 if j % 2 else 1.02)
    kai.face(kf(F * 0.6), "crying")
    closeup(S, kai, F, side=-3.0, dist=4.8, lens=34, aim=(0.0, -0.9))
    return S


def s16(k, F):  # In the crowd that day, a man in a long gray coat was watching me.
    S = street("day")
    kai = place(S, "Kai", (SX, -3530), 180, "worried")             # facing up the street (+y)
    crowd = [("Rio", (SX - 2.6, -3512)), ("Juno", (SX + 2.2, -3508)), ("Dev", (SX - 0.6, -3503)), ("Pip", (SX + 2.4, -3498))]
    for name, xy in crowd:
        walker(S, name, xy, (xy[0], xy[1] - 12), 1, F, "neutral")
    gray_coat(S, (SX - 0.5, -3486), 0)                              # far, still, facing Kai
    allow(S, *[c.name for c in S.chars.values()])
    S.drone([(1, V((SX - 4.5, -3536, 7.5)), V((SX, -3505, 2.5))),
             (F, V((SX - 4, -3533, 7.0)), V((SX - 0.5, -3486, 3.4)))], lens=34)
    return S


def s17(k, F):  # When I looked again, he was gone.
    S = street("day")
    kai = place(S, "Kai", (SX, -3530), 180, "worried")
    kai.look(1, 0, 0)
    kai.look(kf(F * 0.4), 20, 0)
    kai.face(kf(F * 0.5), "scared")
    closeup(S, kai, F, side=-1.5)
    return S


def s18(k, F):  # And the second the world found out Zero was weak,
    S = street("day")
    for k2, dy in enumerate((-2.6, 0, 2.6)):
        props.box((0.6, 2.4, 1.8), (13.4, -3530 + dy, 3.0), kit.mat("tvbody", (0.1, 0.1, 0.12)), 0.05)
        props.box((0.05, 2.1, 1.5), (13.08, -3530 + dy, 3.0), kit.mat("tvscreen", (0.9, 0.2, 0.2), emit=2.5, emit_color=(1, 0.3, 0.25)), 0)
        text("ZERO", (13.03, -3530 + dy, 3.05), rot=(90, 0, -90), size=0.45, color=(1, 1, 1), emit=4)
        text("MISSING?", (13.03, -3530 + dy, 2.55), rot=(90, 0, -90), size=0.32, color=(1, 1, 0.6), emit=4)
    S.drone([(1, V((9.5, -3533, 3.2)), V((13.1, -3530, 2.9))), (F, V((10.6, -3531, 3.0)), V((13.1, -3530, 2.9)))],
            lens=30, allow_close=True)
    return S


def s19(k, F):  # everyone I'd ever beaten came looking.
    S = stage("night")
    rooftop(S)
    for k2, (m, x, y) in enumerate((("Cousin", -6, 4), ("Crowd4", 0, 7), ("Crowd1", 6, 4))):
        h = hunter(S, m, (ROOF.x + x, ROOF.y + y), 0)
        h.key_root(1, (h.pos.x, h.pos.y, 14))
        h.key_root(kf(F * (0.2 + 0.12 * k2)), (h.pos.x, h.pos.y, 0))
        h.squash(kf(F * (0.2 + 0.12 * k2)), 1.2, 0.8)
        h.squash(kf(F * (0.2 + 0.12 * k2)) + 6, 1, 1)
    allow(S, "Cousin", "Crowd4", "Crowd1")
    S.cam_at(V((ROOF.x, ROOF.y - 16, 2.2)), V((ROOF.x, ROOF.y + 5, 4.5)), lens=24)
    return S


def s20(k, F):  # So I did the only thing left. I disappeared.
    S = street("night")
    kai = walker(S, "Kai", (SX - 2, -3532), (SX + 3.5, -3524), 1, F, "sad")
    hood = props.box((1.7, 1.7, 1.2), tuple(kai.head_pt() + V((0, 0.2, 0.5))), kit.mat("hood", (0.15, 0.15, 0.18), rough=0.8), 0.25)
    attach(hood, kai.neck)
    S.show(hood, 1, False)
    S.show(hood, kf(F * 0.25), True)
    S.cam_at(V((SX - 3.5, -3517.5, 3.8)), V((SX + 1.5, -3527, 3.2)), lens=40, allow_close=True)
    return S


def s21(k, F):  # New name. New school. Back row, middle seat.
    S = stage("day")
    from stories import match_kids as mk
    mk.school()
    mk.playground()
    for n, (x, y), yaw in (("Rio", (-6.5, 1.5), 40), ("Juno", (-3, 3.5), -10), ("Dev", (6, 4), -30)):
        place(S, n, (mk.X0 + x, mk.Y0 + y), yaw, "smile")
    kai = walker(S, "Kai", (mk.X0 + 2, mk.Y0 - 8), (mk.X0 + 0.5, mk.Y0 + 6), 1, F, "neutral")
    S.drone([(1, V((mk.X0 + 6, mk.Y0 - 13, 1.8)), V((mk.X0 + 0.5, mk.Y0 + 4, 5.0))),
             (F, V((mk.X0 + 5, mk.Y0 - 10.5, 1.7)), V((mk.X0 + 0.5, mk.Y0 + 6, 5.5)))], lens=22, allow_close=True)
    return S


def s21_class(k, F):
    S = stage("day")
    classroom(S)
    kai = walker(S, "Kai", (CLS.x + 3, CLS.y - 9.5), (CLS.x, CLS.y - 6.2), 1, kf(F * 0.55), "neutral")
    kai.key_root(kf(F * 0.6), (CLS.x, CLS.y - 6.2, 0.35), yaw=180)
    kai.sit(kf(F * 0.65))
    for name, xy in (("Milo", (CLS.x + 6, CLS.y - 6.2)), ("Rio", (CLS.x - 6, CLS.y - 1.2)), ("Juno", (CLS.x, CLS.y - 1.2)), ("Dev", (CLS.x + 6, CLS.y - 1.2))):
        c = place(S, name, (xy[0], xy[1], 0.35), 180, "smile")
        c.sit(1)
    S.drone([(1, V((CLS.x - 2, CLS.y + 8.5, 7)), V((CLS.x, CLS.y - 5, 2.4))),
             (F, V((CLS.x + 1, CLS.y + 6.5, 6)), V((CLS.x, CLS.y - 6, 2.8)))], lens=32, allow_close=True)
    return S


def s22(k, F):  # The kid next to me asked if I was new. I said I was nobody.
    S = stage("day")
    classroom(S)
    kai, milo = school_kids(S)
    milo.look(1, 40, 0)
    milo.lean(kf(F * 0.1), 0, 14)
    milo.talk(kf(F * 0.1), kf(F * 0.45), base="smile")
    kai.look(kf(F * 0.5), -30, -10)
    kai.arm("R", kf(F * 0.6), 40, 40)
    kai.arm("R", kf(F * 0.75), 0, 10)
    kit.spot((CLS.x - 11, CLS.y - 3, 9), (CLS.x + 1.5, CLS.y - 6.2, 4), (1, 0.88, 0.68), 9000, 40, 0.5, 0.6)
    mid = (kai.pos + milo.pos) / 2
    S.drone([(1, V((mid.x + 0.2, mid.y + 7.4, 4.0)), V((mid.x, mid.y, 4.1))),
             (F, V((mid.x + 0.05, mid.y + 6.6, 3.95)), V((mid.x, mid.y, 4.1)))], lens=34, allow_close=True)
    return S


def s23(k, F):  # He said, "Cool. Me too." His name was Milo.
    S = stage("day")
    classroom(S)
    kai, milo = school_kids(S)
    milo.look(1, 40, 0)
    milo.talk(kf(F * 0.05), kf(F * 0.35), base="laugh")
    milo.arm("L", kf(F * 0.45), 80, -20)
    milo.squash(kf(F * 0.45), 1.04, 0.96)
    milo.squash(kf(F * 0.55), 1, 1)
    kai.look(kf(F * 0.3), -30, 0)
    kai.face(kf(F * 0.6), "smirk")
    kit.spot((CLS.x - 11, CLS.y - 3, 9), (CLS.x + 1.5, CLS.y - 6.2, 4), (1, 0.88, 0.68), 9000, 40, 0.5, 0.6)
    mid = (kai.pos + milo.pos) / 2
    S.drone([(1, V((mid.x + 0.2, mid.y + 7.4, 4.0)), V((mid.x, mid.y, 4.1))),
             (F, V((mid.x + 0.05, mid.y + 6.6, 3.95)), V((mid.x, mid.y, 4.1)))], lens=34, allow_close=True)
    return S


def s24(k, F):  # For a week, it worked.
    S = stage("day")
    canteen(S)
    cx, cy = CANTEEN
    kai = place(S, "Kai", (cx - 2, cy + 1), 0, "smirk")
    milo = place(S, "Milo", (cx + 2.2, cy + 1), 0, "laugh")
    rio = place(S, "Rio", (cx - 6, cy + 1.5), 0, "laugh")
    dev = place(S, "Dev", (cx + 6, cy + 1.5), 0, "laugh")
    milo.laugh_bounce(1, F)
    rio.laugh_bounce(4, F)
    kai.face(kf(F * 0.5), "laugh")
    S.drone([(1, V((cx + 0.2, cy - 8.5, 3.8)), V((cx, cy + 1, 3.4))), (F, V((cx - 0.4, cy - 7.4, 3.7)), V((cx, cy + 1, 3.5)))],
            lens=40, allow_close=True)
    return S


def canteen(S):
    S.interior = "big"
    """Canteen in the kids-reference look: the built room + yellow/blue checker, bunting, LUNCH banner, posters."""
    _canteen(S)
    cx, cy = CANTEEN
    from stories.shadow_ahead import bunting
    for by in (cy - 2, cy + 6):
        bunting(by, z=12.5, x0=cx - 20, x1=cx + 20)
    for k2, (px, col) in enumerate(((cx - 16, (0.95, 0.4, 0.35)), (cx + 14, (0.4, 0.75, 0.45)), (cx + 17, (0.98, 0.8, 0.3)))):
        props.box((2.4, 0.1, 3.0), (px, cy + 15.6, 8.5), kit.mat("cposter%d" % k2, col, rough=0.8), 0.02)


def canteen_scene(S, kai_expr="neutral"):
    canteen(S)
    cx, cy = CANTEEN
    kai = place(S, "Kai", (cx - 2, cy + 1), 0, kai_expr)
    milo = place(S, "Milo", (cx + 2.2, cy + 1), 0, "smile")
    rio = place(S, "Rio", (cx - 6, cy + 1.5), 0, "smile")
    dev = place(S, "Dev", (cx + 6, cy + 1.5), 0, "smile")
    return kai, milo, rio, dev


def flicker(S, f0, f1, every=4):
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type in ("POINT", "SPOT", "AREA"):
            e = o.data.energy
            for j, f in enumerate(range(f0, f1, every)):
                o.data.energy = e * (0.15 if j % 2 else 1.0)
                o.data.keyframe_insert("energy", frame=f)
            o.data.energy = e * 0.5
            o.data.keyframe_insert("energy", frame=f1)


def s25(k, F):  # Then, at lunch, every light in the cafeteria flickered.
    S = stage("day")
    kai, milo, rio, dev = canteen_scene(S)
    flicker(S, kf(F * 0.15), F)
    for c in (kai, milo, rio, dev):
        c.look(kf(F * 0.25), 0, 35)
        c.face(kf(F * 0.3), "worried")
    S.drone([(1, V((CANTEEN[0], CANTEEN[1] - 9.5, 3.8)), V((CANTEEN[0], CANTEEN[1] + 1, 3.6))),
             (F, V((CANTEEN[0], CANTEEN[1] - 8.5, 3.7)), V((CANTEEN[0], CANTEEN[1] + 1, 3.6)))], lens=36, allow_close=True)
    return S


def s26(k, F):  # The doors slammed open.
    S = stage("day")
    canteen(S)
    cx, cy = CANTEEN
    for k2, (m, dx) in enumerate((("Cousin", -3), ("Crowd4", 0), ("Crowd1", 3))):
        h = hunter(S, m, (cx + dx, cy - 10), 0)
        h.walk(kf(F * 0.2), F, (cx + dx, cy - 6))
    allow(S, "Cousin", "Crowd4", "Crowd1")
    fl = kit.point((cx, cy - 14, 6), (1, 0.95, 0.85), 0, 8.0)
    for f, e in ((1, 0), (kf(F * 0.15), 0), (kf(F * 0.2), 6000), (F, 1500)):
        fl.data.energy = e
        fl.data.keyframe_insert("energy", frame=f)
    S.cam_at(V((cx + 1, cy + 2, 1.4)), V((cx, cy - 8, 4.5)), lens=24)
    return S


def s27(k, F):  # They weren't looking for a kid. They were looking for Zero.
    S = stage("day")
    kai, milo, rio, dev = canteen_scene(S, "scared")
    cx, cy = CANTEEN
    for k2, (m, dx) in enumerate((("Cousin", -3), ("Crowd4", 0), ("Crowd1", 3))):
        h = hunter(S, m, (cx + dx, cy - 6), 0)
        h.look(kf(F * (0.2 + 0.2 * k2)), (-25, 20, 0)[k2], 0)
    allow(S, "Cousin", "Crowd4", "Crowd1", "Kai", "Narrator", "Crowd3", "Prey2")
    kai.look(kf(F * 0.4), 0, -30)
    S.drone([(1, V((cx - 0.5, cy - 12, 9.0)), V((cx - 2, cy + 1, 3.4))), (F, V((cx - 1.2, cy - 10, 8.0)), V((cx - 2, cy + 1, 3.6)))],
            lens=28, allow_close=True)
    return S


def s28(k, F):  # And Milo stood up in front of me.
    S = stage("day")
    kai, milo, rio, dev = canteen_scene(S, "shocked")
    cx, cy = CANTEEN
    for k2, (m, dx) in enumerate((("Cousin", -3), ("Crowd4", 0), ("Crowd1", 3))):
        hunter(S, m, (cx + dx, cy - 6), 0)
    stand = kf(F * 0.2)
    milo.key_root(stand, (cx + 2.2, cy + 1, milo.pos.z))
    milo.key_root(stand + 10, (cx - 1.6, cy - 1.8, milo.pos.z))
    for sd in "LR":
        milo.arm(sd, stand + 10, 0, 80)
    milo.face(stand + 10, "determined")
    milo.squash(stand + 10, 0.92, 1.1)
    milo.squash(stand + 16, 1, 1)
    allow(S, "Cousin", "Crowd4", "Crowd1", "Kai", "Narrator", "Crowd3", "Prey2")
    S.cam_at(V((cx + 3.0, cy + 6.0, 4.8)), V((cx - 1.6, cy - 2.5, 3.6)), lens=34, allow_close=True)
    return S


def back_wall_dress():
    """Classroom back wall (y - 10.0, facing +y): bulletin board with papers, clock, cubbies with bags."""
    x, y = CLS.x, CLS.y - 9.95
    props.box((10, 0.2, 4.2), (x, y, 6.6), props.tex("fabric", (0.55, 0.35, 0.22)), 0.03)
    rnd = random.Random(3)
    for k2 in range(14):
        col = rnd.choice([(1, 0.95, 0.6), (0.7, 0.9, 1), (1, 0.75, 0.8), (0.75, 1, 0.75), (1, 1, 1)])
        props.box((rnd.uniform(1.0, 1.6), 0.06, rnd.uniform(1.0, 1.5)), (x - 4.2 + (k2 % 7) * 1.4, y + 0.14, 5.5 + (k2 // 7) * 1.9),
                  kit.mat("paper" + str(col), col), 0.01)
    kit.cyl(0.8, 0.15, (x + 7.5, y + 0.1, 8.2), kit.mat("clockface", (0.97, 0.97, 0.95)), verts=24, rot=(90, 0, 0))
    props.box((0.08, 0.05, 0.55), (x + 7.5, y + 0.2, 8.4), kit.mat("hand", (0.1, 0.1, 0.1)), 0)
    cub = props.tex("wood", (0.75, 0.55, 0.35), 2.0)
    props.box((9, 1.2, 2.6), (x, y + 0.7, 1.3), cub, 0.03)
    for k2 in range(5):
        col = [(0.85, 0.25, 0.2), (0.2, 0.45, 0.85), (0.95, 0.75, 0.2), (0.3, 0.7, 0.4), (0.6, 0.35, 0.75)][k2]
        props.box((1.2, 0.8, 1.0), (x - 3.6 + k2 * 1.8, y + 0.9, 1.0), kit.mat("bag%d" % k2, col, rough=0.7), 0.2)


def t01(k, F):  # 4-second look test: "He said, 'Cool. Me too.' His name was Milo."
    S = stage("day")
    classroom(S)
    kai = place(S, "Kai", (CLS.x, CLS.y - 6.2, 0.35), 180, "sad")
    milo = place(S, "Milo", (CLS.x + 3.3, CLS.y - 6.2, 0.35), 180, "smile")
    for c in (kai, milo):
        c.sit(1)
    allow(S, "Kai", "Narrator")
    # Milo: turns to Kai, leans in, elbow nudge, then laughs
    milo.look(1, 35, -5)
    milo.lean(kf(10), 6, 6)
    milo.talk(kf(12), kf(F * 0.42), base="smile")
    milo.arm("R", kf(F * 0.35), 25, 10)
    milo.arm("R", kf(F * 0.45), 35, 55)               # elbow nudge toward Kai
    milo.arm("R", kf(F * 0.6), 20, 15)
    milo.laugh_bounce(kf(F * 0.5), F, every=8)
    # Kai: tired -> surprised someone is nice -> small smile
    kai.look(1, 0, -12)
    kai.look(kf(F * 0.28), -30, 0)
    kai.face(kf(F * 0.3), "shocked")
    kai.squash(kf(F * 0.3), 0.97, 1.04)
    kai.squash(kf(F * 0.38), 1, 1)
    kai.face(kf(F * 0.62), "smirk")
    kai.lean(kf(F * 0.65), -4, 0)
    # side window light for real shading on the faces
    kit.spot((CLS.x - 11, CLS.y - 3, 9), (CLS.x + 1.5, CLS.y - 6.2, 4), (1, 0.88, 0.68), 9000, 40, 0.5, 0.6)
    mid = (kai.pos + milo.pos) / 2
    S.drone([(1, V((mid.x + 0.2, mid.y + 7.4, 4.0)), V((mid.x, mid.y, 4.1))),
             (F, V((mid.x + 0.05, mid.y + 6.6, 3.95)), V((mid.x, mid.y, 4.1)))], lens=34, allow_close=True)
    return S


def soft_day():
    """Soft natural daylight like the reference (pastel, overcast-bright, very soft shadows, gentle contrast)."""
    import looks
    looks._render_common(0.15)
    sc = bpy.context.scene
    sc.view_settings.look = "AgX - Base Contrast"
    sc.eevee.bloom_intensity = 0.02
    suns = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    if not suns:
        sd = bpy.data.lights.new("daysun", "SUN")
        so = bpy.data.objects.new("daysun", sd)
        so.rotation_euler = (R(62), 0, R(-40))
        sc.collection.objects.link(so)
        suns = [so]
    for o in suns:
        o.rotation_euler = (R(58), 0, R(-115))           # low side sun: long readable soft shadows
        o.data.energy = 3.6
        o.data.color = (1.0, 0.93, 0.84)
        o.data.angle = R(7)
    sc.eevee.use_gtao = True
    sc.eevee.gtao_distance = 2.5
    sc.eevee.gtao_factor = 1.6
    looks._world((0.42, 0.62, 0.95), 0.85, top=(0.16, 0.38, 0.85), light=(0.8, 0.85, 0.95), light_strength=0.6)
    sc.view_settings.exposure = 0.0
    clouds()
    haze(0.0009)


def clouds(n=14, seed=3):
    """Soft puffy clouds far behind every exterior shot (seen as soft shapes through the depth of field)."""
    rnd = random.Random(seed)
    m = kit.mat("cloud", (1, 1, 1), rough=1.0, emit=0.6, emit_color=(1, 1, 1))
    cam = getattr(bpy.context.scene, "camera", None)
    base = cam.matrix_world.translation if cam else V((0, -3500, 0))
    fwd = cam.matrix_world.to_quaternion() @ V((0, 0, -1)) if cam else V((0, 1, 0))
    fwd.z = 0
    fwd = fwd.normalized() if fwd.length > 0.01 else V((0, 1, 0))
    side = fwd.cross(V((0, 0, 1)))
    for k in range(n):
        c = base + fwd * rnd.uniform(160, 240) + side * rnd.uniform(-140, 140)
        c.z = rnd.uniform(40, 85)
        for b in range(5):
            r = rnd.uniform(7, 14)
            o = kit.sphere(r, tuple(c + V((rnd.uniform(-14, 14), rnd.uniform(-4, 4), rnd.uniform(-3, 4)))), m, seg=24)
            o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
            o.scale.z = 0.7
            o.visible_shadow = False


def haze(density):
    """Soft aerial perspective: a thin bluish-white volume in the world so far buildings fade like the reference."""
    w = bpy.context.scene.world
    nt = w.node_tree
    vs = nt.nodes.new("ShaderNodeVolumePrincipled")
    vs.inputs["Density"].default_value = density
    vs.inputs["Color"].default_value = (0.85, 0.9, 1.0, 1)
    nt.links.new(vs.outputs[0], nt.nodes["World Output"].inputs["Volume"])
    ee = bpy.context.scene.eevee
    ee.volumetric_start, ee.volumetric_end = 2.0, 400.0
    ee.volumetric_tile_size = "8"


def motes(S, F, n=60, seed=4, snow=False):
    """Ambience: slow drifting dust motes / snowflakes around the camera target (reference has snow + motes)."""
    cam = getattr(S, "camera", None)
    if cam is None:
        return
    rnd = random.Random(seed)
    m = kit.mat("mote", (1, 1, 1), emit=1.5 if not snow else 0.6, emit_color=(1, 0.97, 0.9))
    q = cam.matrix_world.to_quaternion()
    for k in range(n):
        dist = rnd.uniform(5, 16)                       # never right in front of the lens / a face
        p0 = cam.matrix_world.translation + q @ V((rnd.uniform(-0.5, 0.5) * dist, rnd.uniform(-0.7, 0.7) * dist, -dist))
        o = kit.sphere(rnd.uniform(0.018, 0.035) * (1.6 if snow else 1), tuple(p0), m, seg=6)
        o.visible_shadow = False
        fall = (rnd.uniform(1.5, 3.0) if snow else rnd.uniform(-0.3, 0.3)) * F / 30
        o.keyframe_insert("location", frame=1)
        o.location = p0 + V((rnd.uniform(-0.8, 0.8), rnd.uniform(-0.5, 0.5), -fall + (0 if snow else 0.4)))
        o.keyframe_insert("location", frame=max(F, 2))


def birds(S, F, n=4, seed=9):
    """A few small gulls gliding across the sky (reference ambience)."""
    cam = getattr(S, "camera", None)
    if cam is None:
        return
    rnd = random.Random(seed)
    m = kit.mat("gull", (0.95, 0.95, 0.95), 0.7)
    q = cam.matrix_world.to_quaternion()
    base = cam.matrix_world.translation + q @ V((0, 0, -60))
    right = q @ V((1, 0, 0))
    for k in range(n):
        p0 = base + right * rnd.uniform(-30, -10) + V((0, 0, rnd.uniform(14, 26)))
        root = kit.empty(tuple(p0), name="gull")
        for sd in (-1, 1):
            w = kit.box((1.6, 0.5, 0.08), (p0.x + sd * 0.75, p0.y, p0.z), m, 0.02)
            w.parent = root
            w.matrix_parent_inverse = root.matrix_world.inverted()
            w.rotation_euler = (0, R(-sd * 18), 0)
            w.visible_shadow = False
        root.keyframe_insert("location", frame=1)
        root.location = p0 + right * rnd.uniform(25, 40) + V((0, 0, rnd.uniform(-2, 2)))
        root.keyframe_insert("location", frame=max(F, 2))


def string_lights(x, y, w=16, z=9.2, n=22):
    """Warm fairy lights strung along the back wall (reference interiors)."""
    m = kit.mat("fairy", (1, 0.85, 0.55), emit=8, emit_color=(1, 0.78, 0.45))
    wire = kit.mat("fairywire", (0.2, 0.18, 0.15))
    for yw in (y + 7.4, y - 7.8):
      for k in range(n):
        t = k / (n - 1)
        bx = x - w / 2 + w * t
        sag = 0.7 * (1 - (2 * t - 1) ** 2)
        kit.sphere(0.09, (bx, yw, z - sag), m, seg=8).visible_shadow = False
        if k:
            kit.box((w / (n - 1), 0.02, 0.02), (bx - w / (n - 1) / 2, yw, z - sag + 0.03), wire, 0)


def styled(fn):
    """Reference look: soft pastel daylight everywhere outside, warm soft lamp light inside. No neon."""
    def run(k, F):
        S = fn(k, F)
        import looks
        chars = [c for c in S.chars.values() if not c.root.hide_render]
        hero = S.chars.get("Kai") if "Kai" in S.chars else (chars[0] if chars else None)
        if getattr(S, "interior", False):
            big = S.interior == "big"
            looks._render_common(0.1)
            bpy.context.scene.view_settings.look = "AgX - Base Contrast"
            looks._kill_suns(0.6 if big else 0.2, (1.0, 0.92, 0.82))
            looks._world((0.62, 0.58, 0.52), 0.6) if big else looks._world((0.2, 0.22, 0.3), 0.6)
            c0 = hero.root.location if hero else APT
            x, y = c0.x, c0.y
            looks._area("ikey", (x + 4, y + 5, 7.5), (x, y, 3), 1500, (1.0, 0.8, 0.6), 3)
            looks._area("ifill", (x - 6, y + 4, 6), (x, y, 3), 380, (0.85, 0.88, 1.0), 10)
            string_lights(x, y, z=6.8)
        else:
            soft_day()
            birds(S, F)
        motes(S, F)
        return S
    return run


# ---------------------------------------------------------------- anime camera grammar
# per shot: tilt = dutch roll (deg), low = drop the camera + look up (hero angle), snap = fast zoom-in at the cut,
# push = slow lens creep over the shot, lines = flickering anime focus lines around the frame edge
ANIME = {
    1: dict(snap=True, push=1.12),
    2: dict(tilt=-5, push=1.1),
    3: dict(tilt=5, snap=True),
    4: dict(tilt=-5, snap=True),
    5: dict(low=True, tilt=5, push=1.15),
    6: dict(low=True, snap=True, lines=True, push=1.18),
    7: dict(low=True, tilt=-5, lines=True, snap=True),
    8: dict(low=True, tilt=5, lines=True, snap=True),
    9: dict(low=True, tilt=-5, snap=True, push=1.1),
    10: dict(push=1.12),
    11: dict(tilt=5, push=1.1),
    12: dict(low=True, push=1.08),
    13: dict(tilt=-5, snap=True),
    14: dict(tilt=5, snap=True, lines=True),
    15: dict(tilt=-5, push=1.1),
    16: dict(tilt=5, push=1.2),
    17: dict(tilt=-5, snap=True),
    18: dict(low=True, tilt=-5, push=1.12),
    19: dict(low=True, tilt=5, snap=True, lines=True),
    20: dict(tilt=-5, push=1.1),
    21: dict(low=True, push=1.08),
    22: dict(push=1.08),
    23: dict(tilt=4, push=1.08),
    24: dict(push=1.06),
    25: dict(tilt=-5, snap=True),
    26: dict(low=True, tilt=5, snap=True, lines=True),
    27: dict(low=True, tilt=-5, snap=True, lines=True, push=1.15),
    28: dict(low=True, tilt=5, snap=True, lines=True, push=1.2),
}


def focus_lines(cam, F, n=60, seed=1):
    """Anime speed/focus lines: thin white wedges around the frame edge, parented to the camera, flickering."""
    import bmesh
    rnd = random.Random(seed)
    m = kit.mat("focusline", (1, 1, 1), emit=4.0, emit_color=(1, 1, 1))
    d = 1.2                                                     # distance in front of the lens
    half = d * 18.0 / cam.data.lens * 1.25                      # ~frame half-height at that distance (+margin)
    objs = []
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = half * rnd.uniform(0.62, 0.8)
        r1 = half * 1.6
        w = half * rnd.uniform(0.004, 0.012)
        ca, sa = math.cos(a), math.sin(a)
        px, py = -sa, ca
        me = bpy.data.meshes.new("fl")
        bm = bmesh.new()
        vs = [bm.verts.new((ca * r0, sa * r0, -d)), bm.verts.new((ca * r1 + px * w, sa * r1 + py * w, -d)),
              bm.verts.new((ca * r1 - px * w, sa * r1 - py * w, -d))]
        bm.faces.new(vs)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new("fl", me)
        bpy.context.scene.collection.objects.link(o)
        me.materials.append(m)
        o.parent = cam
        o.visible_shadow = False
        for f in range(1, F + 1, 2):                             # flicker on twos
            o.hide_render = rnd.random() < 0.45
            o.keyframe_insert("hide_render", frame=f)
        objs.append(o)
    return objs


def anime(n, S, F):
    a = ANIME.get(n)
    cam = getattr(S, "camera", None)
    if not a or not cam:
        return
    if a.get("low"):
        cam.delta_location = (0, 0, -1.2)
        cam.delta_rotation_euler = (R(7), 0, 0)
    if a.get("tilt"):
        r = cam.delta_rotation_euler
        cam.delta_rotation_euler = (r[0], r[1], R(a["tilt"]))
    L = cam.data.lens
    push = a.get("push", 1.05)
    if a.get("snap"):                                           # whip-in: wide for 3 frames, snap to framing
        cam.data.lens = L * 0.7
        cam.data.keyframe_insert("lens", frame=1)
        cam.data.lens = L
        cam.data.keyframe_insert("lens", frame=4)
    else:
        cam.data.lens = L
        cam.data.keyframe_insert("lens", frame=1)
    cam.data.lens = L * push
    cam.data.keyframe_insert("lens", frame=max(F, 5))
    if cam.data.animation_data and cam.data.animation_data.action:
        for fc in cam.data.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "QUAD"
                kp.easing = "EASE_OUT"
    # focus lines are added in the edit (tools/video.py "lines" override): in 3D the depth of field blurs them


def animed(n, fn):
    def run(k, F):
        S = fn(k, F)
        anime(n, S, F)
        return S
    return run


SHOTS = {i: styled(globals()[f"s{i:02d}"]) for i in range(1, 29)}
SHOTS[101] = t01
