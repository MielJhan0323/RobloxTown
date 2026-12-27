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


def _base(kind):
    """Grey R6 base meshes from the Studio export, Z-up, centred on the origin."""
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


def zones(name, bands, rough=0.75, bump=0.0):
    """Material painted in horizontal bands by the part's own height (Generated Z 0..1, bottom->top).
    bands = [(z_top, colour), ...] ascending; last band covers the rest."""
    key = (name, tuple(bands))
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
    if bump:
        bm = rbx2._noise_bump(nt, 160, bump)
        nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    rbx2._M[key] = m
    return m


class R6Kid(rbx2.Kid):
    def __init__(self, name, loc=(0, 0, 0), yaw=0.0, skin=(1.0, 0.86, 0.72), hair=(0.95, 0.72, 0.3),
                 top=(0.98, 0.55, 0.15), pants=(0.2, 0.3, 0.6), shoes=(0.95, 0.95, 0.95), sole=(0.25, 0.25, 0.28),
                 hair_style="spiky", top_kind="hoodie", iris="green", head_scale=1.5, accent=(1, 1, 1),
                 exprs=("neutral", "smile", "happy", "laugh", "shocked", "sad", "blink"), seed=0, scale=1.0,
                 tie=None, streak=None):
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
        tor = zones(f"{name}_tor", [(0.1, dark), (1.0, top)], 0.85, 0.25)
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
        arm = zones(f"{name}_arm", [(0.2, skin), (0.27, dark), (1.0, sleeve)] if top_kind != "tee"
                    else [(0.6, skin), (1.0, top)], 0.8, 0.2)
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
        hs = head_scale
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
        self._hair6(N, hm, hair_style, hz + 0.6 * hs, -0.6 * hs)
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
            if not p.data.materials:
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
