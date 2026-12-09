"""Faster wall build: one 500 mm rod tile, copied across the wall, then mirrored.

Run: python gen_fleet_tiles.py <out_dir>  -> fleet_tiles.json
Same layout as gen_fleet.py: rod faces at X=1101 (right) / -381 (left), mirror about X=360.
Each tile: printed holder 18 mm thick, 498 mm square (2 mm seam), 25 steel rods (10 mm, 20 mm pitch),
an absolute position code strip in the centre gap. Plywood backing is one sheet per section.
"""
import json, sys

out = sys.argv[1]
T, GAP, PITCH = 500, 2, 20
c = []
def cmd(_id, **p): c.append({"command": _id, "params": p})
def box_c(name, x, y, z, body=None, op="new", targets=None):
    p = dict(name=name, length=x[1] - x[0], width=y[1] - y[0], height=z[1] - z[0],
             center=[(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2], operation=op)
    if body: p["body_name"] = body
    if targets: p["targets"] = targets
    cmd("solid.box", **p)

TILE = "Rod Tile"
# master tile at Y 0..500, Z 0..500
box_c("Tile Holder", (1110, 1128), (GAP / 2, T - GAP / 2), (GAP / 2, T - GAP / 2), body=TILE)
cmd("solid.cylinder", name="Tile Rod", diameter=10, height=T - GAP, axis="Y", base=[1106, GAP / 2, 10],
    operation="join", targets=[TILE])
cmd("solid.pattern.rectangular", name="Tile Rods", features=["Tile Rod"], dir1=[0, 0, 1], count1=25, spacing1=PITCH)
box_c("Tile Position Code", (1109, 1110.5), (150, 350), (257, 263), op="join", targets=[TILE])

# copies: main 5 x 4 (Y 0..2500), bridge 4 x 1 (Y -2000..0, Z 1500..2000), service 2 x 4 (Y -3000..-2000)
names = [TILE]
def copy(name, translate):
    cmd("solid.move", name=name, bodies=[TILE], translate=translate, copy=True)
n = 1
places = [(i * T, j * T) for i in range(5) for j in range(4) if (i, j) != (0, 0)]
places += [(-2000 + i * T, 1500) for i in range(4)]
places += [(-3000 + i * T, j * T) for i in range(2) for j in range(4)]
for (y, z) in places:
    n += 1
    copy(f"Tile Copy {n}", [0, y, z])
    names.append(f"{TILE} ({n})")
print("tiles per wall", len(names))

PLYB = "Plywood Backing R"
for i, (nm, y, z) in enumerate((("Main", (0, 2500), (0, 2000)), ("Bridge", (-2000, 0), (1500, 2000)),
                                 ("Service", (-3000, -2000), (0, 2000)))):
    box_c(f"Plywood {nm}", (1128, 1146), y, z, body=PLYB if i == 0 else None,
          op="new" if i == 0 else "join", targets=None if i == 0 else [PLYB])

cmd("solid.mirror", name="Mirror Wall", bodies=names + [PLYB], plane={"origin": [360, 0, 0], "normal": [1, 0, 0]})

box_c("Build Shelf", (-381, 1101), (150, 1250), (80, 100), body="Build Shelf (1 m x 1 m build square)")
box_c("Support Material Block", (150, 850), (350, 1050), (100, 500), body="Support Material (printed around part)")
cmd("solid.cylinder", name="Part Pocket", diameter=500, height=402, axis="Z", base=[500, 700, 99],
    operation="cut", targets=["Support Material (printed around part)"])
cmd("solid.cylinder", name="Printed Part", diameter=500, height=400, axis="Z", base=[500, 700, 100],
    operation="new", body_name="Printed Part")
box_c("Service Desk", (-381, 1101), (-2950, -2050), (360, 400), body="Service / Refill Desk")
box_c("Refill Station", (400, 600), (-2575, -2425), (400, 460), body="Automated Refill Station")

json.dump({"commands": c}, open(f"{out}/fleet_tiles.json", "w"), indent=1)
print("steps", len(c))
