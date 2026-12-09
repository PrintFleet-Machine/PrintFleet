"""Fluid conveyor loop: 4 passive drones, every belt runs at a constant speed, nothing stops.

Run: python gen_conveyor_anim.py <out_dir> <tower.json> <passive.sc> <fixit.sc>
  -> anim_scene.json (tower without the static shuttles/hooks/pass cameras),
     anim_drones.json, anim_study.json

Path of a drone's drum axis in the Y-Z plane (one closed loop, rounded 150 mm corners):
  pass (Z=659) from Y=850 to Y=150 - the drum is on the layer only here, at print speed
  front corner -> up column (Y=0) -> top lane (Z=2040) -> back column (Y=1000) -> back corner
The pass belt runs slower than the other three; the change of speed happens on the corners,
where the drone is handed from one belt to the next while both are moving.
Timing: the next drum touches down at Y=850 the moment the one ahead lifts off at Y=150,
so the layer is never idle and only one drum is ever on it.
The study is one full lap (every drone ends where it started), so the GIF loops seamlessly.
"""
import json, math, sys

out, tower_json, PASSIVE, FIXIT_SC = sys.argv[1:5]
COMP = "Passive Drone v1"
N = 4                    # drones on the loop
FRAMES = 112             # frames per lap (28 per layer)
R_DRUM = 500 / math.pi
PZ, TZ = 659.0, 2040.0   # pass and top-lane drum-axis heights
YF, YB = 0.0, 1000.0     # up (front) and down (back) columns
C1, C2 = 850.0, 150.0    # contact starts / ends
RC = 150.0               # corner radius
FIXIT = (1800.0, 1250.0)
SPARE = (1800.0, 700.0)

# ---------- scene: the tower minus the parts that would move with the drones ----------
drop = ("Shuttle", "Up Hook", "Down Hook", "Camera", "Scan")
cmds = json.load(open(tower_json))["commands"]
keep = [c for c in cmds if not any(k in c["params"].get("name", "") for k in drop)]
json.dump({"commands": keep}, open(f"{out}/anim_scene.json", "w"), indent=1)

# ---------- loop path: list of segments (kind, data, length) starting at contact start ----------
def line(a, b): return ("L", (a, b), math.dist(a, b))
def arc(c, a0, a1): return ("A", (c, a0, a1), RC * abs(a1 - a0))
H = math.pi / 2
segs = [
    line((C1, PZ), (C2, PZ)),                                  # 0 contact
    arc((YF + RC, PZ + RC), -H, -math.pi),                     # 1 front-bottom corner (lift off)
    line((YF, PZ + RC), (YF, TZ - RC)),                        # 2 up column
    arc((YF + RC, TZ - RC), math.pi, H),                       # 3 front-top corner
    line((YF + RC, TZ), (YB - RC, TZ)),                        # 4 top lane, going back
    arc((YB - RC, TZ - RC), H, 0),                             # 5 back-top corner
    line((YB, TZ - RC), (YB, PZ + RC)),                        # 6 back column, going down
    arc((YB - RC, PZ + RC), 0, -H),                            # 7 back-bottom corner (touch down)
]
# the bottom arcs: front one goes from (150,659) to (0,809); back one from (1000,809) to (850,659)
segs[1] = arc((YF + RC, PZ + RC), -H, -math.pi)
segs[7] = arc((YB - RC, PZ + RC), 0, -H)
total = sum(s[2] for s in segs)
starts = [sum(s[2] for s in segs[:i]) for i in range(len(segs))]

def point(s):
    s %= total
    for (kind, d, ln), s0 in zip(segs, starts):
        if s <= s0 + ln + 1e-9:
            u = (s - s0) / ln
            if kind == "L":
                (a, b) = d
                return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            c, a0, a1 = d
            th = a0 + (a1 - a0) * u
            return (c[0] + RC * math.cos(th), c[1] + RC * math.sin(th))
    raise ValueError(s)

# speed along the path: v_p on the contact line, v_f on columns/top, smooth ramps over the corners
L_C = segs[0][2]
def speed(s, vf):
    s %= total
    if s <= L_C: return 1.0
    ramps = [(starts[1], starts[2], 1.0, vf), (starts[7], total, vf, 1.0)]
    for a, b, v0, v1 in ramps:
        if a <= s <= b:
            u = (s - a) / (b - a); u = u * u * (3 - 2 * u)
            return v0 + (v1 - v0) * u
    return vf

def lap_time(vf, n=20000):
    ds = total / n
    return sum(ds / speed((i + 0.5) * ds, vf) for i in range(n))

# the lap must take N contact times: the next drum lands exactly as the last one lifts off
lo, hi = 1.0, 10.0
for _ in range(60):
    mid = (lo + hi) / 2
    (lo, hi) = (mid, hi) if lap_time(mid) > N * L_C else (lo, mid)
VF = (lo + hi) / 2

