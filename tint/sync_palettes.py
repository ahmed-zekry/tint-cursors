"""Copy the colours Tint needs from the installed Omarchy themes into palettes.json."""
import json
from pathlib import Path
import sys
import tomllib

KEEP = ("background", "foreground", "accent", "red", "orange", "yellow", "green", "cyan", "blue", "magenta")


def title(slug):
    return " ".join(word.capitalize() for word in slug.split("-"))


def main(themes, target):
    palettes = {}
    for folder in sorted(Path(themes).iterdir()):
        colors = folder / "colors.toml"
        if not colors.is_file():
            continue
        data = tomllib.loads(colors.read_text())
        palettes[folder.name] = dict(name=title(folder.name), light=data.get("mode") == "light" or (folder / "light.mode").exists(),
                                     **{key: data[key].lower() for key in KEEP if key in data})
    Path(target).write_text(json.dumps(palettes, indent=2) + "\n")
    print(len(palettes), "palettes")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/usr/share/omarchy/themes", Path(__file__).with_name("palettes.json"))
