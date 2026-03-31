from build123d import *
from ocp_vscode import show
import math

# ============================================================
# Raspberry Pi 5 Multi-Component Bracket (v2 — connector clearances)
#
# Layout (side view):
#   BACK ← │ → FRONT
#   Camera  │  OLED + Speaker
#           │
#     ══════╧══════  Pi 5 base platform
#
# X = width (along Pi long axis, 85mm)
# Y = depth (front ← → back)
# Z = height (vertical)
# ============================================================

# --- Component dimensions (with connector clearances) ---

# Raspberry Pi 5
PI_L, PI_W = 85.0, 56.0
PI_T = 1.4
PI_MOUNTS = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]
PI_GPIO_H = 8.5        # GPIO header height above PCB
PI_USB_H = 16.0        # tallest port (USB stacked) above PCB
PI_BOTTOM_CLEAR = 3.0  # SD card slot + solder joints below PCB

# InnoMaker IMX296 Camera (38x38mm PCB, ~34mm hole spacing)
CAM_PCB = 38.0
CAM_HOLES = 34.0
CAM_HOLE_D = 2.5
CAM_LENS_D = 30.0      # lens clearance hole
CAM_FFC_H = 3.0        # ribbon cable connector height on PCB underside

# HiLetgo 0.96" SSD1306 OLED (27.3 x 27.8mm PCB)
OLED_W, OLED_H = 27.3, 27.8
OLED_HOLE_SP = (23.0, 23.5)
OLED_HOLE_D = 2.0
OLED_SCREEN = (21.7, 10.9)
OLED_PIN_H = 8.5        # 7-pin header hangs below PCB
OLED_WIRE_CLEAR = 4.0   # extra room for soldered wires

# Gikfun 2" Speaker (50.8mm diameter, 30mm deep)
SPK_D = 50.8
SPK_DEPTH = 30.0        # full depth: cone face to magnet back
SPK_WIRE_CLEAR = 5.0    # wire terminals on back

# --- Bracket parameters ---
WALL = 3.0
BASE_T = 3.0
PI_STANDOFF = 5.0       # clears SD card + bottom solder (3mm needed, 5mm for margin)
BOSS_R = 3.5
PANEL_T = 4.0           # thicker panel for strength (was 3.5)
PANEL_H = 120.0         # taller to fit everything with clearance

# Per-component boss heights (clearance for connectors behind each PCB)
CAM_BOSS_H = 8.0        # camera: FFC connector + ribbon bend radius
OLED_BOSS_H = 14.0      # OLED: 8.5mm pin header + 4mm wires + 1.5mm margin
# Speaker mounts through-hole (see below)

# --- Base plate ---
BASE_L = PI_L + 2 * 3.5   # 92mm
BASE_W = PI_W + 2 * 3.5   # 63mm

def pi_to_case(px, py):
    return (px - PI_L / 2, py - PI_W / 2)

# Panel at back edge
PANEL_Y = BASE_W / 2 - PANEL_T / 2

# Component Z positions (raised to avoid Pi port zone)
# Pi top surface: BASE_T + PI_STANDOFF + PI_T = 9.4mm
# Pi tallest port top: 9.4 + 16 = 25.4mm
# Speaker bottom edge must clear this → speaker center at least 25.4 + SPK_D/2 + margin
SPK_CZ = 52.0           # speaker center Z (was 38, raised to clear Pi ports)
OLED_CZ = 95.0          # OLED center Z (was 78, raised for speaker clearance)
CAM_CZ = 95.0           # camera center Z (same height, opposite side)

panel_back_y = PANEL_Y + PANEL_T / 2
panel_front_y = PANEL_Y - PANEL_T / 2

# ============================================================
#  BASE PLATE
# ============================================================

bracket = Pos(0, 0, BASE_T / 2) * Box(BASE_L, BASE_W, BASE_T)

