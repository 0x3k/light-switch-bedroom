"""Bedroom light panel enclosure: a 3-key wedge with a front light bar.

Run:  uv run --python 3.12 --with build123d cad/panel.py
Out:  cad/out/print/*.stl   parts already oriented for printing
      cad/out/preview/*.stl parts in assembly position (used by render.py)
      cad/out/panel.step    the whole assembly, for other CAD tools

Assembly frame: x to the right, y from the front face (y=0) to the back,
z up from the desk (z=0). All sizes in mm.
"""

from math import cos, radians, sin
from pathlib import Path

from build123d import (
    Align,
    Axis,
    Box,
    Circle,
    Compound,
    Cone,
    Cylinder,
    Keep,
    Plane,
    Pos,
    Rectangle,
    RectangleRounded,
    Rot,
    SlotOverall,
    Vector,
    export_step,
    export_stl,
    extrude,
    loft,
)

# ---------------------------------------------------------------- parameters
# Keys (MX-style switches, 1u caps)
PITCH = 19.05          # key spacing
N_KEYS = 3
CAP = 18.2             # keycap footprint incl. a little tolerance
CAP_GAP = 1.1          # gap between a keycap and the well wall
SWITCH_CUT = 14.0      # MX plate cutout
PLATE_T = 1.5          # MX switches clip into a 1.5 mm plate
WELL_DEPTH = 5.0       # top surface down to the plate
WELL_WALL = 1.6
WELL_R = 2.0

# Body
W = 88.0               # width
L = 54.0               # length of the sloped top, front edge to back edge
TILT = 15.0            # top slope, degrees
HF = 30.0              # height of the front face
R_CORNER = 8.0         # plan-view corner radius
WALL = 2.4
TOP_SKIN = 2.4
TOP_CHAMFER = 1.2
BOTTOM_CHAMFER = 0.6
KEY_OFFSET = 0.0       # move the key row up (+) or down (-) the slope

# Bottom plate
BASE_T = 2.4
FIT = 0.25             # clearance between the bottom plate and the shell
COL_R = 3.5            # screw columns in the corners
INSERT_R = 2.1         # M3 heat-set insert hole (4.2 mm)
INSERT_DEPTH = 6.0
FOOT_R = 5.25          # 10 mm self-adhesive bumpers
FOOT_DEPTH = 0.6

# Front light bar
BAR_L = 56.0
BAR_H = 5.0
BAR_Z = 12.0           # height of the bar's center line
HOOD_IN_DEPTH = 7.0    # light box behind the bar
HOOD_WALL = 1.6
LED_HOLE_R = 2.55      # 5 mm LED
LED_DX = 15.0          # LEDs at x = +/- LED_DX
LED_BELOW_FLANGE = 7.6 # how far a 5 mm LED reaches below its flange

# NodeMCU v2 "Amica" board (NodeMCU DevKit 1.0 layout).
# Owner's clone, measured 2026-12-19: PCB 48.17 x 25.64 mm, 49.34 mm with the USB connector.
# Mounting holes from the official Gerbers (github.com/nodemcu/nodemcu-devkit-v1.0, V4 drill
# file): 4 x 2.92 mm, 43.69 x 20.83 mm between centers, centered on the PCB.
BOARD_L = 48.2
BOARD_W = 25.7
USB_OVERHANG = 1.2     # the connector sticks out past the PCB end
HOLE_DX = 43.69
HOLE_DY = 20.83
PCB_T = 1.6
PCB_Z = 9.5            # PCB underside above the bottom plate (header pins hang below)
PINS_BELOW = 8.5       # header plastic + pins under the PCB
PARTS_ABOVE = 3.5      # tallest parts on top of the PCB
BOARD_POST_R = 2.3     # posts under the mounting holes
BOARD_SCREW_R = 1.1    # pilot hole for M2.5 self-tapping screws
BOARD_SCREW_DEPTH = 6.0
WALL_GAP = 1.0         # board edge to the inner wall

# USB cable leaves through the right side wall
CABLE_SLOT_W = 5.0     # fits cables up to ~4.5 mm thick
USB_ABOVE_PCB = 1.4    # connector center above the PCB top
PLUG_LEN = 27.0        # micro-USB plug incl. its molded body (straight plug)

# MX switch envelope under the plate (housing + pins + solder joints)
SW_BELOW = 9.8
SW_BODY = 14.0

OUT = Path(__file__).parent / "out"

