"""v16 drone (2026-12-07): v15 belt-drive drone with the 8-head print rig.
- drum shortened to x 200..1031 (831 mm = 32.7") so 8 x 1/4 kg spools fit on the rig at the right end
- Print Rig (lifts off as one unit, planar joint "Rig Move"): 4 round rails at r 130, +-25 / +-55 deg from top centre,
  2 heads per rail (heads at +-15 / +-45 deg), 8 X motors at the left end, chord bars at both ends,
  spool shaft at z 88 with 8 spools (140 x 22), 8 extruders beside them (4 front, 4 back)
- heating / cooling: 24-zone wedge heater ahead of the nip (v15), chill roller + air knife behind it, drum encoder
- trucks, pinions, slip rings, axle, truck drive motor unchanged from v15 (tube points x -90 / 1321)
Components: Frame, Drum, Truck L, Truck R, Print Rig, Head 1..8.
Joints: Drum Spin, Truck Turn L/R, Rig Move (planar Frame->Print Rig, index 0 = Y, 1 = Z), Head k X (slider on the rig).
Run: python build_drone_v16.py <SolidCraft temp dir> -> drone_v16.json (saves "EMT Drone v16.sc" there)
"""
import json, math, os, sys
OUT = sys.argv[1].replace("\\", "/").rstrip("/")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Mini Test Loop"))
_argv = sys.argv; sys.argv = [sys.argv[0], OUT]
import build_mini as bm   # noqa: E402
sys.argv = _argv

DX0, DX1 = 40.0, 260.0          # mini drum ends
NX0, NX1 = 200.0, 1031.0        # v16 drum ends (831 mm = 32.7")
VX0, VX1 = 90.0, 1141.0         # v15 drum ends (axle / tube-side parts keep the v15 positions)
K15 = (VX1 - VX0) / (DX1 - DX0)
HEAT_DY = 26.0
LS, RS = NX0 - DX0, NX1 - DX1   # +160 / +771 for the parts that follow the drum ends
DROP = ("Spool ", "Extruder", "Rig Rail Beam", "Rig X Rail", "Rig X Motor", "Nip Heater Zone", "Nip Heater Reflector",
        "Heater Cross Bar", "Drum (", "Hang Axle", "Drive Shaft", "Side Bar Up")
AXLE_END = ("Pinion", "Slip Ring", "Truck Drive", "Shaft Pulley", "Shaft Belt")   # stay at v15 x


def rename(n):
    for a, b in (("GT2 20T, on the shaft", "20T, steel-cord PU belt, on the shaft"), ("24 V", "48 V"), ("(6 ch,", "(24 ch,")):
        n = n.replace(a, b)
    return n


D = bm.Design()
COMP = {"Frame": [], "Drum": [], "Truck L": [], "Truck R": [], "Print Rig": []}
HEADS = {k: [] for k in range(1, 9)}


def put(comp, nm):
    (HEADS[comp] if isinstance(comp, int) else COMP[comp]).append(nm)


for g, kind, n, geo, c in bm.PARTS:
    if g == "head" or n.startswith(DROP):
        continue
    nm = rename(n)
    dy = HEAT_DY if ("Heater" in n and "MOSFET" not in n) else 0.0
    xs = [geo[0], geo[1]] if kind == "box" else ([geo[0][0], geo[0][0] + (geo[3] if geo[1] == "X" else 0)] if kind == "cyl"
                                                 else [geo[0][0], geo[1][0]])
    mid = (min(xs) + max(xs)) / 2
    if g == "truck" or n.startswith(AXLE_END):
        s = 50.0 if mid < 150 else 881.0
    else:
        s = LS if mid < 150 else RS
    if kind == "box":
        x0, x1, y0, y1, z0, z1 = geo
        D.box(nm, x0 + s, x1 + s, y0 + dy, y1 + dy, z0, z1, c)
    elif kind == "cyl":
        base, axis, d, h = geo
        D.cyl(nm, [base[0] + s, base[1] + dy, base[2]], axis, d, h, c)
    else:
        a_, b_, d = geo
        D.rod(nm, [a_[0] + s, a_[1] + dy, a_[2]], [b_[0] + s, b_[1] + dy, b_[2]], d, c)
    comp = ("Truck L" if n.startswith("Truck L") else "Truck R") if g == "truck" else "Drum" if n.startswith("Drum Ring Gear") else "Frame"
    put(comp, nm)

