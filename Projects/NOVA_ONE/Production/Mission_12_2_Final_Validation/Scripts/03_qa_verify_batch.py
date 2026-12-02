#!/usr/bin/env python3
"""
Mission 12.2 — Protocole QA automatisé sur le lot SHOT_04B 1080p (f03..f14)
+ Génération de l'extrait MP4 composité et de la planche de continuité.

Exécution dans le sandbox standard :
  python3 "Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation/Scripts/03_qa_verify_batch.py"
"""

from __future__ import annotations

import json
import re
import statistics
import subprocess
import tempfile
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
M12_1_SVG = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/SVG_2D_1080p/SHOT_04B"
M12_2_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_2_Final_Validation"
RENDERS_DIR = M12_2_DIR / "Renders/SHOT_04B_1080p"
VIDEOS_DIR = M12_2_DIR / "Videos"
BOARDS_DIR = M12_2_DIR / "Boards"
METRICS_JSON = M12_2_DIR / "Metrics/qa_check_SHOT_04B_12f.json"
RENDER_METRICS_JSON = M12_2_DIR / "Metrics/test_1080p_SHOT_04B_12f.json"

START_F, END_F = 3, 14
EXPECTED_COUNT = 12
EXPECTED_SIZE = (1920, 1080)
EXPECTED_FORMAT = "PNG"
EXPECTED_MODE = "RGBA"
NAME_RE = re.compile(r"^SHOT_04B_f(\d{3})\.png$")

COL_BG = (22, 24, 28)
COL_ACCENT = (201, 138, 84)
COL_TEXT = (238, 234, 228)
COL_WARN = (232, 168, 92)


def load_font(bold: bool, size: int, mono: bool = False):
    cands = ["/System/Library/Fonts/Menlo.ttc"] if mono else ["/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Helvetica.ttc"]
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


def probe_video(path: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-count_frames", "-show_format", "-show_streams", "-of", "json", str(path)],
        text=True,
    )
    j = json.loads(out)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    return {
        "file": path.name,
        "size_bytes": int(j["format"]["size"]),
        "duration_s": float(j["format"]["duration"]),
        "overall_bitrate_bps": int(j["format"]["bit_rate"]),
        "video_codec": v.get("codec_name"),
        "width": v.get("width"),
        "height": v.get("height"),
        "fps": v.get("r_frame_rate"),
        "nb_frames": int(v.get("nb_frames", 0)),
        "nb_read_frames": int(v.get("nb_read_frames", 0)),
        "pix_fmt": v.get("pix_fmt"),
    }


