"""Top crossing as a chain loop (the user's concept), to-scale side view (Y-Z) close-up + end view (X-Z).

Two versions run the same motions:
  LEVEL  - the crossing loop sits level with the column tops (where the Q3 transfer rail is now)
  RAISED - the crossing loop sits above the column-top sprockets; the drone has a 2nd hook 100 mm above
Chains: column loops (Up, Down 2) in lane A next to the wall, crossing loop in lane B just inside it,
drone hooks inside both (hook lane). Every chain pin is a stub that reaches in to the hook lane, so a
lane-A stub passes THROUGH lane B: in the side view a lane-A pin must never be inside the crossing chain.
Each frame is checked: (a) lane-A stubs vs crossing chain + sprockets, (b) every stub vs every hook.
"""
import math, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.animation import FuncAnimation, PillowWriter

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
R, CH, PR = 40.0, 8.0, 8.0          # sprocket pitch radius, chain half band, pin radius
ZC = 1940.0                          # column-top sprocket tangent = Up stop height (hook seat)
PITCH = 270.0
UP_Y, UP_RET = 750.0, 830.0
DN_Y, DN_RET = 450.0, 370.0
LIFT, DIP = 30.0, 60.0
L1 = (1200.0 - 2 * math.pi * R) / 2
Y1 = UP_Y + (L1 - 300.0) / 2
Y2 = Y1 - L1
C0 = Y1 - UP_Y                       # pin parked at Y 750 on the carrying (lower) run


def up_pos(u):
    if u <= 0: return UP_Y, ZC + u
    if u <= math.pi * R:
        f = u / R; return UP_Y + R - R * math.cos(f), ZC + R * math.sin(f)
    return UP_RET, ZC - (u - math.pi * R)


def dn_pos(w):
    if w <= 0: return DN_Y, ZC + w
    if w <= math.pi * R:
        f = w / R; return DN_Y - R + R * math.cos(f), ZC + R * math.sin(f)
    return DN_RET, ZC - (w - math.pi * R)


def x_pos(c, ZL):
    c %= 1200.0
    if c <= L1: return Y1 - c, ZL
    c -= L1
    if c <= math.pi * R:
        f = c / R; return Y2 - R * math.sin(f), ZL + R - R * math.cos(f)
    c -= math.pi * R
    if c <= L1: return Y2 + c, ZL + 2 * R
    c -= L1; f = c / R
    return Y1 + R * math.sin(f), ZL + R + R * math.cos(f)


def ease(t): return t * t * (3 - 2 * t)


PH_LEVEL = [("up", 330.0, 34), ("hold", 0, 4), ("up", -DIP, 12), ("hold", 0, 4), ("x", 300.0, 34), ("hold", 0, 4),
            ("dn", DIP, 12), ("hold", 0, 4), ("x", 300.0, 30), ("hold", 0, 4), ("dn", -330.0, 34), ("hold", 0, 6)]
PH_RAISED = [("up", 330.0, 34), ("hold", 0, 4), ("x", 87.2, 14), ("hold", 0, 4), ("up", -DIP, 12), ("hold", 0, 4),
             ("x", 300.0, 34), ("hold", 0, 4), ("dn", DIP, 12), ("hold", 0, 4), ("x", 212.8, 26), ("hold", 0, 4),
             ("dn", -330.0, 34), ("hold", 0, 6)]
V = {}   # active variant: PH, XB (crossing bring-in move), NP/SP (crossing pins), J (upper hook open to +Y)


def state(f):
    sU = sX = sD = 0.0
    n = f
    for kind, d, fr in V['PH']:
        t = 1.0 if n >= fr else ease(n / fr)
        if kind == "up": sU += d * t
        elif kind == "x": sX += d * t
        elif kind == "dn": sD += d * t
        if n < fr: break
        n -= fr
    V["risen"] = f >= V["PH"][0][2]          # first phase (the Up rise) finished
    return sU, sX, sD


def hook_rects(yc, a, hB):
    """parts of the drone hooks that sit in the pin lane (clash-checked).
    lower hook: inverted U (column pins enter/leave it vertically).
    upper hook (raised version): a flat bar with a V-notch underneath, cantilevered out over the pin lane
    from a post that stands INBOARD of the pin tips, so pins slide under it along Y."""
    rs = [(yc - 22, yc + 22, a + 9, a + 20), (yc - 22, yc - 11, a - 15, a + 9), (yc + 11, yc + 22, a - 15, a + 9)]
    if hB > 0:
        rs.append((yc - 30, yc + 30, a + hB + 9, a + hB + 20))
    return rs


def post_rect(yc, a, hB):
    return (yc - 5, yc + 5, a + 20, a + hB + 9)


