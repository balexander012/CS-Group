#!/usr/bin/env python3
"""
CS Group Instagram Reel Generator
1080x1920 @ 30fps, 15.0s, MP4
"""

import math
import os
import random
import shutil
import struct
import subprocess
import sys
import wave

import numpy as np
try:
    from PIL import Image, ImageDraw, ImageFont
except ModuleNotFoundError:
    fallback_pillow = "/tmp/pillow_test"
    if os.path.isdir(fallback_pillow):
        sys.path.insert(0, fallback_pillow)
        from PIL import Image, ImageDraw, ImageFont
    else:
        raise ModuleNotFoundError(
            "Pillow not found. Install it with `python3 -m pip install pillow` "
            "or ensure /tmp/pillow_test exists."
        )

# -- CONFIG --------------------------------------------------------------------
W, H = 1080, 1920
FPS = 30
DURATION = 15.0
TOTAL_FRAMES = int(FPS * DURATION)
FFMPEG = "/usr/local/bin/ffmpeg"

SAFE_X_MIN = int(W * 0.10)   # 10%
SAFE_X_MAX = int(W * 0.85)   # 85%
SAFE_Y_MIN = int(H * 0.15)   # 15%
SAFE_Y_MAX = int(H * 0.85)   # 85%
SAFE_W = SAFE_X_MAX - SAFE_X_MIN

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORK_DIR = os.path.join(os.path.expanduser("~"), ".cs_reel_build")
FRAMES_DIR = os.path.join(WORK_DIR, "_frames")
AUDIO_FILE = os.path.join(WORK_DIR, "_audio.wav")
TEMP_OUTPUT = os.path.join(WORK_DIR, "cs_group_reel.mp4")
OUTPUT_FILE = os.path.join(SCRIPT_DIR, "cs_group_reel.mp4")

BG = (5, 8, 14, 255)
BG_DARK = (2, 5, 9, 255)
WHITE = (255, 255, 255, 255)
BLUE = (20, 150, 255, 255)
BLUE_GLOW = (60, 190, 255, 180)
RED = (255, 46, 56, 255)
CYAN = (70, 240, 255, 255)
MAGENTA = (255, 70, 240, 255)

SCENE_TIMES = {
    "s1": 0.0,
    "s2": 0.8,
    "s3": 2.2,
    "s4": 4.0,
    "s5": 6.0,
    "s6": 8.0,
    "s7": 10.5,
    "s8": 13.0,
}

# -- FONT ----------------------------------------------------------------------
FONT_CANDIDATES_BLACK = [
    "/System/Library/Fonts/Supplemental/Arial Black.ttf",
    "/System/Library/Fonts/Supplemental/Impact.ttf",
    "/System/Library/Fonts/SFNS.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]
FONT_CANDIDATES_BOLD = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/SFNS.ttf",
    "/System/Library/Fonts/HelveticaNeue.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
]


def pick_font_path(candidates):
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


FONT_BLACK_PATH = pick_font_path(FONT_CANDIDATES_BLACK)
FONT_BOLD_PATH = pick_font_path(FONT_CANDIDATES_BOLD) or FONT_BLACK_PATH
FONT_CACHE = {}


def get_font(size, weight="black"):
    path = FONT_BLACK_PATH if weight == "black" else FONT_BOLD_PATH
    key = (path, int(size))
    if key in FONT_CACHE:
        return FONT_CACHE[key]
    if path:
        try:
            FONT_CACHE[key] = ImageFont.truetype(path, int(size))
            return FONT_CACHE[key]
        except Exception:
            pass
    FONT_CACHE[key] = ImageFont.load_default()
    return FONT_CACHE[key]


# -- NETWORK GRAPH --------------------------------------------------------------
RNG_GRAPH = random.Random(7347)
NODES = []
for _ in range(58):
    NODES.append(
        (
            RNG_GRAPH.randint(45, W - 45),
            RNG_GRAPH.randint(60, H - 60),
            RNG_GRAPH.uniform(0.8, 1.7),
        )
    )

