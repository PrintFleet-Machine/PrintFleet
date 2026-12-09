"""Conveyor tower v7 animation: N drones, one goes to the refill station and back, the rest keep printing.

Run: python gen_tower7_anim.py <dir> [N=8] [T=384]
  -> anim7_inserts_N.json, anim7_study_N.json (motion study "V7 Refill N")

Path (side view, -Y = front), every drone, s measured from U4:
  U4 -> print pass -> FL -> lift loop up -> FT -> overhead return, top run -> OE (right end, Y 1050)
  -> wrap down -> OB -> bottom run back -> QT -> queue loop down side -> D0 -> transfer -> U0 -> up -> U4.
Refill: the chosen drone stops at OE; the puller hooks it straight on along the spur to the station
(Y 1350), it dwells, then comes back to OE when the zone is clear and rejoins (others overtake it).

Seamless loop: warm up W frames from a compact queue, record T frames, and check that the canonical state
(positions mod the lap, speeds, print progress, time since last print start) at W+T equals the one at W.
Drum angle is a function of s (+600 deg per lap = 5 x the 120 deg stripe pitch), so drums match too.
"""
import json, math, sys

d = sys.argv[1].rstrip("/")
N = int(sys.argv[2]) if len(sys.argv) > 2 else 8
T = int(sys.argv[3]) if len(sys.argv) > 3 else 384
W = int(sys.argv[4]) if len(sys.argv) > 4 else 3 * 384
TRIG = int(sys.argv[5]) if len(sys.argv) > 5 else 30      # arm the refill this many frames after W
R = 300.0 / math.pi
ZT, ZB = 2160.0, 1830.0
PZ, Z0 = 1300.0 + R, 100.0 + R
Y_FRONT, Y_UP, Y_DOWN, Y_END, Y_ST = -440.0, 450.0, 750.0, 1050.0, 1350.0
SPUR = Y_ST - Y_END
DRONE, SHELF, PULLER = "Passive Drone v7", "Shelf v7", "Refill Puller v7"
PRINT_FR = 48
BOX = (-125.0, 125.0, -96.0, 165.0)
MARGIN = 10.0
VMAX, ACC, VCORNER = 50.0, 8.0, 6.0
MOVE_FR, DWELL = 18, 54

PTS = [(Y_UP, PZ), (Y_FRONT, PZ), (Y_FRONT, ZT), (Y_END, ZT), (Y_END, ZB), (Y_DOWN, ZB), (Y_DOWN, Z0), (Y_UP, Z0)]
NP = len(PTS)
SEG = [math.dist(PTS[i], PTS[(i + 1) % NP]) for i in range(NP)]
CUM = [sum(SEG[:i]) for i in range(NP + 1)]
L = CUM[NP]
S_U4, S_FL, S_FT, S_OE = 0.0, CUM[1], CUM[2], CUM[3]
CORNERS = [CUM[2], CUM[3], CUM[4], CUM[5], CUM[6], CUM[7]]
V_PRINT = S_FL / PRINT_FR
A_PRINT = S_FL / R * 180 / math.pi
A_LAP = 600.0


def pos(s):
    s %= L
    for i in range(NP):
        if s <= CUM[i + 1] + 1e-9:
            u = (s - CUM[i]) / SEG[i]
            a, b = PTS[i], PTS[(i + 1) % NP]
            return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u


def overlap(p, q, m=MARGIN):
    return (p[0] + BOX[0] - m < q[0] + BOX[1] and q[0] + BOX[0] - m < p[0] + BOX[1] and
            p[1] + BOX[2] - m < q[1] + BOX[3] and q[1] + BOX[2] - m < p[1] + BOX[3])


def next_mark(s, mark):
    t = s - (s % L) + mark
    return t if t >= s - 1e-6 else t + L


def free_ahead(s, obst, horizon):
    step, ds = 2.0, 0.0
    while ds < horizon:
        p = pos(s + ds + step)
        if any(overlap(p, q) for q in obst):
            lo, hi = ds, ds + step
            for _ in range(14):
                mid = (lo + hi) / 2
                if any(overlap(pos(s + mid), q) for q in obst): hi = mid
                else: lo = mid
            return lo
        ds += step
    return horizon


