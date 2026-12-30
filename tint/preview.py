"""Draw the pictures the README shows, into preview/.

The still pictures need only rsvg-convert. The moving ones also need Pillow. tint-in-action is an illustration
that is kept as a file and is not drawn here.
"""
from itertools import count
from pathlib import Path
import io
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).parent))
import build  # noqa: E402
import palette  # noqa: E402
import shapes  # noqa: E402
import snap  # noqa: E402

WIDTH, EDGE, GAP, PAGE = 1200, 12, 8, "#0b0c0f"
MONO = 'font-family="JetBrainsMono Nerd Font, JetBrains Mono, Geist Mono, monospace"'
SANS = 'font-family="Adwaita Sans, Inter, Noto Sans, Liberation Sans, sans-serif"'
FAMILIES = (
    ("", "Tint", "tokyo-night"),
    ("Arc", "Tint Arc", "gruvbox"),
    ("Tail", "Tint Tail", "rose-pine"),
)
# The colourways the hero steps through.
CYCLE = ("tokyo-night", "retro-82", "gruvbox", "rose-pine", "catppuccin")
HOLD, STEP, FADE = 1840, 40, 14          # milliseconds a colourway rests, per frame, and frames between two
UID = count()


def place(shape, colors, x, y, size, angle=0):
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({size / 24})">'
            f'{shapes.draw(shape, colors, f"u{next(UID)}", angle=angle)}</g>')


def label(x, y, size, fill, content, font=MONO, weight=400, anchor="start", opacity=1, spacing=0):
    return (f'<text x="{x:.2f}" y="{y:.2f}" {font} font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'fill-opacity="{opacity}" text-anchor="{anchor}" letter-spacing="{spacing}">{content}</text>')


def canvas(width, height, content, fill=PAGE):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
            f'<rect width="{width}" height="{height}" fill="{fill}"/>{"".join(content)}</svg>')


def page(height, content):
    return canvas(WIDTH, height, content)


def swatches(palettes, x, y, active, ring, radius=10, gap=40):
    """One dot for each colourway of the cycle, in its two colours, with a ring round the one on show."""
    out = []
    for index, key in enumerate(CYCLE):
        c, cx, uid = palette.colors(palettes[key]), x + index * gap, f"s{next(UID)}"
        out.append(f'<clipPath id="{uid}"><circle cx="{cx}" cy="{y}" r="{radius}"/></clipPath>'
                   f'<circle cx="{cx}" cy="{y}" r="{radius}" fill="{c["body"]}"/>'
                   f'<path d="M{cx - radius - 2} {y + 1}Q{cx} {y + 5} {cx + radius + 2} {y - 4}V{y + radius + 2}'
                   f'H{cx - radius - 2}Z" fill="{c["accent"]}" clip-path="url(#{uid})"/>')
        if index == active:
            out.append(f'<circle cx="{cx}" cy="{y}" r="{radius * 1.45:.1f}" fill="none" stroke="{ring}" '
                       f'stroke-width="2.4"/>')
    return "".join(out)


def hero_name(palettes, index, opacity=.9):
    """The colourway's name alone, on a clear ground, so that it can fade apart from the rest."""
    entry = palettes[CYCLE[index]]
    name = label(1524, 78, 25, palette.colors(entry)["accent"], entry["name"], anchor="end", opacity=opacity)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="680" viewBox="0 0 1600 680">{name}</svg>'


def hero(palettes, index=0, named=True):
    """The arrow, the hand and the text cursor of Tint, large and alone, in one colourway."""
    entry = palettes[CYCLE[index]]
    c, table = palette.colors(entry), shapes.STYLES[""]
    out = [label(76, 92, 66, c["accent"], "Tint", SANS, 700, spacing=-2),
           label(1524, 78, 25, c["accent"], entry["name"], anchor="end", opacity=.9 if named else 0),
           place(table["pointer"], c, 250, 146, 392),
           place(table["link"], c, 588, 146, 392),
           place(table["text"], c, 1010, 146, 392),
           label(78, 616, 21, c["accent"], "LINUX CURSORS", opacity=.8, spacing=5),
           swatches(palettes, 1362, 608, index, c["accent"])]
    return canvas(1600, 680, out, c["surface"])


def families(palettes):
    """The three families side by side, each on a colourway of its own."""
    width, height = (1600 - GAP * 2) / 3, 440
    row = ("copy", "help", "zoom-in", "crosshair", "move", "resize-ew", "not-allowed", "grabbing")
    out = []
    for index, (style, name, key) in enumerate(FAMILIES):
        c, table, x = palette.colors(palettes[key]), shapes.STYLES[style], index * (width + GAP)
        out.append(f'<rect x="{x:.2f}" width="{width:.2f}" height="{height}" fill="{c["surface"]}"/>')
        out.append(label(x + 36, 70, 40, c["accent"], name, SANS, 700, spacing=-1))
        out.append(label(x + width - 36, 66, 21, c["text"], palettes[key]["name"], anchor="end", opacity=.7))
        out.append(place(table["pointer"], c, x + 36, 112, 210))
        out.append(place(table["link"], c, x + 222, 122, 150))
        out.append(place(table["text"], c, x + 358, 122, 150))
        for column, shape in enumerate(row):
            out.append(place(table[shape], c, x + 36 + column * (width - 72 - 44) / (len(row) - 1), 356, 44))
    return canvas(1600, height, out)


