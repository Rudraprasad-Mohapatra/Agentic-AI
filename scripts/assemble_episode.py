#!/usr/bin/env python3
"""
scripts/assemble_episode.py
Advanced Multi-Cut Production Assembly Script for Hanuman Chalisa Cinematic Series.
Features:
  - Supports multi-shot B-roll storyboards (14-22 dynamic cuts per episode).
  - Normalizes clips to 1080x1920 (30fps) with centered 16:9 widescreen letterbox.
  - Generates ASS & SRT subtitles with mobile safe-zone margins (Top: Y=330, Bottom: Y=1480).
  - Enforces Spacing: 0 for 100% intact Devanagari ligatures (no dotted circle glyphs).
  - Seamless film crossfades or dynamic fast-cuts between B-roll shots.
  - Multi-track audio mixing: Voiceover (100%) + BGM (10%, looped) + optional Foley SFX.
  - Smart clip resolver: Matches exact file, pattern prefix, or slices parent clip if present.
"""

import os
import sys
import json
import shutil
import argparse
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_STORYBOARD = BASE_DIR / "episode_01_doha_1_take2.json"
RAW_CLIPS_DIR = BASE_DIR / "assets" / "raw_clips"
AUDIO_DIR = BASE_DIR / "assets" / "audio"
OUTPUT_DIR = BASE_DIR / "output"
TMP_DIR = OUTPUT_DIR / ".tmp_assembly"

VOICEOVER_FILE = AUDIO_DIR / "voiceover.mp3"
BGM_FILE = AUDIO_DIR / "tanpura_flute_bgm.mp3"
SFX_FILE = AUDIO_DIR / "foley_sfx.mp3"
LOGO_FILE = BASE_DIR / "assets" / "nexora_channel_badge.png"
FINAL_OUTPUT_FILE = OUTPUT_DIR / "episode_01_doha_1_final.mp4"

SRT_FILE = OUTPUT_DIR / "episode_01_doha_1.srt"
ASS_FILE = OUTPUT_DIR / "episode_01_doha_1.ass"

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
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    shots = storyboard_data.get("shots", [])

    is_16x9 = (aspect_ratio == "16:9")
    is_exp = ("experiment" in sb_name.lower() or "hariharan" in sb_name.lower())

    if is_exp:
        srt_file = OUTPUT_DIR / ("episode_01_doha_1_hariharan_experiment_16x9.srt" if is_16x9 else "episode_01_doha_1_hariharan_experiment_9x16.srt")
        ass_file = OUTPUT_DIR / ("episode_01_doha_1_hariharan_experiment_16x9.ass" if is_16x9 else "episode_01_doha_1_hariharan_experiment_9x16.ass")
    else:
        srt_file = OUTPUT_DIR / ("episode_01_doha_1_16x9.srt" if is_16x9 else "episode_01_doha_1.srt")
        ass_file = OUTPUT_DIR / ("episode_01_doha_1_16x9.ass" if is_16x9 else "episode_01_doha_1.ass")

    # 1. Generate SRT File
    srt_lines = []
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

    # 2. Generate ASS File (16:9 landscape: 1920x1080 | 9:16 vertical: 1080x1920)
    if is_16x9:
        ass_header = r"""[Script Info]
Title: Hanuman Chalisa Episode 1 Subtitles (16:9 Landscape)
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: TopVerse,Nirmala UI,32,&H0037AFD4,&H00000000,&H000A0E14,&H80000000,0,0,0,0,100,100,0,0,1,2,1,8,100,100,45,1
Style: BottomSub,Nirmala UI,28,&H00FFFFFF,&H00000000,&H000A0E14,&H80000000,0,0,0,0,100,100,0,0,1,2,1,2,80,80,55,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    else:
        ass_header = r"""[Script Info]
