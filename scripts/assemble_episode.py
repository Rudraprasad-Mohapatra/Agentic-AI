#!/usr/bin/env python3
"""
scripts/assemble_episode.py
Production assembly script for Hanuman Chalisa Cinematic Series.
Features:
  - Normalizes clips (01.mp4 - 06.mp4) to 1080x1920 (30fps) centered 16:9 inside deep dark frame.
  - Automatically generates output/episode_01_doha_1.srt and output/episode_01_doha_1.ass from storyboard.
  - Burns clean Devanagari verse text at the top and bilingual subtitles at the bottom.
  - Mixes optional voiceover.mp3 (100%) and tanpura_flute_bgm.mp3 (~14% volume, looped).
  - Skips missing audio tracks with clear notes instead of failing.
  - Exports output/episode_01_doha_1_final.mp4.
  - Optional '--generate-placeholders' flag to create test video clips if raw AI clips are not yet rendered.
"""

import os
import sys
import json
import shutil
import argparse
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STORYBOARD_FILE = BASE_DIR / "episode_01_doha_1.json"
RAW_CLIPS_DIR = BASE_DIR / "assets" / "raw_clips"
AUDIO_DIR = BASE_DIR / "assets" / "audio"
OUTPUT_DIR = BASE_DIR / "output"
TMP_DIR = OUTPUT_DIR / ".tmp_assembly"

VOICEOVER_FILE = AUDIO_DIR / "voiceover.mp3"
BGM_FILE = AUDIO_DIR / "tanpura_flute_bgm.mp3"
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

def generate_subtitles(storyboard_data: dict):
    """Generates both .srt and .ass subtitle files from episode storyboard."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    shots = storyboard_data.get("shots", [])

    # 1. Generate SRT File
    srt_lines = []
    current_sec = 0.0
    for idx, s in enumerate(shots, 1):
        dur = float(s.get("duration", 8))
        start_str = format_srt_timestamp(current_sec)
        end_str = format_srt_timestamp(current_sec + dur)
        current_sec += dur

        h_sub = s.get("subtitle_hindi", "")
        e_sub = s.get("subtitle_english", "")
        srt_lines.append(f"{idx}")
        srt_lines.append(f"{start_str} --> {end_str}")
        srt_lines.append(f"{h_sub}\n{e_sub}\n")

    SRT_FILE.write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"[✓] Generated SRT subtitle file: {SRT_FILE}")

    # 2. Generate ASS File (Advanced SubStation Alpha with mobile safe-zone margins and intact Indic shaping)
    # Safe zones:
    # TopVerse MarginV=330 places text at Y ~ 330-420, safely below iPhone Dynamic Island / Notch (0-240px)
    # and comfortably above 16:9 video frame start (Y=656).
    # BottomSub MarginV=380 places text at Y ~ 1480-1540, safely below video end (Y=1264)
    # and comfortably above Reels/TikTok/Shorts bottom controls & creator captions (Y >= 1600).
    # CRITICAL: Spacing must be 0 to allow HarfBuzz/libass to properly form Devanagari ligatures without dotted circles.
    ass_header = r"""[Script Info]
Title: Hanuman Chalisa Episode 1 Subtitles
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
        dur = float(s.get("duration", 8))
        start_str = format_ass_timestamp(current_sec)
        end_str = format_ass_timestamp(current_sec + dur)
        current_sec += dur

        top_verse = s.get("lyric_devanagari", "").replace("\n", r"\N")
        h_sub = s.get("subtitle_hindi", "")
        e_sub = s.get("subtitle_english", "")
        bottom_text = rf"{{\b1\c&HFFFFFF&}}{h_sub}\N{{\b0\c&HE0E0E0&}}{e_sub}"

        # Top Verse Dialogue line
        ass_events.append(
            f"Dialogue: 0,{start_str},{end_str},TopVerse,,0,0,0,,{{\\c&H37AFD4&}}{top_verse}"
        )
        # Bottom Subtitle Dialogue line
        ass_events.append(
            f"Dialogue: 0,{start_str},{end_str},BottomSub,,0,0,0,,{bottom_text}"
        )

    full_ass = ass_header + "\n".join(ass_events) + "\n"
    ASS_FILE.write_text(full_ass, encoding="utf-8")
    print(f"[✓] Generated ASS subtitle file with dual layout: {ASS_FILE}")

