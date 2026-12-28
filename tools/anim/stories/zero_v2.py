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


def s16(kit, F):
    """In the crowd that day, a man in a long gray coat was watching me.
    Dusk, dark and cold. A hooded gray-coat figure stands dead still under a street lamp, eyes glowing; people walk
    past single file in front of him. The camera starts far away and slowly arcs around toward him into a close-up."""
    town5.overcast(sun=0.25, sky=(0.12, 0.15, 0.26), strength=0.2, exposure=-1.2)
    quality(volume=0.012, vol_col=(0.72, 0.78, 0.9))
    town5.street(-30, 120)
    gy = 34
    gx = -10.2
    clear_area(-8.6, gy, 9)
    clear_area(-8.6, gy - 10, 5)
    g = Z.gray_coat((gx, gy, 0.55), 0)
    hooded(g)
    g.pose(1, head=(-6, 0, 0))
    street_lamp(gx - 1.9, gy + 0.2, arm=1.0, e=9000)
    light("SPOT", (gx, gy + 7, 9), (R(-48), 0, R(180)), (0.65, 0.75, 1.0), 1800, 35)       # cold rim behind him
    # passers-by: ONE lane between him and the road, all the same way, same speed, 6 studs apart -> never touch
    lane_x = -6.6
    # all walk away up the street, 6 apart; the first ones cross in front of him early, the lane is clear by the
    # time the camera arrives for the close-up
    for i in range(6):
        y_start = gy - 8 + i * 6.0
        p = Z.extra(i, (lane_x, y_start, 0.55), 180, name=f"cr{i}")
        p.walk(1, F, (lane_x, y_start, 0.55), (lane_x, y_start + 26.0, 0.55), cadence=11)
    # camera: far down the street across the road -> slow arc around him -> close on the hood and eyes
    hp = g.head_pt()
    # stays over the road (|x| < 6) so it never enters a building; the fixed target makes the view swing round
    keys = [(0.0, (5.0, gy - 42, 7.0), (gx, gy, hp.z - 0.4)), (0.3, (3.0, gy - 28, 6.0), (gx, gy, hp.z - 0.3)),
            (0.6, (0.0, gy - 16, 5.2), (gx, gy, hp.z - 0.2)), (0.85, (-3.6, gy - 8.5, 4.8), (gx, gy, hp.z - 0.15)),
            (1.0, (-5.6, gy - 5.2, hp.z - 0.1), (gx, gy, hp.z - 0.1))]
    drone(keys, F, lens=45, fstop=2.8)


SHOTS = {1: s01, 7: s07, 16: s16}
