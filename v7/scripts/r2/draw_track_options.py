"""Explainer sheet: T-slot vs V-slot, drone corner on a V-slot rail, DIY curves, DIY switches."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle, Wedge

OUT = r"C:/Users/USER/Documents/SolidCraft Projects/3D Print Fleet/v7/V7 Track options - T-slot vs V-slot.png"
AL, ALE = "#cfd4db", "#56606e"      # aluminium fill / edge
WH, BELT, ACC, PR = "#3b6fb6", "#222222", "#c8432a", "#e8a33d"  # wheel, belt, red notes, printed part


def slot(c, kind):
    if kind == "T":
        return [(c-3, 0), (c-3, -1.8), (c-5.5, -1.8), (c-5.5, -3.8), (c-3, -5.8),
                (c+3, -5.8), (c+5.5, -3.8), (c+5.5, -1.8), (c+3, -1.8), (c+3, 0)]
    return [(c-5.7, 0), (c-3.1, -2.6), (c-3.1, -3.4), (c-5.8, -3.4), (c-5.8, -5.0), (c-3, -6.5),
            (c+3, -6.5), (c+5.8, -5.0), (c+5.8, -3.4), (c+3.1, -3.4), (c+3.1, -2.6), (c+5.7, 0)]


def side(L, kind):
    cs = [0] if L == 20 else [-10, 10]
    pts = [(-L/2, 0)]
    for c in cs:
        pts += slot(c, kind)
    return pts  # last corner comes from the next side


def profile(ax, kind, cx, cy, W=20, H=20):
    out = []
    for lx, ly in side(W, kind):  out.append((lx, H/2 + ly))
    for lx, ly in side(H, kind):  out.append((W/2 + ly, -lx))
    for lx, ly in side(W, kind):  out.append((-lx, -H/2 - ly))
    for lx, ly in side(H, kind):  out.append((-W/2 - ly, lx))
    out = [(cx + x, cy + y) for x, y in out]
    ax.add_patch(Polygon(out, closed=True, fc=AL, ec=ALE, lw=1.2, zorder=2))
    for i in range(int(W // 20)):
        for j in range(int(H // 20)):
            ax.add_patch(Circle((cx - W/2 + 10 + 20*i, cy - H/2 + 10 + 20*j), 2.1, fc="white", ec=ALE, lw=0.8, zorder=3))


def zigzag(ax, x0, x1, y, n=7, amp=2.5, **kw):
    xs = np.linspace(x0, x1, 2*n + 1)
    ys = [y] + [y + (amp if k % 2 else -amp) for k in range(1, 2*n)] + [y]
    ax.plot(xs, ys, **kw)


def arrow(ax, a, b, color=ACC, lw=1.6):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw), zorder=9)


fig, axs = plt.subplots(2, 2, figsize=(15, 10.6), dpi=100)
fig.suptitle("V7 track: T-slot vs V-slot, curves and switches (DIY, no laser cutting)", fontsize=15, weight="bold", y=0.985)
for a in axs.flat:
    a.set_aspect("equal"); a.axis("off")

# ---------------- Panel 1: T-slot vs V-slot cross sections ----------------
ax = axs[0, 0]
ax.set_title("1. Same extrusion family, different slot opening (2020 cross-sections)", fontsize=11, loc="left")
profile(ax, "T", -28, 0)
profile(ax, "V", 28, 0)
# T-slot: T-nut + bolt + bracket
ax.add_patch(Rectangle((-28-5, 4.4), 10, 3.4, fc="#8a8f96", ec="k", lw=0.8, zorder=4))
ax.add_patch(Rectangle((-28-1.5, 4.4), 3, 11, fc="#8a8f96", ec="k", lw=0.8, zorder=4))
ax.add_patch(Rectangle((-28-13, 10), 26, 3, fc="#b9a37a", ec="k", lw=0.8, zorder=4))
ax.add_patch(Rectangle((-28-3.5, 13), 7, 3, fc="#8a8f96", ec="k", lw=0.8, zorder=4))
ax.text(-28, -19, "T-SLOT\nplain T groove: T-nuts + bolts\nfor FRAME joints only.\nWheels can't roll on it.", ha="center", va="top", fontsize=9)
ax.text(-28, 19, "bracket on T-nut", ha="center", fontsize=8, color="#555")
# V-slot: V-wheel seated in the top groove
cx = 28
wheel = [(cx-3.7, 8.2), (cx+3.7, 8.2), (cx+6.1, 10.6), (cx+5, 11.6), (cx+5, 31), (cx-5, 31), (cx-5, 11.6), (cx-6.1, 10.6)]
ax.add_patch(Polygon(wheel, closed=True, fc=WH, ec="k", lw=0.8, alpha=0.85, zorder=4))
ax.plot([cx-7, cx+7], [20, 20], "k--", lw=0.8, zorder=5)
ax.text(cx+8, 20, "axle", fontsize=8, va="center")
ax.text(cx, 33, "V-wheel (24 mm), cut-away", ha="center", fontsize=8, color=WH)
ax.text(28, -19, "V-SLOT\n45° V groove = built-in rail.\nV-wheels roll in it AND it still\ntakes the same T-nuts/brackets.", ha="center", va="top", fontsize=9)
ax.text(0, -46, "Verdict: buy V-slot for everything (frame + track). One profile, one bulk order,\n"
        "the same brackets and T-nuts. Use plain T-slot only if it's much cheaper for pure frame pieces.",
        ha="center", va="top", fontsize=9.5, weight="bold", color="#1d3f73")
ax.set_xlim(-60, 60); ax.set_ylim(-60, 38)

# ---------------- Panel 2: drone corner on a V-slot 2040 rail ----------------
ax = axs[0, 1]
ax.set_title("2. Drone corner on the rail (top view, looking down a vertical column)", fontsize=11, loc="left")
profile(ax, "V", 0, 0, W=20, H=40)
ax.text(0, -24, "V-slot 2040 rail\n(track column)", ha="center", va="top", fontsize=8.5)
# V-wheel in upper right-face groove (centre y=10)
vw = [(8.2, 6.3), (10.6, 3.9), (11.6, 5), (34, 5), (34, 15), (11.6, 15), (10.6, 16.1), (8.2, 13.7)]
ax.add_patch(Polygon(vw, closed=True, fc=WH, ec="k", lw=0.8, alpha=0.85, zorder=4))
ax.plot([22, 22], [2, 18], "k--", lw=0.8, zorder=5)
ax.text(36, 11, "V-wheel rides\nin the groove", fontsize=8, va="center", color=WH)
# belt on the lower half of the face, pulley meshing it
ax.add_patch(Rectangle((10, -13.5), 1.6, 7, fc=BELT, ec=BELT, zorder=4))
for yy in np.linspace(-13, -7, 5):
    ax.plot([11.6, 12.4], [yy, yy], color=BELT, lw=1.2, zorder=4)
ax.add_patch(Rectangle((12.4, -14), 12.7, 8, fc="#9aa3ad", ec="k", lw=0.8, zorder=4))
ax.add_patch(Rectangle((12.4, -15.2), 12.7, 1.2, fc="#6d7580", ec="k", lw=0.6, zorder=4))
ax.add_patch(Rectangle((12.4, -6), 12.7, 1.2, fc="#6d7580", ec="k", lw=0.6, zorder=4))
ax.add_patch(Rectangle((25.1, -14), 11, 8, fc="#444", ec="k", lw=0.8, zorder=4))
ax.text(40, -10, "GT2 pulley + drive motor\nmesh a GT2 belt clamped\nalong the rail = the 'rack'", fontsize=8, va="center")
# spring block outline
ax.add_patch(Rectangle((7.5, -19), 30, 38, fill=False, ec=PR, lw=2, ls="--", zorder=6))
ax.text(22.5, 20.5, "spring block (one per corner)", ha="center", fontsize=8.5, color="#a8650a")
# drone body + spring
ax.add_patch(Rectangle((100, -22), 14, 44, fc="#e9ecef", ec="k", lw=1, zorder=2))
ax.text(107, 0, "drone\nframe", ha="center", va="center", fontsize=8.5, rotation=90)
zigzag(ax, 37.5, 100, 0, n=7, amp=3, color="k", lw=1.2, zorder=5)
ax.plot([37.5, 100], [-17, -17], color="#777", lw=1, zorder=1)
ax.plot([37.5, 100], [17, 17], color="#777", lw=1, zorder=1)
ax.text(70, -21, "slide guides (X only)", ha="center", fontsize=7.5, color="#555")
arrow(ax, (88, 6), (68, 6))
ax.text(78, 9, "spring pushes IN\n= engaged", ha="center", fontsize=8, color=ACC)
arrow(ax, (50, -32), (80, -32), color="#2a7a3a")
ax.text(65, -36, "print-rack wedge pushes block toward drone\n= wheel AND pulley leave the rail together\n(no clutch, no actuator)",
        ha="center", va="top", fontsize=8, color="#2a7a3a")
ax.set_xlim(-25, 122); ax.set_ylim(-52, 26)

# ---------------- Panel 3: curves ----------------
ax = axs[1, 0]
ax.set_title("3. Corners / U-turns: no cheap off-the-shelf curved V-slot exists", fontsize=11, loc="left")


def corner(ax, ox, kind):
    # straight in along +x, 90° turn up; band 20 wide, centre radius 60
    if kind == "tube":
        th = np.linspace(-np.pi/2, 0, 40)
        ax.plot([ox, ox+60], [0, 0], color="#7d858f", lw=7, solid_capstyle="butt")
        ax.plot(ox+60 + 60*np.cos(th), 60 + 60*np.sin(th), color="#5b6470", lw=7)
        ax.plot([ox+120, ox+120], [60, 120], color="#7d858f", lw=7, solid_capstyle="butt")
        for (x, y) in [(ox+30, 9), (ox+30, -9)]:
            ax.add_patch(Circle((x, y), 6, fc=WH, ec="k", lw=0.8, zorder=5))
        ax.text(ox+30, 18, "U-groove wheels\npinch the tube", ha="center", va="bottom", fontsize=7.5, color=WH)
        return
    ax.add_patch(Rectangle((ox, -10), 60, 20, fc=AL, ec=ALE, lw=1))
    ax.add_patch(Rectangle((ox+110, 60), 20, 60, fc=AL, ec=ALE, lw=1))
    col = PR if kind == "print" else "#aeb5be"
    ax.add_patch(Wedge((ox+60, 60), 70, 270, 360, width=20, fc=col, ec="k", lw=1))
    th = np.linspace(-np.pi/2, 0, 40)
    ax.plot(ox+60 + 60*np.cos(th), 60 + 60*np.sin(th), color="k", lw=0.6, ls=":")
    ax.plot([ox, ox+60], [0, 0], color="k", lw=0.6, ls=":")
    ax.plot([ox+120, ox+120], [60, 120], color="k", lw=0.6, ls=":")


corner(ax, 0, "print")
corner(ax, 230, "tube")
corner(ax, 460, "bent")
ax.text(65, -40, "A. 3D-PRINTED CURVE\n(recommended)\nV-groove + belt channel,\nT-nuts to rail ends.\nCost: filament.",
        ha="center", va="top", fontsize=8.5, weight="bold", color="#8a5306")
ax.text(295, -40, "B. EMT CONDUIT + ELBOW\nfactory 90° elbow ~$5.\nCheap, but a second\ntrack system.",
        ha="center", va="top", fontsize=8.5)
ax.text(525, -40, "C. BENT 2020 (Misumi)\nR ≥ 140 mm, slot narrows\nat the bend. Quote-only;\nindustrial track: more.",
        ha="center", va="top", fontsize=8.5)
ax.text(295, 140, "printed parts go where curves are; everything straight is V-slot", ha="center", fontsize=9, style="italic")
ax.set_xlim(-30, 620); ax.set_ylim(-95, 150)

# ---------------- Panel 4: switches ----------------
ax = axs[1, 1]
ax.set_title("4. Switches: a short moving rail piece (railroad 'points')", fontsize=11, loc="left")
R = dict(color="#7d858f", lw=8, solid_capstyle="butt")
# Active switch
ax.plot([0, 60], [0, 0], **R)
ax.plot([125, 200], [0, 0], **R)
ax.plot([125, 200], [32, 75], **R)
ax.plot([60, 125], [0, 0], color=PR, lw=8, solid_capstyle="butt", zorder=4)
ax.plot([60, 125], [0, 32], color=PR, lw=8, solid_capstyle="butt", alpha=0.35, zorder=3, ls=(0, (2, 1)))
ax.add_patch(Circle((60, 0), 4, fc="k", zorder=6))
ax.text(60, -10, "pivot", ha="center", va="top", fontsize=8)
ax.add_patch(Rectangle((140, -42), 22, 14, fc="#444", ec="k", zorder=5))
ax.text(151, -46, "servo / small linear actuator", ha="center", va="top", fontsize=8)
ax.plot([151, 118], [-28, -3], color="k", lw=1.4, zorder=5)
ax.text(0, 132, "ACTIVE switch (refill / service)", fontsize=10, weight="bold")
ax.text(0, 122, "Tongue = V-slot offcut or printed piece\non a pivot; one actuator swings it.\n2 rails per drone → 2 tongues, 1 link,\nstill one actuator.", fontsize=8.5, va="top")
ax.text(205, 0, "main line", fontsize=8, va="center")
ax.text(205, 75, "to refill", fontsize=8, va="center")
# Passive join
ox = 275
ax.plot([ox, ox+60], [0, 0], **R)
ax.plot([ox, ox+60], [75, 32], **R)
ax.plot([ox+125, ox+200], [0, 0], **R)
ax.plot([ox+60, ox+125], [0, 0], color=PR, lw=8, solid_capstyle="butt", zorder=4)
ax.add_patch(Circle((ox+125, 0), 4, fc="k", zorder=6))
ax.plot([ox+60, ox+125], [32, 0], color=PR, lw=8, solid_capstyle="butt", alpha=0.35, zorder=3, ls=(0, (2, 1)))
xs = np.full(9, ox+85.0); ys = np.linspace(-6, -36, 9); xs[1::2] += 4; xs[2::2] -= 4
ax.plot(xs, ys, color="k", lw=1.2)
ax.text(ox+95, -38, "light spring holds the\ntongue on the main line", fontsize=8, va="top")
arrow(ax, (ox+30, 60), (ox+55, 40), color="#2a7a3a")
ax.text(ox, 132, "PASSIVE join (one-way return)", fontsize=10, weight="bold")
ax.text(ox, 122, "Drone off the branch pushes the tongue\nover with its wheels; the spring snaps\nit back (railroad spring switch). No motor.", fontsize=8.5, va="top")
ax.text(ox-2, -70, "Watch item: belt teeth phase across every gap → printed tongues get a short\ntapered belt lead-in; the spring block lets the pulley give a few mm.",
        fontsize=8.5, color=ACC, va="top")
ax.set_xlim(-10, 490); ax.set_ylim(-95, 140)

plt.tight_layout(rect=(0, 0, 1, 0.965))
fig.savefig(OUT, facecolor="white")
print("saved", OUT)
