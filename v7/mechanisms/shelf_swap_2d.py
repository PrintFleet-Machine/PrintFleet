"""2D front-view storyboard of the shelf swap: the print rack is also the shelf lift.
Schematic, not to scale. Run: python shelf_swap_2d.py  -> V7 Shelf swap 2D.png
"""
from PIL import Image, ImageDraw, ImageFont
import os

PW, PH = 700, 860          # panel size
COLS, ROWS = 2, 4
HEAD = 120
W, H = PW * COLS, HEAD + PH * ROWS

F = "C:/Windows/Fonts/"
f_title = ImageFont.truetype(F + "arialbd.ttf", 40)
f_sub = ImageFont.truetype(F + "arial.ttf", 22)
f_ph = ImageFont.truetype(F + "arialbd.ttf", 26)
f_cap = ImageFont.truetype(F + "arial.ttf", 20)
f_lbl = ImageFont.truetype(F + "arial.ttf", 17)
f_lblb = ImageFont.truetype(F + "arialbd.ttf", 17)

C_UP = "#5a5a5a"; C_TOOTH = "#8c8c8c"; C_SCREW = "#b5b5b5"
C_RAIL = "#1f6fd1"; C_SHELF = "#8a6a3b"; C_PART = "#e8892b"
C_DRONE = "#2e9d5b"; C_CATCH = "#c0392b"; C_RET = "#dbe9f8"; C_ARROW = "#222222"

img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

d.text((30, 18), "Shelf swap: the print rack is also the shelf lift", font=f_title, fill="black")
d.text((30, 70), "Front view, looking along the drone travel. Schematic, not to scale.  v7, 2026-12-04",
       font=f_sub, fill="#555")

FLOOR = 760
L_UP, R_UP = 60, 640          # uprights (inner faces)
L_SCR, R_SCR = 97, 603        # lift screws
L_RAIL, R_RAIL = (82, 112), (588, 618)
SH_X = (130, 570)             # shelf plate
TAB_L, TAB_R = (100, 130), (570, 600)


def P(ox, oy, x, y):
    return ox + x, oy + y


def frame(ox, oy, title, show_budget=False):
    d.rectangle([ox + 4, oy + 4, ox + PW - 4, oy + PH - 4], outline="#cccccc", width=2)
    d.text((ox + 20, oy + 14), title, font=f_ph, fill="black")
    # overhead return lane
    d.rectangle([*P(ox, oy, L_UP + 16, 82), *P(ox, oy, R_UP - 16, 150)], fill=C_RET)
    d.text(P(ox, oy, 180, 84), "overhead return lane (1 drone tall)", font=f_lbl, fill="#2b5a8c")
    drone(ox, oy, 150, ghost=True, small=True)
    # top bar + uprights
    d.rectangle([*P(ox, oy, L_UP - 12, 62), *P(ox, oy, R_UP + 12, 76)], fill=C_UP)
    for x in (L_UP, R_UP):
        xa = x - 12 if x == L_UP else x
        d.rectangle([*P(ox, oy, xa, 62), *P(ox, oy, xa + 12, FLOOR)], fill=C_UP)
    # tooth strips (flat top faces, ratchet)
    for y in range(160, FLOOR - 4, 10):
        d.polygon([P(ox, oy, L_UP, y), P(ox, oy, L_UP + 8, y), P(ox, oy, L_UP, y + 10)], fill=C_TOOTH)
        d.polygon([P(ox, oy, R_UP, y), P(ox, oy, R_UP - 8, y), P(ox, oy, R_UP, y + 10)], fill=C_TOOTH)
    # lift screws
    for x in (L_SCR, R_SCR):
        for y in range(80, FLOOR, 12):
            d.line([P(ox, oy, x, y), P(ox, oy, x, y + 6)], fill=C_SCREW, width=3)
    # offset lift motor
    d.rectangle([*P(ox, oy, R_UP + 14, 44), *P(ox, oy, R_UP + 46, 74)], fill="#333")
    # floor + floor rails
    d.rectangle([*P(ox, oy, 20, FLOOR), *P(ox, oy, PW - 20, FLOOR + 8)], fill="#444")
    for x in (200, 470):
        d.rectangle([*P(ox, oy, x, 734), *P(ox, oy, x + 30, FLOOR)], fill="#999")
    if show_budget:
        d.text(P(ox, oy, R_UP - 150, 42), "lift motor (offset)", font=f_lbl, fill="#333")


