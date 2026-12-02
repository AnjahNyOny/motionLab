#!/usr/bin/env python3
"""
Mission 13A-R4 — Assemblage FFmpeg des 312 images + calques 2D + transitions D1/D2 + fond D3 #0B0C0F + audio -14 LUFS.

Usage (sandbox standard) :
  python3 "Projects/NOVA_ONE/Production/Mission_13A_R4_Controlled_Integration/Scripts/06_assemble_r4_312f.py" \
    --profile preview_eevee_540p
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

import numpy as np

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_preset_lib_r4 as rpl  # noqa: E402

R4_DIR = rpl.R4_DIR


def build_13s_audio(raw_wav: Path, norm_wav: Path, target_lufs: float = -14.0) -> dict:
    """Piste audio provisoire 13.00 s (312 frames @ 24 fps) identique à M13A, normalisée à -14 LUFS."""
    sr = 48000
    dur = 312.0 / 24.0
    n = int(round(sr * dur))
    t = np.linspace(0.0, dur, n, endpoint=False)

    pad_low = (
        0.21 * np.sin(2 * np.pi * 73.42 * t)
        + 0.13 * np.sin(2 * np.pi * 110.00 * t)
        + 0.08 * np.sin(2 * np.pi * 146.83 * t)
    )
    bright_env = np.clip((t - 4.95) / 0.45, 0.0, 1.0)
    pad_warm = (
        0.13 * np.sin(2 * np.pi * 220.00 * t)
        + 0.10 * np.sin(2 * np.pi * 293.66 * t)
        + 0.08 * np.sin(2 * np.pi * 369.99 * t)
        + 0.05 * np.sin(2 * np.pi * 440.00 * t)
    ) * bright_env
    stereo_detune = 0.03 * np.sin(2 * np.pi * 369.99 * (t + 0.004)) * bright_env

    master_env = np.clip(t / 0.35, 0.0, 1.0) * np.clip((dur - t) / 0.85, 0.0, 1.0)
    left = (pad_low + pad_warm) * master_env
    right = (pad_low + pad_warm + stereo_detune) * master_env

    def add_transient(t0: float, f_start: float, f_end: float, decay: float, amp: float) -> None:
        i0 = int(round(t0 * sr))
        dt = np.arange(min(n - i0, int(0.40 * sr))) / float(sr)
        inst_f = f_end + (f_start - f_end) * np.exp(-dt * 40.0)
        pulse = amp * np.sin(2 * np.pi * np.cumsum(inst_f) / float(sr)) * np.exp(-dt * decay)
        left[i0:i0 + len(pulse)] += pulse
        right[i0:i0 + len(pulse)] += pulse

    add_transient(120.0 / 24.0, 520.0, 96.0, 17.0, 0.34)
    add_transient(198.0 / 24.0, 340.0, 88.0, 13.0, 0.24)
    add_transient(252.0 / 24.0, 560.0, 108.0, 16.0, 0.36)

    pcm = (np.clip(np.stack([left, right], axis=1), -0.92, 0.92) * 32767.0).astype(np.int16)
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    pass1 = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_wav),
            "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=7:print_format=json",
            "-f", "null", "-",
        ],
        check=True, capture_output=True, text=True,
    )
    m_json = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", pass1.stderr, re.DOTALL)
    if not m_json:
        raise RuntimeError(f"Sortie JSON loudnorm passe 1 introuvable : {pass1.stderr[-500:]}")
    ln = json.loads(m_json.group(0))

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_wav),
            "-af", (
                f"loudnorm=I={target_lufs}:TP=-1.5:LRA=7:"
                f"measured_I={ln['input_i']}:measured_TP={ln['input_tp']}:"
                f"measured_LRA={ln['input_lra']}:measured_thresh={ln['input_thresh']}:"
                f"offset={ln['target_offset']}:linear=true"
            ),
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
        "target_lufs": target_lufs,
        "measured_post_lufs": float(m_int[-1]) if m_int else None,
        "measured_post_peak_dbfs": float(m_tp[-1]) if m_tp else None,
        "transients_s": [5.0, 8.25, 10.5],
    }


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
        "duration_s": float(j["format"]["duration"]),
        "overall_bitrate_bps": int(j["format"]["bit_rate"]),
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", default="preview_eevee_540p", choices=["preview_eevee_540p", "master_cycles_1080p"])
    args = ap.parse_args()

    preset = rpl.load_preset()
    g = preset["global"]
    comp_cfg = g["compositing"]
    prof = preset["profiles"][args.profile]
    w, h = prof["resolution"]
    fps = int(g["fps"])
    res_key = "540p" if h == 540 else "1080p"

    render_sub = "Preview_EEVEE_540p" if args.profile == "preview_eevee_540p" else args.profile
    renders_root = R4_DIR / "Renders" / render_sub
    svg_root = R4_DIR / "SVG_2D" / res_key
    videos_dir = R4_DIR / "Videos"
    metrics_dir = R4_DIR / "Metrics"
    videos_dir.mkdir(parents=True, exist_ok=True)
    metrics_dir.mkdir(parents=True, exist_ok=True)

    out_mp4 = videos_dir / (
        "NOVA_ONE_R4_Full_Preview_EEVEE_540p_24fps.mp4"
        if args.profile == "preview_eevee_540p"
        else "NOVA_ONE_R4_Master_Cycles_1080p_24fps.mp4"
    )

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        raw_wav = tmp_dir / "raw.wav"
        norm_wav = tmp_dir / "norm.wav"
        audio_info = build_13s_audio(raw_wav, norm_wav, float(comp_cfg["audio_target_lufs"]))

        cmd = ["ffmpeg", "-y"]
        in_idx = 0
        filter_parts = []

        def add_seq(pattern: Path, start_num: int) -> int:
            nonlocal in_idx
            cmd.extend(["-framerate", str(fps), "-start_number", str(start_num), "-i", str(pattern)])
            idx = in_idx
            in_idx += 1
            return idx

        def add_color(hex_str: str, frames_cnt: int) -> int:
            nonlocal in_idx
            dur_s = frames_cnt / float(fps)
            hx = hex_str.lstrip("#")
            cmd.extend(["-f", "lavfi", "-i", f"color=c=0x{hx}:s={w}x{h}:r={fps}:d={dur_s:.6f},format=rgb24"])
            idx = in_idx
            in_idx += 1
            return idx

        # --- SHOT_01 (f000..f059, 60f) : #0B0C0F -> 2D -> 3D RGBA ---
        s01_3d = add_seq(renders_root / "SHOT_01/SHOT_01_f%03d.png", 0)
        s01_2d = add_seq(svg_root / "SHOT_01/SHOT_01_2d_f%03d.png", 0)
        s01_bg = add_color(preset["shots"]["SHOT_01"]["comp_bg_hex"], 60)
        filter_parts.append(f"[{s01_bg}:v][{s01_2d}:v]overlay=0:0:format=rgb[b01]")
        filter_parts.append(f"[b01][{s01_3d}:v]overlay=0:0:format=rgb,setsar=1[v_01]")

        # --- SHOT_02 (f060..f119, 60f) : #0B0C0F -> 2D -> 3D RGBA ---
        s02_3d = add_seq(renders_root / "SHOT_02/SHOT_02_f%03d.png", 60)
        s02_2d = add_seq(svg_root / "SHOT_02/SHOT_02_2d_f%03d.png", 60)
        s02_bg = add_color(preset["shots"]["SHOT_02"]["comp_bg_hex"], 60)
        filter_parts.append(f"[{s02_bg}:v][{s02_2d}:v]overlay=0:0:format=rgb[b02]")
        filter_parts.append(f"[b02][{s02_3d}:v]overlay=0:0:format=rgb,setsar=1[v_02]")

        # --- SHOT_03 (f120..f191, 72f) : #EAE4DC -> 2D -> 3D RGBA -> Aperture D2 ---
        s03_3d = add_seq(renders_root / "SHOT_03/SHOT_03_f%03d.png", 120)
        s03_2d = add_seq(svg_root / "SHOT_03/SHOT_03_2d_f%03d.png", 120)
        s03_ap = add_seq(svg_root / "SHOT_03_aperture/SHOT_03_ap_f%03d.png", 120)
        s03_bg = add_color(preset["shots"]["SHOT_03"]["comp_bg_hex"], 72)
        filter_parts.append(f"[{s03_bg}:v][{s03_2d}:v]overlay=0:0:format=rgb[b03a]")
        filter_parts.append(f"[b03a][{s03_3d}:v]overlay=0:0:format=rgb[b03b]")
        filter_parts.append(f"[b03b][{s03_ap}:v]overlay=0:0:format=rgb,setsar=1[v_03]")

        # --- SHOT_04B (f192..f251, 60f) : #EAE4DC -> 2D -> 3D RGBA ---
        s04_3d = add_seq(renders_root / "SHOT_04B/SHOT_04B_f%03d.png", 192)
        s04_2d = add_seq(svg_root / "SHOT_04B/SHOT_04B_2d_f%03d.png", 192)
        s04_bg = add_color(preset["shots"]["SHOT_04B"]["comp_bg_hex"], 60)
        filter_parts.append(f"[{s04_bg}:v][{s04_2d}:v]overlay=0:0:format=rgb[b04]")
        filter_parts.append(f"[b04][{s04_3d}:v]overlay=0:0:format=rgb,setsar=1[c04]")

        # --- SHOT_05 (f252..f311, 60f) : #EAE4DC -> 2D -> 3D (+ D8 fade si Cycles) ---
        s05_3d = add_seq(renders_root / "SHOT_05/SHOT_05_f%03d.png", 252)
        s05_2d = add_seq(svg_root / "SHOT_05/SHOT_05_2d_f%03d.png", 252)
        s05_bg = add_color(preset["shots"]["SHOT_05"]["comp_bg_hex"], 60)
        ov05 = rpl.get_shot_profile_override(preset, "SHOT_05", args.profile)
        fade_cfg = ov05.get("shadow_alpha_fade", {})
        filter_parts.append(f"[{s05_bg}:v][{s05_2d}:v]overlay=0:0:format=rgb[b05]")
        if fade_cfg.get("enabled"):
            x0_n, x1_n = float(fade_cfg["x0_norm"]), float(fade_cfg["x1_norm"])
            dx_n = x1_n - x0_n
            expr = (
                f"if(lte(X,{x0_n:.4f}*W),alpha(X,Y),"
                f"if(gte(X,{x1_n:.4f}*W),0,"
                f"alpha(X,Y)*0.5*(1+cos(PI*(X-{x0_n:.4f}*W)/({dx_n:.4f}*W)))))"
            )
            filter_parts.append(f"[{s05_3d}:v]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{expr}'[s05_3d_faded]")
            filter_parts.append("[b05][s05_3d_faded]overlay=0:0:format=rgb,setsar=1[c05]")
        else:
            filter_parts.append(f"[b05][{s05_3d}:v]overlay=0:0:format=rgb,setsar=1[c05]")

        # --- D1 Direct Split-Wipe (f247..f256 : 10 frames) ---
        # c04 : 60f (local 0..59 <-> global 192..251)
        # c05 : 60f (local 0..59 <-> global 252..311)
        # Pour couvrir f247..f256 (10 frames), on prolonge c04 de 5 frames (f251) et on précède c05 de 5 frames (f252).
        a1_msk = add_seq(svg_root / "Transition_A1/A1_mask_f%03d.png", 247)
        a1_bld = add_seq(svg_root / "Transition_A1/A1_blade_f%03d.png", 247)

        filter_parts.append("[c04]tpad=stop_mode=clone:stop=5,split=2[c04_a][c04_b]")
        filter_parts.append("[c04_a]trim=start_frame=0:end_frame=55,setpts=N/(24*TB)[v_04_head]")
        filter_parts.append("[c04_b]trim=start_frame=55:end_frame=65,setpts=N/(24*TB)[tr_04]")

        filter_parts.append("[c05]tpad=start_mode=clone:start=5,split=2[c05_a][c05_b]")
        filter_parts.append("[c05_a]trim=start_frame=0:end_frame=10,setpts=N/(24*TB)[tr_05]")
        filter_parts.append("[c05_b]trim=start_frame=10:end_frame=65,setpts=N/(24*TB)[v_05_tail]")

        filter_parts.append(f"[tr_05][{a1_msk}:v]alphamerge[tr_05_masked]")
        filter_parts.append("[tr_04][tr_05_masked]overlay=0:0:format=rgb[tr_wipe_base]")
        filter_parts.append(f"[tr_wipe_base][{a1_bld}:v]overlay=0:0:format=rgb,setsar=1[v_tr_a1]")

        # Concat finale : 60 + 60 + 72 + 55 + 10 + 55 = 312 frames exactes
        filter_parts.append("[v_01][v_02][v_03][v_04_head][v_tr_a1][v_05_tail]concat=n=6:v=1:a=0[vout]")

        # Audio
        cmd.extend(["-i", str(norm_wav)])
        idx_audio = in_idx

        cmd.extend([
            "-filter_complex", ";".join(filter_parts),
            "-map", "[vout]", "-map", f"{idx_audio}:a",
            "-c:v", comp_cfg["video_codec"],
            "-crf", str(comp_cfg["crf"]),
            "-preset", comp_cfg["preset"],
            "-pix_fmt", comp_cfg["pix_fmt"],
            "-c:a", comp_cfg["audio_codec"],
            "-b:a", comp_cfg["audio_bitrate"],
            "-shortest",
            str(out_mp4),
        ])

        t0 = time.perf_counter()
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        dt_export = round(time.perf_counter() - t0, 3)

    v_probe = probe_video(out_mp4)
    if v_probe["nb_frames"] != 312 or v_probe["nb_read_frames"] != 312:
        raise RuntimeError(f"Erreur compte frames FFprobe : attendu 312, obtenu {v_probe}")

    report = {
        "mission": "13A-R4",
        "profile": args.profile,
        "output_video": str(out_mp4),
        "export_s": dt_export,
        "audio": audio_info,
        "ffprobe": v_probe,
    }
    out_m = metrics_dir / f"assembly_{args.profile}_r4_metrics.json"
    out_m.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
