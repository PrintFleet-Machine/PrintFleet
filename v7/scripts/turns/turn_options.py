"""Options for clearing level box drones on route v2 turns, and queue capacity.
Uses SAT on convex octagons so corner chamfers can be tested."""
import math
from turn_clearance import path
Y0, Y1, Z0_, Z1 = -125.0, 125.0, -96.0, 165.0   # about the pin? no: about drum centre; offsets cancel
M = 10.0

def octo(c):
    return [(Y0 + c, Z0_), (Y1 - c, Z0_), (Y1, Z0_ + c), (Y1, Z1 - c), (Y1 - c, Z1), (Y0 + c, Z1), (Y0, Z1 - c), (Y0, Z0_ + c)] if c else \
           [(Y0, Z0_), (Y1, Z0_), (Y1, Z1), (Y0, Z1)]

def sep(P, Q, m):
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
            nx, ny = by - ay, ax - bx
            l = math.hypot(nx, ny); nx, ny = nx / l, ny / l
            pa = [x * nx + y * ny for x, y in P]; qa = [x * nx + y * ny for x, y in Q]
            if max(pa) + m <= min(qa) or max(qa) + m <= min(pa): return True
    return False

def clash(r, A, p, c):
    shape = octo(c); s = -p - 10; arc = r * A
    while s < arc + 10:
        a, b = path(r, A, s), path(r, A, s + p)
        if not sep([(x + a[0], y + a[1]) for x, y in shape], [(x + b[0], y + b[1]) for x, y in shape], M): return True
        s += 1.0
    return False

def minp(r, A, c):
    p = 200.0
    while clash(r, A, p, c): p += 1.0
    return p

print("min pitch (mm), 10 mm margin.  rows: chamfer on all 4 corners;  cols: 180 D300 | 180 D600 | 90 r150")
for c in (0, 40, 60, 80):
    print(f"  C{c:>2}: {minp(150, math.pi, c):5.0f} | {minp(300, math.pi, c):5.0f} | {minp(150, math.pi/2, c):5.0f}")

# queue capacity: Down1 (Y1050) from ZT to bottom turn, Up (Y750) to ZB, top turn, Down2 (Y450) to screw entry.
ZT, Zbot, ZB, Zscrew = 2160.0, 100 + 300 / math.pi, 1700.0, 390 + 300 / math.pi
def queue_len(D):
    r = D / 2
    down1 = (ZT - 150) - (Zbot + r)          # straight below the top 90 turn into Down 1
    up = (ZB) - (Zbot + r)
    down2 = (ZB) - Zscrew
    return down1 + math.pi * r + up + math.pi * r + down2
for D, p, note in ((300, 540, "keep D300 turns, drones on every 2nd pin of a 270 chain"),
                   (600, 405, "D600 turns, 405 pitch (queue footprint +600 mm in Y)"),
                   (300, 270, "today's assumption (clashes)")):
    Lq = queue_len(D)
    print(f"D{D} p{p}: queue path {Lq:.0f} mm -> {int(Lq // p) + 1} drones  ({note})")
