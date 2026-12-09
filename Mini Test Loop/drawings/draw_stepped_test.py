"""Stepped demo test: one side view per step (2026-12-08).

Sizes come from build_mini.py (same loop, drum, shelf and frame), so every step
draws the same machine with more parts on it. Grey = from earlier steps,
blue = new in this step, red dashed = taken off in this step.
Side view: front of the machine on the left, back on the right. mm inside,
labels in feet and inches.
"""
import math, os
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, Arc, FancyArrowPatch
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
IN = 25.4

# ---- sizes (build_mini.py) ----
R = 76.2
Y0, Y1 = 0.0, 1194.0
DRUM_R = 96.5
NIP = 306.8
ZB = NIP + DRUM_R                       # 403.3 bottom (apply) run
DRONE_TOP = 160 * math.cos(math.radians(30)) + 14 * math.sin(math.radians(30))
ZT = math.ceil(ZB + DRONE_TOP + 25.4 + DRUM_R)   # 671 top (print) run
H = math.ceil(ZT + DRONE_TOP + 25 + 89)          # 931 frame top
YSH = (Y0 + Y1) / 2
PART_H = 30.0
BED_TOP = NIP - PART_H
FY0, FY1 = -60.0, 1253.5                # frame outside, 4'3.7"

OLD_E, OLD_F = "#7f868e", "#e3e6e9"
NEW_E, NEW_F = "#1660c4", "#cfe0f7"
RED = "#d62728"
WOOD = "#c8a165"

STEPS = {
    1: ("Step 1: Does a layer transfer?", "$940", "$940",
        ["Full 2x4 + plywood frame (built once, never rebuilt)",
         "Bottom run only: 2 straight EMT tubes at their final height",
         "1 drone: drum, 1 standard head, 3-wheel trucks, 24 V nip heater",
         "Z shelf with spring stack + 4 load cells (nip force)",
         "Power by a cable (tether); parts from a used Ender 3"]),
    2: ("Step 2: Is it strong, and does support work?", "+$685", "$1,625",
        ["2nd head (support material)",
         "48 V supply + bus bars + heater shoe (faster, hotter nip)",
         "Chill roller + air knife after the nip",
         "IR sensors, thermocouples, 2nd camera, gap probes",
         "DIY pull tester beside the frame + test filament"]),
    3: ("Step 3: Does it go around the loop?", "+$160", "$1,785",
        ["8 printed 3\" bends, 2 short columns, top (print) run",
         "Full-length track belt replaces the straight one",
         "2-pole power rail (+48 V / return) beside the tube + collector shoe",
         "Accelerometer + power monitor",
         "REMOVED: tether cable and end stops"]),
    4: ("Step 4: Thick layers, fast prints?", "+$435", "$2,220",
        ["Heavy head pair: 2 ultra-high-flow hot ends, 1.2 mm nozzles",
         "Geared extruders, bigger part-cooling blowers",
         "Own carriage plate: swaps with the standard pair",
         "Standard pair unbolted and kept (rig set per nozzle size)",
         "Jeweler's scale for the melt-rate test"]),
    5: ("Step 5: Do drones run nose to tail?", "+$490 per drone", "$2,710 / $3,200",
        ["Drone 2 (+$490): hand-off, drone 2 lays the next layer right behind drone 1",
         "Drone 3 (+$490): steady 3-drone train, 50 layers without a stop",
         "Same drone build as drone 1, standard heads",
         "No entry ramp: drones join off the normal 3\" bends",
         "Nothing else changes"]),
}


