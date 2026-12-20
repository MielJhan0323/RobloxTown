"""shadow-ahead ("The Shadow Ahead", Part 1) - In this town, your shadow moves ten seconds before you do.

Cast (tools/anim/cast.py): Milo, Rio, Pip, Mom, Dev, Juno, Wren.
Sets: Main Street (exported town), the kitchen (the_knock_2), Milo's bedroom + the train tracks (built here).

Shadows are fake on purpose: a spare character model painted flat black and squashed onto the ground or a wall,
so it can move on its own (ahead of its owner). Real character shadows are switched off so ours are the only ones.
"""
import math

import bpy
from mathutils import Vector

import kit
import props
import rblx
from cast import C, place
from rblx import kf
from stories.nothing_happens import text
from stories.the_knock_2 import KIT, kitchen

R = math.radians
V = Vector
PACK = "alpha-mark"
SUN_DIR = V((-0.22, -0.97, 0)).normalized()    # where ground shadows fall: along the sidewalk
STREET_X = 10.6                                 # right sidewalk of Main Street (x 8..13.5, top at z 0.6)
BED = V((-1500.0, -3505.0, 0))                  # Milo's bedroom (built here)
TR = V((-1700.0, -3505.0, 0))                   # train tracks: rails along X at y = TR.y, road crossing at x = TR.x
POOL = ["Crowd2", "Crowd4", "Cousin", "Kai", "Prey1", "Crowd1", "Prey3", "Smallkid", "Crowd3", "Prey2", "Narrator"]


# ---------------------------------------------------------------- post-render-setup hooks
_orig_hide_unused = rblx.Stage.hide_unused


def _hide_unused(self):
    _orig_hide_unused(self)                      # bakes faces / blinks, adds the life layer
    for fn in getattr(self, "post_hooks", []):
        fn()


rblx.Stage.hide_unused = _hide_unused


def _desc(o):
    out = [o]
    for ch in o.children:
        out += _desc(ch)
    return out


def _char_objs(c):
    objs = set(_desc(c.root))
    col = bpy.data.collections.get("CH_" + c.name)
    if col:
        objs.update(col.all_objects)
    for h in c.heads.values():
        objs.update(_desc(h))
    return [o for o in objs if o.type == "MESH"]


def stage(light="day", sets=("SETS",)):
    S = rblx.Stage(PACK, light, sets=sets)
    S.post_hooks = [lambda: _no_real_shadows(S)]
    S.shadows = []
    S.allow_close = set()
    return S


def _no_real_shadows(S):
    shadow_names = {c.name for c in S.shadows}
    for c in S.chars.values():
        if c.name in shadow_names:
            continue
        for o in _char_objs(c):
            for sl in o.material_slots:
                if sl.material:
                    sl.material.shadow_method = "NONE"


def yaw_to(a, b):
    """Rig yaw that makes a character at a face toward b (forward is -Y at yaw 0)."""
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))


def face(c, target, f=None):
    """Turn a character toward a point (the camera, another character...)."""
    y = yaw_to(c.pos, target)
    c.root.rotation_euler.z = math.pi + R(y)
    if f is not None:
        c.key_root(f, yaw=y)


def allow(S, *names):
    for a in names:
        for b in names:
            if a != b:
                S.allow_close.add((a, b))


# ---------------------------------------------------------------- shadows
# A shadow is a spare character standing upright (posed like a person), whose whole rig is PROJECTED flat onto
# the ground or a wall along the light direction (a projection matrix in the root's parent-inverse). So feet stay
# attached, poses read as real silhouettes, and it can either copy its owner a few frames AHEAD (follow) or act on
# its own (free). Life-layer noise is stripped from shadow rigs so they don't jitter.
from mathutils import Matrix  # noqa: E402

LIGHT = {"street": V((-0.3, -1.3, -1.0)), "tracks": V((-0.45, -1.4, -1.0)),
         "kitchen": V((-1.0, 0.12, -0.18)), "bedroom": V((0.08, 1.0, -0.14))}
EPS = 0.004


def _proj_ground(L, z0):
    a, b = L.x / L.z, L.y / L.z
    return Matrix(((1, 0, -a, a * z0), (0, 1, -b, b * z0), (0, 0, EPS, z0 * (1 - EPS) + 0.03), (0, 0, 0, 1)))


def _proj_wall_x(L, wx, side=1):
    a, b = L.y / L.x, L.z / L.x
    return Matrix(((EPS, 0, 0, wx * (1 - EPS) + 0.03 * side), (-a, 1, 0, a * wx), (-b, 0, 1, b * wx), (0, 0, 0, 1)))


def _proj_wall_y(L, wy, side=-1):
    a, b = L.x / L.y, L.z / L.y
    return Matrix(((1, -a, 0, a * wy), (0, EPS, 0, wy * (1 - EPS) + 0.03 * side), (0, -b, 1, b * wy), (0, 0, 0, 1)))


def _parts(c):
    return [c.root, c.body, c.neck, c.arms["L"], c.arms["R"], c.legs["L"], c.legs["R"]]


def make_shadow(S, at, yaw, light, plane=("ground", 0.0), model=None):
    """Shadow rig standing at `at` facing `yaw`, projected onto plane ("ground", z0) | ("wall_x", x) | ("wall_y", y)."""
    used = set(S.chars)
    model = model or next(m for m in POOL if m not in used)
    c = S.char(model, at, yaw, "neutral")
    kind, v = plane
    L = V(light)
    P = _proj_ground(L, v) if kind == "ground" else (_proj_wall_x(L, v) if kind == "wall_x" else _proj_wall_y(L, v))
    c.root.parent = None
    c.root.matrix_parent_inverse = Matrix.Identity(4)
    e = kit.empty((0, 0, 0), name="shadowproj_" + model)
    c.root.parent = e
    c.root.matrix_parent_inverse = P
    m = kit.mat("shadowmat", (0.012, 0.012, 0.02), rough=1.0)
    m.shadow_method = "NONE"

    def finish():
        for o in _parts(c):                              # no jitter on shadows
            ad = o.animation_data
            if ad and ad.action:
                for fc in ad.action.fcurves:
                    for md in list(fc.modifiers):
                        fc.modifiers.remove(md)
        for o in _char_objs(c):
            for sl in o.material_slots:
                sl.link = "OBJECT"
                sl.material = m
    S.post_hooks.append(finish)
    S.shadows.append(c)
    for other in list(S.chars):
        allow(S, other, c.name)
    return c


