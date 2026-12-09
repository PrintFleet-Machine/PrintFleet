"""Conveyor tower v7, route v2 option B: 50 mm corner chamfers on the drone (C50 octagon), the queue's two
180-degree turns as real r150 semicircles (300 mm sprocket span), and a fixed 430 mm drone pitch along the path.
Built from the 20-drone route v2 sim, refill + service + shelf swap in one
seamless loop.

Route: print track -> lift up (Y -440) -> over the lift top -> down the lift back run to pass #7 (Y -140) -> up the
return near end -> along the return top -> down the return far end to pass #9 (Y 750) -> up the queue bump ->
Down 1 (Y 1050) -> bottom turn -> Up (Y 750) -> top turn (Z 1700) -> Down 2 (Y 450) -> print track.
The two dip columns take one drone at a time (zone hold), like a single-track block.

Refill and service share the refill loop at the top of Down 1 (OE), one trip at a time:
  refill  - the drone is held at OE, hooked, carried to the refill station (Y 1400), waits two passing drones and
            comes back into a gap.
  service - the next drone is held at OE, hooked, carried past the station to the service column (Y 1730), the
            carriage lowers it, the operator at the back lifts it off, holds it, puts it back, the carriage takes it
            up and the hook brings it back to OE into a gap.

Heads (user rule): still on the print pass and while off the loop; moving while the drone travels and queues.

Run: python gen_tower7_anim6.py <dir> [N=20] [N_ARM=2] [GSTEP=3]
  -> anim7r_inserts.json, anim7r_setup.json, anim7r_studies.json, anim7r_meta.json
"""
import json, math, sys

d = sys.argv[1].rstrip("/")
N = int(sys.argv[2]) if len(sys.argv) > 2 else 14
N_ARM = int(sys.argv[3]) if len(sys.argv) > 3 else 2
GSTEP = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
R = 300.0 / math.pi
ZT, ZB = 2160.0, 1700.0
DIP = 170.0
Z7, Z9 = ZT - DIP, ZT - DIP
Z0 = 100.0 + R
PZ_A = 390.0 + R
PZ_B = Z0 + 60.0
Y_FRONT, Y_LB, Y_UP, Y_MID, Y_END, Y_ST, Y_SV = -440.0, -140.0, 450.0, 750.0, 1050.0, 1400.0, 1730.0
Y_RF = Y_MID
Y_S = 1500.0
DRONE = "Passive Drone v7 C50"
PULLER, CARR, OPER = "Refill Puller v7", "Service Carriage v7", "Operator v7"
PRINT_FR = 48
BOX = (-125.0, 125.0, -96.0, 165.0)
MARGIN = 10.0
CH = 50.0                        # corner chamfer on the drone frame (45 deg)
PITCH = 430.0                    # fixed drone pitch along the path (option B)
RT = 150.0                       # turn radius of the two queue turns
VARC = 25.0                      # speed limit on the turns
VMAX, ACC, VCORNER = 50.0, 8.0, 6.0
PASS = Y_UP - Y_FRONT
V_PRINT = PASS / PRINT_FR
A_PRINT = PASS / R * 180 / math.pi
DISK = 30.0
SW1, SW2 = 164, 173
CLR = 265.0                      # zone clearance either side of a dip column
SPUR = Y_ST - Y_END              # puller park = over the refill station
SVD = Y_SV - Y_END               # hook travel to the service column
Z_SVC = 967.0
Y_OUT, Z_OUT = Y_SV + 330.0, 842.0
MOVE_FR, SV_MOVE_FR = 18, 30
DOWN_FR, LIFT_FR, PULL_FR, HOLD_FR = 22, 6, 16, 30
RB_OFF = 6
RF_ARM = 10
SHOULDER_Z, ARM_L, HAND_DY, HAND_DZ = 1450.0, 650.0, 175.0, 140.0   # operator faces -Y (mirrored)
YP_IDLE, REACH_FR = Y_SV + 800.0, 18


