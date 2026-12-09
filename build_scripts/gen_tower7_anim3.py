"""Conveyor tower v7 shelf loop: print on shelf A, park A up top, print a few layers on B, put B back, bring A down.

Run: python gen_tower7_anim3.py <dir> [N_ARM=2] [GSTEP=3]
  -> anim7sh_inserts.json, anim7sh_setup.json, anim7sh_studies.json, anim7sh_meta.json

Storage is the user's flat stack (2026-12-02): horizontal shelves lie on top of each other under the
refill station. The bottom shelf rolls straight out to the print floor. To put one back, the stack lift
raises the shelves above it, the shelf rolls in underneath, and the stack is set down on it.

One loop (seamless, all drones packed at the hold mark at frame 0 and at frame T):
  A_print : drones print on A (finished part, print height PZ_A). After N_ARM print starts the hold arms.
  hold    : drones that can still brake stop at the Down-column hold mark; the rest finish their lap.
  swap1   : print track down to PZ_B; shelf lift takes A to the top, latch tongues out, A set on them;
            stack lift raises C+D 20 mm; B rolls out to the floor; stack set down on the floor; lift takes B up.
  B_print : a few layers on B (disk grows; growth exaggerated to 30 mm so it shows).
  hold    : as above.
  swap2   : track up to PZ_A; B lowered and rolled back under the raised stack (layers vanish: "as if nothing
            printed"); stack set on B; lift goes up empty, takes A off the tongues, latch in, A down to the floor.
Refill puller, service carriage and operator are static in this study.
"""
import json, math, sys

d = sys.argv[1].rstrip("/")
N = 8
N_ARM = int(sys.argv[2]) if len(sys.argv) > 2 else 2
GSTEP = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
R = 300.0 / math.pi
ZT, ZB = 2160.0, 1830.0
Z0 = 100.0 + R
PZ_A = 390.0 + R                     # part A is 300 tall on bed 90
PZ_B = Z0 + 60.0                     # pass rail stays above the bottom transfer rail
Y_SERV, Y_FRONT, Y_UP, Y_DOWN, Y_END = -800.0, -440.0, 450.0, 750.0, 1050.0
Y_S = 1230.0                         # storage stack centre
S_HOLD = 3650.0                      # Down column, Z 300
DRONE = "Passive Drone v7"
PRINT_FR = 48
BOX = (-125.0, 125.0, -96.0, 165.0)
MARGIN = 10.0
VMAX, ACC, VCORNER = 50.0, 8.0, 6.0
PASS = Y_UP - Y_FRONT
V_PRINT = PASS / PRINT_FR
A_PRINT = PASS / R * 180 / math.pi
A_LAP = 600.0
DISK = 30.0
SW1, SW2 = 164, 173


def geo(pz):
    pts = [(Y_FRONT, ZT), (Y_END, ZT), (Y_END, ZB), (Y_DOWN, ZB), (Y_DOWN, Z0), (Y_UP, Z0), (Y_UP, pz), (Y_FRONT, pz)]
    seg = [math.dist(pts[i], pts[(i + 1) % 8]) for i in range(8)]
    cum = [sum(seg[:i]) for i in range(9)]
    return pts, seg, cum


GEO = geo(PZ_A)
L = GEO[2][8]
S_XE = GEO[2][5]
CORNERS = [GEO[2][1], GEO[2][2], GEO[2][3], GEO[2][4], GEO[2][5], L]
PZ = PZ_A


def set_pz(pz):
    global GEO, PZ
    if abs(pz - PZ) > 1e-9:
        PZ, GEO = pz, geo(pz)


def s_u4(pz=None): return S_XE + (PZ if pz is None else pz) - Z0


def pos(s):
    pts, seg, cum = GEO
    s %= L
    for i in range(8):
        if s <= cum[i + 1] + 1e-9 and seg[i] > 1e-9:
            u = (s - cum[i]) / seg[i]
            a, b = pts[i], pts[(i + 1) % 8]
            return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
    return pts[0]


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


def lerp(a, b, t, t0, t1):
    if t <= t0: return a
    if t >= t1: return b
    return a + (b - a) * ease((t - t0) / (t1 - t0))


def drum(s, su4):
    lap, r = divmod(s, L)
    if r < 600: g = (A_PRINT - A_LAP) * (1 - r / 600)
    elif r < su4: g = 0.0
    elif r <= su4 + PASS: g = (r - su4) / R * 180 / math.pi
    else: g = A_PRINT
    return lap * A_LAP + g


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


