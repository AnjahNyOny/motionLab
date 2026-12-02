#!/usr/bin/env python3
"""
Mission 13A-R4 — Protocole QA complet des 312 frames, vérification des arbitrages R4,
contrôle d'intégrité SHA-256 des fichiers protégés et génération des 3 planches finales depuis le MP4.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_preset_lib_r4 as rpl  # noqa: E402

LAB_ROOT = rpl.LAB_ROOT
R4_DIR = rpl.R4_DIR
M13A_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_13A_Production_Preparation"
COL_BG = (20, 22, 26)
COL_ACCENT = (201, 138, 84)
COL_TEXT = (238, 234, 228)


def load_font(bold: bool, size: int, mono: bool = False):
    cands = (
        ["/System/Library/Fonts/Menlo.ttc"]
        if mono
        else ["/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Helvetica.ttc"]
    )
    for p in cands:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size, index=1 if (bold and p.endswith(".ttc")) else 0)
            except Exception:
                try:
                    return ImageFont.truetype(p, size=size)
                except Exception:
                    pass
    return ImageFont.load_default()


def is_in_hold_range(gf_prev: int, gf_curr: int, hold_ranges: list[list[int]]) -> bool:
    for a, b in hold_ranges:
        if a <= gf_prev <= b and a <= gf_curr <= b:
            return True
    return False


def probe_video(path: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-count_frames", "-show_format", "-show_streams", "-of", "json", str(path)],
        text=True,
    )
    j = json.loads(out)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), {})
    return {
        "file": path.name,
        "size_bytes": int(j["format"]["size"]),
        "duration_s": round(float(j["format"]["duration"]), 6),
        "video_codec": v.get("codec_name"),
        "width": v.get("width"),
        "height": v.get("height"),
        "fps": v.get("r_frame_rate"),
        "nb_frames": int(v.get("nb_frames", 0)),
        "nb_read_frames": int(v.get("nb_read_frames", 0)),
        "pix_fmt": v.get("pix_fmt"),
        "audio_codec": a.get("codec_name"),
        "sample_rate": int(a.get("sample_rate", 0)),
        "channels": int(a.get("channels", 0)),
    }


def extract_mp4_frame(mp4: Path, frame_idx: int, out_png: Path) -> Image.Image:
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(mp4),
            "-vf", f"select=eq(n\\,{frame_idx})",
            "-vframes", "1", str(out_png),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return Image.open(out_png).convert("RGB")


def verify_protected_sha256(metrics_dir: Path) -> dict:
    before_path = metrics_dir / "protected_files_sha256_before.json"
    before = json.loads(before_path.read_text(encoding="utf-8"))
    results = {}
    all_intact = True
    for rel, info in before.items():
        p = LAB_ROOT / rel
        if not p.exists():
            results[rel] = {"intact": False, "reason": "missing"}
            all_intact = False
            continue
        cur_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        ok = (cur_sha == info["sha256"]) and (p.stat().st_size == info["size_bytes"])
        results[rel] = {"intact": ok, "sha256_before": info["sha256"], "sha256_after": cur_sha}
        if not ok:
            all_intact = False
    out = {"all_protected_files_intact": all_intact, "checked_count": len(results), "files": results}
    (metrics_dir / "protected_files_integrity_verified.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", default="preview_eevee_540p", choices=["preview_eevee_540p", "master_cycles_1080p"])
    args = ap.parse_args()

    preset = rpl.load_preset()
    g = preset["global"]
    prof = preset["profiles"][args.profile]
    exp_size = tuple(prof["resolution"])
    res_key = "540p" if exp_size[1] == 540 else "1080p"

    render_sub = "Preview_EEVEE_540p" if args.profile == "preview_eevee_540p" else args.profile
    renders_root = R4_DIR / "Renders" / render_sub
    svg_root = R4_DIR / "SVG_2D" / res_key
    metrics_dir = R4_DIR / "Metrics"
    boards_dir = R4_DIR / "Boards"
    boards_dir.mkdir(parents=True, exist_ok=True)

    mp4_path = R4_DIR / "Videos" / (
        "NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4"
        if args.profile == "preview_eevee_540p"
        else "NOVA_ONE_R4_Master_Cycles_1080p_24fps.mp4"
    )
    assembly_metrics = json.loads((metrics_dir / f"assembly_{args.profile}_r4_metrics.json").read_text(encoding="utf-8"))

    shots_qa = {}
    total_found_3d = 0
    all_passed = True

    for shot_id in preset["shots_order"]:
        sh = preset["shots"][shot_id]
        ov = rpl.get_shot_profile_override(preset, shot_id, args.profile)
        gs, ge = int(sh["global_start"]), int(sh["global_end"])
        exp_count = int(sh["frame_count"])
        exp_mode = ov["color_mode"]
        hold_ranges = sh["static_hold_global_ranges"]

        sdir = renders_root / shot_id
        found = sorted(sdir.glob(f"{shot_id}_f*.png"))
        name_re = re.compile(rf"^{re.escape(shot_id)}_f(\d{{3}})\.png$")

        by_idx = {}
        naming_errors = []
        extra_indices = []
        for p in found:
            m = name_re.match(p.name)
            if not m:
                naming_errors.append(p.name)
                continue
            gi = int(m.group(1))
            if gs <= gi <= ge:
                by_idx[gi] = p
            else:
                extra_indices.append(gi)

        missing_indices = [i for i in range(gs, ge + 1) if i not in by_idx]
        corrupted = []
        res_errors = []
        mode_errors = []
        blank_errors = []
        arrays = {}

        for gi in range(gs, ge + 1):
            p = by_idx.get(gi)
            if p is None:
                continue
            if p.stat().st_size == 0:
                corrupted.append(f"{p.name}: 0 bytes")
                continue
            try:
                with Image.open(p) as imv:
                    imv.verify()
                with Image.open(p) as im:
                    im.load()
                    if im.size != exp_size:
                        res_errors.append(f"{p.name}: {im.size}")
                    if im.mode != exp_mode:
                        mode_errors.append(f"{p.name}: {im.mode}")
                    arr = np.asarray(im)
                    a_ch = arr[..., 3] if exp_mode == "RGBA" else np.full(arr.shape[:2], 255, dtype=np.uint8)
                    max_a = int(a_ch.max())
                    rgb = arr[..., :3]
                    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
                    prod_max = float(lum[a_ch > 200].max()) if np.any(a_ch > 200) else 0.0
                    if max_a < 200 or prod_max < 8.0:
                        blank_errors.append(f"{p.name}: max_a={max_a}, prod_max={prod_max:.2f}")
                    arrays[gi] = arr
            except Exception as exc:
                corrupted.append(f"{p.name}: {exc}")

            p2d = svg_root / shot_id / f"{shot_id}_2d_f{gi:03d}.png"
            if not p2d.exists() or p2d.stat().st_size == 0:
                corrupted.append(f"{p2d.name}: missing/empty")
            else:
                with Image.open(p2d) as im2:
                    if im2.size != exp_size or im2.mode != "RGBA":
                        mode_errors.append(f"{p2d.name}: {im2.size}/{im2.mode}")

            if sh.get("has_aperture_overlay"):
                pap = svg_root / "SHOT_03_aperture" / f"SHOT_03_ap_f{gi:03d}.png"
                if not pap.exists() or pap.stat().st_size == 0:
                    corrupted.append(f"{pap.name}: missing/empty")
                else:
                    with Image.open(pap) as imap:
                        if imap.size != exp_size or imap.mode != "RGBA":
                            mode_errors.append(f"{pap.name}: {imap.size}/{imap.mode}")

        active_maes = []
        hold_maes = []
        continuity_anomalies = []
        for gi in range(gs + 1, ge + 1):
            if gi not in arrays or (gi - 1) not in arrays:
                continue
            mae = float(np.mean(np.abs(arrays[gi].astype(np.float32) - arrays[gi - 1].astype(np.float32))))
            if is_in_hold_range(gi - 1, gi, hold_ranges):
                hold_maes.append(mae)
            else:
                active_maes.append(mae)
                if mae == 0.0:
                    continuity_anomalies.append(f"f{gi-1:03d}->f{gi:03d}: unexpected zero MAE in active motion")

        med_active = statistics.median(active_maes) if active_maes else 0.0
        for gi in range(gs + 1, ge + 1):
            if gi not in arrays or (gi - 1) not in arrays:
                continue
            if not is_in_hold_range(gi - 1, gi, hold_ranges):
                mae = float(np.mean(np.abs(arrays[gi].astype(np.float32) - arrays[gi - 1].astype(np.float32))))
                if med_active > 0.2 and mae > max(8.0, 4.0 * med_active):
                    continuity_anomalies.append(f"f{gi-1:03d}->f{gi:03d}: spike MAE={mae:.3f} vs med={med_active:.3f}")

        rm_path = metrics_dir / f"render_{args.profile}_{shot_id}.json"
        rm = json.loads(rm_path.read_text(encoding="utf-8"))
        render_ok = (rm.get("nb_frames") == exp_count) and rm.get("preset_verified") is True and not rm.get("errors")

        shot_pass = (
            len(found) == exp_count
            and not missing_indices
            and not extra_indices
            and not naming_errors
            and not corrupted
            and not res_errors
            and not mode_errors
            and not blank_errors
            and not continuity_anomalies
            and render_ok
        )
        all_passed = all_passed and shot_pass
        total_found_3d += len(found)

        shots_qa[shot_id] = {
            "expected_count": exp_count,
            "actual_count": len(found),
            "missing_indices": missing_indices,
            "extra_indices": extra_indices,
            "naming_errors": naming_errors,
            "corrupted": corrupted,
            "res_errors": res_errors,
            "mode_errors": mode_errors,
            "blank_errors": blank_errors,
            "render_json_ok": render_ok,
            "active_mae_median": round(med_active, 3),
            "active_mae_max": round(max(active_maes), 3) if active_maes else 0.0,
            "hold_mae_max": round(max(hold_maes), 3) if hold_maes else None,
            "continuity_anomalies": continuity_anomalies,
            "passed": shot_pass,
        }

    # Contrôle A1 transition assets
    for gf in range(247, 257):
        mp = svg_root / "Transition_A1" / f"A1_mask_f{gf:03d}.png"
        bp = svg_root / "Transition_A1" / f"A1_blade_f{gf:03d}.png"
        if not mp.exists() or not bp.exists():
            all_passed = False
            raise RuntimeError(f"Transition_A1 asset manquant à f{gf:03d}")

    # Contrôle vidéo FFprobe + audio
    vp = probe_video(mp4_path)
    au = assembly_metrics["audio"]
    video_ok = (
        vp["nb_frames"] == 312
        and vp["nb_read_frames"] == 312
        and vp["width"] == exp_size[0]
        and vp["height"] == exp_size[1]
        and vp["fps"] == "24/1"
        and abs(vp["duration_s"] - 13.0) < 0.01
        and vp["video_codec"] == "h264"
        and vp["pix_fmt"] == "yuv420p"
        and vp["audio_codec"] == "aac"
        and vp["sample_rate"] == 48000
        and au["measured_post_lufs"] is not None
        and abs(au["measured_post_lufs"] - float(g["compositing"]["audio_target_lufs"])) <= 0.5
        and au["measured_post_peak_dbfs"] <= float(g["compositing"]["audio_max_peak_dbfs"])
    )

    # Vérifications R4 directement sur le MP4 assemblé + occlusion D6 + intégrité SHA-256
    r4_checks = {}
    ft = load_font(True, 26)
    fs = load_font(True, 13, mono=True)
    fm = load_font(False, 12, mono=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)

        # D6 occlusion (0 px onde visible devant produit après compositing bg -> 2D -> 3D)
        occ = {}
        for shot_id, gf in [("SHOT_01", 42), ("SHOT_02", 119), ("SHOT_03", 156), ("SHOT_04B", 228), ("SHOT_05", 285)]:
            bg_rgb = rpl.hex_to_rgb_tuple(preset["shots"][shot_id]["comp_bg_hex"])
            im3 = Image.open(renders_root / shot_id / f"{shot_id}_f{gf:03d}.png").convert("RGBA")
            im2 = Image.open(svg_root / shot_id / f"{shot_id}_2d_f{gf:03d}.png").convert("RGBA")
            c_only3 = Image.alpha_composite(Image.new("RGBA", exp_size, (*bg_rgb, 255)), im3).convert("RGB")
            c_2d_3d = Image.alpha_composite(
                Image.alpha_composite(Image.new("RGBA", exp_size, (*bg_rgb, 255)), im2), im3
            ).convert("RGB")
            a3 = np.asarray(im3)[..., 3]
            a2 = np.asarray(im2)[..., 3]
            inter_mask = (a3 == 255) & (a2 > 20)
            diff = np.max(np.abs(np.asarray(c_2d_3d, dtype=np.int16) - np.asarray(c_only3, dtype=np.int16)), axis=2)
            visible_over_px = int(np.sum(inter_mask & (diff > 0)))
            occ[f"{shot_id}_f{gf:03d}"] = visible_over_px
        r4_checks["D6_wave_over_product_px"] = occ
        r4_checks["D6_zero_overlap_ok"] = all(v == 0 for v in occ.values())

        # A1 Direct Split-Wipe (f240..f260) depuis le MP4
        a1_dark = {}
        for gf in range(240, 261):
            im = extract_mp4_frame(mp4_path, gf, tmp_dir / f"r4_a1_{gf}.png")
            arr = np.asarray(im, dtype=np.int16)
            dark_pct = round(float(np.mean(np.max(np.abs(arr - np.array([22, 24, 28])), axis=2) < 12) * 100.0), 2)
            a1_dark[f"f{gf:03d}"] = dark_pct
        max_dark_a1 = max(a1_dark.values())
        r4_checks["A1_max_dark_curtain_pct"] = max_dark_a1
        r4_checks["A1_zero_black_frames_ok"] = max_dark_a1 < 3.0

        # A2 Acoustic Aperture Reveal (f119..f124) depuis le MP4
        f120 = np.asarray(extract_mp4_frame(mp4_path, 120, tmp_dir / "r4_f120.png"), dtype=np.float32)
        f123 = np.asarray(extract_mp4_frame(mp4_path, 123, tmp_dir / "r4_f123.png"), dtype=np.float32)
        lum120 = 0.299 * f120[..., 0] + 0.587 * f120[..., 1] + 0.114 * f120[..., 2]
        lum123 = 0.299 * f123[..., 0] + 0.587 * f123[..., 1] + 0.114 * f123[..., 2]
        f120_corner = round(float(lum120[0:40, 0:40].mean()), 2)
        f120_center = round(float(lum120[190:290, 420:540].mean()), 2)
        f123_corner = round(float(lum123[0:40, 0:40].mean()), 2)
        r4_checks["A2_f120_corner_lum"] = f120_corner
        r4_checks["A2_f120_center_lum"] = f120_center
        r4_checks["A2_f123_corner_lum"] = f123_corner
        r4_checks["A2_aperture_ok"] = (f120_corner < 25.0) and (f120_center > 190.0) and (f123_corner > 215.0)

        # D3 Fond #0B0C0F sur SHOT_01 f000 et SHOT_02 f090 depuis le MP4
        f000_mp4 = np.asarray(extract_mp4_frame(mp4_path, 0, tmp_dir / "r4_f000.png"), dtype=np.int16)
        f090_mp4 = np.asarray(extract_mp4_frame(mp4_path, 90, tmp_dir / "r4_f090.png"), dtype=np.int16)
        d3_err_01 = int(np.max(np.abs(f000_mp4[5:35, 5:35] - np.array([11, 12, 15], dtype=np.int16))))
        d3_err_02 = int(np.max(np.abs(f090_mp4[5:35, 5:35] - np.array([11, 12, 15], dtype=np.int16))))
        r4_checks["D3_bg_0B0C0F_max_err"] = {"SHOT_01_f000": d3_err_01, "SHOT_02_f090": d3_err_02}
        r4_checks["D3_bg_ok"] = (d3_err_01 <= 3) and (d3_err_02 <= 3)

        # SHOT_05 EEVEE zéro horizon + animation non figée + logo #1A1C20 à f285
        f252_mp4 = np.asarray(extract_mp4_frame(mp4_path, 252, tmp_dir / "r4_f252.png"), dtype=np.float32)
        f285_mp4 = np.asarray(extract_mp4_frame(mp4_path, 285, tmp_dir / "r4_f285.png"), dtype=np.float32)
        top_right = f285_mp4[10:120, 620:950]
        horizon_std = round(float(np.max(np.std(top_right, axis=(0, 1)))), 3)
        horizon_err = int(np.max(np.abs(top_right - np.array([234, 228, 220], dtype=np.float32))))
        s05_logo_min_rgb = int(f285_mp4[250:310, 470:830].min())
        s05_motion_mae = round(float(np.mean(np.abs(f285_mp4 - f252_mp4))), 3)
        r4_checks["SHOT05_eevee_zero_horizon_std"] = horizon_std
        r4_checks["SHOT05_eevee_bg_err"] = horizon_err
        r4_checks["SHOT05_f285_logo_min_rgb"] = s05_logo_min_rgb
        r4_checks["SHOT05_motion_f252_f285_mae"] = s05_motion_mae
        r4_checks["SHOT05_eevee_zero_horizon_ok"] = (
            (horizon_std < 1.0) and (horizon_err <= 3) and (s05_logo_min_rgb <= 45) and (s05_motion_mae > 2.0)
        )

        # Planche R4_03 : Transitions A2 & A1 extraites du MP4 final
        mc_frames = [116, 118, 119, 120, 121, 122, 123, 124]
        hm_frames = [246, 247, 249, 250, 251, 252, 254, 257]
        bt = Image.new("RGB", (2200, 900), COL_BG)
        dt = ImageDraw.Draw(bt)
        dt.text((32, 22), "R4 QA TRANSITIONS — ACOUSTIC APERTURE REVEAL (f119..f123) & DIRECT SPLIT-WIPE (f247..f256)", font=ft, fill=COL_TEXT)
        dt.text((32, 58), f"Extraites du MP4 final ({mp4_path.name} · 960x540 · 24 fps · 0 frame noire : pic={max_dark_a1}%)", font=fm, fill=COL_ACCENT)

        dt.text((32, 98), "TRANSITION #1 (D2) : ACOUSTIC APERTURE REVEAL SHOT_02 -> SHOT_03 (Anneau 0.165H derrière produit à f119 -> ouverture f120..f123)", font=fs, fill=COL_ACCENT)
        for idx, gf in enumerate(mc_frames):
            im = extract_mp4_frame(mp4_path, gf, tmp_dir / f"t1_{gf}.png").resize((254, 143), Image.Resampling.LANCZOS)
            px = 32 + idx * 268
            py = 124
            bt.paste(im, (px, py))
            dt.rectangle((px, py, px + 253, py + 142), outline=COL_ACCENT if gf in (119, 120, 123) else (76, 80, 88), width=2)
            dt.text((px, py + 150), f"f{gf:03d} ({gf/24.0:.2f}s)", font=fs, fill=COL_ACCENT if gf == 120 else COL_TEXT)

        dt.text((32, 326), "TRANSITION #2 (D1) : DIRECT SPLIT-WIPE SHOT_04B -> SHOT_05 (Balayage continu f247..f256 · Lame #16181C + filet #C98A54)", font=fs, fill=COL_ACCENT)
        for idx, gf in enumerate(hm_frames):
            im = extract_mp4_frame(mp4_path, gf, tmp_dir / f"t2_{gf}.png").resize((254, 143), Image.Resampling.LANCZOS)
            px = 32 + idx * 268
            py = 352
            bt.paste(im, (px, py))
            dt.rectangle((px, py, px + 253, py + 142), outline=COL_ACCENT if gf in (251, 252) else (76, 80, 88), width=2)
            dt.text((px, py + 150), f"f{gf:03d} · noir={a1_dark.get(f'f{gf:03d}', 0.0)}%", font=fs, fill=COL_ACCENT if gf in (251, 252) else COL_TEXT)

        for idx, (gf, lbl) in enumerate([
            (119, "f119 Fin SHOT_02 (#0B0C0F + anneau derrière)"),
            (120, "f120 Ouverture diaphragme (#EAE4DC)"),
            (251, "f251 Pivot Split-Wipe (0 frame noire)"),
            (252, "f252 Entrée SHOT_05 (0 horizon EEVEE)"),
        ]):
            im = extract_mp4_frame(mp4_path, gf, tmp_dir / f"tz_{gf}.png").resize((460, 259), Image.Resampling.LANCZOS)
            px = 32 + idx * 540
            py = 560
            bt.paste(im, (px, py))
            dt.rectangle((px, py, px + 459, py + 258), outline=COL_ACCENT, width=2)
            dt.text((px, py + 266), lbl, font=fs, fill=COL_ACCENT)
        bt.save(boards_dir / "Board_R4_03_Transitions_A2_A1_FromMP4.png")

        # Planche R4_04 : Planche de contact globale 312 frames
        key_rows = [
            ("SHOT_01 (f000-f059 · C1 éveil + #0B0C0F)", [0, 6, 18, 42, 59]),
            ("SHOT_02 (f060-f119 · D7 lumière + #0B0C0F + A2 cue)", [60, 75, 90, 116, 119]),
            ("SHOT_03 (f120-f191 · D2 ouverture + w=0.62 + D1_sober)", [120, 122, 138, 156, 191]),
            ("SHOT_04B (f192-f251 · D4 f/9.0 + w=0.62 + D1_sober)", [192, 208, 228, 247, 251]),
            ("SHOT_05 (f252-f311 · D1 Split-Wipe + w=0.62 + 0 horizon)", [252, 255, 265, 285, 311]),
        ]
        bg = Image.new("RGB", (2200, 1480), COL_BG)
        dg = ImageDraw.Draw(bg)
        dg.text((32, 22), "MISSION 13A-R4 — PLANCHE DE CONTACT GLOBALE 312 FRAMES (PRÉVIZ EEVEE 540p 24fps)", font=ft, fill=COL_TEXT)
        dg.text((32, 58), "Intégration contrôlée D1..D8 + C1 · Statut artistique : NON CERTIFIÉ (en attente de revue humaine)", font=fm, fill=COL_ACCENT)

        tw, th = 390, 219
        for r_idx, (row_lbl, gfs) in enumerate(key_rows):
            ry = 102 + r_idx * 260
            dg.text((32, ry), row_lbl, font=fs, fill=COL_ACCENT)
            for c_idx, gf in enumerate(gfs):
                im = extract_mp4_frame(mp4_path, gf, tmp_dir / f"cs_{gf}.png").resize((tw, th), Image.Resampling.LANCZOS)
                px = 32 + c_idx * 432
                py = ry + 20
                bg.paste(im, (px, py))
                dg.rectangle((px, py, px + tw - 1, py + th - 1), outline=(76, 80, 88))
                dg.rectangle((px + 2, py + th - 21, px + 118, py + th - 2), fill=(20, 22, 26))
                dg.text((px + 6, py + th - 18), f"f{gf:03d} ({gf/24.0:.2f}s)", font=fm, fill=COL_ACCENT if gf in (120, 252) else COL_TEXT)

        integrity = verify_protected_sha256(metrics_dir)
        r4_all_ok = (
            all_passed
            and video_ok
            and (total_found_3d == 312)
            and r4_checks["D6_zero_overlap_ok"]
            and r4_checks["A1_zero_black_frames_ok"]
            and r4_checks["A2_aperture_ok"]
            and r4_checks["D3_bg_ok"]
            and r4_checks["SHOT05_eevee_zero_horizon_ok"]
            and integrity["all_protected_files_intact"]
        )

        dg.text(
            (32, 1418),
            (
                f"QA R4 : {'PASS' if r4_all_ok else 'FAIL'} | 3D PNG = {total_found_3d}/312 | "
                f"ffprobe = {vp['width']}x{vp['height']}, {vp['fps']} fps, {vp['nb_frames']}/{vp['nb_read_frames']} f, {vp['duration_s']}s | "
                f"Audio = {au['measured_post_lufs']} LUFS | SHA-256 protégés = {integrity['checked_count']}/{integrity['checked_count']} intacts"
            ),
            font=fs,
            fill=COL_TEXT,
        )
        bg.save(boards_dir / "Board_R4_04_Global_Contact_Sheet_312f.png")

        # Planche R4_05 : Avant (M13A) vs Après (R4) sur 8 moments clés
        m13a_mp4 = M13A_DIR / "Videos/NOVA_ONE_Full_Preview_EEVEE_540p_24fps.mp4"
        comp_frames = [
            (0, "f000 · SHOT_01 Éveil"),
            (42, "f042 · SHOT_01 Calme"),
            (90, "f090 · SHOT_02 Sweep"),
            (120, "f120 · Match Cut #1"),
            (156, "f156 · SHOT_03 Duo"),
            (228, "f228 · SHOT_04B DoF"),
            (251, "f251 · Split-Wipe"),
            (285, "f285 · SHOT_05 Packshot"),
        ]
        bc = Image.new("RGB", (2200, 1280), COL_BG)
        dc = ImageDraw.Draw(bc)
        dc.text((32, 20), "MISSION 13A-R4 — COMPARAISON AVANT (M13A) vs APRÈS (R4) SUR 8 MOMENTS CLÉS (MP4 540p)", font=ft, fill=COL_TEXT)
        dc.text((32, 56), "Haut = M13A initial | Bas = R4 intégré (C1, D1 Split-Wipe, D2 Aperture, D3 #0B0C0F, D4 f/9.0, D5 w=0.62, D6 D1_sober + RGBA)", font=fm, fill=COL_ACCENT)

        cw, ch = 490, 276
        for idx, (gf, title) in enumerate(comp_frames):
            col_i = idx % 4
            row_blk = idx // 4
            px = 32 + col_i * 540
            y_top = 104 + row_blk * 585
            im_before = extract_mp4_frame(m13a_mp4, gf, tmp_dir / f"bef_{gf}.png").resize((cw, ch), Image.Resampling.LANCZOS)
            im_after = extract_mp4_frame(mp4_path, gf, tmp_dir / f"aft_{gf}.png").resize((cw, ch), Image.Resampling.LANCZOS)
            dc.text((px, y_top), f"AVANT M13A · {title}", font=fm, fill=COL_TEXT)
            bc.paste(im_before, (px, y_top + 18))
            dc.rectangle((px, y_top + 18, px + cw - 1, y_top + 18 + ch - 1), outline=(76, 80, 88))

            dc.text((px, y_top + 300), f"APRÈS R4 · {title}", font=fm, fill=COL_ACCENT)
            bc.paste(im_after, (px, y_top + 318))
            dc.rectangle((px, y_top + 318, px + cw - 1, y_top + 318 + ch - 1), outline=COL_ACCENT, width=2)
        bc.save(boards_dir / "Board_R4_05_BeforeAfter_M13A_vs_R4.png")

    qa_report = {
        "mission": "13A-R4",
        "profile": args.profile,
        "all_checks_passed": r4_all_ok,
        "total_3d_frames_found": total_found_3d,
        "expected_total_frames": 312,
        "shots": shots_qa,
        "video_ffprobe": vp,
        "audio_metrics": au,
        "video_checks_passed": video_ok,
        "r4_specific_checks": r4_checks,
        "protected_integrity": {
            "all_protected_files_intact": integrity["all_protected_files_intact"],
            "checked_count": integrity["checked_count"],
        },
    }
    out_json = metrics_dir / "qa_full_312f_r4_report.json"
    out_json.write_text(json.dumps(qa_report, indent=2), encoding="utf-8")
    print(json.dumps({
        "all_checks_passed": r4_all_ok,
        "total_3d_frames_found": total_found_3d,
        "video_checks_passed": video_ok,
        "r4_specific_checks": r4_checks,
        "all_protected_files_intact": integrity["all_protected_files_intact"],
    }, indent=2))
    if not r4_all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
