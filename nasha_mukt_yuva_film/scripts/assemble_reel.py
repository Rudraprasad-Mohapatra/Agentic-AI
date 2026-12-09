#!/usr/bin/env python3
"""
nasha_mukt_yuva_film/scripts/assemble_reel.py
Standalone 9:16 Competition Reel Assembler for "Nasha Mukt Yuva for Viksit Bharat".
100% isolated from the Hanuman Chalisa series.

Builds:
  1. Slices single-pass ElevenLabs voiceover_master.mp3 into 9 exact spoken segments
     (tightening internal silence in Segment 5 slightly so Clip 5 stays <= 1.28x speed).
  2. Renders 3 bespoke 1080x1920 graphic cards (Opening Collab Card, Odisha Reality Card,
     and Closing 14446 Helpline End Card blurred seamlessly from Clip 6's final frame).
  3. Synthesizes an original, 100% royalty-free emotional ambient piano/pad score
     synchronized to the story's mood transitions (melancholy -> urgent pulse -> hopeful resolve).
  4. Scales & grades all 6 Google Flow clips to 1080x1920 @ 30fps (cropping Kodak borders on Clip 5),
     applies dynamic audio ducking under the voiceover, burns mobile-safe Devanagari ASS subtitles,
     and exports final H.264 MP4 into nasha_mukt_yuva_film/exports/.
"""

import os
import sys
import wave
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_CLIPS_DIR = PROJECT_DIR / "raw_clips"
AUDIO_DIR = PROJECT_DIR / "audio"
EXPORTS_DIR = PROJECT_DIR / "exports"
TMP_DIR = EXPORTS_DIR / ".tmp_build"

REF_IMAGES_DIR = PROJECT_DIR / "reference_images"
VO_MASTER = AUDIO_DIR / "voiceover_master.mp3"
WIDTH, HEIGHT = 1080, 1920
FPS = 30

# Windows Fonts with full Devanagari + Latin shaping (PIL raqm=True)
FONT_NIRMALA_BOLD = r"C:\Windows\Fonts\Nirmala.ttc"  # Index 1 is Bold in Nirmala.ttc
FONT_SEGOE_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SEGOE_REG = r"C:\Windows\Fonts\segoeui.ttf"


def run_cmd(cmd, desc=""):
    if desc:
        print(f"[>] {desc}...")
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
    if res.returncode != 0:
        print(f"[!] Failed: {' '.join(str(c) for c in cmd)}")
        print(res.stderr)
        raise RuntimeError(f"Command failed with exit code {res.returncode}")
    return res


def get_duration(media_path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(media_path)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True
    )
    return float(res.stdout.strip())


def load_font(path: str, size: int, index: int = 0):
    try:
        return ImageFont.truetype(path, size=size, index=index)
    except Exception:
        return ImageFont.truetype(FONT_SEGOE_BOLD, size=size)


