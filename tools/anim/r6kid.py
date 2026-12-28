import os
"""R6Kid: our designed kids (hoodies, sneakers, sculpted hair, anime-eye faces) painted onto the REAL Roblox R6
base meshes traced from the Studio export (grey body: 2x2x1 torso, 1x2x1 limbs, the rounded Roblox head),
accessories removed. Same animation API as rbx2.Kid (pose / walk / wave / cheer / jump / set_face / blinks).
Limbs are rigid like R6 (they swing from the shoulder / hip). Faces -Y, feet at z=0.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import rbx2
from rbx2 import attach, piv, rbox, sph, cyl, _obj, srgb

SRC = rbx2.ROOT / "output" / "models" / "alpha-mark" / "assets.blend"
_BASE = {}


BLOCK = rbx2.ROOT / "output" / "models" / "r6block" / "r6block.obj"
BASE_SRC = os.environ.get("R6_BASE", "block" if BLOCK.exists() else "alpha")


def _base_block():
    """The user's clean R6 block rig (Studio .obj: Rig1-2 legs, Rig3-4 arms, Rig5 torso, Rig6 rounded head)."""
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=str(BLOCK), use_split_groups=True, forward_axis="NEGATIVE_Z", up_axis="Y")
    new = {o.name.split(".")[0]: o for o in set(bpy.data.objects) - before}
    names = {"leg": "Rig1", "arm": "Rig3", "torso": "Rig5", "head": "Rig6"}
    for k, n in names.items():
        ob = new[n]
        me = ob.data.copy()
        me.materials.clear()
        me.transform(ob.matrix_world)
        vs = [v.co for v in me.vertices]
        c = Vector([(max(v[i] for v in vs) + min(v[i] for v in vs)) / 2 for i in range(3)])
        me.transform(Matrix.Translation(-c))
        for p in me.polygons:
            p.use_smooth = True
        _BASE[k] = me
    for o in new.values():
        bpy.data.objects.remove(o)


