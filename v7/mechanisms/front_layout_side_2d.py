"""2D side view of the new front layout (v7, 2026-12-04).
Front (left) = up lift column with a 60-deg snap turntable; in front of it a refill station (uphill spur) and a service column (downhill spur).
Back (right) = queue columns, last two raised over the shelf storage stack.
All sizes in inches. Approximate, to scale. Run: python front_layout_side_2d.py
"""
from PIL import Image, ImageDraw, ImageFont
import math

S = 9.0                     # px per inch
XMIN, XMAX = -44, 72        # inches shown (0 = front edge of print rack, + toward the back)
ZMAX = 106
ML, MT = 40, 120            # margins
NOTES = 600
W = int(ML * 2 + (XMAX - XMIN) * S)
H = int(MT + ZMAX * S + 60 + NOTES)

F = "C:/Windows/Fonts/"
ft = ImageFont.truetype(F + "arialbd.ttf", 34)
fs = ImageFont.truetype(F + "arial.ttf", 19)
fl = ImageFont.truetype(F + "arial.ttf", 16)
fb = ImageFont.truetype(F + "arialbd.ttf", 16)
fn = ImageFont.truetype(F + "arial.ttf", 19)
fnb = ImageFont.truetype(F + "arialbd.ttf", 20)

C_FR = "#9a9a9a"; C_TR = "#555555"; C_DR = "#1f6fd1"; C_DRF = "#d6e6fa"; C_RACK = "#7d4fb0"
C_SH = "#8a6a3b"; C_PART = "#e8a33d"; C_TT = "#c0392b"; C_DIM = "#2e7d32"; C_SCREW = "#444"

img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
d.text((ML, 18), "New front layout - side view", font=ft, fill="black")
d.text((ML, 64), "Front on the left, back on the right. Inches, roughly to scale. Concept only, not modeled.  v7, 2026-12-04",
       font=fs, fill="#555")


def X(x):
    return ML + (x - XMIN) * S


def Z(z):
    return MT + (ZMAX - z) * S


def fi(inches):
    inches = round(inches)
    f, i = divmod(inches, 12)
    return f"{f}'{i}\"" if f else f"{i}\""


def rect(x1, z1, x2, z2, **kw):
    d.rectangle([X(x1), Z(z2), X(x2), Z(z1)], **kw)


def line(x1, z1, x2, z2, **kw):
    d.line([X(x1), Z(z1), X(x2), Z(z2)], **kw)


def text(x, z, s, font=fl, fill="black", anchor="la"):
    d.text((X(x), Z(z)), s, font=font, fill=fill, anchor=anchor)


def arrow(x1, z1, x2, z2, col="#333", w=3):
    line(x1, z1, x2, z2, fill=col, width=w)
    a = math.atan2(Z(z2) - Z(z1), X(x2) - X(x1))
    p = (X(x2), Z(z2))
    for s in (+1, -1):
        d.line([p, (p[0] - 14 * math.cos(a + s * 0.45), p[1] - 14 * math.sin(a + s * 0.45))], fill=col, width=w)


def drone(cx, cz, ang_deg=0, label=None):
    """Drone body box about its shaft: 10" along travel, 10.4" across (3.8" one side, 6.6" the other).
    ang 0 = travelling horizontally; 90 = on a vertical track."""
    a = math.radians(ang_deg)
    ux, uz = math.cos(a), math.sin(a)          # along travel
    nx, nz = -uz, ux                           # across (toward 'up' when horizontal)
    pts = []
    for (s, t) in ((-5, -3.8), (5, -3.8), (5, 6.6), (-5, 6.6)):
        pts.append((X(cx + s * ux + t * nx), Z(cz + s * uz + t * nz)))
    d.polygon(pts, fill=C_DRF, outline=C_DR, width=2)
    d.ellipse([X(cx) - 4, Z(cz) - 4, X(cx) + 4, Z(cz) + 4], fill=C_DR)
    if label:
        text(cx, cz, label, font=fb, fill=C_DR, anchor="mm")


def hdim(x1, x2, z, label, above=True):
    line(x1, z, x2, z, fill=C_DIM, width=2)
    for x in (x1, x2):
        line(x, z - 1.2, x, z + 1.2, fill=C_DIM, width=2)
    text((x1 + x2) / 2, z + (1.4 if above else -1.4), label, font=fb, fill=C_DIM, anchor="md" if above else "ma")


