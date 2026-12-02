"""
MISSION 06 — Variant Orchestrator (A, B, or C)
Version: 1.0.0

Usage:
  /Applications/Blender.app/Contents/MacOS/Blender -b --python ".../run_v006_variant.py" -- --variant A
"""

from __future__ import annotations

import argparse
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

import v006_audit as audit  # noqa: E402
import v006_render as rnd  # noqa: E402
import v006_sculptural_geometry as geom  # noqa: E402

OPEN_ANGLE_DEG = -95.0


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", required=True, choices=["A", "B", "C"])
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()
    var = args.variant
    t0 = time.perf_counter()

    project_dir = SCRIPTS_DIR.parent
    workspace_root = project_dir.parents[2]
    stage1_blend = workspace_root / "Projects" / "NOVA_ONE" / "Greybox_v004" / "Blender" / "NOVA_ONE_Greybox_v004_step1.blend"
    out_blend = project_dir / "Blender" / f"NOVA_ONE_v006_Variant_{var}.blend"
    audit_json = project_dir / "Reports" / f"audit_Variant_{var}.json"
    renders_dir = project_dir / "Renders" / f"Variant_{var}"
    log_path = project_dir / "Logs" / f"v006_Variant_{var}.log"

    if not stage1_blend.exists():
        raise FileNotFoundError(f"Read-only Stage 1 reference not found: {stage1_blend}")

    bpy.ops.wm.open_mainfile(filepath=str(stage1_blend))
    scene = bpy.context.scene
    scale_length = geom.assert_units(scene)
    t_load = time.perf_counter()

    materials = {
        "body": rnd.make_neutral_mat(f"Grey_Earbud_Body_Var{var}", 0.56, 0.38),
        "nozzle": rnd.make_neutral_mat(f"Grey_Earbud_Nozzle_B1", 0.28, 0.44),
        "tip": rnd.make_neutral_mat(f"Grey_Earbud_Tip_FREE", 0.14, 0.65),
    }

    build_result = geom.build_earbuds_variant(scene, var, materials)
    t_build = time.perf_counter()

    case_objs = [
        bpy.data.objects["NOVA_Case_Base"],
        bpy.data.objects["NOVA_Case_Lid"],
        bpy.data.objects["NOVA_Case_Lid_Liner"],
        bpy.data.objects["NOVA_Case_Hinge_Base"],
        bpy.data.objects["NOVA_Case_Hinge_Lid"],
    ]
    pivot = bpy.data.objects["NOVA_Lid_Pivot"]

    # Save intact variant .blend BEFORE any in-memory cuts or wireframe duplicates
    pivot.rotation_euler = (math.radians(OPEN_ANGLE_DEG), 0.0, 0.0)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    t_save = time.perf_counter()
    print(f"[Var {var}] Saved {out_blend.name} in {t_save - t_load:.2f}s", flush=True)

    audit_payload = audit.run_full_v006_audit(
        build_result=build_result,
        case_objs=case_objs,
        pivot=pivot,
        open_angle_deg=OPEN_ANGLE_DEG,
        scale_length=scale_length,
    )
    t_audit = time.perf_counter()
    print(f"[Var {var}] Completed audits A-F in {t_audit - t_save:.2f}s", flush=True)

    device_used = rnd.configure_render(scene)
    rendered_files = rnd.render_12_variant_views(
        scene=scene,
        build_result=build_result,
        case_objs=case_objs,
        out_dir=renders_dir,
        scale_length=scale_length,
    )
    t_render = time.perf_counter()

    peak_rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0)
    total_s = t_render - t0

    audit_payload["environment"] = {
        "blender_version": bpy.app.version_string,
        "python_version": platform.python_version(),
        "render_device": device_used,
        "output_blend": str(out_blend),
        "rendered_views": rendered_files,
        "timings_s": {
            "load": round(t_load - t0, 3),
            "build": round(t_build - t_load, 3),
            "save": round(t_save - t_build, 3),
            "audit": round(t_audit - t_save, 3),
            "render": round(t_render - t_audit, 3),
            "total": round(total_s, 3),
        },
        "peak_rss_mb": round(peak_rss_mb, 2),
    }

    audit_json.write_text(json.dumps(audit_payload, indent=2), encoding="utf-8")

    sc = audit_payload["surface_continuity"]
    log_lines = [
        f"=== MISSION 06 — VARIANT {var} ({build_result['variant_label']}) LOG ===",
        f"Timings (s): build={t_build-t_load:.3f}, audit={t_audit-t_save:.3f}, render={t_render-t_audit:.3f}, total={total_s:.3f} | Peak RSS={peak_rss_mb:.2f} MB",
        f"Surface Continuity: horiz_band_max={sc['outer_horizontal_band_max_dihedral_deg']} deg (ok={sc['horizontal_band_eliminated_lt_3deg']}) | inner_neck_max={sc['inner_head_stem_neck_max_dihedral_deg']} deg (ok={sc['neck_kink_reduced_vs_v005_40_88deg']}) | double_facet_transv_max={sc['outer_double_facet_max_transverse_dihedral_deg']} deg",
        f"TIP_FREE nose_join_discrete_angle_diff_deg={audit_payload['design_meta']['tip_free_analytical']['nose_join_discrete_angle_diff_deg']}",
        f"Audit A R_Body<->R_Tip={audit_payload['audit_A_body_head_tip']['R_Body <-> R_Tip']['dist_mm']} mm | R_Tip<->L_Tip={audit_payload['audit_A_body_head_tip']['R_Tip <-> L_Tip']['dist_mm']} mm",
        f"Audit B confined_R={audit_payload['audit_B_tip_nozzle']['R']['confined_strictly_to_intended_bore_clamp']} confined_L={audit_payload['audit_B_tip_nozzle']['L']['confined_strictly_to_intended_bore_clamp']}",
        f"Audit D max_cols={max(v['collision_count'] for v in audit_payload['audit_D_kinematics_0_to_minus95'].values())} max_uncert={max(v['uncertified_eff_count'] for v in audit_payload['audit_D_kinematics_0_to_minus95'].values())} min_eff={min(v['min_dist_eff_mm'] for v in audit_payload['audit_D_kinematics_0_to_minus95'].values())} mm",
        f"Audit E Extraction +Z: min={audit_payload['audit_E_vertical_extraction']['min_dist_mm']} mm cols={audit_payload['audit_E_vertical_extraction']['collision_count']} uncert={audit_payload['audit_E_vertical_extraction']['uncertified_count']} [{audit_payload['audit_E_vertical_extraction']['status']}]",
        f"Audit F Symmetry max_hausdorff={max(v['surface_hausdorff_mirror_err_mm'] for v in audit_payload['audit_F_symmetry_L_vs_R'].values())} mm",
    ]
    for oname in ("NOVA_Earbud_R_Body", "NOVA_Earbud_R_Nozzle", "NOVA_Earbud_R_Tip", "NOVA_Earbud_L_Body", "NOVA_Earbud_L_Nozzle", "NOVA_Earbud_L_Tip"):
        o = audit_payload["objects"][oname]
        log_lines.append(
            f"OBJ {oname}: dims={o['bbox_local_mm']['dims']} non_manif={o['integrity']['non_manifold_edges']} "
            f"self_int={o['integrity']['self_intersections']} islands={o['integrity']['connected_islands']} scale={o['scale_world']} det={o['det']}"
        )

    log_txt = "\n".join(log_lines) + "\n"
    log_path.write_text(log_txt, encoding="utf-8")
    print(log_txt, flush=True)


if __name__ == "__main__":
    main()
