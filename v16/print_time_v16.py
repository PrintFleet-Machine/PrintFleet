"""Print time for the reference prints (6 ft solid person, 6 ft hollow suit) on v16b, 2026-12-08.
Same body model and process as every earlier estimate (build_scripts/simulate_person.py: 0.2 mm layers,
0.45 mm lines, 3 walls, 15 mm^3/s per build head, solid = 15% infill, suit = walls only), so rows compare
directly with v7's print_time_train.py.

v16b numbers:
  - 10 drones on the loop, 8 heads per drone; the heads split each layer, at EFF of perfect balance
  - print run 2'1.8" (656 mm) and tilted, so drones press back to back: a layer every PITCH / v
  - PITCH: 16" as drawn in the v16b GIF; ~9" is the tightest nose-to-tail train (body 8.7")
  - each drone has N x interval to print its next layer, minus its own pass (conservative, as in v7)
  - loop 19'6.5"; off the print run a drone travels at up to V_TRAVEL (assumed, not measured)
  - max print height 5'5.7" (1668 mm): a 6 ft part does NOT fit standing; reported, not hidden
Run: python print_time_v16.py
"""
import sys

SRC = r"C:/Users/USER/Documents/SolidCraft Projects/3D Print Fleet/build_scripts/simulate_person.py"
src = open(SRC).read().split("# ---------------- process settings")[0]
g = {"__name__": "x"}; sys.argv = ["x", "."]; exec(src, g)
slice_metrics, H = g["slice_metrics"], g["H"]
mm = [slice_metrics(z + 0.5) for z in range(int(H))]
at = lambda z: mm[min(max(int(z), 0), len(mm) - 1)]

LW, Q, WALLS, PLA = 0.45, 15.0, 3, 1.24e-6
IN = 25.4
RUN, LOOP, V_TRAVEL = 656.0, 5956.0, 200.0
MAX_H = 1668.0


def layer_times(infill, lh):
    """single-head extrusion time per layer (s)"""
    out = []
    for i in range(int(H / lh)):
        z = (i + .5) * lh; m = at(z); A, P = m["A"], m["P"]
        a_in = max(0., A - P * WALLS * LW)
        up = at(z + 1.0)["A"]; dn = at(z - 1.0)["A"] if z > 1 else 0.
        skin = min(a_in, max(0., A - up) + max(0., A - dn))
        out.append((WALLS * P * LW + skin + (a_in - skin) * infill) * lh / Q)
    return out


def fleet(lt, v, N=10, heads=8, eff=0.75, pitch=16 * IN):
    gap = pitch / v
    lap_min = RUN / v + (LOOP - RUN) / V_TRAVEL
    tot = slow = 0
    for t in lt:
        d = max(gap, (t / (heads * eff) + RUN / v) / N, lap_min / N)
        slow += d > gap + 1e-9; tot += d
    return tot / 3600, slow / len(lt)


if __name__ == "__main__":
    print(f"model height {H:.0f} mm; v16 max print height {MAX_H:.0f} mm -> fits: {H <= MAX_H}")
    for name, inf in (("Solid person", .15), ("Hollow suit", 0.)):
        for lh in (0.2, 0.3):
            lt = layer_times(inf, lh)
            kg = sum(lt) * Q * PLA
            print(f"\n{name}, {lh} mm layers: {len(lt)} layers, {kg:.1f} kg, one head {sum(lt)/3600:.0f} h"
                  f" (max layer {max(lt):.0f} s, avg {sum(lt)/len(lt):.0f} s)")
            for v in (25, 50, 61, 100):
                row = f"  {v:3d} mm/s ({v/IN:.1f} in/s):"
                for pitch in (16, 9):
                    for eff in (0.75, 1.0):
                        h, s = fleet(lt, v, eff=eff, pitch=pitch * IN)
                        row += f" | p{pitch}\" e{eff:.2f} {h:5.1f} h ({s*100:3.0f}% print-limited)"
                print(row)
