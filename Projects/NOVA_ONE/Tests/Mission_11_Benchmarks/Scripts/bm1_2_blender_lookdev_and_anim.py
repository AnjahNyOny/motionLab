#!/usr/bin/env python3
"""
Mission 11 — Benchmarks 1 & 2 : Animation 3D & LookDev Blender (Cycles Metal vs EEVEE Next)

Exécution (hors sandbox uniquement pour Blender 5.1.0) :
  /Applications/Blender.app/Contents/MacOS/Blender -b --python \
    "Projects/NOVA_ONE/Tests/Mission_11_Benchmarks/Scripts/bm1_2_blender_lookdev_and_anim.py"

Garanties :
  - Lecture seule stricte de NOVA_ONE_v006_Variant_B.blend et NOVA_ONE_v007_A2_Balanced_B.blend
  - Aucune sauvegarde sur les .blend existants
  - Mesure exacte des temps et RSS macOS (ru_maxrss / (1024*1024))
"""

from __future__ import annotations

import json
import math
import platform
import resource
import time
from pathlib import Path

import bpy
from mathutils import Vector

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
BENCH_DIR = LAB_ROOT / "Projects/NOVA_ONE/Tests/Mission_11_Benchmarks"
OUT_BM1 = BENCH_DIR / "Outputs/BM1_Blender_Anim"
OUT_BM2 = BENCH_DIR / "Outputs/BM2_Blender_LookDev"
METRICS_JSON = BENCH_DIR / "Metrics/bm1_2_blender_metrics.json"

V006_BLEND = LAB_ROOT / "Projects/NOVA_ONE/Greybox_v006_A2_Sculptural_Study/Blender/NOVA_ONE_v006_Variant_B.blend"
V007_BLEND = LAB_ROOT / "Projects/NOVA_ONE/Greybox_v007_A2_Balanced_B/Blender/NOVA_ONE_v007_A2_Balanced_B.blend"

# Conversion unités scène (1 mm = 0.001 BU pour scale_length=1.0)
def mm(val: float, scale_len: float = 1.0) -> float:
    return val / (scale_len * 1000.0)


def rss_mb() -> float:
    # Sur macOS (Darwin), ru_maxrss est en octets
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0), 2)


def detect_eevee_engine(scene: bpy.types.Scene) -> str:
    items = list(scene.render.bl_rna.properties["engine"].enum_items.keys())
    for cand in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if cand in items:
            return cand
    raise RuntimeError(f"Aucun moteur EEVEE trouvé parmi : {items}")


def configure_engine(scene: bpy.types.Scene, engine_kind: str, samples: int, res: tuple[int, int], transparent: bool = False) -> dict:
    info = {"requested": engine_kind, "samples": samples, "res": list(res), "transparent": transparent}
    if engine_kind == "CYCLES":
        scene.render.engine = "CYCLES"
        prefs = bpy.context.preferences
        if "cycles" not in prefs.addons:
            try:
                bpy.ops.preferences.addon_enable(module="cycles")
            except Exception:
                pass
        device_label = "CPU"
        if "cycles" in prefs.addons:
            cp = prefs.addons["cycles"].preferences
            cp.compute_device_type = "METAL"
            cp.refresh_devices()
            metal_devs = [d for d in cp.devices if d.type == "METAL"]
            for d in cp.devices:
                d.use = (d.type == "METAL")
            if metal_devs:
                scene.cycles.device = "GPU"
                device_label = f"METAL ({', '.join(d.name for d in metal_devs)})"
            else:
                scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.02
        # Denoising OIDN si disponible
        try:
            scene.cycles.use_denoising = True
            if hasattr(scene.cycles, "denoiser"):
                scene.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            scene.cycles.use_denoising = False
        scene.cycles.max_bounces = 4
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        info["engine_id"] = "CYCLES"
        info["device"] = device_label
    else:
        eevee_id = detect_eevee_engine(scene)
        scene.render.engine = eevee_id
        if hasattr(scene, "eevee"):
            ee = scene.eevee
            if hasattr(ee, "taa_render_samples"):
                ee.taa_render_samples = samples
            if hasattr(ee, "use_raytracing"):
                ee.use_raytracing = True
            if hasattr(ee, "use_shadows"):
                ee.use_shadows = True
        info["engine_id"] = eevee_id
        info["device"] = "Metal/GPU (EEVEE)"

    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.render.image_settings.color_depth = "8"

    # Color management neutre / propre (AgX si disponible, sinon Standard)
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = 0.0
    except Exception:
        pass
    return info


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_lin_rgba(hex_str: str) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    rgb = [srgb_to_linear(int(h[i:i+2], 16) / 255.0) for i in (0, 2, 4)]
    return (rgb[0], rgb[1], rgb[2], 1.0)


