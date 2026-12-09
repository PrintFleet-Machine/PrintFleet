"""Print time on v18 core (nose to tail), 2026-12-08. Same body model and process as print_time_v16.py
(0.2 mm layers, 3 walls, 15 mm^3/s per head, solid = 15% infill, suit = walls only), so rows compare with v7/v16/v17.

v18: drones 10.4" (264.2 mm) apart on the 656 mm print run, back to back; a layer lands every PITCH / v.
Each drone has its lap (N x gap) minus its own pass to print its next layer with 8 heads at EFF balance.
If it cannot finish, the train spaces out (press speed unchanged, wider gaps) -> the max() below.
Off the run the drones must average (LOOP - RUN) / (N*gap - RUN/v); reported so travel speed can be judged.
More drones = more columns = longer loop; spacing stays 10.4", so the lap grows with N.
Run: python print_time_v18.py
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "v16", "print_time_v16.py")).read().split('if __name__')[0])

RUN, LOOP18 = 656.0, 6817.0          # print run 2'1.8", v18 loop 22'4.3"
P18, P17 = 10.4 * IN, 16 * IN


def fleet_v18(lt, v, N, eff=0.75, heads=8, pitch=P18):
    gap = pitch / v
    tot = slow = 0
    for t in lt:
        d = max(gap, (t / (heads * eff) + RUN / v) / N)
        slow += d > gap + 1e-9; tot += d
    return tot / 3600, slow / len(lt)


def fleet_v17(lt, v, N, eff=0.75, heads=8, pitch=P17, vt=200.0, loop=6131.0):
    gap = pitch / v; lap_min = RUN / v + (loop - RUN) / vt
    return sum(max(gap, (t / (heads * eff) + RUN / v) / N, lap_min / N) for t in lt) / 3600


if __name__ == "__main__":
    for name, inf in (("Solid person", .15), ("Hollow suit", 0.)):
        lt = layer_times(inf, 0.2)
        print(f"\n{name}: {len(lt)} layers, one head {sum(lt)/3600:.0f} h, one printer 8 heads@75% {sum(lt)/6/3600:.0f} h")
        for v in (50, 100):
            gap = P18 / v
            vt = (LOOP18 - RUN) / (13 * gap - RUN / v)
            floor = len(lt) * gap / 3600
            h13, s13 = fleet_v18(lt, v, 13)
            print(f"  {v} mm/s: v18 13 drones {h13:5.1f} h ({s13*100:.0f}% of layers print-limited), floor {floor:.1f} h,"
                  f" off-run avg {vt:.0f} mm/s ({vt/IN:.1f}\"/s) | v17 10: {fleet_v17(lt, v, 10):.1f} h, 14: {fleet_v17(lt, v, 14):.1f} h")
            print("     more drones:", " ".join(f"{N}:{fleet_v18(lt, v, N)[0]:.1f}" for N in (13, 16, 20, 26, 32, 40)))
            print("     eff 1.0     :", " ".join(f"{N}:{fleet_v18(lt, v, N, eff=1.0)[0]:.1f}" for N in (13, 16, 20, 26, 32, 40)))
