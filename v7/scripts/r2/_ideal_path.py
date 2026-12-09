"""Ideal mode path: the route v2 loop with every corner rounded, dips dropped, constant speed train."""
import math
R = 300.0 / math.pi
ZT, ZB = 2160.0, 1700.0
Z0 = 100.0 + R
PZ_B = Z0 + 60.0
Y_FRONT, Y_UP, Y_MID, Y_END = -440.0, 450.0, 750.0, 1050.0
BOX = (-125.0, 125.0, -96.0, 165.0)
CH = 50.0
OCT_D = (BOX[1] + BOX[3] - CH) + (BOX[1] - BOX[2] - CH)
R_TOP, R_TURN, R_PRINT = 150.0, 150.0, 140.0


def build(pz=PZ_B, r_top=R_TOP, r_print=R_PRINT):
    V = [((Y_FRONT, ZT), r_top), ((Y_END, ZT), r_top), ((Y_END, Z0), R_TURN), ((Y_MID, Z0), R_TURN),
         ((Y_MID, ZB), R_TURN), ((Y_UP, ZB), R_TURN), ((Y_UP, pz), r_print), ((Y_FRONT, pz), r_print)]
    n = len(V)
    fil = []
    for i in range(n):
        A, (B, r), C = V[i - 1][0], V[i], V[(i + 1) % n][0]
        ui = ((B[0] - A[0]) / math.dist(A, B), (B[1] - A[1]) / math.dist(A, B))
        uo = ((C[0] - B[0]) / math.dist(B, C), (C[1] - B[1]) / math.dist(B, C))
        t1 = (B[0] - r * ui[0], B[1] - r * ui[1])
        t2 = (B[0] + r * uo[0], B[1] + r * uo[1])
        c = (t1[0] + r * uo[0], t1[1] + r * uo[1])
        a1 = math.atan2(t1[1] - c[1], t1[0] - c[0])
        cross = ui[0] * uo[1] - ui[1] * uo[0]
        a2 = a1 + (math.pi / 2 if cross > 0 else -math.pi / 2)
        fil.append((t1, t2, c, r, a1, a2))
    prims = []
    for i in range(n):
        t1, t2, c, r, a1, a2 = fil[i]
        prims.append(("A", c, r, a1, a2, "corner%d" % i))
        nt1 = fil[(i + 1) % n][0]
        prims.append(("L", t2, nt1, "seg%d" % i))
    lens = [math.dist(p[1], p[2]) if p[0] == "L" else p[2] * abs(p[4] - p[3]) for p in prims]
    pc = [0.0]
    for x in lens: pc.append(pc[-1] + x)
    return prims, lens, pc


PRIMS, LENS, PC = build()
L = PC[-1]
# the flat print pass is the segment after corner 6 (Y_UP, pz) -> corner 7
I_PASS = [k for k, p in enumerate(PRIMS) if p[-1] == "seg6"][0]
S_PASS0, S_PASS1 = PC[I_PASS], PC[I_PASS + 1]


def pos(s):
    s %= L
    for i, p in enumerate(PRIMS):
        if s <= PC[i + 1] + 1e-9:
            u = (s - PC[i]) / LENS[i]
            if p[0] == "L":
                a, b = p[1], p[2]
                return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            c, r, a1, a2 = p[1], p[2], p[3], p[4]
            th = a1 + (a2 - a1) * u
            return c[0] + r * math.cos(th), c[1] + r * math.sin(th)
    return pos(0.0)


def overlap(p, q, m):
    dy, dz = abs(p[0] - q[0]), abs(p[1] - q[1])
    return (dy < BOX[1] - BOX[0] + m and dz < BOX[3] - BOX[2] + m and dy + dz < OCT_D + m * math.sqrt(2))


def train_ok(N, m, step=3.0):
    d = L / N
    s = 0.0
    while s < d:
        P = [pos(s + k * d) for k in range(N)]
        for a in range(N):
            for b in range(a + 1, N):
                if overlap(P[a], P[b], m): return False
        s += step
    return True


if __name__ == "__main__":
    print("L =", round(L), "pass", round(S_PASS0), round(S_PASS1), "flat Y", PRIMS[I_PASS][1], PRIMS[I_PASS][2])
    for N in range(40, 10, -1):
        if train_ok(N, 10.0):
            print("max N with 10 mm margin:", N, "pitch", round(L / N, 1)); break
    for N in range(40, 10, -1):
        if train_ok(N, 0.0):
            print("max N touching:", N, "pitch", round(L / N, 1)); break