def dim(ox, oy, x, y1, y2, txt):
    d.line([P(ox, oy, x, y1 + 2), P(ox, oy, x, y2 - 2)], fill="#666", width=2)
    for y in (y1 + 2, y2 - 2):
        d.line([P(ox, oy, x - 6, y), P(ox, oy, x + 6, y)], fill="#666", width=2)


def rails(ox, oy, y, ghost=False):
    col = "#a9c7ef" if ghost else C_RAIL
    for a, b in (L_RAIL, R_RAIL):
        d.rectangle([*P(ox, oy, a, y), *P(ox, oy, b, y + 14)], fill=col)


def drone(ox, oy, rail_y, ghost=False, small=False):
    col = "#9fd3b4" if ghost else C_DRONE
    top = rail_y + (-58 if small else 14)
    if small:
        x1, x2 = 230, 470
        d.rectangle([*P(ox, oy, x1, rail_y - 58 + 12), *P(ox, oy, x2, rail_y - 58 + 50)], fill=col)
        return
    # wheels on both rails, body spanning between them, heads hanging down
    d.line([P(ox, oy, 112, rail_y + 7), P(ox, oy, 588, rail_y + 7)], fill=col, width=4)
    d.rectangle([*P(ox, oy, 210, top), *P(ox, oy, 490, top + 38)], fill=col)
    for hx in (260, 340, 420):
        d.polygon([P(ox, oy, hx - 10, top + 38), P(ox, oy, hx + 10, top + 38), P(ox, oy, hx, top + 56)],
                  fill="#1d6b3d")


def shelf(ox, oy, y, part_h, name, catch="out"):
    """y = top surface of shelf plate. catch: 'out' (on teeth), 'in' (held in), None."""
    if part_h:
        d.rectangle([*P(ox, oy, 230, y - part_h), *P(ox, oy, 470, y)], fill=C_PART)
        d.text(P(ox, oy, 320, y - part_h / 2 - 10), "part " + name, font=f_lblb, fill="white")
    d.rectangle([*P(ox, oy, SH_X[0], y), *P(ox, oy, SH_X[1], y + 12)], fill=C_SHELF)
    for a, b in (TAB_L, TAB_R):
        d.rectangle([*P(ox, oy, a, y), *P(ox, oy, b, y + 12)], fill="#5e4524")
    d.text(P(ox, oy, SH_X[0] + 8, y + 13), "shelf " + name, font=f_lbl, fill=C_SHELF)
    if catch == "out":
        d.polygon([P(ox, oy, 100, y + 12), P(ox, oy, L_UP + 2, y + 12), P(ox, oy, 100, y + 22)], fill=C_CATCH)
        d.polygon([P(ox, oy, 600, y + 12), P(ox, oy, R_UP - 2, y + 12), P(ox, oy, 600, y + 22)], fill=C_CATCH)
    elif catch == "in":
        d.polygon([P(ox, oy, 100, y + 12), P(ox, oy, 88, y + 12), P(ox, oy, 100, y + 20)], fill=C_CATCH)
        d.polygon([P(ox, oy, 600, y + 12), P(ox, oy, 612, y + 12), P(ox, oy, 600, y + 20)], fill=C_CATCH)


def arrow(ox, oy, x, y1, y2, txt=None, horiz=False):
    if horiz:
        d.line([P(ox, oy, y1, x), P(ox, oy, y2, x)], fill=C_ARROW, width=5)
        s = 1 if y2 > y1 else -1
        d.polygon([P(ox, oy, y2, x), P(ox, oy, y2 - 16 * s, x - 10), P(ox, oy, y2 - 16 * s, x + 10)], fill=C_ARROW)
        if txt:
            d.text(P(ox, oy, min(y1, y2), x + 12), txt, font=f_lbl, fill=C_ARROW)
        return
    d.line([P(ox, oy, x, y1), P(ox, oy, x, y2)], fill=C_ARROW, width=5)
    s = 1 if y2 > y1 else -1
    d.polygon([P(ox, oy, x, y2), P(ox, oy, x - 10, y2 - 16 * s), P(ox, oy, x + 10, y2 - 16 * s)], fill=C_ARROW)
    if txt:
        d.text(P(ox, oy, x + 12, (y1 + y2) / 2 - 10), txt, font=f_lbl, fill=C_ARROW)


