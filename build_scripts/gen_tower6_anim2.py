"""Conveyor tower v6 animation, train scheduler: drones follow each other the moment there is clearance.

Run: python gen_tower6_anim2.py <dir> N [frames=330]
  -> anim6_inserts_N.json, anim6_study_N.json (motion study "V6 Flow N")

Every drone rides one closed path (side view, -Y = front):
  U0 -> up the UP column -> U4 (print hold) -> print pass at constant speed -> FL ->
  front lift -> FT -> top track over the bay -> DT -> down the DOWN column -> D0 -> bottom transfer -> U0.
Each frame a drone accelerates, cruises or brakes so it can always stop short of the drone ahead
(Y-Z box clearance + margin), of the print hold at U4 and (nearly) at every transfer corner.
A print starts as soon as the previous print has ended (that drone has reached FL), without waiting
for it to lift. If a print would ever be blocked mid-pass, that print is delayed and the run repeated.
"""
import json, math, sys

d = sys.argv[1].rstrip("/")
N = int(sys.argv[2])
FRAMES = int(sys.argv[3]) if len(sys.argv) > 3 else 330
QUIET = len(sys.argv) > 4
R = 300.0 / math.pi
ZT, PZ = 2160.0, 1300.0 + R
Z0 = 100.0 + R
Y_FRONT, Y_UP, Y_DOWN = -440.0, 450.0, 750.0
DRONE, SHELF = "Passive Drone v6", "Shelf v6"
PRINT_FR = 48
BOX = (-125.0, 125.0, -96.0, 165.0)
MARGIN = 10.0
VMAX, ACC, VCORNER = 50.0, 8.0, 6.0

PTS = [(Y_UP, Z0), (Y_UP, PZ), (Y_FRONT, PZ), (Y_FRONT, ZT), (Y_DOWN, ZT), (Y_DOWN, Z0)]
SEG = [math.dist(PTS[i], PTS[(i + 1) % 6]) for i in range(6)]
CUM = [sum(SEG[:i]) for i in range(7)]
L = CUM[6]
S_U4, S_FL = CUM[1], CUM[2]
CORNERS = [CUM[3], CUM[4], CUM[5], CUM[6]]          # FT, DT, D0, U0 (= next lap 0)
V_PRINT = (S_FL - S_U4) / PRINT_FR


def pos(s):
    s %= L
    for i in range(6):
        if s <= CUM[i + 1] + 1e-9:
            u = (s - CUM[i]) / SEG[i]
            a, b = PTS[i], PTS[(i + 1) % 6]
            return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u


def overlap(p, q, m=MARGIN):
    return (p[0] + BOX[0] - m < q[0] + BOX[1] and q[0] + BOX[0] - m < p[0] + BOX[1] and
            p[1] + BOX[2] - m < q[1] + BOX[3] and q[1] + BOX[2] - m < p[1] + BOX[3])


def next_mark(s, mark):                               # unwrapped position of the next `mark` at or ahead of s
    base = s - (s % L)
    t = base + mark
    return t if t >= s - 1e-6 else t + L


def free_ahead(s, leaders, horizon):
    """Largest advance (mm) that keeps clear of the leaders' current boxes."""
    step, ds = 2.0, 0.0
    while ds < horizon:
        p = pos(s + ds + step)
        if any(overlap(p, q) for q in leaders):
            return ds
        ds += step
    return horizon


def initial():
    s = [S_U4]
    for k in range(1, N):
        t = s[-1]
        lead = [pos(x) for x in s[-2:]]
        while any(overlap(pos(t), q) for q in lead):
            t -= 1.0
        s.append(t)
    if s[0] - s[-1] > L - 300:                        # the train would close on itself
        return None
    return s


def simulate(delay):
    s0 = initial()
    if s0 is None:
        return None, "does not fit"
    s, v = list(s0), [0.0] * N
    printing = [None] * N                            # frame the print started
    hist = [[] for _ in range(N)]
    prints, last_end, k_print, fail = [], 2, 0, None
    for f in range(FRAMES + 1):
        # print starts: drone resting at U4, previous print ended
        for i in range(N):
            if printing[i] is None and abs((s[i] % L) - S_U4) < 0.5 and v[i] < 0.5:
                start = max(last_end, 2) + delay.get(k_print, 0)
                if f >= start and (not prints or prints[-1][2] is not None):
                    printing[i] = f
                    prints.append([i, f, None])
                    k_print += 1
        new_s = list(s)
        for i in range(N):
            leaders = [pos(s[(i - j) % N]) for j in (1, 2) if N > j]
            if printing[i] is not None:
                if free_ahead(s[i], leaders, V_PRINT + 4) < V_PRINT:
                    return None, ("blocked", len(prints) - 1 if printing[i] is not None else None,
                                  [p[0] for p in prints].index(i) if False else
                                  next(n for n, p in enumerate(prints) if p[0] == i and p[2] is None))
                t = (f + 1 - printing[i]) * V_PRINT
                ns = next_mark(s[i] - 1e-6, S_U4) + min(t, S_FL - S_U4)
                if t >= S_FL - S_U4:
                    printing[i] = None
                    for p in prints:
                        if p[0] == i and p[2] is None: p[2] = f + 1
                    last_end = f + 1
                new_s[i] = ns
                v[i] = 0.0 if printing[i] is None else V_PRINT
                continue
            horizon = VMAX * VMAX / (2 * ACC) + VMAX + 10
            free = free_ahead(s[i], leaders, horizon)
            hold = next_mark(s[i], S_U4) - s[i]
            vmax = min(v[i] + ACC, VMAX, math.sqrt(2 * ACC * max(0.0, free)), free,
                       math.sqrt(2 * ACC * max(0.0, hold)), hold)
            for c in CORNERS:
                dc = next_mark(s[i] + 1e-6, c % L) - s[i]
                vmax = min(vmax, math.sqrt(VCORNER ** 2 + 2 * ACC * dc))
            v[i] = max(0.0, vmax)
            new_s[i] = s[i] + v[i]
        s = new_s
        for i in range(N):
            hist[i].append((*pos(s[i]), printing[i] is not None))
    return (s0, hist, prints), None