def scene(f, hB):
    ZL = ZC - LIFT + hB
    sU, sX, sD = state(f)
    upins = [up_pos(-330.0 + sU + PITCH * k) for k in range(-3, 3)]
    dpins = [dn_pos(-DIP + sD + PITCH * k) for k in range(-3, 3)]
    xpins = [x_pos(C0 - V["XB"] + sX + V["SP"] * k, ZL) for k in range(V["NP"])]
    drones = []
    for j in (1, 2):
        drones.append((UP_Y, ZC - 330.0 + sU - PITCH * j, "q"))
    u0 = -330.0 + sU
    seat_low = ZL - hB
    XB, e = V["XB"], 1e-6
    if sX <= XB + e:
        a = max(ZC + u0, seat_low) if V["risen"] else ZC + u0
        drones.append((UP_Y, a, "p"))
    elif sX < XB + 300.0 - e:
        drones.append((UP_Y - (sX - XB), seat_low, "p"))
    elif sX <= XB + 300.0 + e:
        drones.append((DN_Y, max(seat_low, ZC - DIP + sD), "p"))
    else:
        drones.append((DN_Y, ZC - DIP + sD, "p"))
    for j in (1, 2):
        drones.append((DN_Y, ZC - DIP + sD - PITCH * j, "d"))
    return ZL, upins, dpins, xpins, drones


def circ_rect(p, r, rect):
    y0, y1, z0, z1 = rect
    dy = max(y0 - p[0], 0, p[0] - y1)
    dz = max(z0 - p[1], 0, p[1] - z1)
    return dy * dy + dz * dz < (r - 0.5) ** 2


def clashes(ZL, upins, dpins, xpins, drones, hB):
    out = []
    for p in upins + dpins:
        hit = False
        for yc in (Y1, Y2):
            if math.hypot(p[0] - yc, p[1] - (ZL + R)) < R + CH + PR: hit = True
        for zr in (ZL, ZL + 2 * R):
            if Y2 <= p[0] <= Y1 and abs(p[1] - zr) < CH + PR: hit = True
        if hit: out.append((p, "column pin runs through the crossing chain"))
    for p in upins + dpins + xpins:
        for (yc, a, _) in drones:
            if any(circ_rect(p, PR, r) for r in hook_rects(yc, a, hB)):
                out.append((p, "pin hits a drone hook")); break
    return out


def draw_col(ax, y, yr, sgn, col):
    ax.plot([y, y], [1300, ZC], color=col, lw=5, alpha=0.35, solid_capstyle="butt")
    ax.plot([yr, yr], [1300, ZC], color=col, lw=5, alpha=0.35, solid_capstyle="butt")
    t = [i / 40 * math.pi for i in range(41)]
    ax.plot([y + sgn * (R - R * math.cos(a)) for a in t], [ZC + R * math.sin(a) for a in t], color=col, lw=5, alpha=0.35)
    ax.add_patch(Circle((y + sgn * R, ZC), R - 6, fc="none", ec=col, lw=1, alpha=0.6))


def draw_cross(ax, ZL, col):
    pts = [x_pos(i * 1200.0 / 300, ZL) for i in range(301)]
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=5, alpha=0.45)
    for yc in (Y1, Y2):
        ax.add_patch(Circle((yc, ZL + R), R - 6, fc=col, ec=col, lw=1, alpha=0.18))


def draw_drone(ax, yc, a, hB):
    ax.add_patch(Rectangle((yc - 125, a - 205), 250, 255, fc="#9aa5b1", ec="none", alpha=0.10, zorder=1))
    if hB > 0:
        r = post_rect(yc, a, hB)
        ax.add_patch(Rectangle((r[0], r[2]), r[1] - r[0], r[3] - r[2], fc="#2b2b2b", ec="none", alpha=0.25, zorder=2))
    for r in hook_rects(yc, a, hB):
        ax.add_patch(Rectangle((r[0], r[2]), r[1] - r[0], r[3] - r[2], fc="#2b2b2b", ec="none", zorder=4))


A_COL, X_COL = "#2f6db5", "#e07a1f"


