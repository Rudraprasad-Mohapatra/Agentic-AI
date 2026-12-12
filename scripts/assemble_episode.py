#!/usr/bin/env python3
"""
scripts/assemble_episode.py
Advanced Modular Multi-Cut Production Assembly Script for Hanuman Chalisa Cinematic Series.

Supports:
  1. Modular Episodic Architecture:
     - episodes/episode_01_doha_1/
     - episodes/episode_02_doha_2/
     - episodes/episode_03_chaupai_01/ ... up to Episode 43!
  2. Smart Asset Resolver:
     - Checks episode's local raw_clips/ first.
     - Automatically falls back to assets/common/clips/ for recurring visual anchors
       (Hook: Hanuman sanctum push-in, Outro: Ghanta bell, Courtyard diyas, Saffron flag).
     - Resolves BGM from assets/common/audio/ (Tanpura Flute) and branding from assets/common/branding/.
     - Full backward compatibility with root storyboard JSON files and legacy assets/raw_clips/.
  3. Formats:
     - 16:9 Widescreen Landscape (1920x1080)
     - 9:16 Vertical Reel (1080x1920 with centered letterbox and mobile safe zones)
     - ASS & SRT dual-bilingual subtitles with intact Devanagari ligatures.
"""

import os
import sys
import json
import shutil
import argparse
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Centralized common asset directories
ASSETS_DIR = BASE_DIR / "assets"
COMMON_DIR = ASSETS_DIR / "common"
COMMON_CLIPS_DIR = COMMON_DIR / "clips"
COMMON_AUDIO_DIR = COMMON_DIR / "audio"
COMMON_BRANDING_DIR = COMMON_DIR / "branding"

# Legacy paths (guaranteed fallback)
LEGACY_RAW_CLIPS_DIR = ASSETS_DIR / "raw_clips"
LEGACY_AUDIO_DIR = ASSETS_DIR / "audio"
LEGACY_OUTPUT_DIR = BASE_DIR / "output"
DEFAULT_TMP_DIR = BASE_DIR / "output" / ".tmp_assembly"

DEFAULT_BGM_FILE = COMMON_AUDIO_DIR / "tanpura_flute_bgm.mp3"
if not DEFAULT_BGM_FILE.exists():
    DEFAULT_BGM_FILE = LEGACY_AUDIO_DIR / "tanpura_flute_bgm.mp3"

DEFAULT_LOGO_FILE = COMMON_BRANDING_DIR / "nexora_channel_badge.png"
if not DEFAULT_LOGO_FILE.exists():
    DEFAULT_LOGO_FILE = ASSETS_DIR / "nexora_channel_badge.png"

# Active execution context (populated in main)
ACTIVE_EPISODE_DIR = None
ACTIVE_RAW_DIRS = []
ACTIVE_AUDIO_DIRS = []
ACTIVE_EXPORT_DIR = LEGACY_OUTPUT_DIR
TMP_DIR = DEFAULT_TMP_DIR

# Common filename aliases mapping
COMMON_ALIASES = {
    "hook_hanuman_sanctum_pushin.mp4": "01_Camera_pushing_into_temple_sanctum_hanuman_ji_inside.mp4",
    "01_Camera_pushing_into_temple_sanctum_hanuman_ji_inside.mp4": "hook_hanuman_sanctum_pushin.mp4",
    "outro_temple_bell_ghanta.mp4": "06a_temple_bell_tolling_dutch_angle.mp4",
    "06a_temple_bell_tolling_dutch_angle.mp4": "outro_temple_bell_ghanta.mp4",
    "outro_temple_diyas_courtyard.mp4": "06_Temple_diya_flame_flickering_46fa37c6.mp4",
    "06_Temple_diya_flame_flickering_46fa37c6.mp4": "outro_temple_diyas_courtyard.mp4",
    "outro_saffron_flag_stars.mp4": "ep2_09c_saffron_flag_twilight_stars.mp4",
    "ep2_09c_saffron_flag_twilight_stars.mp4": "outro_saffron_flag_stars.mp4",
}

def run_cmd(cmd, desc=""):
    """Runs a shell command via subprocess and checks return code."""
    if desc:
        print(f"[>] {desc}...")
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
    if result.returncode != 0:
        print(f"[!] Command failed: {' '.join(str(c) for c in cmd)}")
        print(f"[!] Error output:\n{result.stderr}")
        raise RuntimeError(f"FFmpeg command failed with code {result.returncode}")
    return result

