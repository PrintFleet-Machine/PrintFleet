D = "C:/Users/USER/Documents/SolidCraft Projects/3D Print Fleet/v18/"
s = open(D + "build_full_v18c.py", encoding="utf-8").read()

s = s.replace('"""v18c (2026-12-08):', '''"""v18d (2026-12-08): v18c with 8 x 5 kg master spools OUTSIDE the right wall, faces parallel to the wall
(axles side-to-side, cantilevered from 2 hangers, load by sliding the spool onto the axle from outside). 2 columns x 4
high; the front column sits 3/4" higher so its filament runs through the 1.5" gaps of the back column. All unwind
clockwise (seen from outside) toward the back, over a guide pulley each, into one pulley column that turns all 8
filaments 90 deg into the black box. Everything sits above 28" so the drone still pulls out of the bay through the
wall. Drum scraper under the parked drone in the bay (blade rises 3/4" against the spinning drum).

v18c (2026-12-08):''', 1)
s = s.replace("python build_full_v18c.py <out>; then batch v18c_Base.json, v18c_all.json",
              "python build_full_v18d.py <out>; then batch v18d_Base.json, v18d_all.json")
s = s.replace('"blackbox": "#1c1c1c", "gate": "#e74c3c"}',
              '"blackbox": "#1c1c1c", "gate": "#e74c3c", "filament": "#f1c40f", "ptfe": "#dfe6e9", "blade": "#95a5a6"}')

# ---- right black-box panel back to one piece (the in-box spool bay is gone)
a = s.index('SB_Y0, SB_Y1 = ')
b = s.index('# rig service station (v16, unchanged)')
s = s[:a] + 'boxr("Rig Station Panel R", EX1 - 3, EX1, EY0 + 3, EY1 - 3, Z_BOX0 + 3, Z_BOX1 - 3, "blackbox")\n' + s[b:]

s = s.replace('"Refill Comb (8 level-wind guides + spool drive rollers)"', '"Refill Comb (8 filament guides + pinch-roller feed drives)"')

