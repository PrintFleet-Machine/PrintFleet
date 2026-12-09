"""Layer-height sweep on v18 core (13 drones, 10.4" apart), 2026-12-08.
Same body model as print_time_v18.py (6 ft solid person 15% infill, 6 ft hollow suit, 3 walls),
but line width and per-head melt rate follow the nozzle:
  line width = ~1.1 x nozzle; time per layer per head = layer volume / head flow cap.
A layer lands every 10.4" / v. If a drone's 8 heads (75% balance) can't lay its layer in one lap,
the train spaces out -> slower.
Floor = layers x 10.4" / v (press-speed limit). Need = smallest train (spacing kept at 10.4")
that gets within 2% of the floor.
Run: python print_time_layers_v18.py
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "print_time_v18.py")).read()
exec(_src[:_src.index("\nif __name__ ==")])

# (label, layer mm, nozzle mm, line width mm, head flow cap mm^3/s, hotend class)
CFG = [
    ("0.1 / 0.4 std",     0.1, 0.4, 0.45, 15, "standard"),
    ("0.2 / 0.4 std",     0.2, 0.4, 0.45, 15, "standard (baseline)"),
    ("0.3 / 0.6 std",     0.3, 0.6, 0.65, 15, "standard"),
    ("0.3 / 0.6 HF",      0.3, 0.6, 0.65, 30, "high-flow (Volcano)"),
    ("0.4 / 0.6 std",     0.4, 0.6, 0.65, 15, "standard"),
    ("0.4 / 0.6 HF",      0.4, 0.6, 0.65, 30, "high-flow (Volcano)"),
    ("0.6 / 0.8 HF",      0.6, 0.8, 0.90, 30, "high-flow (Volcano)"),
    ("0.6 / 0.8 UHF",     0.6, 0.8, 0.90, 50, "ultra-high-flow"),
    ("0.8 / 1.2 HF",      0.8, 1.2, 1.30, 30, "high-flow (Volcano)"),
    ("0.8 / 1.2 UHF",     0.8, 1.2, 1.30, 50, "ultra-high-flow"),
]


def layer_times_n(infill, lh, lw, q):
    out = []
    for i in range(int(H / lh)):
        z = (i + .5) * lh; m = at(z); A, P = m["A"], m["P"]
        a_in = max(0., A - P * WALLS * lw)
        up = at(z + 1.0)["A"]; dn = at(z - 1.0)["A"] if z > 1 else 0.
        skin = min(a_in, max(0., A - up) + max(0., A - dn))
        out.append((WALLS * P * lw + skin + (a_in - skin) * infill) * lh / q)
    return out


def drones_needed(lt, v, tol=0.02):
    fl = len(lt) * P18 / v / 3600
    for N in range(13, 200):
        if fleet_v18(lt, v, N)[0] <= fl * (1 + tol):
            return N
    return 999


if __name__ == "__main__":
    for name, inf in (("Solid person (15% infill)", .15), ("Hollow suit (walls only)", 0.)):
        print(f"\n{name}")
        print(f"{'layer/nozzle':16s} {'layers':>6s} | 50 mm/s: 13 dr  floor need | 100 mm/s: 13 dr  20 dr  26 dr  floor need")
        for lab, lh, nz, lw, q, cls in CFG:
            lt = layer_times_n(inf, lh, lw, q)
            f50, f100 = len(lt) * P18 / 50 / 3600, len(lt) * P18 / 100 / 3600
            print(f"{lab:16s} {len(lt):6d} | {fleet_v18(lt, 50, 13)[0]:13.1f} {f50:6.1f} {drones_needed(lt, 50):4d} |"
                  f" {fleet_v18(lt, 100, 13)[0]:14.1f} {fleet_v18(lt, 100, 20)[0]:6.1f} {fleet_v18(lt, 100, 26)[0]:6.1f}"
                  f" {f100:6.1f} {drones_needed(lt, 100):4d}")