delay, tries = {}, 0
while True:
    res, err = simulate(delay)
    if res or err == "does not fit": break
    k = err[2]
    delay[k] = delay.get(k, 0) + 2
    tries += 1
    if tries > 400: break
if res is None:
    print(f"N={N} FAIL {err}"); sys.exit(1)
s0, hist, prints = res
starts = [p[1] for p in prints]
clash = []
for f in range(FRAMES + 1):
    P = [hist[i][f] for i in range(N)]
    for a in range(N):
        for b in range(a + 1, N):
            if overlap(P[a][:2], P[b][:2], m=0):
                clash.append((f, a + 1, b + 1))
gaps = [b - a for a, b in zip(starts, starts[1:])]
# front lift is one carriage: the drone above must reach FT and the carriage drop back before the next printer reaches FL
LIFT_RET = 20
lift_bad = []
ends = sorted(p[2] for p in prints if p[2] is not None)
for e in ends:
    for i in range(N):
        y, z, _ = hist[i][max(0, e - LIFT_RET - 1)]
        if abs(y - Y_FRONT) < 1 and PZ + 1 < z < ZT - 1:
            lift_bad.append((e, i + 1, round(z)))
print(f"N={N} prints={len(prints)} starts={starts} gaps={gaps} delays={delay} clashes={len(clash)} {clash[:5]} lift_conflicts={lift_bad}")
if QUIET: sys.exit(0)

ins = []
for k in range(N):
    y, z, _ = hist[k][0]
    y, z = pos(s0[k])
    p = {"path": f"{d}/{DRONE}.sc", "translate": [0, round(y, 3), round(z, 3)], "structure": True, "flexible": True}
    if k: p["reuse"] = True
    ins.append({"command": "component.insert_design", "params": p})
ins.append({"command": "component.insert_design",
            "params": {"path": f"{d}/{SHELF}.sc", "translate": [0, 0, -50.0], "structure": True}})
json.dump({"commands": ins}, open(f"{d}/anim6_inserts_{N}.json", "w"), indent=1)


def jn(k, j): return j if k == 1 else f"{DRONE}:{k}: {j}"


st = [{"command": "occurrence.ground", "params": {"occurrence": f"{DRONE}:{k}", "grounded": False}} for k in range(1, N + 1)]
st.append({"command": "occurrence.ground", "params": {"occurrence": f"{SHELF}:1", "grounded": True}})
keys = []
for i in range(N):
    k = i + 1
    y0, z0 = pos(s0[i])
    H = [(y0, z0, False)] + hist[i][:FRAMES]          # frame 0 = initial placement
    fr = {"origin": [300, y0, z0], "z": [1, 0, 0], "x": [0, 1, 0]}
    st.append({"command": "joint.create", "params": {"type": "planar", "name": f"Travel {k}", "flip": True,
               "limits": [[-6000, 6000], [-3000, 3000], [0, 0]], "quiet": True,
               "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": f"{DRONE}:{k}", "frame": fr}}})
    keys += [{"joint": f"Travel {k}", "index": 0, "points": [[f, round(h[0] - y0, 2)] for f, h in enumerate(H)]},
             {"joint": f"Travel {k}", "index": 1, "points": [[f, round(h[1] - z0, 2)] for f, h in enumerate(H)]}]
    ang, prev_y, dr_pts, hx = 0.0, y0, [], []
    for f, (y, z, pr) in enumerate(H):
        if pr: ang += (prev_y - y) / R * 180.0 / math.pi
        prev_y = y
        dr_pts.append([f, round(ang, 2)])
        hx.append([f, round(-260.0 * math.cos(2 * math.pi * f / 8.0), 2) if pr else 0.0])
    keys += [{"joint": jn(k, "Drum Spin"), "points": dr_pts},
             {"joint": jn(k, "Build Head X"), "points": hx},
             {"joint": jn(k, "Support Head X"), "points": [[f, -v] for f, v in hx]}]
st.append({"command": "motion.study", "params": {"name": f"V6 Flow {N}", "steps": FRAMES, "keys": keys}})
json.dump({"commands": st}, open(f"{d}/anim6_study_{N}.json", "w"), indent=1)