def vdim(x, z1, z2, label, left=True):
    line(x, z1, x, z2, fill=C_DIM, width=2)
    for z in (z1, z2):
        line(x - 1.2, z, x + 1.2, z, fill=C_DIM, width=2)
    text(x + (-1.2 if left else 1.2), (z1 + z2) / 2, label, font=fb, fill=C_DIM, anchor="rm" if left else "lm")


# ---------------- key positions (inches) ----------------
DW = 10.4                    # drone thickness across a vertical track
RACK0, RACK1 = 0.0, 32.0     # print rack: 4" lead-in + 24" print stretch + 4" lead-out
X_UP = -(DW / 2 + 1.0)       # up lift column centreline (turntable lives here)
SWEEP = 8.2                  # drone corner sweep radius about its shaft when the turntable turns
# service drones face the up column with their 6.6" side, up-column drones face it with their 6.6" side too
X_SV = X_UP - (6.6 + 6.6 + 1.0)         # service column centreline
X_FRONT = X_SV - 3.8 - 1.0              # frame front
X_FRONT_USER = -(2 * DW + 2)            # "2 drone widths + margin" past the print rack
Z_PARTMAX = 72.0
Z_TT = 82.0                  # turntable: above the highest point drones leave the rack (part max 6')
SPUR = 10.0                  # spur drone centre distance from the pivot
QX = [RACK1 + DW / 2 + 0.5 + i * (DW + 0.6) for i in range(3)]     # queue column centrelines
X_BACK = QX[-1] + DW / 2 + 1.0
Z_RET = 93.0                 # overhead return (drone shaft height)
Z_TOP = 101.0
STACK_H = 16.0               # 8 shelves @ ~1.3" + dolly + screw hardware
Z_QRAISE = STACK_H + 2.0

# ---------------- frame + floor ----------------
line(XMIN + 1, 0, XMAX - 1, 0, fill="black", width=3)
for x in range(int(XMIN) + 2, int(XMAX) - 1, 3):
    line(x, 0, x - 1.5, -1.5, fill="#999", width=1)
rect(X_FRONT, 0, X_BACK, Z_TOP, outline=C_FR, width=3)

# ---------------- print rack + part + printing drones ----------------
Z_SH = 34.0
rect(RACK0, Z_SH - 1.3, RACK1, Z_SH, fill="#d8c7ec", outline=C_RACK, width=2)       # rack top (drone rails)
rect(4, Z_SH, 28, Z_SH + 1.2, fill=C_SH)                                              # shelf
rect(9, Z_SH + 1.2, 23, 58, fill=C_PART, outline="#b9771c")                          # part so far
text(16, 46, "part", font=fb, anchor="mm")
# U cross beam hint under the drum path
line(1, Z_SH - 1.3, 1, Z_SH - 6, fill=C_RACK, width=2); line(1, Z_SH - 6, 31, Z_SH - 6, fill=C_RACK, width=2)
line(31, Z_SH - 6, 31, Z_SH - 1.3, fill=C_RACK, width=2)
text(16, Z_SH - 7, "print rack (rises as the part grows)", font=fl, fill=C_RACK, anchor="ma")
for cx in (8.0, 24.0):
    drone(cx, 58 + 4.2, 0)
arrow(30, 75, 2, 75, col="#333")
text(16, 76.6, "printing: queue end -> front", font=fb, anchor="md")
for z in range(0, 2):
    pass
for x in range(0, 33, 3):
    line(x, Z_PARTMAX, x + 1.5, Z_PARTMAX, fill="#b9771c", width=2)
text(31, Z_PARTMAX - 0.6, "max part top 6'", font=fl, fill="#b9771c", anchor="ra")

# ---------------- up lift column + turntable ----------------
line(X_UP, 8, X_UP, Z_RET, fill=C_TR, width=4)
drone(X_UP, 68, 90)
arrow(X_UP + 7.5, 50, X_UP + 7.5, 66, col="#333")
text(X_UP, 6.5, "up lift", font=fb, anchor="ma"); text(X_UP, 4.5, "column", font=fb, anchor="ma")
text(X_UP, 2.5, "(parts off here)", font=fl, anchor="ma")
r = SWEEP
for k in range(0, 360, 10):
    a1, a2 = math.radians(k), math.radians(k + 5)
    line(X_UP + r * math.cos(a1), Z_TT + r * math.sin(a1), X_UP + r * math.cos(a2), Z_TT + r * math.sin(a2),
         fill=C_TT, width=2)