# Pi 5 standoffs + screw holes (M2.5)
for mx, my in PI_MOUNTS:
    cx, cy = pi_to_case(mx, my)
    bracket += Pos(cx, cy, BASE_T + PI_STANDOFF / 2) * Cylinder(3.0, PI_STANDOFF)
    bracket -= Pos(cx, cy, (BASE_T + PI_STANDOFF) / 2) * Cylinder(1.35, BASE_T + PI_STANDOFF + 0.2)

# ============================================================
#  VERTICAL PANEL
# ============================================================

bracket += Pos(0, PANEL_Y, PANEL_H / 2) * Box(BASE_L, PANEL_T, PANEL_H)

# Side gussets
GUSSET_D = 25.0
GUSSET_H = 55.0
GUSSET_T = WALL

for side_x in [-1, 1]:
    gx = side_x * (BASE_L / 2 - GUSSET_T / 2)
    block = Box(GUSSET_T, GUSSET_D, GUSSET_H)
    cut_diag = Pos(0, -GUSSET_D * 0.7, GUSSET_H * 0.7) * Rot(45, 0, 0) * Box(GUSSET_T + 2, GUSSET_D * 2, GUSSET_H * 2)
    wedge = block - cut_diag
    bracket += Pos(gx, PANEL_Y - PANEL_T / 2 - GUSSET_D / 2, BASE_T + GUSSET_H / 2) * wedge

# ============================================================
#  CAMERA MOUNT (back of panel — bosses spaced for FFC ribbon cable)
# ============================================================

for dx, dz in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
    bx = dx * CAM_HOLES / 2
    bz = CAM_CZ + dz * CAM_HOLES / 2
    boss = Rot(90, 0, 0) * Cylinder(BOSS_R, CAM_BOSS_H)
    bracket += Pos(bx, panel_back_y + CAM_BOSS_H / 2, bz) * boss
    hole = Rot(90, 0, 0) * Cylinder(CAM_HOLE_D / 2, CAM_BOSS_H + PANEL_T + 1)
    bracket -= Pos(bx, panel_back_y + CAM_BOSS_H / 2, bz) * hole

# Lens clearance hole through panel
bracket -= Pos(0, PANEL_Y, CAM_CZ) * (Rot(90, 0, 0) * Cylinder(CAM_LENS_D / 2, PANEL_T + 2))

# FFC ribbon cable channel (groove in panel behind camera → down to cable slot)
FFC_GROOVE_W = 18.0
FFC_GROOVE_D = 2.0  # shallow groove so cable can bend
bracket -= Pos(0, panel_back_y - FFC_GROOVE_D / 2 + 0.1, (CAM_CZ + BASE_T + PI_STANDOFF + 12) / 2) * Box(
    FFC_GROOVE_W, FFC_GROOVE_D, CAM_CZ - BASE_T - PI_STANDOFF - 8
)

# ============================================================
#  OLED MOUNT (front of panel — bosses spaced for pin header + wires)
# ============================================================

for dx, dz in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
    bx = dx * OLED_HOLE_SP[0] / 2
    bz = OLED_CZ + dz * OLED_HOLE_SP[1] / 2
    boss = Rot(90, 0, 0) * Cylinder(BOSS_R, OLED_BOSS_H)
    bracket += Pos(bx, panel_front_y - OLED_BOSS_H / 2, bz) * boss
    hole = Rot(90, 0, 0) * Cylinder(OLED_HOLE_D / 2, OLED_BOSS_H + PANEL_T + 1)
    bracket -= Pos(bx, panel_front_y - OLED_BOSS_H / 2, bz) * hole

# Display window cutout (screen is in upper portion of OLED PCB)
win_w = OLED_SCREEN[0] + 1.0
win_h = OLED_SCREEN[1] + 1.0
bracket -= Pos(0, PANEL_Y, OLED_CZ + 4) * Box(win_w, PANEL_T + 2, win_h)

