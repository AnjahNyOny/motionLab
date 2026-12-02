#!/usr/bin/env python3
"""
Mission 12.1 — Compositing 1080p, métriques 720p vs 1080p, 4 vidéos MP4 et 4 planches finales.

Exécution dans le sandbox standard :
  python3 "Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev/Scripts/03_build_comparisons_and_lookdev.py"
"""

from __future__ import annotations

import json
import math
import re
import resource
import subprocess
import tempfile
import time
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

LAB_ROOT = Path("/Users/mac/Projects/motion_design/Motion Design Lab")
M12_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot"
M12_1_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_1_Resolution_and_LookDev"

RENDERS_1080 = M12_1_DIR / "Renders/Cycles_1080p"
COMP_1080 = M12_1_DIR / "Renders/Cycles_1080p_Comp"
SVG_1080 = M12_1_DIR / "SVG_2D_1080p"
VIDEOS_DIR = M12_1_DIR / "Videos"
BOARDS_DIR = M12_1_DIR / "Boards"
METRICS_DIR = M12_1_DIR / "Metrics"

COL_BG = (22, 24, 28)
COL_ACCENT = (201, 138, 84)
COL_TEXT = (238, 234, 228)
COL_MUTED = (182, 178, 172)
COL_WARN = (232, 168, 92)


def rss_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0), 2)


def load_font(weights: list[str], size: int, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    cands = []
    if mono:
        cands += ["/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Courier.ttc"]
    for w in weights:
        if w == "Bold":
            cands += ["/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Helvetica.ttc"]
        else:
            cands += ["/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Helvetica.ttc"]
    for p in cands:
        if Path(p).exists():
            try:
                idx = 1 if ("Bold" in weights and p.endswith(".ttc")) else 0
                return ImageFont.truetype(p, size=size, index=idx)
            except Exception:
                try:
                    return ImageFont.truetype(p, size=size)
                except Exception:
                    pass
    return ImageFont.load_default()


def probe_video(path: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        text=True,
    )
    j = json.loads(out)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), {})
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
        "pix_fmt": v.get("pix_fmt"),
        "audio_codec": a.get("codec_name") if a else None,
        "sample_rate": int(a.get("sample_rate", 0)) if a else None,
        "channels": int(a.get("channels", 0)) if a else None,
    }


def laplacian_variance(arr: np.ndarray) -> float:
    g = arr.astype(np.float64)
    if g.ndim == 3:
        g = 0.299 * g[..., 0] + 0.587 * g[..., 1] + 0.114 * g[..., 2]
    lap = -4.0 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
    return float(np.var(lap))


def compare_images(img_720_up: Image.Image, img_1080: Image.Image, crop_box: tuple[int, int, int, int]) -> dict:
    a = np.asarray(img_720_up.convert("RGB"), dtype=np.float64)
    b = np.asarray(img_1080.convert("RGB"), dtype=np.float64)
    diff = a - b
    mae = float(np.mean(np.abs(diff)))
    mse = float(np.mean(diff ** 2))
    psnr = 20.0 * math.log10(255.0 / math.sqrt(mse)) if mse > 0 else 99.0

    ca = np.asarray(img_720_up.crop(crop_box).convert("RGB"))
    cb = np.asarray(img_1080.crop(crop_box).convert("RGB"))
    lap_720 = laplacian_variance(ca)
    lap_1080 = laplacian_variance(cb)
    return {
        "mae_rgb_0_255": round(mae, 3),
        "psnr_db": round(psnr, 2),
        "crop_box": list(crop_box),
        "laplacian_var_720_upscaled": round(lap_720, 2),
        "laplacian_var_1080_native": round(lap_1080, 2),
        "detail_ratio_1080_vs_720up": round(lap_1080 / lap_720, 3) if lap_720 > 0 else None,
    }


