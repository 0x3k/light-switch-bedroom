"""Keycaps for the panel: flat-top 1u MX caps with an inlaid multi-color icon.

Each cap is the body plus one or more icon parts, cut LEGEND_DEPTH into the top
face. The caps print face down, so the icon is the first layers; Bambu Studio
gives each part its own filament.

Icons: SVGs in keycaps/icons/ on a 24-unit grid, drawn for this panel. Each
shape's class names the icon part it belongs to (one color per part); shapes
without a class go to the part "icon". Strokes are turned into outlines with
shapely, and filled shapes with stroke="none" keep their exact outline.
icon_feature_sizes() measures the result and panel.py checks it against
MIN_LINE and MIN_GAP.
"""

from math import atan, degrees
from pathlib import Path

import numpy as np
import svgelements as se
from build123d import Align, Box, Cylinder, Face, Plane, Pos, RectangleRounded, Rot, Wire, extrude
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

ICONS = Path(__file__).resolve().parent.parent / "keycaps" / "icons"

# ---------------------------------------------------------------- parameters
CAP_BASE = 18.0        # footprint at the skirt
CAP_TOP = 15.0         # flat top face
CAP_H = 7.5            # skirt bottom to top face
CAP_R_BASE = 3.0       # corner radius at the skirt (the taper makes the top corners 1.5)
CAP_WALL = 1.3
CAP_TOP_T = 1.8        # top thickness; the legend is cut into it
CAP_CHAMFER = 0.5      # top edge

LEGEND_DEPTH = 1.2     # deep enough that a light icon over a dark cap stays bright

# The icon is the first layers on the bed. For a 0.4 mm nozzle every white line
# and every dark gap is kept to two extrusion widths or more, so neither gets
# dropped by the slicer or smeared shut by first-layer squish.
MIN_LINE = 1.0         # narrowest line, mm
MIN_GAP = 1.0          # narrowest gap between lines, mm
MIN_MARGIN = 1.0       # icon to the edge of the flat top, mm
ICON_SIZE = 12.0       # the icon's 24-unit box, mm
ICON_LINE = 1.1        # stroke width, mm

# MX stem socket (cross sizes as in the KeyV2 library)
STEM_D = 5.5
STEM_DEPTH = 4.0
STEM_SLOP = 0.2        # printing tolerance; raise if the cap is too tight on the switch
CROSS_H = (4.03, 1.15) # horizontal tine: length, thickness
CROSS_V = (1.25, 4.23) # vertical tine: thickness, length

# Where the cap sits: MX stem top is 11.6 mm above the plate and the socket is
# STEM_DEPTH deep, so the skirt rests this far above the plate's top face.
SKIRT_ABOVE_PLATE = 11.6 - STEM_DEPTH
TRAVEL = 4.0

TAPER = degrees(atan((CAP_BASE - CAP_TOP) / 2 / CAP_H))


# --------------------------------------------------------------------- icons
# Parts that touch (e.g. the rainbow's bands) are sampled separately, so their
# shared edge can open a hairline gap. Each later part grows by this much into
# such gaps, then gives way to the parts before it.
_SEAM = 0.02


def icon_parts(name: str, size: float = ICON_SIZE, line: float = ICON_LINE):
    """{part: shapely polygons in mm}, centered on (0, 0), y up, in SVG order.
    The parts don't overlap."""
    stroke = line / (size / 24.0)    # in icon units
    svg = se.SVG.parse(str(ICONS / f"{name}.svg"))
    groups = {}
    for el in svg.elements():
        if not isinstance(el, se.Shape):
            continue
        geoms = groups.setdefault(el.values.get("class") or "icon", [])
        filled = str(el.values.get("fill", "none")).lower() not in ("none", "")
        stroked = str(el.values.get("stroke", "none")).lower() not in ("none", "")
        path = abs(se.Path(el))
        for sub in path.as_subpaths():
            sp = se.Path(sub)
            length = sp.length()
            if length == 0:
                continue
            pts = np.array(sp.npoint(np.linspace(0, 1, max(16, int(length / 0.05)))))
            closed = any(isinstance(seg, se.Close) for seg in sp)
            if closed and not np.allclose(pts[0], pts[-1]):
                pts = np.vstack([pts, pts[:1]])
            if stroked:
                centerline = LineString(pts)
                geoms.append(centerline.buffer(stroke / 2, cap_style="round", join_style="round", quad_segs=12))
            if filled and closed and len(pts) > 3:
                geoms.append(Polygon(pts).buffer(0))
    s = size / 24.0
    parts, taken = {}, None
    for part, geoms in groups.items():
        shape = unary_union(geoms).simplify(0.01)
        shape = affinity.translate(shape, -12, -12)
        shape = affinity.scale(shape, s, -s, origin=(0, 0))   # svg y points down
        if taken is not None:
            shape = shape.buffer(_SEAM, join_style="mitre").difference(taken)
        parts[part] = shape
        taken = shape if taken is None else unary_union([taken, shape])
    return parts


