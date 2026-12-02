#!/usr/bin/env python3
"""
Mission 11 — Benchmarks 4 & 5 : Compositing (3D RGBA + 2D Alpha) & Montage/Audio/Export FFmpeg

Prérequis :
  - BM1 & BM2 terminés (rendus Blender Cycles Metal & EEVEE Next dans Outputs/BM1_Blender_Anim & BM2_Blender_LookDev)
  - BM3 terminé (calques 2D Alpha dans Outputs/BM3_2D_Motion)

Compare :
  - BM4 : FFmpeg filter_complex overlay + noise dithering vs Python NumPy/Pillow RGBA compositing
  - BM5 : Montage réel 2.00 s (48 frames @ 24 fps, 960x540) avec Match Cut à f24 + audio 48 kHz loudnorm (-14 LUFS) :
          libx264 vs h264_videotoolbox

Génère aussi les 3 planches visuelles QA :
  - Outputs/Visual_Boards/BM1_BM2_3D_Cycles_vs_EEVEE_Board.png
  - Outputs/Visual_Boards/BM3_BM4_2D_and_Compositing_Board.png
  - Outputs/Visual_Boards/BM5_Video_QA_Contact_Sheet.png
"""

from __future__ import annotations

import json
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
BENCH_DIR = LAB_ROOT / "Projects/NOVA_ONE/Tests/Mission_11_Benchmarks"
OUT_BM1 = BENCH_DIR / "Outputs/BM1_Blender_Anim"
OUT_BM2 = BENCH_DIR / "Outputs/BM2_Blender_LookDev"
OUT_BM3 = BENCH_DIR / "Outputs/BM3_2D_Motion"
OUT_BM4 = BENCH_DIR / "Outputs/BM4_Compositing"
OUT_BM5 = BENCH_DIR / "Outputs/BM5_FFmpeg_Export"
OUT_BOARDS = BENCH_DIR / "Outputs/Visual_Boards"

METRICS_BM12 = BENCH_DIR / "Metrics/bm1_2_blender_metrics.json"
METRICS_BM3 = BENCH_DIR / "Metrics/bm3_2d_metrics.json"
METRICS_OUT = BENCH_DIR / "Metrics/bm4_5_compositing_ffmpeg_metrics.json"

COL_LIGHT = (234, 228, 220)   # #EAE4DC
COL_DARK = (22, 24, 28)       # #16181C
COL_ACCENT = (201, 138, 84)   # #C98A54


def rss_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0), 2)


def load_font(style_kw: list[str], size: int, mono: bool = False) -> ImageFont.FreeTypeFont:
    p = Path("/System/Library/Fonts/SFNSMono.ttf" if mono else "/System/Library/Fonts/HelveticaNeue.ttc")
    if p.exists():
        max_idx = 24 if p.suffix == ".ttc" else 1
        for idx in range(max_idx):
            try:
                f = ImageFont.truetype(str(p), size=size, index=idx)
                fam, sty = f.getname()
                full = f"{fam} {sty}".lower()
                for kw in style_kw:
                    if kw.lower() in full:
                        return f
            except Exception:
                break
        if mono:
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size=size)


