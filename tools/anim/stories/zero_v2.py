"""ZERO Ep1 v2 - rebuilt from scripts/zero-1.scenes.md: real drone camera moves, spacious sets,
mood lighting per scene, snappy acting. Shot numbers match edits/zero-1.json."""
import math
import random

import bpy
from mathutils import Vector

import rbx2
import town4
import town5
from rbx2 import attach, piv
from town4 import m, box, ball
from stories import zero_r6 as Z

R = math.radians
rbx2.FACES = rbx2.ROOT / "output" / "models" / "r6" / "faces"


# ------------------------------------------------------------------ camera: a drone in the world
def drone(path, F, lens=28, fstop=5.6, look=None, ease=True):
    """path = [(frac, cam_loc, look_at), ...]; smooth bezier flight between keys (no cuts, no 2D zoom).
    look may be an object to track instead of a fixed point."""
    sc = bpy.context.scene
    bpy.ops.object.camera_add(location=path[0][1])
    c = bpy.context.object
    t = bpy.data.objects.new("drone_tgt", None)
    bpy.context.collection.objects.link(t)
    con = c.constraints.new("TRACK_TO")
    con.target = look or t
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    c.data.lens = lens
    c.data.dof.use_dof = True
    c.data.dof.aperture_fstop = fstop
    c.data.dof.focus_object = look or t
    c.data.clip_end = 2000
    for frac, loc, tgt in path:
        f = max(1, round(frac * F))
        c.location = loc
        c.keyframe_insert("location", frame=f)
        if tgt is not None:
            t.location = tgt
            t.keyframe_insert("location", frame=f)
    for ob in (c, t):
        if ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.easing = "AUTO"
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    sc.camera = c
    return c, t


# ------------------------------------------------------------------ quality lighting
def quality(volume=0.0, vol_col=(0.8, 0.85, 1.0)):
    ee = bpy.context.scene.eevee
    ee.use_soft_shadows = True
    ee.shadow_cube_size = "2048"
    ee.shadow_cascade_size = "4096"
    ee.use_shadow_high_bitdepth = True
    ee.use_gtao = True
    ee.gtao_distance = 2.5
    ee.use_ssr = True
    ee.use_ssr_refraction = True
    ee.use_bloom = True
    ee.bloom_threshold = 1.0
    ee.bloom_intensity = 0.05
    ee.use_motion_blur = True
    ee.motion_blur_shutter = 0.5
    ee.volumetric_tile_size = "4"
    ee.volumetric_end = 400
    if volume:
        w = bpy.context.scene.world
        nt = w.node_tree
        out = [n for n in nt.nodes if n.type == "OUTPUT_WORLD"][0]
        v = nt.nodes.new("ShaderNodeVolumePrincipled")
        v.inputs["Density"].default_value = volume
        v.inputs["Color"].default_value = (*vol_col, 1)
        nt.links.new(v.outputs[0], out.inputs["Volume"])


def light(kind, loc, rot, col, e, size=4.0):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot)
    o = bpy.context.object
    o.data.color = col
    o.data.energy = e
    if kind == "AREA":
        o.data.size = size
    if kind == "SPOT":
        o.data.spot_size = R(size)
        o.data.spot_blend = 0.6
    return o


def clear_area(x, y, r, keep_big=8.0):
    """Delete small set dressing (trees, lamps, bins, cars) around (x, y) so nothing blocks the shot."""
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            continue
        if max(o.dimensions) > keep_big:
            continue
        w = o.matrix_world.translation
        if (w.x - x) ** 2 + (w.y - y) ** 2 < r * r:
            bpy.data.objects.remove(o)


def clouds(n, zc, spread, seed=1, y0=-80, y1=200, scale=1.0):
    """Soft cumulus puffs (clusters of spheres) the camera can fly through."""
    r = random.Random(seed)
    cm = m("cloudsoft", (1.0, 1.0, 1.0), 0.95)
    for i in range(n):
        cx, cy, cz = r.uniform(-spread, spread), r.uniform(y0, y1), zc + r.uniform(-6, 6)
        for j in range(r.randint(4, 7)):
            ball(r.uniform(5, 10) * scale, (cx + r.uniform(-9, 9) * scale, cy + r.uniform(-6, 6) * scale,
                                            cz + r.uniform(-2, 3) * scale), cm, 2, scale=(1.3, 1.0, 0.75))


# ------------------------------------------------------------------ shots
def s01(kit, F):
    """In this town, everyone gets a superpower on their thirteenth birthday.
    The drone dives from the clouds into the street party; a big HAPPY 13TH BIRTHDAY banner, a cake with a '13'
    candle. The kid blows it out -> sparkle burst -> his power wakes up and he lifts off, friends jump back."""
    town5.overcast(sun=3.0)
    quality(volume=0.001)
    town5.street(-40, 170)
    clouds(14, 70, 60, seed=3, y0=-90, y1=60)
    py = 30
    clear_area(0, py, 9)
    # banner across the street behind the party
    for sx in (-6.5, 6.5):
        town4.cyl(0.18, 13, (sx, py + 4, 6.5), m("pole", (0.9, 0.9, 0.92), 0.4), 10)
    box((12.6, 0.15, 2.2), (0, py + 4, 11.6), m("banner", (1.0, 0.85, 0.25), 0.6), 0.05)
    Z.text3d("HAPPY 13TH BIRTHDAY!", (0, py + 3.88, 11.6), 0.95, (0.85, 0.15, 0.2), emit=0.3)
    for i in range(14):
        box((0.8, 0.05, 0.9), (-6 + i * 0.92, py + 4, 13.2 - abs(i - 6.5) * 0.06),
            m(f"flag{i % 4}", [(1, 0.3, 0.3), (0.3, 0.6, 1), (1, 0.85, 0.2), (0.4, 0.9, 0.4)][i % 4], 0.6), 0.02)
    # table + cake with a "13" candle
    box((5, 2.2, 0.2), (0, py, 2.0), m("tablecloth", (0.95, 0.35, 0.4), 0.7), 0.05)
    for sx in (-2.2, 2.2):
        box((0.2, 2.0, 2.0), (sx, py, 1.0), m("tleg", (0.5, 0.35, 0.22), 0.6), 0.03)
    town4.cyl(0.9, 0.7, (0, py, 2.45), m("cake", (1.0, 0.75, 0.85), 0.5), 24)
    town4.cyl(0.95, 0.12, (0, py, 2.86), m("icing", (1.0, 1.0, 1.0), 0.4), 24)
    num = Z.text3d("13", (0, py - 0.2, 3.35), 0.7, (0.3, 0.75, 1.0), emit=0.4)
    fl = ball(0.13, (0, py - 0.2, 3.85), m("flame", (1.0, 0.6, 0.2), 0.3, emit=40), 1, scale=(1, 1, 1.7))
    kid = Z.extra(0, (0, py + 1.9, 0), 180 + 180, name="bday")
    kid.place(1, (0, py + 1.9, 0), 0)
    kid.set_face(1, "smile")
    friends = []
    for i, (x, yaw) in enumerate([(-4.2, 25), (4.2, -25), (-7.0, 35), (7.0, -35)]):
        f = Z.extra(i + 1, (x, py + 1.2, 0), yaw)
        f.set_face(1, "smile")
        friends.append(f)
    # beats
    blow = int(F * 0.5)
    lift = blow + 6
    kid.pose(blow - 8, chest=(-12, 0, 0), head=(-10, 0, 0))                  # big breath in (squash back)
    kid.pose(blow, chest=(18, 0, 0), head=(14, 0, 0))                         # blow!
    kid.set_face(blow, "tongue")
    fl.keyframe_insert("scale", frame=blow - 1)
    fl.scale = (0, 0, 0); fl.keyframe_insert("scale", frame=blow + 1)
    gold = m("spark", (1.0, 0.85, 0.35), 0.3, emit=40)
    r = random.Random(5)
    for i in range(26):                                                       # sparkle burst around him
        sp = ball(0.12, (0, py + 1.9, 4.0), gold, 1)
        sp.scale = (0, 0, 0); sp.keyframe_insert("scale", frame=lift - 1)
        sp.scale = (1, 1, 1); sp.keyframe_insert("scale", frame=lift)
        sp.keyframe_insert("location", frame=lift)
        a, e = r.uniform(0, 6.283), r.uniform(-0.6, 1.2)
        sp.location = (math.cos(a) * 3.2, py + 1.9 + math.sin(a) * 3.2, 4.0 + e * 2.5)
        sp.keyframe_insert("location", frame=lift + 14)
        sp.scale = (0, 0, 0); sp.keyframe_insert("scale", frame=lift + 18)
    Z.aura(kid, lift, F, (1.0, 0.8, 0.35), 12)
    kid.pose(lift, chest=(-6, 0, 0), arm_l=(0, 0, 150), arm_r=(0, 0, 150), leg_l=-25, leg_r=10, kn_l=50,
             head=(-12, 0, 0))
    kid.set_face(lift, "shocked"); kid.set_face(lift + 10, "laugh")
    kid.place(lift, (0, py + 1.9, 0))
    kid.place(lift + 5, (0, py + 1.9, 3.6))                                    # fast stretch up
    kid.place(lift + 9, (0, py + 1.9, 3.1))                                    # overshoot settle
    kid.place(F, (0, py + 1.9, 3.8))
    for i, f in enumerate(friends):                                           # friends jump back, amazed
        p0 = f.root.location.copy()
        f.place(lift + 1, p0)
        f.place(lift + 5, (p0.x * 1.12, p0.y + 0.6, 0.9))
        f.place(lift + 9, (p0.x * 1.15, p0.y + 0.8, 0))
        f.pose(lift + 4, arm_l=(0, 0, 120), arm_r=(0, 0, 120), chest=(-10, 0, 0))
        f.set_face(lift + 2, "shocked"); f.set_face(lift + 14, "grin")
    # drone: clouds -> through the layer -> down over the roofs -> settles in front of the party, tilts up with him
    drone([(0.0, (6, -70, 105), (0, 40, 40)),
           (0.2, (3, -30, 60), (0, py, 16)),
           (0.38, (1, py - 22, 12), (0, py, 5)),
           (0.5, (0.4, py - 11, 4.4), (0, py + 1.5, 4.2)),
           (0.75, (0.2, py - 11, 3.4), (0, py + 1.9, 6.8)),
           (1.0, (0.2, py - 11.5, 3.2), (0, py + 1.9, 8.2))], F, lens=24, fstop=5.6)
    light("SUN", (0, 0, 50), (R(50), 0, R(-35)), (1.0, 0.92, 0.8), 3.2)


