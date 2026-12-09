"""Split full_v7c.json into a fixed base + movable part designs for the speeds/refill/shelf-swap animation.
Run: python split_anim_parts.py <T dir>  -> anim_base.json, anim_part_<g>.json, anim_assemble.json"""
import json, sys
T = sys.argv[1].rstrip("/")
C = json.load(open(f"{T}/full_v7c.json"))["commands"]
GROUPS = {"Switch Back Arm": lambda n: n.startswith("EMT Switch Back Arm"),
          "Switch Front Arm": lambda n: n.startswith("EMT Switch Front Arm"),
          "Print Shelf": lambda n: n.startswith("Print Shelf"),
          "Part": lambda n: n == "Part Being Printed",
          "Dolly": lambda n: n.startswith("Dolly (V-groove"),
          "Stack": lambda n: n.startswith("Stored Shelf")}
colour = {}
for c in C:
    if c["command"] == "appearance.assign":
        for b in c["params"]["bodies"]: colour[b] = c["params"]["color"]
def grp(n):
    for g, f in GROUPS.items():
        if f(n): return g
    return None
out = {g: [] for g in GROUPS}; base = []
for c in C:
    if c["command"] in ("appearance.assign", "file.save_as"): continue
    g = grp(c["params"]["body_name"])
    (out[g] if g else base).append(c)
def finish(cmds, path):
    by = {}
    for c in cmds: by.setdefault(colour[c["params"]["body_name"]], []).append(c["params"]["body_name"])
    return ([{"command": "new_design", "params": {}}] + cmds +
            [{"command": "appearance.assign", "params": {"bodies": b, "color": k}} for k, b in by.items()] +
            [{"command": "file.save_as", "params": {"path": path, "overwrite": True}}])
json.dump({"commands": finish(base, f"{T}/V7 Anim Base.sc")}, open(f"{T}/anim_base.json", "w"))
asm = [{"command": "open", "params": {"path": f"{T}/V7 Anim Base.sc"}}]
asm += json.load(open(f"{T}/drones_insert_c.json"))["commands"]
for g, cmds in out.items():
    print(g, len(cmds))
    json.dump({"commands": finish(cmds, f"{T}/V7 Anim {g}.sc")}, open(f"{T}/anim_part_{g.replace(' ', '_')}.json", "w"))
    asm.append({"command": "component.insert_design", "params": {"path": f"{T}/V7 Anim {g}.sc", "name": g,
                "translate": [0, 0, 0], "structure": True, "flexible": True}})
asm += [c for c in json.load(open(f"{T}/drones_grips_c.json"))["commands"] if c["command"] != "file.save"]
asm.append({"command": "file.save_as", "params": {"path": f"{T}/V7 Full Machine Anim2.sc", "overwrite": True}})
json.dump({"commands": asm}, open(f"{T}/anim_assemble.json", "w"))
print("base", len(base))
