# Keycaps

The caps are generated with the rest of the case by `cad/panel.py`, using `cad/keycaps.py`. They're on plate 4 of `cad/out/print/bedroom-panel.3mf`.

![Keys from above](../docs/img/panel_top.png)

## Design

- **Shape:** flat-top 1u caps, 18 mm at the skirt and 15 mm on top, 7.5 mm tall. The sides taper gently and the top edge has a 0.5 mm chamfer. They sit in the case's key well with 1.2 mm to spare even when fully pressed; `panel.py` checks this on every run.
- **Stem:** MX cross socket, 4 mm deep, with `STEM_SLOP = 0.2` mm of printing tolerance.
- **Icons:** inlaid 1 mm deep, so they print as the first layers face down. 1 mm keeps white over black from looking gray.
- **Made for a 0.4 mm nozzle:** the icons are 12 mm across with 1.1 mm lines, and every dark gap between lines is at least 1.1 mm. That's at least two extrusion lines each, so first-layer squish can't close a gap or drop a line. `cad/panel.py` measures every icon on each run and stops if a line or gap is under 1.0 mm.

| Key | Icon | Colors |
|---|---|---|
| A, room lights | `lamp-ceiling` (solid bulb) | Black cap, white icon |
| B, nightstand | `lamp` (solid base) | Black cap, white icon |
| C, colors | `palette` (three dots) | **White cap, black icon** (the accent key) |

The colors reuse the panel's filaments: slot 1 is black PETG (shell), slot 2 is white PETG (bottom plate). Each cap has two parts, "cap" and "icon".

To change the colors:
- **All three black:** remove `"C"` from `INVERTED_CAPS` in `cad/panel.py` (and in `cad/render.py` for the pictures). Or just swap the two parts' filaments in Bambu Studio.
- **A real color for C:** if you have one, e.g. orange PETG, give C's "cap" part that filament in Bambu Studio.

## Printing

They're already laid out face down and turned 45°, so the first-layer lines run parallel to the edges. The key tops copy the build plate's surface: the textured PEI plate (the usual one for PETG) gives a matte textured top.

Bambu Studio's first layer (X1C, 0.4 mm nozzle, PETG HF, 0.20 mm Standard) fills 99% of each icon and of the black around it, with every piece printed, including each palette dot.

Print **one cap first** and try it on a switch:
- **Too tight:** raise `STEM_SLOP` (try 0.3) and regenerate.
- **Loose:** lower it (try 0.1) and regenerate.

PLA gives slightly crisper icons than PETG if you'd rather use it for the caps.

## Changing an icon

The icons are [Lucide](https://lucide.dev) SVGs in `keycaps/icons/`.
1. Download another icon's SVG from lucide.dev into that folder.
2. Change its name in `KEYS` in `cad/panel.py`.
3. Run `uv run cad/panel.py`.

Strokes are converted to outlines automatically. In `cad/keycaps.py`:
- `ICON_SIZE` and `ICON_LINE` set the size and line width.
- `MIN_LINE` and `MIN_GAP` set the printability limits.

If `panel.py` reports that an icon is too fine, simplify it the way these three were:
- fill in small holes;
- move small details away from the lines next to them;
- or drop a detail.

Each SVG has a comment saying what was changed from the Lucide original. Lucide is ISC-licensed; keep `keycaps/icons/LICENSE-lucide.txt` with the icons.
