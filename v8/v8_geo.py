"""v8 "attic" layout geometry (2026-12-06). Side view coordinates (Y, Z) in mm, front = -Y, Z up.
Shared by build_full_v8.py (machine) and gen_flow_v8.py (smooth flow timetable).

Loop (travel order):
  front 180 bend (up and over) -> overhead return to the back -> down column (service switch on it)
  -> F1 bottom row to the front -> up -> B2 to the back -> up -> F3 -> up -> B4 -> up -> F5 top row
  -> step up at the print area -> fixed print run toward the front (shelf lowers under it).
Drone origin = drum axis. Tube = shaft path (origin + 125 up) moved 41.7 to the RIGHT of travel.
For heading t: origin = (y - 41.7 sin t, z + 41.7 cos t - 125); body Y +-125, Z -105..+165 about the origin.
"""
import math

SHAFT, OFF, R, IN, DH = 125.0, 41.7, 76.2, 25.4, 125.0
TD = 23.4                      # 3/4" EMT outside diameter
MX = 1231.0
TX = (-50.0, MX + 50.0)
D90 = math.pi / 2
BOX_Y = 2 * DH + 12            # body depth 250 + 1/2" clearance
BOX_Z = 270.0 + 12             # body height 270 + 1/2" clearance

# ---------------- heights
H = 2413.0                     # overall 7' 11" (same as v7)
ZT = H - 140.0                 # overhead return tube
Z_P = ZT - 300.0               # fixed print run tube (drone bottoms 1701 = 5' 7")
Z_TOP = ZT - 24 * IN           # top queue row F5, 2' under the overhead
P_FB = 15 * IN                 # pitch: F row above a B row (B drones ride high, F drones hang low)
P_BF = 8.5 * IN                # pitch: B row above an F row
Z_F5 = Z_TOP
Z_B4 = Z_F5 - P_FB
Z_F3 = Z_B4 - P_BF
Z_B2 = Z_F3 - P_FB
Z_F1 = Z_B2 - P_BF
PRINT_TOP = Z_P - SHAFT - OFF - 105 - 10    # highest shelf/part top: 10 under the print-run drone bottoms

# ---------------- depth (Y)
Y_FB = 0.0                                  # front bend vertical tube
SHELF_D = 24 * IN
SH_Y0 = Y_FB + R - 50                       # print shelf, 24" deep
SH_Y1 = SH_Y0 + SHELF_D
Y_S = SH_Y1 + (DH + OFF) + 30               # step-up column + row front turns: climbing drones 30 clear of the shelf
Y_RF = Y_S
DEPTH = 9 * 12 * IN                         # 9' overall (posts outside to outside)
Y_FR = Y_FB - (DH + OFF) - 40               # front posts (centre)
Y_BK = Y_FR + DEPTH - 40                    # back posts (centre)
Y_END = Y_BK - 40 - DH                      # service stub end: parked drone 40 clear of the back posts...
Y_D = Y_END - (BOX_Y + 2 * OFF) - 1         # down column: parked service drone clear of passing drones
Y_RB = Y_D - 11 * IN                        # row back turns, one 11" column ahead of the down column
Z_STUB = 1400.0                             # service stub tube (station drone at chest height)
X_PL, X_PR = -200.0, MX + 200.0             # frame post X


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
PIECES = []          # ("L", a, b, label) or ("A", centre, a1, a2, label)
def L_(a, b, lab): PIECES.append(("L", a, b, lab))
def A_(c, a1, a2, lab): PIECES.append(("A", c, a1, a2, lab))

