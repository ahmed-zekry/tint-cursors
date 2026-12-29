"""Draw the review sheets: every shape in every colourway, and one colourway enlarged."""
from itertools import count
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).parent))
import palette  # noqa: E402
import shapes  # noqa: E402

COLUMNS, GAP, PAD, PER_ROW = 3, 10, 16, 14
NAMES = list(shapes.SHAPES)
KEY = NAMES[:12]
ROWS = -(-len(NAMES) // PER_ROW)
TILE_W, TILE_H = 24 + PER_ROW * 42, 34 + ROWS * 42 + ROWS * 30 + 44
UID = count()


def place(shape, colors, x, y, size, angle=0):
    fragment = shapes.draw(shape, colors, f"u{next(UID)}", angle=angle)
    return f'<g transform="translate({x} {y}) scale({size / 24})">{fragment}</g>'


def tile(entry, x, y, left, table):
    c = palette.colors(entry)
    note = "" if c["tint"] == entry["accent"] else " · accent adjusted"
    out = [f'<rect x="{x}" y="{y}" width="{TILE_W}" height="{TILE_H}" fill="{c["surface"]}"/>',
           f'<text x="{x + 12}" y="{y + 20}" fill="{c["text"]}" font-family="monospace" font-size="12">{entry["name"]}{note}'
           f'   {c["surface"]} {c["text"]} {c["tint"]}</text>']
    for index, name in enumerate(NAMES):
        shape = shapes.mirrored(table[name]) if left else table[name]
        column, row = index % PER_ROW, index // PER_ROW
        out.append(place(shape, c, x + 12 + column * 42, y + 32 + row * 42, 36))
        out.append(place(shape, c, x + 18 + column * 42, y + 36 + ROWS * 42 + row * 30, 24))
    top = y + 36 + ROWS * 72
    for k, surface in enumerate(("#ffffff", "#808080", "#000000")):
        width = (TILE_W - 24) // 3
        sx = x + 12 + k * width
        out.append(f'<rect x="{sx}" y="{top}" width="{width}" height="32" fill="{surface}"/>')
        for index, name in enumerate(KEY[:7]):
            out.append(place(table[name], c, sx + 5 + index * 27, top + 4, 24))
    return "".join(out)


def sheet(palettes, table, left=False):
    rows = -(-len(palettes) // COLUMNS)
    width = PAD * 2 + COLUMNS * TILE_W + (COLUMNS - 1) * GAP
    height = PAD * 2 + rows * TILE_H + (rows - 1) * GAP
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
           f'<rect width="{width}" height="{height}" fill="#0d0d10"/>']
    for index, entry in enumerate(palettes.values()):
        out.append(tile(entry, PAD + (index % COLUMNS) * (TILE_W + GAP), PAD + (index // COLUMNS) * (TILE_H + GAP), left, table))
    return "".join(out) + "</svg>"


def detail(entry, table, size=120, left=False, names=NAMES):
    """One colourway enlarged, with the grid frame and the hotspot marked."""
    c = palette.colors(entry)
    columns = 7
    rows = -(-len(names) // columns)
    cell = size + 24
    width, height = PAD * 2 + columns * cell, PAD * 2 + rows * (cell + 16)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
           f'<rect width="{width}" height="{height}" fill="{c["surface"]}"/>']
    for index, name in enumerate(names):
        shape = shapes.mirrored(table[name]) if left else table[name]
        x, y = PAD + (index % columns) * cell, PAD + (index // columns) * (cell + 16)
        hx, hy = (min(value, 23) for value in shape.hotspot)
        unit = size / 24
        out.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="none" stroke="{c["text"]}" stroke-opacity=".15"/>')
        out.append(place(shape, c, x, y, size))
        out.append(f'<circle cx="{x + (hx + .5) * unit}" cy="{y + (hy + .5) * unit}" r="3" fill="none" stroke="#ff4d4d" stroke-width="1.5"/>')
        out.append(f'<text x="{x}" y="{y + size + 14}" fill="{c["text"]}" font-family="monospace" font-size="11">{name}</text>')
    return "".join(out) + "</svg>"


def frames(entry, size=64):
    """The busy ring, frame by frame."""
    c = palette.colors(entry)
    width = PAD * 2 + shapes.FRAMES * (size + 8)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{PAD * 2 + 2 * (size + 8)}">',
           f'<rect width="100%" height="100%" fill="{c["surface"]}"/>']
    for row, name in enumerate(("wait", "progress")):
        for index in range(shapes.FRAMES):
            out.append(place(shapes.SHAPES[name], c, PAD + index * (size + 8), PAD + row * (size + 8), size, index * 360 / shapes.FRAMES))
    return "".join(out) + "</svg>"


def write(target, svg):
    subprocess.run(["rsvg-convert", "--output", str(target)], input=svg.encode(), check=True)
    print(target)


def families(palettes, keys=("tokyo-night", "catppuccin-latte", "gruvbox", "matte-black"), size=72):
    """The shapes that differ between the families, side by side."""
    names = ("pointer", "link", "text", "grab", "grabbing", "progress", "copy", "help")
    cell = size + 14
    width, row = PAD * 2 + 90 + len(names) * cell, cell + 8
    height = PAD * 2 + len(keys) * (len(shapes.STYLES) * row + 30)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
           f'<rect width="{width}" height="{height}" fill="#0d0d10"/>']
    y = PAD
    for key in keys:
        c = palette.colors(palettes[key])
        block = len(shapes.STYLES) * row + 22
        out.append(f'<rect x="{PAD}" y="{y}" width="{width - PAD * 2}" height="{block}" fill="{c["surface"]}"/>')
        out.append(f'<text x="{PAD + 10}" y="{y + 16}" fill="{c["text"]}" font-family="monospace" font-size="12">{palettes[key]["name"]}</text>')
        for index, (style, table) in enumerate(shapes.STYLES.items()):
            top = y + 24 + index * row
            out.append(f'<text x="{PAD + 10}" y="{top + size / 2}" fill="{c["text"]}" font-family="monospace" font-size="13">{style or "Crescent"}</text>')
            for column, name in enumerate(names):
                out.append(place(table[name], c, PAD + 90 + column * cell, top, size))
        y += block + 8
    return "".join(out) + "</svg>"


if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "review")
    folder.mkdir(parents=True, exist_ok=True)
    palettes = palette.load()
    write(folder / "families.png", families(palettes))
    for style, table in shapes.STYLES.items():
        tag = f"-{style.lower()}" if style else ""
        write(folder / f"sheet{tag}.png", sheet(palettes, table))
        write(folder / f"detail{tag}.png", detail(palettes["tokyo-night"], table))
    write(folder / "sheet-left.png", sheet(palettes, shapes.SHAPES, left=True))
    write(folder / "detail-light.png", detail(palettes["catppuccin-latte"], shapes.SHAPES))
    write(folder / "detail-left.png", detail(palettes["tokyo-night"], shapes.SHAPES, left=True))
    write(folder / "frames.png", frames(palettes["tokyo-night"]))
