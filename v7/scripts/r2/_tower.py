
# ======================= tower geometry shared with the scheduler (route v2) =======================
ZT = 2160.0                        # top level: lift top, return top run, bump top (drone pivot height)
ZB = 1700.0                        # queue top turn (Up -> Down 2); lowered from 1830 so the bump pass fits above it
FT = (2350.0, 2400.0)
Z0 = 100.0 + R
PZ_A = 90.0 + 300.0 + R            # pass height over part A (part top 390)
DIP = 170.0                        # opposite-motion passes: the drone dips this far and comes back up
Z7, Z9 = ZT - DIP, ZT - DIP
Y_FRONT, Y_LB = -440.0, -140.0     # lift front run (up) and back run (down to pass #7, return rises here)
Y_UP, Y_MID, Y_END = 450.0, 750.0, 1050.0
Y_RF = Y_MID                       # return far end falls here; the queue bump rises here (pass #9)
Y_ST = 1400.0                      # refill station (magazine under it)
Y_SV = 1730.0                      # service column: behind the magazine, over the shelf stack, operator at the back
UPR = (-625.0, -300.0, 300.0, 600.0, 900.0, 1225.0, 1525.0, 1850.0)
# name: (Y, guide bottom, guide top, motor?)
LIFTS = {"Lift Front": (Y_FRONT, 100.0, FT[0], "Lift Drive"),
         "Lift Back + Return Near": (Y_LB, Z7 - 120.0, FT[0], "Return Drive"),
         "Down 2": (Y_UP, 200.0, ZB + 170.0, None),
         "Up": (Y_MID, 50.0, ZB + 170.0, None),
         "Return Far + Bump": (Y_RF, Z9 - 120.0, FT[0], None),
         "Down 1": (Y_END, 50.0, FT[0], "Queue Drive"),
         "Service": (Y_SV, 850.0, FT[0], "Service Drive")}
SCREWS = (-570.0, 0.0, 520.0)
TOP_RUN = (Y_FRONT - 150.0, Y_END + 60.0)
SPUR = (Y_END + 60.0, Y_SV + 120.0)
PASS_RAIL = (Y_FRONT - 150.0, Y_UP + 150.0)
Y0, Y1 = UPR[0] - 25, UPR[-1] + 25
TUBE = (-170.0, -120.0)
PUL_D = 330.0
Y_S = 1500.0                       # centre of the flat storage stack
STACK_TOP = 700.0
LIFT_SHAFT_Z = 1750.0
PIN_DZ = 110.0                     # chain runs at the pin height, above the drone pivot


def gaps_split(y0, y1, gaps, w=30):
    segs, cur = [], y0
    for g in sorted(gaps):
        if g - w > cur: segs.append((cur, g - w))
        cur = max(cur, g + w)
    if cur < y1: segs.append((cur, y1))
    return [s for s in segs if s[1] - s[0] > 5]


def arm_ys(yl): return [yl + p for p in TRACK_PINS]


# ======================= Print Track (moves): origin = pass height PZ =======================
tr = Script()
tk = []
for S in "LR":
    pgaps = [y for yl in (Y_FRONT, Y_UP) for y in arm_ys(yl)]
    segs = gaps_split(PASS_RAIL[0], PASS_RAIL[1], pgaps)
    segs2 = []
    for a, b in segs:
        segs2 += [(max(a, p), min(b, q)) for p, q in gaps_split(a, b, [-125.0, 125.0], w=30)]
    for i, (a, b) in enumerate([s for s in segs2 if s[1] - s[0] > 5]):
        tk.append(tr.box(f"Pass Rail {S} seg{i + 1}", sr(S, -105, -85), (a, b), (20, 55),
                         body=f"Pass Rail {S} seg{i + 1} (C-channel; gaps let column arms and lift arms through)"))
    for y in SCREWS:
        tk.append(tr.box(f"Pass Rail Nut {S} y{int(y)}", sr(S, -120, -105), (y - 25, y + 25), (20, 55)))
tr.dump("track7.json")
print("track7", len(tr.c))