def fi(mm):
    t = mm / IN
    f = int(t // 12)
    i = t - 12 * f
    return f"{f}'{i:.1f}\"" if f else f"{i:.1f}\""


def style(intro, n, removed=None):
    """Return (edge, face, linestyle) or None if not drawn in step n."""
    if n < intro:
        return None
    if removed is not None:
        if n > removed:
            return None
        if n == removed:
            return (RED, "none", "--")
    if n == intro:
        return (NEW_E, NEW_F, "-")
    return (OLD_E, OLD_F, "-")


def rect(ax, st, x0, z0, w, h, lw=1.2, z=3, face=None):
    if st is None:
        return
    e, f, ls = st
    ax.add_patch(Rectangle((x0, z0), w, h, ec=e, fc=face if (face and f != "none") else f, lw=lw, ls=ls, zorder=z))


def line(ax, st, ys, zs, lw=2.0, z=3, color=None):
    if st is None:
        return
    e, f, ls = st
    ax.plot(ys, zs, color=color if (color and e != RED) else e, lw=lw, ls=ls, zorder=z, solid_capstyle="round")


def label(ax, st, text, xy, xytext, ha="left"):
    if st is None or st[0] == OLD_E:
        return
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=8.5, color=st[0], ha=ha, va="center", zorder=20,
                arrowprops=dict(arrowstyle="-", color=st[0], lw=0.8, shrinkA=2, shrinkB=2))


# ---------- pieces ----------
def frame(ax, n):
    st = style(1, n)
    for y in (FY0, FY1 - 38):
        rect(ax, st, y, 19, 38, H - 19, z=1, face="#f3e6cf")
    rect(ax, st, FY0, H - 89, FY1 - FY0, 89, z=1, face="#f3e6cf")        # top rail
    rect(ax, st, FY0, 19, FY1 - FY0, 89, z=1, face="#f3e6cf")            # bottom rail
    rect(ax, st, FY0 - 20, 0, FY1 - FY0 + 40, 19, z=2, face="#ead2a8")   # deck
    label(ax, st, f"2x4 + plywood frame, {fi(FY1 - FY0)} deep x {fi(H)} tall", (FY0 + 19, H - 40), (-750, H + 60))


def shelf(ax, n):
    st = style(1, n)
    y0 = YSH - 117.5
    rect(ax, st, YSH - 60, 19, 120, 50, z=2)                  # Z motor
    for ys in (YSH - 97, YSH + 97):
        line(ax, st, [ys, ys], [19, 290], lw=2.2, z=2)       # Z screws
    rect(ax, st, y0 - 10, 175, 255, 10, z=3)                   # Z carriage plate
    if st:
        e = st[0]
        for ys in (YSH - 80, YSH - 27, YSH + 27, YSH + 80):     # die springs (zigzag)
            zz = [185 + k * 7.5 for k in range(7)]
            yy = [ys + (6 if k % 2 else -6) for k in range(7)]
            ax.plot(yy, zz, color=e, lw=1.1, zorder=3)
    rect(ax, st, y0 - 10, 230, 255, 9, z=3)                    # floating plate
    for ys in (YSH - 90, YSH + 70):
        rect(ax, st, ys, 239, 20, 12, z=3)                     # load cells
    rect(ax, st, y0, 251, 235, BED_TOP - 251, z=3)             # heated bed (Ender)
    rect(ax, st, YSH - 76, BED_TOP, 152, PART_H, z=3, face="#f6d6a6")   # part
    label(ax, st, "Z shelf: Ender bed on 2 lead screws", (y0 + 235, BED_TOP - 10), (1290, 300))
    label(ax, st, "spring stack + 4 load cells (nip force)", (y0 + 230, 205), (1290, 215))
    label(ax, st, "test part", (YSH + 70, BED_TOP + 15), (1290, 385))