def wall(palettes, columns=6):
    """Every colourway as one tile: the three cursors on the theme's own background."""
    entries = list(palettes.values())
    width, height = (1600 - GAP * (columns - 1)) / columns, 200
    out = []
    for index, entry in enumerate(entries):
        c, x, y = palette.colors(entry), (index % columns) * (width + GAP), (index // columns) * (height + GAP)
        out.append(f'<rect x="{x:.2f}" y="{y}" width="{width:.2f}" height="{height}" fill="{c["surface"]}"/>')
        for k, shape in enumerate(("pointer", "link", "text")):
            out.append(place(shapes.STYLES[""][shape], c, x + 26 + k * (width - 52 - 76) / 2, y + 30, 76))
        out.append(label(x + 26, y + height - 28, 20, c["text"], entry["name"], opacity=.9))
    rows = -(-len(entries) // columns)
    return canvas(1600, rows * height + (rows - 1) * GAP, out)


def busy(palettes, angle=0):
    """The two busy cursors, part of the way round."""
    width = (1200 - GAP * 2) / 3
    out = []
    for index, key in enumerate(("tokyo-night", "gruvbox", "catppuccin-latte")):
        c, x = palette.colors(palettes[key]), index * (width + GAP)
        out.append(f'<rect x="{x:.2f}" width="{width:.2f}" height="200" fill="{c["surface"]}"/>')
        out.append(place(shapes.STYLES[""]["wait"], c, x + width / 2 - 150, 40, 120, angle))
        out.append(place(shapes.STYLES[""]["progress"], c, x + width / 2 + 30, 40, 120, angle))
    return canvas(1200, 200, out)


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


def render(svg, zoom=1):
    """The SVG as a Pillow image."""
    from PIL import Image
    png = subprocess.run(["rsvg-convert", "--zoom", str(zoom)], input=svg.encode(), stdout=subprocess.PIPE, check=True)
    return Image.open(io.BytesIO(png.stdout)).convert("RGBA")


def write(target, svg, zoom=2):
    subprocess.run(["rsvg-convert", "--zoom", str(zoom), "--output", str(target)], input=svg.encode(), check=True)
    print(target)


def animate(target, frames, quality=86):
    """Save (image, milliseconds) pairs as a looping WebP, and the first of them as a PNG beside it."""
    images = [image.convert("RGB") for image, _ in frames]
    images[0].save(target.with_suffix(".png"), optimize=True)
    images[0].save(target, save_all=True, append_images=images[1:], duration=[time for _, time in frames],
                   loop=0, quality=quality, method=6)
    print(target, f"{target.stat().st_size // 1024} KB, {sum(time for _, time in frames) / 1000:g} s")


def ease(value):
    value = min(1, max(0, value))
    return value * value * (3 - 2 * value)


def hero_frames(palettes):
    """Each colourway at rest, then a slow fade into the next. The name fades out before the next fades in."""
    from PIL import Image
    stills = [render(hero(palettes, index, named=False)) for index in range(len(CYCLE))]
    frames = []
    for index, still in enumerate(stills):
        following = (index + 1) % len(stills)
        resting = still.copy()
        resting.alpha_composite(render(hero_name(palettes, index)))
        frames.append((resting, HOLD))
        for step in range(1, FADE + 1):
            through = step / (FADE + 1)
            frame = Image.blend(still, stills[following], ease(through))
            shown, strength = (index, 1 - 2 * through) if through < .5 else (following, 2 * through - 1)
            frame.alpha_composite(render(hero_name(palettes, shown, .9 * strength)))
            frames.append((frame, STEP))
    return frames


def busy_frames(palettes):
    return [(render(busy(palettes, step * 360 / shapes.FRAMES)), shapes.DELAY) for step in range(shapes.FRAMES)]


def sizes(palettes):
    """The cursors at the sizes people use, as the build draws them, on a dark and a light surface."""
    from PIL import Image
    table, names = shapes.STYLES[""], ("pointer", "link", "text", "crosshair", "wait")
    steps = (16, 24, 32, 48)      # 830 wide, the width of a README on GitHub, so that they show at their real size
    sheet = Image.new("RGBA", (830, 2 * 96 + GAP), PAGE)
    for row, key in enumerate(("tokyo-night", "catppuccin-latte")):
        c = palette.colors(palettes[key])
        band = Image.new("RGBA", (830, 96), c["surface"])
        x = 34
        for size in steps:
            for name in names:
                shape = snap.fitted(table[name], size) if name in build.FITTED.get(size, ()) else table[name]
                source = build.frames(shape, c, build.widening(size))[3 if shapes.animated(shape) else 0]
                raw = build.pixels(source, size)
                image = Image.frombytes("RGBA", (size, size), raw, "raw", "BGRa")
                band.alpha_composite(image, (x, 48 - size // 2))
                x += size + 6
            x += 18
        sheet.alpha_composite(band, (0, row * (96 + GAP)))
    return sheet


if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "preview")
    folder.mkdir(parents=True, exist_ok=True)
    palettes = palette.load()
    animate(folder / "hero.webp", hero_frames(palettes))
    write(folder / "families.png", families(palettes), 1)
    write(folder / "colourways.png", wall(palettes), 1)
    animate(folder / "busy.webp", busy_frames(palettes))
    sizes(palettes).convert("RGB").save(folder / "sizes.png", optimize=True)
    print(folder / "sizes.png")
    write(folder / "shapes.png", every_shape(palettes["tokyo-night"], shapes.SHAPES))
    for style, name, _ in FAMILIES:
        slug = name.lower().replace(" ", "-")
        write(folder / f"{slug}-all.png", grid(list(palettes.values()), shapes.STYLES[style]))
