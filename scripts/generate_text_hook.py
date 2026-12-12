"""
Generate an atmospheric, audio-synced animated Chaupai text-only intro clip (9:16 1080x1920).
Designed for sacred devotional Reels/Shorts openers where the verse is highlighted cleanly as narrated.
"""
import argparse
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


WIDTH = 1080
HEIGHT = 1920
FPS = 30
FONT_PATH = "C:/Windows/Fonts/Nirmala.ttc"


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 <= edge0:
        return 1.0 if x >= edge1 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def make_base_backdrop() -> np.ndarray:
    """Builds the rich obsidian-to-amber devotional radial backdrop as float32 HxWx3."""
    y = np.linspace(-1.0, 1.0, HEIGHT, dtype=np.float32)[:, None]
    x = np.linspace(-1.0, 1.0, WIDTH, dtype=np.float32)[None, :]
    # Subtle vertical oval centered slightly above vertical center (y_center ~ -0.05)
    dist = np.sqrt((x * 1.15) ** 2 + ((y + 0.05) * 0.85) ** 2)
    radial = np.clip(1.0 - dist / 1.35, 0.0, 1.0) ** 1.7

    # Deep obsidian edges (#070302) to warm dark sandalwood/maroon center (#231006)
    base_r = 7.0 + radial * 30.0
    base_g = 3.0 + radial * 14.0
    base_b = 2.0 + radial * 5.0
    bg = np.stack([base_r, base_g, base_b], axis=-1)

    # Very subtle film-grain variation so dark gradients never band in H.264
    rng = np.random.default_rng(42)
    grain = rng.normal(0.0, 1.1, (HEIGHT, WIDTH, 1)).astype(np.float32)
    return np.clip(bg + grain, 0.0, 255.0)


def fit_line_font(words: list[str], max_width: int, start_size: int = 78) -> ImageFont.FreeTypeFont:
    """Picks the largest Bold Nirmala UI size where the full Devanagari line fits cleanly."""
    line_text = " ".join(words)
    probe_img = Image.new("RGBA", (10, 10))
    probe_draw = ImageDraw.Draw(probe_img)
    for size in range(start_size, 42, -2):
        font = ImageFont.truetype(FONT_PATH, size, index=1)
        w = probe_draw.textlength(line_text, font=font)
        if w <= max_width:
            return font
    return ImageFont.truetype(FONT_PATH, 42, index=1)


def compute_word_positions(
    words: list[str],
    font: ImageFont.FreeTypeFont,
    center_x: int,
    baseline_y: int,
) -> list[dict]:
    """Computes centered (x, y) coordinates for each word with Devanagari-safe spacing."""
    probe_img = Image.new("RGBA", (10, 10))
    probe_draw = ImageDraw.Draw(probe_img)
    space_w = probe_draw.textlength(" ", font=font) * 1.18
    widths = [probe_draw.textlength(w, font=font) for w in words]
    total_w = sum(widths) + space_w * max(0, len(words) - 1)

    cur_x = center_x - total_w / 2.0
    items = []
    for w, w_px in zip(words, widths):
        items.append({
            "text": w,
            "x": cur_x,
            "y": baseline_y,
            "cx": cur_x + w_px / 2.0,
            "w": w_px,
        })
        cur_x += w_px + space_w
    return items


