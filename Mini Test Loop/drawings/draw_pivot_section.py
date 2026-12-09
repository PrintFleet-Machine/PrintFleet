"""2D check drawing (2026-12-07): mini drone with the hang axle THROUGH the drum, on the tube centre line.
Three panels: front (looking along the track), side (looking along the drum axis), old vs new on the apply run.
Model units mm; labels in inches. Run: python draw_pivot_section.py  -> Pivot Through Drum - 2D.png
"""
import math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon, FancyArrowPatch

IN = 25.4
def fi(mm):                      # mm -> feet/inches text
    i = mm / IN
    return f"{i:.1f}\"" if abs(i) < 12 else f"{int(i // 12)}'{i % 12:.1f}\""

TUBE_R = 11.7                    # 3/4" EMT
TX = 579.1 / 2                   # tube centres 1'10.8" apart
DR, DL = 96.5, 221.0             # drum 7.6" dia x 8.7"
AX_R = 15.0                      # hollow hang axle ~30 mm OD
SH_R = 6.0                       # drive shaft 12 mm inside it
WR, WW = 22.0, 20.0              # grooved urethane wheels 1.75" dia
WD = TUBE_R + WR                 # wheel centre from tube centre
SP_R, SP_W = 88.0, 50.0          # spools 6.9" dia (smaller than the drum)
HEAD_A = 30.0                    # heads 30 deg off top, 60 deg apart
R_NOZ, R_BLK, R_TOP = 97.5, 118.0, 165.0
C = dict(tube="#9aa3ab", drum="#b0b7bf", skin="#c0392b", axle="#444b52", shaft="#e0a030", wheel="#2c7fb8",
         gear="#d4a017", spool="#7b4fa0", motor="#151515", batt="#2e8b57", board="#1f6f3f", rig="#e67e22",
         hot="#8a8a8a", heat="#e74c3c", body="#5d6d7e", old="#c0392b", new="#1f77b4")

fig, axs = plt.subplots(1, 3, figsize=(20, 8.2), gridspec_kw=dict(width_ratios=[1.55, 1.0, 0.95]))

# ---------------- A: front view, top run (looking along the track; X across, Z up) ----------------
a = axs[0]
a.set_title("A. Front view (looking along the track), top run\nhang axle = drum axis = tube centre line", fontsize=11)
for s in (-1, 1):
    a.add_patch(Circle((s * TX, 0), TUBE_R, fc=C["tube"], ec="k", lw=0.8, zorder=5))
    # outboard saddle stub (bracket side stays clear)
    a.add_patch(Rectangle((s * TX + (TUBE_R if s > 0 else -TUBE_R - 30), -6), 30, 12, fc="#c8b28a", ec="k", lw=0.5))
    # grooved wheels above and below the tube (seen edge-on), axles parallel to the drum
    for z in (WD, -WD):
        a.add_patch(Rectangle((s * TX - WW / 2, z - WR), WW, 2 * WR, fc=C["wheel"], ec="k", lw=0.6, zorder=4))
        a.plot([s * TX - s * 22, s * TX], [z, z], color="k", lw=1.2, zorder=4)            # wheel axle from the inboard plate
    # truck plate (turns on the axle end) and the gears: shaft gear on the axle line, wheel gear below (inner wheel driven)
    gx = s * (TX - TUBE_R - 14)
    a.add_patch(Rectangle((gx - 3, -WD - WR), 6, 2 * (WD + WR), fc="#21a35a", ec="k", lw=0.5, zorder=3))
    a.add_patch(Rectangle((gx - s * 9 - 3, -17), 6, 34, fc=C["gear"], ec="k", lw=0.5, zorder=3))
    a.add_patch(Rectangle((gx - s * 9 - 3, -WD - 17), 6, 34, fc=C["gear"], ec="k", lw=0.5, zorder=3))
    # body end bars (pin bars, no plates): axle -> rig rail, axle -> heater
    bx = s * 185
    a.plot([bx, bx], [0, 133], color=C["body"], lw=3, zorder=2)
    a.plot([bx, bx], [0, -80], color=C["body"], lw=3, zorder=2)
    # spools on the axle at the drum ends
    a.add_patch(Rectangle((s * (DL / 2 + 6) - (SP_W if s < 0 else 0), -SP_R), SP_W, 2 * SP_R, fc=C["spool"], ec="k", lw=0.6, alpha=0.85))