def geo(pz):
    """skeleton vertices (as before) + the real path: lines and the two r150 semicircles.
    returns pts, prims, cum: cum[i] is the path mark of vertex i (rounded vertices: see below), cum[NP] = L"""
    pts = [(Y_FRONT, ZT), (Y_LB, ZT), (Y_LB, Z7), (Y_LB, ZT), (Y_RF, ZT), (Y_RF, Z9), (Y_RF, ZT), (Y_END, ZT),
           (Y_END, Z0), (Y_MID, Z0), (Y_MID, ZB), (Y_UP, ZB), (Y_UP, pz), (Y_FRONT, pz)]
    cb = ((Y_END + Y_MID) / 2, Z0 + RT)          # bottom turn centre
    ct = ((Y_MID + Y_UP) / 2, ZB - RT)           # top turn centre
    prims = [("L", pts[i], pts[i + 1]) for i in range(7)]
    prims += [("L", pts[7], (Y_END, Z0 + RT)), ("A", cb, 0.0, -math.pi),
              ("L", (Y_MID, Z0 + RT), (Y_MID, ZB - RT)), ("A", ct, 0.0, math.pi),
              ("L", (Y_UP, ZB - RT), pts[12]), ("L", pts[12], pts[13]), ("L", pts[13], pts[0])]
    lens = [math.dist(p[1], p[2]) if p[0] == "L" else RT * abs(p[3] - p[2]) for p in prims]
    pc = [sum(lens[:i]) for i in range(len(prims) + 1)]
    cum = pc[:8] + [pc[8], pc[9], pc[10], pc[11] - RT, pc[12], pc[13], pc[14]]
    return pts, (prims, lens, pc), cum


GEO = geo(PZ_A)
NP = len(GEO[0])
L = GEO[2][NP]
S_XE = GEO[2][11]                    # top of Down 2
S_FT, S_OE = 0.0, GEO[2][7]


def corners(G):
    """(mark, speed limit): sharp vertices at VCORNER, the two semicircles at VARC"""
    c = [(G[2][i], VCORNER) for i in (1, 2, 3, 4, 5, 6, 7, 12, 13)] + [(G[2][NP], VCORNER)]
    pc = G[1][2]
    for a in (8, 10):
        c += [(pc[a] + (pc[a + 1] - pc[a]) * u, VARC) for u in (0.0, 0.34, 0.67)]
    return c


CORNERS = corners(GEO)
PZ = PZ_A
S_HOLD = S_XE + ZB - PZ_A - 20.0
ZONES = [(GEO[2][1] - CLR, GEO[2][3] + CLR), (GEO[2][4] - CLR, GEO[2][6] + CLR)]


def set_pz(pz, s=None):
    global GEO, PZ, L, CORNERS
    if abs(pz - PZ) > 1e-9:
        L_old = L
        PZ, GEO = pz, geo(pz)
        L = GEO[2][NP]
        CORNERS = corners(GEO)
        if s is not None:
            for i in range(len(s)):
                lap, r = divmod(s[i], L_old)
                if r > S_HOLD + 0.5: raise RuntimeError("drone past the hold mark while the print height changes")
                s[i] = lap * L + r


def s_u4(pz=None): return S_XE + ZB - (PZ if pz is None else pz)


def pos(s):
    prims, lens, pc = GEO[1]
    s %= L
    for i, p in enumerate(prims):
        if s <= pc[i + 1] + 1e-9 and lens[i] > 1e-9:
            u = (s - pc[i]) / lens[i]
            if p[0] == "L":
                a, b = p[1], p[2]
                return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            th = p[2] + (p[3] - p[2]) * u
            return p[1][0] + RT * math.cos(th), p[1][1] + RT * math.sin(th)
    return GEO[0][0]


# C50 octagon: box Y +-125, Z -96..+165 with 45-deg corner chamfers.  Two of them (same orientation) touch
# when the offset (dy, dz) reaches the Minkowski octagon: |dy| 250, |dz| 261, |dy| + |dz| = 2 * (sum of the
# box half-diagonals less the chamfers) = (125 + 165 - CH) + (125 + 96 - CH).
OCT_D = (BOX[1] + BOX[3] - CH) + (BOX[1] - BOX[2] - CH)


def overlap(p, q, m=MARGIN):
    dy, dz = abs(p[0] - q[0]), abs(p[1] - q[1])
    return (dy < BOX[1] - BOX[0] + m and dz < BOX[3] - BOX[2] + m and dy + dz < OCT_D + m * math.sqrt(2))