# ---------------------------------------------------------------------------
# Benchmark 4 : Compositing 3D RGBA + 2D Alpha sur fond #EAE4DC
# ---------------------------------------------------------------------------
def run_bm4_compositing() -> dict:
    OUT_BM4.mkdir(parents=True, exist_ok=True)
    fg_3d = OUT_BM2 / "Cycles_Metal/bm2_shot05_alpha_540p.png"
    fg_2d = OUT_BM3 / "SVG_rsvg/bm3_svg_f23.png"
    if not fg_3d.exists():
        raise FileNotFoundError(f"Rendu Blender 3D RGBA manquant : {fg_3d}")
    if not fg_2d.exists():
        raise FileNotFoundError(f"Calque 2D Alpha manquant : {fg_2d}")

    out_ffmpeg = OUT_BM4 / "bm4_comp_ffmpeg_shot05.png"
    out_python = OUT_BM4 / "bm4_comp_python_shot05.png"

    # Comp-A : FFmpeg filter_complex (fond #EAE4DC + overlay 3D RGBA + overlay 2D Alpha + léger grain anti-banding)
    t0 = time.perf_counter()
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "color=c=0xEAE4DC:s=960x540:r=24",
            "-i", str(fg_3d),
            "-i", str(fg_2d),
            "-filter_complex",
            "[0:v][1:v]overlay=0:0:format=auto[b1];[b1][2:v]overlay=0:0:format=auto,noise=alls=1:allf=t[out]",
            "-map", "[out]",
            "-frames:v", "1",
            str(out_ffmpeg),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    dt_ffmpeg = round(time.perf_counter() - t0, 4)

    # Comp-B : Python NumPy/Pillow compositing exact + dithering léger (+/-1 LSB)
    t1 = time.perf_counter()
    bg = Image.new("RGBA", (960, 540), (*COL_LIGHT, 255))
    im3d = Image.open(fg_3d).convert("RGBA")
    im2d = Image.open(fg_2d).convert("RGBA")
    comp = Image.alpha_composite(bg, im3d)
    comp = Image.alpha_composite(comp, im2d).convert("RGB")
    arr = np.asarray(comp, dtype=np.int16)
    rng = np.random.default_rng(42)
    dither = rng.integers(-1, 2, size=arr.shape, dtype=np.int16)
    arr = np.clip(arr + dither, 0, 255).astype(np.uint8)
    Image.fromarray(arr).save(out_python, "PNG")
    dt_python = round(time.perf_counter() - t1, 4)

    # Différence moyenne pixel entre FFmpeg et Python
    a_ff = np.asarray(Image.open(out_ffmpeg).convert("RGB"), dtype=np.float32)
    a_py = np.asarray(Image.open(out_python).convert("RGB"), dtype=np.float32)
    mae = float(np.mean(np.abs(a_ff - a_py)))

    return {
        "comp_ffmpeg_1f_s": dt_ffmpeg,
        "comp_python_1f_s": dt_python,
        "mean_abs_diff_rgb_0_255": round(mae, 3),
        "ffmpeg_output": str(out_ffmpeg),
        "python_output": str(out_python),
        "peak_rss_mb": rss_mb(),
    }


# ---------------------------------------------------------------------------
# Audio stéréo 48 kHz + normalisation FFmpeg loudnorm (-14 LUFS)
# ---------------------------------------------------------------------------
def build_test_audio_and_normalize(raw_wav: Path, norm_wav: Path) -> dict:
    sr = 48000
    dur = 2.00
    n = int(sr * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)

    # Nappe grave chaude (0..1s) -> accord stéréo ouvert à t=1.00s (Match Cut f24)
    low = 0.20 * np.sin(2 * np.pi * 73.42 * t) + 0.13 * np.sin(2 * np.pi * 110.0 * t)
    bright = np.clip((t - 0.98) / 0.15, 0.0, 1.0)
    warm = (0.14 * np.sin(2 * np.pi * 220.0 * t) + 0.10 * np.sin(2 * np.pi * 293.66 * t) + 0.08 * np.sin(2 * np.pi * 369.99 * t)) * bright
    env = np.clip(t / 0.12, 0.0, 1.0) * np.clip((dur - t) / 0.25, 0.0, 1.0)
    left = (low + warm) * env
    right = (low + warm * 1.04) * env

    # Transitoire sec à t = 1.000 s (frame 24 @ 24 fps)
    idx0 = int(1.000 * sr)
    dt = np.arange(min(n - idx0, int(0.35 * sr))) / float(sr)
    inst_f = 100.0 + 420.0 * np.exp(-dt * 42.0)
    pulse = 0.36 * np.sin(2 * np.pi * np.cumsum(inst_f) / float(sr)) * np.exp(-dt * 18.0)
    left[idx0:idx0 + len(pulse)] += pulse
    right[idx0:idx0 + len(pulse)] += pulse

    pcm = (np.clip(np.stack([left, right], axis=1), -0.92, 0.92) * 32767.0).astype(np.int16)
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    # Normalisation EBU R128 via FFmpeg loudnorm + mesure réelle
    proc = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_wav),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json",
            "-ar", "48000", str(norm_wav),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    # Mesure post-normalisation (ebur128)
    meas = subprocess.run(
        ["ffmpeg", "-i", str(norm_wav), "-af", "ebur128=peak=true", "-f", "null", "-"],
        check=True,
        capture_output=True,
        text=True,
    )
    m_int = re.findall(r"I:\s*([-0-9.]+)\s*LUFS", meas.stderr)
    m_tp = re.findall(r"Peak:\s*([-0-9.]+)\s*dBFS", meas.stderr)
    return {
        "target_lufs": -14.0,
        "measured_post_lufs": float(m_int[-1]) if m_int else None,
        "measured_post_peak_dbfs": float(m_tp[-1]) if m_tp else None,
    }