Title: Hanuman Chalisa Episode 1 Subtitles (9:16 Vertical)
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: TopVerse,Nirmala UI,38,&H0037AFD4,&H00000000,&H000A0E14,&H80000000,0,0,0,0,100,100,0,0,1,2,1,8,70,70,330,1
Style: BottomSub,Nirmala UI,30,&H00FFFFFF,&H00000000,&H000A0E14,&H80000000,0,0,0,0,100,100,0,0,1,2,1,2,60,60,380,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass_events = []
    current_sec = 0.0
    for s in shots:
        dur = float(s.get("duration", 2.5))
        start_str = format_ass_timestamp(current_sec)
        end_str = format_ass_timestamp(current_sec + dur)
        current_sec += dur

        top_verse = s.get("lyric_devanagari", "").replace("—", "-").replace("–", "-").replace("\n", r"\N")
        h_sub = s.get("subtitle_hindi", "").replace("—", "-").replace("–", "-")
        e_sub = s.get("subtitle_english", "").replace("—", "-").replace("–", "-")
        bottom_text = rf"{{\b1\c&HFFFFFF&}}{h_sub}\N{{\b0\c&HE0E0E0&}}{e_sub}"

        # Top Verse line
        ass_events.append(
            f"Dialogue: 0,{start_str},{end_str},TopVerse,,0,0,0,,{{\\c&H37AFD4&}}{top_verse}"
        )
        # Bottom Subtitle line
        ass_events.append(
            f"Dialogue: 0,{start_str},{end_str},BottomSub,,0,0,0,,{bottom_text}"
        )

    full_ass = ass_header + "\n".join(ass_events) + "\n"
    ass_file.write_text(full_ass, encoding="utf-8")
    print(f"[✓] Generated ASS subtitle file [{aspect_ratio}]: {ass_file}")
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
    """Finds exact multi-cut clip, matches parent beat clip, or creates an atmospheric placeholder."""
    shot_id = shot.get("id", f"{idx:02d}")
    default_filename = shot.get("file", f"{shot_id}.mp4")
    parent_beat = shot.get("parent_beat", shot_id[:2])
    target_dur = float(shot.get("duration", 2.5))

    # 1. Exact match
    exact = RAW_CLIPS_DIR / default_filename
    if exact.exists():
        return exact

    # 2. Glob match for shot_id (e.g. 01a_*.mp4)
    matches = list(RAW_CLIPS_DIR.glob(f"{shot_id}*.mp4"))
    if matches:
        return sorted(matches)[0]

    # 3. Parent beat match (e.g. if 01a.mp4 is missing but 01_Camera...mp4 exists, use parent!)
    parent_matches = list(RAW_CLIPS_DIR.glob(f"{parent_beat}*.mp4"))
    if parent_matches:
        parent_clip = sorted(parent_matches)[0]
        # Slice or slow parent to match
        sliced_clip = TMP_DIR / f"sliced_{shot_id}.mp4"
        if not sliced_clip.exists():
            print(f"[i] Using parent beat clip '{parent_clip.name}' for Shot {shot_id} ({target_dur:.2f}s)")
            p_dur = get_clip_duration(parent_clip)
            # Offset based on letter suffix (a=0s, b=1s, c=2s, d=3s)
            offset = 0.0
            if len(shot_id) > 2 and shot_id[2].isalpha():
                offset = (ord(shot_id[2].lower()) - ord('a')) * 1.2
                if offset + target_dur > p_dur:
                    offset = max(0.0, p_dur - target_dur)

            cmd = [
                "ffmpeg", "-y",
                "-ss", f"{offset:.2f}",
                "-i", str(parent_clip),
                "-t", f"{target_dur:.3f}",
                "-c:v", "libx264",
                "-an",
                str(sliced_clip)
            ]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if sliced_clip.exists():
                return sliced_clip

    # 4. Atmospheric placeholder if raw AI clip not yet rendered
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