def drone(ax, n, intro, y, z, heads_intro=(1, 2), heavy_at=None, on_bottom=True, tag=None):
    st = style(intro, n)
    if st is None:
        return
    e, f, ls = st
    ax.add_patch(Circle((y, z), DRUM_R, ec=e, fc=f, lw=1.6, zorder=6))
    ax.add_patch(Circle((y, z), 10, ec=e, fc="white", lw=1.2, zorder=7))
    rect(ax, st, y - 30, z - 14, 60, 28, z=7, face="#555")      # truck on the tube line
    for k, a in enumerate((30.0, -30.0)):
        hs = style(max(intro, heads_intro[k]), n)
        heavy = heavy_at is not None and n >= heavy_at
        if heavy:
            hs = style(max(intro, heavy_at), n)
        if hs is None:
            continue
        w, r1 = (58, 178) if heavy else (40, 160)
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        def p(r, t):
            return (y + r * sa + t * ca, z + r * ca - t * sa)
        ax.add_patch(Polygon([p(DRUM_R + 4, -w / 2), p(r1, -w / 2), p(r1, w / 2), p(DRUM_R + 4, w / 2)],
                             ec=hs[0], fc=hs[1] if not heavy else "#9fc3f2", lw=1.3, zorder=8))
        ax.add_patch(Polygon([p(DRUM_R + 0.5, 0), p(DRUM_R + 6, -6), p(DRUM_R + 6, 6)], ec=hs[0], fc=hs[0], zorder=8))
    # nip heater, ahead of the nip (drones travel toward the back on the bottom run)
    ax.add_patch(Arc((y, z), 2 * (DRUM_R + 16), 2 * (DRUM_R + 16), theta1=-70, theta2=-35, color="#e74c3c", lw=4, zorder=7))
    if tag:
        ax.text(y, z + 8, tag, ha="center", va="bottom", fontsize=9, color=e, weight="bold", zorder=9)
    # chill roller behind the nip (step 2)
    cs = style(max(intro, 2), n)
    if cs and on_bottom:
        cy = y - 125
        ax.plot([y - 20, cy], [z - 40, NIP + 13], color=cs[0], lw=1.2, zorder=6)
        ax.add_patch(Circle((cy, NIP + 13), 13, ec=cs[0], fc=cs[1], lw=1.3, zorder=7))
    # heater shoe down to the bus bar (step 2)
    if cs and on_bottom:
        rect(ax, cs, y + 40, 302, 22, z - 14 - 302, z=5, face="#e8a46a")
    # collector shoe on the 2-pole rail (step 3)
    bs = style(max(intro, 3), n)
    if bs:
        sz = z - 26 if on_bottom else z + 26
        rect(ax, bs, y - 18, min(z, sz) + (0 if on_bottom else 0), 36, abs(z - sz), z=7, face="#c8742c")


def straight_track(ax, n):
    st = style(1, n)
    line(ax, st, [R, Y1 - R], [ZB, ZB], lw=5, z=4, color="#9aa5b1")
    line(ax, style(1, n, removed=3), [R, Y1 - R], [ZB - 13, ZB - 13], lw=1.6, z=4, color="#222")   # straight belt
    line(ax, st, [R + 40, Y1 - R - 40], [ZB - 22, ZB - 22], lw=2.5, z=4, color="#444")           # backing angle
    for y in (R - 10, Y1 - R):
        rect(ax, style(1, n, removed=3), y, ZB - 20, 10, 40, z=5)                             # end stops
    label(ax, st, f"bottom run: 2 straight 3/4\" EMT tubes, {fi(ZB)} up", (R + 30, ZB), (-750, 560))
    label(ax, st, "steel backing angle under the tubes", (R + 80, ZB - 22), (-750, 330))


def belt_full(ax, n):
    # Step 2 swaps nothing; the belt is replaced in step 3. Keep the straight belt drawn grey in step 2.
    st2 = style(1, n, removed=3)
    if n == 2 and st2:
        line(ax, (OLD_E, OLD_F, "-"), [R, Y1 - R], [ZB - 13, ZB - 13], lw=1.6, z=4)


