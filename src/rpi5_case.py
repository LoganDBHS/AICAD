from build123d import *
from ocp_vscode import show

# ============================================================
# Raspberry Pi 5 Case (Bottom Tray + Lid)
#
# Board: 85 x 56 x 1.4 mm
# Orientation: X = 85mm (long), Y = 56mm (short), Z = height
# Left edge (X-neg):  USB-C, HDMI x2, power button
# Right edge (X-pos): Ethernet, USB 2.0, USB 3.0
# Bottom edge (Y-neg): microSD
# Top edge (Y-pos):   GPIO, CSI/DSI
# ============================================================

# --- Board ---
BRD_L, BRD_W, BRD_T = 85.0, 56.0, 1.4

# --- Case parameters ---
WALL     = 2.0    # wall thickness
TOL      = 0.3    # clearance around board
PTOL     = 0.5    # extra tolerance per side on port cutouts
FLOOR    = 2.0    # floor / ceiling thickness
STANDOFF = 3.5    # standoff height (clears bottom components + microSD)
LIP_H    = 1.5    # lid lip insertion depth
LIP_W    = 1.5    # lid lip wall thickness
LID_GAP  = 0.2    # lid fitting clearance

# --- Derived ---
IL = BRD_L + 2 * TOL            # inner cavity length
IW = BRD_W + 2 * TOL            # inner cavity width
OL = IL + 2 * WALL              # outer length  (~89.6)
OW = IW + 2 * WALL              # outer width   (~60.6)
TRAY_H = FLOOR + STANDOFF + BRD_T + 17.5   # ~26.4 (clears USB stacked ports)

# Z references
PCB_Z   = FLOOR + STANDOFF      # PCB bottom surface
PCB_TOP = PCB_Z + BRD_T         # PCB top surface

# Convert board coordinate to case coordinate (case centered at XY origin)
def bc(bx, by):
    return (bx - BRD_L / 2, by - BRD_W / 2)


# ============================================================
#  BOTTOM TRAY
# ============================================================

# Outer shell
tray = Pos(0, 0, TRAY_H / 2) * Box(OL, OW, TRAY_H)

# Hollow out from floor level upward (open top)
tray -= Pos(0, 0, FLOOR + (TRAY_H - FLOOR + 1) / 2) * Box(IL, IW, TRAY_H - FLOOR + 1)

# Mounting standoffs + screw holes (M2.5)
for mx, my in [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]:
    cx, cy = bc(mx, my)
    # Solid standoff
    tray += Pos(cx, cy, FLOOR + STANDOFF / 2) * Cylinder(3.0, STANDOFF)
    # Screw hole through floor + standoff
    tray -= Pos(cx, cy, (FLOOR + STANDOFF) / 2) * Cylinder(1.35, FLOOR + STANDOFF + 0.2)

# --- Port cutouts ---
CUT = WALL + 2   # cut-through depth (oversize to fully penetrate wall)

# LEFT WALL (X-negative): USB-C, Micro-HDMI x2, Power button
LX = -OL / 2 + WALL / 2

left_ports = [
    # (board_y_center, width, height)
    (7.7,  10.0, 5.0),   # USB-C power
    (18.4,  8.0, 4.5),   # Micro-HDMI 0
    (32.0,  8.0, 4.5),   # Micro-HDMI 1
    (42.8,  5.0, 5.0),   # Power button
]
for by, pw, ph in left_ports:
    _, py = bc(0, by)
    pz = PCB_Z - 0.3 + ph / 2
    tray -= Pos(LX, py, pz) * Box(CUT, pw + 2 * PTOL, ph + 2 * PTOL)

# RIGHT WALL (X-positive): Ethernet, USB 2.0 (stacked), USB 3.0 (stacked)
RX = OL / 2 - WALL / 2

right_ports = [
    # (board_y_center, width, height)
    (10.25, 17.0, 15.0),  # Ethernet RJ45
    (29.0,  15.0, 17.0),  # USB 2.0 stacked pair
    (45.0,  15.0, 17.0),  # USB 3.0 stacked pair
]
for by, pw, ph in right_ports:
    _, py = bc(0, by)
    pz = PCB_Z - 0.5 + ph / 2
    tray -= Pos(RX, py, pz) * Box(CUT, pw + 2 * PTOL, ph + 2 * PTOL)

# BOTTOM WALL (Y-negative): microSD card slot
sd_x, _ = bc(24.5, 0)
tray -= Pos(sd_x, -OW / 2 + WALL / 2, PCB_Z - 1.75) * Box(14.0, CUT, 3.5 + 2 * PTOL)

# TOP WALL (Y-positive): GPIO 40-pin header
g1x, _ = bc(28, 0)
g2x, _ = bc(81, 0)
GPIO_L  = g2x - g1x
GPIO_CX = (g1x + g2x) / 2
tray -= Pos(GPIO_CX, OW / 2 - WALL / 2, PCB_TOP + 5.0) * Box(
    GPIO_L + 2 * PTOL, CUT, 10.0 + PTOL
)

# TOP WALL: CSI / DSI camera & display flat-flex cable slots
for csi_bx in [41, 58]:
    cx, _ = bc(csi_bx, 0)
    tray -= Pos(cx, OW / 2 - WALL / 2, PCB_TOP + 2.0) * Box(13.0, CUT, 4.0)

# Round the outer vertical edges
try:
    long_z = [e for e in tray.edges() if e.length > TRAY_H - 1 and abs(e.direction().Z) > 0.9]
    if len(long_z) >= 4:
        tray = fillet(long_z[:4], radius=3.0)
except Exception:
    pass  # skip fillet if geometry doesn't cooperate


# ============================================================
#  LID
# ============================================================

# Top plate
lid = Pos(0, 0, FLOOR / 2) * Box(OL, OW, FLOOR)

# Hanging lip (fits inside tray cavity)
lip_ol = IL - 2 * LID_GAP
lip_ow = IW - 2 * LID_GAP
lid += Pos(0, 0, -LIP_H / 2) * Box(lip_ol, lip_ow, LIP_H)
lid -= Pos(0, 0, -LIP_H / 2) * Box(lip_ol - 2 * LIP_W, lip_ow - 2 * LIP_W, LIP_H + 0.2)

# Ventilation holes (grid of circles)
for vx in range(-32, 33, 8):
    for vy in range(-16, 17, 8):
        lid -= Pos(vx, vy, FLOOR / 2) * Cylinder(2.0, FLOOR + 1)

# GPIO access cutout in lid
lid -= Pos(GPIO_CX, OW / 2 - 4, 0) * Box(GPIO_L + 2 * PTOL, 10, FLOOR + LIP_H + 2)


# ============================================================
#  SHOW & EXPORT
# ============================================================

# Offset lid above tray for display
lid_display = Pos(0, 0, TRAY_H + 10) * lid

show(tray, lid_display)

export_step(tray, "../exports/rpi5_case/rpi5_tray.step")
export_step(lid, "../exports/rpi5_case/rpi5_lid.step")
export_stl(tray, "../exports/rpi5_case/rpi5_tray.stl")
export_stl(lid, "../exports/rpi5_case/rpi5_lid.stl")
print("Exported: rpi5_tray.step, rpi5_tray.stl, rpi5_lid.step, rpi5_lid.stl")