def caption(ox, oy, lines):
    for i, t in enumerate(lines):
        d.text(P(ox, oy, 24, 780 + i * 24), t, font=f_cap, fill="#222")


def note(ox, oy, x, y, txt, col="#333", bold=False):
    d.text(P(ox, oy, x, y), txt, font=f_lblb if bold else f_lbl, fill=col)


panels = [(c * PW, HEAD + r * PH) for r in range(ROWS) for c in range(COLS)]

# 1 printing on shelf A
ox, oy = panels[0]
frame(ox, oy, "1. Printing on shelf A (floor)", show_budget=True)
shelf(ox, oy, 720, 220, "A", catch=None)
rails(ox, oy, 430)
drone(ox, oy, 430)
note(ox, oy, 150, 400, "rack rail (rides the screw)", C_RAIL)
note(ox, oy, 360, 400, "drone (1 drone tall)", "#1d6b3d")
note(ox, oy, 160, 222, "print zone: up to ~6 ft from the floor", "#555")
caption(ox, oy, ["Rack has only two side rails, nothing across the middle.",
                 "Lift motor sits off to the side (belts to both screws)."])

# 2 drones leave, rack drops around shelf A
ox, oy = panels[1]
frame(ox, oy, "2. Print done: rack drops around A")
shelf(ox, oy, 720, 220, "A", catch=None)
rails(ox, oy, 430, ghost=True)
rails(ox, oy, 742)
arrow(ox, oy, 150, 445, 690)
note(ox, oy, 480, 300, "rails pass", "#222")
note(ox, oy, 480, 320, "outside the shelf", "#222")
note(ox, oy, 200, 230, "drones wait in the queue columns", "#1d6b3d")
caption(ox, oy, ["Shelf is narrower than the rail gap. Ramped tabs get",
                 "pushed in as the rails go down, then pop back out."])

# 3 rack lifts A
ox, oy = panels[2]
frame(ox, oy, "3. Rack lifts shelf A")
shelf(ox, oy, 480, 220, "A", catch="in")
rails(ox, oy, 492)
arrow(ox, oy, 676, 700, 520)
note(ox, oy, 150, 540, "tabs sit on the rails", C_RAIL)
note(ox, oy, 150, 562, "catches held in while carried", C_CATCH)
caption(ox, oy, ["Rails come up under the tabs and carry the shelf.",
                 "No extra motor: the rack's own screws do the lifting."])

# 4 A parks high
ox, oy = panels[3]
frame(ox, oy, "4. A parks as high as it fits")
shelf(ox, oy, 385, 220, "A", catch="out")
rails(ox, oy, 600)
arrow(ox, oy, 676, 420, 580)
note(ox, oy, 150, 436, "catches out, resting on teeth", C_CATCH)
note(ox, oy, 150, 616, "rack drops away", C_RAIL)
caption(ox, oy, ["Rack lowers a little, takes its weight off, catches spring",
                 "onto the nearest tooth (10 mm pitch = any height)."])

# 5 shelf B in, printing resumes
ox, oy = panels[4]
frame(ox, oy, "5. Shelf B slides in, print B")
shelf(ox, oy, 385, 220, "A", catch="out")
shelf(ox, oy, 720, 120, "B", catch=None)
rails(ox, oy, 530)
drone(ox, oy, 530)
note(ox, oy, 130, 470, "B slid in from the back stack (into the page)", "#555")
caption(ox, oy, ["Rack rises to print height above B. Printing never",
                 "stops mid-part; the pause is only between prints."])

# 6 B parks under A, print C
ox, oy = panels[5]
frame(ox, oy, "6. B parks just under A, print C")
shelf(ox, oy, 385, 220, "A", catch="out")
shelf(ox, oy, 575, 170, "B", catch="out")
shelf(ox, oy, 720, 30, "C", catch=None)
rails(ox, oy, 620)
drone(ox, oy, 620)
d.line([P(ox, oy, 480, 397), P(ox, oy, 480, 405)], fill="#c00", width=2)
note(ox, oy, 486, 392, "small gap", "#c00")
caption(ox, oy, ["Computer knows each part's height from the slicer and",
                 "parks the shelf just high enough to clear the one above."])