def create_placeholder_clips(storyboard_data: dict):
    """Generates test placeholder clips for all shots if raw AI clips are missing."""
    RAW_CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    shots = storyboard_data.get("shots", [])
    print("[i] Creating test placeholder clips in assets/raw_clips/...")

    # Atmospheric spiritual color tones (deep saffron, temple ochre, sacred bronze, amber, dawn indigo)
    colors = [
        "0x2b1704",  # Deep saffron dawn
        "0x3a2208",  # Temple golden brown
        "0x1f140e",  # Antique sacred bronze
        "0x2e1105",  # Devotional ochre
        "0x141b2b",  # Dawn indigo
        "0x241508"   # Twilight temple glow
    ]

    for idx, s in enumerate(shots):
        clip_path = RAW_CLIPS_DIR / s.get("file", f"{s.get('id')}.mp4")
        dur = s.get("duration", 8)
        color = colors[idx % len(colors)]

        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"color=c={color}:s=1920x1080:d={dur}:r=30",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-pix_fmt", "yuv420p",
            "-t", str(dur),
            str(clip_path)
        ]
        run_cmd(cmd, f"Generating placeholder {s.get('file')}")

    print("[✓] All placeholder clips created successfully.")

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

def find_raw_clip(shot_id: str, default_filename: str) -> Path | None:
    """Finds raw clip either by exact filename or by prefix pattern (e.g. 01_*.mp4)."""
    exact = RAW_CLIPS_DIR / default_filename
    if exact.exists():
        return exact
    matches = list(RAW_CLIPS_DIR.glob(f"{shot_id}*.mp4"))
    if not matches:
        matches = list(RAW_CLIPS_DIR.glob(f"shot_{shot_id}*.mp4"))
    if not matches:
        matches = [f for f in RAW_CLIPS_DIR.glob("*.mp4") if f.name.startswith(shot_id)]
    if matches:
        return sorted(matches)[0]
    return None

def normalize_and_concat_clips(storyboard_data: dict) -> Path:
    """
    Normalizes clips with film-style slow motion (setpts) and seamless cross-dissolves (xfade).
    - Slows clips down by matching target duration so motion remains continuous and slow-moving.
    - Centers 16:9 widescreen frame (and center-crops 9:16 vertical clips to 16:9).
    - Smoothly dissolves between shots with a 0.6s cinematic crossfade.
    """
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    shots = storyboard_data.get("shots", [])
    N = len(shots)
    XFADE_DUR = 0.6

    normalized_files = []
    clip_durations = []

    for idx, s in enumerate(shots):
        shot_id = s.get("id", "01")
        raw_clip = find_raw_clip(shot_id, s.get("file", f"{shot_id}.mp4"))
        if not raw_clip or not raw_clip.exists():
            raise FileNotFoundError(f"Clip for Shot {shot_id} not found in {RAW_CLIPS_DIR}")

        norm_clip = TMP_DIR / f"norm_{shot_id}.mp4"
        audio_dur = float(s.get("duration", 6))

        # First and last clip need + XFADE_DUR/2; middle clips need + XFADE_DUR
        if idx == 0 or idx == N - 1:
            req_dur = audio_dur + XFADE_DUR / 2.0
        else:
            req_dur = audio_dur + XFADE_DUR

        clip_durations.append(req_dur)
        raw_dur = get_clip_duration(raw_clip)

        # Dynamic slow-motion factor so clip plays continuously across entire audio length:
        if raw_dur > 0 and raw_dur < req_dur:
            slow_factor = req_dur / raw_dur
            print(f"[i] Slowing down {raw_clip.name} by {slow_factor:.2f}x ({raw_dur:.2f}s -> {req_dur:.2f}s) for smooth cinematic motion.")
            setpts_filter = f"setpts={slow_factor:.4f}*PTS,"
        else:
            setpts_filter = ""

        # Filter chain:
        # 1. Slow down if needed (setpts)
        # 2. tpad safety net
        # 3. Scale to fill 1080x608 (auto-crops 9:16 vertical clips to 16:9 widescreen)
        # 4. Crop center 1080x608
        # 5. Pad onto 1080x1920 black canvas centered (y=656)
        # 6. Normalize framerate to 30fps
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
        run_cmd(cmd, f"Rendering cinematic slow-motion clip for Shot {shot_id} ({req_dur:.2f}s)")
        normalized_files.append(norm_clip)

    # Multi-clip cinematic crossfade using xfade
    crossfaded_video = TMP_DIR / "crossfaded_video.mp4"
    cmd_xfade = ["ffmpeg", "-y"]
    for nf in normalized_files:
        cmd_xfade.extend(["-i", str(nf)])

    filter_complex_lines = []
    cum_dur = clip_durations[0]
    last_v = "0:v"

    for i in range(1, N):
        next_v = f"{i}:v"
        out_v = f"v_xfade_{i}" if i < N - 1 else "v_final"
        offset = cum_dur - XFADE_DUR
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
    run_cmd(cmd_xfade, "Assembling film-style cinematic crossfade transitions")
    return crossfaded_video

