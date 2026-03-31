from build123d import *
from ocp_vscode import show
import math

# ============================================================
# Roulette Table — Spinner (wheel) + Base (betting layout)
# All dimensions in mm
# ============================================================

# ============================================================
#  ROULETTE WHEEL (spinner)
# ============================================================

WHEEL_R = 150       # outer rim radius
WHEEL_INNER_R = 130 # inner bowl radius
RIM_H = 20          # rim height
BOWL_DEPTH = 15     # bowl concavity depth
BASE_DISK_H = 5     # solid base disk
NUM_POCKETS = 37    # 0-36 (European roulette)
POCKET_DEPTH = 8
POCKET_W = 3.5      # pocket divider wall thickness

# -- Outer rim ring --
rim_outer = Cylinder(WHEEL_R, RIM_H)
rim_inner = Cylinder(WHEEL_R - 8, RIM_H + 1)
rim = rim_outer - rim_inner

# -- Bowl base (concave dish) --
bowl_disk = Cylinder(WHEEL_R - 8, BASE_DISK_H)
bowl_disk = Pos(0, 0, -RIM_H / 2 + BASE_DISK_H / 2) * bowl_disk

# Scoop out the bowl shape (shallow cone/sphere cut)
bowl_cut = Cylinder(WHEEL_INNER_R, BOWL_DEPTH)
bowl_cut = Pos(0, 0, -RIM_H / 2 + BASE_DISK_H + BOWL_DEPTH / 2) * bowl_cut

# Taper the bowl with a cone for the concave profile
cone_cut = Cone(WHEEL_INNER_R, WHEEL_INNER_R * 0.3, BOWL_DEPTH)
cone_cut = Pos(0, 0, -RIM_H / 2 + BASE_DISK_H + BOWL_DEPTH / 2) * cone_cut

bowl = bowl_disk - cone_cut

# -- Center hub (turret/cone) --
HUB_R = 25
HUB_H = RIM_H + 10
hub = Cone(HUB_R, HUB_R * 0.6, HUB_H)
hub = Pos(0, 0, -RIM_H / 2 + HUB_H / 2) * hub

# Hub decorative top cap
hub_cap = Cylinder(HUB_R * 0.65, 4)
hub_cap = Pos(0, 0, -RIM_H / 2 + HUB_H + 2) * hub_cap

# -- Pocket number ring (the ring where the ball lands) --
POCKET_RING_R_OUTER = WHEEL_INNER_R - 2
POCKET_RING_R_INNER = POCKET_RING_R_OUTER - 20
POCKET_RING_H = POCKET_DEPTH

pocket_ring = Cylinder(POCKET_RING_R_OUTER, POCKET_RING_H) - Cylinder(POCKET_RING_R_INNER, POCKET_RING_H + 1)
pocket_ring = Pos(0, 0, -RIM_H / 2 + BASE_DISK_H + POCKET_RING_H / 2) * pocket_ring

# -- Pocket dividers (radial walls) --
dividers = Compound([])
angle_step = 360.0 / NUM_POCKETS
for i in range(NUM_POCKETS):
    angle = i * angle_step
    mid_r = (POCKET_RING_R_OUTER + POCKET_RING_R_INNER) / 2
    length = POCKET_RING_R_OUTER - POCKET_RING_R_INNER + 2
    div = Box(length, POCKET_W, POCKET_RING_H)
    div = Pos(mid_r, 0, 0) * div
    div = Rot(0, 0, angle) * div
    div = Pos(0, 0, -RIM_H / 2 + BASE_DISK_H + POCKET_RING_H / 2) * div
    pocket_ring += div

# -- Ball track (shallow groove in the rim) --
TRACK_R = WHEEL_R - 4
TRACK_W = 10
TRACK_DEPTH = 2
track_outer = Cylinder(TRACK_R, TRACK_DEPTH)
track_inner = Cylinder(TRACK_R - TRACK_W, TRACK_DEPTH + 1)
ball_track = track_outer - track_inner
ball_track = Pos(0, 0, RIM_H / 2 - TRACK_DEPTH / 2) * ball_track
rim -= ball_track

# -- Ball deflectors (diamond-shaped bumps around the bowl) --
for i in range(8):
    angle = i * 45
    dx = (WHEEL_INNER_R + 5) * math.cos(math.radians(angle))
    dy = (WHEEL_INNER_R + 5) * math.sin(math.radians(angle))
    deflector = Box(8, 4, 6)
    deflector = Rot(0, 0, angle) * deflector
    deflector = Pos(dx, dy, -RIM_H / 2 + BASE_DISK_H + 3) * deflector
    rim += deflector

# -- Spindle hole through center --
spindle = Cylinder(5, RIM_H + HUB_H + 20)

