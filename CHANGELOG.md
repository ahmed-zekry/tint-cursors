# Changelog

## 1.1.0

Shapes

- The Tint and Tint Arc arrows are slimmer. Tint Tail keeps its arrow.
- The badges on the copy, alias, help, context menu and no-drop cursors sit closer to the arrow, and their symbols
  are drawn in the theme's background colour, like those of the zoom cursors.
- The grabbing hand is a closed fist.
- The move, resize, cell and arrow cursors are slimmer, with softly rounded corners and sharp tips. The all-scroll
  cursor has the same rounding.
- The wait and progress rings turn in 24 steps of 40 ms in place of 12 of 80 ms, and have a small gap that turns
  with the second colour.

Small sizes, in the Xcursor files

- The outline stays visible at 16, 20 and 24 px.
- At 24 px the crosshair, move, cell, horizontal and vertical resize, and column and row resize cursors are fitted
  to whole pixels. At 32 px the text, vertical text and cell cursors are.
- Hyprland draws Tint from the vector files, which these two changes do not touch.

Names

- Added `up_arrow`, the one name Qt uses for the up arrow. A theme now has 147 names.

Project

- A new README with new pictures, and this changelog.

## 1.0.2

- The band on the Tint arrow is a crescent again: thin at both ends and fullest in the middle.
- The band at the foot of the Tint text cursor is curved.

## 1.0.1

- The fill is drawn over the outline, so only the outer half of the outline shows and the cursors look lighter.

## 1.0.0

- First version: three families, 24 colourways, 42 shapes, in Xcursor and Hyprcursor formats, with left-handed
  forms. Its release was withdrawn in favour of 1.0.1.
