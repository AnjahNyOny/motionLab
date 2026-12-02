#!/usr/bin/env python3
"""
Mission 13A-R2 — Construction des 5 scènes prototypes isolées dans Mission_13A_R2_Artistic_Prototypes/Scenes/.

Garanties :
  - Ouvre NOVA_ONE_v006_Variant_B.blend en lecture seule stricte.
  - N'écrase et ne modifie aucune scène de production de Mission 13A ni aucun preset maître.
  - Réutilise les matériaux LookDev v2 à l'identique (make_lookdev_materials).

Usage (hors sandbox pour Blender 5.1.0) :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Production/Mission_13A_R2_Artistic_Prototypes/Scripts/01_build_prototype_scenes.py"
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
M13A_SCRIPTS = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts"
if str(M13A_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(M13A_SCRIPTS))

import render_preset_lib as rpl  # noqa: E402

M13AR2_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_13A_R2_Artistic_Prototypes"
SCENES_DIR = M13AR2_DIR / "Scenes"
PARAMS_PATH = M13AR2_DIR / "Config/prototype_params.json"


def mm(val: float, scale_len: float = 1.0) -> float:
    return val / (scale_len * 1000.0)


def iter_action_fcurves(action):
    if action is None:
        return
    if hasattr(action, "fcurves") and action.fcurves is not None:
        for fc in action.fcurves:
            yield fc
        return
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in getattr(layer, "strips", []):
                for cb in getattr(strip, "channelbags", []):
                    for fc in getattr(cb, "fcurves", []):
                        yield fc


def set_bezier_fcurves(action_owner) -> None:
    if action_owner and action_owner.animation_data and action_owner.animation_data.action:
        for fc in iter_action_fcurves(action_owner.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"


def set_world(scene: bpy.types.Scene, hex_col: str, strength: float) -> None:
    if scene.world is None:
        scene.world = bpy.data.worlds.new("LookDevWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg is None:
        bg = scene.world.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = rpl.hex_to_lin_rgba(hex_col)
    bg.inputs["Strength"].default_value = strength


def add_area(col, name, pos_mm, tgt_mm, size_mm, energy, color=(1.0, 0.98, 0.95), spread_deg=80.0, scale_len=1.0):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = mm(size_mm[0], scale_len)
    ld.size_y = mm(size_mm[1], scale_len)
    ld.energy = energy
    ld.color = color
    if hasattr(ld, "spread"):
        ld.spread = math.radians(spread_deg)
    lo = bpy.data.objects.new(name=name, object_data=ld)
    col.objects.link(lo)
    pos = Vector((mm(pos_mm[0], scale_len), mm(pos_mm[1], scale_len), mm(pos_mm[2], scale_len)))
    tgt = Vector((mm(tgt_mm[0], scale_len), mm(tgt_mm[1], scale_len), mm(tgt_mm[2], scale_len)))
    lo.location = pos
    lo.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
    return lo


def add_plane(col, name, pos_mm, tgt_mm, size_mm, mat, scale_len=1.0, visible_camera=True):
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    pl = bpy.context.active_object
    pl.name = name
    for c in list(pl.users_collection):
        c.objects.unlink(pl)
    col.objects.link(pl)
    pl.scale = (mm(size_mm[0], scale_len), mm(size_mm[1], scale_len), 1.0)
    pos = Vector((mm(pos_mm[0], scale_len), mm(pos_mm[1], scale_len), mm(pos_mm[2], scale_len)))
    pl.location = pos
    if tgt_mm is not None:
        tgt = Vector((mm(tgt_mm[0], scale_len), mm(tgt_mm[1], scale_len), mm(tgt_mm[2], scale_len)))
        pl.rotation_euler = (tgt - pos).to_track_quat("Z", "Y").to_euler()
    pl.data.materials.append(mat)
    pl.visible_camera = visible_camera
    return pl


def aim_obj(obj, pos_mm, tgt_mm, scale_len):
    pos = Vector((mm(pos_mm[0], scale_len), mm(pos_mm[1], scale_len), mm(pos_mm[2], scale_len)))
    tgt = Vector((mm(tgt_mm[0], scale_len), mm(tgt_mm[1], scale_len), mm(tgt_mm[2], scale_len)))
    obj.location = pos
    obj.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()


def reset_base(preset: dict, shot_id: str):
    v006 = LAB_ROOT / preset["source_model_readonly"]
    bpy.ops.wm.open_mainfile(filepath=str(v006))
    scene = bpy.context.scene
    scale_len = scene.unit_settings.scale_length
    sh = preset["shots"][shot_id]
    visible_sides = set(sh["visible_earbuds"])

    for obj in list(bpy.data.objects):
        if obj.type == "LIGHT" or "Case" in obj.name or "Cyclorama" in obj.name:
            bpy.data.objects.remove(obj, do_unlink=True)

    mats = rpl.make_lookdev_materials()
    for side in ("R", "L"):
        vis = side in visible_sides
        for part, mkey in (("Body", "titanium"), ("Nozzle", "titanium"), ("Tip", "silicone")):
            obj = bpy.data.objects.get(f"NOVA_Earbud_{side}_{part}")
            obj.hide_render = not vis
            obj.hide_viewport = not vis
            obj.data.materials.clear()
            obj.data.materials.append(mats[mkey])

    col = bpy.data.collections.new("LOOKDEV_STAGE")
    scene.collection.children.link(col)
    return scene, scale_len, col, mats


def apply_master_defaults(scene, shot_id, preset, transparent: bool):
    rpl.apply_preset_to_scene(scene, shot_id, "master_cycles_1080p", preset=preset)
    scene.render.film_transparent = transparent
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"


def build_shot01_proto(preset: dict, pcfg: dict) -> Path:
    scene, scale_len, col, _ = reset_base(preset, "SHOT_01")
    c1 = pcfg["family_C_lighting"]["C1_shot01"]
    set_world(scene, c1["world_hex"], c1["world_strength"])

    # Éveil en 2 temps : liseré cuivre d'abord (15% -> 100% f00..f18), puis key rasant (0.008 -> 0.145 W f00..f26)
    l_rim = add_area(col, "L_Profile_Rim", (-68.0, 94.0, 44.0), (14.5, 0.0, 25.0), (110.0, 95.0), c1["rim_energy_end"], color=(0.98, 0.72, 0.50), spread_deg=48.0, scale_len=scale_len)
    l_key = add_area(col, "L_Profile_Key", (52.0, -104.0, 46.0), (15.0, 0.0, 25.0), (105.0, 95.0), c1["key_energy_end"], color=(1.0, 0.96, 0.91), spread_deg=60.0, scale_len=scale_len)
    l_fill = add_area(col, "L_Profile_Fill", (115.0, 68.0, 24.0), (15.0, 0.0, 24.5), (140.0, 120.0), c1["fill_energy_end"], color=(0.94, 0.94, 0.96), spread_deg=100.0, scale_len=scale_len)

    l_rim.data.energy = c1["rim_energy_start"]
    l_rim.data.keyframe_insert(data_path="energy", frame=0)
    l_rim.data.energy = c1["rim_energy_end"]
    l_rim.data.keyframe_insert(data_path="energy", frame=c1["rim_end_frame"])
    l_rim.data.keyframe_insert(data_path="energy", frame=59)
    set_bezier_fcurves(l_rim.data)

    for lo, e0, e1 in ((l_key, c1["key_energy_start"], c1["key_energy_end"]), (l_fill, c1["fill_energy_start"], c1["fill_energy_end"])):
        lo.data.energy = e0
        lo.data.keyframe_insert(data_path="energy", frame=0)
        lo.data.energy = e0 * 1.6
        lo.data.keyframe_insert(data_path="energy", frame=4)
        lo.data.energy = e1
        lo.data.keyframe_insert(data_path="energy", frame=c1["key_end_frame"])
        lo.data.keyframe_insert(data_path="energy", frame=59)
        set_bezier_fcurves(lo.data)

    cam = bpy.data.objects["Camera_Main_3Q"]
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.shift_x = 0.0
    cam.data.shift_y = 0.0
    cam.data.dof.use_dof = False

    tgt_mm = (14.5, 0.0, 25.0)
    dist = 160.0
    sh = preset["shots"]["SHOT_01"]
    for fi, az_deg, ortho_mm in ((0, -2.0, sh["camera"]["ortho_scale_start_mm"]), (42, 0.0, sh["camera"]["ortho_scale_end_mm"]), (59, 0.0, sh["camera"]["ortho_scale_end_mm"])):
        rad = math.radians(az_deg)
        aim_obj(cam, (tgt_mm[0] + dist * math.cos(rad), tgt_mm[1] + dist * math.sin(rad), 25.0), tgt_mm, scale_len)
        cam.keyframe_insert(data_path="location", frame=fi)
        cam.keyframe_insert(data_path="rotation_euler", frame=fi)
        cam.data.ortho_scale = mm(ortho_mm, scale_len)
        cam.data.keyframe_insert(data_path="ortho_scale", frame=fi)
    set_bezier_fcurves(cam)
    set_bezier_fcurves(cam.data)

    apply_master_defaults(scene, "SHOT_01", preset, transparent=True)
    out = SCENES_DIR / "NOVA_ONE_SHOT_01_proto.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    return out


def build_shot02_proto(preset: dict, pcfg: dict) -> Path:
    scene, scale_len, col, _ = reset_base(preset, "SHOT_02")
    c2 = pcfg["family_C_lighting"]["C2_shot02"]
    set_world(scene, c2["world_hex"], c2["world_strength"])

    add_area(col, "L_Rim_Copper", (-60.0, 95.0, 52.0), (14.0, 0.0, 26.0), (95.0, 60.0), 0.24, color=(0.95, 0.68, 0.45), spread_deg=55.0, scale_len=scale_len)
    add_area(col, "L_Soft_Fill", (-85.0, -75.0, 38.0), (14.0, 0.0, 24.0), (130.0, 110.0), c2["soft_fill_energy"], color=(0.95, 0.94, 0.92), spread_deg=100.0, scale_len=scale_len)
    sweep = add_area(col, "L_Strip_Sweep", (-42.0, -98.0, 42.0), (15.0, -1.0, 25.0), tuple(c2["sweep_size_mm"]), c2["sweep_energy"], color=(1.0, 0.97, 0.92), spread_deg=c2["sweep_spread_deg"], scale_len=scale_len)

    cam = bpy.data.objects["Camera_Main_3Q"]
    scene.camera = cam
    cam.data.type = "PERSP"
    cam.data.lens = 85.0
    cam.data.shift_x = 0.0
    cam.data.shift_y = 0.0
    cam.data.dof.use_dof = False

    tgt_mm = (14.5, -0.5, 24.5)
    for fi, u in ((0, 0.0), (30, 0.50), (59, 1.0)):
        ang = math.radians(-50.0 + 8.0 * u)
        dist = 172.0 * (1.0 - 0.06 * u)
        aim_obj(cam, (tgt_mm[0] + dist * math.cos(ang), tgt_mm[1] + dist * math.sin(ang), 52.0 - 2.0 * u), tgt_mm, scale_len)
        cam.keyframe_insert(data_path="location", frame=fi)
        cam.keyframe_insert(data_path="rotation_euler", frame=fi)

        aim_obj(sweep, (-42.0 + 128.0 * u, -98.0, 42.0), (15.0, -1.0, 25.0), scale_len)
        sweep.keyframe_insert(data_path="location", frame=fi)
        sweep.keyframe_insert(data_path="rotation_euler", frame=fi)
    set_bezier_fcurves(cam)
    set_bezier_fcurves(sweep)

    apply_master_defaults(scene, "SHOT_02", preset, transparent=True)
    out = SCENES_DIR / "NOVA_ONE_SHOT_02_proto.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    return out


def build_shot03_proto(preset: dict, pcfg: dict) -> Path:
    scene, scale_len, col, mats = reset_base(preset, "SHOT_03")
    c3 = pcfg["family_C_lighting"]["C3_shot03_shot05"]
    set_world(scene, "#EAE4DC", c3["shot03_world_strengths"][0])

    add_area(col, "L_Key_Stereo", (-55.0, -105.0, 64.0), (0.0, 0.0, 25.0), (180.0, 120.0), 0.40, color=(1.0, 0.96, 0.91), spread_deg=80.0, scale_len=scale_len)
    add_area(col, "L_Rim_Stereo", (40.0, 105.0, 56.0), (0.0, 0.0, 25.0), (170.0, 95.0), 0.20, color=(1.0, 0.93, 0.86), spread_deg=72.0, scale_len=scale_len)
    add_area(col, "L_Spec_Strip", (-115.0, -35.0, 38.0), (0.0, 0.0, 25.0), (90.0, 140.0), c3["shot03_spec_strip_energy"], color=(1.0, 0.98, 0.95), spread_deg=65.0, scale_len=scale_len)
    nx = c3["shot03_neg_fill_x_mm"]
    add_plane(col, "NegFill_Left", (-nx, -15.0, 25.0), (0.0, 0.0, 25.0), (160.0, 140.0), mats["neg_fill"], scale_len=scale_len, visible_camera=False)
    add_plane(col, "NegFill_Right", (nx, -15.0, 25.0), (0.0, 0.0, 25.0), (160.0, 140.0), mats["neg_fill"], scale_len=scale_len, visible_camera=False)

    rig_l = bpy.data.objects.new("Rig_Earbud_L", None)
    rig_r = bpy.data.objects.new("Rig_Earbud_R", None)
    col.objects.link(rig_l)
    col.objects.link(rig_r)
    for side, rig in (("L", rig_l), ("R", rig_r)):
        for part in ("Body", "Nozzle", "Tip"):
            obj = bpy.data.objects[f"NOVA_Earbud_{side}_{part}"]
            wm = obj.matrix_world.copy()
            obj.parent = rig
            obj.matrix_parent_inverse.identity()
            obj.matrix_world = wm

    for fi, dx_mm in ((0, 3.0), (36, 12.7), (71, 12.7)):
        rig_l.location = (mm(-dx_mm, scale_len), 0.0, 0.0)
        rig_r.location = (mm(dx_mm, scale_len), 0.0, 0.0)
        rig_l.keyframe_insert(data_path="location", frame=fi)
        rig_r.keyframe_insert(data_path="location", frame=fi)
    set_bezier_fcurves(rig_l)
    set_bezier_fcurves(rig_r)

    cam = bpy.data.objects["Camera_Main_3Q"]
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = mm(118.0, scale_len)
    cam.data.shift_x = 0.0
    cam.data.shift_y = 0.0
    cam.data.dof.use_dof = False
    aim_obj(cam, (0.0, -180.0, 21.0), (0.0, 0.0, 21.0), scale_len)

    apply_master_defaults(scene, "SHOT_03", preset, transparent=True)
    out = SCENES_DIR / "NOVA_ONE_SHOT_03_proto.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    return out


def build_shot04b_proto(preset: dict, pcfg: dict) -> Path:
    """Identique en caméra/cadrage/éclairage à SHOT_04B_prod pour comparaison DoF stricte + focus tête acoustique."""
    scene, scale_len, col, mats = reset_base(preset, "SHOT_04B")
    set_world(scene, "#EAE4DC", 0.88)

    add_area(col, "L_Key", (-65.0, -90.0, 62.0), (0.0, 0.0, 25.0), (160.0, 110.0), 0.30, color=(1.0, 0.96, 0.91), spread_deg=85.0, scale_len=scale_len)
    add_area(col, "L_Rim", (45.0, 95.0, 50.0), (0.0, 0.0, 25.0), (140.0, 80.0), 0.18, color=(1.0, 0.92, 0.84), spread_deg=70.0, scale_len=scale_len)
    add_plane(col, "NegFill_Right", (72.0, -20.0, 26.0), (14.0, 0.0, 25.0), (110.0, 110.0), mats["neg_fill"], scale_len=scale_len, visible_camera=False)

    cam = bpy.data.objects["Camera_Main_3Q"]
    scene.camera = cam
    cam.data.type = "PERSP"
    cam.data.lens = 85.0
    cam.data.shift_x = 0.0
    cam.data.shift_y = 0.0
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 6.3

    tgt_mm = (2.0, 0.0, 24.5)
    pos0 = (98.0, -128.0, 43.0)
    pos1 = (94.0, -132.0, 41.5)
    fb = pcfg["family_B_shot04b_dof"]
    t_back = fb["focus_target_back_mm"]
    t_front = fb["focus_target_front_mm"]
    d_back = (Vector((mm(t_back[0], scale_len), mm(t_back[1], scale_len), mm(t_back[2], scale_len))) - Vector((mm(pos0[0], scale_len), mm(pos0[1], scale_len), mm(pos0[2], scale_len)))).length
    d_front = (Vector((mm(t_front[0], scale_len), mm(t_front[1], scale_len), mm(t_front[2], scale_len))) - Vector((mm(pos1[0], scale_len), mm(pos1[1], scale_len), mm(pos1[2], scale_len)))).length

    aim_obj(cam, pos0, tgt_mm, scale_len)
    cam.keyframe_insert(data_path="location", frame=0)
    cam.keyframe_insert(data_path="rotation_euler", frame=0)
    aim_obj(cam, pos1, tgt_mm, scale_len)
    cam.keyframe_insert(data_path="location", frame=36)
    cam.keyframe_insert(data_path="rotation_euler", frame=36)
    cam.keyframe_insert(data_path="location", frame=59)
    cam.keyframe_insert(data_path="rotation_euler", frame=59)

    for fi, fd in ((0, d_back), (6, d_back), (36, d_front), (59, d_front)):
        cam.data.dof.focus_distance = fd
        cam.data.dof.keyframe_insert(data_path="focus_distance", frame=fi)
    set_bezier_fcurves(cam)
    set_bezier_fcurves(cam.data)

    apply_master_defaults(scene, "SHOT_04B", preset, transparent=True)
    out = SCENES_DIR / "NOVA_ONE_SHOT_04B_proto.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    return out


def build_shot05_proto(preset: dict, pcfg: dict) -> Path:
    scene, scale_len, col, mats = reset_base(preset, "SHOT_05")
    c3 = pcfg["family_C_lighting"]["C3_shot03_shot05"]
    set_world(scene, "#EAE4DC", c3["shot05_world_strengths"][0])

    sf_sz = tuple(c3["shot05_shadow_floor_size_mm"])
    add_plane(col, "Shadow_Floor", (14.0, 0.0, 9.48), None, sf_sz, mats["stone_bg"], scale_len=scale_len, visible_camera=True)
    add_area(col, "L_Key_Lateral", (-75.0, -85.0, 68.0), (14.0, 0.0, 24.0), (130.0, 95.0), c3["shot05_key_energy"], color=(1.0, 0.96, 0.90), spread_deg=c3["shot05_key_spread_deg"], scale_len=scale_len)
    add_area(col, "L_Rim_Subtle", (20.0, 95.0, 58.0), (14.0, 0.0, 26.0), (105.0, 65.0), 0.16, color=(1.0, 0.94, 0.88), spread_deg=65.0, scale_len=scale_len)
    add_plane(col, "NegFill_Right", tuple(c3["shot05_neg_fill_pos_mm"]), (14.0, 0.0, 24.0), tuple(c3["shot05_neg_fill_size_mm"]), mats["neg_fill"], scale_len=scale_len, visible_camera=False)

    cam = bpy.data.objects["Camera_Main_3Q"]
    scene.camera = cam
    cam.data.type = "PERSP"
    cam.data.lens = 85.0
    cam.data.shift_y = 0.0
    cam.data.dof.use_dof = False
    aim_obj(cam, (100.0, -132.0, 48.0), (14.5, -0.5, 24.5), scale_len)

    for fi, sx in ((0, 0.24), (20, 0.21), (59, 0.21)):
        cam.data.shift_x = sx
        cam.data.keyframe_insert(data_path="shift_x", frame=fi)
    set_bezier_fcurves(cam.data)

    apply_master_defaults(scene, "SHOT_05", preset, transparent=True)
    out = SCENES_DIR / "NOVA_ONE_SHOT_05_proto.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    return out


def main():
    preset = rpl.load_preset()
    pcfg = json.loads(PARAMS_PATH.read_text(encoding="utf-8"))
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    outs = [
        build_shot01_proto(preset, pcfg),
        build_shot02_proto(preset, pcfg),
        build_shot03_proto(preset, pcfg),
        build_shot04b_proto(preset, pcfg),
        build_shot05_proto(preset, pcfg),
    ]
    for o in outs:
        print("Saved prototype scene:", o)


if __name__ == "__main__":
    main()