# hollow axle and the drive shaft inside it
a.add_patch(Rectangle((-(TX - TUBE_R - 20), -AX_R), 2 * (TX - TUBE_R - 20), 2 * AX_R, fc=C["axle"], ec="k", lw=0.6, zorder=3))
a.plot([-(TX - TUBE_R - 6), TX - TUBE_R - 6], [0, 0], color=C["shaft"], lw=2.2, ls="--", zorder=6)
# drum (spins on bearings round the axle) with the inside parts hung low on the axle
a.add_patch(Rectangle((-DL / 2, -DR), DL, 2 * DR, fc=C["drum"], ec="k", lw=0.8, alpha=0.55, zorder=1))
a.add_patch(Rectangle((-DL / 2, -DR), DL, 4, fc=C["skin"], ec="none", zorder=2))
a.add_patch(Rectangle((-DL / 2, DR - 4), DL, 4, fc=C["skin"], ec="none", zorder=2))
a.add_patch(Rectangle((-95, -71), 42, 42, fc=C["motor"], ec="k", zorder=4)); a.text(-74, -86, "drum\nmotor", ha="center", va="top", fontsize=7)
a.add_patch(Rectangle((-40, -78), 80, 36, fc=C["batt"], ec="k", zorder=4)); a.text(0, -60, "battery\n(buffer)", ha="center", va="center", fontsize=7, color="w")
a.add_patch(Rectangle((50, -82), 48, 40, fc=C["board"], ec="k", zorder=4)); a.text(74, -62, "board", ha="center", va="center", fontsize=7, color="w")
# truck drive motor between the right spool and truck, belt to a pulley on the shaft through a slot in the axle
a.add_patch(Rectangle((200, -80), 42, 42, fc=C["motor"], ec="k", zorder=4)); a.text(221, -86, "truck drive\nmotor", ha="center", va="top", fontsize=7)
a.plot([221, 221], [-38, 0], color="k", lw=1.5, zorder=5); a.text(232, 6, "slot in axle,\nshaft pulley", fontsize=6.5)
# rig: one rail on top centre, carriage with both heads (they sit at +-30 deg, so they overlap in this view)
a.add_patch(Rectangle((-185, 128), 370, 10, fc=C["rig"], ec="k", lw=0.6))
a.add_patch(Rectangle((-60, 118), 40, 32, fc=C["hot"], ec="k", lw=0.6)); a.text(-40, 156, "heads\n(±30°)", ha="center", fontsize=7)
a.plot([-40, -40], [118, DR + 1], color="k", lw=1)
# dims
a.annotate("", (-TX, -150), (TX, -150), arrowprops=dict(arrowstyle="<->"))
a.text(0, -162, f"tube centres {fi(2 * TX)}", ha="center", va="top", fontsize=8)
a.annotate("", (-DL / 2, 175), (DL / 2, 175), arrowprops=dict(arrowstyle="<->"))
a.text(0, 180, f"drum {fi(DL)} long, {fi(2 * DR)} dia", ha="center", va="bottom", fontsize=8)
a.text(-TX, 60, "grooved wheels\nin & out of tube", ha="center", fontsize=7.5)
a.text(TX + 18, -24, "outboard face\nclear (saddles)", fontsize=7)
a.text(-155, -112, f"spools ≤{fi(2 * SP_R)} dia\non the axle", ha="center", fontsize=7.5)
a.text(-200, 22, "hollow hang axle (stationary)\n+ drive shaft inside (dashed)", fontsize=7.5)
a.set_xlim(-360, 360); a.set_ylim(-200, 215)

# ---------------- B: side view (looking along the drum axis; Y along the track, Z up) ----------------
b = axs[1]
b.set_title("B. Side view, top run (Y along the track)\ntruck turns in place on the axle", fontsize=11)
b.add_patch(Rectangle((-240, -TUBE_R), 480, 2 * TUBE_R, fc=C["tube"], ec="k", lw=0.6, zorder=0))
b.text(-235, -TUBE_R - 4, "EMT tube (behind)", fontsize=7, va="top")
b.add_patch(Circle((0, 0), DR, fc=C["drum"], ec="k", lw=0.8, alpha=0.6, zorder=1))
b.add_patch(Circle((0, 0), DR, fc="none", ec=C["skin"], lw=3, zorder=2))
for z in (WD, -WD):
    b.add_patch(Circle((0, z), WR, fc=C["wheel"], ec="k", lw=0.6, alpha=0.6, zorder=3))
b.add_patch(Circle((0, 0), AX_R, fc=C["axle"], ec="k", zorder=4)); b.add_patch(Circle((0, 0), SH_R, fc=C["shaft"], ec="k", zorder=5))
# inside parts below the axle -> centre of gravity just under it
b.add_patch(Rectangle((-21, -71), 42, 42, fc=C["motor"], ec="k", alpha=0.85, zorder=4))
b.plot([0], [-14], marker="+", ms=14, mew=2, color="m", zorder=7); b.text(6, -16, "CG (just under axle)", fontsize=7, color="m", va="top")
# heads at +-30 deg, radial, nozzles on the drum top
for sgn in (-1, 1):
    t = math.radians(HEAD_A) * sgn
    ux, uz = math.sin(t), math.cos(t); vx, vz = uz, -ux
    def P(r, w): return (r * ux + w * vx, r * uz + w * vz)
    b.add_patch(Polygon([P(R_NOZ, -3), P(R_NOZ, 3), P(R_BLK, 3), P(R_BLK, -3)], fc="#b8860b", ec="k", lw=0.5, zorder=6))
    b.add_patch(Polygon([P(R_BLK, -10), P(R_BLK, 10), P(R_BLK + 16, 10), P(R_BLK + 16, -10)], fc="#cc5500", ec="k", lw=0.5, zorder=6))
    b.add_patch(Polygon([P(R_BLK + 16, -12.5), P(R_BLK + 16, 12.5), P(R_TOP, 12.5), P(R_TOP, -12.5)], fc=C["hot"], ec="k", lw=0.5, zorder=6))
    b.plot([0, 190 * ux], [0, 190 * uz], color="k", lw=0.5, ls=":", zorder=0)
