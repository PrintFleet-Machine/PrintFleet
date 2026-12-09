"""2D side-view storyboard: shelf slide to/from the back storage stack + stack lift.
Side view looking along X (print column at left, storage stack at right). Schematic, not to scale.
Run: python storage_slide_2d.py  -> V7 Shelf storage slide 2D.png
"""
from PIL import Image, ImageDraw, ImageFont
import os

PW, PH = 760, 600
COLS, ROWS = 2, 4
HEAD = 120
FOOT = 520
W, H = PW * COLS, HEAD + PH * ROWS + FOOT

F = "C:/Windows/Fonts/"
f_title = ImageFont.truetype(F + "arialbd.ttf", 40)
f_sub = ImageFont.truetype(F + "arial.ttf", 22)
f_ph = ImageFont.truetype(F + "arialbd.ttf", 26)
f_cap = ImageFont.truetype(F + "arial.ttf", 20)
f_lbl = ImageFont.truetype(F + "arial.ttf", 16)
f_lblb = ImageFont.truetype(F + "arialbd.ttf", 16)
f_txt = ImageFont.truetype(F + "arial.ttf", 20)
f_txtb = ImageFont.truetype(F + "arialbd.ttf", 21)

C_UP = "#5a5a5a"; C_COL = "#c9c9c9"; C_RAIL = "#7a7a7a"; C_LIFT = "#1f6fd1"
C_SHELF = "#8a6a3b"; C_EAR = "#4a3519"; C_PAWL = "#c0392b"; C_BELT = "#2e9d5b"; C_DOG = "#d35400"

img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
d.text((30, 18), "Shelf slide to the storage stack + stack lift", font=f_title, fill="black")
d.text((30, 70), "Side view (print column left, storage stack right). Schematic, not to scale.  v7, 2026-12-04",
       font=f_sub, fill="#555")

SY, SZ = 0.27, 0.75           # px per mm
Y0 = -420                     # leftmost Y shown
FLOOR_PX = 470                # panel-local px of z = 0

PITCH = 60                    # shelf thickness = stack pitch
RAIL_TOP = 80                 # floor rail / lift rail top (z)
PAWL_Z = 160                  # underside of the lowest stored shelf
Y_PRINT, Y_STACK = 0, 1500    # shelf centres
DEPTH = 600


def X(ox, y):
    return ox + 30 + (y - Y0) * SY


def Z(oy, z):
    return oy + FLOOR_PX - z * SZ


def rect(ox, oy, y1, y2, z1, z2, **kw):
    d.rectangle([X(ox, y1), Z(oy, z2), X(ox, y2), Z(oy, z1)], **kw)


def base(ox, oy, title):
    d.rectangle([ox + 4, oy + 4, ox + PW - 4, oy + PH - 4], outline="#cccccc", width=2)
    d.text((ox + 20, oy + 14), title, font=f_ph, fill="black")
    # print column uprights (light) + label
    for y in (-330, 330):
        rect(ox, oy, y - 10, y, 0, 540, fill=C_COL)
    d.text((X(ox, -250), Z(oy, 530)), "print column", font=f_lbl, fill="#888")
    # stack uprights + refill/service above
    for y in (Y_STACK - 330, Y_STACK + 320):
        rect(ox, oy, y, y + 10, 0, 500, fill=C_UP)
    rect(ox, oy, Y_STACK - 330, Y_STACK + 330, 500, 545, fill="#e6e6e6")
    d.text((X(ox, Y_STACK - 300), Z(oy, 538)), "refill / service above", font=f_lbl, fill="#777")
    # floor + floor rail (fixed part)
    d.rectangle([ox + 14, Z(oy, 0), ox + PW - 14, Z(oy, 0) + 6], fill="#444")
    rect(ox, oy, -330, Y_STACK - 320, RAIL_TOP - 14, RAIL_TOP, fill=C_RAIL)
    # slide belt: front pulley under the print shelf centre, back pulley under the stack slot centre
    rp = 20 * SZ
    for yc in (Y_PRINT, Y_STACK):
        cx, cz = X(ox, yc), Z(oy, 45)
        d.ellipse([cx - rp, cz - rp, cx + rp, cz + rp], outline=C_BELT, width=3)
    d.line([X(ox, Y_PRINT), Z(oy, 65), X(ox, Y_STACK), Z(oy, 65)], fill=C_BELT, width=3)
    d.line([X(ox, Y_PRINT), Z(oy, 25), X(ox, Y_STACK), Z(oy, 25)], fill=C_BELT, width=3)
    # lift motor at the back
    rect(ox, oy, Y_STACK + 345, Y_STACK + 420, 0, 50, fill="#333")


