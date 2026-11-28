#!/usr/bin/env python3
"""
scripts/merge_elevenlabs_episode_02.py
Intelligent Audio Assembler & Post-Production Editor for Episode 02 (Doha 2).
Uses the user's freshly generated ElevenLabs Doha recitation:
  `assets/audio/elevenlabs/episode_2_doha_elevenlabs_narration.mp3`
Slices it into Line 1 and Line 2, and seamlessly merges with the master narration:
  - Line 1 (0.00s - 3.85s): "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार"
  - Teacher Part 1 (3.85s - 53.05s = 49.20s): Line 1 Explanation
  - Line 2 (53.05s - 57.77s = 4.72s): "बल बुद्धि विद्या देहु मोहि, हरहु कलेस बिकार"
  - Teacher Part 2 (57.77s - 135.92s = 78.15s): Line 2 Explanation + 4 Virtues + Spiritual Pause
  - CTA (135.92s - 142.22s = 6.30s): Share & Subscribe
  - Outro (142.22s - 144.78s = 2.56s): "जय श्री राम!"
Total runtime: 144.78s. Zero dead air, zero copyright.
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

FRESH_DOHA_MP3 = EL_DIR / "episode_2_doha_elevenlabs_narration.mp3"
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

def run_cmd(cmd, desc=""):
    if desc:
        print(f"[>] {desc}...")
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        print(f"[!] Error: {res.stderr}")
        raise RuntimeError(f"Command failed: {' '.join(str(c) for c in cmd)}")
    return res

def slice_fresh_doha():
    """Slices the user's fresh ElevenLabs Doha into Line 1 and Line 2 with pristine audio quality."""
    if not FRESH_DOHA_MP3.exists():
        raise FileNotFoundError(f"Fresh Doha MP3 not found: {FRESH_DOHA_MP3}")

    src_l1 = EL_DIR / "doha_line1.mp3"
    src_l2 = EL_DIR / "doha_line2.mp3"

    # Line 1: 0.0s to 3.85s (Buddhiheen Tanu Janike, Sumirau Pavana-Kumara)
    run_cmd([
        "ffmpeg", "-y", "-i", str(FRESH_DOHA_MP3),
        "-ss", "0.0", "-to", "3.85",
        "-af", "afade=t=in:ss=0:d=0.04,afade=t=out:st=3.70:d=0.15",
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(src_l1)
    ], "Slicing Fresh ElevenLabs Doha Line 1")

    # Line 2: 3.95s to 8.67s (Bala Budhi Vidya Dehu Mohi, Harahu Kalesa Bikara)
    run_cmd([
        "ffmpeg", "-y", "-ss", "3.95", "-i", str(FRESH_DOHA_MP3),
        "-to", "4.72",
        "-af", "afade=t=in:ss=0:d=0.04,afade=t=out:st=4.55:d=0.17",
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(src_l2)
    ], "Slicing Fresh ElevenLabs Doha Line 2")

    return src_l1, src_l2