def loop(ax, n):
    st = style(3, n)
    if st is None:
        return
    e = st[0]
    c = "#9aa5b1" if e == OLD_E else NEW_E
    lw = 5
    ax.plot([R, Y1 - R], [ZT, ZT], color=c, lw=lw, zorder=4, solid_capstyle="butt")       # top run
    ax.plot([Y0, Y0], [ZB + R, ZT - R], color=c, lw=lw, zorder=4)                          # front column
    ax.plot([Y1, Y1], [ZB + R, ZT - R], color=c, lw=lw, zorder=4)                          # back column
    for (cy, cz, t1, t2) in ((R, ZB + R, 180, 270), (Y1 - R, ZB + R, 270, 360),
                             (Y1 - R, ZT - R, 0, 90), (R, ZT - R, 90, 180)):
        ax.add_patch(Arc((cy, cz), 2 * R, 2 * R, theta1=t1, theta2=t2, color=c, lw=lw, zorder=4))
    # full-length track belt, just outside the loop
    o = 13
    bc = "#222" if e == OLD_E else NEW_E
    ax.plot([R, Y1 - R], [ZT + o, ZT + o], color=bc, lw=1.2, zorder=4)
    ax.plot([R, Y1 - R], [ZB - o, ZB - o], color=bc, lw=1.2, zorder=4)
    ax.plot([Y0 - o, Y0 - o], [ZB + R, ZT - R], color=bc, lw=1.2, zorder=4)
    ax.plot([Y1 + o, Y1 + o], [ZB + R, ZT - R], color=bc, lw=1.2, zorder=4)
    for (cy, cz, t1, t2) in ((R, ZB + R, 180, 270), (Y1 - R, ZB + R, 270, 360),
                             (Y1 - R, ZT - R, 0, 90), (R, ZT - R, 90, 180)):
        ax.add_patch(Arc((cy, cz), 2 * (R + o), 2 * (R + o), theta1=t1, theta2=t2, color=bc, lw=1.2, zorder=4))
    # 2-pole power rail (+48 V and return), inside the loop, follows the bends
    q = 26
    rc = "#c8742c" if e == OLD_E else NEW_E
    for zz in (ZT - q, ZB + q):
        ax.plot([R, Y1 - R], [zz, zz], color=rc, lw=2.2, zorder=4, ls=(0, (6, 2)))
    ax.plot([Y0 + q, Y0 + q], [ZB + R, ZT - R], color=rc, lw=2.2, zorder=4, ls=(0, (6, 2)))
    ax.plot([Y1 - q, Y1 - q], [ZB + R, ZT - R], color=rc, lw=2.2, zorder=4, ls=(0, (6, 2)))
    for (cy, cz, t1, t2) in ((R, ZB + R, 180, 270), (Y1 - R, ZB + R, 270, 360),
                             (Y1 - R, ZT - R, 0, 90), (R, ZT - R, 90, 180)):
        ax.add_patch(Arc((cy, cz), 2 * (R - q), 2 * (R - q), theta1=t1, theta2=t2, color=rc, lw=2.2, zorder=4))
    if e == NEW_E:
        label(ax, st, "2-pole power rail (+48 V / return), follows the bends", (Y0 + q, (ZB + ZT) / 2 + 60), (-750, 620))
        label(ax, st, f"top (print) run, {fi(ZT)} up", (Y1 - R - 60, ZT), (1290, ZT + 120))
        label(ax, st, "printed 3\" bends (8, 4 per tube)", (Y1 - R + 54, ZT - R + 54), (1290, ZT + 30))
        label(ax, st, "full-length track belt", (Y1 + o, (ZB + ZT) / 2), (1290, (ZB + ZT) / 2 - 20))
        label(ax, st, f"loop: {fi(Y1 - Y0)} between column centres", (Y0, (ZB + ZT) / 2), (-750, 480))
    # direction arrows
    ac = "#555"
    ax.add_patch(FancyArrowPatch((300, ZB - 45), (420, ZB - 45), arrowstyle="-|>", mutation_scale=12, color=ac, zorder=9))
    ax.add_patch(FancyArrowPatch((900, ZT + 45), (780, ZT + 45), arrowstyle="-|>", mutation_scale=12, color=ac, zorder=9))


