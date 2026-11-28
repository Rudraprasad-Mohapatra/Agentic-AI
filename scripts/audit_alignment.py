import json
from pathlib import Path

raw_dir = Path("assets/raw_clips")
sb = json.load(open("episode_02_doha_2_hariharan.json", encoding="utf-8"))

print("=== SHOT TO FILE MAPPING AUDIT ===")
for s in sb["shots"]:
    sid = s["id"]
    target = s.get("file", "")
    exist_src = s.get("existing_source_file", "")
    p1 = raw_dir / target
    p2 = raw_dir / exist_src if exist_src else None
    
    chosen = "NONE"
    if p1.exists():
        chosen = p1.name
    elif p2 and p2.exists():
        chosen = p2.name
    else:
        m = list(raw_dir.glob(sid + "*.mp4"))
        if m:
            chosen = m[0].name
        else:
            pb = s.get("parent_beat", sid[:2])
            pm = list(raw_dir.glob(pb + "*.mp4"))
            if pm:
                chosen = f"PARENT_BEAT: {pm[0].name}"
    
    dur = s.get("duration", 0)
    text = s.get("narration_script", "")[:45]
    sub = s.get("subtitle_hindi", "")[:35]
    print(f"{sid:3s} | {dur:5.2f}s | {chosen:45s} | sub: {sub}")