def s07(kit, F):
    """I've caught a falling plane. Kai streaks through the sky, camera locked on his face, clouds and the
    city stream past far below; he slams into the plane's nose and stops it."""
    town5.overcast(sun=3.2)
    quality(volume=0.0008)
    town5.street(-190, 30)
    clouds(16, 30, 60, seed=7, y0=-240, y1=20, scale=1.0)       # a layer below him
    clouds(8, 98, 60, seed=8, y0=-240, y1=0, scale=0.9)          # a few above
    speed = 4.5                               # studs per frame: clouds whip past
    y0, y1 = 0.0, -speed * F
    k = Z.kai((0, y0, 60), 180)
    k.root.rotation_euler = (R(78), 0, 0)          # flying flat, face down, head first along -y
    k.root.keyframe_insert("rotation_euler", frame=1)
    k.pose(1, arm_l=(0, 0, 170), arm_r=(-40, 0, 20), el_l=0, el_r=20, leg_l=-6, leg_r=14, kn_r=25, head=(-50, 0, 0))
    k.set_face(1, "determined")
    k.root.keyframe_insert("location", frame=1)
    k.root.location.y = y1
    k.root.keyframe_insert("location", frame=F)
    for fc in k.root.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    Z.aura(k, 1, F)
    # plane falling nose-first ahead of him; contact at 75% -> it jolts and stops
    hit = int(F * 0.72)
    p = Z.plane(0, y0 - speed * hit - 13, 62)
    p.rotation_euler = (R(25), 0, 0)
    p.location.z = 70; p.keyframe_insert("location", frame=1)
    p.location.z = 62.5; p.keyframe_insert("location", frame=hit)
    p.location.z = 62.3; p.keyframe_insert("location", frame=F)
    k.pose(hit, arm_l=(0, 0, 175), arm_r=(0, 0, 175), head=(-45, 0, 0))
    k.set_face(hit, "power")
    # camera rides alongside his face, slightly ahead and below, so sky and clouds stream behind him
    cam_t = bpy.data.objects.new("facetgt", None)
    bpy.context.collection.objects.link(cam_t)
    attach(cam_t, k.neck)
    cam_t.location = (0, 0, 0)
    path = []
    for fr in (0.0, 0.5, 1.0):
        y = y0 - speed * F * fr
        path.append((fr, (5.5, y - 7.0, 58.4), None))
    drone(path, F, lens=30, fstop=5.6, look=cam_t)
    for fc in bpy.context.scene.camera.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    light("SUN", (0, 0, 80), (R(35), 0, R(-60)), (1.0, 0.85, 0.65), 4.0)


def hooded(k, coat=(0.42, 0.43, 0.47)):
    """Hood up, face swallowed in shadow, two glowing eyes. Built in the neck's local space (head built at 1.5:
    centre z 0.86, half-size 0.9, face front y -0.9) so it follows the head's scale."""
    for fp in list(k.faces.values()):
        bpy.data.objects.remove(fp)
    if getattr(k, "hair", None):
        bpy.data.objects.remove(k.hair)
    k.faces = {}
    N = k.neck

    def local(o):
        o.parent = N
        o.matrix_parent_inverse.identity()
        return o
    hm = rbx2.mat("hoodg", coat, 0.85, kind="cloth")
    local(rbx2.rbox((2.25, 2.2, 2.2), (0, 0.18, 0.95), hm, None, 0.55))
    local(rbx2.rbox((1.95, 0.5, 0.5), (0, -0.92, 1.72), hm, None, 0.2))         # brim shading the face
    local(rbx2.rbox((1.55, 0.06, 1.35), (0, -0.93, 0.8), m("void", (0.0, 0.0, 0.0), 1.0), None, 0.25))
    eye = m("eyeglow", (0.75, 0.9, 1.0), 0.3, emit=80)
    eyes = [local(ball(0.12, (sx, -0.98, 0.95), eye, 1, scale=(1.6, 0.4, 0.7))) for sx in (-0.33, 0.33)]
    return eyes


def street_lamp(x, y, arm=1.0, col=(0.8, 0.88, 1.0), e=4500):
    """Single lamp post with a lantern and a real downward pool of light."""
    k = m("iron", (0.12, 0.12, 0.14), 0.4)
    town4.cyl(0.45, 0.6, (x, y, 0.6), k, 12)
    town4.cyl(0.16, 10, (x, y, 5.3), k, 10)
    box((2.2 * abs(arm), 0.16, 0.16), (x + arm * 1.0, y, 10.2), k, 0.03)
    box((0.9, 0.9, 0.9), (x + arm * 2.0, y, 9.6), k, 0.1)
    ball(0.38, (x + arm * 2.0, y, 9.35), m("lantern", (1.0, 0.97, 0.9), 0.3, emit=25), 2)
    sp = light("SPOT", (x + arm * 2.0, y, 9.1), (0, 0, 0), col, e, 62)
    sp.data.shadow_soft_size = 0.4
    return sp


def gray_street(F):
    """The gray-coat street at dusk: dark, cold, hazy; him under his lamp. Returns (g, gx, gy, head_point)."""
    town5.overcast(sun=0.25, sky=(0.12, 0.15, 0.26), strength=0.2, exposure=-1.2)
    quality(volume=0.012, vol_col=(0.72, 0.78, 0.9))
    town5.street(-30, 120)
    gy, gx = 34, -10.2
    clear_area(-8.6, gy, 9)
    clear_area(-8.6, gy - 10, 5)
    g = Z.gray_coat((gx, gy, 0.55), 0)
    hooded(g)
    g.pose(1, head=(-6, 0, 0))
    street_lamp(gx - 1.9, gy + 0.2, arm=1.0, e=9000)
    light("SPOT", (gx, gy + 7, 9), (R(-48), 0, R(180)), (0.65, 0.75, 1.0), 1800, 35)
    return g, gx, gy, g.head_pt()


def s16(kit, F):
    """In the crowd that day, a man in a long gray coat was watching me.
    Hooded gray coat under a street lamp, eyes glowing; walkers pass single file; slow arc in to his eyes."""
    g, gx, gy, hp = gray_street(F)
    for i in range(6):
        y_start = gy - 8 + i * 6.0
        p = Z.extra(i, (-6.6, y_start, 0.55), 180, name=f"cr{i}")
        p.walk(1, F, (-6.6, y_start, 0.55), (-6.6, y_start + 26.0, 0.55), cadence=11)
    keys = [(0.0, (5.0, gy - 42, 7.0), (gx, gy, hp.z - 0.4)), (0.3, (3.0, gy - 28, 6.0), (gx, gy, hp.z - 0.3)),
            (0.6, (0.0, gy - 16, 5.2), (gx, gy, hp.z - 0.2)), (0.85, (-3.6, gy - 8.5, 4.8), (gx, gy, hp.z - 0.15)),
            (1.0, (-5.6, gy - 5.2, hp.z - 0.1), (gx, gy, hp.z - 0.1))]
    drone(keys, F, lens=45, fstop=2.8)


