<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="preview/hero.png">
    <img src="preview/hero.webp" width="100%" alt="Tint: an arrow, a hand and a text cursor that change colour with the desktop theme">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/ahmed-zekry/tint-cursors/releases/latest"><img src="https://img.shields.io/github/v/release/ahmed-zekry/tint-cursors?label=release" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-blue" alt="MIT licence"></a>
</p>

<h1 align="center">Your desktop theme, down to the cursor.</h1>

<p align="center">
  Linux cursor themes in your favourite colours.<br>
  3 families · 24 colourways · 42 shapes
</p>

```sh
curl -LO https://github.com/ahmed-zekry/tint-cursors/releases/latest/download/Tint-Tokyo-Night.tar.xz
mkdir -p ~/.local/share/icons && tar -xf Tint-Tokyo-Night.tar.xz -C ~/.local/share/icons/
```

Then [select it](#install) on your desktop. Replace `Tokyo-Night` with any of the [24 colourways](#colourways).

## Three families

![The three families: Tint, Tint Arc and Tint Tail](preview/families.png)

- **Tint**, the default: a tailless arrow with a curved back and a crescent of the second colour.
- **Tint Arc**: a sharper arrow with a notch in its back.
- **Tint Tail**: the classic arrow with a tail, the pointer you already know.

<details>
<summary>How the colours are chosen</summary>

Every cursor is built from three colours the theme already has. The fill is the theme's accent. One part of each
shape carries the foreground colour, so the cursor has form and not only a silhouette. The outline is the
background colour: it disappears on the desktop's own surfaces and appears on light ones, where the cursor needs
it. The families share most of their shapes and differ in the arrow, the hands and the text cursor.

</details>

## Colourways

[![Tint in all 24 colourways](preview/colourways.png)](preview/colourways.png)

There is one colourway for each of the 24 themes that ship with [Omarchy](https://omarchy.org). Many of these
palettes are used well beyond Omarchy, and you can [build Tint in your own colours](#build-it-yourself).

A theme's name is its family, then its colourway: `Tint-Nord`, `Tint-Arc-Nord`, `Tint-Tail-Nord`. Add `-Left` for
the left-handed form.

<details>
<summary>Every colourway of each family, at real sizes and on white, grey and black</summary>

![Tint in all 24 colourways](preview/tint-all.png)
![Tint Arc in all 24 colourways](preview/tint-arc-all.png)
![Tint Tail in all 24 colourways](preview/tint-tail-all.png)

</details>

## Tint in action

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="preview/tint-in-action.png">
  <img src="preview/tint-in-action.webp" width="100%" alt="A Tint arrow clicking through five scenes, changing colour with each theme">
</picture>

Different desktops. Different colours. Always Tint.

## What you get

[![Every shape of a Tint theme](preview/shapes.png)](preview/shapes.png)

- **42 shapes under 147 names.** Every cursor a desktop asks for is drawn, including the legacy names older Qt and
  GTK applications use, so nothing falls back to another theme.
- **Two formats in one folder.** Xcursor files at 9 sizes from 16 to 96 px, which every desktop reads, and vector
  Hyprcursor shapes, which Hyprland draws sharp at any size and scale.
- **Clear at small sizes.** In the Xcursor files the outline is kept visible at 16, 20 and 24 px, and
  straight-edged shapes are fitted to whole pixels at 24 and 32 px.
- **Smooth busy cursors.** The wait and progress rings turn about once a second, in 24 steps.
- **Left-handed themes.** Every theme has a mirrored `-Left` form. Signs such as the question mark stay the right
  way round.
- **Small.** A theme is about 350 KB to download, and a whole family about 8 MB.

<p align="center">
  <img src="preview/sizes.png" alt="Tint cursors at 16, 24, 32 and 48 px on a dark and a light surface">
</p>
<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="preview/busy.png">
    <img src="preview/busy.webp" width="70%" alt="The wait and progress cursors turning">
  </picture>
</p>

## Install

Tint is developed and tested on Omarchy and Hyprland. It does not depend on either: the files follow the standard
Xcursor and Hyprcursor formats.

**1. Download.** Every [release](https://github.com/ahmed-zekry/tint-cursors/releases/latest) has one archive for
each theme and one for each whole family (`Tint-cursors.tar.xz`, `Tint-Arc-cursors.tar.xz`,
`Tint-Tail-cursors.tar.xz` and their `-left` forms), with their checksums in `SHA256SUMS`. Unpack into
`~/.local/share/icons/` for your user, as above, or into `/usr/share/icons/` for every user.

**2. Select it.**

| Desktop | How |
| --- | --- |
| Omarchy | Unpack the theme as above, then open [Cursor Studio](https://github.com/ahmed-zekry/omarchy-cursor-picker): it lists the theme under Installed, and applying it there keeps it across logins. |
| Hyprland | `hyprctl setcursor Tint-Tokyo-Night 24` applies it now. To keep it, set `HYPRCURSOR_THEME`, `HYPRCURSOR_SIZE`, `XCURSOR_THEME` and `XCURSOR_SIZE` in your Hyprland configuration. |
| GNOME and GTK | `gsettings set org.gnome.desktop.interface cursor-theme Tint-Tokyo-Night` |
| KDE Plasma | `plasma-apply-cursortheme Tint-Tokyo-Night`, or System Settings, Colors & Themes, Cursors. |
| Sway | `seat seat0 xcursor_theme Tint-Tokyo-Night 24` in your configuration. |
| X11 and others | Create `~/.icons/default/index.theme` holding `[Icon Theme]` and `Inherits=Tint-Tokyo-Night`. |

Applications that are already open keep their old cursor until they are restarted.

## Build it yourself

<details>
<summary>Build every theme, or Tint in your own colours</summary>

The repository holds the drawings and the scripts that turn them into themes. Building needs Python 3.11 or newer
and `rsvg-convert` from librsvg.

```sh
python3 tint/build.py       # every theme and archive, into dist/
python3 tint/check.py       # checks every file of that build
```

A colourway is three colours. To build Tint in your own, add an entry to `tint/palettes.json` and build it:

```json
"my-theme": {"name": "My Theme", "background": "#101418", "foreground": "#e6e1cf", "accent": "#ff8f40"}
```

```sh
python3 tint/build.py --only my-theme
```

This writes `Tint-My-Theme`, `Tint-Arc-My-Theme`, `Tint-Tail-My-Theme` and their left-handed forms into `dist/`.
`python3 tint/preview.py` redraws the pictures on this page; the moving ones also need Pillow.

</details>

## Credits and licence

The curved band started from an AI-generated concept and was redrawn; the Tail pointer, hand and text cursor are
adapted from another. The colourways are the palettes of the default Omarchy themes, which belong to their
authors. The scenes in the Tint in action picture are illustrations made for this project.

[MIT](LICENSE), for the artwork and the build scripts. Changes are listed in the [changelog](CHANGELOG.md).
