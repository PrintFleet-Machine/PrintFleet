"""Conveyor tower v6 animation: continuous print flow with N drones.

Run: python gen_tower6_anim.py <dir> N [frames]
  -> anim6_inserts_N.json  N drones + the floor shelf
     anim6_study_N.json    grounding, planar joints to the world, keyframes, motion study "V6 Flow N"

Flow (side view, -Y = front = left):
  UP column (Y 450, one carriage per drone) -> pass height -> print moving -Y over the bay ->
  front lift (Y -440) up to the top track -> run back over the bay (parking above the bay only,
  never over the walkway) -> DOWN column (Y 750) queue -> bottom transfer back into UP.
A frame-by-frame scheduler moves each drone as far as the free slots ahead allow; a slot is freed
once the drone leaving it no longer overlaps it, the front lift slot once its carriage is back down.
"""
import json, math, sys

d = sys.argv[1].rstrip("/")
N = int(sys.argv[2])
FRAMES = int(sys.argv[3]) if len(sys.argv) > 3 else 330
R = 300.0 / math.pi
ZT, PZ = 2160.0, 1300.0 + R
LV = [100.0 + R + 300.0 * k for k in range(6)]          # LV[4] = PZ
Y_FRONT, Y_UP, Y_DOWN = -440.0, 450.0, 750.0
DRONE, SHELF = "Passive Drone v6", "Shelf v6"
PRINT_FR, LIFT_FR = 48, 20
BOX = (-125.0, 125.0, -96.0, 165.0)                     # drone Y-Z envelope about the drum axis
MARGIN = 10.0

# ---- slots in loop order (FL = front lift bottom, the print target, handled by timing) ----
slots = [("U0", Y_UP, LV[0]), ("U1", Y_UP, LV[1]), ("U2", Y_UP, LV[2]), ("U3", Y_UP, LV[3]), ("U4", Y_UP, LV[4]),
         ("FL", Y_FRONT, PZ), ("FT", Y_FRONT, ZT), ("O1", -150.0, ZT), ("O2", 150.0, ZT), ("O3", 450.0, ZT),
         ("DT", Y_DOWN, ZT), ("D5", Y_DOWN, LV[5]), ("D4", Y_DOWN, LV[4]), ("D3", Y_DOWN, LV[3]),
         ("D2", Y_DOWN, LV[2]), ("D1", Y_DOWN, LV[1]), ("D0", Y_DOWN, LV[0])]
NS = len(slots)
IDX = {s[0]: i for i, s in enumerate(slots)}
GROUP = {}
for nm, *_ in slots:
    GROUP[nm] = ("up" if nm[0] == "U" else "top" if nm in ("FT", "O1", "O2", "O3", "DT")
                 else "down" if nm[0] == "D" else nm)
# a run continues while the next slot is in the same straight group as the current move
def same_run(a, b):
    ga, gb = GROUP[slots[a][0]], GROUP[slots[b][0]]
    if slots[a][0] == "DT": ga = "down"          # DT is the top of the down run too
    return ga == gb or (slots[a][0] == "DT" and gb == "down")


def ease(u): return u * u * (3 - 2 * u)


def overlap(p, q, m=MARGIN):
    return (p[0] + BOX[0] - m < q[0] + BOX[1] and q[0] + BOX[0] - m < p[0] + BOX[1] and
            p[1] + BOX[2] - m < q[1] + BOX[3] and q[1] + BOX[2] - m < p[1] + BOX[3])


class Drone:
    def __init__(self, k, s):
        self.k, self.s, self.mv, self.hist = k, s, None, []
    def pos(self, f):
        if not self.mv: return slots[self.s][1], slots[self.s][2], False
        f0, dur, pts, lin, pr = self.mv[:5]
        u = min(1.0, max(0.0, (f - f0) / dur))
        u = u if lin else ease(u)
        # pts is a polyline; parametrise by length
        segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        tot, t = sum(segs), u * sum(segs)
        for i, L in enumerate(segs):
            if t <= L or i == len(segs) - 1:
                v = 0 if L == 0 else min(1.0, t / L)
                return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * v,
                        pts[i][1] + (pts[i + 1][1] - pts[i][1]) * v, pr)
            t -= L