# ---------------------------------------------------------- derived geometry
t = radians(TILT)
D = L * cos(t)                         # depth
HB = HF + L * sin(t)                   # height of the back face
N_TOP = (0.0, -sin(t), cos(t))         # top face normal
UP_SLOPE = (0.0, cos(t), sin(t))       # in the top face, pointing to the back

WELL_W = (N_KEYS - 1) * PITCH + CAP + 2 * CAP_GAP
WELL_H = CAP + 2 * CAP_GAP

# Interior
IN_W = W - 2 * WALL
IN_D = D - 2 * WALL
COL_X = W / 2 - R_CORNER + 0.7          # near the corner arc centers, so the
COL_Y = (R_CORNER - 0.7, D - R_CORNER + 0.7)  # screw heads stay inside the plate

# Light hood, open toward the front wall
HOOD_Y0 = WALL + 0.3
HOOD_Y1 = HOOD_Y0 + HOOD_IN_DEPTH + HOOD_WALL
HOOD_L = BAR_L + 6.0
HOOD_IN_TOP = BAR_Z + BAR_H / 2 + LED_BELOW_FLANGE + 0.5   # LED tips stay above the bar
HOOD_TOP = HOOD_IN_TOP + HOOD_WALL

# Board, pushed to the left wall, USB end facing right
BOARD_X0 = -W / 2 + WALL + WALL_GAP
BOARD_Y0 = HOOD_Y1 + 1.0
HOLE_X0 = BOARD_X0 + (BOARD_L - HOLE_DX) / 2
HOLE_Y0 = BOARD_Y0 + (BOARD_W - HOLE_DY) / 2
PCB_Z0 = BASE_T + PCB_Z
CABLE_Y = BOARD_Y0 + BOARD_W / 2
CABLE_Z = PCB_Z0 + PCB_T + USB_ABOVE_PCB


def top_plane(offset: float = 0.0) -> Plane:
    """Plane in the sloped top face, centered on the key row.

    offset moves it along the face normal (+ = out of the body).
    """
    s = L / 2 + KEY_OFFSET
    origin = (
        UP_SLOPE[0] * s + N_TOP[0] * offset,
        UP_SLOPE[1] * s + N_TOP[1] * offset,
        HF + UP_SLOPE[2] * s + N_TOP[2] * offset,
    )
    return Plane(origin=origin, x_dir=(1, 0, 0), z_dir=N_TOP)


def slope_cut_plane(drop: float = 0.0) -> Plane:
    """The plane of the top face, moved `drop` mm into the body."""
    origin = (0.0, -N_TOP[1] * drop, HF - N_TOP[2] * drop)
    return Plane(origin=origin, x_dir=(1, 0, 0), z_dir=N_TOP)


def column_keepout(clearance: float):
    """The corner columns (and their wall fillers) grown by `clearance`,
    from the top of the bottom plate up. Bottom-plate parts stay out of it."""
    out = None
    for x in (-COL_X, COL_X):
        for y in COL_Y:
            sx, sy = (1 if x > 0 else -1), (1 if y > D / 2 else -1)
            col = Pos(x, y, BASE_T) * Cylinder(COL_R + clearance, HB, align=(Align.CENTER, Align.CENTER, Align.MIN))
            filler = Pos(x - sx * clearance, y - sy * clearance, BASE_T) * Box(
                COL_R + 10, COL_R + 10, HB, align=(Align.MIN if sx > 0 else Align.MAX, Align.MIN if sy > 0 else Align.MAX, Align.MIN)
            )
            out = (col + filler) if out is None else out + col + filler
    return out


def footprint(inset: float, z0: float, height: float):
    w, d, r = W - 2 * inset, D - 2 * inset, R_CORNER - inset
    return Pos(0, D / 2, z0) * extrude(RectangleRounded(w, d, r), height)


def edges_on_plane(shape, normal, tol=0.999):
    n = Vector(*normal)
    faces = [f for f in shape.faces() if f.normal_at().dot(n) > tol]
    return [e for f in faces for e in f.edges()]


