"""Look test for the rebuilt rbx2 characters + town2 street (reference: the daylight 'HELLO!' shot)."""
import math

import bpy
from mathutils import Vector

import rbx2
import town2


def daylight():
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Filmic"
    sc.view_settings.look = "High Contrast"
    sc.view_settings.exposure = -0.35
    ee = sc.eevee
    ee.use_gtao = True
    ee.gtao_distance = 2.0
    ee.gtao_factor = 1.3
    ee.use_bloom = True
    ee.bloom_intensity = 0.03
    ee.use_soft_shadows = True
    w = bpy.data.worlds.new("sky") if not sc.world else sc.world
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, math.radians(-90), 0)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.78, 0.88, 1.0, 1)
    ramp.color_ramp.elements[1].color = (0.18, 0.42, 0.92, 1)
    ramp.color_ramp.elements[1].position = 0.55
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.75
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 50))
    s = bpy.context.object
    s.data.energy = 3.2
    s.data.color = (1.0, 0.95, 0.86)
    s.data.angle = math.radians(4)
    s.rotation_euler = (math.radians(52), 0, math.radians(-140))


def camera(loc, target, lens=35, fstop=2.2, focus=None):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object
    bpy.context.scene.camera = c
    c.data.lens = lens
    c.data.sensor_width = 24
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    c.data.dof.use_dof = True
    c.data.dof.aperture_fstop = fstop
    if focus is not None:
        c.data.dof.focus_object = focus
    return c


def s01(kit, F):
    """Hero walks toward camera down the busy street, stops, both fists up: HELLO!"""
    daylight()
    town2.street()
    town2.gulls(F)
    town2.crowd(F, n=14, y_range=(10, 55))
    hero = rbx2.Kid("hero", (0, 14, 0), skin=rbx2.SKINS[0], hair=(0.85, 0.55, 0.15),
                    top=(0.22, 0.62, 0.25), pants=(0.18, 0.22, 0.32), shoes=(0.95, 0.55, 0.35),
                    hair_style="spiky", top_kind="hoodie", iris="green",
                    exprs=("neutral", "happy", "laugh", "blink"))
    stop = int(F * 0.45)
    hero.walk(1, stop, (0, 14, 0), (0, 6.5, 0), cadence=16)
    hero.set_face(1, "happy")
    hero.pose(stop + 4, arm_l=(0, 0, 8), arm_r=(0, 0, 8), el_l=15, el_r=15)
    hero.cheer(stop + 6, F - 4)
    hero.set_face(stop + 6, "laugh")
    hero.blinks(1, stop)
    tgt = rbx2.piv((0, 6.5, 3.6), name="focus")
    cam = camera((0.8, -6.5, 2.2), (0, 8, 3.6), lens=30, fstop=2.4, focus=tgt)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.4, -4.8, 2.4)
    cam.keyframe_insert("location", frame=F)
    return None


SHOTS = {1: s01}


def s02(kit, F):
    """Character check: three kids posed, plain background."""
    daylight()
    import rbx2 as R
    R.rbox((60, 60, 0.1), (0, 0, -0.05), R.mat("floor", (0.85, 0.85, 0.88), 0.8), None, 0.0)
    a = R.Kid("a", (-3.2, 0, 0), hair=(0.85, 0.55, 0.15), top=(0.22, 0.62, 0.25), iris="green",
              exprs=("happy", "neutral", "blink"))
    b = R.Kid("b", (0, 0, 0), hair=(0.12, 0.1, 0.1), top=(0.95, 0.45, 0.12), top_kind="jacket",
              hair_style="spiky", iris="blue", exprs=("smile", "neutral", "blink"), seed=4)
    c = R.Kid("c", (3.2, 0, 0), hair=(0.75, 0.3, 0.12), top=(0.2, 0.7, 0.75), top_kind="tee",
              hair_style="long", iris="amber", exprs=("laugh", "neutral", "blink"), seed=9)
    a.set_face(1, "happy"); b.set_face(1, "smile"); c.set_face(1, "laugh")
    a.pose(1, arm_r=(0, 0, 150), el_r=40, arm_l=(10, 0, 8), el_l=20, head=(0, 0, 10))
    b.pose(1, arm_l=(-40, 0, 10), el_l=70, kn_r=25, leg_r=-20, head=(-5, 0, -8))
    c.pose(1, arm_l=(0, 0, 140), arm_r=(0, 0, 140), el_l=50, el_r=50)
    camera((0, -16, 3.6), (0, 0, 3.0), lens=45, fstop=8)
    return None


SHOTS[2] = s02


def epic_light():
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Filmic"
    sc.view_settings.look = "High Contrast"
    sc.view_settings.exposure = -0.2
    ee = sc.eevee
    ee.use_ssr = True
    ee.ssr_quality = 0.6
    ee.use_bloom = True
    ee.bloom_intensity = 0.08
    ee.bloom_threshold = 0.8
    ee.use_gtao = True
    ee.use_soft_shadows = True
    for name, loc, col, e, size in (("key", (-6, -6, 8), (1.0, 0.55, 0.35), 2200, 4),
                                    ("rim", (5, 6, 7), (0.35, 0.8, 1.0), 2600, 3),
                                    ("fill", (6, -8, 5), (0.6, 0.5, 1.0), 600, 8)):
        bpy.ops.object.light_add(type="AREA", location=loc)
        l = bpy.context.object
        l.data.energy, l.data.color, l.data.size = e, col, size
        d = Vector((0, 0, 3.5)) - Vector(loc)
        l.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def s03(kit, F):
    """Power look: Kai on a wet rooftop at dusk, lightning column behind, raises his hand and it obeys."""
    import town2 as T
    T.epic_sky(1.0)
    epic_light()
    T.rooftop_city()
    kai = rbx2.Kid("kai", (0, 0, 0), yaw=math.radians(-12), skin=rbx2.SKINS[0], hair=(0.10, 0.10, 0.14),
                   top=(0.08, 0.08, 0.10), pants=(0.07, 0.07, 0.09), shoes=(0.95, 0.95, 0.95),
                   top_kind="jacket", hair_style="spiky", iris="blue", neon=(0.15, 0.85, 1.0),
                   streak=(0.15, 0.45, 1.0), exprs=("determined", "smirk", "angry", "blink"))
    kai.set_face(1, "determined")
    kai.idle(1, int(F * 0.35), energy=0.5)
    up = int(F * 0.4)
    kai.pose(up, arm_r=(-20, 0, 150), el_r=10, arm_l=(8, 0, 14), el_l=30, head=(-14, 0, 8), chest=(-6, 0, 6))
    kai.set_face(up, "smirk")
    kai.pose(F, arm_r=(-25, 0, 165), el_r=5, arm_l=(10, 0, 18), el_l=35, head=(-18, 0, 10), chest=(-8, 0, 8))
    T.lightning((4, 30, 60), (1.6, 0.2, 7.5), F)
    tgt = rbx2.piv((0, 0, 4.6), name="focus")
    cam = camera((3.2, -11.5, 1.6), (0.3, 0, 4.6), lens=26, fstop=2.2, focus=tgt)
    cam.keyframe_insert("location", frame=1)
    cam.location = (1.6, -9.5, 1.3)
    cam.keyframe_insert("location", frame=F)
    return None


SHOTS[3] = s03
