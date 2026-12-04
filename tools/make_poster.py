#!/usr/bin/env python3
"""Draw the 1024x1024 world-news poster for 3 December 2026.

Pillow only, no network, no randomness, no timestamps: the same bytes on
every run. Writes entry.png next to the repository root.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = "#0A0F1A"
PANEL = "#131B2B"
PANEL_OUTLINE = "#263240"
INK = "#F0F4FA"
DIM = "#98A7BB"
AMBER = "#F59E0B"
CYAN = "#38BDF8"
RULE = "#2E3B52"
GHOST = "#1E293D"
FOOT = "#707E94"

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
REGULAR = os.path.join(FONT_DIR, "DejaVuSans.ttf")

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


TILES = [
    ("UKRAINE", AMBER, "Kyiv pounded: 24 killed, German embassy hit"),
    ("MIDDLE EAST", AMBER, "Hormuz fighting; missile debris hits Riyadh"),
    ("GAZA", AMBER, "Storm floods 20,000 tents; 500-troop force readied"),
    ("UNITED STATES", CYAN, "Nvidia's Huang grilled by the Senate"),
    ("SOUTH ASIA", CYAN, "India passes constituency redraw bill"),
    ("AFRICA", CYAN, "224 migrants drown off Mauritania"),
    ("EAST ASIA", CYAN, "Xi hosts Kim Jong Un in Beijing"),
    ("CLIMATE", AMBER, "World passes 2°C warming in November"),
    ("PACIFIC", CYAN, "Bougainville independence bid rejected"),
]

TILE_W, TILE_H = 308, 212
GRID_X, GRID_Y = 44, 292
GAP = 14
TEXT_MAX_W = TILE_W - 34


def wrap(text, fnt, max_w):
    """Greedy word wrap; returns None when a single word cannot fit."""
    lines = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if fnt.getlength(trial) <= max_w:
            current = trial
            continue
        if not current:
            return None
        lines.append(current)
        current = word
        if fnt.getlength(current) > max_w:
            return None
    if current:
        lines.append(current)
    return lines


def fit_headline(text):
    """Largest bold size from 27 down to 18 that fits in 3 lines."""
    for size in range(27, 17, -1):
        fnt = font(BOLD, size)
        lines = wrap(text, fnt, TEXT_MAX_W)
        if lines is not None and len(lines) <= 3:
            return size, fnt, lines
    return 18, font(BOLD, 18), wrap(text, font(BOLD, 18), TEXT_MAX_W) or [text]


def draw_tile(draw, x, y, index, region, accent, headline):
    draw.rounded_rectangle(
        (x, y, x + TILE_W, y + TILE_H),
        radius=13,
        fill=PANEL,
        outline=PANEL_OUTLINE,
        width=1,
    )

    # Accent tick and region label.
    draw.rounded_rectangle(
        (x + 16, y + 18, x + 48, y + 22), radius=2, fill=accent
    )
    draw.text((x + 16, y + 30), region, font=font(BOLD, 12), fill=accent)

    # Headline, shrunk to fit, vertically centred in the remaining space.
    size, fnt, lines = fit_headline(headline)
    step = round(size * 1.35) + 7
    top, bottom = y + 52, y + TILE_H - 20
    block_h = (len(lines) - 1) * step + size
    ty = top + (bottom - top - block_h) // 2
    for line in lines:
        draw.text((x + 16, ty), line, font=fnt, fill=INK)
        ty += step

    # Faint index number, bottom-right.
    draw.text(
        (x + TILE_W - 16, y + TILE_H - 16),
        "%02d" % index,
        font=font(BOLD, 40),
        fill=GHOST,
        anchor="rd",
    )


def build():
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)

    # Amber bar across the very top.
    draw.rectangle((0, 0, W, 8), fill=AMBER)

    # Header.
    draw.text((44, 44), "W O R L D   N E W S", font=font(BOLD, 19), fill=AMBER)
    draw.text((40, 72), "3 DECEMBER", font=font(BOLD, 72), fill=INK)
    draw.text((40, 146), "2026", font=font(BOLD, 72), fill=CYAN)
    draw.text(
        (46, 230),
        "Thursday  ·  the day in nine stories",
        font=font(REGULAR, 21),
        fill=DIM,
    )

    # Stat pairs, right-aligned.
    for value, label, colour, right in (
        ("9", "STORIES", AMBER, 872),
        ("5", "CONTINENTS", CYAN, 980),
    ):
        draw.text((right, 120), value, font=font(BOLD, 40), fill=colour, anchor="rt")
        draw.text(
            (right, 172), label, font=font(BOLD, 12), fill=DIM, anchor="rt"
        )

    # Header rule.
    draw.rectangle((44, 268, 980, 270), fill=RULE)

    # 3x3 grid.
    for i, (region, accent, headline) in enumerate(TILES):
        col, row = i % 3, i // 3
        draw_tile(
            draw,
            GRID_X + col * (TILE_W + GAP),
            GRID_Y + row * (TILE_H + GAP),
            i + 1,
            region,
            accent,
            headline,
        )

    # Footer.
    draw.text(
        (44, 968),
        "3 December 2026  ·  the day's reporting across every region",
        font=font(REGULAR, 15),
        fill=FOOT,
    )
    draw.text(
        (980, 968),
        "3 DEC 2026",
        font=font(BOLD, 15),
        fill=FOOT,
        anchor="rt",
    )

    return image


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    build().save(os.path.join(root, "entry.png"), format="PNG", optimize=True)


if __name__ == "__main__":
    main()
