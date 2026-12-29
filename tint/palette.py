"""Turn an Omarchy theme palette into the three colours a Tint cursor uses."""
import json
from pathlib import Path

FALLBACKS = ("blue", "cyan", "magenta", "green", "orange", "yellow", "red")
DISTINCT = 30  # below this RGB distance the accent is the outline colour in all but name


def rgb(color):
    return tuple(int(color[index:index + 2], 16) for index in (1, 3, 5))


def distance(first, second):
    return sum((a - b) ** 2 for a, b in zip(rgb(first), rgb(second))) ** .5


def colors(palette):
    """The three colours of a cursor, and the theme surface and text colours for the review sheets.

    A theme whose accent equals its foreground gets the first named colour that differs from both.
    """
    body, line, accent = palette["background"], palette["foreground"], palette["accent"]
    if distance(accent, line) < DISTINCT:
        accent = next((palette[name] for name in FALLBACKS if name in palette
                       and distance(palette[name], line) >= DISTINCT and distance(palette[name], body) >= DISTINCT), accent)
    # Solid: the cursor is filled with the accent. The outline is the background colour, which shows on
    # accent-coloured and light surfaces, and the facet is the foreground colour. On the theme's own
    # background the outline disappears and the fill carries the shape.
    return dict(body=accent, line=body, accent=line, surface=body, text=line, tint=accent)


def load():
    return json.loads(Path(__file__).with_name("palettes.json").read_text())
