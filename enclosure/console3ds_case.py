"""
Console3DS handheld enclosure - parametric model (CadQuery).

Layout (looking at the front):   [ joystick ]   [   3.2" screen   ]   [ X / Y A / B ]
The breadboard (ESP32 at its left end) lies flat on the back floor, under everything.

Outputs (in ./out):
  top_shell.step / .stl      face with screen window, click-in button sockets, joystick posts
  bottom_shell.step / .stl   breadboard tray with USB-C slot and screw wells
  assembly.step              both shells in place (open this in SolidWorks to look around)
  test_print / test_corner_top / test_corner_bottom .stl   small test pieces, print these FIRST

Run:   python console3ds_case.py
Edit the numbers in the PARAMETERS block, run again, and the STEP/STL files are regenerated.
All measurements (and what each one is used for) are in ..\\..\\parts_mesurements.txt
The engineering review this version fixes is in ..\\..\\design_review.txt (review 3 changes: see TODO.md here)

Axes: X = left/right, Y = up/down on the front, Z = thickness (Z = 0 is the back, Z = T is the face).
All sizes in mm.
"""
import os
import cadquery as cq

# ============================== PARAMETERS ==============================
# ---- Case ----
W = 206.0            # overall width
D = 86.0             # overall height (front view)
# T (thickness) and SPLIT_Z are computed at the end of this block from the breadboard + parts
R_CORNER = 22.0      # plan-view corner radius (rounded grips)
FRONT_CHAMFER = 1.5  # 45 deg chamfer on the front outer edge (prints cleaner than a fillet on the bed)
BACK_CHAMFER = 3.0   # 45 deg chamfer on the back outer edge (on the bed: a fillet there curls up, review 3)
WALL = 2.5           # side wall thickness
FACE_T = 2.5         # faceplate thickness
FLOOR_T = 2.5        # back floor thickness
LIP_H = 3.0          # alignment lip on the bottom shell (goes inside the top shell)
LIP_T = 1.4
LIP_LEAD = 0.5       # 45 deg chamfer on the lip's top outer edge so the shells slide together
FIT_CLR = 0.2        # clearance between the lip and the top shell's walls
LEDGE_H = 3.0        # ledge under the lip that ties it to the walls (its underside is a 45 deg staircase)

# ---- Case screws: 6 x M3x20 from the back, heads sit at the bottom of deep "wells" ----
BOSS_D = 7.0         # top-shell bosses
BOSS_D_BOT = 10.0    # bottom-shell bosses (wider: they hold the deep screw wells)
PILOT_D = 2.5        # M3 self-tap into plastic (2.5 = tighter grip, review 2 N-3)
PILOT_DEPTH = 9.0    # pilot hole depth in the top bosses
SCREW_D = 3.4        # clearance hole in the bottom shell
CBORE_D = 6.5        # screw-head well
CBORE_DEPTH = 18.0   # well depth -> M3x20 screws (about 5.5 mm of thread in the top boss)
WELL_CHAMFER = 0.5   # chamfer at each well mouth (bed side) against elephant foot
SACRIFICIAL = 0.2    # one thin layer over each screw hole (prints clean; poke it through with the screw/drill)
# corner bosses 14 from the ends, middle ones at +-34.5 (clear of the lip, the bay rim and the screen frame)
BOSSES = [(sx * (W / 2 - 14), sy * (D / 2 - 16)) for sx in (-1, 1) for sy in (-1, 1)] \
       + [(0, 34.5), (0, -34.5)]   # +-34.5: 0.89 clear of the lip (review 3, I2)

