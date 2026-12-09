"""v18e: build_full_v18d.py -> build_full_v18e.py. The 8 x 5 kg master spools move from the outside spool wall into
the empty pocket inside the frame: under the black box, behind the service bay (the back section is as deep as the
shelf store needs, so this space was already there). One row of 8, faces parallel to the right wall, on a 2-roller
cradle; spools roll in from the back. Each filament leaves the top of its spool through a guide eyelet into a PTFE
tube that runs under the box floor to the right side, rises into the black box and goes to the refill comb.
Width back to the core frame; depth and height unchanged."""
import re, sys
src = open("build_full_v18d.py", encoding="utf-8").read()
a = src.index("# ---- 5 kg master spools OUTSIDE")
b = src.index("# ---- drum scraper at the bay park")
NEW = '''# ---- 5 kg master spools in the pocket UNDER the black box, behind the bay (inside the frame: no added width/depth)
SP_D, SP_W, SP_G = 12.0 * IN, 6.5 * IN, 1.0 * IN      # 5 kg spool 12" x 6.5", 1" between spools
PX0, PX1 = X_PL + 20.0, X_PR - 20.0                   # pocket between the inner faces of the side frames
Y_PK0, Y_PK1 = Y_END + DY1 + 25.0 * 2, Y_BK - 20.0    # pocket: behind the drone pull-out lane (+2") to the back beam
Y_S = (Y_PK0 + Y_PK1) / 2                             # spool axis line (Y)
RO_R, RO_DY, RO_Z = 15.0, 100.0, 75.0                 # cradle rollers: 30 mm, +/-100 from the spool axis, centers 75 up
Z_S = RO_Z + math.sqrt((SP_D / 2 + RO_R) ** 2 - RO_DY ** 2)   # spool axis height on the rollers
ROW = 8 * SP_W + 7 * SP_G
SX0 = (PX0 + PX1) / 2 - ROW / 2
X_RISE = PX1 - 26.0                                   # all 8 PTFE tubes rise into the box here (right side lane)
Z_TUBE = Z_BOX0 - 60.0                                # PTFE run under the box floor
for t_, y in (("Front", Y_S - RO_DY), ("Back", Y_S + RO_DY)):
    boxr(f"Spool Cradle Floor Beam {t_}", PX0, PX1, y - 20, y + 20, 0, 40, "frame")
    cyl(f"Spool Cradle Roller {t_} (30 mm, full width)", [PX0 + 5, y, RO_Z], "X", 2 * RO_R, PX1 - PX0 - 10, "steel")
    for xb, nb in ((PX0 + 5, "L"), (SX0 + 4 * SP_W + 3.5 * SP_G - 5, "Mid"), (PX1 - 15, "R")):
        boxr(f"Spool Cradle Roller Bracket {t_} {nb}", xb, xb + 10, y - 12, y + 12, 40, RO_Z, "frame")
LV = []
for k in range(8):
    x0 = SX0 + k * (SP_W + SP_G); xm = x0 + SP_W / 2
    cyl(f"Master Spool {k + 1} 5 kg (rolls in from the back)", [x0, Y_S, Z_S], "X", SP_D, SP_W, "spool")
    if k < 7 and k != 3:
        boxr(f"Spool Divider {k + 1}-{k + 2}", x0 + SP_W + SP_G / 2 - 1.5, x0 + SP_W + SP_G / 2 + 1.5, Y_S - 150, Y_S + 150, 40, Z_S, "frame")
    yk = Y_S - 28.0 + 8.0 * k                         # each line gets its own lane under the box floor
    ztop = Z_S + math.sqrt((SP_D / 2) ** 2 - (yk - Y_S) ** 2)
    cyl(f"Guide Eyelet {k + 1} (line off the top)", [xm - 6, yk, ztop + 14], "X", 16, 12, "arm")
    rod(f"Filament {k + 1} off the spool", [xm, yk, ztop], [xm, yk, ztop + 14], 3, "filament")
    rod(f"PTFE Tube {k + 1} up", [xm, yk, ztop + 22], [xm, yk, Z_TUBE], 5, "ptfe")
    rod(f"PTFE Tube {k + 1} under the box floor", [xm, yk, Z_TUBE], [X_RISE, yk, Z_TUBE], 5, "ptfe")
    rod(f"PTFE Tube {k + 1} riser into the box", [X_RISE, yk, Z_TUBE], [X_RISE, yk, Z_RIG + 10], 5, "ptfe")
    rod(f"PTFE Tube {k + 1} to the refill comb", [X_RISE, yk, Z_RIG + 10], [1240.0, Y_FX - 32, Z_RIG + 10 - 6 * k], 5, "ptfe")
    LV.append(round(yk))
boxr("PTFE Tube Clamp Bar (under the box floor)", PX0 + 40, X_RISE + 8, Y_S - 36, Y_S + 36, Z_TUBE + 5, Z_TUBE + 11, "frame")

'''
src = src[:a] + NEW + src[b:]
i = src.index('print("width"'); j = src.index('print("bay: drone Y"')
src = src[:i] + '''print("width", ft(X_PR + 20 - (X_PL - 20)), "(core frame; v18d was 6'3.5\\")", "| pocket X", round(PX0), round(PX1), "Y", round(Y_PK0), round(Y_PK1),
      "| spools X", round(SX0), round(SX0 + ROW), "Y", round(Y_S - SP_D / 2), round(Y_S + SP_D / 2), "Z", round(Z_S - SP_D / 2), round(Z_S + SP_D / 2),
      "| bottom", ft(Z_S - SP_D / 2), "top", ft(Z_S + SP_D / 2), "| box floor", round(Z_BOX0))
''' + src[j:]
src = src.replace("V18d", "V18e").replace("v18d_", "v18e_").replace('print("v18d:', 'print("v18e:')
src = '"""v18e (2026-12-08): v18d with the 8 x 5 kg master spools moved INSIDE the frame: one row on a roller cradle in\nthe pocket under the black box, behind the service bay (zero added width or depth). Filament goes up through PTFE\ntubes into the black box to the refill comb. Drum scraper as v18d.\n\n' + src[3:]
open("build_full_v18e.py", "w", encoding="utf-8").write(src)
