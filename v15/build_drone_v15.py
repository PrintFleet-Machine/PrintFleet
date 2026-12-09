"""v15 drone (2026-12-07): the mini-loop drone (belt drive, hang axle through the drum on the tube line, 3-wheel
trucks that turn in place) widened to the full machine: tubes at x -90 / 1321, 1 m drum (x 90..1141), 24-zone nip
heater at the front edge (y -112), both spools on the RIGHT axle end (service side), truck drive motor on the LEFT.
Mapping from the mini (x): parts left of the drum +50, right of the drum +881, parts spanning the drum stretched,
small parts inside the drum keep their size, the print head is centred.
Components: Frame (never turns), Drum, Truck L, Truck R, Print Head.
Joints: Drum Spin, Truck Turn L, Truck Turn R (about X through the origin = tube point; value = track heading, deg),
Head X (slider).
Run: python build_drone_v15.py <SolidCraft temp dir>  -> drone_v15.json (saves "EMT Drone v15.sc" in that dir)
"""
import json, math, os, sys
OUT = sys.argv[1].replace("\\", "/").rstrip("/")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Mini Test Loop"))
_argv = sys.argv; sys.argv = [sys.argv[0], OUT]
import build_mini as bm   # noqa: E402  (also writes the mini json files into OUT, harmless)
sys.argv = _argv

DX0, DX1 = 40.0, 260.0          # mini drum ends
NX0, NX1 = 90.0, 1141.0         # v15 drum ends (1051 mm = 41.4")
K = (NX1 - NX0) / (DX1 - DX0)
HEAD_DX = (NX0 + NX1) / 2 - 150.0
HEAT_DY = 26.0                  # heater back to the v15 front edge (-112)


def fx(x):
    if x <= DX0: return x + 50.0
    if x >= DX1: return x + 881.0
    return NX0 + (x - DX0) * K


def shift(x0, x1, grp):
    """x shift for a part spanning x0..x1 that is not stretched"""
    if grp == "head": return HEAD_DX
    if x1 <= DX0 + 1e-6: return 50.0
    if x0 >= DX1 - 1e-6: return 881.0
    return 50.0 if (x0 + x1) / 2 < 150 else 881.0


def rename(n):
    for a, b in (("GT2 20T, on the shaft", "20T, steel-cord PU belt, on the shaft"), ("24 V", "48 V"), ("7.6 x 8.7 in", "7.6 x 41.4 in"),
                 ("(6 zones)", "(24 zones)"), ("(6 ch,", "(24 ch,"), ("500 g, 150 x 36", "1 kg, 150 x 36")):
        n = n.replace(a, b)
    return n


D = bm.Design()
COMP = {"Frame": [], "Drum": [], "Truck L": [], "Truck R": [], "Print Head": []}
for g, kind, n, geo, c in bm.PARTS:
    if n.startswith("Nip Heater Zone"):
        continue                                   # regenerated below (24 zones)
    nm = rename(n)
    heat = "Heater" in n and "MOSFET" not in n
    dy = HEAT_DY if heat else 0.0
    if kind == "box":
        x0, x1, y0, y1, z0, z1 = geo
        if n == "Rig Rail Beam": z0 = 110.0        # 1 m span: deeper beam
        if x0 <= DX0 + 1e-6 and x1 >= DX1 - 1e-6: a, b = fx(x0), fx(x1)
        else: s = shift(x0, x1, g); a, b = x0 + s, x1 + s
        D.box(nm, a, b, y0 + dy, y1 + dy, z0, z1, c)
    elif kind == "cyl":
        base, axis, d, h = geo
        if axis == "X":
            x0, x1 = base[0], base[0] + h
            if x0 <= DX0 + 1e-6 and x1 >= DX1 - 1e-6: a, b = fx(x0), fx(x1)
            else: s = shift(x0, x1, g); a, b = x0 + s, x1 + s
            D.cyl(nm, [a, base[1] + dy, base[2]], "X", d, b - a, c)
        else:
            s = shift(base[0], base[0], g)
            D.cyl(nm, [base[0] + s, base[1] + dy, base[2]], axis, d, h, c)
    else:
        a_, b_, d = geo
        s = shift(min(a_[0], b_[0]), max(a_[0], b_[0]), g)
        D.rod(nm, [a_[0] + s, a_[1] + dy, a_[2]], [b_[0] + s, b_[1] + dy, b_[2]], d, c)
    comp = ("Print Head" if g == "head" else ("Truck L" if n.startswith("Truck L") else "Truck R") if g == "truck"
            else "Drum" if n.startswith("Drum (") or n.startswith("Drum Ring Gear") else "Frame")
    COMP[comp].append(nm)
zw = (NX1 - NX0) / 24
for k in range(24):
    nm = f"Nip Heater Zone {k + 1}"
    D.box(nm, NX0 + k * zw + 0.5, NX0 + (k + 1) * zw - 0.5, -106, -92, -86, -68, "heat")
    COMP["Frame"].append(nm)

steps = D.batch(f"{OUT}/EMT Drone v15.sc")
save = steps.pop()                                  # file.save_as goes last
for comp, bodies in COMP.items():
    steps.append({"command": "component.create", "params": {"name": comp, "parent": "root", "activate": False}})
    steps.append({"command": "component.move_bodies", "params": {"bodies": bodies, "component": comp}})


def joint(type_, name, comp, pt, z, limits=None):
    p = dict(type=type_, name=name, flip=True, quiet=True,
             a={"occurrence": "Frame", "point": pt, "z": z}, b={"occurrence": comp, "point": pt, "z": z})
    if limits: p["limits"] = limits
    steps.append({"command": "joint.create", "params": p})


steps.append({"command": "occurrence.ground", "params": {"occurrence": "Frame:1", "grounded": True}})
joint("revolute", "Drum Spin", "Drum", [0, 0, 0], [1, 0, 0])
joint("revolute", "Truck Turn L", "Truck L", [0, 0, 0], [1, 0, 0])
joint("revolute", "Truck Turn R", "Truck R", [0, 0, 0], [1, 0, 0])
joint("slider", "Head X", "Print Head", [(NX0 + NX1) / 2, 0, 140], [1, 0, 0], [[-460, 460]])
steps.append(save)
json.dump({"commands": steps}, open(f"{OUT}/drone_v15.json", "w"))
print("bodies", len(D.names), {k: len(v) for k, v in COMP.items()})