def burn_subtitles_and_mix_audio(video_path: Path, total_duration: float):
    """Burns ASS subtitles and mixes optional voiceover and BGM audio tracks."""
    vo_exists = VOICEOVER_FILE.exists()
    bgm_exists = BGM_FILE.exists()

    if not vo_exists:
        print(f"[i] Note: Voiceover track '{VOICEOVER_FILE.name}' not found. Skipping voiceover track.")
    else:
        print(f"[✓] Found voiceover track: {VOICEOVER_FILE.name}")

    if not bgm_exists:
        print(f"[i] Note: Background music '{BGM_FILE.name}' not found. Skipping background music track.")
    else:
        print(f"[✓] Found background music track: {BGM_FILE.name}")

    # Prepare subtitle filter with forward slash path escaping
    ass_path_escaped = ASS_FILE.resolve().as_posix().replace(":", r"\:")
    video_filter = f"ass='{ass_path_escaped}'"

    cmd = ["ffmpeg", "-y", "-i", str(video_path)]
    filter_complex_parts = []
    audio_map = []

    if vo_exists and bgm_exists:
        # Input 1: Voiceover, Input 2: Looped BGM with subtle volume (~10%), lowpass EQ, and smooth fade in/out
        cmd.extend([
            "-i", str(VOICEOVER_FILE),
            "-stream_loop", "-1", "-i", str(BGM_FILE)
        ])
        fade_out_start = max(0.0, total_duration - 2.5)
        filter_complex_parts.append(f"[0:v]{video_filter}[v_out]")
        filter_complex_parts.append(
            f"[1:a]volume=1.05[vo];"
            f"[2:a]volume=0.10,lowpass=f=5000,afade=t=in:ss=0:d=1.5,afade=t=out:st={fade_out_start:.2f}:d=2.5[bgm];"
            f"[vo][bgm]amix=inputs=2:duration=first:dropout_transition=2[a_out]"
        )
        cmd.extend(["-filter_complex", ";".join(filter_complex_parts)])
        cmd.extend(["-map", "[v_out]", "-map", "[a_out]"])
        cmd.extend(["-c:a", "aac", "-b:a", "192k"])

    elif vo_exists and not bgm_exists:
        # Only voiceover
        cmd.extend(["-i", str(VOICEOVER_FILE)])
        filter_complex_parts.append(f"[0:v]{video_filter}[v_out]")
        filter_complex_parts.append("[1:a]volume=1.0[a_out]")
        cmd.extend(["-filter_complex", ";".join(filter_complex_parts)])
        cmd.extend(["-map", "[v_out]", "-map", "[a_out]"])
        cmd.extend(["-c:a", "aac", "-b:a", "192k"])

    elif not vo_exists and bgm_exists:
        # Only BGM looped softly
        cmd.extend(["-stream_loop", "-1", "-i", str(BGM_FILE)])
        filter_complex_parts.append(f"[0:v]{video_filter}[v_out]")
        filter_complex_parts.append("[1:a]volume=0.14[a_out]")
        cmd.extend(["-filter_complex", ";".join(filter_complex_parts)])
        cmd.extend(["-map", "[v_out]", "-map", "[a_out]"])
        cmd.extend(["-c:a", "aac", "-b:a", "192k"])

    else:
        # Silent video (neither audio exists)
        print("[i] Note: Assembling video with silent audio track.")
        cmd.extend([
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"
        ])
        filter_complex_parts.append(f"[0:v]{video_filter}[v_out]")
        filter_complex_parts.append("[1:a]volume=1.0[a_out]")
        cmd.extend(["-filter_complex", ";".join(filter_complex_parts)])
        cmd.extend(["-map", "[v_out]", "-map", "[a_out]"])
        cmd.extend(["-c:a", "aac", "-b:a", "128k"])

    cmd.extend([
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-t", str(total_duration),
        str(FINAL_OUTPUT_FILE)
    ])

    run_cmd(cmd, "Rendering final master video with burned typography and mixed audio")
    print(f"\n[✓] Exported Master Video: {FINAL_OUTPUT_FILE}")