def s17(kit, F):
    """When I looked again, he was gone. Same close frame; a walker crosses right in front of the lens;
    when they clear, the spot under the lamp is empty."""
    g, gx, gy, hp = gray_street(F)
    cam = (-5.6, gy - 5.2, hp.z - 0.1)
    w = Z.extra(3, (-9.5, gy - 3.0, 0.55), 90, name="wipe")
    w.walk(1, F, (-12.5, gy - 3.2, 0.55), (3.0, gy - 3.2, 0.55), cadence=9, run=True)
    gone = int(F * 0.45)
    for o in [o for o in bpy.data.objects if o.name.startswith("gray") or (o.parent and o.parent.name.startswith("gray"))] + \
            [c for c in g.root.children_recursive]:
        o.hide_render = False; o.keyframe_insert("hide_render", frame=gone - 1)
        o.hide_render = True; o.keyframe_insert("hide_render", frame=gone)
    drone([(0.0, cam, (gx, gy, hp.z - 0.1)), (1.0, (-5.4, gy - 5.6, hp.z - 0.05), (gx, gy, hp.z - 0.3))],
          F, lens=45, fstop=2.8)


# ------------------------------------------------------------------ acting helpers
def scratch(k, f0, f1, side="r", base=None):
    """Confused head scratch: hand up behind the head, elbow pumping, head tilted."""
    base = base or {}
    for n, f in enumerate(range(f0, f1, 4)):
        e = 50 if n % 2 else 78
        kw = dict(base)
        if side == "r":
            kw.update(arm_r=(-150, 0, 28), el_r=e)
        else:
            kw.update(arm_l=(-150, 0, 28), el_l=e)
        kw["head"] = (6, 14 if side == "r" else -14, 0)
        k.pose(f, **kw)


def bubble(k, f_in, f_pop, kind, side=1):
    """Thought bubble with the memory inside floats out of the head and POPS."""
    hp = k.head_pt()
    hub = piv((hp.x + side * 1.2, hp.y - 0.2, hp.z + 1.3), None, f"bub_{kind}")
    wm = m("bubw", (1.0, 1.0, 1.0), 0.3, emit=1.2)
    attach(ball(1.15, (hp.x + side * 1.2, hp.y - 0.2, hp.z + 1.3), wm, 2, scale=(1.0, 0.35, 0.85)), hub)
    for t, rr in ((0.35, 0.22), (0.65, 0.32)):
        attach(ball(rr, (hp.x + side * 1.2 * t, hp.y - 0.2, hp.z + 0.45 + 0.6 * t), wm, 1), hub)
    cx, cy, cz = hp.x + side * 1.2, hp.y - 0.62, hp.z + 1.3
    if kind == "cat":
        fur = m("catfur", (1.0, 0.6, 0.2), 0.6)
        attach(ball(0.42, (cx, cy, cz), fur, 2), hub)
        for sx in (-0.25, 0.25):
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.17, depth=0.35, location=(cx + sx, cy, cz + 0.45))
            o = bpy.context.object; o.data.materials.append(fur); attach(o, hub)
            attach(ball(0.06, (cx + sx * 0.6, cy - 0.38, cz + 0.08), m("cateye", (0.05, 0.05, 0.05), 0.3), 1), hub)
    elif kind == "code":
        t = Z.text3d("4-7-2", (cx, cy, cz), 0.62, (0.15, 0.2, 0.45), emit=0.1)
        attach(t, hub)
    elif kind == "burger":
        for dz, r_, h_, col in ((-0.25, 0.55, 0.22, (0.85, 0.55, 0.25)), (0.0, 0.58, 0.16, (0.35, 0.18, 0.1)),
                                (0.12, 0.6, 0.06, (0.3, 0.75, 0.25)), (0.32, 0.55, 0.3, (0.9, 0.6, 0.28))):
            attach(town4.cyl(r_, h_, (cx, cy, cz + dz), m(f"bg{col[0]}", col, 0.6), 16, (R(90), 0, 0)), hub)
    hub.scale = (0.01,) * 3; hub.keyframe_insert("scale", frame=max(1, f_in - 1))
    hub.scale = (1.08,) * 3; hub.keyframe_insert("scale", frame=f_in + 4)
    hub.scale = (1.0,) * 3; hub.keyframe_insert("scale", frame=f_in + 7)
    hub.location.z -= 0.6; hub.keyframe_insert("location", frame=f_in)
    hub.location.z += 1.0; hub.keyframe_insert("location", frame=f_pop)
    hub.scale = (1.3,) * 3; hub.keyframe_insert("scale", frame=f_pop)
    hub.scale = (0.01,) * 3; hub.keyframe_insert("scale", frame=f_pop + 2)
    burst((cx, cy + 0.3, cz + 0.4), f_pop, (1.0, 1.0, 1.0), 14, 2.2)
    return hub


def burst(c, f, col, n=20, r=3.0, seed=5):
    gm = m(f"burst{col[0]:.1f}", col, 0.3, emit=30)
    rng = random.Random(seed)
    for _ in range(n):
        sp = ball(0.1, c, gm, 1)
        sp.scale = (0, 0, 0); sp.keyframe_insert("scale", frame=max(1, f - 1))
        sp.scale = (1, 1, 1); sp.keyframe_insert("scale", frame=f)
        sp.keyframe_insert("location", frame=f)
        a, e = rng.uniform(0, 6.283), rng.uniform(-0.8, 1.0)
        sp.location = (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r * 0.5, c[2] + e * r)
        sp.keyframe_insert("location", frame=f + 10)
        sp.scale = (0, 0, 0); sp.keyframe_insert("scale", frame=f + 12)


def sunny():
    town5.overcast(sun=3.0)
    quality(volume=0.001)
    light("SUN", (0, 0, 50), (R(50), 0, R(-35)), (1.0, 0.92, 0.8), 3.0)


def warm_room():
    """Extra warm key + cool rim for interiors (scene-wide warmth)."""
    quality()
    light("AREA", (-14, -14, 12), (R(55), 0, R(-45)), (1.0, 0.72, 0.45), 2500, 10)
    light("AREA", (12, 12, 10), (R(-55), 0, R(140)), (0.55, 0.7, 1.0), 900, 8)


# ------------------------------------------------------------------ scene 1: the rule
def s02(kit, F):
    """But every time you use it, you forget something. Girl blasts a fireball across the square; a thought
    bubble with her cat floats out and pops; she freezes, then scratches her head."""
    sunny()
    town5.street(-30, 110)
    clear_area(0, 30, 8)
    g = Z.extra(2, (0, 30, 0), -25, name="firegirl")
    g.set_face(1, "determined")
    g.pose(1, arm_r=(40, 0, 20), el_r=60, chest=(0, 0, -15), leg_l=-12, leg_r=10)       # wind up
    g.pose(9, arm_r=(-95, 0, 8), el_r=0, chest=(8, 0, 12), leg_l=-22, leg_r=16, kn_r=20)  # THROW (stretch)
    g.pose(13, arm_r=(-85, 0, 8), el_r=6, chest=(4, 0, 8), leg_l=-18, leg_r=12)          # settle
    g.set_face(9, "yell")
    fb = ball(0.55, (0.9, 28.6, 4.0), m("fireball", (1.0, 0.45, 0.08), 0.3, emit=40), 2)
    fb.scale = (0, 0, 0); fb.keyframe_insert("scale", frame=8)
    fb.scale = (1, 1, 1); fb.keyframe_insert("scale", frame=9)
    fb.keyframe_insert("location", frame=9)
    fb.location = (16, 10, 4.6); fb.keyframe_insert("location", frame=24)
    bpy.ops.object.light_add(type="POINT", location=(0, 0, 0)); fl = bpy.context.object
    fl.data.color = (1, 0.5, 0.15); fl.data.energy = 900; fl.parent = fb
    bubble(g, 20, 40, "cat")
    g.set_face(20, "neutral")
    g.set_face(42, "shocked"); g.set_face(50, "squint")
    g.pose(42, chest=(-6, 0, 0), arm_r=(0, 0, 6))
    scratch(g, 48, F)
    hp = g.head_pt()
    drone([(0.0, (7.5, 21, 3.4), (0, 30, 3.6)), (0.3, (5.0, 22.5, 4.0), (0.5, 30, 4.4)),
           (0.6, (3.0, 22.6, 5.6), (0.6, 30, hp.z + 0.4)), (1.0, (2.4, 23.2, 5.4), (0.4, 30, hp.z - 0.2))],
          F, lens=30, fstop=3.2)


