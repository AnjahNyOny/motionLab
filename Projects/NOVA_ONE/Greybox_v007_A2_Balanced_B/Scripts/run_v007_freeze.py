"""
NOVA ONE A2 v2 — Mission 07 Standalone Geometry Freeze Orchestrator (Variant B — Balanced A2)
Version: 1.0.0

Usage:
  /Applications/Blender.app/Contents/MacOS/Blender -b --python "Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Scripts/run_v007_freeze.py"
"""

from __future__ import annotations

import json
import math
import platform
import resource
import sys
import time
from pathlib import Path

import bpy

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v007_audit as audit  # noqa: E402
import v007_geometry as geom  # noqa: E402
import v007_render as rnd  # noqa: E402

OPEN_ANGLE_DEG = -95.0


def _purge_unused_orphans() -> dict[str, int]:
    removed = {"meshes": 0, "materials": 0, "objects": 0}
    for _ in range(3):
        for m in list(bpy.data.meshes):
            if m.users == 0:
                bpy.data.meshes.remove(m)
                removed["meshes"] += 1
        for mat in list(bpy.data.materials):
            if mat.users == 0:
                bpy.data.materials.remove(mat)
                removed["materials"] += 1
    return removed


def main() -> None:
    t0 = time.perf_counter()

    project_dir = SCRIPTS_DIR.parent
    workspace_root = project_dir.parents[2]
    stage1_blend = workspace_root / "Projects" / "NOVA_ONE" / "Greybox_v004" / "Blender" / "NOVA_ONE_Greybox_v004_step1.blend"
    out_blend = project_dir / "Blender" / "NOVA_ONE_v007_A2_Balanced_B.blend"
    audit_json = project_dir / "Reports" / "audit_v007_Balanced_B.json"
    renders_dir = project_dir / "Renders"
    log_path = project_dir / "Logs" / "v007_Balanced_B.log"

    if not stage1_blend.exists():
        raise FileNotFoundError(f"Read-only Stage 1 reference not found: {stage1_blend}")

    bpy.ops.wm.open_mainfile(filepath=str(stage1_blend))
    scene = bpy.context.scene
    scale_length = geom.assert_units(scene)
    t_load = time.perf_counter()

    # Neutral clay materials for final greybox (no LookDev, metallic=0)
    materials = {
        "body": rnd.make_neutral_mat("Greybox_Body_Balanced_B", 0.56, 0.42),
        "nozzle": rnd.make_neutral_mat("Greybox_Nozzle_B1", 0.28, 0.35),
        "tip": rnd.make_neutral_mat("Greybox_Tip_Free_Silicone_Neutral", 0.14, 0.62),
    }

    build_res = geom.build_earbuds_balanced_b(scene, materials)
    case_names = [
        "NOVA_Case_Base",
        "NOVA_Case_Lid",
        "NOVA_Case_Lid_Liner",
        "NOVA_Case_Hinge_Base",
        "NOVA_Case_Hinge_Lid",
    ]
    case_objs = [bpy.data.objects[n] for n in case_names]
    pivot = bpy.data.objects["NOVA_Lid_Pivot"]

    # Ensure deterministic closed resting pose (0 deg) in frozen scene
    pivot.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()

    dev_used = rnd.configure_render(scene)
    purged = _purge_unused_orphans()
    t_build = time.perf_counter()

    # Verify autonomy: zero external linked libraries or image dependencies
    external_libs = [lib.filepath for lib in bpy.data.libraries]
    external_imgs = [img.filepath for img in bpy.data.images if img.filepath]

    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    t_save = time.perf_counter()

    # Full real-mesh verification & Audits A–F
    report = audit.run_full_v007_audit(build_res, case_objs, pivot, OPEN_ANGLE_DEG, scale_length)
    t_audit = time.perf_counter()

    # Render all 16 greybox views (boolean cross-sections stay in memory only)
    rendered_views = rnd.render_16_freeze_views(
        scene, build_res, case_objs, pivot, OPEN_ANGLE_DEG, renders_dir, scale_length
    )
    t_render = time.perf_counter()

    peak_rss_mb = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0), 2)
    report["environment"] = {
        "blender_version": bpy.app.version_string,
        "python_version": platform.python_version(),
        "render_device": dev_used,
        "unit_system": scene.unit_settings.system,
        "scale_length": scene.unit_settings.scale_length,
        "length_unit": scene.unit_settings.length_unit,
        "output_blend": str(out_blend),
        "purged_orphans": purged,
        "autonomous_check": {
            "external_libraries_count": len(external_libs),
            "external_images_count": len(external_imgs),
            "is_autonomous": (len(external_libs) == 0 and len(external_imgs) == 0),
        },
        "rendered_views": rendered_views,
        "timings_s": {
            "load": round(t_load - t0, 3),
            "build": round(t_build - t_load, 3),
            "save": round(t_save - t_build, 3),
            "audit": round(t_audit - t_save, 3),
            "render": round(t_render - t_audit, 3),
            "total": round(t_render - t0, 3),
        },
        "peak_rss_mb": peak_rss_mb,
    }

    audit_json.write_text(json.dumps(report, indent=2, ensure_ascii=False))

    sc = report["surface_continuity"]
    v1 = report["verification_1_tip_free_continuity"]
    v2 = report["verification_2_double_facet"]
    v3 = report["verification_3_nozzle_b1_collar"]
    ab = report["audit_B_tip_nozzle"]
    ad = report["audit_D_kinematics_0_to_minus95"]
    ae = report["audit_E_vertical_extraction"]
    af = report["audit_F_symmetry_L_vs_R"]

    log_lines = [
        "=== MISSION 07 — NOVA ONE A2 BALANCED B GEOMETRY FREEZE LOG ===",
        f"Freeze Status: {report['freeze_status']}",
        f"Autonomous Blend Check: is_autonomous={report['environment']['autonomous_check']['is_autonomous']}",
        f"Timings (s): build={report['environment']['timings_s']['build']}, audit={report['environment']['timings_s']['audit']}, render={report['environment']['timings_s']['render']}, total={report['environment']['timings_s']['total']} | Peak RSS={peak_rss_mb} MB",
        f"V1 TIP_FREE Continuity: analytical_diff={v1['analytical_tangent_diff_deg']} deg | G0={v1['continuity_classification']['G0_position']} G1={v1['continuity_classification']['G1_tangent']} G2={v1['continuity_classification']['G2_curvature']} | v006_chord={v1['v006_sampling']['discrete_chord_angle_deg']} deg -> v007_chord={v1['v007_sampling']['discrete_chord_angle_deg']} deg",
        f"V2 Double Facet: nominal={v2['nominal_facet_half_angle_deg']} deg (inter-plane={v2['nominal_inter_facet_angle_deg']} deg) | measured_inter={v2['measured_inter_facet_angle_deg']} deg | ridge_Y0_Z24={v2['central_ridge_y0_dihedral_z24_deg']} deg | max_transv_edge={v2['max_transverse_dihedral_edge']['dihedral_deg']} deg at {v2['max_transverse_dihedral_edge']['mid_mm']}",
        f"V3 Nozzle B1 & Collar: collar_s={v3['zone_1_aesthetic_collar']['collar_s_range_near_shaft_mm']} | shaft_D={v3['zone_2_functional_B1_nozzle']['D_shaft_measured_mm']} flange_D={v3['zone_2_functional_B1_nozzle']['D_flange_measured_mm']} ramps={v3['zone_2_functional_B1_nozzle']['entry_ramp_measured_deg']}/{v3['zone_2_functional_B1_nozzle']['exit_ramp_measured_deg']} | geometry={v3['status_geometry_b1']} | silicone={v3['status_silicone_mechanics']}",
        f"Continuity: horiz_band={sc['outer_horizontal_band_max_dihedral_deg']} deg | pure_neck={sc['pure_head_stem_neck_max_dihedral_deg']} deg at {sc['pure_neck_max_pos_mm']} | collar_rim={sc['nozzle_collar_rim_max_dihedral_deg']} deg at {sc['nozzle_collar_rim_pos_mm']}",
        f"Audit B: R={ab['R']['status']} L={ab['L']['status']} confined=({ab['R']['confined_strictly_to_intended_bore_clamp']}, {ab['L']['confined_strictly_to_intended_bore_clamp']})",
        f"Audit D: max_cols={max(x['collision_count'] for x in ad.values())} max_uncert={max(x['uncertified_eff_count'] for x in ad.values())} min_eff={min(x['min_dist_eff_mm'] for x in ad.values())} mm",
        f"Audit E Extraction +Z: min={ae['min_dist_mm']} mm cols={ae['collision_count']} uncert={ae['uncertified_count']} [{ae['status']}]",
        f"Audit F Symmetry max_hausdorff={max(x['surface_hausdorff_mirror_err_mm'] for x in af.values())} mm",
        f"Rendered Views ({len(rendered_views)}): {', '.join(rendered_views)}",
    ]
    for oname, orep in report["objects"].items():
        if "Earbud" in oname:
            log_lines.append(
                f"OBJ {oname}: dims={orep['bbox_local_mm']['dims']} q={orep['topology']['quads']} t={orep['topology']['tris']} n={orep['topology']['ngons']} non_manif={orep['integrity']['non_manifold_edges']} self_int={orep['integrity']['self_intersections']} islands={orep['integrity']['connected_islands']} scale={orep['scale_world']} det={orep['det']}"
            )
    log_text = "\n".join(log_lines) + "\n"
    log_path.write_text(log_text)
    print(log_text)


if __name__ == "__main__":
    main()
