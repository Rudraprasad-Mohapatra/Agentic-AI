#!/usr/bin/env python3
"""
scripts/generate_episode_docs.py
Reads episode_01_doha_1.json and assets/characters/visual_bible.md to generate:
  1. output/prompts_sheet.md — Copy-pasteable Keyframe and Motion Prompts for Google Flow / Veo
  2. output/voiceover_script.md — Professional recording script with timestamps & pause cues
"""

import os
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STORYBOARD_FILE = BASE_DIR / "episode_01_doha_1.json"
VISUAL_BIBLE_FILE = BASE_DIR / "assets" / "characters" / "visual_bible.md"
OUTPUT_DIR = BASE_DIR / "output"

def format_timestamp(seconds: float) -> str:
    m = int(seconds // 60)
    s = int(seconds % 60)
    return f"{m:02d}:{s:02d}"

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
    lines.append(f"# Production Prompts Sheet — {data.get('series_title', 'Hanuman Chalisa')}")
    lines.append(f"**Episode {episode.get('number', 1)}: {episode.get('title_hindi', '')} ({episode.get('title_english', '')})**\n")
    lines.append("> [!NOTE]")
    lines.append("> Optimized for **Google AI Pro (Imagen 3 / Google Flow)** for Keyframe generation and **Veo 2 / Google Flow** for Video Motion generation.")
    lines.append("> Standard Target: 16:9 widescreen cinematic frame (normalized into vertical canvas) or native 9:16 vertical reel.\n")

    lines.append("## Global Production Parameters")
    lines.append(f"- **Total Episode Duration:** {episode.get('total_duration_sec', 46)} seconds")
    lines.append(f"- **Framerate:** {episode.get('framerate', 30)} fps")
    lines.append("- **Aesthetic Style:** Warm spiritual realism, 3200K temple dawn lighting, 35mm anamorphic depth of field, authentic Vedic iconography.")
    lines.append("\n### Master Negative Prompt")
    lines.append("```text")
    lines.append(neg_prompt)
    lines.append("```\n")
    lines.append("---\n")

    lines.append("## Shot-by-Shot Generation Table\n")
    lines.append("| Shot ID | Target File | Duration | Verse Context | Motion Type |")
    lines.append("| :--- | :--- | :--- | :--- | :--- |")
    for s in shots:
        lyric_short = s.get('lyric_devanagari', '')
        if len(lyric_short) > 35:
            lyric_short = lyric_short[:32] + "..."
        lines.append(f"| Shot {s.get('id')} | `{s.get('file')}` | {s.get('duration')}s | {lyric_short} | {s.get('motion_prompt', '')[:40]}... |")
    lines.append("\n---\n")

    current_sec = 0.0
    for s in shots:
        dur = float(s.get('duration', 8))
        start_str = format_timestamp(current_sec)
        end_str = format_timestamp(current_sec + dur)
        current_sec += dur

        lines.append(f"### Shot {s.get('id')}: `{s.get('file')}` [{start_str} - {end_str}] ({int(dur)}s)")
        lines.append(f"**Devanagari Verse:** `{s.get('lyric_devanagari')}`  ")
        lines.append(f"**Word-by-Word Meaning:** {s.get('word_meaning')}  ")
        lines.append(f"**Voiceover Context:** *\"{s.get('narration_script')}\"*\n")

        lines.append("#### 1. Keyframe Prompt (Imagen 3 / Google AI Pro / Midjourney)")
        lines.append("```text")
        lines.append(s.get('keyframe_prompt', ''))
        lines.append("```\n")

        lines.append("#### 2. Video Motion Prompt (Veo 2 / Google Flow / Gen-3)")
        lines.append("```text")
        lines.append(s.get('motion_prompt', ''))
        lines.append("```\n")

        lines.append("#### 3. Recommended Workflow:")
        lines.append(f"1. Generate Keyframe using Prompt 1 with aspect ratio `16:9`.")
        lines.append(f"2. Pass generated keyframe image into Google Veo / Flow Image-to-Video.")
        lines.append(f"3. Input Motion Prompt 2, set duration to `{int(dur)}s` at 24fps or 30fps.")
        lines.append(f"4. Save final exported video as `assets/raw_clips/{s.get('file')}`.\n")
        lines.append("---\n")

    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[✓] Created prompts sheet: {output_path}")

def generate_voiceover_script(data: dict, output_path: Path):
    episode = data.get("episode", {})
    shots = data.get("shots", [])

    lines = []
    lines.append(f"# Voiceover Recording Script — {data.get('series_title', 'Hanuman Chalisa')}")
    lines.append(f"**Episode {episode.get('number', 1)}: {episode.get('title_hindi', '')}**\n")
    lines.append("> [!TIP]")
    lines.append("> **Voice Actor Instructions:**")
    lines.append("> - **Tone:** Warm, deep, introspective, reverent, conversational yet authoritative spiritual guide (like an elder monk or wise storyteller).")
    lines.append("> - **Pacing:** Calm and measured (~110-120 words per minute). Let consonants breathe; avoid rushing.")
    lines.append("> - **Microphone Setup:** Keep distance 10-15 cm with a pop filter; avoid room reverb; speak directly from the chest/diaphragm.")
    lines.append(f"> - **Target Audio File:** Export as `assets/audio/voiceover.mp3` at 44.1kHz or 48kHz stereo, 192kbps.\n")

    lines.append("## Full Doha Invocational Recitation")
    lines.append(f"```text\n{episode.get('doha_devanagari', '')}\n```")
    lines.append(f"*(Transliteration: {episode.get('doha_transliteration', '')})*\n")
    lines.append("---\n")

    lines.append("## Shot-by-Shot Studio Recording Cue Sheet\n")

    current_sec = 0.0
    for idx, s in enumerate(shots, 1):
        dur = float(s.get('duration', 8))
        start_str = format_timestamp(current_sec)
        end_str = format_timestamp(current_sec + dur)
        current_sec += dur

        lines.append(f"### [Time: {start_str} - {end_str}] | Shot {s.get('id')} ({int(dur)} seconds)")
        lines.append(f"- **Chanted Verse:** `{s.get('lyric_devanagari')}`")
        lines.append(f"- **Word Meaning:** {s.get('word_meaning')}")
        lines.append(f"- **Hindi Narration (Read Out Loud):**")
        lines.append(f"> **\"{s.get('narration_script')}\"**")
        lines.append(f"- **English Translation (Reference / Subtitles):**")
        lines.append(f"> *\"{s.get('subtitle_english', '')}\"*")
        lines.append(f"- **Pacing & Pronunciation Notes:**")
        if s.get('id') == "01":
            lines.append("  - *Hook style:* Start with an intriguing, warm question. Pause slightly (0.4s) after 'वरदान से नहीं'.")
        elif s.get('id') == "02":
            lines.append("  - *Pronunciation:* Pronounce 'सरोज' softly ('Sarōj'), 'रज' with a soft 'j' ('Raja'). Emphasize 'संजीवनी' with reverence.")
        elif s.get('id') == "03":
            lines.append("  - *Pronunciation:* 'मुकुरु' ('Mukuru' - meaning mirror). Maintain contemplative, gentle tone on 'दर्पण चमकता है'.")
        elif s.get('id') == "04":
            lines.append("  - *Pronunciation:* 'रघुबर' ('Raghubar'), 'बिमल' ('Bimala' - untainted/stainless). Voice should feel humble and devotional.")
        elif s.get('id') == "05":
            lines.append("  - *Cadence:* Clearly enunciate the four fruits: धर्म [pause 0.2s], अर्थ [pause 0.2s], काम [pause 0.2s], और परम मोक्ष.")
        elif s.get('id') == "06":
            lines.append("  - *CTA style:* Warm, inviting invitation to continue the journey in Part 2. Conclude with a resonant 'जय श्री राम!'")
        lines.append("")

    lines.append("---\n")
    lines.append(f"**Total Recording Duration:** ~{int(current_sec)} seconds. Leave 1.0 second room tone at start and end.")

    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[✓] Created voiceover script: {output_path}")

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if not STORYBOARD_FILE.exists():
        raise FileNotFoundError(f"Storyboard file not found at: {STORYBOARD_FILE}")
    if not VISUAL_BIBLE_FILE.exists():
        raise FileNotFoundError(f"Visual bible file not found at: {VISUAL_BIBLE_FILE}")

    with open(STORYBOARD_FILE, "r", encoding="utf-8") as f:
        storyboard_data = json.load(f)

    with open(VISUAL_BIBLE_FILE, "r", encoding="utf-8") as f:
        bible_content = f.read()

    prompts_output = OUTPUT_DIR / "prompts_sheet.md"
    vo_output = OUTPUT_DIR / "voiceover_script.md"

    generate_prompts_sheet(storyboard_data, bible_content, prompts_output)
    generate_voiceover_script(storyboard_data, vo_output)
    print("\n[✓] All episode production documentation successfully generated in output/")

if __name__ == "__main__":
    main()