def next_mark(s, mark):
    t = s - (s % L) + mark
    return t if t >= s - 1e-6 else t + L


def crossed(a, b, mark):
    m = next_mark(a + 1e-6, mark)
    return a < m <= b + 1e-9


def in_zone(s, z): return 1e-6 < (s - z[0]) % L < z[1] - z[0]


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


def lerp(a, b, t, t0, t1):
    if t <= t0: return a
    if t >= t1: return b
    return a + (b - a) * ease((t - t0) / (t1 - t0))


SCENE_A = dict(pz=PZ_A, lift=90.0, a=90.0, latch=0.0, by=Y_S, bb=80.0, c=140.0, keep=0.0)
SCENE_B = dict(pz=PZ_B, lift=130.0, a=1300.0, latch=35.0, by=0.0, bb=130.0, c=80.0, keep=1.0)


def scene(phase, t):
    if phase in ("A", "holdA"): return dict(SCENE_A)
    if phase in ("B", "holdB"): return dict(SCENE_B)
    if phase == "swap1":
        if t <= 68: lift = lerp(90, 1305, t, 0, 60)
        elif t < 152: lift = lerp(1305, 75, t, 68, 127)
        else: lift = lerp(75, 130, t, 152, 164)
        a = lift if t <= 68 else max(lift, 1300.0)
        c = lerp(140, 160, t, 0, 12) if t < 132 else lerp(160, 80, t, 132, 152)
        return dict(pz=lerp(PZ_A, PZ_B, t, 0, 30), lift=lift, a=a, latch=lerp(0, 35, t, 60, 68),
                    by=lerp(Y_S, 0, t, 102, 152), bb=max(80.0, lift) if t >= 152 else 80.0, c=c, keep=1.0)
    if phase == "swap2":
        if t <= 12: lift = lerp(130, 75, t, 0, 12)
        elif t <= 113: lift = lerp(75, 1305, t, 45, 105)
        else: lift = lerp(1305, 90, t, 113, 173)
        a = max(lift, 1300.0) if t <= 113 else lift
        c = lerp(80, 160, t, 0, 20) if t < 72 else lerp(160, 140, t, 72, 80)
        return dict(pz=lerp(PZ_B, PZ_A, t, 0, 30), lift=lift, a=a, latch=lerp(35, 0, t, 105, 113),
                    by=lerp(0, Y_S, t, 20, 70), bb=max(80.0, lift) if t <= 12 else 80.0, c=c,
                    keep=lerp(1, 0, t, 20, 70))
    raise ValueError(phase)


# ---- trips on the refill loop: (y, z, carriage z, hook offset from OE) for the drone off the loop ----
def trip_pose(kind, ph, t):
    if ph == "out":
        D = SPUR if kind == "refill" else SVD
        u = D * ease(min(1, t / (MOVE_FR if kind == "refill" else SV_MOVE_FR)))
        return Y_END + u, ZT, ZT, u
    if ph in ("dwell", "wait"): return Y_ST, ZT, ZT, SPUR
    if ph == "back":
        D = SPUR if kind == "refill" else SVD
        u = D * (1 - ease(min(1, t / (MOVE_FR if kind == "refill" else SV_MOVE_FR))))
        return Y_END + u, ZT, ZT, u
    if ph == "down":
        z = ZT + (Z_SVC - ZT) * ease(min(1, t / DOWN_FR)); return Y_SV, z, z, SVD
    if ph == "lift": return Y_SV, Z_SVC + 40 * ease(min(1, t / LIFT_FR)), Z_SVC, SVD
    if ph in ("pull", "push"):
        u = ease(min(1, t / PULL_FR))
        if ph == "push": u = 1 - u
        return Y_SV + (Y_OUT - Y_SV) * u, Z_SVC + 40 + (Z_OUT - Z_SVC - 40) * u, Z_SVC, SVD
    if ph == "hold": return Y_OUT, Z_OUT, Z_SVC, SVD
    if ph == "set": return Y_SV, Z_SVC + 40 * (1 - ease(min(1, t / LIFT_FR))), Z_SVC, SVD
    if ph == "up":
        z = Z_SVC + (ZT - Z_SVC) * ease(min(1, t / DOWN_FR)); return Y_SV, z, z, SVD
    if ph == "wait_top": return Y_SV, ZT, ZT, SVD
    raise ValueError(ph)


