"""How many drones speed up a print on v17 (2026-12-08). Same body model and process as print_time_v16.py.
Application = time a drone spends rolling its layer onto the part along the 2'1.8" (656 mm) print run.
A new layer lands every PITCH / v. Each drone must print its next layer (8 heads, EFF balance) during its lap;
lap = max(print time + its own pass, travel lap). Drones beyond lap / gap just queue."""
import sys
exec(open("../v16/print_time_v16.py").read().split('if __name__')[0])
RUN, LOOP = 656.0, 6131.0
def fleet(lt, v, N, heads=8, eff=0.75, pitch=16 * IN, vt=200.0):
    gap = pitch / v; lap_min = RUN / v + (LOOP - RUN) / vt
    return sum(max(gap, (t / (heads * eff) + RUN / v) / N, lap_min / N) for t in lt) / 3600
for name, inf in (("Solid person", .15), ("Hollow suit", 0.)):
    lt = layer_times(inf, 0.2)
    print(f"\n{name}, 0.2 mm: {len(lt)} layers, one head {sum(lt)/3600:.0f} h, biggest layer {max(lt):.0f} s,"
          f" median {sorted(lt)[len(lt)//2]:.0f} s (one head)")
    for app in (5, 10):
        v = RUN / app
        for pitch in (16, 10.2):
            floor = len(lt) * pitch * IN / v / 3600
            row = f"  apply {app:2d} s ({v/IN:.1f}\"/s), {pitch}\" spacing, floor {floor:4.1f} h |"
            for N in (4, 6, 8, 10, 12, 14, 16, 20, 30):
                row += f" {N}:{fleet(lt, v, N, pitch=pitch*IN):5.1f}"
            print(row)
    print(f"  one printer, 8 heads at 75%: {sum(lt)/6/3600:.0f} h")
