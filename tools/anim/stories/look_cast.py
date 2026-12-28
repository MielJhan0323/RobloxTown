"""Anime look test: R6 frame + knit sweaters / scarves / long coat, sculpted hair, decal faces,
on a dark cobblestone stage with neon streaks and warm/cool rim light (aura reference)."""
import math
import random
import bpy
import rbx2
from r6kid import R6Kid
from stories.r6_test import cam
import town4
R = math.radians
rbx2.FACES = rbx2.ROOT / "output" / "models" / "r6" / "faces"


def stage():
    sc = bpy.context.scene
    sc.eevee.use_gtao = True
    sc.eevee.gtao_distance = 1.2
    sc.eevee.use_bloom = True
    sc.eevee.bloom_intensity = 0.06
    sc.eevee.bloom_threshold = 0.9
    sc.eevee.use_soft_shadows = True
    sc.eevee.use_ssr = True
    sc.view_settings.view_transform = "Filmic"
    sc.view_settings.look = "Medium High Contrast"
    w = sc.world or bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.006, 0.01, 0.04, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    # cobblestone floor (voronoi stones, dark grout)
    m = bpy.data.materials.new("cobble"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 0.55
    vo.feature = "DISTANCE_TO_EDGE"
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (0.004, 0.004, 0.008, 1); rp.color_ramp.elements[0].position = 0.0
    rp.color_ramp.elements[1].color = (0.05, 0.05, 0.08, 1); rp.color_ramp.elements[1].position = 0.08
    nt.links.new(vo.outputs["Distance"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6
    nt.links.new(vo.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.35
    town4.box((160, 160, 1), (0, 0, -0.5), m, 0)
    # neon streaks / arcs in the back (blurred by DOF)
    rnd = random.Random(4)
    cols = [(0.55, 0.15, 1.0), (0.15, 0.35, 1.0), (1.0, 0.15, 0.25), (0.4, 0.1, 1.0)]
    for i in range(16):
        c = rnd.choice(cols)
        g = bpy.data.materials.new(f"neon{i}"); g.use_nodes = True
        gb = g.node_tree.nodes["Principled BSDF"]
        gb.inputs["Base Color"].default_value = (*c, 1)
        gb.inputs["Emission Color"].default_value = (*c, 1)
        gb.inputs["Emission Strength"].default_value = rnd.uniform(6, 14)
        bpy.ops.mesh.primitive_torus_add(major_radius=rnd.uniform(4, 12), minor_radius=0.05,
                                         location=(rnd.uniform(-22, 22), rnd.uniform(18, 34), rnd.uniform(2, 14)),
                                         rotation=(R(rnd.uniform(60, 110)), R(rnd.uniform(-30, 30)), R(rnd.uniform(0, 180))))
        o = bpy.context.object; o.data.materials.append(g)
    # big dark silhouette shapes behind
    dk = town4.m("dk", (0.02, 0.02, 0.05), 0.6)
    for x in (-18, 16):
        town4.ball(7, (x, 26, 6), dk, 3)
    # lights: warm key one side, cool lavender fill other side, pale rim from behind, coloured kickers
    def L(kind, loc, rot, col, e, size=4):
        bpy.ops.object.light_add(type=kind, location=loc, rotation=rot)
        o = bpy.context.object; o.data.color = col; o.data.energy = e
        if kind == "AREA":
            o.data.size = size
        return o
    L("AREA", (-9, -8, 7), (R(65), 0, R(-50)), (1.0, 0.6, 0.36), 2600, 5)
    L("AREA", (10, -7, 6), (R(65), 0, R(55)), (0.73, 0.71, 1.0), 1100, 6)
    L("AREA", (0, 9, 9), (R(-50), 0, R(180)), (0.75, 0.85, 1.0), 1600, 7)
    L("POINT", (-7, 6, 3), (0, 0, 0), (0.6, 0.2, 1.0), 900)
    L("POINT", (7, 6, 3), (0, 0, 0), (0.2, 0.4, 1.0), 900)


def cast():
    milo = R6Kid("milo", top=(0.5, 0.64, 0.35), pants=(0.38, 0.26, 0.14), hair=(0.37, 0.14, 0.1), hair_style="pomp",
                 iris="decal_blue", big_hair=False, knit=True, scarf=(0.79, 0.23, 0.17), top_kind="sweater",
                 shoes=(0.3, 0.2, 0.12), seed=4, exprs=("power", "smirk", "grin", "blink"))
    kai = R6Kid("kai", top=(0.08, 0.08, 0.11), pants=(0.08, 0.08, 0.1), hair=(0.9, 0.92, 0.98), hair_style="cap_spiky",
                iris="decal_cyan", big_hair=False, neon=(0.3, 0.9, 1.0), shoes=(0.95, 0.95, 0.97), seed=3,
                coat=(0.1, 0.1, 0.13), coat_trim=(0.25, 0.85, 1.0), exprs=("smirk", "power", "determined", "blink"))
    ash = R6Kid("ash", top=(0.12, 0.12, 0.14), pants=(0.15, 0.15, 0.17), hair=(0.08, 0.08, 0.1), hair_style="swept",
                iris="decal_red", coat=(0.45, 0.46, 0.5), coat_trim=(0.3, 0.3, 0.34), shoes=(0.12, 0.12, 0.13),
                seed=6, exprs=("deadpan", "determined", "smirk", "blink"))
    return milo, kai, ash


def s01(kit, F):
    """Line-up."""
    stage()
    milo, kai, ash = cast()
    kai.place(1, (-4.4, 0, 0), 12); kai.pose(1, arm_l=(0, 0, 8), arm_r=(-25, 0, 35), el_r=50, head=(-5, 0, 6))
    kai.set_face(1, "smirk")
    milo.place(1, (0, -0.4, 0), 0); milo.pose(1, arm_l=(0, 0, 6), arm_r=(0, 0, 6), head=(0, 4, 0))
    milo.set_face(1, "grin")
    ash.place(1, (4.4, 0, 0), -14); ash.pose(1, arm_l=(0, 0, 4), arm_r=(0, 0, 4), head=(6, 0, -6))
    ash.set_face(1, "deadpan")
    cam((0, -17, 4.4), (0, 0, 3.6), lens=40, fstop=3.2)
    return None


def s02(kit, F):
    """Aura close-up: Milo, sparkle eyes, slow push."""
    stage()
    milo, kai, ash = cast()
    for o in (kai, ash):
        o.root.location = (0, 60, -40)
    milo.place(1, (0, 0, 0), 0); milo.pose(1, head=(6, 0, 10))
    milo.set_face(1, "smirk"); milo.set_face(int(F * 0.45), "power")
    cam((1.4, -8.2, 4.9), (0, 0, 4.6), lens=55, fstop=2.0)
    return None


SHOTS = {1: s01, 2: s02}