# ---- initial placement: compact queue behind the print position ----
order = [IDX[n] for n in ("U4", "U3", "U2", "U1", "U0", "D0", "D1", "D2", "D3", "D4", "D5", "DT", "O3", "O2", "O1", "FT")]
assert N <= len(order)
drones = [Drone(k + 1, order[k]) for k in range(N)]
owner = {}                                   # slot index -> drone k (occupied or reserved)
for dr in drones: owner[dr.s] = dr.k
fl_ok_arrival = -999                         # earliest frame a printer may arrive at FL
last_print_start = -999
prints = []
targets = {}                                 # drone k -> list of reserved slot indices still held
fl_pending = set()


def dur_for(dist): return max(8, round(5 + dist / 45.0))


for f in range(FRAMES + 1):
    # 1. arrivals and releases
    for dr in drones:
        if dr.mv and f >= dr.mv[0] + dr.mv[1]:
            dr.s = dr.mv[5] if len(dr.mv) > 5 else dr.s
            dr.mv = None
            if slots[dr.s][0] == "FT" and dr.k in fl_pending:
                fl_pending.discard(dr.k)
        y, z, _ = dr.pos(f)
        for si in list(targets.get(dr.k, [])):
            if si == dr.s and not dr.mv: continue
            if dr.mv and si == dr.mv[5]: continue
            if not overlap((y, z), slots[si][1:]):
                targets[dr.k].remove(si)
                if owner.get(si) == dr.k: del owner[si]
    # 2. new moves, head of the line first
    for dr in sorted(drones, key=lambda q: -((q.s - IDX["U4"]) % NS)):
        if dr.mv: continue
        i = dr.s
        nm = slots[i][0]
        if nm == "U4":
            # look-ahead: every drone printing / at the front lift needs a slot from FT onward
            post = {q.k for q in drones if q is not dr and (
                (q.mv and q.mv[4]) or slots[q.s][0] == "FL" or (q.mv and q.mv[5] == IDX["FT"])
                or (not q.mv and slots[q.s][0] == "FT"))}
            space, j = 0, IDX["FT"]
            while slots[j][0] != "U4" and (j not in owner or owner[j] in post):
                space += 1; j = (j + 1) % NS
            if (space >= len(post) + 1 and f + PRINT_FR >= fl_ok_arrival
                    and f - last_print_start >= 12 and f >= 2):
                a = f + PRINT_FR
                fl_ok_arrival = a + 2 * LIFT_FR          # lift up, carriage back down
                last_print_start = f
                fl = IDX["FL"]
                dr.mv = (f, PRINT_FR, [slots[i][1:], slots[fl][1:]], True, True, fl)
                targets.setdefault(dr.k, []).append(i)
                prints.append((dr.k, f))
            continue
        if nm == "FL":
            nxt = IDX["FT"]
            if nxt in owner: continue
            owner[nxt] = dr.k
            targets.setdefault(dr.k, []).append(nxt)
            dr.mv = (f, LIFT_FR, [slots[i][1:], slots[nxt][1:]], False, False, nxt)
            fl_pending.add(dr.k)
            continue
        # straight run through free slots
        run, j = [], i
        while True:
            n = (j + 1) % NS
            if slots[n][0] in ("FL",): break
            if n in owner:
                # tandem: follow a drone already leaving n in the same direction (columns move as a block)
                L = next(q for q in drones if q.k == owner[n])
                if (not run and slots[n][0] != "DT" and L.mv and L.s == n and not L.mv[4] and f > L.mv[0]
                        and same_run(i, n) and same_run(n, L.mv[5])):
                    run.append(n)
                break
            if run and not same_run(j, n): break
            if not run and slots[i][0] == "D0" and slots[n][0] != "U0": break
            run.append(n); j = n
            if slots[j][0] in ("U4", "DT", "U0", "FT"): break   # stop at the head of a run
        if not run: continue
        pts = [slots[i][1:]] + [slots[r][1:] for r in run]
        dist = sum(math.dist(pts[q], pts[q + 1]) for q in range(len(pts) - 1))
        for r in run: owner[r] = dr.k
        targets.setdefault(dr.k, []).extend(run)
        targets[dr.k].append(i)
        dr.mv = (f, dur_for(dist), [pts[0], pts[-1]], False, False, run[-1])
    for dr in drones:
        dr.hist.append(dr.pos(f))

