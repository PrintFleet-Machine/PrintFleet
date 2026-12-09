"""Fluid conveyor loop, v2: same loop and timing as gen_conveyor_anim.py, with
  - the v2 drones (slim pin bars, no side plates, nip IR heater aimed into the wedge, cool drum)
  - the v2 shelf (4 kg carbon bed) clamped to its wall blades instead of the old shelf on legs

Run: python gen_conveyor_anim2.py <out_dir> <tower.json> <passive_v2.sc> <fixit_v2.sc> <shelf_v2.sc>
  -> anim2_scene.json, anim2_drones.json, anim2_study.json
"""
import json, sys

HERE = __file__.replace("gen_conveyor_anim2.py", "")
out, tower_json, PASSIVE, FIXIT_SC, SHELF_SC = sys.argv[1:6]
src = open(HERE + "gen_conveyor_anim.py", encoding="utf-8").read()
src = (src.replace('out, tower_json, PASSIVE, FIXIT_SC = sys.argv[1:5]', '')
          .replace('COMP = "Passive Drone v1"', 'COMP = "Passive Drone v2"')
          .replace('"Fixit Drone v1:1"', '"Fixit Drone v2:1"')
          .replace('drop = ("Shuttle", "Up Hook", "Down Hook", "Camera", "Scan")',
                   'drop = ("Shuttle", "Up Hook", "Down Hook", "Camera", "Scan", "Build Shelf", "Shelf Leg")')
          .replace("anim_scene.json", "anim2_scene.json").replace("anim_drones.json", "anim2_drones.json")
          .replace("anim_study.json", "anim2_study.json"))
assert src.count("Passive Drone v2") == 1 and "Fixit Drone v2:1" in src and "Shelf Leg" in src
exec(src)

# ---- wall blades + uprights for the shelf clamps (as in gen_shelf2.py), down to the floor member ----
L = 1000.0
BEAMS = (-300.0, 300.0)
SHELF_Y = 500.0
BED_TOP = 140.0                # shelf-local bed top (gen_shelf2.py)
SHELF_Z = 100.0 - BED_TOP      # bed top at Z 100, where the old shelf top was: part and pass unchanged
def X(side, a, b): return (a, b) if side == "L" else (L - b, L - a)
def box(name, x, y, z, body=None):
    return {"command": "solid.box", "params": dict(name=name, length=x[1] - x[0], width=y[1] - y[0], height=z[1] - z[0],
            center=[(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2], operation="new", body_name=body or name)}
scene = json.load(open(f"{out}/anim2_scene.json"))["commands"]
for side in "LR":
    for tag, y in zip(("Front", "Back"), BEAMS):
        yw = SHELF_Y + y
        scene.append(box(f"Shelf Upright {side} {tag}", X(side, -255, -215), (yw - 20, yw + 20), (40, 2460)))
        scene.append(box(f"Shelf Blade {side} {tag}", X(side, -215, -195), (yw - 6, yw + 6), (0, 2460),
                         body=f"Shelf Blade {side} {tag} (ground steel)"))
json.dump({"commands": scene}, open(f"{out}/anim2_scene.json", "w"), indent=1)

drones = json.load(open(f"{out}/anim2_drones.json"))["commands"]
drones.append({"command": "component.insert_design",
               "params": {"path": SHELF_SC, "translate": [0, SHELF_Y, SHELF_Z], "structure": True, "flexible": True}})
json.dump({"commands": drones}, open(f"{out}/anim2_drones.json", "w"), indent=1)

study = json.load(open(f"{out}/anim2_study.json"))["commands"]
study.insert(0, {"command": "occurrence.ground", "params": {"occurrence": "Shelf v2:1", "grounded": True}})
json.dump({"commands": study}, open(f"{out}/anim2_study.json", "w"), indent=1)
print("shelf v2 at Z", SHELF_Z, "scene", len(scene), "inserts", len(drones))
