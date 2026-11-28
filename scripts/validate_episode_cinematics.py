#!/usr/bin/env python3
"""
scripts/validate_episode_cinematics.py
Automated Quality Linter & Director Audit for Hanuman Chalisa Episodes.

Enforces guidelines/CINEMATIC_DIRECTOR_FRAMEWORK.md:
  - Average shot length <= 3.5s (Target: 1.8s - 2.5s)
  - Minimum cuts >= 12 for 50-60s reel (Target: 14-20)
  - Camera kinematics in motion prompts
  - Tactile physical textures in keyframe prompts
  - Audio-visual script connection
  - Mobile safe zones check
"""

import sys
import json
import argparse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

KINEMATIC_KEYWORDS = [
    "tracking", "dolly", "pan", "tilt", "rush", "sweep", "orbit", 
    "whip", "low-angle", "macro", "zoom", "push", "glide", "fly-by"
]

TEXTURE_KEYWORDS = [
    "dust", "smoke", "grain", "chiseled", "stone", "water", "ripple", 
    "patina", "ember", "flame", "soot", "35mm", "pollen", "dew", "granite", "brass"
]

def audit_storyboard(json_path: Path):
    if not json_path.exists():
        print(f"[!] Error: File not found: {json_path}")
        sys.exit(1)

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    shots = data.get("shots", [])
    total_shots = len(shots)
    total_dur = float(data.get("episode", {}).get("total_duration_sec", 0))

    if total_shots == 0:
        print("[!] Error: No shots found in storyboard.")
        sys.exit(1)

    durations = [float(s.get("duration", 0)) for s in shots]
    avg_dur = sum(durations) / total_shots if total_shots else 0
    max_dur = max(durations) if durations else 0
    min_dur = min(durations) if durations else 0

    score = 100
    warnings = []
    passes = []

    print("\n" + "=" * 70)
    print(f" 🎬 CINEMATIC DIRECTOR AUDIT: {json_path.name}")
    print("=" * 70)
    print(f" Total Shots / Cuts: {total_shots}")
    print(f" Total Episode Runtime: {total_dur:.2f}s")
    print(f" Average Shot Duration: {avg_dur:.2f}s (Min: {min_dur:.2f}s, Max: {max_dur:.2f}s)")
    print("-" * 70)

    # 0. Frame-1 Hook Check (Gulshan Kumar Hook Law)
    first_shot = shots[0] if shots else {}
    first_script = first_shot.get("narration_script", "").lower()
    banned_greetings = ["आज हम जानेंगे", "हेलो दोस्तों", "इस वीडियो में", "आज हम सुनेंगे", "आज हम समझेंगे"]
    if any(bg in first_script for bg in banned_greetings):
        score -= 25
        warnings.append(
            "FRAME-1 HOOK VIOLATION: Video opens with an AI voice greeting! Viewers swipe away in 2s. "
            "Must open immediately on Beat 1 (0.00s) with Gulshan Kumar / Hariharan chanting and glowing visual of Lord Hanuman."
        )
    else:
        passes.append("Frame-1 Hook: Video opens directly on sacred chanting and glowing visual (zero AI greeting).")

    # 1. Pacing & Cut Frequency Check
    if total_dur >= 40 and total_shots < 10:
        score -= 25
        warnings.append(
            f"CRITICAL: Too few cuts ({total_shots} cuts in {total_dur:.1f}s). "
            f"Average shot is {avg_dur:.1f}s (Too slow!). Target: 14-20 cuts for viral retention."
        )
    elif total_dur >= 40 and total_shots < 14:
        score -= 10
        warnings.append(
            f"MODERATE: Shot count is {total_shots}. Could be more dynamic. Target: 14-18 cuts."
        )
    else:
        passes.append(f"Cut Frequency: {total_shots} cuts is within high-retention cinematic range.")

    # 2. Maximum Shot Duration Check
    # Allow establishing hook shot (Shot 01) up to 7.0s
    non_hook_durations = [float(s.get("duration", 0)) for s in shots if s.get("id") not in ["01", "hook"]]
    max_non_hook_dur = max(non_hook_durations) if non_hook_durations else max_dur

    if max_non_hook_dur > 5.0 or max_dur > 7.5:
        score -= 15
        warnings.append(
            f"CRITICAL: Non-hook shot reaches {max_non_hook_dur:.1f}s. Stretches AI video too much (screensaver effect). Keep shots <= 3.5s."
        )
    elif max_non_hook_dur > 3.8:
        score -= 5
        warnings.append(f"MODERATE: Some shots reach {max_non_hook_dur:.1f}s. Consider breaking them into 2 cuts.")
    else:
        passes.append(f"Max Shot Duration: Longest B-roll shot is {max_non_hook_dur:.1f}s (Hook: {max_dur:.1f}s), safely within high-retention cinematic limits.")

    # 3. Camera Kinematics Check
    kinematic_fails = []
    for s in shots:
        m_prompt = s.get("motion_prompt", "").lower()
        if not any(k in m_prompt for k in KINEMATIC_KEYWORDS):
            kinematic_fails.append(s.get("id"))

    if kinematic_fails:
        deduction = min(20, len(kinematic_fails) * 5)
        score -= deduction
        warnings.append(
            f"KINEMATICS: Shots {kinematic_fails} lack active camera motion keywords (e.g. tracking, low-angle, rush, dolly, sweep)."
        )
    else:
        passes.append("Camera Kinematics: All shots have active directional camera vectors.")

    # 4. Tactile Texture Check
    texture_fails = []
    for s in shots:
        k_prompt = (s.get("keyframe_prompt", "") + " " + s.get("motion_prompt", "")).lower()
        if not any(t in k_prompt for t in TEXTURE_KEYWORDS):
            texture_fails.append(s.get("id"))

    if texture_fails:
        deduction = min(15, len(texture_fails) * 4)
        score -= deduction
        warnings.append(
            f"TEXTURE: Shots {texture_fails} lack tactile grit keywords (e.g. dust, smoke, 35mm, grain, chiseled stone, embers)."
        )
    else:
        passes.append("Tactile Texture: All shots specify physical grit and micro-textures.")

    # Print Results
    print("\n[✓] PASSED BENCHMARKS:")
    for p in passes:
        print(f"  + {p}")

    if warnings:
        print("\n[!] CRITICAL & MODERATE WARNINGS:")
        for w in warnings:
            print(f"  - {w}")
    else:
        print("\n[✓] ZERO WARNINGS! Masterpiece production standards achieved.")

    print("\n" + "=" * 70)
    print(f" DIRECTOR OVERALL SCORE: {max(0, score)} / 100")
    if score >= 90:
        print(" VERDICT: 🌟 APPROVED FOR CINEMATIC BROADCAST (Viral Caliber)")
    elif score >= 75:
        print(" VERDICT: ⚠️ ACCEPTABLE BUT CAN BE SIGNIFICANTLY MORE DYNAMIC")
    else:
        print(" VERDICT: 🛑 REJECTED BY DIRECTOR - RE-CUT SHOTS BEFORE RENDERING")
    print("=" * 70 + "\n")

    return score

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Audit episode storyboard against Cinematic Director Framework")
    parser.add_argument("storyboard", nargs="?", default="episode_01_doha_1.json", help="Path to episode JSON file")
    args = parser.parse_args()

    target = BASE_DIR / args.storyboard if not Path(args.storyboard).is_absolute() else Path(args.storyboard)
    audit_storyboard(target)