def draw_centered_wrapped(draw: ImageDraw.ImageDraw, text: str, font, y_start: int, max_width: int, fill, line_spacing: int = 16, center_x: int = 510):
    """Wraps text cleanly inside safe mobile margins and draws centered."""
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        test = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    y = y_start
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        draw.text((center_x - w // 2, y), line, font=font, fill=fill)
        y += h + line_spacing
    return y


def draw_pill(draw: ImageDraw.ImageDraw, text: str, font, center_x: int, y_top: int, bg_color, border_color, text_color, pad_x: int = 38, pad_y: int = 18, radius: int = 34):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x0 = center_x - tw // 2 - pad_x
    x1 = center_x + tw // 2 + pad_x
    y0 = y_top
    y1 = y_top + th + pad_y * 2
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=bg_color, outline=border_color, width=3)
    draw.text((center_x - tw // 2, y0 + pad_y - bbox[1] // 2), text, font=font, fill=text_color)
    return y1


def create_radial_bg(top_rgb, bottom_rgb, glow_rgb, glow_center=(540, 760), glow_radius=620) -> Image.Image:
    """Creates a smooth vertical gradient with subtle atmospheric center glow."""
    arr = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
    t = np.linspace(0.0, 1.0, HEIGHT)[:, None, None]
    for c in range(3):
        arr[:, :, c] = top_rgb[c] * (1.0 - t[:, :, 0]) + bottom_rgb[c] * t[:, :, 0]

    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH]
    dist = np.sqrt((xx - glow_center[0]) ** 2 + (yy - glow_center[1]) ** 2)
    glow = np.clip(1.0 - dist / glow_radius, 0.0, 1.0) ** 2.2
    for c in range(3):
        arr[:, :, c] = np.clip(arr[:, :, c] + glow * glow_rgb[c], 0, 255)

    # Subtle 35mm texture grain so cards match filmed clips
    rng = np.random.default_rng(42)
    grain = rng.normal(0, 2.2, (HEIGHT, WIDTH, 1))
    arr = np.clip(arr + grain, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


def make_circle_avatar(img_path: Path, size: int, trim_white: bool = False, border_rgba=(255, 210, 105, 240)) -> Image.Image:
    """Creates a sharp anti-aliased circular badge, auto-trimming excess white margins on square logos."""
    src = Image.open(img_path).convert("RGBA")
    if trim_white:
        arr = np.array(src)
        # Find content pixels (non-near-white)
        mask_fg = np.min(arr[:, :, :3], axis=2) < 238
        ys, xs = np.where(mask_fg)
        if len(xs) > 0 and len(ys) > 0:
            x0, x1 = int(xs.min()), int(xs.max()) + 1
            y0, y1 = int(ys.min()), int(ys.max()) + 1
            fg = src.crop((x0, y0, x1, y1))
            side = int(max(fg.width, fg.height) * 1.32)
            sq = Image.new("RGBA", (side, side), (255, 255, 255, 255))
            sq.paste(fg, ((side - fg.width) // 2, (side - fg.height) // 2), fg)
            src = sq

    ss = size * 4
    resized = src.resize((ss, ss), Image.Resampling.LANCZOS)
    circle_mask = Image.new("L", (ss, ss), 0)
    md = ImageDraw.Draw(circle_mask)
    md.ellipse([4, 4, ss - 5, ss - 5], fill=255)

    out_ss = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    out_ss.paste(resized, (0, 0), circle_mask)
    bd = ImageDraw.Draw(out_ss)
    bd.ellipse([4, 4, ss - 5, ss - 5], outline=border_rgba, width=10)
    return out_ss.resize((size, size), Image.Resampling.LANCZOS)


def paste_collab_trio(canvas: Image.Image, center_x: int, y_top: int, avatar_size: int = 96, gap: int = 24) -> int:
    """Pastes MY Bharat + Nasha Mukt Yuva + Nexora circular logos horizontally centered."""
    p_myb = REF_IMAGES_DIR / "mybharatgovprofileimage.jpg"
    p_nmy = REF_IMAGES_DIR / "nashamuktyouvaprofileimage.jpg"
    p_nex = REF_IMAGES_DIR / "nexora_channel_badge.png"

    av_myb = make_circle_avatar(p_myb, avatar_size, trim_white=True, border_rgba=(255, 193, 75, 245))
    av_nmy = make_circle_avatar(p_nmy, avatar_size, trim_white=True, border_rgba=(255, 193, 75, 245))
    av_nex = make_circle_avatar(p_nex, avatar_size, trim_white=False, border_rgba=(125, 211, 252, 240))

    total_w = avatar_size * 3 + gap * 2
    x_start = center_x - total_w // 2
    canvas_rgba = canvas.convert("RGBA")
    for idx, av in enumerate([av_myb, av_nmy, av_nex]):
        x = x_start + idx * (avatar_size + gap)
        canvas_rgba.paste(av, (x, y_top), av)
    canvas.paste(canvas_rgba.convert("RGB"))
    return y_top + avatar_size


def generate_frosted_corner_assets():
    """
    Creates two 1080x1920 assets for a true Apple-style frosted-glass corner collab badge:
      1) collab_glass_mask.png (L grayscale): rounded capsule mask at (764,1670)-(1048,1852)
      2) collab_glass_fg.png (RGBA): subtle translucent glass rim + 3 circular logos + crisp label
    """
    x0, y0, x1, y1 = 764, 1670, 1048, 1852
    pw, ph = x1 - x0, y1 - y0
    mask = Image.new("L", (pw, ph), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=34, fill=255)
    mask_path = TMP_DIR / "collab_glass_mask_patch.png"
    mask.save(mask_path)

    fg = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(fg)
    # Very light translucent glass tint + clean soft rim (no opaque black box!)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=34, fill=(14, 18, 28, 62), outline=(255, 225, 160, 145), width=2)

    av_size = 78
    gap = 10
    p_nex = REF_IMAGES_DIR / "nexora_channel_badge.png"
    p_nmy = REF_IMAGES_DIR / "nashamuktyouvaprofileimage.jpg"
    p_myb = REF_IMAGES_DIR / "mybharatgovprofileimage.jpg"

    av_nex = make_circle_avatar(p_nex, av_size, trim_white=False, border_rgba=(125, 211, 252, 245))
    av_nmy = make_circle_avatar(p_nmy, av_size, trim_white=True, border_rgba=(255, 193, 75, 245))
    av_myb = make_circle_avatar(p_myb, av_size, trim_white=True, border_rgba=(255, 193, 75, 245))

    total_av_w = av_size * 3 + gap * 2
    ax = (x0 + x1) // 2 - total_av_w // 2
    ay = y0 + 18
    for idx, av in enumerate([av_myb, av_nmy, av_nex]):
        fg.paste(av, (ax + idx * (av_size + gap), ay), av)

    f_lbl1 = load_font(FONT_SEGOE_BOLD, 19)
    f_lbl2 = load_font(FONT_SEGOE_BOLD, 20)
    t1 = "MY BHARAT  ×  NEXORA"
    t2 = "#NashaMuktYuva"
    cx_box = (x0 + x1) // 2
    b1 = draw.textbbox((0, 0), t1, font=f_lbl1)
    b2 = draw.textbbox((0, 0), t2, font=f_lbl2)
    # Subtle text shadow for readability over light or dark blurred scenes
    for dx, dy in [(1, 1), (0, 2)]:
        draw.text((cx_box - (b1[2] - b1[0]) // 2 + dx, ay + av_size + 12 + dy), t1, font=f_lbl1, fill=(0, 0, 0, 175))
        draw.text((cx_box - (b2[2] - b2[0]) // 2 + dx, ay + av_size + 38 + dy), t2, font=f_lbl2, fill=(0, 0, 0, 175))
    draw.text((cx_box - (b1[2] - b1[0]) // 2, ay + av_size + 12), t1, font=f_lbl1, fill=(255, 244, 214, 255))
    draw.text((cx_box - (b2[2] - b2[0]) // 2, ay + av_size + 38), t2, font=f_lbl2, fill=(147, 224, 255, 255))

    fg_path = TMP_DIR / "collab_glass_fg.png"
    fg.save(fg_path)
    return mask_path, fg_path


def generate_live_card_overlays():
    """
    Creates transparent RGBA overlays for Opening Card (seg0) and Odisha Card (seg6)
    so they composite over live moving cinematic footage instead of dead black backgrounds.
    """
    f_title_lg = load_font(FONT_SEGOE_BOLD, 64)
    f_sub_md = load_font(FONT_SEGOE_REG, 36)
    f_pill = load_font(FONT_SEGOE_BOLD, 34)
    f_hi_md = load_font(FONT_NIRMALA_BOLD, 42, index=1)
    f_stat = load_font(FONT_NIRMALA_BOLD, 78, index=1)
    cx = 515

    # Soft radial dark scrim helper (keeps live motion visible around edges while making text pop)
    def make_scrim(tint_rgb=(8, 12, 20), max_alpha=185, min_alpha=95):
        yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH]
        dist = np.sqrt((xx - cx) ** 2 + (yy - 820) ** 2)
        radial = np.clip(1.0 - dist / 950.0, 0.0, 1.0)
        alpha = (min_alpha + (max_alpha - min_alpha) * (radial ** 1.4)).astype(np.uint8)
        arr = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
        arr[:, :, 0] = tint_rgb[0]
        arr[:, :, 1] = tint_rgb[1]
        arr[:, :, 2] = tint_rgb[2]
        arr[:, :, 3] = alpha
        return Image.fromarray(arr, mode="RGBA")

    # 1. Opening Collaboration Transparent Overlay
    ov0 = make_scrim((8, 12, 22), max_alpha=170, min_alpha=85)
    d0 = ImageDraw.Draw(ov0)
    top_y = 390
    d0.rectangle([cx - 210, top_y, cx - 70, top_y + 8], fill=(255, 153, 51, 255))
    d0.rectangle([cx - 70, top_y, cx + 70, top_y + 8], fill=(245, 245, 245, 255))
    d0.rectangle([cx + 70, top_y, cx + 210, top_y + 8], fill=(19, 136, 8, 255))

    y = draw_centered_wrapped(d0, "NASHA MUKT YUVA", f_title_lg, top_y + 46, 820, (255, 215, 110, 255), center_x=cx)
    y = draw_centered_wrapped(d0, "FOR VIKSIT BHARAT", load_font(FONT_SEGOE_BOLD, 50), y + 6, 820, (250, 250, 255, 255), center_x=cx)
    y = draw_centered_wrapped(d0, "Youth Awareness Reel Initiative", f_sub_md, y + 22, 800, (215, 224, 238, 255), center_x=cx)

    # Paste 3 circular logos directly onto RGBA overlay
    av_size, gap = 108, 28
    p_nex = REF_IMAGES_DIR / "nexora_channel_badge.png"
    p_nmy = REF_IMAGES_DIR / "nashamuktyouvaprofileimage.jpg"
    p_myb = REF_IMAGES_DIR / "mybharatgovprofileimage.jpg"
    avs = [
        make_circle_avatar(p_myb, av_size, trim_white=True, border_rgba=(255, 193, 75, 245)),
        make_circle_avatar(p_nmy, av_size, trim_white=True, border_rgba=(255, 193, 75, 245)),
        make_circle_avatar(p_nex, av_size, trim_white=False, border_rgba=(125, 211, 252, 245)),
    ]
    x_start = cx - (av_size * 3 + gap * 2) // 2
    y_av = y + 34
    for idx, av in enumerate(avs):
        ov0.paste(av, (x_start + idx * (av_size + gap), y_av), av)
    y = y_av + av_size

    y = draw_pill(d0, "@mybharatgov  ×  @nashamuktyuva", f_pill, cx, y + 30, (16, 24, 38, 215), (255, 193, 75, 245), (255, 238, 185, 255))
    y = draw_centered_wrapped(d0, "#NashaMuktYuva", load_font(FONT_SEGOE_BOLD, 34), y + 26, 760, (147, 224, 255, 255), center_x=cx)
    d0.line([cx - 180, y + 30, cx + 180, y + 30], fill=(200, 210, 225, 130), width=2)
    draw_centered_wrapped(d0, "एक गलत आदत... और पूरा परिवार बिखर जाता है।", f_hi_md, y + 62, 800, (255, 255, 255, 255), center_x=cx)
    ov0_path = TMP_DIR / "00_opening_collab_overlay.png"
    ov0.save(ov0_path)

    # 2. Odisha Reality Check Transparent Overlay
    ov6 = make_scrim((18, 8, 10), max_alpha=195, min_alpha=115)
    d6 = ImageDraw.Draw(ov6)
    y = draw_pill(d6, "DECEMBER 2026  •  REALITY CHECK", load_font(FONT_SEGOE_BOLD, 30), cx, 450, (65, 16, 22, 225), (239, 68, 68, 245), (254, 215, 215, 255), pad_x=34, pad_y=14)
    y = draw_centered_wrapped(d6, "ओडिशा (सिमुलिया) ज़हरीली शराब त्रासदी", f_hi_md, y + 48, 820, (240, 244, 248, 255), center_x=cx)
    y = draw_centered_wrapped(d6, "41 ज़िंदगियाँ ख़त्म", f_stat, y + 26, 820, (252, 129, 129, 255), center_x=cx)
    d6.line([cx - 190, y + 26, cx + 190, y + 26], fill=(220, 80, 80, 175), width=3)
    y = draw_centered_wrapped(
        d6,
        "हाल ही में ओडिशा के सिमुलिया में ज़हरीली शराब ने 41 ज़िंदगियाँ छीन लीं...",
        f_hi_md, y + 60, 820, (255, 255, 255, 255), line_spacing=18, center_x=cx
    )
    draw_centered_wrapped(
        d6,
        "और सैकड़ों परिवारों के घर एक रात में उजाड़ दिए।",
        f_hi_md, y + 26, 820, (253, 224, 71, 255), line_spacing=18, center_x=cx
    )
    ov6_path = TMP_DIR / "06_odisha_reality_overlay.png"
    ov6.save(ov6_path)
    return ov0_path, ov6_path


def generate_corner_collab_overlay() -> Path:
    """
    Creates a sleek dark-glass 3-logo collaboration capsule positioned directly over
    the bottom-right AI mark (x=766..1046, y=1670..1850 on 1080x1920) for Clips 1-6.
    """
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)

    x0, y0, x1, y1 = 764, 1670, 1048, 1852
    draw.rounded_rectangle([x0, y0, x1, y1], radius=34, fill=(10, 14, 24, 242), outline=(255, 200, 95, 190), width=3)

    av_size = 78
    gap = 10
    p_nex = REF_IMAGES_DIR / "nexora_channel_badge.png"
    p_nmy = REF_IMAGES_DIR / "nashamuktyouvaprofileimage.jpg"
    p_myb = REF_IMAGES_DIR / "mybharatgovprofileimage.jpg"

    av_nex = make_circle_avatar(p_nex, av_size, trim_white=False, border_rgba=(125, 211, 252, 245))
    av_nmy = make_circle_avatar(p_nmy, av_size, trim_white=True, border_rgba=(255, 193, 75, 245))
    av_myb = make_circle_avatar(p_myb, av_size, trim_white=True, border_rgba=(255, 193, 75, 245))

    total_av_w = av_size * 3 + gap * 2
    ax = (x0 + x1) // 2 - total_av_w // 2
    ay = y0 + 18
    for idx, av in enumerate([av_myb, av_nmy, av_nex]):
        ov.paste(av, (ax + idx * (av_size + gap), ay), av)

    f_lbl1 = load_font(FONT_SEGOE_BOLD, 19)
    f_lbl2 = load_font(FONT_SEGOE_BOLD, 20)
    t1 = "MY BHARAT  ×  NEXORA"
    t2 = "#NashaMuktYuva"
    cx_box = (x0 + x1) // 2
    b1 = draw.textbbox((0, 0), t1, font=f_lbl1)
    b2 = draw.textbbox((0, 0), t2, font=f_lbl2)
    draw.text((cx_box - (b1[2] - b1[0]) // 2, ay + av_size + 12), t1, font=f_lbl1, fill=(245, 232, 190, 255))
    draw.text((cx_box - (b2[2] - b2[0]) // 2, ay + av_size + 38), t2, font=f_lbl2, fill=(125, 211, 252, 255))

    ov_path = TMP_DIR / "collab_corner_overlay.png"
    ov.save(ov_path)
    return ov_path


def generate_graphic_cards(branded_mode: bool = False):
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    f_brand_hi = load_font(FONT_NIRMALA_BOLD, 46, index=1)
    f_title_lg = load_font(FONT_SEGOE_BOLD, 64)
    f_sub_md = load_font(FONT_SEGOE_REG, 36)
    f_pill = load_font(FONT_SEGOE_BOLD, 34)
    f_hi_lg = load_font(FONT_NIRMALA_BOLD, 56, index=1)
    f_hi_md = load_font(FONT_NIRMALA_BOLD, 42, index=1)
    f_stat = load_font(FONT_NIRMALA_BOLD, 78, index=1)

    # Note: center_x=515 keeps right margin X > 940 completely free of IG Reels buttons!
    cx = 515

    # 1. Opening Collaboration Card (00_opening_collab_card.png)
    img0 = create_radial_bg((10, 14, 24), (6, 8, 14), (48, 36, 14), glow_center=(cx, 780), glow_radius=680)
    d0 = ImageDraw.Draw(img0)
    # Subtle Indian tricolor accent line at top of card area
    top_y = 390 if branded_mode else 470
    d0.rectangle([cx - 210, top_y, cx - 70, top_y + 8], fill=(255, 153, 51))
    d0.rectangle([cx - 70, top_y, cx + 70, top_y + 8], fill=(245, 245, 245))
    d0.rectangle([cx + 70, top_y, cx + 210, top_y + 8], fill=(19, 136, 8))

    y = draw_centered_wrapped(d0, "NASHA MUKT YUVA", f_title_lg, top_y + 46, 820, (255, 215, 110), center_x=cx)
    y = draw_centered_wrapped(d0, "FOR VIKSIT BHARAT", load_font(FONT_SEGOE_BOLD, 50), y + 6, 820, (245, 247, 250), center_x=cx)
    y = draw_centered_wrapped(d0, "Youth Awareness Reel Initiative", f_sub_md, y + 22, 800, (185, 195, 212), center_x=cx)
    if branded_mode:
        y = paste_collab_trio(img0, cx, y + 34, avatar_size=108, gap=28)
        d0 = ImageDraw.Draw(img0)
    y = draw_pill(d0, "@mybharatgov  ×  @nashamuktyuva", f_pill, cx, y + 30, (22, 30, 46), (255, 193, 75), (255, 232, 165))
    y = draw_centered_wrapped(d0, "#NashaMuktYuva", load_font(FONT_SEGOE_BOLD, 34), y + 26, 760, (125, 211, 252), center_x=cx)
    d0.line([cx - 180, y + 30, cx + 180, y + 30], fill=(70, 82, 105), width=2)
    draw_centered_wrapped(d0, "एक गलत आदत... और पूरा परिवार बिखर जाता है।", f_hi_md, y + 62, 800, (240, 240, 240), center_x=cx)
    card0_path = TMP_DIR / "00_opening_collab_card.png"
    img0.save(card0_path, quality=95)

    # 2. Odisha Simulia Hooch Tragedy Card (06_odisha_reality_card.png)
    img6 = create_radial_bg((18, 10, 12), (8, 8, 12), (75, 18, 18), glow_center=(cx, 760), glow_radius=650)
    d6 = ImageDraw.Draw(img6)
    y = draw_pill(d6, "DECEMBER 2026  •  REALITY CHECK", load_font(FONT_SEGOE_BOLD, 30), cx, 450, (55, 16, 20), (239, 68, 68), (254, 202, 202), pad_x=34, pad_y=14)
    y = draw_centered_wrapped(d6, "ओडिशा (सिमुलिया) ज़हरीली शराब त्रासदी", f_hi_md, y + 48, 820, (226, 232, 240), center_x=cx)
    y = draw_centered_wrapped(d6, "41 ज़िंदगियाँ ख़त्म", f_stat, y + 26, 820, (248, 113, 113), center_x=cx)
    d6.line([cx - 190, y + 26, cx + 190, y + 26], fill=(120, 45, 45), width=3)
    y = draw_centered_wrapped(
        d6,
        "हाल ही में ओडिशा के सिमुलिया में ज़हरीली शराब ने 41 ज़िंदगियाँ छीन लीं...",
        f_hi_md, y + 60, 820, (248, 250, 252), line_spacing=18, center_x=cx
    )
    draw_centered_wrapped(
        d6,
        "और सैकड़ों परिवारों के घर एक रात में उजाड़ दिए।",
        f_hi_md, y + 26, 820, (253, 224, 71), line_spacing=18, center_x=cx
    )
    card6_path = TMP_DIR / "06_odisha_reality_card.png"
    img6.save(card6_path, quality=95)

    # 3. Closing 14446 Helpline End Card (08_closing_end_card.png)
    # Extract last frame of clip_06_better_future.mp4 for seamless visual continuation
    last_frame_path = TMP_DIR / "clip6_last_frame.png"
    run_cmd([
        "ffmpeg", "-y", "-sseof", "-0.15", "-i", str(RAW_CLIPS_DIR / "clip_06_better_future.mp4"),
        "-frames:v", "1", "-vf", f"scale={WIDTH}:{HEIGHT}:flags=lanczos", str(last_frame_path)
    ], "Extracting Clip 6 final sunrise frame for seamless End Card")

    bg_end = Image.open(last_frame_path).convert("RGB").filter(ImageFilter.GaussianBlur(radius=16))
    # Darken with rich navy-gold vignette so text pops cleanly
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (10, 14, 22, 178))
    bg_end = Image.alpha_composite(bg_end.convert("RGBA"), overlay).convert("RGB")
    d8 = ImageDraw.Draw(bg_end)

    end_top = 370 if branded_mode else 440
    d8.rectangle([cx - 210, end_top, cx - 70, end_top + 8], fill=(255, 153, 51))
    d8.rectangle([cx - 70, end_top, cx + 70, end_top + 8], fill=(245, 245, 245))
    d8.rectangle([cx + 70, end_top, cx + 210, end_top + 8], fill=(19, 136, 8))

    y = draw_centered_wrapped(d8, "NASHA MUKT YUVA", load_font(FONT_SEGOE_BOLD, 62), end_top + 46, 820, (255, 215, 110), center_x=cx)
    y = draw_centered_wrapped(d8, "VIKSIT BHARAT", load_font(FONT_SEGOE_BOLD, 48), y + 4, 820, (245, 247, 250), center_x=cx)
    y = draw_centered_wrapped(d8, "नशा नहीं... ज़िंदगी चुनें।", f_hi_lg, y + 36, 820, (255, 255, 255), center_x=cx)
    y = draw_centered_wrapped(d8, "मदद माँगना कमज़ोरी नहीं, हिम्मत है।", f_hi_md, y + 16, 820, (203, 213, 225), center_x=cx)
    y = draw_pill(d8, "National Helpline: 14446 (Toll-Free)", load_font(FONT_SEGOE_BOLD, 38), cx, y + 40, (180, 83, 9), (253, 224, 71), (255, 255, 255), pad_x=38, pad_y=20)
    if branded_mode:
        y = paste_collab_trio(bg_end, cx, y + 38, avatar_size=96, gap=24)
        d8 = ImageDraw.Draw(bg_end)
    y = draw_centered_wrapped(d8, "@mybharatgov  ×  @nashamuktyuva", load_font(FONT_SEGOE_BOLD, 32), y + 28, 820, (226, 232, 240), center_x=cx)
    draw_centered_wrapped(d8, "#NashaMuktYuva", load_font(FONT_SEGOE_BOLD, 34), y + 14, 760, (125, 211, 252), center_x=cx)

    card8_path = TMP_DIR / "08_closing_end_card.png"
    bg_end.save(card8_path, quality=95)
    return card0_path, card6_path, card8_path


def slice_and_place_voiceover(timeline):
    """
    Slices ElevenLabs voiceover_master.mp3 at exact verified silence boundaries
    and places each segment onto the 77.60s master timeline.
    """
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    master_wav = TMP_DIR / "vo_master_48k.wav"
    run_cmd(["ffmpeg", "-y", "-i", str(VO_MASTER), "-ar", "48000", "-ac", "2", str(master_wav)], "Decoding voiceover_master.mp3")

    # Exact spoken spans measured via ffmpeg silencedetect on voiceover_master.mp3
    slices_spec = {
        "seg0": [(0.000, 4.100)],
        "seg1": [(4.780, 14.550)],
        "seg2": [(14.960, 24.900)],
        "seg3": [(25.320, 34.800)],
        "seg4": [(35.200, 44.220)],
        # Tighten the 4 internal pauses slightly inside Seg 5 (~0.9s saved) so Clip 5 stays <= 1.28x slow-mo
        "seg5": [(44.460, 46.850), (47.060, 50.250), (50.430, 51.680), (51.960, 53.400), (53.660, 55.280)],
        "seg6": [(55.720, 64.780)],
        "seg7": [(65.240, 70.480)],
        "seg8": [(70.710, 77.401)],
    }

    total_dur = timeline[-1]["end"]
    seg_wavs = {}
    for seg_id, ranges in slices_spec.items():
        part_files = []
        for idx, (s, e) in enumerate(ranges):
            p = TMP_DIR / f"{seg_id}_part{idx}.wav"
            dur_part = max(0.05, e - s)
            fade_in = "afade=t=in:st=0:d=0.02," if idx > 0 else ""
            run_cmd([
                "ffmpeg", "-y", "-ss", f"{s:.3f}", "-t", f"{dur_part:.3f}", "-i", str(master_wav),
                "-af", f"asetpts=PTS-STARTPTS,{fade_in}afade=t=out:st={max(0.0, dur_part - 0.03):.3f}:d=0.03",
                str(p)
            ])
            part_files.append(p)
        out_seg = TMP_DIR / f"{seg_id}.wav"
        if len(part_files) == 1:
            part_files[0].replace(out_seg)
        else:
            # Concatenate sub-clauses with clean 0.16s micro-pauses
            silence_gap = TMP_DIR / "gap_016.wav"
            run_cmd(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "0.16", str(silence_gap)])
            concat_txt = TMP_DIR / f"{seg_id}_concat.txt"
            lines = []
            for i, pf in enumerate(part_files):
                lines.append(f"file '{pf.as_posix()}'")
                if i < len(part_files) - 1:
                    lines.append(f"file '{silence_gap.as_posix()}'")
            concat_txt.write_text("\n".join(lines), encoding="utf-8")
            run_cmd(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(out_seg)])
        seg_wavs[seg_id] = out_seg
        # Safety check: verify non-silent audio
        vol_res = subprocess.run(
            ["ffmpeg", "-y", "-i", str(out_seg), "-af", "volumedetect", "-f", "null", "-"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8"
        )
        max_db = -99.0
        for line in vol_res.stderr.splitlines():
            if "max_volume:" in line:
                max_db = float(line.split("max_volume:")[1].strip().split()[0])
        if max_db < -30.0:
            raise RuntimeError(f"Audio slice {seg_id} is silent (max_volume={max_db} dB)!")
        print(f"  [+] {seg_id}: {get_duration(out_seg):.2f}s (peak {max_db:.1f} dB)")

    # Place every segment onto a single 77.60s voiceover track with broadcast mastering
    inputs = []
    filter_parts = []
    mix_labels = []
    for i, item in enumerate(timeline):
        sid = item["seg_id"]
        wav_p = seg_wavs[sid]
        inputs.extend(["-i", str(wav_p)])
        delay_ms = int(round((item["start"] + item.get("vo_offset", 0.0)) * 1000))
        filter_parts.append(f"[{i}:a]adelay={delay_ms}|{delay_ms}[a{i}]")
        mix_labels.append(f"[a{i}]")

    filter_parts.append(
        f"{''.join(mix_labels)}amix=inputs={len(timeline)}:normalize=0,"
        f"apad=whole_dur={total_dur:.2f},"
        f"highpass=f=55,equalizer=f=160:t=q:w=1.2:g=2.2,equalizer=f=4500:t=q:w=2.0:g=-1.5,"
        f"acompressor=threshold=-16dB:ratio=2.8:attack=15:release=180:makeup=2dB,"
        f"alimiter=limit=0.89[vo_out]"
    )
    vo_aligned = TMP_DIR / "vo_aligned_mastered.wav"
    cmd = ["ffmpeg", "-y"] + inputs + ["-filter_complex", ";".join(filter_parts), "-map", "[vo_out]", "-t", f"{total_dur:.2f}", str(vo_aligned)]
    run_cmd(cmd, "Aligning & mastering full 77.60s voiceover track")
    return vo_aligned


def synthesize_original_bgm(total_dur: float) -> Path:
    """
    Generates an original, 100% royalty-free cinematic ambient piano/pad score
    mapped to the exact emotional arc:
      - 0.00 -> 53.85s: Somber Indian-cinematic minor pad (A minor -> F -> Dm -> E7)
      - 53.85 -> 63.35s: Deep tense Odisha pulse + low sub-heartbeat
      - 63.35 -> 77.60s: Warm hopeful major resolve (C major -> G -> F -> C)
    """
    sr = 48000
    n_samples = int(total_dur * sr)
    t = np.linspace(0.0, total_dur, n_samples, endpoint=False)
    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    def add_pad_chord(start_s, end_s, freqs, amp=0.14):
        i0 = max(0, int(start_s * sr))
        i1 = min(n_samples, int(end_s * sr))
        if i1 <= i0:
            return
        lt = np.linspace(0.0, (i1 - i0) / sr, i1 - i0, endpoint=False)
        dur_c = (i1 - i0) / sr
        env = np.minimum(lt / 0.8, 1.0) * np.minimum((dur_c - lt) / 1.0, 1.0)
        sig_l = np.zeros_like(lt)
        sig_r = np.zeros_like(lt)
        for idx, f in enumerate(freqs):
            # Warm detuned harmonics + gentle piano attack pluck
            pluck = np.exp(-lt * 1.4) * 0.45 + 0.55
            w1 = np.sin(2 * np.pi * f * lt) * 0.65
            w2 = np.sin(2 * np.pi * (f * 1.003) * lt + 0.5) * 0.25
            w3 = np.sin(2 * np.pi * (f * 2.0) * lt) * 0.12 * np.exp(-lt * 2.2)
            voice = (w1 + w2 + w3) * pluck
            pan = 0.35 if idx % 2 == 0 else 0.65
            sig_l += voice * (1.0 - pan)
            sig_r += voice * pan
        left[i0:i1] += sig_l * env * amp
        right[i0:i1] += sig_r * env * amp

    # Act 0-5 (0.00 - 53.85s): Melancholic progression
    minor_chords = [
        (0.0, 4.8, [220.0, 261.63, 329.63]),          # Am (Opening)
        (4.3, 14.8, [220.0, 261.63, 329.63, 440.0]),  # Am
        (14.3, 25.0, [174.61, 220.0, 261.63, 349.23]),# Fmaj
        (24.5, 34.7, [146.83, 220.0, 293.66, 349.23]),# Dm7
        (34.2, 44.0, [164.81, 246.94, 329.63, 392.0]),# Em
        (43.5, 54.2, [146.83, 174.61, 220.0, 261.63]),# Dm/F
    ]
    for s, e, freqs in minor_chords:
        add_pad_chord(s, e, freqs, amp=0.14)

    # Opening soft bell chime at 0.15s
    add_pad_chord(0.15, 3.0, [880.0, 1318.5], amp=0.055)

    # Odisha Reality Card (53.85 - 63.35s): Low somber drone + heartbeat pulses
    add_pad_chord(53.85, 63.5, [110.0, 164.81, 220.0], amp=0.15)
    for beat_t in [53.95, 55.35, 56.75, 58.15, 59.55, 60.95]:
        i0 = int(beat_t * sr)
        i1 = min(n_samples, int((beat_t + 0.45) * sr))
        lt = np.linspace(0, (i1 - i0) / sr, i1 - i0, endpoint=False)
        thump = np.sin(2 * np.pi * (58.0 * np.exp(-lt * 4.0) + 32.0) * lt) * np.exp(-lt * 7.5) * 0.28
        left[i0:i1] += thump
        right[i0:i1] += thump

    # Act 6 & Closing Resolve (63.35 - 77.60s): Warm hopeful Major swell
    add_pad_chord(63.35, 70.0, [261.63, 329.63, 392.0, 523.25], amp=0.17)  # C major
    add_pad_chord(69.39, 77.60, [196.0, 293.66, 392.0, 493.88], amp=0.19)  # G major warm resolve

    # Gentle warm smoothing + fade-out last 1.2s (FFmpeg also applies lowpass in mix)
    fade_n = int(1.2 * sr)
    fade_curve = np.linspace(1.0, 0.0, fade_n)
    left[-fade_n:] *= fade_curve
    right[-fade_n:] *= fade_curve

    stereo = np.stack([left, right], axis=1)
    peak = np.max(np.abs(stereo))
    if peak > 0:
        stereo = stereo / peak * 0.85
    pcm = (stereo * 32767).astype(np.int16)

    bgm_path = TMP_DIR / "bgm_original.wav"
    with wave.open(str(bgm_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return bgm_path


def write_ass_subtitles(timeline) -> Path:
    """
    Generates mobile-safe ASS subtitles positioned in Y = 1280..1430
    (safely above Instagram Reels caption UI at Y > 1480, centered at X = 515).
    Subtitles show on the 6 story clips (Cards 0, 6, 8 already display crisp typography).
    """
    ass_path = EXPORTS_DIR / "nasha_mukt_yuva_9x16.ass"
    header = """[Script Info]
Title: Nasha Mukt Yuva for Viksit Bharat - Reel
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ReelSub,Nirmala UI,46,&H00FFFFFF,&H000000FF,&H000A0A0E,&H96000000,-1,0,0,0,100,100,0,0,1,3.5,1.5,2,90,140,460,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    def fmt(sec: float) -> str:
        cs = int(round((sec - int(sec)) * 100))
        if cs >= 100:
            sec += 1
            cs = 0
        s = int(sec)
        m, s = divmod(s, 60)
        h, m = divmod(m, 60)
        return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"

    # Timed subtitle phrases synced to Clip 1-6 segments
    sub_cues = [
        # Seg 1 (4.30 -> 14.30)
        (4.45, 7.10, "शुरुआत कभी दोस्तों की मस्ती में होती है..."),
        (7.10, 10.10, "तो कभी किसी दर्द को भुलाने में।"),
        (10.10, 14.20, "और झूठ बस एक — 'मैं तो ऑकेज़नल ड्रिंकर हूँ।'"),
        # Seg 2 (14.30 -> 24.50)
        (14.45, 17.80, "एक नशे से दूसरा, और दूसरे से तीसरा..."),
        (17.80, 20.80, "पैसा ख़त्म हुआ, सेहत गिरती गई..."),
        (20.80, 24.35, "पर वो हँसकर टाल देता — 'थोड़ा लेने से कुछ नहीं होता।'"),
        # Seg 3 (24.50 -> 34.25)
        (24.65, 29.50, "ये नशा इंसान को अंदर से खोखला कर, घर तोड़ देता है।"),
        (29.50, 34.10, "माँ-बाप छुपकर रोते रहे — 'क्या ये हमारी ही परवरिश की कमी थी?'"),
        # Seg 4 (34.25 -> 43.55)
        (34.40, 38.40, "नशे में बदतमीज़ी और तमाशों ने सबकी नाक काट दी।"),
        (38.40, 43.40, "सब्ज़ी की दुकान हो या मोहल्ला — घरवालों को नज़रें झुकाकर चलना पड़ा।"),
        # Seg 5 (43.55 -> 53.85)
        (43.70, 48.80, "स्कूल में बच्चे ताने सुनते रहे... न भाई-बहन, न पत्नी, न दोस्त..."),
        (48.80, 53.70, "कोई साथ न रहा। जो किसी का न हुआ, वो नशा किसे ख़ुश रखेगा?"),
        # Seg 7 / Clip 6 (63.35 -> 69.39)
        (63.50, 65.10, "अभी भी वक़्त है।"),
        (65.10, 69.20, "अपने परिवार की मुस्कान के लिए... एक बेहतर भविष्य चुनिए।"),
    ]

    lines = [header]
    for s, e, txt in sub_cues:
        lines.append(f"Dialogue: 0,{fmt(s)},{fmt(e)},ReelSub,,0,0,0,,{txt}")

    ass_path.write_text("\n".join(lines), encoding="utf-8")
    return ass_path


def main():
    matte_mode = "--matte" in sys.argv
    branded_mode = "--branded" in sys.argv
    final_master = "--final-master" in sys.argv
    branded_v2 = ("--branded-v2" in sys.argv) or final_master
    global TMP_DIR
    orig_tmp = EXPORTS_DIR / ".tmp_build"
    if matte_mode:
        TMP_DIR = EXPORTS_DIR / ".tmp_build_matte"
    elif final_master:
        TMP_DIR = EXPORTS_DIR / ".tmp_build_final_master"
    elif branded_v2:
        TMP_DIR = EXPORTS_DIR / ".tmp_build_branded_v2"
    elif branded_mode:
        TMP_DIR = EXPORTS_DIR / ".tmp_build_branded"
    else:
        TMP_DIR = orig_tmp
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    # Exact calibrated timeline (77.60s total)
    timeline = [
        {"seg_id": "seg0", "kind": "card", "start": 0.00,  "end": 4.30,  "vo_offset": 0.12},
        {"seg_id": "seg1", "kind": "clip", "start": 4.30,  "end": 14.30, "vo_offset": 0.12, "file": "clip_01_first_excuse.mp4",        "raw_dur": 8.042667},
        {"seg_id": "seg2", "kind": "clip", "start": 14.30, "end": 24.50, "vo_offset": 0.12, "file": "clip_02_the_spiral.mp4",          "raw_dur": 8.042667},
        {"seg_id": "seg3", "kind": "clip", "start": 24.50, "end": 34.25, "vo_offset": 0.12, "file": "clip_03_parents_pain.mp4",        "raw_dur": 8.042667},
        {"seg_id": "seg4", "kind": "clip", "start": 34.25, "end": 43.55, "vo_offset": 0.12, "file": "clip_04_social_shame.mp4",        "raw_dur": 8.042667},
        {"seg_id": "seg5", "kind": "clip", "start": 43.55, "end": 53.85, "vo_offset": 0.12, "file": "clip_05_isolated_family_ruin.mp4","raw_dur": 8.042667, "crop_border": True},
        {"seg_id": "seg6", "kind": "card", "start": 53.85, "end": 63.35, "vo_offset": 0.15},
        {"seg_id": "seg7", "kind": "clip", "start": 63.35, "end": 69.39, "vo_offset": 0.25, "file": "clip_06_better_future.mp4",       "raw_dur": 6.037333},
        {"seg_id": "seg8", "kind": "card", "start": 69.39, "end": 77.60, "vo_offset": 0.15},
    ]
    total_dur = timeline[-1]["end"]

    # Reuse mastered audio from .tmp_build if already built in matte/branded/v2 mode
    orig_mixed = orig_tmp / "final_audio_mix.wav"
    card0_p, card6_p, card8_p = generate_graphic_cards(branded_mode=(branded_mode or branded_v2))
    card_map = {"seg0": card0_p, "seg6": card6_p, "seg8": card8_p}
    corner_ov_p = generate_corner_collab_overlay() if branded_mode else None
    glass_mask_p, glass_fg_p = generate_frosted_corner_assets() if branded_v2 else (None, None)
    ov0_live_p, ov6_live_p = generate_live_card_overlays() if branded_v2 else (None, None)
    ass_path = write_ass_subtitles(timeline)
    if (matte_mode or branded_mode or branded_v2) and orig_mixed.exists():
        print(f"[>] Reusing mastered audio mix from {orig_mixed.name}")
        mixed_audio = orig_mixed
    else:
        vo_wav = slice_and_place_voiceover(timeline)
        bgm_wav = synthesize_original_bgm(total_dur)
        mixed_audio = None

    # Reuse already-rendered visual sequence if present (unless --force-visuals passed)
    merged_video = TMP_DIR / "merged_visual_only.mp4"
    force_visuals = "--force-visuals" in sys.argv
    if force_visuals or not merged_video.exists():
        seg_videos = []
        for item in timeline:
            sid = item["seg_id"]
            dur = item["end"] - item["start"]
            out_v = TMP_DIR / f"vis_{sid}.mp4"

            if item["kind"] == "card":
                if branded_v2 and sid in ("seg0", "seg6"):
                    if sid == "seg0":
                        # Live emotional heartbreak backdrop from clip_01 (3.70s -> 8.00s)
                        bg_clip = RAW_CLIPS_DIR / "clip_01_first_excuse.mp4"
                        ov_png = ov0_live_p
                        bg_filter = (
                            f"trim=start=3.70:duration={dur:.3f},setpts=PTS-STARTPTS,"
                            f"crop=iw/1.22:ih/1.22,fps={FPS},scale={WIDTH}:{HEIGHT}:flags=lanczos,"
                            f"gblur=sigma=3.8,eq=brightness=-0.08:contrast=1.12:saturation=0.88"
                        )
                    else:
                        # Live crying parents backdrop from clip_03 stretched smoothly to 9.50s
                        bg_clip = RAW_CLIPS_DIR / "clip_03_parents_pain.mp4"
                        ov_png = ov6_live_p
                        sf = dur / 8.042667
                        bg_filter = (
                            f"setpts={sf:.5f}*PTS,"
                            f"crop=iw/1.22:ih/1.22,fps={FPS},scale={WIDTH}:{HEIGHT}:flags=lanczos,"
                            f"gblur=sigma=5.2,eq=brightness=-0.15:contrast=1.08:saturation=0.55"
                        )
                    run_cmd([
                        "ffmpeg", "-y", "-i", str(bg_clip), "-loop", "1", "-i", str(ov_png),
                        "-t", f"{dur:.3f}",
                        "-filter_complex",
                        f"[0:v]{bg_filter}[vbg];"
                        f"[vbg][1:v]overlay=0:0:shortest=1,fade=t=in:st=0:d=0.25,fade=t=out:st={dur-0.25:.2f}:d=0.25,format=yuv420p[vout]",
                        "-map", "[vout]", "-an",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "16", str(out_v)
                    ], f"Rendering live-backdrop card {sid} ({dur:.2f}s)")
                else:
                    frames = int(round(dur * FPS))
                    vf = (
                        f"scale=1160:2062:flags=lanczos,"
                        f"zoompan=z='min(zoom+0.0004,1.04)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},"
                        f"fade=t=in:st=0:d=0.35,fade=t=out:st={dur-0.30:.2f}:d=0.30,format=yuv420p"
                    )
                    run_cmd([
                        "ffmpeg", "-y", "-loop", "1", "-i", str(card_map[sid]),
                        "-t", f"{dur:.3f}", "-vf", vf, "-an",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "16", str(out_v)
                    ], f"Rendering animated card {sid} ({dur:.2f}s)")
            else:
                src_clip = RAW_CLIPS_DIR / item["file"]
                speed_factor = dur / item["raw_dur"]
                crop_f = "crop=iw/1.07:ih/1.07," if item.get("crop_border") else ""
                matte_f = (
                    "drawbox=x=0:y=0:w=iw:h=240:color=black@1:t=fill,"
                    "drawbox=x=0:y=ih-240:w=iw:h=240:color=black@1:t=fill,"
                    if matte_mode else ""
                )
                delogo_f = ""
                if branded_v2:
                    delogo_f = "delogo=x=870:y=1726:w=114:h=114," if item.get("crop_border") else "delogo=x=850:y=1692:w=108:h=108,"
                vf_base = (
                    f"{crop_f}setpts={speed_factor:.5f}*PTS,"
                    f"fps={FPS},scale={WIDTH}:{HEIGHT}:flags=lanczos,"
                    f"eq=contrast=1.03:saturation=1.02,"
                    f"{delogo_f}{matte_f}"
                    f"fade=t=in:st=0:d=0.20,fade=t=out:st={dur-0.20:.2f}:d=0.20"
                )
                if branded_v2 and glass_mask_p is not None:
                    run_cmd([
                        "ffmpeg", "-y", "-i", str(src_clip),
                        "-loop", "1", "-i", str(glass_mask_p),
                        "-loop", "1", "-i", str(glass_fg_p),
                        "-t", f"{dur:.3f}",
                        "-filter_complex",
                        f"[0:v]{vf_base},split=2[vmain][vsrc];"
                        f"[vsrc]crop=284:182:764:1670,boxblur=18:2,eq=brightness=-0.06:saturation=1.15,format=rgba[vpatch];"
                        f"[1:v]format=gray[mask];"
                        f"[vpatch][mask]alphamerge[vfrost];"
                        f"[vmain][vfrost]overlay=764:1670:shortest=1[vglass];"
                        f"[vglass][2:v]overlay=0:0:shortest=1,format=yuv420p[vout]",
                        "-map", "[vout]", "-an",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "16", str(out_v)
                    ], f"Preparing frosted-glass {item['file']} ({dur:.2f}s, {speed_factor:.2f}x smooth)")
                elif branded_mode and corner_ov_p is not None:
                    run_cmd([
                        "ffmpeg", "-y", "-i", str(src_clip), "-loop", "1", "-i", str(corner_ov_p),
                        "-t", f"{dur:.3f}",
                        "-filter_complex", f"[0:v]{vf_base}[vclip];[vclip][1:v]overlay=0:0:shortest=1,format=yuv420p[vout]",
                        "-map", "[vout]", "-an",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "16", str(out_v)
                    ], f"Preparing branded {item['file']} ({dur:.2f}s, {speed_factor:.2f}x smooth)")
                else:
                    run_cmd([
                        "ffmpeg", "-y", "-i", str(src_clip),
                        "-t", f"{dur:.3f}", "-vf", f"{vf_base},format=yuv420p", "-an",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "16", str(out_v)
                    ], f"Preparing {item['file']} ({dur:.2f}s, {speed_factor:.2f}x smooth)")

            seg_videos.append(out_v)

        # Concatenate normalized video segments
        concat_v_txt = TMP_DIR / "concat_video.txt"
        concat_v_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_videos), encoding="utf-8")
        run_cmd(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_v_txt), "-c", "copy", str(merged_video)], "Concatenating visual sequence")
    else:
        print(f"[>] Reusing existing visual sequence: {merged_video.name}")

    if mixed_audio is None:
        # Mix Voiceover + Dynamically Ducked BGM (-14 LUFS broadcast target)
        mixed_audio = TMP_DIR / "final_audio_mix.wav"
        run_cmd([
            "ffmpeg", "-y", "-i", str(vo_wav), "-i", str(bgm_wav),
            "-filter_complex",
            "[0:a]asplit=2[vo_sc][vo_main];"
            "[1:a]lowpass=f=2400,volume=0.45[bgm_base];"
            "[bgm_base][vo_sc]sidechaincompress=threshold=0.025:ratio=6:attack=40:release=450:makeup=1[bgm_ducked];"
            "[vo_main][bgm_ducked]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[aout]",
            "-map", "[aout]", "-t", f"{total_dur:.2f}", str(mixed_audio)
        ], "Mixing voiceover with dynamic BGM ducking")

    # Final Export: Burn ASS subtitles + mux mastered audio -> separate output per mode
    if matte_mode:
        out_name = "nasha_mukt_yuva_reel_cinema_matte.mp4"
    elif final_master:
        out_name = "nasha_mukt_yuva_reel_final_master.mp4"
    elif branded_v2:
        out_name = "nasha_mukt_yuva_reel_branded_v2.mp4"
    elif branded_mode:
        out_name = "nasha_mukt_yuva_reel_branded.mp4"
    else:
        out_name = "nasha_mukt_yuva_reel_final.mp4"
    final_mp4 = EXPORTS_DIR / out_name
    # Escape path for FFmpeg subtitles filter on Windows
    ass_escaped = str(ass_path).replace("\\", "/").replace(":", "\\:")
    run_cmd([
        "ffmpeg", "-y", "-i", str(merged_video), "-i", str(mixed_audio),
        "-vf", f"subtitles='{ass_escaped}'",
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart", str(final_mp4)
    ], "Burning mobile-safe subtitles & exporting final 9:16 MP4")

    print("\n" + "=" * 68)
    print(f" SUCCESS! Final Reel Exported: {final_mp4}")
    print(f" Duration: {get_duration(final_mp4):.2f}s | Resolution: {WIDTH}x{HEIGHT} @ {FPS}fps")
    print("=" * 68)


if __name__ == "__main__":
    main()
