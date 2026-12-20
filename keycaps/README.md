# Keycaps

Made with the **Custom Keycap Generator**:
- Web app: https://vostoklabs.github.io/SVG-keycap-generator/
- MakerWorld page with the print profile: https://makerworld.com/en/models/2959969
- Source: https://github.com/thermo-lab/keycap-generator-u1

It makes MX-stem caps and exports a two-color 3MF (keycap body + legend). The license is CC BY-NC-ND, which is fine for personal use.

## Settings

| Key | Lucide icon | Body color | Legend |
|---|---|---|---|
| A (room lights) | `lamp-ceiling` | Matte black | White |
| B (nightstand) | `lamp` | Matte black | White |
| C (color) | `palette` | Accent (e.g. orange) or black | White |

- Size 1u, Standard profile, MX stem.
- Legend mode: inlaid two-color, not shine-through. The panel has no light under the keys, so shine-through would just look grey.
- The key well leaves 1.1 mm around an 18 mm cap. If your caps come out wider than 18.2 mm, raise `CAP` in `cad/panel.py`.

## Printing (Bambu Studio)

Follow the generator's steps, the same ones as in your screenshot:
1. Import the 3MF; it loads as one object with the Keycap and Legend parts.
2. Put it face down on the textured PEI plate and rotate it 45°.
3. Assign the body and legend filaments. The AMS handles both colors in the same layers.

Print one cap first and check how tightly it fits on a switch stem before printing all three.
