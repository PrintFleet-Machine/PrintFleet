"""Conveyor tower v7 animation, refill + service in one seamless loop.

Run: python gen_tower7_anim2.py <dir> [N=8] [T=auto]
  -> anim7s_inserts_N.json, anim7s_study_N.json (motion study "V7 Refill Service N")

Sequence (drones in arrival order A, B, C, ... at the lift-loop top FT):
  A goes on to the right end (OE) and is hooked off to the refill station; it stays out while B, D pass
  B passes normally
  C stops at FT, the service spur takes it left to the service column, the carriage lowers it to the operator,
    who lifts it off, pulls it out and down and holds it
  D passes; A comes back after D, centred in time between D and E at OE
  E passes; the operator puts C back, the carriage takes it up, the spur returns it to FT centred between F and G
  everything settles and the state at W+T equals the state at W (seamless loop).
"""
import json, math, sys

d = sys.argv[1].rstrip("/")
N = int(sys.argv[2]) if len(sys.argv) > 2 else 8
T_ARG = int(sys.argv[3]) if len(sys.argv) > 3 else 0
W = 3 * 384
TRIG = 6
R = 300.0 / math.pi
ZT, ZB = 2160.0, 1830.0
PZ, Z0 = 1300.0 + R, 100.0 + R
Y_SERV, Y_FRONT, Y_UP, Y_DOWN, Y_END, Y_ST = -800.0, -440.0, 450.0, 750.0, 1050.0, 1350.0
SPUR = Y_ST - Y_END
SSPUR = Y_SERV - Y_FRONT                        # -360
Z_SVC = 967.0
Y_OUT, Z_OUT = -1130.0, 842.0                   # where the operator holds the drone
DRONE, SHELF, PULLER = "Passive Drone v7", "Shelf v7", "Refill Puller v7"
CARR, OPER = "Service Carriage v7", "Operator v7"
PRINT_FR = 48
BOX = (-125.0, 125.0, -96.0, 165.0)
MARGIN = 10.0
VMAX, ACC, VCORNER = 50.0, 8.0, 6.0
MOVE_FR = 18
# service timing (frames)
SP_FR, DOWN_FR, LIFT_FR, PULL_FR = 12, 22, 6, 16
RB_OFF = int(sys.argv[4]) if len(sys.argv) > 4 else 6      # refill back starts this long after D crosses OE
PB_OFF = int(sys.argv[5]) if len(sys.argv) > 5 else 16     # operator pushes back this long after E crosses FT
TR_OFF = int(sys.argv[6]) if len(sys.argv) > 6 else 12     # spur-in starts this long after F crosses FT
SHOULDER_Z, ARM_L, HAND_DY, HAND_DZ = 1450.0, 650.0, -175.0, 140.0
YP_IDLE, REACH_FR = -1600.0, 18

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


def crossed(a, b, mark):
    m = next_mark(a + 1e-6, mark)
    return a < m <= b + 1e-9


def svc_pose(ph, t):
    """service drone offset from FT (dy, z) and carriage z for phase ph at t frames into it"""
    if ph == "spur_out": return SSPUR * ease(min(1, t / SP_FR)), ZT, ZT
    if ph == "down":
        z = ZT + (Z_SVC - ZT) * ease(min(1, t / DOWN_FR)); return SSPUR, z, z
    if ph == "lift": return SSPUR, Z_SVC + 40 * ease(min(1, t / LIFT_FR)), Z_SVC
    if ph == "pull":
        u = ease(min(1, t / PULL_FR))
        return SSPUR + (Y_OUT - Y_SERV) * u, Z_SVC + 40 + (Z_OUT - Z_SVC - 40) * u, Z_SVC
    if ph == "hold": return Y_OUT - Y_FRONT, Z_OUT, Z_SVC
    if ph == "push":
        u = 1 - ease(min(1, t / PULL_FR))
        return SSPUR + (Y_OUT - Y_SERV) * u, Z_SVC + 40 + (Z_OUT - Z_SVC - 40) * u, Z_SVC
    if ph == "set": return SSPUR, Z_SVC + 40 * (1 - ease(min(1, t / LIFT_FR))), Z_SVC
    if ph == "up":
        z = Z_SVC + (ZT - Z_SVC) * ease(min(1, t / DOWN_FR)); return SSPUR, z, z
    if ph == "wait_top": return SSPUR, ZT, ZT
    if ph == "spur_in": return SSPUR * (1 - ease(min(1, t / SP_FR))), ZT, ZT
    return 0.0, ZT, ZT