TIMED = {"down": ("lift", DOWN_FR), "lift": ("pull", LIFT_FR), "pull": ("hold", PULL_FR),
         "hold": ("push", HOLD_FR), "push": ("set", PULL_FR), "set": ("up", LIFT_FR), "up": ("wait_top", DOWN_FR)}
OFF = ("out", "dwell", "wait", "back", "down", "lift", "pull", "hold", "push", "set", "up", "wait_top")
TRIPS = ("refill", "service")


def motion(s, v, pstart, pbase, f, holds_for, off=(), extra=()):
    new_s = list(s)
    su4 = s_u4()
    occ = [{j for j in range(N) if j not in off and in_zone(s[j], z)} for z in ZONES]
    for i in range(N):
        if i in off:
            v[i] = 0.0
            continue
        obst = [pos(s[j]) for j in range(N) if j != i and j not in off and 0 < (s[j] - s[i]) % L < L / 2] + list(extra)
        if pstart[i] is not None:
            if free_ahead(s[i], obst, V_PRINT + 4) < V_PRINT:
                raise RuntimeError(f"print blocked: drone {i + 1} frame {f}")
            p = f + 1 - pstart[i]
            new_s[i] = pbase[i] + min(p * V_PRINT, PASS)
            if p >= PRINT_FR:
                pstart[i] = None
                v[i] = 0.0
            else:
                v[i] = V_PRINT
            continue
        horizon = VMAX * VMAX / (2 * ACC) + VMAX + 10
        free = free_ahead(s[i], obst, horizon)
        gaps = [(s[j] - s[i]) % L for j in range(N) if j != i and j not in off]
        if gaps: free = min(free, min(gaps) - PITCH)
        holds = [next_mark(s[i], su4) - s[i]] + holds_for(i)
        for zi, z in enumerate(ZONES):
            if occ[zi] - {i} and i not in occ[zi]:
                holds.append(next_mark(s[i], z[0]) - s[i])
        vmax = min(v[i] + ACC, VMAX, math.sqrt(2 * ACC * max(0.0, free)), free)
        for h in holds:
            vmax = min(vmax, math.sqrt(2 * ACC * max(0.0, h)), h)
        for cc, vc in CORNERS:
            dc = next_mark(s[i] + 1e-6, cc) - s[i]
            vmax = min(vmax, math.sqrt(vc ** 2 + 2 * ACC * dc))
        v[i] = max(0.0, vmax)
        new_s[i] = s[i] + v[i]
        # a drone may enter a zone only if it is empty (two can reach the zone edge in one frame)
        for zi, z in enumerate(ZONES):
            if i not in occ[zi] and in_zone(new_s[i], z):
                occ[zi].add(i)
    return new_s


def packed():
    """settle from an even spread into the hold: the same rules as the loop end, so the state repeats exactly"""
    s = [S_HOLD - (PITCH + 40.0) * k for k in range(N)]
    v, ps, pb = [0.0] * N, [None] * N, [0.0] * N
    for f in range(3000):
        s_ = s
        s = motion(s, v, ps, pb, f, lambda i: [next_mark(s_[i], S_HOLD) - s_[i]])
        if f > 5 and max(v) < 1e-9: break
    else:
        raise RuntimeError("packing did not settle")
    return s