def s03(kit, F):
    """Little powers... your locker code. Dev snaps, his book zips to his hand; '4-7-2' bubble pops; he spins
    the lock, nothing; scratches his head and leans in squinting."""
    Z.hallway()
    warm_room()
    dev = Z.extra(1, (9.6, 0, 0), 0, "dev")
    dev.set_face(1, "smirk")
    dev.pose(1, arm_r=(-120, 0, 30), el_r=40)
    dev.pose(5, arm_r=(-140, 0, 34), el_r=20)                 # snap!
    bk = box((1.0, 1.4, 0.3), (0, -10, 3.5), m("book", (0.2, 0.4, 0.85), 0.5), 0.05)
    bk.keyframe_insert("location", frame=5)
    bk.location = (10.9, -0.6, 3.3); bk.keyframe_insert("location", frame=13)
    dev.pose(13, arm_l=(-60, 0, 10), el_l=50, arm_r=(0, 0, 6))
    bubble(dev, 16, 32, "code", side=-1)
    dev.place(36, None, 0); dev.place(40, None, 20); dev.place(54, None, 20); dev.place(58, None, 0)
    lk = town4.cyl(0.3, 0.2, (11.2, 0.7, 4.2), m("lock", (0.75, 0.75, 0.78), 0.3), 16, (0, R(90), 0))
    lk.keyframe_insert("rotation_euler", frame=36)
    lk.rotation_euler.x = R(540); lk.keyframe_insert("rotation_euler", frame=48)
    dev.pose(36, arm_l=(-20, 0, 75), el_l=10, chest=(0, -8, 0), arm_r=(-60, 0, 10), el_r=50, head=(0, 0, -35))
    dev.set_face(36, "determined"); dev.set_face(50, "shocked"); dev.set_face(56, "squint")
    scratch(dev, 54, F, side="r", base=dict(chest=(6, 0, 0)))
    hp = dev.head_pt()
    drone([(0.0, (3.0, -11, 5.2), (9.6, 0, 4.4)), (0.45, (8.0, -7.0, 5.0), (10.6, 0.4, 4.3)),
           (1.0, (9.2, -5.8, hp.z + 0.2), (9.9, 0, hp.z - 0.2))], F, lens=30, fstop=3.0)


def s04(kit, F):
    """What you had for lunch. Rio stares at his empty tray; a burger bubble pops; he shrugs."""
    Z.cafeteria()
    warm_room()
    clear_area(-13, -8.9, 1.2)
    box((2.2, 1.6, 0.15), (-13, -7.9, 3.1), m("tray", (0.95, 0.6, 0.25), 0.5), 0.03)
    rio = Z.extra(0, (-13, -4.8, 0), 0, "rio")
    Z.sit(rio, 1)
    seat = dict(leg_l=-85, leg_r=-85, kn_l=85, kn_r=85)
    rio.pose(1, head=(25, 0, 0), **seat)
    rio.set_face(1, "squint")
    bubble(rio, 2, 13, "burger")
    rio.pose(14, head=(-4, 10, 0), arm_l=(-30, 0, 55), arm_r=(-30, 0, 55), el_l=70, el_r=70, chest=(-6, 0, 0), **seat)
    rio.set_face(14, "sad")
    hp = rio.head_pt()
    drone([(0.0, (-11.6, -12.8, 6.4), (-13, -6, hp.z - 0.6)), (1.0, (-12.2, -11.2, 6.1), (-13, -5.5, hp.z - 0.1))],
          F, lens=36, fstop=2.8)


def s05(kit, F):
    """Big powers cost big things. A huge shape streaks overhead, the street goes dim for a beat, people look up."""
    sunny()
    town5.street(-30, 110)
    sun = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    pas = int(F * 0.45)
    for sn in sun:
        e = sn.data.energy
        for f, v in ((pas - 8, e), (pas, e * 0.35), (pas + 10, e)):
            sn.data.energy = v; sn.data.keyframe_insert("energy", frame=f)
    k = Z.kai((0, 0, 0), 0)
    k.root.rotation_euler = (R(78), 0, R(-90)); k.root.keyframe_insert("rotation_euler", frame=1)
    k.pose(1, arm_l=(0, 0, 170), arm_r=(0, 0, 170), head=(-45, 0, 0))
    k.place(1, (-34, 16, 13)); k.place(F, (44, 16, 10))
    for fc in k.root.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    Z.aura(k, 1, F, (0.4, 0.9, 1.0), 14)
    for i, (x, y) in enumerate([(-8.5, 18), (8.6, 22), (-8.0, 30), (8.4, 34), (-8.6, 42)]):
        p = Z.extra(i, (x, y, 0.55), 180 if i % 2 else 0)
        p.set_face(1, "neutral")
        p.pose(pas + 2, head=(-40, 0, 0))
        p.set_face(pas + 2, "shocked")
    drone([(0.0, (1.5, 3, 1.4), None), (1.0, (2.5, 4, 1.6), None)], F, lens=24, fstop=8, look=k.chest)


# ------------------------------------------------------------------ scene 2: the legend
def s06(kit, F):
    """Mine is the biggest anyone's ever seen. They call me Zero. Kai drops onto a rooftop, squash-lands,
    rises, aura ignites; smirk on 'Zero'; camera low hero angle then up to his face."""
    Z.dusk()
    quality(volume=0.002, vol_col=(1.0, 0.8, 0.65))
    town5.street(-30, 110)
    Z.rooftop(0, 20, 24)
    k = Z.kai((0, 20, 38), 0)
    land = 10
    k.place(1, (0, 20, 40)); k.place(land, (0, 20, 24))
    k.pose(1, arm_l=(0, 0, 60), arm_r=(0, 0, 60), leg_l=-20, leg_r=10)
    k.pose(land, kn_l=70, kn_r=70, leg_l=-60, leg_r=-30, chest=(35, 0, 0), arm_l=(-20, 0, 40), arm_r=(-20, 0, 40))
    k.place(land + 2, (0, 20, 23.3))
    k.place(land + 14, (0, 20, 24))
    k.pose(land + 14, arm_l=(0, 0, 10), arm_r=(0, 0, 10), head=(-4, 0, 0))
    burst((0, 20, 24.3), land, (1.0, 0.9, 0.7), 18, 3.5)
    ig = int(F * 0.4)
    Z.aura(k, ig, F)
    k.pose(ig, arm_l=(10, 0, 30), arm_r=(10, 0, 30), chest=(-6, 0, 0), head=(-8, 0, 0))
    k.set_face(1, "determined"); k.set_face(ig, "neutral"); k.set_face(int(F * 0.7), "smirk")
    k.set_face(int(F * 0.86), "power")
    light("AREA", (6, 12, 30), (R(70), 0, R(35)), (1.0, 0.62, 0.35), 3000, 6)
    light("AREA", (-6, 26, 32), (R(-60), 0, R(200)), (0.4, 0.8, 1.0), 2500, 5)
    hp = Z.Vector((0, 20, 24 + 4.6)) if hasattr(Z, "Vector") else Vector((0, 20, 28.6))
    drone([(0.0, (2.5, 5, 24.8), (0, 20, 32)), (0.35, (2.8, 7, 25.0), (0, 20, 27.5)),
           (0.65, (1.4, 11.5, 27.0), (0, 20, 28.2)), (1.0, (0.5, 15.2, 28.7), (0, 20, 28.6))], F, lens=30, fstop=3.0)


def tsunami(y):
    hub = piv((0, y, 0), None, "wave")
    wm = m("wave", (0.04, 0.36, 0.48), 0.06, emit=0.12)
    attach(box((260, 34, 130), (0, y + 17, 65), wm, 2.0), hub)
    attach(town4.cyl(24, 260, (0, y - 6, 118), wm, 32, (0, R(90), 0)), hub)
    attach(box((260, 4, 6), (0, y - 1, 3), m("wavefoot", (0.85, 0.95, 1.0), 0.4, emit=0.6), 1.5), hub)
    foam = m("foam", (0.92, 0.97, 1.0), 0.4, emit=0.4)
    r = random.Random(4)
    for i in range(70):
        attach(ball(r.uniform(2.5, 6.0), (r.uniform(-120, 120), y - 22 + r.uniform(-6, 6), 128 + r.uniform(-14, 10)),
                    foam, 1), hub)
    return hub


def s08(kit, F):
    """I've stopped a flood with one hand. A tsunami ten times the buildings towers over the town; camera on the
    ground looking up; tiny Kai plants his feet, palm up; the wave slams into an invisible wall and freezes."""
    town5.overcast(sun=1.4, sky=(0.35, 0.45, 0.6), strength=0.5, exposure=-0.6)
    quality(volume=0.0012, vol_col=(0.75, 0.85, 0.95))
    town5.street(-30, 60)
    light("SUN", (0, 0, 50), (R(-60), 0, 0), (1.0, 0.85, 0.65), 2.5)
    k = Z.kai((0, 12, 0), 180)
    hit = int(F * 0.42)
    w = tsunami(0)
    w.location.y = 120; w.keyframe_insert("location", frame=1)
    w.location.y = 60; w.keyframe_insert("location", frame=hit)
    w.location.y = 63; w.keyframe_insert("location", frame=hit + 4)
    k.pose(1, arm_r=(-20, 0, 10), leg_l=-6, leg_r=6)
    k.set_face(1, "neutral")
    k.pose(hit - 6, arm_r=(-100, 0, 0), el_r=0, leg_l=-20, leg_r=22, kn_l=15, chest=(8, 0, 0))
    k.pose(hit, arm_r=(-92, 0, 0), el_r=0, leg_l=-22, leg_r=24, kn_l=22, chest=(14, 0, 0))     # impact squash
    k.pose(hit + 6, arm_r=(-95, 0, 0), el_r=0, leg_l=-20, leg_r=22, kn_l=15, chest=(6, 0, 0))
    k.set_face(hit - 6, "determined")
    Z.aura(k, hit - 4, F)
    wall = box((260, 0.3, 110), (0, 52, 55), m("forcewall", (0.4, 0.9, 1.0), 0.2, emit=1.2), 0)
    wall.scale = (1, 1, 0.0); wall.keyframe_insert("scale", frame=hit - 1)
    wall.scale = (1, 1, 1); wall.keyframe_insert("scale", frame=hit)
    wall.scale = (1, 1, 0.0); wall.keyframe_insert("scale", frame=hit + 5)
    foam = m("spray", (0.9, 0.97, 1.0), 0.4, emit=0.5)
    r = random.Random(9)
    for i in range(60):                      # spray thrown up at impact, then hanging in the air
        sp = ball(r.uniform(0.6, 2.0), (r.uniform(-60, 60), 53, r.uniform(2, 30)), foam, 1)
        sp.scale = (0, 0, 0); sp.keyframe_insert("scale", frame=hit - 1)
        sp.scale = (1, 1, 1); sp.keyframe_insert("scale", frame=hit + 1)
        sp.keyframe_insert("location", frame=hit + 1)
        sp.location.z += r.uniform(8, 25); sp.location.y -= r.uniform(1, 6)
        sp.keyframe_insert("location", frame=hit + 8)
        sp.location.z += 0.5; sp.keyframe_insert("location", frame=F)
    drone([(0.0, (2.0, 2.0, 1.0), (0, 100, 95)), (0.4, (1.6, 4.0, 1.2), (0, 60, 70)),
           (0.66, (1.4, 6.5, 1.6), (0, 30, 18)), (0.83, (6.0, 11.0, 3.4), (0, 12, 4.4)),
           (1.0, (3.8, 17.2, 4.6), (0, 12, 4.6))], F, lens=18, fstop=8)


