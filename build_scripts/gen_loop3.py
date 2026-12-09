"""Straight-line drone loop: one drone on the layer at a time, 6 drones never idle.

Run: python gen_loop3.py <out_dir>  -> loop3_scene.json, loop3_drones.json, loop3_study.json

One period P = one pass. Moves are straight lines only: across, up, back, down.
- k0 pass: back edge (Y=1000) to front (Y=0) at layer height; the drum turns only over
  the layer (Y 850 -> 150, 700 mm = 252 deg). When it reaches the front, the next starts.
- k1 straight up at the front (to Z=2040)
- k2 straight back along the top (to Y=1000)
- k3..k5 straight down the back column, one slot per period; the lowest drone drops
  into the pass start as soon as the passing drone has cleared it
Every drone prints its next layer in k1..k5, i.e. 5 of every 6 periods.
With a 4 s pass: a layer every 4 s, 20 s of printing per drone, 6 drones.
"""
import json, sys

out = sys.argv[1]
DRONE = "C:\\Users\\USER\\AppData\\Local\\Temp\\solidcraft-mcp-35184-214d9d08\\Print Drone 1m v3.sc"
COMP = "Print Drone 1m v3"
SLOTS = [(1000, 660), (0, 660), (0, 2040), (1000, 2040), (1000, 1580), (1000, 1120)]
SPARE = (1470, 1120)
SERVICE = (-500, 660)
T = 40

def dump(name, c): json.dump({"commands": c}, open(f"{out}/{name}", "w"), indent=1)
def box_c(c, name, x, y, z, body=None, op="new", targets=None):
    p = dict(name=name, length=x[1] - x[0], width=y[1] - y[0], height=z[1] - z[0],
             center=[(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2], operation=op)
    if body: p["body_name"] = body
    if targets: p["targets"] = targets
    c.append({"command": "solid.box", "params": p})

s = []
box_c(s, "Wall Panel R", (1110, 1128), (-900, 1750), (0, 2400), body="Wall Panel R")
box_c(s, "Wall Panel L", (-408, -390), (-900, 1750), (0, 2400), body="Wall Panel L")
box_c(s, "Build Shelf", (-381, 1101), (-50, 1050), (80, 100), body="Build Shelf (1 m x 1 m build square)")
box_c(s, "Support Material Block", (150, 850), (150, 850), (100, 500), body="Support Material (printed around part)")
s.append({"command": "solid.cylinder", "params": dict(name="Part Pocket", diameter=500, height=402, axis="Z",
          base=[500, 500, 99], operation="cut", targets=["Support Material (printed around part)"])})
s.append({"command": "solid.cylinder", "params": dict(name="Printed Part", diameter=500, height=400, axis="Z",
          base=[500, 500, 100], operation="new", body_name="Printed Part")})
box_c(s, "Service Desk", (-381, 1101), (-780, -320), (460, 500), body="Service / Refill Desk")
dump("loop3_scene.json", s)

starts = SLOTS + [SPARE, SERVICE]
d = []
for i, (y, z) in enumerate(starts):
    p = {"path": DRONE, "translate": [0, y, z], "structure": True, "flexible": True}
    if i: p["reuse"] = True
    d.append({"command": "component.insert_design", "params": p})
dump("loop3_drones.json", d)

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

PARK = [[0, -450], [T, -450]]
SWEEP = [[0, -450], [10, 450], [20, -450], [30, 450], [40, -450]]
PRINT_DRUM = [[0, 0], [20, 60], [40, 21.6]]   # 5 printing periods x 21.6 + 252 contact = 360 per lap
STILL = [[0, 0], [T, 0]]
DOWN = [[0, 0], [18, 0], [26, -460], [40, -460]]       # waits until the pass start is clear
GEAR_DOWN = [[0, 0], [18, 0], [26, 690], [40, 690]]    # 1.5 deg per mm on the 20 mm-pitch pinion
TR = {
    0: ([[0, 0], [T, -1000]], STILL, [[0, 0], [6, 0], [34, 252], [T, 252]], STILL, PARK),   # the pass
    1: (STILL, [[0, 0], [28, 920], [T, 1380]], PRINT_DRUM, [[0, 0], [28, -1380], [T, -2070]], SWEEP),  # up
    2: ([[0, 0], [16, 0], [36, 1000], [T, 1000]], STILL, PRINT_DRUM, STILL, SWEEP),             # back
    3: (STILL, DOWN, PRINT_DRUM, GEAR_DOWN, SWEEP),                                            # down
    4: (STILL, DOWN, PRINT_DRUM, GEAR_DOWN, SWEEP),
    5: (STILL, DOWN, PRINT_DRUM, GEAR_DOWN, SWEEP),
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
st.append({"command": "motion.study", "params": {"name": "Straight Loop", "steps": T, "keys": keys}})
dump("loop3_study.json", st)
print("scene", len(s), "drones", len(d), "study", len(st), "keys", len(keys))
