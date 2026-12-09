"""Overlapping drone loop: a new layer every period, 9 drones always moving.

Run: python gen_loop2.py <out_dir>  -> loop2_scene.json, loop2_drones.json, loop2_study.json

Timing (one period P = the time between two layers):
- a pass covers 1 m of travel in 2 periods, so the next drone is already halfway behind
  (drum axes 500 mm apart, 64 mm between drone frames) - two drones on the pass at once
- the drum only rolls where the layer is (here Y 850 -> 150, 700 mm = 252 deg)
- a drone eases forward and up off the front edge (never stops), rises, crosses back over
  the top, and comes down behind, easing forward into the pass start
- it prints its next layer from the moment it leaves the layer until it re-enters
Slots (drum axis Y, Z): k0 entry (1500,1120)  k1 (1000,660)  k2 (500,660)  k3 (0,660)
  k4 exit (-500,1120)  k5 (-500,2040)  k6 (500,2040)  k7 (1500,2040)  k8 (1500,1580)
Every drone moves one slot per period, so one period loops seamlessly.
"""
import json, sys

out = sys.argv[1]
DRONE = "C:\\Users\\USER\\AppData\\Local\\Temp\\solidcraft-mcp-35184-214d9d08\\Print Drone 1m v3.sc"
COMP = "Print Drone 1m v3"
SLOTS = [(1500, 1120), (1000, 660), (500, 660), (0, 660), (-500, 1120),
         (-500, 2040), (500, 2040), (1500, 2040), (1500, 1580)]
SPARE = (2000, 1120)
SERVICE = (-1300, 660)
T = 40  # steps per period

def dump(name, c): json.dump({"commands": c}, open(f"{out}/{name}", "w"), indent=1)
def box_c(c, name, x, y, z, body=None, op="new", targets=None):
    p = dict(name=name, length=x[1] - x[0], width=y[1] - y[0], height=z[1] - z[0],
             center=[(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2], operation=op)
    if body: p["body_name"] = body
    if targets: p["targets"] = targets
    c.append({"command": "solid.box", "params": p})

s = []
box_c(s, "Wall Panel R", (1110, 1128), (-1700, 2300), (0, 2400), body="Wall Panel R")
box_c(s, "Wall Panel L", (-408, -390), (-1700, 2300), (0, 2400), body="Wall Panel L")
box_c(s, "Build Shelf", (-381, 1101), (-50, 1050), (80, 100), body="Build Shelf (1 m x 1 m build square)")
box_c(s, "Support Material Block", (150, 850), (150, 850), (100, 500), body="Support Material (printed around part)")
s.append({"command": "solid.cylinder", "params": dict(name="Part Pocket", diameter=500, height=402, axis="Z",
          base=[500, 500, 99], operation="cut", targets=["Support Material (printed around part)"])})
s.append({"command": "solid.cylinder", "params": dict(name="Printed Part", diameter=500, height=400, axis="Z",
          base=[500, 500, 100], operation="new", body_name="Printed Part")})
box_c(s, "Service Desk", (-381, 1101), (-1550, -1100), (460, 500), body="Service / Refill Desk")
dump("loop2_scene.json", s)

starts = SLOTS + [SPARE, SERVICE]
d = []
for i, (y, z) in enumerate(starts):
    p = {"path": DRONE, "translate": [0, y, z], "structure": True, "flexible": True}
    if i: p["reuse"] = True
    d.append({"command": "component.insert_design", "params": p})
dump("loop2_drones.json", d)

def occ(n): return f"{COMP}:{n}"
def jn(n, j): return j if n == 1 else f"{COMP}:{n}: {j}"
N = len(SLOTS)
st = [{"command": "occurrence.ground", "params": {"occurrence": occ(1), "grounded": False}},
      {"command": "occurrence.ground", "params": {"occurrence": occ(N + 1), "grounded": True}},
      {"command": "occurrence.ground", "params": {"occurrence": occ(N + 2), "grounded": True}}]
for n in range(1, N + 1):
    y, z = starts[n - 1]
    fr = {"origin": [500, y, z], "z": [1, 0, 0], "x": [0, 1, 0]}
    st.append({"command": "joint.create", "params": {"type": "planar", "name": f"Loop Travel {n}", "flip": True,
               "limits": [[-5000, 5000], [-3000, 3000], [0, 0]], "quiet": True,
               "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": occ(n), "frame": fr}}})

H = T // 2
PARK = [[0, -450], [T, -450]]
SWEEP = [[0, -450], [T // 4, 450], [H, -450], [3 * T // 4, 450], [T, -450]]
PRINT_DRUM = [[0, 0], [H, 60], [T, 18]]          # printing turns the drum; net 18 deg per period
STILL = [[0, 0], [T, 0]]
UNI_Y = lambda dy: [[0, 0], [T, dy]]
DOWN_EARLY = [[0, 0], [H, -460], [T, -460]]       # step down early, so the top lane is clear in time
GEAR_DOWN = [[0, 0], [H, 690], [T, 690]]           # 460 mm at 1.5 deg/mm on the 20 mm-pitch pinion
# slot -> (dY, dZ, drum, gear, heads)
TR = {
    0: ([[0, 0], [T, -500]], DOWN_EARLY, STILL, GEAR_DOWN, PARK),                         # ease into the pass
    1: (UNI_Y(-500), STILL, [[0, 0], [12, 0], [T, 126]], STILL, PARK),                  # contact starts at Y=850
    2: (UNI_Y(-500), STILL, [[0, 0], [28, 126], [T, 126]], STILL, PARK),                # contact ends at Y=150
    3: (UNI_Y(-500), [[0, 0], [T, 460]], PRINT_DRUM, [[0, 0], [T, -690]], SWEEP),       # ease off forward and up
    4: (STILL, [[0, 0], [T, 920]], PRINT_DRUM, [[0, 0], [T, -1380]], SWEEP),            # straight up
    5: (UNI_Y(1000), STILL, PRINT_DRUM, STILL, SWEEP),                                  # back across the top
    6: (UNI_Y(1000), STILL, PRINT_DRUM, STILL, SWEEP),
    7: (STILL, DOWN_EARLY, PRINT_DRUM, GEAR_DOWN, SWEEP),                               # down the back column
    8: (STILL, DOWN_EARLY, PRINT_DRUM, GEAR_DOWN, SWEEP),
}
keys = []
for n in range(1, N + 1):
    dy, dz, drum, gear, heads = TR[n - 1]
    keys += [{"joint": f"Loop Travel {n}", "index": 0, "points": dy},
             {"joint": f"Loop Travel {n}", "index": 1, "points": dz},
             {"joint": jn(n, "Drum Spin"), "points": drum},
             {"joint": jn(n, "Gear LB"), "points": gear},
             {"joint": jn(n, "Build Head X"), "points": heads},
             {"joint": jn(n, "Support Head X"), "points": heads}]
st.append({"command": "motion.study", "params": {"name": "Overlapping Loop", "steps": T, "keys": keys}})
dump("loop2_study.json", st)
print("scene", len(s), "drones", len(d), "study", len(st), "keys", len(keys))