def normalize_and_concat_clips(storyboard_data: dict, aspect_ratio: str = "9:16") -> Path:
    """
    Normalizes multi-cut clips to either 16:9 widescreen (1920x1080) or 9:16 vertical (1080x1920).
    Supports fast cutting (0.35s micro-dissolves) between B-roll shots.
    """
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    shots = storyboard_data.get("shots", [])
    N = len(shots)
    XFADE_DUR = 0.35  # Tighter, faster cuts for viral pacing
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
        raw_dur = get_clip_duration(raw_clip)

        if raw_dur > 0 and raw_dur < req_dur:
            slow_factor = req_dur / raw_dur
            setpts_filter = f"setpts={slow_factor:.4f}*PTS,"
        else:
            setpts_filter = ""

        if is_16x9:
            vf_chain = (
                f"{setpts_filter}"
                "tpad=stop_mode=clone:stop=-1,"
                "scale=1920:1080:force_original_aspect_ratio=increase,"
                "crop=1920:1080,"
                "fps=30,setsar=1"
            )
        else:
            vf_chain = (
                f"{setpts_filter}"
                "tpad=stop_mode=clone:stop=-1,"
                "scale=1080:608:force_original_aspect_ratio=increase,"
                "crop=1080:608,"
                "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,"
                "fps=30,setsar=1"
            )

        cmd = [
            "ffmpeg", "-y",
            "-i", str(raw_clip),
            "-vf", vf_chain,
            "-t", f"{req_dur:.3f}",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-an",
            str(norm_clip)
        ]
        run_cmd(cmd, f"Normalizing Shot {shot_id} [{aspect_tag}] ({req_dur:.2f}s)")
        normalized_files.append(norm_clip)

    # Multi-clip crossfade transitions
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

def burn_subtitles_and_mix_audio(video_path: Path, total_duration: float, aspect_ratio: str = "9:16", ass_path: Path = None, sb_name: str = "") -> Path:
    """Burns ASS subtitles, overlays transparent channel logo bug to conceal AI watermark, and mixes audio tracks."""
    is_exp = ("experiment" in sb_name.lower() or "hariharan" in sb_name.lower())
    vo_file = (AUDIO_DIR / "voiceover_hariharan_experiment.mp3") if is_exp else VOICEOVER_FILE

    vo_exists = vo_file.exists()
    bgm_exists = BGM_FILE.exists()
    sfx_exists = SFX_FILE.exists()
    logo_exists = LOGO_FILE.exists()

    is_16x9 = (aspect_ratio == "16:9")
    if is_exp:
        final_output_file = OUTPUT_DIR / ("episode_01_doha_1_hariharan_experiment_16x9.mp4" if is_16x9 else "episode_01_doha_1_hariharan_experiment_9x16.mp4")
    else:
        final_output_file = OUTPUT_DIR / ("episode_01_doha_1_16x9_final.mp4" if is_16x9 else "episode_01_doha_1_final.mp4")

    if ass_path is None:
        if is_exp:
            ass_path = OUTPUT_DIR / ("episode_01_doha_1_hariharan_experiment_16x9.ass" if is_16x9 else "episode_01_doha_1_hariharan_experiment_9x16.ass")
        else:
            ass_path = OUTPUT_DIR / ("episode_01_doha_1_16x9.ass" if is_16x9 else "episode_01_doha_1.ass")

    if vo_exists:
        print(f"[✓] Found voiceover track: {vo_file.name}")
    if bgm_exists:
        print(f"[✓] Found background music track: {BGM_FILE.name}")
    if sfx_exists:
        print(f"[✓] Found Foley SFX track: {SFX_FILE.name}")
    if logo_exists:
        print(f"[✓] Found channel watermark badge: {LOGO_FILE.name}")

    ass_path_escaped = ass_path.resolve().as_posix().replace(":", r"\:")
    video_filter = f"ass='{ass_path_escaped}'"

    cmd = ["ffmpeg", "-y", "-i", str(video_path)]
    input_count = 1

    vo_idx = None
    bgm_idx = None
    if vo_exists and bgm_exists:
        cmd.extend(["-i", str(vo_file)])
        vo_idx = input_count
        input_count += 1

        cmd.extend(["-stream_loop", "-1", "-i", str(BGM_FILE)])
        bgm_idx = input_count
        input_count += 1

    logo_idx = None
    if logo_exists:
        cmd.extend(["-i", str(LOGO_FILE)])
        logo_idx = input_count
        input_count += 1

    filter_complex_parts = []

    # Video chain:
    # In 16:9 (1920x1080): Logo scaled to 125x125 at x=1730:y=805 covers the watermark in bottom right
    # In 9:16 (1080x1920): Logo scaled to 105x105 at x=955:y=1120 covers the watermark in active letterbox
    if logo_idx is not None:
        if is_16x9:
            video_chain = (
                f"[{logo_idx}:v]scale=125:125[logo];"
                f"[0:v][logo]overlay=x=1730:y=805[v_logo];"
                f"[v_logo]{video_filter}[v_out]"
            )
        else:
            video_chain = (
                f"[{logo_idx}:v]scale=105:105[logo];"
                f"[0:v][logo]overlay=x=955:y=1120[v_logo];"
                f"[v_logo]{video_filter}[v_out]"
            )
    else:
        video_chain = f"[0:v]{video_filter}[v_out]"
    filter_complex_parts.append(video_chain)

    # Audio chain
    if vo_idx is not None and bgm_idx is not None:
        fade_out_start = max(0.0, total_duration - 2.5)
        audio_chain = (
            f"[{vo_idx}:a]volume=1.05[vo];"
            f"[{bgm_idx}:a]volume=0.10,lowpass=f=5000,afade=t=in:ss=0:d=1.5,afade=t=out:st={fade_out_start:.2f}:d=2.5[bgm];"
            f"[vo][bgm]amix=inputs=2:duration=first:dropout_transition=2[a_out]"
        )
        filter_complex_parts.append(audio_chain)
        cmd.extend(["-filter_complex", ";".join(filter_complex_parts)])
        cmd.extend(["-map", "[v_out]", "-map", "[a_out]"])
        cmd.extend(["-c:a", "aac", "-b:a", "192k"])
    else:
        cmd.extend(["-filter_complex", ";".join(filter_complex_parts)])
        cmd.extend(["-map", "[v_out]"])

    cmd.extend([
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-t", str(total_duration),
        str(final_output_file)
    ])

    run_cmd(cmd, f"Rendering master video [{aspect_ratio}] with multi-cut B-roll, channel logo, and typography")
    print(f"\n[✓] Exported Master Video: {final_output_file}")
    return final_output_file

