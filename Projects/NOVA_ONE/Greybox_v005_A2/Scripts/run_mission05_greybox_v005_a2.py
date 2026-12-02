"""
MISSION 05 — NOVA ONE A2 v2 Greybox Blender Reconstruction Orchestrator
Version: 1.0.0

Loads v004 Stage 1 Case (read-only), builds NOVA ONE A2 v2 earbuds (Option B / B1 / TIP_FREE),
saves the intact .blend scene, runs full geometric & kinematic audits A-F, renders 14 diagnostic
views, and writes execution logs + JSON audit output.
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

import a2_v2_audit as audit  # noqa: E402
import a2_v2_geometry as geom  # noqa: E402
import a2_v2_render as rnd  # noqa: E402

OPEN_ANGLE_DEG = -95.0


def main() -> None:
    t0 = time.perf_counter()

    project_dir = SCRIPTS_DIR.parent
    workspace_root = project_dir.parents[2]
    stage1_blend = workspace_root / "Projects" / "NOVA_ONE" / "Greybox_v004" / "Blender" / "NOVA_ONE_Greybox_v004_step1.blend"
    out_blend = project_dir / "Blender" / "NOVA_ONE_Greybox_v005_A2.blend"
    audit_json = project_dir / "Reports" / "mission05_geometry_audit.json"
    renders_dir = project_dir / "Renders"
    log_path = project_dir / "Logs" / "mission05_execution.log"

    if not stage1_blend.exists():
        raise FileNotFoundError(f"Read-only Stage 1 reference not found: {stage1_blend}")

    # Load read-only v004 Stage 1 case scene
    bpy.ops.wm.open_mainfile(filepath=str(stage1_blend))
    scene = bpy.context.scene
    scale_length = geom.assert_units(scene)

    t_load = time.perf_counter()

    # Neutral Greybox materials for earbuds (no LookDev)
    materials = {
        "body": rnd.make_neutral_mat("Grey_Earbud_Body_A2", 0.58, 0.36),
        "nozzle": rnd.make_neutral_mat("Grey_Earbud_Nozzle_B1", 0.28, 0.44),
        "tip": rnd.make_neutral_mat("Grey_Earbud_Tip_FREE", 0.14, 0.65),
    }

    # Build A2 v2 earbuds (R & L)
    build_result = geom.build_all_earbuds_a2_v2(scene, materials)
    t_build = time.perf_counter()

    case_objs = [
        bpy.data.objects["NOVA_Case_Base"],
        bpy.data.objects["NOVA_Case_Lid"],
        bpy.data.objects["NOVA_Case_Lid_Liner"],
        bpy.data.objects["NOVA_Case_Hinge_Base"],
        bpy.data.objects["NOVA_Case_Hinge_Lid"],
    ]
    pivot = bpy.data.objects["NOVA_Lid_Pivot"]

    # Save intact .blend file in open state (-95 deg) before any in-memory diagnostic cuts
    pivot.rotation_euler = (math.radians(OPEN_ANGLE_DEG), 0.0, 0.0)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    t_save = time.perf_counter()
    print(f"[PHASE] Saved intact blend in {t_save - t_load:.2f}s", flush=True)

    # Full geometric, topological, kinematic & extraction audit (Audits A-F)
    audit_payload = audit.run_full_mission05_audit(
        build_result=build_result,
        case_objs=case_objs,
        pivot=pivot,
        open_angle_deg=OPEN_ANGLE_DEG,
        scale_length=scale_length,
    )
    t_audit = time.perf_counter()
    print(f"[PHASE] Completed audits A-F in {t_audit - t_save:.2f}s", flush=True)

    # Configure render & generate all 14 control views
    device_used = rnd.configure_render(scene)
    rendered_files = rnd.render_all_control_views(
        scene=scene,
        build_result=build_result,
        case_objs=case_objs,
        pivot=pivot,
        open_angle_deg=OPEN_ANGLE_DEG,
        renders_dir=renders_dir,
        scale_length=scale_length,
    )
    t_render = time.perf_counter()
    print(f"[PHASE] Rendered 14 views in {t_render - t_audit:.2f}s", flush=True)

    peak_rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0)
    total_s = t_render - t0

    audit_payload["environment"] = {
        "blender_version": bpy.app.version_string,
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "render_device": device_used,
        "units": {
            "system": scene.unit_settings.system,
            "scale_length": scale_length,
            "length_unit": scene.unit_settings.length_unit,
        },
        "source_stage1_blend": str(stage1_blend),
        "output_blend": str(out_blend),
        "rendered_views": rendered_files,
        "timings_s": {
            "load_stage1": round(t_load - t0, 3),
            "build_a2_v2": round(t_build - t_load, 3),
            "save_blend": round(t_save - t_build, 3),
            "audits_A_to_F": round(t_audit - t_save, 3),
            "render_14_views": round(t_render - t_audit, 3),
            "total": round(total_s, 3),
        },
        "peak_rss_mb": round(peak_rss_mb, 2),
    }

    audit_json.write_text(json.dumps(audit_payload, indent=2), encoding="utf-8")

    # Write execution log
    log_lines = [
        "=== MISSION 05 — NOVA ONE A2 v2 GREYBOX RECONSTRUCTION LOG ===",
        f"Blender: {bpy.app.version_string}",
        f"Python: {platform.python_version()}",
        f"Platform: {platform.platform()}",
        f"Render Device: {device_used}",
        f"Source Stage 1 (read-only): {stage1_blend}",
        f"Output Blend: {out_blend}",
        f"Audit JSON: {audit_json}",
        f"Units: {scene.unit_settings.system} | scale_length={scale_length} | length_unit={scene.unit_settings.length_unit}",
        f"Timings (s): load={t_load-t0:.3f}, build={t_build-t_load:.3f}, save={t_save-t_build:.3f}, audit={t_audit-t_save:.3f}, render={t_render-t_audit:.3f}, total={total_s:.3f}",
        f"Peak RSS: {peak_rss_mb:.2f} MB",
        f"Rendered Views ({len(rendered_files)}): {', '.join(rendered_files)}",
        "",
        "--- Quick Audit Summary ---",
    ]
    for oname, orep in audit_payload["objects"].items():
        if oname.startswith("NOVA_Earbud"):
            log_lines.append(
                f"OBJ {oname}: dims={orep['bbox_local_mm']['dims']} mm | "
                f"verts={orep['topology']['verts']} faces={orep['topology']['faces']} "
                f"quads={orep['topology']['quads']} tris={orep['topology']['tris']} ngons={orep['topology']['ngons']} | "
                f"non_manif={orep['integrity']['non_manifold_edges']} self_int={orep['integrity']['self_intersections']} "
                f"degen={orep['integrity']['degenerate_faces']} islands={orep['integrity']['connected_islands']} "
                f"scale={orep['scale_world']} det={orep['det']}"
            )
    log_lines.append(f"AUDIT A R_Body<->R_Tip: {audit_payload['audit_A_body_head_tip']['R_Body <-> R_Tip']}")
    log_lines.append(f"AUDIT A R_Tip<->L_Tip: {audit_payload['audit_A_body_head_tip']['R_Tip <-> L_Tip']}")
    log_lines.append(f"AUDIT B R confined_to_bore: {audit_payload['audit_B_tip_nozzle']['R']['confined_strictly_to_intended_bore_clamp']} | core_ext={audit_payload['audit_B_tip_nozzle']['R']['2_Nozzle_vs_Tip_CoreExterior']['dist_mm']} mm | bell={audit_payload['audit_B_tip_nozzle']['R']['3_Nozzle_vs_Tip_Bell']['dist_mm']} mm")
    log_lines.append(f"AUDIT B L confined_to_bore: {audit_payload['audit_B_tip_nozzle']['L']['confined_strictly_to_intended_bore_clamp']} | core_ext={audit_payload['audit_B_tip_nozzle']['L']['2_Nozzle_vs_Tip_CoreExterior']['dist_mm']} mm | bell={audit_payload['audit_B_tip_nozzle']['L']['3_Nozzle_vs_Tip_Bell']['dist_mm']} mm")
    for k, v in audit_payload["audit_D_kinematics_0_to_minus95"].items():
        log_lines.append(f"AUDIT D [{k}]: min={v['min_dist_mm']} mm (eff={v['min_dist_eff_mm']} mm) @ {v['min_dist_angle_deg']} deg | cols={v['collision_count']} uncert={v['uncertified_eff_count']}/{v['intervals_total']} [{v['status']}]")
    ext = audit_payload["audit_E_vertical_extraction"]
    log_lines.append(f"AUDIT E Extraction +Z: min={ext['min_dist_mm']} mm @ dz={ext['min_dist_at_dz_mm']} mm | cols={ext['collision_count']} uncert={ext['uncertified_count']}/{ext['intervals_total']} free45={ext['cleared_above_base_and_front_of_lid_at_45mm']} [{ext['status']}]")
    for k, v in audit_payload["audit_F_symmetry_L_vs_R"].items():
        log_lines.append(f"AUDIT F [{k}]: bbox_err={v['bbox_mirror_err_mm']} mm | hausdorff={v['surface_hausdorff_mirror_err_mm']} mm | vol_diff={v['volume_diff_mm3']} mm3")

    log_text = "\n".join(log_lines) + "\n"
    log_path.write_text(log_text, encoding="utf-8")
    print(log_text)


if __name__ == "__main__":
    main()