# ======================= tower v7, route v2 =======================
t = Script()
for side in "LR":
    S = side
    for i, y in enumerate(UPR):
        t.box(f"Upright {S}{i + 1}", sr(S, *TUBE), (y - 25, y + 25), (0, FT[1]), body=f"Upright {S}{i + 1} (50x50 steel)")
    t.box(f"Top Longitudinal {S}", sr(S, *TUBE), (Y0, Y1), FT)
    t.box(f"Base Longitudinal {S}", sr(S, *TUBE), (Y0, Y1), (0, 50))
    xb = sx(S, -185)
    for tag, (ya, yb) in (("Front", (UPR[0], UPR[1])), ("Back", (UPR[-2], UPR[-1]))):
        t.rod(f"Side Brace {S} {tag} A", 30, (xb, ya, 60), (xb, yb, FT[0] - 20))
        t.rod(f"Side Brace {S} {tag} B", 30, (xb, yb, 60), (xb, ya, FT[0] - 20))
    # ---- shelf lift (unchanged) ----
    for yg in LY:
        tag = "Front" if yg < 0 else "Back"
        t.box(f"Shelf Lift Guide {S} {tag}", sr(S, -135, -122), (yg - 10, yg + 10), (0, LIFT_SHAFT_Z - 20),
              body=f"Shelf Lift Guide {S} {tag}")
        t.box(f"Shelf Lift Belt {S} {tag}", sr(S, -152, -144), (yg - 8, yg + 8), (40, LIFT_SHAFT_Z),
              body=f"Shelf Lift Belt {S} {tag} (to the shoe clamp)")
        t.cyl(f"Shelf Lift Pulley {S} {tag}", 60, 14, [sx(S, -155) if S == "L" else sx(S, -141), yg, LIFT_SHAFT_Z], "X")
        t.cyl(f"Shelf Lift Idler {S} {tag}", 60, 14, [sx(S, -155) if S == "L" else sx(S, -141), yg, 40], "X")
    t.cyl(f"Shelf Lift Side Shaft {S}", 25, 330, [sx(S, -148), -165, LIFT_SHAFT_Z], "Y")
    t.box(f"Shelf Lift Bevel Box {S}", sr(S, -170, -126), (-25, 25), (LIFT_SHAFT_Z - 25, LIFT_SHAFT_Z + 25))
    # ---- chain runs: guides at the pin Y's, one motor per loop ----
    for nm, (yl, z0, zt, motor) in LIFTS.items():
        for tag, ya in zip(("Front", "Back"), arm_ys(yl)):
            t.box(f"{nm} Guide {S} {tag}", sr(S, -135, -122), (ya - 10, ya + 10), (z0, zt))
        t.box(f"{nm} Chain {S}", sr(S, -135, -125), (yl - 8, yl + 8), (z0 + 30, zt - 60))
        if motor:
            t.box(f"{motor} Motor {S}", sr(S, -150, -122), (yl - 30, yl + 30), (FT[0] - 55, FT[0] - 5),
                  body=f"{motor} Motor {S} (NEMA 23 + worm, self-locking)")
    # sprockets in the wall where the chains turn (pin height = drone pivot + 110)
    xs_ = sr(S, -105, -90)[0]
    for nm, yc, zc_, dd in (("Lift Top", (Y_FRONT + Y_LB) / 2, ZT + PIN_DZ, Y_LB - Y_FRONT),
                            ("Queue Bump Top", (Y_RF + Y_END) / 2, ZT + PIN_DZ, Y_END - Y_RF),
                            ("Queue Top Turn", (Y_UP + Y_MID) / 2, ZB + PIN_DZ, Y_MID - Y_UP),
                            ("Queue Bottom Turn", (Y_MID + Y_END) / 2, Z0 + PIN_DZ + (Y_END - Y_MID) / 2, Y_END - Y_MID)):
        t.cyl(f"{nm} Sprocket {S}", dd, 15, [xs_, yc, zc_ - (dd / 2 if "Bottom" not in nm else 0)], "X",
              body=f"{nm} Sprocket {S}")
    # ---- top rail: lift top, return top run, bump top (gaps where the pins drop at the passes and columns) ----
    tgaps = arm_ys(Y_FRONT) + arm_ys(Y_LB) + arm_ys(Y_RF) + arm_ys(Y_END)
    for i, (a, b) in enumerate(gaps_split(TOP_RUN[0], TOP_RUN[1], tgaps)):
        t.box(f"Top Rail {S} seg{i + 1}", sr(S, -80, -60), (a, b), (ZT + 70, ZT + 89),
              body=f"Top Rail {S} seg{i + 1} (track rollers ride on it)")
    # ---- return loop (clockwise): sprockets at the near end (pass #7) and far end (pass #9) ----
    zc = ZT - 17.5
    t.box(f"Return Chain Top {S}", sr(S, -105, -90), (Y_LB, Y_RF), (zc + PUL_D / 2 - 5, zc + PUL_D / 2 + 5),
          body=f"Return Chain Top {S} (clockwise; drones hang from its top run)")
    t.box(f"Return Chain Bottom {S}", sr(S, -105, -90), (Y_LB, Y_RF), (zc - PUL_D / 2 - 5, zc - PUL_D / 2 + 5),
          body=f"Return Chain Bottom {S}")
    for tag, y in (("Near", Y_LB), ("Far", Y_RF)):
        t.cyl(f"Return Sprocket {S} {tag}", PUL_D + 10, 15, [xs_, y, zc], "X", body=f"Return Sprocket {S} {tag}")
    for i, y in enumerate((150.0, 450.0)):
        t.box(f"Top Rail Hanger {S}{i + 1}", sr(S, -120, -100), (y - 12, y + 12), (ZT + 89, FT[0]))
    # ---- refill loop: station at Y_ST, then on to the service column at Y_SV ----
    for i, (a, b) in enumerate(gaps_split(SPUR[0], SPUR[1], arm_ys(Y_END) + arm_ys(Y_SV))):
        t.box(f"Refill Loop Rail {S} seg{i + 1}", sr(S, -80, -60), (a, b), (ZT + 70, ZT + 89),
              body=f"Refill Loop Rail {S} seg{i + 1}")
    t.box(f"Refill Loop Chain {S}", sr(S, -120, -105), (Y_END - 60, Y_SV + 60), (ZT + 150, ZT + 166),
          body=f"Refill Loop Chain {S} (hook runs here; lowers drones to the service carriage too)")
    t.box(f"Refill Loop Hanger {S}", sr(S, -120, -100), (Y_ST - 12, Y_ST + 12), (ZT + 166, FT[0]))
    # ---- print track screws stay in the wall ----
    for y in SCREWS:
        t.cyl(f"Pass Rail Screw {S} y{int(y)}", 15, 1500, [sx(S, -127.5), y, 100], "Z")
        t.box(f"Pass Rail Step Motor {S} y{int(y)}", sr(S, -150, -105), (y - 25, y + 25), (50, 100))
    # ---- floor rail: print floor -> storage ----
    for i, (a, b) in enumerate(gaps_split(-300.0, Y_S + 300.0, list(LY), w=45)):
        t.box(f"Shelf Floor Rail {S} seg{i + 1}", sr(S, -40, 0), (a, b), (0, 20),
              body=f"Shelf Floor Rail {S} seg{i + 1} (shelf rails roll on it)")
    t.box(f"Shelf Roll Belt {S}", sr(S, -48, -42), (-280, Y_S + 280), (4, 14), body=f"Shelf Roll Belt {S} (dog pushes the shelf)")
    # ---- flat storage stack ----
    for tag, yg in zip(("Front", "Back"), arm_ys(Y_S)):
        t.box(f"Stack Lift Guide {S} {tag}", sr(S, -135, -122), (yg - 10, yg + 10), (0, STACK_TOP),
              body=f"Stack Lift Guide {S} {tag}")
        t.box(f"Stack Lift Belt {S} {tag}", sr(S, -152, -144), (yg - 8, yg + 8), (40, STACK_TOP))
    t.cyl(f"Stack Lift Side Shaft {S}", 20, 230, [sx(S, -148), Y_S - 115, STACK_TOP], "Y")
    for tag, yy in zip(("Front", "Back"), arm_ys(Y_ST)):
        t.box(f"Refill Cradle {S} {tag}", sr(S, -70, -40), (yy - 15, yy + 15), (ZT - 120, ZT + 70))