def render_word_sprite(text: str, font: ImageFont.FreeTypeFont, color: tuple, pad: int = 36) -> tuple[Image.Image, Image.Image]:
    """Pre-renders sharp glyph sprite and soft golden aura glow sprite anchored on shared baseline (ls)."""
    probe = Image.new("RGBA", (10, 10))
    pd = ImageDraw.Draw(probe)
    bbox = pd.textbbox((0, 0), text, font=font, anchor="ls")
    w = max(2, int(math.ceil(bbox[2] - bbox[0])) + pad * 2)

    baseline_y = 145
    canvas = Image.new("RGBA", (w, 240), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, baseline_y), text, font=font, fill=color, anchor="ls")

    glow = Image.new("RGBA", (w, 240), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.text((pad, baseline_y), text, font=font, fill=(255, 196, 68, 210), anchor="ls")
    glow = glow.filter(ImageFilter.GaussianBlur(radius=14))
    return canvas, glow


def draw_sacred_frame(draw: ImageDraw.ImageDraw, alpha_f: float) -> None:
    """Draws delicate antique-gold corner ornaments framing the central verse."""
    a_line = int(85 * alpha_f)
    a_accent = int(165 * alpha_f)
    col_line = (218, 174, 88, a_line)
    col_accent = (242, 200, 108, a_accent)

    left, top, right, bottom = 92, 540, WIDTH - 92, 1340
    draw.rectangle([left, top, right, bottom], outline=col_line, width=2)

    # Inner subtle offset frame corners
    c_len = 46
    in_l, in_t, in_r, in_b = left + 14, top + 14, right - 14, bottom - 14
    corners = [
        [(in_l, in_t + c_len), (in_l, in_t), (in_l + c_len, in_t)],
        [(in_r - c_len, in_t), (in_r, in_t), (in_r, in_t + c_len)],
        [(in_l, in_b - c_len), (in_l, in_b), (in_l + c_len, in_b)],
        [(in_r - c_len, in_b), (in_r, in_b), (in_r, in_b - c_len)],
    ]
    for pts in corners:
        draw.line(pts, fill=col_accent, width=3)


def generate_text_hook_video(
    output_path: Path,
    header_text: str,
    lines_config: list[dict],
    footer_text: str,
    duration: float = 4.80,
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    total_frames = int(round(duration * FPS))

    print(f"[i] Rendering animated Chaupai text hook ({total_frames} frames @ {FPS}fps, {duration:.2f}s)...")
    base_bg = make_base_backdrop()

    # Prebuild soft radial diya aura mask
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    aura_dist = np.sqrt(((xx - WIDTH / 2.0) / 540.0) ** 2 + ((yy - 930.0) / 520.0) ** 2)
    aura_mask = np.clip(1.0 - aura_dist, 0.0, 1.0) ** 2.2
    aura_rgb = aura_mask[:, :, None] * np.array([255.0, 178.0, 56.0], dtype=np.float32)[None, None, :]

    # Seeded drifting golden ember particles
    rng = random.Random(108)
    particles = [
        {
            "x0": rng.uniform(70, WIDTH - 70),
            "y0": rng.uniform(350, HEIGHT - 280),
            "vy": rng.uniform(22.0, 58.0),
            "vx": rng.uniform(-9.0, 9.0),
            "phase": rng.uniform(0.0, math.tau),
            "r": rng.uniform(1.8, 4.6),
            "alpha": rng.uniform(0.25, 0.85),
        }
        for _ in range(34)
    ]

    # Fonts
    header_font = ImageFont.truetype(FONT_PATH, 34, index=1)
    footer_font = ImageFont.truetype(FONT_PATH, 32, index=0)

    # Line fonts & word sprites (y positions are typographic baselines)
    max_text_w = WIDTH - 230  # generous margins inside sacred frame
    line_y_positions = [890, 1040] if len(lines_config) == 2 else [955]

    prepared_lines = []
    for idx, lcfg in enumerate(lines_config):
        words = lcfg["words"]
        timings = lcfg["word_starts"]
        font = fit_line_font(words, max_width=max_text_w, start_size=76)
        layout = compute_word_positions(words, font, WIDTH // 2, line_y_positions[idx])
        sprites = []
        for item, start_t in zip(layout, timings):
            sp_idle, gl_idle = render_word_sprite(item["text"], font, (238, 222, 188, 255))
            sp_active, gl_active = render_word_sprite(item["text"], font, (255, 244, 198, 255))
            sprites.append({
                **item,
                "start_t": float(start_t),
                "sp_idle": sp_idle,
                "sp_active": sp_active,
                "gl_active": gl_active,
            })
        prepared_lines.append({
            "reveal_t": float(lcfg.get("reveal_t", timings[0] - 0.15)),
            "end_t": float(lcfg.get("end_t", timings[-1] + 0.55)),
            "y": line_y_positions[idx],
            "sprites": sprites,
        })

    # Pipe raw RGB24 frames directly into ffmpeg H.264 lossless-visually (crf 16)
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-t", f"{duration:.3f}",
        str(output_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    for frame_idx in range(total_frames):
        t = frame_idx / FPS

        # Subtle breathing glow behind typography
        pulse = 0.08 + 0.045 * math.sin(t * 2.1)
        frame_np = np.clip(base_bg + aura_rgb * pulse, 0.0, 255.0).astype(np.uint8)
        canvas = Image.fromarray(frame_np, mode="RGB").convert("RGBA")

        overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        odraw = ImageDraw.Draw(overlay)

        # 1. Floating golden embers
        for p in particles:
            px = p["x0"] + p["vx"] * t + 10.0 * math.sin(t * 1.4 + p["phase"])
            py = p["y0"] - p["vy"] * t
            flicker = 0.55 + 0.45 * math.sin(t * 3.2 + p["phase"])
            pa = int(255 * p["alpha"] * flicker * smoothstep(0.0, 0.35, t))
            if pa > 4:
                r_outer = p["r"] * 2.2
                odraw.ellipse(
                    [px - r_outer, py - r_outer, px + r_outer, py + r_outer],
                    fill=(255, 190, 72, int(pa * 0.28)),
                )
                r = p["r"]
                odraw.ellipse(
                    [px - r, py - r, px + r, py + r],
                    fill=(255, 226, 145, pa),
                )

        # 2. Sacred frame + top epigraph
        frame_alpha = ease_out_cubic(t / 0.45)
        draw_sacred_frame(odraw, frame_alpha)

        hdr_alpha = int(235 * frame_alpha)
        hdr_y = 660 + int(14 * (1.0 - frame_alpha))
        odraw.text((WIDTH // 2, hdr_y), header_text, font=header_font, fill=(232, 188, 98, hdr_alpha), anchor="mm")

        # Expanding golden hairline divider below header
        div_half = int(210 * ease_out_cubic(t / 0.50))
        if div_half > 2:
            odraw.line(
                [(WIDTH // 2 - div_half, 718), (WIDTH // 2 + div_half, 718)],
                fill=(232, 188, 98, int(190 * frame_alpha)),
                width=2,
            )
            # Center diamond bindu
            d_s = 5
            odraw.polygon(
                [(WIDTH // 2, 718 - d_s), (WIDTH // 2 + d_s, 718), (WIDTH // 2, 718 + d_s), (WIDTH // 2 - d_s, 718)],
                fill=(255, 215, 118, int(230 * frame_alpha)),
            )

        canvas = Image.alpha_composite(canvas, overlay)

        # 3. Synchronized Chaupai lines & word-by-word illumination
        for l_idx, line in enumerate(prepared_lines):
            reveal = smoothstep(line["reveal_t"], line["reveal_t"] + 0.28, t)
            if reveal <= 0.01:
                continue
            y_slide = int(round(14.0 * (1.0 - reveal)))

            # Faint golden underline sweeps across below lower matras while reading this line
            line_prog = smoothstep(line["sprites"][0]["start_t"], line["end_t"], t)
            if 0.02 < line_prog < 1.0:
                first_x = line["sprites"][0]["x"]
                last_x = line["sprites"][-1]["x"] + line["sprites"][-1]["w"]
                cur_ux = first_x + (last_x - first_x) * line_prog
                ul_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
                ul_draw = ImageDraw.Draw(ul_layer)
                ul_draw.line(
                    [(first_x, line["y"] + 34 + y_slide), (cur_ux, line["y"] + 34 + y_slide)],
                    fill=(255, 198, 72, int(135 * reveal)),
                    width=3,
                )
                canvas = Image.alpha_composite(canvas, ul_layer)

            for w_idx, sp in enumerate(line["sprites"]):
                w_start = sp["start_t"]
                if w_idx + 1 < len(line["sprites"]):
                    w_end = line["sprites"][w_idx + 1]["start_t"]
                else:
                    w_end = line["end_t"]

                # Active highlight curve: ramps cleanly on word start, lingers warmly, softens slightly after
                active_up = smoothstep(w_start - 0.06, w_start + 0.14, t)
                active_hold = 1.0 - 0.55 * smoothstep(w_end - 0.05, w_end + 0.35, t)
                glow_amt = active_up * active_hold * reveal

                px = int(round(sp["x"])) - 36
                py = int(round(sp["y"] + y_slide)) - 145

                if glow_amt > 0.04:
                    gl = sp["gl_active"].copy()
                    a_band = gl.split()[3].point(lambda p, g=glow_amt: int(p * g * 0.95))
                    gl.putalpha(a_band)
                    canvas.alpha_composite(gl, dest=(px, py))

                # Blend between idle ivory-gold (for read/upcoming words) and bright active gold-ivory
                spoken = smoothstep(w_start - 0.08, w_start + 0.12, t)
                base_alpha = reveal * (0.48 + 0.52 * spoken)

                sp_base = sp["sp_idle"].copy()
                sp_a = sp_base.split()[3].point(lambda p, ba=base_alpha: int(p * ba))
                sp_base.putalpha(sp_a)
                canvas.alpha_composite(sp_base, dest=(px, py))

                if glow_amt > 0.05:
                    sp_hi = sp["sp_active"].copy()
                    hi_a = sp_hi.split()[3].point(lambda p, g=glow_amt: int(p * g))
                    sp_hi.putalpha(hi_a)
                    canvas.alpha_composite(sp_hi, dest=(px, py))

        # 4. Subtle bottom diamond ornament fading in cleanly as Line 2 completes/reads
        foot_alpha = smoothstep(2.38, 3.05, t)
        if foot_alpha > 0.01:
            flayer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
            fdraw = ImageDraw.Draw(flayer)
            div_w = int(150 * foot_alpha)
            if div_w > 2:
                fdraw.line(
                    [(WIDTH // 2 - div_w, 1170), (WIDTH // 2 + div_w, 1170)],
                    fill=(220, 178, 92, int(130 * foot_alpha)),
                    width=2,
                )
                d_s = 5
                fdraw.polygon(
                    [(WIDTH // 2, 1170 - d_s), (WIDTH // 2 + d_s, 1170), (WIDTH // 2, 1170 + d_s), (WIDTH // 2 - d_s, 1170)],
                    fill=(242, 200, 108, int(195 * foot_alpha)),
                )
            if footer_text:
                fdraw.text(
                    (WIDTH // 2, 1225),
                    footer_text,
                    font=footer_font,
                    fill=(220, 178, 92, int(195 * foot_alpha)),
                    anchor="mm",
                )
            canvas = Image.alpha_composite(canvas, flayer)

        proc.stdin.write(canvas.convert("RGB").tobytes())

    proc.stdin.close()
    stderr_out = proc.stderr.read().decode("utf-8", errors="replace")
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg text hook render failed ({ret}):\n{stderr_out}")

    print(f"[+] Animated Chaupai text hook saved -> {output_path}")
    return output_path


def main():
    parser = argparse.ArgumentParser(description="Generate animated 9:16 Chaupai reading text intro clip.")
    parser.add_argument("--config", type=str, help="Optional JSON config file specifying lines and timings.")
    parser.add_argument(
        "--output",
        type=str,
        default="episodes/Episode_06_chaupai_04/raw_clips/ep6_01_chaupai_text_hook.mp4",
    )
    parser.add_argument("--duration", type=float, default=4.80)
    args = parser.parse_args()

    if args.config:
        cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
        header = cfg.get("header", "श्री हनुमान चालीसा  •  चौपाई ४")
        footer = cfg.get("footer", "॥ श्री राम दूत अतुलित बल धामा ॥")
        lines = cfg["lines"]
        duration = float(cfg.get("duration", args.duration))
    else:
        header = "श्री हनुमान चालीसा  •  चौपाई ४"
        footer = ""
        lines = [
            {
                "reveal_t": 0.00,
                "end_t": 2.02,
                "words": ["कंचन", "बरन", "बिराज", "सुबेसा।"],
                "word_starts": [0.00, 0.50, 0.98, 1.45],
            },
            {
                "reveal_t": 2.38,
                "end_t": 4.38,
                "words": ["कानन", "कुंडल", "कुंचित", "केसा॥"],
                "word_starts": [2.54, 2.98, 3.48, 3.92],
            },
        ]
        duration = args.duration

    generate_text_hook_video(
        output_path=Path(args.output),
        header_text=header,
        lines_config=lines,
        footer_text=footer,
        duration=duration,
    )


if __name__ == "__main__":
    main()