def assemble_aspect(storyboard_data: dict, total_dur: float, aspect: str, sb_name: str = "") -> Path:
    print(f"\n" + "=" * 65)
    print(f" >>> ASSEMBLING CINEMATIC FORMAT: {aspect} ({sb_name}) <<<")
    print("=" * 65)
    ass_path = generate_subtitles(storyboard_data, aspect_ratio=aspect, sb_name=sb_name)
    norm_video = normalize_and_concat_clips(storyboard_data, aspect_ratio=aspect)
    out_video = burn_subtitles_and_mix_audio(norm_video, total_dur, aspect_ratio=aspect, ass_path=ass_path, sb_name=sb_name)
    return out_video

def main():
    parser = argparse.ArgumentParser(description="Assemble multi-cut episode of Hanuman Chalisa Series")
    parser.add_argument("storyboard", nargs="?", default="episode_01_doha_1_take2.json", help="Storyboard JSON path")
    parser.add_argument("--aspect", choices=["9:16", "16:9", "both"], default="16:9", help="Export aspect ratio (default: 16:9)")
    args = parser.parse_args()

    sb_path = BASE_DIR / args.storyboard if not Path(args.storyboard).is_absolute() else Path(args.storyboard)
    if not sb_path.exists():
        sb_path = BASE_DIR / "episode_01_doha_1.json"

    with open(sb_path, "r", encoding="utf-8") as f:
        storyboard_data = json.load(f)

    total_dur = float(storyboard_data.get("episode", {}).get("total_duration_sec", 56.14))
    print("=" * 65)
    print(f" Assembling Episode with Cinematic Multi-Shot Architecture")
    print(f" Storyboard: {sb_path.name}")
    print(f" Total Cuts: {len(storyboard_data.get('shots', []))} | Runtime: {total_dur:.2f}s")
    print(f" Target Format(s): {args.aspect}")
    print("=" * 65)

    outputs = []
    if args.aspect in ["16:9", "both"]:
        outputs.append(assemble_aspect(storyboard_data, total_dur, "16:9", sb_name=sb_path.name))
    if args.aspect in ["9:16", "both"]:
        outputs.append(assemble_aspect(storyboard_data, total_dur, "9:16", sb_name=sb_path.name))

    shutil.rmtree(TMP_DIR, ignore_errors=True)
    print("\n" + "=" * 65)
    print(" SUCCESS! Multi-Cut Episode Assembled Successfully:")
    for out in outputs:
        print(f" -> {out}")
    print("=" * 65)

if __name__ == "__main__":
    main()
