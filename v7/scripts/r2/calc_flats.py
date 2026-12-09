"""Flat lengths for the drone train (lead-in before the print stretch, lead-out after it).

Steady train: every drone runs the same motion, 15 frames after the one ahead (15 x V_PRINT = 277 mm apart on
the print stretch). Drones go as fast as the track lets them (VMAX 50, ACC 8, VARC 20 in the r140 corners).
  lead-out: a drone leaves the stretch at V_PRINT and speeds up; the next one is still printing 277 behind.
  lead-in : the latest possible arrival: the drone comes down Down 2, round the corner, then brakes on the flat
            to reach the stretch exactly at V_PRINT, exactly 15 frames after the one ahead.
Clash test = the real drone boxes (body, shaft hanger, grips) with the sim's 10 mm margin, checked every 1/8 frame.
Run: python calc_flats.py
"""
import math
from _emt_path import Path, MAIN_V, Y_UP, Y_FRONT, PZ_A, ZT

VMAX, ACC, VARC = 50.0, 8.0, 20.0
PRINT_FR, PASS = 33, 610.0
U = PASS / PRINT_FR                 # 18.48 mm/frame
GAPF = 15                           # frames between print starts in the train
MARGIN = 10.0


def boxes(y, z, dy, dz):
    sy, sz = y, z + 125.0
    ny, nz = dz, -dy
    xs, zs = [sy - 30, sy + 30], [sz - 30, sz + 30]
    for sg in (-1, 1):
        cy, cz = sy + sg * 45 * dy + 68.4 * ny, sz + sg * 45 * dz + 68.4 * nz
        xs += [cy - 15, cy + 15]; zs += [cz - 15, cz + 15]
        for b in (-10.0, 79.0):
            xs.append(sy + sg * 60 * dy + b * ny); zs.append(sz + sg * 60 * dz + b * nz)
    return ((y - 125, y + 125, z - 102, z + 166), (y - 11, y + 11, z - 105, z + 136),
            (min(xs), max(xs), min(zs), max(zs)))


def gap(A, B):
    return min(max(a[0] - b[1], b[0] - a[1], a[2] - b[3], b[2] - a[3]) for a, b in zip(A, B))


def track(li, lo, pz=PZ_A):
    yf = Y_FRONT - li - lo
    V = list(MAIN_V)
    V[0] = ((yf, ZT), 150.0)
    V[6] = ((Y_UP, pz), 140.0)
    V[7] = ((yf, pz), 140.0)
    P = Path(V, True)
    s6 = P.s_of("seg6")[0]
    arcs = [(P.pc[i], P.pc[i + 1]) for i, p in enumerate(P.P) if p[0] == "A"]
    return P, s6 + li, s6 + li + PASS, arcs


def vlim(s, arcs, fwd):
    """speed cap at s: VARC in a corner, braking room to the next corner in the direction of travel"""
    v = VMAX
    for a0, a1 in arcs:
        if a0 - 1e-6 <= s <= a1 + 1e-6: return VARC
        d = (a0 - s) if fwd else (s - a1)
        if d > 0: v = min(v, math.sqrt(VARC ** 2 + 2 * ACC * d))
    return v


def run(s0, v0, arcs, fwd, n):
    """positions per frame driving forward (fwd) from (s0, v0), or the arrival profile traced backwards"""
    s, v, out = s0, v0, [s0]
    for _ in range(n):
        v = min(v + ACC, vlim(s, arcs, fwd))
        s = s + v if fwd else s - v
        out.append(s)
    return out


def worst(P, pa, pb):
    """smallest gap between two drones moving along P, pa/pb = per-frame positions, checked at 1/8 frame"""
    g = 1e9
    for k in range(len(pa) - 1):
        for j in range(8):
            t = j / 8
            a = pa[k] + (pa[k + 1] - pa[k]) * t
            b = pb[k] + (pb[k + 1] - pb[k]) * t
            g = min(g, gap(boxes(*P.at(a)), boxes(*P.at(b))))
    return g


def lead_out(lo, li=300.0):
    P, S0, S1, arcs = track(li, lo)
    n = 60
    lead = run(S1, U, arcs, True, n)                                   # finished drone, t = 0 at the stretch end
    foll = [S1 - GAPF * U + U * t if t <= GAPF else lead[t - GAPF] for t in range(n + 1)]
    return worst(P, lead, foll)


def lead_in(li, lo=300.0):
    P, S0, S1, arcs = track(li, lo)
    n = 60
    back = run(S0, U, arcs, False, n)[::-1]                           # arrival profile, ends at S0 at time n
    me = back                                                          # me[t], t = 0..n (n = my print start)
    ahead = [back[t + GAPF] if t + GAPF <= n else S0 + U * (t + GAPF - n) for t in range(n + 1)]
    return worst(P, ahead, me), back


def min_len(fn):
    for L in range(0, 801, 5):
        if fn(float(L)) >= MARGIN: return L
    return None


if __name__ == "__main__":
    print(f"V_PRINT {U:.2f} mm/frame, train gap {GAPF * U:.1f} mm, margin {MARGIN} mm")
    print("\nlead-out (gap between the drone leaving and the one still printing behind it):")
    for L in (0, 100, 150, 200, 250, 300):
        print(f"  Lo {L:4d}: worst gap {lead_out(float(L)):7.1f}")
    lo_min = min_len(lead_out)
    print("  minimum Lo:", lo_min)
    print("\nlead-in (gap between the drone arriving and the one printing ahead of it):")
    for L in (0, 100, 200, 250, 300, 350):
        print(f"  Li {L:4d}: worst gap {lead_in(float(L))[0]:7.1f}")
    li_min = min_len(lambda L: lead_in(L)[0])
    print("  minimum Li:", li_min)
    # path spacing needed in the corner vs on the stretch
    P, S0, S1, arcs = track(300.0, 300.0)
    g, back = lead_in(300.0)
    print("\narrival profile at Li 300 (mm/frame, last 20 frames):", [round(back[k + 1] - back[k], 1) for k in range(40, 60)])
