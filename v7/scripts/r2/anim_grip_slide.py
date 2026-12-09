"""3-view orthographic animation of the sliding-grip engage/release, triggered by the print screw.

Third-angle layout: top view above the front view, side view to the right of the front view.
X = along the drum/shaft, Y = print travel, Z = up. Units mm.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from matplotlib.animation import FuncAnimation, PillowWriter

OUT = r"C:/Users/USER/Documents/SolidCraft Projects/3D Print Fleet/v7/V7 Grip slide release.gif"

R = 95            # drum radius
ZS = 125          # shaft height above drum axis (between the heads)
TX = 650          # tube X
TR = 11.7         # tube radius (3/4" EMT)
WR, IR = 30, 15   # drive wheel, idler radius
L = 500           # print stretch (shortened for the picture)
HANG = 515        # hanger / screw X
SCR_Z, SCR_R = -205, 25
FOL_Z = -180      # support roller centre (sits on the screw)
W_OUT, W_IN = 650, 585   # grip (wheel) X when gripping / released
SHAFT_END = 630
OFF = WR + TR             # shaft Y minus tube Y
IDY = -(OFF + TR + IR)    # idler Y relative to the shaft
IDZ = 45
HEAD_A = 20               # heads at +/-20 deg from top
PIN_DY = -30              # trigger pin behind the roller

TUBE = "#9aa1a9"; WHEEL = "#3b6fb6"; IDL = "#86a9dc"; PLATE = "#c98a2b"
DRUM = "#e3e7ec"; HEAD = "#b36b2a"; TRIG = "#c0392b"; GRN = "#2a7a3a"; ORG = "#d9822b"

N = 150


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return 0.5 - 0.5 * np.cos(np.pi * u)


def bump(u):  # follower-pin lift during a bump pass, u in 0..1
    return 14 * np.sin(np.pi * min(max(u / 0.35, 0), 1)) if u < 0.35 else 0.0


def state(f):
    s = dict(ys=OFF, zd=0.0, w=W_OUT, idopen=0.0, pin=0.0, grip="OUT", sp=0.0, step=0)
    if f < 26:
        s["zd"] = 260 * (1 - ease(f / 26)); s["step"] = 0
    elif f < 32:
        s["step"] = 0
    elif f < 54:
        u = (f - 32) / 22
        s["sp"] = 50 * u; s["pin"] = bump(u); s["step"] = 1
        if u > 0.17: s["grip"] = "IN"
        s["w"] = W_OUT - (W_OUT - W_IN) * ease((u - 0.3) / 0.7)
        s["idopen"] = 7 if u > 0.2 else 0
    elif f < 92:
        u = ease((f - 54) / 38)
        s["ys"] = OFF + L * u; s["sp"] = 50 + L * u; s["w"] = W_IN; s["grip"] = "IN"; s["step"] = 2
        s["idopen"] = 7
    elif f < 98:
        s["ys"] = OFF + L; s["sp"] = 50 + L; s["w"] = W_IN; s["grip"] = "IN"; s["step"] = 3; s["idopen"] = 7
    elif f < 122:
        u = (f - 98) / 24
        s["ys"] = OFF + L; s["sp"] = 50 + L + 50 * u; s["pin"] = bump(u); s["step"] = 3
        s["grip"] = "OUT" if u > 0.17 else "IN"
        s["w"] = W_IN + (W_OUT - W_IN) * ease((u - 0.3) / 0.6)
        s["idopen"] = 0 if u > 0.92 else 7
    else:
        u = (f - 122) / 22
        s["ys"] = OFF + L; s["sp"] = 100 + L; s["zd"] = 260 * ease(u); s["step"] = 4
    return s


STEPS = [
    "0  Drone drives DOWN the Down 2 tube.\n    Grips OUT = gripping. Roller lands\n    in the screw groove (screw at home).",
    "1  Screw turns: a bump in the groove floor\n    lifts the trigger pin -> push-push toggle\n    flips -> both grips slide IN along the\n    hex shaft, off the tube. RELEASED.",
    "2  Screw carries the drone along Y.\n    Everything is inboard of the tubes,\n    so it passes any tube. Heads print.",
    "3  Exit dwell: drone parked, lined up with\n    the lift tube. Screw keeps turning: bump\n    -> toggle flips -> grips spread OUT onto\n    the lift tube; idlers snap closed.\n    Microswitch confirms 'gripped'.",
    "4  Drone motor drives UP the lift tube;\n    the roller lifts out of the open-top\n    groove.",
]

fig = plt.figure(figsize=(13.2, 9.6), dpi=72)
gs = fig.add_gridspec(2, 2, width_ratios=[1520, 980], height_ratios=[900, 760],
                      left=0.03, right=0.99, top=0.95, bottom=0.03, wspace=0.08, hspace=0.12)
ax_t = fig.add_subplot(gs[0, 0]); ax_c = fig.add_subplot(gs[0, 1])
ax_f = fig.add_subplot(gs[1, 0]); ax_s = fig.add_subplot(gs[1, 1])
fig.suptitle("Sliding grips: the print screw releases the drone at the entry and re-grips it at the exit",
             fontsize=13, fontweight="bold")


def rect(ax, x0, y0, w, h, **kw):
    ax.add_patch(Rectangle((x0, y0), w, h, **kw))


def setup(ax, title, xl, yl):
    ax.cla(); ax.set_aspect("equal"); ax.set_xlim(*xl); ax.set_ylim(*yl)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_color("#bbb")
    ax.set_title(title, fontsize=10, loc="left")


def grip_col(s):
    return GRN if s["grip"] == "OUT" else ORG


def draw_front(s):
    ax = ax_f
    setup(ax, "FRONT view (looking along the travel, Y)", (-760, 760), (-290, 470))
    for sx in (-1, 1):
        rect(ax, sx * TX - TR, -290, 2 * TR, 760, fc=TUBE, ec="none", zorder=1)
        ax.add_patch(Circle((sx * HANG, SCR_Z), SCR_R, fc="#cfd3d8", ec="#666", zorder=2))
    ax.text(TX, 455, "tubes (Down 2 in front,\nlift tube behind)", ha="center", va="top", fontsize=7.5)
    ax.text(HANG, SCR_Z - 40, "print screw", ha="center", va="top", fontsize=7.5)
    zd, w = s["zd"], s["w"]
    rect(ax, -480, -R + zd, 960, 2 * R, fc=DRUM, ec="k", lw=0.8, zorder=3)
    ax.text(0, zd - 20, "hollow drum", ha="center", fontsize=8, zorder=4)
    for hx in (-210, 140):
        rect(ax, hx, R - 5 + zd, 60, 75, fc=HEAD, ec="k", lw=0.6, zorder=4)
    ax.plot([-SHAFT_END, SHAFT_END], [ZS + zd] * 2, color="#333", lw=3, zorder=6)
    rect(ax, 410, ZS + 8 + zd, 70, 38, fc="#444", ec="k", zorder=6)
    ax.text(445, ZS + 52 + zd, "worm motor", ha="center", fontsize=7, zorder=6)
    gc = grip_col(s)
    for sx in (-1, 1):
        ax.plot([sx * HANG] * 2, [ZS + zd, FOL_Z + 12 + zd], color="#666", lw=2.5, zorder=5)
        ax.add_patch(Circle((sx * HANG, FOL_Z + zd), 10, fc="#555", ec="k", zorder=6))
        # trigger rod + toggle
        px = sx * (HANG + 14)
        ax.plot([px, px], [FOL_Z - 8 + zd + s["pin"], 40 + zd + s["pin"]], color=TRIG, lw=2, zorder=6)
        rect(ax, px - 14 if sx > 0 else px - 14, 40 + zd, 28, 26, fc=gc, ec="k", zorder=7)
        # hub sleeve, fork arm, wheel, idlers, web
        hx0, hx1 = (w - 65, w + 10)
        if sx < 0: hx0, hx1 = -hx1, -hx0
        rect(ax, hx0, ZS - 8 + zd, hx1 - hx0, 16, fc="#888", ec="k", lw=0.6, zorder=7)
        ax.plot([px, sx * (w - 45)], [66 + zd, ZS - 8 + zd], color=gc, lw=2, zorder=7)
        rect(ax, sx * w - 10, ZS - WR + zd, 20, 2 * WR, fc=WHEEL, ec="k", zorder=8)
        for dz in (-IDZ, IDZ):
            rect(ax, sx * w - 7, ZS + dz - IR + zd, 14, 2 * IR, fc=IDL, ec="k", lw=0.6, zorder=8)
        rect(ax, sx * (w - 22) - 4, ZS - 62 + zd, 8, 124, fc=PLATE, ec="k", lw=0.5, zorder=7)
    ax.text(-HANG - 60, 53 + zd, "toggle", ha="right", va="center", fontsize=7.5, zorder=8)
    ax.text(-HANG - 60, FOL_Z - 30 + zd + 70, "trigger rod", ha="right", va="center", fontsize=7.5, color=TRIG, zorder=8)
    ax.annotate("", xy=(W_IN - 30, ZS + 95 + zd), xytext=(W_OUT + 30, ZS + 95 + zd),
                arrowprops=dict(arrowstyle="<->", color="#777"), zorder=8)
    ax.text((W_IN + W_OUT) / 2, ZS + 105 + zd, "grip slides ~65 mm", ha="center", fontsize=7.5, color="#555", zorder=8)


def draw_side(s):
    ax = ax_s
    setup(ax, "SIDE view (looking along X)", (-200, 780), (-290, 470))
    for ty, lab in ((0, "Down 2\ntube"), (L, "lift\ntube")):
        rect(ax, ty - TR, -290, 2 * TR, 760, fc=TUBE, ec="none", zorder=1)
        ax.text(ty, 455, lab, ha="center", va="top", fontsize=7.5)
    y0, y1 = -120, L + OFF + 150
    rect(ax, y0, SCR_Z - SCR_R, y1 - y0, 2 * SCR_R, fc="#cfd3d8", ec="#666", zorder=2)
    for k in range(-2, 40):
        yy = y0 + ((k * 50 + s["sp"]) % 2100) - 50
        if y0 <= yy <= y1 - 18:
            ax.plot([yy, yy + 18], [SCR_Z - SCR_R, SCR_Z + SCR_R], color="#888", lw=1.2, zorder=3)
    for by in (OFF + PIN_DY, L + OFF + PIN_DY):
        ax.add_patch(Polygon([[by - 12, SCR_Z + SCR_R], [by + 12, SCR_Z + SCR_R], [by, SCR_Z + SCR_R + 10]],
                             fc=ORG, ec="k", lw=0.5, zorder=4))
    ax.text(OFF + PIN_DY, SCR_Z - SCR_R - 8, "bump", ha="center", va="top", fontsize=7, color=ORG)
    ax.text(L + OFF + PIN_DY, SCR_Z - SCR_R - 8, "bump\n(exit dwell)", ha="center", va="top", fontsize=7, color=ORG)
    ax.text(y1 - 5, SCR_Z, "screw", ha="right", va="center", fontsize=7)
    ys, zd = s["ys"], s["zd"]
    ax.add_patch(Circle((ys, zd), R, fc=DRUM, ec="k", lw=0.8, zorder=5))
    for a in (90 - HEAD_A, 90 + HEAD_A):
        t = np.radians(a); n = np.array([np.cos(t), np.sin(t)]); p = np.array([-n[1], n[0]])
        c = np.array([ys, zd]) + n * (R + 8)
        pts = [c + p * 20, c - p * 20, c - p * 20 + n * 70, c + p * 20 + n * 70]
        ax.add_patch(Polygon(pts, fc=HEAD, ec="k", lw=0.6, zorder=6))
    ax.plot([ys, ys], [ZS + zd, FOL_Z + zd], color="#666", lw=2, alpha=0.5, zorder=6)
    ax.add_patch(Circle((ys, FOL_Z + zd), 10, fc="#555", ec="k", zorder=7))
    py = ys + PIN_DY
    ax.plot([py, py], [SCR_Z + SCR_R + 2 + zd + s["pin"], 55 + zd + s["pin"]], color=TRIG, lw=2, zorder=7)
    gc = grip_col(s)
    rect(ax, py - 14, 50 + zd, 28, 24, fc=gc, ec="k", zorder=8)
    al = 1.0 if s["grip"] == "OUT" and s["w"] > W_OUT - 5 else 0.45
    ax.add_patch(Circle((ys, ZS + zd), WR, fc=WHEEL, ec="k", alpha=al, zorder=8))
    for dz in (-IDZ, IDZ):
        ax.add_patch(Circle((ys + IDY - s["idopen"], ZS + dz + zd), IR, fc=IDL, ec="k", alpha=al, zorder=8))
    ax.add_patch(Circle((ys, ZS + zd), 6, fc="#222", zorder=9))
    ax.text(ys + 40, ZS + 40 + zd, "shaft between\nthe heads", fontsize=7, zorder=9)


def draw_top(s):
    ax = ax_t
    setup(ax, "TOP view", (-760, 760), (-200, 700))
    ys, w = s["ys"], s["w"]
    for sx in (-1, 1):
        rect(ax, sx * HANG - SCR_R, -120, 2 * SCR_R, L + OFF + 270, fc="#cfd3d8", ec="#666", zorder=1)
        for ty in (0, L):
            ax.add_patch(Circle((sx * TX, ty), TR, fc=TUBE, ec="k", zorder=2))
    ax.text(TX + 22, 0, "Down 2 tube", va="center", fontsize=7.5)
    ax.text(TX + 22, L, "lift tube", va="center", fontsize=7.5)
    ax.annotate("", xy=(-700, 450), xytext=(-700, 150), arrowprops=dict(arrowstyle="->", color="#777"))
    ax.text(-690, 300, "screw\ncarries\ndrone", fontsize=7.5, color="#555", va="center")
    rect(ax, -480, ys - R, 960, 2 * R, fc=DRUM, ec="k", lw=0.8, zorder=3)
    rect(ax, -210, ys + 28, 60, 45, fc=HEAD, ec="k", lw=0.6, zorder=4)
    rect(ax, 140, ys - 73, 60, 45, fc=HEAD, ec="k", lw=0.6, zorder=4)
    ax.plot([-SHAFT_END, SHAFT_END], [ys, ys], color="#333", lw=3, zorder=5)
    gc = grip_col(s)
    for sx in (-1, 1):
        ax.add_patch(Circle((sx * HANG, ys), 9, fc="#555", ec="k", zorder=6))
        rect(ax, sx * (HANG + 14) - 14, ys - 12, 28, 24, fc=gc, ec="k", zorder=6)
        hx0, hx1 = (w - 65, w + 10)
        if sx < 0: hx0, hx1 = -hx1, -hx0
        rect(ax, hx0, ys - 8, hx1 - hx0, 16, fc="#888", ec="k", lw=0.6, zorder=6)
        rect(ax, sx * w - 10, ys - WR, 20, 2 * WR, fc=WHEEL, ec="k", zorder=7)
        iy = ys + IDY - s["idopen"]
        rect(ax, sx * w - 7, iy - IR, 14, 2 * IR, fc=IDL, ec="k", lw=0.6, zorder=7)
        wx = sx * (w - 22)
        rect(ax, wx - 4, iy - 6, 8, ys - iy + 6, fc=PLATE, ec="k", lw=0.5, zorder=6)
        x_a, x_b = sorted([wx, sx * w])
        rect(ax, x_a, iy - 4, x_b - x_a, 8, fc=PLATE, ec="k", lw=0.5, zorder=6)
    ax.text(w + 40, ys + 45, "grip opening faces OUT", fontsize=7, color="#555", zorder=8)


def draw_caption(s):
    ax = ax_c
    ax.cla(); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.text(0.0, 0.99, "What happens", fontsize=11, fontweight="bold", va="top")
    y = 0.91
    for i, t in enumerate(STEPS):
        cur = (i == s["step"])
        ax.text(0.0, y, t, fontsize=8.6 if cur else 8, va="top", family="monospace",
                color="k" if cur else "#aaa", fontweight="bold" if cur else "normal")
        y -= 0.06 + 0.042 * t.count("\n")
    gc = grip_col(s)
    rect(ax, 0.0, 0.11, 0.05, 0.05, fc=gc, ec="k", transform=ax.transAxes)
    ax.text(0.07, 0.135, "grips " + ("OUT = gripping the tube" if s["grip"] == "OUT" else "IN = released, clear of the tubes"),
            fontsize=9.5, va="center", color=gc, fontweight="bold")
    ax.text(0.0, 0.0, "Both screws have their bumps at the same place, so both ends flip together.\n"
            "Trigger pin travel exaggerated; print stretch shortened.", fontsize=7, va="bottom", color="#666")


def frame(f):
    s = state(f)
    draw_top(s); draw_front(s); draw_side(s); draw_caption(s)
    return []


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        for f in map(int, sys.argv[1:]):
            frame(f); fig.savefig(OUT.replace(".gif", f"_f{f}.png"))
        print("frames saved")
    else:
        anim = FuncAnimation(fig, frame, frames=N, blit=False)
        anim.save(OUT, writer=PillowWriter(fps=10))
        print("saved", OUT)