def probe_file(path: Path) -> dict:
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
        "audio_codec": a.get("codec_name"),
        "sample_rate": int(a.get("sample_rate", 0)),
        "channels": int(a.get("channels", 0)),
    }


# ---------------------------------------------------------------------------
# Benchmark 5 : Montage réel 2.00 s (48 f @ 24 fps) libx264 vs h264_videotoolbox
# ---------------------------------------------------------------------------
def run_bm5_ffmpeg_export() -> dict:
    OUT_BM5.mkdir(parents=True, exist_ok=True)
    # On utilise les 12 frames réelles Blender Cycles BM1 + 12 frames inversées (ping-pong lisse pour 24 f = 1 s)
    # puis Match Cut exact à f24 vers les 24 frames composites SHOT_05 (Blender 3D + 2D Alpha SVG/PIL)
    bm1_frames = [OUT_BM1 / f"Cycles_Metal/bm1_shot02_f{i:02d}.png" for i in range(12)]
    fg_3d_shot05 = OUT_BM2 / "Cycles_Metal/bm2_shot05_alpha_540p.png"
    bm3_shot05_seq = [OUT_BM3 / f"SVG_rsvg/bm3_svg_f{12 + (i // 2):02d}.png" for i in range(24)]

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        seq_dir = tmp_dir / "seq"
        seq_dir.mkdir()

        # Préparer les 48 frames séquentielles 000..047
        bg_stone = Image.new("RGBA", (960, 540), (*COL_LIGHT, 255))
        im3d_05 = Image.open(fg_3d_shot05).convert("RGBA")
        base_05 = Image.alpha_composite(bg_stone, im3d_05)

        seq_1 = bm1_frames + list(reversed(bm1_frames))  # 24 frames (0..23)
        for idx, p in enumerate(seq_1):
            Image.open(p).convert("RGB").save(seq_dir / f"frame_{idx:03d}.png")

        for idx in range(24):
            im2d = Image.open(bm3_shot05_seq[idx]).convert("RGBA")
            comp = Image.alpha_composite(base_05, im2d).convert("RGB")
            comp.save(seq_dir / f"frame_{24 + idx:03d}.png")

        raw_wav = tmp_dir / "raw.wav"
        norm_wav = tmp_dir / "norm.wav"
        audio_metrics = build_test_audio_and_normalize(raw_wav, norm_wav)

        # Enc-A : libx264 (software)
        mp4_x264 = OUT_BM5 / "bm5_test_libx264.mp4"
        t0 = time.perf_counter()
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-framerate", "24", "-i", str(seq_dir / "frame_%03d.png"),
                "-i", str(norm_wav),
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest",
                str(mp4_x264),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        dt_x264 = round(time.perf_counter() - t0, 3)

        # Enc-B : h264_videotoolbox (hardware Apple M1) - peut échouer en sandbox Seatbelt (exit 187)
        mp4_vt = OUT_BM5 / "bm5_test_videotoolbox.mp4"
        t1 = time.perf_counter()
        vt_res = {}
        try:
            subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-framerate", "24", "-i", str(seq_dir / "frame_%03d.png"),
                    "-i", str(norm_wav),
                    "-c:v", "h264_videotoolbox", "-b:v", "4M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest",
                    str(mp4_vt),
                ],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            dt_vt = round(time.perf_counter() - t1, 3)
            vt_res = {"status": "ok", "encode_48f_s": dt_vt, "ffprobe": probe_file(mp4_vt)}
        except subprocess.CalledProcessError as exc:
            vt_res = {
                "status": "sandbox_blocked",
                "exit_code": exc.returncode,
                "note": "VideoToolbox hardware encoder requires BypassSandbox on macOS",
            }

    return {
        "audio": audio_metrics,
        "libx264": {"encode_48f_s": dt_x264, "ffprobe": probe_file(mp4_x264)},
        "h264_videotoolbox": vt_res,
        "peak_rss_mb": rss_mb(),
    }


