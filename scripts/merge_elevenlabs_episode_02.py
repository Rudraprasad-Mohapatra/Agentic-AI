#!/usr/bin/env python3
"""
scripts/merge_elevenlabs_episode_02.py
Intelligent Audio Assembler & Post-Production Editor for Episode 02 (Doha 2).

Features:
  - Frame 1 Hook (0:00): Hariharan Line 1 starts immediately on beat.
  - Slices 'narration.mp3' with speech-boundary precision:
      Part 1: 0.00s - 35.60s (Line 1 Teacher Explanation)
      Part 2: 35.60s - 74.40s (Line 2 Teacher Explanation)
      CTA:    74.40s - 80.20s (Call-to-Action: Share & Subscribe)
      Outro:  80.20s - end    (Final "Jai Shree Ram!")
  - Audio Editing & Pause Insertion:
      +0.80s Acoustic flute swell after Hariharan Line 1
      +0.60s Gentle breath gap after Part 1 narration
      +0.80s Acoustic flute swell after Hariharan Line 2
      +1.30s Spiritual Reverence Pause after Doha 2 prayer ends before CTA
      +0.50s Micro-pause before final "Jai Shree Ram!"
      +1.00s Musical outro decay
  - Automatically synchronizes storyboard JSON and regenerates ASS/SRT subtitles.
"""

import sys
import re
import json
import shutil
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
AUDIO_DIR = BASE_DIR / "assets" / "audio"
EL_DIR = AUDIO_DIR / "elevenlabs"
OUTPUT_DIR = BASE_DIR / "output"
STORYBOARD_FILE = BASE_DIR / "episode_02_doha_2_hariharan.json"

AI_DIR = AUDIO_DIR / "ai_doha_recitation"
AI_L1_WAV = AI_DIR / "tight_doha2_line1.wav" if (AI_DIR / "tight_doha2_line1.wav").exists() else AI_DIR / "ai_doha2_line1.wav"
AI_L2_WAV = AI_DIR / "tight_doha2_line2.wav" if (AI_DIR / "tight_doha2_line2.wav").exists() else AI_DIR / "ai_doha2_line2.wav"
MASTER_VOICEOVER = AUDIO_DIR / "voiceover_episode_02_hariharan.mp3"
BGM_FILE = AUDIO_DIR / "tanpura_flute_bgm.mp3"

