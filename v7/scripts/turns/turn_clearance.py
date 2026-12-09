"""Turn clearance for level-hanging v7 drones on a fixed-pitch chain (route v2 queue).
Drone side profile (measured from Passive Drone v7): Y -125..+125, Z -96..+165 about the drum axis; pin at Z +110.
Drones hang level, so the relative offset of two drones = the offset of their pins.
Path: vertical straight -> arc of angle A, pitch radius r -> straight. Two pins one chain pitch p apart
(along the chain). Clash if |dY| < 250+m and |dZ| < 261+m at any moment."""
import math
W, H, M = 250.0, 261.0, 10.0

def path(r, A, s):
    # straight up (s<0), arc of A rad turning right (centre at +r in Y), straight after
    if s < 0: return (0.0, s)
    arc = r * A
    if s <= arc:
        t = s / r
        return (r - r * math.cos(t), r * math.sin(t))
    t = A
    y, z = r - r * math.cos(t), r * math.sin(t)
    d = s - arc
    # direction at end of arc
    return (y + d * math.sin(t), z + d * math.cos(t))

def clashes(r, A, p, m=M):
    arc = r * A
    s = -p - 10
    while s < arc + 10:
        a, b = path(r, A, s), path(r, A, s + p)
        if abs(a[0] - b[0]) < W + m and abs(a[1] - b[1]) < H + m: return True
        s += 1.0
    return False

def min_pitch(r, A):
    p = 200.0
    while clashes(r, A, p): p += 1.0
    return p

if __name__ == "__main__":
    print("chord rule: worst at the diagonal, needs chord >= sqrt(260^2+271^2) = %.0f mm" % math.hypot(W + M, H + M))
    print("270 pitch on a D300 180-deg turn clashes:", clashes(150, math.pi, 270))
    print("315 pitch on a D300 180-deg turn clashes:", clashes(150, math.pi, 315))
    print("\n180-deg turn: sprocket pitch dia -> min drone pitch (10 mm margin)")
    for D in (300, 400, 500, 600, 700, 800, 1000):
        print(f"  D{D}: {min_pitch(D / 2, math.pi):.0f}")
    print("\n90-deg corner: radius -> min drone pitch")
    for r in (20, 50, 100, 150, 250, 400):
        print(f"  r{r}: {min_pitch(r, math.pi / 2):.0f}")
