#!/usr/bin/env python3
"""Draw the deterministic 1024x1024 world-news poster as entry.png."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---- palette ---------------------------------------------------------------
BG = "#0A0F1A"
PANEL = "#131B2B"
PANEL_EDGE = "#263240"
INK = "#F0F4FA"
DIM = "#98A7BB"
AMBER = "#F59E0B"
CYAN = "#38BDF8"

# ---- canvas / grid --------------------------------------------------------
W = H = 1024
MARGIN = 44
GAP = 14
TILE_W = 308
TILE_H = 212
GRID_TOP = 292
RIGHT_EDGE = 980

# ---- fonts ----------------------------------------------------------------
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"
REGULAR = FONT_DIR / "DejaVuSans.ttf"
_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    key = (str(path), size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(str(path), size)
    return _cache[key]


STORY_FONT_SIZE = 12

TILES = [
    ("UKRAINE", AMBER, "Kyiv pounded: 24 killed, German embassy hit"),
    ("MIDDLE EAST", AMBER, "Hormuz fighting; missile debris hits Riyadh"),
    ("GAZA", AMBER, "Storm floods 20,000 tents; 500-troop force readied"),
    ("UNITED STATES", CYAN, "Nvidia's Huang grilled by the Senate"),
    ("SOUTH ASIA", CYAN, "India passes constituency redraw bill"),
    ("AFRICA", CYAN, "224 migrants drown off Mauritania"),
    ("EAST ASIA", CYAN, "Xi hosts Kim Jong Un in Beijing"),
    ("CLIMATE", AMBER, "World passes 2\u00b0C warming in November"),
    ("PACIFIC", CYAN, "Bougainville independence bid rejected"),
]


def wrap(text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    """Greedy word wrap measured in pixels."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if not current or fnt.getlength(trial) <= max_w:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def line_height(fnt: ImageFont.FreeTypeFont, spacing: int) -> int:
    ascent, descent = fnt.getmetrics()
    return ascent + descent + spacing


def fit_headline(text: str, max_w: int) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    """Largest bold size in 27..18 whose wrapped text is at most 3 lines."""
    for size in range(27, 17, -1):
        fnt = font(BOLD, size)
        lines = wrap(text, fnt, max_w)
        if len(lines) <= 3:
            return fnt, lines
    fnt = font(BOLD, 18)
    return fnt, wrap(text, fnt, max_w)[:3]


def draw_header(d: ImageDraw.ImageDraw) -> None:
    d.rectangle([0, 0, W, 8], fill=AMBER)

    d.text((44, 44), "W O R L D   N E W S", font=font(BOLD, 19), fill=AMBER, anchor="la")
    d.text((40, 72), "3 DECEMBER", font=font(BOLD, 72), fill=INK, anchor="la")
    d.text((40, 146), "2026", font=font(BOLD, 72), fill=CYAN, anchor="la")
    d.text(
        (46, 230),
        "Thursday  \u00b7  the day in nine stories",
        font=font(REGULAR, 21),
        fill=DIM,
        anchor="la",
    )

    # Two right-aligned stat pairs: numeral over label.
    num_font = font(BOLD, 40)
    label_font = font(BOLD, 12)
    stats = [("9", "STORIES", AMBER), ("5", "CONTINENTS", CYAN)]
    widths = [
        max(num_font.getlength(n), label_font.getlength(lbl)) for n, lbl, _ in stats
    ]
    right = RIGHT_EDGE
    for (num, label, colour), w in zip(reversed(stats), reversed(widths)):
        d.text((right, 134), num, font=num_font, fill=colour, anchor="rt")
        d.text((right, 184), label, font=label_font, fill=DIM, anchor="rt")
        right -= w + 44

    d.line([(44, 268), (RIGHT_EDGE, 268)], fill="#2E3B52", width=2)


def draw_tile(d: ImageDraw.ImageDraw, x: int, y: int, colour: str,
              region: str, headline: str, index: int) -> None:
    d.rounded_rectangle(
        [x, y, x + TILE_W, y + TILE_H], radius=13, fill=PANEL, outline=PANEL_EDGE, width=1
    )
    d.rounded_rectangle([x + 16, y + 18, x + 16 + 32, y + 18 + 4], radius=2, fill=colour)
    d.text((x + 16, y + 30), region, font=font(BOLD, STORY_FONT_SIZE), fill=colour, anchor="la")

    # Faint watermark index, drawn first so the headline stays legible on top.
    d.text(
        (x + TILE_W - 16, y + TILE_H - 16),
        f"{index:02d}",
        font=font(BOLD, 40),
        fill="#1E293D",
        anchor="rd",
    )

    fnt, lines = fit_headline(headline, TILE_W - 34)
    lh = line_height(fnt, 7)
    block = len(lines) * lh - 7
    area_top, area_bottom = y + 50, y + TILE_H
    top = area_top + (area_bottom - area_top - block) // 2
    for i, line in enumerate(lines):
        d.text((x + 16, top + i * lh), line, font=fnt, fill=INK, anchor="la")


def draw_footer(d: ImageDraw.ImageDraw) -> None:
    foot_font = font(REGULAR, 15)
    d.text(
        (44, 968),
        "3 December 2026  \u00b7  the day's reporting across every region",
        font=foot_font,
        fill="#707E94",
        anchor="la",
    )
    d.text(
        (RIGHT_EDGE, 968),
        "3 DEC 2026",
        font=font(BOLD, 15),
        fill="#707E94",
        anchor="ra",
    )


def main() -> None:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    draw_header(d)

    for i, (region, colour, headline) in enumerate(TILES):
        col, row = i % 3, i // 3
        x = MARGIN + col * (TILE_W + GAP)
        y = GRID_TOP + row * (TILE_H + GAP)
        draw_tile(d, x, y, colour, region, headline, i + 1)

    draw_footer(d)

    out = Path(__file__).resolve().parent.parent / "entry.png"
    img.save(out, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