# table s(t), t in lap fractions
n = 40000; ds = total / n; ts = [0.0]
for i in range(n): ts.append(ts[-1] + ds / speed((i + 0.5) * ds, VF))
T = ts[-1]
def s_at(frac):
    tt = (frac % 1.0) * T
    lo_i, hi_i = 0, n
    while hi_i - lo_i > 1:
        m = (lo_i + hi_i) // 2
        (lo_i, hi_i) = (m, hi_i) if ts[m] <= tt else (lo_i, m)
    u = (tt - ts[lo_i]) / (ts[hi_i] - ts[lo_i])
    return (lo_i + u) * ds

t_contact = ts[round(L_C / ds)] / T           # = 1/N by construction
CONTACT_DEG = L_C / R_DRUM * 180 / math.pi     # drum rolls this far on the layer (252 deg)

def drum_angle(frac):
    """Rolls at surface speed on the layer, keeps turning slowly while it prints; 360 deg per lap."""
    f = frac % 1.0
    if f <= t_contact: return CONTACT_DEG * f / t_contact
    return CONTACT_DEG + (360 - CONTACT_DEG) * (f - t_contact) / (1 - t_contact)

SWEEPS = 6
def head_x(frac):
    f = frac % 1.0
    if f <= t_contact: return -450.0
    u = (f - t_contact) / (1 - t_contact)
    return -450.0 + 900.0 * (1 - math.cos(2 * math.pi * SWEEPS * u)) / 2

# drone k starts k contact-times behind drone 1 (drone 1 is at contact start)
phase = [-k / N for k in range(N)]
start_pts = [point(s_at(p)) for p in phase]

# ---------- drones ----------
d = []
for i, (y, z) in enumerate(start_pts + [SPARE]):
    p = {"path": PASSIVE, "translate": [0, round(y, 3), round(z, 3)], "structure": True, "flexible": True}
    if i: p["reuse"] = True
    d.append({"command": "component.insert_design", "params": p})
d.append({"command": "component.insert_design",
          "params": {"path": FIXIT_SC, "translate": [0, FIXIT[0], FIXIT[1]], "structure": True, "flexible": True}})
json.dump({"commands": d}, open(f"{out}/anim_drones.json", "w"), indent=1)

# ---------- study ----------
def occ(k): return f"{COMP}:{k}"
def jn(k, j): return j if k == 1 else f"{COMP}:{k}: {j}"
st = [{"command": "occurrence.ground", "params": {"occurrence": occ(1), "grounded": False}},
      {"command": "occurrence.ground", "params": {"occurrence": occ(N + 1), "grounded": True}},
      {"command": "occurrence.ground", "params": {"occurrence": "Fixit Drone v1:1", "grounded": True}}]
for k in range(1, N + 1):
    y, z = start_pts[k - 1]
    fr = {"origin": [500, y, z], "z": [1, 0, 0], "x": [0, 1, 0]}
    st.append({"command": "joint.create", "params": {"type": "planar", "name": f"Loop Travel {k}", "flip": True,
               "limits": [[-5000, 5000], [-3000, 3000], [0, 0]], "quiet": True,
               "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": occ(k), "frame": fr}}})
keys = []
steps = FRAMES - 1                 # frame FRAMES would equal frame 0, so the GIF loops without a repeat
for k in range(1, N + 1):
    y0, z0 = start_pts[k - 1]
    dy, dz, dr, hx = [], [], [], []
    a0 = drum_angle(phase[k - 1])
    for f in range(FRAMES):
        fr_ = phase[k - 1] + f / FRAMES
        y, z = point(s_at(fr_))
        dy.append([f, round(y - y0, 3)]); dz.append([f, round(z - z0, 3)])
        # unwrap the drum angle so it keeps turning forward
        a = drum_angle(fr_) - a0 + 360 * math.floor(fr_ - phase[k - 1])
        if f and a < dr[-1][1] - 1: a += 360 * math.ceil((dr[-1][1] - a) / 360)
        dr.append([f, round(a, 3)]); hx.append([f, round(head_x(fr_), 3)])
    keys += [{"joint": f"Loop Travel {k}", "index": 0, "points": dy},
             {"joint": f"Loop Travel {k}", "index": 1, "points": dz},
             {"joint": jn(k, "Drum Spin"), "points": dr},
             {"joint": jn(k, "Build Head X"), "points": hx},
             {"joint": jn(k, "Support Head X"), "points": hx}]
st.append({"command": "motion.study", "params": {"name": "Fluid Conveyor Loop", "steps": steps, "keys": keys}})
json.dump({"commands": st}, open(f"{out}/anim_study.json", "w"), indent=1)

print(f"loop {total:.0f} mm, fast/slow speed ratio {VF:.2f}, contact fraction {t_contact:.3f}")
print("start points", [(round(y), round(z)) for y, z in start_pts])
print("scene", len(keep), "of", len(cmds), "drones", len(d), "keys", len(keys))
