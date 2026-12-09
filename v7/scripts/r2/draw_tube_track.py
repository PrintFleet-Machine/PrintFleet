"""Explainer sheet: single EMT tube per side, hanging cross-shaft drone, 3-wheel grip, swing lock, sliding switch."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle, FancyBboxPatch

OUT = r"C:/Users/USER/Documents/SolidCraft Projects/3D Print Fleet/v7/V7 Track - EMT tube grip and swing lock.png"
TUBE, TUBE_E = "#9aa1a9", "#4f5660"
WH, IDL, ACC, GRN, PR = "#3b6fb6", "#7fa6dc", "#c8432a", "#2a7a3a", "#e8a33d"


def zigzag(ax, p0, p1, n=6, amp=4, **kw):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0; L = np.linalg.norm(d); u = d / L; nrm = np.array([-u[1], u[0]])
    pts = [p0]
    for k in range(1, 2*n):
        pts.append(p0 + u * L * k / (2*n) + nrm * (amp if k % 2 else -amp))
    pts.append(p1)
    pts = np.array(pts); ax.plot(pts[:, 0], pts[:, 1], **kw)


def arrow(ax, a, b, color=ACC, lw=1.6):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw), zorder=9)


fig, axs = plt.subplots(2, 2, figsize=(15, 11), dpi=100)
fig.suptitle("V7 track: one EMT tube per side, one motor per drone, swing lock (2026-12-03)", fontsize=15, weight="bold", y=0.985)
for a in axs.flat:
    a.set_aspect("equal"); a.axis("off")

# ---------- Panel 1: front view of a drone between its two tubes ----------
ax = axs[0, 0]
ax.set_title("1. Front view: drone hangs from ONE cross shaft between two tubes", fontsize=11, loc="left")
for x in (-650, 650):
    ax.add_patch(Rectangle((x - 11.7, -420), 23.4, 840, fc=TUBE, ec=TUBE_E, lw=1, zorder=1))
    ax.add_patch(Rectangle((x - 14, -32), 28, 64, fc=WH, ec="k", lw=0.8, alpha=0.9, zorder=4))
ax.text(-650, 440, "EMT tube\n(left)", ha="center", fontsize=8.5)
ax.text(650, 440, "EMT tube\n(right, same bend)", ha="center", fontsize=8.5)
ax.plot([-650, 650], [0, 0], color="#333", lw=4, zorder=3)
ax.add_patch(Rectangle((-60, 10), 120, 70, fc="#444", ec="k", zorder=5))
ax.text(0, 95, "1 worm gearmotor (self-locking)", ha="center", fontsize=8.5)
ax.text(-330, 18, "cross shaft = drive axle = hanging pivot", ha="center", fontsize=8.5)
for x in (-560, 560):
    ax.plot([x, x], [0, -290], color="#666", lw=2.5, zorder=2)
ax.add_patch(Rectangle((-500, -275), 1000, 190, fc="#e3e7ec", ec="k", lw=1, zorder=2))
ax.text(0, -235, "hollow drum (1 m long)", ha="center", va="center", fontsize=9)
ax.plot([-540, 540], [-60, -60], color="#888", lw=2, zorder=2)
for x in (-200, 150):
    ax.add_patch(Rectangle((x, -82), 50, 50, fc="#b36b2a", ec="k", zorder=3))
ax.text(330, -48, "heads on X slides", fontsize=8)
ax.plot(0, -150, marker="o", ms=10, mfc="white", mec="k", zorder=6)
ax.plot(0, -150, marker="+", ms=10, color="k", zorder=7)
ax.annotate("", xy=(0, -150), xytext=(0, -2), arrowprops=dict(arrowstyle="<->", color=ACC, lw=1.3), zorder=8)
ax.text(-15, -170, "pivot to centre of gravity\n100-200 mm", ha="right", fontsize=8, color=ACC)
ax.text(615, -32 - 55, "grip\n(panel 2)", ha="right", va="top", fontsize=8, color=WH)
ax.text(0, -330, "Both drive wheels sit on one shaft and the two tubes are identical bends,\n"
        "so both sides always travel the same distance at the same speed.\n"
        "Loaded drone about 6-8.5 kg; empty about 4-6 kg.", ha="center", va="top", fontsize=9)
ax.set_xlim(-720, 720); ax.set_ylim(-470, 500)

# ---------- Panel 2: the grip, side view ----------
ax = axs[0, 1]
ax.set_title("2. Grip, side view (one per side): 3 wheels on one tube", fontsize=11, loc="left")
ax.add_patch(Rectangle((-11.7, -160), 23.4, 320, fc=TUBE, ec=TUBE_E, lw=1, zorder=1))
ax.text(0, -172, "EMT tube", ha="center", va="top", fontsize=8.5)
# grip plate (C shape, open toward +y)
plate = [(-90, -75), (-90, 120), (60, 120), (60, 95), (-25, 95), (-25, -50), (-5, -50), (-5, -75)]
ax.add_patch(Polygon(plate, closed=True, fc="#f4e2c4", ec="#a8650a", lw=1.2, zorder=0))
ax.text(-20, -82, "grip plate\n(turns freely on the shaft)", ha="right", va="top", fontsize=8, color="#a8650a")
# drive wheel on the shaft
ax.add_patch(Circle((-41.7, 0), 30, fc=WH, ec="k", lw=0.8, zorder=4))
ax.add_patch(Circle((-41.7, 0), 6, fc="#333", ec="k", zorder=5))
ax.text(-78, -20, "drive wheel\non the shaft", ha="right", va="top", fontsize=8, color=WH)
# idler arm, hinge at (40, 105)
H = np.array([40.0, 105.0])
for ang, sty, alpha in [(0, "-", 1.0), (32, "--", 0.35)]:
    r = np.radians(ang); R = np.array([[np.cos(r), -np.sin(r)], [np.sin(r), np.cos(r)]])
    idl = [H + R @ (np.array(p) - H) for p in [(26.7, 45), (26.7, -45)]]
    tail = H + R @ (np.array([40, 150]) - H)
    ax.plot([H[0], idl[0][0], idl[1][0]], [H[1], idl[0][1], idl[1][1]], color="#555", lw=3, ls=sty, alpha=alpha, zorder=3)
    ax.plot([H[0], tail[0]], [H[1], tail[1]], color="#555", lw=3, ls=sty, alpha=alpha, zorder=3)
    for c in idl:
        ax.add_patch(Circle(c, 15, fc=IDL, ec="k", lw=0.8, alpha=alpha, zorder=4))
ax.add_patch(Circle(H, 5, fc="k", zorder=6))
ax.text(135, -10, "2 free idlers\n(spin at any speed)", fontsize=8, color=WH)
zigzag(ax, (40, 150), (-60, 150), n=5, amp=5, color="k", lw=1.1, zorder=5)
ax.text(-65, 150, "spring closes the arm\n(~80 N pinch per side)", ha="right", va="center", fontsize=8)
ax.add_patch(Polygon([(70, 175), (130, 175), (130, 130)], closed=True, fc=GRN, ec="k", alpha=0.7, zorder=5))
arrow(ax, (150, 160), (60, 155), color=GRN)
ax.text(135, 120, "rack wedge pushes the tail:\narm swings open (dashed),\ntube leaves through the\nopen side as the rack\ncarries the drone away", fontsize=8, color=GRN, va="top")
ax.plot([-41.7, -41.7], [-30, -160], color="#666", lw=2.5, zorder=3)
ax.text(-48, -165, "drone hangs\nfrom the shaft", ha="right", va="top", fontsize=8)
ax.text(-120, 40, "detent\nring\n(panel 3)", ha="center", fontsize=7.5, color=ACC)
ax.set_xlim(-230, 260); ax.set_ylim(-215, 200)

# ---------- Panel 3: swing lock through a U-turn ----------
ax = axs[1, 0]
ax.set_title("3. Swing lock: locked on straights, hangs level in bends", fontsize=11, loc="left")
Rb = 150
th = np.linspace(np.pi, 2*np.pi, 60)
ax.plot([0, 0], [520, 150], color=TUBE, lw=7, solid_capstyle="butt")
ax.plot(150 + Rb*np.cos(th), 150 + Rb*np.sin(th), color=TUBE, lw=7)
ax.plot([300, 300], [150, 520], color=TUBE, lw=7, solid_capstyle="butt")
thc = np.linspace(np.pi, 2*np.pi, 60)
ax.plot(150 + (Rb+22)*np.cos(thc), 150 + (Rb+22)*np.sin(thc), color=GRN, lw=4)
ax.text(335, 80, "cam strip along the bend\nlifts the detent pin", ha="left", va="top", fontsize=8.5, color=GRN)
positions = [((0, 430), True), ((150 + Rb*np.cos(np.radians(215)), 150 + Rb*np.sin(np.radians(215))), False),
             ((150, 0), False), ((150 + Rb*np.cos(np.radians(325)), 150 + Rb*np.sin(np.radians(325))), False), ((300, 430), True)]
for (px, py), locked in positions:
    col = WH if locked else PR
    ax.add_patch(Circle((px, py), 9, fc=col, ec="k", zorder=6))
    ax.plot([px, px], [py, py - 70], color=col, lw=2, zorder=5)
    ax.add_patch(Rectangle((px - 45, py - 130), 90, 60, fc=col, ec="k", alpha=0.35, zorder=5))
ax.text(-60, 470, "LOCKED\npin in notch,\nno swing", ha="right", fontsize=8.5, color=WH)
ax.text(360, 470, "LOCKED\nagain, exactly\nlevel", ha="left", fontsize=8.5, color=WH)
ax.text(-75, 120, "RELEASED:\nhangs level\nby gravity", ha="right", fontsize=8.5, color="#a8650a")
# detent ring inset
cx, cy, r = 620, 330, 80
ang = np.linspace(0, 2*np.pi, 400)
rr = np.full_like(ang, r)
for k in range(4):
    a0 = k*np.pi/2
    d = np.abs((ang - a0 + np.pi) % (2*np.pi) - np.pi)
    rr = np.where(d < 0.22, r - 22*(1 - d/0.22), rr)
ax.fill(cx + rr*np.cos(ang), cy + rr*np.sin(ang), fc="#f4e2c4", ec="#a8650a", lw=1.2)
ax.add_patch(Circle((cx, cy), 10, fc="#333"))
ax.add_patch(Polygon([(cx-9, cy+r+40), (cx+9, cy+r+40), (cx+9, cy+r-6), (cx, cy+r-20), (cx-9, cy+r-6)], closed=True, fc=ACC, ec="k", zorder=5))
zigzag(ax, (cx, cy+r+40), (cx, cy+r+90), n=4, amp=7, color="k", lw=1.1)
ax.text(cx, cy - r - 15, "detent ring on the grip plate:\n4 V-notches, 90° apart,\nso level on vertical AND\nhorizontal runs. Spring pin\non the drone self-centres.", ha="center", va="top", fontsize=8)
ax.text(260, -160, "Bends: smooth, jerk-limited speed changes timed to the swing period (0.6-0.9 s)\n"
        "cancel the swing in software. Printing does NOT pause; pausing is a last resort.",
        ha="center", va="top", fontsize=9, weight="bold", color="#1d3f73")
ax.set_xlim(-230, 760); ax.set_ylim(-240, 560)

# ---------- Panel 4: sliding switch ----------
ax = axs[1, 1]
ax.set_title("4. Sliding switch: two pre-bent EMT pieces on a carriage", fontsize=11, loc="left")
T = dict(color=TUBE, lw=8, solid_capstyle="butt")
ax.plot([-150, 0], [0, 0], **T)
ax.plot([212, 360], [0, 0], **T)
ax.plot([212, 360], [80, 80], **T)
ax.add_patch(FancyBboxPatch((8, -75), 196, 120, boxstyle="round,pad=2", fc="#f4e2c4", ec="#a8650a", lw=1.2, zorder=1))
ax.plot([10, 210], [0, 0], color=WH, lw=8, solid_capstyle="butt", zorder=3)
t = np.linspace(0, 1, 50)
ax.plot(10 + 200*t, -50 + 80*(3*t**2 - 2*t**3), color=PR, lw=8, solid_capstyle="butt", zorder=3)
ax.text(106, -95, "carriage on 2 short rails", ha="center", va="top", fontsize=8, color="#a8650a")
ax.add_patch(Rectangle((236, -95), 40, 26, fc="#444", ec="k", zorder=4))
ax.plot([236, 204], [-82, -60], color="k", lw=1.5)
arrow(ax, (300, -82), (300, -32), color="k")
ax.text(282, -110, "1 actuator slides it 50 mm", ha="center", va="top", fontsize=8)
ax.text(-150, 18, "in", fontsize=8.5)
ax.text(365, 0, "main line", va="center", fontsize=8.5)
ax.text(365, 80, "to refill / service", va="center", fontsize=8.5)
ax.text(106, 22, "straight piece (lined up now)", ha="center", fontsize=8, color=WH)
ax.text(106, -55, "bent piece (slides up to line up)", ha="center", fontsize=8, color="#a8650a")
ax.text(-150, 175, "Every path is a smooth bend from your bender; only 1-2 mm gaps at the\n"
        "piece ends, which the 3-wheel grip rolls across. No pivot, no kink, no soft tube.\n"
        "Merges use the same switch (passive merge still open): 4 actuators total.",
        fontsize=9, va="top")
ax.set_xlim(-170, 470); ax.set_ylim(-140, 190)

plt.tight_layout(rect=(0, 0, 1, 0.965))
fig.savefig(OUT, facecolor="white")
print("saved", OUT)