def follow(S, owner, light, plane=None, lead=6, model=None, after=None):
    """Shadow that copies its owner's whole animation `lead` frames AHEAD (the town's rule), feet attached."""
    plane = plane or ("ground", owner.pos.z)
    yaw = math.degrees(owner.root.rotation_euler.z - math.pi)
    sh = make_shadow(S, tuple(owner.pos), yaw, light, plane, model)

    def copy():
        for src, dst in zip(_parts(owner), _parts(sh)):
            sad = src.animation_data
            if not (sad and sad.action):
                continue
            dad = dst.animation_data or dst.animation_data_create()
            if not dad.action:
                dad.action = bpy.data.actions.new(dst.name + "_shadow")
            for fc in sad.action.fcurves:
                off = 0 if (src is owner.root and fc.data_path == "location") else lead   # feet stay attached
                d = dad.action.fcurves.find(fc.data_path, index=fc.array_index)
                if d is None:
                    d = dad.action.fcurves.new(fc.data_path, index=fc.array_index)
                d.keyframe_points.clear()
                for kp in fc.keyframe_points:
                    k = d.keyframe_points.insert(kp.co.x - off, kp.co.y)
                    k.interpolation = kp.interpolation
        if after:
            after(sh)
    S.post_hooks.insert(0, copy)          # copy before the shadow's own clean-up hook runs
    return sh


def fade_shadow(c, f0, f1):
    """Fade a shadow out (own material copy, alpha), e.g. stepping onto the tracks."""
    m = kit.mat("shadowfade_" + c.name, (0.012, 0.012, 0.02), rough=1.0, alpha=0.999)
    m.shadow_method = "NONE"
    b = m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
    for f, v in ((f0, 1.0), (f1, 0.0)):
        b.default_value = v
        b.keyframe_insert("default_value", frame=f)

    def apply():
        for o in _char_objs(c):
            for sl in o.material_slots:
                sl.link = "OBJECT"
                sl.material = m
    c.S.post_hooks.append(apply)


def wave(c, f0, f1, side="R", every=8, base=160, amp=22):
    for j, f in enumerate(range(f0, f1 + 1, every)):
        c.arm(side, f, 0, base + (amp if j % 2 else -amp))


def slide(c, f0, f1, to, z=None):
    p = c.pos
    c.key_root(f0, (p.x, p.y, p.z if z is None else z))
    c.key_root(f1, (to[0], to[1], p.z if z is None else z))


# ---------------------------------------------------------------- sets
AUTUMN = [(0.95, 0.45, 0.12), (0.9, 0.25, 0.12), (0.98, 0.7, 0.18), (0.75, 0.35, 0.1)]


def autumn_tree(loc, s=1.0, k=0):
    props.tree(loc[0], loc[1], loc[2], s * 1.1, seed=k)