# 7 unload
ox, oy = panels[6]
frame(ox, oy, "7. Unload: lowest shelf first")
shelf(ox, oy, 385, 220, "A", catch="out")
shelf(ox, oy, 575, 170, "B", catch="in")
rails(ox, oy, 587)
arrow(ox, oy, 676, 600, 720)
arrow(ox, oy, 690, 330, 140, horiz=True)
note(ox, oy, 150, 664, "C already slid out", "#222")
note(ox, oy, 150, 606, "rack takes B's weight: catches pull in", C_CATCH)
caption(ox, oy, ["Rack lifts B a hair, catches retract, rack carries B",
                 "to the floor rails, B slides out. Then A the same way."])

# 8 detail
ox, oy = panels[7]
d.rectangle([ox + 4, oy + 4, ox + PW - 4, oy + PH - 4], outline="#cccccc", width=2)
d.text((ox + 20, oy + 14), "8. Close-up: catch on the tooth strip", font=f_ph, fill="black")


def closeup(cx, cy, carried):
    # upright + teeth
    d.rectangle([cx, cy, cx + 30, cy + 300], fill=C_UP)
    for y in range(cy, cy + 300, 30):
        d.polygon([(cx + 30, y), (cx + 52, y), (cx + 30, y + 30)], fill=C_TOOTH)
    # shelf corner block
    sx, sy = cx + 110, cy + 110
    d.rectangle([sx, sy, sx + 160, sy + 36], fill=C_SHELF)
    d.text((sx + 40, sy + 8), "shelf", font=f_lblb, fill="white")
    # catch (pivot at sx, sy+36)
    tip = cx + 34 if not carried else sx - 18
    d.polygon([(sx, sy + 36), (tip, sy + 36 + (0 if not carried else 0)), (sx, sy + 66)], fill=C_CATCH)
    d.ellipse([sx - 6, sy + 30, sx + 6, sy + 42], fill="black")
    # release lever + rail
    if carried:
        d.rectangle([sx + 20, sy + 50, sx + 110, sy + 66], fill=C_RAIL)
        d.text((sx + 30, sy + 70), "rail", font=f_lblb, fill=C_RAIL)
        d.line([(sx + 20, sy + 50), (sx + 4, sy + 60)], fill="black", width=4)
    else:
        d.text((sx + 30, sy + 80), "rail gone", font=f_lbl, fill="#999")


closeup(ox + 30, oy + 90, carried=True)
d.text((ox + 30, oy + 400), "Carried: rail pushes the lever,", font=f_lbl, fill="#222")
d.text((ox + 30, oy + 420), "catch held in, shelf moves freely", font=f_lbl, fill="#222")
closeup(ox + 360, oy + 90, carried=False)
d.text((ox + 360, oy + 400), "Let go: spring pushes catch out,", font=f_lbl, fill="#222")
d.text((ox + 360, oy + 420), "it drops onto the next tooth", font=f_lbl, fill="#222")

lines = [
    ("Why it's fully variable", True),
    ("Teeth run the whole height, about 10 mm apart. A shelf parks", False),
    ("at most 10 mm above where the computer aimed it.", False),
    ("", False),
    ("Where things sit (top view)", True),
    ("Tooth strips are at the front and back corners of each upright;", False),
    ("the rack rail is in between, so catch and rail don't collide.", False),
    ("", False),
    ("Still to check", True),
    ("- Rail sliding DOWN past a shelf must push its tabs in without", False),
    ("  tripping the catch release at the wrong moment.", False),
    ("- Rail stiffness with nothing across the middle.", False),
    ("- Shelf in/out of the back stack: not designed yet.", False),
]
y = oy + 470
for t, b in lines:
    d.text((ox + 30, y), t, font=f_lblb if b else f_lbl, fill="#222")
    y += 26

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "V7 Shelf swap 2D.png")
img.save(out)
print(out, img.size)