for i, y in enumerate(UPR):
    t.box(f"Top Cross Member {i + 1}", (TUBE[0], MX - TUBE[0]), (y - 25, y + 25), FT)
for y in (UPR[0], UPR[-1]):
    t.box(f"Base Cross Member y{int(y)}", (TUBE[0], MX - TUBE[0]), (y - 25, y + 25), (0, 50))
t.cyl("Shelf Lift Cross Shaft", 25, MX + 2 * 148, [-148, 0, LIFT_SHAFT_Z], "X",
      body="Shelf Lift Cross Shaft (ties both sides to one motor)")
t.box("Shelf Lift Motor", (-230, -170), (-30, 30), (LIFT_SHAFT_Z - 30, LIFT_SHAFT_Z + 30),
      body="Shelf Lift Motor (stepper + 10:1 worm, self-locking)")

P = L - 600.0
xs = (612 + P, 870 + P)
t.box("Refill Magazine", xs, (Y_ST - 190, Y_ST + 190), (1640, 1900),
      body="Refill Magazine (bulk spools; rewinds the drone spools, never swaps them)")
for tag, x in (("Build", 650.0 + P), ("Support", 715.0 + P)):
    t.cyl(f"Refill Pinion {tag}", 24, 20, [x - 10, Y_ST, ZT - 92], "X")
    t.box(f"Refill Pinion Post {tag}", (x - 6, x + 6), (Y_ST - 8, Y_ST + 8), (1900, ZT - 98))
t.box("Refill Cutter + Threader", (760 + P, 840 + P), (Y_ST - 150, Y_ST - 100), (1900, 2010),
      body="Refill Cutter + Threader (open)")

t.cyl("Stack Lift Cross Shaft", 20, MX + 2 * 148, [-148, Y_S, STACK_TOP], "X")
t.box("Stack Lift Motor", (-230, -170), (Y_S - 30, Y_S + 30), (STACK_TOP - 30, STACK_TOP + 30),
      body="Stack Lift Motor (stepper + worm, self-locking)")
t.dump("tower7r.json")
print("tower7r", len(t.c), "PZ_A", round(PZ_A, 2), "Z0", round(Z0, 2), "frame Y", Y0, Y1, "len", Y1 - Y0)