def make_da_materials() -> dict[str, bpy.types.Material]:
    """Matériaux strictement conformes à la Bible DA C révisée (zéro SSS lourd, zéro faux insert)."""
    mats = {}

    # 1. Titane argent chaud satiné (corps + nozz)
    m_ti = bpy.data.materials.new("DA_Warm_Satin_Titanium")
    m_ti.use_nodes = True
    bsdf = m_ti.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.64, 0.60, 0.54, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.90
    bsdf.inputs["Roughness"].default_value = 0.25
    if "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = 0.22
    mats["titanium"] = m_ti

    # 2. Silicone gris fumé mat (embouts)
    m_sil = bpy.data.materials.new("DA_Smoked_Silicone")
    m_sil.use_nodes = True
    bsdf_s = m_sil.node_tree.nodes.get("Principled BSDF")
    bsdf_s.inputs["Base Color"].default_value = (0.12, 0.125, 0.138, 1.0)
    bsdf_s.inputs["Metallic"].default_value = 0.0
    bsdf_s.inputs["Roughness"].default_value = 0.62
    mats["silicone"] = m_sil

    # 3. Fond / Sol pierre lin claire #EAE4DC (pour LookDev)
    m_stone = bpy.data.materials.new("DA_Warm_Stone_Bg")
    m_stone.use_nodes = True
    bsdf_st = m_stone.node_tree.nodes.get("Principled BSDF")
    bsdf_st.inputs["Base Color"].default_value = hex_to_lin_rgba("#EAE4DC")
    bsdf_st.inputs["Metallic"].default_value = 0.0
    bsdf_st.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf_st.inputs:
        bsdf_st.inputs["Specular IOR Level"].default_value = 0.15
    mats["stone_bg"] = m_stone

    # 4. Drapeau Negative Fill (absorbeur noir)
    m_neg = bpy.data.materials.new("DA_Negative_Fill")
    m_neg.use_nodes = True
    bsdf_n = m_neg.node_tree.nodes.get("Principled BSDF")
    bsdf_n.inputs["Base Color"].default_value = (0.006, 0.006, 0.007, 1.0)
    bsdf_n.inputs["Metallic"].default_value = 0.0
    bsdf_n.inputs["Roughness"].default_value = 1.0
    if "Specular IOR Level" in bsdf_n.inputs:
        bsdf_n.inputs["Specular IOR Level"].default_value = 0.0
    mats["neg_fill"] = m_neg

    # 5. Boîtier expérimental 4A (pierre mate douce claire)
    m_case = bpy.data.materials.new("DA_Case_Matte_Stone")
    m_case.use_nodes = True
    bsdf_c = m_case.node_tree.nodes.get("Principled BSDF")
    bsdf_c.inputs["Base Color"].default_value = (0.72, 0.69, 0.64, 1.0)
    bsdf_c.inputs["Metallic"].default_value = 0.05
    bsdf_c.inputs["Roughness"].default_value = 0.48
    mats["case"] = m_case

    return mats


def set_world_color(scene: bpy.types.Scene, hex_col: str, strength: float) -> None:
    if scene.world is None:
        scene.world = bpy.data.worlds.new("BenchWorld")
    if not scene.world.use_nodes:
        scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg is None:
        bg = scene.world.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = hex_to_lin_rgba(hex_col)
    bg.inputs["Strength"].default_value = strength


def hide_existing_lights_and_prep(scene: bpy.types.Scene) -> bpy.types.Collection:
    for obj in list(bpy.data.objects):
        if obj.type == "LIGHT":
            obj.hide_render = True
    col_name = "BENCH_STAGE"
    if col_name in bpy.data.collections:
        col = bpy.data.collections[col_name]
    else:
        col = bpy.data.collections.new(col_name)
        scene.collection.children.link(col)
    return col