def format_srt_timestamp(seconds: float) -> str:
    millis = int(round((seconds - int(seconds)) * 1000))
    s = int(seconds)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d},{millis:03d}"

def format_ass_timestamp(seconds: float) -> str:
    cs = int(round((seconds - int(seconds)) * 100))
    s = int(seconds)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"

def generate_subtitles(storyboard_data: dict, aspect_ratio: str = "9:16", sb_name: str = ""):
    """Generates both .srt and .ass subtitle files from episode storyboard for given aspect ratio."""
    ACTIVE_EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    shots = storyboard_data.get("shots", [])
    custom_subtitles = storyboard_data.get("subtitles", [])

    is_16x9 = (aspect_ratio == "16:9")
    aspect_tag = "16x9" if is_16x9 else "9x16"
    sb_stem = Path(sb_name).stem if sb_name else "episode"

    srt_file = ACTIVE_EXPORT_DIR / f"{sb_stem}_{aspect_tag}.srt"
    ass_file = ACTIVE_EXPORT_DIR / f"{sb_stem}_{aspect_tag}.ass"

    # 1. Generate SRT File
    srt_lines = []
    if custom_subtitles:
        for idx, sub in enumerate(custom_subtitles, 1):
            st = float(sub.get("start", 0.0))
            et = float(sub.get("end", st + 2.5))
            start_str = format_srt_timestamp(st)
            end_str = format_srt_timestamp(et)
            h_sub = sub.get("subtitle_hindi", "").replace("—", "-").replace("–", "-")
            e_sub = sub.get("subtitle_english", "").replace("—", "-").replace("–", "-")
            srt_lines.append(f"{idx}")
            srt_lines.append(f"{start_str} --> {end_str}")
            srt_lines.append(f"{h_sub}\n{e_sub}\n")
    else:
        current_sec = 0.0
        for idx, s in enumerate(shots, 1):
            dur = float(s.get("duration", 2.5))
            start_str = format_srt_timestamp(current_sec)
            end_str = format_srt_timestamp(current_sec + dur)
            current_sec += dur

            h_sub = s.get("subtitle_hindi", "").replace("—", "-").replace("–", "-")
            e_sub = s.get("subtitle_english", "").replace("—", "-").replace("–", "-")
            srt_lines.append(f"{idx}")
            srt_lines.append(f"{start_str} --> {end_str}")
            srt_lines.append(f"{h_sub}\n{e_sub}\n")

    srt_file.write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"[✓] Generated SRT subtitle file [{aspect_ratio}]: {srt_file}")

    # Also mirror to legacy output directory if running inside an episode folder
    if ACTIVE_EXPORT_DIR != LEGACY_OUTPUT_DIR:
        LEGACY_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(srt_file, LEGACY_OUTPUT_DIR / f"{sb_stem}_{aspect_tag}.srt")

    # 2. Generate ASS File
    if is_16x9:
        ass_header = r"""[Script Info]
Title: Hanuman Chalisa Subtitles (16:9 Landscape)
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.601
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,32,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,2.5,1.5,2,30,30,30,1
Style: DohaTop,Arial,44,&H0000D7FF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,3.5,2,8,40,40,35,1
Style: HindiBottom,Arial,38,&H0000FFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,3.0,2.0,2,40,40,45,1
Style: EnglishTrans,Arial,26,&H00E0E0E0,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,2.5,1.5,2,40,40,15,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    else:
        ass_header = r"""[Script Info]
