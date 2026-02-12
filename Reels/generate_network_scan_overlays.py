#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
SAFE_W = 920

FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Arial.ttf"


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> str:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        probe = " ".join(current + [word])
        l, _, r, _ = draw.textbbox((0, 0), probe, font=font)
        if r - l <= max_w or not current:
            current.append(word)
        else:
            lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))
    return "\n".join(lines)


def centered_text_overlay(
    out_path: Path,
    text: str,
    y: int,
    size: int,
    *,
    color: tuple[int, int, int, int] = (255, 255, 255, 255),
    bold: bool = True,
    max_w: int = SAFE_W,
) -> None:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = load_font(FONT_BOLD if bold else FONT_REG, size)
    wrapped = wrap_text(draw, text, font, max_w=max_w)
    l, t, r, b = draw.multiline_textbbox((0, 0), wrapped, font=font, align="center", spacing=10)
    text_w = r - l
    draw.multiline_text(
        ((W - text_w) // 2, y),
        wrapped,
        font=font,
        fill=color,
        align="center",
        spacing=10,
        stroke_width=2,
        stroke_fill=(0, 0, 0, 180),
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def positioned_text_overlay(
    out_path: Path,
    text: str,
    x: int,
    y: int,
    size: int,
    *,
    color: tuple[int, int, int, int] = (255, 255, 255, 255),
    bold: bool = True,
) -> None:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = load_font(FONT_BOLD if bold else FONT_REG, size)
    draw.text(
        (x, y),
        text,
        font=font,
        fill=color,
        stroke_width=2,
        stroke_fill=(0, 0, 0, 180),
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def generate(base: Path) -> Iterable[Path]:
    out: list[Path] = []

    def c(name: str, text: str, y: int, size: int, **kwargs) -> None:
        path = base / name
        centered_text_overlay(path, text, y, size, **kwargs)
        out.append(path)

    def p(name: str, text: str, x: int, y: int, size: int, **kwargs) -> None:
        path = base / name
        positioned_text_overlay(path, text, x, y, size, **kwargs)
        out.append(path)

    c("01_hook.png", "Your Wi-Fi is lying to you.", 860, 108)
    c("02_miss_this.png", "Most businesses miss THIS...", 860, 102)
    c("03_question_devices.png", "How many devices are on your network right now?", 700, 72, max_w=980)
    c("04_which_one.png", "And which one shouldn't be?", 820, 94)
    c("05_admin_access.png", "Who actually has admin access?", 840, 86, max_w=980)
    c("06_fail_question.png", "80% fail the first question.", 820, 108)
    c("07_find_15_min.png", "We find it in 15 minutes.", 860, 96)
    c("08_cta_title.png", "CS Group Network Scan", 780, 104)
    c("09_cta_comment.png", 'Comment "SCAN"', 965, 116)
    c("10_warning_triangle.png", "▲", 1060, 180, color=(255, 43, 43, 255), max_w=1080)

    p("11_phone_label.png", "PHONE", 122, 1151, 34, bold=False)
    p("12_laptop_label.png", "LAPTOP", 323, 1153, 31, bold=False)
    p("13_printer_label.png", "PRINTER", 524, 1153, 30, bold=False)
    p("14_camera_label.png", "CAMERA", 729, 1153, 31, bold=False)
    p("15_unknown_white.png", "?", 974, 1112, 104)
    p("16_unknown_red.png", "?", 973, 1106, 112, color=(255, 77, 77, 255))
    p("17_key_label.png", "KEY", 496, 1132, 58)
    p("18_bubble_dots.png", "...", 848, 1156, 58)

    return out


def main() -> None:
    out_dir = Path("overlay_text_network_scan")
    files = list(generate(out_dir))
    print(f"Generated {len(files)} overlays in {out_dir}")


if __name__ == "__main__":
    main()