def s09(kit, F):
    """Last week, I moved a mountain three feet to the left. It was in the way. Wide: tiny Kai, huge mountain;
    finger flick, mountain slides with dust; camera swoops in to his deadpan face."""
    town5.overcast(sun=3.0)
    quality(volume=0.0015, vol_col=(0.85, 0.9, 1.0))
    box((900, 900, 1), (0, 0, -0.5), m("lawn5", (0.42, 0.75, 0.28), 0.9, "grass", scale=0.3), 0)
    town4.hills(random.Random(2))
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=60, depth=70, location=(10, 160, 34))
    mt = bpy.context.object; mt.data.materials.append(m("mount", (0.45, 0.5, 0.58), 0.9))
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=16, depth=19, location=(10, 160, 60))
    cap = bpy.context.object; cap.data.materials.append(m("snowcap", (0.97, 0.97, 1.0), 0.8))
    fl0, fl1 = int(F * 0.22), int(F * 0.5)
    for o in (mt, cap):
        o.keyframe_insert("location", frame=fl0)
        o.location.x -= 30; o.keyframe_insert("location", frame=fl1)
        o.location.x += 1.5; o.keyframe_insert("location", frame=fl1 + 5)
    dust = m("dust", (0.85, 0.8, 0.7), 0.9)
    r = random.Random(3)
    for i in range(40):
        d = ball(r.uniform(4, 9), (r.uniform(-50, 70), 140 + r.uniform(-15, 15), r.uniform(0, 8)), dust, 1)
        d.scale = (0, 0, 0); d.keyframe_insert("scale", frame=fl0)
        d.scale = (1, 1, 0.7); d.keyframe_insert("scale", frame=fl0 + 10)
        d.scale = (1.4, 1.4, 1.0); d.keyframe_insert("scale", frame=F)
    k = Z.kai((0, 10, 0), 180)
    k.pose(1, arm_r=(-90, 0, 0), el_r=20)
    k.pose(fl0 - 3, arm_r=(-90, 0, 40), el_r=0)
    k.pose(fl0, arm_r=(-90, 0, -15), el_r=0)                         # flick
    k.pose(fl0 + 4, arm_r=(-88, 0, -10), el_r=0)
    k.pose(int(F * 0.6), arm_r=(0, 0, 6))
    k.place(int(F * 0.58), None, 180); k.place(int(F * 0.64), None, 0)
    k.set_face(1, "neutral"); k.set_face(int(F * 0.66), "deadpan" if "deadpan" in k.faces else "neutral")
    k.set_face(int(F * 0.88), "smirk")
    hp = k.head_pt()
    drone([(0.0, (-5, -4, 3.0), (5, 120, 30)), (0.45, (-3.5, 1, 3.4), (5, 120, 22)),
           (0.62, (0.0, 4.4, 4.8), (0, 10, 4.6)), (1.0, (0.3, 5.6, 4.7), (0, 10, 4.6))], F, lens=26, fstop=4.5)


# ------------------------------------------------------------------ scene 3: the cost (night, lonely)
def lonely_room(lamp=True):
    Z.apartment(lights_on=lamp)
    quality()
    sc = bpy.context.scene
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.08
    for o in bpy.data.objects:                     # kill the room's warm fill: night, one lamp, moon
        if o.type == "LIGHT" and o.data.type == "AREA":
            o.data.energy *= 0.12
    light("AREA", (2, 12, 9), (R(-75), 0, 0), (0.45, 0.6, 1.0), 2200, 12)       # moonlight through the window


def s10(kit, F):
    """I don't remember my birthday. Kai alone at a little table, one lit candle on a cake he doesn't
    understand; slow push over the cake to his face."""
    lonely_room()
    box((4, 4, 0.3), (0, 2, 2.9), m("tablew", (0.7, 0.5, 0.3), 0.6, "plank"), 0.05)
    town4.cyl(0.25, 2.8, (0, 2, 1.4), m("tableleg", (0.4, 0.28, 0.16), 0.6), 10)
    town4.cyl(1.0, 0.9, (-0.6, 1.4, 3.5), m("cake", (0.98, 0.85, 0.9), 0.6), 24)
    town4.cyl(0.06, 0.6, (-0.6, 1.4, 4.25), m("candle", (0.9, 0.9, 1.0), 0.5), 8)
    ball(0.1, (-0.6, 1.4, 4.65), m("flame", (1.0, 0.6, 0.2), 0.3, emit=40), 1, scale=(1, 1, 1.7))
    bpy.ops.object.light_add(type="POINT", location=(-0.6, 1.4, 4.9))
    c = bpy.context.object; c.data.energy = 120; c.data.color = (1, 0.65, 0.35); c.data.shadow_soft_size = 0.2
    box((1.8, 1.8, 1.9), (0, 5.2, 0.95), m("stool", (0.45, 0.3, 0.18), 0.6, "plank"), 0.1)
    k = Z.kai((0, 5.2, 0), 0)
    Z.sit(k, 1)
    seat = dict(leg_l=-85, leg_r=-85, kn_l=85, kn_r=85)
    k.pose(1, arm_l=(-40, 0, 6), arm_r=(-40, 0, 6), head=(12, 0, 0), **seat)
    k.set_face(1, "neutral"); k.set_face(int(F * 0.45), "sad")
    k.pose(int(F * 0.5), arm_l=(-50, 0, 6), arm_r=(-50, 0, 6), head=(20, 8, 0), **seat)
    hp = k.head_pt()
    drone([(0.0, (-0.4, -3.5, 5.0), (-0.6, 1.4, 4.2)), (1.0, (0.2, 0.6, hp.z + 0.2), (0, 5.2, hp.z))],
          F, lens=32, fstop=2.5)


def s11(kit, F):
    """Or my mom's voice. Or my dog's name. Insert on the photo (faces blurred away) -> his teary face;
    an empty dog bowl at his feet."""
    lonely_room()
    k = Z.kai((0, 0, 0), 0)
    k.pose(1, arm_l=(-70, 0, 10), arm_r=(-70, 0, 10), el_l=40, el_r=40, head=(20, 0, 0))
    k.set_face(1, "sad"); k.set_face(int(F * 0.55), "cry")
    k.pose(int(F * 0.6), arm_l=(-68, 0, 10), arm_r=(-68, 0, 10), el_l=44, el_r=44, head=(16, -8, 0))
    fr = box((2.6, 0.2, 2.0), (0, -2.6, 3.2), m("photoframe", (0.45, 0.3, 0.18), 0.6), 0.05); attach(fr, k.chest)
    ph = box((2.2, 0.22, 1.6), (0, -2.65, 3.2), m("photo", (0.85, 0.82, 0.75), 0.9, emit=0.2), 0); attach(ph, k.chest)
    for dx, col in ((-0.5, (0.75, 0.55, 0.5)), (0.5, (0.6, 0.6, 0.7)), (0.0, (0.7, 0.6, 0.45))):
        b = ball(0.38, (dx, -2.78, 3.25), m(f"blur{col[0]}", col, 0.9, emit=0.3), 2, scale=(1, 0.15, 1.3))
        attach(b, k.chest)
    town4.cyl(0.8, 0.4, (1.6, -2.4, 0.2), m("dogbowl", (0.85, 0.2, 0.2), 0.4), 20)
    Z.text3d("REX", (1.6, -3.21, 0.22), 0.25, (1, 1, 1), 0.2)
    hp = k.head_pt()
    drone([(0.0, (0.3, -6.0, 3.6), (0, -2.6, 3.3)), (0.45, (0.3, -6.2, 3.8), (0, -2.6, 3.4)),
           (1.0, (0.5, -5.6, hp.z), (0, 0, hp.z))], F, lens=48, fstop=2.2)


