"""v17 layout geometry (2026-12-08): v16b raised to a 7'11" frame (fits an 8' room with 1" to spare). Both tracks sit as
high as they can: the overhead drone tops are flush with the frame top (top beams only outboard of / beyond the drone
path), the overhead tube is one drone height + 1/4" over the print-run tube. The shelf lift goes down to the floor:
shelf top 1.7" off the floor at its lowest. Max print height 6'0.5". Earlier header (v16):
v16 layout geometry (2026-12-07): v15 with the 8-head drone (envelope Y +-123, Z -96.5..+159) and only 2 columns:
C1 (down, service switch) and C4 (up, step up). C2/C3 are gone: 8 drones need no queue columns.
v15 was: v15 layout geometry (2026-12-07): v14 with the belt-drive drone. The hang axle runs THROUGH the drum on the tube
centre line, so the drone origin = drum axis = tube point and the body hangs level (no 41.7 mm side shift, no 125 mm drop).
Drone envelope about the axle: Y -112 (nip heater, front) .. +96.5 (drum), Z -96.5 (drum) .. +146 (print carriage).
All clearances below are recomputed from that envelope (v14 values in the comments).
v14 was: v14 layout geometry (2026-12-06): same as v12 (v14 only animates the shelf transfer). v12 was: v11 with the front floor posts removed (attic cantilevered off the
front-bend posts). v11 was: v10 + shelf store moved to the BACK over a shorter black box (telescoping
transfer rails), thin 6" utility drone in a small front attic.
Based on the v9 "front attic + columns" layout. Side view coordinates (Y, Z) in mm, front = -Y, Z up.
Shared by build_full_v14.py (machine) and gen_flow_v14.py (smooth flow timetable).

Loop (travel order):
  front 180 bend (up and over) -> overhead return to the back -> C1 down column (service switch on it)
  -> bottom U-turn -> C2 up -> top U-turn -> C3 down -> bottom U-turn -> C4 up (step up at the print area)
  -> fixed print run toward the front (shelf lowers under it).
Shelves are stored in a front "attic" overhang (like a U-Haul Mom's Attic) in front of the front bend; the bottom
shelf slides back under the front bend onto the print lift, sinks while printing, then drops to the floor.
Drone origin = drum axis. Tube = shaft path (origin + 125 up) moved 41.7 to the RIGHT of travel.
For heading t: origin = (y - 41.7 sin t, z + 41.7 cos t - 125); body Y +-125, Z -105..+165 about the origin.
"""
import math

SHAFT, OFF, R, IN = 0.0, 0.0, 76.2, 25.4            # v15: axle on the tube line (v14: 125 drop, 41.7 side shift)
DY0, DY1, DZ0, DZ1 = -123.0, 123.0, -96.5, 159.0     # v16 8-head drone (v15: -112, 96.5, -96.5, 146)
# v15 drone envelope about the axle (v14: Y +-125, Z -105..+165 about the drum axis)
DH = max(-DY0, DY1)
TD = 23.4                      # 3/4" EMT outside diameter
MX = 1231.0
TX = (-90.0, MX + 90.0)          # v14: tubes 40 mm outboard so the drive wheel sits inboard of the tube
D90 = math.pi / 2
BOX_Y = (DY1 - DY0) + 12       # body depth 208.5 + 1/2" clearance (v14: 262)
BOX_Z = (DZ1 - DZ0) + 12       # body height 242.5 + 1/2" clearance (v14: 282)

# ---------------- heights
H = 95 * IN                    # v17: 7'11" (v16: 2372 = 7'9.4")
TOP_CLR = 0.0                  # v17: overhead drone tops flush with the frame top; nothing above them (top beams outboard
#                                  or beyond the drone path), 1" to the 8' ceiling (v16: 46)
SHELF_LOW = 43.0               # v17: shelf top at its lowest, 1.7" off the floor (v16: about 122)
_H15 = 2359.0                     # v15: 7'8.9" (v14: 7'11"); same print height, 2.1" lower
ZT = H - TOP_CLR - DZ1                 # overhead return tube: overhead drone tops 59 under the frame top (v14: 58.3)
GAP_OP = DZ1 - DZ0 + IN / 4                 # v16: DZ1 - DZ0 + 1/2" (v15: 256)
_GAP15 = 256.0                 # v15: overhead drone drum 1/2" over the print-run carriages (v14: 200 with the old offsets)
#                # overhead tube above the print run tube: overhead drone bottom 1/2" over print-run drone tops
Z_P = ZT - GAP_OP              # fixed print run tube (v8 had 300: the 4" saved goes to print height)
Z_TB = Z_P - 20.0               # v15 (v14: -40)
#              # C2-C3 top U-turn apex, just under the print run height
Z_B = 155.0                    # v15: drone bottoms still 58 over the floor (v14 tube 330)
#                  # bottom U-turn apex: drone bottoms 58 mm over the floor (base beam 40 + 1/2")
PRINT_TOP = Z_P + DZ0 - 10     # v15: 10 under the print-run drums (v14: Z_P - 281.7)
#   # highest shelf/part top: 10 under the print-run drone bottoms

