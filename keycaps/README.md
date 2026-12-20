# Keycaps

The caps are generated with the rest of the case by `cad/panel.py`, using `cad/keycaps.py`. Each one has its own plate in `cad/out/print/bedroom-panel.3mf`: A on plate 4, B on 5 and C on 6.

![Keys from above](../docs/img/panel_top.png)

## Design

- **Shape:** flat-top 1u caps, 18 mm at the skirt and 15 mm on top, 7.5 mm tall. The sides taper gently and the top edge has a 0.5 mm chamfer. They sit in the case's key well with 1.2 mm to spare even when fully pressed; `panel.py` checks this on every run.
- **Stem:** MX cross socket, 4 mm deep, with `STEM_SLOP = 0.2` mm of printing tolerance.
- **Icons:** inlaid 1.2 mm deep, so they print as the first layers face down. That's deep enough that a light color over a dark cap stays bright.
- **Made for a 0.4 mm nozzle:** the icons are 12 mm across. Every line and every gap between lines is at least 1.1 mm, two extrusion lines or more, so first-layer squish can't close a gap or drop a line. `cad/panel.py` measures every icon on each run, each color on its own, and stops if a line or gap is under 1.0 mm.

## Colors

| Key | Icon | Cap | Icon | Why these colors |
|---|---|---|---|---|
| A, room lights | Sun | White | Orange | A yellow sun would almost vanish on white; orange stays warm and clear. |
| B, nightstand | Glowing orb, after the nightstand lamp | Black | Yellow | A warm light glowing in the dark, like the lamp itself. |
| C, colors | Rainbow | Purple | Bands in orange, yellow and white, from the outside in | The outer and inner bands touch the purple, so both are light. Red, blue or violet bands would sink into the purple in a dim room. |

- **Filaments:** the black and white PETG from the case (slots 1 and 2), plus yellow (slot 4), purple (slot 5) and orange (slot 6) PETG. No cap uses more than four, so one AMS is enough.
- **One plate per cap:** on a shared plate, every layer of all three caps would need color changes. Alone, each cap only changes color in its first 1.2 mm.
- **PLA instead:** PLA gives slightly crisper icons. If you use it, print every part of a cap in PLA; PLA and PETG don't bond.
- **Other colors:** pick other filaments for the parts in Bambu Studio, or change `KEYS` (and `FILAMENTS` for a new color) in `cad/panel.py`. Keep each icon part clearly lighter or darker than its cap.

## Printing

Each cap is one object made of the cap and its icon parts, named after their colors, e.g. "cap (white)" and "sun (orange)". They're already face down and turned 45°, so the first-layer lines run parallel to the edges. The key tops copy the build plate's surface: the textured PEI plate (the usual one for PETG) gives a matte textured top.

Print **one cap first** and try it on a switch:
- **Too tight:** raise `STEM_SLOP` (try 0.3) and regenerate.
- **Loose:** lower it (try 0.1) and regenerate.

## Changing an icon

The icons are SVGs in `keycaps/icons/`, drawn for this panel on a 24-unit grid (24 units print as 12 mm).
1. Draw an SVG or download one, for example from [Lucide](https://lucide.dev); keep its license next to it.
2. Give each shape a `class` naming its part. Each part prints in its own color; shapes without a class make up the part `icon`.
3. Add it to `KEYS` in `cad/panel.py`, with the cap's color and a color for each part.
4. Run `uv run cad/panel.py`.

Strokes are turned into outlines `ICON_LINE` wide automatically. Filled shapes with `stroke="none"` keep their exact outline, as the rainbow's bands do. `ICON_SIZE`, `ICON_LINE`, `MIN_LINE` and `MIN_GAP` are in `cad/keycaps.py`.

If `panel.py` reports that an icon is too fine, thicken its lines, widen its gaps, or drop a small detail.
