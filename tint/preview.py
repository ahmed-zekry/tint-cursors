"""Draw preview.png, the picture at the top of the README."""
from itertools import count
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).parent))
import palette  # noqa: E402
import shapes  # noqa: E402

WIDTH, MARGIN = 1600, 72
FONT = "font-family=\"Noto Sans, Liberation Sans, sans-serif\""
SHOWN = ("tokyo-night", "catppuccin", "gruvbox", "nord", "rose-pine", "catppuccin-latte")
FAMILIES = (("", "Tint", "A crescent on a curved back"), ("Arc", "Tint Arc", "A notch and a facet"),
            ("Tail", "Tint Tail", "The classic arrow"))
UID = count()


def place(shape, colors, x, y, size):
    return f'<g transform="translate({x} {y}) scale({size / 24})">{shapes.draw(shape, colors, f"u{next(UID)}")}</g>'


def text(x, y, size, fill, content, weight=400, anchor="start"):
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{content}</text>'


def preview(palettes):
    out, y = [], 250
    left, gap = 330, 18
    card_w, card_h = (WIDTH - MARGIN - left - gap * (len(SHOWN) - 1)) / len(SHOWN), 150
    out.append(text(MARGIN, 128, 84, "#f4f5f9", "Tint", 700))
    out.append(text(MARGIN, 176, 25, "#9da2b4", "Cursor themes in the colours of your desktop theme"))
    out.append(text(WIDTH - MARGIN, 176, 19, "#757a8c", "3 families · 24 colourways · 42 shapes · Xcursor and Hyprcursor", anchor="end"))
    for column, key in enumerate(SHOWN):
        out.append(text(left + column * (card_w + gap) + card_w / 2, y - 16, 15, "#757a8c", palettes[key]["name"], anchor="middle"))
    for style, name, note in FAMILIES:
        out.append(text(MARGIN, y + card_h / 2 - 2, 30, "#eceef4", name, 600))
        out.append(text(MARGIN, y + card_h / 2 + 26, 16, "#8a8fa1", note))
        table = shapes.STYLES[style]
        for column, key in enumerate(SHOWN):
            c = palette.colors(palettes[key])
            x = left + column * (card_w + gap)
            out.append(f'<rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="22" fill="{c["surface"]}" stroke="#ffffff" stroke-opacity=".07"/>')
            size, pitch = 58, (card_w - 30) / 3
            for index, shape in enumerate(("pointer", "link", "text")):
                out.append(place(table[shape], c, x + 15 + index * pitch + (pitch - size) / 2, y + (card_h - size) / 2, size))
        y += card_h + gap
    y += 44
    out.append(text(MARGIN, y, 17, "#8a8fa1", "One colourway for every default Omarchy theme"))
    chip = (WIDTH - MARGIN * 2 - 10 * (len(palettes) - 1)) / len(palettes)
    for index, entry in enumerate(palettes.values()):
        c = palette.colors(entry)
        x = MARGIN + index * (chip + 10)
        out.append(f'<rect x="{x}" y="{y + 18}" width="{chip}" height="{chip}" rx="13" fill="{c["surface"]}" stroke="#ffffff" stroke-opacity=".09"/>')
        out.append(place(shapes.SHAPES["pointer"], c, x + (chip - 30) / 2, y + 18 + (chip - 30) / 2, 30))
    y += 18 + chip + 54
    out.append(text(MARGIN, y, 17, "#8a8fa1", "Every shape a desktop asks for"))
    c = palette.colors(palettes["tokyo-night"])
    names = list(shapes.SHAPES)
    rows, per_row = 2, len(names) // 2
    pitch = (WIDTH - MARGIN * 2 - 40) / per_row
    out.append(f'<rect x="{MARGIN}" y="{y + 18}" width="{WIDTH - MARGIN * 2}" height="{rows * 62 + 24}" rx="22" fill="{c["surface"]}" stroke="#ffffff" stroke-opacity=".07"/>')
    for index, name in enumerate(names):
        out.append(place(shapes.SHAPES[name], c, MARGIN + 20 + (index % per_row) * pitch + (pitch - 40) / 2,
                         y + 18 + 23 + (index // per_row) * 62, 40))
    height = y + 18 + rows * 62 + 24 + MARGIN
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}">'
            f'<rect width="{WIDTH}" height="{height}" fill="#0e0f13"/>{"".join(out)}</svg>')


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "preview.png")
    subprocess.run(["rsvg-convert", "--zoom", "1.5", "--output", str(target)], input=preview(palette.load()).encode(), check=True)
    print(target)