# ---------------- depth (Y)
Y_FB = 0.0                                  # front bend vertical tube
SHELF_D = 24 * IN
SH_Y0 = Y_FB + R - 50                       # print shelf, 24" deep
SH_Y1 = SH_Y0 + SHELF_D
Y_S = SH_Y1 - DY0 + 48          # v15 (v14: + 196.7): 48 so the drone clears a top shelf by 3 mm through the C4 top bend too
#              # C4 (up, step up): climbing drones 30 clear of the shelf
P_AWAY = DY1 - DY0 + 12.0      # v16: 258, body depth + 1/2"
_PA15 = 222.0                 # v15: body level, so every column pitch = body depth + 1/2" (v14: 184 / 349)
#                             # down column behind an up column: body offsets point apart (min 178.6)
P_TOW = P_AWAY
#                              # up column behind a down column: offsets point together (min 345.4)
Y_C4 = Y_S
Y_C1 = Y_C4 + P_AWAY                        # down (from the overhead), carries the service switch
Y_D = Y_C1
Y_END = Y_D + DY1 - DY0 + 13    # v15 (v14: + 334.4)
#        # service stub end: parked drone clear of passing C1 drones
Y_BK = None  # set below (behind the back shelf store)                          # back posts: 10" deeper than v9 for the black box + 2 rig carriers
Y_FR = Y_FB + DY0 - 40          # v15 (v14: - 206.7)
#              # front posts (centre): 40 in front of the front-bend drones
Z_STUB = Z_B + 2 * R + 4.0                  # service bay stub: as low as the C1 foot bend allows
X_PL, X_PR = -200.0, MX + 200.0             # frame post X
# v11 back shelf store: behind the C1 down column, above the (shorter) black box
ST_Y0 = Y_D + DY1 + 15          # v15 (v14: + 181.7)
#              # 15 behind the C1 drones' back edge
ST_Y1 = ST_Y0 + SHELF_D
N_STORE = 10
SPITCH = 33.0
Z_ST0 = PRINT_TOP - 12.0                    # bottom stored shelf: its top at the print plane (same transfer height as v10)


def origin(y, z, face):
    return (y - OFF * math.sin(face), z + OFF * math.cos(face) - SHAFT)


# ---------------- path helpers: samples (y, z, heading)
STEP = 2.0
def line(pts, a, b):
    L = math.dist(a, b); n = max(1, int(round(L / STEP))); h = math.atan2(b[1] - a[1], b[0] - a[0])
    for k in range(n): pts.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, h))
def arc(pts, c, a1, a2):
    n = max(2, int(round(R * abs(a2 - a1) / STEP))); sg = 1 if a2 > a1 else -1
    for k in range(n):
        a = a1 + (a2 - a1) * k / n
        pts.append((c[0] + R * math.cos(a), c[1] + R * math.sin(a), a + sg * D90))


