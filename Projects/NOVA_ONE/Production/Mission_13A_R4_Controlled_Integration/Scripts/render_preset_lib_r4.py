#!/usr/bin/env python3
"""
Mission 13A-R4 — Bibliothèque isolée du preset R4 de rendu NOVA ONE.

Source de vérité isolée : Mission_13A_R4_Controlled_Integration/Config/master_render_preset_r4.json
Ne modifie ni ne référence les scènes ou le preset original de Mission 13A.
Conserve bit-à-bit la définition des matériaux LookDev v2 (make_lookdev_materials).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

try:
    import bpy  # type: ignore
except ImportError:  # pragma: no cover - contexte Python hors Blender
    bpy = None

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
R4_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration"
DEFAULT_PRESET_PATH = R4_DIR / "Config/master_render_preset_r4.json"


def load_preset(path: Path | str | None = None) -> dict[str, Any]:
    p = Path(path) if path is not None else DEFAULT_PRESET_PATH
    return json.loads(p.read_text(encoding="utf-8"))


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_lin_rgba(hex_str: str) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    rgb = [srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4)]
    return (rgb[0], rgb[1], rgb[2], 1.0)


def hex_to_rgb_tuple(hex_str: str) -> tuple[int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def local_to_global(preset: dict[str, Any], shot_id: str, local_frame: int) -> int:
    sh = preset["shots"][shot_id]
    return int(local_frame) + int(sh["global_offset"])


def global_to_local(preset: dict[str, Any], shot_id: str, global_frame: int) -> int:
    sh = preset["shots"][shot_id]
    local_f = int(global_frame) - int(sh["global_offset"])
    if local_f < int(sh["local_start"]) or local_f > int(sh["local_end"]):
        raise ValueError(
            f"Frame globale {global_frame} hors plage {shot_id} "
            f"[{sh['global_start']}..{sh['global_end']}]"
        )
    return local_f


def get_shot_profile_override(preset: dict[str, Any], shot_id: str, profile_name: str) -> dict[str, Any]:
    prof = preset["profiles"][profile_name]
    sh = preset["shots"][shot_id]
    engine_family = prof["engine_family"]
    return sh["per_profile_overrides"][engine_family]


def resolve_eevee_engine_id(scene: Any) -> str:
    items = list(scene.render.bl_rna.properties["engine"].enum_items.keys())
    for cand in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if cand in items:
            return cand
    raise RuntimeError(f"Moteur EEVEE introuvable dans Blender : {items}")


def make_lookdev_materials() -> dict[str, Any]:
    """Matériaux LookDev v2 identiques à M13A (strictement intacts sur les 5 plans)."""
    if bpy is None:
        raise RuntimeError("make_lookdev_materials() requiert le contexte Blender (bpy).")
    mats: dict[str, Any] = {}

    # 1. Titane argent chaud satiné avec micro-grain procédural subtil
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

    # 2. Silicone gris fumé mat (strictement identique à M13A — D7)
    m_sil = bpy.data.materials.new("DA_Smoked_Silicone_v2")
    m_sil.use_nodes = True
    bsdf_s = m_sil.node_tree.nodes.get("Principled BSDF")
    bsdf_s.inputs["Base Color"].default_value = (0.115, 0.120, 0.132, 1.0)
    bsdf_s.inputs["Metallic"].default_value = 0.0
    bsdf_s.inputs["Roughness"].default_value = 0.62
    mats["silicone"] = m_sil

    # 3. Sol pierre claire #EAE4DC (Shadow Catcher Cycles)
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


def _configure_metal_gpu(scene: Any, preset: dict[str, Any]) -> str:
    cyc_cfg = preset["global"]["cycles"]
    prefs = bpy.context.preferences
    if "cycles" not in prefs.addons:
        try:
            bpy.ops.preferences.addon_enable(module="cycles")
        except Exception:
            pass
    dev = "CPU"
    if "cycles" in prefs.addons:
        cp = prefs.addons["cycles"].preferences
        cp.compute_device_type = cyc_cfg["compute_device_type"]
        cp.refresh_devices()
        metal = [d for d in cp.devices if d.type == cyc_cfg["compute_device_type"]]
        for d in cp.devices:
            d.use = (d.type == cyc_cfg["compute_device_type"])
        if metal:
            scene.cycles.device = cyc_cfg["device"]
            dev = f"{cyc_cfg['compute_device_type']} ({', '.join(d.name for d in metal)})"
        else:
            scene.cycles.device = "CPU"
    return dev


def apply_preset_to_scene(
    scene: Any,
    shot_id: str,
    profile_name: str,
    preset: dict[str, Any] | None = None,
    configure_metal_prefs: bool = True,
    apply_frame_range: bool = True,
) -> dict[str, Any]:
    if bpy is None:
        raise RuntimeError("apply_preset_to_scene() requiert le contexte Blender (bpy).")
    if preset is None:
        preset = load_preset()

    g = preset["global"]
    prof = preset["profiles"][profile_name]
    sh = preset["shots"][shot_id]
    ov = get_shot_profile_override(preset, shot_id, profile_name)
    engine_family = prof["engine_family"]

    scene.render.fps = int(g["fps"])
    scene.render.fps_base = float(g["fps_base"])
    if apply_frame_range:
        scene.frame_start = int(sh["local_start"])
        scene.frame_end = int(sh["local_end"])

    scene.render.resolution_x = int(prof["resolution"][0])
    scene.render.resolution_y = int(prof["resolution"][1])
    scene.render.resolution_percentage = int(prof["resolution_percentage"])
    scene.render.film_transparent = bool(ov["film_transparent"])
    scene.render.image_settings.file_format = g["image_settings"]["file_format"]
    scene.render.image_settings.color_depth = str(g["image_settings"]["color_depth"])
    scene.render.image_settings.color_mode = ov["color_mode"]

    cm = g["color_management"]
    scene.display_settings.display_device = cm["display_device"]
    scene.view_settings.view_transform = cm["view_transform"]
    scene.view_settings.look = cm["look"]
    scene.view_settings.exposure = float(cm["exposure"])
    scene.view_settings.gamma = float(cm["gamma"])

    cyc_cfg = g["cycles"]
    dev_label = "N/A"
    if engine_family == "CYCLES":
        scene.render.engine = "CYCLES"
        if configure_metal_prefs:
            dev_label = _configure_metal_gpu(scene, preset)
        else:
            scene.cycles.device = cyc_cfg["device"]
            dev_label = cyc_cfg["device"]
        scene.cycles.samples = int(prof["samples"])
    else:
        scene.cycles.device = cyc_cfg["device"]
        scene.cycles.samples = int(cyc_cfg["samples"])

    scene.cycles.use_adaptive_sampling = bool(cyc_cfg["use_adaptive_sampling"])
    scene.cycles.adaptive_threshold = float(cyc_cfg["adaptive_threshold"])
    scene.cycles.use_denoising = bool(cyc_cfg["use_denoising"])
    if hasattr(scene.cycles, "denoiser"):
        scene.cycles.denoiser = cyc_cfg["denoiser"]
    scene.cycles.max_bounces = int(cyc_cfg["max_bounces"])
    scene.cycles.diffuse_bounces = int(cyc_cfg["diffuse_bounces"])
    scene.cycles.glossy_bounces = int(cyc_cfg["glossy_bounces"])

    ee_cfg = g["eevee"]
    ee_id = resolve_eevee_engine_id(scene)
    if engine_family == "EEVEE":
        scene.render.engine = ee_id
        dev_label = f"Metal/GPU ({ee_id})"
    if hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = int(
                prof["samples"] if engine_family == "EEVEE" else ee_cfg["taa_render_samples"]
            )
        if hasattr(scene.eevee, "use_raytracing"):
            scene.eevee.use_raytracing = bool(ee_cfg["use_raytracing"])
        if hasattr(scene.eevee, "use_shadows"):
            scene.eevee.use_shadows = bool(ee_cfg["use_shadows"])

    sc_name = ov.get("shadow_catcher_object")
    if sc_name:
        sc_obj = bpy.data.objects.get(sc_name)
        if sc_obj is None:
            raise RuntimeError(f"Objet Shadow Catcher attendu introuvable : {sc_name}")
        sc_obj.is_shadow_catcher = bool(ov["is_shadow_catcher"])
        sc_obj.hide_render = bool(ov.get("hide_shadow_catcher_in_render", False))

    return {
        "shot_id": shot_id,
        "profile": profile_name,
        "engine_family": engine_family,
        "engine_id": scene.render.engine,
        "device": dev_label,
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "samples": int(prof["samples"]),
        "film_transparent": bool(scene.render.film_transparent),
        "color_mode": scene.render.image_settings.color_mode,
        "is_shadow_catcher": bool(
            bpy.data.objects[sc_name].is_shadow_catcher if sc_name and sc_name in bpy.data.objects else False
        ),
        "hide_shadow_catcher_in_render": bool(
            bpy.data.objects[sc_name].hide_render if sc_name and sc_name in bpy.data.objects else False
        ),
    }


def verify_scene_against_preset(
    scene: Any,
    shot_id: str,
    profile_name: str,
    preset: dict[str, Any] | None = None,
    check_frame_range: bool = True,
    check_scene_objects: bool = True,
    strict: bool = False,
) -> dict[str, Any]:
    if bpy is None:
        raise RuntimeError("verify_scene_against_preset() requiert le contexte Blender (bpy).")
    if preset is None:
        preset = load_preset()

    g = preset["global"]
    prof = preset["profiles"][profile_name]
    sh = preset["shots"][shot_id]
    ov = get_shot_profile_override(preset, shot_id, profile_name)
    engine_family = prof["engine_family"]

    discrepancies: list[dict[str, Any]] = []

    def check_eq(field: str, actual: Any, expected: Any, tol: float | None = None) -> None:
        if tol is not None:
            ok = abs(float(actual) - float(expected)) <= tol
        else:
            ok = actual == expected
        if not ok:
            discrepancies.append({"field": field, "expected": expected, "actual": actual})

    expected_engine = "CYCLES" if engine_family == "CYCLES" else resolve_eevee_engine_id(scene)
    check_eq("render.engine", scene.render.engine, expected_engine)
    check_eq("render.fps", int(scene.render.fps), int(g["fps"]))
    check_eq("render.fps_base", float(scene.render.fps_base), float(g["fps_base"]), tol=1e-5)
    check_eq("render.resolution_x", int(scene.render.resolution_x), int(prof["resolution"][0]))
    check_eq("render.resolution_y", int(scene.render.resolution_y), int(prof["resolution"][1]))
    check_eq("render.resolution_percentage", int(scene.render.resolution_percentage), int(prof["resolution_percentage"]))
    check_eq("render.film_transparent", bool(scene.render.film_transparent), bool(ov["film_transparent"]))
    check_eq("render.image_settings.file_format", scene.render.image_settings.file_format, g["image_settings"]["file_format"])
    check_eq("render.image_settings.color_depth", str(scene.render.image_settings.color_depth), str(g["image_settings"]["color_depth"]))
    check_eq("render.image_settings.color_mode", scene.render.image_settings.color_mode, ov["color_mode"])

    if check_frame_range:
        check_eq("scene.frame_start", int(scene.frame_start), int(sh["local_start"]))
        check_eq("scene.frame_end", int(scene.frame_end), int(sh["local_end"]))

    cm = g["color_management"]
    check_eq("display_settings.display_device", scene.display_settings.display_device, cm["display_device"])
    check_eq("view_settings.view_transform", scene.view_settings.view_transform, cm["view_transform"])
    check_eq("view_settings.look", scene.view_settings.look, cm["look"])
    check_eq("view_settings.exposure", float(scene.view_settings.exposure), float(cm["exposure"]), tol=1e-4)
    check_eq("view_settings.gamma", float(scene.view_settings.gamma), float(cm["gamma"]), tol=1e-4)

    cyc_cfg = g["cycles"]
    if engine_family == "CYCLES":
        check_eq("cycles.device", scene.cycles.device, cyc_cfg["device"])
        check_eq("cycles.samples", int(scene.cycles.samples), int(prof["samples"]))
    check_eq("cycles.use_adaptive_sampling", bool(scene.cycles.use_adaptive_sampling), bool(cyc_cfg["use_adaptive_sampling"]))
    check_eq("cycles.adaptive_threshold", float(scene.cycles.adaptive_threshold), float(cyc_cfg["adaptive_threshold"]), tol=1e-4)
    check_eq("cycles.use_denoising", bool(scene.cycles.use_denoising), bool(cyc_cfg["use_denoising"]))
    if hasattr(scene.cycles, "denoiser"):
        check_eq("cycles.denoiser", scene.cycles.denoiser, cyc_cfg["denoiser"])
    check_eq("cycles.max_bounces", int(scene.cycles.max_bounces), int(cyc_cfg["max_bounces"]))
    check_eq("cycles.diffuse_bounces", int(scene.cycles.diffuse_bounces), int(cyc_cfg["diffuse_bounces"]))
    check_eq("cycles.glossy_bounces", int(scene.cycles.glossy_bounces), int(cyc_cfg["glossy_bounces"]))

    ee_cfg = g["eevee"]
    if hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "taa_render_samples"):
            exp_ee_samp = int(prof["samples"] if engine_family == "EEVEE" else ee_cfg["taa_render_samples"])
            check_eq("eevee.taa_render_samples", int(scene.eevee.taa_render_samples), exp_ee_samp)
        if hasattr(scene.eevee, "use_raytracing"):
            check_eq("eevee.use_raytracing", bool(scene.eevee.use_raytracing), bool(ee_cfg["use_raytracing"]))
        if hasattr(scene.eevee, "use_shadows"):
            check_eq("eevee.use_shadows", bool(scene.eevee.use_shadows), bool(ee_cfg["use_shadows"]))

    sc_name = ov.get("shadow_catcher_object")
    if sc_name:
        sc_obj = bpy.data.objects.get(sc_name)
        check_eq(f"{sc_name}.exists", sc_obj is not None, True)
        if sc_obj is not None:
            check_eq(f"{sc_name}.is_shadow_catcher", bool(sc_obj.is_shadow_catcher), bool(ov["is_shadow_catcher"]))
            check_eq(
                f"{sc_name}.hide_render",
                bool(sc_obj.hide_render),
                bool(ov.get("hide_shadow_catcher_in_render", False)),
            )

    if check_scene_objects:
        bg = scene.world.node_tree.nodes.get("Background") if (scene.world and scene.world.use_nodes) else None
        check_eq("world.has_background", bg is not None, True)
        if bg is not None:
            exp_lin = hex_to_lin_rgba(sh["world_hex"])
            act_lin = [float(c) for c in bg.inputs["Color"].default_value]
            for idx, ch in enumerate(("r", "g", "b")):
                check_eq(f"world.color_{ch}", act_lin[idx], exp_lin[idx], tol=1e-3)
            check_eq("world.strength", float(bg.inputs["Strength"].default_value), float(sh["world_strength"]), tol=1e-3)

        cam = scene.camera
        check_eq("scene.camera.exists", cam is not None, True)
        if cam is not None:
            check_eq("camera.type", cam.data.type, sh["camera"]["type"])
            if sh["camera"]["type"] == "PERSP":
                check_eq("camera.lens_mm", float(cam.data.lens), float(sh["camera"]["lens_mm"]), tol=1e-3)
            check_eq("camera.dof.use_dof", bool(cam.data.dof.use_dof), bool(sh["camera"]["dof_use"]))
            if sh["camera"]["dof_use"]:
                check_eq(
                    "camera.dof.aperture_fstop",
                    float(cam.data.dof.aperture_fstop),
                    float(sh["camera"]["dof_aperture_fstop"]),
                    tol=1e-3,
                )

        expected_sides = set(sh["visible_earbuds"])
        for side in ("L", "R"):
            should_vis = side in expected_sides
            for part, exp_mat in (("Body", "DA_Warm_Satin_Titanium_v2"), ("Nozzle", "DA_Warm_Satin_Titanium_v2"), ("Tip", "DA_Smoked_Silicone_v2")):
                obj_name = f"NOVA_Earbud_{side}_{part}"
                obj = bpy.data.objects.get(obj_name)
                check_eq(f"{obj_name}.exists", obj is not None, True)
                if obj is not None:
                    check_eq(f"{obj_name}.visible_render", not obj.hide_render, should_vis)
                    mats = [m.name for m in obj.data.materials] if obj.data else []
                    check_eq(f"{obj_name}.materials", mats, [exp_mat])

    result = {
        "shot_id": shot_id,
        "profile": profile_name,
        "passed": len(discrepancies) == 0,
        "discrepancy_count": len(discrepancies),
        "discrepancies": discrepancies,
        "snapshot": {
            "engine": scene.render.engine,
            "resolution": [int(scene.render.resolution_x), int(scene.render.resolution_y)],
            "fps": int(scene.render.fps),
            "frame_range_local": [int(scene.frame_start), int(scene.frame_end)],
            "film_transparent": bool(scene.render.film_transparent),
            "color_mode": scene.render.image_settings.color_mode,
            "color_depth": str(scene.render.image_settings.color_depth),
            "view_transform": scene.view_settings.view_transform,
            "look": scene.view_settings.look,
            "exposure": float(scene.view_settings.exposure),
            "cycles_samples": int(scene.cycles.samples),
            "cycles_adaptive_threshold": float(scene.cycles.adaptive_threshold),
            "cycles_use_denoising": bool(scene.cycles.use_denoising),
            "cycles_denoiser": getattr(scene.cycles, "denoiser", None),
        },
    }
    if strict and not result["passed"]:
        raise RuntimeError(f"Écart preset détecté sur {shot_id} ({profile_name}) : {discrepancies}")
    return result