EDGES = []
for i in range(len(NODES)):
    x1, y1, _ = NODES[i]
    nearest = []
    for j in range(len(NODES)):
        if i == j:
            continue
        x2, y2, _ = NODES[j]
        d = (x1 - x2) ** 2 + (y1 - y2) ** 2
        nearest.append((d, j))
    nearest.sort(key=lambda v: v[0])
    for _, j in nearest[:2]:
        if i < j:
            EDGES.append((i, j, RNG_GRAPH.uniform(0.0, 1.0), RNG_GRAPH.uniform(0.7, 1.4)))


# -- DRAW HELPERS ---------------------------------------------------------------
def pop_scale(t, start_t):
    if t < start_t:
        return 0.0
    f = int((t - start_t) * FPS + 1e-6)
    if f == 0:
        return 0.74
    if f == 1:
        return 1.16
    if f == 2:
        return 0.97
    return 1.0


def fit_font_for_lines(draw, lines, target_size, weight="black"):
    size = int(target_size)
    while size >= 34:
        font = get_font(size, weight=weight)
        widths = []
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font, stroke_width=3)
            widths.append(bbox[2] - bbox[0])
        if max(widths) <= SAFE_W:
            return font
        size -= 2
    return get_font(34, weight=weight)


def draw_centered_lines(draw, lines, center_y, base_size, t, start_t, color=WHITE, weight="black"):
    scale = pop_scale(t, start_t)
    if scale <= 0:
        return None

    font = fit_font_for_lines(draw, lines, base_size * scale, weight=weight)
    line_h = int(font.size * 1.10)
    block_h = line_h * len(lines)
    y = int(center_y - block_h / 2)
    y = max(SAFE_Y_MIN, min(y, SAFE_Y_MAX - block_h))

    line_boxes = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font, stroke_width=3)
        tw = bbox[2] - bbox[0]
        x = int((W - tw) / 2)
        x = max(SAFE_X_MIN, min(x, SAFE_X_MAX - tw))
        draw.text(
            (x, y),
            line,
            font=font,
            fill=color,
            stroke_width=4,
            stroke_fill=(3, 6, 12, 255),
        )
        line_boxes.append((x, y, tw, line_h))
        y += line_h
    return line_boxes


def draw_dense_network_bg(draw, frame_num, stable=False, calm=False):
    spacing = 42
    x_shift = 0 if stable else (frame_num * 2.2) % spacing
    y_shift = 0 if stable else (frame_num * 1.6) % spacing

    for x in range(-spacing, W + spacing, spacing):
        xx = int(x + x_shift)
        a = 75 if not calm else 55
        draw.line([(xx, 0), (xx, H)], fill=(22, 110, 210, a), width=2)
    for y in range(-spacing, H + spacing, spacing):
        yy = int(y + y_shift)
        a = 68 if not calm else 50
        draw.line([(0, yy), (W, yy)], fill=(18, 95, 185, a), width=2)

    for idx, (i, j, phase, speed) in enumerate(EDGES):
        x1, y1, _ = NODES[i]
        x2, y2, _ = NODES[j]
        p = 0.5 + 0.5 * math.sin(frame_num * 0.055 * speed + phase * 4.2)
        alpha = int(45 + 95 * p)
        width = 3 if idx % 6 == 0 else 2
        draw.line([(x1, y1), (x2, y2)], fill=(50, 180, 255, alpha), width=width)

    for idx, (x, y, speed) in enumerate(NODES):
        pulse = 0.45 + 0.55 * math.sin(frame_num * 0.07 * speed + idx * 0.37)
        r = int(2 + 4 * pulse)
        glow_r = r + 8
        draw.ellipse([x - glow_r, y - glow_r, x + glow_r, y + glow_r], fill=(35, 170, 255, 36))
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(120, 220, 255, 225))

    for idx, (i, j, phase, speed) in enumerate(EDGES[:48]):
        x1, y1, _ = NODES[i]
        x2, y2, _ = NODES[j]
        p = (frame_num * 0.012 * speed + phase) % 1.0
        px = int(x1 + (x2 - x1) * p)
        py = int(y1 + (y2 - y1) * p)
        rr = 3 + (idx % 3)
        draw.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(205, 248, 255, 250))