# ---- Screen: 3.2" ILI9341 SPI + XPT2046 touch, red PCB, landscape ----  (measured 2026-11-26)
SCR_CX, SCR_CY = 0.0, 0.0      # PCB centre on the case
SCR_PCB_X = 89.59              # PCB long side
SCR_PCB_Y = 55.03              # PCB short side
SCR_PCB_T = 2.0
SCR_GLASS_X = 77.53            # LCD glass (sits on the PCB, between the mounting holes)
SCR_GLASS_Y = 55.0
SCR_GLASS_H = 3.6              # LCD + touch layer stack, PCB front -> glass top
SCR_GLASS_GAP = 0.2            # glass stops this far under the face (screws pull the PCB onto the posts)
SCR_HOLE_D = 3.05              # 4 corner mounting holes
SCR_HOLE_INSET = 1.5 + SCR_HOLE_D / 2   # hole centre -> PCB edge (1.5 mm edge-to-edge)
SCR_POST_D = 5.0               # posts under the face that the PCB screws onto (must clear the glass)
SCR_PLUG_H = 18.11 - SCR_PCB_T # pins point straight out the back: PCB + header + wire plugs = 18.11 (measured)
SCR_BACK_CLR = SCR_PLUG_H + 2.0  # room behind the screen PCB (+2 so the plugs never touch)
SCR_ACTIVE_X = 64.8            # visible pixel area (3.2" 4:3 = 64.8 x 48.6)
SCR_ACTIVE_Y = 48.6
SCR_ACTIVE_OFF_X = 0.0         # assumed centred (owner: exact image position doesn't matter)
SCR_ACTIVE_OFF_Y = 0.0
SCR_WINDOW_MARGIN = 0.5        # window is this much bigger than the active area on each side
SCR_WINDOW_CHAMFER = 1.5       # bevel on the window so your finger reaches the touch edges
SCR_PCB_CLR = 1.0              # total clearance around the PCB in the corner frame
CRADLE_T = 1.6
CRADLE_LEG = 10.0

# ---- Buttons: Freenove 12x12 mm tactile switches + 10x10 caps, held by click-in sockets ----
BTN_CX = 73.0                  # cluster centre X (right side)
BTN_CY = 5.0                   # 5 mm above centre: where the thumb rests when holding the bottom corners
BTN_SPACING = 15.0             # centre of cluster -> centre of each button
BTN_CAP = 10.0                 # cap size (square, 3 mm tall)
BTN_HOLE_CLR = 0.8             # hole = cap + this
BTN_HOLE_R = 0.5               # hole corner radius (small, so square caps don't rub in the corners)
BTN_BODY = 12.0                # switch base 12 x 12 x 3.12
BTN_BASE_H = 3.12
BTN_TOTAL_H = 8.69             # switch base bottom -> top of cap (cap on, confirmed)
BTN_PROTRUDE = 1.5             # how far the caps stick out of the face
BTN_LEG_L = 4.0                # legs below the switch base (approx.)
BTN_LEG_PITCH = (12.5, 5.0)    # leg spacing: 12.5 across X (legs come out the +-X sides), 5 along Y
# socket (printed as part of the top shell)
SOCK_CLR = 0.15                # switch-to-tube clearance per side (tube inside = 12.3)
SOCK_WALL = 1.6
SOCK_LEG_GAP = 1.5             # the +-X walls (leg sides) stop this far above the base bottom
TAB_W = 7.0                    # snap tab width (on the +-Y sides, no legs there)
TAB_T = 0.8                    # snap tab thickness (0.8 is safe in PLA and PETG)
TAB_SLIT = 0.8                 # wide enough that a 0.4 nozzle does not web it shut
HOOK = 0.6                     # how far each hook sticks in under the switch base (0.45 overlap when centred)
HOOK_CATCH_CLR = 0.2           # hook catch is this far below the base bottom (room for the overhang to droop)
HOOK_LEN = 1.4                 # tube continues this far below the base bottom (hook height)
HOOK_RAMP_H = 1.0              # height of the lead-in ramp (0.6 over 1.0 = 31 deg: about half the push-in force)
TAB_RELIEF = 1.0               # pocket in the face underside around each tab root: makes the tab 1 mm longer
HOOK_W = 6.0
RING_TAB_GAP = 0.9             # stop ring is kept away from the tabs so they bend from the face
#  Nintendo layout: A right, B bottom, X top, Y left
BTN_POS = {"A": (BTN_SPACING, 0), "B": (0, -BTN_SPACING), "X": (0, BTN_SPACING), "Y": (-BTN_SPACING, 0)}