def clean_tmp():
    """Removes temporary working directory."""
    if TMP_DIR.exists():
        shutil.rmtree(TMP_DIR, ignore_errors=True)

def main():
    parser = argparse.ArgumentParser(description="Assemble Episode 1 of Hanuman Chalisa Series")
    parser.add_argument(
        "--generate-placeholders", action="store_true",
        help="Generate test video clips in assets/raw_clips/ if AI clips are missing"
    )
    parser.add_argument(
        "--keep-tmp", action="store_true",
        help="Keep temporary intermediate files for inspection"
    )
    args = parser.parse_args()

    if not STORYBOARD_FILE.exists():
        print(f"[!] Error: Storyboard file not found at: {STORYBOARD_FILE}")
        sys.exit(1)

    with open(STORYBOARD_FILE, "r", encoding="utf-8") as f:
        storyboard_data = json.load(f)

    shots = storyboard_data.get("shots", [])
    total_dur = float(storyboard_data.get("episode", {}).get("total_duration_sec", 46))

    # Check raw clips existence (by exact name or shot prefix e.g. 01_*.mp4)
    missing_clips = []
    for s in shots:
        shot_id = s.get("id", "01")
        clip_file = find_raw_clip(shot_id, s.get("file", f"{shot_id}.mp4"))
        if not clip_file or not clip_file.exists():
            missing_clips.append(f"Shot {shot_id} ({s.get('file')})")

    if missing_clips:
        if args.generate_placeholders:
            print(f"[i] Missing {len(missing_clips)} clips. Auto-generating placeholders as requested...")
            create_placeholder_clips(storyboard_data)
        else:
            print("[!] The following required raw video clips were not found in assets/raw_clips/:")
            for m in missing_clips:
                print(f"    - {m}")
            print("\n[i] TIP: To assemble immediately with test video placeholders, re-run with:")
            print("    python scripts/assemble_episode.py --generate-placeholders\n")
            sys.exit(1)

    # 1. Generate Subtitles (.srt and .ass)
    print("\n--- Step 1: Subtitle & Typography Generation ---")
    generate_subtitles(storyboard_data)

    # 2. Normalize and Concatenate Video Clips
    print("\n--- Step 2: Video Normalization & Concatenation ---")
    concat_video = normalize_and_concat_clips(storyboard_data)

    # 3. Burn Subtitles and Mix Audio
    print("\n--- Step 3: Audio Mixing & Final Master Assembly ---")
    burn_subtitles_and_mix_audio(concat_video, total_dur)

    if not args.keep_tmp:
        clean_tmp()

    print("\n========================================================")
    print(f" SUCCESS! Episode 1 final master assembled:")
    print(f" -> {FINAL_OUTPUT_FILE}")
    print("========================================================\n")

if __name__ == "__main__":
    main()
