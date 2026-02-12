#!/usr/bin/env python3
"""
CS Group Network Scan Reel – Overlay Generator v2
Generates all PNG overlays used by render_04_network_scan_reel_v2.sh
Dramatically improved visuals: glow effects, proper icons, gradient text, particles.
"""
from __future__ import annotations
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
SAFE_L, SAFE_R = 80, 1000  # Instagram-safe horizontal margins
SAFE_W = SAFE_R - SAFE_L

# Colors
WHITE = (255, 255, 255, 255)
WHITE_90 = (255, 255, 255, 230)
WHITE_70 = (255, 255, 255, 178)
WHITE_50 = (255, 255, 255, 128)
BLUE = (47, 155, 255, 255)
BLUE_GLOW = (47, 155, 255, 90)
BLUE_DIM = (30, 100, 200, 160)
BLUE_BRIGHT = (80, 180, 255, 255)
RED = (255, 50, 50, 255)
RED_GLOW = (255, 50, 50, 100)
RED_DIM = (200, 40, 40, 200)
DARK_BG = (8, 14, 26, 220)
TRANSPARENT = (0, 0, 0, 0)

# Fonts
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONT_NARROW_BOLD = "/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf"
FONT_ROUNDED = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size=size)
    except OSError:
        return ImageFont.truetype(FONT_BOLD, size=size)


def new_canvas() -> Image.Image:
    return Image.new("RGBA", (W, H), TRANSPARENT)


def add_glow(img: Image.Image, color: tuple, radius: int = 20) -> Image.Image:
    """Add a soft glow behind non-transparent pixels."""
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    # Extract alpha channel as glow mask
    alpha = img.split()[3]
    glow_layer = Image.new("RGBA", img.size, color)
    glow_layer.putalpha(alpha)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=radius))
    result = Image.alpha_composite(glow, glow_layer)
    result = Image.alpha_composite(result, img)
    return result


def draw_text_with_glow(
    draw: ImageDraw.ImageDraw,
    img: Image.Image,
    text: str,
    xy: tuple[int, int],
    f: ImageFont.FreeTypeFont,
    fill: tuple = WHITE,
    glow_color: tuple = (47, 155, 255, 60),
    glow_radius: int = 15,
    anchor: str = "mm",
    stroke_width: int = 0,
    stroke_fill: tuple = (0, 0, 0, 200),
) -> None:
    """Draw text with outer glow effect."""
    # Create temp layer for glow
    tmp = Image.new("RGBA", img.size, TRANSPARENT)
    tmp_draw = ImageDraw.Draw(tmp)
    tmp_draw.text(xy, text, font=f, fill=glow_color, anchor=anchor)
    tmp = tmp.filter(ImageFilter.GaussianBlur(radius=glow_radius))
    img.paste(Image.alpha_composite(Image.new("RGBA", img.size, TRANSPARENT), tmp), (0, 0), tmp)
    # Draw crisp text on top
    draw.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke_width, stroke_fill=stroke_fill)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont, max_w: int) -> str:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        probe = " ".join(current + [word])
        bbox = draw.textbbox((0, 0), probe, font=f)
        if bbox[2] - bbox[0] <= max_w or not current:
            current.append(word)
        else:
            lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))
    return "\n".join(lines)