def draw_glow_orb(draw, cx, cy, radius, color, alpha):
    for ring in range(4, 0, -1):
        rr = int(radius * ring / 4.0)
        a = int(alpha * (ring / 4.0) * 0.32)
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(color[0], color[1], color[2], a))


def draw_device_icon(draw, cx, cy, kind, size, color_fill, color_stroke):
    s = int(size)
    if kind == "phone":
        w = int(s * 0.52)
        h = int(s * 0.92)
        draw.rounded_rectangle([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], radius=16, fill=color_fill, outline=color_stroke, width=6)
        draw.rectangle([cx - int(w * 0.34), cy - int(h * 0.31), cx + int(w * 0.34), cy + int(h * 0.25)], fill=(5, 20, 34, 255))
        draw.ellipse([cx - 6, cy + int(h * 0.34) - 6, cx + 6, cy + int(h * 0.34) + 6], fill=color_stroke)
    elif kind == "laptop":
        sw = int(s * 0.95)
        sh = int(s * 0.55)
        draw.rounded_rectangle([cx - sw // 2, cy - sh, cx + sw // 2, cy - int(sh * 0.04)], radius=12, fill=color_fill, outline=color_stroke, width=6)
        draw.rectangle([cx - sw // 2 - 12, cy + int(sh * 0.02), cx + sw // 2 + 12, cy + int(sh * 0.26)], fill=color_stroke)
    elif kind == "printer":
        bw = int(s * 0.9)
        bh = int(s * 0.42)
        draw.rounded_rectangle([cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2], radius=10, fill=color_fill, outline=color_stroke, width=6)
        draw.rectangle([cx - int(bw * 0.32), cy - int(bh * 1.05), cx + int(bw * 0.32), cy - int(bh * 0.42)], fill=color_fill, outline=color_stroke, width=6)
        draw.rectangle([cx - int(bw * 0.27), cy + int(bh * 0.1), cx + int(bw * 0.27), cy + int(bh * 0.32)], fill=(4, 18, 28, 255))
    elif kind == "camera":
        bw = int(s * 0.95)
        bh = int(s * 0.58)
        draw.rounded_rectangle([cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2], radius=14, fill=color_fill, outline=color_stroke, width=6)
        draw.ellipse([cx - int(s * 0.22), cy - int(s * 0.22), cx + int(s * 0.22), cy + int(s * 0.22)], fill=(8, 22, 33, 255), outline=color_stroke, width=6)
        draw.rectangle([cx - int(bw * 0.32), cy - int(bh * 0.68), cx - int(bw * 0.06), cy - int(bh * 0.46)], fill=color_stroke)
    elif kind == "unknown":
        bw = int(s * 0.78)
        bh = int(s * 0.94)
        draw.rounded_rectangle([cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2], radius=14, fill=color_fill, outline=color_stroke, width=7)
        q_font = get_font(int(s * 0.74), weight="black")
        q_text = "?"
        qb = draw.textbbox((0, 0), q_text, font=q_font, stroke_width=2)
        tw = qb[2] - qb[0]
        th = qb[3] - qb[1]
        draw.text((cx - tw // 2, cy - int(th * 0.6)), q_text, font=q_font, fill=color_stroke, stroke_width=2, stroke_fill=(0, 0, 0, 220))


def draw_shield_icon(draw, cx, cy, size):
    s = int(size)
    shield = [
        (cx, cy - s),
        (cx + int(s * 0.72), cy - int(s * 0.45)),
        (cx + int(s * 0.54), cy + int(s * 0.54)),
        (cx, cy + int(s * 0.92)),
        (cx - int(s * 0.54), cy + int(s * 0.54)),
        (cx - int(s * 0.72), cy - int(s * 0.45)),
    ]
    draw.polygon(shield, fill=(14, 70, 128, 235), outline=CYAN)
    draw.line([(cx - int(s * 0.15), cy + int(s * 0.1)), (cx - int(s * 0.15), cy + int(s * 0.42))], fill=WHITE, width=7)
    draw.line([(cx + int(s * 0.08), cy + int(s * 0.1)), (cx + int(s * 0.08), cy + int(s * 0.42))], fill=WHITE, width=7)
    draw.arc([cx - int(s * 0.33), cy - int(s * 0.24), cx + int(s * 0.25), cy + int(s * 0.2)], 210, 20, fill=WHITE, width=7)


def draw_warning_triangle(draw, cx, cy, size):
    s = int(size)
    pts = [(cx, cy - s), (cx - int(s * 0.92), cy + int(s * 0.68)), (cx + int(s * 0.92), cy + int(s * 0.68))]
    draw.polygon(pts, fill=(110, 15, 21, 255), outline=RED)
    ex_font = get_font(int(s * 0.95), weight="black")
    txt = "!"
    bb = draw.textbbox((0, 0), txt, font=ex_font)
    draw.text((cx - (bb[2] - bb[0]) // 2, cy - int(s * 0.45)), txt, font=ex_font, fill=WHITE)


def draw_scan_sweep(draw, t):
    start = 7.0
    end = 7.3
    if t < start or t > end:
        return
    p = (t - start) / (end - start)
    x = int(SAFE_X_MIN + p * (SAFE_X_MAX - SAFE_X_MIN))
    y1 = SAFE_Y_MIN
    y2 = SAFE_Y_MAX
    for w, a in [(56, 38), (34, 64), (20, 130)]:
        draw.line([(x, y1), (x, y2)], fill=(120, 220, 255, a), width=w)
    draw.line([(x, y1), (x, y2)], fill=(240, 255, 255, 255), width=8)


def draw_pulsing_outline(draw, frame_num):
    p = 0.5 + 0.5 * math.sin(frame_num * 0.28)
    c = (40, 170, 255, int(100 + 120 * p))
    x1, x2 = SAFE_X_MIN + 40, SAFE_X_MAX - 40
    y1, y2 = 720, 1240
    draw.rounded_rectangle([x1, y1, x2, y2], radius=28, outline=c, width=10)


def draw_comment_bubble(draw, cx, cy, size):
    s = int(size)
    x1, y1 = cx - s, cy - int(s * 0.56)
    x2, y2 = cx + s, cy + int(s * 0.56)
    draw.rounded_rectangle([x1, y1, x2, y2], radius=16, fill=(8, 42, 78, 245), outline=BLUE, width=5)
    tail = [(cx - int(s * 0.32), y2), (cx - int(s * 0.5), y2 + int(s * 0.28)), (cx - int(s * 0.08), y2)]
    draw.polygon(tail, fill=(8, 42, 78, 245), outline=BLUE)
    dot_r = 4
    for i in range(3):
        px = cx - int(s * 0.26) + i * int(s * 0.22)
        py = cy
        draw.ellipse([px - dot_r, py - dot_r, px + dot_r, py + dot_r], fill=WHITE)


# -- GLITCH --------------------------------------------------------------------
def apply_aggressive_glitch(img, frame_num, strength=1.0):
    arr = np.array(img).astype(np.uint8)
    h, w, _ = arr.shape
    rng = np.random.default_rng(frame_num * 9173 + 11)

    slice_count = int(24 * strength)
    for _ in range(slice_count):
        y = int(rng.integers(0, h - 5))
        sh = int(rng.integers(3, 26))
        shift = int(rng.integers(-120, 121))
        arr[y:y + sh, :, :] = np.roll(arr[y:y + sh, :, :], shift, axis=1)

    r = np.roll(arr[:, :, 0], int(10 * strength), axis=1)
    g = np.roll(arr[:, :, 1], -int(3 * strength), axis=1)
    b = np.roll(arr[:, :, 2], -int(12 * strength), axis=1)
    arr[:, :, 0] = r
    arr[:, :, 1] = g
    arr[:, :, 2] = b

    for _ in range(int(16 * strength)):
        y = int(rng.integers(0, h - 6))
        bh = int(rng.integers(2, 10))
        x1 = int(rng.integers(0, w - 60))
        x2 = int(min(w, x1 + rng.integers(140, 520)))
        col = np.array([0, 255, 255], dtype=np.float32) if rng.random() < 0.5 else np.array([255, 0, 255], dtype=np.float32)
        alpha = float(rng.uniform(0.32, 0.75))
        base = arr[y:y + bh, x1:x2, :3].astype(np.float32)
        arr[y:y + bh, x1:x2, :3] = np.clip(base * (1.0 - alpha) + col * alpha, 0, 255).astype(np.uint8)

    scan = (np.arange(h) % 2) * -20 + rng.normal(0, 6, h)
    arr[:, :, :3] = np.clip(arr[:, :, :3].astype(np.int16) + scan[:, None, None].astype(np.int16), 0, 255).astype(np.uint8)

    noise = rng.integers(-26, 27, size=(h, w, 1))
    arr[:, :, :3] = np.clip(arr[:, :, :3].astype(np.int16) + noise, 0, 255).astype(np.uint8)

    return Image.fromarray(arr, mode="RGBA")


# -- SCENE RENDER ---------------------------------------------------------------
def render_frame(frame_num):
    t = frame_num / float(FPS)
    img = Image.new("RGBA", (W, H), BG)
    draw = ImageDraw.Draw(img, "RGBA")

    if t >= SCENE_TIMES["s7"]:
        draw.rectangle([0, 0, W, H], fill=BG_DARK)
        draw_dense_network_bg(draw, frame_num, stable=True, calm=True)
    else:
        draw_dense_network_bg(draw, frame_num, stable=False, calm=False)

    # 0.0 - 0.8
    if t < SCENE_TIMES["s2"]:
        draw_centered_lines(draw, ["Your Wi-Fi is", "lying to you."], center_y=760, base_size=114, t=t, start_t=SCENE_TIMES["s1"], color=WHITE, weight="black")

    # 0.8 - 2.2
    elif t < SCENE_TIMES["s3"]:
        boxes = draw_centered_lines(draw, ["Most businesses", "miss THIS..."], center_y=760, base_size=108, t=t, start_t=SCENE_TIMES["s2"], color=WHITE, weight="black")
        if boxes:
            second = boxes[1]
            line_x, line_y, line_w, line_h = second
            prog = min(1.0, max(0.0, (t - 0.9) / 0.26))
            u_x1 = int(line_x + line_w * 0.46)
            u_x2 = int(u_x1 + line_w * 0.37 * prog)
            u_y = int(line_y + line_h + 8)
            draw.line([(u_x1, u_y), (u_x2, u_y)], fill=RED, width=11)

    # 2.2 - 4.0
    elif t < SCENE_TIMES["s4"]:
        draw_centered_lines(draw, ["How many devices are on", "your network right now?"], center_y=590, base_size=86, t=t, start_t=SCENE_TIMES["s3"], color=WHITE, weight="black")
        elapsed = t - SCENE_TIMES["s3"]
        icon_y = 1040
        icons = [("phone", 220), ("laptop", 410), ("printer", 600), ("camera", 790)]
        for idx, (kind, x) in enumerate(icons):
            d = idx * 0.10
            p = min(1.0, max(0.0, (elapsed - d) / 0.08))
            if p > 0:
                draw_device_icon(
                    draw,
                    x,
                    icon_y,
                    kind,
                    size=130 * p,
                    color_fill=(9, 46, 90, 248),
                    color_stroke=(46, 175, 255, 255),
                )
        if elapsed > 0.74:
            blink = (int(frame_num / 4) % 2) == 0
            c = (255, 90, 90, 255) if blink else (230, 238, 247, 255)
            draw_device_icon(draw, 845, icon_y, "unknown", size=132, color_fill=(24, 29, 38, 255), color_stroke=c)

    # 4.0 - 6.0
    elif t < SCENE_TIMES["s5"]:
        draw_centered_lines(draw, ["And which one", "shouldn't be?"], center_y=640, base_size=102, t=t, start_t=SCENE_TIMES["s4"], color=WHITE, weight="black")
        glow_p = 0.55 + 0.45 * math.sin((t - SCENE_TIMES["s4"]) * 12.0)
        draw_glow_orb(draw, 540, 1040, int(170 + 80 * glow_p), (255, 45, 62), 200)
        draw_glow_orb(draw, 540, 1040, int(110 + 58 * glow_p), (255, 55, 70), 235)
        draw_device_icon(draw, 540, 1040, "unknown", size=152, color_fill=(45, 12, 18, 255), color_stroke=RED)

    # 6.0 - 8.0
    elif t < SCENE_TIMES["s6"]:
        draw_centered_lines(draw, ["Who actually has", "admin access?"], center_y=640, base_size=98, t=t, start_t=SCENE_TIMES["s5"], color=WHITE, weight="black")
        flash = 1.0
        if 6.15 <= t <= 6.5:
            flash = 1.0 + 0.25 * math.sin((t - 6.15) * 35)
        draw_shield_icon(draw, 540, 1030, size=int(130 * flash))
        draw_scan_sweep(draw, t)

    # 8.0 - 10.5
    elif t < SCENE_TIMES["s7"]:
        draw_centered_lines(draw, ["80% fail the", "first question."], center_y=680, base_size=116, t=t, start_t=SCENE_TIMES["s6"], color=WHITE, weight="black")
        draw_warning_triangle(draw, 540, 1075, 150)

    # 10.5 - 13.0
    elif t < SCENE_TIMES["s8"]:
        draw_centered_lines(draw, ["We find it in", "15 minutes."], center_y=760, base_size=108, t=t, start_t=SCENE_TIMES["s7"], color=WHITE, weight="black")
        draw.rounded_rectangle([180, 620, 900, 1120], radius=30, outline=(40, 170, 255, 230), width=7)
        draw.line([(250, 1125), (830, 1125)], fill=(40, 170, 255, 255), width=7)

    # 13.0 - 15.0
    else:
        draw_pulsing_outline(draw, frame_num)
        draw_centered_lines(draw, ["CS Group", "Network Scan"], center_y=810, base_size=110, t=t, start_t=SCENE_TIMES["s8"], color=WHITE, weight="black")
        draw_centered_lines(draw, ['Comment "SCAN"'], center_y=1020, base_size=118, t=t, start_t=SCENE_TIMES["s8"], color=WHITE, weight="black")
        if t >= 13.38:
            pop = min(1.0, max(0.0, (t - 13.38) / 0.12))
            bubble_size = int(58 * pop)
            draw_comment_bubble(draw, 810, 1290, bubble_size)

    # Global glitch events
    if 0.46 <= t <= 0.66:
        strength = 1.2 + 0.8 * abs(math.sin((t - 0.46) * 35.0))
        img = apply_aggressive_glitch(img, frame_num, strength=strength)
    if 7.95 <= t <= 8.20:
        strength = 1.7 + 0.6 * abs(math.sin((t - 7.95) * 45.0))
        img = apply_aggressive_glitch(img, frame_num + 999, strength=strength)

    # Tension zoom (4.0 - 6.0), ramp to +5%
    if SCENE_TIMES["s4"] <= t < SCENE_TIMES["s5"]:
        z = 1.0 + 0.05 * ((t - SCENE_TIMES["s4"]) / (SCENE_TIMES["s5"] - SCENE_TIMES["s4"]))
        zw, zh = int(W * z), int(H * z)
        zimg = img.resize((zw, zh), Image.Resampling.BICUBIC)
        left = (zw - W) // 2
        top = (zh - H) // 2
        img = zimg.crop((left, top, left + W, top + H))

    return img.convert("RGB")


# -- AUDIO ---------------------------------------------------------------------
def generate_audio():
    sample_rate = 48000
    n = int(DURATION * sample_rate)
    t = np.arange(n, dtype=np.float64) / float(sample_rate)
    rng = np.random.default_rng(22011)

    sub = 0.20 * np.sin(2 * np.pi * 36 * t + 0.18 * np.sin(2 * np.pi * 0.22 * t))
    sub += 0.14 * np.sin(2 * np.pi * 52 * t)
    low_harm = 0.09 * np.sin(2 * np.pi * 78 * t + 0.25 * np.sin(2 * np.pi * 0.27 * t))

    pulse = np.maximum(0.0, np.sin(2 * np.pi * 2.4 * t)) ** 3.0
    beat = pulse * (0.12 * np.sin(2 * np.pi * 64 * t) + 0.07 * np.sin(2 * np.pi * 128 * t))

    hiss = rng.normal(0.0, 1.0, n)
    hiss_hp = np.concatenate(([0.0], np.diff(hiss)))
    texture = 0.015 * hiss + 0.011 * hiss_hp
    texture *= 0.72 + 0.28 * (np.sin(2 * np.pi * 0.41 * t + 1.2) ** 2)

    audio = sub + low_harm + beat + texture

    # Scene transition sweeps
    boundaries = [0.8, 2.2, 4.0, 6.0, 8.0, 10.5, 13.0]
    for idx, bt in enumerate(boundaries):
        st = bt - 0.05
        dur = 0.28
        mask = (t >= st) & (t < st + dur)
        if not np.any(mask):
            continue
        tt = t[mask] - st
        u = tt / dur
        if idx % 2 == 0:
            f = 220 + 2200 * (u ** 1.45)
        else:
            f = 2400 - 2050 * (u ** 1.3)
        phase = np.cumsum((2 * np.pi * f) / sample_rate)
        env = np.hanning(len(phase))
        sweep = np.sin(phase) * env
        sweep_noise = rng.normal(0.0, 1.0, len(phase)) * env
        audio[mask] += 0.11 * sweep + 0.045 * sweep_noise

    # Error beep cue
    beep_mask = (t >= 1.52) & (t < 1.70)
    if np.any(beep_mask):
        tt = t[beep_mask] - 1.52
        env = np.exp(-tt * 10.0)
        beep = np.sin(2 * np.pi * 1650 * tt) + 0.45 * np.sin(2 * np.pi * 2200 * tt)
        audio[beep_mask] += 0.12 * beep * env

    # Bass hit at 8.0s (heavier sub)
    hit_mask = (t >= 8.0) & (t < 8.62)
    if np.any(hit_mask):
        tt = t[hit_mask] - 8.0
        env = np.exp(-tt * 5.8)
        hit = np.sin(2 * np.pi * (34 - 8 * tt) * tt) + 0.65 * np.sin(2 * np.pi * 51 * tt)
        audio[hit_mask] += 0.33 * hit * env

    # Pre-CTA near-silence dip
    dip = (t >= 12.8) & (t < 13.0)
    audio[dip] *= 0.08

    # Slight smoothing and soft clipping
    kernel = np.array([0.08, 0.14, 0.22, 0.28, 0.22, 0.14, 0.08], dtype=np.float64)
    audio = np.convolve(audio, kernel, mode="same")
    audio = np.tanh(audio * 1.36) * 0.84
    audio = np.clip(audio, -0.98, 0.98)

    with wave.open(AUDIO_FILE, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        pcm = (audio * 32767.0).astype(np.int16)
        wf.writeframes(struct.pack("<{}h".format(len(pcm)), *pcm))

    print("Audio written:", AUDIO_FILE)


# -- MAIN ----------------------------------------------------------------------
def main():
    if not os.path.exists(FFMPEG):
        print("Missing ffmpeg at:", FFMPEG)
        sys.exit(1)

    print("Rendering {} frames...".format(TOTAL_FRAMES))
    if os.path.exists(WORK_DIR):
        shutil.rmtree(WORK_DIR)
    os.makedirs(FRAMES_DIR, exist_ok=True)

    for frame_num in range(TOTAL_FRAMES):
        img = render_frame(frame_num)
        img.save(os.path.join(FRAMES_DIR, "frame_{:05d}.png".format(frame_num)))
        if frame_num % 30 == 0:
            print("  Frame {}/{} ({:.1f}s)".format(frame_num, TOTAL_FRAMES, frame_num / float(FPS)))

    print("Generating audio...")
    generate_audio()

    print("Encoding MP4...")
    cmd = [
        FFMPEG,
        "-y",
        "-framerate",
        str(FPS),
        "-i",
        os.path.join(FRAMES_DIR, "frame_%05d.png"),
        "-i",
        AUDIO_FILE,
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-r",
        str(FPS),
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-shortest",
        "-movflags",
        "+faststart",
        TEMP_OUTPUT,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print("ffmpeg error:\n{}".format(result.stderr))
        sys.exit(1)

    shutil.copy2(TEMP_OUTPUT, OUTPUT_FILE)
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    size_mb = os.path.getsize(OUTPUT_FILE) / (1024 * 1024.0)
    print("Done:", OUTPUT_FILE, "({:.1f} MB)".format(size_mb))


if __name__ == "__main__":
    main()
