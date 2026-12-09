"""Print time for the reference prints (6 ft solid person, 6 ft hollow suit) on the v7 drone train,
compared with the earlier estimates (current tower, 29-drone ideal) and one ordinary printer with the same head.

Same body model and process as the earlier "ideal mode" estimate (build_scripts/simulate_person.py,
0.2 mm layers, 0.45 mm lines, 3 walls, 15 mm^3/s build head), so the old rows come out unchanged.

Train (v7, 2026-12-03 timetable):
  - frame = V_PRINT / transfer speed (the print stretch, 610 mm, takes PRINT_FR = 33 frames)
  - a print starts every TRAIN_FR frames (15 = 277 mm of travel); the creeping-queue run gave 16 in phase A
  - the rail rises continuously and its tilt keeps each layer flat, so there is no stop between layers
  - each drone comes round once every N x interval; in that time it must print its next layer onto the drum
    and make the pass, and it cannot lap faster than LAP_MIN frames (224, from the speed map)
Run: python print_time_train.py
"""
import math, sys

SRC = r"C:/Users/USER/Documents/SolidCraft Projects/3D Print Fleet/build_scripts/simulate_person.py"
src = open(SRC).read().split("# ---------------- process settings")[0]
g = {"__name__": "x"}; sys.argv = ["x", "."]; exec(src, g)
slice_metrics, H = g["slice_metrics"], g["H"]
mm = [slice_metrics(z + 0.5) for z in range(int(H))]
at = lambda z: mm[min(max(int(z), 0), len(mm) - 1)]

LH, LW, Q, WALLS, PLA = 0.2, 0.45, 15.0, 3, 1.24e-6      # kg per mm^3
PASS, PRINT_FR, LAP_MIN = 610.0, 33, 224
V_PRINT = PASS / PRINT_FR                                  # mm per frame
SPOOL_KG = 1.6


def layer_times(infill):
    out = []
    for i in range(int(H / LH)):
        z = (i + .5) * LH; m = at(z); A, P = m["A"], m["P"]
        a_in = max(0., A - P * WALLS * LW)
        up = at(z + 1.0)["A"]; dn = at(z - 1.0)["A"] if z > 1 else 0.
        skin = min(a_in, max(0., A - up) + max(0., A - dn))
        out.append((WALLS * P * LW + skin + (a_in - skin) * infill) * LH / Q)
    return out


def tower(lt, v, drones=8):                      # earlier estimate: current tower
    cyc = 5 + 600 / v
    return sum(max(cyc, (t + 600 / v) / drones) for t in lt)


def ideal(lt, v, N=29, pitch=277.9):             # earlier estimate: ideal mode, 29 drones
    return sum(max(pitch / v, (t + PASS / v) / N) for t in lt)


def train(lt, v, N, train_fr=15):
    """v7 train: a layer every train_fr frames, unless the drone due next is still printing its layer
    or cannot get round the loop in time"""
    fr = V_PRINT / v                                         # seconds per frame
    gap = train_fr * fr
    lap = LAP_MIN * fr
    tot, slow = 0.0, 0
    for t in lt:
        d = max(gap, (t + PASS / v) / N, lap / N)
        slow += d > gap + 1e-9
        tot += d
    return tot, slow / len(lt)


def one_printer(lt):                             # same head, no travel at all: pure extrusion time
    return sum(lt)


rows = []
for name, inf in (("Solid person", .15), ("Hollow suit", 0.)):
    lt = layer_times(inf)
    kg = sum(lt) * Q * PLA
    print(f"\n{name}: {len(lt)} layers, {kg:.1f} kg, avg layer {sum(lt)/len(lt):.0f} s, max {max(lt):.0f} s,"
          f" one printer {one_printer(lt)/3600:.0f} h ({one_printer(lt)/86400:.1f} days)")
    for v in (50, 100):
        tw, idl = tower(lt, v) / 3600, ideal(lt, v) / 3600
        line = f"  {v:3d} mm/s  tower {tw:5.1f} h  ideal29 {idl:5.1f} h"
        for N, fr in ((20, 15), (20, 16), (22, 15), (29, 15)):
            t, slow = train(lt, v, N, fr)
            line += f" | N{N}/{fr}fr {t/3600:5.1f} h ({slow*100:3.0f}% slow)"
        print(line)
        t20, s20 = train(lt, v, 20, 15)
        t20c, _ = train(lt, v, 20, 16)
        rows.append((name, v, tw, idl, t20 / 3600, t20c / 3600, s20, one_printer(lt) / 3600, kg))
    # drones needed so no layer is print-limited
    for v in (50, 100):
        need = math.ceil(max((t + PASS / v) / (15 * V_PRINT / v) for t in lt))
        print(f"  drones for no slow layers at {v} mm/s: {need}")

print("\nheight per hour at the train rhythm: 50 mm/s %.0f mm/h, 100 mm/s %.0f mm/h" % (
    3600 / (15 * V_PRINT / 50) * LH, 3600 / (15 * V_PRINT / 100) * LH))
print("filament on board, 20 drones x %.1f kg = %.0f kg" % (SPOOL_KG, 20 * SPOOL_KG))
print("\nname, v, tower h, ideal29 h, train20 h, train20(16fr) h, slow share, one printer h, kg")
for r in rows:
    print("%s, %d, %.1f, %.1f, %.1f, %.1f, %.2f, %.0f, %.1f" % r)