def draw_rounded_rect(draw: ImageDraw.ImageDraw, xy: tuple, radius: int, fill=None, outline=None, width: int = 1):
    """Draw a rounded rectangle."""
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def draw_device_icon(draw: ImageDraw.ImageDraw, cx: int, cy: int, icon_type: str, color: tuple = BLUE, size: int = 60):
    """Draw simple but clean device icons."""
    s = size
    if icon_type == "phone":
        # Smartphone outline
        x0, y0 = cx - s // 3, cy - s // 2
        x1, y1 = cx + s // 3, cy + s // 2
        draw_rounded_rect(draw, (x0, y0, x1, y1), radius=6, outline=color, width=3)
        # Screen area
        draw_rounded_rect(draw, (x0 + 5, y0 + 10, x1 - 5, y1 - 14), radius=2, outline=(*color[:3], 100), width=1)
        # Home button dot
        draw.ellipse((cx - 4, y1 - 11, cx + 4, y1 - 3), fill=color)
    elif icon_type == "laptop":
        # Screen
        x0, y0 = cx - s // 2, cy - s // 2 + 5
        x1, y1 = cx + s // 2, cy + s // 4
        draw_rounded_rect(draw, (x0, y0, x1, y1), radius=4, outline=color, width=3)
        # Base
        draw.line([(x0 - 8, y1 + 4), (x1 + 8, y1 + 4)], fill=color, width=3)
        draw.line([(x0 - 8, y1 + 4), (x0, y1)], fill=color, width=2)
        draw.line([(x1 + 8, y1 + 4), (x1, y1)], fill=color, width=2)
    elif icon_type == "printer":
        # Body
        x0, y0 = cx - s // 2, cy - s // 5
        x1, y1 = cx + s // 2, cy + s // 3
        draw_rounded_rect(draw, (x0, y0, x1, y1), radius=4, outline=color, width=3)
        # Paper tray top
        px0, py0 = cx - s // 3, cy - s // 2
        px1, py1 = cx + s // 3, y0 + 2
        draw_rounded_rect(draw, (px0, py0, px1, py1), radius=2, outline=color, width=2)
        # Output slot
        draw.line([(x0 + 10, y1 + 6), (x1 - 10, y1 + 6)], fill=color, width=2)
    elif icon_type == "camera":
        # Body
        x0, y0 = cx - s // 2, cy - s // 4
        x1, y1 = cx + s // 2, cy + s // 3
        draw_rounded_rect(draw, (x0, y0, x1, y1), radius=6, outline=color, width=3)
        # Lens
        r = s // 5
        draw.ellipse((cx - r, cy - r + 5, cx + r, cy + r + 5), outline=color, width=3)
        draw.ellipse((cx - r // 2, cy - r // 2 + 5, cx + r // 2, cy + r // 2 + 5), outline=(*color[:3], 150), width=2)
        # Flash
        draw.rectangle((x0 + 8, y0 - 6, x0 + 20, y0 + 2), fill=color)
    elif icon_type == "unknown":
        # Dashed circle with question mark
        r = s // 2
        # Draw dashed circle approximation
        for angle in range(0, 360, 15):
            if (angle // 15) % 2 == 0:
                a1 = math.radians(angle)
                a2 = math.radians(angle + 10)
                x1p = cx + r * math.cos(a1)
                y1p = cy + r * math.sin(a1)
                x2p = cx + r * math.cos(a2)
                y2p = cy + r * math.sin(a2)
                draw.line([(x1p, y1p), (x2p, y2p)], fill=color, width=3)


def draw_network_nodes(img: Image.Image, count: int = 30, color: tuple = BLUE_DIM, seed: int = 42):
    """Draw floating network node dots with connecting lines."""
    draw = ImageDraw.Draw(img)
    random.seed(seed)
    nodes = [(random.randint(0, W), random.randint(0, H)) for _ in range(count)]
    # Draw connections between nearby nodes
    for i, (x1, y1) in enumerate(nodes):
        for j, (x2, y2) in enumerate(nodes):
            if i >= j:
                continue
            dist = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
            if dist < 300:
                alpha = int(40 * (1 - dist / 300))
                draw.line([(x1, y1), (x2, y2)], fill=(*color[:3], alpha), width=1)
    # Draw nodes
    for x, y in nodes:
        r = random.randint(2, 5)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color)


def draw_warning_triangle(draw: ImageDraw.ImageDraw, cx: int, cy: int, size: int = 120, color: tuple = RED):
    """Draw a proper warning triangle with exclamation mark."""
    h = int(size * 0.866)
    points = [
        (cx, cy - h // 2),  # Top
        (cx - size // 2, cy + h // 2),  # Bottom left
        (cx + size // 2, cy + h // 2),  # Bottom right
    ]
    # Filled triangle with slight transparency
    draw.polygon(points, fill=(*color[:3], 40), outline=color)
    draw.polygon(points, outline=color)
    # Inner triangle
    inner_size = size - 16
    inner_h = int(inner_size * 0.866)
    inner_points = [
        (cx, cy - inner_h // 2 + 4),
        (cx - inner_size // 2, cy + inner_h // 2),
        (cx + inner_size // 2, cy + inner_h // 2),
    ]
    draw.polygon(inner_points, outline=(*color[:3], 180))
    # Exclamation mark
    f_excl = font(FONT_BOLD, 60)
    draw.text((cx, cy + 8), "!", font=f_excl, fill=color, anchor="mm")


def draw_shield_icon(draw: ImageDraw.ImageDraw, cx: int, cy: int, size: int = 80, color: tuple = BLUE):
    """Draw a shield/key icon."""
    s = size
    # Shield shape
    points = [
        (cx, cy - s // 2),  # Top center
        (cx + s // 2, cy - s // 4),  # Top right
        (cx + s // 2 - 5, cy + s // 4),  # Bottom right
        (cx, cy + s // 2),  # Bottom center
        (cx - s // 2 + 5, cy + s // 4),  # Bottom left
        (cx - s // 2, cy - s // 4),  # Top left
    ]
    draw.polygon(points, fill=(*color[:3], 30), outline=color)
    # Checkmark inside
    draw.line([(cx - 12, cy), (cx - 2, cy + 12), (cx + 15, cy - 10)], fill=color, width=4)


def draw_scan_line(draw: ImageDraw.ImageDraw, y: int, width: int = W, color: tuple = BLUE):
    """Draw a horizontal scan line with gradient fade."""
    for i in range(width):
        # Fade edges
        alpha = color[3]
        edge = 100
        if i < edge:
            alpha = int(alpha * i / edge)
        elif i > width - edge:
            alpha = int(alpha * (width - i) / edge)
        draw.line([(i, y), (i, y + 2)], fill=(*color[:3], alpha))


# ====================
# OVERLAY GENERATORS
# ====================

def gen_01_hook(out: Path):
    """Scene 1: 'Your Wi-Fi is lying to you.' with dramatic glow."""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    draw_network_nodes(img, count=25, seed=42)
    f = font(FONT_BOLD, 96)
    text = "Your Wi-Fi is\nlying to you."
    draw_text_with_glow(draw, img, text, (W // 2, H // 2 - 40), f,
                        fill=WHITE, glow_color=(47, 155, 255, 80), glow_radius=25,
                        stroke_width=3, stroke_fill=(0, 0, 0, 220))
    # Subtle blue line accent below text
    draw.line([(W // 2 - 180, H // 2 + 100), (W // 2 + 180, H // 2 + 100)],
              fill=BLUE_DIM, width=2)
    img.save(out)


def gen_02_miss_this(out: Path):
    """Scene 2: 'Most businesses miss THIS...'"""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    draw_network_nodes(img, count=20, seed=55)
    f = font(FONT_BOLD, 88)
    # "Most businesses miss" in white
    draw_text_with_glow(draw, img, "Most businesses", (W // 2, H // 2 - 80), f,
                        fill=WHITE, glow_color=(47, 155, 255, 50), glow_radius=18,
                        stroke_width=2, stroke_fill=(0, 0, 0, 200))
    draw_text_with_glow(draw, img, "miss THIS\u2026", (W // 2, H // 2 + 30), f,
                        fill=WHITE, glow_color=(47, 155, 255, 50), glow_radius=18,
                        stroke_width=2, stroke_fill=(0, 0, 0, 200))
    img.save(out)


def gen_02b_red_underline(out: Path):
    """Red animated underline under 'THIS' — separate overlay for timing."""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    f = font(FONT_BOLD, 88)
    # Measure "THIS" position
    bbox = draw.textbbox((0, 0), "miss THIS\u2026", font=f, anchor="mm")
    text_w = bbox[2] - bbox[0]
    # "THIS" starts roughly at 55% of the line
    this_start = W // 2 + 30
    this_end = W // 2 + text_w // 2 - 30
    y = H // 2 + 75
    # Red underline with glow
    for offset in range(-3, 4):
        alpha = 100 - abs(offset) * 25
        if alpha > 0:
            draw.line([(this_start - 20, y + offset), (this_end, y + offset)],
                      fill=(255, 50, 50, alpha), width=1)
    draw.line([(this_start - 20, y), (this_end, y)], fill=RED, width=4)
    img.save(out)


def gen_03_devices_question(out: Path):
    """Scene 3: 'How many devices...' with device icons."""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    draw_network_nodes(img, count=15, seed=77)
    f = font(FONT_BOLD, 68)
    wrapped = wrap_text(draw, "How many devices are on your network right now?", f, max_w=SAFE_W)
    draw_text_with_glow(draw, img, wrapped, (W // 2, 680), f,
                        fill=WHITE, glow_color=(47, 155, 255, 50), glow_radius=15,
                        stroke_width=2, stroke_fill=(0, 0, 0, 200))
    img.save(out)


def gen_03b_device_icons(out: Path, show_unknown: bool = False):
    """Device icon row: phone, laptop, printer, camera + optional unknown."""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    icon_y = 1050
    icon_size = 65
    label_f = font(FONT_REG, 26)
    devices = [
        ("phone", 160, "PHONE"),
        ("laptop", 340, "LAPTOP"),
        ("printer", 520, "PRINTER"),
        ("camera", 700, "CAMERA"),
    ]
    for icon_type, x, label in devices:
        draw_device_icon(draw, x, icon_y, icon_type, color=BLUE, size=icon_size)
        draw.text((x, icon_y + icon_size // 2 + 22), label, font=label_f, fill=WHITE_50, anchor="mm")
    if show_unknown:
        draw_device_icon(draw, 880, icon_y, "unknown", color=WHITE_70, size=icon_size)
        f_q = font(FONT_BOLD, 52)
        draw_text_with_glow(draw, img, "?", (880, icon_y), f_q,
                            fill=WHITE, glow_color=(255, 255, 255, 60), glow_radius=10)
    img.save(out)


def gen_03c_unknown_blink(out: Path):
    """Unknown device blinking '?' — used for the blink animation."""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    icon_y = 1050
    icon_size = 65
    draw_device_icon(draw, 880, icon_y, "unknown", color=BLUE_BRIGHT, size=icon_size)
    f_q = font(FONT_BOLD, 52)
    draw_text_with_glow(draw, img, "?", (880, icon_y), f_q,
                        fill=WHITE, glow_color=(80, 180, 255, 100), glow_radius=15)
    img.save(out)


def gen_04_which_one(out: Path):
    """Scene 4: 'And which one shouldn't be?'"""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    draw_network_nodes(img, count=15, seed=88)
    f = font(FONT_BOLD, 86)
    draw_text_with_glow(draw, img, "And which one\nshouldn't be?", (W // 2, H // 2 - 60), f,
                        fill=WHITE, glow_color=(47, 155, 255, 60), glow_radius=20,
                        stroke_width=2, stroke_fill=(0, 0, 0, 200))
    img.save(out)


def gen_04b_unknown_red(out: Path):
    """Unknown device turned red — danger state."""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    icon_y = 1050
    icon_size = 65
    # Redraw all device icons
    devices = [
        ("phone", 160), ("laptop", 340), ("printer", 520), ("camera", 700),
    ]
    label_f = font(FONT_REG, 26)
    labels = ["PHONE", "LAPTOP", "PRINTER", "CAMERA"]
    for (icon_type, x), label in zip(devices, labels):
        draw_device_icon(draw, x, icon_y, icon_type, color=BLUE_DIM, size=icon_size)
        draw.text((x, icon_y + icon_size // 2 + 22), label, font=label_f, fill=WHITE_50, anchor="mm")
    # Unknown device in RED with glow
    draw_device_icon(draw, 880, icon_y, "unknown", color=RED, size=icon_size)
    f_q = font(FONT_BOLD, 56)
    draw_text_with_glow(draw, img, "?", (880, icon_y), f_q,
                        fill=RED, glow_color=RED_GLOW, glow_radius=18)
    # Red label
    draw.text((880, icon_y + icon_size // 2 + 22), "UNKNOWN", font=label_f, fill=RED_DIM, anchor="mm")
    img.save(out)


def gen_05_admin_access(out: Path):
    """Scene 5: 'Who actually has admin access?'"""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    draw_network_nodes(img, count=20, seed=99)
    f = font(FONT_BOLD, 82)
    draw_text_with_glow(draw, img, "Who actually has\nadmin access?", (W // 2, H // 2 - 60), f,
                        fill=WHITE, glow_color=(47, 155, 255, 60), glow_radius=20,
                        stroke_width=2, stroke_fill=(0, 0, 0, 200))
    # Shield icon below text
    draw_shield_icon(draw, W // 2, H // 2 + 120, size=90, color=BLUE)
    img.save(out)


def gen_06_80_percent(out: Path):
    """Scene 6: '80% fail the first question.' — dramatic red accent."""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    # Large "80%" in bold
    f_big = font(FONT_BOLD, 160)
    draw_text_with_glow(draw, img, "80%", (W // 2, H // 2 - 120), f_big,
                        fill=WHITE, glow_color=(255, 50, 50, 80), glow_radius=30,
                        stroke_width=4, stroke_fill=(0, 0, 0, 240))
    f_sub = font(FONT_BOLD, 72)
    draw_text_with_glow(draw, img, "fail the first\nquestion.", (W // 2, H // 2 + 60), f_sub,
                        fill=WHITE_90, glow_color=(255, 50, 50, 50), glow_radius=15,
                        stroke_width=2, stroke_fill=(0, 0, 0, 200))
    img.save(out)


def gen_06b_warning_triangle(out: Path):
    """Warning triangle overlay for the 80% scene."""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    draw_warning_triangle(draw, W // 2, H // 2 + 250, size=100, color=RED)
    img.save(out)


def gen_07_find_15_min(out: Path):
    """Scene 7: 'We find it in 15 minutes.' — calmer blue tone."""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    draw_network_nodes(img, count=30, seed=111, color=(47, 155, 255, 80))
    f = font(FONT_BOLD, 84)
    draw_text_with_glow(draw, img, "We find it in\n15 minutes.", (W // 2, H // 2 - 40), f,
                        fill=WHITE, glow_color=(47, 155, 255, 90), glow_radius=22,
                        stroke_width=2, stroke_fill=(0, 0, 0, 200))
    # Blue accent line
    draw.line([(W // 2 - 120, H // 2 + 100), (W // 2 + 120, H // 2 + 100)],
              fill=BLUE, width=3)
    img.save(out)


def gen_08_cta(out: Path):
    """Scene 8: CTA card — 'CS Group Network Scan / Comment SCAN'"""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    draw_network_nodes(img, count=35, seed=123, color=(47, 155, 255, 60))
    # Card background
    card_x0, card_y0 = 100, 680
    card_x1, card_y1 = 980, 1180
    # Dark card with blue border glow
    card_bg = Image.new("RGBA", (card_x1 - card_x0, card_y1 - card_y0), (10, 16, 30, 230))
    card_draw = ImageDraw.Draw(card_bg)
    card_draw.rounded_rectangle(
        (0, 0, card_x1 - card_x0 - 1, card_y1 - card_y0 - 1),
        radius=16, outline=BLUE, width=3
    )
    img.paste(Image.alpha_composite(
        Image.new("RGBA", card_bg.size, TRANSPARENT), card_bg
    ), (card_x0, card_y0), card_bg)
    draw = ImageDraw.Draw(img)  # Refresh draw after paste
    # "CS GROUP" label
    f_label = font(FONT_REG, 28)
    draw.text((W // 2, card_y0 + 50), "C S   G R O U P", font=f_label, fill=BLUE, anchor="mm")
    # Thin separator
    draw.line([(card_x0 + 60, card_y0 + 80), (card_x1 - 60, card_y0 + 80)],
              fill=(*BLUE[:3], 60), width=1)
    # "Network Scan" title
    f_title = font(FONT_BOLD, 82)
    draw_text_with_glow(draw, img, "Network Scan", (W // 2, card_y0 + 170), f_title,
                        fill=WHITE, glow_color=(47, 155, 255, 70), glow_radius=18,
                        stroke_width=2, stroke_fill=(0, 0, 0, 200))
    # Divider
    draw.line([(card_x0 + 60, card_y0 + 260), (card_x1 - 60, card_y0 + 260)],
              fill=(*BLUE[:3], 60), width=1)
    # "FREE • 15 MINUTES" subtitle
    f_sub = font(FONT_REG, 32)
    draw.text((W // 2, card_y0 + 310), "FREE  \u2022  15 MINUTES", font=f_sub, fill=BLUE_BRIGHT, anchor="mm")
    # Comment CTA
    f_cta = font(FONT_BOLD, 72)
    draw_text_with_glow(draw, img, 'Comment "SCAN"', (W // 2, card_y0 + 420), f_cta,
                        fill=WHITE, glow_color=(47, 155, 255, 80), glow_radius=20,
                        stroke_width=2, stroke_fill=(0, 0, 0, 200))
    # Comment bubble icon
    bx, by = card_x1 - 80, card_y1 - 60
    draw_rounded_rect(draw, (bx - 30, by - 20, bx + 30, by + 15), radius=8,
                      fill=(*BLUE[:3], 40), outline=BLUE, width=2)
    # Bubble tail
    draw.polygon([(bx - 5, by + 15), (bx + 5, by + 15), (bx - 10, by + 28)],
                 fill=(*BLUE[:3], 40), outline=BLUE)
    # Three dots in bubble
    for dx in [-10, 0, 10]:
        draw.ellipse((bx + dx - 3, by - 6, bx + dx + 3, by), fill=BLUE)
    img.save(out)


def gen_glitch_frame(out: Path, intensity: str = "medium"):
    """Generate a glitch distortion overlay frame."""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    random.seed(7)
    if intensity == "heavy":
        num_bars = 15
        alpha_base = 120
    else:
        num_bars = 8
        alpha_base = 60
    for _ in range(num_bars):
        y = random.randint(0, H)
        h = random.randint(2, 20)
        offset = random.randint(-30, 30)
        color_choice = random.choice([
            (255, 50, 50, alpha_base),
            (50, 50, 255, alpha_base),
            (47, 155, 255, alpha_base),
        ])
        draw.rectangle([(max(0, offset), y), (W + offset, y + h)], fill=color_choice)
    img.save(out)


def gen_scan_sweep(out: Path):
    """Horizontal scan sweep line overlay."""
    img = new_canvas()
    draw = ImageDraw.Draw(img)
    # Central scan line
    y = H // 2
    for dy in range(-8, 9):
        alpha = int(180 * (1 - abs(dy) / 8))
        draw.line([(0, y + dy), (W, y + dy)], fill=(47, 155, 255, alpha))
    # Bright center
    draw.line([(0, y), (W, y)], fill=(200, 230, 255, 220), width=2)
    img.save(out)


def main():
    base = Path(__file__).parent / "overlay_text_network_scan_v2"
    base.mkdir(parents=True, exist_ok=True)

    print("Generating v2 overlays...")

    gen_01_hook(base / "01_hook.png")
    print("  01_hook")

    gen_02_miss_this(base / "02_miss_this.png")
    gen_02b_red_underline(base / "02b_red_underline.png")
    print("  02_miss_this + underline")

    gen_03_devices_question(base / "03_question_devices.png")
    gen_03b_device_icons(base / "03b_device_icons.png", show_unknown=False)
    gen_03b_device_icons(base / "03b_device_icons_unknown.png", show_unknown=True)
    gen_03c_unknown_blink(base / "03c_unknown_blink.png")
    print("  03_devices")

    gen_04_which_one(base / "04_which_one.png")
    gen_04b_unknown_red(base / "04b_unknown_red.png")
    print("  04_which_one")

    gen_05_admin_access(base / "05_admin_access.png")
    print("  05_admin")

    gen_06_80_percent(base / "06_80_percent.png")
    gen_06b_warning_triangle(base / "06b_warning_triangle.png")
    print("  06_80_percent")

    gen_07_find_15_min(base / "07_find_15_min.png")
    print("  07_find")

    gen_08_cta(base / "08_cta.png")
    print("  08_cta")

    gen_glitch_frame(base / "fx_glitch_light.png", intensity="medium")
    gen_glitch_frame(base / "fx_glitch_heavy.png", intensity="heavy")
    gen_scan_sweep(base / "fx_scan_sweep.png")
    print("  fx overlays")

    print(f"Done — {len(list(base.glob('*.png')))} overlays in {base}")


if __name__ == "__main__":
    main()