def motion(s, v, pstart, pbase, f, holds_for):
    new_s = list(s)
    su4 = s_u4()
    for i in range(N):
        obst = [pos(s[j]) for j in range(N) if j != i and 0 < (s[j] - s[i]) % L < L / 2]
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
        holds = [next_mark(s[i], su4) - s[i]] + holds_for(i)
        vmax = min(v[i] + ACC, VMAX, math.sqrt(2 * ACC * max(0.0, free)), free)
        for h in holds:
            vmax = min(vmax, math.sqrt(2 * ACC * max(0.0, h)), h)
        for cc in CORNERS:
            dc = next_mark(s[i] + 1e-6, cc) - s[i]
            vmax = min(vmax, math.sqrt(VCORNER ** 2 + 2 * ACC * dc))
        v[i] = max(0.0, vmax)
        new_s[i] = s[i] + v[i]
    return new_s


def packed():
    """all drones queued behind the hold mark, at rest"""
    s = [S_HOLD]
    for _ in range(1, N):
        t = s[-1]
        while any(overlap(pos(t), pos(x)) for x in s[-2:]):
            t -= 1.0
        s.append(t)
    v, ps, pb = [0.0] * N, [None] * N, [0.0] * N
    hold = lambda i: [next_mark(s_[i], S_HOLD) - s_[i]]
    for f in range(400):
        s_ = s
        s = motion(s, v, ps, pb, f, hold)
        if f > 5 and max(v) < 1e-9: break
    return s


