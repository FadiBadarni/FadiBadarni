"""Draws the README header: a number written with exactly that many dots, one for every
exam answer sheet the software has read. As a line passes over the field, the dots that
form the digits turn gold.

To update the number, change SHEETS and run `python sheets/draw.py`.
Needs Pillow and fontTools.
"""

import random
from collections import defaultdict
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFont

SHEETS = 21886  # processed from 3 September to 7 December 2026

# 281 columns of 3 px fit a README column at natural size. Any scaling bands the dots.
COLS, PITCH = 281, 3
ROWS = -(-SHEETS // COLS)
WIDTH, FIELD_H = COLS * PITCH, ROWS * PITCH
LEFT = 14  # columns left of the digits and the label
DIGIT_EM, DIGIT_BASE, DIGIT_TRACKING = 80, 62, -1.1  # in dots

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "ledger" / "fonts" / "SchibstedGrotesk.ttf"

THEMES = {
    "dark": dict(gold=["#b57d22", "#dba03a", "#f6c25a", "#ffdf98"], field=["#45443f", "#58554d", "#6f6a5e"], bar="#ffe9bd", ink="#ece6dc"),
    "light": dict(gold=["#5c3800", "#774a03", "#915e0b", "#aa7318"], field=["#cdc5b6", "#bab09e", "#a59a86"], bar="#8a5606", ink="#1f1d1a"),
}
# On a phone the picture shrinks to about a third, so the label is set larger, on two lines.
LABELS = {
    "": (29, ["exam sheets read by software I built. One dot for each."]),
    "phone-": (50, ["exam sheets read by software", "I built. One dot for each."]),
}


def digit_coverage():
    """How much of each dot's cell the digits cover, from 0 to 1."""
    k = 12  # samples per dot, each way
    font = ImageFont.truetype(str(FONT), DIGIT_EM * k)
    font.set_variation_by_axes([800])
    image = Image.new("L", (COLS * k, ROWS * k), 0)
    draw = ImageDraw.Draw(image)
    x = LEFT * k
    for ch in f"{SHEETS:,}":
        draw.text((x, DIGIT_BASE * k), ch, font=font, fill=255, anchor="ls")
        x += font.getlength(ch) + DIGIT_TRACKING * k
    end = x / k - DIGIT_TRACKING
    assert end <= COLS - 1, f"the digits end at column {end:.1f} of {COLS}: lower DIGIT_EM"
    cells = image.resize((COLS, ROWS), Image.BOX)
    return [[cells.getpixel((c, r)) / 255 for c in range(COLS)] for r in range(ROWS)]


def outline(text, size, x, y):
    """The text as path data, so the picture needs no font. Also returns where it ends."""
    font = instantiateVariableFont(TTFont(FONT), {"wght": 500})
    glyphs, cmap, k = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    path = []
    for ch in text:
        glyph = glyphs[cmap[ord(ch)]]
        pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        glyph.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        path.append(pen.getCommands())
        x += glyph.width * k
    return "".join(path), x


def group_dots(theme, coverage):
    """Every sheet's dot, grouped by the look and the start time it shares with others."""
    rnd = random.Random(7)
    groups = defaultdict(list)
    for i in range(SHEETS):
        r, c = divmod(i, COLS)
        # Light falls from the upper left. The noise keeps neighbours from looking printed.
        light = 1 - 0.62 * (0.7 * c / COLS + 0.75 * r / ROWS) + rnd.uniform(-0.2, 0.2)
        covered = coverage[r][c]
        if covered > 0.12:
            tone = theme["gold"][min(3, max(0, int(light * 4)))]
            # Smaller dots where a digit only grazes the cell give the edge its curve.
            size = [0.54, 0.68, 0.82, 0.93][min(3, int(covered * 4))] * PITCH
            delay = round((0.25 + 2.1 * c / COLS + rnd.uniform(0, 0.28)) * 12) / 12
            groups["s", tone, round(size, 2), delay].append((c, r))
        else:
            tone = theme["field"][min(2, max(0, int(light * 3)))]
            groups["f", tone, round(0.42 * PITCH, 2), 0].append((c, r))
    return sorted(groups.items(), key=lambda g: (g[0][0], g[0][3]))


def dots_path(dots):
    """Zero-length strokes; round caps make each one a dot."""
    path, previous = [], None
    for c, r in sorted(dots, key=lambda p: (p[1], p[0])):
        x, y = c * PITCH + PITCH / 2, r * PITCH + PITCH / 2
        same_row = previous is not None and previous[1] == y
        path.append(f"m{x - previous[0]:g} 0h0" if same_row else f"M{x:g} {y:g}h0")
        previous = (x, y)
    return "".join(path)


def draw(theme, coverage, label_size, label_lines):
    parts = []
    for (kind, tone, size, delay), dots in group_dots(theme, coverage):
        timing = f' class="s" style="animation-delay:{delay:.2f}s"' if kind == "s" else ""
        parts.append(f'<path{timing} d="{dots_path(dots)}" stroke="{tone}" stroke-width="{size:g}"/>')
    assert "".join(parts).count("h0") == SHEETS
    parts.append(f'<path class="b" d="M0 0V{FIELD_H}" stroke="{theme["bar"]}" stroke-width="1.25"/>')

    label = ""
    for n, words in enumerate(label_lines):
        path, end = outline(words, label_size, LEFT * PITCH, FIELD_H + label_size * (1.55 + 1.22 * n))
        assert end <= WIDTH, f"the label ends at {end:.0f} of {WIDTH}"
        label += path
    parts.append(f'<path style="fill:{theme["ink"]}" d="{label}"/>')

    height = round(FIELD_H + label_size * (1.55 + 1.22 * (len(label_lines) - 1) + 0.45))
    css = (
        "path{fill:none;stroke-linecap:round}.s{animation:on .3s ease-out backwards}"
        f"@keyframes on{{from{{stroke:{theme['field'][1]};stroke-width:{0.42 * PITCH:g}}}}}"
        ".b{opacity:0;animation:go 2.25s linear .2s}@keyframes go{0%{opacity:0;transform:none}"
        f"5%,94%{{opacity:.85}}100%{{opacity:0;transform:translateX({WIDTH}px)}}}}"
        "@media(prefers-reduced-motion:reduce){.s,.b{animation:none}}"
    )
    title = f"{SHEETS:,} exam sheets read by software Fadi Badarni built, drawn with one dot for each sheet."
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" '
        f'role="img" aria-label="{title}"><style>{css}</style>{"".join(parts)}</svg>\n'
    )


if __name__ == "__main__":
    coverage = digit_coverage()
    for prefix, (label_size, label_lines) in LABELS.items():
        for name, theme in THEMES.items():
            svg = draw(theme, coverage, label_size, label_lines)
            path = ROOT / "assets" / f"sheets-{prefix}{name}.svg"
            path.write_text(svg, encoding="utf-8", newline="\n")
            print(f"{path.name}: {svg.count('h0'):,} dots, {len(svg) // 1024} KB")
