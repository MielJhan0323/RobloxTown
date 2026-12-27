"""rbx3: blocky shonen heroes (Roblox/Minecraft charm, serious anime tone).

Taller heroic proportions (~7.3 tall: long legs, tapered chest, smaller head), sharp almond-eye faces,
big swept spiky hair with bangs, a long open coat whose tails and scarf move (secondary motion),
belt, boots, gloves. Same rig + animation API as rbx2.Kid (pose / walk / wave / idle / set_face...).
Faces -Y, feet at z=0.
"""
import math
import random

import bpy
from mathutils import Vector

import rbx2
from rbx2 import piv, cyl, sph, attach, _obj, srgb


def mat(name, color, rough=0.6, kind="plain", **kw):
    """Flat matte colours: no bump, no sheen, no fabric texture (clean blocky look)."""
    return rbx2.mat(name + "F", color, 0.55 if kind == "hair" else max(rough, 0.8), "plain", spec=0.2)


def rbox(size, loc, m, parent=None, bevel=0.12, seg=4, name="b"):
    """Square blocks: a hairline bevel and flat shading (the head alone stays a little rounded)."""
    o = rbx2.rbox(size, loc, m, parent, 0.06 if name.endswith("_head") else (0.02 if bevel else 0.0), 1, name)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def _mesh(name, verts, faces, m):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def blade(base, d, length, width, thick, m, twist=0.0):
    """A flat angular hair lock: rectangular root, sharp tip, pointing along d (anime block hair)."""
    d = Vector(d).normalized()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((0, 1, 0))
    a = d.cross(up).normalized()          # width axis
    b = d.cross(a).normalized()           # thickness axis
    if twist:
        a, b = (a * math.cos(twist) + b * math.sin(twist)), (b * math.cos(twist) - a * math.sin(twist))
    base = Vector(base)
    w, t = width / 2, thick / 2
    mid = base + d * length * 0.45
    v = [base + a * w + b * t, base - a * w + b * t, base - a * w - b * t, base + a * w - b * t,
         mid + a * w * 0.8 + b * t * 0.8, mid - a * w * 0.8 + b * t * 0.8, mid - a * w * 0.8 - b * t * 0.8,
         mid + a * w * 0.8 - b * t * 0.8, base + d * length]
    f = [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0),
         (4, 8, 5), (5, 8, 6), (6, 8, 7), (7, 8, 4)]
    return _mesh("lock", [tuple(x) for x in v], f, m)