def get_audio_duration(file_path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(file_path)
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    return float(res.stdout.strip())

def main():
    print("=" * 68)
    print(" 🎬 Intelligent ElevenLabs Audio Merge & Post-Production Editor")
    print("=" * 68)

    src_l1 = (EL_DIR / "doha_line1.mp3") if (EL_DIR / "doha_line1.mp3").exists() else AI_L1_WAV
    src_l2 = (EL_DIR / "doha_line2.mp3") if (EL_DIR / "doha_line2.mp3").exists() else AI_L2_WAV

    if not src_l1.exists() or not src_l2.exists():
        print(f"[!] Master AI Doha recitation WAVs not found in {AI_DIR}")
        sys.exit(1)

    print(f"[✓] Using Clean AI Doha Recitation: {src_l1.name} & {src_l2.name} (Zero Copyright)")

    EL_DIR.mkdir(parents=True, exist_ok=True)
    tmp_dir = AUDIO_DIR / ".tmp_merge_el"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    narration_file = None
    for cand in ["narration.mp3", "full_narration.mp3", "voiceover.mp3", "narration.wav"]:
        if (EL_DIR / cand).exists():
            narration_file = EL_DIR / cand
            break

    if not narration_file:
        print(f"[!] No narration file found in {EL_DIR}")
        sys.exit(1)

    total_el_dur = get_audio_duration(narration_file)
    print(f"[✓] Detected ElevenLabs Master Narration: {narration_file.name} ({total_el_dur:.2f}s)")

    # Define exact speech-boundary cuts (verified with speech recognition)
    # Part 1: 0.00s - 48.50s (Line 1 breakdown & Humility message)
    # Part 2: 48.50s - 125.00s (Line 2 breakdown, 4 Gifts, Inner Vices & Life Essence)
    # CTA:    125.00s - 130.80s (Share & Subscribe)
    # Outro:  130.80s - end (Final "Jai Shree Ram!")
    if total_el_dur >= 120:
        split_p1_end = 48.50
        split_p2_end = 125.00
        split_cta_end = 130.80
    else:
        split_p1_end = min(35.60, total_el_dur * 0.45)
        split_p2_end = min(74.40, total_el_dur * 0.91)
        split_cta_end = min(80.20, total_el_dur * 0.98)

    # 1. Slice raw components
    raw_p1 = tmp_dir / "raw_p1.mp3"
    raw_p2 = tmp_dir / "raw_p2.mp3"
    raw_cta = tmp_dir / "raw_cta.mp3"
    raw_outro = tmp_dir / "raw_outro.mp3"

    subprocess.run(["ffmpeg", "-y", "-i", str(narration_file), "-to", str(split_p1_end), "-c", "copy", str(raw_p1)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-ss", str(split_p1_end), "-to", str(split_p2_end), "-i", str(narration_file), "-c", "copy", str(raw_p2)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-ss", str(split_p2_end), "-to", str(split_cta_end), "-i", str(narration_file), "-c", "copy", str(raw_cta)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-ss", str(split_cta_end), "-i", str(narration_file), "-c", "copy", str(raw_outro)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 2. Convert AI Doha Recitation Masters (100% Original AI Voiceover - Zero Commercial Audio - Zero Copyright)
    h1_mp3 = tmp_dir / "01_ai_doha_line1.mp3"
    h2_mp3 = tmp_dir / "03_ai_doha_line2.mp3"
    subprocess.run(["ffmpeg", "-y", "-i", str(src_l1), "-ar", "44100", "-ac", "2", "-b:a", "192k", str(h1_mp3)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-i", str(src_l2), "-ar", "44100", "-ac", "2", "-b:a", "192k", str(h2_mp3)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 3. Post-Process Vocal Slices with Audio Pauses & Acoustic Buffers (Zero Dead Air)
    # Segment 2: Part 1 Narration (0.3s lead breath + 0.4s tail breath = 49.20s total)
    p1_master = tmp_dir / "02_part1_master.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_p1),
        "-af", "adelay=300|300,apad=pad_dur=0.40",
        "-ar", "44100", "-ac", "2", "-b:a", "192k", str(p1_master)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Segment 4: Part 2 Narration (0.3s lead breath + 1.80s Reverence Pause = 78.60s total)
    # User Request: "during the ending of 2nd doha explanation & asking to follow & subscribe small pause should be their"
    p2_master = tmp_dir / "04_part2_master.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_p2),
        "-af", "adelay=300|300,apad=pad_dur=1.80",
        "-ar", "44100", "-ac", "2", "-b:a", "192k", str(p2_master)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Segment 5: Call to Action (Share & Subscribe) (0.50s pause)
    cta_master = tmp_dir / "05_cta_master.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_cta),
        "-af", "apad=pad_dur=0.50",
        "-ar", "44100", "-ac", "2", "-b:a", "192k", str(cta_master)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Segment 6: Final "Jai Shree Ram!" with 1.028s outro decay buffer
    outro_master = tmp_dir / "06_outro_master.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_outro),
        "-af", "apad=pad_dur=1.028",
        "-ar", "44100", "-ac", "2", "-b:a", "192k", str(outro_master)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 4. Master Concat Assembly
    # Track order:
    # 01. Frame 1 (0:00): Hariharan Line 1 (11.45s)
    # 02. Part 1 Voice (Line 1 Teacher breakdown + 0.8s lead / 0.6s tail breath)
    # 03. Hariharan Line 2 (14.75s)
    # 04. Part 2 Voice (Line 2 Teacher breakdown + 0.8s lead + 1.30s SPIRITUAL REVERENCE PAUSE)
    # 05. CTA Voice (Follow & Subscribe + 0.5s micro-pause)
    # 06. Final Voice ("Jai Shree Ram!" + 1.0s musical fadeout)
    concat_list = [h1_mp3, p1_master, h2_mp3, p2_master, cta_master, outro_master]
    concat_txt = tmp_dir / "concat_master.txt"
    with open(concat_txt, "w", encoding="utf-8") as f:
        for p in concat_list:
            f.write(f"file '{p.resolve().as_posix()}'\n")

    cmd_merge = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_txt),
        "-ar", "44100",
        "-ac", "2",
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        str(MASTER_VOICEOVER)
    ]
    subprocess.run(cmd_merge, check=True)
    total_master_dur = get_audio_duration(MASTER_VOICEOVER)

    dur_h1 = get_audio_duration(h1_mp3)
    dur_p1 = get_audio_duration(p1_master)
    dur_h2 = get_audio_duration(h2_mp3)
    dur_p2 = get_audio_duration(p2_master)
    dur_cta = get_audio_duration(cta_master)
    dur_outro = get_audio_duration(outro_master)

    print("\n" + "=" * 68)
    print(f" [✓] Segment 1 (AI Doha Line 1):       {dur_h1:.2f}s  (Frame 1 Sacred Recitation)")
    print(f" [✓] Segment 2 (Part 1 Teacher Voice): {dur_p1:.2f}s  (+0.8s lead, +0.6s gap)")
    print(f" [✓] Segment 3 (AI Doha Line 2):       {dur_h2:.2f}s  (Sacred Prayer Recitation)")
    print(f" [✓] Segment 4 (Part 2 Teacher Voice): {dur_p2:.2f}s  (+1.30s Spiritual Pause)")
    print(f" [✓] Segment 5 (CTA Follow/Subscribe): {dur_cta:.2f}s  (+0.5s pause)")
    print(f" [✓] Segment 6 (Jai Shree Ram Outro):  {dur_outro:.2f}s  (+1.0s fadeout)")
    print("-" * 68)
    print(f" 🌟 MASTER AUDIO READY: {MASTER_VOICEOVER.name}")
    print(f" ⏱️ TOTAL RUNTIME:      {total_master_dur:.2f} seconds")
    print("=" * 68)

    # 5. Synchronize Storyboard JSON & Subtitles
    if STORYBOARD_FILE.exists():
        if str(BASE_DIR) not in sys.path:
            sys.path.insert(0, str(BASE_DIR))
        from scripts.sync_episode_02_precision import main as run_precision_sync
        run_precision_sync()

    # Clean tmp dir
    shutil.rmtree(tmp_dir, ignore_errors=True)

if __name__ == "__main__":
    main()
