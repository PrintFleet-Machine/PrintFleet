# TRAIN variant of _emt_path: the front of the loop is LI + LO further forward (flats before and after the print stretch).
"""EMT-tube route: main loop + refill and service spurs, each reached through a turntable on Down 1.
Coordinates are (Y, Z) of the drone origin (drum axis). The tube centre is the shaft path (origin + 125 up)
moved OFF to the RIGHT of travel: n = (dz, -dy)."""
import math

R = 300.0 / math.pi
ZT, ZB = 2160.0, 1700.0
Z0 = 100.0 + R
PZ_A = 390.0 + R
PZ_B = Z0 + 60.0
LI, LO = 100.0, 100.0                    # train: lead-in flat before the print stretch, lead-out flat after it
Y_FRONT, Y_UP, Y_MID, Y_END = -440.0 - LI - LO, 450.0, 750.0, 1050.0
SHIFT = -LI                           # print stretch (and the shelves under it) moved forward by the lead-in
SHAFT_Z, OFF = 125.0, 41.7
BOX = (-125.0, 125.0, -96.0, 168.0)          # drone body in (Y, Z) about its origin (grips added per heading in ext())
Z_FIX = 390.0 + R + 265.0                   # fixed Down 2 / lift tubes end here; the moving pass stubs telescope into them

# refill and service: straight dead-end spurs off Down 1. Each has a turntable on Down 1: the drone parks on it,
# the short tube section on both sides swivels 90 deg about the drone's shaft, the drone drives out to the
# station, stops, and drives back the same way; the section swivels back and the drone carries on down Down 1.
Z_RT, Y_ST = 1950.0, 1400.0           # refill spur height (drone origin) and refill stop (over the magazine)
Z_ST, Y_SV = 1120.0, 1700.0           # service spur height and service stop (operator reaches in from the back)
TT_HALF = 90.0                        # turntable tube section: +-90 along the tube about the pivot
Z_MAG = Z_RT - ZT                     # refill station moved down with the spur (was built for a stop at ZT)


class Path:
    def __init__(self, V, closed):
        """V = [(pt, r)], r = fillet radius (ignored at the ends of an open path)."""
        n = len(V)
        fil = {}
        rng = range(n) if closed else range(1, n - 1)
        for i in rng:
            A, (B, r), C = V[i - 1][0], V[i], V[(i + 1) % n][0]
            dab, dbc = math.dist(A, B), math.dist(B, C)
            ui = ((B[0] - A[0]) / dab, (B[1] - A[1]) / dab)
            uo = ((C[0] - B[0]) / dbc, (C[1] - B[1]) / dbc)
            t1 = (B[0] - r * ui[0], B[1] - r * ui[1])
            t2 = (B[0] + r * uo[0], B[1] + r * uo[1])
            cross = ui[0] * uo[1] - ui[1] * uo[0]
            left = (-ui[1], ui[0])
            sg = 1 if cross > 0 else -1
            c = (t1[0] + sg * r * left[0], t1[1] + sg * r * left[1])
            a1 = math.atan2(t1[1] - c[1], t1[0] - c[0])
            a2 = a1 + sg * math.pi / 2
            fil[i] = (t1, t2, c, r, a1, a2)
        P = []
        if closed:
            for i in range(n):
                t1, t2, c, r, a1, a2 = fil[i]
                P.append(("A", c, r, a1, a2, f"corner{i}"))
                P.append(("L", t2, fil[(i + 1) % n][0], f"seg{i}"))
        else:
            prev = V[0][0]
            for i in range(1, n - 1):
                t1, t2, c, r, a1, a2 = fil[i]
                P.append(("L", prev, t1, f"seg{i - 1}"))
                P.append(("A", c, r, a1, a2, f"corner{i}"))
                prev = t2
            P.append(("L", prev, V[-1][0], f"seg{n - 2}"))
        P = [p for p in P if not (p[0] == "L" and math.dist(p[1], p[2]) < 1e-6)]
        self.P = P
        self.lens = [math.dist(p[1], p[2]) if p[0] == "L" else p[2] * abs(p[4] - p[3]) for p in P]
        self.pc = [0.0]
        for x in self.lens: self.pc.append(self.pc[-1] + x)
        self.L = self.pc[-1]
        self.closed = closed

    def idx(self, s):
        for i in range(len(self.P)):
            if s <= self.pc[i + 1] + 1e-9: return i
        return len(self.P) - 1

    def at(self, s):
        """(y, z, dy, dz)"""
        if self.closed: s %= self.L
        else: s = min(max(s, 0.0), self.L)
        i = self.idx(s)
        p = self.P[i]
        u = (s - self.pc[i]) / self.lens[i]
        if p[0] == "L":
            a, b = p[1], p[2]
            d = self.lens[i]
            return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, (b[0] - a[0]) / d, (b[1] - a[1]) / d
        c, r, a1, a2 = p[1], p[2], p[3], p[4]
        th = a1 + (a2 - a1) * u
        sg = 1 if a2 > a1 else -1
        return c[0] + r * math.cos(th), c[1] + r * math.sin(th), -sg * math.sin(th), sg * math.cos(th)

    def pos(self, s):
        y, z, _, _ = self.at(s)
        return y, z

    def s_of(self, name):
        for i, p in enumerate(self.P):
            if p[-1] == name: return self.pc[i], self.pc[i + 1]
        raise KeyError(name)

    def project(self, q):
        best = (1e18, 0.0)
        s = 0.0
        while s <= self.L:
            d = math.dist(self.pos(s), q)
            if d < best[0]: best = (d, s)
            s += 2.0
        return best[1]

    def tube_prims(self):
        """tube centreline prims in (Y, Z): lines and arcs offset to the right, lifted to the shaft"""
        out = []
        for p in self.P:
            if p[0] == "L":
                a, b = p[1], p[2]
                d = math.dist(a, b)
                n = ((b[1] - a[1]) / d, -(b[0] - a[0]) / d)
                out.append(("L", (a[0] + OFF * n[0], a[1] + SHAFT_Z + OFF * n[1]),
                            (b[0] + OFF * n[0], b[1] + SHAFT_Z + OFF * n[1]), p[-1]))
            else:
                c, r, a1, a2 = p[1], p[2], p[3], p[4]
                rr = r + OFF if a2 > a1 else r - OFF
                out.append(("A", (c[0], c[1] + SHAFT_Z), rr, a1, a2, p[-1]))
        return out