# ---- old master spools out, outside spool wall + pulley column + scraper in
a = s.index('for k in range(8):\n    yc = Y_FX - 215.0')
b = s.index('boxr("Rig Station Panel Floor Right Strip')
NEW = '''# ---- 5 kg master spools OUTSIDE the right wall: faces parallel to the wall, axles side-to-side (X)
SP_D, SP_W, SP_P = 12.0 * IN, 6.5 * IN, 13.5 * IN     # 5 kg spool 12" x 6.5"; 13.5" pitch = 1.5" gap
HX0 = X_PR + 20.0; HX1 = HX0 + 40.0                   # hangers/rails on the outside face of the right posts
SX0 = HX1 + 12.0; SX1 = SX0 + SP_W                    # spool faces
XM = (SX0 + SX1) / 2                                  # filament plane (the guides keep it on this line)
Z_SR0 = 650.0                                         # bottom rail: above the 25" drone pull-out window
ZB0 = Z_SR0 + 61.0 + SP_D / 2                         # back column bottom spool center (spool bottom 28")
DZF = 19.0                                            # front column 3/4" higher: its filament runs in the back gaps
PR_ = 20.0                                            # pulley radius (40 mm turning pulleys)
Y_PC = Y_BK - 60.0                                    # pulley column
YG_B = Y_PC - 45.0; Y_SB = YG_B - 20.0 - SP_D / 2     # back guides, back column
YG_F = Y_SB - SP_D / 2 - 20.0; Y_SF = YG_F - 20.0 - SP_D / 2   # front guides, front column
Z_SR1 = ZB0 + 3 * SP_P + DZF + SP_D / 2 + 26.0        # top rail
X_AX1 = SX1 + 30.0                                    # axle tips (the new outside width)
for t_, z in (("Low", Z_SR0), ("High", Z_SR1)):
    boxr(f"Spool Wall Rail {t_} (C1 post to back post)", HX0, HX1, Y_D - 20, Y_BK + 20, z, z + 40, "frame")
for t_, y in (("Front", Y_SF), ("Back", Y_SB)):
    boxr(f"Spool Hanger {t_}", HX0, HX1, y - 20, y + 20, Z_SR0, Z_SR1 + 40, "frame")
for t_, y in (("Front", YG_F), ("Back", YG_B)):
    boxr(f"Filament Guide Bar {t_}", HX0, HX1, y - 10, y + 10, Z_SR0, Z_SR1 + 40, "frame")
LV = []
for k in range(8):
    front = k < 4; j = k % 4
    yc = Y_SF if front else Y_SB
    zc = ZB0 + j * SP_P + (DZF if front else 0.0)
    tag = f"{k + 1} ({'front' if front else 'back'} column, {'bottom' if j == 0 else ('top' if j == 3 else 'row ' + str(j + 1))})"
    cyl(f"Axle {k + 1} (30 mm, cantilevered)", [HX1, yc, zc], "X", 30, X_AX1 - HX1, "steel")
    cyl(f"Master Spool {tag} 5 kg, slides on from outside", [SX0, yc, zc], "X", SP_D, SP_W, "spool")
    cyl(f"Spool Knob {k + 1} (spin-on retainer + drag brake)", [SX1 + 2, yc, zc], "X", 60, 22, "motor")
    L = zc + SP_D / 2                                 # filament level: off the top, heading back (+Y), CW from outside
    LV.append(L)
    yg = YG_F if front else YG_B
    cyl(f"Guide Pulley {k + 1} (keeps the line even)", [XM - 5, yg, L - 15], "X", 30, 10, "arm")
    rod(f"Guide Pulley Pin {k + 1}", [HX1, yg, L - 15], [XM - 5, yg, L - 15], 6, "steel")
    rod(f"Filament {k + 1} spool to pulley column", [XM, yc, L], [XM, Y_PC, L], 3, "filament")
    rod(f"Filament {k + 1} into the box", [XM - PR_, Y_PC + PR_, L], [EX1 - 3, Y_PC + PR_, L], 3, "filament")
    cyl(f"Turning Pulley {k + 1} (90 deg into the wall)", [XM - PR_, Y_PC, L - 4], "Z", 2 * PR_, 8, "arm")
    rod(f"PTFE Tube {k + 1} to the refill comb", [EX1 - 3, Y_PC + PR_, L], [1240.0, Y_FX - 32, Z_RIG + 10 - 6 * k], 5, "ptfe")
cyl("Pulley Column Shaft", [XM - PR_, Y_PC, Z_SR0 + 20], "Z", 10, Z_SR1 - Z_SR0, "steel")
for t_, z in (("Low", Z_SR0), ("High", Z_SR1)):
    boxr(f"Pulley Column Bracket {t_}", HX1, XM - PR_ + 12, Y_PC - 10, Y_PC + 10, z, z + 40, "frame")
boxr("Filament Entry Grommet Strip (8 holes)", EX1 - 6, HX0, Y_PC + PR_ - 10, Y_PC + PR_ + 10, min(LV) - 15, max(LV) + 15, "motor")

# ---- drum scraper at the bay park: blade rises 3/4" against the spinning drum (shown down)
DR_R = 96.5
Y_SC = Y_END - 45.0
Z_SURF = Z_STUB - math.sqrt(DR_R ** 2 - 45.0 ** 2)
boxr("Drum Scraper Blade (spring steel, down 3/4 in)", 215.0, 1016.0, Y_SC - 1.5, Y_SC + 1.5, 160.0, Z_SURF - 19.0, "blade")
boxr("Drum Scraper Blade Holder", 215.0, 1016.0, Y_SC - 12, Y_SC + 12, 140.0, 160.0, "arm")
for s_, x in (("L", 250.0), ("R", 981.0)):
    boxr(f"Drum Scraper Lift {s_} (3/4 in stroke)", x - 15, x + 15, Y_SC - 15, Y_SC + 15, 40.0, 140.0, "motor")
boxr("Drum Scraper Base Beam", 10.0, MX - 10.0, Y_SC - 20, Y_SC + 20, 0, 40, "frame")
boxr("Scrap Tray (slides out the side)", 300.0, 930.0, Y_END - 105, Y_END + 105, 42.0, 56.0, "stationbox")
'''
s = s[:a] + NEW + s[b:]
s = s.replace('"Rig Station Panel Floor Right Strip (under the master spools)"', '"Rig Station Panel Floor Right Strip"')

for x, y in (("V18c Base.sc", "V18d Base.sc"), ("v18c_Base.json", "v18d_Base.json"), ("V18c Full Machine.sc", "V18d Full Machine.sc"),
             ("v18c_all.json", "v18d_all.json"), ('print("v18c:', 'print("v18d:')):
    assert x in s, x
    s = s.replace(x, y)
a = s.index('print("width"')
s = s[:a] + '''print("width", ft(X_AX1 - (X_PL - 20)), "(core", ft(X_PR + 20 - (X_PL - 20)) + ", v18c 5'9.8\\")", "| spool X", round(SX0), round(SX1), "axle tip", round(X_AX1))
print("spool Y front", round(Y_SF - SP_D / 2), round(Y_SF + SP_D / 2), "back", round(Y_SB - SP_D / 2), round(Y_SB + SP_D / 2), "pulley col", round(Y_PC),
      "| spool bottom", ft(ZB0 - SP_D / 2), "top", ft(ZB0 + 3 * SP_P + DZF + SP_D / 2), "rail low", ft(Z_SR0), "| levels", [round(v) for v in LV])
print("bay: drone Y", round(Y_END + DY0), round(Y_END + DY1), "Z", round(Z_STUB + DZ0), round(Z_STUB + DZ1), "| scraper top", round(Z_SURF - 19), "drum surf", round(Z_SURF))
'''
open(D + "build_full_v18d.py", "w", encoding="utf-8").write(s)
print("ok")
