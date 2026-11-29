#!/usr/bin/env python3
"""
scripts/create_episode.py
Automated Scaffolder for new episodes in the Hanuman Chalisa Series.
Usage:
  python scripts/create_episode.py 3 "chaupai_01" "जय हनुमान ज्ञान गुन सागर" "Ocean of Wisdom"
"""

import sys
import json
import argparse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
EPISODES_DIR = BASE_DIR / "episodes"

def create_episode(number: int, slug: str, title_hi: str, title_en: str):
    ep_name = f"episode_{number:02d}_{slug}"
    ep_dir = EPISODES_DIR / ep_name

    raw_clips = ep_dir / "raw_clips"
    audio_dir = ep_dir / "audio"
    docs_dir = ep_dir / "docs"
    exports_dir = ep_dir / "exports"

    for d in [raw_clips, audio_dir, docs_dir, exports_dir]:
        d.mkdir(parents=True, exist_ok=True)

    # 1. Storyboard template pre-linked with common series anchors
    sb_data = {
        "series_title": "हनुमान चालीसा रहस्य (Hanuman Chalisa Decoded)",
        "episode": {
            "number": number,
            "title_hindi": f"चौपाई {number - 2}: {title_hi}",
            "title_english": f"Chaupai {number - 2}: {title_en}",
            "chaupai_devanagari": f"{title_hi}...",
            "chaupai_transliteration": f"{title_en}...",
            "total_duration_sec": 60.0,
            "aspect_ratio": "9:16 (1080x1920 vertical reel, 16:9 widescreen letterbox)",
            "framerate": 30
        },
        "shots": [
            {
                "id": "01a",
                "parent_beat": "01",
                "duration": 2.50,
                "narration_script": f"{title_hi} (Sacred Chaupai Recitation)",
                "lyric_devanagari": f"{title_hi}...",
                "subtitle_hindi": f"{title_hi} - पावन चौपाई पाठ",
                "subtitle_english": f"{title_en} - Sacred Recitation",
                "shot_scale": "Establishing Altar Push-in (Frame 1 Hook)",
                "camera_vector": "Majestic slow dolly push forward into glowing sanctum",
                "file": "hook_hanuman_sanctum_pushin.mp4"
            },
            {
                "id": "09a",
                "parent_beat": "09",
                "duration": 3.15,
                "narration_script": "अगर यह अर्थ आपके दिल तक पहुँचा, तो इसे अपनों के साथ शेयर करें,",
                "lyric_devanagari": "अगला भाग: चौपाई २...",
                "subtitle_hindi": "अगर यह अर्थ आपके दिल तक पहुँचा, तो इसे अपनों के साथ शेयर करें,",
                "subtitle_english": "If this meaning touched your heart, share with loved ones,",
                "shot_scale": "Kinetic Temple Bell Tolling",
                "file": "outro_temple_bell_ghanta.mp4"
            },
            {
                "id": "09b",
                "parent_beat": "09",
                "duration": 3.15,
                "narration_script": "...और चैनल को सब्सक्राइब करें।",
                "lyric_devanagari": "अगला भाग: चौपाई २...",
                "subtitle_hindi": "...और चैनल को सब्सक्राइब करें।",
                "subtitle_english": "...and subscribe for upcoming Chaupais.",
                "shot_scale": "Twilight Courtyard Sea of Lamps",
                "file": "outro_temple_diyas_courtyard.mp4"
            },
            {
                "id": "09c",
                "parent_beat": "09",
                "duration": 2.56,
                "narration_script": "जय श्री राम!",
                "lyric_devanagari": "अगला भाग: चौपाई २...",
                "subtitle_hindi": "जय श्री राम! जय वीर हनुमान!",
                "subtitle_english": "Jai Shree Ram! Victory to Lord Hanuman!",
                "shot_scale": "Epic Skyward Temple Dhwaja",
                "file": "outro_saffron_flag_stars.mp4"
            }
        ]
    }
    sb_file = ep_dir / "storyboard.json"
    sb_file.write_text(json.dumps(sb_data, indent=2, ensure_ascii=False), encoding="utf-8")

    # 2. Voiceover script template
    vo_script = docs_dir / "voiceover_script.md"
    vo_script.write_text(
        f"# Episode {number:02d}: {title_hi}\n\n"
        f"## Sacred Verse\n"
        f"**{title_hi}**\n\n"
        f"## Narration Script (Storytelling Style)\n"
        f"चलिए, इस पावन चौपाई के गूढ़ अर्थ को समझते हैं...\n\n"
        f"अगर यह अर्थ आपके दिल तक पहुँचा, तो इसे अपनों के साथ शेयर करें और चैनल को सब्सक्राइब करें।\n"
        f"जय श्री राम!\n",
        encoding="utf-8"
    )

    # 3. Prompt sheet template
    prompts_file = docs_dir / "prompts_sheet.md"
    prompts_file.write_text(
        f"# Episode {number:02d}: AI Video Generation Prompts\n\n"
        f"## Character Consistency Anchor\n"
        f"Use the anchor prompt from `assets/common/characters/visual_bible.md` across all shots.\n\n"
        f"## New Shots Required:\n"
        f"- Add mid-section B-roll prompts here (Shots 02a to 08a).\n"
        f"- Frame 1 Hook (`hook_hanuman_sanctum_pushin.mp4`) and Outros (`outro_temple_bell_ghanta.mp4`, `outro_temple_diyas_courtyard.mp4`, `outro_saffron_flag_stars.mp4`) are automatically reused from `assets/common/clips/`.\n",
        encoding="utf-8"
    )

    print(f"\n[✓] Successfully scaffolded: {ep_name}")
    print(f"    - Storyboard: {sb_file.relative_to(BASE_DIR)}")
    print(f"    - Script:     {vo_script.relative_to(BASE_DIR)}")
    print(f"    - Prompts:    {prompts_file.relative_to(BASE_DIR)}")
    print(f"    - Raw Clips:  {raw_clips.relative_to(BASE_DIR)}")
    print(f"\nTo assemble this episode when ready:")
    print(f"  python scripts/assemble_episode.py {number} --aspect both")

def main():
    parser = argparse.ArgumentParser(description="Scaffold a new episode folder")
    parser.add_argument("number", type=int, help="Episode number (e.g. 3)")
    parser.add_argument("slug", type=str, help="Short slug (e.g. 'chaupai_01')")
    parser.add_argument("title_hi", type=str, help="Hindi title of verse")
    parser.add_argument("title_en", type=str, nargs="?", default="", help="English title of verse")
    args = parser.parse_args()

    create_episode(args.number, args.slug, args.title_hi, args.title_en or args.slug)

if __name__ == "__main__":
    main()
