"""Build the Tint themes into dist/: one folder per family and colourway, right- and left-handed, each
holding Xcursor files and Hyprcursor shapes, plus an archive of each theme and of each family and hand."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import hashlib
import io
import shutil
import struct
import subprocess
import sys
import tarfile
import zipfile
import zlib

sys.path.insert(0, str(Path(__file__).parent))
import palette  # noqa: E402
import shapes  # noqa: E402
import snap  # noqa: E402

SIZES = (16, 20, 24, 28, 32, 40, 48, 64, 96)
# The least outline that should show, in pixels, at the sizes where the drawn outline falls below it.
MINIMUM_OUTLINE = {16: .70, 20: .78, 24: .85}
# The shapes whose edges are fitted to the pixels of a size. Each was judged by eye at that size: the
# others either blur less than they would change, or cannot be fitted without changing their weight.
FITTED = {
    24: ("crosshair", "move", "cell", "resize-ew", "resize-ns", "col-resize", "row-resize"),
    32: ("text", "vertical-text", "cell"),
}
# The first name is the file; the others are links to it, for toolkits that ask for older names.
# The long names are the ones old Qt and GTK versions derive from the X11 bitmaps.
NAMES = {
    "pointer": ("default", "left_ptr", "arrow", "top_left_arrow"),
    "link": ("pointer", "hand", "hand1", "hand2", "pointing_hand", "9d800788f1b08800ae810202380a0822",
             "e29285e634086352946a0e7090d73106"),
    "text": ("text", "xterm", "ibeam"),
    "wait": ("wait", "watch"),
    "progress": ("progress", "left_ptr_watch", "half-busy", "00000000000000020006000e7e9ffc3f",
                 "08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599"),
    "crosshair": ("crosshair", "cross", "tcross", "cross_reverse", "diamond_cross", "target", "dotbox",
                  "dot_box_mask", "draped_box", "icon"),
    "move": ("move", "fleur", "size_all", "all-resize", "4498f0e0c1937ffe01fd06f973665830",
             "9081237383d90e509aa00f00170e968f"),
    "resize-ew": ("ew-resize", "sb_h_double_arrow", "h_double_arrow", "size_hor", "size-hor",
                  "028006030e0e7ebffc7f7070c0600140"),
    "resize-ns": ("ns-resize", "sb_v_double_arrow", "v_double_arrow", "double_arrow", "size_ver", "size-ver",
                  "00008160000006810000408080010102"),
    "resize-nwse": ("nwse-resize", "bd_double_arrow", "size_fdiag", "c7088f0f3e6c8088236ef8e1e3e70000"),
    "resize-nesw": ("nesw-resize", "fd_double_arrow", "size_bdiag", "fcf1c3c7cd4491d801f1e1c78f100000"),
    "not-allowed": ("not-allowed", "forbidden", "crossed_circle", "circle", "03b6e0fcb3499374a867c041f52298f0"),
    "grab": ("grab", "openhand"),
    "grabbing": ("grabbing", "closedhand", "dnd-move", "dnd-none", "fcf21c00b30f7e3f83fe0dfd12e71cff"),
    "help": ("help", "question_arrow", "whats_this", "left_ptr_help", "dnd-ask",
             "5c6cd98b3f3ebcb1f9c7f1c204630408", "d9ce0ab605698f320427677b458ad60b"),
    "copy": ("copy", "dnd-copy", "1081e37283d90000800003c07f3ef6bf", "6407b0e94181790501fd1e167b474872",
             "b66166c04f8c3109214a4fbd64a50fc8"),
    "alias": ("alias", "link", "dnd-link", "3085a0e285430894940527032f8b26df",
              "640fb0e74195791501fd1ed57b41487f", "a2a266d0498c3104214a47bd64ab0fc8"),
    "context-menu": ("context-menu",),
    "no-drop": ("no-drop", "dnd-no-drop", "dnd_no_drop"),
    "zoom-in": ("zoom-in", "zoom_in"),
    "zoom-out": ("zoom-out", "zoom_out"),
    "vertical-text": ("vertical-text",),
    "cell": ("cell", "plus"),
    "resize-n": ("n-resize", "top_side"),
    "resize-e": ("e-resize", "right_side"),
    "resize-s": ("s-resize", "bottom_side"),
    "resize-w": ("w-resize", "left_side"),
    "resize-ne": ("ne-resize", "top_right_corner", "ur_angle"),
    "resize-nw": ("nw-resize", "top_left_corner", "ul_angle"),
    "resize-se": ("se-resize", "bottom_right_corner", "lr_angle"),
    "resize-sw": ("sw-resize", "bottom_left_corner", "ll_angle"),
    "col-resize": ("col-resize", "split_h", "14fef782d02440884392942c11205230"),
    "row-resize": ("row-resize", "split_v", "2870a09082c103050810ffdffffe0204"),
    "all-scroll": ("all-scroll",),
    "arrow-up": ("up-arrow", "sb_up_arrow", "center_ptr", "up_arrow"),   # up_arrow is the one name Qt has for it
    "arrow-down": ("down-arrow", "sb_down_arrow"),
    "arrow-left": ("left-arrow", "sb_left_arrow"),
    "arrow-right": ("right-arrow", "sb_right_arrow"),
    "right-pointer": ("right_ptr", "draft_large", "draft_small"),
    "pencil": ("pencil", "draft"),
    "color-picker": ("color-picker",),
    "kill": ("X_cursor", "x-cursor", "pirate", "kill"),
}


def frames(shape, colors, outline=1):
    """The SVG of each frame: one for every step of a busy cursor, one for the rest."""
    steps = shapes.FRAMES if shapes.animated(shape) else 1
    return tuple(f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
                 f'{shapes.draw(shape, colors, "a", angle=step * 360 / steps, outline=outline)}</svg>'
                 for step in range(steps))


def widening(size):
    """How much wider the outline is drawn at one size, so that at least MINIMUM_OUTLINE pixels of it show."""
    return max(1, MINIMUM_OUTLINE.get(size, 0) / (shapes.OUTLINE / 2 * size / 24))


def pixels(source, size):
    """Render the SVG at one size and return its pixels as premultiplied BGRA, the Xcursor layout."""
    png = subprocess.run(["rsvg-convert", "--width", str(size), "--height", str(size)], input=source.encode(),
                         stdout=subprocess.PIPE, check=True).stdout
    position, data, header = 8, b"", None
    while position < len(png):
        length, kind = struct.unpack(">I4s", png[position:position + 8])
        chunk = png[position + 8:position + 8 + length]
        header = struct.unpack(">IIBBBBB", chunk) if kind == b"IHDR" else header
        data += chunk if kind == b"IDAT" else b""
        position += length + 12
    width, height, depth, color = header[:4]
    if (width, height, depth, color, header[6]) != (size, size, 8, 6, 0):
        raise ValueError("Unexpected render format")
    raw, stride, previous, out = zlib.decompress(data), size * 4, bytearray(size * 4), bytearray()
    for row in range(size):
        kind, line = raw[row * (stride + 1)], bytearray(raw[row * (stride + 1) + 1:(row + 1) * (stride + 1)])
        for index in range(stride):
            left = line[index - 4] if index >= 4 else 0
            above, corner = previous[index], previous[index - 4] if index >= 4 else 0
            if kind == 1:
                line[index] = (line[index] + left) & 255
            elif kind == 2:
                line[index] = (line[index] + above) & 255
            elif kind == 3:
                line[index] = (line[index] + (left + above) // 2) & 255
            elif kind == 4:
                estimate = left + above - corner
                nearest = min((abs(estimate - left), 0, left), (abs(estimate - above), 1, above), (abs(estimate - corner), 2, corner))[2]
                line[index] = (line[index] + nearest) & 255
        previous = line
        for index in range(0, stride, 4):
            red, green, blue, alpha = line[index:index + 4]
            out += bytes((blue * alpha // 255, green * alpha // 255, red * alpha // 255, alpha))
    return bytes(out)


def xcursor(key, shape, colors, sources):
    images, delay, hotspot = [], shapes.DELAY if len(sources) > 1 else 0, shape.hotspot
    for size in SIZES:
        hot = [min(size - 1, round(value * size / 24)) for value in hotspot]
        drawn = snap.fitted(shape, size) if key in FITTED.get(size, ()) else shape
        plain = drawn is shape and widening(size) == 1
        for source in sources if plain else frames(drawn, colors, widening(size)):
            images.append((size, struct.pack("<9I", 36, 0xfffd0002, size, 1, size, size, hot[0], hot[1], delay)
                           + pixels(source, size)))
    table, position = b"", 16 + 12 * len(images)
    for size, chunk in images:
        table += struct.pack("<3I", 0xfffd0002, size, position)
        position += len(chunk)
    return b"Xcur" + struct.pack("<3I", 16, 0x10000, len(images)) + table + b"".join(chunk for _, chunk in images)


def hyprcursor(sources, hotspot, names):
    """One Hyprcursor shape: a zip of its vector frames and a note of the hotspot and the other names."""
    files = [f"{names[0]}-{index:02}.svg" for index in range(len(sources))]
    delay = f", {shapes.DELAY}" if len(sources) > 1 else ""
    meta = ["resize_algorithm = bilinear"]
    meta += [f"hotspot_{axis} = {min(value, 23.5) / 24:.4f}" for axis, value in zip("xy", hotspot)]
    meta += [f"define_override = {alias}" for alias in names[1:]]
    meta += [f"define_size = 0, {name}{delay}" for name in files]
    packed = io.BytesIO()
    with zipfile.ZipFile(packed, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in [("meta.hl", "\n".join(meta) + "\n"), *zip(files, sources)]:
            archive.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), content)
    return packed.getvalue()


def write_theme(folder, label, entry_name, table, colors, left, cache):
    (folder / "cursors").mkdir(parents=True)
    (folder / "hyprcursors").mkdir()
    for key, names in NAMES.items():
        shape = shapes.mirrored(table[key]) if left else table[key]
        sources = frames(shape, colors)
        sizes = tuple(size for size, keys in FITTED.items() if key in keys)
        if (sources, shape.hotspot, sizes) not in cache:
            cache[sources, shape.hotspot, sizes] = xcursor(key, shape, colors, sources)
        (folder / "cursors" / names[0]).write_bytes(cache[sources, shape.hotspot, sizes])
        for alias in names[1:]:
            (folder / "cursors" / alias).symlink_to(names[0])
        (folder / "hyprcursors" / f"{names[0]}.hlc").write_bytes(hyprcursor(sources, shape.hotspot, names))
    (folder / "index.theme").write_text(
        f"[Icon Theme]\nName={label}\nComment=Cursors in the colours of the {entry_name} theme\nInherits=Adwaita\n")
    (folder / "manifest.hl").write_text(
        f"name = {folder.name}\ndescription = {label}\nversion = 1.1.0\ncursors_directory = hyprcursors\n")


def family_name(style):
    return f"Tint-{style}" if style else "Tint"


def build_palette(job):
    """Every family of one colourway. The shapes the families share are rendered once."""
    target, entry = job
    colors, cache, names = palette.colors(entry), {}, []
    for style, table in shapes.STYLES.items():
        name = f"{family_name(style)}-" + entry["name"].replace(" ", "-")
        label = f"{family_name(style).replace('-', ' ')} {entry['name']}"
        write_theme(target / name, label, entry["name"], table, colors, False, cache)
        write_theme(target / f"{name}-Left", f"{label} Left", entry["name"], table, colors, True, cache)
        names.append((style, name))
    return names


def pack(job):
    """Write one archive holding the named theme folders, and return its name and checksum."""
    target, archive_name, folders = job
    with tarfile.open(target / archive_name, "w:xz") as archive:
        for name in folders:
            archive.add(target / name, arcname=name)
    return archive_name, hashlib.sha256((target / archive_name).read_bytes()).hexdigest()


def main(target, only=()):
    """Build every colourway, or only the named ones."""
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    with ProcessPoolExecutor() as pool:
        jobs = [(target, entry) for key, entry in palette.load().items() if not only or key in only]
        names = sorted(name for group in pool.map(build_palette, jobs) for name in group)
    packs = [(target, f"{name}{suffix}.tar.xz", [name + suffix]) for _, name in names for suffix in ("", "-Left")]
    for style in shapes.STYLES:
        for suffix, hand in (("", ""), ("-Left", "-left")):
            packs.append((target, f"{family_name(style)}-cursors{hand}.tar.xz",
                          [name + suffix for owner, name in names if owner == style]))
    with ProcessPoolExecutor() as pool:
        sums = sorted(pool.map(pack, packs))
    (target / "SHA256SUMS").write_text("".join(f"{digest}  {name}\n" for name, digest in sums))
    print(len(names) * 2, "themes in", target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", type=Path, default=Path(__file__).parent.parent / "dist")
    parser.add_argument("--only", default="", help="comma-separated palette keys, for a quick trial build")
    options = parser.parse_args()
    main(options.target, tuple(filter(None, options.only.split(","))))
