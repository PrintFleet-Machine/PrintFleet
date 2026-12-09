"""Ideal-motion loop fleet: walls are plain panels, drones follow scripted paths.

Run: python gen_loop.py <out_dir>  -> loop_scene.json, loop_drones.json, loop_study.json
Side view (Y front -> back): the pass runs back (Y=1000) to front (Y=0) at layer height,
the drone rises straight up at the front, crosses back along the top, and descends the
down column behind the build area, printing its next layer as it goes.
Slots (drum axis Y, Z):  S0 pass start (1000, 660)  U top of up column (0, 2040)
                         D1 (1000, 2040)  D2 (1000, 1580)  D3 (1000, 1120)
One study period = every drone advances one slot, so the GIF loops seamlessly.
"""
import json, sys

out = sys.argv[1]
DRONE = "C:\\Users\\USER\\AppData\\Local\\Temp\\solidcraft-mcp-35184-214d9d08\\Print Drone 1m v3.sc"
COMP = "Print Drone 1m v3"
SLOTS = {"S0": (1000, 660), "U": (0, 2040), "D1": (1000, 2040), "D2": (1000, 1580), "D3": (1000, 1120)}
ORDER = ["S0", "U", "D1", "D2", "D3"]
SPARE = (1470, 1120)      # spare column behind the loop
SERVICE = (-500, 660)     # service depot in front of the up column
STEPS = 60

def cmds_to(name, c): json.dump({"commands": c}, open(f"{out}/{name}", "w"), indent=1)
def box_c(c, name, x, y, z, body=None, op="new", targets=None):
    p = dict(name=name, length=x[1] - x[0], width=y[1] - y[0], height=z[1] - z[0],
             center=[(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2], operation=op)
    if body: p["body_name"] = body
    if targets: p["targets"] = targets
    c.append({"command": "solid.box", "params": p})

# ---- scene ----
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
cmds_to("loop_scene.json", s)

# ---- drones: 5 in the loop, 1 spare, 1 at service ----
d = []
starts = [SLOTS[k] for k in ORDER] + [SPARE, SERVICE]
for i, (y, z) in enumerate(starts):
    p = {"path": DRONE, "translate": [0, y, z], "structure": True, "flexible": True}
    if i: p["reuse"] = True
    d.append({"command": "component.insert_design", "params": p})
cmds_to("loop_drones.json", d)

# ---- joints + study ----
def occ(n): return f"{COMP}:{n}"
def jn(n, j): return j if n == 1 else f"{COMP}:{n}: {j}"
st = [{"command": "occurrence.ground", "params": {"occurrence": occ(1), "grounded": False}},
      {"command": "occurrence.ground", "params": {"occurrence": occ(6), "grounded": True}},
      {"command": "occurrence.ground", "params": {"occurrence": occ(7), "grounded": True}}]
for n in range(1, 6):
    y, z = starts[n - 1]
    fr = {"origin": [500, y, z], "z": [1, 0, 0], "x": [0, 1, 0]}
    st.append({"command": "joint.create", "params": {"type": "planar", "name": f"Loop Travel {n}", "flip": True,
               "limits": [[-5000, 5000], [-3000, 3000], [0, 0]], "quiet": True,
               "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": occ(n), "frame": fr}}})

PARK = [[0, -450], [STEPS, -450]]
SWEEP = [[0, -450], [15, 450], [30, -450], [45, 450], [60, -450]]
def transition(slot):
    """Keys for one period starting in `slot`: (dY, dZ, drum, gear, heads)."""
    if slot == "S0":   # pass to the front laying the layer (drum one full turn = 1 m), then shoot up
        return ([[0, 0], [36, -1000], [60, -1000]], [[0, 0], [36, 0], [60, 1380]],
                [[0, 0], [36, 360], [60, 360]], [[0, 0], [36, 0], [60, -2070]], PARK)
    if slot == "U":    # cross back along the top
        return ([[0, 0], [30, 0], [60, 1000]], [[0, 0], [60, 0]], [[0, 0], [60, 0]], [[0, 0], [60, 0]], PARK)
    # down column: step down one slot (all together), printing the next layer onto the drum
    return ([[0, 0], [60, 0]], [[0, 0], [18, 0], [45, -460], [60, -460]],
            [[0, 0], [60, 120]], [[0, 0], [18, 0], [45, 690], [60, 690]], SWEEP)

keys = []
for n in range(1, 6):
    dy, dz, drum, gear, heads = transition(ORDER[n - 1])
    keys += [{"joint": f"Loop Travel {n}", "index": 0, "points": dy},
             {"joint": f"Loop Travel {n}", "index": 1, "points": dz},
             {"joint": jn(n, "Drum Spin"), "points": drum},
             {"joint": jn(n, "Gear LB"), "points": gear},
             {"joint": jn(n, "Build Head X"), "points": heads},
             {"joint": jn(n, "Support Head X"), "points": heads}]
st.append({"command": "motion.study", "params": {"name": "Drone Loop", "steps": STEPS, "keys": keys}})
cmds_to("loop_study.json", st)
print("scene", len(s), "drones", len(d), "study steps", len(st), "keys", len(keys))
