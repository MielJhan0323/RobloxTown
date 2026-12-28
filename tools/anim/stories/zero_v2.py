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
    Drone: high in the clouds -> breaks through -> dives over the rooftops -> settles at the street party
    as the birthday kid floats up."""
    town5.overcast(sun=3.0)
    quality(volume=0.0012)
    town5.street(-40, 170)
    clouds(14, 70, 60, seed=3, y0=-90, y1=60)
    # street party: table with cake, kids around, banner between lamp posts
    party_y = 30
    box((4, 2, 0.2), (0, party_y, 2.0), m("tablecloth", (0.95, 0.35, 0.4), 0.7), 0.05)
    for sx in (-1.7, 1.7):
        box((0.2, 1.8, 2.0), (sx, party_y, 1.0), m("tleg", (0.5, 0.35, 0.22), 0.6), 0.03)
    town4.cyl(0.7, 0.6, (0, party_y, 2.4), m("cake", (1.0, 0.75, 0.85), 0.5), 24)
    town4.cyl(0.06, 0.4, (0, party_y, 2.9), m("candle", (0.4, 0.8, 1.0), 0.4), 8)
    fl = ball(0.12, (0, party_y, 3.2), m("flame", (1.0, 0.6, 0.2), 0.3, emit=30), 1, scale=(1, 1, 1.6))
    for i in range(9):
        r = random.Random(i)
        x = -6 + i * 1.5
        box((1.2, 0.05, 1.0), (x, party_y + 3, 7.0 + math.sin(i) * 0.3),
            m(f"flag{i % 4}", [(1, 0.3, 0.3), (0.3, 0.6, 1), (1, 0.85, 0.2), (0.4, 0.9, 0.4)][i % 4], 0.6), 0.02)
    kid = Z.extra(0, (0, party_y - 2.2, 0), 0, name="bday")
    kid.set_face(1, "smile")
    friends = []
    for i, (x, y, yaw) in enumerate([(-3, party_y - 1.5, -30), (3, party_y - 1.4, 30), (-2.2, party_y + 2.2, 180),
                                     (2.4, party_y + 2.3, 180)]):
        f = Z.extra(i + 1, (x, y, 0), yaw)
        f.set_face(1, "smile")
        friends.append(f)
    # beat: candle out at 55%, then the kid lifts off fast with an overshoot, friends jump and cheer
    out = int(F * 0.5)
    fl.scale = (1, 1, 1); fl.keyframe_insert("scale", frame=out - 1)
    fl.scale = (0, 0, 0); fl.keyframe_insert("scale", frame=out)
    kid.pose(out - 6, chest=(-10, 0, 0), head=(-8, 0, 0))
    kid.pose(out, chest=(12, 0, 0), arm_l=(0, 0, 140), arm_r=(0, 0, 140), leg_l=-20, leg_r=15, kn_l=40)
    kid.set_face(out, "grin")
    kid.place(out, (0, party_y - 2.2, 0))
    kid.place(out + 8, (0, party_y - 2.2, 4.2))
    kid.place(out + 12, (0, party_y - 2.2, 3.8))
    kid.place(F, (0, party_y - 2.2, 4.6))
    for i, f in enumerate(friends):
        f.cheer(out + 2 + i, F) if hasattr(f, "cheer") else None
        f.set_face(out + 2, "laugh")
    # drone flight: clouds (z 95) -> through the layer -> over the roofs -> down the street -> party
    drone([(0.0, (6, -70, 105), (0, 40, 40)),
           (0.22, (3, -30, 62), (0, 40, 18)),
           (0.45, (1, 0, 16), (0, party_y, 4)),
           (0.62, (0.5, party_y - 12, 4.2), (0, party_y, 3.2)),
           (1.0, (1.5, party_y - 9.5, 3.6), (0, party_y - 2.2, 5.2))], F, lens=28, fstop=4.5)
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


def s16(kit, F):
    """In the crowd that day, a man in a long gray coat was watching me.
    Across the street, a hooded gray-coat figure stands dead still on the far sidewalk, face in shadow, eyes
    glowing; people walk past in front of him. Cold, dark, hazy; the drone glides low across the road onto him."""
    town5.overcast(sun=0.8, sky=(0.22, 0.27, 0.38), strength=0.35, exposure=-1.5)
    quality(volume=0.01, vol_col=(0.7, 0.76, 0.88))
    town5.street(-30, 120)
    gy = 34
    clear_area(-8.6, gy, 7)
    clear_area(-8.6, gy - 9, 4)
    g = Z.gray_coat((-9.0, gy, 0.55), 0)
    hooded(g)
    g.pose(1, head=(-6, 0, 0))
    light("SPOT", (-9.0, gy + 7, 10), (R(-48), 0, R(180)), (0.7, 0.82, 1.0), 3000, 35)     # cold rim behind him
    # passers-by on his sidewalk, brisk, both directions, crossing in front of him now and then
    for i in range(9):
        r = random.Random(i)
        lane = 1 if i % 2 else -1
        x = -6.6 + r.uniform(-0.4, 0.4)
        ye = gy + lane * r.uniform(5, 14)                  # ends clear of him so the last beat is clean
        ys = ye - 11 * lane
        p = Z.extra(i, (x, ys, 0.55), 180 if lane > 0 else 0, name=f"cr{i}")
        p.walk(1, F, (x, ys, 0.55), (x, ye, 0.55), cadence=12)
    # drone: low over the far lane of the road, gliding toward him and settling on his hood
    hp = g.head_pt()
    drone([(0.0, (6.0, gy - 22, 3.0), (-9.0, gy, hp.z - 0.6)),
           (0.6, (1.5, gy - 12, 3.4), (-9.0, gy, hp.z - 0.2)),
           (1.0, (-3.5, gy - 6.0, hp.z - 0.4), (-9.0, gy, hp.z))], F, lens=50, fstop=2.8)


SHOTS = {1: s01, 7: s07, 16: s16}