# -- Assemble wheel --
wheel = rim + bowl + pocket_ring + hub + hub_cap
wheel -= spindle

# -- Small roulette ball for show --
ball = Sphere(6)
ball_r = (POCKET_RING_R_OUTER + POCKET_RING_R_INNER) / 2
ball = Pos(ball_r, 0, -RIM_H / 2 + BASE_DISK_H + POCKET_RING_H + 3) * ball


# ============================================================
#  TABLE BASE (betting layout platform)
# ============================================================

TABLE_L = 700      # length
TABLE_W = 400      # width
TABLE_H = 30       # thickness
LEG_H = 250        # leg height
LEG_R = 20         # leg radius
FELT_DEPTH = 2     # recessed felt area

# -- Table top slab --
table = Box(TABLE_L, TABLE_W, TABLE_H)
table = Pos(0, 0, LEG_H + TABLE_H / 2) * table

# Round the top edges
try:
    top_face = table.faces().sort_by(Axis.Z)[-1]
    top_edges = top_face.edges()
    table = fillet(top_edges, radius=5)
except Exception:
    pass

# -- Recessed felt area (betting grid) --
FELT_L = 500
FELT_W = 300
felt_cut = Box(FELT_L, FELT_W, FELT_DEPTH + 0.1)
felt_cut = Pos(50, 0, LEG_H + TABLE_H - FELT_DEPTH / 2) * felt_cut
table -= felt_cut

# -- Wheel well (circular recess for the wheel) --
WELL_R = WHEEL_R + 10
WELL_DEPTH = 15
well = Cylinder(WELL_R, WELL_DEPTH)
well = Pos(-TABLE_L / 2 + WELL_R + 40, 0, LEG_H + TABLE_H - WELL_DEPTH / 2 + 0.1) * well
table -= well

# -- Wheel well raised rim (decorative lip) --
well_rim = Cylinder(WELL_R + 5, 4) - Cylinder(WELL_R - 2, 5)
well_rim = Pos(-TABLE_L / 2 + WELL_R + 40, 0, LEG_H + TABLE_H - 2) * well_rim
table += well_rim

# -- Chip rail (beveled trough along the long edges) --
RAIL_L = TABLE_L - 100
RAIL_W = 25
RAIL_D = 4
for side in [1, -1]:
    rail = Box(RAIL_L, RAIL_W, RAIL_D)
    rail = Pos(0, side * (TABLE_W / 2 - 30), LEG_H + TABLE_H - RAIL_D / 2 + 0.1) * rail
    table -= rail

# -- Table legs (tapered cylinders) --
leg_positions = [
    (-TABLE_L / 2 + 40, -TABLE_W / 2 + 40),
    (-TABLE_L / 2 + 40,  TABLE_W / 2 - 40),
    ( TABLE_L / 2 - 40, -TABLE_W / 2 + 40),
    ( TABLE_L / 2 - 40,  TABLE_W / 2 - 40),
]
for lx, ly in leg_positions:
    leg = Cone(LEG_R, LEG_R * 0.7, LEG_H)
    leg = Pos(lx, ly, LEG_H / 2) * leg
    table += leg

# -- Cross braces between legs --
brace_h = 8
brace_w = 15
# Long braces (along X)
for side_y in [-1, 1]:
    ly = side_y * (TABLE_W / 2 - 40)
    brace = Box(TABLE_L - 80, brace_w, brace_h)
    brace = Pos(0, ly, LEG_H * 0.3) * brace
    table += brace
# Short braces (along Y)
for side_x in [-1, 1]:
    lx = side_x * (TABLE_L / 2 - 40)
    brace = Box(brace_w, TABLE_W - 80, brace_h)
    brace = Pos(lx, 0, LEG_H * 0.3) * brace
    table += brace


# ============================================================
#  POSITION & DISPLAY
# ============================================================

# Place wheel in the well recess
wheel_x = -TABLE_L / 2 + WELL_R + 40
wheel_z = LEG_H + TABLE_H - WELL_DEPTH + RIM_H / 2 + 2
wheel_placed = Pos(wheel_x, 0, wheel_z) * wheel
ball_placed = Pos(wheel_x, 0, wheel_z) * ball

show(table, wheel_placed, ball_placed)

# Export pieces separately (for 3D printing at different scales)
export_step(wheel, "../exports/roulette/roulette_wheel.step")
export_step(table, "../exports/roulette/roulette_table.step")
export_stl(wheel, "../exports/roulette/roulette_wheel.stl")
export_stl(table, "../exports/roulette/roulette_table.stl")
print("Exported: roulette_wheel.step/.stl, roulette_table.step/.stl")
