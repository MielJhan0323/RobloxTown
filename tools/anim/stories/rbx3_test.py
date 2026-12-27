"""Look tests for the rbx3 shonen heroes + town3 world."""
import math

import bpy
from mathutils import Vector

import rbx2
import rbx3
from stories.rbx2_test import daylight, camera, epic_light


def cast():
    kai = rbx3.Hero("kai", (0, 0, 0), skin=(1.0, 0.82, 0.68), hair=(0.92, 0.94, 0.98), shirt=(0.10, 0.10, 0.12), coat=(0.10, 0.11, 0.14),
                    coat_inner=(0.15, 0.6, 0.9), pants=(0.10, 0.10, 0.12), iris="cyan", hair_style="wild",
                    exprs=("determined", "calm", "power", "blink"), seed=3, neon=(0.2, 0.85, 1.0))
    milo = rbx3.Hero("milo", (-3.4, 0.4, 0), skin=(1.0, 0.8, 0.64), hair=(0.45, 0.24, 0.12), shirt=(0.30, 0.58, 0.32), coat=None,
                     pants=(0.22, 0.28, 0.42), boots=(0.35, 0.22, 0.14), scarf=(0.85, 0.22, 0.2),
                     iris="brown", hair_style="swept", exprs=("smile", "calm", "shocked", "blink"), seed=5)
    ash = rbx3.Hero("ash", (3.4, 0.4, 0), skin=(0.98, 0.84, 0.72), hair=(0.25, 0.25, 0.28), shirt=(0.15, 0.15, 0.17), coat=(0.42, 0.43, 0.46),
                    coat_inner=(0.6, 0.12, 0.12), pants=(0.12, 0.12, 0.14), iris="red", hair_style="long",
                    exprs=("calm", "smirk", "angry", "blink"), seed=8)
    return kai, milo, ash


def s01(kit, F):
    """Line-up in daylight."""
    daylight()
    rbx2.rbox((80, 80, 0.1), (0, 0, -0.05), rbx2.mat("floor", (0.8, 0.8, 0.84), 0.8), None, 0.0)
    kai, milo, ash = cast()
    kai.set_face(1, "determined"); milo.set_face(1, "smile"); ash.set_face(1, "smirk")
    kai.power_up(1, F)
    milo.pose(1, arm_l=(0, 0, 150), el_l=40, head=(0, 0, 12))
    ash.pose(1, arm_l=(-20, 0, 8), el_l=60, head=(-4, 0, -10), chest=(0, 0, -10))
    for h in (kai, milo, ash):
        h.cloth(1, F, wind=1.0)
    import os
    if os.environ.get("CLOSE"):
        camera((0, -15, 6.6), (0, 0, 6.6), lens=60, fstop=11)
    else:
        camera((0, -27, 4.8), (0, 0, 4.4), lens=42, fstop=11)
    return None


def s02(kit, F):
    """Power look: Kai on the neon rooftop, coat blowing, lightning."""
    import town2 as T
    T.epic_sky(1.0)
    epic_light()
    T.rooftop_city()
    kai, milo, ash = cast()
    for o in (milo, ash):
        o.root.location = (0, 300, -50)
    kai.set_face(1, "determined")
    kai.power_up(1, F)
    kai.set_face(int(F * 0.5), "power")
    kai.cloth(1, F, wind=1.6)
    T.lightning((6, 25, 45), (1.0, 0.6, 9.0), F)
    tgt = rbx2.piv((0, 0, 6.0), name="focus")
    cam = camera((2.6, -11.5, 1.0), (0.3, 0, 5.6), lens=26, fstop=2.2, focus=tgt)
    cam.keyframe_insert("location", frame=1)
    cam.location = (1.5, -9.8, 0.9)
    cam.keyframe_insert("location", frame=F)
    return None


SHOTS = {1: s01, 2: s02}


def s03(kit, F):
    """Daytime city street: Milo walks along the sidewalk toward camera; people with purpose behind."""
    import random as _r
    import town3 as T3
    daylight()
    rng = T3.street(seed=12)
    kai, milo, ash = cast()
    for o in (kai, ash):
        o.root.location = (0, 400, -60)
    x = T3.ROAD / 2 + 3.6
    milo.walk(1, int(F * 0.75), (x, 19, 0.3), (x, 9.5, 0.3), cadence=18)
    milo.set_face(1, "calm"); milo.blinks(1, F)
    milo.set_face(int(F * 0.75), "smile")
    milo.wave(int(F * 0.78), F, side="R")
    T3.daylife(F, rng, near_y=(10, 40))
    T3.drive(F, 2.6, -10, 60)
    T3.drive(F, -2.6, 70, 10, (0.2, 0.4, 0.8))
    tgt = rbx2.piv((x, 9.5, 5.5), name="focus")
    bpy.ops.object.light_add(type="AREA", location=(x - 1.5, -1.0, 6.5))
    fl = bpy.context.object
    fl.data.energy = 900; fl.data.size = 6; fl.data.color = (1.0, 0.92, 0.85)
    fl.rotation_euler = (math.radians(70), 0, math.radians(-10))
    cam = camera((x + 0.5, -3.5, 4.4), (x - 0.4, 14, 5.2), lens=34, fstop=4.0, focus=tgt)
    cam.keyframe_insert("location", frame=1)
    cam.location = (x + 0.4, -2.0, 4.5)
    cam.keyframe_insert("location", frame=F)
    return None


SHOTS[3] = s03
