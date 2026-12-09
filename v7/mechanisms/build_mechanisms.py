"""Standalone v7 mechanism models (no frame changes): rack lift, rail tilt, refill station.
Writes lift.json, tilt.json, refill.json (SolidCraft batch step lists) next to this file.
Run: python build_mechanisms.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
COL = {"steel": "#9aa3ad", "screw": "#c9a227", "motor": "#2b2f36", "belt": "#1a1a1a", "alu": "#d7dbe0",
       "print": "#e0742c", "bear": "#4a6fa5", "fil": "#3cb371", "fil2": "#8a5cc7", "waste": "#b03a2e", "ref": "#cfd8e3"}


class D:
    def __init__(s): s.c, s.col = [], {}

    def _add(s, cmd, col):
        s.c.append(cmd); s.col.setdefault(col, []).append(cmd["params"]["body_name"])

    def box(s, name, c, size, col="alu"):
        s._add({"command": "solid.box", "params": {"name": name, "length": size[0], "width": size[1], "height": size[2],
                "center": [round(v, 3) for v in c], "operation": "new", "body_name": name}}, col)

    def cyl(s, name, base, axis, dia, h, col="steel"):
        s._add({"command": "solid.cylinder", "params": {"name": name, "diameter": dia, "height": round(h, 3),
                "base": [round(v, 3) for v in base], "axis": axis, "operation": "new", "body_name": name}}, col)

    def finish(s, fname):
        for col, bodies in s.col.items():
            s.c.append({"command": "appearance.assign", "params": {"bodies": bodies, "color": COL[col]}})
        s.c.append({"command": "file.save_as", "params": {"path": f"{HERE}/{fname}", "overwrite": True}})
        return {"commands": s.c}


# ------------------------------------------------------------------ rack lift
def lift():
    d = D()
    SL, SR = (-127.5, -200.0), (1358.5, 200.0)       # lead screws, diagonal corners
    RL, RR = (-127.5, 200.0), (1358.5, -200.0)       # guide rods, the other two corners
    Z0, Z1, ZC = 100.0, 1600.0, 800.0                # screw span, carriage shown at mid height
    for tag, (x, y) in (("L", SL), ("R", SR)):
        d.cyl(f"Lead Screw {tag} (16 mm, 8 mm lead, self-locking)", [x, y, Z0 - 20], "Z", 16, Z1 - Z0 + 40, "screw")
        d.box(f"Screw Bottom Bearing {tag}", [x, y, 87.5], [50, 50, 25], "bear")
        d.box(f"Screw Top Bearing {tag}", [x, y, 1612.5], [50, 50, 25], "bear")
        d.box(f"Floor Post {tag} screw", [x, y, 37.5], [40, 40, 75], "steel")
        d.cyl(f"Belt Pulley {tag} (GT2 60T)", [x, y, 104], "Z", 40, 12, "steel")
        d.box(f"Anti-backlash Nut {tag}", [x, y, ZC], [40, 40, 40], "bear")
    for tag, (x, y) in (("L", RL), ("R", RR)):
        d.cyl(f"Guide Rod {tag} (20 mm)", [x, y, Z0], "Z", 20, Z1 - Z0, "steel")
        d.box(f"Rod Clamp Bottom {tag}", [x, y, 87.5], [44, 44, 25], "bear")
        d.box(f"Rod Clamp Top {tag}", [x, y, 1612.5], [44, 44, 25], "bear")
        d.box(f"Floor Post {tag} rod", [x, y, 37.5], [40, 40, 75], "steel")
        d.box(f"Long Linear Bearing {tag} (LM20LUU, 112 long)", [x, y, ZC], [42, 42, 112], "bear")
    # one motor with brake, on top of screw L
    x, y = SL
    d.cyl("Motor Coupler", [x, y, 1625], "Z", 25, 30, "steel")
    d.box("NEMA23 Motor (with brake)", [x, y, 1693], [57, 57, 76], "motor")
    d.box("Motor Brake", [x, y, 1748.5], [57, 57, 35], "motor")
    # GT2 belt loop at the floor, routed outside the frame (left side, behind the back, right side)
    YB, ZB, o, t, h = 1150.0, 110.0, 19.0, 1.6, 9.0
    for sx in (-o, o):
        d.box(f"Belt Left {int(sx)}", [SL[0] + sx, (SL[1] + YB) / 2, ZB], [t, YB - SL[1], h], "belt")
        d.box(f"Belt Right {int(sx)}", [SR[0] + sx, (SR[1] + YB) / 2, ZB], [t, YB - SR[1], h], "belt")
        d.box(f"Belt Back {int(sx)}", [(SL[0] + SR[0]) / 2, YB + sx, ZB], [SR[0] - SL[0], t, h], "belt")
    for tag, xx in (("L", SL[0]), ("R", SR[0])):
        d.cyl(f"Corner Idler {tag}", [xx, YB, 104], "Z", 40, 12, "steel")
        d.box(f"Corner Idler Post {tag}", [xx, YB, 49], [30, 30, 98], "steel")
    d.box("Belt Tensioner", [615.5, YB + 40, ZB], [60, 30, 30], "bear")
    # print track carriage (moves with the nuts and bearings)
    XL, XR = -98.0, 1329.0
    for tag, xb in (("L", XL), ("R", XR)):
        d.box(f"Track Side Beam {tag}", [xb, -100, ZC - 40], [30, 1180, 15], "print")
    d.box("Track Cross Tie Front", [615.5, -680, ZC - 40], [1457, 20, 15], "print")
    d.box("Track Cross Tie Back", [615.5, 480, ZC - 40], [1457, 20, 15], "print")
    for nm, (x, y) in (("Nut L", SL), ("Rod L", RL)):
        d.box(f"Carriage Bracket {nm}", [(x + 20 + XL - 15) / 2, y, ZC - 40], [XL - 15 - x - 20 + 30, 30, 15], "print")
    for nm, (x, y) in (("Nut R", SR), ("Rod R", RR)):
        d.box(f"Carriage Bracket {nm}", [(x - 20 + XR + 15) / 2, y, ZC - 40], [x - 20 - XR - 15 + 30, 30, 15], "print")
    return d.finish("Rack Lift v7.sc")


# ------------------------------------------------------------------ rail tilt
def tilt():
    d = D()
    XL, XR, YF, YB = -98.0, 1329.0, -660.0, 470.0
    for tag, xb in (("L", XL), ("R", XR)):
        d.box(f"Lift Carriage Beam {tag} (rides the lift)", [xb, -100, -90], [30, 1180, 15], "print")
        d.box(f"Tilting Rail Beam {tag}", [xb, -100, -7.5], [30, 1180, 15], "alu")
        # back hinge: lug on the rail between two cheeks on the carriage, one pin
        d.box(f"Hinge Lug {tag}", [xb, YB, -32.5], [10, 30, 35], "alu")
        d.box(f"Hinge Cheek {tag} a", [xb - 9, YB, -56.25], [8, 30, 52.5], "print")
        d.box(f"Hinge Cheek {tag} b", [xb + 9, YB, -56.25], [8, 30, 52.5], "print")
        d.cyl(f"Hinge Pin {tag}", [xb - 15, YB, -40], "X", 10, 30, "steel")
        # front: rail rests on an eccentric cam (1 mm offset -> 0..2 mm lift)
        d.cyl(f"Eccentric Cam {tag} (1 mm offset)", [xb - 10, YF, -37], "X", 40, 20, "bear")
        d.box(f"Wear Pad {tag}", [xb, YF, -16], [30, 30, 2], "steel")
    d.box("Carriage Cross Tie Front", [615.5, YF, -90], [1457, 20, 15], "print")
    d.box("Carriage Cross Tie Back", [615.5, YB, -90], [1457, 20, 15], "print")
    d.box("Rail Cross Tie Front", [615.5, -680, -7.5], [1457, 20, 15], "alu")
    d.box("Rail Cross Tie Back", [615.5, 480, -7.5], [1457, 20, 15], "alu")
    d.cyl("Cam Shaft (one shaft, both cams)", [-140, YF + 25, -38], "X", 15, 1511, "steel")
    for tag, x in (("L", -60.0), ("R", 1291.0)):
        d.box(f"Shaft Pillow Block {tag}", [x, YF + 25, -60.25], [30, 40, 44.5], "bear")
    # cams sit on the shaft line: move cams to the shaft y
    for c in d.c:
        if c["params"]["name"].startswith("Eccentric Cam"):
            c["params"]["base"][1] = YF + 25
        if c["params"]["name"].startswith("Wear Pad"):
            c["params"]["center"][1] = YF + 25
    d.box("Worm Gearbox (self-locking)", [1396, YF + 25, -38], [50, 50, 50], "motor")
    d.cyl("Tilt Motor (small stepper)", [1396, YF + 25 - 25 - 60, -38], "Y", 36, 60, "motor")
    d.box("Home Flag Sensor", [1300, YF + 25, -5 - 60], [20, 12, 20], "motor")
    return d.finish("Rail Tilt v7.sc")


# ------------------------------------------------------------------ refill station
def refill():
    d = D()
    for i, (lane, x, fc) in enumerate((("Build", 0.0, "fil"), ("Support", 65.0, "fil2"))):
        out = -1 if i == 0 else 1
        xo = x + out * 27.5                                   # outer side of the drone spool
        # parked drone spool (reference) with its rim gear
        d.cyl(f"Drone Spool {lane} (on the drone, ref)", [x - 27.5, 0, 0], "X", 230, 55, "ref")
        d.cyl(f"Spool Rim Gear {lane}", [xo if out > 0 else xo - 6, 0, 0], "X", 236, 6, "steel")
        d.cyl(f"Wind Pinion {lane}", [xo if out > 0 else xo - 6, 0, -130], "X", 24, 6, "steel")
        d.box(f"Wind Motor {lane}", [xo + out * 26, 0, -130], [40, 42, 42], "motor")
        # level-wind (diamond screw) and its guide eye
        d.cyl(f"Level-wind Screw {lane}", [x - 35, -150, -100], "X", 12, 70, "screw")
        d.box(f"Level-wind Eye {lane}", [x, -150, -86], [12, 12, 16], "bear")
        # dancer (tension arm)
        d.cyl(f"Dancer Pivot {lane}", [x - 8, -250, -170], "X", 10, 16, "steel")
        d.box(f"Dancer Arm {lane}", [x, -215, -170], [6, 70, 8], "bear")
        d.cyl(f"Dancer Roller {lane}", [x - 6, -180, -170], "X", 20, 12, "steel")
        # feed rollers + encoder
        d.cyl(f"Feed Drive Roller {lane}", [x - 6, -330, -133], "X", 25, 12, "steel")
        d.cyl(f"Feed Pinch Roller {lane}", [x - 6, -330, -107], "X", 25, 12, "steel")
        d.cyl(f"Length Encoder {lane}", [x + 8, -330, -133], "X", 30, 3, "bear")
        d.box(f"Feed Motor {lane}", [x - out * 30, -330, -133], [36, 42, 42], "motor")
        # cutter at the bulk side
        d.box(f"Bulk Cutter Blade {lane}", [x, -410, -120], [20, 3, 24], "steel")
        d.box(f"Bulk Cutter Solenoid {lane}", [x, -430, -120], [20, 30, 20], "motor")
        # bulk spool on a roller cradle
        bx = x + out * 40
        d.cyl(f"Bulk Spool {lane} (1 kg)", [bx - 35, -620, -100], "X", 200, 70, fc)
        for k, yy in ((1, -680), (2, -560)):
            d.cyl(f"Cradle Roller {lane} {k}", [bx - 40, yy, -207], "X", 22, 80, "steel")
        # drone-side: inlet cutter + butt splicer at the extruder inlet
        d.box(f"Extruder Inlet {lane} (on the drone, ref)", [x, 190, 70], [30, 30, 30], "ref")
        d.box(f"Inlet Cutter {lane}", [x, 160, 70], [24, 6, 30], "steel")
        d.box(f"Butt Splicer {lane} (heater + PTFE sleeve)", [x, 130, 70], [26, 30, 26], "waste")
        d.cyl(f"PTFE Guide {lane}", [x, 0, 70], "Y", 6, 115, "ref")
        # waste rollers for the old filament
        d.cyl(f"Waste Roller {lane} a", [x - 6, 140, -150], "X", 20, 12, "steel")
        d.cyl(f"Waste Roller {lane} b", [x - 6, 162, -150], "X", 20, 12, "steel")
    d.box("Waste Bin (old filament)", [32.5, 170, -240], [200, 150, 120], "waste")
    d.cyl("Purge Cup", [32.5, 320, -80], "Z", 60, 50, "waste")
    # slim frame: two rails + cross bars (no plates)
    for tag, xx in (("L", -110.0), ("R", 175.0)):
        d.box(f"Station Rail {tag}", [xx, -260, -310], [20, 1220, 20], "alu")
    for k, yy in enumerate((-800, -620, -330, 0, 170, 320)):
        d.box(f"Station Cross Bar {k}", [32.5, yy, -290], [305, 20, 20], "alu")
    return d.finish("Refill Station v7.sc")


for nm, f in (("lift", lift), ("tilt", tilt), ("refill", refill)):
    json.dump(f(), open(f"{HERE}/{nm}.json", "w"), indent=1)
    print(nm, len(json.load(open(f"{HERE}/{nm}.json"))["commands"]))