def build_provisional_audio(raw_wav: Path, norm_wav: Path, dur_s: float = 1.50) -> dict:
    """
    Direction sonore provisoire (§5) : ambient électronique minimaliste chaleureuse
    + 2 transitoires synchronisés aux coupes f06 (0.25s) et f24 (1.00s), -14 LUFS.
    """
    sr = 48000
    n = int(round(sr * dur_s))
    t = np.linspace(0.0, dur_s, n, endpoint=False)
    low = 0.18 * np.sin(2 * np.pi * 73.42 * t) + 0.12 * np.sin(2 * np.pi * 110.0 * t)
    warm_env = np.clip((t - 0.22) / 0.16, 0.0, 1.0)
    warm = (
        0.13 * np.sin(2 * np.pi * 220.0 * t)
        + 0.10 * np.sin(2 * np.pi * 293.66 * t)
        + 0.08 * np.sin(2 * np.pi * 369.99 * t)
    ) * warm_env
    master_env = np.clip(t / 0.08, 0.0, 1.0) * np.clip((dur_s - t) / 0.20, 0.0, 1.0)
    left = (low + warm) * master_env
    right = (low + warm * 1.04) * master_env

    def add_transient(t0: float, f_start: float, f_end: float, decay: float, amp: float):
        i0 = int(round(t0 * sr))
        dt = np.arange(min(n - i0, int(0.28 * sr))) / float(sr)
        inst_f = f_end + (f_start - f_end) * np.exp(-dt * 42.0)
        pulse = amp * np.sin(2 * np.pi * np.cumsum(inst_f) / float(sr)) * np.exp(-dt * decay)
        left[i0:i0 + len(pulse)] += pulse
        right[i0:i0 + len(pulse)] += pulse

    add_transient(6.0 / 24.0, 480.0, 95.0, 18.0, 0.34)
    add_transient(24.0 / 24.0, 560.0, 110.0, 16.0, 0.36)

    pcm = (np.clip(np.stack([left, right], axis=1), -0.92, 0.92) * 32767.0).astype(np.int16)
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw_wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=7", "-ar", "48000", str(norm_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    meas = subprocess.run(
        ["ffmpeg", "-i", str(norm_wav), "-af", "ebur128=peak=true", "-f", "null", "-"],
        check=True, capture_output=True, text=True,
    )
    m_int = re.findall(r"I:\s*([-0-9.]+)\s*LUFS", meas.stderr)
    m_tp = re.findall(r"Peak:\s*([-0-9.]+)\s*dBFS", meas.stderr)
    return {
        "status": "PROVISOIRE (non figé avant montage 13 s)",
        "target_lufs": -14.0,
        "measured_post_lufs": float(m_int[-1]) if m_int else None,
        "measured_post_peak_dbfs": float(m_tp[-1]) if m_tp else None,
    }


def compose_shot05_1080p_frames():
    """Compose les 12 frames 1080p SHOT_05 (#EAE4DC -> 2D -> 3D Shadow Catcher -> Mask) via PIL exact."""
    out_dir = COMP_1080 / "SHOT_05"
    out_dir.mkdir(parents=True, exist_ok=True)
    bg = Image.new("RGBA", (1920, 1080), (234, 228, 220, 255))
    t0 = time.perf_counter()
    for fi in range(6, 18):
        p2d = Image.open(SVG_1080 / f"SHOT_05/SHOT_05_2d_f{fi:03d}.png").convert("RGBA")
        p3d = Image.open(RENDERS_1080 / f"SHOT_05/SHOT_05_f{fi:03d}.png").convert("RGBA")
        pmk = Image.open(SVG_1080 / f"SHOT_05/SHOT_05_mask_f{fi:03d}.png").convert("RGBA")
        comp = Image.alpha_composite(bg, p2d)
        comp = Image.alpha_composite(comp, p3d)
        comp = Image.alpha_composite(comp, pmk)
        comp.convert("RGB").save(out_dir / f"SHOT_05_comp_f{fi:03d}.png")
    return round(time.perf_counter() - t0, 3)


