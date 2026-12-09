"""v18 core geometry (2026-12-08): the machine rebuilt on what is REQUIRED for nose-to-tail printing.
Required (modeled): clear space above the print run (overhead return 1/4" over the print-run drones) and below it (the
shelf lift goes to the floor, nothing else under the print area); a 45 deg ramp INTO the print run; a flat run-out
AFTER the print run so the drone that finished can sprint away before it climbs the front 180; drones 10.4" apart on
the run (TAU=26 frames per slot).
Left out for now (optional, fit into the leftover space later): shelf store + transfer, fix-it drone + attic,
service switch / bay / black box / rig carriers.
Why not a 45 deg lift-off at the exit: the overhead return is pinned under the frame top (7'11"), so a drone climbing
a 45 deg exit ramp passes UNDER the drones already on the return above it; they clear only when 10.2" apart in depth,
which needs the leader to run ~45" in one slot. So the exit uses the user's other option: a longer flat run.
Side view (Y, Z) mm, front = -Y, Z up; drone origin = drum axis = tube point (v15 belt drive, v16 8-head envelope).
Params (environment): V18_EXT run-out length past the print area (mm), V18_RAMP horizontal length of the 45 deg ramp line.
"""
import math, os

R, IN = 76.2, 25.4
DY0, DY1, DZ0, DZ1 = -123.0, 123.0, -96.5, 159.0     # v16 8-head drone about the axle
TD = 23.4                      # 3/4" EMT
MX = 1231.0
TX = (-90.0, MX + 90.0)
D90 = math.pi / 2
PI = math.pi
BOX_Y = (DY1 - DY0) + 12       # 258: body depth + 1/2"
BOX_Z = (DZ1 - DZ0) + 12       # 267.5

# ---------------- heights (as v17)
H = 95 * IN                    # 7'11" frame
ZT = H - DZ1                   # overhead return tube: drone tops flush with the frame top
GAP_OP = DZ1 - DZ0 + IN / 4    # overhead drones 1/4" over the print-run drones
Z_P = ZT - GAP_OP              # print run tube
Z_B = 155.0                    # bottom U-turn tube: drone bottoms 58 over the floor
PRINT_TOP = Z_P + DZ0 - 10     # part top: 10 under the print-run drums
SHELF_LOW = 43.0               # shelf top at its lowest

# ---------------- depth (Y): the print area is fixed, the loop grows around it
SHELF_D = 24 * IN
SH_Y0 = 26.2                   # print shelf (same as v17)
SH_Y1 = SH_Y0 + SHELF_D
Y_PE = 76.2                    # print run END (front): v17's front bend start
Y_PS = 730.6                   # print run START (back): v17's step-up bend end; print run 654 mm = 25.7"
EXT = float(os.environ.get("V18_EXT", 250))      # flat run-out in front of the print run
RAMP = float(os.environ.get("V18_RAMP", 120.0))  # 45 deg ramp line, horizontal (= vertical) length
Y_FB = Y_PE - R - EXT          # front bend rise
S2 = math.sqrt(0.5)
Y_C4 = Y_PS + RAMP + R         # up column (feeds the ramp)
Z_C4T = Z_P - R - RAMP         # top of the C4 straight
P_AWAY = float(os.environ.get("V18_PAWAY", 265.0))      # column pitch (v17: 258)
Y_C1 = Y_C4 + P_AWAY           # down column (from the overhead)
Y_FR = Y_FB + DY0 - 40         # front posts: 40 in front of the front-bend drones
Y_BK = Y_C1 + DY1 + 40         # back posts: 40 behind the down-column drones
X_PL, X_PR = -200.0, MX + 200.0


def origin(y, z, face): return (y, z)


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
    def __init__(s, samples, closed=False):
        s.p = list(samples)
        if closed: s.p.append(s.p[0])
        s.face = [q[2] for q in s.p]
        s.o = [(q[0], q[1]) for q in s.p]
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


# ---------------- the loop (travel order); it ENDS with the print run, so s >= S_RACK0 is the print run
PIECES = []
def L_(a, b, lab): PIECES.append(("L", a, b, lab))
def A_(c, a1, a2, lab): PIECES.append(("A", c, a1, a2, lab))
L_((Y_PE, Z_P), (Y_FB + R, Z_P), "Exit Run-out")                       # done printing: sprint clear of the run
A_((Y_FB + R, Z_P + R), -D90, -PI, "Front Bend Low")
L_((Y_FB, Z_P + R), (Y_FB, ZT - R), "Front Bend Rise")
A_((Y_FB + R, ZT - R), PI, D90, "Front Bend High")
L_((Y_FB + R, ZT), (Y_C1 - R, ZT), "Overhead Return")
A_((Y_C1 - R, ZT - R), D90, 0.0, "Down Column Top Bend")
L_((Y_C1, ZT - R), (Y_C1, Z_B + R), "Down Column")
A_((Y_C1 - R, Z_B + R), 0.0, -D90, "Down Column Foot")
L_((Y_C1 - R, Z_B), (Y_C4 + R, Z_B), "U C1-C4 Bottom")
A_((Y_C4 + R, Z_B + R), -D90, -PI, "Step Up Low")
L_((Y_C4, Z_B + R), (Y_C4, Z_C4T), "Step Up")                          # C4
A_((Y_C4 - R, Z_C4T), 0.0, PI / 4, "Ramp Bend Low")                     # up -> 45 deg toward the front
_rb = (Y_C4 - R + R * S2, Z_C4T + R * S2)
_re = (Y_PS + R * S2, Z_P - R + R * S2)
L_(_rb, _re, "Entry Ramp")
A_((Y_PS, Z_P - R), PI / 4, D90, "Ramp Bend High")                      # 45 deg -> level
L_((Y_PS, Z_P), (Y_PE, Z_P), "Print Run")
assert abs(math.dist(_rb, _re) * S2 - RAMP) < 1e-6

lp, marks = [], {}
for pc in PIECES:
    marks[pc[-1]] = len(lp)
    if pc[0] == "L": line(lp, pc[1], pc[2])
    else: arc(lp, pc[1], pc[2], pc[3])
LOOP = Path(lp, closed=True)
LEN = LOOP.L
def S_of(label): return LOOP.S[marks[label]]
S_RACK0 = S_of("Print Run")
def lat(x): return LOOP.at(x % LEN)
def lgrip(x):
    f = lat(x)[2]; return math.atan2(math.sin(f), math.cos(f))


def ft(mm):
    i = mm / IN; s = "-" if i < 0 else ""; i = abs(i)
    return f"{s}{int(i // 12)}'{round(i % 12, 1)}\""


if __name__ == "__main__":
    print("Z: print run", round(Z_P, 1), "overhead", round(ZT, 1), "C4 top", round(Z_C4T, 1), "print top", round(PRINT_TOP))
    print("Y: front bend", round(Y_FB, 1), "print", Y_PE, Y_PS, "C4", round(Y_C4, 1), "C1", round(Y_C1, 1), "posts", round(Y_FR), round(Y_BK))
    print("loop", ft(LEN), "print run", ft(LOOP.L - S_RACK0), "max print height", ft(PRINT_TOP - SHELF_LOW))
    print("depth", ft(Y_BK + 20 - (Y_FR - 20)), "width", ft(X_PR - X_PL + 40), "height", ft(H))
