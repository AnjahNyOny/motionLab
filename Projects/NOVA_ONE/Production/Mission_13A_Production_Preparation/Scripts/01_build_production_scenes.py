#!/usr/bin/env python3
"""
Mission 13A — Création des 5 scènes Blender de production autonomes :
  - Scenes/NOVA_ONE_SHOT_01_prod.blend  (local 0..59 <-> global f000..f059)
  - Scenes/NOVA_ONE_SHOT_02_prod.blend  (local 0..59 <-> global f060..f119)
  - Scenes/NOVA_ONE_SHOT_03_prod.blend  (local 0..71 <-> global f120..f191)
  - Scenes/NOVA_ONE_SHOT_04B_prod.blend (local 0..59 <-> global f192..f251)
  - Scenes/NOVA_ONE_SHOT_05_prod.blend  (local 0..59 <-> global f252..f311)

Garanties :
  - Ouvre NOVA_ONE_v006_Variant_B.blend en lecture seule stricte (aucune modif géométrique).
  - Ne touche aucune scène M12/M12.1/M12.2 ni les anciens projets Greybox.
  - Injecte et vérifie master_render_preset.json (profil master_cycles_1080p) avant sauvegarde.

Usage (hors sandbox pour Blender 5.1.0) :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation/Scripts/01_build_production_scenes.py"
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_preset_lib as rpl  # noqa: E402

LAB_ROOT = rpl.LAB_ROOT
M13A_DIR = rpl.M13A_DIR
SCENES_DIR = M13A_DIR / "Scenes"


def mm(val: float, scale_len: float = 1.0) -> float:
    return val / (scale_len * 1000.0)


def iter_action_fcurves(action: bpy.types.Action):
    """Compatibilité Blender 4.x (action.fcurves) et Blender 5.x (layered actions / channelbags)."""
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


def add_area(
    col: bpy.types.Collection,
    name: str,
    pos_mm: tuple[float, float, float],
    tgt_mm: tuple[float, float, float],
    size_mm: tuple[float, float],
    energy: float,
    color: tuple[float, float, float] = (1.0, 0.98, 0.95),
    spread_deg: float = 80.0,
    scale_len: float = 1.0,
) -> bpy.types.Object:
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


def add_plane(
    col: bpy.types.Collection,
    name: str,
    pos_mm: tuple[float, float, float],
    tgt_mm: tuple[float, float, float] | None,
    size_mm: tuple[float, float],
    mat: bpy.types.Material,
    scale_len: float = 1.0,
    visible_camera: bool = True,
) -> bpy.types.Object:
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


def aim_obj(
    obj: bpy.types.Object,
    pos_mm: tuple[float, float, float],
    tgt_mm: tuple[float, float, float],
    scale_len: float,
) -> None:
    pos = Vector((mm(pos_mm[0], scale_len), mm(pos_mm[1], scale_len), mm(pos_mm[2], scale_len)))
    tgt = Vector((mm(tgt_mm[0], scale_len), mm(tgt_mm[1], scale_len), mm(tgt_mm[2], scale_len)))
    obj.location = pos
    obj.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()


def reset_base_scene(preset: dict, shot_id: str) -> tuple[bpy.types.Scene, float, bpy.types.Collection, dict]:
    v006_blend = LAB_ROOT / preset["source_model_readonly"]
    bpy.ops.wm.open_mainfile(filepath=str(v006_blend))
    scene = bpy.context.scene
    scale_len = scene.unit_settings.scale_length
    sh = preset["shots"][shot_id]
    visible_sides = set(sh["visible_earbuds"])

    # Nettoyage des éléments greybox non utilisés en LookDev
    for obj in list(bpy.data.objects):
        if obj.type == "LIGHT" or "Case" in obj.name or "Cyclorama" in obj.name:
            bpy.data.objects.remove(obj, do_unlink=True)

    mats = rpl.make_lookdev_materials()
    for side in ("R", "L"):
        vis = side in visible_sides
        for part, mkey in (("Body", "titanium"), ("Nozzle", "titanium"), ("Tip", "silicone")):
            obj = bpy.data.objects.get(f"NOVA_Earbud_{side}_{part}")
            if obj is None:
                raise RuntimeError(f"Objet manquant dans v006 B : NOVA_Earbud_{side}_{part}")
            obj.hide_render = not vis
            obj.hide_viewport = not vis
            obj.data.materials.clear()
            obj.data.materials.append(mats[mkey])

    col = bpy.data.collections.new("LOOKDEV_STAGE")
    scene.collection.children.link(col)
    set_world(scene, sh["world_hex"], float(sh["world_strength"]))
    return scene, scale_len, col, mats


def finalize_and_save(scene: bpy.types.Scene, preset: dict, shot_id: str) -> Path:
    rpl.apply_preset_to_scene(scene, shot_id, "master_cycles_1080p", preset=preset)
    rpl.verify_scene_against_preset(scene, shot_id, "master_cycles_1080p", preset=preset, strict=True)
    out = LAB_ROOT / rpl.M13A_DIR / preset["shots"][shot_id]["blend_file"]
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    return out


def prepare_shot_01(preset: dict) -> Path:
    """SHOT_01 : f000..f059 (local 0..59) — Profil pur ORTHO +X, éveil lumineux & micro-push."""
    scene, scale_len, col, _ = reset_base_scene(preset, "SHOT_01")
    sh = preset["shots"]["SHOT_01"]

    # Éclairage sculptant le profil titane + silhouette sur #16181C (éveil 35% -> 100% f00..f15)
    l_rim = add_area(
        col, "L_Profile_Rim", (-65.0, 92.0, 44.0), (14.5, 0.0, 25.0),
        (110.0, 95.0), 0.28, color=(0.98, 0.72, 0.50), spread_deg=52.0, scale_len=scale_len,
    )
    l_key = add_area(
        col, "L_Profile_Key", (68.0, -96.0, 48.0), (15.0, 0.0, 25.0),
        (120.0, 100.0), 0.19, color=(1.0, 0.96, 0.91), spread_deg=70.0, scale_len=scale_len,
    )
    l_fill = add_area(
        col, "L_Profile_Fill", (115.0, 68.0, 24.0), (15.0, 0.0, 24.5),
        (140.0, 120.0), 0.055, color=(0.94, 0.94, 0.96), spread_deg=100.0, scale_len=scale_len,
    )

    for lo, target_e in ((l_rim, 0.28), (l_key, 0.19), (l_fill, 0.055)):
        lo.data.energy = target_e * 0.35
        lo.data.keyframe_insert(data_path="energy", frame=0)
        lo.data.energy = target_e
        lo.data.keyframe_insert(data_path="energy", frame=15)
        lo.data.energy = target_e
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
    # Micro-rotation d'entrée de 2 deg sur f00..f42, totalement figée f42..f59
    for fi, az_deg, ortho_mm in ((0, -2.0, float(sh["camera"]["ortho_scale_start_mm"])), (42, 0.0, float(sh["camera"]["ortho_scale_end_mm"])), (59, 0.0, float(sh["camera"]["ortho_scale_end_mm"]))):
        rad = math.radians(az_deg)
        cx = tgt_mm[0] + dist * math.cos(rad)
        cy = tgt_mm[1] + dist * math.sin(rad)
        aim_obj(cam, (cx, cy, 25.0), tgt_mm, scale_len)
        cam.keyframe_insert(data_path="location", frame=fi)
        cam.keyframe_insert(data_path="rotation_euler", frame=fi)
        cam.data.ortho_scale = mm(ortho_mm, scale_len)
        cam.data.keyframe_insert(data_path="ortho_scale", frame=fi)

    set_bezier_fcurves(cam)
    set_bezier_fcurves(cam.data)
    return finalize_and_save(scene, preset, "SHOT_01")


def prepare_shot_02(preset: dict) -> Path:
    """SHOT_02 : f060..f119 (local 0..59) — 3/4 sculpté, push-in +6% & Light Sweep continu."""
    scene, scale_len, col, _ = reset_base_scene(preset, "SHOT_02")

    add_area(col, "L_Rim_Copper", (-60.0, 95.0, 52.0), (14.0, 0.0, 26.0), (95.0, 60.0), 0.24, color=(0.95, 0.68, 0.45), spread_deg=55.0, scale_len=scale_len)
    add_area(col, "L_Soft_Fill", (-85.0, -75.0, 38.0), (14.0, 0.0, 24.0), (130.0, 110.0), 0.06, color=(0.95, 0.94, 0.92), spread_deg=100.0, scale_len=scale_len)
    sweep = add_area(col, "L_Strip_Sweep", (-38.0, -98.0, 42.0), (15.0, -1.0, 25.0), (24.0, 130.0), 0.25, color=(1.0, 0.97, 0.92), spread_deg=42.0, scale_len=scale_len)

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
        cx = tgt_mm[0] + dist * math.cos(ang)
        cy = tgt_mm[1] + dist * math.sin(ang)
        cz = 52.0 - 2.0 * u
        aim_obj(cam, (cx, cy, cz), tgt_mm, scale_len)
        cam.keyframe_insert(data_path="location", frame=fi)
        cam.keyframe_insert(data_path="rotation_euler", frame=fi)

        lx = -38.0 + 120.0 * u
        aim_obj(sweep, (lx, -98.0, 42.0), (15.0, -1.0, 25.0), scale_len)
        sweep.keyframe_insert(data_path="location", frame=fi)
        sweep.keyframe_insert(data_path="rotation_euler", frame=fi)

    set_bezier_fcurves(cam)
    set_bezier_fcurves(sweep)
    return finalize_and_save(scene, preset, "SHOT_02")


def prepare_shot_03(preset: dict) -> Path:
    """SHOT_03 : f120..f191 (local 0..71) — Duo ORTHO face, écartement stéréo f00..f36, pause f36..f71."""
    scene, scale_len, col, mats = reset_base_scene(preset, "SHOT_03")
    sh = preset["shots"]["SHOT_03"]

    # Éclairage studio diffus + drapeaux Negative Fill pour détacher le titane sur #EAE4DC
    add_area(col, "L_Key_Stereo", (-55.0, -105.0, 64.0), (0.0, 0.0, 25.0), (180.0, 120.0), 0.31, color=(1.0, 0.96, 0.91), spread_deg=85.0, scale_len=scale_len)
    add_area(col, "L_Rim_Stereo", (40.0, 105.0, 56.0), (0.0, 0.0, 25.0), (170.0, 95.0), 0.19, color=(1.0, 0.93, 0.86), spread_deg=75.0, scale_len=scale_len)
    add_plane(col, "NegFill_Left", (-72.0, -15.0, 25.0), (0.0, 0.0, 25.0), (110.0, 110.0), mats["neg_fill"], scale_len=scale_len, visible_camera=False)
    add_plane(col, "NegFill_Right", (72.0, -15.0, 25.0), (0.0, 0.0, 25.0), (110.0, 110.0), mats["neg_fill"], scale_len=scale_len, visible_camera=False)

    # Rigs parents sans modifier les maillages v006 B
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

    # Écartement stéréo symétrique :
    # Au repos dans v006 B, chaque centre est à ±12.1 mm (~10.25% de 118 mm).
    # +3.0 mm -> ±15.1 mm (±12.8% W) à f00 (f120) ; +12.7 mm -> ±24.8 mm (±21.0% W) à f36..f71 (f156..f191)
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
    cam.data.ortho_scale = mm(float(sh["camera"]["ortho_scale_mm"]), scale_len)
    cam.data.shift_x = 0.0
    cam.data.shift_y = 0.0
    cam.data.dof.use_dof = False
    # Cible à z=21.0 mm pour centrer le duo vers 44% H et dégager 80% H pour "Sound, sculpted."
    aim_obj(cam, (0.0, -180.0, 21.0), (0.0, 0.0, 21.0), scale_len)

    return finalize_and_save(scene, preset, "SHOT_03")


def prepare_shot_04b(preset: dict) -> Path:
    """SHOT_04B : f192..f251 (local 0..59) — Duo DoF f/2.8, rack focus f06..f36 (f198..f228), calme f36..f59."""
    scene, scale_len, col, mats = reset_base_scene(preset, "SHOT_04B")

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
    cam.data.dof.aperture_fstop = 2.8

    tgt_mm = (2.0, 0.0, 24.5)
    pos0 = (98.0, -128.0, 43.0)
    pos1 = (94.0, -132.0, 41.5)
    d_back = (Vector((mm(-15.5, scale_len), 0.0, mm(25.0, scale_len))) - Vector((mm(pos0[0], scale_len), mm(pos0[1], scale_len), mm(pos0[2], scale_len)))).length
    d_front = (Vector((mm(15.5, scale_len), 0.0, mm(25.0, scale_len))) - Vector((mm(pos1[0], scale_len), mm(pos1[1], scale_len), mm(pos1[2], scale_len)))).length

    # Micro-orbite f00..f36 (f192..f228), calme sur stabilisation f36..f51 (f228..f243) + rideau f52..f59 (f244..f251)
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
    return finalize_and_save(scene, preset, "SHOT_04B")


def prepare_shot_05(preset: dict) -> Path:
    """SHOT_05 : f252..f311 (local 0..59) — Sol.1+2, glissement f00..f20 (f252..f272), packshot fixe f20..f59 (f272..f311)."""
    scene, scale_len, col, mats = reset_base_scene(preset, "SHOT_05")

    add_plane(col, "Shadow_Floor", (14.0, 0.0, 9.48), None, (1200.0, 1200.0), mats["stone_bg"], scale_len=scale_len, visible_camera=True)
    add_area(col, "L_Key_Lateral", (-75.0, -85.0, 68.0), (14.0, 0.0, 24.0), (120.0, 90.0), 0.33, color=(1.0, 0.96, 0.90), spread_deg=70.0, scale_len=scale_len)
    add_area(col, "L_Rim_Subtle", (20.0, 95.0, 58.0), (14.0, 0.0, 26.0), (100.0, 60.0), 0.15, color=(1.0, 0.94, 0.88), spread_deg=65.0, scale_len=scale_len)
    add_plane(col, "NegFill_Right", (62.0, -10.0, 28.0), (14.0, 0.0, 24.0), (110.0, 110.0), mats["neg_fill"], scale_len=scale_len, visible_camera=False)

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
    return finalize_and_save(scene, preset, "SHOT_05")


def main():
    preset = rpl.load_preset()
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    paths = [
        prepare_shot_01(preset),
        prepare_shot_02(preset),
        prepare_shot_03(preset),
        prepare_shot_04b(preset),
        prepare_shot_05(preset),
    ]
    for p in paths:
        print("Prepared production scene:", p)


if __name__ == "__main__":
    main()
