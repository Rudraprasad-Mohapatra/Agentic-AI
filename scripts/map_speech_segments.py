import subprocess, re
import speech_recognition as sr
from pathlib import Path

r = sr.Recognizer()
narration_path = Path("assets/audio/elevenlabs/narration.mp3")

# Get silences in narration.mp3
cmd = ["ffmpeg", "-i", str(narration_path), "-af", "silencedetect=noise=-30dB:d=0.35", "-f", "null", "-"]
res = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)

silences = []
for line in res.stderr.splitlines():
    m_s = re.search(r"silence_start:\s*([\d\.]+)", line)
    m_e = re.search(r"silence_end:\s*([\d\.]+)\s*\|\s*silence_duration:\s*([\d\.]+)", line)
    if m_s:
        silences.append({"start": float(m_s.group(1))})
    elif m_e and silences and "end" not in silences[-1]:
        silences[-1]["end"] = float(m_e.group(1))
        silences[-1]["dur"] = float(m_e.group(2))

# Find speech segments between silences
segments = []
prev_end = 0.0
for s in silences:
    s_start = s["start"]
    s_end = s.get("end", s_start)
    if s_start > prev_end + 0.3:
        segments.append((prev_end, s_start))
    prev_end = s_end

total_dur = 132.36
if prev_end < total_dur - 0.3:
    segments.append((prev_end, total_dur))

print(f"Total speech segments in narration.mp3: {len(segments)}")

tmp_wav = Path("assets/audio/.tmp_seg.wav")
transcripts = []
for i, (st, en) in enumerate(segments):
    dur = en - st
    if dur < 0.6:
        continue
    subprocess.run(["ffmpeg", "-y", "-ss", str(st), "-t", str(dur), "-i", str(narration_path), "-ar", "16000", "-ac", "1", str(tmp_wav)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    with sr.AudioFile(str(tmp_wav)) as source:
        audio = r.record(source)
    try:
        txt = r.recognize_google(audio, language="hi-IN")
        print(f"[{st:5.2f}s - {en:5.2f}s] ({dur:4.2f}s): {txt}")
        transcripts.append({"start": st, "end": en, "dur": dur, "text": txt})
    except Exception as e:
        print(f"[{st:5.2f}s - {en:5.2f}s] ({dur:4.2f}s): (silence/noise)")

if tmp_wav.exists():
    tmp_wav.unlink()

with open("output/narration_speech_segments.json", "w", encoding="utf-8") as f:
    import json
    json.dump(transcripts, f, indent=2, ensure_ascii=False)