SVC_NEXT = {"spur_out": ("down", SP_FR), "down": ("lift", DOWN_FR), "lift": ("pull", LIFT_FR),
            "pull": ("hold", PULL_FR), "push": ("set", PULL_FR), "set": ("up", LIFT_FR),
            "up": ("wait_top", DOWN_FR), "spur_in": (None, SP_FR)}
OFF_SVC = ("spur_out", "down", "lift", "pull", "hold", "push", "set", "up", "wait_top", "spur_in")
OFF_RF = ("out", "dwell", "wait", "back")


def simulate(frames, trig_at=None):
    s, v = initial(), [0.0] * N
    pstart = [None] * N
    pbase = [0.0] * N
    last_start = -10 ** 9
    rf = {"k": None, "ph": None, "t0": 0, "u": 0.0, "pu": SPUR, "pmv": None, "done": False, "n_oe": 0}
    sv = {"k": None, "ph": None, "t0": 0, "done": False, "n_ft": 0, "t_ev": None}
    b_drone = None                                 # B: the drone after A; when it crosses FT, C is armed
    hist, states, events = [], [], []
    for f in range(frames + 1):
        # ---- record ----
        row = []
        for i in range(N):
            y, z = pos(s[i])
            if i == rf["k"] and rf["ph"] in OFF_RF: y += rf["u"]
            if i == sv["k"] and sv["ph"] in OFF_SVC:
                dy, z, _ = svc_pose(sv["ph"], f - sv["t0"])
                y = Y_FRONT + dy
            row.append((y, z, s[i], pstart[i]))
        cz = svc_pose(sv["ph"], f - sv["t0"])[2] if sv["ph"] in OFF_SVC else ZT
        hist.append({"d": row, "pu": rf["pu"], "cz": cz, "sph": sv["ph"], "st": f - sv["t0"], "sk": sv["k"]})
        canon = sorted((round((s[i] - S_U4) % L, 1), round(v[i], 1),
                        -1 if pstart[i] is None else f - pstart[i]) for i in range(N))
        states.append((tuple(canon), min(f - last_start, 999), rf["ph"], round(rf["pu"], 1), sv["ph"]))
        # ---- arm the refill: first drone just past FT after trig_at ----
        if trig_at is not None and f >= trig_at and rf["k"] is None and not rf["done"]:
            for i in range(N):
                if S_FT < (s[i] % L) < S_FT + 400 and pstart[i] is None:
                    rf.update(k=i, ph="armed")
                    # B = the next drone to reach FT
                    b_drone = min((j for j in range(N) if j != i), key=lambda j: next_mark(s[j], S_FT) - s[j])
                    break
        k, c = rf["k"], sv["k"]
        # ---- puller ----
        if rf["pmv"]:
            a, b, f0 = rf["pmv"]
            uu = min(1.0, (f - f0) / MOVE_FR)
            rf["pu"] = a + (b - a) * ease(uu)
            if uu >= 1.0: rf["pmv"] = None
        if rf["ph"] == "armed" and rf["pu"] == SPUR and not rf["pmv"] and next_mark(s[k], S_OE) - s[k] < 1200:
            rf["pmv"] = (SPUR, 0.0, f)
        if rf["done"] and rf["k"] is not None and rf["pu"] == 0.0 and not rf["pmv"] and s[k] - rf["rejoin"] > 300:
            rf["pmv"] = (0.0, SPUR, f)
            rf["k"] = None
        # ---- refill drone on the spur ----
        if rf["ph"] == "out":
            uu = min(1.0, (f - rf["t0"]) / MOVE_FR)
            rf["u"] = rf["pu"] = SPUR * ease(uu)
            if uu >= 1.0: rf.update(ph="dwell", t0=f)
        elif rf["ph"] in ("dwell", "wait"):
            if rf["n_oe"] >= 2 and f >= rf["t_d"] + RB_OFF:
                busy = any(i != k and not (i == c and sv["ph"] in OFF_SVC)
                           and ((S_OE - s[i]) % L < 600 or overlap(pos(s[i]), (Y_END, ZT), m=40)) for i in range(N))
                if not busy: rf.update(ph="back", t0=f)
                else: rf["ph"] = "wait"
        elif rf["ph"] == "back":
            uu = min(1.0, (f - rf["t0"]) / MOVE_FR)
            rf["u"] = rf["pu"] = SPUR * (1 - ease(uu))
            if uu >= 1.0:
                rf.update(ph=None, u=0.0, pu=0.0, done=True, rejoin=s[k])
                events.append(("A back at OE", f))
        # ---- service drone ----
        if sv["ph"] in SVC_NEXT and f - sv["t0"] >= SVC_NEXT[sv["ph"]][1]:
            nx = SVC_NEXT[sv["ph"]][0]
            if sv["ph"] == "spur_in":
                events.append(("C back at FT", f))
                sv.update(ph=None, done=True)
            else:
                sv.update(ph=nx, t0=f)
        if sv["ph"] == "hold" and sv["n_ft"] >= 2 and f >= sv["t_ev"] + PB_OFF:
            sv.update(ph="push", t0=f)
        if sv["ph"] == "wait_top" and sv["n_ft"] >= 3 and f >= sv["t_ev"] + TR_OFF:
            clear = not any(i != c and overlap(pos(s[i]), (Y_FRONT, ZT), m=40) for i in range(N))
            if clear: sv.update(ph="spur_in", t0=f)
        # ---- print starts ----
        for i in range(N):
            if pstart[i] is None and min(s[i] % L, L - s[i] % L) < 0.5 and v[i] < 0.5 and f >= last_start + PRINT_FR and f >= 2:
                if rf["ph"] in OFF_RF and i == k: continue
                if sv["ph"] in OFF_SVC and i == c: continue
                pstart[i] = f
                s[i] = pbase[i] = round(s[i] / L) * L
                last_start = f
                break
        # ---- motion ----
        roff = rf["ph"] in OFF_RF
        soff = sv["ph"] in OFF_SVC
        extra = []
        if roff: extra.append((Y_END + rf["u"], ZT))
        if rf["ph"] == "back": extra.append((Y_END, ZT))
        if sv["ph"] == "spur_in":
            extra += [(Y_FRONT + svc_pose("spur_in", f - sv["t0"])[0], ZT), (Y_FRONT, ZT)]
        new_s = list(s)
        for i in range(N):
            if (roff and i == k) or (soff and i == c):
                v[i] = 0.0
                continue
            obst = [pos(s[j]) for j in range(N) if j != i and not (roff and j == k) and not (soff and j == c)
                    and 0 < (s[j] - s[i]) % L < L / 2] + extra
            if pstart[i] is not None:
                if free_ahead(s[i], obst, V_PRINT + 4) < V_PRINT:
                    raise RuntimeError(f"print blocked: drone {i + 1} frame {f}")
                p = f + 1 - pstart[i]
                new_s[i] = pbase[i] + min(p * V_PRINT, S_FL)
                if p >= PRINT_FR:
                    pstart[i] = None
                    v[i] = 0.0
                else:
                    v[i] = V_PRINT
                continue
            horizon = VMAX * VMAX / (2 * ACC) + VMAX + 10
            free = free_ahead(s[i], obst, horizon)
            holds = [next_mark(s[i], S_U4) - s[i]]
            if rf["ph"] == "armed" and i == k: holds.append(next_mark(s[i], S_OE) - s[i])
            if sv["ph"] == "armed" and i == c: holds.append(next_mark(s[i], S_FT) - s[i])
            vmax = min(v[i] + ACC, VMAX, math.sqrt(2 * ACC * max(0.0, free)), free)
            for h in holds:
                vmax = min(vmax, math.sqrt(2 * ACC * max(0.0, h)), h)
            for cc in CORNERS:
                dc = next_mark(s[i] + 1e-6, cc) - s[i]
                vmax = min(vmax, math.sqrt(VCORNER ** 2 + 2 * ACC * dc))
            v[i] = max(0.0, vmax)
            new_s[i] = s[i] + v[i]
        # crossings (for triggers and the gap report)
        for i in range(N):
            if (roff and i == k) or (soff and i == c) or new_s[i] <= s[i]: continue
            if crossed(s[i], new_s[i], S_FT):
                events.append((f"FT {i}", f))
                if b_drone is not None and i == b_drone and sv["k"] is None and not sv["done"]:
                    c2 = min((j for j in range(N) if j not in (i, k)), key=lambda j: next_mark(new_s[j], S_FT) - new_s[j])
                    sv.update(k=c2, ph="armed")
                    b_drone = None
                elif sv["ph"] in OFF_SVC and i != sv["k"]:
                    sv["n_ft"] += 1
                    sv["t_ev"] = f
            if crossed(s[i], new_s[i], S_OE):
                events.append((f"OE {i}", f))
                if rf["ph"] in ("out", "dwell", "wait") and i != k:
                    rf["n_oe"] += 1
                    if rf["n_oe"] == 2: rf["t_d"] = f
        s = new_s
        k, c = rf["k"], sv["k"]
        if rf["ph"] == "armed" and abs(next_mark(s[k] - 0.5, S_OE) - s[k]) < 0.5 and v[k] < 0.5 \
                and rf["pu"] == 0.0 and not rf["pmv"]:
            rf.update(ph="out", t0=f + 1)
            events.append(("A hooked", f + 1))
        if sv["ph"] == "armed" and abs(next_mark(s[c] - 0.5, S_FT) - s[c]) < 0.5 and v[c] < 0.5:
            sv.update(ph="spur_out", t0=f + 1, n_ft=0)
            events.append(("C to spur", f + 1))
    return hist, states, events