def lift(ox, oy, top_z, label=False):
    rect(ox, oy, Y_STACK - 315, Y_STACK + 315, top_z - 20, top_z, fill=C_LIFT)
    # screw (behind, at mid depth)
    for z in range(0, int(top_z) + 60, 14):
        d.line([X(ox, Y_STACK + 200), Z(oy, z), X(ox, Y_STACK + 200), Z(oy, z + 7)], fill="#9db9e3", width=3)
    if label:
        d.text((X(ox, Y_STACK - 300), Z(oy, top_z - 22) + 2), "lift rail", font=f_lbl, fill=C_LIFT)


def shelf(ox, oy, yc, z_under, name=None, part=0, pocket=True):
    rect(ox, oy, yc - DEPTH / 2, yc + DEPTH / 2, z_under, z_under + PITCH, fill=C_SHELF, outline="white")
    if pocket:
        rect(ox, oy, yc - 25, yc + 25, z_under, z_under + 22, fill="white")
    for ye in (yc - DEPTH / 2 + 40, yc + DEPTH / 2 - 60):
        rect(ox, oy, ye, ye + 20, z_under, z_under + 18, fill=C_EAR)
    if part:
        rect(ox, oy, yc - 180, yc + 180, z_under + PITCH, z_under + PITCH + part, fill="#e8892b")
    if name:
        d.text((X(ox, yc - 60), Z(oy, z_under + PITCH) + 2), name, font=f_lblb, fill="white")


def stack(ox, oy, n, z_bottom, start=2):
    for i in range(n):
        shelf(ox, oy, Y_STACK, z_bottom + i * PITCH, name=f"S{start + i}")


def pawls(ox, oy, state="out"):
    for y, s in ((Y_STACK - 320, 1), (Y_STACK + 320, -1)):
        x = X(ox, y); z = Z(oy, PAWL_Z)
        reach = 26 if state == "out" else 7
        col = C_PAWL if state == "out" else "#e3a59e"
        d.polygon([(x, z), (x + s * reach, z), (x, z + 14)], fill=col)


def dog(ox, oy, where):
    """where: 'park' (bottom run), 'back' (top of back pulley), 'front' (top of front pulley), or a Y on the top run."""
    if where == "park":
        rect(ox, oy, 686, 714, 3, 25, fill=C_DOG); return
    y = {"back": Y_STACK, "front": Y_PRINT}.get(where, where)
    rect(ox, oy, y - 14, y + 14, 65, 87, fill=C_DOG)


def arrow(ox, oy, y1, z1, y2, z2, txt=None):
    a, b = (X(ox, y1), Z(oy, z1)), (X(ox, y2), Z(oy, z2))
    d.line([a, b], fill="#222", width=5)
    import math
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    p1 = (b[0] - 16 * math.cos(ang - 0.45), b[1] - 16 * math.sin(ang - 0.45))
    p2 = (b[0] - 16 * math.cos(ang + 0.45), b[1] - 16 * math.sin(ang + 0.45))
    d.polygon([b, p1, p2], fill="#222")
    if txt:
        d.text((b[0] + 8, b[1] - 8), txt, font=f_lbl, fill="#222")


def note(ox, oy, y, z, txt, col="#333"):
    d.text((X(ox, y), Z(oy, z)), txt, font=f_lbl, fill=col)