def add_area_light(
    col: bpy.types.Collection,
    name: str,
    pos_mm: tuple[float, float, float],
    tgt_mm: tuple[float, float, float],
    size_mm: tuple[float, float],
    energy: float,
    color: tuple[float, float, float] = (1.0, 0.98, 0.95),
    spread_deg: float = 90.0,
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


def set_cam(
    cam: bpy.types.Object,
    pos_mm: tuple[float, float, float],
    tgt_mm: tuple[float, float, float],
    lens: float = 85.0,
    shift_x: float = 0.0,
    use_dof: bool = False,
    focus_mm: tuple[float, float, float] | None = None,
    fstop: float = 2.8,
    scale_len: float = 1.0,
) -> None:
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.data.shift_x = shift_x
    cam.data.shift_y = 0.0
    cam.data.clip_start = mm(1.0, scale_len)
    cam.data.clip_end = mm(50000.0, scale_len)
    pos = Vector((mm(pos_mm[0], scale_len), mm(pos_mm[1], scale_len), mm(pos_mm[2], scale_len)))
    tgt = Vector((mm(tgt_mm[0], scale_len), mm(tgt_mm[1], scale_len), mm(tgt_mm[2], scale_len)))
    cam.location = pos
    cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.use_dof = use_dof
    if use_dof and focus_mm is not None:
        fpt = Vector((mm(focus_mm[0], scale_len), mm(focus_mm[1], scale_len), mm(focus_mm[2], scale_len)))
        cam.data.dof.focus_distance = (fpt - pos).length
        cam.data.dof.aperture_fstop = fstop


def clear_stage_objects(col: bpy.types.Collection) -> None:
    for obj in list(col.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def apply_da_materials_to_earbuds(mats: dict[str, bpy.types.Material], include_left: bool) -> None:
    for side in ("R", "L"):
        vis = True if side == "R" else include_left
        for part, mkey in (("Body", "titanium"), ("Nozzle", "titanium"), ("Tip", "silicone")):
            obj = bpy.data.objects.get(f"NOVA_Earbud_{side}_{part}") or bpy.data.objects.get(f"{side}_{part}")
            if obj is None:
                continue
            obj.hide_render = not vis
            obj.data.materials.clear()
            obj.data.materials.append(mats[mkey])


def hide_case_and_greybox_floor() -> None:
    for obj in bpy.data.objects:
        if "Case" in obj.name or "Cyclorama" in obj.name:
            obj.hide_render = True


# ---------------------------------------------------------------------------
# Benchmark 1 : Animation 3D SHOT_02 (Light Sweep + Push-in +8% + Arc 8°)
# ---------------------------------------------------------------------------
def run_bm1_anim(engine_kind: str, out_dir: Path) -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(V006_BLEND))
    scene = bpy.context.scene
    scale_len = scene.unit_settings.scale_length
    col = hide_existing_lights_and_prep(scene)
    hide_case_and_greybox_floor()
    mats = make_da_materials()
    apply_da_materials_to_earbuds(mats, include_left=False)

    # Fond sombre #16181C conforme à la Bible DA
    set_world_color(scene, "#16181C", 0.45)

    # Éclairage calibré pour l'échelle métrique (10-15 cm = 0.10-0.15 m)
    add_area_light(col, "BM1_Rim_Copper", (-60.0, 95.0, 52.0), (14.0, 0.0, 26.0), (95.0, 60.0), 0.30, color=(0.95, 0.68, 0.45), spread_deg=55.0, scale_len=scale_len)
    add_area_light(col, "BM1_Soft_Fill", (-85.0, -75.0, 38.0), (14.0, 0.0, 24.0), (130.0, 110.0), 0.07, color=(0.95, 0.94, 0.92), spread_deg=100.0, scale_len=scale_len)
    sweep_light = add_area_light(col, "BM1_Light_Sweep", (-25.0, -105.0, 42.0), (15.0, -1.0, 25.0), (22.0, 130.0), 0.38, color=(1.0, 0.97, 0.92), spread_deg=42.0, scale_len=scale_len)

    cam = bpy.data.objects["Camera_Main_3Q"]
    scene.camera = cam

    cfg = configure_engine(scene, engine_kind, samples=32, res=(960, 540), transparent=False)

    # 12 frames représentatives (t=0..11) sur l'arc 8° + push-in +6% + balayage sweep_light
    n_frames = 12
    frame_times = []
    tgt_mm = (14.5, -0.5, 24.5)
    for fi in range(n_frames):
        u = fi / float(n_frames - 1)
        # Ease-in-out
        eu = 4 * u * u * u if u < 0.5 else 1 - ((-2 * u + 2) ** 3) / 2
        # Caméra : arc 8° + push-in ~6% à distance confortable 16:9
        ang = math.radians(-50.0 + 8.0 * eu)
        dist = 172.0 * (1.0 - 0.06 * eu)
        cx = tgt_mm[0] + dist * math.cos(ang)
        cy = tgt_mm[1] + dist * math.sin(ang)
        cz = 52.0 - 2.0 * eu
        set_cam(cam, (cx, cy, cz), tgt_mm, lens=85.0, scale_len=scale_len)

        # Strip light sweep de gauche (-35 mm) à droite (+85 mm)
        lx = -35.0 + 120.0 * eu
        sweep_light.location = Vector((mm(lx, scale_len), mm(-98.0, scale_len), mm(42.0, scale_len)))
        ltgt = Vector((mm(15.0, scale_len), mm(-1.0, scale_len), mm(25.0, scale_len)))
        sweep_light.rotation_euler = (ltgt - sweep_light.location).to_track_quat("-Z", "Y").to_euler()

        scene.render.filepath = str(out_dir / f"bm1_shot02_f{fi:02d}.png")
        t0 = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        frame_times.append(round(time.perf_counter() - t0, 3))

    # 1 frame représentative en 1920x1080 (samples 48) pour coût HD réel
    configure_engine(scene, engine_kind, samples=48 if engine_kind == "CYCLES" else 64, res=(1920, 1080), transparent=False)
    scene.render.filepath = str(out_dir / "bm1_shot02_1080p.png")
    t1080 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt_1080 = round(time.perf_counter() - t1080, 3)

    avg_sub = sum(frame_times[1:]) / max(1, len(frame_times) - 1)
    return {
        "config": cfg,
        "frames_rendered": n_frames,
        "first_frame_s": frame_times[0],
        "subsequent_avg_s": round(avg_sub, 3),
        "total_12f_s": round(sum(frame_times), 3),
        "proj_60f_540p_s": round(frame_times[0] + 59 * avg_sub, 1),
        "proj_312f_540p_min": round((frame_times[0] + 311 * avg_sub) / 60.0, 2),
        "single_1080p_s": dt_1080,
        "proj_312f_1080p_min": round((312 * dt_1080) / 60.0, 2),
        "frame_times_s": frame_times,
        "peak_rss_mb": rss_mb(),
    }


# ---------------------------------------------------------------------------
# Benchmark 2 : LookDev SHOT_05 (Sol.1+2 + Alpha), SHOT_04B (DoF), Exp 4A (v007)
# ---------------------------------------------------------------------------
def run_bm2_lookdev(engine_kind: str, out_dir: Path) -> dict:
    res_data = {}
    bpy.ops.wm.open_mainfile(filepath=str(V006_BLEND))
    scene = bpy.context.scene
    scale_len = scene.unit_settings.scale_length
    col = hide_existing_lights_and_prep(scene)
    hide_case_and_greybox_floor()
    mats = make_da_materials()
    cam = bpy.data.objects["Camera_Main_3Q"]
    scene.camera = cam

    # ---- BM2-A : SHOT_05 (Sol.1 Éclairage latéral + Negative Fill + Sol.2 Ombre de contact) ----
    apply_da_materials_to_earbuds(mats, include_left=False)
    set_world_color(scene, "#EAE4DC", 0.88)

    # Écouteur à gauche du cadre via shift_x = +0.22 (zéro distorsion perspective, plein fût visible en 16:9)
    set_cam(cam, (100.0, -132.0, 48.0), (14.5, -0.5, 24.5), lens=85.0, shift_x=0.22, scale_len=scale_len)

    # Sol pierre claire #EAE4DC (Shadow Catcher en Cycles transparent, matte #EAE4DC en beauty/EEVEE)
    floor = add_plane(col, "BM2_Floor", (14.0, 0.0, 9.48), None, (1200.0, 1200.0), mats["stone_bg"], scale_len=scale_len, visible_camera=True)

    # Sol.1 : Key latérale gauche/haut + Drapeau Negative Fill à droite/arrière pour sculpter le flanc
    add_area_light(col, "BM2_Key_Lateral", (-75.0, -85.0, 68.0), (14.0, 0.0, 24.0), (120.0, 90.0), 0.34, color=(1.0, 0.96, 0.90), spread_deg=70.0, scale_len=scale_len)
    add_area_light(col, "BM2_Rim_Subtle", (20.0, 95.0, 58.0), (14.0, 0.0, 26.0), (100.0, 60.0), 0.16, color=(1.0, 0.94, 0.88), spread_deg=65.0, scale_len=scale_len)
    add_plane(col, "BM2_NegFill_Right", (62.0, -10.0, 28.0), (14.0, 0.0, 24.0), (110.0, 110.0), mats["neg_fill"], scale_len=scale_len, visible_camera=False)

    # 1) Beauty 540p sur fond pierre #EAE4DC
    cfg_540 = configure_engine(scene, engine_kind, samples=32, res=(960, 540), transparent=False)
    scene.render.filepath = str(out_dir / "bm2_shot05_sol1_2_540p.png")
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt_540 = round(time.perf_counter() - t0, 3)

    # 2) Export Alpha RGBA transparent (pour BM4 Compositing)
    if engine_kind == "CYCLES" and hasattr(floor, "is_shadow_catcher"):
        floor.is_shadow_catcher = True
    else:
        # En EEVEE Next sans Shadow Catcher natif Cycles, masquer le sol pour isoler RGBA produit pur
        floor.hide_render = True
    configure_engine(scene, engine_kind, samples=32, res=(960, 540), transparent=True)
    scene.render.filepath = str(out_dir / "bm2_shot05_alpha_540p.png")
    t0a = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt_alpha = round(time.perf_counter() - t0a, 3)

    # 3) Beauty 1080p (sans transparent)
    if hasattr(floor, "is_shadow_catcher"):
        floor.is_shadow_catcher = False
    floor.hide_render = False
    configure_engine(scene, engine_kind, samples=48 if engine_kind == "CYCLES" else 64, res=(1920, 1080), transparent=False)
    scene.render.filepath = str(out_dir / "bm2_shot05_sol1_2_1080p.png")
    t0h = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt_1080 = round(time.perf_counter() - t0h, 3)

    res_data["shot05_sol1_2"] = {
        "beauty_540p_s": dt_540,
        "alpha_540p_s": dt_alpha,
        "beauty_1080p_s": dt_1080,
        "eevee_shadow_catcher_native": (engine_kind == "CYCLES"),
    }

    # ---- BM2-B : SHOT_04B (Variante principale sans boîtier : Duo v006 B DoF f/2.8) ----
    clear_stage_objects(col)
    apply_da_materials_to_earbuds(mats, include_left=True)
    set_world_color(scene, "#EAE4DC", 0.88)
    add_area_light(col, "BM2B_Key", (-65.0, -90.0, 62.0), (0.0, 0.0, 25.0), (160.0, 110.0), 0.30, color=(1.0, 0.96, 0.91), spread_deg=85.0, scale_len=scale_len)
    add_area_light(col, "BM2B_Rim", (45.0, 95.0, 50.0), (0.0, 0.0, 25.0), (140.0, 80.0), 0.18, color=(1.0, 0.92, 0.84), spread_deg=70.0, scale_len=scale_len)
    add_plane(col, "BM2B_NegFill", (72.0, -20.0, 26.0), (14.0, 0.0, 25.0), (110.0, 110.0), mats["neg_fill"], scale_len=scale_len, visible_camera=False)

    # Caméra diagonale : R au premier plan droite, L en arrière-plan gauche -> DoF f/2.8 bien visible !
    cam_pos = (88.0, -118.0, 40.0)
    cam_tgt = (2.0, 0.0, 24.5)
    configure_engine(scene, engine_kind, samples=32, res=(960, 540), transparent=False)

    set_cam(cam, cam_pos, cam_tgt, lens=85.0, shift_x=0.0, use_dof=True, focus_mm=(15.0, 0.0, 25.0), fstop=2.8, scale_len=scale_len)
    scene.render.filepath = str(out_dir / "bm2_shot04B_focus_front.png")
    tf = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt_ff = round(time.perf_counter() - tf, 3)

    set_cam(cam, cam_pos, cam_tgt, lens=85.0, shift_x=0.0, use_dof=True, focus_mm=(-15.0, 0.0, 25.0), fstop=2.8, scale_len=scale_len)
    scene.render.filepath = str(out_dir / "bm2_shot04B_focus_back.png")
    tb = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt_fb = round(time.perf_counter() - tb, 3)

    res_data["shot04B_dof"] = {
        "focus_front_540p_s": dt_ff,
        "focus_back_540p_s": dt_fb,
        "dof_fstop": 2.8,
    }
    res_data["peak_rss_mb"] = rss_mb()
    return res_data


# ---------------------------------------------------------------------------
# Benchmark 2-C : Test expérimental limité 4A sur v007 (1 still 540p / moteur)
# ---------------------------------------------------------------------------
def run_bm2_exp_4a_v007(engine_kind: str, out_dir: Path) -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(V007_BLEND))
    scene = bpy.context.scene
    scale_len = scene.unit_settings.scale_length
    col = hide_existing_lights_and_prep(scene)
    mats = make_da_materials()

    # Tout afficher (boîtier ouvert à -95° + écouteurs) sans modifier la géométrie
    for obj in bpy.data.objects:
        if "Cyclorama" in obj.name:
            obj.hide_render = True
        elif "Case" in obj.name:
            obj.hide_render = False
            if obj.data and hasattr(obj.data, "materials"):
                obj.data.materials.clear()
                obj.data.materials.append(mats["case"])
    apply_da_materials_to_earbuds(mats, include_left=True)

    pivot = bpy.data.objects.get("NOVA_Lid_Pivot")
    if pivot is not None:
        pivot.rotation_euler = (math.radians(-95.0), 0.0, 0.0)
        bpy.context.view_layer.update()

    set_world_color(scene, "#EAE4DC", 0.88)
    add_plane(col, "Exp4A_Floor", (0.0, 0.0, 0.0), None, (1200.0, 1200.0), mats["stone_bg"], scale_len=scale_len, visible_camera=True)
    add_area_light(col, "Exp4A_Key", (-140.0, -210.0, 175.0), (0.0, 4.0, 26.0), (260.0, 180.0), 0.85, color=(1.0, 0.96, 0.91), spread_deg=80.0, scale_len=scale_len)
    add_area_light(col, "Exp4A_Rim", (110.0, 180.0, 140.0), (0.0, 4.0, 28.0), (220.0, 140.0), 0.45, color=(1.0, 0.92, 0.85), spread_deg=70.0, scale_len=scale_len)

    cam = bpy.data.objects["Camera_Main_3Q"]
    scene.camera = cam
    # Plan moyen 50 mm (silhouette douce, jamais macro)
    set_cam(cam, (130.0, -225.0, 138.0), (0.0, 4.0, 24.0), lens=50.0, scale_len=scale_len)

    tag = "cycles" if engine_kind == "CYCLES" else "eevee"
    configure_engine(scene, engine_kind, samples=32, res=(960, 540), transparent=False)
    out_file = out_dir / f"exp_4A_v007_{tag}_540p.png"
    scene.render.filepath = str(out_file)
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    return {
        "engine": engine_kind,
        "render_540p_s": round(time.perf_counter() - t0, 3),
        "file": str(out_file),
        "peak_rss_mb": rss_mb(),
    }


def main():
    t_start = time.perf_counter()
    metrics = {
        "blender_version": bpy.app.version_string,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "bm1_anim_shot02": {},
        "bm2_lookdev": {},
        "bm2_exp_4A_v007": {},
    }

    for eng, sub in (("CYCLES", "Cycles_Metal"), ("EEVEE", "EEVEE_Next")):
        print(f"=== BM1 ({eng}) ===")
        metrics["bm1_anim_shot02"][sub] = run_bm1_anim(eng, OUT_BM1 / sub)

        print(f"=== BM2 ({eng}) ===")
        metrics["bm2_lookdev"][sub] = run_bm2_lookdev(eng, OUT_BM2 / sub)

        print(f"=== BM2-Exp4A ({eng}) ===")
        metrics["bm2_exp_4A_v007"][sub] = run_bm2_exp_4a_v007(eng, OUT_BM2 / "Exp_4A_v007")

    metrics["total_script_s"] = round(time.perf_counter() - t_start, 2)
    metrics["overall_peak_rss_mb"] = rss_mb()

    METRICS_JSON.parent.mkdir(parents=True, exist_ok=True)
    METRICS_JSON.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"Saved metrics: {METRICS_JSON}")


if __name__ == "__main__":
    main()