def make_split_frames_and_video(tmp_dir: Path, norm_wav: Path, mp4_out: Path) -> dict:
    """
    Construit 18 frames 1920x1080 comparant côte-à-côte le MÊME sujet :
      Haut (940x529 chacun) : vue complète 720p upscalée à gauche vs 1080p natif à droite
      Bas  (940x430 chacun) : zoom 1:1 (pixel natif 1080p) sur la zone critique du même plan.
    """
    split_dir = tmp_dir / "split_frames"
    split_dir.mkdir(parents=True, exist_ok=True)
    f_lbl = load_font(["Bold"], 22, mono=True)
    f_sub = load_font(["Regular"], 16, mono=True)

    # 720p SHOT_05 composité depuis Mission 12 pour comparaison équitable
    m12_bg720 = Image.new("RGBA", (1280, 720), (234, 228, 220, 255))

    frames_list: list[tuple[str, int, Image.Image, Image.Image, tuple[int, int, int, int]]] = []
    for fi in range(6, 12):
        im720 = Image.open(M12_DIR / f"Renders/Master_Cycles_720p/SHOT_02/SHOT_02_f{fi:03d}.png").convert("RGB")
        im720_up = im720.resize((1920, 1080), Image.Resampling.LANCZOS)
        im1080 = Image.open(RENDERS_1080 / f"SHOT_02/SHOT_02_f{fi:03d}.png").convert("RGB")
        frames_list.append(("SHOT_02", fi, im720_up, im1080, (490, 170, 1430, 600)))

    for fi in range(6, 18):
        p2d = Image.open(M12_DIR / f"SVG_2D/SHOT_05/SHOT_05_2d_f{fi:03d}.png").convert("RGBA")
        p3d = Image.open(M12_DIR / f"Renders/Master_Cycles_720p/SHOT_05/SHOT_05_f{fi:03d}.png").convert("RGBA")
        pmk = Image.open(M12_DIR / f"SVG_2D/SHOT_05/SHOT_05_mask_f{fi:03d}.png").convert("RGBA")
        c720 = Image.alpha_composite(m12_bg720, p2d)
        c720 = Image.alpha_composite(c720, p3d)
        c720 = Image.alpha_composite(c720, pmk).convert("RGB")
        im720_up = c720.resize((1920, 1080), Image.Resampling.LANCZOS)
        im1080 = Image.open(COMP_1080 / f"SHOT_05/SHOT_05_comp_f{fi:03d}.png").convert("RGB")
        frames_list.append(("SHOT_05", fi, im720_up, im1080, (240, 220, 1180, 650)))

    for idx, (sh, fi, im720_up, im1080, cbox) in enumerate(frames_list):
        canvas = Image.new("RGB", (1920, 1080), COL_BG)
        dr = ImageDraw.Draw(canvas)
        dr.text((20, 14), f"COMPARATIF 720p (UPSCALÉ LANCZOS) vs 1080p NATIF — {sh} f{fi:03d}", font=f_lbl, fill=COL_ACCENT)
        dr.text((20, 44), "Gauche : Cycles 720p (36 spp) agrandi 1080p   |   Droite : Cycles 1080p natif (48 spp)   |   Bas : Crop 1:1 (940x430)", font=f_sub, fill=COL_MUTED)

        # Haut : vues complètes 940x529
        canvas.paste(im720_up.resize((940, 529), Image.Resampling.LANCZOS), (16, 74))
        canvas.paste(im1080.resize((940, 529), Image.Resampling.LANCZOS), (964, 74))
        dr.rectangle((16, 74, 955, 602), outline=(80, 84, 92))
        dr.rectangle((964, 74, 1903, 602), outline=COL_ACCENT)

        # Bas : crops 1:1 exacts 940x430
        canvas.paste(im720_up.crop(cbox), (16, 622))
        canvas.paste(im1080.crop(cbox), (964, 622))
        dr.rectangle((16, 622, 955, 1051), outline=(80, 84, 92))
        dr.rectangle((964, 622, 1903, 1051), outline=COL_ACCENT)
        dr.line((960, 74, 960, 1052), fill=COL_ACCENT, width=3)
        canvas.save(split_dir / f"split_{idx:03d}.png")

    t0 = time.perf_counter()
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-framerate", "24", "-i", str(split_dir / "split_%03d.png"),
            "-i", str(norm_wav),
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest",
            str(mp4_out),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    dt = round(time.perf_counter() - t0, 3)
    info = probe_video(mp4_out)
    if info["nb_frames"] != 18:
        raise RuntimeError(f"Expected 18 frames for {mp4_out.name}, got {info['nb_frames']}")
    return {"export_s": dt, "ffprobe": info}


