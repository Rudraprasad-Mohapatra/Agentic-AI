#!/usr/bin/env python3
"""
scripts/generate_voiceover_episode_02.py
Generates fluent, confident, deep-toned narration for Episode 02 (Doha 2):
  - Voice: edge-tts (hi-IN-MadhurNeural) with clean Devanagari Hindi
  - Pacing: rate="+0%" (fluent, confident, natural cadence — zero artificial start-stop stutter)
  - Pitch: pitch="-5Hz" (deep, grounded baritone tone)
  - Mastering:
      * 50Hz highpass (cleans sub-rumble)
      * +2.5dB chest warmth at 150Hz (deep baritone authority)
      * -1.5dB dip at 4kHz (smooths sibilance)
      * acompressor (broadcast leveling for confident, close mic presence)
      * 0.25s natural sentence spacing
"""

import os
import sys
import json
import asyncio
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
AUDIO_DIR = BASE_DIR / "assets" / "audio"
TMP_DIR = AUDIO_DIR / ".tmp_tts_ep2"
OUTPUT_DIR = BASE_DIR / "output"

VOICE_NAME = "hi-IN-MadhurNeural"
RATE = "+0%"
PITCH = "-5Hz"
SENTENCE_PAUSE_SEC = 0.25

def get_audio_duration(file_path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(file_path)
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    return float(res.stdout.strip())

async def generate_speech(text: str, output_path: Path, retries: int = 3):
    import edge_tts
    # Clean text: remove dashes that cause weird pauses, keep natural grammatical punctuation
    clean_text = text.replace("—", ",").replace("–", ",").replace(":", ",")
    for attempt in range(retries):
        try:
            communicate = edge_tts.Communicate(
                text=clean_text,
                voice=VOICE_NAME,
                rate=RATE,
                pitch=PITCH
            )
            await communicate.save(str(output_path))
            return
        except Exception as e:
            if attempt == retries - 1:
                raise e
            await asyncio.sleep(1.5)

def postprocess_audio(input_path: Path, output_path: Path, pause_sec: float = SENTENCE_PAUSE_SEC):
    """
    Applies confident studio broadcast mastering:
    - 50Hz highpass: Eliminates low sub-rumble
    - 150Hz +2.5dB EQ: Deep chest baritone resonance
    - 4000Hz -1.5dB EQ: De-harshing
    - acompressor: Broadcast vocal leveling and solid presence
    - apad: Natural trailing pause
    """
    audio_filter = (
        "highpass=f=50,"
        "equalizer=f=150:width_type=o:w=1.2:g=2.5,"
        "equalizer=f=4000:width_type=o:w=1.0:g=-1.5,"
        "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=100:makeup=2.5dB,"
        f"apad=pad_dur={pause_sec}"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", str(input_path),
        "-af", audio_filter,
        "-ar", "44100",
        "-ac", "2",
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        str(output_path)
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)

async def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Narrative scripts (Clean Devanagari, natural confident flow):
    b2_narr_text = "यहाँ बुद्धिहीन तनु यानी अपने सीमित ज्ञान और अहंकार का पूर्ण समर्पण। और पवन-कुमार यानी प्राण वायु के अधिष्ठाता, संकटमोचन श्री हनुमान।"
    b3_text = "जब हम अपने अहंकार को छोड़कर पवन-कुमार को पुकारते हैं, तभी जीवन में दिव्य कृपा का प्रवेश होता है।"
    b4_narr_text = "बल यानी आत्मिक शक्ति, बुद्धि यानी सही विवेक, और विद्या यानी सत्य का आत्मज्ञान। और कलेस बिकार यानी मन के सारे दुःख और भ्रम।"
    b5_text = "हनुमान जी की कृपा से हमारे अंतःकरण के सारे विकार मिट जाते हैं, और जीवन में परम शांति और शक्ति का संचार होता है।"
    b6_text = "अगले भाग में समझेंगे पहली चौपाई: जय हनुमान ज्ञान गुन सागर। चैनल को सब्सक्राइब करें, जय श्री राम!"

    narr_parts = [
        ("b02_narr", b2_narr_text),
        ("b03", b3_text),
        ("b04_narr", b4_narr_text),
        ("b05", b5_text),
        ("b06", b6_text)
    ]

    mastered_files = {}

    for tag, text in narr_parts:
        raw_mp3 = TMP_DIR / f"raw_{tag}.mp3"
        master_mp3 = TMP_DIR / f"master_{tag}.mp3"
        print(f"[>] Generating Confident Narration [{tag}]: \"{text[:45]}...\"")
        await generate_speech(text, raw_mp3)
        postprocess_audio(raw_mp3, master_mp3, pause_sec=SENTENCE_PAUSE_SEC)
        dur = get_audio_duration(master_mp3)
        mastered_files[tag] = (master_mp3, dur)
        print(f"    -> Duration: {dur:.2f}s (Rate: {RATE}, Pitch: {PITCH})")

    # Master Hariharan tracks
    h_l1 = OUTPUT_DIR / "hariharan_doha2_line1_master.wav"
    h_l2 = OUTPUT_DIR / "hariharan_doha2_line2_master.wav"

    dur_h_l1 = get_audio_duration(h_l1)
    dur_h_l2 = get_audio_duration(h_l2)
    print(f"[✓] Frame 1 Hariharan Line 1 Duration: {dur_h_l1:.2f}s")
    print(f"[✓] Hariharan Line 2 Duration: {dur_h_l2:.2f}s")

    h_l1_mp3 = TMP_DIR / "h_l1.mp3"
    h_l2_mp3 = TMP_DIR / "h_l2.mp3"
    subprocess.run(["ffmpeg", "-y", "-i", str(h_l1), "-ar", "44100", "-ac", "2", "-b:a", "192k", str(h_l1_mp3)], check=True)
    subprocess.run(["ffmpeg", "-y", "-i", str(h_l2), "-ar", "44100", "-ac", "2", "-b:a", "192k", str(h_l2_mp3)], check=True)

    # Master track assembly sequence:
    concat_list = [
        h_l1_mp3,
        mastered_files["b02_narr"][0],
        mastered_files["b03"][0],
        h_l2_mp3,
        mastered_files["b04_narr"][0],
        mastered_files["b05"][0],
        mastered_files["b06"][0]
    ]

    concat_txt = TMP_DIR / "concat_ep2.txt"
    with open(concat_txt, "w", encoding="utf-8") as f:
        for fpath in concat_list:
            f.write(f"file '{fpath.resolve().as_posix()}'\n")

    master_voiceover = AUDIO_DIR / "voiceover_episode_02_hariharan.mp3"
    cmd_merge = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_txt),
        "-ar", "44100",
        "-ac", "2",
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        str(master_voiceover)
    ]
    subprocess.run(cmd_merge, check=True)
    total_dur = get_audio_duration(master_voiceover)

    print("\n" + "=" * 65)
    print(f" [✓] Assembled Master Episode 2 Audio (Fluent & Confident): {master_voiceover.name}")
    print(f" [✓] Total Runtime: {total_dur:.2f} seconds")
    print("=" * 65)

    summary = {
        "hariharan_line1_duration": dur_h_l1,
        "b02_narr_duration": mastered_files["b02_narr"][1],
        "b03_duration": mastered_files["b03"][1],
        "hariharan_line2_duration": dur_h_l2,
        "b04_narr_duration": mastered_files["b04_narr"][1],
        "b05_duration": mastered_files["b05"][1],
        "b06_duration": mastered_files["b06"][1],
        "total_duration": total_dur
    }
    with open(OUTPUT_DIR / "episode_02_audio_timings.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

if __name__ == "__main__":
    asyncio.run(main())
