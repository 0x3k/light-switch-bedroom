# /// script
# requires-python = ">=3.12"
# dependencies = ["pyvista>=0.44"]
# ///
"""Render preview images of the assembled panel.

Run after panel.py:  uv run cad/render.py
Writes docs/img/*.png
"""

import json
from pathlib import Path

import pyvista as pv

HERE = Path(__file__).parent
PREVIEW = HERE / "out" / "preview"
IMG = HERE.parent / "docs" / "img"

BODY = "#2b2b2e"
GLOW = "#ffe2bf"
BOTTOM = "#e8e6e1"


def load(name):
    return pv.read(PREVIEW / f"{name}.stl")


def scene(window=(1600, 1100)):
    pl = pv.Plotter(off_screen=True, window_size=window)
    pl.set_background("#f2f1ee")
    pl.enable_anti_aliasing("ssaa")
    return pl


def add_body(pl, opacity=1.0, caps=True):
    pl.add_mesh(load("shell"), color=BODY, specular=0.15, smooth_shading=False, opacity=opacity)
    pl.add_mesh(load("diffuser"), color=GLOW, ambient=0.9, diffuse=0.2)
    if caps:
        # Cap and icon colors, as panel.py wrote them.
        for key, cap in json.loads((PREVIEW / "caps.json").read_text()).items():
            pl.add_mesh(load(f"cap{key}_body"), color=cap["body"], specular=0.15)
            for part, color in cap["icon"].items():
                pl.add_mesh(load(f"cap{key}_{part}"), color=color, specular=0.1)


def front_three_quarter():
    pl = scene()
    add_body(pl)
    pl.camera_position = [(-120, -170, 150), (0, 26, 20), (0, 0, 1)]
    pl.camera.zoom(1.25)
    pl.screenshot(IMG / "panel_front.png")


def top_down():
    """Looking straight at the sloped top, as from the bed."""
    pl = scene((1400, 900))
    add_body(pl)
    pl.camera_position = [(0, -40, 230), (0, 26, 30), (0, 0.96, 0.26)]
    pl.camera.zoom(1.4)
    pl.screenshot(IMG / "panel_top.png")


def side():
    pl = scene((1400, 900))
    add_body(pl)
    pl.camera_position = [(-260, 26, 22), (0, 26, 22), (0, 0, 1)]
    pl.enable_parallel_projection()
    pl.camera.zoom(1.6)
    pl.screenshot(IMG / "panel_side.png")


def internals():
    pl = scene()
    add_body(pl, opacity=0.18, caps=False)
    pl.add_mesh(load("bottom"), color=BOTTOM, specular=0.1)
    pl.add_mesh(load("board"), color="#1f5fa8")
    for i in (1, 2, 3):
        pl.add_mesh(load(f"switch{i}"), color="#c0392b", opacity=0.8)
    pl.camera_position = [(140, -150, 170), (0, 26, 15), (0, 0, 1)]
    pl.camera.zoom(1.2)
    pl.screenshot(IMG / "panel_internals.png")


def bottom_part():
    pl = scene()
    pl.add_mesh(load("bottom"), color=BOTTOM, specular=0.1)
    pl.add_mesh(load("board"), color="#1f5fa8", opacity=0.5)
    pl.camera_position = [(110, -120, 140), (0, 26, 8), (0, 0, 1)]
    pl.camera.zoom(1.3)
    pl.screenshot(IMG / "panel_bottom_plate.png")


def shell_underside():
    pl = scene()
    pl.add_mesh(load("shell"), color="#5a5a60", specular=0.2)
    pl.add_mesh(load("diffuser"), color=GLOW, ambient=0.9, diffuse=0.2)
    pl.camera_position = [(90, -60, -150), (0, 26, 20), (0, 0, 1)]
    pl.camera.zoom(1.25)
    pl.screenshot(IMG / "panel_shell_underside.png")


if __name__ == "__main__":
    IMG.mkdir(parents=True, exist_ok=True)
    front_three_quarter()
    top_down()
    side()
    internals()
    bottom_part()
    shell_underside()
    print("Wrote", IMG)