def run_qa_checks() -> tuple[dict, list[np.ndarray]]:
    found_files = sorted(RENDERS_DIR.glob("SHOT_04B_f*.png"))
    expected_indices = list(range(START_F, END_F + 1))

    naming_errors = []
    parsed_indices = []
    corrupted = []
    format_errors = []
    res_errors = []
    mode_errors = []
    blank_errors = []
    frame_details = []
    arrays = []

    by_idx: dict[int, Path] = {}
    for p in found_files:
        m = NAME_RE.match(p.name)
        if not m:
            naming_errors.append(p.name)
            continue
        idx = int(m.group(1))
        parsed_indices.append(idx)
        by_idx[idx] = p

    missing_indices = [i for i in expected_indices if i not in by_idx]
    extra_indices = [i for i in parsed_indices if i not in expected_indices]

    for i in expected_indices:
        p = by_idx.get(i)
        if p is None:
            continue
        if p.stat().st_size == 0:
            corrupted.append(f"{p.name}: zero bytes")
            continue
        try:
            with Image.open(p) as im_v:
                im_v.verify()
            with Image.open(p) as im:
                im.load()
                if im.format != EXPECTED_FORMAT:
                    format_errors.append(f"{p.name}: {im.format}")
                if im.size != EXPECTED_SIZE:
                    res_errors.append(f"{p.name}: {im.size}")
                if im.mode != EXPECTED_MODE:
                    mode_errors.append(f"{p.name}: {im.mode}")
                arr = np.asarray(im)
                alpha = arr[..., 3]
                rgb = arr[..., :3]
                lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
                std_lum = float(np.std(lum))
                if std_lum < 1.0 or int(alpha.max()) == 0:
                    blank_errors.append(f"{p.name}: std_lum={std_lum:.2f}, max_alpha={int(alpha.max())}")
                arrays.append(arr)
                frame_details.append({
                    "frame_index": i,
                    "file": p.name,
                    "size_bytes": p.stat().st_size,
                    "format": im.format,
                    "size": list(im.size),
                    "mode": im.mode,
                    "alpha_min": int(alpha.min()),
                    "alpha_max": int(alpha.max()),
                    "opaque_pct": round(float(np.mean(alpha == 255) * 100.0), 2),
                    "lum_mean": round(float(np.mean(lum)), 2),
                    "lum_std": round(std_lum, 2),
                })
        except Exception as exc:
            corrupted.append(f"{p.name}: {exc}")

    # Continuité temporelle inter-frames (MAE RGBA entre images adjacentes)
    pair_maes = []
    continuity_anomalies = []
    for k in range(1, len(arrays)):
        mae = float(np.mean(np.abs(arrays[k].astype(np.float32) - arrays[k - 1].astype(np.float32))))
        pair_maes.append({"pair": f"f{expected_indices[k-1]:03d}->f{expected_indices[k]:03d}", "mae_rgba": round(mae, 3)})
    med_mae = statistics.median([x["mae_rgba"] for x in pair_maes]) if pair_maes else 0.0
    for item in pair_maes:
        if item["mae_rgba"] == 0.0:
            continuity_anomalies.append(f"{item['pair']}: duplicate frame (MAE=0)")
        elif med_mae > 0 and item["mae_rgba"] > 2.5 * med_mae:
            continuity_anomalies.append(f"{item['pair']}: spike MAE={item['mae_rgba']} > 2.5x median ({med_mae:.3f})")

    # Contrôle JSON de rendu
    render_json = json.loads(RENDER_METRICS_JSON.read_text(encoding="utf-8"))
    render_errors = list(render_json.get("errors", []))
    json_count_ok = (render_json.get("nb_frames") == EXPECTED_COUNT)

    all_passed = (
        len(found_files) == EXPECTED_COUNT
        and not missing_indices
        and not extra_indices
        and not naming_errors
        and not corrupted
        and not format_errors
        and not res_errors
        and not mode_errors
        and not blank_errors
        and not continuity_anomalies
        and not render_errors
        and json_count_ok
    )

    report = {
        "expected_count": EXPECTED_COUNT,
        "actual_count": len(found_files),
        "missing_indices": missing_indices,
        "extra_indices": extra_indices,
        "naming_errors": naming_errors,
        "corrupted": corrupted,
        "format_errors": format_errors,
        "res_errors": res_errors,
        "mode_errors": mode_errors,
        "blank_errors": blank_errors,
        "render_json_errors": render_errors,
        "render_json_count_ok": json_count_ok,
        "temporal_continuity": {
            "median_adjacent_mae_rgba": round(med_mae, 3),
            "min_adjacent_mae_rgba": min(x["mae_rgba"] for x in pair_maes) if pair_maes else None,
            "max_adjacent_mae_rgba": max(x["mae_rgba"] for x in pair_maes) if pair_maes else None,
            "pairs": pair_maes,
            "anomalies": continuity_anomalies,
        },
        "all_image_checks_passed": all_passed,
        "frames": frame_details,
    }
    return report, arrays