def _base(kind):
    """Grey R6 base meshes, Z-up, centred on the origin (the block rig by default, else the alpha-mark export)."""
    if not _BASE and BASE_SRC == "block":
        _base_block()
    if not _BASE:
        names = {"leg": "Narrator1", "arm": "Narrator3", "torso": "Narrator5", "head": "Narrator6"}
        with bpy.data.libraries.load(str(SRC), link=False) as (s, d):
            d.objects = list(names.values())
        rot = Matrix.Rotation(math.radians(180), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
        for k, ob in zip(names, d.objects):
            me = ob.data.copy()
            me.materials.clear()
            me.transform(rot)
            vs = [v.co for v in me.vertices]
            c = Vector([(max(v[i] for v in vs) + min(v[i] for v in vs)) / 2 for i in range(3)])
            me.transform(Matrix.Translation(-c))
            for p in me.polygons:
                p.use_smooth = k == "head"
            _BASE[k] = me
            bpy.data.objects.remove(ob)
    return _BASE[kind]


def _part(kind, loc, m, parent, scale=1.0, name="p"):
    o = bpy.data.objects.new(name, _base(kind))
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.scale = (scale,) * 3
    if not o.data.materials:
        o.data.materials.append(m)
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = m
    if parent is not None:
        attach(o, parent)
    return o


def zones(name, bands, rough=0.75, bump=0.0, knit=None, knit_density=9.0):
    """Material painted in horizontal bands by the part's own height (Generated Z 0..1, bottom->top).
    bands = [(z_top, colour), ...] ascending; last band covers the rest."""
    key = (name, tuple(bands), knit)
    if key in rbx2._M:
        return rbx2._M[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.25
    except KeyError:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    el = ramp.color_ramp.elements
    el[0].position = 0.0
    el[0].color = (*srgb(bands[0][1]), 1)
    el[1].position = bands[0][0]
    el[1].color = (*srgb(bands[1][1] if len(bands) > 1 else bands[0][1]), 1)
    prev = bands[0][0]
    for i in range(1, len(bands) - 1):
        e = el.new(bands[i][0])
        e.color = (*srgb(bands[i + 1][1]), 1)
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if knit is not None:
        # chunky V-stitch knit (STYLE_GUIDE s6) only on the bands painted in the knit colour
        mask = nt.nodes.new("ShaderNodeValToRGB")
        mask.color_ramp.interpolation = "CONSTANT"
        me = mask.color_ramp.elements
        vals = [1.0 if tuple(c) == tuple(knit) else 0.0 for _, c in bands]
        me[0].position, me[0].color = 0.0, (vals[0],) * 3 + (1,)
        me[1].position = bands[0][0]
        me[1].color = ((vals[1] if len(vals) > 1 else vals[0]),) * 3 + (1,)
        for i in range(1, len(bands) - 1):
            e = me.new(bands[i][0])
            e.color = (vals[i + 1],) * 3 + (1,)
        nt.links.new(sep.outputs["Z"], mask.inputs["Fac"])
        h = knit_height(nt, knit_density)
        hm = nt.nodes.new("ShaderNodeMath"); hm.operation = "MULTIPLY"
        nt.links.new(h, hm.inputs[0]); nt.links.new(mask.outputs["Color"], hm.inputs[1])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.7
        bmp.inputs["Distance"].default_value = 0.05
        nt.links.new(hm.outputs[0], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
        # dark gaps: colour x (0.5 + 0.5 h) where knitted
        sh = nt.nodes.new("ShaderNodeMath"); sh.operation = "MULTIPLY_ADD"
        nt.links.new(hm.outputs[0], sh.inputs[0]); sh.inputs[1].default_value = 0.5
        mk = nt.nodes.new("ShaderNodeMath"); mk.operation = "MULTIPLY"
        nt.links.new(mask.outputs["Color"], mk.inputs[0]); mk.inputs[1].default_value = -0.5
        nt.links.new(mk.outputs[0], sh.inputs[2])
        one = nt.nodes.new("ShaderNodeMath"); one.operation = "ADD"
        nt.links.new(sh.outputs[0], one.inputs[0]); one.inputs[1].default_value = 1.0
        mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"
        nt.links.new(ramp.outputs["Color"], mul.inputs[0]); nt.links.new(one.outputs[0], mul.inputs[1])
        nt.links.new(mul.outputs[0], b.inputs["Base Color"])
        try:
            b.inputs["Sheen Weight"].default_value = 0.5
            b.inputs["Roughness"].default_value = 0.92
        except KeyError:
            pass
    elif bump:
        bm = rbx2._noise_bump(nt, 160, bump)
        nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    rbx2._M[key] = m
    return m


def knit_height(nt, dens):
    """The guide's knitHeight(u, v) as nodes over Object coords; returns a 0..1 height socket."""
    def M(op, a, b=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                nt.links.new(x, n.inputs[i])
        return n.outputs[0]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    u = M("FRACT", M("MULTIPLY", M("ADD", sp.outputs[0], sp.outputs[1]), dens))
    v = M("FRACT", M("MULTIPLY", sp.outputs[2], dens * 1.3))
    x = M("MULTIPLY", M("ABSOLUTE", M("SUBTRACT", u, 0.5)), 2.0)
    f = M("FRACT", M("ADD", v, M("MULTIPLY", x, 0.6)))
    t = M("SUBTRACT", M("MULTIPLY", f, 2.0), 1.0)
    across = M("SQRT", M("MAXIMUM", M("SUBTRACT", 1.0, M("MULTIPLY", t, t)), 0.0))
    t2 = M("SUBTRACT", M("MULTIPLY", x, 2.0), 1.0)
    along = M("POWER", M("MAXIMUM", M("SUBTRACT", 1.0, M("MULTIPLY", t2, t2)), 0.0), 0.35)
    return M("MULTIPLY", across, along)


def _tri(m, loc, w, h, d, roll=180.0, yaw=0.0):
    """Flat triangular prism (a bang/tuft): base w wide on top, point h below, d thick. roll 180 = point down."""
    import bmesh
    me = bpy.data.meshes.new("tri")
    bm = bmesh.new()
    pts = [(-w / 2, 0, 0), (w / 2, 0, 0), (0, 0, -h)]
    vs = [bm.verts.new((x, y - d / 2, z)) for x, y, z in pts] + [bm.verts.new((x, y + d / 2, z)) for x, y, z in pts]
    bm.faces.new(vs[:3][::-1]); bm.faces.new(vs[3:])
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new((vs[i], vs[j], vs[j + 3], vs[i + 3]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("tri", me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (math.radians(-12), math.radians(roll - 180), math.radians(yaw))
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.03; bv.segments = 2
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="bv")
    me.materials.append(m)
    return o


def grooved(hm):
    """Hair material copy with deep flowing comb grooves (wave bump along the swept direction) + satin gloss."""
    m = hm.copy()
    m.name = hm.name + "_groove"
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.42
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = "DIAGONAL"
    wv.inputs["Scale"].default_value = 1.1
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 2.0
    wv.inputs["Detail Scale"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.55
    bp.inputs["Distance"].default_value = 0.06
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def knit_mat(name, color, dens=9.0):
    return zones(name, [(1.0, color)], 0.92, 0, knit=color, knit_density=dens)


class R6Kid(rbx2.Kid):
    def __init__(self, name, loc=(0, 0, 0), yaw=0.0, skin=(1.0, 0.86, 0.72), hair=(0.95, 0.72, 0.3),
                 top=(0.98, 0.55, 0.15), pants=(0.2, 0.3, 0.6), shoes=(0.95, 0.95, 0.95), sole=(0.25, 0.25, 0.28),
                 hair_style="spiky", top_kind="hoodie", iris="green", head_scale=1.0, accent=(1, 1, 1),
                 exprs=("neutral", "smile", "happy", "laugh", "shocked", "sad", "blink"), seed=0, scale=1.0,
                 tie=None, streak=None, big_hair=False, neon=None,
                 knit=False, scarf=None, coat=None, coat_trim=None):
        self.name = name
        self.iris = iris
        self.rng = random.Random(seed)
        dark = tuple(c * 0.78 for c in top)
        sk = rbx2.mat("skin6", skin, kind="skin")
        hm = rbx2.mat("hair6", hair, kind="hair")
        acc = rbx2.mat("acc6", accent, 0.6)
        self.root = piv((0, 0, 0), name=f"{name}_root")
        R = self.root
        self.hips = piv((0, 0, 2.0), R, f"{name}_hips")
        self.chest = piv((0, 0, 2.0), self.hips, f"{name}_chest")
        C = self.chest
        # torso (shirt with a darker hem band)
        kt = top if knit else None
        tor = zones(f"{name}_tor", [(0.1, dark), (1.0, top)], 0.85, 0.25, knit=kt)
        _part("torso", (0, 0, 3.0), tor, C, name=f"{name}_torso")
        if top_kind == "hoodie":
            bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.2, location=(0, 0.22, 4.0))
            hood = bpy.context.object
            hood.scale = (1.15, 0.85, 0.7)
            _obj(hood, rbx2.mat("hood6", top, 0.85, kind="cloth"), None)
            attach(hood, C)
            rbox((1.2, 0.1, 0.6), (0, -0.52, 2.6), rbx2.mat("pock6", dark, 0.85, kind="cloth"), C, 0.06)
            for sx in (-0.28, 0.28):
                cyl(0.035, 0.7, (sx, -0.53, 3.5), acc, C)
                sph(0.06, (sx, -0.55, 3.12), acc, C)
        elif top_kind == "suit":
            rbox((0.55, 0.06, 1.5), (0, -0.51, 3.2), rbx2.mat("shirtw", (0.97, 0.97, 0.97), 0.6), C, 0.02)
            if tie:
                rbox((0.42, 0.08, 0.22), (0, -0.54, 3.85), rbx2.mat("tie6", tie, 0.5), C, 0.04)
        # arms: sleeve, cuff, skin hand (painted bands on the R6 arm), rigid like R6
        sleeve = top if top_kind != "tee" else skin
        if coat is not None:
            sleeve = coat
        arm = zones(f"{name}_arm", [(0.2, skin), (0.27, dark if coat is None else tuple(c * 0.8 for c in coat)),
                                    (1.0, sleeve)] if top_kind != "tee" else [(0.6, skin), (1.0, top)], 0.8, 0.2,
                    knit=(sleeve if knit and coat is None else None))
        self.arm = {}
        for side, sx in (("L", -1.5), ("R", 1.5)):
            sh = piv((sx, 0, 3.6), C, f"{name}_sh{side}")
            _part("arm", (sx, 0, 3.0), arm, sh, name=f"{name}_arm{side}")
            el = piv((sx, 0, 2.9), sh, f"{name}_el{side}")
            hand = piv((sx, 0, 2.1), el, f"{name}_hand{side}")
            self.arm[side] = (sh, el, hand)
        # legs: pants, sock, sneaker + sole (painted bands)
        leg = zones(f"{name}_leg", [(0.04, sole), (0.16, shoes), (0.2, (0.97, 0.97, 0.97)), (1.0, pants)], 0.8, 0.15)
        self.leg = {}
        for side, sx in (("L", -0.5), ("R", 0.5)):
            hp = piv((sx, 0, 2.0), self.hips, f"{name}_hip{side}")
            _part("leg", (sx, 0, 1.0), leg, hp, name=f"{name}_leg{side}")
            kn = piv((sx, 0, 1.0), hp, f"{name}_kn{side}")
            ft = piv((sx, 0, 0.2), kn, f"{name}_ft{side}")
            self.leg[side] = (hp, kn, ft)
        # Roblox head (traced mesh), scaled up like the designs, anime-eye face decals
        self.neck = piv((0, 0, 4.0), C, f"{name}_neck")
        N = self.neck
        hs = 1.5                       # head + face + hair are built at 1.5, then the neck scales them to head_scale
        hz = 4.0 + 0.6 * hs - 0.04
        _part("head", (0, 0, hz), sk, N, hs, name=f"{name}_head")
        self.faces = {}
        for e in exprs:
            bpy.ops.mesh.primitive_plane_add(size=1.25 * hs / 1.5 * 1.42, location=(0, -0.6 * hs - 0.012, hz - 0.1),
                                             rotation=(math.pi / 2, 0, 0))
            fp = bpy.context.object
            fp.name = f"{name}_face_{e}"
            fp.data.materials.append(rbx2.face_mat(iris, e))
            attach(fp, N)
            self.faces[e] = fp
        # sculpted hair from the designs, shifted to sit on this head
        if big_hair:
            # the designs' big sculpted anime hair (rbx2), fitted onto the Roblox head
            self._hair(N, hm, hair_style)
            self.hair.location.z += (hz + 0.6 * hs) - 5.62
            self.hair.scale = (1.06, 1.06, 1.12)
        else:
            self._hair6(N, hm, hair_style, hz + 0.6 * hs, -0.6 * hs)
        if neon is not None:
            self._neon(neon)
        if scarf is not None:
            # chunky knit scarf: thick ring hiding the neck + a hanging tail with a yarn ball
            km = knit_mat(f"{name}_scarf", scarf, 7.0)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.6, minor_radius=0.17, location=(0, 0, 3.97))
            ring = bpy.context.object
            ring.scale = (1.3, 0.95, 0.8)
            _obj(ring, km, None)
            attach(ring, C)
            rbox((0.36, 0.18, 1.0), (0.42, -0.6, 3.5), km, C, 0.08)
            sph(0.15, (0.42, -0.63, 2.95), km, C)
        if coat is not None:
            # long open coat: back + two front panels showing the shirt, high collar, tails to the knees
            cm = rbx2.mat(f"{name}_coat", coat, 0.75, kind="cloth")
            tm = rbx2.mat(f"{name}_ctrim", coat_trim or tuple(c * 0.6 for c in coat), 0.6)
            rbox((2.12, 0.14, 2.1), (0, 0.55, 3.0), cm, C, 0.05)
            for sx in (-0.72, 0.72):
                rbox((0.62, 0.12, 2.1), (sx, -0.56, 3.0), cm, C, 0.04)
                rbox((0.07, 0.13, 2.1), (sx - 0.31 * (1 if sx > 0 else -1), -0.57, 3.0), tm, C, 0.02)
            for sx in (-0.75, 0.75):
                rbox((0.5, 0.9, 0.3), (sx, 0.05, 4.1), cm, C, 0.1)
            self.tails = []
            for side, sx in (("L", -0.55), ("R", 0.55)):
                tp = piv((sx, 0.0, 2.05), self.hips, f"{name}_tail{side}")
                rbox((1.0, 0.1, 1.5), (sx, 0.58, 1.3), cm, tp, 0.04)
                rbox((0.5, 0.1, 1.5), (sx * 1.7, -0.5, 1.3), cm, tp, 0.04)
                self.tails.append(tp)
        k = head_scale / 1.5             # 1.0 = true R6 proportions (1.2-stud head on the 2-stud torso)
        self.neck.scale = (k, k, k)
        self.expr = None
        self.set_face(1, exprs[0])
        self.root.location = loc
        self.root.rotation_euler.z = yaw
        self.root.scale = (scale,) * 3

    def _hair6(self, N, hm, style, HT, FY):
        """Hair fitted to the Roblox head: HT = head top z, FY = face front y."""
        r = self.rng
        P = [sph(1.0, (0, 0.06, HT - 0.26), hm, None, scale=(0.97, 0.95, 0.48))]
        if style == "spiky":
            for i in range(24):
                a = r.uniform(0, 2 * math.pi)
                el = r.uniform(0.2, 1.0)
                d = Vector((math.cos(a) * (1 - el * 0.55), math.sin(a) * (1 - el * 0.55) + 0.15, 0.25 + el * 0.8))
                d.normalize()
                base = Vector((0, 0.06, HT - 0.26)) + Vector((d.x * 0.85, d.y * 0.8, d.z * 0.4))
                ln = r.uniform(0.75, 1.15)
                bpy.ops.mesh.primitive_cone_add(radius1=r.uniform(0.26, 0.34), radius2=0.0, depth=ln, vertices=8,
                                                location=base + d * ln * 0.42)
                c = bpy.context.object
                c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
                P.append(c)
            for i in range(7):
                x = -0.72 + i * 0.24
                bpy.ops.mesh.primitive_cone_add(radius1=0.24, radius2=0.0, depth=0.6, vertices=8,
                                                location=(x, FY + 0.12, HT - 0.32))
                c = bpy.context.object
                c.rotation_euler = (math.radians(r.uniform(148, 160)), math.radians(r.uniform(-14, 14)), 0)
                P.append(c)
        elif style in ("bowl", "long"):
            P.append(sph(1.03, (0, 0.05, HT - 0.32), hm, None, scale=(0.99, 0.97, 0.56)))
            P.append(rbox((1.86, 0.3, 0.34), (0, FY + 0.1, HT - 0.42), hm, None, 0.15))
            for sx in (-1, 1):
                P.append(rbox((0.28, 1.2, 0.9), (sx * 0.86, 0.1, HT - 0.75), hm, None, 0.12))
            if style == "long":
                P.append(rbox((1.95, 0.6, 1.9), (0, 0.6, HT - 1.3), hm, None, 0.28))
        elif style in ("pomp", "swept"):
            # one sculpted mass: big quiff swept up and back over the forehead, full back, side tufts
            P.append(sph(1.04, (0, 0.12, HT - 0.3), hm, None, scale=(1.0, 1.0, 0.6)))
            P.append(sph(0.95, (0, -0.3 if style == "pomp" else -0.2, HT + 0.18), hm, None, scale=(1.02, 0.8, 0.55)))
            P.append(sph(0.8, (0.18, -0.62, HT + 0.05), hm, None, scale=(1.1, 0.55, 0.5)))
            P.append(sph(0.9, (0, 0.55, HT - 0.55), hm, None, scale=(1.05, 0.7, 0.9)))
            for sx in (-1, 1):
                P.append(sph(0.5, (sx * 0.95, 0.15, HT - 0.62), hm, None, scale=(0.45, 0.9, 0.85)))
                bpy.ops.mesh.primitive_cone_add(radius1=0.26, radius2=0.0, depth=0.75, vertices=10,
                                                location=(sx * 1.0, 0.45, HT - 0.95))
                c = bpy.context.object
                c.rotation_euler = (math.radians(200), math.radians(sx * 25), 0)
                P.append(c)
            # one swoop strand falling over the forehead
            bpy.ops.mesh.primitive_cone_add(radius1=0.28, radius2=0.0, depth=0.9, vertices=10,
                                            location=(-0.35, FY + 0.05, HT - 0.35))
            c = bpy.context.object
            c.rotation_euler = (math.radians(160), math.radians(-30), 0)
            P.append(c)
            hm = grooved(hm)
        elif style in ("cap", "cap_side", "cap_long", "cap_spiky"):
            # clean Roblox-style hair from basic shapes: a smooth cap hugging the skull + flat triangle bangs
            bpy.data.objects.remove(P[0])
            P[0] = rbox((1.96, 1.96, 0.62), (0, 0.02, HT - 0.18), hm, None, 0.28)          # cap over the block head
            P.append(rbox((1.98, 1.4, 1.0), (0, 0.32, HT - 0.7), hm, None, 0.22))         # back + sides
            P.append(sph(0.98, (0, 0.08, HT - 0.05), hm, None, scale=(1.0, 0.98, 0.32)))    # soft dome for volume
            for i, (x, yw) in enumerate(((-0.45, -25), (0.1, 5), (0.55, 30))):             # crown tufts swept back
                t = _tri(hm, (x, 0.55, HT + 0.12), 0.5, 0.55, 0.22, 180, yw)
                t.rotation_euler = (math.radians(-115), 0, math.radians(yw))
                P.append(t)
            for sx in (-1, 1):                                                           # sideburn wedges
                P.append(_tri(hm, (sx * 0.93, FY + 0.35, HT - 0.75), 0.3, 0.45, 0.3, 180, 0))
            n = 6
            lean = {"cap": 0, "cap_side": 22, "cap_long": 0, "cap_spiky": 0}[style]
            for i in range(n):
                x = -0.78 + i * (1.56 / (n - 1))
                ln = 0.38 + 0.12 * (1 - abs(x) / 0.8) if style != "cap_long" else 0.6
                if style == "cap_side":
                    ln = 0.3 + 0.3 * (i / (n - 1))
                if style == "cap_spiky":       # long bangs from the cap's top edge hide its flat front
                    P.append(_tri(hm, (x, FY + 0.06, HT + 0.02), 0.44, ln + 0.5, 0.16, 180, r.uniform(-6, 6)))
                    continue
                P.append(_tri(hm, (x, FY + 0.05, HT - 0.42), 0.38, ln, 0.14, 180 + lean, r.uniform(-3, 3)))
            if style == "cap_spiky":
                # flat triangle spikes fanning up and back from the cap (clean anime spikes, not cones)
                for i in range(9):
                    a = -70 + i * (140 / 8)
                    ra = math.radians(a)
                    x, y = math.sin(ra) * 0.75, 0.1 + (1 - math.cos(ra)) * 0.25
                    ln = 1.45 - abs(a) / 140 * 0.5 + r.uniform(-0.12, 0.12)
                    t = _tri(hm, (x, y + 0.2, HT - 0.1), 0.62, ln, 0.3, 0, 0)
                    t.rotation_euler = (math.radians(196 + r.uniform(-8, 8)), math.radians(a * 0.85), math.radians(a * 0.3))
                    P.append(t)
                for i in range(5):
                    a = -60 + i * 30
                    t = _tri(hm, (math.sin(math.radians(a)) * 0.6, 0.85, HT - 0.25), 0.6, 1.1, 0.3, 0, 0)
                    t.rotation_euler = (math.radians(232), math.radians(a * 0.6), 0)
                    P.append(t)
            if style == "cap_long":
                P.append(rbox((1.95, 0.5, 1.5), (0, 0.65, HT - 1.35), hm, None, 0.2))
        elif style == "curly":
            for i in range(30):
                a = r.uniform(0, 2 * math.pi)
                z = r.uniform(HT - 0.6, HT + 0.15)
                rr = 0.95 * math.sqrt(max(0.15, 1 - ((z - HT + 0.3) / 0.75) ** 2))
                y = math.sin(a) * rr
                if y < -0.6 and z < HT - 0.25:
                    continue
                P.append(sph(r.uniform(0.25, 0.34), (math.cos(a) * rr, y + 0.06, z), hm))
        for p in P:
            p.data.materials.clear()
            p.data.materials.append(hm)
            for poly in p.data.polygons:
                poly.use_smooth = True
        bpy.ops.object.select_all(action="DESELECT")
        for p in P:
            p.select_set(True)
        bpy.context.view_layer.objects.active = P[0]
        bpy.ops.object.join()
        h = bpy.context.object
        h.name = f"{self.name}_hair"
        attach(h, N)
        self.hair = h

    def walk(self, f0, f1, start, end, cadence=14, swing=40, arm_swing=42, run=False):
        """Lively R6 walk: big limb swings, a hop in each step, slight sway."""
        super().walk(f0, f1, start, end, cadence, swing, arm_swing, run)
        if run:
            cadence = 10
        half = cadence // 2
        bob = 0.32 if run else 0.18
        f = f0
        while f <= f1:
            self.hips.location = (0, 0, 2.0)
            self.hips.keyframe_insert("location", frame=f)
            if f + half // 2 <= f1:
                self.hips.location = (0, 0, 2.0 + bob)
                self.hips.keyframe_insert("location", frame=f + half // 2)
            f += half
        self.hips.location = (0, 0, 2.0)
        self.hips.keyframe_insert("location", frame=f1)
