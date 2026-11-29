#!/usr/bin/env python3
"""
scripts/reorganize_architecture.py
Safely reorganizes the Hanuman Chalisa project into a scalable, modular episodic architecture:
- assets/common/ : shared hooks (Hanuman sanctum push-in), outros (Ghanta, Diyas, Flag), BGM, branding
- episodes/episode_01_doha_1/ : all Episode 1 assets, audio, clips, storyboard, exports
- episodes/episode_02_doha_2/ : all Episode 2 assets, audio, clips, storyboard, exports
- episodes/episode_03_chaupai_01/ : scaffolded template ready for Chaupai 1
"""

import os
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

COMMON_DIR = BASE_DIR / "assets" / "common"
COMMON_CLIPS = COMMON_DIR / "clips"
COMMON_AUDIO = COMMON_DIR / "audio"
COMMON_BRANDING = COMMON_DIR / "branding"
COMMON_CHARACTERS = COMMON_DIR / "characters"

EPISODES_DIR = BASE_DIR / "episodes"
EP1_DIR = EPISODES_DIR / "episode_01_doha_1"
EP2_DIR = EPISODES_DIR / "episode_02_doha_2"
EP3_DIR = EPISODES_DIR / "episode_03_chaupai_01"

def create_dirs():
    for d in [
        COMMON_CLIPS, COMMON_AUDIO, COMMON_BRANDING, COMMON_CHARACTERS,
        EP1_DIR / "raw_clips", EP1_DIR / "audio", EP1_DIR / "docs", EP1_DIR / "exports",
        EP2_DIR / "raw_clips", EP2_DIR / "audio", EP2_DIR / "docs", EP2_DIR / "exports",
        EP3_DIR / "raw_clips", EP3_DIR / "audio", EP3_DIR / "docs", EP3_DIR / "exports",
    ]:
        d.mkdir(parents=True, exist_ok=True)
    print("[✓] Directory hierarchy created.")

def copy_common_assets():
    # 1. Starting Screen of Hanuman ji (Frame 1 Hook)
    hook_clip = BASE_DIR / "assets" / "raw_clips" / "01_Camera_pushing_into_temple_sanctum_hanuman_ji_inside.mp4"
    if hook_clip.exists():
        shutil.copy2(hook_clip, COMMON_CLIPS / "01_Camera_pushing_into_temple_sanctum_hanuman_ji_inside.mp4")
        shutil.copy2(hook_clip, COMMON_CLIPS / "hook_hanuman_sanctum_pushin.mp4")
        print("[✓] Copied common hook: hook_hanuman_sanctum_pushin.mp4")

    # 2. Outro Screen 1: Ghanta (Temple Bell)
    ghanta_clip = BASE_DIR / "assets" / "raw_clips" / "06a_temple_bell_tolling_dutch_angle.mp4"
    if ghanta_clip.exists():
        shutil.copy2(ghanta_clip, COMMON_CLIPS / "06a_temple_bell_tolling_dutch_angle.mp4")
        shutil.copy2(ghanta_clip, COMMON_CLIPS / "outro_temple_bell_ghanta.mp4")
        print("[✓] Copied common outro: outro_temple_bell_ghanta.mp4")

    # 3. Outro Screen 2: Temple Courtyard Diyas
    diya_clip = BASE_DIR / "assets" / "raw_clips" / "06_Temple_diya_flame_flickering_46fa37c6.mp4"
    if diya_clip.exists():
        shutil.copy2(diya_clip, COMMON_CLIPS / "06_Temple_diya_flame_flickering_46fa37c6.mp4")
        shutil.copy2(diya_clip, COMMON_CLIPS / "outro_temple_diyas_courtyard.mp4")
        print("[✓] Copied common outro: outro_temple_diyas_courtyard.mp4")

    # 4. Outro Screen 3: Saffron Flag & Stars
    flag_clip = BASE_DIR / "assets" / "raw_clips" / "ep2_09c_saffron_flag_twilight_stars.mp4"
    if flag_clip.exists():
        shutil.copy2(flag_clip, COMMON_CLIPS / "ep2_09c_saffron_flag_twilight_stars.mp4")
        shutil.copy2(flag_clip, COMMON_CLIPS / "outro_saffron_flag_stars.mp4")
        print("[✓] Copied common outro: outro_saffron_flag_stars.mp4")

    # 5. Common Audio: Tanpura Flute BGM
    bgm_file = BASE_DIR / "assets" / "audio" / "tanpura_flute_bgm.mp3"
    if bgm_file.exists():
        shutil.copy2(bgm_file, COMMON_AUDIO / "tanpura_flute_bgm.mp3")
        print("[✓] Copied common audio: tanpura_flute_bgm.mp3")

    # 6. Common Branding: Nexora badge & cover photos
    logo_file = BASE_DIR / "assets" / "nexora_channel_badge.png"
    if logo_file.exists():
        shutil.copy2(logo_file, COMMON_BRANDING / "nexora_channel_badge.png")
        print("[✓] Copied common branding: nexora_channel_badge.png")

    cov_dir = BASE_DIR / "assets" / "cover_photos"
    if cov_dir.exists():
        for f in cov_dir.glob("*"):
            if f.is_file():
                shutil.copy2(f, COMMON_BRANDING / f.name)
        print("[✓] Copied cover photos to common branding.")

    # 7. Common Characters & Visual Bible
    char_dir = BASE_DIR / "assets" / "characters"
    if char_dir.exists():
        for f in char_dir.glob("*"):
            if f.is_file():
                shutil.copy2(f, COMMON_CHARACTERS / f.name)
        print("[✓] Copied character bible & reference photos to common characters.")