d.ellipse([X(X_UP) - 9, Z(Z_TT) - 9, X(X_UP) + 9, Z(Z_TT) + 9], outline=C_TT, width=3)
text(X_UP + 10, Z_TT + 3.2, "turntable 6'10\" up", font=fb, fill=C_TT, anchor="lm")
text(X_UP + 10, Z_TT + 0.9, "0/180 = straight up", font=fl, fill=C_TT, anchor="lm")
text(X_UP + 10, Z_TT - 1.2, "60 = refill, 120 = service", font=fl, fill=C_TT, anchor="lm")

# refill spur: 30 deg uphill toward the front
a = math.radians(150)
line(X_UP + 5 * math.cos(a), Z_TT + 5 * math.sin(a), X_UP + 15 * math.cos(a), Z_TT + 15 * math.sin(a),
     fill=C_TT, width=4)
rx, rz = X_UP + SPUR * math.cos(a), Z_TT + SPUR * math.sin(a)
drone(rx, rz, 150)
rect(X_FRONT + 0.5, rz + 5.5, X_FRONT + 9, rz + 9.5, fill="#f6d8a8", outline="#b9771c", width=2)
text(X_FRONT + 0.8, rz + 11, "REFILL station", font=fb, fill=C_TT, anchor="ld")

# service spur: 30 deg downhill, bend into the service column
a = math.radians(210)
dx, dz = math.cos(a), math.sin(a)
t_hit = (X_UP - X_SV) / -dx
Rb = 8.0
t_bend = t_hit - Rb * math.tan(math.radians(30))
line(X_UP + 5 * dx, Z_TT + 5 * dz, X_UP + t_bend * dx, Z_TT + t_bend * dz, fill=C_TT, width=4)
cxb, czb = X_SV + Rb, Z_TT + t_hit * dz - Rb * math.tan(math.radians(30))
# simple arc: centre (X_SV+Rb, z_end), from angle 210 (on spur) to 180 (on column)
pts = [(X(cxb + Rb * math.cos(math.radians(th))), Z(czb + Rb * math.sin(math.radians(th)))) for th in range(120, 181, 5)]
z_col_top = czb
d.line(pts, fill=C_TT, width=4)
line(X_SV, z_col_top, X_SV, 6, fill=C_TR, width=4)
for cz in (z_col_top - 12, z_col_top - 26, z_col_top - 40):
    drone(X_SV, cz, 270)
arrow(X_SV - 7, z_col_top - 4, X_SV - 7, z_col_top - 18, col="#333")
text(X_FRONT - 1, Z_TT - 16, "SERVICE", font=fb, fill=C_TT, anchor="rm")
text(X_SV - 2, 4.5, "service column", font=fb, anchor="ma")
text(X_SV - 2.5, 2.5, "(park at any height)", font=fl, anchor="ma")

# ---------------- overhead return ----------------
line(X_UP, Z_RET, X_BACK - 1, Z_RET, fill=C_TR, width=4)
for cx in (14,):
    drone(cx, Z_RET, 0)
arrow(22, Z_RET + 9, 52, Z_RET + 9, col="#333")
text(37, Z_RET + 10.3, "overhead return to the back", font=fb, anchor="md")

# ---------------- queue columns ----------------
for i, qx in enumerate(QX):
    zb = 8 if i == 0 else Z_QRAISE
    line(qx, zb, qx, Z_RET, fill=C_TR, width=4)
    for k, cz in enumerate((80, 66, 52, 38) if i else (80, 66, 52, 38, 24)):
        drone(qx, cz, -90)
    text(qx, Z_RET + 2.5, f"Q{i + 1}", font=fb, anchor="md")
arrow(QX[0] - 7, 30, QX[0] - 7, 14, col="#333")
arrow(QX[0] - 1, 9, RACK1 - 1, 9, col="#333")
text(RACK1 - 0.5, 11.5, "to queue end of rack", font=fl, anchor="rm")