# Wire routing slot below OLED (for the 7-pin header wires to exit)
bracket -= Pos(0, PANEL_Y, OLED_CZ - OLED_HOLE_SP[1] / 2 - 6) * Box(20, PANEL_T + 2, 5)

# ============================================================
#  SPEAKER MOUNT (through-hole design — cone front, magnet rear)
#  Speaker sits IN the panel hole: cone faces front, magnet pokes out back
# ============================================================

SPK_FRONT_LIP = 2.0     # lip on front to hold speaker rim
SPK_REAR_CLEAR = 22.0   # magnet + wires protrude behind panel

# Large hole through panel for speaker body
bracket -= Pos(0, PANEL_Y, SPK_CZ) * (Rot(90, 0, 0) * Cylinder(SPK_D / 2 + 0.5, PANEL_T + 2))

# Front retaining ring (lip that holds the speaker rim from the front)
front_ring_outer = Rot(90, 0, 0) * Cylinder(SPK_D / 2 + WALL, SPK_FRONT_LIP)
front_ring_inner = Rot(90, 0, 0) * Cylinder(SPK_D / 2 - 3.0, SPK_FRONT_LIP + 1)  # opening smaller than speaker
front_ring = front_ring_outer - front_ring_inner
bracket += Pos(0, panel_front_y - SPK_FRONT_LIP / 2, SPK_CZ) * front_ring

# Rear housing shell (holds the magnet/back of speaker)
rear_shell_outer = Rot(90, 0, 0) * Cylinder(SPK_D / 2 + WALL, SPK_REAR_CLEAR)
rear_shell_inner = Rot(90, 0, 0) * Cylinder(SPK_D / 2 + 0.5, SPK_REAR_CLEAR + 1)
rear_shell = rear_shell_outer - rear_shell_inner
bracket += Pos(0, panel_back_y + SPK_REAR_CLEAR / 2, SPK_CZ) * rear_shell

# Rear cap with wire exit hole
rear_cap_outer = Rot(90, 0, 0) * Cylinder(SPK_D / 2 + WALL, WALL)
rear_cap_hole = Rot(90, 0, 0) * Cylinder(8, WALL + 2)  # hole for wires
rear_cap = rear_cap_outer - rear_cap_hole
bracket += Pos(0, panel_back_y + SPK_REAR_CLEAR + WALL / 2, SPK_CZ) * rear_cap

# Speaker grille (sound holes through the front lip)
bracket -= Pos(0, panel_front_y - SPK_FRONT_LIP / 2, SPK_CZ) * (Rot(90, 0, 0) * Cylinder(3.0, SPK_FRONT_LIP + 2))
for ring_r in [8, 15]:
    n_holes = max(6, int(2 * math.pi * ring_r / 7))
    for i in range(n_holes):
        angle = math.radians(i * 360 / n_holes)
        hx = ring_r * math.cos(angle)
        hz = SPK_CZ + ring_r * math.sin(angle)
        bracket -= Pos(hx, panel_front_y - SPK_FRONT_LIP / 2, hz) * (Rot(90, 0, 0) * Cylinder(2.5, SPK_FRONT_LIP + 2))

# ============================================================
#  CABLE ROUTING
# ============================================================

# CSI ribbon cable slot (camera → Pi) — wider for 22-pin 0.5mm pitch FFC
bracket -= Pos(0, PANEL_Y, BASE_T + PI_STANDOFF + 8) * Box(24, PANEL_T + 2, 5)

# GPIO clearance notch — the 40-pin header sticks up 8.5mm from Pi top
# GPIO runs along the Pi's back edge (Y ≈ +28mm), near the panel
# Cut a shallow relief in the panel base so GPIO pins don't touch
PI_TOP_Z = BASE_T + PI_STANDOFF + PI_T
GPIO_NOTCH_Z = PI_TOP_Z + PI_GPIO_H + 1  # top of GPIO + margin
bracket -= Pos(0, PANEL_Y, (PI_TOP_Z + GPIO_NOTCH_Z) / 2) * Box(55, PANEL_T + 2, GPIO_NOTCH_Z - PI_TOP_Z)

