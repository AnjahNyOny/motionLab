#!/usr/bin/env python3
"""
Mission 13A — Protocole QA complet des 312 images et de la vidéo assemblée.

Réutilise et étend le protocole Mission 12.2 pour couvrir les 5 plans (f000..f311),
les plages statiques intentionnelles (hang times), les 2 transitions majeures
(Match Cut #1 à f120, Hard Masking #2 à f244..f259), et le contrôle ffprobe/audio.

Génère :
  - Metrics/qa_full_312f_report.json
  - Boards/Transitions_MatchCut_f120_HardMask_f252_Board.png
  - Boards/Mission_13A_Global_Contact_Sheet_312f.png
"""

from __future__ import annotations

import argparse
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

import render_preset_lib as rpl  # noqa: E402

M13A_DIR = rpl.M13A_DIR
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
    renders_root = M13A_DIR / "Renders" / render_sub
    svg_root = M13A_DIR / "SVG_2D" / res_key
    metrics_dir = M13A_DIR / "Metrics"
    boards_dir = M13A_DIR / "Boards"
    boards_dir.mkdir(parents=True, exist_ok=True)

    mp4_path = M13A_DIR / "Videos" / (
        "NOVA_ONE_Full_Preview_EEVEE_540p_24fps.mp4"
        if args.profile == "preview_eevee_540p"
        else "NOVA_ONE_Master_Cycles_1080p_24fps.mp4"
    )
    assembly_metrics = json.loads((metrics_dir / f"assembly_{args.profile}_metrics.json").read_text(encoding="utf-8"))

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
                    rgb = arr[..., :3]
                    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
                    std_lum = float(np.std(lum))
                    max_a = int(arr[..., 3].max()) if exp_mode == "RGBA" else 255
                    if std_lum < 1.0 or max_a == 0:
                        blank_errors.append(f"{p.name}: std_lum={std_lum:.2f}, max_a={max_a}")
                    arrays[gi] = arr
            except Exception as exc:
                corrupted.append(f"{p.name}: {exc}")

            # Vérifier existence + format RGBA des calques 2D associés
            p2d = svg_root / shot_id / f"{shot_id}_2d_f{gi:03d}.png"
            if not p2d.exists() or p2d.stat().st_size == 0:
                corrupted.append(f"{p2d.name}: missing/empty")
            else:
                with Image.open(p2d) as im2:
                    if im2.size != exp_size or im2.mode != "RGBA":
                        mode_errors.append(f"{p2d.name}: {im2.size}/{im2.mode}")

        # Continuité inter-frames (en distinguant les plages statiques documentées)
        active_maes = []
        hold_maes = []
        continuity_anomalies = []
        for gi in range(gs + 1, ge + 1):
            if gi not in arrays or (gi - 1) not in arrays:
                continue
            mae = float(np.mean(np.abs(arrays[gi].astype(np.float32) - arrays[gi - 1].astype(np.float32))))
            in_hold = is_in_hold_range(gi - 1, gi, hold_ranges)
            if in_hold:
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

        # Vérifier JSON de rendu
        rm_path = metrics_dir / f"render_{args.profile}_{shot_id}.json"
        rm = json.loads(rm_path.read_text(encoding="utf-8"))
        render_errors = list(rm.get("errors", []))
        render_ok = (rm.get("nb_frames") == exp_count) and rm.get("preset_verified") is True and not render_errors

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

    # Contrôle vidéo FFprobe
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
    all_passed = all_passed and video_ok and (total_found_3d == 312)

    # Planches QA visuelles extraites directement du MP4 final
    ft = load_font(True, 26)
    fs = load_font(True, 13, mono=True)
    fm = load_font(False, 12, mono=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)

        # 1. Planche Transitions (Match Cut #1 f116..f122 & Hard Masking #2 f244..f259)
        mc_frames = [116, 118, 119, 120, 121, 122]
        hm_frames = [244, 247, 250, 251, 252, 254, 257, 259]
        bt = Image.new("RGB", (2200, 900), COL_BG)
        dt = ImageDraw.Draw(bt)
        dt.text((32, 22), "QA TRANSITIONS — MATCH CUT #1 (f120) & HARD MASKING #2 (f244..f259) EXTRAITS DU MP4", font=ft, fill=COL_TEXT)
        dt.text((32, 58), "Vérification de continuité sur flux H.264 final (960x540, 24 fps, 13.00 s)", font=fm, fill=COL_ACCENT)

        dt.text((32, 98), "TRANSITION #1 : MATCH CUT SHOT_02 -> SHOT_03 (f116..f122 · Coupe exacte à f120 = 5.00 s)", font=fs, fill=COL_ACCENT)
        for idx, gf in enumerate(mc_frames):
            im = extract_mp4_frame(mp4_path, gf, tmp_dir / f"mc_{gf}.png").resize((336, 189), Image.Resampling.LANCZOS)
            px = 32 + idx * 356
            py = 124
            bt.paste(im, (px, py))
            dt.rectangle((px, py, px + 335, py + 188), outline=COL_ACCENT if gf in (119, 120) else (76, 80, 88), width=2)
            dt.text((px, py + 196), f"f{gf:03d} ({gf/24.0:.2f}s)", font=fs, fill=COL_ACCENT if gf == 120 else COL_TEXT)

        dt.text((32, 360), "TRANSITION #2 : HARD MASKING SHOT_04B -> SHOT_05 (Fermeture f244..f251 · Pivot f252 = 10.50 s · Ouverture f252..f259)", font=fs, fill=COL_ACCENT)
        for idx, gf in enumerate(hm_frames):
            im = extract_mp4_frame(mp4_path, gf, tmp_dir / f"hm_{gf}.png").resize((516, 290), Image.Resampling.LANCZOS) if False else extract_mp4_frame(mp4_path, gf, tmp_dir / f"hm_{gf}.png").resize((254, 143), Image.Resampling.LANCZOS)
            px = 32 + idx * 268
            py = 390
            bt.paste(im, (px, py))
            dt.rectangle((px, py, px + 253, py + 142), outline=COL_ACCENT if gf in (251, 252) else (76, 80, 88), width=2)
            dt.text((px, py + 150), f"f{gf:03d} ({gf/24.0:.2f}s)", font=fs, fill=COL_ACCENT if gf in (251, 252) else COL_TEXT)

        # Zooms sur f119/f120 et f251/f252 en bas
        for idx, (gf, lbl) in enumerate([(119, "f119 Fin SHOT_02 + amorce"), (120, "f120 Entrée SHOT_03 Match Cut"), (251, "f251 Rideau plein SHOT_04B"), (252, "f252 Ouverture SHOT_05")]):
            im = extract_mp4_frame(mp4_path, gf, tmp_dir / f"z_{gf}.png").resize((460, 259), Image.Resampling.LANCZOS)
            px = 32 + idx * 540
            py = 590
            bt.paste(im, (px, py))
            dt.rectangle((px, py, px + 459, py + 258), outline=COL_ACCENT, width=2)
            dt.text((px, py + 266), lbl, font=fs, fill=COL_ACCENT)
        bt.save(boards_dir / "Transitions_MatchCut_f120_HardMask_f252_Board.png")

        # 2. Planche de contact globale (25 frames : 5 par plan)
        key_rows = [
            ("SHOT_01 (f000-f059 · 2.50s)", [0, 12, 28, 42, 59]),
            ("SHOT_02 (f060-f119 · 2.50s)", [60, 75, 90, 116, 119]),
            ("SHOT_03 (f120-f191 · 3.00s)", [120, 136, 154, 172, 191]),
            ("SHOT_04B (f192-f251 · 2.50s)", [192, 208, 228, 244, 251]),
            ("SHOT_05 (f252-f311 · 2.50s)", [252, 256, 265, 285, 311]),
        ]
        bg = Image.new("RGB", (2200, 1480), COL_BG)
        dg = ImageDraw.Draw(bg)
        dg.text((32, 22), "MISSION 13A — PLANCHE DE CONTACT GLOBALE 312 FRAMES (PRÉVIZ EEVEE 540p 24fps)", font=ft, fill=COL_TEXT)
        dg.text((32, 58), "Validation technique du rythme, des cadrages, du compositing 2D/3D et des transitions (LookDev : NON CERTIFIÉ)", font=fm, fill=COL_ACCENT)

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

        dg.text(
            (32, 1418),
            (
                f"QA AUTOMATISÉE : {'PASS' if all_passed else 'FAIL'} | 3D PNG = {total_found_3d}/312 | "
                f"ffprobe = {vp['width']}x{vp['height']}, {vp['fps']} fps, {vp['nb_frames']}/{vp['nb_read_frames']} frames, {vp['duration_s']}s, "
                f"{vp['video_codec']}/{vp['pix_fmt']}, {vp['audio_codec']} {vp['sample_rate']}Hz | "
                f"Audio = {au['measured_post_lufs']} LUFS (Peak {au['measured_post_peak_dbfs']} dBFS)"
            ),
            font=fs,
            fill=COL_TEXT,
        )
        bg.save(boards_dir / "Mission_13A_Global_Contact_Sheet_312f.png")

    qa_report = {
        "mission": "13A",
        "profile": args.profile,
        "all_checks_passed": all_passed,
        "total_3d_frames_found": total_found_3d,
        "expected_total_frames": 312,
        "shots": shots_qa,
        "video_ffprobe": vp,
        "audio_metrics": au,
        "video_checks_passed": video_ok,
    }
    out_json = metrics_dir / "qa_full_312f_report.json"
    out_json.write_text(json.dumps(qa_report, indent=2), encoding="utf-8")
    print(json.dumps({
        "all_checks_passed": all_passed,
        "total_3d_frames_found": total_found_3d,
        "video_checks_passed": video_ok,
        "ffprobe": vp,
        "audio": au,
    }, indent=2))
    if not all_passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
