"""v18f: build_full_v18d.py -> build_full_v18f.py. The v18d outside spool wall (8 x 5 kg, faces parallel to the right
wall, 2 columns x 4) moves to the BACK, between post C1 and the back post, and down until it sits just above the drone
pull-out door (door top = bay drone top + 1"). Lines leave the spool BOTTOMS and run straight back to the one pulley
column at the back post (short, no long dangling runs); the front column sits 3/4" lower so its lines pass under and
between the back spools. Hangers hang from one top rail and stop above the door. v18e (spools inside, under the
black box) is kept as a branch."""
src = open("build_full_v18d.py", encoding="utf-8").read()
a = src.index("# ---- 5 kg master spools OUTSIDE")
b = src.index("# ---- drum scraper at the bay park")
NEW = '''# ---- 5 kg master spools OUTSIDE the right wall, at the back, just above the drone pull-out door
SP_D, SP_W, SP_P = 12.0 * IN, 6.5 * IN, 13.5 * IN     # 5 kg spool 12" x 6.5"; 13.5" pitch = 1.5" gap
HX0 = X_PR + 20.0; HX1 = HX0 + 40.0                   # hangers/rails on the outside face of the right posts
SX0 = HX1 + 12.0; SX1 = SX0 + SP_W                    # spool faces
XM = (SX0 + SX1) / 2                                  # filament plane (the guides keep it on this line)
Z_DOOR = 470.0 + 25.0                                 # drone pull-out door: bay drone top + 1"
DZF = -19.0                                           # front column 3/4" LOWER: its lines run under/between the back spools
ZB0 = Z_DOOR + 85.0 - DZF + SP_D / 2                  # back column bottom spool center (lowest spool 3.3" over the door)
PR_ = 20.0                                            # pulley radius (40 mm turning pulleys)
Y_PC = Y_BK - 60.0                                    # pulley column at the back post (as v18d)
YG_B = Y_PC - 50.0; Y_SB = YG_B - 20.0 - SP_D / 2     # back guides, back column (lines leave the spool BOTTOMS, heading back)
YG_F = Y_SB - SP_D / 2 - 20.0; Y_SF = YG_F - 20.0 - SP_D / 2   # front guides (between the columns), front column
Z_SR1 = ZB0 + 3 * SP_P + SP_D / 2 + 26.0              # top rail
X_AX1 = SX1 + 30.0                                    # axle tips (the outside width, as v18d)
Y_GSW = Y_GATE - 42.0
boxr("Spool Wall Rail (C1 post to the back post, over the door)", HX0, HX1, Y_D - 20, Y_BK + 20, Z_SR1, Z_SR1 + 40, "frame")
LV = []
for k in range(8):
    front = k < 4; j = k % 4
    yc = Y_SF if front else Y_SB
    zc = ZB0 + j * SP_P + (DZF if front else 0.0)
    tag = f"{k + 1} ({'front' if front else 'back'} column, {'bottom' if j == 0 else ('top' if j == 3 else 'row ' + str(j + 1))})"
    cyl(f"Axle {k + 1} (30 mm, cantilevered)", [HX1, yc, zc], "X", 30, X_AX1 - HX1, "steel")
    cyl(f"Master Spool {tag} 5 kg, slides on from outside", [SX0, yc, zc], "X", SP_D, SP_W, "spool")
    cyl(f"Spool Knob {k + 1} (spin-on retainer + drag brake)", [SX1 + 2, yc, zc], "X", 60, 22, "motor")
    L = zc - SP_D / 2                                 # filament level: off the BOTTOM, heading back (+Y)
    yg = YG_F if front else YG_B
    cyl(f"Guide Pulley {k + 1} (keeps the line even)", [XM - 5, yg, L + 15], "X", 30, 10, "arm")
    rod(f"Guide Pulley Pin {k + 1}", [HX1, yg, L + 15], [XM - 5, yg, L + 15], 6, "steel")
    rod(f"Filament {k + 1} spool to pulley column", [XM, yc, L], [XM, Y_PC, L], 3, "filament")
    LV.append(L)
    rod(f"Filament {k + 1} into the box", [XM - PR_, Y_PC + PR_, L], [EX1 - 3, Y_PC + PR_, L], 3, "filament")
    cyl(f"Turning Pulley {k + 1} (90 deg into the wall)", [XM - PR_, Y_PC, L - 4], "Z", 2 * PR_, 8, "arm")
# PTFE tubes: L-shaped runs, each on its own X lane and comb slot, so no two tubes cross
_rk = sorted(range(8), key=lambda q: LV[q])
for r_, k in enumerate(_rk):
    L = LV[k]; lane = 7 if r_ == 0 else r_ - 1
    xl = EX1 - 15.0 - 8.0 * lane; zc_ = Z_RIG + 10 - 6 * (7 - r_); yt = Y_PC + PR_
    rod(f"PTFE Tube {k + 1} to the refill comb (entry run)", [EX1 - 3, yt, L], [xl, yt, L], 5, "ptfe")
    rod(f"PTFE Tube {k + 1} to the refill comb (drop)", [xl, yt, L], [xl, yt, zc_], 5, "ptfe")
    rod(f"PTFE Tube {k + 1} to the refill comb (to the comb)", [xl, yt, zc_], [1240.0, Y_FX - 32, zc_], 5, "ptfe")
Z_HB = min(LV) - 20.0                                 # hangers stop above the door
for t_, y in (("Front", Y_SF), ("Back", Y_SB)):
    boxr(f"Spool Hanger {t_} (hangs from the rail, stops above the door)", HX0, HX1, y - 20, y + 20, Z_HB, Z_SR1, "frame")
for t_, y in (("Front", YG_F), ("Back", YG_B)):
    boxr(f"Filament Guide Bar {t_}", HX0, HX1, y - 10, y + 10, Z_HB, Z_SR1, "frame")
Z_PC0 = min(LV) - 30.0
cyl("Pulley Column Shaft", [XM - PR_, Y_PC, Z_PC0 - 40.0], "Z", 10, Z_SR1 - Z_PC0 + 40.0, "steel")
for t_, z in (("Low", Z_PC0 - 40.0), ("High", Z_SR1)):
    boxr(f"Pulley Column Bracket {t_} (from the back post)", HX1, XM - PR_ + 12, Y_PC - 10, Y_BK + 20, z, z + 40, "frame")
boxr("Filament Entry Grommet Strip (8 holes)", EX1 - 6, HX0, Y_PC + PR_ - 10, Y_PC + PR_ + 10, min(LV) - 15, max(LV) + 15, "motor")

'''
src = src[:a] + NEW + src[b:]
i = src.index('print("width"'); j = src.index('print("bay: drone Y"')
src = src[:i] + '''print("width", ft(X_AX1 - (X_PL - 20)), "(core", ft(X_PR + 20 - (X_PL - 20)) + ")", "| spool X", round(SX0), round(SX1), "axle tip", round(X_AX1))
print("spool Y front", round(Y_SF - SP_D / 2), round(Y_SF + SP_D / 2), "back", round(Y_SB - SP_D / 2), round(Y_SB + SP_D / 2),
      "door top", ft(Z_DOOR), "gate", round(Y_GATE), "| pulley col", round(Y_PC),
      "| lowest spool bottom", ft(ZB0 + DZF - SP_D / 2), "top", ft(ZB0 + 3 * SP_P + SP_D / 2), "top axle", ft(ZB0 + 3 * SP_P), "top rail", ft(Z_SR1 + 40), "| entry levels", [round(v) for v in LV])
''' + src[j:]
src = src.replace("V18d", "V18f").replace("v18d_", "v18f_").replace('print("v18d:', 'print("v18f:')
src = src.replace("python build_full_v18d.py", "python build_full_v18f.py")
src = '"""' + __doc__.split(": ", 1)[1].replace("build_full_v18d.py -> build_full_v18f.py. ", "") .strip() + '\n(v18f, 2026-12-08)\n\n' + src[3:]
open("build_full_v18f.py", "w", encoding="utf-8").write(src)
print("ok")