def simulate(fmax=8000):
    s = packed()
    v, pstart, pbase = [0.0] * N, [None] * N, [0.0] * N
    phase, t0, prints = "A", 0, 0
    hold_on, exempt = False, set()
    last_start = -10 ** 9
    hist, prints_log, marks, events = [], [], {"A": 0}, []
    tr = {"q": list(TRIPS), "kind": None, "k": None, "ph": None, "t0": 0, "n_oe": 0, "t_d": 0, "rejoin": 0.0}
    pu, pmv = SPUR, None
    state0 = None
    for f in range(fmax):
        sc = scene(phase, f - t0)
        set_pz(sc["pz"], s)
        k, ph = tr["k"], tr["ph"]
        tp = trip_pose(tr["kind"], ph, f - tr["t0"]) if ph in OFF else None
        row = []
        for i in range(N):
            y, z = pos(s[i])
            off_i = i == k and tp is not None
            if off_i: y, z = tp[0], tp[1]
            row.append((y, z, s[i], pstart[i], off_i))
        cz = tp[2] if tp is not None and tr["kind"] == "service" else ZT
        hist.append({"d": row, "sc": sc, "ph": phase, "su4": s_u4(), "L": L, "pu": pu, "cz": cz,
                     "sph": ph if tr["kind"] == "service" else None, "st": f - tr["t0"], "sk": k})
        canon = tuple(sorted((round(s[i] % L, 1), round(v[i], 1)) for i in range(N)))
        if f == 0: state0 = canon
        # ---- phase logic ----
        if phase in ("holdA", "holdB") and not exempt and all(s[i] % L <= S_HOLD + 0.5 for i in range(N)):
            phase, t0 = ("swap1" if phase == "holdA" else "swap2"), f
            marks[phase] = f
        if phase in ("swap1", "swap2"):
            ln = SW1 if phase == "swap1" else SW2
            if f - t0 >= ln and max(v) < 1e-9:
                nxt = "B" if phase == "swap1" else "A"
                if nxt == "A":
                    if canon != state0 or pu != SPUR:
                        raise RuntimeError("state at release differs from frame 0")
                    return hist, prints_log, marks, f, events
                phase, t0, prints, hold_on, exempt, last_start = nxt, f, 0, False, set(), -10 ** 9
                marks[nxt] = f
        # ---- arm the next trip (phase A only, puller parked) ----
        if phase == "A" and f >= RF_ARM and tr["k"] is None and tr["q"] and pu == SPUR and not pmv:
            for i in range(N):
                if S_FT < (s[i] % L) < S_FT + 400 and pstart[i] is None:
                    tr.update(kind=tr["q"].pop(0), k=i, ph="armed")
                    events.append((tr["kind"] + " armed", f))
                    break
        k = tr["k"]
        # ---- puller (hook) ----
        if pmv:
            a, b, f0, n = pmv
            uu = min(1.0, (f - f0) / n)
            pu = a + (b - a) * ease(uu)
            if uu >= 1.0: pmv = None
        if tr["ph"] == "armed" and pu == SPUR and not pmv and next_mark(s[k], S_OE) - s[k] < 1200:
            pmv = (SPUR, 0.0, f, MOVE_FR)
        if tr["ph"] == "rejoined" and pu == 0.0 and not pmv and s[k] - tr["rejoin"] > 300:
            pmv = (0.0, SPUR, f, MOVE_FR)
            tr.update(k=None, ph=None, kind=None)
            k = None
        # ---- the drone off the loop ----
        ph, tt = tr["ph"], f - tr["t0"]
        busy = lambda: any(i != k and ((S_OE - s[i]) % L < 600 or overlap(pos(s[i]), (Y_END, ZT), m=40))
                           for i in range(N))
        if ph == "out":
            n = MOVE_FR if tr["kind"] == "refill" else SV_MOVE_FR
            if tt < n: pu = trip_pose(tr["kind"], ph, tt + 1)[3]
            else:
                pu = SPUR if tr["kind"] == "refill" else SVD
                tr.update(ph="dwell" if tr["kind"] == "refill" else "down", t0=f)
        elif ph in ("dwell", "wait"):
            if tr["n_oe"] >= 2 and f >= tr["t_d"] + RB_OFF:
                if not busy(): tr.update(ph="back", t0=f)
                else: tr["ph"] = "wait"
        elif ph in TIMED and tt >= TIMED[ph][1]:
            tr.update(ph=TIMED[ph][0], t0=f)
        elif ph == "wait_top" and not busy():
            tr.update(ph="back", t0=f)
        elif ph == "back":
            n = MOVE_FR if tr["kind"] == "refill" else SV_MOVE_FR
            if tt < n: pu = trip_pose(tr["kind"], ph, tt + 1)[3]
            else:
                pu = 0.0
                tr.update(ph="rejoined", rejoin=s[k])
                events.append((tr["kind"] + " back at OE", f))
        off = {k} if tr["ph"] in OFF else set()
        extras_done = not tr["q"] and tr["k"] is None and not pmv
        # ---- print starts ----
        su4 = s_u4()
        if phase in ("A", "B", "holdA", "holdB"):
            for i in range(N):
                if i in off: continue
                if pstart[i] is None and abs(s[i] % L - su4) < 0.5 and v[i] < 0.5 and f >= last_start + PRINT_FR:
                    pstart[i] = f
                    s[i] = pbase[i] = s[i] - (s[i] % L) + su4
                    last_start = f
                    prints_log.append((i, f, "A" if phase in ("A", "holdA") else "B"))
                    if phase in ("A", "B"):
                        prints += 1
                        if prints >= N_ARM and (phase == "B" or extras_done):
                            hold_on = True
                            phase = "hold" + phase
                            marks[phase] = f
                            for j in range(N):
                                r = s[j] % L
                                if not (r < S_HOLD and v[j] ** 2 / (2 * ACC) < S_HOLD - r - 0.5):
                                    exempt.add(j)
                    break
        # ---- motion ----
        extra = []
        if tr["ph"] in OFF:
            tp = trip_pose(tr["kind"], tr["ph"], f - tr["t0"])
            extra.append((tp[0], tp[1]))
        if tr["ph"] == "back": extra.append((Y_END, ZT))
        held = hold_on
        rk = k if tr["ph"] == "armed" else None

        def hf(i):
            h = [next_mark(s[i], S_HOLD) - s[i]] if held and i not in exempt else []
            if i == rk: h.append(next_mark(s[i], S_OE) - s[i])
            return h
        new_s = motion(s, v, pstart, pbase, f, hf, off, extra)
        for i in range(N):
            if i in off or new_s[i] <= s[i]: continue
            if crossed(s[i], new_s[i], S_OE) and tr["kind"] == "refill" and tr["ph"] in ("out", "dwell", "wait"):
                tr["n_oe"] += 1
                if tr["n_oe"] == 2: tr["t_d"] = f
        for i in range(N):
            if i in exempt and (new_s[i] // L) > (s[i] // L):
                exempt.discard(i)
        s = new_s
        if tr["ph"] == "armed" and abs(next_mark(s[k] - 0.5, S_OE) - s[k]) < 0.5 and v[k] < 0.5 \
                and pu == 0.0 and not pmv:
            tr.update(ph="out", t0=f + 1, n_oe=0)
            events.append((tr["kind"] + " hooked", f + 1))
    raise RuntimeError("no loop end")


def box_hits(P, sc):
    n = 0
    for a in range(N):
        for b in range(a + 1, N):
            if overlap(P[a], P[b], m=0): n += 1
    objs = [(-300, 300, sc["a"] - 60, sc["a"] + 300), (sc["by"] - 300, sc["by"] + 300, sc["bb"] - 60, sc["bb"]),
            (Y_S - 300, Y_S + 300, 0, sc["c"] + 60), (Y_ST - 190, Y_ST + 190, 1640, 1900), (Y_S - 300, Y_S + 300, 0, 720)]
    for p in P:
        for y0, y1, z0, z1 in objs:
            if p[0] + BOX[0] < y1 and y0 < p[0] + BOX[1] and p[1] - R < z1 - 0.5 and z0 < p[1] + BOX[3]: n += 1
    return n


def pose_for(y, z):
    hy, hz = y + HAND_DY, z + HAND_DZ
    th = math.acos(max(-1.0, min(1.0, (SHOULDER_Z - hz) / ARM_L)))
    return hy + ARM_L * math.sin(th), math.degrees(th)


def operator(H):
    out = []
    grip = pose_for(Y_SV, Z_SVC)
    for h in H:
        ph, t, k = h["sph"], h["st"], h["sk"]
        if ph in ("lift", "pull", "hold", "push", "set"):
            out.append(pose_for(h["d"][k][0], h["d"][k][1]))
        elif ph == "down" and t > DOWN_FR - REACH_FR:
            u = ease((t - (DOWN_FR - REACH_FR)) / REACH_FR)
            out.append((YP_IDLE + (grip[0] - YP_IDLE) * u, grip[1] * u))
        elif ph == "up" and t < REACH_FR:
            u = 1 - ease(t / REACH_FR)
            out.append((YP_IDLE + (grip[0] - YP_IDLE) * u, grip[1] * u))
        else:
            out.append((YP_IDLE, 0.0))
    return out


