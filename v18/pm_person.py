"""Print-me person: a generic standing figure, 70 in tall (70 layers of 1 in), built from ellipsoids, then cut into
1 in slabs 'Layer 1'..'Layer 70' (feet first). Facing the machine front (-Y). Coordinates are world mm at the COMPLETE
state (shelf at the bottom of its travel, all 70 layers printed)."""
IN = 25.4
NL = 70
X0, Y0 = 615.5, 26.2 + 609.6 / 2


def person_cmds(zs):
    E = []   # (name, cx, cy, cz, ax, ay, az)
    for s, sx in (("L", -1), ("R", 1)):
        E += [(f"Foot {s}", X0 + sx * 95, Y0 - 35, 30, 52, 125, 55),
              (f"Shin {s}", X0 + sx * 95, Y0 + 10, 300, 55, 60, 250),
              (f"Knee {s}", X0 + sx * 93, Y0, 510, 58, 60, 70),
              (f"Thigh {s}", X0 + sx * 92, Y0, 760, 85, 88, 270),
              (f"Upper Arm {s}", X0 + sx * 240, Y0 + 5, 1260, 48, 52, 190),
              (f"Deltoid {s}", X0 + sx * 215, Y0 + 5, 1400, 65, 60, 65),
              (f"Forearm {s}", X0 + sx * 258, Y0 - 5, 965, 40, 44, 150),
              (f"Hand {s}", X0 + sx * 266, Y0 - 15, 760, 28, 48, 95)]
    E += [("Hips", X0, Y0 + 5, 940, 180, 115, 130), ("Abdomen", X0, Y0, 1130, 160, 105, 200),
          ("Chest", X0, Y0 - 5, 1310, 180, 120, 160), ("Shoulders", X0, Y0 + 5, 1420, 215, 95, 70),
          ("Head", X0, Y0 - 5, 1655, 82, 100, 123), ("Nose", X0, Y0 - 102, 1640, 16, 20, 28)]
    c = []
    names = []
    for nm, cx, cy, cz, ax, ay, az in E:
        n = f"PM {nm}"; names.append(n)
        ctr = [round(cx, 3), round(cy, 3), round(zs + cz, 3)]
        c.append({"command": "solid.sphere", "params": {"name": n, "radius": 100, "center": ctr, "operation": "new", "body_name": n}})
        c.append({"command": "solid.scale", "params": {"name": n + " scale", "bodies": [n], "factors": [ax / 100, ay / 100, az / 100], "origin": ctr}})
    c.append({"command": "solid.cylinder", "params": {"name": "PM Neck", "diameter": 104, "height": 130,
              "base": [X0, Y0 + 5, zs + 1440], "axis": "Z", "operation": "new", "body_name": "PM Neck"}})
    names.append("PM Neck")
    c.append({"command": "solid.combine", "params": {"name": "Person", "target": names[0], "tools": names[1:], "operation": "join",
              "touching": "one_body"}})
    c.append({"command": "body.rename", "params": {"body": names[0], "name": "Person"}})
    for k in range(NL):
        n = f"Layer {k + 1}"
        z0, z1 = zs + k * IN, zs + (k + 1) * IN
        c.append({"command": "solid.box", "params": {"name": n, "length": 800, "width": 600, "height": IN,
                  "center": [X0, Y0, round((z0 + z1) / 2, 3)], "operation": "new", "body_name": n}})
        c.append({"command": "solid.combine", "params": {"name": n + " cut", "target": n, "tools": ["Person"], "operation": "intersect",
                  "keep_tools": k < NL - 1}})
    return c


if __name__ == "__main__":
    import json, sys
    cmds = [{"command": "new_design", "params": {}}] + person_cmds(0.0)
    if len(sys.argv) > 1 and sys.argv[1] == "short":
        cut = [i for i, s in enumerate(cmds) if s["params"].get("name") == "Layer 4"][0]
        cmds = cmds[:cut]
    json.dump({"commands": cmds}, open(sys.argv[2], "w"))
    print(len(cmds))
