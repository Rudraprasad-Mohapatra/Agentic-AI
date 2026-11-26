#!/usr/bin/env python3
"""
scripts/generate_episode_docs.py
Reads episode storyboard JSON and assets/characters/visual_bible.md to generate:
  1. output/prompts_sheet.md — Copy-pasteable Keyframe and Motion Prompts for Google Flow / Veo 2 / Kling
  2. output/voiceover_script.md — Professional recording script with timestamps & pause cues
Supports custom storyboard path via CLI: python scripts/generate_episode_docs.py <storyboard.json>
"""

import os
import sys
import json
import re
import argparse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_STORYBOARD = BASE_DIR / "episode_01_doha_1_take2.json"
VISUAL_BIBLE_FILE = BASE_DIR / "assets" / "characters" / "visual_bible.md"
OUTPUT_DIR = BASE_DIR / "output"

def format_timestamp(seconds: float) -> str:
    m = int(seconds // 60)
    s = int(seconds % 60)
    cs = int(round((seconds - int(seconds)) * 10))
    return f"{m:02d}:{s:02d}.{cs}"

def extract_negative_prompt(bible_text: str) -> str:
    match = re.search(r"### Master Negative Prompt\s*```text\s*([^`]+)\s*```", bible_text)
    if match:
        return match.group(1).strip()
    return "cartoon, 3d animation, pixar style, angry expression, fangs, aggressive pose, modern clothing, western fantasy armor, plastic sheen, oversaturated neon, distorted anatomy, extra limbs, blurry textures, text watermark, low resolution, amateur video."

def generate_prompts_sheet(data: dict, bible_text: str, output_path: Path):
    neg_prompt = extract_negative_prompt(bible_text)
    episode = data.get("episode", {})
    shots = data.get("shots", [])

    lines = []
    lines.append(f"# 🎬 Cinematic Production Prompts Sheet — {data.get('series_title', 'Hanuman Chalisa')}")
    lines.append(f"**Episode {episode.get('number', 1)}: {episode.get('title_hindi', '')} ({episode.get('title_english', '')})**\n")
    lines.append("> [!IMPORTANT]")
    lines.append("> **Cinematic Director Standards (guidelines/CINEMATIC_DIRECTOR_FRAMEWORK.md):**")
    lines.append("> - Multi-cut coverage: 2–3 dynamic angles per verse beat (no stretched slow motion!).")
    lines.append("> - All clips generated at **native 24fps full speed** with physical texture (dust, smoke, grain).")
    lines.append("> - Generate Keyframe in **Google AI Pro (Imagen 3 / Midjourney)** at `16:9` widescreen.")
    lines.append("> - Animate Motion in **Google Veo 2 / Google Flow / Kling 1.5** using the camera vector prompts below.\n")

    lines.append("## Global Production Parameters")
    lines.append(f"- **Total Episode Duration:** {episode.get('total_duration_sec', 56.14)} seconds")
    lines.append(f"- **Total Shot Cuts:** {len(shots)} dynamic cinematic cuts")
    lines.append(f"- **Average Shot Length:** {sum(float(s.get('duration', 0)) for s in shots)/len(shots):.2f}s")
    lines.append(f"- **Canvas Format:** {episode.get('aspect_ratio', '9:16 (1080x1920 vertical reel, 16:9 widescreen letterbox)')}")
    lines.append(f"- **Framerate:** {episode.get('framerate', 30)} fps")
    lines.append("\n### Master Negative Prompt")
    lines.append("```text")
    lines.append(neg_prompt)
    lines.append("```\n")
    lines.append("---\n")

    lines.append("## Multi-Shot Generation Overview Table\n")
    lines.append("| Shot ID | Target File | Duration | Shot Scale & Vector | Verse Line |")
    lines.append("| :--- | :--- | :--- | :--- | :--- |")
    for s in shots:
        scale_vec = f"{s.get('shot_scale', '')} ({s.get('camera_vector', '')[:30]}...)"
        lyric_short = s.get('lyric_devanagari', '').splitlines()[0]
        if len(lyric_short) > 30:
            lyric_short = lyric_short[:27] + "..."
        lines.append(f"| **{s.get('id')}** | `{s.get('file')}` | **{s.get('duration')}s** | {scale_vec} | {lyric_short} |")
    lines.append("\n---\n")

    current_sec = 0.0
    for s in shots:
        dur = float(s.get('duration', 2.5))
        start_str = format_timestamp(current_sec)
        end_str = format_timestamp(current_sec + dur)
        current_sec += dur

        lines.append(f"### Shot {s.get('id')}: `{s.get('file')}` [{start_str} - {end_str}] ({dur:.2f}s)")
        lines.append(f"- **Shot Scale:** `{s.get('shot_scale', 'Cinematic Angle')}`  ")
        lines.append(f"- **Camera Kinematics Vector:** `{s.get('camera_vector', 'Dynamic Tracking')}`  ")
        lines.append(f"- **Top Verse Display:** `{s.get('lyric_devanagari', '').replace(chr(10), ' ')}`  ")
        lines.append(f"- **Subtitle Hindi:** `{s.get('subtitle_hindi', '')}`  ")
        lines.append(f"- **Subtitle English:** `{s.get('subtitle_english', '')}`\n")

        lines.append("#### 1. Keyframe Prompt (Imagen 3 / Google AI Pro / Midjourney / Flux)")
        lines.append("```text")
        lines.append(s.get('keyframe_prompt', '').strip())
        lines.append("```\n")

        lines.append("#### 2. Video Motion Prompt (Veo 2 / Google Flow / Kling 1.5 / Runway Gen-3)")
        lines.append("```text")
        lines.append(s.get('motion_prompt', '').strip())
        lines.append("```\n")

        lines.append("#### 3. Save Location:")
        lines.append(f"`assets/raw_clips/{s.get('file')}`\n")
        lines.append("---\n")

    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[✓] Created production prompts sheet: {output_path}")

def generate_voiceover_script(data: dict, output_path: Path):
    episode = data.get("episode", {})
    shots = data.get("shots", [])

    lines = []
    lines.append(f"# Voiceover Recording Script — {data.get('series_title', 'Hanuman Chalisa')}")
    lines.append(f"**Episode {episode.get('number', 1)}: {episode.get('title_hindi', '')}**\n")
    lines.append("> [!TIP]")
    lines.append("> **Narrator Delivery Guidelines:**")
    lines.append("> - **Tone:** Warm, deep, natural storytelling flow. Avoid robotic staccato pauses.")
    lines.append("> - **Pacing:** Fluent natural conversational Hindi (~120 words/min).")
    lines.append(f"> - **Target Master Audio:** `assets/audio/voiceover.mp3` ({episode.get('total_duration_sec')}s)\n")

    lines.append("## Full Doha Invocational Recitation")
    lines.append(f"```text\n{episode.get('doha_devanagari', '')}\n```\n---\n")

    # Group shots by parent beat for clear recording
    beats = {}
    for s in shots:
        b = s.get("parent_beat", s.get("id"))
        beats.setdefault(b, []).append(s)

    lines.append("## Narrative Beat Recording Cue Sheet\n")
    current_sec = 0.0
    for beat_id, beat_shots in beats.items():
        beat_dur = sum(float(s.get("duration", 0)) for s in beat_shots)
        start_str = format_timestamp(current_sec)
        end_str = format_timestamp(current_sec + beat_dur)
        current_sec += beat_dur

        first = beat_shots[0]
        shot_files = ", ".join(f"`{s.get('file')}`" for s in beat_shots)

        lines.append(f"### [Beat {beat_id}] Time: [{start_str} - {end_str}] ({beat_dur:.2f}s)")
        lines.append(f"- **Visual Cuts Covered ({len(beat_shots)} angles):** {shot_files}")
        lines.append(f"- **Top Verse Text:** `{first.get('lyric_devanagari', '').replace(chr(10), ' ')}`")
        lines.append(f"- **Spoken Narration (Voiceover Line):**")
        lines.append(f"> **\"{first.get('narration_script')}\"**")
        lines.append(f"- **English Translation (Subtitles):**")
        lines.append(f"> *\"{first.get('subtitle_english', '')}\"*\n")

    lines.append("---\n")
    lines.append(f"**Total Master Duration:** ~{current_sec:.2f} seconds.")

    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[✓] Created voiceover script: {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Generate episode prompts sheet and voiceover cue sheets")
    parser.add_argument("storyboard", nargs="?", default="episode_01_doha_1_take2.json", help="Storyboard JSON path")
    args = parser.parse_args()

    sb_path = BASE_DIR / args.storyboard if not Path(args.storyboard).is_absolute() else Path(args.storyboard)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if not sb_path.exists():
        # Fallback to standard
        sb_path = BASE_DIR / "episode_01_doha_1.json"
        if not sb_path.exists():
            raise FileNotFoundError(f"Storyboard not found at: {sb_path}")

    if not VISUAL_BIBLE_FILE.exists():
        raise FileNotFoundError(f"Visual bible not found at: {VISUAL_BIBLE_FILE}")

    with open(sb_path, "r", encoding="utf-8") as f:
        storyboard_data = json.load(f)

    with open(VISUAL_BIBLE_FILE, "r", encoding="utf-8") as f:
        bible_content = f.read()

    suffix = "_take2" if "take2" in sb_path.name else ""
    prompts_output = OUTPUT_DIR / f"prompts_sheet{suffix}.md"
    vo_output = OUTPUT_DIR / f"voiceover_script{suffix}.md"

    generate_prompts_sheet(storyboard_data, bible_content, prompts_output)
    generate_voiceover_script(storyboard_data, vo_output)
    print(f"\n[✓] Generated documentation for '{sb_path.name}' in output/")

if __name__ == "__main__":
    main()