# -------------------------------------------------------------------- shell
def make_shell():
    outer = footprint(0, 0, HB + 5).split(slope_cut_plane(), keep=Keep.BOTTOM)
    outer = outer.chamfer(TOP_CHAMFER, None, edges_on_plane(outer, N_TOP))
    outer = outer.chamfer(BOTTOM_CHAMFER, None, edges_on_plane(outer, (0, 0, -1)))
    solid_envelope = outer

    cavity = footprint(WALL, -1, HB + 5).split(slope_cut_plane(TOP_SKIN), keep=Keep.BOTTOM)
    shell = outer - cavity

    # Box around the key well, hanging from the top skin down to the plate.
    tp = top_plane()
    well_box = extrude(
        tp * RectangleRounded(WELL_W + 2 * WELL_WALL, WELL_H + 2 * WELL_WALL, WELL_R + WELL_WALL),
        -(WELL_DEPTH + PLATE_T),
    )
    shell = shell + well_box

    # Screw columns in the four corners, from the bottom plate up to the top skin.
    for x in (-COL_X, COL_X):
        for y in COL_Y:
            col = Pos(x, y, BASE_T) * Cylinder(COL_R, HB, align=(Align.CENTER, Align.CENTER, Align.MIN))
            # fill the corner between the column and the walls
            sx, sy = (1 if x > 0 else -1), (1 if y > D / 2 else -1)
            filler = Pos(x, y, BASE_T) * Box(
                COL_R + 10, COL_R + 10, HB, align=(Align.MIN if sx > 0 else Align.MAX, Align.MIN if sy > 0 else Align.MAX, Align.MIN)
            )
            shell = shell + ((col + filler) & solid_envelope)
            shell = shell - Pos(x, y, BASE_T - 0.01) * Cylinder(
                INSERT_R, INSERT_DEPTH, align=(Align.CENTER, Align.CENTER, Align.MIN)
            )

    # Key well and switch cutouts.
    well = extrude(top_plane(1.0) * RectangleRounded(WELL_W, WELL_H, WELL_R), -(WELL_DEPTH + 1.0))
    shell = shell - well
    rim = [e for e in edges_on_plane(shell, N_TOP) if _inside_well(e)]
    shell = shell.chamfer(0.6, None, rim)
    for i in range(N_KEYS):
        x = (i - (N_KEYS - 1) / 2) * PITCH
        cut = extrude(top_plane(1.0) * Pos(x, 0) * Rectangle(SWITCH_CUT, SWITCH_CUT), -(WELL_DEPTH + PLATE_T + 2.0))
        shell = shell - cut

    # Light bar window in the front face.
    shell = shell - bar_slot(-1.0, WALL + 2.0)

    # Cable slot in the right side wall, open to the bottom.
    side = Plane(origin=(W / 2 - WALL - 1.0, CABLE_Y, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    slot = extrude(side * Pos(0, (CABLE_Z - 1.0) / 2 - 0.5) * Rectangle(CABLE_SLOT_W, CABLE_Z + 1.0), WALL + 2.0)
    slot = slot + extrude(side * Pos(0, CABLE_Z) * Circle(CABLE_SLOT_W / 2), WALL + 2.0)
    shell = shell - slot
    return shell


def _inside_well(edge) -> bool:
    """True for the top-face edges that outline the key well."""
    c = edge.center()
    tp = top_plane()
    local = tp.to_local_coords(c)
    return abs(local.X) < WELL_W / 2 + 0.5 and abs(local.Y) < WELL_H / 2 + 0.5


def bar_slot(y0: float, depth: float, grow: float = 0.0):
    plane = Plane(origin=(0, y0, BAR_Z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return extrude(plane * SlotOverall(BAR_L + grow, BAR_H + grow), depth)


# ----------------------------------------------------------------- diffuser
def make_diffuser_inplace():
    """Fills the window exactly: load it as a second part of the shell (AMS)."""
    return bar_slot(0.0, WALL)


def make_diffuser_insert():
    """Loose insert for printing separately: push in from inside, dab of glue."""
    return bar_slot(0.0, WALL, grow=-0.3)


# ------------------------------------------------------------- bottom plate
def make_bottom():
    plate = footprint(WALL + FIT, 0, BASE_T)

    # Countersunk M3 screws into the column inserts, and bumper recesses.
    for x in (-COL_X, COL_X):
        for y in COL_Y:
            plate = plate - Pos(x, y, -0.01) * Cylinder(1.7, BASE_T + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
            plate = plate - Pos(x, y, -0.01) * Cone(3.3, 1.7, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x in (-W / 2 + 18, W / 2 - 18):
        for y in (13.0, D - 13.0):
            plate = plate - Pos(x, y, -0.01) * Cylinder(FOOT_R, FOOT_DEPTH + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Light hood behind the bar: back wall, end walls and a roof holding two LEDs.
    hood_outer = Pos(0, HOOD_Y0, BASE_T) * Box(HOOD_L, HOOD_Y1 - HOOD_Y0, HOOD_TOP - BASE_T, align=(Align.CENTER, Align.MIN, Align.MIN))
    hood_inner = Pos(0, HOOD_Y0 - 1, BASE_T - 0.01) * Box(
        HOOD_L - 2 * HOOD_WALL, HOOD_IN_DEPTH + 1, HOOD_IN_TOP - BASE_T + 0.01, align=(Align.CENTER, Align.MIN, Align.MIN)
    )
    hood = hood_outer - hood_inner
    led_y = HOOD_Y0 + HOOD_IN_DEPTH / 2
    for x in (-LED_DX, LED_DX):
        hood = hood - Pos(x, led_y, HOOD_IN_TOP - 1) * Cylinder(LED_HOLE_R, HOOD_WALL + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    plate = plate + hood

    # Four posts under the board's mounting holes; M2.5 self-tapping screws
    # go down through the holes into them.
    for hx in (HOLE_X0, HOLE_X0 + HOLE_DX):
        for hy in (HOLE_Y0, HOLE_Y0 + HOLE_DY):
            post = Pos(hx, hy, BASE_T) * Cylinder(BOARD_POST_R, PCB_Z, align=(Align.CENTER, Align.CENTER, Align.MIN))
            pilot = Pos(hx, hy, PCB_Z0 - BOARD_SCREW_DEPTH) * Cylinder(
                BOARD_SCREW_R, BOARD_SCREW_DEPTH + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN)
            )
            plate = plate + post - pilot

    # Keep the board posts and hood clear of the corner columns.
    plate = plate - column_keepout(0.4)

    # Tongue that closes the side slot under the cable.
    tongue_top = CABLE_Z - 2.2
    # Strain relief: cinch a small zip tie on the cable just inside the wall;
    # it cannot pass through the slot.
    x_in = W / 2 - WALL - FIT - 0.1
    tongue = Pos(x_in, CABLE_Y, 0) * Box(
        W / 2 - 0.05 - x_in, CABLE_SLOT_W - 2 * FIT, tongue_top, align=(Align.MIN, Align.CENTER, Align.MIN)
    )
    return plate + tongue


# ------------------------------------------------------ reference envelopes
def board_envelope():
    pcb = Pos(BOARD_X0, BOARD_Y0, PCB_Z0) * Box(BOARD_L, BOARD_W, PCB_T, align=(Align.MIN, Align.MIN, Align.MIN))
    parts = Pos(BOARD_X0 + 1, BOARD_Y0 + 1, PCB_Z0 + PCB_T) * Box(
        BOARD_L - 2, BOARD_W - 2, PARTS_ABOVE, align=(Align.MIN, Align.MIN, Align.MIN)
    )
    pins = Pos(BOARD_X0 + 5, BOARD_Y0 + 1, PCB_Z0 - PINS_BELOW) * Box(
        BOARD_L - 10, BOARD_W - 2, PINS_BELOW, align=(Align.MIN, Align.MIN, Align.MIN)
    )
    return pcb + parts + pins


def plug_envelope():
    x0 = BOARD_X0 + BOARD_L + USB_OVERHANG
    return Pos(x0, CABLE_Y, CABLE_Z) * Box(PLUG_LEN, 11.0, 8.0, align=(Align.MIN, Align.CENTER, Align.CENTER))


def switch_envelopes():
    out = []
    for i in range(N_KEYS):
        x = (i - (N_KEYS - 1) / 2) * PITCH
        below = extrude(
            top_plane(-(WELL_DEPTH + PLATE_T)) * Pos(x, 0) * Rectangle(SW_BODY, SW_BODY), -SW_BELOW
        )
        above = extrude(top_plane(-WELL_DEPTH) * Pos(x, 0) * Rectangle(15.6, 15.6), 6.6)
        out.append(below + above)
    return out


def keycaps():
    """Stand-in keycaps for the preview renders only."""
    caps = []
    rest = 6.6 + 0.6 - WELL_DEPTH   # cap skirt height above the top face
    for i in range(N_KEYS):
        x = (i - (N_KEYS - 1) / 2) * PITCH
        bottom = top_plane(rest) * Pos(x, 0) * RectangleRounded(18.0, 18.0, 1.5)
        top = top_plane(rest + 8.5) * Pos(x, 0) * RectangleRounded(13.0, 13.0, 2.0)
        caps.append(loft([bottom, top]))
    return caps


# ------------------------------------------------------------------- checks
def shell_print_location(shell):
    """Top face down on the bed (textured PEI) for the matte finish."""
    rot = Rot(X=180 - TILT)
    bb = (rot * shell).bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * rot


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "print").mkdir(exist_ok=True)
    (OUT / "preview").mkdir(exist_ok=True)

    shell = make_shell()
    bottom = make_bottom()
    diff_in = make_diffuser_inplace()
    diff_ins = make_diffuser_insert()
    caps = keycaps()
    switches = switch_envelopes()
    board = board_envelope()

    print(f"Size: {W:.1f} wide x {D:.1f} deep, {HF:.1f} high at the front, {HB:.1f} at the back")
    print(f"Key well: {WELL_W:.1f} x {WELL_H:.1f}, {WELL_DEPTH} deep")
    print(f"Board at x {BOARD_X0:.1f}..{BOARD_X0 + BOARD_L:.1f}, y {BOARD_Y0:.1f}..{BOARD_Y0 + BOARD_W:.1f}, PCB underside z {PCB_Z0:.1f}")
    print(f"Board screw posts at x {HOLE_X0:.2f} / {HOLE_X0 + HOLE_DX:.2f}, y {HOLE_Y0:.2f} / {HOLE_Y0 + HOLE_DY:.2f}")
    print(f"Cable slot center y {CABLE_Y:.1f}, z {CABLE_Z:.1f}; room for the plug: {W / 2 - WALL - (BOARD_X0 + BOARD_L + USB_OVERHANG):.1f} mm")
    sw_board = min(sw.distance_to(board) for sw in switches)
    sw_bottom = min(sw.distance_to(bottom) for sw in switches)
    plug_hit = (plug_envelope() & shell).volume
    board_shell = board.distance_to(shell)
    board_bottom = (board & bottom).volume
    print(f"Clearance switches -> board: {sw_board:.2f} mm")
    print(f"Clearance switches -> bottom plate parts: {sw_bottom:.2f} mm")
    print(f"Clearance board -> shell: {board_shell:.2f} mm")
    print(f"Board overlapping bottom plate parts: {board_bottom:.3f} mm3 (must be 0; the posts only touch the PCB)")
    print(f"Plug overlapping shell: {plug_hit:.3f} mm3 (must be 0)")
    print(f"Bottom plate overlapping shell: {(bottom & shell).volume:.3f} mm3 (must be 0)")
    print(f"Plug overlapping bottom plate: {(plug_envelope() & bottom).volume:.3f} mm3 (must be 0)")
    print(f"Hood top z {HOOD_TOP:.1f}; top skin above the hood: {shell_inner_z(HOOD_Y1):.1f}")

    loc = shell_print_location(shell)
    shell_p = loc * shell
    bed = sum(f.area for f in shell_p.faces() if f.center().Z < 0.01 and f.normal_at().Z < -0.99)
    print(f"Shell print orientation: {shell_p.bounding_box().size.Z:.1f} mm tall, {bed:.0f} mm2 on the bed")
    export_stl(shell_p, OUT / "print" / "shell.stl")
    export_stl(loc * diff_in, OUT / "print" / "diffuser_inplace.stl")
    export_stl(Rot(X=90) * diff_ins, OUT / "print" / "diffuser_insert.stl")
    export_stl(bottom, OUT / "print" / "bottom.stl")

    for name, shape in {
        "shell": shell,
        "bottom": bottom,
        "diffuser": diff_in,
        "board": board,
        **{f"cap{i + 1}": c for i, c in enumerate(caps)},
        **{f"switch{i + 1}": s for i, s in enumerate(switches)},
    }.items():
        export_stl(shape, OUT / "preview" / f"{name}.stl")

    shell.label, bottom.label, diff_in.label = "shell", "bottom", "diffuser"
    export_step(Compound(children=[shell, bottom, diff_in]), OUT / "panel.step")
    print("Wrote", OUT)


def shell_inner_z(y: float) -> float:
    """Height of the underside of the top skin at depth y."""
    return HF + y * sin(t) / cos(t) - TOP_SKIN / cos(t)


if __name__ == "__main__":
    main()
