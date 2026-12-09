"""v18 flow (2026-12-08): nose-to-tail on the core loop. Every drone runs ONE speed profile, TAU frames behind the
drone ahead (no queueing, no switch, no shelf transfer in the core build) -> the print run never slows (by construction)
and every pair is checked by math (1/2" box; overhead-over-print-run pair 5 mm between real bodies).
Run: python gen_flow_v18.py <out> N=13 M=9   -> drones_v18.json, drones_insert.json, drones_grips.json,
     flow_setup.json, flow_study.json, flow_meta.json"""
import json, math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from flow_core_v18 import *

OUT = (sys.argv[1] if len(sys.argv) > 1 and "=" not in sys.argv[1] else HERE).rstrip("/\\")
P = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:] if "=" in a)}
P.setdefault("N", 13)
m = make(P)
N, TAU, LAP, pos, sof = m["N"], m["TAU"], m["LAP"], m["pos"], m["sof"]
M = int(P.get("M", 9)); T = M * TAU                  # GIF = M slots; frame T matches frame 0 (one slot per TAU)
w, wh = m["check"](q=8)
print(f"N {N}, TAU {TAU}, lap {LAP:.0f} f, print {m['V_P']:.2f} mm/f, columns {m['VS']:.2f} ({m['VS'] * TAU / IN:.1f}\" apart), "
      f"top {m['vmax']:.1f}; worst clearance beyond the box {w:.2f} mm at {wh}")
assert w > 0
# print run speed is exactly V_P for every drone at every frame (profile), check anyway
for k in range(N):
    for f in range(T):
        x0, x1 = pos(k, f) % LEN, pos(k, f + 1) % LEN
        if x0 >= S_RACK0 and x1 >= S_RACK0: assert abs((x1 - x0) - m["V_P"]) < 1e-6
hist = [[(*lat(pos(k, f))[:2], lgrip(pos(k, f)), pos(k, f) % LEN) for f in range(T + 1)] for k in range(N)]
cl = max(min(math.dist(hist[k][T][:2], hist[j][0][:2]) for j in range(N)) for k in range(N))
print("loop closure", round(cl, 3), "mm"); assert cl < 1

DR = [(f"Drone {k + 1}", round(hist[k][0][0], 2), round(hist[k][0][1], 2), round(math.degrees(hist[k][0][2]) % 360, 2)) for k in range(N)]
json.dump(DR, open(f"{OUT}/drones_v18.json", "w"))
DRONE = f"{OUT}/EMT Drone v16.sc"
json.dump({"commands": [{"command": "component.insert_design", "params": {"path": DRONE, "name": "Drone 1",
           "translate": [0, y, z], "structure": True, "flexible": True, "reuse": True}} for nm, y, z, g in DR]},
          open(f"{OUT}/drones_insert.json", "w"))
OCC = "Drone 1"
def jn(k, j): return j if k == 1 else f"{OCC}:{k}: {j}"
json.dump({"commands": [{"command": "joint.drive", "params": {"joint": jn(k, f"Truck Turn {s}"), "value": float(g), "quiet": True}}
                        for k, (nm, y, z, g) in enumerate(DR, start=1) for s in "LR"]}, open(f"{OUT}/drones_grips.json", "w"))
setup = []
for k in range(1, N + 1):
    setup.append({"command": "occurrence.ground", "params": {"occurrence": f"{OCC}:{k}", "grounded": False}})
    fr = {"origin": [500, DR[k - 1][1], DR[k - 1][2]], "z": [1, 0, 0], "x": [0, 1, 0]}
    setup.append({"command": "joint.create", "params": {
        "type": "planar", "name": f"Travel {k}", "flip": True, "limits": [[-6000, 6000], [-3000, 3000], [0, 0]],
        "quiet": True, "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": f"{OCC}:{k}", "frame": fr}}})
json.dump({"commands": setup}, open(f"{OUT}/flow_setup.json", "w"), indent=1)
def unwrap(seq):
    out, prev = [], None
    for g in seq:
        g = math.degrees(g)
        if prev is not None:
            while g - prev > 180: g -= 360
            while g - prev < -180: g += 360
        out.append(g); prev = g
    return out
SPIN_PER_F = 360 * 6 / 120; HEAD_P = TAU / 1.6
keys = []
for k in range(1, N + 1):
    hh = hist[k - 1]
    keys.append({"joint": f"Travel {k}", "index": 0, "points": [[f, round(hh[f][0] - DR[k - 1][1], 2)] for f in range(T)]})
    keys.append({"joint": f"Travel {k}", "index": 1, "points": [[f, round(hh[f][1] - DR[k - 1][2], 2)] for f in range(T)]})
    gr = unwrap([q[2] for q in hh[:T]]); g0 = DR[k - 1][3]
    while gr[0] - g0 > 180: gr = [q - 360 for q in gr]
    while gr[0] - g0 < -180: gr = [q + 360 for q in gr]
    for s in "LR": keys.append({"joint": jn(k, f"Truck Turn {s}"), "points": [[f, round(gr[f], 2)] for f in range(T)]})
    keys.append({"joint": jn(k, "Drum Spin"), "points": [[0, 0.0], [T - 1, round(SPIN_PER_F * (T - 1), 2)]]})
    for h in range(1, 9):       # heads print onto the drum while travelling; still on the print run (only the drum rolls)
        keys.append({"joint": jn(k, f"Head {h} X"), "points": [[f, 0.0 if hh[f][3] >= S_RACK0 - 40 else
                     round(180 * math.sin(2 * math.pi * (f / HEAD_P + k / 7 + h / 8)), 2)] for f in range(T)]})
for t_ in keys:
    p = t_["points"]
    if len(p) > 2:
        t_["points"] = [p[0]] + [p[q] for q in range(1, len(p) - 1) if abs(p[q][1] - (p[q - 1][1] + p[q + 1][1]) / 2) > 0.005] + [p[-1]]
json.dump({"commands": [{"command": "motion.study", "params": {"name": "V18 Nose to Tail", "steps": T - 1, "keys": keys}}]},
          open(f"{OUT}/flow_study.json", "w"))
json.dump({"N": N, "TAU": TAU, "T": T, "LAP": LAP, "V_P": m["V_P"], "VS": m["VS"], "worst": w, "EXT": EXT, "RAMP": RAMP,
           "P_AWAY": P_AWAY}, open(f"{OUT}/flow_meta.json", "w"))
print("ok keys", len(keys), "frames", T, "drones", N)