def organize_episode_01():
    print("\n--- Organizing Episode 01 (Doha 1) ---")
    # Storyboards
    for sb in ["episode_01_doha_1_take2.json", "episode_01_doha_1.json", "episode_01_doha_1_hariharan_experiment.json"]:
        src = BASE_DIR / sb
        if src.exists():
            shutil.copy2(src, EP1_DIR / sb)
            if sb == "episode_01_doha_1_take2.json":
                shutil.copy2(src, EP1_DIR / "storyboard.json")
    print("[✓] Copied Episode 1 storyboards.")

    # Audio
    for a in ["voiceover.mp3", "shot_01.mp3", "shot_02.mp3", "shot_03.mp3", "shot_04.mp3", "shot_05.mp3", "shot_06.mp3"]:
        src = BASE_DIR / "assets" / "audio" / a
        if src.exists():
            shutil.copy2(src, EP1_DIR / "audio" / a)
    print("[✓] Copied Episode 1 audio files.")

    # Docs
    for doc in ["prompts_sheet.md", "prompts_sheet_take2.md", "voiceover_script.md", "voiceover_script_take2.md"]:
        src = BASE_DIR / "output" / doc
        if src.exists():
            shutil.copy2(src, EP1_DIR / "docs" / doc)
    print("[✓] Copied Episode 1 production docs.")

    # Output exports
    for out_f in (BASE_DIR / "output").glob("episode_01*"):
        if out_f.is_file():
            shutil.copy2(out_f, EP1_DIR / "exports" / out_f.name)
    print("[✓] Copied Episode 1 exports.")

    # Ep1 Raw Clips
    ep1_clip_names = [
        "01a_ground_rush_temple_floor.mp4",
        "02a_misty_temple_pond_wide.mp4",
        "02c_swirling_golden_foot_dust.mp4",
        "02d_devotee_taking_dust_to_forehead.mp4",
        "02_Lotus_petals_and_glowing_dust_90c23e31.mp4",
        "03a_clouded_dusty_bronze_mirror.mp4",
        "03c_devotee_looking_into_clean_mirror.mp4",
        "03_Pollen_cleaning_antique_bronze_m…_8e61dcb0.mp4",
        "04b_macro_folded_hands_rudraksha.mp4",
        "04c_ayodhya_temple_spires_sunrise.mp4",
        "04_God_Lord_Hanuman_looking_up_serenely_b0383910.mp4",
        "05b_macro_blazing_diya_embers.mp4",
        "05c_golden_blessing_light_devotee.mp4",
        "05_Glowing_sacred_symbols_orbit_a2fb7aeb.mp4"
    ]
    for c in ep1_clip_names:
        src = BASE_DIR / "assets" / "raw_clips" / c
        if src.exists():
            shutil.copy2(src, EP1_DIR / "raw_clips" / c)
    print(f"[✓] Copied {len(ep1_clip_names)} Episode 1 raw clips.")

