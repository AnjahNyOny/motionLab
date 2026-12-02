#!/usr/bin/env python3
"""
Mission 12 — Étape 1 : Préparation des 3 scènes Blender autonomes (SHOT_02, SHOT_04B, SHOT_05).

Usage :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Scripts/01_prepare_scenes.py"

Garanties :
  - Ouvre NOVA_ONE_v006_Variant_B.blend en lecture seule (jamais écrasé).
  - Sauvegarde 3 scènes autonomes dans Mission_12_LookDev_Pilot/Scenes/.
  - Zéro modification géométrique ; matériaux LookDev procéduraux conformes à C révisée.
"""

from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
PILOT_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot"
SCENES_DIR = PILOT_DIR / "Scenes"
V006_BLEND = LAB_ROOT / "Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/Blender/NOVA_ONE_v006_Variant_B.blend"


def mm(val: float, scale_len: float = 1.0) -> float:
    return val / (scale_len * 1000.0)


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_lin_rgba(hex_str: str) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    rgb = [srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4)]
    return (rgb[0], rgb[1], rgb[2], 1.0)


def make_lookdev_materials() -> dict[str, bpy.types.Material]:
    """Matériaux LookDev finalisés conformes à Sculpted Acoustic Studio (C révisée)."""
    mats = {}

    # 1. Titane argent chaud satiné avec micro-grain procédural subtil (sans bruit visuel)
    m_ti = bpy.data.materials.new("DA_Warm_Satin_Titanium_v2")
    m_ti.use_nodes = True
    nt = m_ti.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.65, 0.61, 0.55, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.92
    if "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = 0.22

    # Micro-grain satiné procédural en coordonnées Objet (échelle métrique ~4500)
    tex_coord = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4500.0
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Roughness"].default_value = 0.55
    links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    map_r = nodes.new("ShaderNodeMapRange")
    map_r.inputs["From Min"].default_value = 0.30
    map_r.inputs["From Max"].default_value = 0.70
    map_r.inputs["To Min"].default_value = 0.21
    map_r.inputs["To Max"].default_value = 0.27
    links.new(noise.outputs["Fac"], map_r.inputs["Value"])
    links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    bump.inputs["Distance"].default_value = 0.000012
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["titanium"] = m_ti

    # 2. Silicone gris fumé mat
    m_sil = bpy.data.materials.new("DA_Smoked_Silicone_v2")
    m_sil.use_nodes = True
    bsdf_s = m_sil.node_tree.nodes.get("Principled BSDF")
    bsdf_s.inputs["Base Color"].default_value = (0.115, 0.120, 0.132, 1.0)
    bsdf_s.inputs["Metallic"].default_value = 0.0
    bsdf_s.inputs["Roughness"].default_value = 0.62
    mats["silicone"] = m_sil

    # 3. Sol pierre claire #EAE4DC (pour préviz EEVEE & Shadow Catcher Cycles)
    m_stone = bpy.data.materials.new("DA_Warm_Stone_Bg_v2")
    m_stone.use_nodes = True
    bsdf_st = m_stone.node_tree.nodes.get("Principled BSDF")
    bsdf_st.inputs["Base Color"].default_value = hex_to_lin_rgba("#EAE4DC")
    bsdf_st.inputs["Metallic"].default_value = 0.0
    bsdf_st.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf_st.inputs:
        bsdf_st.inputs["Specular IOR Level"].default_value = 0.12
    mats["stone_bg"] = m_stone

    # 4. Drapeau Negative Fill (absorbeur noir)
    m_neg = bpy.data.materials.new("DA_Negative_Fill_v2")
    m_neg.use_nodes = True
    bsdf_n = m_neg.node_tree.nodes.get("Principled BSDF")
    bsdf_n.inputs["Base Color"].default_value = (0.006, 0.006, 0.007, 1.0)
    bsdf_n.inputs["Metallic"].default_value = 0.0
    bsdf_n.inputs["Roughness"].default_value = 1.0
    if "Specular IOR Level" in bsdf_n.inputs:
        bsdf_n.inputs["Specular IOR Level"].default_value = 0.0
    mats["neg_fill"] = m_neg

    return mats