def build_exports_and_metrics() -> dict:
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    comp_dt = compose_shot05_1080p_frames()

    # Métriques 720p upscalé vs 1080p natif sur f09 (SHOT_02) et f14 (SHOT_05)
    im02_720_up = Image.open(M12_DIR / "Renders/Master_Cycles_720p/SHOT_02/SHOT_02_f009.png").convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS)
    im02_1080 = Image.open(RENDERS_1080 / "SHOT_02/SHOT_02_f009.png").convert("RGB")
    cmp_02 = compare_images(im02_720_up, im02_1080, (760, 180, 1220, 620))

    bg720 = Image.new("RGBA", (1280, 720), (234, 228, 220, 255))
    c05_720 = Image.alpha_composite(
        bg720, Image.open(M12_DIR / "SVG_2D/SHOT_05/SHOT_05_2d_f014.png").convert("RGBA")
    )
    c05_720 = Image.alpha_composite(
        c05_720, Image.open(M12_DIR / "Renders/Master_Cycles_720p/SHOT_05/SHOT_05_f014.png").convert("RGBA")
    ).convert("RGB")
    im05_720_up = c05_720.resize((1920, 1080), Image.Resampling.LANCZOS)
    im05_1080 = Image.open(COMP_1080 / "SHOT_05/SHOT_05_comp_f014.png").convert("RGB")
    cmp_05_prod = compare_images(im05_720_up, im05_1080, (220, 130, 880, 960))
    cmp_05_typo = compare_images(im05_720_up, im05_1080, (920, 400, 1820, 680))

    exports = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        raw_wav = tmp_dir / "raw.wav"
        norm_wav = tmp_dir / "norm.wav"
        audio_info = build_provisional_audio(raw_wav, norm_wav, dur_s=1.50)

        # 1) SHOT_02 6f 1080p
        mp4_02 = VIDEOS_DIR / "SHOT_02_Cycles_1080p_6f.mp4"
        t0 = time.perf_counter()
        subprocess.run(
            [
                "ffmpeg", "-y", "-framerate", "24", "-start_number", "6",
                "-i", str(RENDERS_1080 / "SHOT_02/SHOT_02_f%03d.png"),
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                str(mp4_02),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        exports[mp4_02.stem] = {"export_s": round(time.perf_counter() - t0, 3), "ffprobe": probe_video(mp4_02)}
        if exports[mp4_02.stem]["ffprobe"]["nb_frames"] != 6:
            raise RuntimeError("SHOT_02 MP4 nb_frames != 6")

        # 2) SHOT_05 12f 1080p
        mp4_05 = VIDEOS_DIR / "SHOT_05_Cycles_1080p_12f.mp4"
        t1 = time.perf_counter()
        subprocess.run(
            [
                "ffmpeg", "-y", "-framerate", "24", "-start_number", "6",
                "-i", str(COMP_1080 / "SHOT_05/SHOT_05_comp_f%03d.png"),
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                str(mp4_05),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        exports[mp4_05.stem] = {"export_s": round(time.perf_counter() - t1, 3), "ffprobe": probe_video(mp4_05)}
        if exports[mp4_05.stem]["ffprobe"]["nb_frames"] != 12:
            raise RuntimeError("SHOT_05 MP4 nb_frames != 12")

        # 3) Split-screen 720p vs 1080p (18f)
        mp4_split = VIDEOS_DIR / "Comparison_720p_vs_1080p_SplitScreen_1080p.mp4"
        exports[mp4_split.stem] = make_split_frames_and_video(tmp_dir, norm_wav, mp4_split)

        # 4) Extrait animé LookDev final 1080p (36f : SHOT_02 6f + SHOT_04B 18f + SHOT_05 12f)
        mp4_rev = VIDEOS_DIR / "LookDev_Final_Review_Animated_1080p.mp4"
        t2 = time.perf_counter()
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-framerate", "24", "-start_number", "6", "-i", str(RENDERS_1080 / "SHOT_02/SHOT_02_f%03d.png"),
                "-framerate", "24", "-i", str(M12_DIR / "Renders/Master_Cycles_720p/SHOT_04B/SHOT_04B_f%03d.png"),
                "-framerate", "24", "-i", str(SVG_1080 / "SHOT_04B/SHOT_04B_2d_f%03d.png"),
                "-framerate", "24", "-start_number", "6", "-i", str(COMP_1080 / "SHOT_05/SHOT_05_comp_f%03d.png"),
                "-f", "lavfi", "-i", "color=c=0xEAE4DC:s=1920x1080:r=24:d=0.75",
                "-i", str(norm_wav),
                "-filter_complex",
                (
                    "[0:v]setsar=1[v02];"
                    "[1:v]scale=1920:1080:flags=lanczos,format=rgba[s04_3d];"
                    "[4:v][2:v]overlay=0:0:format=auto[b04];"
                    "[b04][s04_3d]overlay=0:0:format=auto,setsar=1[v04];"
                    "[3:v]setsar=1[v05];"
                    "[v02][v04][v05]concat=n=3:v=1:a=0[vout]"
                ),
                "-map", "[vout]", "-map", "5:a",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest",
                str(mp4_rev),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        exports[mp4_rev.stem] = {"export_s": round(time.perf_counter() - t2, 3), "ffprobe": probe_video(mp4_rev)}
        if exports[mp4_rev.stem]["ffprobe"]["nb_frames"] != 36:
            raise RuntimeError(f"LookDev Review MP4 nb_frames != 36 (got {exports[mp4_rev.stem]['ffprobe']['nb_frames']})")

    return {
        "shot05_comp_12f_s": comp_dt,
        "comparison_720p_up_vs_1080p": {
            "SHOT_02_f09": cmp_02,
            "SHOT_05_f14_product_shadow": cmp_05_prod,
            "SHOT_05_f14_typo_wave": cmp_05_typo,
        },
        "audio": audio_info,
        "exports": exports,
        "peak_rss_mb": rss_mb(),
    }


def paste_panel(board: Image.Image, draw: ImageDraw.ImageDraw, img: Image.Image, box: tuple[int, int, int, int], label: str, font, outline=(74, 78, 86), label_color=COL_TEXT):
    x0, y0, w, h = box
    draw.text((x0, y0 - 24), label, font=font, fill=label_color)
    board.paste(img.resize((w, h), Image.Resampling.LANCZOS), (x0, y0))
    draw.rectangle((x0, y0, x0 + w - 1, y0 + h - 1), outline=outline, width=2)


def build_boards(exp_metrics: dict):
    BOARDS_DIR.mkdir(parents=True, exist_ok=True)
    f_t = load_font(["Bold"], 30)
    f_s = load_font(["Bold"], 15, mono=True)
    f_m = load_font(["Regular"], 13, mono=True)

    m02 = json.loads((METRICS_DIR / "test_1080p_SHOT_02_6f.json").read_text(encoding="utf-8"))
    m05 = json.loads((METRICS_DIR / "test_1080p_SHOT_05_12f.json").read_text(encoding="utf-8"))

    # -----------------------------------------------------------------------
    # 1) Comparison_720p_vs_1080p_Board.png (2200x1360)
    # -----------------------------------------------------------------------
    b_cmp = Image.new("RGB", (2200, 1360), COL_BG)
    dc = ImageDraw.Draw(b_cmp)
    dc.text((40, 24), "MISSION 12.1 — COMPARATIF RÉSOLUTION : CYCLES 720p (UPSCALÉ LANCZOS) vs CYCLES 1080p NATIF", font=f_t, fill=COL_TEXT)
    dc.text((40, 64), "SHOT_02 f09 (grain titane, double facette) & SHOT_05 f14 (Negative Fill, Shadow Catcher, onde cuivre & typo) — Validation humaine requise", font=f_m, fill=COL_ACCENT)

    im02_720 = Image.open(M12_DIR / "Renders/Master_Cycles_720p/SHOT_02/SHOT_02_f009.png").convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS)
    im02_1080 = Image.open(RENDERS_1080 / "SHOT_02/SHOT_02_f009.png").convert("RGB")
    bg720 = Image.new("RGBA", (1280, 720), (234, 228, 220, 255))
    im05_720 = Image.alpha_composite(
        Image.alpha_composite(bg720, Image.open(M12_DIR / "SVG_2D/SHOT_05/SHOT_05_2d_f014.png").convert("RGBA")),
        Image.open(M12_DIR / "Renders/Master_Cycles_720p/SHOT_05/SHOT_05_f014.png").convert("RGBA"),
    ).convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS)
    im05_1080 = Image.open(COMP_1080 / "SHOT_05/SHOT_05_comp_f014.png").convert("RGB")

    # Ligne du haut : Vues pleines (4 vignettes)
    for idx, (lbl, im, ol) in enumerate([
        ("SHOT_02 · 720p upscalé", im02_720, (74, 78, 86)),
        ("SHOT_02 · 1080p natif", im02_1080, COL_ACCENT),
        ("SHOT_05 · 720p upscalé", im05_720, (74, 78, 86)),
        ("SHOT_05 · 1080p natif", im05_1080, COL_ACCENT),
    ]):
        paste_panel(b_cmp, dc, im, (40 + idx * 535, 132, 515, 290), lbl, f_s, outline=ol, label_color=ol if ol == COL_ACCENT else COL_TEXT)

    # Ligne du milieu : Crops 3x micro-détail SHOT_02 (tête satinée + arête) & SHOT_05 (tête + onde + ombre)
    c02_box = (810, 190, 1130, 450)   # 320x260
    c05_box = (420, 220, 820, 545)    # 400x325
    c05_txt = (960, 455, 1600, 680)   # 640x225
    crops = [
        ("ZOOM TITANIUM 720p (upscalé)", im02_720.crop(c02_box).resize((515, 418), Image.Resampling.NEAREST), (74, 78, 86)),
        ("ZOOM TITANIUM 1080p (natif)", im02_1080.crop(c02_box).resize((515, 418), Image.Resampling.NEAREST), COL_ACCENT),
        ("ZOOM ONDE+PRODUIT 720p", im05_720.crop(c05_box).resize((515, 418), Image.Resampling.NEAREST), (74, 78, 86)),
        ("ZOOM ONDE+PRODUIT 1080p", im05_1080.crop(c05_box).resize((515, 418), Image.Resampling.NEAREST), COL_ACCENT),
    ]
    for idx, (lbl, zim, ol) in enumerate(crops):
        paste_panel(b_cmp, dc, zim, (40 + idx * 535, 470, 515, 418), lbl, f_s, outline=ol, label_color=ol if ol == COL_ACCENT else COL_TEXT)

    # Ligne du bas : Zoom typo NOVA ONE. & ombre de contact bas de tige SHOT_05 + tableau métriques
    c05_foot = (500, 760, 980, 1020)
    paste_panel(b_cmp, dc, im05_720.crop(c05_txt).resize((515, 250), Image.Resampling.NEAREST), (40, 940, 515, 250), "TYPO NOVA ONE. 720p (upscalé)", f_s)
    paste_panel(b_cmp, dc, im05_1080.crop(c05_txt).resize((515, 250), Image.Resampling.NEAREST), (575, 940, 515, 250), "TYPO NOVA ONE. 1080p (natif)", f_s, outline=COL_ACCENT, label_color=COL_ACCENT)
    paste_panel(b_cmp, dc, im05_720.crop(c05_foot).resize((515, 250), Image.Resampling.NEAREST), (1110, 940, 515, 250), "OMBRE CONTACT 720p (upscalé)", f_s)
    paste_panel(b_cmp, dc, im05_1080.crop(c05_foot).resize((515, 250), Image.Resampling.NEAREST), (1645, 940, 515, 250), "OMBRE CONTACT 1080p (natif)", f_s, outline=COL_ACCENT, label_color=COL_ACCENT)

    c_info = exp_metrics["comparison_720p_up_vs_1080p"]
    dc.text(
        (40, 1234),
        (
            f"Mesures continues 1080p (48 spp) : SHOT_02 = {m02['avg_frame_s']}s/f ({m02['total_render_s']}s / 6f, RSS {m02['overall_peak_rss_mb']} Mo) | "
            f"SHOT_05 = {m05['avg_frame_s']}s/f ({m05['total_render_s']}s / 12f, RSS {m05['overall_peak_rss_mb']} Mo)\n"
            f"Écarts objectifs 1080p vs 720p upscalé : SHOT_02 PSNR={c_info['SHOT_02_f09']['psnr_db']} dB (ratio Laplacien={c_info['SHOT_02_f09']['detail_ratio_1080_vs_720up']}) | "
            f"SHOT_05 produit PSNR={c_info['SHOT_05_f14_product_shadow']['psnr_db']} dB (ratio={c_info['SHOT_05_f14_product_shadow']['detail_ratio_1080_vs_720up']}) | "
            f"typo/onde ratio={c_info['SHOT_05_f14_typo_wave']['detail_ratio_1080_vs_720up']}"
        ),
        font=f_m, fill=COL_TEXT,
    )
    b_cmp.save(BOARDS_DIR / "Comparison_720p_vs_1080p_Board.png")

    # -----------------------------------------------------------------------
    # 2) LookDev_Final_SHOT_02_Board.png (2200x1280)
    # -----------------------------------------------------------------------
    b02 = Image.new("RGB", (2200, 1280), COL_BG)
    d02 = ImageDraw.Draw(b02)
    d02.text((40, 24), "LOOKDEV FINAL — SHOT_02 : TITANE SATINÉ, DOUBLE FACET v006 B & LIGHT SWEEP (CYCLES 1080p)", font=f_t, fill=COL_TEXT)
    d02.text((40, 64), "STATUT : NON CERTIFIÉ — Validation artistique humaine requise | 48 samples + OIDN + AgX Medium High Contrast | Lot continu f06..f11", font=f_m, fill=COL_WARN)

    h02 = Image.open(RENDERS_1080 / "SHOT_02/SHOT_02_f009.png").convert("RGB")
    paste_panel(b02, d02, h02, (40, 130, 1280, 720), "VUE MASTER 1080p (f09 · Light Sweep & séparation sur #16181C)", f_s, outline=COL_ACCENT, label_color=COL_ACCENT)
    paste_panel(b02, d02, h02.crop((800, 175, 1180, 475)), (1355, 130, 805, 345), "ZOOM TITANIUM SATINÉ & MICRO-GRAIN (1:1 -> 2x)", f_s)
    paste_panel(b02, d02, h02.crop((780, 410, 1180, 790)), (1355, 515, 805, 335), "ZOOM DOUBLE FACET v006 B, REFLETS & SILICONE", f_s)

    for idx, fi in enumerate(range(6, 12)):
        im = Image.open(RENDERS_1080 / f"SHOT_02/SHOT_02_f{fi:03d}.png").convert("RGB")
        ft = next(x["render_s"] for x in m02["frames"] if x["frame_index"] == fi)
        paste_panel(b02, d02, im, (40 + idx * 356, 910, 340, 191), f"f{fi:03d} ({ft}s)", f_s, outline=COL_ACCENT if fi == 9 else (74, 78, 86))

    d02.text((40, 1140), f"Total 6f continu 1080p : {m02['total_render_s']} s | Moyenne : {m02['avg_frame_s']} s/f (suivantes : {m02['subsequent_avg_s']} s/f) | Pic RSS : {m02['overall_peak_rss_mb']} Mo | Erreurs : {len(m02['errors'])}", font=f_m, fill=COL_TEXT)
    b02.save(BOARDS_DIR / "LookDev_Final_SHOT_02_Board.png")

    # -----------------------------------------------------------------------
    # 3) LookDev_Final_SHOT_04B_Board.png (2200x1280)
    # -----------------------------------------------------------------------
    b04 = Image.new("RGB", (2200, 1280), COL_BG)
    d04 = ImageDraw.Draw(b04)
    d04.text((40, 24), "LOOKDEV FINAL — SHOT_04B : DUO v006 B, DoF f/2.8, RACK FOCUS & ONDES 2D (CYCLES)", font=f_t, fill=COL_TEXT)
    d04.text((40, 64), "STATUT : NON CERTIFIÉ — Validation artistique humaine requise | Hero 1080p f14 (M12) + progression rack focus 720p compositée 2D 1080p", font=f_m, fill=COL_WARN)

    bg1080 = Image.new("RGBA", (1920, 1080), (234, 228, 220, 255))
    h04_3d = Image.open(M12_DIR / "Renders/Hero_Cycles_1080p/SHOT_04B_hero_1080p.png").convert("RGBA")
    h04_2d = Image.open(SVG_1080 / "SHOT_04B/SHOT_04B_2d_f014.png").convert("RGBA")
    h04 = Image.alpha_composite(Image.alpha_composite(bg1080, h04_2d), h04_3d).convert("RGB")

    paste_panel(b04, d04, h04, (40, 130, 1280, 720), "HERO 1080p COMPOSITÉ 2D (f14 · Duo v006 B sur #EAE4DC)", f_s, outline=COL_ACCENT, label_color=COL_ACCENT)
    paste_panel(b04, d04, h04.crop((960, 160, 1440, 560)), (1355, 130, 805, 345), "ZOOM PLAN NET AVANT-DROIT (tête + embout silicone)", f_s)
    paste_panel(b04, d04, h04.crop((470, 160, 960, 560)), (1355, 515, 805, 335), "ZOOM BOKEH ARRIÈRE-GAUCHE & ONDES 2D VECTORIELLES", f_s)

    for idx, (fi, note) in enumerate([(0, "Focus arrière"), (6, "Transition"), (12, "Bascule avant"), (17, "Tenu avant")]):
        p3 = Image.open(M12_DIR / f"Renders/Master_Cycles_720p/SHOT_04B/SHOT_04B_f{fi:03d}.png").convert("RGBA").resize((1920, 1080), Image.Resampling.LANCZOS)
        p2 = Image.open(SVG_1080 / f"SHOT_04B/SHOT_04B_2d_f{fi:03d}.png").convert("RGBA")
        im_s = Image.alpha_composite(Image.alpha_composite(bg1080, p2), p3).convert("RGB")
        paste_panel(b04, d04, im_s, (40 + idx * 535, 910, 515, 290), f"f{fi:03d} — {note}", f_s, outline=COL_ACCENT if fi in (0, 17) else (74, 78, 86))

    b04.save(BOARDS_DIR / "LookDev_Final_SHOT_04B_Board.png")

    # -----------------------------------------------------------------------
    # 4) LookDev_Final_SHOT_05_Board.png (2200x1280)
    # -----------------------------------------------------------------------
    b05 = Image.new("RGB", (2200, 1280), COL_BG)
    d05 = ImageDraw.Draw(b05)
    d05.text((40, 24), "LOOKDEV FINAL — SHOT_05 : #EAE4DC, NEGATIVE FILL, SHADOW CATCHER, ONDE CUIVRE & NOVA ONE.", font=f_t, fill=COL_TEXT)
    d05.text((40, 64), "STATUT : NON CERTIFIÉ — Validation artistique humaine requise | 12f continus 1080p f06..f17 (48 samples + OIDN, sans sous-titre)", font=f_m, fill=COL_WARN)

    h05 = Image.open(COMP_1080 / "SHOT_05/SHOT_05_comp_f014.png").convert("RGB")
    paste_panel(b05, d05, h05, (40, 130, 1280, 720), "VUE MASTER 1080p COMPOSITÉE (f14 · Sol #EAE4DC + Negative Fill + Shadow Catcher + SVG)", f_s, outline=COL_ACCENT, label_color=COL_ACCENT)
    paste_panel(b05, d05, h05.crop((260, 130, 840, 640)), (1355, 130, 805, 345), "ZOOM NEGATIVE FILL & ALIGNEMENT ONDE CUIVRE", f_s)
    paste_panel(b05, d05, h05.crop((480, 440, 1780, 1020)), (1355, 515, 805, 335), "ZOOM SHADOW CATCHER AU SOL & TYPO NOVA ONE.", f_s)

    for idx, fi in enumerate([6, 8, 11, 14, 17]):
        im = Image.open(COMP_1080 / f"SHOT_05/SHOT_05_comp_f{fi:03d}.png").convert("RGB")
        ft = next(x["render_s"] for x in m05["frames"] if x["frame_index"] == fi)
        lbl = f"f{fi:03d} ({ft}s)" + (" · fin wipe" if fi == 6 else (" · packshot" if fi == 17 else ""))
        paste_panel(b05, d05, im, (40 + idx * 428, 910, 412, 232), lbl, f_s, outline=COL_ACCENT if fi == 14 else (74, 78, 86))

    d05.text((40, 1185), f"Total 12f continu 1080p : {m05['total_render_s']} s | Moyenne : {m05['avg_frame_s']} s/f (min {m05['min_frame_s']}s / max {m05['max_frame_s']}s) | Pic RSS : {m05['overall_peak_rss_mb']} Mo | Erreurs : {len(m05['errors'])}", font=f_m, fill=COL_TEXT)
    b05.save(BOARDS_DIR / "LookDev_Final_SHOT_05_Board.png")


def main():
    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    m_exp = build_exports_and_metrics()
    (METRICS_DIR / "comparison_and_exports_metrics.json").write_text(json.dumps(m_exp, indent=2), encoding="utf-8")
    build_boards(m_exp)
    print(json.dumps(m_exp, indent=2))


if __name__ == "__main__":
    main()