def main():
    print("=" * 68)
    print(" 🎬 Intelligent ElevenLabs Audio Merge & Post-Production Editor")
    print("=" * 68)

    src_l1, src_l2 = slice_fresh_doha()
    l1_dur = get_audio_duration(src_l1)
    l2_dur = get_audio_duration(src_l2)
    print(f"[✓] Fresh ElevenLabs Doha Line 1: {l1_dur:.2f}s")
    print(f"[✓] Fresh ElevenLabs Doha Line 2: {l2_dur:.2f}s")

    tmp_dir = AUDIO_DIR / ".tmp_merge_el"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    narration_file = EL_DIR / "narration.mp3"
    if not narration_file.exists():
        print(f"[!] No narration file found at {narration_file}")
        sys.exit(1)

    total_el_dur = get_audio_duration(narration_file)
    print(f"[✓] Detected ElevenLabs Master Narration: {narration_file.name} ({total_el_dur:.2f}s)")

    # Speech-boundary split points:
    # Part 1: 0.00s - 48.50s (Line 1 breakdown & Humility message)
    # Part 2: 48.50s - 125.00s (Line 2 breakdown, 4 Gifts, Inner Vices & Life Essence)
    # CTA:    125.00s - 130.80s (Share & Subscribe)
    # Outro:  130.80s - 132.36s (Final "Jai Shree Ram!")
    split_p1_end = 48.50
    split_p2_end = 125.00
    split_cta_end = 130.80

    raw_p1 = tmp_dir / "raw_p1.mp3"
    raw_p2 = tmp_dir / "raw_p2.mp3"
    raw_cta = tmp_dir / "raw_cta.mp3"
    raw_outro = tmp_dir / "raw_outro.mp3"

    run_cmd(["ffmpeg", "-y", "-i", str(narration_file), "-ss", "0.0", "-to", str(split_p1_end), "-c:a", "libmp3lame", "-b:a", "192k", str(raw_p1)])
    run_cmd(["ffmpeg", "-y", "-i", str(narration_file), "-ss", str(split_p1_end), "-to", str(split_p2_end), "-c:a", "libmp3lame", "-b:a", "192k", str(raw_p2)])
    run_cmd(["ffmpeg", "-y", "-i", str(narration_file), "-ss", str(split_p2_end), "-to", str(split_cta_end), "-c:a", "libmp3lame", "-b:a", "192k", str(raw_cta)])
    run_cmd(["ffmpeg", "-y", "-i", str(narration_file), "-ss", str(split_cta_end), "-c:a", "libmp3lame", "-b:a", "192k", str(raw_outro)])

    p1_dur = get_audio_duration(raw_p1)
    p2_dur = get_audio_duration(raw_p2)
    cta_dur = get_audio_duration(raw_cta)
    outro_dur = get_audio_duration(raw_outro)

    # 1. Master Fresh Doha Line 1 (exact 3.85s)
    l1_master = tmp_dir / "l1_master.mp3"
    run_cmd([
        "ffmpeg", "-y", "-i", str(src_l1),
        "-af", "afade=t=in:ss=0:d=0.05,afade=t=out:st=%.2f:d=0.15" % (max(0.0, l1_dur - 0.15)),
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(l1_master)
    ], "Mastering Fresh Doha Line 1")

    # 2. Master Teacher Part 1: gentle 350ms lead-in, 350ms breath tail (total 49.20s)
    p1_master = tmp_dir / "p1_master.mp3"
    run_cmd([
        "ffmpeg", "-y", "-i", str(raw_p1),
        "-af", "adelay=350|350,apad=pad_dur=0.35,afade=t=in:ss=0:d=0.2,afade=t=out:st=%.2f:d=0.2" % (p1_dur + 0.35),
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(p1_master)
    ], "Mastering Teacher Narration Part 1")

    # 3. Master Fresh Doha Line 2 (exact 4.72s)
    l2_master = tmp_dir / "l2_master.mp3"
    run_cmd([
        "ffmpeg", "-y", "-i", str(src_l2),
        "-af", "afade=t=in:ss=0:d=0.05,afade=t=out:st=%.2f:d=0.15" % (max(0.0, l2_dur - 0.15)),
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(l2_master)
    ], "Mastering Fresh Doha Line 2")

    # 4. Master Teacher Part 2: 350ms lead-in, 1.30s Spiritual Reverence Pause (total 78.15s)
    p2_master = tmp_dir / "p2_master.mp3"
    run_cmd([
        "ffmpeg", "-y", "-i", str(raw_p2),
        "-af", "adelay=350|350,apad=pad_dur=1.30,afade=t=in:ss=0:d=0.2,afade=t=out:st=%.2f:d=0.3" % (p2_dur + 0.35),
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(p2_master)
    ], "Mastering Teacher Narration Part 2")

    # 5. Master CTA: +0.50s micro-pause (total 6.30s)
    cta_master = tmp_dir / "cta_master.mp3"
    run_cmd([
        "ffmpeg", "-y", "-i", str(raw_cta),
        "-af", "apad=pad_dur=0.50,afade=t=in:ss=0:d=0.2,afade=t=out:st=%.2f:d=0.3" % (cta_dur),
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(cta_master)
    ], "Mastering CTA")

    # 6. Master Outro: +1.00s decay (total 2.56s)
    outro_master = tmp_dir / "outro_master.mp3"
    run_cmd([
        "ffmpeg", "-y", "-i", str(raw_outro),
        "-af", "apad=pad_dur=1.00,afade=t=in:ss=0:d=0.1,afade=t=out:st=%.2f:d=0.8" % (outro_dur + 0.2),
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(outro_master)
    ], "Mastering Outro")

    # Final seamless concat of all 6 parts
    concat_list = tmp_dir / "concat_master.txt"
    concat_entries = [
        f"file '{l1_master.resolve().as_posix()}'",
        f"file '{p1_master.resolve().as_posix()}'",
        f"file '{l2_master.resolve().as_posix()}'",
        f"file '{p2_master.resolve().as_posix()}'",
        f"file '{cta_master.resolve().as_posix()}'",
        f"file '{outro_master.resolve().as_posix()}'",
    ]
    concat_list.write_text("\n".join(concat_entries), encoding="utf-8")

    run_cmd([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_list),
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(MASTER_VOICEOVER)
    ], "Creating Final Synchronized Master Voiceover")

    final_dur = get_audio_duration(MASTER_VOICEOVER)

    print("\n" + "=" * 68)
    print(f" [✓] Segment 1 (Fresh Doha Line 1):       {get_audio_duration(l1_master):.2f}s  (Frame 1 Sacred Recitation)")
    print(f" [✓] Segment 2 (Part 1 Teacher Voice):    {get_audio_duration(p1_master):.2f}s  (+0.35s lead, +0.35s gap)")
    print(f" [✓] Segment 3 (Fresh Doha Line 2):       {get_audio_duration(l2_master):.2f}s  (Sacred Prayer Recitation)")
    print(f" [✓] Segment 4 (Part 2 Teacher Voice):    {get_audio_duration(p2_master):.2f}s  (+1.30s Spiritual Pause)")
    print(f" [✓] Segment 5 (CTA Follow/Subscribe):    {get_audio_duration(cta_master):.2f}s  (+0.5s pause)")
    print(f" [✓] Segment 6 (Jai Shree Ram Outro):     {get_audio_duration(outro_master):.2f}s  (+1.0s fadeout)")
    print("-" * 68)
    print(f" 🌟 MASTER AUDIO READY: {MASTER_VOICEOVER.name}")
    print(f" ⏱️ TOTAL RUNTIME:      {final_dur:.2f} seconds")
    print("=" * 68)

    # Call precision sync to update storyboard JSON and subtitles
    sync_script = BASE_DIR / "scripts" / "sync_episode_02_precision.py"
    if sync_script.exists():
        run_cmd([sys.executable, str(sync_script)], "Triggering Precision Storyboard & Subtitle Sync")

if __name__ == "__main__":
    main()
