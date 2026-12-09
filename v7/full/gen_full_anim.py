"""Train animation for V7 Full Machine 3in Corners (2026-12-05).
17 drones run one closed loop at constant speed, evenly spaced; the bay drone stays parked.
Loop (drone origin path): print rack (toward the front) -> up column -> top switch -> overhead return
-> return bend -> Q3 down -> bottom U -> Q2 up -> top U -> Q1 down -> onto the rack.
The GIF loops: in T frames every drone moves M spacings onto the slot of the drone ahead.
Run: python gen_full_anim.py <out_dir>  -> anim_setup.json, anim_studies.json, anim_meta.json
"""
import json, math, sys

OUT = sys.argv[1].rstrip("/")
SHAFT, OFF, R, IN, DH = 125.0, 41.7, 76.2, 25.4, 125.0
def Y2(x): return IN * x + 115.8
O_UP, O_Q1, O_Q2 = Y2(-6.2), Y2(37.7), Y2(48.7)
O_Q3 = O_Q2 + max(2 * R + 2 * OFF, 2 * DH + 30)
Y_UP = O_UP + OFF
Y_Q1, Y_Q2, Y_Q3 = O_Q1 - OFF, O_Q2 + OFF, O_Q3 - OFF
H = 2413.0; ZT = H - 140.0
STACK_TOP = 425.0
ZUB = STACK_TOP + 15 + SHAFT + OFF + 105
RET_BOT = ZT - (SHAFT - OFF) - 105
ZAP = RET_BOT - 27
ZD = 1000.0
D90 = math.pi / 2

DR = json.load(open(f"{OUT}/drones_v7c.json"))       # (name, y, z, ang) as inserted
NM = 17                                               # moving drones = DR[0..16]; DR[17] = bay (parked)

# ---- tube path (y, z) samples, then drone origin = tube - OFF*n - (0, SHAFT), n = (uz, -uy)
STEP = 2.0
tube = []
def line(a, b):
    L = math.dist(a, b); n = max(1, int(L / STEP))
    for k in range(n): tube.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
def arc(c, a1, a2):
    n = max(2, int(R * abs(a2 - a1) / STEP))
    for k in range(n): tube.append((c[0] + R * math.cos(a1 + (a2 - a1) * k / n), c[1] + R * math.sin(a1 + (a2 - a1) * k / n)))

line((Y_UP, ZD + SHAFT), (Y_UP, ZT - R))
arc((R, ZT - R), math.pi, D90)                                   # switch back arm
line((R, ZT), (Y_Q3 - R, ZT))                                    # overhead return
arc((Y_Q3 - R, ZT - R), D90, 0.0)
line((Y_Q3, ZT - R), (Y_Q3, ZUB + R))                            # Q3 down
arc((Y_Q3 - R, ZUB + R), 0.0, -D90)
line((Y_Q3 - R, ZUB), (Y_Q2 + R, ZUB))
arc((Y_Q2 + R, ZUB + R), -D90, -math.pi)
line((Y_Q2, ZUB + R), (Y_Q2, ZAP - R))                           # Q2 up
arc((Y_Q2 - R, ZAP - R), 0.0, D90)
line((Y_Q2 - R, ZAP), (Y_Q1 + R, ZAP))
arc((Y_Q1 + R, ZAP - R), D90, math.pi)
line((Y_Q1, ZAP - R), (Y_Q1, ZD + SHAFT))                        # Q1 down
tube.append((Y_Q1, ZD + SHAFT))

org = []
for i in range(len(tube) - 1):
    (y0, z0), (y1, z1) = tube[i], tube[i + 1]
    L = math.hypot(y1 - y0, z1 - z0)
    uy, uz = (y1 - y0) / L, (z1 - z0) / L
    org.append((y0 - OFF * uz, z0 + OFF * uy - SHAFT))
org.append((O_Q1, ZD))
# rack: Q1 hand-off -> front, printing on the way, back to the up column foot
n = int((O_Q1 - O_UP) / STEP)
for k in range(1, n):
    org.append((O_Q1 + (O_UP - O_Q1) * k / n, ZD))
# org is closed: last rack point -> first up column point (O_UP, ZD)
# path coordinate u: drones are evenly spaced in u; near the two rack corners they run faster (wider gap)
CORN = ((O_UP, ZD), (O_Q1, ZD), (O_UP, ZT - SHAFT + OFF), (O_Q3, ZT - SHAFT + OFF))   # rack corners, switch, return bend
def w(p): return 1.5 if min(math.dist(p, c) for c in CORN) < 350 else 1.0
S = [0.0]
for i in range(1, len(org)): S.append(S[-1] + math.dist(org[i - 1], org[i]) / w(org[i]))
LOOP = S[-1] + math.dist(org[-1], org[0]) / w(org[0])
print("loop length", round(LOOP), "mm =", round(LOOP / 304.8, 1), "ft")