def bunting(y, z=10.5, x0=-13.5, x1=13.5):
    rope = kit.mat("rope", (0.9, 0.9, 0.85))
    kit.box((x1 - x0, 0.06, 0.06), ((x0 + x1) / 2, y, z), rope, 0)
    cols = [(0.95, 0.25, 0.25), (0.98, 0.8, 0.2), (0.25, 0.6, 0.95), (0.3, 0.8, 0.4), (0.95, 0.5, 0.9)]
    n = int((x1 - x0) / 1.5)
    for i in range(n):
        x = x0 + 0.75 + i * 1.5
        sag = 0.9 * (1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
        f = kit.box((0.8, 0.04, 1.0), (x, y, z - sag - 0.45), kit.mat("flag%d" % (i % 5), cols[i % 5]), 0)
        f.rotation_euler = (0, R(45), 0)
        f.scale = (0.7, 1, 0.7)


def shop_sign(word, y, color, side=1):
    """Sign on the shop fronts: side=1 east shops (face -X at x 13.9), -1 west shops (face +X)."""
    x = 13.8 if side == 1 else -14.7
    kit.box((0.15, len(word) * 0.95 + 1.0, 1.6), (x, y, 8.6), kit.mat("signb" + word, (0.12, 0.1, 0.14)), 0.05)
    text(word, (x - 0.12 * side, y, 8.15), rot=(90, 0, -90 if side == 1 else 90), size=1.05, color=color, emit=2.2)


def street_props():
    """Dressing on the hand-built Main Street (props.street_block): bunting, trees, benches, planters..."""
    for y in (-3506, -3526, -3546):
        bunting(y)
    for k2, y in enumerate((-3560, -3538, -3518, -3500, -3480)):        # far (west) sidewalk trees
        props.tree(-11.8, y, 0.6, 1.15, seed=k2)
    props.mailbox(8.6, -3513)
    props.hydrant(8.6, -3556)
    props.bench(13.0, -3562, 0.6, yaw=90)
    props.bench(-13.0, -3528, 0.6, yaw=-90)
    props.planter(13.0, -3509)
    props.planter(-13.0, -3546)
    props.bin_(8.7, -3566)
    props.bike_rack(-13.2, -3505)
    for k2, y in enumerate((-3512, -3570)):                               # leaf piles against shop fronts
        kit.sphere(0.9, (13.1, y, 0.6), kit.mat("aleaf%d" % (k2 % 4), AUTUMN[k2 % 4], 0.9), scale=(1, 1.6, 0.35), seg=8)


def falling_leaves(center, F, n=45, radius=10):
    kit.sparkle_particles(tuple(center), n=n, radius=radius, frames=F + 10, color=(0.95, 0.5, 0.15))


def street(light="sunset"):
    S = stage(light, sets=())                      # our own detailed street instead of the exported town
    props.street_block(lamps=[-3600, -3576, -3488, -3464, -3440])
    S.ground = lambda x, y, z0=200.0: 0.6 if abs(x) >= 8.0 else 0.2
    sc = bpy.context.scene
    sc.world.node_tree.nodes["Background"].inputs[1].default_value *= 1.25       # golden hour, not dusk
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.energy *= 1.15
    street_props()
    return S


def crack(y):
    kit.box((3.2, 0.25, 0.04), (STREET_X, y, 0.63), kit.mat("crack", (0.12, 0.12, 0.13)), 0)


def bedroom(S, lamp=True):
    x, y = BED.x, BED.y
    wall = props.tex("stripes", (0.5, 0.58, 0.8), 3.0, (0.45, 0.52, 0.74), rough=0.9)
    props.box((16, 16, 0.3), (x, y, -0.15), props.tex("plank", (0.6, 0.42, 0.26), 1.0), 0)
    kit.box((16, 0.6, 11), (x, y + 6.3, 5.5), wall, 0)        # back wall (the shadow lives here), faces -Y
    for wx in (-8.3, 8.3):
        kit.box((0.6, 16, 11), (x + wx, y, 5.5), wall, 0)
    kit.box((16.6, 0.6, 11), (x, y - 8.3, 5.5), wall, 0)
    kit.box((16.6, 16.6, 0.4), (x, y, 11.2), kit.mat("bceil", (0.85, 0.85, 0.88)), 0)
    # bed against the right wall, foot toward -Y
    frame = props.tex("wood", (0.5, 0.33, 0.2), 2.0)
    props.box((4.6, 8.0, 1.6), (x + 5.4, y + 1.5, 0.8), frame, 0.05)
    props.box((4.8, 0.4, 3.6), (x + 5.4, y + 5.6, 1.8), frame, 0.08)                     # headboard
    props.box((4.4, 7.6, 0.8), (x + 5.4, y + 1.5, 1.9), props.tex("fabric", (0.3, 0.5, 0.82)), 0.15)
    props.box((4.5, 2.2, 0.85), (x + 5.4, y - 1.5, 1.95), props.tex("fabric", (0.95, 0.75, 0.3)), 0.15)   # folded quilt
    kit.box((3.2, 1.6, 0.7), (x + 5.4, y + 4.6, 2.5), kit.mat("pillow", (0.95, 0.95, 0.95)), 0.2)
    # window with night sky on the left wall, nightstand + lamp
    kit.box((0.1, 4, 3.6), (x - 7.95, y + 0.5, 6.2), kit.mat("bwin", (0.08, 0.1, 0.25), emit=0.8, emit_color=(0.15, 0.2, 0.5)), 0)
    kit.box((2, 2, 2), (x + 2.2, y + 4.8, 1.0), kit.mat("nstand", (0.5, 0.36, 0.22)), 0.05)
    kit.cyl(0.6, 1.2, (x + 2.2, y + 4.8, 2.7), kit.mat("lampshade", (1, 0.9, 0.7), emit=2.5 if lamp else 0, emit_color=(1, 0.85, 0.6)), verts=16)
    if lamp:
        kit.point((x + 2.2, y + 3.8, 3.2), (1, 0.82, 0.55), 260, 2.0)
    kit.point((x, y - 6, 8), (0.55, 0.6, 1.0), 120, 4.0)
    # string lights along the top of the back wall + glow stars on the ceiling
    for k2 in range(14):
        xx = x - 7 + k2 * 1.08
        kit.sphere(0.13, (xx, y + 5.85, 10.2 - 0.35 * math.sin(k2 * 0.9) ** 2), kit.mat("bulbs%d" % (k2 % 3), [(1, 0.8, 0.3), (1, 0.45, 0.6), (0.5, 0.8, 1)][k2 % 3],
                   emit=6, emit_color=[(1, 0.8, 0.3), (1, 0.45, 0.6), (0.5, 0.8, 1)][k2 % 3]), seg=6)
    kit.point((x - 1, y + 5, 9.5), (1, 0.7, 0.5), 90, 3.0)
    for k2, (sx, sy) in enumerate(((-5, -4), (-2, 2), (1, -1), (4, 3), (-4, 4), (2, -5), (5, -2))):
        kit.sphere(0.15, (x + sx, y + sy, 10.98), kit.mat("gstar", (0.7, 1, 0.7), emit=4, emit_color=(0.6, 1, 0.6)), seg=5)
    kit.cyl(2.4, 0.06, (x + 1.0, y + 2.5, 0.04), props.tex("fabric", (0.85, 0.45, 0.3)), verts=24)
    shelf = kit.mat("shelf", (0.6, 0.45, 0.3))
    kit.box((0.6, 4, 0.25), (x - 7.7, y - 3.5, 5.5), shelf, 0.02)
    for k2, (dy, col) in enumerate(((-4.8, (0.9, 0.2, 0.2)), (-3.9, (0.2, 0.6, 0.95)), (-3.0, (1, 0.8, 0.2)), (-2.2, (0.3, 0.8, 0.4)))):
        kit.box((0.5, 0.6, 0.7 + 0.2 * (k2 % 2)), (x - 7.6, y + dy, 6.0), kit.mat("toy%d" % k2, col), 0.08)
    kit.sphere(0.5, (x - 8.0, y + 0.5, 7.4), kit.mat("moon", (1, 0.97, 0.85), emit=4, emit_color=(1, 0.95, 0.8)), seg=12)
    kit.box((0.1, 2.0, 2.6), (x - 4.6 + 8.6, y + 5.95, 6.8), kit.mat("poster2", (0.3, 0.5, 0.95)), 0.02)
    # a poster + desk so the room reads as a kid's room
    kit.box((2.6, 0.1, 3.4), (x - 4.5, y + 5.95, 6.5), kit.mat("poster", (0.9, 0.4, 0.2)), 0.02)
    dw = props.tex("wood", (0.62, 0.45, 0.28), 2.0)
    props.box((4.2, 2.2, 0.3), (x - 5.4, y - 3.0, 3.0), dw, 0.03)
    for dx in (-1.9, 1.9):
        props.box((0.25, 2.0, 2.9), (x - 5.4 + dx, y - 3.0, 1.45), dw, 0.02)
    props.box((1.6, 1.4, 0.2), (x - 4.6, y - 1.2, 1.8), dw, 0.03)                         # chair
    props.box((1.6, 0.2, 1.8), (x - 4.6, y - 0.5, 2.8), dw, 0.03)
    props.box((1.2, 0.6, 0.9), (x - 5.6, y - 3.2, 3.6), kit.mat("laptop", (0.2, 0.2, 0.24), emit=0.6, emit_color=(0.4, 0.6, 1)), 0.03)
    # bookshelf full of books on the left wall
    props.box((0.9, 4.0, 5.6), (x - 7.5, y + 3.2, 2.8), dw, 0.03)
    rnd = __import__("random").Random(4)
    for shelf in range(3):
        zz = 0.9 + shelf * 1.8
        props.box((0.85, 3.8, 0.15), (x - 7.45, y + 3.2, zz - 0.3), dw, 0)
        yy = y + 1.5
        while yy < y + 4.9:
            bw = rnd.uniform(0.18, 0.35)
            col = rnd.choice([(0.8, 0.2, 0.2), (0.2, 0.4, 0.8), (0.9, 0.75, 0.2), (0.2, 0.6, 0.35), (0.55, 0.3, 0.6)])
            props.box((0.6, bw, rnd.uniform(0.9, 1.3)), (x - 7.4, yy + bw / 2, zz + 0.25), kit.mat("book" + str(col), col), 0.01)
            yy += bw + 0.03
    # curtains beside the window
    for dy in (-2.6, 3.6):
        props.box((0.15, 1.2, 4.6), (x - 7.85, y + dy, 6.0), props.tex("fabric", (0.85, 0.35, 0.35)), 0.05)


def tracks(S):
    x, y = TR.x, TR.y
    kit.box((260, 160, 0.4), (x, y, -0.2), props.tex("grass", (0.5, 0.66, 0.3), 1.0, (0.4, 0.55, 0.22)), 0)
    kit.box((260, 7, 0.5), (x, y, 0.05), props.tex("gravel", (0.62, 0.58, 0.54), 1.0), 0)
    wood = props.tex("wood", (0.4, 0.28, 0.18), 3.0)
    for i in range(-80, 81):
        kit.box((0.7, 5.2, 0.25), (x + i * 1.6, y, 0.42), wood, 0)
    steel = kit.mat("rail", (0.6, 0.6, 0.62), metal=0.9, rough=0.3)
    for ry in (-1.6, 1.6):
        kit.box((260, 0.3, 0.35), (x, y + ry, 0.7), steel, 0)
    kit.box((9, 40, 0.3), (x, y - 26, 0.05), kit.mat("tasph", (0.2, 0.2, 0.22), rough=0.9), 0)   # road to the crossing
    # crossing sign (white X on a post) + light
    post = kit.mat("tpost", (0.85, 0.85, 0.85))
    kit.box((0.3, 0.3, 7), (x + 6, y - 5, 3.5), post, 0)
    for a in (35, -35):
        b = kit.box((3.6, 0.2, 0.55), (x + 6, y - 5.15, 6.2), kit.mat("xsign", (0.95, 0.95, 0.95)), 0.02)
        b.rotation_euler = (0, R(a), 0)
    for dx in (-0.6, 0.6):
        kit.sphere(0.35, (x + 6 + dx, y - 5.25, 4.9), kit.mat("xlight", (0.9, 0.1, 0.1), emit=1.5, emit_color=(1, 0.1, 0.1)), seg=10)
    # schedule board
    kit.box((0.25, 0.25, 4.5), (x + 11, y - 7, 2.25), post, 0)
    kit.box((4.6, 0.25, 3.0), (x + 11, y - 7.1, 5.6), kit.mat("board", (0.12, 0.2, 0.32)), 0.04)
    text("NEXT TRAIN", (x + 11, y - 7.25, 6.3), size=0.6, color=(1, 1, 1), emit=1.0)
    text("4:15", (x + 11, y - 7.25, 4.75), size=1.2, color=(1, 0.8, 0.2), emit=2.5)
    # small station platform + shelter on the far side, barrier arm at the crossing
    props.box((40, 5, 1.0), (x + 22, y + 6.5, 0.5), props.tex("concrete", (0.7, 0.68, 0.65)), 0.03)
    props.box((40, 0.4, 0.06), (x + 22, y + 4.25, 1.02), kit.mat("platline", (0.95, 0.85, 0.2)), 0)
    sh = props.tex("plank", (0.55, 0.3, 0.2), 1.5)
    props.box((8, 0.3, 4.5), (x + 25, y + 8.8, 3.25), sh, 0.03)
    for dx in (-3.8, 3.8):
        props.box((0.3, 0.3, 4.5), (x + 25 + dx, y + 5.0, 3.25), kit.mat("tpost", (0.85, 0.85, 0.85)), 0)
    props.box((9, 4.6, 0.3), (x + 25, y + 7.0, 5.6), props.tex("shingle", (0.3, 0.32, 0.38)), 0.03, rot=(-8, 0, 0))
    props.bench(x + 25, y + 7.6, 1.0, yaw=0)
    text("WILLOW CREEK", (x + 25, y + 8.6, 4.6), size=0.7, color=(1, 1, 1), emit=1.2)
    arm = props.box((9, 0.25, 0.25), (x + 9.5, y - 4.2, 3.0), props.tex("stripes", (0.95, 0.1, 0.1), 2.0, (0.98, 0.98, 0.98)), 0.03)
    props.box((0.6, 0.6, 3.2), (x + 5.2, y - 4.2, 1.6), kit.mat("tpost", (0.85, 0.85, 0.85)), 0.03)
    # fence far side + autumn trees
    kit.fence(x - 40, x + 40, y + 12, 1.2)
    for k2, tx in enumerate((-24, -9, 14, 30)):
        autumn_tree((x + tx, y + 18, 0), 1.7, k2)
    # telephone poles + wires along the far side
    pole = kit.mat("tpole", (0.35, 0.25, 0.17), 0.9)
    wire = kit.mat("twire", (0.08, 0.08, 0.08))
    for k2 in range(-4, 5):
        px = x + k2 * 14
        kit.cyl(0.25, 11, (px, y + 9, 5.5), pole, verts=8)
        kit.box((3.0, 0.2, 0.2), (px, y + 9, 10.4), pole, 0)
    for dz in (10.6, 10.0):
        kit.box((130, 0.04, 0.04), (x, y + 9, dz), wire, 0)
    # tall grass clumps (kept off the action), red signal light, a far-off town on the horizon
    for k2, (gx, gy) in enumerate(((-18, -9), (-22, -14), (16, -10), (20, -16), (-14, 6), (12, 7), (26, -6))):
        kit.cyl(0.9, 1.6, (x + gx, y + gy, 0.8), kit.mat("tallgrass", (0.55, 0.6, 0.25), 1.0), verts=6, r2=0.05)
    kit.box((0.3, 0.3, 5), (x - 14, y - 4.2, 2.5), kit.mat("sigpost", (0.15, 0.15, 0.15)), 0)
    kit.box((0.9, 0.5, 1.6), (x - 14, y - 4.2, 5.4), kit.mat("sighead", (0.1, 0.1, 0.1)), 0.05)
    kit.sphere(0.3, (x - 14, y - 4.5, 5.7), kit.mat("siglight", (1, 0.15, 0.1), emit=10, emit_color=(1, 0.15, 0.1)), seg=10)
    for k2 in range(9):
        h = 6 + (k2 * 7) % 9
        kit.box((6, 4, h), (x - 60 + k2 * 15, y + 70, h / 2), kit.mat("farcity", (0.36, 0.32, 0.5), 1.0, emit=0.15, emit_color=(0.5, 0.4, 0.6)), 0)


# ---------------------------------------------------------------- shots
ST = LIGHT["street"]
TL = LIGHT["tracks"]
KW = ("wall_x", KIT.x - 7.98)            # kitchen left wall (inner face)
BW = ("wall_y", BED.y + 5.98)            # bedroom back wall (inner face)
KL = V((-1.0, 0.12, 0.0))
BL = V((0.06, 1.0, 0.0))


def walker(S, who, a, b, f0, f1, expr="smile", run=False):
    """Character that walks/runs from a to b FACING its direction of travel."""
    c = place(S, who, a, yaw_to(a, b), expr)
    (c.run if run else c.walk)(f0, f1, b)
    return c


def s01(k, F):  # In this town, your shadow moves ten seconds before you do.
    S = street()
    cam = V((STREET_X - 6, -3528, 9))
    milo = place(S, "Milo", (STREET_X, -3538), 0, "smile")
    face(milo, cam)
    sh = make_shadow(S, (STREET_X, -3538, 0.6), 0, ST, ("ground", 0.6))
    sh.walk(kf(F * 0.3), F, (STREET_X - 0.4, -3547, 0.6))
    milo.look(kf(F * 0.45), 15, -30)
    milo.take(kf(F * 0.5), "shocked", 0.7)
    S.drone([(1, cam, V((STREET_X, -3541, 1))), (F, V((STREET_X - 5, -3531, 6)), V((STREET_X, -3544, 1.0)))], lens=26)
    falling_leaves((STREET_X - 2, -3540, 9), F)
    return S


def s02(k, F):  # So nobody ever trips. Your shadow trips first,
    S = street()
    crack(-3536)
    stop = kf(F * 0.55)
    dev = walker(S, "Dev", (STREET_X, -3527), (STREET_X, -3533.5), 1, stop)
    dev.take(stop, "shocked", 0.8)
    dev.look(stop + 4, 0, -30)

    def trip(sh):
        t = kf(F * 0.3)
        sh.lean(t, 0)
        sh.lean(t + 6, 55)
        for sd in "LR":
            sh.arm(sd, t + 4, 150, 30)
        sh.leg("R", t + 4, -40)
    follow(S, dev, ST, lead=10, after=trip)
    place(S, "Wren", (-11.5, -3505), 0, "neutral")
    S.cam_at(V((STREET_X - 4.5, -3547, 3.6)), V((STREET_X, -3532, 2.0)), lens=30)
    return S


def s03(k, F):  # and you just step over it.
    S = street()
    crack(-3536)
    dev = walker(S, "Dev", (STREET_X, -3533.5), (STREET_X, -3540), 1, F, "smirk")
    dev.leg("L", kf(F * 0.35), 70)
    follow(S, dev, ST, lead=8)
    S.cam_at(V((STREET_X - 5, -3548, 3.2)), V((STREET_X, -3537, 1.8)), lens=30)
    return S


def s04(k, F):  # Hide and seek? Impossible. Your shadow always peeks out first.
    S = street()
    tx, ty = STREET_X, -3535
    autumn_tree((tx, ty, 0.6), 1.4, 2)
    place(S, "Rio", (tx, ty + 1.9), 0, "smirk")
    sh = make_shadow(S, (tx, ty + 1.9, 0.6), 0, V((-0.15, -1.7, -1.0)), ("ground", 0.6))
    sh.lean(kf(F * 0.25), 25, -20)
    wave(sh, kf(F * 0.3), F, side="L", every=6)
    juno = place(S, "Juno", (tx - 2.6, ty - 9.5), 0, "laugh")
    face(juno, (tx, ty))
    follow(S, juno, ST, lead=6)
    juno.arm("R", kf(F * 0.45), 90)
    S.hide("Lamp")                  # no lamp posts in front of the hide-and-seek
    S.cam_at(V((tx - 1.2, ty - 19, 6.5)), V((tx, ty - 2, 2.0)), lens=24)
    falling_leaves((STREET_X - 3, -3540, 9), F)
    return S


def kitchen_dress():
    x, y = KIT.x, KIT.y
    plaster = props.tex("plaster", (0.98, 0.92, 0.78))
    for o in bpy.data.objects:                       # textured walls + countertop
        if o.type == "MESH" and o.active_material and o.active_material.name.startswith(("kwall", "ktop")):
            o.data.materials.clear()
            o.data.materials.append(plaster if o.active_material is None or True else None)
    top = props.tex("concrete", (0.35, 0.35, 0.4), 2.0)
    props.box((16.2, 2.8, 0.3), (x, y + 6.8, 3.52), top, 0.02)
    cab = props.tex("plank", (0.5, 0.78, 0.68), 1.5)
    handle = kit.mat("handle", (0.8, 0.8, 0.82), metal=0.9, rough=0.25)
    for k in range(7):                               # lower cabinet doors + handles
        cx = x - 6.6 + k * 2.2
        props.box((2.0, 0.1, 2.8), (cx, y + 5.45, 1.75), cab, 0.03)
        props.box((0.12, 0.12, 0.6), (cx + 0.7, y + 5.35, 2.4), handle, 0.02)
    for k in range(5):                               # upper cabinets
        cx = x - 6.2 + k * 2.2
        if abs(cx - x) < 2.8:
            continue
        props.box((2.0, 1.4, 2.4), (cx, y + 7.3, 8.6), cab, 0.04)
        props.box((0.12, 0.12, 0.5), (cx + 0.7, y + 6.55, 8.0), handle, 0.02)
    props.box((2.4, 1.6, 0.3), (x, y + 6.7, 3.55), kit.mat("sink", (0.8, 0.82, 0.85), metal=0.7, rough=0.2), 0.05)
    kit.cyl(0.08, 1.2, (x, y + 7.6, 4.2), handle, verts=8)
    props.box((0.12, 0.8, 0.12), (x, y + 7.25, 4.8), handle, 0.02)
    stove = kit.mat("stove", (0.15, 0.15, 0.17), rough=0.4)
    props.box((2.6, 2.6, 0.2), (x - 4.4, y + 6.8, 3.75), stove, 0.03)
    for dx, dy in ((-0.6, -0.5), (0.6, -0.5), (-0.6, 0.5), (0.6, 0.5)):
        kit.cyl(0.4, 0.06, (x - 4.4 + dx, y + 6.8 + dy, 3.88), kit.mat("burner", (0.3, 0.3, 0.32), metal=0.6), verts=16)
    kit.cyl(0.7, 0.8, (x - 4.0, y + 6.3, 4.3), kit.mat("pot2", (0.85, 0.25, 0.2), rough=0.35), verts=16)
    for m, col in (("kcab", (0.55, 0.85, 0.75)), ("kwall", (0.98, 0.93, 0.8))):   # mint cabinets, cream walls
        for mm in bpy.data.materials:
            if mm.name.startswith(m) and mm.node_tree:
                mm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    a_, b_ = kit.mat("tileA", (0.95, 0.95, 0.92), 0.5), kit.mat("tileB", (0.25, 0.3, 0.38), 0.5)
    for i in range(8):                                   # checkered floor
        for j in range(9):
            kit.box((2, 2, 0.02), (x - 7 + i * 2, y - 8 + j * 2, 0.02), a_ if (i + j) % 2 else b_, 0)
    # hanging lamp over the table
    kit.box((0.06, 0.06, 4.5), (x + 1, y - 1, 9.9), kit.mat("cord", (0.1, 0.1, 0.1)), 0)
    kit.cyl(1.1, 0.9, (x + 1, y - 1, 7.4), kit.mat("lshade", (0.95, 0.55, 0.2), emit=1.2, emit_color=(1, 0.7, 0.35)), verts=20, r2=0.4)
    kit.point((x + 1, y - 1, 6.6), (1, 0.8, 0.5), 220, 1.5)
    # fridge drawings + magnets
    for k2, (dz, dy, col) in enumerate(((5.4, -0.6, (1, 0.9, 0.3)), (4.2, 0.5, (0.5, 0.8, 1)), (6.4, 0.6, (1, 0.6, 0.7)))):
        kit.box((0.05, 1.0, 1.2), (x + 4.35, y + 6.6 + dy, dz), kit.mat("draw%d" % k2, col), 0)
    # fruit bowl, plants on the sill, cereal box
    kit.cyl(0.8, 0.4, (x + 3, y + 6.8, 3.9), kit.mat("fbowl", (0.9, 0.9, 0.9)), verts=16)
    for k2, (dx, col) in enumerate(((-0.3, (0.9, 0.2, 0.15)), (0.3, (1, 0.75, 0.1)), (0.0, (0.4, 0.8, 0.2)))):
        kit.sphere(0.32, (x + 3 + dx, y + 6.8 + (0.25 if k2 == 2 else 0), 4.35), kit.mat("fruit%d" % k2, col), seg=10)
    for dx in (-1.6, 1.6):
        kit.cyl(0.35, 0.6, (x + dx, y + 7.9, 5.25), kit.mat("pot", (0.75, 0.4, 0.25)), verts=10)
        kit.sphere(0.5, (x + dx, y + 7.9, 5.85), kit.mat("plant", (0.25, 0.6, 0.25)), seg=8)


def kitchen_set():
    S = stage("morning")
    kitchen(S, clock_time="7:42", morning=True)
    kitchen_dress()
    return S


def s05(k, F):  # And my mom catches me at the cookie jar before I even get there.
    S = kitchen_set()
    kit.cyl(0.6, 1.2, (KIT.x - 6.6, KIT.y + 6.4, 4.25), kit.mat("jar", (0.85, 0.75, 0.6)), verts=16)
    reach = kf(F * 0.45)
    milo = walker(S, "Milo", (KIT.x - 3.0, KIT.y - 1.0, 0), (KIT.x - 4.8, KIT.y + 3.6, 0), 1, reach, "smirk")
    milo.arm("R", reach, 80)
    milo.face(reach, "shocked")
    follow(S, milo, KL, KW, lead=14)
    mom = place(S, "Mom", (KIT.x - 5.8, KIT.y - 3.0, 0), 0, "angry")
    face(mom, (KIT.x - 4.8, KIT.y + 3.6))
    mom.arm("L", kf(F * 0.3), 100, -25)
    follow(S, mom, KL, KW, lead=6)
    S.cam_at(V((KIT.x + 5, KIT.y + 3, 6.0)), V((KIT.x - 5.5, KIT.y + 0.5, 3.0)), lens=24)
    return S


def s06(k, F):  # My shadow was normal. Ten seconds ahead. Always ten.
    S = street()
    milo = walker(S, "Milo", (STREET_X, -3520), (STREET_X, -3534), 1, F)
    follow(S, milo, ST, lead=8)
    S.drone([(1, V((STREET_X - 0.3, -3532, 7.5)), V((STREET_X, -3521, 1.5))),
             (F, V((STREET_X - 0.3, -3546, 7.5)), V((STREET_X, -3535, 1.5)))], lens=26, allow_close=True)
    falling_leaves((STREET_X - 1, -3530, 9), F)
    return S


def stuck_shadow(S, x, y):
    return make_shadow(S, (x, y, 0.6), 0, ST, ("ground", 0.6))


def s07(k, F):  # Until Tuesday.
    S = street()
    milo = place(S, "Milo", (STREET_X, -3530), 0, "neutral")
    milo.walk(kf(F * 0.4), F, (STREET_X, -3534))
    stuck_shadow(S, STREET_X, -3530)
    S.cam_at(V((STREET_X - 3, -3543, 3.6)), V((STREET_X, -3533, 1.0)), lens=30, allow_close=True)
    return S


def s08(k, F):  # I waved. My shadow didn't.
    S = street()
    cam = V((STREET_X - 6, -3547, 4.6))
    milo = place(S, "Milo", (STREET_X, -3535), 0, "smile")
    face(milo, cam)
    milo.squash(kf(F * 0.12), 1.06, 0.95)
    milo.squash(kf(F * 0.2), 0.96, 1.05)
    milo.squash(kf(F * 0.3), 1, 1)
    wave(milo, kf(F * 0.2), F, side="R", every=5, base=165, amp=28)
    milo.face(kf(F * 0.6), "worried")
    milo.lean(kf(F * 0.6), -6)
    stuck_shadow(S, STREET_X, -3531)
    S.cam_at(cam, V((STREET_X, -3533, 1.6)), lens=30)
    return S


def s09(k, F):  # I jumped. It just stood there... like it was waiting for something.
    S = street()
    cam = V((STREET_X - 8, -3549, 6))
    milo = place(S, "Milo", (STREET_X, -3535), 0, "worried")
    face(milo, cam)
    milo.jump(kf(F * 0.12), height=2.8, dur=14)
    stuck_shadow(S, STREET_X, -3531)
    milo.look(kf(F * 0.62), 20, -35)
    milo.face(kf(F * 0.62), "scared")
    S.drone([(1, cam, V((STREET_X, -3533, 1.2))), (F, V((STREET_X - 6, -3544, 4.2)), V((STREET_X, -3532, 1.0)))], lens=30)
    return S


def s10(k, F):  # My best friend Rio poked it with his shoe. "Bro. Is it broken?"
    S = street()
    cam = V((STREET_X + 1.5, -3543, 4.2))
    milo = place(S, "Milo", (STREET_X + 1.6, -3535), 0, "worried")
    face(milo, cam)
    stuck_shadow(S, STREET_X, -3531)
    rio = place(S, "Rio", (STREET_X - 3.0, -3531), 0, "laugh")
    face(rio, (STREET_X, -3531))
    follow(S, rio, ST, lead=6)
    for f, a in ((kf(F * 0.25), 50), (kf(F * 0.4), 10), (kf(F * 0.55), 50), (kf(F * 0.7), 10)):
        rio.leg("R", f, a)
    rio.look(1, -20, -30)
    rio.look(kf(F * 0.55), -45, 0)
    rio.talk(kf(F * 0.55), kf(F * 0.9), base="laugh")
    rio.laugh_bounce(kf(F * 0.55), F)
    allow(S, "Narrator", "Crowd3")
    S.cam_at(cam, V((STREET_X - 1.0, -3532, 1.4)), lens=28)
    return S


def bed_set(lamp=True):
    S = stage("night")
    bedroom(S, lamp)
    return S


def bed_milo(S, sit=False, expr="tired"):
    if sit:     # on the edge of the bed, turned toward the shadow on the wall
        milo = place(S, "Milo", (BED.x + 2.9, BED.y + 1.0, 2.3 - 1.5), 0, expr)   # hips on the mattress (top 2.3)
        face(milo, (BED.x - 1.5, BED.y + 5.9))
        milo.sit(1)
    else:       # under the blanket, head on the pillow
        milo = place(S, "Milo", (BED.x + 5.4, BED.y + 3.8, 2.3), 180, expr)
        milo.lie(1, face_down=False)
    return milo


def wall_milo_shadow(S):
    """Milo's shadow on the bedroom wall, standing on its own (no one is casting it)."""
    return make_shadow(S, (BED.x - 1.5, BED.y + 3.0, 0.0), 180, BL, BW)


def brushing(sh, f0, f1):
    sh.arm("R", f0, 120, -40)
    for j, f in enumerate(range(f0, f1 + 1, 4)):
        sh.arm("R", f, 120, -40 + (14 if j % 2 else -14))


def s11(k, F):  # That night, I saw it on my bedroom wall. Brushing its teeth.
    S = bed_set()
    bed_milo(S)
    sh = wall_milo_shadow(S)
    brushing(sh, 1, F)
    S.drone([(1, V((BED.x + 2, BED.y - 7, 6.5)), V((BED.x - 1.5, BED.y + 5.5, 4))),
             (F, V((BED.x + 1, BED.y - 4.5, 5.5)), V((BED.x - 1.5, BED.y + 5.5, 4)))], lens=26)
    return S


def s12(k, F):  # But I'd already brushed mine.
    S = bed_set()
    milo = bed_milo(S, sit=True, expr="tired")
    milo.take(kf(F * 0.3), "shocked", 0.5)
    milo.look(kf(F * 0.3), 40, 0)
    sh = wall_milo_shadow(S)
    brushing(sh, 1, F)
    S.cam_at(V((BED.x - 3.5, BED.y - 5.5, 5.4)), V((BED.x + 1.6, BED.y + 2.6, 3.2)), lens=24)
    return S


def s13(k, F):  # It wasn't ten seconds ahead anymore. It was doing tomorrow.
    S = bed_set()
    bed_milo(S, sit=True, expr="scared")
    sh = wall_milo_shadow(S)
    brushing(sh, 1, kf(F * 0.4))
    sh.arm("R", kf(F * 0.5), 0, 0)
    sh.look(kf(F * 0.6), 0, 0)
    sh.look(kf(F * 0.75), 70, 0)
    S.drone([(1, V((BED.x - 1.5, BED.y - 4, 5.5)), V((BED.x - 1.5, BED.y + 6, 4.5))),
             (F, V((BED.x - 1.5, BED.y - 0.5, 5.2)), V((BED.x - 1.5, BED.y + 6, 4.8)))], lens=30, allow_close=True)
    return S


def table(S):
    m = props.tex("wood", (0.66, 0.45, 0.26), 2.0)
    kit.box((5, 3.4, 0.3), (KIT.x + 1, KIT.y - 1, 2.6), m, 0.04)
    for dx in (-2.2, 2.2):
        for dy in (-1.4, 1.4):
            kit.box((0.25, 0.25, 2.5), (KIT.x + 1 + dx, KIT.y - 1 + dy, 1.25), m, 0)
    kit.cyl(0.7, 0.5, (KIT.x - 0.2, KIT.y - 1, 3.0), kit.mat("bowl", (0.95, 0.95, 0.95)), verts=16)
    kit.box((1.2, 0.5, 1.8), (KIT.x + 2.2, KIT.y - 1.6, 3.65), kit.mat("cereal", (0.95, 0.3, 0.2)), 0.03)
    wood = props.tex("wood", (0.62, 0.42, 0.25), 2.0)
    for cx in (KIT.x + 4.2,):
        props.box((1.6, 1.6, 0.2), (cx, KIT.y - 1, 1.7), wood, 0.04)
        props.box((0.2, 1.6, 2.0), (cx + 0.75, KIT.y - 1, 2.8), wood, 0.04)
        for dx in (-0.65, 0.65):
            for dy in (-0.65, 0.65):
                props.box((0.18, 0.18, 1.6), (cx + dx, KIT.y - 1 + dy, 0.8), wood, 0)
    text("CRUNCH", (KIT.x + 2.2, KIT.y - 1.86, 3.85), size=0.28, color=(1, 0.95, 0.4), emit=0.6)


def s14(k, F):  # The next morning, I copied everything it did. Same cereal.
    S = kitchen_set()
    table(S)
    milo = place(S, "Milo", (KIT.x - 2.4, KIT.y - 1, 0), 270, "neutral")
    for j, f in enumerate(range(1, F, 12)):
        milo.arm("R", f, 110 if j % 2 else 45)
    follow(S, milo, KL, KW, lead=8)
    S.cam_at(V((KIT.x - 5, KIT.y - 7.5, 5.5)), V((KIT.x - 5, KIT.y + 0.5, 3.2)), lens=24)
    return S


def s15(k, F):  # Same shoelaces. Same sneeze.
    S = kitchen_set()
    table(S)
    milo = place(S, "Milo", (KIT.x - 3.0, KIT.y + 1.5, 0), 270, "neutral")
    tie, sneeze = kf(F * 0.15), kf(F * 0.6)
    milo.lean(tie, 40)
    milo.arm("L", tie, 70)
    milo.arm("R", tie, 70)
    milo.lean(sneeze - 10, 0)
    for sd in "LR":
        milo.arm(sd, sneeze - 10, 0)
    milo.lean(sneeze, -14)
    milo.squash(sneeze - 6, 1, 1)
    milo.squash(sneeze, 0.92, 1.12)              # inhale stretch
    milo.lean(sneeze + 4, 24)
    milo.squash(sneeze + 4, 1.14, 0.86)          # ACHOO squash
    milo.lean(sneeze + 10, 0)
    milo.squash(sneeze + 10, 1, 1)
    milo.face(sneeze + 4, "embarrassed")
    follow(S, milo, KL, KW, lead=8)
    pip = place(S, "Pip", (KIT.x + 2.5, KIT.y - 2.5, 0), 300, "neutral")
    pip.face(sneeze + 10, "shocked")
    follow(S, pip, KL, KW, lead=6)
    S.cam_at(V((KIT.x - 5, KIT.y - 7.0, 5.5)), V((KIT.x - 5, KIT.y + 1.5, 3.2)), lens=24)
    return S


def s16(k, F):  # It was right. Every single time.
    S = kitchen_set()
    milo = place(S, "Milo", (KIT.x - 3.5, KIT.y + 1.5, 0), 270, "worried")
    milo.look(kf(F * 0.4), -35, 5)
    sh = make_shadow(S, (KIT.x - 3.5, KIT.y + 1.5, 0), 270, KL, KW)
    sh.look(kf(F * 0.25), -60, 0)                      # it looks at him first
    S.cam_at(V((KIT.x - 5.5, KIT.y - 5.0, 5.2)), V((KIT.x - 5.0, KIT.y + 2.0, 3.6)), lens=26)
    return S


def s17(k, F):  # Then, after school, my shadow started running.
    S = street()
    milo = place(S, "Milo", (STREET_X, -3508), 180, "shocked")
    sh = make_shadow(S, (STREET_X, -3508, 0.6), 0, ST, ("ground", 0.6))
    go = kf(F * 0.15)
    sh.run(go, F, (STREET_X, -3536, 0.6))
    milo.take(go, "shocked", 0.8)
    milo.arm("R", kf(F * 0.45), 95)
    S.drone([(1, V((STREET_X - 6, -3499, 6)), V((STREET_X, -3512, 1))),
             (F, V((STREET_X - 6, -3503, 9)), V((STREET_X, -3530, 0.5)))], lens=26)
    falling_leaves((STREET_X - 2, -3515, 9), F)
    return S


def s18(k, F):  # Rio and I chased it across town, all the way to the train tracks.
    S = street()
    milo = walker(S, "Milo", (STREET_X, -3500), (STREET_X, -3556), 1, F, "determined", run=True)
    rio = walker(S, "Rio", (STREET_X - 3.8, -3497), (STREET_X - 3.8, -3552), 1, F, "laugh", run=True)
    follow(S, rio, ST, ("ground", 0.2), lead=6)          # Rio still has his; Milo's is gone
    allow(S, "Narrator", "Crowd3")
    S.drone([(1, V((STREET_X - 9, -3514, 4)), V((STREET_X - 2, -3500, 2.5))),
             (F, V((STREET_X - 9, -3568, 5)), V((STREET_X - 2, -3554, 2.5)))], lens=26)
    falling_leaves((STREET_X - 3, -3525, 9), F)
    return S


def track_set():
    S = stage("sunset")
    tracks(S)
    return S


def track_shadow(S, x, y, yaw=270):
    return make_shadow(S, (x, y, 0.0), yaw, TL, ("ground", 0.0), model="Prey2")


def s19(k, F):  # There, it stopped. It turned around.
    S = track_set()
    west = yaw_to((0, 0), (-1, 0))
    sh = track_shadow(S, TR.x - 2, TR.y - 5.5, yaw=west)
    sh.walk(1, kf(F * 0.3), (TR.x - 5, TR.y - 5.5, 0.0))
    turn = kf(F * 0.55)
    sh.key_root(turn, yaw=west)
    sh.key_root(turn + 8, yaw=0)
    S.cam_at(V((TR.x - 6, TR.y - 22, 8.5)), V((TR.x - 5, TR.y - 9, 0.3)), lens=30)
    return S


def s20(k, F):  # And it waved goodbye.
    S = track_set()
    sh = track_shadow(S, TR.x - 5, TR.y - 5.5, yaw=0)
    wave(sh, kf(F * 0.15), F, side="R", every=10, base=165, amp=25)
    S.cam_at(V((TR.x - 3, TR.y - 22, 8.5)), V((TR.x - 5.5, TR.y - 9, 0.6)), lens=30)
    return S


def s21(k, F):  # Then it stepped onto the tracks... and faded away.
    S = track_set()
    sh = track_shadow(S, TR.x - 5, TR.y - 5.5, yaw=180)
    sh.walk(1, kf(F * 0.5), (TR.x - 5, TR.y - 0.5, 0.0))
    fade_shadow(sh, kf(F * 0.45), kf(F * 0.85))
    S.cam_at(V((TR.x - 2, TR.y - 20, 8.5)), V((TR.x - 5, TR.y - 4, 0.5)), lens=30)
    return S


def s22(k, F):  # Across the tracks, a girl in a white hoodie was waving too.
    S = track_set()
    wren = place(S, "Wren", (TR.x - 2, TR.y + 8), 0, "neutral")    # no shadow (series clue)
    wave(wren, kf(F * 0.2), F, side="R", every=12, base=150, amp=20)
    S.drone([(1, V((TR.x - 2, TR.y - 18, 4.2)), V((TR.x - 2, TR.y + 8, 3.6))),
             (F, V((TR.x - 2, TR.y - 9, 4.0)), V((TR.x - 2, TR.y + 8, 3.8)))], lens=34)
    return S


def kids_at_tracks(S, pip_expr="worried"):
    milo = place(S, "Milo", (TR.x - 3, TR.y - 9), 0, "scared")
    rio = place(S, "Rio", (TR.x + 1.5, TR.y - 9.5), 0, "worried")
    pip = place(S, "Pip", (TR.x - 6.2, TR.y - 10.5), 330, pip_expr)
    allow(S, "Narrator", "Crowd3", "Smallkid")
    return milo, rio, pip


def s23(k, F):  # My little sister Pip grabbed my hand. "Milo... where's your shadow?"
    S = track_set()
    milo, rio, pip = kids_at_tracks(S)
    pip.arm("R", kf(F * 0.2), 40, -30)
    pip.look(kf(F * 0.4), 0, -35)
    pip.talk(kf(F * 0.45), kf(F * 0.9), base="worried")
    milo.look(kf(F * 0.3), 30, -10)
    pip.lean(kf(F * 0.2), 12)
    pip.lean(kf(F * 0.35), 0)
    milo.squash(kf(F * 0.22), 0.96, 1.05)
    milo.squash(kf(F * 0.3), 1, 1)
    follow(S, rio, TL, ("ground", 0.0), lead=6)
    follow(S, pip, TL, ("ground", 0.0), lead=6)
    S.cam_at(V((TR.x - 6, TR.y - 21, 4.5)), V((TR.x - 3, TR.y - 9.5, 2.6)), lens=32)
    return S


def s24(k, F):  # I looked down.
    S = track_set()
    milo, rio, pip = kids_at_tracks(S)
    follow(S, rio, TL, ("ground", 0.0), lead=6)
    follow(S, pip, TL, ("ground", 0.0), lead=6)
    milo.look(kf(F * 0.2), 0, -45)
    S.cam_at(V((TR.x - 1, TR.y - 15.5, 4.6)), milo.head_pt() - V((0, 0, 0.6)), lens=32)
    return S


def s25(k, F):  # I didn't have one.
    S = track_set()
    milo, rio, pip = kids_at_tracks(S, "scared")
    follow(S, rio, TL, ("ground", 0.0), lead=6)
    follow(S, pip, TL, ("ground", 0.0), lead=6)
    milo.look(1, 0, -45)
    S.drone([(1, V((TR.x - 3.5, TR.y - 11.5, 24)), V((TR.x - 3.5, TR.y - 10.0, 0))),
             (F, V((TR.x - 3.5, TR.y - 10.5, 16)), V((TR.x - 3.5, TR.y - 9.8, 0)))], lens=30, allow_close=True)
    return S


def s26(k, F):  # The next train comes tomorrow. Four fifteen.
    S = track_set()
    S.drone([(1, V((TR.x + 11, TR.y - 15, 5.4)), V((TR.x + 11, TR.y - 7, 5.4))),
             (F, V((TR.x + 11, TR.y - 12.5, 5.2)), V((TR.x + 11, TR.y - 7, 5.0)))], lens=34, allow_close=True)
    return S


def s27(k, F):  # What do I do?
    S = track_set()
    milo = place(S, "Milo", (TR.x - 3, TR.y - 9), 0, "scared")
    milo.look(kf(F * 0.4), 0, -20)
    S.drone([(1, V((TR.x - 3, TR.y - 15, 4.4)), V((TR.x - 3, TR.y - 9, 3.6))),
             (F, V((TR.x - 1, TR.y - 26, 7.5)), V((TR.x - 3, TR.y - 6, 2.5)))], lens=30)
    return S


SHOTS = {i: globals()[f"s{i:02d}"] for i in range(1, 28)}