def icon_outline(name: str):
    """The whole icon, all parts together, as shapely polygons in mm."""
    return unary_union(list(icon_parts(name).values()))


def _pieces(geom):
    return [g for g in getattr(geom, "geoms", [geom]) if not g.is_empty]


# A sharp inside corner, e.g. where the lamp's stem meets the shade, always has a
# sliver narrower than any gap; the slicer just stops short of it. Slivers under
# this area are such corners, anything larger is a real channel.
_CORNER_AREA = 0.3


def _largest_sliver(sliver) -> float:
    return max((g.area for g in _pieces(sliver)), default=0.0)


def _narrowest(fits, lo: float = 0.2, hi: float = 3.0) -> float:
    """Largest width w in [lo, hi] with fits(w) true (fits is monotonic)."""
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fits(mid) else (lo, mid)
    return lo


def _narrowest_line(shape) -> float:
    # An opening of radius w/2 removes whatever is thinner than w.
    return _narrowest(lambda w: _largest_sliver(
        shape.difference(shape.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16))) < _CORNER_AREA)


def icon_feature_sizes(name: str):
    """(narrowest line, narrowest gap, margin to the flat top's edge), all in mm.
    Lines are measured per part (each color on its own); gaps and the margin on
    the whole icon, since only the cap's color shows between parts."""
    shape = icon_outline(name)
    line = min(_narrowest_line(part) for part in icon_parts(name).values())
    # Gaps: a closing of radius w/2 fills whatever is narrower than w.
    gap = _narrowest(lambda w: _largest_sliver(
        shape.buffer(w / 2, quad_segs=16).buffer(-w / 2, quad_segs=16).difference(shape)) < _CORNER_AREA)
    pieces = _pieces(shape)
    for i, a in enumerate(pieces):          # separate pieces (dots) exactly
        for b in pieces[i + 1:]:
            gap = min(gap, a.distance(b))
    minx, miny, maxx, maxy = shape.bounds
    flat = CAP_TOP / 2 - CAP_CHAMFER
    margin = min(flat - maxx, flat + minx, flat - maxy, flat + miny)
    return line, gap, margin


def _faces(shape):
    polys = list(shape.geoms) if isinstance(shape, MultiPolygon) else [shape]
    faces = []
    for p in polys:
        p = orient(p)     # counterclockwise outline, so the face points up
        outer = Wire.make_polygon([(x, y, 0) for x, y in p.exterior.coords[:-1]])
        inners = [Wire.make_polygon([(x, y, 0) for x, y in r.coords[:-1]]) for r in p.interiors]
        faces.append(Face(outer, inners))
    return faces


# ---------------------------------------------------------------------- caps
def _tapered(size: float, radius: float, z0: float, height: float):
    face = Plane.XY.offset(z0) * RectangleRounded(size, size, radius)
    return extrude(face, height, taper=TAPER)


def make_keycap(icon: str):
    """(body, {icon part: solid}) in cap coordinates: skirt bottom at z=0, top
    face at z=CAP_H, the icon's top pointing to +y."""
    outer = _tapered(CAP_BASE, CAP_R_BASE, 0, CAP_H)
    top_edges = [e for e in outer.edges() if abs(e.center().Z - CAP_H) < 1e-3]
    outer = outer.chamfer(CAP_CHAMFER, None, top_edges)

    inner_h = CAP_H - CAP_TOP_T
    cavity = _tapered(CAP_BASE - 2 * CAP_WALL, CAP_R_BASE - CAP_WALL, -0.01, inner_h + 0.01)

    post = Cylinder(STEM_D / 2, inner_h + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    cross = Pos(0, 0, -0.01) * (
        Box(CROSS_H[0] + STEM_SLOP, CROSS_H[1] + STEM_SLOP / 3, STEM_DEPTH + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
        + Box(CROSS_V[0] + STEM_SLOP / 3, CROSS_V[1] + STEM_SLOP, STEM_DEPTH + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )
    body = outer - cavity + (post - cross)

    def inlay(shape):
        solid = None
        for f in _faces(shape):
            piece = extrude(Plane.XY.offset(CAP_H - LEGEND_DEPTH) * f, LEGEND_DEPTH, dir=(0, 0, 1))
            solid = piece if solid is None else solid + piece
        return solid & outer

    legends = {part: inlay(shape) for part, shape in icon_parts(icon).items()}
    # One cut for the whole icon: cutting part by part leaves slivers where parts touch.
    return body - inlay(icon_outline(icon)), legends


def print_location():
    """Face down, turned 45 degrees: the first-layer lines then run parallel to
    the cap's edges, and the legend is printed first."""
    return Pos(0, 0, CAP_H) * Rot(Z=45) * Rot(X=180)