def at(s):
    s %= LOOP
    lo, hi = 0, len(S) - 1
    if s >= S[-1]:
        a, b, t = org[-1], org[0], (s - S[-1]) / (LOOP - S[-1])
    else:
        while hi - lo > 1:
            m = (lo + hi) // 2
            if S[m] <= s: lo = m
            else: hi = m
        a, b, t = org[lo], org[lo + 1], (s - S[lo]) / (S[lo + 1] - S[lo])
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t

def heading(s):          # smoothed travel direction (deg) - grips turn with the tube
    a, b = at(s - 60), at(s + 60)
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))

SP = LOOP / NM
M = 2                    # spacings moved per GIF loop
T = 120                  # frames
s0 = [i * SP + 0.5 * SP for i in range(NM)]
print("spacing", round(SP), "mm =", round(SP / IN, 1), "in; move per frame", round(M * SP / T, 1), "mm")

# clash check: drones 250 deep x ~270 tall boxes, gondola (always upright)
for f in range(0, T, 2):
    P = [at(s0[i] + M * SP * f / T) for i in range(NM)]
    for i in range(NM):
        for j in range(i + 1, NM):
            if math.dist(P[i], P[j]) < 180:
                print("CLASH f", f, i, j, [round(v) for v in P[i]], [round(v) for v in P[j]]); sys.exit(1)

def jn(k, j): return j if k == 1 else f"Drone Up 1:{k}: {j}"

setup = [{"command": "occurrence.ground", "params": {"occurrence": f"Drone Up 1:{k}", "grounded": False}}
         for k in range(1, NM + 1)]
for i in range(NM):
    fr = {"origin": [500, DR[i][1], DR[i][2]], "z": [1, 0, 0], "x": [0, 1, 0]}
    setup.append({"command": "joint.create", "params": {
        "type": "planar", "name": f"Travel {i + 1}", "flip": True, "limits": [[-6000, 6000], [-3000, 3000], [0, 0]],
        "quiet": True, "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": f"Drone Up 1:{i + 1}", "frame": fr}}})
json.dump({"commands": setup}, open(f"{OUT}/anim_setup.json", "w"), indent=1)

DRUM_R = 50.0
grip = []
for i in range(NM):
    a, prev = [], None
    for f in range(T + 1):
        g = heading(s0[i] + M * SP * f / T)
        if prev is not None:
            while g - prev > 180: g -= 360
            while g - prev < -180: g += 360
        a.append(g); prev = g
    grip.append(a)
spin_total = 360.0 * 6                                    # drum keeps turning everywhere (prints in bends too)
HEAD_P = T / 5

keys = []
for i in range(NM):
    k = i + 1
    ys = [[f, round(at(s0[i] + M * SP * f / T)[0] - DR[i][1], 2)] for f in range(T)]
    zs = [[f, round(at(s0[i] + M * SP * f / T)[1] - DR[i][2], 2)] for f in range(T)]
    keys.append({"joint": f"Travel {k}", "index": 0, "points": ys})
    keys.append({"joint": f"Travel {k}", "index": 1, "points": zs})
    keys.append({"joint": jn(k, "Drum Spin"), "points": [[0, 0.0], [T - 1, round(spin_total * (T - 1) / T, 2)]]})
    hx = [[f, round(260 * math.sin(2 * math.pi * (f / HEAD_P + i / 7)), 2)] for f in range(T)]
    keys.append({"joint": jn(k, "Build Head X"), "points": hx})
    keys.append({"joint": jn(k, "Support Head X"), "points": [[f, -v] for f, v in hx]})
    for s in "LR":
        keys.append({"joint": jn(k, f"Grip Turn {s}"), "points": [[f, round(grip[i][f], 2)] for f in range(T)]})
# thin linear runs
for t in keys:
    p = t["points"]
    t["points"] = [p[0]] + [p[q] for q in range(1, len(p) - 1)
                            if abs(p[q][1] - (p[q - 1][1] + p[q + 1][1]) / 2) > 0.005] + [p[-1]]
studies = [{"command": "motion.study", "params": {"name": "V7 Full Loop", "steps": T - 1, "keys": keys}}]
json.dump({"commands": studies}, open(f"{OUT}/anim_studies.json", "w"))
json.dump({"T": T, "M": M, "loop_mm": LOOP, "spacing_mm": SP}, open(f"{OUT}/anim_meta.json", "w"))
print("ok, keys", len(keys))
