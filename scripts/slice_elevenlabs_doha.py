import subprocess
from pathlib import Path

BASE = Path("assets/audio/elevenlabs")
src = BASE / "episode_2_doha_elevenlabs_narration.mp3"

out_l1 = BASE / "doha_line1.mp3"
out_l2 = BASE / "doha_line2.mp3"

# Line 1: 0.0s to 3.85s, with 0.15s fade-out -> total 3.85s
subprocess.run([
    "ffmpeg", "-y", "-i", str(src),
    "-ss", "0.0", "-to", "3.85",
    "-af", "afade=t=in:ss=0:d=0.05,afade=t=out:st=3.70:d=0.15",
    "-c:a", "libmp3lame", "-b:a", "192k",
    str(out_l1)
], check=True)

# Line 2: 4.20s to 8.55s (dur 4.35s), with 0.05s fade-in, 0.15s fade-out
subprocess.run([
    "ffmpeg", "-y", "-i", str(src),
    "-ss", "4.20", "-to", "8.55",
    "-af", "afade=t=in:ss=0:d=0.05,afade=t=out:st=4.15:d=0.20",
    "-c:a", "libmp3lame", "-b:a", "192k",
    str(out_l2)
], check=True)

print("Generated doha_line1.mp3 and doha_line2.mp3 successfully")
