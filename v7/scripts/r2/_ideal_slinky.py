import math, bisect
from _ideal_path import *

def make(gs, gc, w1, w2=150.0, ds=2.0):
    arcs = [(PC[i], PC[i + 1]) for i, p in enumerate(PRIMS) if p[0] == "A"]
    def g(s):
        best = 0.0
        for a, b in arcs:
            for sh in (-L, 0.0, L):
                aa, bb = a + sh - w1, b + sh + w1
                if aa <= s <= bb: x = 1.0
                elif aa - w2 < s < aa: x = (s - (aa - w2)) / w2
                elif bb < s < bb + w2: x = ((bb + w2) - s) / w2
                else: continue
                x = x * x * (3 - 2 * x)
                best = max(best, x)
        return gs + (gc - gs) * best
    S = [i * ds for i in range(int(L / ds) + 1)] + [L]
    U = [0.0]
    for i in range(1, len(S)):
        sm = (S[i] + S[i - 1]) / 2
        U.append(U[-1] + (S[i] - S[i - 1]) / g(sm))
    Ut = U[-1]
    N = int(math.floor(Ut + 1e-9))
    k = Ut / N                      # stretch spacing so exactly N drones fit
    U = [x / k for x in U]
    def s_of(u):
        lap, r = divmod(u, N)
        j = bisect.bisect_right(U, r) - 1
        j = min(j, len(U) - 2)
        f = (r - U[j]) / (U[j + 1] - U[j])
        return lap * L + S[j] + f * (S[j + 1] - S[j])
    return N, k, s_of, g

def ok(N, s_of, m, steps=60):
    for t in range(steps):
        P = [pos(s_of(kk + t / steps)) for kk in range(N)]
        for a in range(N):
            for b in range(a + 1, N):
                if overlap(P[a], P[b], m): return False
    return True

if __name__ == "__main__":
    best = None
    for gs in (275.0, 285.0):
        for gc in (360.0, 380.0, 400.0, 420.0, 440.0):
            for w1 in (0.0, 60.0, 120.0, 200.0):
                N, k, s_of, g = make(gs, gc, w1)
                good = ok(N, s_of, 10.0)
                if good and (best is None or N > best[0]): best = (N, gs, gc, w1, k)
                print(gs, gc, w1, N, round(k, 3), good)
    print("best", best)