class Path:
    def __init__(s, samples, faces=None, closed=False):
        s.p = list(samples)
        if closed: s.p.append(s.p[0])
        s.face = faces or [q[2] for q in s.p]
        s.o = [origin(q[0], q[1], f) for q, f in zip(s.p, s.face)]
        s.S = [0.0]
        for i in range(1, len(s.p)): s.S.append(s.S[-1] + math.dist(s.p[i - 1][:2], s.p[i][:2]))
        s.L = s.S[-1]
    def idx(s, x):
        lo, hi = 0, len(s.S) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if s.S[m] <= x: lo = m
            else: hi = m
        return lo
    def at(s, x):
        x = max(0.0, min(s.L, x))
        i = s.idx(x); j = min(i + 1, len(s.S) - 1)
        t = 0 if j == i else (x - s.S[i]) / (s.S[j] - s.S[i]); t = max(0, min(1, t))
        a, b = s.o[i], s.o[j]
        fa, fb = s.face[i], s.face[j]
        while fb - fa > math.pi: fb -= 2 * math.pi
        while fb - fa < -math.pi: fb += 2 * math.pi
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, fa + (fb - fa) * t
    def tube(s, x): q = s.p[s.idx(x)]; return q[0], q[1]


# ---------------- the loop, as tube centreline pieces (kind, ...)  -> also used to build the EMT
PI = math.pi
RISE_L = (ZT - R) - (Z_P + R)               # front bend rise (all of it rotates with the corner)
CORNER = ("Front Bend Rise", "Front Bend High", "Overhead Corner Leg")
PIECES = []          # ("L", a, b, label) or ("A", centre, a1, a2, label)
def L_(a, b, lab): PIECES.append(("L", a, b, lab))
def A_(c, a1, a2, lab): PIECES.append(("A", c, a1, a2, lab))

A_((Y_FB + R, Z_P + R), -D90, -PI, "Front Bend Low")                 # print run (to the front) -> up
L_((Y_FB, Z_P + R), (Y_FB, ZT - R), "Front Bend Rise")
A_((Y_FB + R, ZT - R), PI, D90, "Front Bend High")                    # up -> overhead (to the back)
L_((Y_FB + R, ZT), (Y_FB + R + RISE_L, ZT), "Overhead Corner Leg")
L_((Y_FB + R + RISE_L, ZT), (Y_D - R, ZT), "Overhead Return")
A_((Y_D - R, ZT - R), D90, 0.0, "Down Column Top Bend")
L_((Y_D, ZT - R), (Y_D, Z_STUB + R), "Down Column Upper")
L_((Y_D, Z_STUB + R), (Y_D, Z_STUB - R), "Service Switch Straight")
L_((Y_D, Z_STUB - R), (Y_D, Z_B + R), "Down Column Lower")
A_((Y_D - R, Z_B + R), 0.0, -D90, "Down Column Foot")               # C1 -> C4 bottom U-turn
L_((Y_D - R, Z_B), (Y_C4 + R, Z_B), "U C1-C4 Bottom")
A_((Y_C4 + R, Z_B + R), -D90, -PI, "Step Up Low")
L_((Y_C4, Z_B + R), (Y_C4, Z_P - R), "Step Up")                      # C4
A_((Y_C4 - R, Z_P - R), 0.0, D90, "Step Up High")                    # up -> print run (to the front)
L_((Y_C4 - R, Z_P), (Y_FB + R, Z_P), "Print Run")

lp, marks = [], {}
for pc in PIECES:
    marks[pc[-1]] = len(lp)
    if pc[0] == "L": line(lp, pc[1], pc[2])
    else: arc(lp, pc[1], pc[2], pc[3])
LOOP = Path(lp, closed=True)
LEN = LOOP.L
def S_of(label): return LOOP.S[marks[label]]
S_SW = S_of("Service Switch Straight")       # top of the switch: arm "in" leaves here
S_RET = S_of("Down Column Lower")             # bottom of the switch: arm "out" joins here
S_RACK0 = S_of("Print Run")                   # print run start (after the step-up bend)
S_STEP = S_of("Step Up Low")


def lat(x):
    return LOOP.at(x % LEN)
def lgrip(x):                                 # v14: exact tube heading (the truck is clamped to the tube; the old
    f = lat(x)[2]                             # +-60 mm smoothing tilted it 2-3 deg at the 3" bends -> idler/tube overlap)
    return math.atan2(math.sin(f), math.cos(f))


# ---------------- service switch: arm IN (down -> right, into the stub) and arm OUT (right -> down)
ARM_IN = ((Y_D + R, Z_STUB + R), PI, 1.5 * PI)
ARM_OUT = ((Y_D + R, Z_STUB - R), D90, PI)
fa = []
arc(fa, *ARM_IN)
line(fa, (Y_D + R, Z_STUB), (Y_END, Z_STUB))
fa.append((Y_END, Z_STUB, 0.0))
FWD = Path(fa)                                # A: from S_SW into the station (forward)
FA_CLEAR = R * D90 + 150.0                    # A past arm IN