b.add_patch(Rectangle((-12, 128), 24, 10, fc=C["rig"], ec="k", lw=0.6, zorder=6))
b.text(0, 141, "rail", ha="center", fontsize=7)
b.text(52, 184, "30°", fontsize=8); b.text(-68, 184, "30°", fontsize=8)
# nip heater, leading side low
b.add_patch(Rectangle((-128, -86), 14, 26, fc=C["heat"], ec="k", lw=0.5, zorder=6)); b.text(-121, -92, "nip\nheater", ha="center", va="top", fontsize=7)
top = R_TOP * math.cos(math.radians(HEAD_A)) + 12.5 * math.sin(math.radians(HEAD_A))
for z, lab in ((top, "drone top"), (-DR, "drum bottom")):
    b.plot([-170, 170], [z, z], color="gray", lw=0.6, ls="--")
b.annotate("", (150, -DR), (150, 0), arrowprops=dict(arrowstyle="<->")); b.text(156, -DR / 2, fi(DR), fontsize=8, va="center")
b.annotate("", (150, 0), (150, top), arrowprops=dict(arrowstyle="<->")); b.text(156, top / 2, fi(top), fontsize=8, va="center")
b.text(-170, top + 6, f"drone height {fi(top + DR)} (no shift on any run)", fontsize=8)
b.text(-195, -150, "wheels sit at the tube, outboard of the drum:\ninner one geared and driving, outer one a sprung idler", fontsize=7, va="top")
b.set_xlim(-200, 200); b.set_ylim(-200, 215)

# ---------------- C: old vs new on the apply run ----------------
c = axs[2]
c.set_title("C. Apply (bottom) run, old vs new\nsame nip height", fontsize=11)
NIP = 306.8; ZB_OLD = 660.0; ZB_NEW = NIP + DR
for x0, zb, dz, col, lab in ((-120, ZB_OLD, -41.7 - 215.0, C["old"], "old (v14 / mini)"), (120, ZB_NEW, 0.0, C["new"], "new")):
    zd = zb + dz
    c.add_patch(Circle((x0, zd), DR, fc=col, alpha=0.25, ec=col, lw=1.5))
    c.add_patch(Circle((x0, zb), TUBE_R, fc=C["tube"], ec="k"))
    c.plot([x0 - 110, x0 + 110], [zb, zb], color=C["tube"], lw=3, zorder=0)
    if dz:
        c.plot([x0, x0], [zb - 41.7, zd], color=col, lw=2)
        c.plot([x0 - 40, x0 + 40], [zb - 41.7, zb - 41.7], color=col, lw=4)
        c.text(x0 + 8, zb - 60, "shaft 1.6\" off tube,\n8.5\" above drum", fontsize=7, color=col, va="top")
    c.text(x0, zb + 40, f"{lab}\ntube at {fi(zb)}", ha="center", fontsize=8.5, color=col)
c.plot([-260, 260], [NIP, NIP], color="k", lw=1); c.text(-255, NIP - 8, f"nip / part top {fi(NIP)} (unchanged)", fontsize=8, va="top")
c.annotate("", (230, ZB_NEW), (230, ZB_OLD), arrowprops=dict(arrowstyle="<->", color="k"))
c.text(236, (ZB_NEW + ZB_OLD) / 2, f"loop\n{fi(ZB_OLD - ZB_NEW)}\nlower", fontsize=8.5, va="center")
c.set_xlim(-270, 300); c.set_ylim(150, 760)

for x in axs:
    x.set_aspect("equal"); x.set_xticks([]); x.set_yticks([])
    for sp in x.spines.values(): sp.set_visible(False)
fig.suptitle("Mini drone v2: hang axle through the drum, on the tube centre line (2D check, not a model)", fontsize=14, y=0.99)
fig.text(0.5, 0.015, "Sizes are a first pass for checking. Hotend length sets the drone top. "
         "Inner wheel geared 1:1 off the shaft; the truck turning in bends adds a known wheel turn (firmware corrects it, belt lock re-registers).",
         ha="center", fontsize=9, color="#333")
plt.tight_layout(rect=(0, 0.03, 1, 0.95))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Pivot Through Drum - 2D.png")
plt.savefig(out, dpi=110); print(out, "top", round(top, 1), "height", round(top + DR, 1), "ZB new", ZB_NEW)