def s12(kit, F):
    """Heroes pay. That's the deal. Wide silhouette at the night window, back to camera, city lights below."""
    lonely_room(lamp=False)
    k = Z.kai((2, 11, 0), 180)
    k.pose(1, arm_l=(0, 0, 4), arm_r=(0, 0, 4), head=(-4, 0, 0))
    k.pose(int(F * 0.6), arm_l=(0, 0, 4), arm_r=(0, 0, 4), head=(8, 0, 0))
    drone([(0.0, (-3, -7, 6.5), (2, 12, 6.0)), (1.0, (-1.0, -3.5, 6.0), (2, 12, 6.0))], F, lens=28, fstop=4)


# ------------------------------------------------------------------ scene 4: power gone (flat grey morning)
def grey_room():
    Z.apartment(lights_on=False)
    quality()
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "AREA":
            o.data.color = (0.8, 0.84, 0.9)
    for o in bpy.data.objects:
        if o.name.startswith("nightwin"):
            o.data.materials[0] = m("greywin", (0.75, 0.8, 0.88), 0.3, emit=1.5)
    light("AREA", (2, 12, 9), (R(-75), 0, 0), (0.85, 0.88, 0.95), 1800, 12)


def s13(kit, F):
    """Then, one morning, I woke up... CUT 1: close on his sleeping face on the pillow. CUT 2 (the jolt): he snaps
    upright, arms flung, eyes wide, a '!' pops over his head."""
    grey_room()
    k = Z.kai((-11, 2.8, 3.9), 0)
    up = int(F * 0.42)
    k.root.rotation_euler.x = R(-90); k.root.keyframe_insert("rotation_euler", frame=1)
    k.root.keyframe_insert("rotation_euler", frame=up - 1)
    k.root.rotation_euler.x = R(14); k.root.keyframe_insert("rotation_euler", frame=up + 3)     # overshoot
    k.root.rotation_euler.x = 0; k.root.keyframe_insert("rotation_euler", frame=up + 8)
    k.place(1, (-11, 2.8, 3.9)); k.place(up - 1, (-11, 2.8, 3.9)); k.place(up + 3, (-11, 2.0, 1.8))
    k.pose(1, arm_l=(0, 0, 8), arm_r=(0, 0, 8))
    k.pose(up - 1, arm_l=(0, 0, 8), arm_r=(0, 0, 8))
    k.pose(up + 3, leg_l=-85, leg_r=-85, arm_l=(-40, 0, 70), arm_r=(-40, 0, 70), el_l=30, el_r=30, head=(-8, 0, 0))
    k.pose(up + 9, leg_l=-85, leg_r=-85, arm_l=(-30, 0, 50), arm_r=(-30, 0, 50), el_l=40, el_r=40)
    k.set_face(1, "blink"); k.set_face(up, "shocked"); k.set_face(up + 16, "squint")
    ex = Z.text3d("!", (-11, 1.8, 8.6), 1.6, (1.0, 0.85, 0.2), emit=2.0, rot=(R(90), 0, R(60)))
    ex.scale = (0, 0, 0); ex.keyframe_insert("scale", frame=up + 1)
    ex.scale = (1.3, 1.3, 1.3); ex.keyframe_insert("scale", frame=up + 4)
    ex.scale = (1, 1, 1); ex.keyframe_insert("scale", frame=up + 7)
    bpy.context.view_layer.update()
    hp = k.head_pt()
    Z.cuts([(1, (-11, 2.4, 14.0), (-11, 4.0, 3.8), 26),
            (up, (-5.6, -3.4, 6.4), (-11, 2.0, 5.6), 30)], fstop=3.5)


def s14(kit, F):
    """and my power was gone. Close on his raised hand: a tiny spark flickers and dies -> his eyes go wide."""
    grey_room()
    k = Z.kai((0, 0, 0), 0)
    k.pose(1, arm_r=(-150, 0, 20), el_r=70, chest=(-4, 0, 0), head=(-10, 0, 0))
    k.set_face(1, "determined")
    bpy.context.view_layer.update()
    hand = k.arm["R"][1]
    sp = ball(0.2, (0, 0, 0), m("tinyspark", (0.5, 0.95, 1.0), 0.2, emit=40), 1)
    sp.location = hand.matrix_world @ Vector((0, 0, -2.0))
    for f, s_ in ((1, 0.0), (6, 1.0), (9, 0.3), (12, 0.9), (15, 0.2), (18, 0.5), (21, 0.0), (F, 0.0)):
        sp.scale = (s_,) * 3; sp.keyframe_insert("scale", frame=f)
    k.set_face(22, "shocked")
    k.pose(22, arm_r=(-150, 0, 20), el_r=70, chest=(6, 0, 0), head=(4, 0, 0))
    k.pose(26, arm_r=(-140, 0, 20), el_r=60, chest=(8, 0, 0), head=(6, 0, 0))
    hp = k.head_pt()
    drone([(0.0, (1.2, -3.4, 6.2), tuple(sp.location)), (0.42, (1.0, -3.6, 6.1), tuple(sp.location)),
           (0.6, (0.4, -4.4, hp.z + 0.1), (0, 0, hp.z)), (1.0, (0.3, -3.8, hp.z), (0, 0, hp.z))], F, lens=40,
          fstop=2.4)


def s15(kit, F):
    """No glow. No spark. I couldn't even lift my backpack. Side-on, full body: he grabs the bag, leans back and
    heaves, shaking; it does not move an inch; his grip slips and he flies back onto his butt."""
    grey_room()
    Z.backpack(0.0, -1.8)
    k = Z.kai((0, 0.4, 0), 0)
    k.set_face(1, "determined")
    grab = 8
    slip = int(F * 0.7)
    k.pose(1, arm_l=(-20, 0, 8), arm_r=(-20, 0, 8))
    k.pose(grab, arm_l=(-70, 0, 6), arm_r=(-70, 0, 6), el_l=10, el_r=10, chest=(40, 0, 0), kn_l=30, kn_r=30)
    for n, f in enumerate(range(grab + 4, slip, 3)):                 # heave: lean BACK, shaking
        sh = 3 if n % 2 else -3
        k.pose(f, arm_l=(-60, 0, 6), arm_r=(-60, 0, 6), el_l=0, el_r=0, chest=(-14 + sh, sh, 0),
               leg_l=-25, leg_r=8, kn_l=35, kn_r=15, head=(-12, sh * 2, 0))
    k.set_face(grab + 4, "angry"); k.set_face(int(F * 0.45), "yell")
    k.place(slip, (0, 0.4, 0)); k.place(slip + 4, (0, 2.6, -1.0)); k.place(slip + 7, (0, 2.8, -1.65))
    k.pose(slip + 4, arm_l=(-120, 0, 60), arm_r=(-120, 0, 60), chest=(-35, 0, 0), leg_l=-70, leg_r=-60, head=(-20, 0, 0))
    k.pose(slip + 7, arm_l=(-20, 0, 50), arm_r=(-20, 0, 50), chest=(-12, 0, 0), leg_l=-85, leg_r=-85, kn_l=25, kn_r=25)
    k.set_face(slip, "shocked"); k.set_face(slip + 10, "sad")
    Z.cuts([(1, (10.0, -1.6, 3.4), (0, -0.8, 2.6), 26), (slip + 2, (3.6, -3.6, 2.2), (0, 2.4, 2.6), 26)], fstop=3.5)


def night_city():
    Z.night()
    quality(volume=0.006, vol_col=(0.6, 0.65, 0.9))
    light("AREA", (-30, 40, 20), (R(80), 0, R(-90)), (1.0, 0.25, 0.3), 3000, 20)
    light("AREA", (30, 40, 20), (R(80), 0, R(90)), (0.3, 0.45, 1.0), 3000, 20)