def caption(ox, oy, lines):
    for i, t in enumerate(lines):
        d.text((ox + 22, oy + FLOOR_PX + 18 + i * 24), t, font=f_cap, fill="#222")


panels = [(c * PW, HEAD + r * PH) for r in range(ROWS) for c in range(COLS)]

# 1 ready
ox, oy = panels[0]
base(ox, oy, "1. Stack ready, slot empty")
stack(ox, oy, 5, PAWL_Z, start=1)
pawls(ox, oy, "out"); lift(ox, oy, RAIL_TOP); dog(ox, oy, "park")
for i, (t, c) in enumerate([("grey bar = floor rail (UHMW strips)", "#555"), ("green = slide belt", C_BELT),
                            ("orange = dog (parked on the bottom run)", C_DOG), ("blue = lift rail", C_LIFT),
                            ("red = corner pawls", C_PAWL), ("dark box = lift motor", "#333"),
                            ("brown = empty shelves S1-S5", C_SHELF)]):
    d.text((X(ox, -280), Z(oy, 470) + i * 21), t, font=f_lblb, fill=c)
caption(ox, oy, ["Empty shelves sit on 4 pawls by their corner ears.",
                 "Slot under the stack is empty, lift rail flush with the floor rail."])

# 2 lift takes weight, pawls back
ox, oy = panels[1]
base(ox, oy, "2. Lift takes the stack, pawls pull back")
stack(ox, oy, 5, PAWL_Z + 5, start=1)
pawls(ox, oy, "in"); lift(ox, oy, PAWL_Z + 5); dog(ox, oy, "park")
arrow(ox, oy, Y_STACK - 390, 70, Y_STACK - 390, 170)
caption(ox, oy, ["Lift rises ~85 mm under the bottom shelf (S1) and lifts",
                 "the stack 5 mm. Two small servos pull the pawls back."])

# 3 S1 comes down alone
ox, oy = panels[2]
base(ox, oy, "3. Bottom shelf comes down alone")
stack(ox, oy, 4, PAWL_Z, start=2)
shelf(ox, oy, Y_STACK, RAIL_TOP, name="S1")
pawls(ox, oy, "out"); lift(ox, oy, RAIL_TOP); dog(ox, oy, "park")
arrow(ox, oy, Y_STACK - 390, 170, Y_STACK - 390, 80)
caption(ox, oy, ["Lift lowers a bit, servos let go, S2's ears land on the pawls.",
                 "S1 rides the lift down until it is flush with the floor rail."])

# 4 dog hooks S1
ox, oy = panels[3]
base(ox, oy, "4. Dog swings up into the pocket")
stack(ox, oy, 4, PAWL_Z, start=2)
shelf(ox, oy, Y_STACK, RAIL_TOP, name="S1")
pawls(ox, oy, "out"); lift(ox, oy, RAIL_TOP); dog(ox, oy, "back")
note(ox, oy, 450, 300, "dog in the pocket under S1", C_DOG)
arrow(ox, oy, 1100, 280, 1460, 110)
caption(ox, oy, ["Belt runs a little: the dog comes up around the back pulley",
                 "into the pocket under the shelf. Nothing powered on the shelf."])

# 5 slide to print column
ox, oy = panels[4]
base(ox, oy, "5. Belt drives it to the print column")
stack(ox, oy, 4, PAWL_Z, start=2)
shelf(ox, oy, Y_PRINT, RAIL_TOP, name="S1")
pawls(ox, oy, "out"); lift(ox, oy, RAIL_TOP); dog(ox, oy, "front")
arrow(ox, oy, 1100, 260, 450, 260)
note(ox, oy, 650, 320, "~1.5 m")
caption(ox, oy, ["Dog at the top of the front pulley = shelf exactly in place.",
                 "Worm gearmotor self-locks, holds it against drum drag."])