Title: Hanuman Chalisa Subtitles (9:16 Vertical Safe Zones)
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.601
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,36,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,2.5,1.5,2,40,40,40,1
Style: DohaTop,Arial,48,&H0000D7FF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,4.0,2.5,8,50,50,245,1
Style: HindiBottom,Arial,42,&H0000FFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,3.5,2.5,8,55,55,355,1
Style: EnglishTrans,Arial,29,&H00E0E0E0,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,2.5,2.0,8,55,55,485,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    events = []
    if custom_subtitles:
        for sub in custom_subtitles:
            st = float(sub.get("start", 0.0))
            et = float(sub.get("end", st + 2.5))
            st_str = format_ass_timestamp(st)
            et_str = format_ass_timestamp(et)

            top_verse = sub.get("lyric_devanagari", "").replace("—", "-").replace("–", "-")
            h_sub = sub.get("subtitle_hindi", "").replace("—", "-").replace("–", "-")
            e_sub = sub.get("subtitle_english", "").replace("—", "-").replace("–", "-")

            if top_verse:
                events.append(f"Dialogue: 0,{st_str},{et_str},DohaTop,,0,0,0,,{top_verse}")
            if h_sub:
                events.append(f"Dialogue: 1,{st_str},{et_str},HindiBottom,,0,0,0,,{h_sub}")
            if e_sub:
                events.append(f"Dialogue: 0,{st_str},{et_str},EnglishTrans,,0,0,0,,{e_sub}")
    else:
        current_sec = 0.0
        for s in shots:
            dur = float(s.get("duration", 2.5))
            st_str = format_ass_timestamp(current_sec)
            et_str = format_ass_timestamp(current_sec + dur)
            current_sec += dur

            doha_line = s.get("lyric_devanagari", "").replace("—", "-").replace("–", "-")
            h_sub = s.get("subtitle_hindi", "").replace("—", "-").replace("–", "-")
            e_sub = s.get("subtitle_english", "").replace("—", "-").replace("–", "-")

            if doha_line:
                events.append(f"Dialogue: 0,{st_str},{et_str},DohaTop,,0,0,0,,{doha_line}")
            if h_sub:
                events.append(f"Dialogue: 1,{st_str},{et_str},HindiBottom,,0,0,0,,{h_sub}")
            if e_sub:
                events.append(f"Dialogue: 0,{st_str},{et_str},EnglishTrans,,0,0,0,,{e_sub}")

    ass_content = ass_header + "\n".join(events) + "\n"
    ass_file.write_text(ass_content, encoding="utf-8")
    print(f"[✓] Generated ASS subtitle file [{aspect_ratio}]: {ass_file}")

    if ACTIVE_EXPORT_DIR != LEGACY_OUTPUT_DIR:
        shutil.copy2(ass_file, LEGACY_OUTPUT_DIR / f"{sb_stem}_{aspect_tag}.ass")

    return ass_file