# Wire channel from OLED/speaker area to Pi (routed along panel front face)
bracket -= Pos(15, panel_front_y + 0.5, (SPK_CZ + OLED_CZ) / 2) * Box(6, 3, OLED_CZ - SPK_CZ + 10)

# ============================================================
#  VENTILATION (base plate — for Pi heat dissipation)
# ============================================================

for vx in range(-30, 31, 10):
    bracket -= Pos(vx, 0, BASE_T / 2) * Cylinder(2.5, BASE_T + 1)

# ============================================================
#  FOOT PADS
# ============================================================

for fx, fy in [(-BASE_L/2 + 8, -BASE_W/2 + 8), (-BASE_L/2 + 8, BASE_W/2 - 8),
               (BASE_L/2 - 8, -BASE_W/2 + 8), (BASE_L/2 - 8, BASE_W/2 - 8)]:
    bracket += Pos(fx, fy, -0.75) * Cylinder(4.0, 1.5)

# ============================================================
#  GHOST COMPONENTS (show where each part mounts)
# ============================================================

# Pi 5 — green PCB on standoffs
pi_board = Pos(0, 0, BASE_T + PI_STANDOFF + PI_T / 2) * Box(PI_L, PI_W, PI_T)
# GPIO header ghost (shows it fits in the notch)
gpio_header = Pos(pi_to_case(54.5, 52.5)[0], pi_to_case(0, 52.5)[1],
                  PI_TOP_Z + PI_GPIO_H / 2) * Box(51, 5, PI_GPIO_H)

# Camera — blue PCB + lens, offset by CAM_BOSS_H from panel
cam_pcb = Pos(0, panel_back_y + CAM_BOSS_H + 0.8, CAM_CZ) * (Rot(90, 0, 0) * Box(38, 38, 1.6))
cam_lens = Pos(0, panel_back_y + CAM_BOSS_H + 1.6 + 7.5, CAM_CZ) * (Rot(90, 0, 0) * Cylinder(12, 15))
camera = cam_pcb + cam_lens

# OLED — red PCB offset by OLED_BOSS_H (pin header fits in gap)
oled_pcb = Pos(0, panel_front_y - OLED_BOSS_H - 0.8, OLED_CZ) * (Rot(90, 0, 0) * Box(OLED_W, OLED_H, 1.6))
# Pin header ghost (shows it fits between PCB and panel)
oled_pins = Pos(0, panel_front_y - OLED_BOSS_H + OLED_PIN_H / 2, OLED_CZ - OLED_H / 2 + 3) * (
    Rot(90, 0, 0) * Box(18, 2.5, OLED_PIN_H))

# Speaker — orange cylinder, inserted through panel hole
# Cone face flush with front lip, magnet extends into rear housing
spk_body = Pos(0, panel_front_y + SPK_DEPTH / 2 - 5, SPK_CZ) * (Rot(90, 0, 0) * Cylinder(SPK_D / 2 - 0.5, SPK_DEPTH))

# ============================================================
#  DISPLAY & EXPORT
# ============================================================

show(
    bracket, pi_board, gpio_header, camera, oled_pcb, oled_pins, spk_body,
    names=["Bracket", "Pi 5", "GPIO Header", "Camera", "OLED", "OLED Pins", "Speaker"],
    colors=["gray", "green", "darkgreen", "blue", "red", "magenta", "orange"],
    alphas=[0.5, 1.0, 0.7, 1.0, 1.0, 0.7, 1.0],
)

export_step(bracket, "../exports/pi_bracket/pi_bracket.step")
export_stl(bracket, "../exports/pi_bracket/pi_bracket.stl")
print(f"Bracket size: {BASE_L:.0f} x {BASE_W:.0f} x {PANEL_H:.0f} mm")
print("Exported: pi_bracket.step, pi_bracket.stl")