def tether(ax, n):
    st = style(1, n, removed=3)
    if st is None:
        return
    ys = [FY0 + 38, 150, 330, 470, YSH - 20]
    zs = [H - 89, H - 160, ZT + 40, ZB + 170, ZB + 100]
    t = [i / 40 for i in range(41)]
    # simple smooth curve through the points
    import numpy as np
    yy = np.interp(t, [0, .25, .5, .75, 1], ys)
    zz = np.interp(t, [0, .25, .5, .75, 1], zs)
    ax.plot(yy, zz, color=st[0] if st[0] != OLD_E else "#555", lw=1.8, ls=st[2], zorder=5)
    if st[0] == RED:
        ax.text(150, H - 210, "tether removed", color=RED, fontsize=8.5, zorder=20)
    elif st[0] == NEW_E:
        label(ax, st, "power + data cable (tether)", (150, H - 160), (-750, 830))


def supplies(ax, n):
    st = style(1, n)
    rect(ax, st, 120, 19 + 89, 200, 60, z=3)
    label(ax, st, "24 V supply (from the Ender)", (220, 19 + 89 + 60), (-750, 200))
    st2 = style(2, n)
    rect(ax, st2, 850, 19 + 89, 230, 75, z=3)
    label(ax, st2, "48 V 1,500 W supply", (1080, 19 + 89 + 40), (1290, 140))
    # bus bars along the apply run (left side of the shelf)
    if st2:
        rect(ax, st2, 230, 290, 740, 12, z=4, face="#e8a46a")
        label(ax, st2, "48 V bus bars (left side) + heater shoe", (960, 296), (1290, 470))
        label(ax, st2, "chill roller + air knife after the nip", (YSH - 125, NIP + 13), (1290, 560))


def tester(ax, n):
    st = style(2, n)
    if st is None:
        return
    x0 = 1990
    rect(ax, st, x0, 0, 220, 25, z=3)
    for x in (x0 + 15, x0 + 185):
        rect(ax, st, x, 25, 20, 520, z=3)
    rect(ax, st, x0, 545, 220, 25, z=3)
    rect(ax, st, x0 + 35, 300, 150, 22, z=4)       # crosshead
    rect(ax, st, x0 + 95, 140, 30, 160, z=4, face="#f6d6a6")   # dog-bone bar
    label(ax, st, "DIY pull tester (on the bench)", (x0 + 110, 570), (1290, 655))


def sensors(ax, n, drone_y):
    st = style(1, n)
    rect(ax, st, drone_y - 200, ZB + 95, 30, 22, z=8)               # drum camera
    label(ax, st, "drum camera + encoder", (drone_y - 185, ZB + 117), (-750, 640))


