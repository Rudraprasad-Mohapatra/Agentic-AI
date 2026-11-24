#!/usr/bin/env python3
"""
scripts/generate_voiceover.py
Generates fluent, natural Hindi voiceover audio using edge-tts:
  - Voice: hi-IN-MadhurNeural (warm, clear devotional Hindi tone)
  - Pacing: Natural rate ("+0%"), Pitch ("+0Hz") for flowing conversational delivery
  - Studio Mastering: Gentle low-end warmth EQ, transparent de-harshing, zero choppy compression
  - Measures exact spoken duration of each shot and concatenates into assets/audio/voiceover.mp3
  - Automatically updates episode_01_doha_1.json with measured durations
"""

import os
import sys
import json
import asyncio
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STORYBOARD_FILE = BASE_DIR / "episode_01_doha_1.json"
AUDIO_DIR = BASE_DIR / "assets" / "audio"
TMP_DIR = AUDIO_DIR / ".tmp_tts"
MASTER_VOICEOVER_FILE = AUDIO_DIR / "voiceover.mp3"

VOICE_NAME = "hi-IN-MadhurNeural"
RATE = "+0%"
PITCH = "+0Hz"
TRAILING_PAUSE_SEC = 0.20

def get_audio_duration(file_path: Path) -> float:
    """Measures exact audio duration in seconds using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(file_path)
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    return float(res.stdout.strip())

async def generate_shot_speech(text: str, output_path: Path, retries: int = 3):
    """Generates natural speech MP3 using edge-tts with retry."""
    import edge_tts
    # Ensure text is clean of symbols that induce artificial TTS pauses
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

def postprocess_shot_audio(input_path: Path, output_path: Path, pause_sec: float = 0.20):
    """
    Applies gentle studio warmth mastering:
    - Highpass 50Hz (cleans sub-bass rumble)
    - +1.8dB warmth boost at 180Hz (rich chest presence)
    - -1.5dB gentle dip at 4kHz (smooths sibilance)
    - Natural breathing pause at the end
    """
    audio_filter = (
        "highpass=f=50,"
        "equalizer=f=180:width_type=o:w=1.2:g=1.8,"
        "equalizer=f=4000:width_type=o:w=1.0:g=-1.5,"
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

def concat_audio_files(file_list: list[Path], output_path: Path):
    """Concatenates all shot audio files into master voiceover.mp3 (44.1kHz, 192kbps)."""
    concat_txt = TMP_DIR / "concat_audio.txt"
    with open(concat_txt, "w", encoding="utf-8") as f:
        for audio_file in file_list:
            f.write(f"file '{audio_file.resolve().as_posix()}'\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_txt),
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

    if not STORYBOARD_FILE.exists():
        print(f"[!] Error: Storyboard file not found at: {STORYBOARD_FILE}")
        sys.exit(1)

    with open(STORYBOARD_FILE, "r", encoding="utf-8") as f:
        storyboard = json.load(f)

    shots = storyboard.get("shots", [])
    print("=" * 65)
    print(" Generating Natural, Fluent Hindi Voiceover (Studio Mastered)")
    print(f" Voice: {VOICE_NAME} | Rate: {RATE} | Pitch: {PITCH}")
    print(" Mastering: Warm Studio EQ (50Hz Highpass, 180Hz Warmth, Natural Dynamics)")
    print("=" * 65 + "\n")

    generated_files = []
    duration_summary = []
    total_duration = 0.0

    for idx, shot in enumerate(shots, 1):
        shot_id = shot.get("id", f"{idx:02d}")
        spoken_text = shot.get("narration_script", "").strip()

        raw_tts_file = TMP_DIR / f"raw_shot_{shot_id}.mp3"
        final_shot_file = AUDIO_DIR / f"shot_{shot_id}.mp3"

        print(f"[>] Synthesizing Shot {shot_id}: \"{spoken_text}\"")
        await generate_shot_speech(spoken_text, raw_tts_file)

        raw_duration = get_audio_duration(raw_tts_file)
        postprocess_shot_audio(raw_tts_file, final_shot_file, TRAILING_PAUSE_SEC)
        final_duration = get_audio_duration(final_shot_file)

        shot_dur_rounded = round(final_duration, 2)
        shot["duration"] = shot_dur_rounded
        total_duration += shot_dur_rounded

        generated_files.append(final_shot_file)
        duration_summary.append({
            "id": shot_id,
            "raw_duration": raw_duration,
            "pause": TRAILING_PAUSE_SEC,
            "total_duration": shot_dur_rounded,
            "file": final_shot_file.name,
            "script": spoken_text
        })
        print(f"    -> Spoken: {raw_duration:.2f}s + Pause: {TRAILING_PAUSE_SEC:.2f}s = {shot_dur_rounded:.2f}s")

    # Concatenate all shots into master voiceover.mp3
    print(f"\n[>] Concatenating {len(generated_files)} audio shots into master voiceover.mp3...")
    concat_audio_files(generated_files, MASTER_VOICEOVER_FILE)
    master_duration = get_audio_duration(MASTER_VOICEOVER_FILE)

    # Update storyboard total duration
    total_dur_rounded = round(master_duration, 2)
    storyboard.setdefault("episode", {})["total_duration_sec"] = total_dur_rounded

    # Write back updated storyboard JSON
    with open(STORYBOARD_FILE, "w", encoding="utf-8") as f:
        json.dump(storyboard, f, indent=2, ensure_ascii=False)
    print(f"[✓] Updated {STORYBOARD_FILE.name} with exact spoken durations.")

    # Clean up temp folder
    import shutil
    shutil.rmtree(TMP_DIR, ignore_errors=True)

    # Refresh documentation
    docs_script = BASE_DIR / "scripts" / "generate_episode_docs.py"
    if docs_script.exists():
        subprocess.run([sys.executable, str(docs_script)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print(f"[✓] Refreshed production docs in output/ with new timestamps.")

    print("\n" + "=" * 65)
    print(" SOOTHING VOICEOVER GENERATION COMPLETED")
    print(f" Master File: {MASTER_VOICEOVER_FILE}")
    print(f" Total Audio Duration: {master_duration:.2f}s")
    print(f" Format: 44.1kHz Stereo 192kbps MP3 (Warm Studio Mastered)")
    print("=" * 65 + "\n")

    print("| Shot ID | Audio File | Spoken | Pause | Total Duration | Narration Line |")
    print("| :--- | :--- | :--- | :--- | :--- | :--- |")
    for d in duration_summary:
        print(f"| Shot {d['id']} | `{d['file']}` | {d['raw_duration']:.2f}s | {d['pause']:.2f}s | **{d['total_duration']:.2f}s** | {d['script']} |")

if __name__ == "__main__":
    asyncio.run(main())