# ---- axle, shaft (v15 lengths: tube to tube), drum (shorter)
mir = lambda x: bm.MX - x
ax0, ax1 = mir(bm.AX_END), bm.AX_END
f15 = lambda x: VX0 + (x - DX0) * K15
# fix 2026-12-07: ends shift with the truck/pinion parts (+50 left, +881 right), not scaled by K15 (was -502..1733)
xa0, xa1 = ax0 + 50.0, ax1 + 881.0
D.cyl("Hang Axle (30 mm hollow, stationary)", [xa0, 0, 0], "X", bm.AX_D, xa1 - xa0, "steel"); put("Frame", "Hang Axle (30 mm hollow, stationary)")
sx0, sx1 = mir(bm.PIN_X[1] + 3), bm.PIN_X[1] + 3
xs0, xs1 = sx0 + 50.0, sx1 + 881.0
D.cyl("Drive Shaft (8 mm, inside the axle)", [xs0, 0, 0], "X", 8, xs1 - xs0, "steel"); put("Frame", "Drive Shaft (8 mm, inside the axle)")
nm = "Drum (turned Al tube, 7.6 x 32.7 in, PEI/Kapton skin, spins on the axle)"
D.cyl(nm, [NX0, 0, 0], "X", 2 * bm.DRUM_R, NX1 - NX0, "drum"); put("Drum", nm)
D.cyl("Drum Encoder Disk (inside the drum)", [NX1 - 4, 0, 0], "X", 150, 2, "ring"); put("Drum", "Drum Encoder Disk (inside the drum)")
D.box("Drum Encoder Read Head", NX1 - 7, NX1 + 1, -6, 6, 64, 82, "board"); put("Frame", "Drum Encoder Read Head")

# ---- side bars (cut down: the rig sits on seats on top), heater (24-zone wedge, ahead of the nip)
for s, (a, b) in (("L", (NX0 - 12, NX0 - 4)), ("R", (NX1 + 4, NX1 + 12))):
    D.box(f"Side Bar Up {s}", a, b, -5, 5, 22, 104, "frame"); put("Frame", f"Side Bar Up {s}")
    sa, sb = (NX0 - 22, NX0 - 4) if s == "L" else (NX1 + 4, NX1 + 22)
    D.box(f"Rig Seat {s} (V-block, rig drops in)", sa, sb, -12, 12, 104, 112.5, "steel"); put("Frame", f"Rig Seat {s} (V-block, rig drops in)")
    for nm_, y0, y1, z0, z1 in (("Chill Arm", 5, 84, -70, -62), ("Chill Hanger", 74, 84, -84, -62)):
        D.box(f"{nm_} {s}", a, b, y0, y1, z0, z1, "frame"); put("Frame", f"{nm_} {s}")
D.box("Heater Cross Bar", NX0 - 4, NX1 + 4, -132 + HEAT_DY, -122 + HEAT_DY, -60, -50, "frame"); put("Frame", "Heater Cross Bar")
D.box("Nip Heater Reflector (24 zones)", NX0, NX1, -138 + HEAT_DY, -132 + HEAT_DY, -90, -62, "refl"); put("Frame", "Nip Heater Reflector (24 zones)")
zw = (NX1 - NX0) / 24
for k in range(24):
    nm = f"Wedge Heater Zone {k + 1}"
    D.box(nm, NX0 + k * zw + 0.5, NX0 + (k + 1) * zw - 0.5, -106, -92, -86, -68, "heat"); put("Frame", nm)
D.cyl("Chill Roller (24 dia, water-cooled, rides the print after the nip)", [NX0, 77, -77], "X", 24, NX1 - NX0, "steel")
put("Frame", "Chill Roller (24 dia, water-cooled, rides the print after the nip)")
D.box("Air Knife (cold air slot, after the chill roller)", NX0, NX1, 92, 108, -92, -80, "psu"); put("Frame", "Air Knife (cold air slot, after the chill roller)")

# ---- Print Rig: 4 rails, chord bars, X motors, spool shaft, 8 spools, 8 extruders
R_RAIL, RX0, RX1 = 130.0, NX0 - 20, NX1 + 24          # rails x 180..1055
RAIL_A = (-55.0, -25.0, 25.0, 55.0)
pol = lambda r, a: (r * math.sin(math.radians(a)), r * math.cos(math.radians(a)))


def rig(nm, kind, *a):
    getattr(D, kind)(nm, *a); put("Print Rig", nm)


