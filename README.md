<p align="center">
  <img src="preview/hero.png" alt="Tint: three families of cursors, each drawn in the colours of a desktop theme">
</p>

<p align="center">
  <a href="https://github.com/ahmed-zekry/tint-cursors/releases/latest"><img src="https://img.shields.io/github/v/release/ahmed-zekry/tint-cursors?label=release" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-blue" alt="MIT licence"></a>
</p>

# Tint

Tint is a set of cursor themes that take their colours from your desktop theme. Switch to Nord and the cursor is
Nord; switch to Gruvbox and it is Gruvbox. It comes in three families, each in 24 colourways, and it installs on
any Linux desktop.

- [The idea](#the-idea)
- [Three families](#three-families)
- [What is in a theme](#what-is-in-a-theme)
- [Colourways](#colourways)
- [Install](#install)
- [Build it yourself](#build-it-yourself)

## The idea

A theme changes the terminal, the editor, the bar and the borders, and then the cursor stays white. The cursor is
the one part of the desktop you look at all day, so Tint treats it as part of the theme.

Every Tint cursor is built from the three colours a theme already has:

| Part | Colour | Why |
| --- | --- | --- |
| Fill | the theme's **accent** | The cursor is the theme's signature colour at a glance. |
| Mark | the theme's **foreground** | One part of every shape carries a second colour, so the cursor has form and not only a silhouette. |
| Outline | the theme's **background** | On the desktop's own surfaces the outline disappears and the cursor looks clean and borderless. On light or accent-coloured surfaces it appears and keeps the cursor visible. |

The mark follows one rule in each family, repeated on the pointer, the hands and the text cursor. Resize arrows
carry it on the edge they push against, and the badges on the copy, help and busy cursors are filled with it.

All shapes are drawn once, as vectors on a 24-unit grid, and every colourway of every family is generated from
that single source.

## Three families

The families share most of their shapes. They differ in the ones you see most: the pointer, the hands and the
text cursor.

### Tint

The default. A tailless arrow with a curved back, and a crescent of the second colour that follows the curve. The
same curve returns on the palm of the hand and at the foot of the text cursor, which makes this the most
consistent of the three.

![Tint in eight colourways](preview/tint.png)

<details>
<summary>All 24 colourways of Tint</summary>

![Tint in all 24 colourways](preview/tint-all.png)

</details>

### Tint Arc

A sharper pointer: a tailless arrow with a notch in its back, and the facet below the notch in the second
colour. The hands and the text cursor are the same as in Tint.

![Tint Arc in eight colourways](preview/tint-arc.png)

<details>
<summary>All 24 colourways of Tint Arc</summary>

![Tint Arc in all 24 colourways](preview/tint-arc-all.png)

</details>

### Tint Tail

The classic arrow with a tail, for people who want the pointer they already know. The whole tail takes the
second colour, as do the wrist of the hand and the foot of a slab text cursor.

![Tint Tail in eight colourways](preview/tint-tail.png)

<details>
<summary>All 24 colourways of Tint Tail</summary>

![Tint Tail in all 24 colourways](preview/tint-tail-all.png)

</details>

Each tile shows a colourway large, at three real sizes, and on white, grey and black, with the three colours it
is built from.

## What is in a theme

![Every shape of a Tint theme](preview/shapes.png)

- **42 shapes under 147 names.** Every cursor a desktop asks for is drawn, including the legacy names older Qt and
  GTK applications use, so nothing falls back to another theme.
- **Two formats in one folder.** Xcursor files at 9 sizes from 16 to 96 px, which every desktop reads, and vector
  Hyprcursor shapes, which Hyprland draws sharp at any size and scale.
- **Animated busy cursors.** The wait and progress rings turn once a second.
- **Left-handed variants.** Every theme has a mirrored `-Left` form. Signs such as the question mark stay the
  right way round.
- **Small.** A theme is about 170 KB to download.

## Colourways

There is one colourway for each of the 24 themes that ship with [Omarchy](https://omarchy.org):

Anduril Bluechip, Catppuccin, Catppuccin Latte, Ethereal, Everforest, Flexoki Light, Gruvbox, Hackerman,
Jade Horse, Kanagawa, Last Horizon, Lumon, Lupine, Matte Black, Miasma, Nord, Retro 82, Ristretto, Rose Pine,
Solitude, Starship, Tokyo Night, Vantablack and White.

Many of these palettes are used well beyond Omarchy, so the matching Tint theme suits any desktop that uses them.
If yours is not in the list, you can [build Tint in your own colours](#your-own-colours).

A theme's name is its family followed by its colourway:

| Family | Example | Left-handed |
| --- | --- | --- |
| Tint | `Tint-Tokyo-Night` | `Tint-Tokyo-Night-Left` |
| Tint Arc | `Tint-Arc-Tokyo-Night` | `Tint-Arc-Tokyo-Night-Left` |
| Tint Tail | `Tint-Tail-Tokyo-Night` | `Tint-Tail-Tokyo-Night-Left` |

## Install

Tint was made for Omarchy and is developed and tested there, on Hyprland. It does not depend on Omarchy: the
files follow the standard Xcursor and Hyprcursor formats, so any Linux desktop can use them.

### 1. Download a theme

Every [release](https://github.com/ahmed-zekry/tint-cursors/releases/latest) has one archive for each theme, and
one for each whole family (`Tint-cursors.tar.xz`, `Tint-Arc-cursors.tar.xz`, `Tint-Tail-cursors.tar.xz` and
their `-left` forms). To install a single theme for your user:

```sh
mkdir -p ~/.local/share/icons
curl -LO https://github.com/ahmed-zekry/tint-cursors/releases/latest/download/Tint-Tokyo-Night.tar.xz
tar -xf Tint-Tokyo-Night.tar.xz -C ~/.local/share/icons/
```

To install it for every user, unpack it into `/usr/share/icons/` instead. `SHA256SUMS` in the release lists the
checksum of every archive.

### 2. Select it

**Omarchy.** With [Cursor Studio](https://github.com/ahmed-zekry/omarchy-cursor-picker) you can skip step 1: open
its Import page, paste the link of an archive, and apply the theme from the list.

**Hyprland.** Apply it now, then keep it across logins by setting it in your Hyprland configuration:

```sh
hyprctl setcursor Tint-Tokyo-Night 24
```

```ini
env = HYPRCURSOR_THEME,Tint-Tokyo-Night
env = HYPRCURSOR_SIZE,24
env = XCURSOR_THEME,Tint-Tokyo-Night
env = XCURSOR_SIZE,24
```

**GNOME, and GTK applications on any desktop.**

```sh
gsettings set org.gnome.desktop.interface cursor-theme Tint-Tokyo-Night
gsettings set org.gnome.desktop.interface cursor-size 24
```

**KDE Plasma.** Choose it in System Settings under Colors & Themes, Cursors, or run:

```sh
plasma-apply-cursortheme Tint-Tokyo-Night
```

**Sway.** Add this to your configuration:

```
seat seat0 xcursor_theme Tint-Tokyo-Night 24
```

**X11 and anything else.** Make it the default cursor theme by creating `~/.icons/default/index.theme`:

```ini
[Icon Theme]
Inherits=Tint-Tokyo-Night
```

Applications that are already open keep their old cursor until they are restarted.

## Build it yourself

The repository holds the drawings and the scripts that turn them into themes. It needs Python 3.11 or newer and
`rsvg-convert` from librsvg.

```sh
python3 tint/build.py       # every theme and archive, into dist/
python3 tint/check.py       # checks every file of that build
python3 tint/preview.py     # the pictures in this README
python3 tint/review.py      # working sheets of every shape and colourway, into review/
```

`python3 tint/build.py --only tokyo-night,gruvbox` builds a few colourways for a quick trial.

### Your own colours

A colourway is three colours. Add an entry to `tint/palettes.json` and build it:

```json
"my-theme": {"name": "My Theme", "background": "#101418", "foreground": "#e6e1cf", "accent": "#ff8f40"}
```

```sh
python3 tint/build.py --only my-theme
```

This writes `Tint-My-Theme`, `Tint-Arc-My-Theme`, `Tint-Tail-My-Theme` and their left-handed forms into `dist/`.

### Layout

| Path | Purpose |
| --- | --- |
| `tint/shapes.py` | Every shape, the three families and the left-handed mirroring. |
| `tint/palettes.json` | The colours of the default Omarchy themes. `tint/sync_palettes.py` refreshes it from an Omarchy install. |
| `tint/palette.py` | Maps a palette to the fill, the mark and the outline. |
| `tint/build.py` | The cursor names, and the Xcursor and Hyprcursor writers. |
| `tint/check.py` | Verifies a build: sizes, hotspots, animation frames, links and Hyprcursor contents. |

## Credits

The curved band started from an AI-generated concept and was redrawn; the Tail pointer, hand and text cursor are
adapted from another. The colourways are the palettes of the default Omarchy themes, which belong to their
authors.

## Licence

[MIT](LICENSE), for the artwork and the build scripts.