def organize_episode_02():
    print("\n--- Organizing Episode 02 (Doha 2) ---")
    # Storyboard
    sb = BASE_DIR / "episode_02_doha_2_hariharan.json"
    if sb.exists():
        shutil.copy2(sb, EP2_DIR / "episode_02_doha_2_hariharan.json")
        shutil.copy2(sb, EP2_DIR / "storyboard.json")
    print("[✓] Copied Episode 2 storyboard.")

    # Audio
    for a in [
        "voiceover_episode_02_hariharan.mp3",
        "hariharan_doha2_line1.wav",
        "hariharan_doha2_line2.wav",
    ]:
        src = BASE_DIR / "assets" / "audio" / a
        if src.exists():
            shutil.copy2(src, EP2_DIR / "audio" / a)

    # ElevenLabs audio folder
    el_src = BASE_DIR / "assets" / "audio" / "elevenlabs"
    if el_src.exists():
        shutil.copytree(el_src, EP2_DIR / "audio" / "elevenlabs", dirs_exist_ok=True)

    # AI recitation folder
    ai_src = BASE_DIR / "assets" / "audio" / "ai_doha_recitation"
    if ai_src.exists():
        shutil.copytree(ai_src, EP2_DIR / "audio" / "ai_doha_recitation", dirs_exist_ok=True)
    print("[✓] Copied Episode 2 audio files and ElevenLabs/AI stems.")

    # Docs
    for doc in ["prompts_sheet_episode_02.md", "voiceover_script_episode_02.md", "episode_02_audio_timings.json", "narration_speech_segments.json"]:
        src = BASE_DIR / "output" / doc
        if src.exists():
            shutil.copy2(src, EP2_DIR / "docs" / doc)
    print("[✓] Copied Episode 2 production docs.")

    # Output exports
    for out_f in (BASE_DIR / "output").glob("episode_02*"):
        if out_f.is_file():
            shutil.copy2(out_f, EP2_DIR / "exports" / out_f.name)
    print("[✓] Copied Episode 2 exports.")

    # Ep2 Raw Clips
    ep2_clips = [
        "ep2_01b_macro_tulsi_mala_chanting.mp4",
        "ep2_01c_pavan_putra_celestial_wind_vortex.mp4",
        "ep2_02a_devotee_bowing_floor_surrender.mp4",
        "ep2_02c_single_diya_infinite_darkness.mp4",
        "ep2_02d_dissolving_shadow_of_human_ego.mp4",
        "ep2_03a_pavan_putra_wind_over_pilgrim.mp4",
        "ep2_03b_seeker_walking_through_mist.mp4",
        "ep2_04a_golden_gada_vajra_strength.mp4",
        "ep2_04c_sacred_palm_leaf_scriptures_vidya.mp4",
        "ep2_04d_yajna_fire_consuming_kalesa.mp4",
        "ep2_05b_warrior_monk_standing_resolute.mp4",
        "ep2_05c_macro_eye_reflecting_steady_flame.mp4",
        "ep2_05d_sunlight_illuminating_sacred_scroll.mp4",
        "ep2_06a_dark_storm_clouds_churning_kalesa.mp4",
        "ep2_06b_havan_flame_vaporizing_dark_smoke.mp4",
        "ep2_06c_crystal_water_droplet_calm_basin.mp4",
        "ep2_07a_material_gold_fading_in_shadow.mp4",
        "ep2_07b_pilgrim_walking_boldly_in_storm.mp4",
        "ep2_07c_hanuman_golden_protective_aura.mp4",
        "ep2_08a_hanuman_close_face_serene_grace.mp4",
        "ep2_09c_saffron_flag_twilight_stars.mp4"
    ]
    for c in ep2_clips:
        src = BASE_DIR / "assets" / "raw_clips" / c
        if src.exists():
            shutil.copy2(src, EP2_DIR / "raw_clips" / c)
    print(f"[✓] Copied {len(ep2_clips)} Episode 2 raw clips.")

