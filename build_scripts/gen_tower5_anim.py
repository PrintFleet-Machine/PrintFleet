"""Conveyor Tower v5 animation: print, clear out, insert a new shelf, print three layers on it.

Run: python gen_tower5_anim.py <dir>      (dir holds tower5.json and the .sc files; outputs go there too)
  -> anim5_scene.json   tower minus the carriages / cameras, pass rail turned into a liftable component
     anim5_inserts.json drones A-F, four shelves, three layer discs
     anim5_study.json   grounding, joints to the world, keyframes, motion study

Story (side view, -Y is left):
  1. A prints the knee layer moving left, rises on the front lift, runs the top track back and
     drops into the down column.  B prints right behind it and follows.
  2. Clear-out for the shelf: C crosses at the bottom into the up column and waits low,
     D steps down to the queue bottom, A and B park high in the down column.
  3. The shelf lift lowers the top stack shelf to pass height, the pass carriage carries it
     forward over the up/down columns into the bay and lowers it onto the clamp blades (Z 725).
  4. The pass rail steps up to the new layer height; C, D, A each print one layer on the new
     shelf (12 mm each, exaggerated discs), the queue cycling as in low mode.
"""
import json, math, sys

d = sys.argv[1]
R = 500.0 / math.pi
PZ = 600.0 + R                     # knee-height pass
ZT, UP, DOWN, FRONT = 2140.0, 1250.0, 1700.0, -300.0
Q = [260.0, 690.0, 1120.0, 1550.0]
STACK_Y, SHELF_TOP_Z, SHELF2_Z = 2500.0, 780.0, 725.0
BED2 = SHELF2_Z - 80.0             # new bed top 645
LAYER = 12.0
pzk = [BED2 + LAYER * k + R for k in (1, 2, 3)]       # 816.2, 828.2, 840.2
EMB = -105.0                       # disc base inside the 30 mm bed (bed local Z -110..-80)
DRONE, SHELF, DISC = "Passive Drone v5", "Shelf v3", "Layer Disc"

# ---------------- scene ----------------
drop = ("Carriage", "V-Block", "Lift Arm", "Camera")
cmds = json.load(open(f"{d}/tower5.json"))["commands"]
keep = [c for c in cmds if not any(k in c["params"].get("name", "") for k in drop)]
rail = [c["params"].get("body_name") for c in keep
        if c["params"].get("name", "").startswith(("Pass Rail L", "Pass Rail R", "Pass Rail Nut"))
        and c["params"].get("operation") == "new"]
keep.append({"command": "component.create", "params": {"name": "Pass Rail Assembly", "parent": "root", "activate": False}})
keep.append({"command": "component.move_bodies", "params": {"bodies": rail, "component": "Pass Rail Assembly"}})
json.dump({"commands": keep}, open(f"{d}/anim5_scene.json", "w"), indent=1)

# ---------------- motion tracks ----------------
FR = 0
tracks = {}


def ease(u): return u * u * (3 - 2 * u)


class Track:
    def __init__(self, name, y, z):
        self.name, self.y0, self.z0, self.segs = name, y, z, []
        self.cur = (0, y, z)
        tracks[name] = self

    def to(self, f0, f1, y, z, lin=False, prints=False):
        _, y0, z0 = self.cur
        assert f0 >= self.cur[0], (self.name, f0, self.cur)
        self.segs.append((f0, f1, y0, z0, y, z, lin, prints))
        self.cur = (f1, y, z)
        return self

    def at(self, f):
        y, z, p = self.y0, self.z0, False
        for f0, f1, y0, z0, y1, z1, lin, pr in self.segs:
            if f < f0: break
            if f >= f1: y, z = y1, z1; continue
            u = (f - f0) / (f1 - f0)
            u = u if lin else ease(u)
            return y0 + (y1 - y0) * u, z0 + (z1 - z0) * u, pr
        return y, z, p

    def end(self): return max([s[1] for s in self.segs] + [0])


def cycle(t, f, pz, print_frames=40):
    """from the up column at pass height: print left, front lift up, top track back to the down column"""
    t.to(f, f + print_frames, FRONT, pz, lin=True, prints=True)
    f += print_frames
    t.to(f, f + 14, FRONT, ZT).to(f + 14, f + 40, DOWN, ZT)
    return f + 40