def export_video_and_board(qa_report: dict) -> dict:
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    BOARDS_DIR.mkdir(parents=True, exist_ok=True)
    bg = Image.new("RGBA", (1920, 1080), (234, 228, 220, 255))

    comp_imgs: dict[int, Image.Image] = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for fi in range(START_F, END_F + 1):
            p3d = Image.open(RENDERS_DIR / f"SHOT_04B_f{fi:03d}.png").convert("RGBA")
            svg_p = M12_1_SVG / f"SHOT_04B_2d_f{fi:03d}.png"
            if svg_p.exists():
                p2d = Image.open(svg_p).convert("RGBA")
                im = Image.alpha_composite(bg, p2d)
                im = Image.alpha_composite(im, p3d).convert("RGB")
            else:
                im = Image.alpha_composite(bg, p3d).convert("RGB")
            comp_imgs[fi] = im
            im.save(tmp_dir / f"comp_f{fi:03d}.png")

        mp4_path = VIDEOS_DIR / "SHOT_04B_Cycles_1080p_12f.mp4"
        t0 = time.perf_counter()
        subprocess.run(
            [
                "ffmpeg", "-y", "-framerate", "24", "-start_number", str(START_F),
                "-i", str(tmp_dir / "comp_f%03d.png"),
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                str(mp4_path),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        dt_vid = round(time.perf_counter() - t0, 3)

    v_probe = probe_video(mp4_path)
    if v_probe["nb_frames"] != EXPECTED_COUNT or v_probe["nb_read_frames"] != EXPECTED_COUNT:
        raise RuntimeError(f"FFprobe frame mismatch: {v_probe}")

    # Planche de continuité visuelle SHOT_04B_1080p_Continuity_Board.png (2200x1380)
    b = Image.new("RGB", (2200, 1380), COL_BG)
    dr = ImageDraw.Draw(b)
    ft = load_font(True, 28)
    fs = load_font(True, 14, mono=True)
    fm = load_font(False, 13, mono=True)

    render_json = json.loads(RENDER_METRICS_JSON.read_text(encoding="utf-8"))
    f_map = {f["frame_index"]: f for f in render_json["frames"]}

    dr.text((40, 22), "MISSION 12.2 — VALIDATION TECHNIQUE CONTINUE 1080p : SHOT_04B (f03..f14, 12 IMAGES)", font=ft, fill=COL_TEXT)
    dr.text((40, 60), "Cycles Metal (48 samples + OIDN + AgX) composité sur #EAE4DC + 2D 1080p | LookDev : NON CERTIFIÉ (validation humaine requise)", font=fm, fill=COL_WARN)

    # Haut : Vue référence f14 (880x495) + 2 zooms (tête nette avant-droite & bokeh arrière-gauche)
    h14 = comp_imgs[14]
    b.paste(h14.resize((880, 495), Image.Resampling.LANCZOS), (40, 114))
    dr.rectangle((40, 114, 919, 608), outline=COL_ACCENT, width=2)
    dr.text((40, 92), "RÉFÉRENCE 1080p COMPOSITÉE (f014 · Fin de rack focus sur écouteur avant)", font=fs, fill=COL_ACCENT)

    z_front = h14.crop((960, 165, 1440, 525)).resize((580, 495), Image.Resampling.LANCZOS)
    z_back = h14.crop((470, 165, 960, 525)).resize((580, 495), Image.Resampling.LANCZOS)
    b.paste(z_front, (950, 114))
    dr.rectangle((950, 114, 1529, 608), outline=(80, 84, 92), width=2)
    dr.text((950, 92), "ZOOM PLAN NET AVANT-DROIT (f014)", font=fs, fill=COL_TEXT)
    b.paste(z_back, (1560, 114))
    dr.rectangle((1560, 114, 2139, 608), outline=(80, 84, 92), width=2)
    dr.text((1560, 92), "ZOOM BOKEH ARRIÈRE & ONDES 2D (f014)", font=fs, fill=COL_TEXT)

    # Bas : grille 6x2 des 12 frames (336x189 chacune)
    tw, th = 336, 189
    for idx, fi in enumerate(range(START_F, END_F + 1)):
        col = idx % 6
        row = idx // 6
        px = 40 + col * 356
        py = 670 + row * 238
        b.paste(comp_imgs[fi].resize((tw, th), Image.Resampling.LANCZOS), (px, py))
        dr.rectangle((px, py, px + tw - 1, py + th - 1), outline=COL_ACCENT if fi in (3, 8, 14) else (76, 80, 88), width=2)
        rt = f_map[fi]["render_s"]
        sz = f_map[fi]["size_kb"]
        dr.text((px, py - 20), f"f{fi:03d} ({rt}s · {sz:.0f}Ko)", font=fs, fill=COL_ACCENT if fi == 14 else COL_TEXT)

    tc = qa_report["temporal_continuity"]
    dr.text(
        (40, 1170),
        (
            f"Statut QA automatisée : {'PASS' if qa_report['all_image_checks_passed'] else 'FAIL'} ({qa_report['actual_count']}/{qa_report['expected_count']} RGBA 1920x1080, 0 erreur) | "
            f"Continuité MAE RGBA : médiane={tc['median_adjacent_mae_rgba']} (min={tc['min_adjacent_mae_rgba']}, max={tc['max_adjacent_mae_rgba']})\n"
            f"Temps 1080p SHOT_04B : total={render_json['total_render_s']}s | moy={render_json['avg_frame_s']}s/f | médiane={render_json['median_frame_s']}s | "
            f"min={render_json['min_frame_s']}s | max={render_json['max_frame_s']}s | RSS max={render_json['overall_peak_rss_mb']} Mo\n"
            f"Vidéo ffprobe : {v_probe['file']} · {v_probe['width']}x{v_probe['height']} · {v_probe['nb_frames']} frames · {v_probe['duration_s']}s · {v_probe['video_codec']}/{v_probe['pix_fmt']}"
        ),
        font=fm, fill=COL_TEXT,
    )
    board_path = BOARDS_DIR / "SHOT_04B_1080p_Continuity_Board.png"
    b.save(board_path)

    return {
        "video_export_s": dt_vid,
        "video_ffprobe": v_probe,
        "board_file": str(board_path),
    }


def main():
    qa_report, _ = run_qa_checks()
    export_info = export_video_and_board(qa_report)
    qa_report["export_verification"] = export_info
    METRICS_JSON.write_text(json.dumps(qa_report, indent=2), encoding="utf-8")
    print(json.dumps({
        "all_image_checks_passed": qa_report["all_image_checks_passed"],
        "actual_count": qa_report["actual_count"],
        "temporal_continuity": qa_report["temporal_continuity"],
        "video_ffprobe": export_info["video_ffprobe"],
    }, indent=2))
    if not qa_report["all_image_checks_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