def block(c, size, m):
    x, y, z = c
    sx, sy, sz = (s_ / 2 for s_ in size)
    v = [(x + i * sx, y + j * sy, z + k * sz) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return _mesh("hblock", v, f, m)

FACES3 = rbx2.ROOT / "output" / "models" / "rbx3" / "faces"


def face_mat3(iris, expr):
    key = ("face3", iris, expr)
    if key in rbx2._M:
        return rbx2._M[key]
    m = bpy.data.materials.new(f"face3_{iris}_{expr}")
    m.use_nodes = True
    m.blend_method = "HASHED"
    m.shadow_method = "NONE"
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(str(FACES3 / iris / f"{expr}.png"), check_existing=True)
    im.extension = "CLIP"
    nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(im.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.35
    rbx2._M[key] = m
    return m


def glow_mat(color, s=6.0):
    g = bpy.data.materials.new("glow3")
    g.use_nodes = True
    b = g.node_tree.nodes["Principled BSDF"]
    lc = srgb(color)
    b.inputs["Base Color"].default_value = (*lc, 1)
    b.inputs["Emission Color"].default_value = (*lc, 1)
    b.inputs["Emission Strength"].default_value = s
    return g


class Hero(rbx2.Kid):
    """Dimensions: hips z=3.0, shoulders z=5.15, head centre z=6.2 (1.6 wide)."""

    def __init__(self, name, loc=(0, 0, 0), yaw=0.0, skin=(0.96, 0.80, 0.66), hair=(0.12, 0.12, 0.16),
                 shirt=(0.15, 0.15, 0.18), coat=(0.88, 0.88, 0.92), coat_inner=(0.2, 0.25, 0.45),
                 pants=(0.12, 0.12, 0.15), boots=(0.10, 0.09, 0.10), gloves=None, belt=(0.35, 0.25, 0.18),
                 scarf=None, coat_len="long", hair_style="swept", streak=None, iris="blue", neon=None,
                 exprs=("calm", "determined", "smirk", "shocked", "angry", "blink"), seed=0, scale=1.0,
                 hood=False):
        self.name = name
        self.iris = iris
        self.rng = random.Random(seed)
        sk = mat("skin3", skin, kind="skin")
        shm = mat("shirt3", shirt, 0.85, kind="cloth")
        cm = mat("coat3", coat or shirt, 0.8, kind="cloth")
        cdk = mat("coat3d", tuple(c * 0.75 for c in (coat or shirt)), 0.85, kind="cloth")
        cin = mat("coat3in", coat_inner, 0.85, kind="cloth")
        pm = mat("pants3", pants, 0.8, kind="denim")
        bm = mat("boots3", boots, 0.45)
        sole = mat("sole3", (0.06, 0.06, 0.07), 0.6)
        gm = mat("glove3", gloves, 0.6) if gloves else sk
        beltm = mat("belt3", belt, 0.5)
        metal = mat("metal3", (0.85, 0.75, 0.45), 0.3)
        hm = mat("hair3", hair, kind="hair")
        long_coat = coat is not None and coat_len == "long"

        self.root = piv((0, 0, 0), name=f"{name}_root")
        R = self.root
        self.hips = piv((0, 0, 3.0), R, f"{name}_hips")
        self.chest = piv((0, 0, 3.0), self.hips, f"{name}_chest")
        C = self.chest
        # torso: tapered (waist + chest blocks) = the shirt
        rbox((1.42, 0.82, 1.0), (0, 0, 3.5), shm, C, 0.12, name=f"{name}_waist")
        rbox((1.86, 0.98, 1.4), (0, 0, 4.55), shm, C, 0.18, name=f"{name}_chestblk")
        rbox((1.5, 0.86, 0.22), (0, 0, 3.02), beltm, C, 0.05, name=f"{name}_belt")
        rbox((0.32, 0.1, 0.26), (0, -0.45, 3.02), metal, C, 0.03)
        if coat is not None:
            # open coat: back + two front panels leaving the shirt visible, high collar
            rbox((1.98, 0.14, 2.35), (0, 0.46, 4.1), cm, C, 0.06, name=f"{name}_coatback")
            for sx in (-1, 1):
                rbox((0.14, 1.08, 2.35), (sx * 0.98, 0, 4.1), cm, C, 0.06)
                p = rbox((0.62, 0.14, 2.35), (sx * 0.68, -0.5, 4.1), cm, C, 0.06)
                rbox((0.22, 0.16, 1.1), (sx * 0.42, -0.52, 4.75), cin, C, 0.04)   # lapel lining
            rbox((1.5, 0.16, 0.75), (0, 0.48, 5.55), cm, C, 0.08, name=f"{name}_collarback")
            for sx in (-1, 1):
                c = rbox((0.16, 0.9, 0.7), (sx * 0.78, 0.05, 5.5), cm, C, 0.06)
                c.rotation_euler.z = math.radians(sx * 8)
        # neck + head
        cyl(0.36, 0.4, (0, 0, 5.35), sk, C)
        self.neck = piv((0, 0, 5.3), C, f"{name}_neck")
        N = self.neck
        rbox((1.6, 1.5, 1.5), (0, 0, 6.2), sk, N, 0.36, seg=5, name=f"{name}_head")
        self.faces = {}
        for e in exprs:
            bpy.ops.mesh.primitive_plane_add(size=1.42, location=(0, -0.755, 6.12), rotation=(math.pi / 2, 0, 0))
            fp = bpy.context.object
            fp.name = f"{name}_face_{e}"
            fp.data.materials.append(face_mat3(iris, e))
            attach(fp, N)
            self.faces[e] = fp
        self._hair3(N, hm, hair_style, streak)
        if hood:
            rbox((1.8, 1.7, 0.9), (0, 0.25, 5.65), cdk if coat else shm, C, 0.3)

        # arms (coat sleeves if coat)
        sleeve = cm if coat is not None else shm
        self.arm = {}
        for side, sx in (("L", -1.27), ("R", 1.27)):
            sh = piv((sx, 0, 5.12), C, f"{name}_sh{side}")
            rbox((0.7, 0.76, 1.3), (sx, 0, 4.55), sleeve, sh, 0.14, name=f"{name}_upper{side}")
            el = piv((sx, 0, 3.92), sh, f"{name}_el{side}")
            rbox((0.68, 0.74, 0.98), (sx, 0, 3.45), sleeve, el, 0.13, name=f"{name}_fore{side}")
            rbox((0.74, 0.8, 0.22), (sx, 0, 3.02), cin if coat is not None else shm, el, 0.06)
            hand = piv((sx, 0, 2.92), el, f"{name}_hand{side}")
            rbox((0.6, 0.66, 0.6), (sx, 0, 2.62), gm, hand, 0.18, name=f"{name}_fist{side}")
            rbox((0.22, 0.24, 0.34), (sx + (0.22 if sx < 0 else -0.22), -0.3, 2.72), gm, hand, 0.08)
            self.arm[side] = (sh, el, hand)
        # legs with boots
        self.leg = {}
        for side, sx in (("L", -0.4), ("R", 0.4)):
            hp = piv((sx, 0, 3.0), self.hips, f"{name}_hip{side}")
            rbox((0.76, 0.8, 1.55), (sx, 0, 2.25), pm, hp, 0.12, name=f"{name}_thigh{side}")
            kn = piv((sx, 0, 1.5), hp, f"{name}_kn{side}")
            rbox((0.72, 0.76, 0.6), (sx, 0, 1.2), pm, kn, 0.1, name=f"{name}_shin{side}")
            rbox((0.8, 0.86, 0.75), (sx, 0, 0.58), bm, kn, 0.12, name=f"{name}_boot{side}")
            rbox((0.82, 0.88, 0.1), (sx, 0, 0.92), mat("bootcuff", (0.22, 0.2, 0.2), 0.6), kn, 0.03)
            ft = piv((sx, 0, 0.3), kn, f"{name}_ft{side}")
            rbox((0.8, 1.12, 0.3), (sx, -0.14, 0.17), bm, ft, 0.12, name=f"{name}_toe{side}")
            rbox((0.84, 1.18, 0.1), (sx, -0.14, 0.05), sole, ft, 0.04)
            self.leg[side] = (hp, kn, ft)

        # coat tails (secondary motion): pivots at the waist, panels to the knees
        self.tails = []
        if long_coat:
            for nm, x, y, w, yaw_ in (("back", 0, 0.44, 1.95, 0), ("fl", -0.62, -0.45, 0.66, 0),
                                      ("fr", 0.62, -0.45, 0.66, 0), ("sl", -0.97, 0, 0.14, 0),
                                      ("sr", 0.97, 0, 0.14, 0)):
                tp = piv((x, y, 2.95), self.hips, f"{name}_tail_{nm}")
                if nm in ("sl", "sr"):
                    rbox((0.14, 1.0, 1.95), (x, y, 1.95), cm, tp, 0.05)
                else:
                    rbox((w, 0.13, 1.95), (x, y, 1.95), cm, tp, 0.05)
                    if nm == "back":   # slit
                        rbox((0.06, 0.15, 0.9), (0, y + 0.01, 1.4), cdk, tp, 0.0)
                self.tails.append((nm, tp))
        # scarf: wrap + two streaming ends (chains)
        self.scarf = []
        if scarf is not None:
            sm = mat("scarf3", scarf, 0.85, kind="cloth")
            bpy.ops.mesh.primitive_torus_add(major_radius=0.52, minor_radius=0.2, location=(0, 0, 5.42))
            t = bpy.context.object
            t.scale = (1.15, 1.0, 0.9)
            _obj(t, sm, None)
            attach(t, C)
            for k, x in enumerate((-0.25, 0.2)):
                prev = C
                chain = []
                for j in range(4):
                    p = piv((x, 0.6 + j * 0.55, 5.3 - j * 0.12), prev, f"{name}_scarf{k}{j}")
                    rbox((0.42, 0.58, 0.1), (x, 0.88 + j * 0.55, 5.3 - j * 0.12), sm, p, 0.04)
                    chain.append(p)
                    prev = p
                self.scarf.append(chain)
        if neon is not None:
            g = glow_mat(neon, 6)
            for sx in (-1, 1):
                rbox((0.05, 0.05, 2.3), (sx * 0.99, -0.58, 4.1), g, C, 0.0)
            rbox((1.52, 0.05, 0.05), (0, -0.45, 3.14), g, C, 0.0)
            for side in ("L", "R"):
                sx = -1.27 if side == "L" else 1.27
                rbox((0.76, 0.82, 0.05), (sx, 0, 3.15), g, self.arm[side][1], 0.0)
                hp, kn, ft = self.leg[side]
                rbox((0.84, 0.9, 0.05), (-0.4 if side == "L" else 0.4, 0, 0.98), g, kn, 0.0)
        self.expr = None
        first = exprs[0]
        self.set_face(1, first)
        self.root.location = loc
        self.root.rotation_euler.z = yaw
        self.root.scale = (scale,) * 3

    # ---------------------------------------------------------- hair
    def _hair3(self, N, hm, style, streak):
        """Chunky anime block hair: a cap block + layered angular locks (bangs, side locks, spikes)."""
        r = self.rng
        P = []
        top = 6.95
        P.append(block((0, 0.03, top + 0.16), (1.74, 1.64, 0.4), hm))            # cap
        P.append(block((0, 0.62, top - 0.45), (1.74, 0.42, 1.0), hm))             # back of head
        for sx in (-1, 1):
            P.append(block((sx * 0.84, 0.15, top - 0.28), (0.12, 1.2, 0.7), hm))  # temples
        # bangs: 5 layered locks hanging over the forehead, parted / swept
        sweep = {"wild": 0.0, "swept": 0.45, "long": -0.15, "short": 0.2}.get(style, 0.0)
        for i, x in enumerate((-0.62, -0.31, 0.0, 0.31, 0.62)):
            ln = (0.62, 0.78, 0.7, 0.8, 0.6)[i] * (0.8 if style == "short" else 1.0)
            P.append(blade((x, -0.8, top + 0.12), (sweep + x * 0.25, -0.22, -1), ln, 0.42, 0.14, hm))
        # side locks over the ears
        for sx in (-1, 1):
            P.append(blade((sx * 0.86, -0.35, top - 0.05), (sx * 0.12, -0.1, -1),
                           1.4 if style == "long" else 0.85, 0.36, 0.14, hm))
        if style == "wild":       # big fanned spikes, up and back
            for i in range(7):
                a = math.radians(-60 + i * 20)
                P.append(blade((math.sin(a) * 0.6, -0.05 + abs(math.sin(a)) * 0.1, top + 0.25),
                               (math.sin(a) * 1.0, 0.25, 0.95), r.uniform(1.15, 1.45), 0.6, 0.3, hm))
            for sx in (-1, 1):
                for k in range(2):
                    P.append(blade((sx * 0.8, -0.1 + k * 0.5, top - 0.05 - k * 0.15), (sx, 0.15 + k * 0.4, 0.35 - k * 0.2),
                                   r.uniform(0.9, 1.1), 0.5, 0.26, hm))
            for i in range(4):
                a = math.radians(-45 + i * 30)
                P.append(blade((math.sin(a) * 0.5, 0.7, top - 0.1), (math.sin(a) * 0.6, 1.0, 0.1),
                               r.uniform(0.9, 1.15), 0.55, 0.26, hm))
            P.append(blade((0.1, -0.55, top + 0.3), (0.15, -0.6, 0.8), 0.95, 0.55, 0.26, hm))
        elif style == "swept":    # swept back with a lifted front lock
            for i in range(5):
                x = -0.6 + i * 0.3
                P.append(blade((x, -0.2, top + 0.3), (x * 0.4, 1.0, 0.45), r.uniform(1.05, 1.3), 0.5, 0.26, hm))
            P.append(blade((0.25, -0.6, top + 0.28), (0.3, -0.4, 0.9), 0.75, 0.5, 0.24, hm))
            for i in range(3):
                P.append(blade((-0.45 + i * 0.45, 0.75, top - 0.3), (0, 0.8, -0.6), 0.8, 0.5, 0.22, hm))
        elif style == "long":     # long straight locks down the back to the shoulders
            for i in range(5):
                x = -0.7 + i * 0.35
                P.append(blade((x, 0.75, top + 0.1), (x * 0.1, 0.15, -1), r.uniform(1.8, 2.1), 0.42, 0.18, hm))
            P.append(blade((0, 0.1, top + 0.32), (0, 0.9, 0.3), 1.0, 0.7, 0.22, hm))
        else:                     # short: tidy block + small back locks
            for i in range(3):
                P.append(blade((-0.45 + i * 0.45, 0.7, top), (0, 0.6, -0.8), 0.6, 0.45, 0.2, hm))
        bpy.ops.object.select_all(action="DESELECT")
        for p in P:
            p.select_set(True)
        bpy.context.view_layer.objects.active = P[0]
        bpy.ops.object.join()
        h = bpy.context.object
        h.name = f"{self.name}_hair"
        for poly in h.data.polygons:
            poly.use_smooth = False
        attach(h, N)
        self.hair = h
        if streak is not None:
            sm = mat("streak3", streak, kind="hair")
            for x in (0.31, 0.62):
                o = blade((x, -0.82, top + 0.12), (sweep + x * 0.25, -0.24, -1), 0.8, 0.43, 0.15, sm)
                attach(o, N)

    # ---------------------------------------------------------- secondary motion
    def cloth(self, f0, f1, wind=1.0, speed=0.0, every=4):
        """Coat tails + scarf: drag back with speed (0 still .. 1 running), plus wind flutter."""
        r = self.rng
        ph = r.uniform(0, 6.28)
        for f in range(f0, f1 + 1, every):
            t = f / 30.0
            for nm, tp in self.tails:
                base = 12 * speed + 3 * wind
                flut = math.sin(t * 5.5 + ph + (0.7 if nm == "back" else 0)) * (2 + 5 * wind)
                if nm == "back":
                    tp.rotation_euler = (math.radians(base + flut), 0, 0)
                elif nm in ("fl", "fr"):
                    sgn = -1 if nm == "fl" else 1
                    tp.rotation_euler = (math.radians(base * 0.8 + flut * 0.6), math.radians(sgn * (3 + 4 * wind)), 0)
                else:
                    sgn = -1 if nm == "sl" else 1
                    tp.rotation_euler = (math.radians(base * 0.6 + flut * 0.4), math.radians(sgn * (2 + 3 * wind)), 0)
                tp.keyframe_insert("rotation_euler", frame=f)
            for k, chain in enumerate(self.scarf):
                for j, p in enumerate(chain):
                    a = (8 + 10 * wind + 20 * speed) - j * 6 + math.sin(t * 6 + j * 0.9 + k + ph) * (6 + 10 * wind)
                    p.rotation_euler = (math.radians(-a * 0.5), math.radians(math.sin(t * 4 + j + k) * 8 * wind), 0)
                    p.keyframe_insert("rotation_euler", frame=f)

    def head_pt(self):
        return self.neck.matrix_world @ Vector((0, 0, 0.9))

    def walk(self, f0, f1, start, end, cadence=18, swing=30, arm_swing=26, run=False):
        super().walk(f0, f1, start, end, cadence, swing, arm_swing, run)
        self.cloth(f0, f1, wind=0.4, speed=1.0 if run else 0.45)

    def fight_stance(self, f):
        self.pose(f, arm_l=(-50, 0, 18), arm_r=(-30, 0, 12), el_l=85, el_r=100, leg_l=-18, leg_r=14,
                  kn_l=22, kn_r=10, head=(-6, 0, -8), chest=(4, 0, -14))

    def power_up(self, f0, f1):
        """Fists clenched at the sides, chest out, arms tense (aura moment)."""
        self.pose(f0, arm_l=(10, 0, 22), arm_r=(10, 0, 22), el_l=25, el_r=25, head=(-10, 0, 0), chest=(-6, 0, 0),
                  leg_l=-6, leg_r=6, kn_l=8, kn_r=8)
        self.pose(f1, arm_l=(12, 0, 30), arm_r=(12, 0, 30), el_l=35, el_r=35, head=(-14, 0, 0), chest=(-8, 0, 0),
                  leg_l=-8, leg_r=8, kn_l=10, kn_r=10)
