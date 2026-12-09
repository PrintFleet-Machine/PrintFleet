"""Generate the fleet scene: modular steel-rod wall tiles, build shelf, part, service bay.

Run: python gen_fleet.py <out_dir>   -> fleet_walls.json
World: X across (walls at X=-381 / 1101 rod faces), Y front(-) to back(+), Z up.
Right wall is built, then mirrored about X=360 (midway between the drone's lift gears).
"""
import json, sys

out = sys.argv[1]
T = 500            # tile size (printable on ordinary printers)
PITCH = 20         # rod pitch = lift pinion pitch
ROD_D = 10
ROD_X = 1106       # rod centre: rod face at X=1101, 1 mm sunk into the holder
HOLD = (1110, 1128)  # printed rod-holder tiles
PLY = (1128, 1146)   # 18 mm plywood backing
MIRROR_X = 360
# sections (Y range, Z range)
MAIN = ((0, 2500), (0, 2000))        # 5 x 4 tiles: build square + two passing columns
BRIDGE = ((-2000, 0), (1500, 2000))  # 4 x 1 tiles over the front
SERVICE = ((-3000, -2000), (0, 2000))  # 2 x 4 tiles

c = []
def cmd(_id, **p): c.append({"command": _id, "params": p})
def box_c(name, x, y, z, body=None, op="new", targets=None):
    """Box from ranges (x0,x1),(y0,y1),(z0,z1)."""
    p = dict(name=name, length=x[1] - x[0], width=y[1] - y[0], height=z[1] - z[0],
             center=[(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2], operation=op)
    if body: p["body_name"] = body
    if targets: p["targets"] = targets
    cmd("solid.box", **p)

PANEL = "Rod Tile Panel R (printed holders + steel rods)"
PLYB = "Plywood Backing R"
for i, (nm, (y, z)) in enumerate((("Main", MAIN), ("Bridge", BRIDGE), ("Service", SERVICE))):
    box_c(f"Plywood {nm}", PLY, y, z, body=PLYB if i == 0 else None, op="new" if i == 0 else "join",
          targets=None if i == 0 else [PLYB])
    box_c(f"Rod Holder Tiles {nm}", HOLD, y, z, body=PANEL if i == 0 else None, op="new" if i == 0 else "join",
          targets=None if i == 0 else [PANEL])

# steel rods, joined into the holder panel (1 mm seated)
def rods(nm, y, z0, count):
    cmd("solid.cylinder", name=f"Rod {nm}", diameter=ROD_D, height=y[1] - y[0], axis="Y",
        base=[ROD_X, y[0], z0], operation="join", targets=[PANEL])
    cmd("solid.pattern.rectangular", name=f"Rods {nm}", features=[f"Rod {nm}"],
        dir1=[0, 0, 1], count1=count, spacing1=PITCH)
rods("Main", MAIN[0], 10, 100)
rods("Service", SERVICE[0], 10, 100)
rods("Bridge", BRIDGE[0], 1510, 25)

# absolute position code strip in the gap at each tile centre (read by the drone's wall reader)
def codes(nm, y0, z0, ny, nz):
    box_c(f"Position Code {nm}", (1109, 1110.5), (y0 - 100, y0 + 100), (z0 - 3, z0 + 3), op="join", targets=[PANEL])
    p = dict(name=f"Position Codes {nm}", features=[f"Position Code {nm}"], dir1=[0, 1, 0], count1=ny, spacing1=T)
    if nz > 1: p.update(dir2=[0, 0, 1], count2=nz, spacing2=T)
    cmd("solid.pattern.rectangular", **p)
codes("Main", 250, 260, 5, 4)
codes("Service", -2750, 260, 2, 4)
codes("Bridge", -1750, 1760, 4, 1)

# tile seams: 2 mm grooves in the printed holders show the 500 mm tiles
seams_y = [-2500, -2000, -1500, -1000, -500, 0, 500, 1000, 1500, 2000]
for k, y in enumerate(seams_y):
    box_c(f"Tile Seam Y{k}", (1109, 1116), (y - 1, y + 1), (0, 2000), op="cut", targets=[PANEL])
for k, z in enumerate((500, 1000, 1500)):
    box_c(f"Tile Seam Z{k}", (1109, 1116), (-3000, 2500), (z - 1, z + 1), op="cut", targets=[PANEL])

cmd("solid.mirror", name="Mirror Wall Panel", bodies=[PANEL, PLYB],
    plane={"origin": [MIRROR_X, 0, 0], "normal": [1, 0, 0]})
cmd("body.rename", body=f"{PANEL} (2)", name="Rod Tile Panel L (printed holders + steel rods)")
cmd("body.rename", body=f"{PLYB} (2)", name="Plywood Backing L")

# build shelf (slides between the rod faces), demo part in its support border, service bay
box_c("Build Shelf", (-381, 1101), (150, 1250), (80, 100), body="Build Shelf (1 m x 1 m build square)")
box_c("Support Material Block", (150, 850), (350, 1050), (100, 500), body="Support Material (printed around part)")
cmd("solid.cylinder", name="Part Pocket", diameter=500, height=402, axis="Z", base=[500, 700, 99],
    operation="cut", targets=["Support Material (printed around part)"])
cmd("solid.cylinder", name="Printed Part", diameter=500, height=400, axis="Z", base=[500, 700, 100],
    operation="new", body_name="Printed Part")
box_c("Service Desk", (-381, 1101), (-2950, -2050), (360, 400), body="Service / Refill Desk")
box_c("Refill Station", (400, 600), (-2575, -2425), (400, 460), body="Automated Refill Station")

json.dump({"commands": c}, open(f"{out}/fleet_walls.json", "w"), indent=1)
print("fleet steps", len(c))
