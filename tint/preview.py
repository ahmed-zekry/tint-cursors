"""Draw the pictures the README shows, into preview/."""
from itertools import count
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).parent))
import palette  # noqa: E402
import shapes  # noqa: E402

WIDTH, EDGE, GAP, PAGE = 1200, 12, 8, "#0b0c0f"
MONO = 'font-family="JetBrainsMono Nerd Font, JetBrains Mono, monospace"'
SANS = 'font-family="Noto Sans, Liberation Sans, sans-serif"'
FAMILIES = (
    ("", "Tint", "tokyo-night", ("A tailless arrow with a curved back.", "A crescent of the second colour follows the curve.")),
    ("Arc", "Tint Arc", "gruvbox", ("A tailless arrow with a notch in its back.", "The facet below the notch takes the second colour.")),
    ("Tail", "Tint Tail", "rose-pine", ("The classic arrow with a tail.", "The whole tail takes the second colour.")),
)
FEATURED = ("tokyo-night", "catppuccin", "gruvbox", "nord", "everforest", "kanagawa", "catppuccin-latte", "rose-pine")
UID = count()


def place(shape, colors, x, y, size):
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({size / 24})">{shapes.draw(shape, colors, f"u{next(UID)}")}</g>'


def label(x, y, size, fill, content, font=MONO, weight=400, anchor="start", opacity=1):
    return (f'<text x="{x:.2f}" y="{y:.2f}" {font} font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'fill-opacity="{opacity}" text-anchor="{anchor}">{content}</text>')


def page(height, content):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}">'
            f'<rect width="{WIDTH}" height="{height}" fill="{PAGE}"/>{"".join(content)}</svg>')


def hero(palettes):
    """The three families, each large on one colourway."""
    out = [label(EDGE + 2, 60, 50, "#f4f5f9", "Tint", SANS, 700),
           label(EDGE + 128, 44, 13, "#a3a8b9", "Cursor themes in the colours of your desktop theme."),
           label(EDGE + 128, 63, 11, "#6f7486", "Three families · 24 colourways · 42 shapes · Xcursor and Hyprcursor"),
           label(WIDTH - EDGE - 2, 63, 11, "#6f7486", "Any Linux desktop", anchor="end")]
    width, top, height = (WIDTH - EDGE * 2 - GAP * 2) / 3, 86, 404
    for index, (style, name, key, notes) in enumerate(FAMILIES):
        c, table, x = palette.colors(palettes[key]), shapes.STYLES[style], EDGE + index * (width + GAP)
        out.append(f'<rect x="{x:.2f}" y="{top}" width="{width:.2f}" height="{height}" fill="{c["surface"]}"/>')
        out.append(label(x + 22, top + 32, 15, c["text"], name, weight=700))
        out.append(label(x + width - 22, top + 32, 10, c["text"], palettes[key]["name"], anchor="end", opacity=.6))
        out.append(place(table["pointer"], c, x + 22, top + 60, 150))
        out.append(place(table["link"], c, x + 190, top + 56, 88))
        out.append(place(table["text"], c, x + 278, top + 56, 88))
        out.append(place(table["grab"], c, x + 194, top + 156, 76))
        out.append(place(table["progress"], c, x + 286, top + 160, 72))
        row = ("copy", "help", "zoom-in", "crosshair", "move", "resize-ew", "resize-se", "not-allowed", "pencil")
        for column, shape in enumerate(row):
            out.append(place(table[shape], c, x + 22 + column * (width - 44 - 30) / (len(row) - 1), top + 262, 30))
        out.append(f'<rect x="{x + 22:.2f}" y="{top + 316}" width="{width - 44:.2f}" height="1" fill="{c["text"]}" fill-opacity=".16"/>')
        for line, note in enumerate(notes):
            out.append(label(x + 22, top + 346 + line * 20, 11.5, c["text"], note, opacity=.85))
    return page(top + height + EDGE, out)


def tile(entry, table, x, y, width):
    """One colourway: large, at three real sizes, and on white, grey and black."""
    c = palette.colors(entry)
    out = [f'<rect x="{x:.2f}" y="{y}" width="{width:.2f}" height="188" fill="{c["surface"]}"/>',
           label(x + 12, y + 21, 11, c["text"], entry["name"])]
    for index, shape in enumerate(("pointer", "link", "text", "grab")):
        out.append(place(table[shape], c, x + 12 + index * (width - 24 - 52) / 3, y + 32, 52))
    cursor = x + 12
    for size in (16, 24, 36):
        for shape in ("pointer", "link", "text"):
            out.append(place(table[shape], c, cursor, y + 134 - size, size))
            cursor += size + 3
        cursor += 9
    strip = (width - 24 - 8) / 3
    for index, surface in enumerate(("#ffffff", "#808080", "#000000")):
        sx = x + 12 + index * (strip + 4)
        out.append(f'<rect x="{sx:.2f}" y="{y + 142}" width="{strip:.2f}" height="26" fill="{surface}"/>')
        for k, shape in enumerate(("pointer", "link", "text")):
            out.append(place(table[shape], c, sx + 9 + k * (strip - 18 - 18) / 2, y + 146, 18))
    out.append(label(x + 12, y + 181, 8, c["text"], f'{c["surface"]} {c["text"]} {c["tint"]}', opacity=.55))
    return "".join(out)


def grid(entries, table, columns=4):
    width = (WIDTH - EDGE * 2 - GAP * (columns - 1)) / columns
    rows = -(-len(entries) // columns)
    out = [tile(entry, table, EDGE + (index % columns) * (width + GAP), EDGE + (index // columns) * (188 + GAP), width)
           for index, entry in enumerate(entries)]
    return page(EDGE * 2 + rows * 188 + (rows - 1) * GAP, out)


def every_shape(entry, table, columns=14):
    """All the shapes of one theme, with the names the build gives them."""
    c = palette.colors(entry)
    names = list(table)
    rows, cell = -(-len(names) // columns), (WIDTH - EDGE * 2 - 28) / columns
    height = rows * 86 + 22
    out = [f'<rect x="{EDGE}" y="{EDGE}" width="{WIDTH - EDGE * 2}" height="{height}" fill="{c["surface"]}"/>']
    for index, name in enumerate(names):
        x, y = EDGE + 14 + (index % columns) * cell, EDGE + 18 + (index // columns) * 86
        out.append(place(table[name], c, x + (cell - 42) / 2, y, 42))
        out.append(label(x + cell / 2, y + 62, 8, c["text"], name, anchor="middle", opacity=.7))
    return page(height + EDGE * 2, out)


def write(target, svg):
    subprocess.run(["rsvg-convert", "--zoom", "2", "--output", str(target)], input=svg.encode(), check=True)
    print(target)


if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "preview")
    folder.mkdir(parents=True, exist_ok=True)
    palettes = palette.load()
    write(folder / "hero.png", hero(palettes))
    write(folder / "shapes.png", every_shape(palettes["tokyo-night"], shapes.SHAPES))
    for style, name, _, _ in FAMILIES:
        slug = name.lower().replace(" ", "-")
        write(folder / f"{slug}.png", grid([palettes[key] for key in FEATURED], shapes.STYLES[style]))
        write(folder / f"{slug}-all.png", grid(list(palettes.values()), shapes.STYLES[style]))