def get_clip_duration(file_path: Path) -> float:
    """Measures clip duration in seconds using ffprobe."""
    try:
        cmd = [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(file_path)
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return float(res.stdout.strip())
    except Exception:
        return 0.0

def find_or_create_clip(shot: dict, idx: int) -> Path:
    """
    Finds exact clip using Multi-Tier Smart Resolution:
      Tier 1: Episode-specific raw_clips/ folder.
      Tier 2: assets/common/clips/ for series anchors (Hanuman sanctum, Ghanta, Courtyard Diyas, Flag).
      Tier 3: assets/raw_clips/ (legacy flat folder fallback).
      Tier 4: Common alias translation.
      Tier 5: Glob pattern match.
      Tier 6: Atmospheric placeholder fallback.
    """
    shot_id = shot.get("id", f"{idx:02d}")
    default_filename = shot.get("file", f"{shot_id}.mp4")
    exist_src_name = shot.get("existing_source_file", "")
    target_dur = float(shot.get("duration", 2.5))

    candidate_filenames = [default_filename]
    if default_filename in COMMON_ALIASES:
        candidate_filenames.append(COMMON_ALIASES[default_filename])
    if exist_src_name:
        candidate_filenames.append(exist_src_name)
        if exist_src_name in COMMON_ALIASES:
            candidate_filenames.append(COMMON_ALIASES[exist_src_name])

    # 1. Search candidate directories for exact filenames
    for raw_dir in ACTIVE_RAW_DIRS:
        if not raw_dir.exists():
            continue
        for fn in candidate_filenames:
            cand = raw_dir / fn
            if cand.exists():
                return cand

    # 2. Search candidate directories using glob for shot_id
    for raw_dir in ACTIVE_RAW_DIRS:
        if not raw_dir.exists():
            continue
        matches = list(raw_dir.glob(f"*{shot_id}*.mp4"))
        if matches:
            return sorted(matches)[0]

    # 3. Atmospheric placeholder if clip is not yet rendered
    placeholder_clip = TMP_DIR / f"ph_{shot_id}.mp4"
    if not placeholder_clip.exists():
        colors = ["0x2b1704", "0x3a2208", "0x1f140e", "0x2e1105", "0x141b2b", "0x241508"]
        col = colors[idx % len(colors)]
        print(f"[i] Generating atmospheric test placeholder for Shot {shot_id} ({target_dur:.2f}s)")
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"color=c={col}:s=1920x1080:d={target_dur}:r=30",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-pix_fmt", "yuv420p",
            "-t", str(target_dur),
            str(placeholder_clip)
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return placeholder_clip

def normalize_and_concat_clips(storyboard_data: dict, aspect_ratio: str = "9:16", fullscreen_9x16: bool = False) -> Path:
    """Normalizes multi-cut clips to either 16:9 widescreen or 9:16 vertical (letterbox or full-screen) and crossfades them."""
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    shots = storyboard_data.get("shots", [])
    N = len(shots)
    XFADE_DUR = 0.35
    is_16x9 = (aspect_ratio == "16:9")
    aspect_tag = "16x9" if is_16x9 else "9x16"

    normalized_files = []
    clip_durations = []

    for idx, s in enumerate(shots):
        shot_id = s.get("id", f"{idx:02d}")
        raw_clip = find_or_create_clip(s, idx)
        norm_clip = TMP_DIR / f"norm_{shot_id}_{aspect_tag}.mp4"
        req_dur = float(s.get("duration", 2.5))

        if idx == 0 or idx == N - 1:
            req_dur += XFADE_DUR / 2.0
        else:
            req_dur += XFADE_DUR

        clip_durations.append(req_dur)
        start_offset = float(s.get("start_offset", 0.0))
        raw_dur = max(0.2, get_clip_duration(raw_clip) - start_offset)

        fit_dur = bool(s.get("fit_duration", False))
        if raw_dur > 0 and (raw_dur < req_dur or fit_dur):
            slow_factor = req_dur / raw_dur
            setpts_filter = f"setpts={slow_factor:.4f}*PTS,"
        else:
            setpts_filter = ""

        enhance_gold = bool(s.get("enhance_gold", False))
        gold_filter = ",eq=contrast=1.05:saturation=1.16,colorbalance=rs=0.05:gs=0.02:bs=-0.04,unsharp=5:5:0.6" if enhance_gold else ""

        if is_16x9:
            vf_chain = (
                f"{setpts_filter}"
                "tpad=stop_mode=clone:stop=-1,"
                "scale=1920:1080:force_original_aspect_ratio=increase,"
                f"crop=1920:1080{gold_filter},"
                "fps=30,setsar=1"
            )
        elif fullscreen_9x16:
            crop_x_off = int(s.get("crop_x_offset", 0))
            zoom_enh = bool(s.get("zoom_enhance", False))
            if zoom_enh:
                zoom_filter = (
                    f"scale='trunc(iw*(1+0.07*t/{req_dur:.3f})/2)*2':"
                    f"'trunc(ih*(1+0.07*t/{req_dur:.3f})/2)*2':eval=frame,"
                )
            else:
                zoom_filter = ""
            vf_chain = (
                f"{setpts_filter}"
                "tpad=stop_mode=clone:stop=-1,"
                "scale=1080:1920:force_original_aspect_ratio=increase,"
                f"{zoom_filter}"
                f"crop=1080:1920:'max(0,min(iw-1080,(iw-1080)/2+{crop_x_off}))':'max(0,min(ih-1920,(ih-1920)/2))'"
                f"{gold_filter},"
                "fps=30,setsar=1"
            )
        else:
            vf_chain = (
                f"{setpts_filter}"
                "tpad=stop_mode=clone:stop=-1,"
                "scale=1080:608:force_original_aspect_ratio=increase,"
                "crop=1080:608,"
                f"pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black{gold_filter},"
                "fps=30,setsar=1"
            )

        cmd = ["ffmpeg", "-y"]
        if start_offset > 0:
            cmd.extend(["-ss", f"{start_offset:.3f}"])
        cmd.extend([
            "-i", str(raw_clip),
            "-vf", vf_chain,
            "-t", f"{req_dur:.3f}",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-an",
            str(norm_clip)
        ])
        run_cmd(cmd, f"Normalizing Shot {shot_id} [{aspect_tag}] ({req_dur:.2f}s)")
        normalized_files.append(norm_clip)

    crossfaded_video = TMP_DIR / f"crossfaded_video_{aspect_tag}.mp4"
    cmd_xfade = ["ffmpeg", "-y"]
    for nf in normalized_files:
        cmd_xfade.extend(["-i", str(nf)])

    filter_complex_lines = []
    cum_dur = clip_durations[0]
    last_v = "0:v"

    for i in range(1, N):
        next_v = f"{i}:v"
        out_v = f"v_xfade_{i}" if i < N - 1 else "v_final"
        offset = max(0.0, cum_dur - XFADE_DUR)
        filter_complex_lines.append(
            f"[{last_v}][{next_v}]xfade=transition=fade:duration={XFADE_DUR}:offset={offset:.3f}[{out_v}]"
        )
        cum_dur = offset + clip_durations[i]
        last_v = out_v

    cmd_xfade.extend([
        "-filter_complex", ";".join(filter_complex_lines),
        "-map", f"[{last_v}]",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        str(crossfaded_video)
    ])
    run_cmd(cmd_xfade, f"Assembling {N} cinematic B-roll transitions [{aspect_tag}]")
    return crossfaded_video

def resolve_voiceover_track(sb_stem: str, storyboard_data: dict = None) -> Path:
    """Smart voiceover resolution across active episode and audio directories."""
    # 0. Check explicit field in storyboard
    if storyboard_data:
        explicit_audio = (
            storyboard_data.get("audio") or 
            storyboard_data.get("audio_file") or 
            storyboard_data.get("episode", {}).get("audio_file")
        )
        if explicit_audio:
            for a_dir in ACTIVE_AUDIO_DIRS:
                cand = a_dir / explicit_audio
                if cand.exists():
                    return cand

    # 1. Episode local audio directory check (prioritize any local episode audio file)
    if ACTIVE_AUDIO_DIRS:
        ep_audio_dir = ACTIVE_AUDIO_DIRS[0]
        if ep_audio_dir.exists():
            audio_files = list(ep_audio_dir.glob("*.mp3")) + list(ep_audio_dir.glob("*.wav"))
            if audio_files:
                for af in audio_files:
                    if any(kw in af.name.lower() for kw in ["chaupai", "voiceover", "narration", "master"]):
                        return af
                return audio_files[0]

    candidates = [
        f"voiceover_{sb_stem}.mp3",
        "voiceover.mp3",
        "voiceover_master.mp3"
    ]
    if "02" in sb_stem or "doha_2" in sb_stem:
        candidates.insert(0, "voiceover_episode_02_hariharan.mp3")

    for a_dir in ACTIVE_AUDIO_DIRS:
        if not a_dir.exists():
            continue
        for c in candidates:
            cand = a_dir / c
            if cand.exists():
                return cand

    # Default fallback
    return LEGACY_AUDIO_DIR / "voiceover.mp3"

def burn_subtitles_and_mix_audio(video_path: Path, total_duration: float, aspect_ratio: str = "9:16", ass_path: Path = None, sb_name: str = "", use_bgm: bool = True, storyboard_data: dict = None, burn_subs: bool = True, fullscreen_9x16: bool = False) -> Path:
    """Optionally burns ASS subtitles, channel watermark badge, and mixes authentic Tanpura-Flute BGM."""
    sb_stem = Path(sb_name).stem if sb_name else "episode"
    is_16x9 = (aspect_ratio == "16:9")
    aspect_tag = "16x9" if is_16x9 else "9x16"

    vo_file = resolve_voiceover_track(sb_stem, storyboard_data)
    vo_exists = vo_file.exists()
    bgm_exists = DEFAULT_BGM_FILE.exists()
    logo_file = DEFAULT_LOGO_FILE
    logo_exists = logo_file.exists()

    final_output_file = ACTIVE_EXPORT_DIR / f"{sb_stem}_{aspect_tag}.mp4"

    if ass_path is None:
        ass_path = ACTIVE_EXPORT_DIR / f"{sb_stem}_{aspect_tag}.ass"

    if vo_exists:
        print(f"[✓] Found voiceover track: {vo_file.name}")
    if use_bgm and bgm_exists:
        print(f"[✓] Background music enabled: {DEFAULT_BGM_FILE.name}")
    else:
        print(f"[✓] Pure Voiceover Mode (No Background Music)")
    if logo_exists:
        print(f"[✓] Found channel watermark badge: {logo_file.name}")

    if burn_subs and ass_path is not None and ass_path.exists():
        ass_path_escaped = ass_path.resolve().as_posix().replace(":", r"\:")
        video_filter = f"ass='{ass_path_escaped}'"
        print(f"[✓] Subtitles enabled: {ass_path.name}")
    else:
        video_filter = ""
        print(f"[✓] Clean Visual Mode (No Subtitles)")

    cmd = ["ffmpeg", "-y", "-i", str(video_path)]
    input_count = 1

    vo_idx = None
    bgm_idx = None
    if vo_exists:
        cmd.extend(["-i", str(vo_file)])
        vo_idx = input_count
        input_count += 1

    if use_bgm and bgm_exists:
        cmd.extend(["-stream_loop", "-1", "-i", str(DEFAULT_BGM_FILE)])
        bgm_idx = input_count
        input_count += 1

    logo_idx = None
    if logo_exists:
        cmd.extend(["-i", str(logo_file)])
        logo_idx = input_count
        input_count += 1

    filter_complex_parts = []

    # Watermark bug overlay + optional subtitles
    if logo_idx is not None:
        if is_16x9:
            sub_tail = f";[v_logo]{video_filter}[v_out]" if video_filter else ""
            out_lbl = "v_logo" if not video_filter else "v_out"
            if video_filter:
                video_chain = (
                    f"[0:v]delogo=x=1688:y=848:w=160:h=150[v_clean];"
                    f"[{logo_idx}:v]scale=190:190[logo];"
                    f"[v_clean][logo]overlay=x=1680:y=822[v_logo]"
                    f"{sub_tail}"
                )
            else:
                video_chain = (
                    f"[0:v]delogo=x=1688:y=848:w=160:h=150[v_clean];"
                    f"[{logo_idx}:v]scale=190:190[logo];"
                    f"[v_clean][logo]overlay=x=1680:y=822[v_out]"
                )
        elif fullscreen_9x16:
            # Top-right clean safe placement for edge-to-edge 9:16 Reels/Shorts
            if video_filter:
                video_chain = (
                    f"[{logo_idx}:v]scale=92:92[logo];"
                    f"[0:v][logo]overlay=x=950:y=160[v_logo];"
                    f"[v_logo]{video_filter}[v_out]"
                )
            else:
                video_chain = (
                    f"[{logo_idx}:v]scale=92:92[logo];"
                    f"[0:v][logo]overlay=x=950:y=160[v_out]"
                )
        else:
            if video_filter:
                video_chain = (
                    f"[{logo_idx}:v]scale=105:105[logo];"
                    f"[0:v][logo]overlay=x=955:y=1120[v_logo];"
                    f"[v_logo]{video_filter}[v_out]"
                )
            else:
                video_chain = (
                    f"[{logo_idx}:v]scale=105:105[logo];"
                    f"[0:v][logo]overlay=x=955:y=1120[v_out]"
                )
    else:
        video_chain = f"[0:v]{video_filter}[v_out]" if video_filter else "[0:v]null[v_out]"
    filter_complex_parts.append(video_chain)

    # Audio chain (Tanpura-Flute BGM subtle mix)
    if vo_idx is not None and bgm_idx is not None:
        fade_out_start = max(0.0, total_duration - 2.5)
        audio_chain = (
            f"[{vo_idx}:a]volume=1.05[vo];"
            f"[{bgm_idx}:a]volume=0.12,lowpass=f=5000,afade=t=in:ss=0:d=1.5,afade=t=out:st={fade_out_start:.2f}:d=2.5[bgm];"
            f"[vo][bgm]amix=inputs=2:duration=first:dropout_transition=2[a_out]"
        )
        filter_complex_parts.append(audio_chain)
        cmd.extend(["-filter_complex", ";".join(filter_complex_parts)])
        cmd.extend(["-map", "[v_out]", "-map", "[a_out]"])
        cmd.extend(["-c:a", "aac", "-b:a", "320k"])
    elif vo_idx is not None:
        cmd.extend(["-filter_complex", ";".join(filter_complex_parts)])
        cmd.extend(["-map", "[v_out]", "-map", f"{vo_idx}:a"])
        cmd.extend(["-c:a", "aac", "-b:a", "320k"])
    else:
        cmd.extend(["-filter_complex", ";".join(filter_complex_parts)])
        cmd.extend(["-map", "[v_out]"])

    crf_val = "23" if is_16x9 else "20"
    cmd.extend([
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", crf_val,
        "-pix_fmt", "yuv420p",
        "-t", str(total_duration),
        str(final_output_file)
    ])

    run_cmd(cmd, f"Rendering master video [{aspect_ratio}] with multi-cut B-roll, channel logo, and typography")
    print(f"\n[✓] Exported Master Video: {final_output_file}")

    # Mirror to legacy output directory if running inside an episode folder
    if ACTIVE_EXPORT_DIR != LEGACY_OUTPUT_DIR:
        LEGACY_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(final_output_file, LEGACY_OUTPUT_DIR / f"{sb_stem}_{aspect_tag}.mp4")

    return final_output_file

def assemble_aspect(storyboard_data: dict, total_dur: float, aspect: str, sb_name: str = "", use_bgm: bool = True, burn_subs: bool = True, fullscreen_9x16: bool = False) -> Path:
    print(f"\n" + "=" * 65)
    print(f" >>> ASSEMBLING CINEMATIC FORMAT: {aspect} ({sb_name}) <<<")
    print("=" * 65)
    ass_path = generate_subtitles(storyboard_data, aspect_ratio=aspect, sb_name=sb_name) if burn_subs else None
    norm_video = normalize_and_concat_clips(storyboard_data, aspect_ratio=aspect, fullscreen_9x16=fullscreen_9x16)
    out_video = burn_subtitles_and_mix_audio(norm_video, total_dur, aspect_ratio=aspect, ass_path=ass_path, sb_name=sb_name, use_bgm=use_bgm, storyboard_data=storyboard_data, burn_subs=burn_subs, fullscreen_9x16=fullscreen_9x16)
    return out_video

def resolve_target_storyboard(target: str) -> tuple[Path, Path]:
    """
    Resolves target argument into a storyboard JSON Path and optional episode directory Path.
    Supports:
      - Episode Number: '1', '2', '3'
      - Episode Folder: 'episodes/episode_01_doha_1'
      - JSON file: 'episode_02_doha_2_hariharan.json'
    """
    # 1. Number shortcut
    if target.isdigit():
        num = int(target)
        matches = list((BASE_DIR / "episodes").glob(f"episode_{num:02d}*"))
        if matches:
            ep_dir = matches[0]
            sb_file = ep_dir / "storyboard.json"
            if not sb_file.exists():
                sb_jsons = list(ep_dir.glob("*.json"))
                if sb_jsons:
                    sb_file = sb_jsons[0]
            return sb_file, ep_dir

    # 2. Episode directory path
    p = Path(target)
    if not p.is_absolute():
        p = BASE_DIR / target

    if p.is_dir():
        sb_file = p / "storyboard.json"
        if not sb_file.exists():
            sb_jsons = [f for f in p.glob("*.json") if "timings" not in f.name and "segment" not in f.name]
            if sb_jsons:
                sb_file = sb_jsons[0]
        return sb_file, p

    # 3. Direct JSON path
    if p.is_file():
        # Check if parent is an episode directory
        parent = p.parent
        if parent.name.startswith("episode_"):
            return p, parent
        return p, None

    # Fallback to default
    default_sb = BASE_DIR / "episode_02_doha_2_hariharan.json"
    if not default_sb.exists():
        default_sb = BASE_DIR / "episode_01_doha_1_take2.json"
    return default_sb, None

def main():
    global ACTIVE_EPISODE_DIR, ACTIVE_RAW_DIRS, ACTIVE_AUDIO_DIRS, ACTIVE_EXPORT_DIR, TMP_DIR

    parser = argparse.ArgumentParser(description="Assemble multi-cut episode of Hanuman Chalisa Series")
    parser.add_argument("target", nargs="?", default="2", help="Episode number ('1', '2'), folder ('episodes/episode_02_doha_2'), or JSON path")
    parser.add_argument("--aspect", choices=["9:16", "16:9", "both"], default="16:9", help="Export aspect ratio (default: 16:9)")
    parser.add_argument("--with-bgm", dest="with_bgm", action="store_true", default=True, help="Include background music (default: True)")
    parser.add_argument("--no-bgm", dest="with_bgm", action="store_false", help="Disable background music (pure voiceover only)")
    parser.add_argument("--fullscreen", dest="fullscreen", action="store_true", default=None, help="Full-screen edge-to-edge 9:16 vertical crop (no black bars)")
    parser.add_argument("--no-subs", dest="no_subs", action="store_true", default=None, help="Do not burn subtitles onto the video")
    args = parser.parse_args()

    sb_path, ep_dir = resolve_target_storyboard(args.target)
    if not sb_path.exists():
        print(f"[!] Storyboard file not found: {sb_path}")
        sys.exit(1)

    ACTIVE_EPISODE_DIR = ep_dir

    # Setup multi-tier search paths
    ACTIVE_RAW_DIRS = []
    ACTIVE_AUDIO_DIRS = []
    if ep_dir:
        ACTIVE_RAW_DIRS.append(ep_dir / "raw_clips")
        ACTIVE_AUDIO_DIRS.append(ep_dir / "audio")
        ACTIVE_EXPORT_DIR = ep_dir / "exports"
        TMP_DIR = ep_dir / "exports" / ".tmp_assembly"
    else:
        ACTIVE_EXPORT_DIR = LEGACY_OUTPUT_DIR
        TMP_DIR = DEFAULT_TMP_DIR

    # Centralized common directories & legacy fallbacks
    ACTIVE_RAW_DIRS.append(COMMON_CLIPS_DIR)
    ACTIVE_RAW_DIRS.append(LEGACY_RAW_CLIPS_DIR)

    # Cross-episode reusable library fallback (episodes/*/raw_clips)
    for sib_raw in sorted((BASE_DIR / "episodes").glob("*/raw_clips")):
        if sib_raw not in ACTIVE_RAW_DIRS and sib_raw.is_dir():
            ACTIVE_RAW_DIRS.append(sib_raw)

    ACTIVE_AUDIO_DIRS.append(COMMON_AUDIO_DIR)
    ACTIVE_AUDIO_DIRS.append(LEGACY_AUDIO_DIR)

    storyboard_data = json.loads(sb_path.read_text(encoding="utf-8"))
    ep_meta = storyboard_data.get("episode", {})
    fullscreen_9x16 = bool(args.fullscreen if args.fullscreen is not None else ep_meta.get("fullscreen_9x16", False))
    burn_subs = bool((not args.no_subs) if args.no_subs is not None else ep_meta.get("burn_subtitles", True))
    shots = storyboard_data.get("shots", [])
    total_duration = sum(float(s.get("duration", 2.5)) for s in shots)
    sb_name = sb_path.stem

    print("=" * 65)
    print(" 🚀 Hanuman Chalisa Series Assembly Engine")
    print(f" Target Storyboard: {sb_path.name}")
    if ep_dir:
        print(f" Episode Folder:    {ep_dir.name}")
    print(f" Total Cuts:        {len(shots)} | Runtime: {total_duration:.2f}s")
    print(f" Export Format(s):  {args.aspect}" + (" (FULL-SCREEN 9:16)" if fullscreen_9x16 else ""))
    print(f" Subtitles:         {'ENABLED' if burn_subs else 'DISABLED (Pure Clean Visuals)'}")
    print(f" Background Music:  {'ENABLED (Episode 1 Tanpura-Flute)' if args.with_bgm else 'DISABLED (Pure Voiceover)'}")
    print("=" * 65)

    if args.aspect == "both":
        assemble_aspect(storyboard_data, total_duration, "16:9", sb_name=sb_name, use_bgm=args.with_bgm, burn_subs=burn_subs, fullscreen_9x16=fullscreen_9x16)
        assemble_aspect(storyboard_data, total_duration, "9:16", sb_name=sb_name, use_bgm=args.with_bgm, burn_subs=burn_subs, fullscreen_9x16=fullscreen_9x16)
    else:
        assemble_aspect(storyboard_data, total_duration, args.aspect, sb_name=sb_name, use_bgm=args.with_bgm, burn_subs=burn_subs, fullscreen_9x16=fullscreen_9x16)

    print("\n" + "=" * 65)
    print(" SUCCESS! Episode Assembled Successfully:")
    if args.aspect in ["16:9", "both"]:
        print(f" -> {ACTIVE_EXPORT_DIR / f'{sb_name}_16x9.mp4'}")
    if args.aspect in ["9:16", "both"]:
        print(f" -> {ACTIVE_EXPORT_DIR / f'{sb_name}_9x16.mp4'}")
    print("=" * 65)

if __name__ == "__main__":
    main()