bp = []
line(bp, (Y_END, Z_STUB), (Y_D + R, Z_STUB))   # backing out along the stub
B_GATE_I = len(bp)
arc(bp, *ARM_OUT)
bp.append((Y_D, Z_STUB - R, 1.5 * PI))
faces = []
TURN0 = B_GATE_I - int(120 / STEP)            # B's grips swing from facing back to facing down over the last ~240 mm
for i, q in enumerate(bp):
    u = 0.0 if i < TURN0 else (i - TURN0) / (len(bp) - 1 - TURN0)
    faces.append(-D90 * u)                     # 0 -> -90 (= 270, the loop's down-column heading)
BACK = Path(bp, faces)
B_GATE = BACK.S[B_GATE_I]


def ft(mm):
    i = mm / IN
    return f"{int(i // 12)}'{round(i % 12, 1)}\""


# ---------------- rotating top corner + utility drone storage
# The corner (whole rise + Front Bend High + first RISE_L of the overhead) turns 90 deg clockwise (side view, front on the left)
# about PIVOT. Turned, its overhead leg stands on Front Bend Low and its rise leg lies level at ZT, pointing to the front,
# where the utility storage track starts.
PIVOT = (Y_FB, ZT)
Y_UST1 = Y_FB - R - RISE_L                  # storage track start (meets the turned corner)
UT_HALF = 75.0                              # v11 thin utility drone: 6" deep (Y +-75 about its origin)
Y_UPARK = Y_UST1 - 36.0 - UT_HALF           # parked: back edge 36 in front of the track start (corner swing clear)
Y_UEND = Y_UPARK - UT_HALF - 20.0           # storage track end stop
Y_AF = Y_UEND - 15.0                        # small attic: top cross beam (centre) just in front of the end stop
# service bay: rig carriers (positions as offsets from the parked drone's origin)
Z_BOX0 = origin(Y_END, Z_STUB, 0.0)[1] + 250.0   # black box bottom
Z_BOX1 = Z_ST0 - 80.0                       # black box top (v10 went to the roof): shelf store floor beams above it
Y_BK = max(ST_Y1 + 40.0, Y_END + 415.0)     # back posts
# v14 rig swap lanes (offsets from the parked drone's origin), worked out against the rig service station:
#   the used rig travels straight back at the fixture height onto the fixture (its spools clear the clamps, the
#   carrier's top clears the rig waiting on ready rack 1 above); the fresh rig comes from ready rack 2 over the top.
_PZ = origin(Y_END, Z_STUB, 0.0)[1]
CAR_BEHIND = (Y_BK - 130.0) - Y_END         # fixture / ready-rack column (354.9)
CAR_HOVER = 40.0                            # empty carrier hovers this far above the rig
CAR_LIFT = (Z_BOX0 + 120.0) - _PZ           # used-rig lane = fixture height (370)
CAR_HIGH = (Z_BOX0 + 780.0) - _PZ           # fresh rig waits on ready rack 2 (1030)


if __name__ == "__main__":
    print("Z: print run", Z_P, "overhead", ZT, "top U", Z_TB, "bottom U", Z_B, "print top", round(PRINT_TOP))
    print("Y: back store", round(ST_Y0), round(ST_Y1), "FB", Y_FB, "shelf", round(SH_Y0), round(SH_Y1), "C4, C1",
          [round(v) for v in (Y_C4, Y_C1)], "stub end", round(Y_END), "posts", round(Y_FR), round(Y_BK), "attic front", round(Y_AF))
    print("stub Z", round(Z_STUB, 1), "rise", round(RISE_L, 1), "storage", round(Y_UST1, 1), "park", round(Y_UPARK, 1), "end", round(Y_UEND, 1), "box Z", round(Z_BOX0), round(Z_BOX1))
    print("loop", ft(LEN), "print run", ft(LOOP.L - S_RACK0), "max print height", ft(PRINT_TOP - SHELF_LOW))
    print("depth floor", ft(Y_BK + 20 - (Y_FB - 20)), "depth top", ft(Y_BK + 20 - (Y_AF - 20)), "width", ft(X_PR - X_PL + 40), "height", ft(H))