def ease(u): return u * u * (3 - 2 * u)


def drum(s):
    lap, r = divmod(s - S_U4, L)
    if r <= S_FL: g = r / R * 180 / math.pi
    elif r <= S_FT: g = A_PRINT + (A_LAP - A_PRINT) * (r - S_FL) / (S_FT - S_FL)
    else: g = A_LAP
    return lap * A_LAP + g


def initial():
    s = [S_U4]
    for _ in range(1, N):
        t = s[-1]
        while any(overlap(pos(t), pos(x)) for x in s[-2:]):
            t -= 1.0
        s.append(t)
    return s


def simulate(frames, trig_at=None):
    s, v = initial(), [0.0] * N
    pstart = [None] * N
    pbase = [0.0] * N
    last_start = -10 ** 9
    # refill: phase None/armed/out/dwell/wait/back, puller offset u (0 = at OE, SPUR = at the station)
    rf = {"k": None, "ph": None, "t0": 0, "u": 0.0, "pu": SPUR, "pmv": None, "done": False}
    hist, states = [], []
    for f in range(frames + 1):
        # ---- record state at the start of frame f ----
        spur_u = rf["u"] if rf["ph"] in ("out", "dwell", "wait", "back") else 0.0
        hist.append([(s[i], spur_u if i == rf["k"] else 0.0, pstart[i]) for i in range(N)] + [rf["pu"]])
        canon = sorted((round((s[i] - S_U4) % L, 1), round(v[i], 1),
                        -1 if pstart[i] is None else f - pstart[i]) for i in range(N))
        states.append((tuple(canon), min(f - last_start, 999), rf["ph"], round(rf["pu"], 1)))
        # ---- arm the refill: first drone to pass FT after trig_at ----
        if trig_at is not None and f >= trig_at and rf["k"] is None and not rf["done"]:
            for i in range(N):
                if (s[i] % L) > S_FT and (s[i] % L) < S_FT + 400 and pstart[i] is None:
                    rf.update(k=i, ph="armed")
                    break
        # ---- puller moves ----
        k = rf["k"]
        if rf["pmv"]:
            a, b, f0 = rf["pmv"]
            uu = min(1.0, (f - f0) / MOVE_FR)
            rf["pu"] = a + (b - a) * ease(uu)
            if uu >= 1.0: rf["pmv"] = None
        if rf["ph"] == "armed" and rf["pu"] == SPUR and not rf["pmv"] and next_mark(s[k], S_OE) - s[k] < 1200:
            rf["pmv"] = (SPUR, 0.0, f)
        if rf["done"] and rf["k"] is not None and rf["pu"] == 0.0 and not rf["pmv"] and \
                s[k] - rf["rejoin"] > 300:
            rf["pmv"] = (0.0, SPUR, f)
            rf["k"] = None
        # ---- refill drone on the spur ----
        if rf["ph"] == "out":
            uu = min(1.0, (f - rf["t0"]) / MOVE_FR)
            rf["u"] = rf["pu"] = SPUR * ease(uu)
            if uu >= 1.0: rf.update(ph="dwell", t0=f)
        elif rf["ph"] == "dwell":
            if f - rf["t0"] >= DWELL: rf.update(ph="wait")
        elif rf["ph"] == "wait":
            busy = any(i != k and -600 < ((s[i] - S_OE + L / 2) % L) - L / 2 < 450 for i in range(N))
            if not busy: rf.update(ph="back", t0=f)
        elif rf["ph"] == "back":
            uu = min(1.0, (f - rf["t0"]) / MOVE_FR)
            rf["u"] = rf["pu"] = SPUR * (1 - ease(uu))
            if uu >= 1.0:
                rf.update(ph=None, u=0.0, pu=0.0, done=True, rejoin=s[k])
        # ---- print starts ----
        for i in range(N):
            if pstart[i] is None and min(s[i] % L, L - s[i] % L) < 0.5 and v[i] < 0.5 and f >= last_start + PRINT_FR and f >= 2:
                if rf["ph"] in ("out", "dwell", "wait", "back") and i == k: continue
                pstart[i] = f
                pbase[i] = round(s[i] / L) * L
                s[i] = pbase[i]
                last_start = f
                break
        # ---- motion ----
        off = rf["ph"] in ("out", "dwell", "wait", "back")
        extra = []
        if off: extra.append((Y_END + rf["u"], ZT))
        if rf["ph"] == "back": extra.append((Y_END, ZT))
        new_s = list(s)
        for i in range(N):
            if off and i == k:
                v[i] = 0.0
                continue
            obst = [pos(s[j]) for j in range(N) if j != i and not (off and j == k)
                    and 0 < (s[j] - s[i]) % L < L / 2] + extra
            if pstart[i] is not None:
                if free_ahead(s[i], obst, V_PRINT + 4) < V_PRINT:
                    raise RuntimeError(f"print blocked: drone {i + 1} frame {f}")
                p = f + 1 - pstart[i]
                new_s[i] = next_mark(s[i] - 1e-6, S_U4) + min(p * V_PRINT, S_FL) if p * V_PRINT < S_FL \
                    else s[i] - (s[i] % L) + S_FL
                if p >= PRINT_FR:
                    pstart[i] = None
                    v[i] = 0.0
                else:
                    v[i] = V_PRINT
                continue
            horizon = VMAX * VMAX / (2 * ACC) + VMAX + 10
            free = free_ahead(s[i], obst, horizon)
            holds = [next_mark(s[i], S_U4) - s[i]]
            if rf["ph"] == "armed" and i == k:
                holds.append(next_mark(s[i], S_OE) - s[i])
            vmax = min(v[i] + ACC, VMAX, math.sqrt(2 * ACC * max(0.0, free)), free)
            for h in holds:
                vmax = min(vmax, math.sqrt(2 * ACC * max(0.0, h)), h)
            for c in CORNERS:
                dc = next_mark(s[i] + 1e-6, c) - s[i]
                vmax = min(vmax, math.sqrt(VCORNER ** 2 + 2 * ACC * dc))
            v[i] = max(0.0, vmax)
            new_s[i] = s[i] + v[i]
        s = new_s
        # arrived at OE and stopped -> hook it out (puller must be waiting at OE)
        if rf["ph"] == "armed" and abs(next_mark(s[k] - 0.5, S_OE) - s[k]) < 0.5 and v[k] < 0.5 \
                and rf["pu"] == 0.0 and not rf["pmv"]:
            rf.update(ph="out", t0=f + 1)
    return hist, states


