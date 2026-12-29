"""Check a build: every cursor file, link and Hyprcursor shape in dist/."""
from pathlib import Path
import struct
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).parent))
import build  # noqa: E402
import shapes  # noqa: E402

EXPECTED = Path("/usr/share/icons/Adwaita/cursors")


def images(data):
    """Yield (nominal size, width, height, hotspot x, hotspot y, delay, pixels) for each image in an Xcursor file."""
    magic, header, _, count = struct.unpack("<4s3I", data[:16])
    assert magic == b"Xcur" and header == 16
    for index in range(count):
        kind, size, position = struct.unpack("<3I", data[16 + index * 12:28 + index * 12])
        length, kind2, nominal, _, width, height, hot_x, hot_y, delay = struct.unpack("<9I", data[position:position + 36])
        assert kind == kind2 == 0xfffd0002 and length == 36 and nominal == size
        yield size, width, height, hot_x, hot_y, delay, data[position + 36:position + 36 + width * height * 4]


def check_theme(folder, table):
    names = {name for group in build.NAMES.values() for name in group}
    cursors = folder / "cursors"
    assert {path.name for path in cursors.iterdir()} == names, "unexpected or missing cursor names"
    for key, group in build.NAMES.items():
        for alias in group[1:]:
            assert (cursors / alias).is_symlink() and (cursors / alias).resolve() == (cursors / group[0]).resolve()
        frames = shapes.FRAMES if shapes.animated(table[key]) else 1
        found = list(images((cursors / group[0]).read_bytes()))
        assert [image[0] for image in found] == [size for size in build.SIZES for _ in range(frames)], key
        for size, width, height, hot_x, hot_y, delay, pixels in found:
            assert width == height == size and hot_x < size and hot_y < size and len(pixels) == size * size * 4
            assert (delay > 0) == (frames > 1)
            assert all(max(pixels[i:i + 3]) <= pixels[i + 3] for i in range(0, len(pixels), 4)), "not premultiplied"
            assert any(pixels[i + 3] for i in range(0, len(pixels), 4)), "empty image"
        with zipfile.ZipFile(folder / "hyprcursors" / f"{group[0]}.hlc") as archive:
            meta = archive.read("meta.hl").decode()
            assert meta.count("define_size") == frames == len(archive.namelist()) - 1
            assert [line.split(" = ")[1] for line in meta.splitlines() if line.startswith("define_override")] == list(group[1:])
    assert (folder / "manifest.hl").is_file() and (folder / "index.theme").is_file()


def main(target):
    names = [name for group in build.NAMES.values() for name in group]
    assert len(names) == len(set(names)), "a cursor name is listed twice"
    assert all(set(build.NAMES) == set(table) for table in shapes.STYLES.values())
    if EXPECTED.is_dir():
        missing = {path.name for path in EXPECTED.iterdir()} - set(names)
        assert not missing, f"names Adwaita has and Tint lacks: {sorted(missing)}"
    themes = sorted(path for path in target.iterdir() if path.is_dir())
    for folder in themes:
        style = next((style for style in shapes.STYLES if style and folder.name.startswith(f"Tint-{style}-")), "")
        check_theme(folder, shapes.STYLES[style])
    print(len(themes), "themes,", len(build.NAMES), "shapes and", len(names), "names each: all checks passed")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "dist")
