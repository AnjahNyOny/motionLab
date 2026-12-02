"""
NOVA ONE A2 v2 — Mission 07 Neutral Greybox Renderer (16 Views — Variant B Balanced A2)
Version: 1.0.0

Produces the exact 16 requested neutral greybox views (no LookDev, no textures, no logos):
1.  01_three_quarter_ext.png      (Trois-quarts extérieur, R isolé)
2.  02_ortho_front.png            (Face orthographique, R+L)
3.  03_ortho_profile.png          (Profil orthographique +X, R isolé)
4.  04_ortho_rear.png             (Vue arrière orthographique +Y, R+L, micro-évent A1)
5.  05_ortho_top.png              (Vue supérieure orthographique +Z, R isolé)
6.  06_ortho_bottom.png           (Vue inférieure orthographique -Z, R isolé)
7.  07_inner_ear_side.png         (Vue intérieure côté oreille -X, R isolé)
8.  08_closeup_head_stem.png      (Gros plan transition tête-tige)
9.  09_closeup_double_facet.png   (Gros plan double facette 8,5 deg)
10. 10_closeup_microvent.png      (Gros plan micro-évent A1)
11. 11_closeup_nozzle_b1.png      (Gros plan canule B1 + collet organique)
12. 12_section_tip_free.png       (Coupe axiale TIP_FREE / canule B1)
13. 13_wireframe.png              (Wireframe quads réels sur corps)
14. 14_case_open_earbuds.png      (Écouteurs dans boîtier ouvert -95°)
15. 15_case_closed.png            (Boîtier fermé 0°)
16. 16_section_clearances.png     (Coupe des jeux et dégagements boîtier fermé 0°)
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import bmesh
import bpy
from mathutils import Matrix, Vector

import v007_geometry as geom

RES_VIEW = (960, 600)
CYCLES_SAMPLES = 48


def make_neutral_mat(name: str, val: float, roughness: float) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    if mat.node_tree is None:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        bsdf.inputs["Base Color"].default_value = (val, val, val, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def configure_render(scene: bpy.types.Scene) -> str:
    scene.render.engine = "CYCLES"
    device_used = "CPU"
    prefs = bpy.context.preferences
    if "cycles" not in prefs.addons:
        try:
            bpy.ops.preferences.addon_enable(module="cycles")
        except Exception:
            pass
    if "cycles" in prefs.addons:
        cp = prefs.addons["cycles"].preferences
        cp.compute_device_type = "METAL"
        cp.refresh_devices()
        metal = [d for d in cp.devices if d.type == "METAL"]
        for d in cp.devices:
            d.use = d.type == "METAL"
        if metal:
            scene.cycles.device = "GPU"
            device_used = f"METAL ({', '.join(d.name for d in metal)})"
        else:
            scene.cycles.device = "CPU"
    scene.cycles.samples = CYCLES_SAMPLES
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    return device_used


def render_persp(
    scene: bpy.types.Scene,
    cam: bpy.types.Object,
    pos_mm: tuple[float, float, float],
    tgt_mm: tuple[float, float, float],
    lens: float,
    out_path: Path,
    scale_length: float,
    up_axis: str = "Y",
) -> None:
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.data.clip_start = geom.mm_to_bu(1.0, scale_length)
    cam.data.clip_end = geom.mm_to_bu(50000.0, scale_length)
    pos = Vector((geom.mm_to_bu(pos_mm[0], scale_length), geom.mm_to_bu(pos_mm[1], scale_length), geom.mm_to_bu(pos_mm[2], scale_length)))
    tgt = Vector((geom.mm_to_bu(tgt_mm[0], scale_length), geom.mm_to_bu(tgt_mm[1], scale_length), geom.mm_to_bu(tgt_mm[2], scale_length)))
    cam.location = pos
    cam.rotation_euler = (tgt - pos).to_track_quat("-Z", up_axis).to_euler()
    scene.render.resolution_x = RES_VIEW[0]
    scene.render.resolution_y = RES_VIEW[1]
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def render_ortho(
    scene: bpy.types.Scene,
    cam: bpy.types.Object,
    pos_mm: tuple[float, float, float],
    tgt_mm: tuple[float, float, float],
    ortho_scale_mm: float,
    out_path: Path,
    scale_length: float,
    up_axis: str = "Y",
) -> None:
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = geom.mm_to_bu(ortho_scale_mm, scale_length)
    cam.data.clip_start = geom.mm_to_bu(1.0, scale_length)
    cam.data.clip_end = geom.mm_to_bu(50000.0, scale_length)
    pos = Vector((geom.mm_to_bu(pos_mm[0], scale_length), geom.mm_to_bu(pos_mm[1], scale_length), geom.mm_to_bu(pos_mm[2], scale_length)))
    tgt = Vector((geom.mm_to_bu(tgt_mm[0], scale_length), geom.mm_to_bu(tgt_mm[1], scale_length), geom.mm_to_bu(tgt_mm[2], scale_length)))
    cam.location = pos
    cam.rotation_euler = (tgt - pos).to_track_quat("-Z", up_axis).to_euler()
    scene.render.resolution_x = RES_VIEW[0]
    scene.render.resolution_y = RES_VIEW[1]
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def _apply_boolean_cut(target_obj: bpy.types.Object, cutter_bm: bmesh.types.BMesh, col: bpy.types.Collection, cut_name: str) -> None:
    bmesh.ops.recalc_face_normals(cutter_bm, faces=cutter_bm.faces)
    cmesh = bpy.data.meshes.new(cut_name)
    cutter_bm.to_mesh(cmesh)
    cutter_bm.free()
    cutter = bpy.data.objects.new(cut_name, cmesh)
    geom.link_to_collection(cutter, col)
    if target_obj.parent is not None:
        cutter.parent = target_obj.parent
        cutter.matrix_parent_inverse = Matrix.Identity(4)
        cutter.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()

    mod = target_obj.modifiers.new(name=cut_name, type="BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter
    bpy.context.view_layer.objects.active = target_obj
    bpy.ops.object.modifier_apply(modifier=cut_name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    bpy.data.meshes.remove(cmesh)


def _setup_neutral_lighting(scene: bpy.types.Scene, col_studio: bpy.types.Collection, scale_length: float) -> dict[str, bpy.types.Object]:
    if scene.world and scene.world.node_tree:
        bg = scene.world.node_tree.nodes.get("Background")
        if bg is not None:
            bg.inputs["Color"].default_value = (0.045, 0.047, 0.052, 1.0)
            bg.inputs["Strength"].default_value = 0.65

    for lname, energy in (("Light_Key", 0.36), ("Light_Fill", 0.06), ("Light_Rim", 0.42), ("Light_Rear", 0.24)):
        lo = bpy.data.objects.get(lname)
        if lo is not None and lo.data is not None:
            lo.data.energy = energy

    lights: dict[str, bpy.types.Object] = {}
    specs = [
        ("_Raking_FrontOut", (45.0, -115.0, 38.0), (18.0, 0.0, 25.0), (110.0, 75.0), 0.16, 48.0),
        ("_Raking_RearVent", (-55.0, 95.0, 52.0), (-6.0, 4.0, 32.0), (110.0, 75.0), 0.14, 55.0),
        ("_Bottom_Fill", (14.0, -35.0, -110.0), (14.0, 0.0, 18.0), (140.0, 140.0), 0.12, 85.0),
        ("_Inner_Ear_Key", (-95.0, -55.0, 58.0), (13.0, 0.0, 26.0), (130.0, 100.0), 0.18, 65.0),
    ]
    for name, pos_mm, tgt_mm, sz_mm, energy, spread_deg in specs:
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = geom.mm_to_bu(sz_mm[0], scale_length)
        ld.size_y = geom.mm_to_bu(sz_mm[1], scale_length)
        ld.energy = energy
        ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name=name, object_data=ld)
        geom.link_to_collection(lo, col_studio)
        pos = Vector((geom.mm_to_bu(pos_mm[0], scale_length), geom.mm_to_bu(pos_mm[1], scale_length), geom.mm_to_bu(pos_mm[2], scale_length)))
        tgt = Vector((geom.mm_to_bu(tgt_mm[0], scale_length), geom.mm_to_bu(tgt_mm[1], scale_length), geom.mm_to_bu(tgt_mm[2], scale_length)))
        lo.location = pos
        lo.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        lights[name] = lo
    return lights


def render_16_freeze_views(
    scene: bpy.types.Scene,
    build_result: dict[str, Any],
    case_objs: list[bpy.types.Object],
    pivot: bpy.types.Object,
    open_angle_deg: float,
    out_dir: Path,
    scale_length: float,
) -> list[str]:
    """Render all 16 requested neutral Greybox views. Performs in-memory cuts only at the end."""
    eb = build_result["objects"]
    col_eb = bpy.data.collections["PRODUCT_EARBUDS"]
    col_case = bpy.data.collections["PRODUCT_CASE"]
    col_studio = bpy.data.collections["STUDIO"]
    cam = bpy.data.objects["Camera_Main_3Q"]
    floor_obj = bpy.data.objects["Studio_Cyclorama"]

    extra_lights = _setup_neutral_lighting(scene, col_studio, scale_length)
    rendered: list[str] = []

    def set_left_vis(vis: bool) -> None:
        for lk in ("L_Body", "L_Nozzle", "L_Tip"):
            eb[lk].hide_render = not vis

    for co in case_objs:
        co.hide_render = True
    extra_lights["_Inner_Ear_Key"].hide_render = True

    # 1. Trois-quarts extérieur (R isolé)
    set_left_vis(False)
    floor_obj.hide_render = False
    floor_obj.location.z = geom.mm_to_bu(9.48, scale_length)
    bpy.context.view_layer.update()
    p = out_dir / "01_three_quarter_ext.png"
    render_persp(scene, cam, (88.0, -108.0, 47.0), (13.5, -0.5, 24.8), 85.0, p, scale_length)
    rendered.append(p.name)

    floor_obj.hide_render = True

    # 2. Face orthographique (R+L)
    set_left_vis(True)
    bpy.context.view_layer.update()
    p = out_dir / "02_ortho_front.png"
    render_ortho(scene, cam, (0.0, -180.0, 25.0), (0.0, 0.0, 25.0), 66.0, p, scale_length)
    rendered.append(p.name)

    # 3. Profil orthographique +X (R isolé)
    set_left_vis(False)
    bpy.context.view_layer.update()
    p = out_dir / "03_ortho_profile.png"
    render_ortho(scene, cam, (160.0, 0.0, 25.0), (15.0, 0.0, 25.0), 60.0, p, scale_length)
    rendered.append(p.name)

    # 4. Vue arrière +Y (R+L)
    set_left_vis(True)
    bpy.context.view_layer.update()
    p = out_dir / "04_ortho_rear.png"
    render_ortho(scene, cam, (0.0, 180.0, 25.0), (0.0, 0.0, 25.0), 66.0, p, scale_length)
    rendered.append(p.name)

    # 5. Vue supérieure +Z (R isolé)
    set_left_vis(False)
    bpy.context.view_layer.update()
    p = out_dir / "05_ortho_top.png"
    render_ortho(scene, cam, (13.5, -0.5, 160.0), (13.5, -0.5, 25.0), 36.0, p, scale_length, up_axis="Y")
    rendered.append(p.name)

    # 6. Vue inférieure -Z (R isolé)
    p = out_dir / "06_ortho_bottom.png"
    render_ortho(scene, cam, (13.5, -0.5, -140.0), (13.5, -0.5, 25.0), 36.0, p, scale_length, up_axis="Y")
    rendered.append(p.name)

    # 7. Vue intérieure côté oreille -X (R isolé, éclairage dédié côté oreille)
    extra_lights["_Inner_Ear_Key"].hide_render = False
    bpy.context.view_layer.update()
    p = out_dir / "07_inner_ear_side.png"
    render_ortho(scene, cam, (-160.0, 0.0, 25.0), (13.5, 0.0, 25.0), 60.0, p, scale_length)
    rendered.append(p.name)
    extra_lights["_Inner_Ear_Key"].hide_render = True

    # 8. Gros plan tête-tige
    floor_obj.hide_render = False
    bpy.context.view_layer.update()
    p = out_dir / "08_closeup_head_stem.png"
    render_persp(scene, cam, (42.0, -54.0, 29.0), (16.5, -0.5, 25.5), 85.0, p, scale_length)
    rendered.append(p.name)

    # 9. Gros plan double facette 8,5 deg
    p = out_dir / "09_closeup_double_facet.png"
    render_persp(scene, cam, (68.0, -44.0, 34.0), (19.0, 0.2, 26.5), 85.0, p, scale_length)
    rendered.append(p.name)

    # 10. Gros plan micro-évent A1
    p = out_dir / "10_closeup_microvent.png"
    render_persp(scene, cam, (28.0, 44.0, 40.0), (17.2, 7.6, 34.6), 85.0, p, scale_length)
    rendered.append(p.name)

    # 11. Gros plan canule B1 + collet organique (embout masqué)
    floor_obj.hide_render = True
    eb["R_Tip"].hide_render = True
    mw_noz_r = eb["R_Nozzle"].matrix_world
    noz_mid_mm = (mw_noz_r @ Vector((0.0, 0.0, geom.mm_to_bu(1.75, scale_length)))) * (1000.0 * scale_length)
    ex_noz_r = (mw_noz_r.to_3x3() @ Vector((1.0, 0.0, 0.0))).normalized()
    cam_pos_b1 = noz_mid_mm + ex_noz_r * 65.0
    p = out_dir / "11_closeup_nozzle_b1.png"
    render_ortho(
        scene, cam,
        (cam_pos_b1.x, cam_pos_b1.y, cam_pos_b1.z),
        (noz_mid_mm.x, noz_mid_mm.y, noz_mid_mm.z),
        11.0, p, scale_length, up_axis="Z",
    )
    rendered.append(p.name)
    eb["R_Tip"].hide_render = False

    # 13. Wireframe quads réels (overlay WIREFRAME sur corps)
    floor_obj.hide_render = False
    mat_wire_line = make_neutral_mat("_Wire_Edge_Dark", 0.04, 0.5)
    wire_dup = eb["R_Body"].copy()
    wire_dup.data = eb["R_Body"].data.copy()
    wire_dup.name = "_Tmp_Wire_Overlay"
    geom.link_to_collection(wire_dup, col_eb)
    wire_dup.data.materials.clear()
    wire_dup.data.materials.append(mat_wire_line)
    wmod = wire_dup.modifiers.new(name="WireOverlay", type="WIREFRAME")
    wmod.thickness = geom.mm_to_bu(0.045, scale_length)
    wmod.offset = 1.0
    wmod.use_replace = True
    wmod.use_even_offset = True
    bpy.context.view_layer.update()

    p = out_dir / "13_wireframe.png"
    render_persp(scene, cam, (66.0, -76.0, 42.0), (14.5, -0.2, 25.8), 85.0, p, scale_length)
    rendered.append(p.name)
    bpy.data.objects.remove(wire_dup, do_unlink=True)

    # -----------------------------------------------------------------------
    # Vues boîtier (14, 15) avant toute coupe booléenne destructive
    # -----------------------------------------------------------------------
    set_left_vis(True)
    for co in case_objs:
        co.hide_render = False
    floor_obj.hide_render = False
    floor_obj.location.z = 0.0

    # 14. Écouteurs dans boîtier ouvert (-95 deg)
    pivot.rotation_euler = (math.radians(open_angle_deg), 0.0, 0.0)
    bpy.context.view_layer.update()
    p = out_dir / "14_case_open_earbuds.png"
    render_persp(scene, cam, (165.0, -285.0, 175.0), (0.0, 4.0, 28.0), 85.0, p, scale_length)
    rendered.append(p.name)

    # 15. Boîtier fermé (0 deg)
    pivot.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    p = out_dir / "15_case_closed.png"
    render_persp(scene, cam, (165.0, -285.0, 145.0), (0.0, 0.0, 24.0), 85.0, p, scale_length)
    rendered.append(p.name)

    # 16. Coupe des jeux et dégagements (boîtier fermé 0°, coupe Y < -1.2 mm sur boîtier seul)
    floor_obj.hide_render = True
    for o in (bpy.data.objects["NOVA_Case_Base"], bpy.data.objects["NOVA_Case_Lid"], bpy.data.objects["NOVA_Case_Lid_Liner"]):
        cbm = bmesh.new()
        bmesh.ops.create_cube(cbm, size=1.0)
        bmesh.ops.scale(
            cbm,
            vec=(geom.mm_to_bu(90.0, scale_length), geom.mm_to_bu(40.0, scale_length), geom.mm_to_bu(100.0, scale_length)),
            verts=cbm.verts,
        )
        bmesh.ops.translate(
            cbm,
            vec=Vector((0.0, geom.mm_to_bu(-21.2, scale_length), geom.mm_to_bu(25.0, scale_length))),
            verts=cbm.verts,
        )
        bmesh.ops.transform(cbm, matrix=o.matrix_world.inverted(), verts=cbm.verts)
        _apply_boolean_cut(o, cbm, col_case, f"_ycut_{o.name}")

    bpy.context.view_layer.update()
    p = out_dir / "16_section_clearances.png"
    render_ortho(scene, cam, (0.0, -200.0, 25.0), (0.0, 0.0, 25.0), 70.0, p, scale_length)
    rendered.append(p.name)

    # 12. Coupe axiale TIP_FREE G1 / canule B1 (coupe locale X > 0 en mémoire)
    for co in case_objs:
        co.hide_render = True
    set_left_vis(False)
    for o in (eb["R_Tip"], eb["R_Nozzle"]):
        cbm = bmesh.new()
        bmesh.ops.create_cube(cbm, size=1.0)
        bmesh.ops.scale(
            cbm,
            vec=(geom.mm_to_bu(20.0, scale_length), geom.mm_to_bu(20.0, scale_length), geom.mm_to_bu(20.0, scale_length)),
            verts=cbm.verts,
        )
        bmesh.ops.translate(cbm, vec=Vector((geom.mm_to_bu(10.0, scale_length), 0.0, geom.mm_to_bu(4.0, scale_length))), verts=cbm.verts)
        _apply_boolean_cut(o, cbm, col_eb, f"_axcut_{o.name}")

    bpy.context.view_layer.update()
    tip_mid_mm = (mw_noz_r @ Vector((0.0, 0.0, geom.mm_to_bu(4.55, scale_length)))) * (1000.0 * scale_length)
    cam_pos_sec = tip_mid_mm + ex_noz_r * 65.0
    p = out_dir / "12_section_tip_free.png"
    render_ortho(
        scene, cam,
        (cam_pos_sec.x, cam_pos_sec.y, cam_pos_sec.z),
        (tip_mid_mm.x, tip_mid_mm.y, tip_mid_mm.z),
        14.2, p, scale_length, up_axis="Z",
    )
    rendered.append(p.name)

    return sorted(rendered)