def s18(kit, F):
    """And the second the world found out Zero was weak, a wall of TVs: ZERO MISSING?; people stop and stare."""
    night_city()
    town5.street(-30, 80)
    clear_area(0, 2, 10)
    scr = []
    for i, (x, z) in enumerate([(-4.2, 3.0), (0, 3.0), (4.2, 3.0), (-2.1, 6.4), (2.1, 6.4), (-6.3, 6.4), (6.3, 6.4)]):
        box((4, 2.4, 3.2), (x, 1.5, z), m("tvbox", (0.12, 0.12, 0.14), 0.5), 0.15)
        mt = m(f"tvscreen{i}", (0.2, 0.35, 0.8), 0.3, emit=3.0)
        scr.append(box((3.4, 0.1, 2.6), (x, 0.25, z), mt, 0))
        Z.text3d("ZERO\nMISSING?", (x, 0.15, z), 0.55, (1, 1, 1), 3.0)
    box((16, 1, 10), (0, 3.2, 4.5), m("shopback", (0.3, 0.25, 0.22), 0.8), 0)
    bpy.ops.object.light_add(type="AREA", location=(0, -1.5, 4.5)); L = bpy.context.object
    L.data.energy = 600; L.data.color = (0.45, 0.6, 1.0); L.data.size = 10
    L.rotation_euler = (R(-90), 0, 0)
    for f, v in ((1, 600), (12, 250), (14, 650), (40, 600), (43, 200), (45, 600)):
        L.data.energy = v; L.data.keyframe_insert("energy", frame=f)
    for i, x in enumerate((-4.5, 4.5)):
        p = Z.extra(i + 2, (x, -9, 0), 180)
        p.walk(1, int(F * 0.45), (x + (6 if i else -6), -9, 0), (x, -9, 0), cadence=11)
        p.pose(int(F * 0.5), head=(-6, 0, 0)); p.set_face(int(F * 0.5), "shocked")
    drone([(0.0, (0, -17, 4.4), (0, 2, 4.6)), (1.0, (0, -6.5, 4.6), (0, 1, 4.6))], F, lens=30, fstop=4)


def s19(kit, F):
    """everyone I'd ever beaten came looking. Masked hunters drop onto a rooftop one by one, squash-landing,
    red eyes lighting up; low angle."""
    night_city()
    town5.street(-30, 80)
    Z.rooftop(0, 30, 24)
    for i, x in enumerate((-7.5, -2.5, 2.5, 7.5)):
        y = 30 + (i % 2) * 3
        h = Z.hunter(i, (x, y, 40), 0)
        land = 3 + i * 7
        h.place(1, (x, y, 44)); h.place(land, (x, y, 24.0)); h.place(land + 2, (x, y, 23.6)); h.place(land + 7, (x, y, 24.0))
        h.pose(1, arm_l=(0, 0, 50), arm_r=(0, 0, 50))
        h.pose(land, kn_l=70, kn_r=70, leg_l=-55, leg_r=-55, chest=(35, 0, 0), arm_l=(-30, 0, 40), arm_r=(-30, 0, 40))
        h.pose(land + 8, arm_l=(0, 0, 18), arm_r=(0, 0, 18), head=(-6, 0, 0))
        burst((x, y, 24.2), land, (0.9, 0.9, 1.0), 10, 2.5, seed=i)
    drone([(0.0, (0, 13, 24.4), (0, 31, 29)), (1.0, (0, 17.5, 24.6), (0, 31, 28.2))], F, lens=24, fstop=8)


def s20(kit, F):
    """So I did the only thing left. I disappeared. Hood up, he walks away from us into the dark."""
    night_city()
    town5.street(-30, 90)
    clear_area(8.5, 17, 11)
    k = Z.kai((8.5, 10, 0.55), 180)
    up = int(F * 0.28)
    for o in hood_on(k):
        o.scale = (0.01,) * 3; o.keyframe_insert("scale", frame=up - 4)
        o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=up)
    k.pose(1, arm_l=(-150, 0, 20), arm_r=(-150, 0, 20), el_l=60, el_r=60)
    k.pose(up, arm_l=(0, 0, 6), arm_r=(0, 0, 6))
    k.walk(up + 2, F, (8.5, 10, 0.55), (8.5, 24, 0.55), cadence=13)
    drone([(0.0, (6.5, 3.5, 5.2), (8.5, 11, 4.6)), (1.0, (7.0, 6.5, 5.4), (8.5, 22, 4.0))], F, lens=32, fstop=3.5)


# ------------------------------------------------------------------ scene 7: new school (warm morning)
def school():
    Z.classroom()
    warm_room()


def hood_on(k, f=1):
    """Hood up: a dark shell built in the neck's local space (head built at 1.5: centre z 0.86, half 0.9,
    face front y -0.9) so it sits on the head; open at the front so the face shows. Hair goes away."""
    if getattr(k, "hair", None):
        bpy.data.objects.remove(k.hair)
        k.hair = None
    hm = rbx2.mat("kaihood", (0.1, 0.11, 0.15), 0.85, kind="cloth")
    parts = [rbx2.rbox((2.3, 1.75, 2.35), (0, 0.42, 1.0), hm, None, 0.5),
             rbx2.rbox((2.3, 0.5, 0.42), (0, -0.62, 1.95), hm, None, 0.15),
             rbx2.rbox((0.32, 0.6, 2.0), (-1.02, -0.62, 0.95), hm, None, 0.1),
             rbx2.rbox((0.32, 0.6, 2.0), (1.02, -0.62, 0.95), hm, None, 0.1)]
    for o in parts:
        o.parent = k.neck
        o.matrix_parent_inverse.identity()
    return parts


def kids_in_class(n=6, skip=()):
    out = []
    for i, (x, y) in enumerate([(-9, -4.4), (-3, -4.4), (3, -4.4), (9, -4.4), (-9, 1.6), (3, 1.6)][:n]):
        if i in skip:
            continue
        e = Z.extra(i, (x, y, 0), 180)
        Z.sit(e, 1)
        e.set_face(1, ["smile", "neutral", "grin", "smirk", "neutral", "smile"][i])
        out.append(e)
    return out


SEAT = dict(leg_l=-85, leg_r=-85, kn_l=85, kn_r=85)


def s21(kit, F):
    """New name. New school. Back row, middle seat. Kai walks in, hood up, down the aisle; sits at the back."""
    school()
    kids_in_class(skip=(2, 5))
    k = Z.kai((6, 10, 0), 180)
    hood_on(k)
    sitf = int(F * 0.62)
    k.walk(1, sitf - 6, (6, 10, 0), (6, -10.4, 0), cadence=12)
    k.place(sitf - 6, (6, -10.4, 0), 180)
    k.place(sitf - 1, (3, -10.4, 0), 180)
    Z.sit(k, sitf)
    k.pose(sitf + 4, chest=(-12, 0, 0), arm_l=(0, 0, 10), arm_r=(0, 0, 10), **SEAT)
    k.set_face(1, "neutral")
    mi = Z.milo((9, -10.4, 0), 180); Z.sit(mi, 1); mi.set_face(1, "smile")
    drone([(0.0, (2, 13, 10), (4, -4, 3.5)), (0.55, (3, 4, 7.5), (3.5, -9, 4.0)),
           (1.0, (3.6, -4.0, 5.6), (3, -10.4, 4.4))], F, lens=26, fstop=4.5)


def s22(kit, F):
    """The kid next to me asked if I was new. I said I was nobody. CUT 1: Kai close, quiet. CUT 2: Milo leans
    in, grinning and waving. CUT 3: back on Kai, who looks away."""
    school()
    kids_in_class(skip=(2, 3))
    k = Z.kai((3, -10.4, 0), 180); hood_on(k); Z.sit(k, 1); k.set_face(1, "neutral")
    k.pose(1, **SEAT)
    mi = Z.milo((9, -10.4, 0), 205); Z.sit(mi, 1)
    c2, c3 = int(F * 0.25), int(F * 0.6)
    mi.pose(c2 - 4, chest=(10, -16, 0), head=(0, 0, 22), **SEAT)
    mi.set_face(1, "smile"); mi.set_face(c2, "grin")
    mi.wave(c2, c3 - 2)
    k.place(c3, None, 150)
    k.pose(c3, head=(10, 0, -24), arm_l=(-30, 0, 45), arm_r=(-30, 0, 45), el_l=60, el_r=60, **SEAT)
    k.set_face(c3, "squint")
    Z.cuts([(1, (3.3, -5.2, 5.6), (3, -10.4, 5.0), 44), (c2, (9.4, -2.4, 6.0), (9.0, -10.4, 4.8), 26),
            (c3, (3.6, -5.4, 5.6), (3, -10.4, 5.0), 46)], fstop=2.8)


def s23(kit, F):
    """He said, 'Cool. Me too.' His name was Milo. Milo grins and holds out a fist; Kai's small smile."""
    school()
    kids_in_class()
    mi = Z.milo((9, -10.4, 0), 215); Z.sit(mi, 1)
    fist = int(F * 0.35)
    mi.pose(fist - 3, arm_r=(-60, 0, -10), el_r=60, chest=(4, -8, 0), **SEAT)
    mi.pose(fist, arm_r=(-95, 0, -25), el_r=0, chest=(8, -12, 0), **SEAT)
    mi.set_face(1, "grin"); mi.set_face(int(F * 0.6), "laugh")
    k = Z.kai((3, -10.4, 0), 165); hood_on(k); Z.sit(k, 1)
    k.set_face(1, "neutral"); k.set_face(int(F * 0.7), "smile")
    k.pose(int(F * 0.7), arm_l=(-50, 0, 10), arm_r=(-70, 0, 20), el_r=40, **SEAT)
    drone([(0.0, (7.4, -5.4, 5.6), (9, -10.4, 5.0)), (0.5, (7.0, -4.8, 5.8), (8.4, -10.4, 5.0)),
           (1.0, (6.0, -2.6, 6.2), (6, -10.4, 4.8))], F, lens=36, fstop=2.8)


