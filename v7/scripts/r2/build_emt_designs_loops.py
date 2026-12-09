"""EMT version of the v7 designs: drone with a drive shaft and two tube grips, tower with EMT tube routes
(main loop + refill branch + service branch), and a moving print track (pass corners, telescoping stubs,
print screws). Writes drone_emt.json, tower_emt.json, track_emt.json into <dir>.
Run: python build_emt_designs.py <dir>
"""
import json, math, sys, os
from _emt_path import *

HERE = os.path.dirname(os.path.abspath(__file__))
d = sys.argv[1].rstrip("/")
MX = 1231.0
TX_L, TX_R = -50.0, MX + 50.0          # tube centre X, left / right
TUBE_D, STUB_D = 23.4, 20.0


def box(name, c, size, body=None):
    return {"command": "solid.box", "params": {"name": name, "length": size[0], "width": size[1], "height": size[2],
            "center": [round(v, 3) for v in c], "operation": "new", "body_name": body or name}}


def cyl(name, base, axis, dia, h, body=None):
    return {"command": "solid.cylinder", "params": {"name": name, "diameter": dia, "height": round(h, 3),
            "base": [round(v, 3) for v in base], "axis": axis, "operation": "new", "body_name": body or name}}


# ------------------------------------------------------------------ drone
def drone_cmds():
    src = json.load(open(os.path.join(HERE, "..", "drone7c.json")))["commands"]
    drop = set(range(23, 38)) | set(range(74, 81)) | {12, 18}
    out, names = [], set()
    for i, c in enumerate(src):
        if i in drop: continue
        c = json.loads(json.dumps(c))
        p = c["params"]
        n = p.get("name")
        if i == 9: p.update(name="End Bar L", body_name="End Bar L (16 x 80 bar, carries the shaft hanger)")
        if i == 10: p.update(name="End Bar R", body_name="End Bar R (16 x 80 bar, carries the shaft hanger)")
        if i in (11, 17):
            p["center"] = [615.5, -110.0 if i == 11 else 110.0, 115.0]
        if i == 38: p.update(length=2, width=40, height=40, center=[-13.0, -70.0, 90.0])
        if i == 39: p["center"] = [1134.5, 0.0, -100.0]
        if i in (40, 42): p.update(diameter=200, base=[p["base"][0], 0, 10])
        if i in (41, 43): p.update(diameter=204, base=[p["base"][0], 0, 10])
        if i == 44: p["base"] = [1012.0, 0, 10]
        if i in (45, 47):
            v = (0.0, 85.0, -12.0); L = math.hypot(85, 12)
            p.update(base=[p["base"][0], -115, 130], axis=[0.0, v[1] / L, v[2] / L], height=round(L, 3))
        if i in (46, 48): p["base"] = [p["base"][0], -30, 118]
        if i == 49: p["center"] = [1195.0, 38.0, 95.0]
        if i == 50: p["center"] = [1195.0, -38.0, 95.0]
        if i == 53: p.update(center=[1255.0, 0.0, 0.0], length=4.0, width=60, height=20)
        if i == 65: p["center"] = [495.0, -35.0, 147.5]
        if i == 66: p.update(center=[495.0, 35.0, 147.5], width=20)
        if i == 70: p["angle"] = "-40 deg"
        if i == 81:   # before the components: rotate the gantries, add the shaft, hangers and grips
            out += [{"command": "solid.move", "params": {"name": "X Beam Tilt", "bodies": ["X Beam (build head gantry)"],
                     "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "20 deg"}},
                    {"command": "solid.move", "params": {"name": "Support X Beam Tilt",
                     "bodies": ["Support X Beam (support head gantry)"], "axis": [1, 0, 0], "origin": [0, 0, 0],
                     "angle": "-20 deg"}}]
            out += extra_drone()
        if c["command"] == "component.move_bodies":
            b = [x for x in p["bodies"] if x in names]
            if p["component"] == "Frame":
                b = [{"Pin Bar L (16 x 80 aluminium bar, carries the pins)": "End Bar L (16 x 80 bar, carries the shaft hanger)",
                      "Pin Bar R (16 x 80 aluminium bar, carries the pins)": "End Bar R (16 x 80 bar, carries the shaft hanger)"}.get(x, x)
                     for x in p["bodies"]]
                b = [x for x in b if x in names] + FRAME_NEW
            p["bodies"] = b
        if "body_name" in p: names.add(p["body_name"])
        if c["command"] == "body.rename": names.add(p["name"])
        out.append(c)
        if i == 69:   # build head turned +20 deg (support copy at -40 ends at -20)
            out.append({"command": "solid.move", "params": {"name": "Build Head Tilt",
                        "bodies": ["Printhead Carriage", "Heater Block", "Nozzle"], "axis": [1, 0, 0],
                        "origin": [0, 0, 0], "angle": "20 deg"}})
        if i == 90:
            out += [{"command": "component.create", "params": {"name": "Grip L", "parent": "root", "activate": False}},
                    {"command": "component.move_bodies", "params": {"bodies": GRIP["L"], "component": "Grip L"}},
                    {"command": "component.create", "params": {"name": "Grip R", "parent": "root", "activate": False}},
                    {"command": "component.move_bodies", "params": {"bodies": GRIP["R"], "component": "Grip R"}}]
    for c in out:
        if c["command"] == "joint.create":
            p = c["params"]
            if p["name"] == "Build Head X":
                p["a"]["point"] = p["b"]["point"] = [500.0, -42.92, 117.92]
            if p["name"] == "Support Head X":
                p["a"]["point"] = p["b"]["point"] = [500.0, 42.92, 117.92]
    for side, x in (("L", -60.0), ("R", MX + 60.0)):
        out.append({"command": "joint.create", "params": {"type": "revolute", "name": f"Grip Turn {side}", "flip": True,
                    "quiet": True, "a": {"occurrence": "Frame", "point": [x, 0, 125], "z": [1, 0, 0]},
                    "b": {"occurrence": f"Grip {side}", "point": [x, 0, 125], "z": [1, 0, 0]}}})
    return out


FRAME_NEW, GRIP = [], {"L": [], "R": []}


def sx(side, x0, x1):
    """x range on a side (left as given, right mirrored about MX)"""
    return (x0, x1) if side == "L" else (MX - x1, MX - x0)


def extra_drone():
    global FRAME_NEW
    o = []
    o.append(cyl("Drive Shaft", [-103, 0, 125], "X", 22, 1437, "Drive Shaft (22 mm, both grips' drive wheels)"))
    o.append(box("Worm Motor", [1125, 0, 151], [50, 28, 28], "Worm Motor (drive shaft, self-locking)"))
    FRAME_NEW[:] = ["Drive Shaft (22 mm, both grips' drive wheels)", "Worm Motor (drive shaft, self-locking)"]
    for s in ("L", "R"):
        x0, x1 = sx(s, -103, -93)
        o.append(box(f"Shaft Hanger {s}", [(x0 + x1) / 2, 0, 14], [10, 20, 222], f"Shaft Hanger {s}"))
        o.append(cyl(f"Follower Roller {s}", [x0, 0, -97], "X", 16, 10, f"Follower Roller {s} (rides the print screw)"))
        FRAME_NEW += [f"Shaft Hanger {s}", f"Follower Roller {s} (rides the print screw)"]
        px0, px1 = sx(s, -66, -60)
        o.append(box(f"Grip Plate {s}", [(px0 + px1) / 2, 0, 90.5], [6, 120, 89], f"Grip Plate {s}"))
        wx0, _ = sx(s, -58, -42)
        o.append(cyl(f"Drive Wheel {s}", [wx0, 0, 125], "X", 60, 16, f"Drive Wheel {s} (on the shaft, rolls on the tube)"))
        o.append(cyl(f"Idler {s} Front", [wx0, -45, 56.6], "X", 30, 16, f"Idler {s} Front"))
        o.append(cyl(f"Idler {s} Back", [wx0, 45, 56.6], "X", 30, 16, f"Idler {s} Back"))
        GRIP[s] = [f"Grip Plate {s}", f"Drive Wheel {s} (on the shaft, rolls on the tube)", f"Idler {s} Front", f"Idler {s} Back"]
    return o


# ------------------------------------------------------------------ tubes
def chords(prims, names=None, zmin=None, zmax=None, dz=0.0):
    """(y0, z0, y1, z1, name) straight pieces of tube centreline; arcs as ~15 deg chords; optional z clip"""
    out = []
    for p in prims:
        if names is not None and p[-1] not in names: continue
        if p[0] == "L":
            segs = [(p[1], p[2])]
        else:
            c, r, a1, a2 = p[1], p[2], p[3], p[4]
            n = max(1, math.ceil(abs(a2 - a1) / math.radians(15)))
            pts = [(c[0] + r * math.cos(a1 + (a2 - a1) * k / n), c[1] + r * math.sin(a1 + (a2 - a1) * k / n))
                   for k in range(n + 1)]
            segs = list(zip(pts[:-1], pts[1:]))
        for a, b in segs:
            a, b = (a[0], a[1] + dz), (b[0], b[1] + dz)
            if zmin is not None:      # clip to z >= zmin (vertical pieces only need it)
                if max(a[1], b[1]) <= zmin: continue
                if a[1] < zmin: a = (a[0] + (b[0] - a[0]) * (zmin - a[1]) / (b[1] - a[1]), zmin)
                if b[1] < zmin: b = (b[0] + (a[0] - b[0]) * (zmin - b[1]) / (a[1] - b[1]), zmin)
            out.append((a, b, p[-1]))
    return out


def tube_cmds(pieces, label, dia=TUBE_D, ext=1.5):
    o = []
    for k, (a, b, nm) in enumerate(pieces):
        L = math.dist(a, b)
        if L < 1: continue
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for s, x in (("L", TX_L), ("R", TX_R)):
            o.append(cyl(f"{label} {s} {nm} {k}", [x, a[0] - ext * u[0], a[1] - ext * u[1]],
                         [0.0, round(u[0], 6), round(u[1], 6)], dia, L + 2 * ext, f"EMT {label} {s} {nm}.{k}"))
    return o


def main_path(pz):
    V = list(MAIN_V)
    V[6] = ((Y_UP, pz), 140.0)
    V[7] = ((Y_FRONT, pz), 140.0)
    return Path(V, True)


ZF_T = Z_FIX + SHAFT_Z           # tube-centre height where the fixed Down 2 / lift tubes end


def tower_cmds():
    src = json.load(open(os.path.join(HERE, "towerI.json")))["commands"]
    drop = set(range(24, 43)) | set(range(78, 97)) | {52, 53, 106, 107, 128, 129, 130, 120, 121, 122, 123, 124}
    out = []
    for i, c in enumerate(src):
        if i in drop: continue
        c = json.loads(json.dumps(c))
        p = c["params"]
        if i in (8, 9, 62, 63): p.update(width=2950.0, center=[p["center"][0], 825.0, p["center"][2]])
        if i in (12, 13, 66, 67):
            y0 = 1850.0 if i in (12, 66) else 2275.0
            hz = 2293.147400408443 * 0.9899058384104222
            L = math.hypot(hz, 425.0)
            sg = 1 if i in (12, 66) else -1
            p.update(base=[p["base"][0], y0, 60], height=L, axis=[0.0, sg * 425.0 / L, hz / L])
        if i == 117: p.update(name="Base Cross Member y2275", center=[615.5, 2275.0, 25.0], body_name="Base Cross Member y2275")
        out.append(c)
    for s, x in (("L", -145.0), ("R", 1376.0)):
        out.append(box(f"Upright {s}9", [x, 2275.0, 1200.0], [50, 50, 2400], f"Upright {s}9 (50x50 steel)"))
    out.append(box("Top Cross Member 9", [615.5, 2275.0, 2375.0], [1571, 50, 50]))
    out.append(box("Base Cross Member y1850", [615.5, 1850.0, 25.0], [1571, 50, 50]))
    # refill station (magazine under the stop, pinions mesh the rim gears from below)
    out.append(box("Refill Magazine", [1123.5, 1400.0, 1775.0], [223, 380, 250],
                   "Refill Magazine (bulk spools; rewinds the drone spools, never swaps them)"))
    for nm, x in (("Build", 1076.0), ("Support", 1141.0)):
        out.append(cyl(f"Refill Pinion {nm}", [x - 8, 1400.0, 2056.0], "X", 24, 20, f"Refill Pinion {nm}"))
        out.append(box(f"Refill Pinion Post {nm}", [x + 2, 1400.0, 1972.0], [12, 16, 144], f"Refill Pinion Post {nm}"))
    # print-track lift screws (the whole track goes up and down; drones ride its moving pass corners)
    for s, x in (("L", -127.5), ("R", 1358.5)):
        for y in (-200.0, 200.0):
            out.append(cyl(f"Track Lift Screw {s} y{int(y)}", [x, y, 100], "Z", 15, 1500, f"Track Lift Screw {s} y{int(y)}"))
            out.append(box(f"Track Lift Motor {s} y{int(y)}", [x, y, 75.0], [45, 50, 50], f"Track Lift Motor {s} y{int(y)}"))
    # EMT tubes: main loop (no pass, no pass corners, fixed columns stop at Z_FIX), refill branch, service branch
    M = main_path(PZ_B).tube_prims()
    keep = [p for p in M if p[-1] not in ("seg6", "corner6", "corner7")]
    fixed = chords([p for p in keep if p[-1] not in ("seg5", "seg7")])
    fixed += chords([p for p in keep if p[-1] in ("seg5", "seg7")], zmin=ZF_T)
    out += tube_cmds(fixed, "Main")
    out += tube_cmds(chords(REF.tube_prims()), "Refill")
    out += tube_cmds(chords(SVC.tube_prims()), "Service")
    out.append({"command": "file.save_as", "params": {"path": f"{d}/Conveyor Tower v7 EMT.sc", "overwrite": True}})
    return out


def track_cmds():
    """moving print track, local frame: origin z = print height (pz)"""
    o = []
    M = main_path(PZ_B).tube_prims()
    pcs = chords([p for p in M if p[-1] in ("corner6", "corner7")], dz=-PZ_B)
    o += tube_cmds(pcs, "Pass Corner")
    top = ZF_T + 230.0 - PZ_B          # stubs reach 230 into the fixed tubes at the lowest track position
    for nm, y in (("Down 2", Y_UP - OFF), ("Lift", Y_FRONT + OFF)):
        z0 = 140.0 + SHAFT_Z
        for s, x in (("L", TX_L), ("R", TX_R)):
            o.append(cyl(f"Stub {nm} {s}", [x, y, z0 - 1], "Z", STUB_D, top - z0 + 1,
                         f"Telescoping Stub {nm} {s} (slides inside the fixed tube)"))
    for s in ("L", "R"):
        x0, x1 = sx(s, -103, -93)
        xc = (x0 + x1) / 2
        o.append(cyl(f"Print Screw {s}", [xc, -460, -120], "Y", 30, 930, f"Print Screw {s} (follower rollers ride it across the bed)"))
        o.append(box(f"Screw Beam {s}", [xc, 5, -142.5], [30, 930, 15], f"Screw Beam {s}"))
        o.append(box(f"Screw Motor {s}", [xc, 495, -120], [40, 50, 50], f"Screw Motor {s}"))
        nx0, nx1 = sx(s, -140, -113)
        for y in (-200.0, 200.0):
            o.append(box(f"Lift Nut {s} y{int(y)}", [(nx0 + nx1) / 2, y, -135], [27, 40, 40], f"Lift Nut {s} y{int(y)}"))
        bx0, bx1 = sx(s, -113, -83)
        for y in (-460.0, 470.0):
            o.append(box(f"Stub Arm {s} y{int(y)}", [(bx0 + bx1) / 2 + (-1 if s == 'L' else 1) * 0, y, -60],
                         [30, 20, 165], f"Stub Arm {s} y{int(y)}"))
    o.append(box("Cross Tie Front", [615.5, -460, -142.5], [1442, 20, 15]))
    o.append(box("Cross Tie Back", [615.5, 470, -142.5], [1442, 20, 15]))
    o.append({"command": "file.save_as", "params": {"path": f"{d}/Print Track EMT v7.sc", "overwrite": True}})
    return o


if __name__ == "__main__":
    dc = drone_cmds()
    dc.append({"command": "file.save_as", "params": {"path": f"{d}/EMT Drone v7.sc", "overwrite": True}})
    json.dump({"commands": dc}, open(f"{d}/drone_emt.json", "w"), indent=1)
    tc = tower_cmds()
    json.dump({"commands": tc}, open(f"{d}/tower_emt.json", "w"), indent=1)
    kc = track_cmds()
    json.dump({"commands": kc}, open(f"{d}/track_emt.json", "w"), indent=1)
    print("drone", len(dc), "tower", len(tc), "track", len(kc))