A_((Y_FB + R, Z_P + R), -D90, -PI, "Front Bend Low")                 # print run (to the front) -> up
L_((Y_FB, Z_P + R), (Y_FB, ZT - R), "Front Bend Rise")
A_((Y_FB + R, ZT - R), PI, D90, "Front Bend High")                    # up -> overhead (to the back)
L_((Y_FB + R, ZT), (Y_D - R, ZT), "Overhead Return")
A_((Y_D - R, ZT - R), D90, 0.0, "Down Column Top Bend")
L_((Y_D, ZT - R), (Y_D, Z_STUB + R), "Down Column Upper")
L_((Y_D, Z_STUB + R), (Y_D, Z_STUB - R), "Service Switch Straight")
L_((Y_D, Z_STUB - R), (Y_D, Z_F1 + R), "Down Column Lower")
A_((Y_D - R, Z_F1 + R), 0.0, -D90, "Down Column Foot")
L_((Y_D - R, Z_F1), (Y_RF + R, Z_F1), "Row F1")
A_((Y_RF + R, Z_F1 + R), -D90, -PI, "Turn F1-B2 Low")
L_((Y_RF, Z_F1 + R), (Y_RF, Z_B2 - R), "Turn F1-B2 Rise")
A_((Y_RF + R, Z_B2 - R), PI, D90, "Turn F1-B2 High")
L_((Y_RF + R, Z_B2), (Y_RB - R, Z_B2), "Row B2")
A_((Y_RB - R, Z_B2 + R), -D90, 0.0, "Turn B2-F3 Low")
L_((Y_RB, Z_B2 + R), (Y_RB, Z_F3 - R), "Turn B2-F3 Rise")
A_((Y_RB - R, Z_F3 - R), 0.0, D90, "Turn B2-F3 High")
L_((Y_RB - R, Z_F3), (Y_RF + R, Z_F3), "Row F3")
A_((Y_RF + R, Z_F3 + R), -D90, -PI, "Turn F3-B4 Low")
L_((Y_RF, Z_F3 + R), (Y_RF, Z_B4 - R), "Turn F3-B4 Rise")
A_((Y_RF + R, Z_B4 - R), PI, D90, "Turn F3-B4 High")
L_((Y_RF + R, Z_B4), (Y_RB - R, Z_B4), "Row B4")
A_((Y_RB - R, Z_B4 + R), -D90, 0.0, "Turn B4-F5 Low")
L_((Y_RB, Z_B4 + R), (Y_RB, Z_F5 - R), "Turn B4-F5 Rise")
A_((Y_RB - R, Z_F5 - R), 0.0, D90, "Turn B4-F5 High")
L_((Y_RB - R, Z_F5), (Y_S + R, Z_F5), "Row F5 (top)")
A_((Y_S + R, Z_F5 + R), -D90, -PI, "Step Up Low")                     # top row (to the front) -> up
L_((Y_S, Z_F5 + R), (Y_S, Z_P - R), "Step Up")
A_((Y_S - R, Z_P - R), 0.0, D90, "Step Up High")                     # up -> print run (to the front)
L_((Y_S - R, Z_P), (Y_FB + R, Z_P), "Print Run")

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
def lgrip(x):                                 # smoothed heading for the grips (as the earlier GIFs)
    a, b = lat(x - 60), lat(x + 60)
    return math.atan2(b[1] - a[1], b[0] - a[0])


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


if __name__ == "__main__":
    print("rows Z F1..F5", [round(z) for z in (Z_F1, Z_B2, Z_F3, Z_B4, Z_F5)], "print run", Z_P, "overhead", ZT)
    print("Y: FB", Y_FB, "shelf", round(SH_Y0), round(SH_Y1), "step/row front", round(Y_S), "row back", round(Y_RB),
          "down", round(Y_D), "stub end", round(Y_END), "posts", round(Y_FR), round(Y_BK))
    print("loop", ft(LEN), "print run", ft(LOOP.L - S_RACK0), "row F3 straight", ft(Y_RB - Y_RF - 2 * R))
    print("F1 drone bottom", ft(Z_F1 - SHAFT - OFF - 105), "| attic gap (F5 drone top -> overhead drone bottom)",
          ft((ZT - SHAFT + OFF - 105) - (Z_F5 - 1.7)), "| max print height", ft(PRINT_TOP - 122))
    print("depth", ft(Y_BK + 20 - (Y_FR - 20)), "width", ft(X_PR - X_PL + 40), "height", ft(H))