def world(h):
    sv, u, _ = h
    y, z = pos(sv)
    return y + u, z


if __name__ == "__main__":
    # 1. steady state without the refill: period 48 from W on?
    hist0, st0 = simulate(W + 2 * PRINT_FR)
    print("steady 48:", st0[W] == st0[W + PRINT_FR], " steady 96:", st0[W] == st0[W + 2 * PRINT_FR])
    # 2. with the refill
    hist, st = simulate(W + T, trig_at=W + TRIG)
    ok = st[W] == st[W + T]
    print(f"N={N} T={T} W={W} loop_ok={ok}")
    if not ok:
        a, b = st[W], st[W + T]
        print(" start", a[1:], a[0])
        print(" end  ", b[1:], b[0])
    # clash check over the window
    clash = 0
    for f in range(W, W + T + 1):
        P = [world(hist[f][i]) for i in range(N)]
        for a in range(N):
            for b in range(a + 1, N):
                if overlap(P[a], P[b], m=0): clash += 1
    starts = [f for f in range(W, W + T) if any(h[2] == f for h in hist[f + 1][:N])]
    k_ref = next((i for i in range(N) if any(hist[f][i][1] > 0 for f in range(W, W + T))), None)
    out = [f - W for f in range(W, W + T) if hist[f][k_ref][1] > 0] if k_ref is not None else []
    print(f"clashes={clash} print starts (rel)={[x - W for x in starts]} refill drone={k_ref and k_ref + 1} "
          f"off-loop frames {out[:1]}..{out[-1:]}")
    if not ok or clash: sys.exit(1)

    H = hist[W:W + T + 1]
    ins = []
    for i in range(N):
        y, z = world(H[0][i])
        p = {"path": f"{d}/{DRONE}.sc", "translate": [0, round(y, 3), round(z, 3)], "structure": True, "flexible": True}
        if i: p["reuse"] = True
        ins.append({"command": "component.insert_design", "params": p})
    ins.append({"command": "component.insert_design",
                "params": {"path": f"{d}/{SHELF}.sc", "translate": [0, 0, -50.0], "structure": True}})
    pu0 = H[0][N]
    ins.append({"command": "component.insert_design",
                "params": {"path": f"{d}/{PULLER}.sc", "translate": [0, Y_END + pu0, ZT], "structure": True,
                           "flexible": True}})
    json.dump({"commands": ins}, open(f"{d}/anim7_inserts_{N}.json", "w"), indent=1)

    def jn(k, j): return j if k == 1 else f"{DRONE}:{k}: {j}"

    st_cmds = [{"command": "occurrence.ground", "params": {"occurrence": f"{DRONE}:{k}", "grounded": False}}
               for k in range(1, N + 1)]
    st_cmds.append({"command": "occurrence.ground", "params": {"occurrence": f"{SHELF}:1", "grounded": True}})
    st_cmds.append({"command": "occurrence.ground", "params": {"occurrence": f"{PULLER}:1", "grounded": False}})
    keys = []
    F = T - 3                                     # last keyed frame; frame T equals frame 0
    for i in range(N):
        k = i + 1
        y0, z0 = world(H[0][i])
        fr = {"origin": [500, y0, z0], "z": [1, 0, 0], "x": [0, 1, 0]}
        st_cmds.append({"command": "joint.create", "params": {
            "type": "planar", "name": f"Travel {k}", "flip": True,
            "limits": [[-6000, 6000], [-3000, 3000], [0, 0]], "quiet": True,
            "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": f"{DRONE}:{k}", "frame": fr}}})
        P = [world(H[f][i]) for f in range(F + 1)]
        keys += [{"joint": f"Travel {k}", "index": 0, "points": [[f, round(p[0] - y0, 2)] for f, p in enumerate(P)]},
                 {"joint": f"Travel {k}", "index": 1, "points": [[f, round(p[1] - z0, 2)] for f, p in enumerate(P)]}]
        a0 = drum(H[0][i][0])
        a0 -= a0 % 120.0                         # key relative to a stripe-equivalent zero
        keys.append({"joint": jn(k, "Drum Spin"),
                     "points": [[f, round(drum(H[f][i][0]) - a0, 2)] for f in range(F + 1)]})
        hx = []
        for f in range(F + 1):
            ps = H[f][i][2]
            hx.append([f, round(260.0 * math.sin(2 * math.pi * (W + f - ps) / 8.0), 2) if ps is not None else 0.0])
        keys += [{"joint": jn(k, "Build Head X"), "points": hx},
                 {"joint": jn(k, "Support Head X"), "points": [[f, -x] for f, x in hx]}]
    fr = {"origin": [500, Y_END + pu0, ZT], "z": [1, 0, 0], "x": [0, 1, 0]}
    st_cmds.append({"command": "joint.create", "params": {
        "type": "planar", "name": "Puller Travel", "flip": True,
        "limits": [[-6000, 6000], [-3000, 3000], [0, 0]], "quiet": True,
        "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": f"{PULLER}:1", "frame": fr}}})
    keys += [{"joint": "Puller Travel", "index": 0, "points": [[f, round(H[f][N] - pu0, 2)] for f in range(F + 1)]},
             {"joint": "Puller Travel", "index": 1, "points": [[0, 0.0], [F, 0.0]]}]
    st_cmds.append({"command": "motion.study", "params": {"name": f"V7 Refill {N}", "steps": F, "keys": keys}})
    json.dump({"commands": st_cmds}, open(f"{d}/anim7_study_{N}.json", "w"), indent=1)
    print("written", len(keys), "key tracks")