# ---- Joystick: Freenove PS2-style module ----  (measured 2026-11-26)
# Hole names + distances are as seen from the FRONT (stick facing you, normal position); the left holes
# are further in (pin-header end on the LEFT). Distances are hole EDGE -> PCB edge.
# The stick is in the middle of the 4 holes (confirmed).
JOY_PCB_L = 33.65              # long side (the user's left-right)
JOY_PCB_S = 25.85              # short side (the user's top-bottom)
JOY_HOLE_DIA = 3.5
JOY_HOLE_EDGES = {             # (from left or right edge, from top or bottom edge)
    "TL": (3.43, 1.77), "BL": (3.5, 2.2), "TR": (0.8, 1.5), "BR": (0.8, 2.0)}
# In the case the PCB is turned 90 deg (long side vertical) with the pin-header end at the BOTTOM.
JOY_CX = -73.0                 # stick centre on the case
JOY_CY = 5.0                   # 5 mm above centre (same reason as the buttons)
JOY_METAL_H = 11.52            # PCB top -> top of the metal housing
JOY_STICK_H = JOY_METAL_H + 18.0   # PCB top -> top of the black stick (black part is 18 above the metal)
JOY_BODY = 25.14               # overall size of the stick mechanism (for the fit check)
JOY_HOLE_D = 26.0              # opening in the face: the 19 mm stick passes through it, the 25 mm black cap is
                               # above the face. Must stay < 2 x (post distance from stick - JOY_POST_D/2) = 26.2
JOY_HOLE_CHAMFER = 1.0
JOY_FACE_ABOVE_PCB = 18.0      # face top -> joystick PCB top: face underside 4 above the metal, stick sticks out 11.5
JOY_POST_D = 5.5               # full round posts, one per hole (small enough to miss the header solder tips)
JOY_PILOT_D = 2.5              # M3x8 self-tap
JOY_BACK_CLR = 5.0             # behind the PCB: the bent header + plugs lie flat (they stick out past the PCB end)
JOY_PLUG_OUT = 16.0            # header + wire plugs past the PCB end (est., checked against the walls)

# ---- USB-C slot for the ESP32 cable (bottom edge of the case, left end, across the split line) ----
# The ESP32 board lies across the left end of the breadboard (28 mm); its USB-C port is on the
# board's side edge, in the middle of those 28 mm -> it faces the case's bottom edge (-Y).
ESP_W = 28.0               # ESP32 board width along the breadboard
USB_ABOVE_BB_BOTTOM = (25.0 + 28.0) / 2   # breadboard bottom -> USB-C port: metal bottom at 25, top at 28
USB_W = 15.0               # slot is big enough for the plug's plastic overmold to go in
USB_H = 11.0

# ---- Breadboard (ESP32 + all wiring), lies flat on the back floor ----  (measured 2026-11-26)
BB_L = 163.89              # length (ESP32 included)
BB_W = 54.8                # width (the ESP32 part that sticks out to 57.08 is ABOVE the rim, no cut-out needed)
BB_H = 28.0                # height including the ESP32 (= top of the USB-C port); wires must stay under this
BB_CLR = 0.5               # clearance on each side across the width (snug, so it can't move)
BB_CLR_L = 0.75            # clearance at each end
BB_RIM_H = 6.0             # low wall around the breadboard (it's also stuck down with its adhesive back)
BB_RIM_T = 1.6
BB_GAP = 2.0               # space between the top of the breadboard stuff and the parts above

# ---- Thickness: breadboard at the back + the deepest part hanging under the face ----
BTN_DEPTH = (BTN_TOTAL_H - BTN_PROTRUDE) + 14.0 + 2.0     # switch + wire plug pushed on the legs + margin
FACE_DEPTH = max(FACE_T + SCR_GLASS_GAP + SCR_GLASS_H + SCR_PCB_T + SCR_BACK_CLR,   # screen + its plugs
                 JOY_FACE_ABOVE_PCB + 1.6 + JOY_BACK_CLR,                            # joystick + its header
                 BTN_DEPTH)                                                          # buttons + plugs
T = round(FLOOR_T + BB_H + BB_GAP + FACE_DEPTH, 1)
SPLIT_Z = FLOOR_T + BB_H + BB_GAP   # bottom shell = breadboard tray, top shell = face + all the parts
# =======================================================================

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
FACE_UNDER = T - FACE_T


def rrect(w, d, r, h, z0=0.0, cx=0.0, cy=0.0):
    return (cq.Workplane("XY").workplane(offset=z0).center(cx, cy)
            .sketch().rect(w, d).vertices().fillet(r).finalize().extrude(h))


