#!/usr/bin/env python3
"""
Mission 12 — Étape 5 : Compositing FFmpeg 2D/3D, Mixage Audio -14 LUFS,
Exports MP4 libx264, Contrôle ffprobe et Génération des 3 Planches QA.

Exécution dans le sandbox standard :
  python3 "Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot/Scripts/04_compose_export_qa.py"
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
PILOT_DIR = LAB_ROOT / "Projects/NOVA_ONE/Production/Mission_12_LookDev_Pilot"
RENDERS_DIR = PILOT_DIR / "Renders"
SVG_DIR = PILOT_DIR / "SVG_2D"
VIDEOS_DIR = PILOT_DIR / "Videos"
QA_DIR = PILOT_DIR / "QA_Boards"
METRICS_DIR = PILOT_DIR / "Metrics"
COL_ACCENT = (201, 138, 84)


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


def build_pilot_audio(raw_wav: Path, norm_wav: Path) -> dict:
    """2.25 s (54 frames @ 24 fps) : nappe chaude + 2 transitoires exacts à f18 (0.75 s) et f36 (1.50 s)."""
    sr = 48000
    dur = 54.0 / 24.0  # 2.25 s
    n = int(round(sr * dur))
    t = np.linspace(0.0, dur, n, endpoint=False)

    low = 0.19 * np.sin(2 * np.pi * 73.42 * t) + 0.12 * np.sin(2 * np.pi * 110.0 * t)
    warm_env = np.clip((t - 0.72) / 0.14, 0.0, 1.0)
    warm = (
        0.13 * np.sin(2 * np.pi * 220.0 * t)
        + 0.10 * np.sin(2 * np.pi * 293.66 * t)
        + 0.08 * np.sin(2 * np.pi * 369.99 * t)
    ) * warm_env
    master_env = np.clip(t / 0.10, 0.0, 1.0) * np.clip((dur - t) / 0.25, 0.0, 1.0)
    left = (low + warm) * master_env
    right = (low + warm * 1.04) * master_env

    def add_transient(t0: float, f_start: float, f_end: float, decay: float, amp: float):
        i0 = int(round(t0 * sr))
        dt = np.arange(min(n - i0, int(0.32 * sr))) / float(sr)
        inst_f = f_end + (f_start - f_end) * np.exp(-dt * 42.0)
        pulse = amp * np.sin(2 * np.pi * np.cumsum(inst_f) / float(sr)) * np.exp(-dt * decay)
        left[i0:i0 + len(pulse)] += pulse
        right[i0:i0 + len(pulse)] += pulse

    add_transient(18.0 / 24.0, 480.0, 95.0, 18.0, 0.34)   # SHOT_02 -> SHOT_04B
    add_transient(36.0 / 24.0, 560.0, 110.0, 16.0, 0.36)  # SHOT_04B -> SHOT_05 Hard Masking

    pcm = (np.clip(np.stack([left, right], axis=1), -0.92, 0.92) * 32767.0).astype(np.int16)
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_wav),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json",
            "-ar", "48000", str(norm_wav),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    meas = subprocess.run(
        ["ffmpeg", "-i", str(norm_wav), "-af", "ebur128=peak=true", "-f", "null", "-"],
        check=True, capture_output=True, text=True,
    )
    m_int = re.findall(r"I:\s*([-0-9.]+)\s*LUFS", meas.stderr)
    m_tp = re.findall(r"Peak:\s*([-0-9.]+)\s*dBFS", meas.stderr)
    return {
        "target_lufs": -14.0,
        "measured_post_lufs": float(m_int[-1]) if m_int else None,
        "measured_post_peak_dbfs": float(m_tp[-1]) if m_tp else None,
    }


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
        "audio_codec": a.get("codec_name"),
        "sample_rate": int(a.get("sample_rate", 0)),
        "channels": int(a.get("channels", 0)),
    }


def run_compositing_and_exports() -> dict:
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    hero_comp_1080 = RENDERS_DIR / "Hero_Cycles_1080p/SHOT_05_hero_1080p_comp.png"

    # 1) Composite Hero 1080p SHOT_05 via FFmpeg : #EAE4DC -> SVG onde+typo -> Cycles Shadow Catcher RGBA
    t_hero = time.perf_counter()
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "color=c=0xEAE4DC:s=1920x1080:r=24",
            "-i", str(SVG_DIR / "SHOT_05/SHOT_05_2d_hero_1080p.png"),
            "-i", str(RENDERS_DIR / "Hero_Cycles_1080p/SHOT_05_hero_1080p.png"),
            "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto[b1];[b1][2:v]overlay=0:0:format=auto,noise=alls=1:allf=t[out]",
            "-map", "[out]", "-frames:v", "1", str(hero_comp_1080),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    dt_hero_comp = round(time.perf_counter() - t_hero, 3)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        raw_wav = tmp_dir / "raw.wav"
        norm_wav = tmp_dir / "norm.wav"
        audio_info = build_pilot_audio(raw_wav, norm_wav)

        # 2) Master Cycles 720p (54 frames compositées directement par FFmpeg filter_complex)
        mp4_cycles = VIDEOS_DIR / "Pilot_Cycles_Master_720p_24fps.mp4"
        t_cyc = time.perf_counter()
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-framerate", "24", "-i", str(RENDERS_DIR / "Master_Cycles_720p/SHOT_02/SHOT_02_f%03d.png"),
                "-framerate", "24", "-i", str(RENDERS_DIR / "Master_Cycles_720p/SHOT_04B/SHOT_04B_f%03d.png"),
                "-framerate", "24", "-i", str(SVG_DIR / "SHOT_04B/SHOT_04B_2d_f%03d.png"),
                "-framerate", "24", "-i", str(RENDERS_DIR / "Master_Cycles_720p/SHOT_05/SHOT_05_f%03d.png"),
                "-framerate", "24", "-i", str(SVG_DIR / "SHOT_05/SHOT_05_2d_f%03d.png"),
                "-framerate", "24", "-i", str(SVG_DIR / "SHOT_05/SHOT_05_mask_f%03d.png"),
                "-f", "lavfi", "-i", "color=c=0xEAE4DC:s=1280x720:r=24:d=0.75",
                "-i", str(norm_wav),
                "-filter_complex",
                (
                    "[0:v]noise=alls=1:allf=t,setsar=1[v02];"
                    "[6:v]split=2[bg04][bg05];"
                    "[bg04][2:v]overlay=0:0:format=auto[b04];[b04][1:v]overlay=0:0:format=auto,noise=alls=1:allf=t,setsar=1[v04];"
                    "[bg05][4:v]overlay=0:0:format=auto[b05];[b05][3:v]overlay=0:0:format=auto[b05m];[b05m][5:v]overlay=0:0:format=auto,noise=alls=1:allf=t,setsar=1[v05];"
                    "[v02][v04][v05]concat=n=3:v=1:a=0[vout]"
                ),
                "-map", "[vout]", "-map", "7:a",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest",
                str(mp4_cycles),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        dt_cyc_export = round(time.perf_counter() - t_cyc, 3)

        # 3) Preview EEVEE 540p (54 frames compositées par FFmpeg : SHOT_04B Alpha sur #EAE4DC, SHOT_05 beauty EEVEE + SVG + mask)
        mp4_eevee = VIDEOS_DIR / "Pilot_EEVEE_Preview_540p_24fps.mp4"
        t_ee = time.perf_counter()
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-framerate", "24", "-i", str(RENDERS_DIR / "Preview_EEVEE_540p/SHOT_02/SHOT_02_f%03d.png"),
                "-framerate", "24", "-i", str(RENDERS_DIR / "Preview_EEVEE_540p/SHOT_04B/SHOT_04B_f%03d.png"),
                "-framerate", "24", "-i", str(SVG_DIR / "SHOT_04B/SHOT_04B_2d_f%03d.png"),
                "-framerate", "24", "-i", str(RENDERS_DIR / "Preview_EEVEE_540p/SHOT_05/SHOT_05_f%03d.png"),
                "-framerate", "24", "-i", str(SVG_DIR / "SHOT_05/SHOT_05_2d_f%03d.png"),
                "-framerate", "24", "-i", str(SVG_DIR / "SHOT_05/SHOT_05_mask_f%03d.png"),
                "-f", "lavfi", "-i", "color=c=0xEAE4DC:s=960x540:r=24:d=0.75",
                "-i", str(norm_wav),
                "-filter_complex",
                (
                    "[0:v]setsar=1[v02];"
                    "[2:v]scale=960:540[svg04];[4:v]scale=960:540[svg05];[5:v]scale=960:540[msk05];"
                    "[6:v][svg04]overlay=0:0:format=auto[b04];[b04][1:v]overlay=0:0:format=auto,setsar=1[v04];"
                    "[3:v][svg05]overlay=0:0:format=auto[b05];[b05][msk05]overlay=0:0:format=auto,setsar=1[v05];"
                    "[v02][v04][v05]concat=n=3:v=1:a=0[vout]"
                ),
                "-map", "[vout]", "-map", "7:a",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest",
                str(mp4_eevee),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        dt_ee_export = round(time.perf_counter() - t_ee, 3)

        # 4) Vidéo de comparaison Split-Screen 1280x720 (gauche = EEVEE 540p upscalé, droite = Cycles 720p)
        labels_png = tmp_dir / "comp_labels.png"
        lbl_im = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
        lbl_draw = ImageDraw.Draw(lbl_im)
        f_lbl = load_font(["Bold"], 20, mono=True)
        lbl_draw.rounded_rectangle([18, 18, 300, 56], radius=6, fill=(22, 24, 28, 195))
        lbl_draw.text((30, 26), "EEVEE 540p (Previz)", font=f_lbl, fill=(245, 242, 236, 255))
        lbl_draw.rounded_rectangle([660, 18, 956, 56], radius=6, fill=(22, 24, 28, 195))
        lbl_draw.text((672, 26), "CYCLES 720p (Master)", font=f_lbl, fill=(201, 138, 84, 255))
        lbl_im.save(labels_png)

        mp4_comp = VIDEOS_DIR / "Comparison_EEVEE_vs_Cycles_720p_24fps.mp4"
        t_cmp = time.perf_counter()
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(mp4_eevee),
                "-i", str(mp4_cycles),
                "-i", str(labels_png),
                "-filter_complex",
                (
                    "[0:v]scale=1280:720:flags=lanczos,crop=638:720:0:0[left];"
                    "[1:v]crop=638:720:642:0[right];"
                    "color=c=0xC98A54:s=4x720:r=24:d=2.25[sep];"
                    "[left][sep][right]hstack=inputs=3[base];"
                    "[base][2:v]overlay=0:0:format=auto[vout]"
                ),
                "-map", "[vout]", "-map", "1:a",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest",
                str(mp4_comp),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        dt_cmp_export = round(time.perf_counter() - t_cmp, 3)

    exports = {
        "Pilot_Cycles_Master_720p_24fps": {"export_s": dt_cyc_export, "ffprobe": probe_video(mp4_cycles)},
        "Pilot_EEVEE_Preview_540p_24fps": {"export_s": dt_ee_export, "ffprobe": probe_video(mp4_eevee)},
        "Comparison_EEVEE_vs_Cycles_720p_24fps": {"export_s": dt_cmp_export, "ffprobe": probe_video(mp4_comp)},
    }
    for name, info in exports.items():
        nb_frames = info["ffprobe"]["nb_frames"]
        if nb_frames != 54:
            raise RuntimeError(f"Unexpected frame count for {name}: expected 54, got {nb_frames}")

    return {
        "hero_1080p_comp_s": dt_hero_comp,
        "audio": audio_info,
        "exports": exports,
        "peak_rss_mb": rss_mb(),
    }


def build_qa_boards(export_metrics: dict):
    QA_DIR.mkdir(parents=True, exist_ok=True)
    f_t = load_font(["Bold"], 30)
    f_s = load_font(["Bold"], 14, mono=True)
    f_m = load_font(["Regular"], 13, mono=True)

    m_ee = json.loads((METRICS_DIR / "render_eevee_540p.json").read_text(encoding="utf-8"))
    m_c02 = json.loads((METRICS_DIR / "render_cycles_SHOT_02.json").read_text(encoding="utf-8"))
    m_c04 = json.loads((METRICS_DIR / "render_cycles_SHOT_04B.json").read_text(encoding="utf-8"))
    m_c05 = json.loads((METRICS_DIR / "render_cycles_SHOT_05.json").read_text(encoding="utf-8"))

    # -----------------------------------------------------------------------
    # QA_01_Hero_1080p_LookDev_Board.png (2200x1320)
    # -----------------------------------------------------------------------
    b1 = Image.new("RGB", (2200, 1320), (22, 24, 28))
    d1 = ImageDraw.Draw(b1)
    d1.text((40, 24), "QA_01 — RENDUS HÉROÏQUES CYCLES METAL 1080p (48 SAMPLES + OIDN + MICRO-GRAIN)", font=f_t, fill=(238, 234, 228))
    d1.text((40, 66), "Inspection artistique & technique (NON CERTIFIÉ sans validation humaine) · SHOT_02, SHOT_04B (RGBA sur #EAE4DC), SHOT_05 (Shadow Catcher + SVG)", font=f_m, fill=COL_ACCENT)

    h02 = Image.open(RENDERS_DIR / "Hero_Cycles_1080p/SHOT_02_hero_1080p.png").convert("RGB")
    bg_1080 = Image.new("RGBA", (1920, 1080), (234, 228, 220, 255))
    h04_raw = Image.open(RENDERS_DIR / "Hero_Cycles_1080p/SHOT_04B_hero_1080p.png").convert("RGBA")
    h04 = Image.alpha_composite(bg_1080, h04_raw).convert("RGB")
    h05 = Image.open(RENDERS_DIR / "Hero_Cycles_1080p/SHOT_05_hero_1080p_comp.png").convert("RGB")

    # 3 grands héros 1080p en haut (680x383 chacun)
    hw, hh = 680, 383
    for idx, (lbl, im, sec) in enumerate([
        ("SHOT_02 (1080p Cycles · f09)", h02, m_c02["shots"]["SHOT_02"]["hero_1080p"]["render_s"]),
        ("SHOT_04B (1080p Cycles DoF f/2.8 · f14)", h04, m_c04["shots"]["SHOT_04B"]["hero_1080p"]["render_s"]),
        ("SHOT_05 (1080p Cycles + Shadow Catcher + SVG · f14)", h05, m_c05["shots"]["SHOT_05"]["hero_1080p"]["render_s"]),
    ]):
        px = 40 + idx * 720
        d1.text((px, 112), f"{lbl} — {sec} s", font=f_s, fill=COL_ACCENT)
        b1.paste(im.resize((hw, hh), Image.Resampling.LANCZOS), (px, 140))
        d1.rectangle((px, 140, px + hw - 1, 140 + hh - 1), outline=(72, 76, 84))

    # Zooms 2x sur les détails critiques en bas
    z02 = h02.crop((860, 180, 1200, 440)).resize((680, 520), Image.Resampling.NEAREST)
    z04 = h04.crop((980, 180, 1420, 520)).resize((680, 520), Image.Resampling.NEAREST)
    z05 = h05.crop((320, 460, 1000, 980)).resize((680, 520), Image.Resampling.LANCZOS)
    for idx, (lbl, zim) in enumerate([
        ("ZOOM TITANIUM SATINÉ & DOUBLE FACETTE (SHOT_02)", z02),
        ("ZOOM NETTETÉ RACK FOCUS & SILICONE (SHOT_04B)", z04),
        ("ZOOM OMBRE SHADOW CATCHER + ONDE CUIVRE + TYPO (SHOT_05)", z05),
    ]):
        px = 40 + idx * 720
        d1.text((px, 566), lbl, font=f_s, fill=(228, 224, 218))
        b1.paste(zim, (px, 594))
        d1.rectangle((px, 594, px + 679, 594 + 519), outline=(72, 76, 84))

    d1.text((40, 1160), f"Temps 1080p mesurés : SHOT_02={m_c02['shots']['SHOT_02']['hero_1080p']['render_s']}s | SHOT_04B={m_c04['shots']['SHOT_04B']['hero_1080p']['render_s']}s | SHOT_05={m_c05['shots']['SHOT_05']['hero_1080p']['render_s']}s", font=f_m, fill=(210, 210, 210))
    b1.save(QA_DIR / "QA_01_Hero_1080p_LookDev_Board.png")

    # -----------------------------------------------------------------------
    # QA_02_EEVEE_vs_Cycles_Comparison_Board.png (2200x1200)
    # -----------------------------------------------------------------------
    b2 = Image.new("RGB", (2200, 1200), (24, 26, 30))
    d2 = ImageDraw.Draw(b2)
    d2.text((40, 24), "QA_02 — COMPARATIF PILOTE : EEVEE 540p (PRÉVIZ) vs CYCLES METAL 720p (MASTER)", font=f_t, fill=(238, 234, 228))
    d2.text((40, 66), "18 frames/plan · Comparaison directe des 3 plans pilotes avec mesures réelles de temps & RSS", font=f_m, fill=COL_ACCENT)

    bg_540 = Image.new("RGBA", (960, 540), (234, 228, 220, 255))
    bg_720 = Image.new("RGBA", (1280, 720), (234, 228, 220, 255))

    def load_comp_720(sh: str, fi: int) -> Image.Image:
        p3 = Image.open(RENDERS_DIR / f"Master_Cycles_720p/{sh}/{sh}_f{fi:03d}.png")
        if sh == "SHOT_02":
            return p3.convert("RGB")
        p2 = Image.open(SVG_DIR / f"{sh}/{sh}_2d_f{fi:03d}.png").convert("RGBA")
        im = Image.alpha_composite(bg_720, p2)
        return Image.alpha_composite(im, p3.convert("RGBA")).convert("RGB")

    def load_eevee_540(sh: str, fi: int) -> Image.Image:
        p3 = Image.open(RENDERS_DIR / f"Preview_EEVEE_540p/{sh}/{sh}_f{fi:03d}.png")
        if sh == "SHOT_02":
            return p3.convert("RGB")
        p2 = Image.open(SVG_DIR / f"{sh}/{sh}_2d_f{fi:03d}.png").convert("RGBA").resize((960, 540), Image.Resampling.LANCZOS)
        if sh == "SHOT_04B":
            im = Image.alpha_composite(bg_540, p2)
            return Image.alpha_composite(im, p3.convert("RGBA")).convert("RGB")
        return Image.alpha_composite(p3.convert("RGBA"), p2).convert("RGB")

    cyc_map = {"SHOT_02": m_c02["shots"]["SHOT_02"], "SHOT_04B": m_c04["shots"]["SHOT_04B"], "SHOT_05": m_c05["shots"]["SHOT_05"]}
    cw, ch = 660, 371
    for idx, (sh, fi, title) in enumerate([
        ("SHOT_02", 9, "SHOT_02 · LIGHT SWEEP (#16181C)"),
        ("SHOT_04B", 14, "SHOT_04B · RACK FOCUS DoF f/2.8"),
        ("SHOT_05", 14, "SHOT_05 · SOL.1+2 + SHADOW CATCHER + SVG"),
    ]):
        px = 40 + idx * 720
        d2.text((px, 114), title, font=f_s, fill=COL_ACCENT)
        e_im = load_eevee_540(sh, fi).resize((cw, ch), Image.Resampling.LANCZOS)
        c_im = load_comp_720(sh, fi).resize((cw, ch), Image.Resampling.LANCZOS)

        ee_s = m_ee["shots"][sh]
        cy_s = cyc_map[sh]
        d2.text((px, 142), f"EEVEE 540p : {ee_s['total_s']}s / 18f ({ee_s['avg_frame_s']}s/f · RSS {ee_s['peak_rss_mb']} Mo)", font=f_m, fill=(215, 215, 215))
        b2.paste(e_im, (px, 164))
        d2.rectangle((px, 164, px + cw - 1, 164 + ch - 1), outline=(72, 76, 84))

        d2.text((px, 578), f"CYCLES 720p : {cy_s['total_s']}s / 18f ({cy_s['avg_frame_s']}s/f · RSS {cy_s['peak_rss_mb']} Mo)", font=f_m, fill=COL_ACCENT)
        b2.paste(c_im, (px, 600))
        d2.rectangle((px, 600, px + cw - 1, 600 + ch - 1), outline=(72, 76, 84))

    d2.text((40, 1020), f"Export MP4 EEVEE 540p : {export_metrics['exports']['Pilot_EEVEE_Preview_540p_24fps']['ffprobe']['size_bytes']} octets | Export MP4 Cycles 720p : {export_metrics['exports']['Pilot_Cycles_Master_720p_24fps']['ffprobe']['size_bytes']} octets", font=f_m, fill=(210, 210, 210))
    b2.save(QA_DIR / "QA_02_EEVEE_vs_Cycles_Comparison_Board.png")

    # -----------------------------------------------------------------------
    # QA_03_Master_Video_Temporal_Sheet.png (2100x920)
    # -----------------------------------------------------------------------
    mp4_master = VIDEOS_DIR / "Pilot_Cycles_Master_720p_24fps.mp4"
    kfs = [0, 8, 17, 18, 26, 35, 36, 42, 53]
    b3 = Image.new("RGB", (2100, 920), (20, 22, 26))
    d3 = ImageDraw.Draw(b3)
    d3.text((36, 22), "QA_03 — PLANCHE TEMPORELLE EXTRAITE DU MASTER VIDÉO (Pilot_Cycles_Master_720p_24fps.mp4)", font=f_t, fill=(238, 234, 228))
    d3.text((36, 62), "9 frames extraites directement du flux H.264 final via ffmpeg · Contrôle continuité SHOT_02 -> SHOT_04B -> SHOT_05", font=f_m, fill=COL_ACCENT)

    tw, th = 640, 200  # non, garder exact 16:9 -> 440x248 (4 ou 3 par ligne : 3x3 = 640x360 non, 440x248 parfait!)
    tw, th = 640, 220
    # 3x3 grid with exact 16:9 thumbnails: 400x225 -> fits cleanly in 2100x920!
    tw, th = 420, 236
    with tempfile.TemporaryDirectory() as tmp:
        for i, kf in enumerate(kfs):
            ts = kf / 24.0
            tp = Path(tmp) / f"kf_{kf}.png"
            subprocess.run(["ffmpeg", "-y", "-ss", f"{ts:.4f}", "-i", str(mp4_master), "-frames:v", "1", str(tp)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            th_im = Image.open(tp).resize((tw, th), Image.Resampling.LANCZOS)
            col = i % 3
            row = i // 3
            px = 36 + col * 680
            py = 104 + row * 256
            b3.paste(th_im, (px, py))
            d3.rectangle((px, py, px + tw - 1, py + th - 1), outline=(78, 82, 90))
            sh_lbl = "SHOT_02" if kf < 18 else ("SHOT_04B" if kf < 36 else "SHOT_05")
            d3.text((px + tw + 16, py + 12), f"{sh_lbl} · f{kf:02d} ({ts:04.2f}s)", font=f_s, fill=COL_ACCENT if kf in (18, 36) else (228, 224, 218))
            if kf == 18:
                d3.text((px + tw + 16, py + 42), "Cut + Transitoire audio #1", font=f_m, fill=COL_ACCENT)
            elif kf == 36:
                d3.text((px + tw + 16, py + 42), "Hard Masking + Transitoire #2", font=f_m, fill=COL_ACCENT)

    pf = export_metrics["exports"]["Pilot_Cycles_Master_720p_24fps"]["ffprobe"]
    au = export_metrics["audio"]
    d3.text(
        (36, 876),
        f"ffprobe : {pf['width']}x{pf['height']} · {pf['fps']} fps · {pf['nb_frames']} frames · {pf['duration_s']}s · {pf['video_codec']}/{pf['pix_fmt']} · {pf['audio_codec']} {pf['sample_rate']}Hz · LUFS={au['measured_post_lufs']} (Peak {au['measured_post_peak_dbfs']} dBFS)",
        font=f_m,
        fill=(220, 220, 220),
    )
    b3.save(QA_DIR / "QA_03_Master_Video_Temporal_Sheet.png")


def main():
    m_exp = run_compositing_and_exports()
    METRICS_DIR.joinpath("export_qa_metrics.json").write_text(json.dumps(m_exp, indent=2), encoding="utf-8")
    build_qa_boards(m_exp)
    print(json.dumps(m_exp, indent=2))


if __name__ == "__main__":
    main()