def scaffold_episode_03():
    print("\n--- Scaffolding Template for Episode 03 (Chaupai 1) ---")
    template_storyboard = {
        "series_title": "हनुमान चालीसा रहस्य (Hanuman Chalisa Decoded)",
        "episode": {
            "number": 3,
            "title_hindi": "चौपाई १: जय हनुमान ज्ञान गुन सागर, जय कपीस तिहुँ लोक उजागर",
            "title_english": "Chaupai 1: Ocean of Wisdom and Virtues, Illuminator of the Three Worlds",
            "chaupai_devanagari": "जय हनुमान ज्ञान गुन सागर।\nजय कपीस तिहुँ लोक उजागर॥",
            "chaupai_transliteration": "Jaya Hanumāna Jñāna Guna Sāgara.\nJaya Kapīsa Tihu~ Loka Ujāgara.",
            "total_duration_sec": 60.0,
            "aspect_ratio": "9:16 (1080x1920 vertical reel, 16:9 widescreen letterbox)",
            "framerate": 30
        },
        "shots": [
            {
                "id": "01a",
                "parent_beat": "01",
                "duration": 2.50,
                "narration_script": "जय हनुमान ज्ञान गुन सागर (Devotional Recitation)",
                "lyric_devanagari": "जय हनुमान ज्ञान गुन सागर।",
                "subtitle_hindi": "जय हनुमान ज्ञान गुन सागर - अगाध ज्ञान और अनंत गुणों के महासागर",
                "subtitle_english": "Victory to Lord Hanuman, the boundless ocean of wisdom and divine virtues",
                "shot_scale": "Establishing Altar Push-in (Frame 1 Hook)",
                "camera_vector": "Majestic slow dolly push forward into glowing sanctum",
                "file": "hook_hanuman_sanctum_pushin.mp4"
            },
            {
                "id": "outro_bell",
                "parent_beat": "09",
                "duration": 3.15,
                "narration_script": "अगर यह अर्थ आपके दिल तक पहुँचा, तो इसे अपनों के साथ शेयर करें,",
                "lyric_devanagari": "अगला भाग: चौपाई २ - राम दूत अतुलित बल धामा...",
                "subtitle_hindi": "अगर यह अर्थ आपके दिल तक पहुँचा, तो इसे अपनों के साथ शेयर करें,",
                "subtitle_english": "If this meaning touched your heart, share with loved ones,",
                "shot_scale": "Kinetic Temple Bell Tolling",
                "file": "outro_temple_bell_ghanta.mp4"
            },
            {
                "id": "outro_diyas",
                "parent_beat": "09",
                "duration": 3.15,
                "narration_script": "...और चैनल को सब्सक्राइब करें।",
                "lyric_devanagari": "अगला भाग: चौपाई २ - राम दूत अतुलित बल धामा...",
                "subtitle_hindi": "...और चैनल को सब्सक्राइब करें।",
                "subtitle_english": "...and subscribe for upcoming Chaupais.",
                "shot_scale": "Twilight Courtyard Sea of Lamps",
                "file": "outro_temple_diyas_courtyard.mp4"
            },
            {
                "id": "outro_flag",
                "parent_beat": "09",
                "duration": 2.56,
                "narration_script": "जय श्री राम!",
                "lyric_devanagari": "अगला भाग: चौपाई २ - राम दूत अतुलित बल धामा...",
                "subtitle_hindi": "जय श्री राम! जय वीर हनुमान!",
                "subtitle_english": "Jai Shree Ram! Victory to Lord Hanuman!",
                "shot_scale": "Epic Skyward Temple Dhwaja",
                "file": "outro_saffron_flag_stars.mp4"
            }
        ]
    }
    sb_path = EP3_DIR / "storyboard.template.json"
    import json
    sb_path.write_text(json.dumps(template_storyboard, indent=2, ensure_ascii=False), encoding="utf-8")

    readme = EP3_DIR / "README.md"
    readme.write_text(
        "# Episode 03: Chaupai 1 – Jai Hanuman Gyan Gun Sagar\n\n"
        "### Workflow for Episode 03:\n"
        "1. Write the narration script in `docs/voiceover_script.md`.\n"
        "2. Generate audio with ElevenLabs into `audio/`.\n"
        "3. Generate episode-specific B-roll clips into `raw_clips/`.\n"
        "4. Edit `storyboard.json`.\n"
        "5. Run `python scripts/assemble_episode.py episodes/episode_03_chaupai_01 --aspect both`.\n\n"
        "Common hooks (Hanuman sanctum) and outros (Ghanta, Diyas, Saffron flag) are automatically resolved from `assets/common/clips/`!\n",
        encoding="utf-8"
    )
    print("[✓] Created Episode 03 template storyboard and workflow README.")

def main():
    print("=" * 65)
    print(" 🚀 Hanuman Chalisa Production Modular Reorganization")
    print("=" * 65)
    create_dirs()
    copy_common_assets()
    organize_episode_01()
    organize_episode_02()
    scaffold_episode_03()
    print("\n" + "=" * 65)
    print(" [✓] Reorganization Complete! Project is now cleanly modularized.")
    print("=" * 65)

if __name__ == "__main__":
    main()
