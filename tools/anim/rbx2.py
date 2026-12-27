"""rbx2: Roblox-style blocky kids rebuilt for real animation (reference Shorts look).

Classic block proportions (head, torso, 2 arms, 2 legs) but every limb is split at the elbow / knee
so it can bend, with fist hands, sculpted spiky hair, cloth clothes (hoodie with hood, drawstrings,
pocket, ribbed cuffs; jeans; sneakers) and big painted anime-eye face decals.

Units: studs-ish. Character stands at root (feet on z=0), faces -Y. Height ~5.6.
"""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
FACES = ROOT / "output" / "models" / "rbx2" / "faces"
_M = {}


# ------------------------------------------------------------------ materials
def _noise_bump(nt, scale, strength, distance=0.02):
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    tex.inputs["Detail"].default_value = 6
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
    return bump


def srgb(c):
    """Palette colours are written as sRGB (like a colour picker); Blender wants linear."""
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def mat(name, color, rough=0.6, kind="plain", sheen=0.0, spec=0.3):
    """kind: plain | cloth (soft fabric bump) | denim (twill) | hair (glossy clay) | skin | rubber"""
    key = (name, tuple(round(c, 3) for c in color), kind)
    if key in _M:
        return _M[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(color), 1)
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = spec
    except KeyError:
        pass
    if kind == "cloth":
        bump = _noise_bump(nt, 180, 0.35)
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        try:
            b.inputs["Sheen Weight"].default_value = 0.6
            b.inputs["Sheen Roughness"].default_value = 0.4
        except KeyError:
            pass
    elif kind == "denim":
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.inputs["Scale"].default_value = 60
        wave.bands_direction = "DIAGONAL"
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.25
        nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    elif kind == "hair":
        b.inputs["Roughness"].default_value = 0.4
    elif kind == "skin":
        b.inputs["Roughness"].default_value = 0.5
        try:
            b.inputs["Subsurface Weight"].default_value = 0.05
        except KeyError:
            pass
    _M[key] = m
    return m