MAIN_V = [((Y_FRONT, ZT), 150.0), ((Y_END, ZT), 150.0), ((Y_END, Z0), 150.0), ((Y_MID, Z0), 150.0),
          ((Y_MID, ZB), 150.0), ((Y_UP, ZB), 150.0), ((Y_UP, PZ_B), 140.0), ((Y_FRONT, PZ_B), 140.0)]
MAIN = Path(MAIN_V, True)
REF = Path([((Y_END, Z_RT), 0), ((Y_ST, Z_RT), 0)], False)
SVC = Path([((Y_END, Z_ST), 0), ((Y_SV, Z_ST), 0)], False)

S_PASS0, S_PASS1 = MAIN.s_of("seg6")
_d1 = MAIN.s_of("seg1")
def s_down1(z): return _d1[0] + (ZT - 150.0 - z)
S_RTT = s_down1(Z_RT)                 # turntable marks on the main loop
S_STT = s_down1(Z_ST)
_d2 = MAIN.s_of("seg5")
def s_down2(z): return _d2[0] + (ZB - 150.0 - z)
_lf = MAIN.s_of("seg7")
def s_lift(z): return _lf[0] + (z - (PZ_B + 140.0))

ROUTES = {"M": MAIN, "R": REF, "S": SVC}


def ext(y, z, dy, dz):
    """drone extents (y0, y1, z0, z1) incl. the grips: idlers at shaft + (+-22)h + 56.6n, n = (dz, -dy)"""
    zt = max(BOX[3], max(SHAFT_Z + sg * 22 * dz - 56.6 * dy + 15 for sg in (-1, 1)))
    return y + BOX[0], y + BOX[1], z + BOX[2], z + zt


def hit(a, b, m=0.0):
    return a[0] < b[1] + m and b[0] < a[1] + m and a[2] < b[3] + m and b[2] < a[3] + m


def overlap(p, q, m):
    return (abs(p[0] - q[0]) < BOX[1] - BOX[0] + m and
            ((p[1] <= q[1] and q[1] - p[1] < BOX[3] - BOX[2] + m) or (q[1] < p[1] and p[1] - q[1] < BOX[3] - BOX[2] + m)))


if __name__ == "__main__":
    print("main L", round(MAIN.L), "pass", round(S_PASS0), round(S_PASS1), "refill L", round(REF.L), "svc L", round(SVC.L))
    print("turntables", round(S_RTT), MAIN.pos(S_RTT), round(S_STT), MAIN.pos(S_STT))
    for p in MAIN.tube_prims(): print(p)
