#!/usr/bin/env python3
"""
CS Group Instagram Reel – V3 (Final)
1080x1920 @ 30fps, 15.0s, MP4

NARRATIVE FLOW (rewritten for clarity):
  0.0-1.2s  HOOK: "Your Wi-Fi has a secret."
  1.2-3.0s  PROBLEM: "Right now, devices are on your network you don't know about."
  3.0-5.0s  VISUAL: Show 4 known devices + 1 unknown blinking red "?"
  5.0-7.0s  ESCALATION: "Any one of them could be a threat."  (unknown turns red, glow)
  7.0-9.0s  STAT: "80% of businesses can't answer this." + warning triangle
  9.0-11.5s RELIEF: "We can. In 15 minutes." + shield icon, calm grid
 11.5-13.0s BRIDGE: "Free network scan. Zero commitment."
 13.0-15.0s CTA: CS Group card - Comment "SCAN"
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
from PIL import Image, ImageDraw, ImageFont

# -- CONFIG ----------------------------------------------------------------
W, H = 1080, 1920
FPS = 30
DURATION = 15.0
TOTAL_FRAMES = int(FPS * DURATION)
FFMPEG = "/usr/local/bin/ffmpeg"

# Instagram safe zones
SAFE_L = int(W * 0.08)
SAFE_R = int(W * 0.92)
SAFE_T = int(H * 0.12)
SAFE_B = int(H * 0.82)
SAFE_W = SAFE_R - SAFE_L

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORK_DIR = os.path.join("/tmp", "cs_reel_build_v3")
FRAMES_DIR = os.path.join(WORK_DIR, "_frames")
AUDIO_FILE = os.path.join(WORK_DIR, "_audio.wav")
TEMP_OUTPUT = os.path.join(WORK_DIR, "cs_group_reel_v3.mp4")
OUTPUT_FILE = os.path.join(SCRIPT_DIR, "cs_group_reel_v3.mp4")

# Colors
BG       = (5, 8, 14)
BG_CALM  = (3, 6, 11)
WHITE    = (255, 255, 255, 255)
BLUE     = (20, 150, 255, 255)
BLUE_DIM = (20, 150, 255, 140)
RED      = (230, 50, 55, 255)
RED_GLOW = (255, 45, 62)
CYAN     = (70, 240, 255, 255)

# Scene boundaries
S = {
    "hook":      0.0,
    "problem":   1.2,
    "devices":   3.0,
    "threat":    5.0,
    "stat":      7.0,
    "relief":    9.0,
    "bridge":   11.5,
    "cta":      13.0,
    "end":      15.0,
}

# -- FONTS -----------------------------------------------------------------
FONT_PATHS_HEAVY = [
    "/System/Library/Fonts/Supplemental/Arial Black.ttf",
    "/System/Library/Fonts/Supplemental/Impact.ttf",
    "/System/Library/Fonts/SFNS.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]
FONT_PATHS_MEDIUM = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/SFNS.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]

def _find_font(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    return None

_HEAVY = _find_font(FONT_PATHS_HEAVY)
_MEDIUM = _find_font(FONT_PATHS_MEDIUM) or _HEAVY
_FONT_CACHE = {}

def font(size, heavy=True):
    path = _HEAVY if heavy else _MEDIUM
    key = (path, int(size))
    if key not in _FONT_CACHE:
        try:
            _FONT_CACHE[key] = ImageFont.truetype(path, int(size))
        except Exception:
            _FONT_CACHE[key] = ImageFont.load_default()
    return _FONT_CACHE[key]


# -- NETWORK GRAPH ---------------------------------------------------------
_rng = random.Random(8421)
NODES = [(_rng.randint(30, W - 30), _rng.randint(40, H - 40), _rng.uniform(0.7, 1.5)) for _ in range(55)]

EDGES = []
for i in range(len(NODES)):
    x1, y1, _ = NODES[i]
    dists = sorted(
        ((j, (x1 - NODES[j][0])**2 + (y1 - NODES[j][1])**2) for j in range(len(NODES)) if j != i),
        key=lambda v: v[1]
    )
    for j, _ in dists[:2]:
        if i < j:
            EDGES.append((i, j, _rng.uniform(0, 6.28), _rng.uniform(0.6, 1.3)))


# -- DRAWING HELPERS -------------------------------------------------------

def draw_bg_grid(draw, fn, stable=False, calm=False):
    sp = 42
    ox = 0 if stable else (fn * 2.0) % sp
    oy = 0 if stable else (fn * 1.4) % sp
    ga = 50 if calm else 70
    for x in range(-sp, W + sp, sp):
        draw.line([(int(x + ox), 0), (int(x + ox), H)], fill=(20, 100, 200, ga), width=2)
    for y in range(-sp, H + sp, sp):
        draw.line([(0, int(y + oy)), (W, int(y + oy))], fill=(16, 85, 175, ga - 10), width=2)
    for idx, (i, j, ph, spd) in enumerate(EDGES):
        x1, y1, _ = NODES[i]
        x2, y2, _ = NODES[j]
        p = 0.5 + 0.5 * math.sin(fn * 0.05 * spd + ph)
        a = int(40 + 90 * p)
        draw.line([(x1, y1), (x2, y2)], fill=(45, 170, 250, a), width=2 + (idx % 4 == 0))
    for idx, (x, y, spd) in enumerate(NODES):
        p = 0.4 + 0.6 * math.sin(fn * 0.065 * spd + idx * 0.4)
        r = int(2 + 4 * p)
        draw.ellipse([x-r-6, y-r-6, x+r+6, y+r+6], fill=(30, 160, 250, 30))
        draw.ellipse([x-r, y-r, x+r, y+r], fill=(110, 215, 255, 220))
    for idx, (i, j, ph, spd) in enumerate(EDGES[:40]):
        x1, y1, _ = NODES[i]
        x2, y2, _ = NODES[j]
        prog = (fn * 0.012 * spd + ph) % 1.0
        px = int(x1 + (x2 - x1) * prog)
        py = int(y1 + (y2 - y1) * prog)
        draw.ellipse([px-3, py-3, px+3, py+3], fill=(200, 245, 255, 240))


def text_pop_scale(t, appear_t):
    if t < appear_t:
        return 0.0
    f = int((t - appear_t) * FPS + 0.001)
    return [0.75, 1.12, 0.98, 1.0][min(f, 3)]


def fit_lines(draw, lines, max_size, heavy=True):
    sz = int(max_size)
    while sz >= 30:
        f = font(sz, heavy)
        if all(draw.textbbox((0,0), l, font=f, stroke_width=3)[2] - draw.textbbox((0,0), l, font=f, stroke_width=3)[0] <= SAFE_W for l in lines):
            return f
        sz -= 2
    return font(30, heavy)


def draw_text_block(draw, lines, cy, max_size, t, appear_t, color=WHITE, heavy=True, size_overrides=None):
    scale = text_pop_scale(t, appear_t)
    if scale <= 0:
        return []
    if size_overrides:
        fonts = [font(int(s * scale), heavy) for s in size_overrides]
    else:
        f = fit_lines(draw, lines, max_size * scale, heavy)
        fonts = [f] * len(lines)
    line_heights = [int(f.size * 1.15) for f in fonts]
    total_h = sum(line_heights)
    y = int(cy - total_h / 2)
    y = max(SAFE_T, min(y, SAFE_B - total_h))
    boxes = []
    for line, f, lh in zip(lines, fonts, line_heights):
        bb = draw.textbbox((0, 0), line, font=f, stroke_width=3)
        tw = bb[2] - bb[0]
        x = int((W - tw) / 2)
        x = max(SAFE_L, min(x, SAFE_R - tw))
        draw.text((x, y), line, font=f, fill=color, stroke_width=5, stroke_fill=(2, 5, 10, 255))
        boxes.append((x, y, tw, lh))
        y += lh
    return boxes


def draw_device(draw, cx, cy, kind, size, fill_c, stroke_c):
    s = int(size)
    if s < 8:
        return
    if kind == "phone":
        w, h = int(s*0.5), int(s*0.9)
        draw.rounded_rectangle([cx-w//2, cy-h//2, cx+w//2, cy+h//2], radius=14, fill=fill_c, outline=stroke_c, width=5)
        draw.rectangle([cx-int(w*0.32), cy-int(h*0.3), cx+int(w*0.32), cy+int(h*0.22)], fill=(5, 18, 30))
        draw.ellipse([cx-5, cy+int(h*0.32), cx+5, cy+int(h*0.42)], fill=stroke_c)
    elif kind == "laptop":
        sw, sh = int(s*0.95), int(s*0.55)
        draw.rounded_rectangle([cx-sw//2, cy-sh, cx+sw//2, cy-int(sh*0.04)], radius=10, fill=fill_c, outline=stroke_c, width=5)
        draw.rectangle([cx-sw//2-10, cy+int(sh*0.02), cx+sw//2+10, cy+int(sh*0.24)], fill=stroke_c)
    elif kind == "printer":
        bw, bh = int(s*0.88), int(s*0.42)
        draw.rounded_rectangle([cx-bw//2, cy-bh//2, cx+bw//2, cy+bh//2], radius=8, fill=fill_c, outline=stroke_c, width=5)
        draw.rectangle([cx-int(bw*0.3), cy-int(bh*1.0), cx+int(bw*0.3), cy-int(bh*0.44)], fill=fill_c, outline=stroke_c, width=5)
    elif kind == "camera":
        bw, bh = int(s*0.92), int(s*0.56)
        draw.rounded_rectangle([cx-bw//2, cy-bh//2, cx+bw//2, cy+bh//2], radius=12, fill=fill_c, outline=stroke_c, width=5)
        draw.ellipse([cx-int(s*0.2), cy-int(s*0.2), cx+int(s*0.2), cy+int(s*0.2)], fill=(6, 20, 32), outline=stroke_c, width=5)
    elif kind == "unknown":
        bw, bh = int(s*0.75), int(s*0.9)
        draw.rounded_rectangle([cx-bw//2, cy-bh//2, cx+bw//2, cy+bh//2], radius=12, fill=fill_c, outline=stroke_c, width=6)
        qf = font(int(s*0.65), heavy=True)
        bb = draw.textbbox((0,0), "?", font=qf)
        draw.text((cx-(bb[2]-bb[0])//2, cy-int((bb[3]-bb[1])*0.65)), "?", font=qf, fill=stroke_c, stroke_width=2, stroke_fill=(0,0,0,200))


def draw_device_label(draw, cx, cy, text, color=(140, 160, 180, 200)):
    f = font(24, heavy=False)
    bb = draw.textbbox((0,0), text, font=f)
    tw = bb[2] - bb[0]
    draw.text((cx - tw//2, cy), text, font=f, fill=color)


def draw_glow(draw, cx, cy, radius, color, alpha):
    for ring in range(5, 0, -1):
        rr = int(radius * ring / 5)
        a = int(alpha * (ring / 5) * 0.28)
        draw.ellipse([cx-rr, cy-rr, cx+rr, cy+rr], fill=(color[0], color[1], color[2], a))


def draw_shield(draw, cx, cy, size):
    s = int(size)
    pts = [(cx, cy - s), (cx + int(s*0.7), cy - int(s*0.42)), (cx + int(s*0.52), cy + int(s*0.52)),
           (cx, cy + int(s*0.88)), (cx - int(s*0.52), cy + int(s*0.52)), (cx - int(s*0.7), cy - int(s*0.42))]
    draw.polygon(pts, fill=(12, 65, 120, 230), outline=CYAN)
    for i in range(len(pts)):
        draw.line([pts[i], pts[(i+1)%len(pts)]], fill=CYAN, width=3)
    draw.line([(cx - int(s*0.22), cy + int(s*0.05)), (cx - int(s*0.04), cy + int(s*0.28))], fill=WHITE, width=7)
    draw.line([(cx - int(s*0.04), cy + int(s*0.28)), (cx + int(s*0.28), cy - int(s*0.2))], fill=WHITE, width=7)


def draw_warning_tri(draw, cx, cy, size):
    s = int(size)
    pts = [(cx, cy-s), (cx-int(s*0.88), cy+int(s*0.65)), (cx+int(s*0.88), cy+int(s*0.65))]
    draw.polygon(pts, fill=(100, 14, 18, 255), outline=RED)
    for i in range(len(pts)):
        draw.line([pts[i], pts[(i+1)%len(pts)]], fill=RED, width=3)
    ef = font(int(s*0.85), heavy=True)
    bb = draw.textbbox((0,0), "!", font=ef)
    draw.text((cx-(bb[2]-bb[0])//2, cy-int(s*0.38)), "!", font=ef, fill=WHITE)


def draw_cta_card(draw, fn):
    cx, cy = W//2, H//2 - 40
    cw, ch = 700, 460
    x1, y1 = cx - cw//2, cy - ch//2
    x2, y2 = cx + cw//2, cy + ch//2
    draw.rounded_rectangle([x1, y1, x2, y2], radius=24, fill=(6, 14, 28, 240))
    pulse = 0.5 + 0.5 * math.sin(fn * 0.28)
    bc = (40, 170, 255, int(100 + 130 * pulse))
    draw.rounded_rectangle([x1, y1, x2, y2], radius=24, outline=bc, width=6)
    f1 = font(38, heavy=False)
    txt = "C S   G R O U P"
    bb = draw.textbbox((0,0), txt, font=f1)
    draw.text((cx - (bb[2]-bb[0])//2, y1 + 45), txt, font=f1, fill=BLUE)
    f2 = font(72, heavy=True)
    txt2 = "Network Scan"
    bb2 = draw.textbbox((0,0), txt2, font=f2)
    draw.text((cx - (bb2[2]-bb2[0])//2, y1 + 105), txt2, font=f2, fill=WHITE, stroke_width=2, stroke_fill=(2,5,10,255))
    f3 = font(30, heavy=False)
    txt3 = "FREE  \u2022  15 MINUTES"
    bb3 = draw.textbbox((0,0), txt3, font=f3)
    draw.text((cx - (bb3[2]-bb3[0])//2, y1 + 210), txt3, font=f3, fill=BLUE)
    draw.line([(x1 + 60, y1 + 268), (x2 - 60, y1 + 268)], fill=(40, 80, 130, 120), width=2)
    f4 = font(56, heavy=True)
    txt4 = 'Comment "SCAN"'
    bb4 = draw.textbbox((0,0), txt4, font=f4)
    tx4 = cx - (bb4[2]-bb4[0])//2 - 20
    draw.text((tx4, y1 + 300), txt4, font=f4, fill=WHITE, stroke_width=2, stroke_fill=(2,5,10,255))
    bx = tx4 + (bb4[2]-bb4[0]) + 30
    by = y1 + 318
    draw.rounded_rectangle([bx, by, bx+48, by+36], radius=10, fill=(8, 42, 78, 245), outline=BLUE, width=3)
    draw.polygon([(bx+8, by+36), (bx+2, by+48), (bx+18, by+36)], fill=(8,42,78,245))
    for i in range(3):
        dx = bx + 12 + i * 12
        draw.ellipse([dx, by+14, dx+6, by+22], fill=WHITE)


# -- GLITCH (toned down from V2) ------------------------------------------

def apply_glitch(img, fn, strength=0.7):
    arr = np.array(img).astype(np.uint8)
    h, w, ch = arr.shape
    rng = np.random.default_rng(fn * 7777 + 3)
    for _ in range(int(12 * strength)):
        y = int(rng.integers(0, h - 4))
        sh = int(rng.integers(2, 14))
        shift = int(rng.integers(-60, 61))
        arr[y:y+sh] = np.roll(arr[y:y+sh], shift, axis=1)
    off = int(6 * strength)
    r = np.roll(arr[:,:,0], off, axis=1)
    b = np.roll(arr[:,:,2], -off, axis=1)
    arr[:,:,0] = r
    arr[:,:,2] = b
    for _ in range(int(8 * strength)):
        y = int(rng.integers(0, h - 4))
        bh = int(rng.integers(2, 6))
        x1 = int(rng.integers(0, w - 80))
        x2 = int(min(w, x1 + rng.integers(100, 400)))
        col = np.array([0,255,255]) if rng.random() < 0.5 else np.array([255,0,255])
        alpha = float(rng.uniform(0.2, 0.45))
        base = arr[y:y+bh, x1:x2, :3].astype(np.float32)
        arr[y:y+bh, x1:x2, :3] = np.clip(base*(1-alpha) + col*alpha, 0, 255).astype(np.uint8)
    dark = (np.arange(h) % 2) * -12
    arr[:,:,:3] = np.clip(arr[:,:,:3].astype(np.int16) + dark[:,None,None], 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode=img.mode)


# -- FRAME RENDERER --------------------------------------------------------

def render_frame(fn):
    t = fn / float(FPS)
    is_calm = t >= S["relief"]
    img = Image.new("RGBA", (W, H), BG_CALM if is_calm else BG)
    draw = ImageDraw.Draw(img, "RGBA")
    draw_bg_grid(draw, fn, stable=is_calm, calm=is_calm)

    if t < S["problem"]:
        draw_text_block(draw, ["Your Wi-Fi", "has a secret."], cy=H*0.40, max_size=110, t=t, appear_t=S["hook"])

    elif t < S["devices"]:
        draw_text_block(draw, ["Right now, devices are", "on your network you", "don't know about."], cy=H*0.38, max_size=78, t=t, appear_t=S["problem"])

    elif t < S["threat"]:
        draw_text_block(draw, ["Can you name", "every device?"], cy=H*0.30, max_size=90, t=t, appear_t=S["devices"])
        elapsed = t - S["devices"]
        icon_y = int(H * 0.52)
        spacing = 190
        start_x = W//2 - int(spacing * 1.5)
        icons = [("phone", "PHONE"), ("laptop", "LAPTOP"), ("printer", "PRINTER"), ("camera", "CAMERA")]
        for idx, (kind, label) in enumerate(icons):
            ix = start_x + idx * spacing
            delay = idx * 0.12
            p = min(1.0, max(0.0, (elapsed - delay) / 0.1))
            if p > 0:
                draw_device(draw, ix, icon_y, kind, 115 * p, (9, 44, 85, 248), (46, 175, 255, 255))
                if p >= 1.0:
                    draw_device_label(draw, ix, icon_y + 75, label)
        if elapsed > 0.7:
            ux = W//2
            uy = int(H * 0.68)
            blink = (int(fn / 4) % 2) == 0
            sc = (255, 80, 80, 255) if blink else (200, 210, 220, 255)
            draw_device(draw, ux, uy, "unknown", 125, (22, 26, 34, 255), sc)
            draw_device_label(draw, ux, uy + 80, "???", color=(220, 70, 70, 220))

    elif t < S["stat"]:
        draw_text_block(draw, ["Any one of them", "could be a threat."], cy=H*0.32, max_size=92, t=t, appear_t=S["threat"])
        glow_p = 0.5 + 0.5 * math.sin((t - S["threat"]) * 10)
        cx_d, cy_d = W//2, int(H * 0.56)
        draw_glow(draw, cx_d, cy_d, int(140 + 60*glow_p), RED_GLOW, 180)
        draw_glow(draw, cx_d, cy_d, int(90 + 40*glow_p), RED_GLOW, 220)
        draw_device(draw, cx_d, cy_d, "unknown", 140, (40, 12, 16, 255), RED)
        zoom = 1.0 + 0.04 * ((t - S["threat"]) / 2.0)
        zw, zh = int(W * zoom), int(H * zoom)
        img_z = img.resize((zw, zh), Image.Resampling.BICUBIC)
        left = (zw - W) // 2
        top = (zh - H) // 2
        img = img_z.crop((left, top, left + W, top + H))

    elif t < S["relief"]:
        draw_text_block(draw, ["80%", "of businesses", "can't answer this."], cy=H*0.36, max_size=130, t=t, appear_t=S["stat"], size_overrides=[130, 64, 64])
        draw_warning_tri(draw, W//2, int(H * 0.62), 110)

    elif t < S["bridge"]:
        draw_text_block(draw, ["We can.", "In 15 minutes."], cy=H*0.35, max_size=100, t=t, appear_t=S["relief"])
        draw_shield(draw, W//2, int(H * 0.56), 100)
        draw.line([(W//2 - 120, int(H*0.67)), (W//2 + 120, int(H*0.67))], fill=BLUE, width=5)

    elif t < S["cta"]:
        draw_text_block(draw, ["Free network scan.", "Zero commitment."], cy=H*0.40, max_size=82, t=t, appear_t=S["bridge"])

    else:
        draw_cta_card(draw, fn)

    if 0.5 <= t <= 0.7:
        s = 0.6 + 0.3 * abs(math.sin((t - 0.5) * 30))
        img = apply_glitch(img, fn, strength=s)
    if 6.9 <= t <= 7.15:
        s = 0.8 + 0.3 * abs(math.sin((t - 6.9) * 35))
        img = apply_glitch(img, fn + 500, strength=s)

    return img.convert("RGB")


# -- AUDIO -----------------------------------------------------------------

def generate_audio():
    sr = 48000
    n = int(DURATION * sr)
    t = np.arange(n, dtype=np.float64) / sr
    rng = np.random.default_rng(42)
    sub = 0.18 * np.sin(2*np.pi*38*t + 0.15*np.sin(2*np.pi*0.2*t))
    sub += 0.10 * np.sin(2*np.pi*55*t)
    harm = 0.07 * np.sin(2*np.pi*76*t + 0.2*np.sin(2*np.pi*0.3*t))
    pulse = np.maximum(0, np.sin(2*np.pi*2.2*t)) ** 3
    beat = pulse * (0.10 * np.sin(2*np.pi*64*t) + 0.05 * np.sin(2*np.pi*128*t))
    noise = rng.normal(0, 1, n)
    noise_hp = np.concatenate(([0], np.diff(noise)))
    tex = 0.013 * noise + 0.009 * noise_hp
    tex *= 0.7 + 0.3 * np.sin(2*np.pi*0.4*t + 1) ** 2
    audio = sub + harm + beat + tex
    for bt in [1.2, 3.0, 5.0, 7.0, 9.0, 11.5, 13.0]:
        mask = (t >= bt - 0.04) & (t < bt + 0.22)
        if not np.any(mask):
            continue
        tt = t[mask] - (bt - 0.04)
        u = tt / 0.26
        freq = 300 + 1800 * u ** 1.4
        phase = np.cumsum(2*np.pi*freq / sr)
        env = np.hanning(len(phase))
        audio[mask] += 0.08 * np.sin(phase) * env
    hit_mask = (t >= 7.0) & (t < 7.5)
    if np.any(hit_mask):
        tt = t[hit_mask] - 7.0
        env = np.exp(-tt * 6)
        audio[hit_mask] += 0.30 * np.sin(2*np.pi*36*tt) * env
        audio[hit_mask] += 0.15 * np.sin(2*np.pi*54*tt) * env
    rise_mask = (t >= 5.0) & (t < 7.0)
    if np.any(rise_mask):
        tt = t[rise_mask] - 5.0
        u = tt / 2.0
        audio[rise_mask] += 0.04 * np.sin(2*np.pi*(200 + 600*u)*tt) * u
    rel_mask = (t >= 9.0) & (t < 11.5)
    if np.any(rel_mask):
        tt = t[rel_mask] - 9.0
        audio[rel_mask] += 0.03 * np.sin(2*np.pi*330*tt) * np.exp(-tt*1.5)
    dip = (t >= 12.75) & (t < 13.0)
    audio[dip] *= 0.1
    k = np.array([0.08, 0.14, 0.22, 0.28, 0.22, 0.14, 0.08])
    audio = np.convolve(audio, k, mode="same")
    audio = np.tanh(audio * 1.3) * 0.82
    audio = np.clip(audio, -0.98, 0.98)
    with wave.open(AUDIO_FILE, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        pcm = (audio * 32767).astype(np.int16)
        wf.writeframes(struct.pack(f"<{len(pcm)}h", *pcm))
    print(f"Audio: {AUDIO_FILE}")


# -- MAIN ------------------------------------------------------------------

def main():
    if not os.path.exists(FFMPEG):
        sys.exit(f"Missing ffmpeg: {FFMPEG}")
    print(f"Rendering {TOTAL_FRAMES} frames @ {W}x{H}...")
    if os.path.exists(WORK_DIR):
        shutil.rmtree(WORK_DIR)
    os.makedirs(FRAMES_DIR, exist_ok=True)
    for fn in range(TOTAL_FRAMES):
        img = render_frame(fn)
        img.save(os.path.join(FRAMES_DIR, f"frame_{fn:05d}.png"))
        if fn % 30 == 0:
            print(f"  {fn}/{TOTAL_FRAMES} ({fn/FPS:.1f}s)")
    print("Audio...")
    generate_audio()
    print("Encoding...")
    cmd = [
        FFMPEG, "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(FRAMES_DIR, "frame_%05d.png"),
        "-i", AUDIO_FILE,
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart",
        TEMP_OUTPUT,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"ffmpeg error:\n{r.stderr}")
    shutil.copy2(TEMP_OUTPUT, OUTPUT_FILE)
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    mb = os.path.getsize(OUTPUT_FILE) / (1024*1024)
    print(f"Done: {OUTPUT_FILE} ({mb:.1f} MB)")


if __name__ == "__main__":
    main()