A = Track("A", 500.0, PZ)
B = Track("B", UP, PZ)
C = Track("C", DOWN, Q[0])
D = Track("D", DOWN, Q[1])
S = Track("S", STACK_Y, SHELF_TOP_Z)
RL = Track("Rail", 0.0, 0.0)          # pass rail lift (Z offset only)

# 1. knee layer: A then B
A.to(0, 24, FRONT, PZ, lin=True, prints=True).to(24, 38, FRONT, ZT).to(38, 64, DOWN, ZT).to(64, 84, DOWN, Q[2])
B.to(10, 60, FRONT, PZ, lin=True, prints=True).to(60, 74, FRONT, ZT).to(74, 100, DOWN, ZT).to(100, 112, DOWN, Q[3])
# 2. clear-out
C.to(14, 28, UP, Q[0])
D.to(30, 42, DOWN, Q[0])
# 3. shelf
S.to(112, 120, STACK_Y, PZ).to(120, 160, 500.0, PZ).to(160, 168, 500.0, SHELF2_Z)
RL.to(168, 176, 0.0, pzk[0] - PZ)
# 4. three layers
C.to(170, 184, UP, pzk[0])
fC = cycle(C, 186, pzk[0])                                    # 266 at the top of the down column
C.to(fC, fC + 16, DOWN, Q[2])                                 # 282
D.to(190, 204, UP, Q[0]).to(204, 218, UP, pzk[1])
RL.to(220, 226, 0.0, pzk[1] - PZ)
fD = cycle(D, 228, pzk[1])                                    # 308
D.to(fD, fD + 14, DOWN, Q[3])                                 # 322
A.to(206, 224, DOWN, Q[0]).to(230, 244, UP, Q[0]).to(246, 260, UP, pzk[2])
B.to(226, 244, DOWN, Q[1]).to(246, 258, DOWN, Q[0])
C.to(282, 296, DOWN, Q[1])
RL.to(262, 268, 0.0, pzk[2] - PZ)
fA = cycle(A, 270, pzk[2])                                    # 350
D.to(324, 336, DOWN, Q[2])
A.to(fA, fA + 14, DOWN, Q[3])
FRAMES = max(t.end() for t in tracks.values()) + 6

# discs: ride with the shelf (embedded in the bed), rise out of it as the drum rolls over them
printer = {1: C, 2: D, 3: A}


def disc_at(k, f):
    sy, sz, _ = S.at(f)
    base = sz + EMB
    t = printer[k]
    # frame when that drone's drum is over the disc centre (Y 470) while printing
    seg = [s for s in t.segs if s[7] and s[4] == FRONT and abs(s[3] - pzk[k - 1]) < 1e-6][0]
    f0, f1, y0 = seg[0], seg[1], seg[2]
    fc = f0 + (y0 - 470.0) / (y0 - FRONT) * (f1 - f0)
    top = BED2 + LAYER * (k - 1)
    u = min(1.0, max(0.0, (f - (fc - 3)) / 5.0))
    return sy - 500.0, base + (top - base) * ease(u) if f >= 168 else base


# ---------------- inserts ----------------
SC = d
starts = {"A": (A.y0, A.z0), "B": (B.y0, B.z0), "C": (C.y0, C.z0), "D": (D.y0, D.z0)}
items = [(DRONE, starts[k]) for k in "ABCD"] + [(DRONE, (-1100.0, ZT)), (DRONE, (-2500.0, 980.0))]
items += [(SHELF, (500.0, 160.0))] + [(SHELF, (STACK_Y, z)) for z in (160.0, 470.0, SHELF_TOP_Z)]
items += [(DISC, (STACK_Y - 500.0, SHELF_TOP_Z + EMB))] * 3
ins, seen = [], set()
for nm, (y, z) in items:
    p = {"path": f"{SC}/{nm}.sc", "translate": [0, round(y, 3), round(z, 3)], "structure": True}
    if nm == DRONE: p["flexible"] = True
    if nm in seen: p["reuse"] = True
    seen.add(nm)
    ins.append({"command": "component.insert_design", "params": p})
json.dump({"commands": ins}, open(f"{d}/anim5_inserts.json", "w"), indent=1)

# ---------------- study ----------------
def jn(k, j): return j if k == 1 else f"{DRONE}:{k}: {j}"


movers = {"A": f"{DRONE}:1", "B": f"{DRONE}:2", "C": f"{DRONE}:3", "D": f"{DRONE}:4", "S": f"{SHELF}:4",
          "L1": f"{DISC}:1", "L2": f"{DISC}:2", "L3": f"{DISC}:3"}