def pose_for(y, z):
    hy, hz = y + HAND_DY, z + HAND_DZ
    th = math.acos(max(-1.0, min(1.0, (SHOULDER_Z - hz) / ARM_L)))
    return hy - ARM_L * math.sin(th), math.degrees(th)


def operator(H):
    """(Yp, shoulder deg) per frame from the service drone's phase"""
    out = []
    grip = pose_for(Y_SERV, Z_SVC)
    for h in H:
        ph, t, k = h["sph"], h["st"], h["sk"]
        if ph in ("lift", "pull", "hold", "push", "set"):
            y, z = h["d"][k][0], h["d"][k][1]
            out.append(pose_for(y, z))
        elif ph == "down" and t > DOWN_FR - REACH_FR:
            u = ease((t - (DOWN_FR - REACH_FR)) / REACH_FR)
            out.append((YP_IDLE + (grip[0] - YP_IDLE) * u, grip[1] * u))
        elif ph == "up" and t < REACH_FR:
            u = 1 - ease(t / REACH_FR)
            out.append((YP_IDLE + (grip[0] - YP_IDLE) * u, grip[1] * u))
        else:
            out.append((YP_IDLE, 0.0))
    return out


if __name__ == "__main__":
    hist0, st0, _ = simulate(W + 2 * PRINT_FR)
    print("steady 48:", st0[W] == st0[W + PRINT_FR])
    span = 560
    hist, st, ev = simulate(W + span, trig_at=W + TRIG)
    Ts = [t for t in range(300, span + 1) if st[W] == st[W + t]]
    print("seamless T candidates:", Ts[:6])
    T = T_ARG or next((t for t in Ts if t >= 384), None)
    if T is None: sys.exit("no seamless T")
    evw = [(n, f - W) for n, f in ev if W <= f <= W + T]
    print("events:", [e for e in evw if not e[0].startswith(("FT", "OE"))])
    ft = [f for n, f in evw if n.startswith("FT")]
    oe = [f for n, f in evw if n.startswith("OE")]
    print("FT crossings:", ft)
    print("OE crossings:", oe)
    for name, lst in (("A back at OE", oe), ("C back at FT", ft)):
        t = next(f for n, f in evw if n == name)
        before = max([x for x in lst if x <= t], default=None)
        after = min([x for x in lst if x > t], default=None)
        print(f"  {name} at {t}: {t - before if before is not None else '-'} after previous, "
              f"{after - t if after is not None else '-'} before next")
    clash = 0
    for f in range(W, W + T + 1):
        P = [hist[f]["d"][i][:2] for i in range(N)]
        for a in range(N):
            for b in range(a + 1, N):
                if overlap(P[a], P[b], m=0): clash += 1
    print(f"N={N} T={T} clashes={clash}")
    if clash: sys.exit(1)

    H = hist[W:W + T + 1]
    OP = operator(H)
    ins = []
    for i in range(N):
        y, z = H[0]["d"][i][:2]
        p = {"path": f"{d}/{DRONE}.sc", "translate": [0, round(y, 3), round(z, 3)], "structure": True, "flexible": True}
        if i: p["reuse"] = True
        ins.append({"command": "component.insert_design", "params": p})
    ins.append({"command": "component.insert_design",
                "params": {"path": f"{d}/{SHELF}.sc", "translate": [0, 0, -50.0], "structure": True}})
    pu0, cz0, op0 = H[0]["pu"], H[0]["cz"], OP[0]
    ins.append({"command": "component.insert_design",
                "params": {"path": f"{d}/{PULLER}.sc", "translate": [0, Y_END + pu0, ZT], "structure": True, "flexible": True}})
    ins.append({"command": "component.insert_design",
                "params": {"path": f"{d}/{CARR}.sc", "translate": [0, Y_SERV, cz0], "structure": True, "flexible": True}})
    ins.append({"command": "component.insert_design",
                "params": {"path": f"{d}/{OPER}.sc", "translate": [0, op0[0], 0], "structure": True, "flexible": True}})
    json.dump({"commands": ins}, open(f"{d}/anim7s_inserts_{N}.json", "w"), indent=1)

    def jn(k, j): return j if k == 1 else f"{DRONE}:{k}: {j}"

    def planar(name, occ, origin):
        fr = {"origin": origin, "z": [1, 0, 0], "x": [0, 1, 0]}
        return {"command": "joint.create", "params": {
            "type": "planar", "name": name, "flip": True, "limits": [[-6000, 6000], [-3000, 3000], [0, 0]],
            "quiet": True, "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": occ, "frame": fr}}}

    st_cmds = [{"command": "occurrence.ground", "params": {"occurrence": f"{DRONE}:{k}", "grounded": False}}
               for k in range(1, N + 1)]
    st_cmds.append({"command": "occurrence.ground", "params": {"occurrence": f"{SHELF}:1", "grounded": True}})
    for occ in (PULLER, CARR, OPER):
        st_cmds.append({"command": "occurrence.ground", "params": {"occurrence": f"{occ}:1", "grounded": False}})
    keys = []
    F = T - 3

    def track(joint, idx, vals):
        # drop points that lie on a straight line between neighbours (keeps the study small)
        pts = [[f, round(x, 2)] for f, x in enumerate(vals)]
        keep = [pts[0]] + [pts[f] for f in range(1, len(pts) - 1)
                           if abs(pts[f][1] - (pts[f - 1][1] + pts[f + 1][1]) / 2) > 0.01] + [pts[-1]]
        t = {"joint": joint, "points": keep}
        if idx is not None: t["index"] = idx
        return t

    for i in range(N):
        k = i + 1
        y0, z0 = H[0]["d"][i][:2]
        st_cmds.append(planar(f"Travel {k}", f"{DRONE}:{k}", [500, y0, z0]))
        keys += [track(f"Travel {k}", 0, [H[f]["d"][i][0] - y0 for f in range(F + 1)]),
                 track(f"Travel {k}", 1, [H[f]["d"][i][1] - z0 for f in range(F + 1)])]
        a0 = drum(H[0]["d"][i][2])
        a0 -= a0 % 120.0
        keys.append(track(jn(k, "Drum Spin"), None, [drum(H[f]["d"][i][2]) - a0 for f in range(F + 1)]))
        hx = []
        for f in range(F + 1):
            ps = H[f]["d"][i][3]
            hx.append(260.0 * math.sin(2 * math.pi * (W + f - ps) / 8.0) if ps is not None else 0.0)
        keys += [track(jn(k, "Build Head X"), None, hx), track(jn(k, "Support Head X"), None, [-x for x in hx])]
    st_cmds.append(planar("Puller Travel", f"{PULLER}:1", [500, Y_END + pu0, ZT]))
    keys += [track("Puller Travel", 0, [H[f]["pu"] - pu0 for f in range(F + 1)]),
             {"joint": "Puller Travel", "index": 1, "points": [[0, 0.0], [F, 0.0]]}]
    st_cmds.append(planar("Carriage Travel", f"{CARR}:1", [500, Y_SERV, cz0]))
    keys += [{"joint": "Carriage Travel", "index": 0, "points": [[0, 0.0], [F, 0.0]]},
             track("Carriage Travel", 1, [H[f]["cz"] - cz0 for f in range(F + 1)])]
    st_cmds.append(planar("Operator Travel", f"{OPER}:1", [500, op0[0], 0]))
    keys += [track("Operator Travel", 0, [OP[f][0] - op0[0] for f in range(F + 1)]),
             {"joint": "Operator Travel", "index": 1, "points": [[0, 0.0], [F, 0.0]]},
             track("Shoulder", None, [OP[f][1] for f in range(F + 1)])]
    st_cmds.append({"command": "motion.study", "params": {"name": f"V7 Refill Service {N}", "steps": F, "keys": keys}})
    json.dump({"commands": st_cmds}, open(f"{d}/anim7s_study_{N}.json", "w"), indent=1)
    print("written", len(keys), "key tracks; T =", T)
