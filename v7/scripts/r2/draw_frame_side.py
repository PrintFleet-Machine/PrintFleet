"""Side view (looking along X) of the v7 route v2 frame + flat shelf stack, 8 shelves. No drones/motors/tracks."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
UPR = (-625.0, -300.0, 300.0, 600.0, 900.0, 1225.0, 1525.0, 1850.0)
FT = (2350.0, 2400.0); Y0, Y1 = UPR[0] - 25, UPR[-1] + 25
Y_S, N, T = 1500.0, 8, 60.0            # stack centre, shelves, shelf thickness = pitch
FLOOR = 20.0                           # floor rail top: bottom shelf sits here
TRAVEL = 100.0                         # lift one pitch + 40 mm to slide the next shelf in underneath
stack_top = FLOOR + N * T
GUIDE = 700.0                          # guide height = stack top + travel + shoe/fork room (rounded)
steel, shelf, ink = "#5b6470", "#c98a3a", "#222"
fig, ax = plt.subplots(figsize=(13, 9), dpi=110)
def box(y0, y1, z0, z1, fc, ec=None, lw=0.8, a=1, zo=2):
    ax.add_patch(Rectangle((y0, z0), y1 - y0, z1 - z0, fc=fc, ec=ec or fc, lw=lw, alpha=a, zorder=zo))
# frame
for y in UPR: box(y - 25, y + 25, 0, FT[1], steel)
box(Y0, Y1, *FT, steel); box(Y0, Y1, 0, 50, steel)
for ya, yb in ((UPR[0], UPR[1]), (UPR[-2], UPR[-1])):
    ax.plot([ya, yb], [60, FT[0] - 20], color="#aab1ba", lw=2.5, zorder=0); ax.plot([yb, ya], [60, FT[0] - 20], color="#aab1ba", lw=2.5, zorder=0)
# floor rail (shelves roll on it from the print floor to the stack)
box(-300, Y_S + 300, 0, FLOOR, "#8a929c")
# stack guides (front/back) at Y_S +-95, up to GUIDE
for yg in (Y_S - 95, Y_S + 95): box(yg - 10, yg + 10, 0, GUIDE, "#8a929c")
box(Y_S - 125, Y_S + 125, GUIDE - 12, GUIDE + 12, "#8a929c")   # guide head / top tie
# shelves
for i in range(N):
    z = FLOOR + i * T
    box(Y_S - 300, Y_S + 300, z + 2, z + T - 2, "#f3dcb8", shelf, lw=1.2, zo=4)
    box(Y_S - 300, Y_S + 300, z + T - 32, z + T - 2, shelf, shelf, zo=4)       # 30 mm bed on top
# ghost: lifted position (stack raised by TRAVEL)
ax.add_patch(Rectangle((Y_S - 300, FLOOR + TRAVEL), 600, N * T, fc="none", ec="#c0392b", lw=1.4, ls="--", zorder=5))
# print-floor shelf position, dashed
ax.add_patch(Rectangle((-300, FLOOR), 600, T, fc="none", ec=shelf, lw=1.2, ls="--"))
ax.text(0, FLOOR + T + 25, "shelf in use\n(print floor)", ha="center", va="bottom", fontsize=9, color=shelf)
# dimensions
def dim_v(y, z0, z1, txt, side=1):
    ax.annotate("", (y, z0), (y, z1), arrowprops=dict(arrowstyle="<->", color=ink, lw=1))
    ax.text(y + side * 18, (z0 + z1) / 2, txt, ha="left" if side > 0 else "right", va="center", fontsize=10, color=ink)
def dim_h(z, y0, y1, txt):
    ax.annotate("", (y0, z), (y1, z), arrowprops=dict(arrowstyle="<->", color=ink, lw=1))
    ax.text((y0 + y1) / 2, z + 25, txt, ha="center", va="bottom", fontsize=10, color=ink)
dim_v(Y1 + 120, 0, FT[1], "2400 mm\noverall height")
dim_v(Y_S - 420, FLOOR, stack_top, f"8 shelves\n× 60 mm = {N*T:.0f} mm", side=-1)
dim_v(Y_S + 360, 0, GUIDE, f"stack guides\n≈ {GUIDE:.0f} mm")
dim_v(Y_S + 650, stack_top, stack_top + TRAVEL, "lift +100 mm\n(slide next\nshelf under)", side=1)
dim_h(-140, Y0, Y1, f"{Y1 - Y0:.0f} mm frame length")
dim_h(GUIDE + 200, Y_S - 300, Y_S + 300, "600 mm shelf")
ax.text(Y_S, GUIDE + 40, "dashed red = stack lifted", ha="center", fontsize=9, color="#c0392b")
ax.text((Y0 + Y1) / 2, FT[1] + 70, "Conveyor Tower v7 (route v2): side view, frame + shelf stack only", ha="center", fontsize=13, weight="bold")
ax.text((Y0 + Y1) / 2, -330, "Light grey X braces are on the outside of the side frame, clear of the shelves.", ha="center", fontsize=9, color="#777")
ax.text(Y0, -400, "Front (print end) ←", fontsize=10, color="#555"); ax.text(Y1, -400, "→ Back (stack, refill, service)", ha="right", fontsize=10, color="#555")
ax.set_xlim(Y0 - 200, Y1 + 480); ax.set_ylim(-460, FT[1] + 160); ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout(); plt.savefig("V7 Frame + Shelf Stack side view.png", facecolor="white")
print("ok", stack_top, GUIDE)