static = [f"{DRONE}:5", f"{DRONE}:6", f"{SHELF}:1", f"{SHELF}:2", f"{SHELF}:3"]
st = [{"command": "occurrence.ground", "params": {"occurrence": o, "grounded": False}} for o in movers.values()]
st += [{"command": "occurrence.ground", "params": {"occurrence": o, "grounded": True}} for o in static]
st.append({"command": "occurrence.ground", "params": {"occurrence": "Pass Rail Assembly", "grounded": False}})


def start_of(key):
    if key in tracks: return tracks[key].y0, tracks[key].z0
    return disc_at(int(key[1]), 0)


for key, occ in movers.items():
    y, z = start_of(key)
    fr = {"origin": [500, y, z], "z": [1, 0, 0], "x": [0, 1, 0]}
    st.append({"command": "joint.create", "params": {"type": "planar", "name": f"Travel {key}", "flip": True,
               "limits": [[-6000, 6000], [-3000, 3000], [0, 0]], "quiet": True,
               "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": occ, "frame": fr}}})
st.append({"command": "joint.create", "params": {"type": "slider", "name": "Pass Rail Lift", "flip": True, "quiet": True,
           "limits": [[-50, 300]],
           "a": {"occurrence": 0, "point": [-95, 500, PZ + 47], "z": [0, 0, 1]},
           "b": {"occurrence": "Pass Rail Assembly", "point": [-95, 500, PZ + 47], "z": [0, 0, 1]}}})

keys = []
for key in movers:
    y0, z0 = start_of(key)
    dy, dz = [], []
    for f in range(FRAMES + 1):
        y, z = (tracks[key].at(f)[:2] if key in tracks else disc_at(int(key[1]), f))
        dy.append([f, round(y - y0, 3)]); dz.append([f, round(z - z0, 3)])
    keys += [{"joint": f"Travel {key}", "index": 0, "points": dy},
             {"joint": f"Travel {key}", "index": 1, "points": dz}]
keys.append({"joint": "Pass Rail Lift", "points": [[f, round(RL.at(f)[1], 3)] for f in range(FRAMES + 1)]})

SWEEP_PERIOD = 10.0                # frames per head stroke pair
for k, key in enumerate("ABCD", start=1):
    t = tracks[key]
    ang, prev_y, dr, hx = 0.0, t.y0, [], []
    for f in range(FRAMES + 1):
        y, z, pr = t.at(f)
        if pr: ang += (prev_y - y) / R * 180.0 / math.pi
        prev_y = y
        dr.append([f, round(ang, 3)])
        hx.append([f, round(-440.0 * math.cos(2 * math.pi * f / SWEEP_PERIOD), 3) if pr else 0.0])
    keys += [{"joint": jn(k, "Drum Spin"), "points": dr},
             {"joint": jn(k, "Build Head X"), "points": hx},
             {"joint": jn(k, "Support Head X"), "points": [[f, -v] for f, v in hx]}]
st.append({"command": "motion.study", "params": {"name": "V5 Shelf Insert", "steps": FRAMES, "keys": keys}})
json.dump({"commands": st}, open(f"{d}/anim5_study.json", "w"), indent=1)

# ---------------- clearance check between drones / shelf (Y-Z boxes) ----------------
EXT = {"drone": (-190, 190, -159, 199), "shelf": (-500, 500, -150, 130)}
bad = []
for f in range(FRAMES + 1):
    boxes = {}
    for key in "ABCDS":
        y, z, _ = tracks[key].at(f)
        e = EXT["shelf" if key == "S" else "drone"]
        boxes[key] = (y + e[0], y + e[1], z + e[2], z + e[3])
    boxes["E"] = (-1100 - 190, -1100 + 190, ZT - 159, ZT + 199)
    ks = list(boxes)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            a, b = boxes[ks[i]], boxes[ks[j]]
            if a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]:
                bad.append((f, ks[i], ks[j]))
print("frames", FRAMES, "scene", len(keep), "of", len(cmds), "rail bodies", len(rail), "keys", len(keys))
print("clashes", len(bad), bad[:12])
for k in (1, 2, 3):
    print("disc", k, [tuple(round(v) for v in disc_at(k, f)) for f in (0, 168, 200, FRAMES)])