for i, a in enumerate(RAIL_A):
    y, z = pol(R_RAIL, a)
    rig(f"Rig Rail {i + 1} ({a:+.0f} deg, 12 mm ground rod)", "rod", [RX0, y, z], [RX1, y, z], 12, "steel")
    for j, (m0, m1) in enumerate(((RX0 - 34, RX0 - 4), (RX0 - 68, RX0 - 38))):
        p0, p1 = pol(94, a), pol(122, a)
        rig(f"Rig X Motor {2 * i + j + 1} (NEMA14, head {2 * i + j + 1})", "cyl", [m0, p0[0], p0[1]], "X", 30, m1 - m0, "motor")
    rig(f"Rig X Motor Mount {i + 1}", "rod", [RX0 - 70, y, z], [RX0, y, z], 8, "rig")
for xe, side in ((RX0 + 2, "L"), (RX1 - 6, "R")):
    for i in range(3):
        a0, a1 = pol(R_RAIL, RAIL_A[i]), pol(R_RAIL, RAIL_A[i + 1])
        rig(f"Rig Chord {side}{i + 1}", "rod", [xe, a0[0], a0[1]], [xe, a1[0], a1[1]], 10, "rig")
    rig(f"Rig Lift Lug {side}", "box", xe - 6, xe + 4, -8, 8, 124, 142, "rig")
SP_Z, SP_D, SP_W, SP_P, SP_X0 = 88.0, 140.0, 22.0, 23.0, RX1 + 2
for sg, nm in ((-1, "Front"), (1, "Back")):
    ry_, rz_ = pol(R_RAIL, 25 * sg)
    rig(f"Rig Spool Hanger {nm} (chord to spool shaft)", "rod", [RX1 - 5, ry_, rz_], [RX1 - 5, sg * 6.0, SP_Z + 4], 10, "rig")
rig("Rig Spool Shaft (16 mm, cantilever)", "cyl", [RX1 - 6, 0, SP_Z], "X", 16, SP_X0 + 8 * SP_P - 1 - (RX1 - 6), "steel")
SPC = ("spool", "spool2", "spool", "spool", "spool", "spool", "spool2", "spool")
for k in range(8):
    x0 = SP_X0 + k * SP_P
    rig(f"Spool {k + 1} (1/4 kg, 140 x 22, head {k + 1})", "cyl", [x0, 0, SP_Z], "X", SP_D, SP_W, SPC[k])
    sg = -1 if k % 2 == 0 else 1
    rig(f"Extruder {k + 1} (dual-gear, beside spool {k + 1})", "box", x0 + 1, x0 + SP_W - 1, sg * 74, sg * 102, 70, 110, "motor")
for sg, nm in ((-1, "Front"), (1, "Back")):
    rig(f"Rig Extruder Bar {nm}", "rod", [RX1 - 6, sg * 88, 114], [SP_X0 + 8 * SP_P - 1, sg * 88, 114], 8, "rig")

# ---- 8 heads: heads 1-4 on rails -55/-25 (front), 5-8 on +25/+55 (back); 2 per rail, home x A/B
HEAD_A = (-45.0, -15.0, 15.0, 45.0)
HOME = (NX0 + 208.0, NX1 - 208.0)
HR = bm.H_RN
HEAD_POS = {}
for i, (ra, ha) in enumerate(zip(RAIL_A, HEAD_A)):
    for j, hx in enumerate(HOME):
        k = 2 * i + j + 1
        HEAD_POS[k] = (hx, ra)
        u = (math.sin(math.radians(ha)), math.cos(math.radians(ha)))
        p = lambda r: [hx, r * u[0], r * u[1]]
        ry, rz = pol(R_RAIL, ra)
        L = f"Head {k}"
        for part, r0, r1, d, c in (("Nozzle", HR[0], HR[1], 4, "brass"), ("Heater Block", HR[1], HR[2], 18, "brass"),
                                   ("Heatsink", HR[2], HR[3], 22, "hotend"), ("Fan", HR[3], HR[4], 28, "motor")):
            D.rod(f"{L} {part}", p(r0), p(r1), d, c); HEADS[k].append(f"{L} {part}")
        D.cyl(f"{L} Carriage (on rail {i + 1})", [hx - 16, ry, rz], "X", 22, 32, "rig"); HEADS[k].append(f"{L} Carriage (on rail {i + 1})")
        D.rod(f"{L} Arm", [hx, ry, rz], p(126.0), 8, "rig"); HEADS[k].append(f"{L} Arm")

