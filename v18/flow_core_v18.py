"""v18 flow core (shared by the sweep and gen_flow_v18): one speed profile for the whole loop, drone k runs it
exactly TAU*k frames behind drone 0 (no queueing needed on the core loop: no switch, no shelf transfer), so the print
run can never slow down. Speeds in mm/frame; print speed = PSP inches per slot.
make(P) -> dict with sof/tof/lat helpers and check() -> worst clearance (mm beyond the 1/2" box) and where."""
import math, bisect
from v18_geo import *


def make(P):
    TAU = int(P.get("TAU", 26)); V_P = P.get("PSP", 10.4) * IN / TAU
    VC, CZ, VF = P.get("VC", 24), P.get("CZ", 160), P.get("VF", 24)
    VX, AX = P.get("VX", 36), P.get("AX", 120)       # run-out sprint speed, distance to reach it
    VR = P.get("VR", 24)                              # entry ramp
    W = P.get("W", 60); DX = 2.0
    NS = int(round(LEN / DX)); XS = [i * DX for i in range(NS)]
    PT = [LOOP.tube(x) for x in XS]
    corner = [False] * NS
    for i in range(1, NS - 1):
        a = math.atan2(PT[i][1] - PT[i - 1][1], PT[i][0] - PT[i - 1][0])
        b = math.atan2(PT[i + 1][1] - PT[i][1], PT[i + 1][0] - PT[i][0])
        if abs((b - a + math.pi) % (2 * math.pi) - math.pi) > 1e-3: corner[i] = True
    near = [False] * NS
    for i in range(NS):
        if corner[i]:
            for j in range(max(0, i - int(CZ / DX)), min(NS, i + int(CZ / DX))): near[j] = True
    S_FBL, S_RISE = S_of("Front Bend Low"), S_of("Front Bend Rise")
    S_UB, S_RB = S_of("U C1-C4 Bottom"), S_of("Ramp Bend Low")
    base = []
    for i, x in enumerate(XS):
        if x >= S_RACK0: base.append(V_P)
        elif x < S_FBL: base.append(VX)                         # run-out
        elif x >= S_RB: base.append(VR)                         # ramp bends + ramp
        elif near[i]: base.append(VC)
        elif S_RISE <= x < S_UB: base.append(VF)               # rise, overhead, down column
        else: base.append(None)                                 # bottom U + C4: solved
    def solve(N):
        VS = 8.0
        for it in range(200):
            v = [b if b is not None else VS for b in base]
            h = int(W / DX / 2)
            ext = v[-h:] + v + v[:h]; pre = [0.0]
            for q in ext: pre.append(pre[-1] + q)
            v = [V_P if XS[i] >= S_RACK0 else (pre[i + 2 * h + 1] - pre[i]) / (2 * h + 1) for i in range(NS)]
            ia = int(AX / DX)                                   # run-out: smooth sprint from print speed
            for i in range(min(ia, NS)): v[i] = V_P + (v[ia] - V_P) * (i / ia)
            LAP = sum(DX / q for q in v)
            if abs(LAP - N * TAU) < 1e-4: break
            VS *= 1 + (LAP - N * TAU) / (N * TAU) * 2
        return v, VS, LAP
    N = int(P.get("N", 0))
    if not N:
        for n in range(40, 4, -1):
            v, VS, _ = solve(n)
            if VS > 0 and VS * TAU >= BOX_Z + P.get("ROWGAP", 8) and VS <= P.get("VSMAX", 24): N = n; break
    VPRO, VS, _ = solve(N)
    FT = [0.0]
    for i in range(NS): FT.append(FT[-1] + DX / VPRO[i])
    LAP = FT[-1]
    def sof(t):
        t %= LAP; i = min(max(bisect.bisect_right(FT, t) - 1, 0), NS - 1)
        return (i + (t - FT[i]) / (FT[i + 1] - FT[i])) * DX
    def tof(x):
        x %= LEN; i = min(int(x / DX), NS - 1); return FT[i] + (x - i * DX) / VPRO[i]
    def pos(k, t): return sof(t - k * TAU)
    def pair_m(y1, z1, y2, z2):
        m = max(abs(y1 - y2) - BOX_Y, abs(z1 - z2) - BOX_Z)
        if min(z1, z2) > Z_P - 20 and max(z1, z2) > ZT - 20:     # overhead over print run: fixed 1/4" gap, 5 mm min
            m = max(abs(y1 - y2) - (DY1 - DY0) - 5, abs(z1 - z2) - (DZ1 - DZ0) - 5)
        return m
    def check(frames=None, q=4):
        worst, wh = 1e9, None
        for f4 in range((frames or TAU) * q):              # schedule repeats every TAU frames (shifted by one drone)
            t = f4 / q
            S = [lat(pos(k, t)) for k in range(N)]
            for i in range(N):
                for j in range(i + 1, N):
                    m = pair_m(S[i][0], S[i][1], S[j][0], S[j][1])
                    if m < worst: worst, wh = m, (t, i, j, round(pos(i, t)), round(pos(j, t)))
        return worst, wh
    return dict(N=N, TAU=TAU, V_P=V_P, VS=VS, LAP=LAP, VPRO=VPRO, sof=sof, tof=tof, pos=pos, check=check, pair_m=pair_m,
                vmax=max(VPRO))


if __name__ == "__main__":
    import sys
    P = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:] if "=" in a)}
    m = make(P)
    w, wh = m["check"]()
    def where(s): return next(pc[-1] for pc in reversed(PIECES) if S_of(pc[-1]) <= s % LEN)
    print(f"EXT {EXT:.0f} N {m['N']} cols {m['VS']:.2f} mm/f ({m['VS'] * m['TAU'] / IN:.1f}\") top {m['vmax']:.1f} worst {w:.1f} at",
          wh, (where(wh[3]), where(wh[4])) if wh else "")