# ---------------- shelf storage under Q2 + Q3 ----------------
SX0, SX1 = X_BACK - 1 - 24, X_BACK - 1
for k in range(8):
    z = 3.2 + k * 1.3 + 2.0
    rect(SX0, z, SX1, z + 0.7, fill=C_SH)
rect(SX0 + 4, 1.0, SX1 - 4, 3.0, fill="#3c8d5a")         # dolly
for x in (SX0 + 1, SX1 - 1):
    line(x, 0.5, x, STACK_H, fill=C_SCREW, width=4)          # lead screws (schematic)
text(SX0 + 2.5, STACK_H + 0.6, "8 shelves on lead screws", font=fb, anchor="ld")
# overlap marker with Q1
ox0, ox1 = SX0, QX[0] + DW / 2
if ox1 > ox0:
    rect(ox0, 0, ox1, Z_QRAISE, outline="#c0392b", width=3)
# floor rails + dolly at print column
line(3, 0.8, SX1, 0.8, fill="#3c8d5a", width=3)
rect(8, 1.0, 24, 3.0, fill="#3c8d5a")
text(16, 3.6, "dolly", font=fl, fill="#3c8d5a", anchor="ma")
arrow(26, 5.5, SX0 - 1, 5.5, col="#3c8d5a", w=2)

# ---------------- dimensions ----------------
hdim(X_FRONT, RACK0, -4.5, f"front {fi(RACK0 - X_FRONT)}", above=False)
hdim(RACK0, RACK1, -4.5, f"print rack {fi(RACK1 - RACK0)}", above=False)
hdim(RACK1, X_BACK, -4.5, f"back {fi(X_BACK - RACK1)}", above=False)
hdim(X_FRONT, X_BACK, -9.0, f"overall depth {fi(X_BACK - X_FRONT)}", above=False)
vdim(X_BACK + 2.5, 0, Z_TOP, f"~{fi(Z_TOP)}", left=False)
vdim(X_BACK + 2.5, 0, STACK_H, f"{fi(STACK_H)}", left=False)
vdim(X_FRONT - 1.5, 0, Z_TT, fi(Z_TT), left=True)

# ---------------- notes ----------------
ny = Z(-12) + 10
notes = [
    ("What it shows", None),
    ("Turntable sits IN the up lift column. Snaps in 60 deg steps: 60 = uphill spur to the refill station,", None),
    ("    120 = downhill spur that bends into the service column, 0/180 = straight up the column.", None),
    (f"Front is {fi(RACK0 - X_FRONT)} (your 2 drone widths + margin = {fi(RACK0 - X_FRONT_USER)}). Back is 3 queue columns ({fi(X_BACK - RACK1)}).", None),
    ("Findings", None),
    (f"1. Height: the turntable must sit above the highest point drones leave the print rack (part max 6'),", None),
    (f"    so it is at {fi(Z_TT)}. Its turning drone needs room above it, so the overhead return goes up to {fi(Z_RET)}", None),
    (f"    and the machine grows to ~{fi(Z_TOP)} tall (was ~8'1\").", None),
    ("2. Service drones come down the column facing the up column (their deep side inward), so the two", None),
    (f"    columns sit {fi(X_UP - X_SV)} apart on centre. The front stays about {fi(RACK0 - X_FRONT)}.", None),
    ("3. After refill the drone backs onto the turntable. It must turn back 60 deg (motor reverses the Geneva).", None),
    ("    Snapping on forward to 180 would send it up the column upside down.", None),
    ("4. A 24\" shelf runs ~2\" under Q1 (red box): raise Q1's bottom too, or add ~2\" at the back.", None),
]
for s, _ in notes:
    bold = s in ("What it shows", "Findings")
    d.text((ML, ny), s, font=fnb if bold else fn, fill="black")
    ny += 34 if bold else 30

img = img.crop((0, 0, W, int(ny + 20)))
img.save("V7 Front layout side view 2D.png")
print("saved", img.size, "front", fi(RACK0 - X_FRONT), "back", fi(X_BACK - RACK1), "overall", fi(X_BACK - X_FRONT), "tall", fi(Z_TOP), "col gap", fi(X_UP - X_SV))