# 6 return an empty shelf
ox, oy = panels[5]
base(ox, oy, "6. Putting an empty shelf back")
stack(ox, oy, 4, PAWL_Z, start=2)
shelf(ox, oy, 750, RAIL_TOP, name="S1")
pawls(ox, oy, "out"); lift(ox, oy, RAIL_TOP); dog(ox, oy, 750)
arrow(ox, oy, 700, 260, 1300, 260)
caption(ox, oy, ["Parts taken off first. Same belt in reverse: shelf slides into",
                 "the slot, dog drops out of the pocket around the back pulley."])

# 7 lift pushes it into the stack
ox, oy = panels[6]
base(ox, oy, "7. Lift pushes it up into the stack")
stack(ox, oy, 4, PAWL_Z + 5 + PITCH, start=2)
shelf(ox, oy, Y_STACK, PAWL_Z + 5, name="S1")
pawls(ox, oy, "in"); lift(ox, oy, PAWL_Z + 5); dog(ox, oy, "park")
arrow(ox, oy, Y_STACK - 390, 70, Y_STACK - 390, 170)
caption(ox, oy, ["Lift raises S1 and the whole stack. S1's ears push the",
                 "pawls aside on the way up (no servo needed)."])

# 8 back to 1
ox, oy = panels[7]
base(ox, oy, "8. Pawls snap under, lift drops")
stack(ox, oy, 5, PAWL_Z, start=1)
pawls(ox, oy, "out"); lift(ox, oy, RAIL_TOP); dog(ox, oy, "park")
arrow(ox, oy, Y_STACK - 390, 170, Y_STACK - 390, 80)
caption(ox, oy, ["Pawls spring back under S1's ears; lift drops to the floor.",
                 "S1 is the new bottom shelf. Back to step 1."])

# footer: parts + numbers
fy = HEAD + ROWS * PH + 20
col1 = [
    ("Slide (1 motor)", True),
    ("- One belt along the floor centreline, pulleys under the print", False),
    ("  shelf centre and under the stack slot centre (~1.5 m apart).", False),
    ("- One dog on the belt; every shelf has a pocket underneath.", False),
    ("  The dog only enters a pocket at the two pulleys = the two", False),
    ("  stop positions. No cable, no electronics on the shelf.", False),
    ("- Shelves slide on UHMW strips on the floor rails.", False),
    ("- 24 V worm gearmotor (self-locking), HTD 5M belt.", False),
    ("- ~100 mm/s -> ~15 s per move. Rough cost $150-200.", False),
]
col2 = [
    ("Stack lift (1 motor + 2 servos)", True),
    ("- Only ~90 mm stroke (one shelf + clearance).", False),
    ("- 2 short lead screws (one per side, mid-depth) + 2 guide rods", False),
    ("  per side; motor at the back centre, two equal belts", False),
    ("  (same layout you picked for the rack lift).", False),
    ("- T8x2 screws self-lock: stack never drops on power loss.", False),
    ("- 4 corner pawls, sprung; one servo per side pulls them back.", False),
    ("- 8 shelves at ~8 kg = ~65 kg: NEMA23 has plenty of margin.", False),
    ("- Rough cost $200-250. Both parts together ~$350-450.", False),
]
for i, (t, b) in enumerate(col1):
    d.text((30, fy + i * 28), t, font=f_txtb if b else f_txt, fill="#222")
for i, (t, b) in enumerate(col2):
    d.text((PW + 20, fy + i * 28), t, font=f_txtb if b else f_txt, fill="#222")
q = fy + 9 * 28 + 20
d.text((30, q), "Open", font=f_txtb, fill="#222")
d.text((30, q + 30), "- Where parts come off before an empty shelf goes back (a shelf with a part can't go under the stack).",
       font=f_txt, fill="#222")
d.text((30, q + 58), "- How many shelves the stack holds (sets stack height and lift load).", font=f_txt, fill="#222")
d.text((30, q + 86), "- Floor rail + belt in the print column must stay clear of the rack's U cross beams (rack still open).",
       font=f_txt, fill="#222")
d.text((30, q + 114), "- Costs are rough guesses, not quotes.", font=f_txt, fill="#222")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "V7 Shelf storage slide 2D.png")
img.save(out)
print(out, img.size)