# ------------------------------------------------------------------ scene 8: lunch
def lunch(dark=False):
    panels = Z.cafeteria()
    warm_room()
    return panels


def s24(kit, F):
    """For a week, it worked. Kai and Milo cracking up at lunch with Rio."""
    lunch()
    k = Z.kai((-13, -4.8, 0), 0); mi = Z.milo((-9, -4.8, 0), 0); r = Z.extra(0, (-17, -4.8, 0), 0, "rio")
    for c in (k, mi, r):
        Z.sit(c, 1)
    mi.set_face(1, "laugh"); r.set_face(1, "laugh"); k.set_face(1, "laugh")
    for f in range(1, F + 1, 4):
        s_ = (f // 4) % 2
        mi.pose(f, chest=(-14 if s_ else 6, 0, 0), arm_l=(-40, 0, 20), arm_r=(-40, 0, 20), **SEAT)
        r.pose(f, chest=(6 if s_ else -14, 0, 0), arm_r=(-60, 0, 10), el_r=50, **SEAT)
        k.pose(f, chest=(-8 if s_ else 4, 0, 0), **SEAT)
    drone([(0.0, (-16.5, -13, 5.2), (-13, -4.8, 4.6)), (1.0, (-11.5, -12.4, 5.4), (-12.5, -4.8, 4.8))], F,
          lens=32, fstop=3.0)


def s25(kit, F):
    """Then, at lunch, every light in the cafeteria flickered. Lights strobe and die; everyone looks up."""
    panels = lunch()
    k = Z.kai((-13, -4.8, 0), 0); mi = Z.milo((-9, -4.8, 0), 0)
    kids = [k, mi]
    for i in range(4):
        e = Z.extra(i, (7 + i * 4, -4.8, 0), 0); kids.append(e)
    for c in kids:
        Z.sit(c, 1)
        c.set_face(1, "smile")
        c.pose(int(F * 0.3), head=(-35, 0, 0), **SEAT)
        c.set_face(int(F * 0.3), "shocked")
    seq = [(1, 1.0), (12, 0.05), (15, 1.0), (20, 0.02), (23, 0.9), (30, 0.0), (33, 0.7), (40, 0.0), (F, 0.0)]
    for p in panels:
        mt = p.data.materials[0].copy(); p.data.materials[0] = mt
        em = mt.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        for f, v in seq:
            em.default_value = 6 * v; em.keyframe_insert("default_value", frame=f)
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            e = o.data.energy
            for f, v in seq:
                o.data.energy = e * max(v, 0.06); o.data.keyframe_insert("energy", frame=f)
    drone([(0.0, (-11.5, -15, 3.4), (-11, -4.8, 7.5)), (1.0, (-11.2, -13.2, 3.2), (-11, -4.8, 8.5))], F,
          lens=24, fstop=4)


def s26(kit, F):
    """The doors slammed open. Cold white light floods in behind three masked silhouettes."""
    lunch()
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.data.energy *= 0.06
    d1 = bpy.data.objects.get("door-1"); d2 = bpy.data.objects.get("door1")
    for d, sx in ((d1, -1), (d2, 1)):
        if d is None:
            continue
        hp_ = piv((sx * 4.1, 19.4, 0), None, f"hinge{sx}")
        attach(d, hp_)
        hp_.rotation_euler.z = 0; hp_.keyframe_insert("rotation_euler", frame=4)
        hp_.rotation_euler.z = R(sx * -105); hp_.keyframe_insert("rotation_euler", frame=8)
        hp_.rotation_euler.z = R(sx * -92); hp_.keyframe_insert("rotation_euler", frame=13)
    bpy.ops.object.light_add(type="AREA", location=(0, 24, 6)); L = bpy.context.object
    L.data.size = 9; L.data.color = (0.8, 0.88, 1.0); L.rotation_euler = (R(90), 0, 0)
    L.data.energy = 0; L.data.keyframe_insert("energy", frame=5)
    L.data.energy = 12000; L.data.keyframe_insert("energy", frame=8)
    for i, x in enumerate((-2.4, 0, 2.4)):
        h = Z.hunter(i, (x, 18.6, 0), 0)
        for o in [h.root] + list(h.root.children_recursive):
            o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
            o.hide_render = False; o.keyframe_insert("hide_render", frame=7)
        h.walk(9, F, (x, 18.6, 0), (x, 15.0, 0), cadence=12)
    drone([(0.0, (0.5, 2, 1.0), (0, 20, 6)), (1.0, (0.4, 5, 1.2), (0, 20, 6.5))], F, lens=22, fstop=6)


def s27(kit, F):
    """They weren't looking for a kid. They were looking for Zero. Red eyes scan the room -> Kai shrinks."""
    lunch()
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.data.energy *= 0.15
    light("AREA", (0, 26, 6), (R(90), 0, 0), (0.8, 0.88, 1.0), 6000, 9)
    for i, x in enumerate((-3, 0, 3)):
        h = Z.hunter(i, (x, 12, 0), 0)
        h.place(1, (x, 12, 0), (-30 if i == 0 else 30 if i == 2 else 0))
        h.place(int(F * 0.4), None, (30 if i == 0 else -30 if i == 2 else 10))
    k = Z.kai((-13, -4.8, 0), 0); hood_on(k); Z.sit(k, 1)
    k.pose(1, **SEAT); k.set_face(1, "scared")
    sh = int(F * 0.55)
    k.pose(sh, head=(30, 0, 0), chest=(22, 0, 0), arm_l=(-50, 0, 10), arm_r=(-50, 0, 10), **SEAT)   # shrink down
    k.set_face(sh, "sad")
    mi = Z.milo((-9, -4.8, 0), 0); Z.sit(mi, 1); mi.set_face(1, "scared")
    drone([(0.0, (0, 4.5, 5.0), (0, 12, 5.0)), (0.4, (-3, 0, 4.8), (0, 12, 5.0)),
           (0.62, (-12.8, -11.5, 4.6), (-13, -4.8, 4.3)), (1.0, (-13.0, -10.6, 4.4), (-13, -4.8, 4.1))],
          F, lens=34, fstop=3.0)


def s28(kit, F):
    """And Milo stood up in front of me. Milo stands, steps between Kai and the hunters, arms out; low angle
    behind Kai, Milo heroic and backlit."""
    lunch()
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.data.energy *= 0.15
    light("AREA", (0, 24, 7), (R(90), 0, 0), (0.85, 0.9, 1.0), 9000, 10)
    k = Z.kai((-9, -4.8, 0), 0); hood_on(k); Z.sit(k, 1); k.set_face(1, "shocked")
    mi = Z.milo((-5.6, -4.8, 0), 0); Z.sit(mi, 1)
    up = int(F * 0.22)
    mi.pose(up - 3, chest=(20, 0, 0), **SEAT)
    mi.place(up, (-5.6, -4.8, 0.3))
    mi.place(up + 9, (-6.2, -0.6, 0), 180)
    mi.pose(up + 9, arm_l=(0, 0, 85), arm_r=(0, 0, 85), leg_l=-14, leg_r=14, chest=(-8, 0, 0))
    mi.pose(up + 13, arm_l=(0, 0, 80), arm_r=(0, 0, 80), leg_l=-12, leg_r=12, chest=(-5, 0, 0))
    mi.set_face(up, "determined"); mi.set_face(int(F * 0.7), "angry")
    for i, (x, y) in enumerate([(-9.6, 7.5), (-6.2, 9.0), (-2.8, 7.5)]):
        Z.hunter(i, (x, y, 0), 0)
    light("SPOT", (-6.2, 6, 9), (R(-50), 0, R(180)), (0.75, 0.85, 1.0), 4000, 40)       # rim on Milo
    Z.cuts([(1, (-4.6, -11.5, 2.6), (-6.4, -1.5, 4.6), 26), (up + 10, (-3.2, 3.4, 2.6), (-6.2, -0.6, 5.2), 28)],
           fstop=3.5)


def snappy(back=1.5):
    """Cartoon timing pass: every big limb/body rotation snaps in fast and overshoots before settling
    (BACK easing) instead of drifting with soft bezier curves."""
    for ob in bpy.data.objects:
        if ob.type in ("CAMERA", "LIGHT") or ob.name.startswith("drone"):
            continue
        ad = ob.animation_data
        if not ad or not ad.action:
            continue
        for fc in ad.action.fcurves:
            if fc.data_path != "rotation_euler":
                continue
            pts = fc.keyframe_points
            for a, b in zip(pts, pts[1:]):
                if a.interpolation == "CONSTANT":
                    continue
                if abs(b.co.y - a.co.y) > R(18) and 2 <= b.co.x - a.co.x <= 14:
                    a.interpolation = "BACK"
                    a.easing = "EASE_OUT"
                    a.back = back


def _toon(fn):
    def run(kit, F):
        r = fn(kit, F)
        snappy()
        return r
    run.__doc__ = fn.__doc__
    return run


SHOTS = {n: _toon(globals()[f"s{n:02d}"]) for n in range(1, 29)}