def reset_base_scene(include_left: bool) -> tuple[bpy.types.Scene, float, bpy.types.Collection]:
    bpy.ops.wm.open_mainfile(filepath=str(V006_BLEND))
    scene = bpy.context.scene
    scale_len = scene.unit_settings.scale_length
    scene.render.fps = 24
    scene.render.fps_base = 1.0
    scene.frame_start = 0
    scene.frame_end = 17

    # Supprimer les anciennes lumières / boîtier / cyclorama greybox pour garder une scène propre
    for obj in list(bpy.data.objects):
        if obj.type == "LIGHT" or "Case" in obj.name or "Cyclorama" in obj.name:
            bpy.data.objects.remove(obj, do_unlink=True)

    mats = make_lookdev_materials()
    for side in ("R", "L"):
        vis = True if side == "R" else include_left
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
    # Stocker les noms dans scene pour référence propre
    return scene, scale_len, col, mats


def set_world(scene: bpy.types.Scene, hex_col: str, strength: float) -> None:
    if scene.world is None:
        scene.world = bpy.data.worlds.new("LookDevWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg is None:
        bg = scene.world.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = hex_to_lin_rgba(hex_col)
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


def aim_obj(obj: bpy.types.Object, pos_mm: tuple[float, float, float], tgt_mm: tuple[float, float, float], scale_len: float) -> None:
    pos = Vector((mm(pos_mm[0], scale_len), mm(pos_mm[1], scale_len), mm(pos_mm[2], scale_len)))
    tgt = Vector((mm(tgt_mm[0], scale_len), mm(tgt_mm[1], scale_len), mm(tgt_mm[2], scale_len)))
    obj.location = pos
    obj.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()


def set_bezier_fcurves(action_owner) -> None:
    if action_owner.animation_data and action_owner.animation_data.action:
        act = action_owner.animation_data.action
        if hasattr(act, "fcurves"):
            for fc in act.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"


def prepare_shot_02() -> Path:
    scene, scale_len, col, _ = reset_base_scene(include_left=False)
    set_world(scene, "#16181C", 0.55)

    # Lumière calibrée sous AgX (strip light à 0.25 W pour éviter la saturation vue à 0.38 W en Mission 11)
    add_area(col, "L_Rim_Copper", (-60.0, 95.0, 52.0), (14.0, 0.0, 26.0), (95.0, 60.0), 0.24, color=(0.95, 0.68, 0.45), spread_deg=55.0, scale_len=scale_len)
    add_area(col, "L_Soft_Fill", (-85.0, -75.0, 38.0), (14.0, 0.0, 24.0), (130.0, 110.0), 0.06, color=(0.95, 0.94, 0.92), spread_deg=100.0, scale_len=scale_len)
    sweep = add_area(col, "L_Strip_Sweep", (-38.0, -98.0, 42.0), (15.0, -1.0, 25.0), (24.0, 130.0), 0.25, color=(1.0, 0.97, 0.92), spread_deg=42.0, scale_len=scale_len)

    cam = bpy.data.objects["Camera_Main_3Q"]
    scene.camera = cam
    cam.data.type = "PERSP"
    cam.data.lens = 85.0
    cam.data.shift_x = 0.0
    cam.data.dof.use_dof = False

    tgt_mm = (14.5, -0.5, 24.5)
    for fi, u in ((0, 0.0), (8, 0.47), (17, 1.0)):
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

    out = SCENES_DIR / "NOVA_ONE_SHOT_02.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    return out


def prepare_shot_04b() -> Path:
    scene, scale_len, col, mats = reset_base_scene(include_left=True)
    set_world(scene, "#EAE4DC", 0.88)

    add_area(col, "L_Key", (-65.0, -90.0, 62.0), (0.0, 0.0, 25.0), (160.0, 110.0), 0.30, color=(1.0, 0.96, 0.91), spread_deg=85.0, scale_len=scale_len)
    add_area(col, "L_Rim", (45.0, 95.0, 50.0), (0.0, 0.0, 25.0), (140.0, 80.0), 0.18, color=(1.0, 0.92, 0.84), spread_deg=70.0, scale_len=scale_len)
    add_plane(col, "NegFill_Right", (72.0, -20.0, 26.0), (14.0, 0.0, 25.0), (110.0, 110.0), mats["neg_fill"], scale_len=scale_len, visible_camera=False)

    cam = bpy.data.objects["Camera_Main_3Q"]
    scene.camera = cam
    cam.data.type = "PERSP"
    cam.data.lens = 85.0
    cam.data.shift_x = 0.0
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 2.8

    tgt_mm = (2.0, 0.0, 24.5)
    # Micro-orbite douce 5° de f00 à f17 (marge confortable en bas du fût) + rack focus arrière -> avant
    pos0 = (98.0, -128.0, 43.0)
    pos1 = (94.0, -132.0, 41.5)
    d_back = (Vector((mm(-15.5, scale_len), 0.0, mm(25.0, scale_len))) - Vector((mm(pos0[0], scale_len), mm(pos0[1], scale_len), mm(pos0[2], scale_len)))).length
    d_front = (Vector((mm(15.5, scale_len), 0.0, mm(25.0, scale_len))) - Vector((mm(pos1[0], scale_len), mm(pos1[1], scale_len), mm(pos1[2], scale_len)))).length

    aim_obj(cam, pos0, tgt_mm, scale_len)
    cam.keyframe_insert(data_path="location", frame=0)
    cam.keyframe_insert(data_path="rotation_euler", frame=0)
    aim_obj(cam, pos1, tgt_mm, scale_len)
    cam.keyframe_insert(data_path="location", frame=17)
    cam.keyframe_insert(data_path="rotation_euler", frame=17)

    for fi, fd in ((0, d_back), (2, d_back), (13, d_front), (17, d_front)):
        cam.data.dof.focus_distance = fd
        cam.data.dof.keyframe_insert(data_path="focus_distance", frame=fi)

    set_bezier_fcurves(cam)
    set_bezier_fcurves(cam.data)

    out = SCENES_DIR / "NOVA_ONE_SHOT_04B.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    return out


def prepare_shot_05() -> Path:
    scene, scale_len, col, mats = reset_base_scene(include_left=False)
    set_world(scene, "#EAE4DC", 0.88)

    # Sol Shadow Catcher (Cycles RGBA) / sol pierre (EEVEE)
    add_plane(col, "Shadow_Floor", (14.0, 0.0, 9.48), None, (1200.0, 1200.0), mats["stone_bg"], scale_len=scale_len, visible_camera=True)
    # Sol.1 : Key latérale + Negative Fill droit
    add_area(col, "L_Key_Lateral", (-75.0, -85.0, 68.0), (14.0, 0.0, 24.0), (120.0, 90.0), 0.33, color=(1.0, 0.96, 0.90), spread_deg=70.0, scale_len=scale_len)
    add_area(col, "L_Rim_Subtle", (20.0, 95.0, 58.0), (14.0, 0.0, 26.0), (100.0, 60.0), 0.15, color=(1.0, 0.94, 0.88), spread_deg=65.0, scale_len=scale_len)
    add_plane(col, "NegFill_Right", (62.0, -10.0, 28.0), (14.0, 0.0, 24.0), (110.0, 110.0), mats["neg_fill"], scale_len=scale_len, visible_camera=False)

    cam = bpy.data.objects["Camera_Main_3Q"]
    scene.camera = cam
    cam.data.type = "PERSP"
    cam.data.lens = 85.0
    cam.data.dof.use_dof = False
    aim_obj(cam, (100.0, -132.0, 48.0), (14.5, -0.5, 24.5), scale_len)

    # Glissement d'installation très doux f00..f09 puis tenue immobile f10..f17
    for fi, sx in ((0, 0.24), (9, 0.21), (17, 0.21)):
        cam.data.shift_x = sx
        cam.data.keyframe_insert(data_path="shift_x", frame=fi)
    set_bezier_fcurves(cam.data)

    out = SCENES_DIR / "NOVA_ONE_SHOT_05.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    return out


def main():
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    p02 = prepare_shot_02()
    p04 = prepare_shot_04b()
    p05 = prepare_shot_05()
    print("Prepared scenes:", p02, p04, p05)


if __name__ == "__main__":
    main()
