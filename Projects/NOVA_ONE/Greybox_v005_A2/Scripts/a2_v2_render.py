"""
NOVA ONE A2 v2 — Neutral Greybox Studio & Diagnostic Renders
Version: 1.0.0

Generates 14 diagnostic control views (PERSP and true ORTHO) using strictly neutral
Greybox clay materials (no LookDev, no branding, no textures).
In-memory cross-section cuts and wireframe swaps are performed ONLY AFTER the clean
.blend file has already been saved.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import bmesh
import bpy
from mathutils import Matrix, Vector

import a2_v2_geometry as geom

RES_MAIN = (800, 450)
RES_DIAG = (640, 360)
CYCLES_SAMPLES = 40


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


def make_wireframe_material(name: str) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.45
    bsdf.inputs["Metallic"].default_value = 0.0
    wire = nt.nodes.new("ShaderNodeWireframe")
    wire.use_pixel_size = True
    wire.inputs["Size"].default_value = 1.15
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.58, 0.58, 0.59, 1.0)
    mix.inputs["B"].default_value = (0.04, 0.04, 0.045, 1.0)
    nt.links.new(wire.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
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
    res: tuple[int, int],
    out_path: Path,
    scale_length: float,
) -> None:
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.data.clip_start = geom.mm_to_bu(1.0, scale_length)
    cam.data.clip_end = geom.mm_to_bu(50000.0, scale_length)
    pos = Vector((geom.mm_to_bu(pos_mm[0], scale_length), geom.mm_to_bu(pos_mm[1], scale_length), geom.mm_to_bu(pos_mm[2], scale_length)))
    tgt = Vector((geom.mm_to_bu(tgt_mm[0], scale_length), geom.mm_to_bu(tgt_mm[1], scale_length), geom.mm_to_bu(tgt_mm[2], scale_length)))
    cam.location = pos
    cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def render_ortho(
    scene: bpy.types.Scene,
    cam: bpy.types.Object,
    pos_mm: tuple[float, float, float],
    tgt_mm: tuple[float, float, float],
    ortho_scale_mm: float,
    res: tuple[int, int],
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
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def _apply_boolean_cut(
    target_obj: bpy.types.Object,
    cutter_bm: bmesh.types.BMesh,
    col: bpy.types.Collection,
    cut_name: str,
) -> None:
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


def _cut_front_half_case(objs: list[bpy.types.Object], col: bpy.types.Collection, scale_length: float) -> None:
    """In-memory Y < -1.2 mm cut on case parts only (earbuds remain intact)."""
    for o in objs:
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
        _apply_boolean_cut(o, cbm, col, f"_ycut_{o.name}")


def _cut_nozzle_tip_axial_half(
    obj_noz: bpy.types.Object,
    obj_tip: bpy.types.Object,
    col: bpy.types.Collection,
    scale_length: float,
) -> None:
    """In-memory axial half-cut along nozzle local X > 0 plane (faces +ex_noz_r camera)."""
    for o in (obj_tip, obj_noz):
        cbm = bmesh.new()
        bmesh.ops.create_cube(cbm, size=1.0)
        bmesh.ops.scale(
            cbm,
            vec=(geom.mm_to_bu(20.0, scale_length), geom.mm_to_bu(20.0, scale_length), geom.mm_to_bu(20.0, scale_length)),
            verts=cbm.verts,
        )
        # Cut local X > 0 (camera looks from +ex_noz_r toward origin in nozzle local frame)
        bmesh.ops.translate(
            cbm,
            vec=Vector((geom.mm_to_bu(10.0, scale_length), 0.0, geom.mm_to_bu(4.0, scale_length))),
            verts=cbm.verts,
        )
        _apply_boolean_cut(o, cbm, col, f"_axcut_{o.name}")


def _add_raking_light(col_studio: bpy.types.Collection, scale_length: float) -> bpy.types.Object:
    """Add a gentle studio raking key-accent for greybox readability of subtle A2 facets & A1 vent."""
    ld = bpy.data.lights.new(name="_Greybox_Raking", type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = geom.mm_to_bu(160.0, scale_length)
    ld.size_y = geom.mm_to_bu(110.0, scale_length)
    ld.energy = 0.08
    ld.spread = math.radians(65.0)
    lo = bpy.data.objects.new(name="_Greybox_Raking", object_data=ld)
    geom.link_to_collection(lo, col_studio)
    pos = Vector((geom.mm_to_bu(85.0, scale_length), geom.mm_to_bu(105.0, scale_length), geom.mm_to_bu(55.0, scale_length)))
    tgt = Vector((geom.mm_to_bu(15.0, scale_length), 0.0, geom.mm_to_bu(25.0, scale_length)))
    lo.location = pos
    lo.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
    return lo


def render_all_control_views(
    scene: bpy.types.Scene,
    build_result: dict[str, Any],
    case_objs: list[bpy.types.Object],
    pivot: bpy.types.Object,
    open_angle_deg: float,
    renders_dir: Path,
    scale_length: float,
) -> list[str]:
    """Render all 14 required control views (PERSP + true ORTHO). Mutates scene in-memory at the end."""
    eb = build_result["objects"]
    col_eb = bpy.data.collections["PRODUCT_EARBUDS"]
    col_case = bpy.data.collections["PRODUCT_CASE"]
    col_studio = bpy.data.collections["STUDIO"]
    cam = bpy.data.objects["Camera_Main_3Q"]
    floor_obj = bpy.data.objects["Studio_Cyclorama"]

    mat_body = eb["R_Body"].data.materials[0]
    mat_wire = make_wireframe_material("Wire_Grey_Topology")

    rendered_files: list[str] = []

    # -----------------------------------------------------------------------
    # Part A: Isolated Earbud Views (hide case, raise cyclorama floor to Z = 9.48 mm)
    # -----------------------------------------------------------------------
    for co in case_objs:
        co.hide_render = True
    floor_obj.location.z = geom.mm_to_bu(9.48, scale_length)
    rake_light = _add_raking_light(col_studio, scale_length)
    bpy.context.view_layer.update()

    # 1a. Three-quarter Right (PERSP 85 mm — isolate Right earbud for clean full silhouette)
    for lk in ("L_Body", "L_Nozzle", "L_Tip"):
        eb[lk].hide_render = True
    p = renders_dir / "01a_three_quarter_R.png"
    render_persp(scene, cam, (92.0, -118.0, 49.0), (14.0, -0.5, 24.5), 85.0, RES_MAIN, p, scale_length)
    rendered_files.append(p.name)
    for lk in ("L_Body", "L_Nozzle", "L_Tip"):
        eb[lk].hide_render = False

    # 1b. Three-quarter Left (PERSP 85 mm — isolate Left earbud for clean full silhouette)
    for rk in ("R_Body", "R_Nozzle", "R_Tip"):
        eb[rk].hide_render = True
    p = renders_dir / "01b_three_quarter_L.png"
    render_persp(scene, cam, (-92.0, -118.0, 49.0), (-14.0, -0.5, 24.5), 85.0, RES_MAIN, p, scale_length)
    rendered_files.append(p.name)
    for rk in ("R_Body", "R_Nozzle", "R_Tip"):
        eb[rk].hide_render = False

    # 2. Orthographic Front (both earbuds, full 31 mm height + margins)
    p = renders_dir / "02_ortho_front.png"
    render_ortho(scene, cam, (0.0, -180.0, 25.0), (0.0, 0.0, 25.0), 70.0, RES_DIAG, p, scale_length)
    rendered_files.append(p.name)

    # 3. Orthographic Profile (Right earbud outer +X face, full 31 mm height + margins)
    for lk in ("L_Body", "L_Nozzle", "L_Tip"):
        eb[lk].hide_render = True
    rake_light.data.energy = 0.03
    p = renders_dir / "03_ortho_profile.png"
    render_ortho(scene, cam, (160.0, 0.0, 25.0), (15.0, 0.0, 25.0), 66.0, RES_DIAG, p, scale_length)
    rendered_files.append(p.name)
    rake_light.data.energy = 0.08
    for lk in ("L_Body", "L_Nozzle", "L_Tip"):
        eb[lk].hide_render = False

    # 4. Orthographic Rear (both earbuds from +Y, horizontal micro-vent A1 clearly visible)
    p = renders_dir / "04_ortho_rear.png"
    render_ortho(scene, cam, (0.0, 180.0, 25.0), (0.0, 0.0, 25.0), 70.0, RES_DIAG, p, scale_length)
    rendered_files.append(p.name)

    # 5. Close-up Head / Stem transition (Right earbud inner-front view)
    p = renders_dir / "05_closeup_head_stem.png"
    render_persp(scene, cam, (42.0, -56.0, 30.0), (16.5, -0.5, 25.0), 85.0, RES_DIAG, p, scale_length)
    rendered_files.append(p.name)

    # 6. Close-up Double Facet external + softened central ridge (Right outer +X face)
    rake_light.data.energy = 0.04
    p = renders_dir / "06_closeup_double_facet.png"
    render_persp(scene, cam, (70.0, -48.0, 35.0), (19.0, 0.2, 26.5), 85.0, RES_DIAG, p, scale_length)
    rendered_files.append(p.name)
    rake_light.data.energy = 0.08

    # 7. Orthographic Close-up Nozzle / Flange B1 (Tips hidden, camera along +ex_noz_r perpendicular to axis)
    eb["R_Tip"].hide_render = True
    eb["L_Tip"].hide_render = True
    eb["L_Body"].hide_render = True
    eb["L_Nozzle"].hide_render = True
    mw_noz_r = eb["R_Nozzle"].matrix_world
    noz_mid_mm = (mw_noz_r @ Vector((0.0, 0.0, geom.mm_to_bu(1.80, scale_length)))) * (1000.0 * scale_length)
    ex_noz_r = (mw_noz_r.to_3x3() @ Vector((1.0, 0.0, 0.0))).normalized()
    cam_pos_b1 = noz_mid_mm + ex_noz_r * 65.0
    p = renders_dir / "07_closeup_nozzle_flange_B1.png"
    render_ortho(
        scene, cam,
        (cam_pos_b1.x, cam_pos_b1.y, cam_pos_b1.z),
        (noz_mid_mm.x, noz_mid_mm.y, noz_mid_mm.z),
        10.5, RES_DIAG, p, scale_length, up_axis="Z",
    )
    rendered_files.append(p.name)

    # 8. Close-up TIP_FREE & Head clearance (Right tip visible)
    eb["R_Tip"].hide_render = False
    p = renders_dir / "08_closeup_tip_free.png"
    render_persp(scene, cam, (22.0, -58.0, 37.0), (8.5, -1.0, 30.5), 85.0, RES_DIAG, p, scale_length)
    rendered_files.append(p.name)

    # 11. Wireframe / Topology view on Right Earbud
    eb["R_Body"].data.materials[0] = mat_wire
    p = renders_dir / "11_wireframe_topology.png"
    render_persp(scene, cam, (66.0, -76.0, 41.0), (14.5, -0.2, 26.0), 85.0, RES_DIAG, p, scale_length)
    rendered_files.append(p.name)
    eb["R_Body"].data.materials[0] = mat_body

    eb["L_Body"].hide_render = False
    eb["L_Nozzle"].hide_render = False
    eb["L_Tip"].hide_render = False

    # -----------------------------------------------------------------------
    # Part B: Case Integration Views (restore floor Z=0, unhide case)
    # -----------------------------------------------------------------------
    floor_obj.location.z = 0.0
    for co in case_objs:
        co.hide_render = False
    rake_light.hide_render = True

    # 9. Earbuds in open case (-95 deg)
    pivot.rotation_euler = (math.radians(open_angle_deg), 0.0, 0.0)
    bpy.context.view_layer.update()
    p = renders_dir / "09_earbuds_in_case_open.png"
    render_persp(scene, cam, (165.0, -285.0, 175.0), (0.0, 4.0, 28.0), 85.0, RES_MAIN, p, scale_length)
    rendered_files.append(p.name)

    # 10. Closed case (0 deg)
    pivot.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    p = renders_dir / "10_case_closed.png"
    render_persp(scene, cam, (165.0, -285.0, 145.0), (0.0, 0.0, 24.0), 85.0, RES_MAIN, p, scale_length)
    rendered_files.append(p.name)

    # -----------------------------------------------------------------------
    # Part C: In-Memory Cross-Sections (Case Clearance Section & B1/TIP_FREE Section)
    # -----------------------------------------------------------------------
    _cut_front_half_case(
        [bpy.data.objects["NOVA_Case_Base"], bpy.data.objects["NOVA_Case_Lid"], bpy.data.objects["NOVA_Case_Lid_Liner"]],
        col_case,
        scale_length,
    )
    bpy.context.view_layer.update()
    p = renders_dir / "12_clearance_section_closed.png"
    render_ortho(scene, cam, (0.0, -200.0, 25.0), (0.0, 0.0, 25.0), 70.0, RES_DIAG, p, scale_length)
    rendered_files.append(p.name)

    # 8b. Orthographic Axial Section of B1 Nozzle / TIP_FREE interface (camera along +ex_noz_r)
    for co in case_objs:
        co.hide_render = True
    eb["L_Body"].hide_render = True
    eb["L_Nozzle"].hide_render = True
    eb["L_Tip"].hide_render = True
    floor_obj.location.z = geom.mm_to_bu(9.48, scale_length)
    rake_light.hide_render = False
    _cut_nozzle_tip_axial_half(eb["R_Nozzle"], eb["R_Tip"], col_eb, scale_length)
    bpy.context.view_layer.update()

    tip_mid_mm = (mw_noz_r @ Vector((0.0, 0.0, geom.mm_to_bu(4.50, scale_length)))) * (1000.0 * scale_length)
    cam_pos_sec = tip_mid_mm + ex_noz_r * 65.0
    p = renders_dir / "08b_section_nozzle_tip_B1.png"
    render_ortho(
        scene, cam,
        (cam_pos_sec.x, cam_pos_sec.y, cam_pos_sec.z),
        (tip_mid_mm.x, tip_mid_mm.y, tip_mid_mm.z),
        14.5, RES_DIAG, p, scale_length, up_axis="Z",
    )
    rendered_files.append(p.name)

    return rendered_files