# ---------------------------------------------------------------------------
# Assemblage des 3 planches visuelles QA
# ---------------------------------------------------------------------------
def build_visual_boards(m12: dict, m3: dict, m45: dict):
    OUT_BOARDS.mkdir(parents=True, exist_ok=True)
    f_t = load_font(["Bold"], 30)
    f_s = load_font(["Bold"], 14, mono=True)
    f_m = load_font(["Regular"], 13, mono=True)

    # 1. BM1_BM2_3D_Cycles_vs_EEVEE_Board.png (2200x1400)
    b1 = Image.new("RGB", (2200, 1400), (20, 22, 26))
    d1 = ImageDraw.Draw(b1)
    d1.text((40, 24), "BM1 & BM2 — COMPARATIF BLENDER 5.1.0 : CYCLES METAL vs EEVEE NEXT (M1 8 Go)", font=f_t, fill=(238, 234, 228))
    d1.text((40, 66), "Mesures réelles à 960x540 (32 samples) & 1920x1080 · Base v006 Variant B (+ test expérimental limité v007 4A)", font=f_m, fill=COL_ACCENT)

    cm = m12["bm1_anim_shot02"]["Cycles_Metal"]
    ee = m12["bm1_anim_shot02"]["EEVEE_Next"]
    cm2 = m12["bm2_lookdev"]["Cycles_Metal"]
    ee2 = m12["bm2_lookdev"]["EEVEE_Next"]
    cm4 = m12["bm2_exp_4A_v007"]["Cycles_Metal"]
    ee4 = m12["bm2_exp_4A_v007"]["EEVEE_Next"]

    rows = [
        ("SHOT_02 LIGHT SWEEP (BM1)", OUT_BM1 / "Cycles_Metal/bm1_shot02_f06.png", f"Cycles Metal : {cm['subsequent_avg_s']}s/f (1080p: {cm['single_1080p_s']}s)", OUT_BM1 / "EEVEE_Next/bm1_shot02_f06.png", f"EEVEE Next : {ee['subsequent_avg_s']}s/f (1080p: {ee['single_1080p_s']}s)"),
        ("SHOT_05 SOL.1+2 (BM2-A)", OUT_BM2 / "Cycles_Metal/bm2_shot05_sol1_2_540p.png", f"Cycles Metal : {cm2['shot05_sol1_2']['beauty_540p_s']}s (1080p: {cm2['shot05_sol1_2']['beauty_1080p_s']}s)", OUT_BM2 / "EEVEE_Next/bm2_shot05_sol1_2_540p.png", f"EEVEE Next : {ee2['shot05_sol1_2']['beauty_540p_s']}s (1080p: {ee2['shot05_sol1_2']['beauty_1080p_s']}s)"),
        ("SHOT_04B DoF f/2.8 (BM2-B)", OUT_BM2 / "Cycles_Metal/bm2_shot04B_focus_front.png", f"Cycles DoF : {cm2['shot04B_dof']['focus_front_540p_s']}s", OUT_BM2 / "EEVEE_Next/bm2_shot04B_focus_front.png", f"EEVEE DoF : {ee2['shot04B_dof']['focus_front_540p_s']}s"),
        ("EXP. 4A v007 (BM2-C)", OUT_BM2 / "Exp_4A_v007/exp_4A_v007_cycles_540p.png", f"Cycles 4A v007 : {cm4['render_540p_s']}s", OUT_BM2 / "Exp_4A_v007/exp_4A_v007_eevee_540p.png", f"EEVEE 4A v007 : {ee4['render_540p_s']}s"),
    ]
    tw, th = 500, 281
    for idx, (label, p_c, t_c, p_e, t_e) in enumerate(rows):
        col_i = idx % 2
        row_i = idx // 2
        bx = 40 + col_i * 1080
        by = 112 + row_i * 640
        d1.text((bx, by), label, font=f_s, fill=COL_ACCENT)
        im_c = Image.open(p_c).resize((tw, th), Image.Resampling.LANCZOS)
        im_e = Image.open(p_e).resize((tw, th), Image.Resampling.LANCZOS)
        b1.paste(im_c, (bx, by + 28))
        b1.paste(im_e, (bx + tw + 24, by + 28))
        d1.rectangle((bx, by + 28, bx + tw - 1, by + 28 + th - 1), outline=(70, 74, 82))
        d1.rectangle((bx + tw + 24, by + 28, bx + 2 * tw + 23, by + 28 + th - 1), outline=(70, 74, 82))
        d1.text((bx, by + th + 38), t_c, font=f_m, fill=(225, 225, 225))
        d1.text((bx + tw + 24, by + th + 38), t_e, font=f_m, fill=(225, 225, 225))

    b1.save(OUT_BOARDS / "BM1_BM2_3D_Cycles_vs_EEVEE_Board.png")

    # 2. BM3_BM4_2D_and_Compositing_Board.png (2200x1100)
    b2 = Image.new("RGB", (2200, 1100), (236, 231, 224))
    d2 = ImageDraw.Draw(b2)
    d2.text((40, 24), "BM3 & BM4 — BENCHMARK 2D ALPHA (SVG vs PILLOW) & COMPOSITING 3D+2D", font=f_t, fill=(24, 26, 30))
    d2.text(
        (40, 66),
        f"SVG+rsvg : {m3['svg_rsvg']['ms_per_frame_540p']} ms/f | Pillow SS2x : {m3['pillow_ss2x']['ms_per_frame_540p']} ms/f | Comp FFmpeg : {m45['bm4_compositing']['comp_ffmpeg_1f_s']}s | Comp Python : {m45['bm4_compositing']['comp_python_1f_s']}s",
        font=f_m, fill=(96, 88, 80),
    )

    # Zoom 3x sur le logotype + onde cuivre 1080p
    svg_1080 = Image.open(OUT_BM3 / "SVG_rsvg/bm3_svg_shot05_1080p.png").convert("RGBA")
    pil_1080 = Image.open(OUT_BM3 / "Pillow_SS2x/bm3_pil_shot05_1080p.png").convert("RGBA")
    bg_z = Image.new("RGBA", (1920, 1080), (*COL_LIGHT, 255))
    svg_flat = Image.alpha_composite(bg_z, svg_1080).convert("RGB")
    pil_flat = Image.alpha_composite(bg_z, pil_1080).convert("RGB")

    crop_box = (935, 445, 1615, 655)  # Zone NOVA ONE. + point cuivre complète
    z_svg = svg_flat.crop(crop_box).resize((860, 266), Image.Resampling.NEAREST)
    z_pil = pil_flat.crop(crop_box).resize((860, 266), Image.Resampling.NEAREST)
    d2.text((40, 116), "ZOOM PIXEL-EXACT — SVG + rsvg-convert (1080p)", font=f_s, fill=(24, 26, 30))
    b2.paste(z_svg, (40, 146))
    d2.text((960, 116), "ZOOM PIXEL-EXACT — PILLOW SS 2x LANCZOS (1080p)", font=f_s, fill=(24, 26, 30))
    b2.paste(z_pil, (960, 146))

    # Compositing final SHOT_05 (FFmpeg vs Python) en bas
    comp_ff = Image.open(OUT_BM4 / "bm4_comp_ffmpeg_shot05.png").resize((960, 450), Image.Resampling.LANCZOS)
    comp_py = Image.open(OUT_BM4 / "bm4_comp_python_shot05.png").resize((960, 450), Image.Resampling.LANCZOS)
    # Préserver ratio 16:9 (800x450)
    comp_ff = Image.open(OUT_BM4 / "bm4_comp_ffmpeg_shot05.png").resize((800, 450), Image.Resampling.LANCZOS)
    comp_py = Image.open(OUT_BM4 / "bm4_comp_python_shot05.png").resize((800, 450), Image.Resampling.LANCZOS)
    d2.text((40, 586), "BM4 COMPOSITE FFMPEG (Blender 3D RGBA + SVG 2D Alpha + Dithering)", font=f_s, fill=(24, 26, 30))
    b2.paste(comp_ff, (40, 616))
    d2.text((900, 586), "BM4 COMPOSITE PYTHON NUMPY/PILLOW (MAE RGB vs FFmpeg = " + str(m45['bm4_compositing']['mean_abs_diff_rgb_0_255']) + ")", font=f_s, fill=(24, 26, 30))
    b2.paste(comp_py, (900, 616))
    b2.save(OUT_BOARDS / "BM3_BM4_2D_and_Compositing_Board.png")

    # 3. BM5_Video_QA_Contact_Sheet.png (extraction réelle depuis bm5_test_libx264.mp4)
    mp4_p = OUT_BM5 / "bm5_test_libx264.mp4"
    kfs = [0, 12, 23, 26, 30, 47]
    b3 = Image.new("RGB", (2040, 480), (20, 22, 26))
    d3 = ImageDraw.Draw(b3)
    d3.text((28, 18), f"BM5 QA VIDÉO — EXTRACTIONS RÉELLES DE bm5_test_libx264.mp4 (2.00s · 24fps · LUFS={m45['bm5_export']['audio']['measured_post_lufs']})", font=f_s, fill=(235, 231, 225))
    with tempfile.TemporaryDirectory() as tmp:
        for i, kf in enumerate(kfs):
            ts = kf / 24.0
            tp = Path(tmp) / f"f{kf}.png"
            subprocess.run(["ffmpeg", "-y", "-ss", f"{ts:.4f}", "-i", str(mp4_p), "-frames:v", "1", str(tp)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            th_im = Image.open(tp).resize((312, 176), Image.Resampling.LANCZOS)
            px = 28 + i * 334
            b3.paste(th_im, (px, 64))
            d3.rectangle((px, 64, px + 311, 239), outline=(80, 84, 92))
            tag = " <- WIPE HARD MASKING" if kf == 26 else ""
            d3.text((px, 252), f"f{kf:02d} ({ts:.2f}s){tag}", font=f_m, fill=COL_ACCENT if kf == 26 else (210, 210, 210))

    # Résumé encodeurs en bas de planche BM5
    lx = m45["bm5_export"]["libx264"]
    vt = m45["bm5_export"]["h264_videotoolbox"]
    d3.text((28, 320), f"Enc-A libx264 (CRF 18)        : {lx['encode_48f_s']}s | {lx['ffprobe']['size_bytes']} octets | {lx['ffprobe']['overall_bitrate_bps']} bps | {lx['ffprobe']['nb_frames']} frames", font=f_m, fill=(225, 225, 225))
    if vt.get("status") == "ok":
        d3.text((28, 352), f"Enc-B h264_videotoolbox (4M)  : {vt['encode_48f_s']}s | {vt['ffprobe']['size_bytes']} octets | {vt['ffprobe']['overall_bitrate_bps']} bps | {vt['ffprobe']['nb_frames']} frames", font=f_m, fill=(225, 225, 225))
    else:
        d3.text((28, 352), f"Enc-B h264_videotoolbox (4M)  : BLOQUÉ EN SANDBOX (exit {vt.get('exit_code')}) — voir test hors sandbox si autorisé", font=f_m, fill=(240, 150, 120))
    d3.text((28, 384), f"Audio normalisé (loudnorm)    : Post-LUFS = {m45['bm5_export']['audio']['measured_post_lufs']} LUFS | Peak = {m45['bm5_export']['audio']['measured_post_peak_dbfs']} dBFS | 48 kHz AAC Stereo", font=f_m, fill=COL_ACCENT)
    b3.save(OUT_BOARDS / "BM5_Video_QA_Contact_Sheet.png")


def main():
    m4 = run_bm4_compositing()
    m5 = run_bm5_ffmpeg_export()
    m45 = {"bm4_compositing": m4, "bm5_export": m5}
    METRICS_OUT.write_text(json.dumps(m45, indent=2), encoding="utf-8")

    m12 = json.loads(METRICS_BM12.read_text(encoding="utf-8"))
    m3 = json.loads(METRICS_BM3.read_text(encoding="utf-8"))
    build_visual_boards(m12, m3, m45)
    print(json.dumps(m45, indent=2))


if __name__ == "__main__":
    main()