# ---- checks ----
clash = []
for f in range(FRAMES + 1):
    P = [dr.hist[f] for dr in drones]
    for a in range(N):
        for b in range(a + 1, N):
            if overlap(P[a][:2], P[b][:2], m=0):
                clash.append((f, a + 1, b + 1))
print(f"N={N} frames={FRAMES} prints={len(prints)} starts={[p[1] for p in prints]}")
print("clashes", len(clash), clash[:10])

# ---- inserts ----
ins = []
for k, dr in enumerate(drones):
    y, z, _ = dr.hist[0]
    p = {"path": f"{d}/{DRONE}.sc", "translate": [0, round(y, 3), round(z, 3)], "structure": True, "flexible": True}
    if k: p["reuse"] = True
    ins.append({"command": "component.insert_design", "params": p})
ins.append({"command": "component.insert_design",
            "params": {"path": f"{d}/{SHELF}.sc", "translate": [0, 0, -50.0], "structure": True}})
json.dump({"commands": ins}, open(f"{d}/anim6_inserts_{N}.json", "w"), indent=1)

# ---- study ----
def jn(k, j): return j if k == 1 else f"{DRONE}:{k}: {j}"


st = [{"command": "occurrence.ground", "params": {"occurrence": f"{DRONE}:{k}", "grounded": False}} for k in range(1, N + 1)]
st.append({"command": "occurrence.ground", "params": {"occurrence": f"{SHELF}:1", "grounded": True}})
keys = []
for dr in drones:
    y0, z0, _ = dr.hist[0]
    fr = {"origin": [300, y0, z0], "z": [1, 0, 0], "x": [0, 1, 0]}
    st.append({"command": "joint.create", "params": {"type": "planar", "name": f"Travel {dr.k}", "flip": True,
               "limits": [[-6000, 6000], [-3000, 3000], [0, 0]], "quiet": True,
               "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": f"{DRONE}:{dr.k}", "frame": fr}}})
    keys += [{"joint": f"Travel {dr.k}", "index": 0, "points": [[f, round(h[0] - y0, 2)] for f, h in enumerate(dr.hist)]},
             {"joint": f"Travel {dr.k}", "index": 1, "points": [[f, round(h[1] - z0, 2)] for f, h in enumerate(dr.hist)]}]
    ang, prev_y, dr_pts, hx = 0.0, y0, [], []
    for f, (y, z, pr) in enumerate(dr.hist):
        if pr: ang += (prev_y - y) / R * 180.0 / math.pi
        prev_y = y
        dr_pts.append([f, round(ang, 2)])
        hx.append([f, round(-260.0 * math.cos(2 * math.pi * f / 8.0), 2) if pr else 0.0])
    keys += [{"joint": jn(dr.k, "Drum Spin"), "points": dr_pts},
             {"joint": jn(dr.k, "Build Head X"), "points": hx},
             {"joint": jn(dr.k, "Support Head X"), "points": [[f, -v] for f, v in hx]}]
st.append({"command": "motion.study", "params": {"name": f"V6 Flow {N}", "steps": FRAMES, "keys": keys}})
json.dump({"commands": st}, open(f"{d}/anim6_study_{N}.json", "w"), indent=1)
