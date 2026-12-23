"""Lighting/look presets from scripts/STYLE_GUIDE.md (knit-block style).

mode_a(S, target, side=-1)  cinematic: warm key one side, cool fill other side (~40%), rim from behind,
                            neon streaks in the background, bloom, AO, soft shadows, filmic tone mapping.
mode_b(S, wall="navy")       studio: big soft warm-white key, weak cool fill, white rim, contact shadow,
                            plain navy or cream wall + white floor.
knit(mode)                   stitch density: Mode B big clean V's (~9 across the torso), Mode A fine (~25).
"""
import math

import bpy
from mathutils import Vector

V = Vector


def hx(h, a=1.0):
    h = h.lstrip("#")
    return tuple((int(h[k:k + 2], 16) / 255) ** 2.2 for k in (0, 2, 4))


def knit(mode):
    d = 12.5 if mode == "A" else 4.6
    for m in bpy.data.materials:
        if m.use_nodes and "KNIT_DENSITY" in m.node_tree.nodes:
            m.node_tree.nodes["KNIT_DENSITY"].outputs[0].default_value = d


def _render_common(exposure=0.0):
    sc = bpy.context.scene
    ee = sc.eevee
    ee.use_soft_shadows = True
    ee.shadow_cube_size = "2048"
    ee.shadow_cascade_size = "4096"
    ee.use_gtao = True
    ee.gtao_distance = 1.2
    ee.gtao_factor = 1.2
    ee.use_bloom = True
    ee.bloom_threshold = 1.2
    ee.bloom_intensity = 0.06
    ee.bloom_radius = 5.0
    try:
        sc.view_settings.view_transform = "AgX"           # filmic tone mapping (ACES-like), keeps skin colour
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        sc.view_settings.view_transform = "Filmic"
        sc.view_settings.look = "Medium High Contrast"
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0


def _kill_suns(keep=0.0, color=None):
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.energy *= keep
            if color:
                o.data.color = color


def _area(name, loc, target, energy, color, size):
    L = bpy.data.lights.new(name, "AREA")
    L.energy, L.color, L.size = energy, color, size
    o = bpy.data.objects.new(name, L)
    bpy.context.scene.collection.objects.link(o)
    o.location = V(loc)
    o.rotation_euler = (V(target) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def _world(color, strength, top=None, light=None, light_strength=None):
    """Fresh world: flat colour, or a vertical gradient color -> top (camera sees it as the backdrop).
    light: optional separate (neutral) colour used for lighting the scene, so a saturated sky backdrop
    does not tint everything blue."""
    w = bpy.data.worlds.new("W_look")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    bg.inputs[1].default_value = strength
    if top is None:
        bg.inputs[0].default_value = (*color, 1)
        return
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (*color, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    if light is not None:
        out = nt.nodes["World Output"]
        lb = nt.nodes.new("ShaderNodeBackground")
        lb.inputs[0].default_value = (*light, 1)
        lb.inputs[1].default_value = strength if light_strength is None else light_strength
        lp = nt.nodes.new("ShaderNodeLightPath")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
        nt.links.new(lb.outputs[0], mx.inputs[1])
        nt.links.new(bg.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])


def mode_a(S, target, side=-1, dist=7.0, key=900, night=True, neon=True):
    """Cinematic. `target` = point to light (a face). side=-1: warm key from screen-left."""
    t = V(target)
    cam = getattr(S, "camera", None)
    fwd = (t - cam.location).normalized() if cam else V((0, 1, 0))
    fwd.z = 0
    fwd.normalize()
    right = fwd.cross(V((0, 0, 1))).normalized()
    knit("A")
    _render_common(0.0 if night else 0.3)
    if night:
        _kill_suns(0.3, (0.55, 0.62, 1.0))           # cool moonlight so everyone stays readable
        _world(hx("0D0D12"), 1.0, top=tuple(c * 0.55 for c in hx("2A45C0")))
    _area("keyWarm", t + right * side * dist * 0.8 - fwd * dist * 0.55 + V((0, 0, dist * 0.35)), t, key, tuple(0.55 * a + 0.45 for a in hx("FF9A5C")), 2.5)
    _area("fillCool", t - right * side * dist * 0.8 - fwd * dist * 0.5 + V((0, 0, dist * 0.15)), t, key * 0.4, hx("B9B4FF"), 3.0)
    _area("rim", t + fwd * dist * 0.9 + V((0, 0, dist * 0.45)), t, key * 2.2, (0.75, 0.85, 1.0), 2.0)
    if neon and cam:                                     # thin blurred neon streaks far behind the subject
        mats = {c: _emit(c) for c in ("8A2BFF", "2A45C0", "E0303A")}
        import random
        rnd = random.Random(7)
        for k in range(14):
            c = rnd.choice(["8A2BFF", "8A2BFF", "2A45C0", "2A45C0", "E0303A"])
            p = t + fwd * rnd.uniform(14, 24) + right * rnd.uniform(-10, 10) + V((0, 0, rnd.uniform(-2, 9)))
            me = bpy.data.meshes.new("neon")
            import bmesh
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bm.to_mesh(me)
            bm.free()
            o = bpy.data.objects.new("neon", me)
            bpy.context.scene.collection.objects.link(o)
            o.location = p
            o.scale = (rnd.uniform(2, 6), 0.05, 0.05)
            o.rotation_euler = (0, rnd.uniform(-0.6, 0.6), math.atan2(fwd.y, fwd.x) + math.pi / 2)
            me.materials.append(mats[c])


def _emit(hexc):
    m = bpy.data.materials.get("neon_" + hexc) or bpy.data.materials.new("neon_" + hexc)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*hx(hexc), 1)
    b.inputs["Emission Color" if "Emission Color" in b.inputs else "Emission"].default_value = (*hx(hexc), 1)
    if "Emission Strength" in b.inputs:
        b.inputs["Emission Strength"].default_value = 18.0
    return m


def mode_b(S, target, wall="navy", key=3200):
    """Studio line-up / character sheet look."""
    t = V(target)
    knit("B")
    _render_common(0.0)
    _kill_suns(0.5, (1.0, 0.97, 0.92))
    _world(hx("203975") if wall == "navy" else hx("D3C7A5"), 1.0)
    _area("keyStudio", t + V((-6, -12, 8)), t, key, (1.0, 0.94, 0.86), 16.0)
    _area("fillStudio", t + V((10, -9, 3)), t, key * 0.25, (0.8, 0.85, 1.0), 12.0)
    _area("rimStudio", t + V((0, 4, 9)), t, key * 0.5, (1.0, 1.0, 1.0), 14.0)
