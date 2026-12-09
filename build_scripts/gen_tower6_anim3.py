"""Conveyor tower v6 animation, v3 scheduler: the next drone is sent the moment the last one clears the part.

Run: python gen_tower6_anim3.py <dir> N [frames=330] [q]
  -> anim6_inserts_N.json, anim6_study_N.json (motion study "V6 Flow N"); a 4th argument = stats only

Every drone rides one closed path (side view, -Y = front):
  U0 -> up the UP column -> U4 (print hold, Y 450) -> over the part -> FL -> front lift -> FT ->
  top track over the bay -> DT -> down the DOWN column -> D0 -> bottom transfer -> U0.
Hand-over rule: the drone waiting at U4 leaves the moment the drone ahead has CLEARED the part
(its body is past the part's front edge: drum axis at Y <= -(part radius + drone half depth) = -300).
It runs at full speed to the part edge, crosses the part at the print speed, and once clear runs on
at full speed to the front lift. Everyone else follows the drone ahead as soon as there is clearance.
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
BOX = (-125.0, 125.0, -96.0, 165.0)
PART_R = 175.0                                         # top layer radius of the demo part
Y_PART = PART_R + BOX[1]                               # drum axis |Y| at which the drone body meets / clears the part
MARGIN = 10.0
VMAX, ACC, VCORNER = 50.0, 8.0, 6.0

PTS = [(Y_UP, Z0), (Y_UP, PZ), (Y_FRONT, PZ), (Y_FRONT, ZT), (Y_DOWN, ZT), (Y_DOWN, Z0)]
SEG = [math.dist(PTS[i], PTS[(i + 1) % 6]) for i in range(6)]
CUM = [sum(SEG[:i]) for i in range(7)]
L = CUM[6]
S_U4, S_FL = CUM[1], CUM[2]
CORNERS = [CUM[2], CUM[3], CUM[4], CUM[5], CUM[6]]   # FL, FT, DT, D0, U0 (= next lap 0)
V_PRINT = (S_FL - S_U4) / 48.0                        # same print speed as before (18.5 mm/frame)
D_IN = Y_UP - Y_PART                                 # pass distance from U4 where the body meets the part
import os
LIFTS = int(os.environ.get("LIFTS", 2))               # front-lift carriages
Y_HAND = float(os.environ.get("HANDOVER_Y", -Y_PART))  # leader drum Y at which the next drone is sent (default: clears the part)
D_OUT = Y_UP - Y_HAND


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


def next_mark(s, mark):
    base = s - (s % L)
    t = base + mark
    return t if t >= s - 1e-6 else t + L


def free_ahead(s, leaders, horizon):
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
    if s[0] - s[-1] > L - 300:
        return None
    return s


LIFT_LOG = []


def simulate(delay):
    LIFT_LOG.clear()
    s0 = initial()
    if s0 is None:
        return None, "does not fit"
    s, v = list(s0), [0.0] * N
    base = [None] * N                                  # unwrapped s where the current pass started (None = not in a pass)
    pidx = [None] * N
    hist = [[] for _ in range(N)]
    prints, last_clear = [], 2                         # [drone, left U4, on part, cleared part]
    car = [[None, 0, 0] for _ in range(LIFTS)]        # front-lift carriages [owner, boarded, back down]: busy FL->FT, then an empty return
    for f in range(FRAMES + 1):
        for i in range(N):
            if base[i] is None and abs((s[i] % L) - S_U4) < 0.5 and v[i] < 0.5:
                k = len(prints)
                if (not prints or prints[-1][3] is not None) and f >= last_clear + delay.get(k, 0):
                    base[i], pidx[i] = s[i], k
                    prints.append([i, f, None, None])
        new_s, on_part = list(s), [False] * N
        for i in range(N):
            leaders = [pos(s[(i - j) % N]) for j in (1, 2) if N > j]
            horizon = VMAX * VMAX / (2 * ACC) + VMAX + 10
            free = free_ahead(s[i], leaders, horizon)
            lim = [v[i] + ACC, VMAX, math.sqrt(2 * ACC * max(0.0, free)), free]
            if base[i] is not None:
                dp = s[i] - base[i]
                if dp >= D_IN - 1e-6:                  # on the part: constant print speed
                    if free < V_PRINT:
                        return None, ("blocked", pidx[i])
                    if prints[pidx[i]][2] is None: prints[pidx[i]][2] = f
                    lim = [V_PRINT]
                    on_part[i] = True
                else:                                  # run in, arriving at print speed
                    lim.append(math.sqrt(V_PRINT ** 2 + 2 * ACC * (D_IN - dp)))
            else:
                hold = next_mark(s[i], S_U4) - s[i]
                lim += [math.sqrt(2 * ACC * max(0.0, hold)), hold]
            for c in CORNERS:
                dc = next_mark(s[i] + 1e-6, c % L) - s[i]
                lim.append(math.sqrt(VCORNER ** 2 + 2 * ACC * dc))
            m_fl = next_mark(s[i], S_FL)
            riding = any(c[0] == i for c in car)
            free_c = next((c for c in car if c[0] is None and f + 1 >= c[2]), None)
            if not riding and free_c is None:         # no carriage down: wait at the lift foot
                hfl = m_fl - s[i]
                lim += [math.sqrt(2 * ACC * max(0.0, hfl)), hfl]
            v[i] = max(0.0, min(lim))
            new_s[i] = s[i] + v[i]
            if not riding and free_c is not None and s[i] <= m_fl < new_s[i] - 1e-6:   # rolls off the foot onto a carriage
                free_c[0], free_c[1] = i, f + 1
            elif riding and new_s[i] >= next_mark(s[i] + 1e-6, CUM[3]) - 1e-6:
                c = next(c for c in car if c[0] == i)
                c[0], c[2] = None, f + 1 + (f + 1 - c[1])
                LIFT_LOG.append((i + 1, car.index(c) + 1, c[1], f + 1, c[2]))
            if base[i] is not None and new_s[i] - base[i] >= D_OUT:
                prints[pidx[i]][3] = f + 1
                last_clear = f + 1
                base[i] = pidx[i] = None
        s = new_s
        for i in range(N):
            hist[i].append((*pos(s[i]), on_part[i]))
    for ci, c in enumerate(car):                       # rides still under way at the end
        if c[0] is not None:
            LIFT_LOG.append((c[0] + 1, ci + 1, c[1], None, None))
    return (s0, hist, prints), None


delay, tries = {}, 0
while True:
    res, err = simulate(delay)
    if res or err == "does not fit": break
    k = err[1]
    delay[k] = delay.get(k, 0) + 2
    tries += 1
    if tries > 400: break
if res is None:
    print(f"N={N} FAIL {err}"); sys.exit(1)
s0, hist, prints = res
leave = [p[1] for p in prints]
clash = []
for f in range(FRAMES + 1):
    P = [hist[i][f] for i in range(N)]
    for a in range(N):
        for b in range(a + 1, N):
            if overlap(P[a][:2], P[b][:2], m=0):
                clash.append((f, a + 1, b + 1))
gaps = [b - a for a, b in zip(leave, leave[1:])]
idle = [b[2] - a[3] for a, b in zip(prints, prints[1:]) if a[3] is not None and b[2] is not None]
waits = [p[1] - q[3] for q, p in zip(prints, prints[1:]) if q[3] is not None]
# front lift = one carriage: a drone arriving at FL needs the lift empty and the carriage back down
LIFT_RET = 20
lift_bad = []
for i in range(N):
    for f in range(1, FRAMES + 1):
        y, z, _ = hist[i][f]; y0, z0, _ = hist[i][f - 1]
        if abs(y - Y_FRONT) < 1 and z < PZ + 1 and not (abs(y0 - Y_FRONT) < 1 and z0 < PZ + 1):
            for j in range(N):
                if j == i: continue
                yj, zj, _ = hist[j][max(0, f - LIFT_RET)]
                if abs(yj - Y_FRONT) < 1 and PZ + 1 < zj < ZT - 1:
                    lift_bad.append((f, i + 1, j + 1, round(zj)))
qlen = max(sum(1 for i in range(N) if abs(hist[i][f][0] - Y_UP) < 1 and hist[i][f][1] < PZ + 1) for f in range(FRAMES + 1))
print(f"N={N} prints={len(prints)} leave={leave} gaps={gaps} part_idle={idle} hold_waits={waits} delays={delay} "
      f"clashes={len(clash)} {clash[:5]} lift_conflicts={lift_bad[:5]} max_UP_queue={qlen}")
# strict single-carriage check: carriage is busy from a drone's arrival at FL until it is back down
# (drone at FT + an empty return as long as the loaded climb)
ev = []
for i in range(N):
    fl = ft = None
    for f in range(1, FRAMES + 1):
        y, z, _ = hist[i][f]
        if fl is None and abs(y - Y_FRONT) < 0.5 and z < ZT - 0.5 and not abs(hist[i][f-1][0] - Y_FRONT) < 0.5:
            fl = f
        if fl is not None and (z > ZT - 0.5 or y > Y_FRONT + 0.5):
            ft = f; ev.append((fl, ft)); fl = None
ev.sort()
cyc = [ft - fl + (ft - fl) for fl, ft in ev]
slack = [b[0] - (a[1] + (a[1] - a[0])) for a, b in zip(ev, ev[1:])]
print(f"   lift: climb={[ft-fl for fl,ft in ev][:4]} carriage_cycle={cyc[:4]} slack_to_next={slack[:8]}")
print("   carriage (drone, on at FL, at FT, back down):", LIFT_LOG[:8])
if QUIET: sys.exit(0)

ins = []
for k in range(N):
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
    H = [(y0, z0, False)] + hist[i][:FRAMES]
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

# ---- front-lift carriages (CARRIAGES=1): two carriages share the centre guide of each arm position, A on its
# front face, B on its back face. Each has fold-up arms under the drone's track rollers, A's arms on the -Y half
# of the roller, B's on the +Y half, so the two never meet. An empty carriage folds its arms up (clear of the
# loaded drone's pins), drops below the pass level, unfolds there and rises to meet the next drone from below.
if int(os.environ.get("CARRIAGES", 1)) and LIFTS == 2:
    MXX = 831.0
    def sxx(side, x): return x if side == "L" else MXX - x
    def srr(side, a, b):
        p, q = sxx(side, a), sxx(side, b)
        return (min(p, q), max(p, q))
    def box(name, x, y, z):
        return {"command": "solid.box", "params": dict(name=name, body_name=name, operation="new",
                length=x[1] - x[0], width=y[1] - y[0], height=z[1] - z[0],
                center=[(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2])}
    def comp(name, bodies):
        return [{"command": "component.create", "params": {"name": name, "parent": "root", "activate": False}},
                {"command": "component.move_bodies", "params": {"bodies": bodies, "component": name}}]
    CAR_DROP, PIV_X, PIV_Z = 50.0, -110.0, 80.0          # unfold depth below pass level; arm pivot (drone frame)
    geo, arms = [], []
    for c, sgn in (("A", -1), ("B", 1)):
        shoes = []
        for S in "LR":
            for tag, ya in (("Front", Y_FRONT - 95.0), ("Back", Y_FRONT + 95.0)):
                ys = (ya + 10, ya + 24) if sgn > 0 else (ya - 24, ya - 10)
                ym = (ya + 2, ya + 22) if sgn > 0 else (ya - 22, ya - 2)
                nm = f"Carriage {c} Shoe {S} {tag}"
                geo.append(box(nm, srr(S, -140, -121), ys, (PZ + 40, PZ + 150))); shoes.append(nm)
                an = f"Carriage {c} Arm {S} {tag}"
                geo.append(box(an, srr(S, -121, -62), ym, (PZ + 70, PZ + 90)))
                geo += comp(f"Lift Carriage {c} Arm {S} {tag}", [an])
                arms.append((c, S, tag, ya, f"Lift Carriage {c} Arm {S} {tag}"))
        geo += comp(f"Lift Carriage {c}", shoes)
    ins_extra = geo
    with open(f"{d}/anim6_inserts_{N}.json") as fh:
        ij = json.load(fh)
    ij["commands"] += ins_extra
    json.dump(ij, open(f"{d}/anim6_inserts_{N}.json", "w"), indent=1)

    def ease(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
    Hs = [[(pos(s0[i])[0], pos(s0[i])[1], False)] + hist[i][:FRAMES] for i in range(N)]
    for ci, c in enumerate(("A", "B")):
        z = [PZ] * (FRAMES + 1)
        fold = [0.0] * (FRAMES + 1)
        for (dk, cn, on, ft, back) in LIFT_LOG:
            if cn != ci + 1: continue
            end = ft if ft is not None else FRAMES
            for f in range(on, min(end, FRAMES) + 1):
                z[f] = Hs[dk - 1][f][1]
            if ft is None: continue
            t0, t1 = ft + 3, back - 4                  # fold + drop, unfold below the pass level, rise
            for f in range(ft, min(back, FRAMES) + 1):
                if f <= t0: zz, a = ZT, 0.0
                elif f <= t1: zz, a = ZT + (PZ - CAR_DROP - ZT) * ease((f - t0) / (t1 - t0)), 90.0 * ease((f - t0) / 3)
                elif f < back - 1: zz, a = PZ - CAR_DROP, 90.0 * (1 - ease((f - t1) / 3))
                else: zz, a = PZ - CAR_DROP * (back - f), 0.0
                z[f], fold[f] = zz, a
        name = f"Lift Carriage {c}"
        st.insert(0, {"command": "occurrence.ground", "params": {"occurrence": f"{name}:1", "grounded": False}})
        st.append({"command": "joint.create", "params": {"type": "slider", "name": f"Lift {c}", "flip": True, "quiet": True,
                   "limits": [[-400, 1200]],
                   "a": {"occurrence": 0, "point": [sxx("L", -130), Y_FRONT, PZ], "z": [0, 0, 1]},
                   "b": {"occurrence": f"{name}:1", "point": [sxx("L", -130), Y_FRONT, PZ], "z": [0, 0, 1]}}})
        keys.append({"joint": f"Lift {c}", "points": [[f, round(z[f] - PZ, 2)] for f in range(FRAMES + 1)]})
        for (cc, S, tag, ya, an) in arms:
            if cc != c: continue
            st.insert(0, {"command": "occurrence.ground", "params": {"occurrence": f"{an}:1", "grounded": False}})
            pt = [sxx(S, PIV_X), ya, PZ + PIV_Z]
            ax = [0, -1, 0] if S == "L" else [0, 1, 0]
            jn_ = f"Fold {c} {S} {tag}"
            st.append({"command": "joint.create", "params": {"type": "revolute", "name": jn_, "flip": True, "quiet": True,
                       "a": {"occurrence": f"{name}:1", "point": pt, "z": ax},
                       "b": {"occurrence": f"{an}:1", "point": pt, "z": ax}}})
            keys.append({"joint": jn_, "points": [[f, round(fold[f], 2)] for f in range(FRAMES + 1)]})
st.append({"command": "motion.study", "params": {"name": f"V6 Flow {N}", "steps": FRAMES, "keys": keys}})
json.dump({"commands": st}, open(f"{d}/anim6_study_{N}.json", "w"), indent=1)