def box(sx, sy, sz, x, y, z0):
    return cq.Workplane("XY").box(sx, sy, sz, centered=(True, True, False)).translate((x, y, z0))


def cyl(d, h, x, y, z0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(h)


def bevel_cut(w, d, chamfer, x, y):
    """Frustum that bevels the outside edge of a w x d opening in the face."""
    e = 0.5
    return (cq.Workplane("XY").workplane(offset=T - chamfer).center(x, y).rect(w, d)
            .workplane(offset=chamfer + e).rect(w + 2 * (chamfer + e), d + 2 * (chamfer + e)).loft())


def cone_cut(d, chamfer, x, y):
    e = 0.5
    return (cq.Workplane("XY").workplane(offset=T - chamfer).center(x, y).circle(d / 2)
            .workplane(offset=chamfer + e).circle(d / 2 + chamfer + e).loft())


# ---- joystick hole positions on the case ----
def _joy_hole_uv(name):
    """Hole centre in the PCB frame as seen from the front (stick side): u = long side, + to the right;
    v = short side, + to the top."""
    de, dv = JOY_HOLE_EDGES[name]
    r = JOY_HOLE_DIA / 2
    u = (-JOY_PCB_L / 2 + de + r) if name[1] == "L" else (JOY_PCB_L / 2 - de - r)
    v = (JOY_PCB_S / 2 - dv - r) if name[0] == "T" else (-JOY_PCB_S / 2 + dv + r)
    return u, v


_uv = {n: _joy_hole_uv(n) for n in JOY_HOLE_EDGES}
# the stick is assumed to be in the middle of the 4 holes
JOY_STICK_UV = (sum(u for u, _ in _uv.values()) / 4, sum(v for _, v in _uv.values()) / 4)


def joy_to_case(u, v):
    """Front-view PCB frame -> case. Turned 90 deg counter-clockwise: the header end (left, -u) goes to the bottom (-Y)."""
    du, dv = u - JOY_STICK_UV[0], v - JOY_STICK_UV[1]
    return JOY_CX - dv, JOY_CY + du


JOY_HOLES = {n: joy_to_case(*uv) for n, uv in _uv.items()}
JOY_PCB_CENTRE = joy_to_case(0.0, 0.0)
JOY_HEADER_END_Y = joy_to_case(-JOY_PCB_L / 2, 0.0)[1]

# ---------------- Base body ----------------
body = rrect(W, D, R_CORNER, T)
body = body.faces(">Z").edges().chamfer(FRONT_CHAMFER).faces("<Z").edges().chamfer(BACK_CHAMFER)
inner = rrect(W - 2 * WALL, D - 2 * WALL, R_CORNER - WALL, T - FLOOR_T - FACE_T, FLOOR_T)
body = body.cut(inner)

top = body.intersect(box(W + 10, D + 10, T + 5 - SPLIT_Z, 0, 0, SPLIT_Z))
bottom = body.intersect(box(W + 10, D + 10, SPLIT_Z + 5, 0, 0, -5))

# ---------------- TOP SHELL ----------------
# screen window
wx = SCR_CX + SCR_ACTIVE_OFF_X
wy = SCR_CY + SCR_ACTIVE_OFF_Y
ww = SCR_ACTIVE_X + 2 * SCR_WINDOW_MARGIN
wd = SCR_ACTIVE_Y + 2 * SCR_WINDOW_MARGIN
top = top.cut(box(ww, wd, FACE_T + 2, wx, wy, FACE_UNDER - 1))
top = top.cut(bevel_cut(ww, wd, SCR_WINDOW_CHAMFER, wx, wy))

# screen mounting posts: M3x6 screws from behind, through the PCB corner holes
scr_pcb_top = FACE_UNDER - SCR_GLASS_GAP - SCR_GLASS_H
for sx in (-1, 1):
    for sy in (-1, 1):
        x = SCR_CX + sx * (SCR_PCB_X / 2 - SCR_HOLE_INSET)
        y = SCR_CY + sy * (SCR_PCB_Y / 2 - SCR_HOLE_INSET)
        top = top.union(cyl(SCR_POST_D, FACE_UNDER - scr_pcb_top + 0.1, x, y, scr_pcb_top))
        top = top.cut(cyl(PILOT_D, SCR_GLASS_H + SCR_GLASS_GAP + 1.5, x, y, scr_pcb_top - 0.1))

# screen corner frame (locates the PCB edges)
cr_h = SCR_GLASS_GAP + SCR_GLASS_H + SCR_PCB_T
px = SCR_PCB_X + SCR_PCB_CLR
py = SCR_PCB_Y + SCR_PCB_CLR
frame = box(px + 2 * CRADLE_T, py + 2 * CRADLE_T, cr_h + 0.1, SCR_CX, SCR_CY, FACE_UNDER - cr_h) \
    .cut(box(px, py, cr_h + 1, SCR_CX, SCR_CY, FACE_UNDER - cr_h - 0.5))
corners = None
for sx in (-1, 1):
    for sy in (-1, 1):
        s = CRADLE_LEG + CRADLE_T
        b = box(s, s, cr_h + 0.1,
                SCR_CX + sx * (px / 2 + CRADLE_T - s / 2), SCR_CY + sy * (py / 2 + CRADLE_T - s / 2),
                FACE_UNDER - cr_h)
        corners = b if corners is None else corners.union(b)
top = top.union(frame.intersect(corners))

# button sockets: the switch is pushed in from the back and clicks behind 2 hooks.
#   - stop ring under the face, on the 2 leg sides: the switch base presses against it (no rattle)
#   - +-X walls (leg sides) stop above the legs, +-Y walls carry the flexible snap tabs
#   - the tabs start TAB_RELIEF up inside the face (pocket around the root) so they bend less (review 3)
btn_base_z = T + BTN_PROTRUDE - BTN_TOTAL_H          # bottom of the switch base
btn_base_top = btn_base_z + BTN_BASE_H
ring_t = FACE_UNDER - btn_base_top                   # = gap between the switch base and the face
sock_in = BTN_BODY + 2 * SOCK_CLR
sock_out = sock_in + 2 * SOCK_WALL
tube_bot = btn_base_z - HOOK_LEN
hole = BTN_CAP + BTN_HOLE_CLR


def button_socket(x, y, catch_clr=HOOK_CATCH_CLR, tab_t=TAB_T):
    hw = sock_in / 2
    # stop ring (kept RING_TAB_GAP away from the tab walls so the tabs bend from the face)
    ring = box(sock_in + 0.02, sock_in - 2 * RING_TAB_GAP, ring_t + 0.1, x, y, btn_base_top) \
        .cut(box(hole, hole, ring_t + 1, x, y, btn_base_top - 0.5))
    s = ring
    # leg-side walls (+-X): only from the face down to SOCK_LEG_GAP above the base bottom
    leg_h = FACE_UNDER - (btn_base_z + SOCK_LEG_GAP)
    for sx in (-1, 1):
        s = s.union(box(SOCK_WALL, sock_out, leg_h + 0.1, x + sx * (hw + SOCK_WALL / 2), y, btn_base_z + SOCK_LEG_GAP))
    # tab-side walls (+-Y): full length down to tube_bot, with 2 slits making a thin flexible tab
    tab_h = FACE_UNDER - tube_bot
    for sy in (-1, 1):
        wy_ = y + sy * (hw + SOCK_WALL / 2)
        s = s.union(box(sock_out, SOCK_WALL, tab_h + 0.1, x, wy_, tube_bot))
        for k in (-1, 1):   # slits up to the face
            s = s.cut(box(TAB_SLIT, SOCK_WALL + 0.2, tab_h + 0.2, x + k * (TAB_W / 2 + TAB_SLIT / 2), wy_, tube_bot - 0.1))
        # thin the tab from the outside: tab_t left on the inside
        s = s.cut(box(TAB_W, SOCK_WALL - tab_t + 0.1, tab_h + 0.2, x, y + sy * (hw + tab_t + (SOCK_WALL - tab_t) / 2 + 0.05),
                      tube_bot - 0.1))
        # hook: flat catch on top (under the switch base), ramp of HOOK_RAMP_H at the bottom so the switch
        # pushes it open gently
        z_catch = btn_base_z - catch_clr
        inner_y = y + sy * hw            # inside face of the tab
        L = z_catch - tube_bot
        prof = [(0.1, 0), (-HOOK, 0), (-HOOK, -(L - HOOK_RAMP_H)), (0, -L), (0.1, -L)]  # 0.1 into the tab so it fuses
        hook_ = (cq.Workplane("YZ").polyline([(sy * p[0], p[1]) for p in prof]).close()
                 .extrude(HOOK_W / 2, both=True).translate((x, inner_y, z_catch)))
        s = s.union(hook_)
    return s


def tab_relief(x, y, tab_t=TAB_T):
    """Pocket TAB_RELIEF deep in the face underside around both tab roots, with the tabs carried up into it."""
    hw = sock_in / 2
    cut, keep = None, None
    for sy in (-1, 1):
        y_in, y_out = hw - RING_TAB_GAP, hw + SOCK_WALL          # from the ring edge to the outside of the wall
        c = box(TAB_W + 2 * TAB_SLIT, y_out - y_in, TAB_RELIEF + 0.1, x, y + sy * (y_in + y_out) / 2,
                FACE_UNDER - 0.1)
        k = box(TAB_W, tab_t, TAB_RELIEF + 0.2, x, y + sy * (hw + tab_t / 2), FACE_UNDER - 0.1)
        cut = c if cut is None else cut.union(c)
        keep = k if keep is None else keep.union(k)
    return cut, keep


def add_buttons(shape, variants=None):
    """variants: {"A": dict(catch_clr=..., tab_t=...), ...} for the test print sweep."""
    for name, (bx, by) in BTN_POS.items():
        x, y = BTN_CX + bx, BTN_CY + by
        kw = (variants or {}).get(name, {})
        cut, keep = tab_relief(x, y, kw.get("tab_t", TAB_T))
        shape = shape.cut(cut).union(keep)
        shape = shape.union(button_socket(x, y, **kw))
        shape = shape.cut(rrect(hole, hole, BTN_HOLE_R, FACE_T + 2, FACE_UNDER - 1, x, y))
        shape = shape.cut(bevel_cut(hole, hole, 0.6, x, y))
    return shape

# joystick opening + 4 full round posts at the measured holes (M3x8 from behind)
top = top.cut(cyl(JOY_HOLE_D, FACE_T + 2, JOY_CX, JOY_CY, FACE_UNDER - 1))
top = top.cut(cone_cut(JOY_HOLE_D, JOY_HOLE_CHAMFER, JOY_CX, JOY_CY))
joy_pcb_top = T - JOY_FACE_ABOVE_PCB
for (x, y) in JOY_HOLES.values():
    top = top.union(cyl(JOY_POST_D, FACE_UNDER - joy_pcb_top + 0.1, x, y, joy_pcb_top))
    top = top.cut(cyl(JOY_PILOT_D, 8.0, x, y, joy_pcb_top - 0.1))

# screw bosses (top half)
for (x, y) in BOSSES:
    top = top.union(cyl(BOSS_D, FACE_UNDER - SPLIT_Z + 0.1, x, y, SPLIT_Z))
    top = top.cut(cyl(PILOT_D, min(PILOT_DEPTH, FACE_UNDER - SPLIT_Z - 0.5), x, y, SPLIT_Z - 0.1))

# ---------------- BOTTOM SHELL ----------------
lip_o = rrect(W - 2 * WALL - 2 * FIT_CLR, D - 2 * WALL - 2 * FIT_CLR, R_CORNER - WALL - FIT_CLR, LIP_H, SPLIT_Z)
lip_o = lip_o.faces(">Z").edges().chamfer(LIP_LEAD)     # lead-in: the top shell slides on easily
lip_in_w, lip_in_d = W - 2 * WALL - 2 * FIT_CLR - 2 * LIP_T, D - 2 * WALL - 2 * FIT_CLR - 2 * LIP_T
lip_in_r = R_CORNER - WALL - FIT_CLR - LIP_T
lip_i = rrect(lip_in_w, lip_in_d, lip_in_r, LIP_H + 5, SPLIT_Z - LEDGE_H - 0.5)
# ledge below the split ties the lip to the walls; its underside steps in 0.3 per 0.3 (= 45 deg, no sagging)
ledge = rrect(W - 2 * WALL + 0.4, D - 2 * WALL + 0.4, R_CORNER - WALL + 0.2, LEDGE_H, SPLIT_Z - LEDGE_H)
ledge_w = FIT_CLR + LIP_T          # how far the ledge sticks out from the wall
n_steps = int(round(ledge_w / 0.3))
void = lip_i
for i in range(n_steps + 1):
    inset = ledge_w * (1 - i / n_steps)        # i = 0 -> wall inside (fully open), last -> lip inside
    void = void.union(rrect(lip_in_w + 2 * inset, lip_in_d + 2 * inset, lip_in_r + inset,
                            0.5 + ledge_w * i / n_steps + 0.01, SPLIT_Z - LEDGE_H - 0.5))
bottom = bottom.union(lip_o.union(ledge).cut(void))

for (x, y) in BOSSES:
    bottom = bottom.union(cyl(BOSS_D_BOT, SPLIT_Z - FLOOR_T + 0.1, x, y, FLOOR_T - 0.1))
    bottom = bottom.cut(cyl(CBORE_D, CBORE_DEPTH + 1, x, y, -1))                                   # screw well
    bottom = bottom.cut(cq.Workplane("XY").workplane(offset=-0.01).center(x, y)                    # mouth chamfer
                        .circle(CBORE_D / 2 + WELL_CHAMFER + 0.01).workplane(offset=WELL_CHAMFER + 0.01)
                        .circle(CBORE_D / 2).loft())
    bottom = bottom.cut(cyl(SCREW_D, SPLIT_Z + 2, x, y, CBORE_DEPTH + SACRIFICIAL))                # screw hole

# breadboard bay: low wall around the breadboard on the floor (plain rectangle)
bb_in_x, bb_in_y = BB_L + 2 * BB_CLR_L, BB_W + 2 * BB_CLR
rim = box(bb_in_x + 2 * BB_RIM_T, bb_in_y + 2 * BB_RIM_T, BB_RIM_H + 0.1, 0, 0, FLOOR_T - 0.1) \
    .cut(box(bb_in_x, bb_in_y, BB_RIM_H + 1, 0, 0, FLOOR_T - 0.5))
bottom = bottom.union(rim)
# bottom bosses may touch the rim from outside, but nothing may enter the bay
bottom = bottom.cut(box(bb_in_x, bb_in_y, BB_H, 0, 0, FLOOR_T))

USB_X = -BB_L / 2 + ESP_W / 2
USB_ZC = FLOOR_T + USB_ABOVE_BB_BOTTOM
usb = box(USB_W, WALL * 4, USB_H, USB_X, -(D / 2 - WALL / 2), USB_ZC - USB_H / 2).edges("|Y").fillet(2.0)
bottom = bottom.cut(usb)
# no thin lip strip bridging over the slot: cut the lip (and ledge) away above it
lip_band = FIT_CLR + LIP_T + 0.4
bottom = bottom.cut(box(USB_W, lip_band, SPLIT_Z + LIP_H + 1 - (USB_ZC + USB_H / 2 - 0.1),
                        USB_X, -(D / 2 - WALL - lip_band / 2 + 0.2), USB_ZC + USB_H / 2 - 0.1))
top = top.cut(usb)   # the port is right at the split line, so the slot goes into both shells

# buttons last, so the test print can get its own socket variants
top_no_btn = top
top = add_buttons(top_no_btn)
# test print: the 4 sockets are a small sweep (as seen from the front): X/Y/A = hook catch 0.1/0.2/0.3,
# B = catch 0.2 with thinner 0.7 tabs. The real top shell uses the PARAMETERS values everywhere.
BTN_TEST_VARIANTS = {"X": dict(catch_clr=0.1), "Y": dict(catch_clr=0.2), "A": dict(catch_clr=0.3),
                     "B": dict(catch_clr=0.2, tab_t=0.7)}
top_test = add_buttons(top_no_btn, BTN_TEST_VARIANTS)

# ---------------- Export ----------------
os.makedirs(OUT, exist_ok=True)
for old in ("button_plate.step", "button_plate.stl"):      # the plate was replaced by the sockets
    if os.path.exists(os.path.join(OUT, old)):
        os.remove(os.path.join(OUT, old))
parts = {
    "top_shell": top.rotate((0, 0, 0), (0, 1, 0), 180).translate((0, 0, T)),   # print face-down
    "bottom_shell": bottom,
}
for name, shape in parts.items():
    cq.exporters.export(shape, os.path.join(OUT, name + ".step"))
    cq.exporters.export(shape, os.path.join(OUT, name + ".stl"), tolerance=0.02, angularTolerance=0.1)

# Test prints (printed BEFORE the 6-8 h shells), in the same material + settings as the real case.
#  test_print.stl          3 face pieces, face-down: buttons (4 sockets), joystick (4 posts + opening),
#                          screen (window + 4 posts + corner frame)
#  test_corner_top.stl     bottom-left corner of the TOP shell, face-down
#  test_corner_bottom.stl  bottom-left corner of the BOTTOM shell, floor-down
#                          -> together: lip fit, 1 case screw (M3x20) in its well, staircase ledge, USB-C slot
no_bosses = None
for (bx_, by_) in BOSSES:     # keep the half-cut case bosses out of the face pieces
    c = cyl(BOSS_D + 2, T + 10, bx_, by_, -5)
    no_bosses = c if no_bosses is None else no_bosses.union(c)
test_regions = {
    "buttons": box(50, 50, T - tube_bot + 2, BTN_CX, BTN_CY, tube_bot - 1),
    "joystick": box(40, 46, T - joy_pcb_top + 2, JOY_CX, JOY_CY, joy_pcb_top - 1),
    "screen": box(SCR_PCB_X + 6, SCR_PCB_Y + 6, cr_h + FACE_T + 2, SCR_CX, SCR_CY, FACE_UNDER - cr_h - 1),
}
test = None
for name, region in test_regions.items():
    piece = top_test.intersect(region.cut(no_bosses))
    test = piece if test is None else test.union(piece)
face_down = lambda shape: shape.rotate((0, 0, 0), (0, 1, 0), 180).translate((0, 0, T))
cq.exporters.export(face_down(test), os.path.join(OUT, "test_print.stl"), tolerance=0.02, angularTolerance=0.1)
cq.exporters.export(face_down(test), os.path.join(OUT, "test_print.step"))
corner = box(46, 30, T + 10, -80, -D / 2 + 15, -5)     # bottom-left corner: boss (-89,-27), lip, USB slot
corner_top, corner_bot = top.intersect(corner), bottom.intersect(corner)
cq.exporters.export(face_down(corner_top), os.path.join(OUT, "test_corner_top.stl"), tolerance=0.02, angularTolerance=0.1)
cq.exporters.export(corner_bot, os.path.join(OUT, "test_corner_bottom.stl"), tolerance=0.02, angularTolerance=0.1)

asm = cq.Assembly(name="Console3DS")
asm.add(bottom, name="bottom_shell", color=cq.Color(0.25, 0.25, 0.3))
asm.add(top, name="top_shell", color=cq.Color(0.85, 0.85, 0.9))
asm.export(os.path.join(OUT, "assembly.step"))

case_screw_max = (SPLIT_Z + min(PILOT_DEPTH, FACE_UNDER - SPLIT_Z - 0.5)) - CBORE_DEPTH - 0.5
print(f"Case {W} x {D} x {T} mm   -> files in {OUT}")
print(f"Split at Z={SPLIT_Z}, joystick PCB top at Z={joy_pcb_top:.1f}, screen PCB back at "
      f"Z={scr_pcb_top - SCR_PCB_T:.1f}, switch base at Z={btn_base_z:.2f} (stop ring {ring_t:.2f} thick)")
print(f"Stick sticks out {JOY_STICK_H - JOY_FACE_ABOVE_PCB:.1f} mm, caps stick out {BTN_PROTRUDE:.1f} mm")
print("Joystick holes on the case: " + ", ".join(f"{n}=({x:.2f},{y:.2f})" for n, (x, y) in JOY_HOLES.items()))
print(f"USB-C slot centre at Z={USB_ZC:.1f}, X={USB_X:.1f}")
print(f"Breadboard bay {bb_in_x:.1f} x {bb_in_y:.1f} mm, breadboard top at Z={FLOOR_T + BB_H:.1f}")
print(f"Screws: 6 x M3x20 case (max {case_screw_max:.1f} long), 4 x M3x8 joystick, 4 x M3x6 screen")
