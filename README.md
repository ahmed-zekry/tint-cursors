# Tint

A cursor theme that takes its colours from your desktop theme. Each cursor is filled with the theme's accent
colour, and a second colour, the theme's foreground, marks one part of every shape. The outline is the theme's
background colour: it disappears on the desktop's own surfaces and keeps the cursor visible on light and
accent-coloured ones.

There are three families, each in one colourway for each of the 24 default Omarchy themes, right- and
left-handed:

- **Tint** (Crescent, the default): a tailless arrow with a crescent along its curved back.
- **Tint Arc**: a tailless arrow with a notch in the back and a facet below it.
- **Tint Tail**: the classic arrow, with the whole tail in the second colour.

The families share most shapes and differ in the pointer, the hands and the text cursor. Each theme holds 42
shapes under 146 names, as Xcursor files at 9 sizes from 16 to 96 px and as vector Hyprcursor shapes. The busy
cursors are animated. The files work on any Linux desktop.

![Tint: three families of cursors in the colours of the desktop theme](preview.png)

## Install

Every release has one archive for each theme, such as `Tint-Tokyo-Night.tar.xz`, `Tint-Arc-Nord.tar.xz` or
`Tint-Tail-Gruvbox-Left.tar.xz`, and one for each whole family, such as `Tint-Arc-cursors.tar.xz`.

With [Cursor Studio](https://github.com/ahmed-zekry/omarchy-cursor-picker) on Omarchy, open its Import page and
give it the downloaded archive or its link.

By hand, unpack an archive into `~/.local/share/icons/` and select the theme:

    tar -xf Tint-Tokyo-Night.tar.xz -C ~/.local/share/icons/
    hyprctl setcursor Tint-Tokyo-Night 24                                  # Hyprland
    gsettings set org.gnome.desktop.interface cursor-theme Tint-Tokyo-Night  # GTK apps and GNOME

## Build

Requires Python 3.11 or newer and `rsvg-convert` from librsvg.

    python3 tint/build.py       # dist/Tint-<Theme>/, dist/Tint-Arc-<Theme>/, dist/Tint-Tail-<Theme>/, their -Left
                                # forms, the archives and their SHA256SUMS
    python3 tint/check.py       # checks every file of that build
    python3 tint/review.py      # the sheets in review/
    python3 tint/preview.py     # preview.png, the picture above

`--only tokyo-night,gruvbox` builds a few colourways for a quick trial.

## Layout

- `tint/shapes.py`: every shape, drawn once on a 24-unit grid, the three families and the left-handed mirroring.
- `tint/palettes.json`: the colours of the default Omarchy themes. `tint/sync_palettes.py` refreshes it from an Omarchy install.
- `tint/palette.py`: maps a theme palette to the fill, the outline and the second colour.
- `tint/build.py`: the cursor names, and the Xcursor and Hyprcursor writers.
- `review/`: the families side by side (`families.png`), all colourways of each (`sheet*.png`), one enlarged
  (`detail*.png`) and the animation (`frames.png`).

## Origins

The curved band started from an AI-generated concept and was redrawn; the Tail pointer, hand and text beam
are adapted from another.

## Licence

MIT, for the artwork and the build scripts.