def draw_step(n, out):
    fig = plt.figure(figsize=(14, 9.4), dpi=150)
    ax = fig.add_axes([0.03, 0.26, 0.94, 0.66])
    ax.set_aspect("equal")
    ax.set_xlim(-780, 2250)
    ax.set_ylim(-40, 1080)
    ax.axis("off")

    frame(ax, n)
    supplies(ax, n)
    shelf(ax, n)
    straight_track(ax, n)
    loop(ax, n)
    tether(ax, n)
    tester(ax, n)

    if n < 5:
        drone(ax, n, 1, YSH, ZB, heavy_at=4, tag=None)
        sensors(ax, n, YSH)
        st = style(1, n)
        label(ax, st, "drone 1: drum 7.6\" x 8.7\", heads print on top", (YSH - 70, ZB + 60), (-750, 760))
        label(ax, style(2, n), "2nd head (support)", (YSH - 110, ZB + 125), (-750, 700))
        label(ax, style(4, n), "heavy heads: high-flow, 1.2 mm nozzles", (YSH + 95, ZB + 140), (1290, ZB + 470))
        label(ax, style(3, n), "collector shoe on the power rail", (YSH, ZB - 26), (1290, ZB - 20))
        if n == 1:
            ax.add_patch(FancyArrowPatch((YSH - 250, ZB + 215), (YSH + 250, ZB + 215), arrowstyle="<|-|>",
                                         mutation_scale=14, color=NEW_E, zorder=9))
            ax.text(YSH, ZB + 232, "shuttles back and forth: prints on the drum while moving, then rolls over the part",
                    ha="center", fontsize=8.5, color=NEW_E, zorder=9)
    else:
        drone(ax, n, 1, 720, ZB, heavy_at=4, tag="1")
        drone(ax, n, 5, 475, ZB, tag="2")
        drone(ax, n, 5, 640, ZT, on_bottom=False, tag="3")
        label(ax, style(5, n), "drone 2 lays the next layer right behind drone 1", (420, ZB - 80), (-750, 330))
        label(ax, style(5, n), "drone 3 prints its layer on the top run", (560, ZT + 120), (-750, 830))

    title, add, total = STEPS[n][:3]
    fig.text(0.03, 0.965, title, fontsize=17, weight="bold", va="top")
    fig.text(0.03, 0.925, f"Adds {add}      Running total {total}  (rough prices, before the 15% first-build margin)",
             fontsize=11, va="top", color="#333")
    lines = STEPS[n][3]
    fig.text(0.03, 0.235, "New in this step", fontsize=11.5, weight="bold", va="top", color=NEW_E)
    for i, s in enumerate(lines):
        col = RED if s.startswith("REMOVED") else "#222"
        fig.text(0.04, 0.200 - i * 0.033, "• " + s, fontsize=10.5, va="top", color=col)
    fig.text(0.62, 0.235, "Key", fontsize=11.5, weight="bold", va="top")
    fig.text(0.63, 0.200, "■ blue: new in this step", color=NEW_E, fontsize=10.5, va="top")
    fig.text(0.63, 0.167, "■ grey: kept from earlier steps", color=OLD_E, fontsize=10.5, va="top")
    fig.text(0.63, 0.134, "- - red dashed: taken off in this step", color=RED, fontsize=10.5, va="top")
    fig.text(0.63, 0.090, "Side view, front on the left. Same frame, deck,\nshelf and drum in every step.",
             fontsize=9.5, va="top", color="#555")
    fig.savefig(out, dpi=150, facecolor="white")
    plt.close(fig)


def overview(paths, out):
    ims = [Image.open(p) for p in paths]
    w, h = ims[0].size
    s = 0.5
    tw, th = int(w * s), int(h * s)
    sheet = Image.new("RGB", (2 * tw, 3 * th), "white")
    for i, im in enumerate(ims):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), ((i % 2) * tw, (i // 2) * th))
    # cost ladder in the 6th cell
    fig = plt.figure(figsize=(tw / 150, th / 150), dpi=150)
    fig.text(0.06, 0.90, "Cost ladder (rough, US)", fontsize=13, weight="bold", va="top")
    rows = [("Step", "Adds", "Total", "+15%"),
            ("1 Transfer", "$940", "$940", "$1,080"),
            ("2 Strength + support", "$685", "$1,625", "$1,870"),
            ("3 Loop", "$160", "$1,785", "$2,050"),
            ("4 Heavy heads", "$435", "$2,220", "$2,550"),
            ("5a Drone 2", "$490", "$2,710", "$3,120"),
            ("5b Drone 3", "$490", "$3,200", "$3,680")]
    xs = (0.06, 0.52, 0.68, 0.84)
    for r, row in enumerate(rows):
        for c, t in enumerate(row):
            fig.text(xs[c], 0.76 - r * 0.095, t, fontsize=10.5, va="top",
                     weight="bold" if r == 0 else "normal")
    fig.text(0.06, 0.08, "Every step bolts onto the one before. Nothing is rebuilt.", fontsize=10, va="top", color="#1660c4")
    tmp = os.path.join(HERE, "_ladder.png")
    fig.savefig(tmp, dpi=150, facecolor="white")
    plt.close(fig)
    lad = Image.open(tmp).resize((tw, th), Image.LANCZOS)
    sheet.paste(lad, (tw, 2 * th))
    os.remove(tmp)
    sheet.save(out, optimize=True)


if __name__ == "__main__":
    outs = []
    for n in range(1, 6):
        p = os.path.join(HERE, f"Stepped Test - Step {n}.png")
        draw_step(n, p)
        outs.append(p)
    overview(outs, os.path.join(HERE, "Stepped Test - All Steps.png"))
    print("ok", ZB, ZT, H)