def face_mat(iris, expr):
    key = ("face", iris, expr)
    if key in _M:
        return _M[key]
    m = bpy.data.materials.new(f"face_{iris}_{expr}")
    m.use_nodes = True
    m.blend_method = "HASHED"
    m.shadow_method = "NONE"
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(str(FACES / iris / f"{expr}.png"), check_existing=True)
    im.extension = "CLIP"
    nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(im.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.35
    _M[key] = m
    return m


# ------------------------------------------------------------------ mesh helpers
def _wpos(o):
    """World position of an (unrotated, unscaled) build-time hierarchy: sum of locations."""
    p = Vector((0, 0, 0))
    while o is not None:
        p += Vector(o.location)
        o = o.parent
    return p


def attach(o, parent):
    """Parent o to parent keeping its current (world) build position. Assumes nothing is rotated yet."""
    w = Vector(o.location)
    o.parent = parent
    o.matrix_parent_inverse.identity()
    o.location = w - _wpos(parent)
    return o


def _obj(o, m, parent, bevel=0.0, seg=3, smooth=True):
    if m is not None:
        o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bev", "BEVEL")
        bv.width = bevel
        bv.segments = seg
        bv.limit_method = "NONE"
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if parent is not None:
        o.parent = parent
    return o


def rbox(size, loc, m, parent=None, bevel=0.12, seg=4, name="b"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = loc
    _obj(o, m, None, bevel, seg)
    if parent is not None:
        attach(o, parent)
    return o


def piv(loc, parent=None, name="p"):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.empty_display_size = 0.2
    o.location = loc
    if parent is not None:
        attach(o, parent)
    return o


def cyl(r, h, loc, m, parent=None, rot=(0, 0, 0), verts=16, name="c"):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    o.name = name
    _obj(o, m, None)
    if parent is not None:
        attach(o, parent)
    return o


def sph(r, loc, m, parent=None, scale=(1, 1, 1), name="s"):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=20, ring_count=12)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    _obj(o, m, None)
    if parent is not None:
        attach(o, parent)
    return o


# ------------------------------------------------------------------ palettes
SKINS = [(0.96, 0.78, 0.62), (0.92, 0.70, 0.52), (0.78, 0.53, 0.36), (0.55, 0.36, 0.24), (0.98, 0.84, 0.72)]
HAIRS = [(0.85, 0.55, 0.15), (0.12, 0.10, 0.10), (0.45, 0.25, 0.12), (0.95, 0.85, 0.55), (0.75, 0.30, 0.12),
         (0.92, 0.92, 0.95)]
TOPS = [(0.22, 0.62, 0.25), (0.95, 0.45, 0.12), (0.20, 0.40, 0.85), (0.85, 0.25, 0.35), (0.95, 0.80, 0.25),
        (0.55, 0.35, 0.80), (0.20, 0.70, 0.75), (0.92, 0.92, 0.92)]
PANTS = [(0.18, 0.22, 0.32), (0.25, 0.35, 0.55), (0.30, 0.24, 0.18), (0.15, 0.15, 0.17), (0.55, 0.50, 0.40)]
SHOES = [(0.95, 0.55, 0.35), (0.30, 0.75, 0.85), (0.95, 0.95, 0.95), (0.85, 0.25, 0.25), (0.25, 0.25, 0.30)]


def random_look(seed):
    r = random.Random(seed)
    return dict(skin=r.choice(SKINS), hair=r.choice(HAIRS), top=r.choice(TOPS), pants=r.choice(PANTS),
                shoes=r.choice(SHOES), hair_style=r.choice(["spiky", "spiky", "bowl", "long", "curly"]),
                top_kind=r.choice(["hoodie", "hoodie", "tee", "jacket"]), iris=r.choice(list(
                    ["green", "blue", "brown", "amber", "violet"])), seed=seed)


# ------------------------------------------------------------------ character
class Kid:
    """Dimensions (R6-like): head 1.35, torso 2.0w x 2.0h x 1.0d, arms/legs 1.0 x 2.0 split in two."""

    def __init__(self, name, loc=(0, 0, 0), yaw=0.0, skin=SKINS[0], hair=HAIRS[0], top=TOPS[0],
                 pants=PANTS[0], shoes=SHOES[0], hair_style="spiky", top_kind="hoodie", iris="green",
                 exprs=("neutral", "happy", "laugh", "shocked", "sad", "smile", "blink"), seed=0,
                 scale=1.0, accent=(1, 1, 1), neon=None, streak=None):
        self.name = name
        self.iris = iris
        self.rng = random.Random(seed)
        sk = mat("skin", skin, kind="skin")
        tm = mat("top", top, rough=0.85, kind="cloth")
        tdark = mat("topd", tuple(c * 0.72 for c in top), rough=0.9, kind="cloth")
        pm = mat("pants", pants, rough=0.8, kind="denim")
        pd = mat("pantsd", tuple(c * 0.75 for c in pants), rough=0.85, kind="denim")
        shm = mat("shoe", shoes, rough=0.55)
        sole = mat("sole", (0.97, 0.97, 0.97), rough=0.5)
        acc = mat("acc", accent, rough=0.6)
        hm = mat("hair", hair, kind="hair")

        self.root = piv((0, 0, 0), name=f"{name}_root")   # built at the origin, moved at the end
        R = self.root
        # hips + torso
        self.hips = piv((0, 0, 2.0), R, f"{name}_hips")
        self.chest = piv((0, 0, 2.0), self.hips, f"{name}_chest")    # rotates for lean / twist
        C = self.chest
        rbox((2.0, 1.02, 2.0), (0, 0, 3.0), tm, C, 0.16, name=f"{name}_torso")
        if top_kind in ("hoodie", "jacket"):
            rbox((2.06, 1.08, 0.26), (0, 0, 2.13), tdark, C, 0.08, name=f"{name}_hem")
        if top_kind == "hoodie":
            # hood rolled behind the neck, kangaroo pocket, drawstrings
            bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.2, location=(0, 0.25, 4.0))
            hood = bpy.context.object
            hood.scale = (1.15, 0.85, 0.7)
            _obj(hood, tm, None)
            attach(hood, C)
            rbox((1.25, 0.12, 0.62), (0, -0.53, 2.62), tdark, C, 0.06, name=f"{name}_pocket")
            for sx in (-0.28, 0.28):
                cyl(0.035, 0.75, (sx, -0.54, 3.5), acc, C, name=f"{name}_string")
                sph(0.06, (sx, -0.56, 3.1), acc, C)
        elif top_kind == "jacket":
            rbox((0.08, 0.05, 1.8), (0, -0.53, 3.0), mat("zip", (0.8, 0.8, 0.82), 0.3), C, 0.02)
            for sx in (-0.45, 0.45):
                rbox((0.5, 0.1, 0.4), (sx, -0.52, 2.55), tdark, C, 0.05)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.6, minor_radius=0.16, location=(0, 0.0, 4.02))
            col = bpy.context.object; col.scale = (1.2, 0.95, 0.6); _obj(col, tdark, None)
            attach(col, C)
        else:  # tee: collar ring + a front print stripe
            bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.07, location=(0, -0.05, 4.0))
            col = bpy.context.object; col.scale = (1.1, 0.95, 0.5); _obj(col, tdark, None)
            attach(col, C)
            rbox((1.5, 0.06, 0.22), (0, -0.52, 3.2), acc, C, 0.04)

        # head
        self.neck = piv((0, 0, 4.0), C, f"{name}_neck")
        N = self.neck
        rbox((1.8, 1.62, 1.62), (0, 0, 4.84), sk, N, 0.42, seg=5, name=f"{name}_head")
        self.faces = {}
        for e in exprs:
            bpy.ops.mesh.primitive_plane_add(size=1.55, location=(0, -0.815, 4.74), rotation=(math.pi / 2, 0, 0))
            fp = bpy.context.object
            fp.name = f"{name}_face_{e}"
            fp.data.materials.append(face_mat(iris, e))
            attach(fp, N)
            self.faces[e] = fp
        self._hair(N, hm, hair_style)

        # arms: shoulder -> upper sleeve -> elbow -> forearm sleeve + cuff -> fist
        self.arm = {}
        for side, sx in (("L", -1.5), ("R", 1.5)):
            sh = piv((sx, 0, 3.85), C, f"{name}_sh{side}")
            rbox((0.98, 1.0, 1.05), (sx, 0, 3.4), tm, sh, 0.16, name=f"{name}_upper{side}")
            el = piv((sx, 0, 2.95), sh, f"{name}_el{side}")
            rbox((0.96, 0.98, 0.85), (sx, 0, 2.5), tm, el, 0.15, name=f"{name}_fore{side}")
            rbox((0.99, 1.01, 0.18), (sx, 0, 2.12), tdark, el, 0.06, name=f"{name}_cuff{side}")
            hand = piv((sx, 0, 2.02), el, f"{name}_hand{side}")
            rbox((0.86, 0.9, 0.7), (sx, 0, 1.7), sk, hand, 0.22, name=f"{name}_fist{side}")
            rbox((0.3, 0.3, 0.42), (sx + (0.3 if sx < 0 else -0.3), -0.4, 1.86), sk, hand, 0.1)
            self.arm[side] = (sh, el, hand)
        # legs: hip -> thigh -> knee -> shin -> sneaker
        self.leg = {}
        for side, sx in (("L", -0.5), ("R", 0.5)):
            hp = piv((sx, 0, 2.0), self.hips, f"{name}_hip{side}")
            rbox((0.98, 1.0, 1.05), (sx, 0, 1.5), pm, hp, 0.12, name=f"{name}_thigh{side}")
            kn = piv((sx, 0, 1.0), hp, f"{name}_kn{side}")
            rbox((0.96, 0.98, 0.72), (sx, 0, 0.62), pm, kn, 0.12, name=f"{name}_shin{side}")
            rbox((0.99, 1.0, 0.12), (sx, 0, 0.3), pd, kn, 0.04)
            ft = piv((sx, 0, 0.25), kn, f"{name}_ft{side}")
            rbox((1.0, 1.25, 0.12), (sx, -0.1, 0.06), sole, ft, 0.05, name=f"{name}_sole{side}")
            rbox((0.94, 1.12, 0.3), (sx, -0.08, 0.26), shm, ft, 0.12, name=f"{name}_shoe{side}")
            rbox((0.6, 0.06, 0.06), (sx, -0.62, 0.24), sole, ft, 0.02)
            self.leg[side] = (hp, kn, ft)
        if neon is not None:
            self._neon(neon)
        if streak is not None:   # coloured streak through the fringe (anime hero hair)
            sm = mat("streak", streak, kind="hair")
            for i in range(3):
                bpy.ops.mesh.primitive_cone_add(radius1=0.22, radius2=0.0, depth=0.75, vertices=8,
                                                location=(0.3 + i * 0.2, -0.7, 5.42))
                c = bpy.context.object
                c.rotation_euler = (math.radians(155), math.radians(-20 + i * 6), 0)
                _obj(c, sm, None)
                attach(c, N)
        self.expr = None
        self.set_face(1, "neutral")
        self.root.location = loc
        self.root.rotation_euler.z = yaw
        self.root.scale = (scale,) * 3

    # ---------------------------------------------------------- neon trim (power look)
    def _neon(self, color):
        g = bpy.data.materials.new("neon")
        g.use_nodes = True
        b = g.node_tree.nodes["Principled BSDF"]
        lc = srgb(color)
        b.inputs["Base Color"].default_value = (*lc, 1)
        b.inputs["Emission Color"].default_value = (*lc, 1)
        b.inputs["Emission Strength"].default_value = 6.0
        C = self.chest
        for sx in (-0.45, 0.45):
            rbox((0.07, 0.04, 1.7), (sx, -0.525, 3.0), g, C, 0.02)
        rbox((2.02, 0.04, 0.06), (0, -0.53, 2.3), g, C, 0.02)
        for side, sx in (("L", -1.5), ("R", 1.5)):
            sh, el, _ = self.arm[side]
            rbox((0.06, 1.02, 0.06), (sx + (0.49 if sx < 0 else -0.49) * -1, 0, 3.3), g, sh, 0.02)
            rbox((1.0, 1.03, 0.05), (sx, 0, 2.25), g, el, 0.02)
            hp, kn, _ = self.leg[side if side == "L" else "R"]
        for side, sx in (("L", -0.5), ("R", 0.5)):
            hp, kn, _ = self.leg[side]
            rbox((0.06, 0.04, 0.9), (sx + (-0.49 if sx < 0 else 0.49), -0.5, 1.5), g, hp, 0.02)
            rbox((1.0, 1.02, 0.06), (sx, 0, 0.45), g, kn, 0.02)

    # ---------------------------------------------------------- hair
    def _hair(self, N, hm, style):
        r = self.rng
        parts = []
        cap = sph(1.03, (0, 0.04, 5.42), hm, None, scale=(0.95, 0.9, 0.52))
        parts.append(cap)
        if style == "spiky":
            n = 26
            for i in range(n):
                a = r.uniform(0, 2 * math.pi)
                el = r.uniform(0.15, 1.0)
                d = Vector((math.cos(a) * (1 - el * 0.6), math.sin(a) * (1 - el * 0.6), 0.35 + el))
                d.normalize()
                base = Vector((0, 0.04, 5.42)) + Vector((d.x * 0.88, d.y * 0.76, d.z * 0.42))
                ln = r.uniform(0.65, 1.15)
                bpy.ops.mesh.primitive_cone_add(radius1=r.uniform(0.27, 0.38), radius2=0.0, depth=ln,
                                                vertices=8, location=base + d * ln * 0.45)
                c = bpy.context.object
                c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
                parts.append(c)
            for i in range(7):   # fringe falling over the forehead
                x = -0.7 + i * 0.23
                bpy.ops.mesh.primitive_cone_add(radius1=0.25, radius2=0.0, depth=0.72, vertices=8,
                                                location=(x, -0.68, 5.5))
                c = bpy.context.object
                c.rotation_euler = (math.radians(r.uniform(150, 165)), math.radians(r.uniform(-15, 15)), 0)
                parts.append(c)
        elif style == "bowl":
            parts.append(sph(1.07, (0, 0.03, 5.2), hm, None, scale=(0.98, 0.94, 0.72)))
            parts.append(rbox((1.88, 0.32, 0.36), (0, -0.74, 5.38), hm, None, 0.16))
        elif style == "long":
            parts.append(sph(1.07, (0, 0.05, 5.25), hm, None, scale=(0.98, 0.94, 0.7)))
            parts.append(rbox((2.0, 0.7, 2.1), (0, 0.55, 4.45), hm, None, 0.32))
            parts.append(rbox((1.88, 0.3, 0.34), (0, -0.74, 5.38), hm, None, 0.16))
        elif style == "curly":
            for i in range(30):
                a = r.uniform(0, 2 * math.pi); z = r.uniform(5.0, 5.8)
                rr = 0.98 * math.sqrt(max(0.15, 1 - ((z - 5.2) / 0.85) ** 2))
                y = math.sin(a) * rr
                if y < -0.55 and z < 5.4:
                    continue
                parts.append(sph(r.uniform(0.27, 0.38), (math.cos(a) * rr, y + 0.05, z), hm))
        for p in parts:
            if not p.data.materials:
                p.data.materials.append(hm)
            for poly in p.data.polygons:
                poly.use_smooth = True
        bpy.ops.object.select_all(action="DESELECT")
        for p in parts:
            p.select_set(True)
        bpy.context.view_layer.objects.active = parts[0]
        bpy.ops.object.join()
        h = bpy.context.object
        h.name = f"{self.name}_hair"
        attach(h, N)
        self.hair = h

    # ---------------------------------------------------------- keying
    @staticmethod
    def _k(o, f, rot=None, loc=None):
        if rot is not None:
            o.rotation_euler = [math.radians(a) for a in rot]
            o.keyframe_insert("rotation_euler", frame=f)
        if loc is not None:
            o.location = loc
            o.keyframe_insert("location", frame=f)

    def set_face(self, f, expr):
        for e, fp in self.faces.items():
            fp.hide_render = e != expr
            fp.hide_viewport = e != expr
            fp.keyframe_insert("hide_render", frame=f)
            fp.keyframe_insert("hide_viewport", frame=f)
        self.expr = expr

    def blink(self, f, dur=4):
        cur = self.expr or "neutral"
        if "blink" not in self.faces:
            return
        self.set_face(f, "blink")
        self.set_face(f + dur, cur)

    def blinks(self, f0, f1, every=70):
        f = f0 + self.rng.randint(10, 40)
        while f < f1 - 6:
            self.blink(f)
            f += every + self.rng.randint(-20, 25)

    def pose(self, f, arm_l=(0, 0, 0), arm_r=(0, 0, 0), el_l=0, el_r=0, leg_l=0, leg_r=0, kn_l=0, kn_r=0,
             head=(0, 0, 0), chest=(0, 0, 0)):
        """Angles in degrees. arm = (back-swing, twist, out-sideways); +back-swing moves the hand backward,
        negative = forward/up in front. el = elbow bend (hand comes forward), kn = knee bend.
        leg: negative = forward."""
        self._arm("L", f, *arm_l)
        self._arm("R", f, *arm_r)
        self._k(self.arm["L"][1], f, (-el_l, 0, 0))
        self._k(self.arm["R"][1], f, (-el_r, 0, 0))
        self._k(self.leg["L"][0], f, (leg_l, 0, 0))
        self._k(self.leg["R"][0], f, (leg_r, 0, 0))
        self._k(self.leg["L"][1], f, (kn_l, 0, 0))
        self._k(self.leg["R"][1], f, (kn_r, 0, 0))
        self._k(self.neck, f, head)
        self._k(self.chest, f, chest)

    def _arm(self, side, f, back=0, twist=0, out=0):
        sgn = 1 if side == "L" else -1
        self._k(self.arm[side][0], f, (back, sgn * out, twist * sgn))

    def place(self, f, loc=None, yaw=None):
        if loc is not None:
            self._k(self.root, f, loc=loc)
        if yaw is not None:
            self.root.rotation_euler.z = math.radians(yaw)
            self.root.keyframe_insert("rotation_euler", frame=f)

    # ---------------------------------------------------------- actions
    def idle(self, f0, f1, energy=1.0):
        """Alive standing: weight shifts, arm drift, head looks around. No bob."""
        r = self.rng
        f = f0
        while f < f1:
            a = r.uniform(-6, 6) * energy
            self.pose(f, arm_l=(a, 0, 6 + r.uniform(0, 5)), arm_r=(-a, 0, 6 + r.uniform(0, 5)),
                      el_l=r.uniform(8, 20), el_r=r.uniform(8, 20),
                      head=(r.uniform(-6, 4), 0, r.uniform(-18, 18) * energy),
                      chest=(0, r.uniform(-3, 3), r.uniform(-5, 5)))
            f += r.randint(22, 34)

    def walk(self, f0, f1, start, end, cadence=16, swing=32, arm_swing=34, run=False):
        """Walk (or run) from start to end in a straight line. Root slides smoothly; limbs cycle."""
        sx, sy = start[0], start[1]
        ex, ey = end[0], end[1]
        yaw = math.degrees(math.atan2(-(ex - sx), (ey - sy))) + 180
        self.place(f0, (sx, sy, start[2] if len(start) > 2 else 0), yaw)
        self.place(f1, (ex, ey, end[2] if len(end) > 2 else 0), yaw)
        for fc in self.root.animation_data.action.fcurves:
            if fc.data_path == "location":
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        if run:
            cadence, swing, arm_swing = 10, 50, 60
        half = cadence // 2
        f, ph = f0, 1
        while f <= f1:
            s = ph
            self.pose(f, arm_l=(arm_swing * s, 0, 5), arm_r=(-arm_swing * s, 0, 5),
                      el_l=25 + (20 if s > 0 else 0) + (30 if run else 0),
                      el_r=25 + (20 if s < 0 else 0) + (30 if run else 0),
                      leg_l=-swing * s, leg_r=swing * s,
                      kn_l=10 if s > 0 else 35, kn_r=10 if s < 0 else 35,
                      head=(0, 0, 0), chest=((12 if run else 3), 0, 6 * s))
            f += half
            ph = -ph

    def wave(self, f0, f1, side="R", fist=True):
        sh, el, _ = self.arm[side]
        sgn = 1 if side == "L" else -1
        self._arm(side, f0, 0, 0, 8)
        self._arm(side, f0 + 6, -10, 0, 150)
        f, t = f0 + 6, 0
        while f < f1 - 6:
            self._k(el, f, (-15, sgn * (30 if t % 2 else -30), 0))
            f += 6; t += 1
        self._arm(side, f1 - 6, -10, 0, 150)
        self._arm(side, f1, 0, 0, 8)
        self._k(el, f1, (-12, 0, 0))

    def cheer(self, f0, f1):
        """Both fists pumping (the 'HELLO!' pose)."""
        f, up = f0, True
        while f < f1:
            z = 125 if up else 100
            self.pose(f, arm_l=(-15, 0, z), arm_r=(-15, 0, z), el_l=55 if up else 85, el_r=55 if up else 85,
                      head=(-8, 0, 0), chest=(-4, 0, 0))
            f += 7
            up = not up

    def point(self, f, side="R", dur=30):
        sh, el, _ = self.arm[side]
        self._arm(side, f, 0, 0, 8)
        self._arm(side, f + 5, -90, 0, 5)
        self._k(el, f + 5, (0, 0, 0))
        self._arm(side, f + dur, -90, 0, 5)
        self._arm(side, f + dur + 6, 0, 0, 8)

    def jump(self, f, h=1.2):
        x, y, z = self.root.location
        self.pose(f, kn_l=40, kn_r=40, leg_l=-20, leg_r=-20, arm_l=(-30, 0, 10), arm_r=(-30, 0, 10))
        self._k(self.root, f + 4, loc=(x, y, z))
        self._k(self.root, f + 10, loc=(x, y, z + h))
        self.pose(f + 10, kn_l=10, kn_r=10, arm_l=(0, 0, 150), arm_r=(0, 0, 150), el_l=30, el_r=30)
        self._k(self.root, f + 16, loc=(x, y, z))
        self.pose(f + 16, kn_l=35, kn_r=35, leg_l=-15, leg_r=-15, arm_l=(10, 0, 30), arm_r=(10, 0, 30))
        self.pose(f + 22, arm_l=(0, 0, 6), arm_r=(0, 0, 6))

    def head_pt(self):
        return self.neck.matrix_world @ Vector((0, 0, 0.84))