def render(hB, title, fn):
    fig = plt.figure(figsize=(8.0, 7.6), dpi=100)
    ax = fig.add_axes([0.07, 0.30, 0.90, 0.62])
    ex = fig.add_axes([0.07, 0.04, 0.90, 0.19])
    log = {"frames": 0, "first": None, "kinds": set()}
    marks = []

    def frame(f):
        ax.clear(); ex.clear()
        ZL, up, dp, xp, dr = scene(f, hB)
        draw_col(ax, UP_Y, UP_RET, 1, A_COL); draw_col(ax, DN_Y, DN_RET, -1, A_COL); draw_cross(ax, ZL, X_COL)
        for (yc, a, k) in dr: draw_drone(ax, yc, a, hB)
        for p in up + dp: ax.add_patch(Circle(p, PR, fc=A_COL, ec="white", lw=0.8, zorder=5))
        for p in xp: ax.add_patch(Circle(p, PR, fc=X_COL, ec="white", lw=0.8, zorder=5))
        cl = clashes(ZL, up, dp, xp, dr, hB)
        if cl:
            log["frames"] += 1
            if log["first"] is None: log["first"] = (f, cl[0][1], tuple(round(v) for v in cl[0][0]))
            for p, why in cl:
                marks.append(p); log["kinds"].add(why)
        for p in marks[-80:]:
            ax.add_patch(Circle(p, 14, fc="none", ec="#d0021b", lw=1.6, zorder=6))
        if cl:
            ax.text(600, 1475, "CLASH: " + cl[0][1], ha="center", color="#d0021b", fontsize=11, weight="bold")
        ax.text(UP_Y + 40, 1330, "Up column\n(lane A)", ha="center", fontsize=8.5, color=A_COL, bbox=dict(fc="white", ec="none", alpha=0.85), zorder=7)
        ax.text(DN_Y - 40, 1330, "Down 2 column\n(lane A)", ha="center", fontsize=8.5, color=A_COL, bbox=dict(fc="white", ec="none", alpha=0.85), zorder=7)
        ax.text(600, ZL + 2 * R + 22, "crossing loop (lane B)", ha="center", fontsize=8.5, color=X_COL)
        ax.set_xlim(280, 920); ax.set_ylim(1300, 2140); ax.set_aspect("equal")
        ax.set_title(title, fontsize=11)
        ax.set_xlabel("Y (mm)   front on the left", fontsize=8); ax.tick_params(labelsize=7)
        ex.add_patch(Rectangle((-170, 1300), 48, 900, fc="#bbb", ec="none"))
        ex.add_patch(Rectangle((-118, 1300), 12, 900, fc=A_COL, alpha=0.35, ec="none"))
        for zr in (ZL, ZL + 2 * R):
            ex.add_patch(Rectangle((-102, zr - CH), 12, 2 * CH, fc=X_COL, alpha=0.6, ec="none"))
        ex.add_patch(Rectangle((-86, 1300), 46, 900, fc="#2b2b2b", alpha=0.07, ec="none"))
        ex.add_patch(Rectangle((-30, 1300), 120, 900, fc="#9aa5b1", alpha=0.15, ec="none"))
        zz = [p[1] for p in up if abs(p[0] - UP_Y) < 1]
        for z in zz:
            ex.plot([-112, -44], [z, z], color=A_COL, lw=4, solid_capstyle="round")
        for p in xp:
            if abs(p[0] - UP_Y) < 25: ex.plot([-96, -44], [p[1], p[1]], color=X_COL, lw=4, solid_capstyle="round")
        bad = [z for z in zz if any(abs(z - zr) < CH + PR for zr in (ZL, ZL + 2 * R))]
        if bad:
            ex.add_patch(Circle((-96, bad[0]), 12, fc="none", ec="#d0021b", lw=2))
        ex.text(-146, 2120, "wall", ha="center", fontsize=7.5, va="top")
        ex.text(-112, 2120, "A", ha="center", fontsize=8, color=A_COL, va="top", weight="bold")
        ex.text(-96, 2120, "B", ha="center", fontsize=8, color=X_COL, va="top", weight="bold")
        ex.text(-63, 2120, "hooks", ha="center", fontsize=7.5, va="top")
        ex.text(30, 2120, "drone", ha="center", fontsize=7.5, va="top")
        ex.set_xlim(-175, 95); ex.set_ylim(1780, 2130)
        ex.set_title("End view at Y 750: a column pin (blue) reaches across lane B to the hooks", fontsize=8.5)
        ex.tick_params(labelsize=6.5); ex.set_xlabel("X (mm)", fontsize=7)

    an = FuncAnimation(fig, frame, frames=sum(p[2] for p in V['PH']), interval=1000 / 15)
    an.save(f"{OUT}/{fn}", writer=PillowWriter(fps=15))
    plt.close(fig)
    return log


if __name__ == "__main__":
    V.update(PH=PH_LEVEL, XB=0.0, NP=4, SP=300.0, J=False)
    a = render(0.0, "Crossing loop level with the column tops (as in Q3 now)", "V7 Top Crossing Level.gif")
    print("LEVEL  clash frames:", a["frames"], "first:", a["first"], a["kinds"])
    V.update(PH=PH_RAISED, XB=87.2, NP=2, SP=600.0)
    b = render(100.0, "Crossing loop above the column tops + 2nd hook on the drone", "V7 Top Crossing Raised.gif")
    print("RAISED clash frames:", b["frames"], "first:", b["first"], b["kinds"])
    print("Y1 Y2", round(Y1, 1), round(Y2, 1))