def simulate(fmax=4000):
    s = packed()
    v, pstart, pbase = [0.0] * N, [None] * N, [0.0] * N
    phase, t0, prints = "A", 0, 0
    hold_on, exempt = False, set()
    last_start = -10 ** 9
    hist, prints_log, marks = [], [], {"A": 0}
    state0 = None
    for f in range(fmax):
        sc = scene(phase, f - t0)
        set_pz(sc["pz"])
        hist.append({"d": [(*pos(s[i]), s[i], pstart[i]) for i in range(N)], "sc": sc, "ph": phase, "su4": s_u4()})
        canon = tuple(sorted((round(s[i] % L, 1), round(v[i], 1)) for i in range(N)))
        if f == 0: state0 = canon
        # ---- phase logic ----
        if phase in ("holdA", "holdB") and not exempt and all(s[i] % L <= S_HOLD + 0.5 for i in range(N)):
            phase, t0 = ("swap1" if phase == "holdA" else "swap2"), f
            marks[phase] = f
            continue_scene = True
        if phase in ("swap1", "swap2"):
            ln = SW1 if phase == "swap1" else SW2
            if f - t0 >= ln and max(v) < 1e-9:
                nxt = "B" if phase == "swap1" else "A"
                if nxt == "A":
                    if canon != state0:
                        raise RuntimeError("state at release differs from frame 0")
                    return hist, prints_log, marks, f
                phase, t0, prints, hold_on, exempt, last_start = nxt, f, 0, False, set(), -10 ** 9
                marks[nxt] = f
        # ---- print starts ----
        su4 = s_u4()
        if phase in ("A", "B", "holdA", "holdB"):
            for i in range(N):
                if pstart[i] is None and abs(s[i] % L - su4) < 0.5 and v[i] < 0.5 and f >= last_start + PRINT_FR \
                        and not (hold_on and i not in exempt and False):
                    pstart[i] = f
                    s[i] = pbase[i] = s[i] - (s[i] % L) + su4
                    last_start = f
                    prints_log.append((i, f, "A" if phase in ("A", "holdA") else "B"))
                    if phase in ("A", "B"):
                        prints += 1
                        if prints == N_ARM:
                            hold_on = True
                            phase = "hold" + phase
                            marks[phase] = f
                            for j in range(N):
                                r = s[j] % L
                                dist = S_HOLD - r
                                if not (r < S_HOLD and v[j] ** 2 / (2 * ACC) < dist - 0.5):
                                    exempt.add(j)
                    break
        # ---- motion ----
        held = hold_on
        hf = (lambda i: [next_mark(s[i], S_HOLD) - s[i]] if held and i not in exempt else [])
        new_s = motion(s, v, pstart, pbase, f, hf)
        for i in range(N):
            if i in exempt and (new_s[i] // L) > (s[i] // L):
                exempt.discard(i)
        s = new_s
    raise RuntimeError("no loop end")


def box_hits(P, sc):
    """drone boxes vs each other, shelf A (frame + part) and shelf B (frame)"""
    n = 0
    for a in range(N):
        for b in range(a + 1, N):
            if overlap(P[a], P[b], m=0): n += 1
    objs = [(-300, 300, sc["a"] - 60, sc["a"] + 300), (sc["by"] - 300, sc["by"] + 300, sc["bb"] - 60, sc["bb"])]
    for p in P:
        for y0, y1, z0, z1 in objs:
            if p[0] + BOX[0] < y1 and y0 < p[0] + BOX[1] and p[1] - R < z1 - 0.5 and z0 < p[1] + BOX[3]: n += 1
    return n


if __name__ == "__main__":
    H, PL, marks, T = simulate()
    print("marks:", marks, "T =", T)
    pa = [p for p in PL if p[2] == "A"]
    pb = [p for p in PL if p[2] == "B"]
    print("prints A:", len(pa), "B:", len(pb))
    clash = 0
    for f in range(T):
        P = [H[f]["d"][i][:2] for i in range(N)]
        c = box_hits(P, H[f]["sc"])
        if c and clash < 5: print("clash at", f, H[f]["ph"], c)
        clash += c
    print("clashes:", clash)
    if clash: sys.exit(1)
    # disk height per frame
    disk = []
    for f in range(T):
        ph = H[f]["ph"]
        if ph in ("B", "holdB"):
            g = sum(min(1.0, max(0.0, (f - ps) / PRINT_FR)) for _, ps, _ in pb) / len(pb)
            disk.append(DISK * g)
        elif ph == "swap2":
            disk.append(DISK * H[f]["sc"]["keep"])
        else:
            disk.append(0.0)
    G = round(T / GSTEP)
    FR = [round(g * T / G) for g in range(G)]
    print("GIF frames:", G)

    # ---- inserts ----
    H0 = H[0]
    sc0 = H0["sc"]
    ins = []
    for i in range(N):
        y, z = H0["d"][i][:2]
        p = {"path": f"{d}/{DRONE}.sc", "translate": [0, round(y, 3), round(z, 3)], "structure": True, "flexible": True}
        if i: p["reuse"] = True
        ins.append({"command": "component.insert_design", "params": p})
    parts = [("Shelf A v7", [0, 0, sc0["a"] - 130], False),
             ("Shelf B v7", [0, sc0["by"], sc0["bb"] - 130], True),
             ("Shelf Lift v7", [0, 0, sc0["lift"]], False),
             ("Park Latch v7", [0, 0, 0], True),
             ("Storage Stack v7", [0, Y_S, sc0["c"]], False),
             ("Stack Lift v7", [0, Y_S, sc0["c"]], False),
             ("Print Track v7", [0, 0, sc0["pz"]], False),
             ("Refill Puller v7", [0, Y_END + 300, ZT], False),
             ("Service Carriage v7", [0, Y_SERV, ZT], False),
             ("Operator v7", [0, -1600, 0], False)]
    for name, tr, flex in parts:
        p = {"path": f"{d}/{name}.sc", "translate": [round(x, 3) for x in tr], "structure": True}
        if flex: p["flexible"] = True
        ins.append({"command": "component.insert_design", "params": p})
    json.dump({"commands": ins}, open(f"{d}/anim7sh_inserts.json", "w"), indent=1)

    def jn(k, j): return j if k == 1 else f"{DRONE}:{k}: {j}"

    def planar(name, occ, origin):
        fr = {"origin": origin, "z": [1, 0, 0], "x": [0, 1, 0]}
        return {"command": "joint.create", "params": {
            "type": "planar", "name": name, "flip": True, "limits": [[-6000, 6000], [-3000, 3000], [0, 0]],
            "quiet": True, "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": occ, "frame": fr}}}

    setup = [{"command": "occurrence.ground", "params": {"occurrence": f"{DRONE}:{k}", "grounded": False}}
             for k in range(1, N + 1)]
    movers = {"Shelf A v7": [500, 0, sc0["a"]], "Shelf B v7": [500, sc0["by"], sc0["bb"]],
              "Shelf Lift v7": [500, 0, sc0["lift"]], "Storage Stack v7": [500, Y_S, sc0["c"]],
              "Stack Lift v7": [500, Y_S, sc0["c"]], "Print Track v7": [500, 0, sc0["pz"]]}
    for name in movers:
        setup.append({"command": "occurrence.ground", "params": {"occurrence": f"{name}:1", "grounded": False}})
    for name in ("Park Latch v7", "Refill Puller v7", "Service Carriage v7", "Operator v7"):
        setup.append({"command": "occurrence.ground", "params": {"occurrence": f"{name}:1", "grounded": True}})
    for i in range(N):
        y0, z0 = H0["d"][i][:2]
        setup.append(planar(f"Travel {i + 1}", f"{DRONE}:{i + 1}", [500, y0, z0]))
    jname = {"Shelf A v7": "Shelf A Travel", "Shelf B v7": "Shelf B Travel", "Shelf Lift v7": "Shelf Lift Travel",
             "Storage Stack v7": "Stack Travel", "Stack Lift v7": "Stack Lift Travel", "Print Track v7": "Print Track Travel"}
    for name, org in movers.items():
        setup.append(planar(jname[name], f"{name}:1", org))
    json.dump({"commands": setup}, open(f"{d}/anim7sh_setup.json", "w"), indent=1)

    # ---- per-GIF-frame values ----
    a0s = []
    for i in range(N):
        a0 = drum(H0["d"][i][2], H0["su4"])
        a0s.append(a0 - a0 % 120.0)

    def vals_at(f):
        h, sc = H[f], H[f]["sc"]
        out = {}
        for i in range(N):
            y, z, s, ps = h["d"][i]
            k = i + 1
            out[(f"Travel {k}", 0)] = y - H0["d"][i][0]
            out[(f"Travel {k}", 1)] = z - H0["d"][i][1]
            out[(jn(k, "Drum Spin"), None)] = drum(s, h["su4"]) - a0s[i]
            hx = 260.0 * math.sin(2 * math.pi * (f - ps) / 8.0) if ps is not None else 0.0
            out[(jn(k, "Build Head X"), None)] = hx
            out[(jn(k, "Support Head X"), None)] = -hx
        out[("Shelf A Travel", 0)] = 0.0
        out[("Shelf A Travel", 1)] = sc["a"] - sc0["a"]
        out[("Shelf B Travel", 0)] = sc["by"] - sc0["by"]
        out[("Shelf B Travel", 1)] = sc["bb"] - sc0["bb"]
        out[("Shelf Lift Travel", 0)] = 0.0
        out[("Shelf Lift Travel", 1)] = sc["lift"] - sc0["lift"]
        out[("Stack Travel", 0)] = 0.0
        out[("Stack Travel", 1)] = sc["c"] - sc0["c"]
        out[("Stack Lift Travel", 0)] = 0.0
        out[("Stack Lift Travel", 1)] = sc["c"] - sc0["c"]
        out[("Print Track Travel", 0)] = 0.0
        out[("Print Track Travel", 1)] = sc["pz"] - sc0["pz"]
        out[("Latch L", None)] = sc["latch"]
        out[("Latch R", None)] = sc["latch"]
        out[("Part B Rise", None)] = disk[f]
        return out

    V = [vals_at(f) for f in FR]
    CH = 128
    chunks = [(a, min(a + CH, G)) for a in range(0, G, CH)]
    if chunks[-1][1] - chunks[-1][0] < 2:
        a, b = chunks.pop()
        pa_, _ = chunks.pop()
        chunks += [(pa_, pa_ + CH - 2), (pa_ + CH - 2, b)]
    studies = []
    for c, (a, b) in enumerate(chunks):
        keys = []
        for (j, idx) in V[0]:
            pts = [[g - a, round(V[g][(j, idx)], 3)] for g in range(a, b)]
            keep = [pts[0]] + [pts[k] for k in range(1, len(pts) - 1)
                               if abs(pts[k][1] - (pts[k - 1][1] + pts[k + 1][1]) / 2) > 0.005] + [pts[-1]]
            t = {"joint": j, "points": keep}
            if idx is not None: t["index"] = idx
            keys.append(t)
        studies.append({"command": "motion.study", "params": {"name": f"V7 Shelves {c + 1}", "steps": b - a - 1, "keys": keys}})
    json.dump({"commands": studies}, open(f"{d}/anim7sh_studies.json", "w"), indent=1)
    json.dump({"T": T, "G": G, "chunks": chunks, "marks": marks, "prints_A": len(pa), "prints_B": len(pb)},
              open(f"{d}/anim7sh_meta.json", "w"), indent=1)
    print("chunks:", chunks)
