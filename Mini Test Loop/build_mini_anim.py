"""Mini test loop animation (v2 belt drive, 2026-12-07): 2 drones half a loop apart going round the EMT loop.
No solid walls (shear panels left out). Each drone = 3 designs: body (gondola, never turns), trucks
(turn round the shaft with the track heading) and the print head (slides in X while printing; still on the apply run).
Run: python build_mini_anim.py <SolidCraft temp dir>  -> anim_*.json
"""
import json, math, os, sys
HERE = sys.argv[1].replace("\\", "/").rstrip("/")
sys.argv = [sys.argv[0], HERE]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_mini as bm   # noqa: E402  (writes its own json too, harmless)

R, Y0, Y1, ZB, ZT, OFF = bm.R, bm.Y0, bm.Y1, bm.ZB, bm.ZT, 0.0   # v2: hang axle on the tube line
T = 120                                   # frames per lap


def filt(D, keep):
    E = bm.Design()
    for st in D.steps:
        n = st["params"]["body_name"]
        if keep(n):
            col = next(c for c, b in D.cols.items() if n in b)
            E._add(st, col)
    return E


# ---- frame without walls and without the static drone A
F = filt(bm.F, lambda n: "Shear Panel" not in n and not n.startswith("Drone A"))
json.dump({"commands": F.batch(f"{HERE}/Mini Anim Frame.sc")}, open(f"{HERE}/anim_frame.json", "w"))
# ---- drone parts, hang axle at the origin: body (level), trucks (turn with the track), head (slides in X)
for nm, grp in (("Body", "body"), ("Trucks", "truck"), ("Head", "head")):
    G = bm.Design(); bm.place(G, bm.PARTS, "D", 0.0, 0.0, 0.0, groups=(grp,))
    json.dump({"commands": G.batch(f"{HERE}/Mini Anim Drone {nm}.sc")}, open(f"{HERE}/anim_{nm.lower()}.json", "w"))

# ---- path (tube centre line, clockwise in the y-z view, starting at the back end of the bottom run)
SEGS = [("L", (Y1 - R, ZB), (Y0 + R, ZB), math.pi),
        ("A", (Y0 + R, ZB + R), math.pi, math.pi / 2),
        ("L", (Y0, ZB + R), (Y0, ZT - R), math.pi / 2),
        ("A", (Y0 + R, ZT - R), math.pi / 2, 0.0),
        ("L", (Y0 + R, ZT), (Y1 - R, ZT), 0.0),
        ("A", (Y1 - R, ZT - R), 0.0, -math.pi / 2),
        ("L", (Y1, ZT - R), (Y1, ZB + R), -math.pi / 2),
        ("A", (Y1 - R, ZB + R), -math.pi / 2, -math.pi)]
LENS = [math.dist(s[1], s[2]) if s[0] == "L" else R * abs(s[3] - s[2]) for s in SEGS]
LAP = sum(LENS)


def at(s):
    """arc length -> shaft (y, z), heading t (unwrapped, rad), on the apply run?"""
    lap, s = divmod(s, LAP)
    for k, (sg, L) in enumerate(zip(SEGS, LENS)):
        if s <= L or k == len(SEGS) - 1:
            u = min(s / L, 1.0)
            if sg[0] == "L":
                y = sg[1][0] + u * (sg[2][0] - sg[1][0]); z = sg[1][1] + u * (sg[2][1] - sg[1][1]); t = sg[3]
            else:
                t = sg[2] + u * (sg[3] - sg[2]); a = t + math.pi / 2       # tube = centre + R * normal (outward)
                y = sg[1][0] + R * math.cos(a); z = sg[1][1] + R * math.sin(a)
            t -= 2 * math.pi * lap
            return y - OFF * math.sin(t), z + OFF * math.cos(t), t, k == 0
        s -= L


print("lap", round(LAP, 1))
DRONES = 2
setup, keys = [], []
for d in range(1, DRONES + 1):
    s0 = (d - 1) * LAP / DRONES + 0.5 * LENS[0]          # drone 1 starts mid apply run, drone 2 mid print run
    y0, z0, t0, _ = at(s0)
    for part in ("Body", "Trucks", "Head"):
        setup.append({"command": "component.insert_design", "params": {
            "path": f"{HERE}/Mini Anim Drone {part}.sc", "name": f"Drone {d} {part}", "translate": [0, 0, 0],
            "structure": False, "flexible": False, "reuse": False}})
    for part in ("Body", "Trucks", "Head"):
        occ = f"Drone {d} {part}:1"
        setup.append({"command": "occurrence.ground", "params": {"occurrence": occ, "grounded": False}})
        fr = {"origin": [0, 0, 0], "z": [1, 0, 0], "x": [0, 1, 0]}
        if part != "Head":
            setup.append({"command": "joint.create", "params": {
                "type": "planar", "name": f"Move D{d} {part}", "flip": True, "quiet": True,
                "limits": [[-5000, 5000], [-5000, 5000], [-100000, 100000]],
                "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": occ, "frame": fr}}})
        else:
            setup.append({"command": "joint.create", "params": {
                "type": "slider", "name": f"Head X D{d}", "flip": True, "quiet": True, "limits": [[-120, 120]],
                "a": {"occurrence": f"Drone {d} Body:1", "frame": fr}, "b": {"occurrence": occ, "frame": fr}}})
    P = [at(s0 + LAP * f / T) for f in range(T + 1)]
    keys.append({"joint": f"Move D{d} Body", "index": 0, "points": [[f, round(p[0], 2)] for f, p in enumerate(P)]})
    keys.append({"joint": f"Move D{d} Body", "index": 1, "points": [[f, round(p[1], 2)] for f, p in enumerate(P)]})
    keys.append({"joint": f"Move D{d} Trucks", "index": 0, "points": [[f, round(p[0], 2)] for f, p in enumerate(P)]})
    keys.append({"joint": f"Move D{d} Trucks", "index": 1, "points": [[f, round(p[1], 2)] for f, p in enumerate(P)]})
    keys.append({"joint": f"Move D{d} Trucks", "index": 2, "points": [[f, round(math.degrees(p[2]), 2)] for f, p in enumerate(P)]})
    # heads print on the drum everywhere but the apply run (incl. columns and bends); 4 passes per lap
    def env(s):   # 0 on the apply run, ramps to 1 over 150 mm either side
        q = s % LAP
        if q <= LENS[0]: return 0.0
        return min(1.0, (q - LENS[0]) / 150, (LAP - q) / 150)
    keys.append({"joint": f"Head X D{d}", "points": [[f, round(env(s0 + LAP * f / T) * 90 * math.sin(2 * math.pi * 6 * f / T), 2)]
                                                     for f in range(T + 1)]})
json.dump({"commands": setup}, open(f"{HERE}/anim_setup.json", "w"), indent=1)
json.dump({"commands": [{"command": "motion.study", "params": {"name": "Mini Loop", "steps": T, "keys": keys}}]},
          open(f"{HERE}/anim_study.json", "w"))
print("frame bodies", len(F.names), "setup", len(setup), "keys", len(keys))