steps = D.batch(f"{OUT}/EMT Drone v16.sc")
save = steps.pop()
for comp, bodies in list(COMP.items()) + [(f"Head {k}", v) for k, v in HEADS.items()]:
    steps.append({"command": "component.create", "params": {"name": comp, "parent": "root", "activate": False}})
    steps.append({"command": "component.move_bodies", "params": {"bodies": bodies, "component": comp}})


def joint(type_, name, a, b, origin, z, x=None, limits=None):
    fr = {"origin": origin, "z": z}
    if x: fr["x"] = x
    p = dict(type=type_, name=name, flip=True, quiet=True, a={"occurrence": a, "frame": fr}, b={"occurrence": b, "frame": fr})
    if limits: p["limits"] = limits
    steps.append({"command": "joint.create", "params": p})


steps.append({"command": "occurrence.ground", "params": {"occurrence": "Frame:1", "grounded": True}})
joint("revolute", "Drum Spin", "Frame:1", "Drum:1", [0, 0, 0], [1, 0, 0])
joint("revolute", "Truck Turn L", "Frame:1", "Truck L:1", [0, 0, 0], [1, 0, 0])
joint("revolute", "Truck Turn R", "Frame:1", "Truck R:1", [0, 0, 0], [1, 0, 0])
joint("planar", "Rig Move", "Frame:1", "Print Rig:1", [(NX0 + NX1) / 2, 0, 155], [1, 0, 0], [0, 1, 0],
      [[-2000, 2000], [-500, 3000], [0, 0]])
for k, (hx, ra) in HEAD_POS.items():
    ry, rz = pol(R_RAIL, ra)
    joint("slider", f"Head {k} X", "Print Rig:1", f"Head {k}:1", [hx, ry, rz], [1, 0, 0], limits=[[-195, 195]])
steps.append(save)
json.dump({"commands": steps}, open(f"{OUT}/drone_v16.json", "w"))
print("bodies", len(D.names), {k: len(v) for k, v in COMP.items()}, "heads", sum(len(v) for v in HEADS.values()))

# ---- v16 swap parts: the spare rig (rig + 8 heads as one body set, drone coordinates) and the rig carrier
RIGSET = set(COMP["Print Rig"]) | {n for v in HEADS.values() for n in v}
sp = [s for s in D.batch("") if s["command"] == "new_design" or s["params"].get("body_name") in RIGSET]
for c, b in D.cols.items():
    bb = [n for n in b if n in RIGSET]
    if bb: sp.append({"command": "appearance.assign", "params": {"bodies": bb, "color": bm.COL[c]}})
sp.append({"command": "file.save_as", "params": {"path": f"{OUT}/V16 Print Rig.sc", "overwrite": True}})
json.dump({"commands": sp}, open(f"{OUT}/v16_spare_rig.json", "w"))
# Rig carrier (drone coordinates, latched): a beam over the rig (heads top out at z 159), a hook + 2 latch jaws on
# each lift lug, and a trolley pod at each end that rides the black-box Y-Z gantry. Pods: L x 70..100 (rig starts at
# 110), R x MX+13..MX+43 (rig spools end at MX+9), so the master spools at x > MX+50 are never in a carrier's lane.
C2 = bm.Design()
XL0, XL1, XR0, XR1 = 70.0, 100.0, bm.MX + 13.0, bm.MX + 43.0
C2.box("Carrier Beam (over the rig)", XL0, XR1, -12, 12, 166, 184, "frame")
for side, xe in (("L", RX0 + 2), ("R", RX1 - 6)):
    C2.box(f"Carrier Hook {side} (on the lift lug)", xe - 8, xe + 6, -10, 10, 143, 166, "ring")
    for sg, f in ((-1, "Front"), (1, "Back")):
        C2.box(f"Carrier Latch Jaw {side} {f}", xe - 8, xe + 6, sg * 10, sg * 16, 128, 166, "motor")
for side, (a, b) in (("L", (XL0, XL1)), ("R", (XR0, XR1))):
    C2.box(f"Carrier Trolley Pod {side} (rides the Y-Z gantry)", a, b, -40, 40, 150, 240, "zstage")
    C2.cyl(f"Carrier Latch Servo {side}", [(a + b) / 2, 0, 240], "Z", 24, 20, "motor")
cs = C2.batch(f"{OUT}/V16 Rig Carrier.sc")
json.dump({"commands": cs}, open(f"{OUT}/v16_carrier.json", "w"))
print("spare rig bodies", len(RIGSET), "carrier bodies", len(C2.names))
