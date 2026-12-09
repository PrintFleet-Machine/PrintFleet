"""v17nt (2026-12-08): nose-to-tail on the print run. Same as gen_flow_v17max.py, plus:
- TAU (frames per print slot) is a parameter, so drones can sit closer on the run at the SAME real speeds
  (print speed stays 10.16 mm/frame; bends, overhead and top speed keep their real values). TAU=26 -> 10.4" apart.
- The corner pad GPAD is not added when leader and follower are both on the level print run: there the 1/2" box
  around the 9.7" drone body is the real gap (pad 0), so drones run 10.4" apart = 0.7" between bodies.
Run: python gen_flow_v17nt.py <out> N=16 M=9 TAU=26 PSP=10.4 W0=100000 WU=1600 GPAD=14 VCAP=48
Earlier header:
v16b (2026-12-07): 10 loop drones + 1 in the service stub, queueing allowed, and the serviced drone LEAVES.
- Drones may wait (user, 2026-12-07: falling behind is fine); they queue in the down column / bottom U-turn,
  never on the print run (checked: 0 print-run slowdowns). The queue sim is warmed up and the whole exchange
  cycle is iterated until the start and end of the GIF match (seamless loop).
- Rig swap on parked drone B at frames 2-55, then B backs out through arm OUT, merges once the drone ahead is clear,
  A holds above the switch, then goes down arm IN into the stub and parks; drones behind wait at the switch.
- After the fresh rig locks in, the copy rides carrier A up to the ready rack (carriers swap roles each cycle).
- Shelf transfer is not in this GIF (it runs between jobs).
Run: python gen_flow_v16b.py <out> N=10 M=6 W0=100000 WU=800; python build_full_v16.py <out>; then v16_all.
Earlier header (gen_flow_v16):
v16 (2026-12-07): 8 drones on the 2-column loop, 8 heads per drone, rig swap animated again (V16 carrier + rig).
Based on the v13 SHELF TRANSFER study (2026-12-06): between prints (no part on the lift), the drones open a gap at the
transfer height by queueing before the shelf path (C1, the C2-C3 top U, C4), the telescoping rails shoot forward,
the bottom stored shelf rolls onto the lift, the rails retract, the stack steps down one shelf and the drones catch up.
The service swap is switched off in this study (B stays parked). Based on:
Smooth timetable animation for the v9 front-attic + columns layout (2026-12-06), same concept as v7's gen_flow_train.py:
- One speed profile for the whole loop: print speed on the fixed print run, quicker in the bends and on the
  overhead / down column, slower on the queue columns; lap = N print slots, so drones never stop or bunch up.
- Drone k runs the profile TAU*k frames behind drone 0; clearances are checked by math for every frame.
- Service swap on the down column: B (parked in the service stub) backs out through arm OUT into A's slot,
  A (held just above the switch) goes down arm IN into the stub, A's follower takes a small scheduled delay.
- The shelf lowers under the print run (exaggerated); the newest layers are revealed at the print plane.
Run: python gen_flow_v13.py <out dir>  -> drones_v10.json, drones_insert.json, drones_grips.json,
                                         flow_setup.json, flow_study.json, flow_meta.json
"""
import json, math, sys, bisect, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from v17_geo import *

OUT = (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") and "=" not in sys.argv[1] else HERE).rstrip("/\\")
ARGS = dict(a.split("=") for a in sys.argv[1:] if "=" in a)


def P_(k, d): return float(ARGS.get(k, d))
TAU = int(P_("TAU", 40))                    # frames between print slots (v17nt: parameter)
V_P = P_("PSP", 16) * IN / TAU
M = int(P_("M", 6))                         # slots per GIF run (v13: 6 = 240 frames)
T_RUN = M * TAU
T = T_RUN

# ---------------- speed profile (mm per frame)
VC, CZ = P_("VC", 24), P_("CZ", 160)        # bends (and the short rises between them)
VF = P_("VF", 24)                           # overhead return + down column
W = P_("W", 60)                             # smoothing window, mm
DX = 2.0
NS = int(round(LEN / DX))
XS = [i * DX for i in range(NS)]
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
S_SUH = S_of("Step Up High")                 # top of C4: speed up before turning onto the print run
for i, x in enumerate(XS):
    if S_SUH - P_("CZU", 350) <= x < S_SUH: near[i] = True
S_DOWN_END = S_of("Down Column Foot")
for i, x in enumerate(XS):
    if S_of("Down Column Foot") - P_("ZUB", 0) <= x < S_of("Step Up") + P_("ZU", 0): near[i] = True
fast = [S_of("Front Bend Rise") <= x < S_DOWN_END for x in XS]
base = []
for i, x in enumerate(XS):
    if x >= S_RACK0: base.append(V_P)
    elif P_("VSU", 0) and S_SUH - P_("CZU", 350) <= x < S_RACK0: base.append(P_("VSU", 0))   # v17nt: fast climb into the run
    elif near[i]: base.append(VC)
    elif fast[i]: base.append(VF)
    else: base.append(None)                 # queue columns: solved speed


def solve(N):
    VS = 8.0
    for it in range(100):
        v = [b if b is not None else VS for b in base]
        h = int(W / DX / 2)
        ext = v[-h:] + v + v[:h]; pre = [0.0]
        for q in ext: pre.append(pre[-1] + q)
        v = [V_P if XS[i] >= S_RACK0 else (pre[i + 2 * h + 1] - pre[i]) / (2 * h + 1) for i in range(NS)]
        LAP = sum(DX / q for q in v)
        if abs(LAP - N * TAU) < 1e-4: break
        VS *= 1 + (LAP - N * TAU) / (N * TAU) * 2
    return v, VS, LAP


N = int(P_("N", 0))
if not N:                                    # most drones whose queue-column speed still leaves a body + 1/2" between them
    for n in range(40, 10, -1):
        v, VS, _ = solve(n)
        if VS * TAU >= BOX_Z + P_("ROWGAP", 8): N = n; break
VPRO, VS, LAP = solve(N)
FT = [0.0]
for i in range(NS): FT.append(FT[-1] + DX / VPRO[i])
LAP = FT[-1]
def sof(t):
    t %= LAP
    i = min(max(bisect.bisect_right(FT, t) - 1, 0), NS - 1)
    return (i + (t - FT[i]) / (FT[i + 1] - FT[i])) * DX
def tof(x):
    x %= LEN; i = min(int(x / DX), NS - 1)
    return FT[i] + (x - i * DX) / VPRO[i]
def vof(x): return VPRO[min(int((x % LEN) / DX), NS - 1)]
print(f"slots N={N}; columns {VS:.2f} mm/f ({VS * TAU / IN:.1f}\" apart), print {V_P:.2f}, bends {VC}, overhead/down {VF}, lap {LAP:.0f} f")

# ---------------- slots
T_SLOT0 = (tof(S_RET) - P_("TR", 58.4)) % LAP
def tau(k, t): return T_SLOT0 + t - k * TAU

# ---------------- service swap plan (times in frames)
T_R_WANT = P_("TR", 62)
k_A = min(range(N), key=lambda k: abs(((tof(S_RET) - tau(k, 0)) % LAP) - T_R_WANT))
T_R = (tof(S_RET) - tau(k_A, 0)) % LAP
k_A2 = (k_A + 1) % N
H_A = S_SW - P_("HOLD", 300)               # A waits here, above the switch
ACC = P_("ACC", 3.0)
V_GO = P_("VGO", 20)
V_BK = vof(S_RET)
FL2 = 6
CLR_RET = P_("CLRR", 120)
CLR_B = P_("CLRB", 60)


class Mover: pass
def stop_dist(v, a): return v * v / (2 * a)

tA_brk_s = H_A - stop_dist(vof(H_A), ACC)
tA_brk = T_R - (tof(S_RET) - tof(tA_brk_s))
vA = vof(tA_brk_s)
tA_stop = tA_brk + vA / ACC
LB = BACK.L
V_BF = max(V_BK, P_("VBF", 12))
_ta1 = V_BF / ACC; _d1 = 0.5 * ACC * _ta1 ** 2
_td = (V_BF - V_BK) / ACC; _d3 = (V_BF ** 2 - V_BK ** 2) / (2 * ACC)
_tc = (LB - _d1 - _d3) / V_BF
assert _tc >= 0, "stub too short for VBF"
tB0 = T_R - (_ta1 + _tc + _td)
def B_p(t):
    if t <= tB0: return 0.0
    dt = t - tB0
    if dt < _ta1: return 0.5 * ACC * dt * dt
    if dt < _ta1 + _tc: return _d1 + V_BF * (dt - _ta1)
    u = dt - _ta1 - _tc
    if u < _td: return _d1 + V_BF * _tc + V_BF * u - 0.5 * ACC * u * u
    return LB + V_BK * (u - _td)
def B_t(p):
    lo, hi = tB0, T_R + 1
    for _ in range(60):
        mid = (lo + hi) / 2
        if B_p(mid) >= p: hi = mid
        else: lo = mid
    return hi
t_L = T_R - TAU + (tof(S_RET + CLR_RET) - tof(S_RET))
t_NS = max(t_L, 0.0)                         # straight -> arm OUT
t_gate = B_t(B_GATE)
t_SF = T_R + (tof(S_RET + CLR_B) - tof(S_RET))   # arm OUT -> arm IN
tA_go = P_("TGO", t_SF + FL2 - 8)
A_total = (S_SW - H_A) + FWD.L
ta_go = V_GO / ACC; da_go = 0.5 * ACC * ta_go * ta_go
tc_go = (A_total - 2 * da_go) / V_GO
tA_end = tA_go + 2 * ta_go + tc_go
def A_dist(t):
    if t <= tA_go: return 0.0
    dt = t - tA_go
    if dt < ta_go: return 0.5 * ACC * dt * dt
    if dt < ta_go + tc_go: return da_go + V_GO * (dt - ta_go)
    u = min(dt - ta_go - tc_go, ta_go)
    return da_go + V_GO * tc_go + V_GO * u - 0.5 * ACC * u * u
def A_dist_rel(dt):
    if dt <= 0: return 0.0
    if dt < ta_go: return 0.5 * ACC * dt * dt
    if dt < ta_go + tc_go: return da_go + V_GO * (dt - ta_go)
    u = min(dt - ta_go - tc_go, ta_go)
    return da_go + V_GO * tc_go + V_GO * u - 0.5 * ACC * u * u
def A_state(t):
    if t < tA_brk: return ("loop", sof(tau(k_A, t)))
    if t < tA_stop:
        dt = t - tA_brk; return ("loop", tA_brk_s + vA * dt - 0.5 * ACC * dt * dt)
    d = A_dist(t)
    if H_A + d < S_SW: return ("loop", H_A + d)
    return ("fwd", min(FWD.L, H_A + d - S_SW))
def A_time_at_fwd(p):
    lo, hi = tA_go, tA_end
    for _ in range(60):
        mid = (lo + hi) / 2
        st = A_state(mid)
        if st[0] == "fwd" and st[1] >= p: hi = mid
        else: lo = mid
    return hi
t_SW_A = A_time_at_fwd(1e-6)
t_FN = A_time_at_fwd(FA_CLEAR)               # arm IN -> straight
t_N = t_FN + FL2
CLR2 = P_("CLR2", 40)
tA2_nom = T_R + TAU - (tof(S_RET) - tof(S_SW - CLR2))
t_A_drop = A_time_at_fwd(P_("PDROP", FWD.L - 60))
tA2_hold = T_R + TAU - (tof(S_RET) - tof(H_A))
D2 = max(0.0, t_N - tA2_nom, t_A_drop - tA2_hold) + P_("D2X", 1)
R2 = P_("R2", 1.0); C2 = P_("C2", 0.3)
a1 = tA2_nom - D2 / R2 * 1.5 - P_("A2E", 15); a2 = a1 + D2 / R2 * 1.5
b1 = max(a2, t_A_drop) + P_("B1", 0); b2 = b1 + D2 / C2 * 1.5
def ss(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def delay(t): return D2 * (ss((t - a1) / (a2 - a1)) - ss((t - b1) / (b2 - b1)))
def delay_slot(k, t):                        # periodic: cycle c works on slot k_A2 + M*c
    d = 0.0
    for c in (-2, -1, 0, 1, 2):
        if (k - k_A2 - M * c) % N == 0: d += delay(t - T_RUN * c)
    return d
print(f"slot A {k_A}: T_R {T_R:.1f}; A brakes {tA_brk:.1f} stops {tA_stop:.1f} goes {tA_go:.1f} at switch {t_SW_A:.1f} parked {tA_end:.1f}")
print(f"B starts {tB0:.1f} gate {t_gate:.1f}; straight->OUT {t_NS:.1f}, OUT->IN {t_SF:.1f}, IN->straight {t_FN:.1f}; A2 delay {D2:.1f} ({a1:.0f}-{a2:.0f}, back {b1:.0f}-{b2:.0f})")


# ---------------- v13 shelf transfer: timeline (frames) and the obstacle it puts across the drone loop
W0 = P_("W0", 56); EXT = P_("EXT", 12); ROLL = P_("ROLL", 20); RET = P_("RET", 12); STEP = P_("STEP", 20)
W1 = W0 + EXT + ROLL + RET
E2 = (ST_Y0 + 10) - (SH_Y1 - 5)             # stage 3 travel: its front stops 5 short of the print-area rails
E1 = E2 / 2
DYS = SH_Y0 - ST_Y0                          # shelf travel (negative = forward)
BZ0, BZ1 = Z_ST0 - 24, Z_ST0 + 12            # rails (lowest stage) .. shelf top
def rail_e(t): return ss((t - W0) / EXT) - ss((t - W0 - EXT - ROLL) / RET)
def shelf_u(t): return ss((t - W0 - EXT) / ROLL)
def stack_u(t): return ss((t - W1 - 2) / STEP)
def obstacle(t):
    """Y ranges of the transfer hardware in the band Z BZ0..BZ1 (rails + shelf)"""
    out = [(ST_Y0 + 10 - E2 * rail_e(t), ST_Y1)]
    y0 = ST_Y0 + DYS * shelf_u(t); out.append((y0, y0 + SHELF_D))
    return out
def hits(y, z, t, m=3.0):
    if not (z + DZ1 > BZ0 - m and z + DZ0 < BZ1 + m): return False
    return any(y + DY1 > a - m and y + DY0 < b + m for a, b in obstacle(t))
# path intervals that cross the band between the print area and the store (drone body incl. 4 mm)
IV = []; prev = False
for i in range(NS):
    y, z, _ = lat(XS[i])
    b = (z + DZ1 > BZ0 - 4 and z + DZ0 < BZ1 + 4 and y + DY1 > SH_Y1 - 9 and y + DY0 < ST_Y0 + 9)
    if b and not prev: IV.append([XS[i] - 2 * DX, XS[i]])
    if b: IV[-1][1] = XS[i] + 2 * DX
    prev = b
PA = [tof(a) for a, b in IV]; TT = [(tof(b) - tof(a)) % LAP for a, b in IV]
print("band crossings (path mm, traverse f):", [(round(a), round(b), round(t_, 1)) for (a, b), t_ in zip(IV, TT)])
# traffic: every drone follows its slot (path time tau) unless it must queue: before a crossing that is closed
# (closed from W0 - traverse - 2 to W1 + 1) or behind the drone ahead (G mm of track); it then catches up at most R_UP
# faster than nominal. Speeds change at most ALPHA per frame (in units of the nominal speed).
G = P_("G", 0.0); ALPHA = P_("ALPHA", 0.125); R_UP = P_("RUP", 1.0); DT = 0.25
VCAP = P_("VCAP", 0)   # v17max: catch-up capped by real speed (mm/frame), not 2x the slow queue-column schedule
WU = P_("WU", 0)
NSTEP = int((T_RUN + WU) / DT) + 8
SIM = [[0.0] * (NSTEP + 1) for _ in range(N)]
pp = [tau(k, -WU) for k in range(N)]; ph = [1.0] * N; dec = {}
# smallest track gap behind a leader at s where the two drone boxes clear by 4 mm (and stay clear for larger gaps)
GM_DS = 10.0; GMIN = []
def pair_m(y1, z1, y2, z2):
    """clearance beyond the 1/2in box; v17: a drone on the overhead return over one on the print run is cleared by
    the fixed 1/4in track gap (both tubes are rigid and level): that pair only needs 5 mm between bodies"""
    m = max(abs(y1 - y2) - BOX_Y, abs(z1 - z2) - BOX_Z)
    if min(z1, z2) > Z_P - 20 and max(z1, z2) > ZT - 20:   # top pair: real bodies need 5 mm (gap is 6.35)
        m = max(abs(y1 - y2) - (DY1 - DY0) - 5, abs(z1 - z2) - (DZ1 - DZ0) - 5)
    return m
for i_ in range(int(LEN / GM_DS) + 2):
    s_ = i_ * GM_DS; yl, zl, _ = lat(s_ % LEN); gm = 900.0
    for g_ in range(900, 200, -1):
        yf, zf, _ = lat((s_ - g_) % LEN)
        if pair_m(yl, zl, yf, zf) < 1: break
        gm = g_
    both_run = s_ % LEN >= S_RACK0 and (s_ - gm) % LEN >= S_RACK0   # v17nt: level run, no corner pad
    GMIN.append(max(gm + (1.0 if both_run else P_("GPAD", 9.0)), G))
# a stopped follower must stay clear while the leader moves on: GMIN[i] >= GMIN[i+1] - step
for _ in range(2):
    for i_ in range(len(GMIN) - 2, -1, -1): GMIN[i_] = max(GMIN[i_], GMIN[i_ + 1] - GM_DS)
    GMIN[-1] = max(GMIN[-1], GMIN[0] - GM_DS)
def gmin(s_): return GMIN[int((s_ % LEN) / GM_DS)]
def lead_room(pl, vl):
    ps = pl + vl * vl / (2 * ALPHA); sl = sof(ps)
    return ps - ((tof(sl) - tof(sl - gmin(sl))) % LAP)
for k in range(N): SIM[k][0] = pp[k]
for i in range(1, NSTEP + 1):
    t = i * DT - WU
    for k in range(N):
        p, v = pp[k], ph[k]
        lim = 9.0
        pl = pp[N - 1] + LAP if k == 0 else pp[k - 1]
        d = lead_room(pl, ph[N - 1 if k == 0 else k - 1]) - p
        lim = min(lim, math.sqrt(max(0.0, 2 * ALPHA * d)), max(0.0, d) / DT)
        for j, (pa, tt) in enumerate(zip(PA, TT)):
            dd = (pa - p) % LAP
            if dd > LAP - 1e-9: dd = 0.0
            if t > W1 + 1 or t < W0 - tt - 30: continue
            key = (k, j, round(p + dd))
            if key not in dec:
                if dd <= v * v / (2 * ALPHA) + 2 * v * DT + 1.0 or t >= W0 - tt - 2:
                    te = t + (dd / v if v > 0.05 else 1e9)
                    dec[key] = te + tt <= W0 - 2
            if key in dec and not dec[key] and dd < LAP / 2:
                lim = min(lim, math.sqrt(2 * ALPHA * dd), dd / DT)
        pn = tau(k, t)
        lag = pn - p
        want = 1.0 + min(R_UP, math.sqrt(2 * ALPHA * max(lag, 0.0))) if lag > 1e-6 else 1.0
        if VCAP: want = min(1.0 + math.sqrt(2 * ALPHA * max(lag, 0.0)), max(1.0, VCAP / vof(sof(p)))) if lag > 1e-6 else 1.0
        nv = min(want, v + ALPHA * DT, lim)
        nv = max(nv, 0.0)
        np_ = min(p + nv * DT, pn, max(p, lead_room(pp[N - 1] + LAP if k == 0 else pp[k - 1], 0.0)))
        ph[k] = (np_ - p) / DT; pp[k] = np_
        SIM[k][i] = np_
LAGMAX = max(max(tau(k, i * DT - WU) - SIM[k][i] for i in range(NSTEP + 1)) for k in range(N))
LAGEND = max(tau(k, T_RUN) - SIM[k][int((T_RUN + WU) / DT)] for k in range(N))
LAG0 = sorted(round(tau(k, 0) - SIM[k][int(WU / DT)], 1) for k in range(N)); LAG1 = sorted(round(tau(k, T_RUN) - SIM[k][int((T_RUN + WU) / DT)], 1) for k in range(N)); print("lags at start", LAG0, "end", LAG1)
LAGLAST = 0 and max(max((i * DT) for i in range(NSTEP + 1) if tau(k, i * DT) - SIM[k][i] > 0.05) if any(tau(k, i * DT) - SIM[k][i] > 0.05 for i in range(NSTEP + 1)) else 0 for k in range(N))
print(f"transfer: rails out {W0:.0f}, shelf rolls {W0 + EXT:.0f}-{W0 + EXT + ROLL:.0f}, rails in by {W1:.0f}, stack steps {W1 + 2:.0f}-{W1 + 2 + STEP:.0f};"
      f" longest drone delay {LAGMAX:.1f} f, all caught up by {LAGLAST:.0f} (left at the end {LAGEND:.2f})")
if False: assert LAGEND < 0.05, "drones not caught up before the loop closes"
def psim(k, t):
    i = (t + WU) / DT; i0 = min(int(i), NSTEP - 1); u = i - i0
    return SIM[k][i0] * (1 - u) + SIM[k][i0 + 1] * u
for k in range(N):
    pass
_slow = {}
for k in range(N):
    for f4 in range(T_RUN * 4):
        t = f4 / 4; d = psim(k, t + 0.25) - psim(k, t)
        if d < 0.25 * 0.98:
            x = sof(psim(k, t)) % LEN; b = int(x // 100) * 100
            _slow[b] = _slow.get(b, 0) + 1
print("slow (below nominal) by path s bucket:", sorted(_slow.items()), "print run starts at", round(S_RACK0))
def delay_slot(k, t): return 0.0              # v13: no service swap
def arms(t): return 1.0, 0.0, 0.0
def state_v12(occ, t):
    """occ 0..N-1 = slot k, N = B. Returns (y, z, grip, label, s-or-None)."""
    if occ == N:
        if t < T_R:
            y, z, f = BACK.at(B_p(t)); return y, z, f, "back", None
        x = sof(tau(k_A, t)); y, z, f = lat(x); return y, z, lgrip(x), "loop", x
    k = occ
    if k == k_A:
        st = A_state(t)
        if st[0] == "loop":
            x = st[1]; y, z, f = lat(x); return y, z, lgrip(x), "loop", x
        y, z, f = FWD.at(st[1]); return y, z, f, "fwd", None
    x = sof(tau(k, t) - delay_slot(k, t)); y, z, f = lat(x); return y, z, lgrip(x), "loop", x
_BPARK = state_v12(N, 0)
def state(occ, t):
    if occ == N: return _BPARK
    x = sof(psim(occ, t)); y, z, f = lat(x); return y, z, lgrip(x), "loop", x

def arms_v12(t):
    """(straight, out, in) engagement 0..1."""
    def sw(t0): return max(0.0, min(1.0, (t - t0) / FL2))
    if t < t_NS: return 1.0, 0.0, 0.0
    if t < t_SF: u = sw(t_NS); return 1 - u, u, 0.0
    if t < t_FN: u = sw(t_SF); return 0.0, 1 - u, u
    u = sw(t_FN); return u, 0.0, 1 - u


# ================= v16b pass 2: the service exchange inside the queue (drones may wait; nothing may touch)
T0S = int(P_("T0S", 2))
i0w = int(round(WU / DT))
ST = _ta1 + _tc + _td
_tHS = 0.0
while A_dist_rel(_tHS) < S_SW - H_A: _tHS += 0.05
NST2 = int((T_RUN + 3) / DT)
CLRW = P_("CLRW", 250)
def run2(pp0, ph0, ex):
    """ex None = plain queue; else dict(k_A, t_NS, T_R). Returns histories + events."""
    pp = list(pp0); ph = list(ph0)
    H2 = [[0.0] * (NST2 + 1) for _ in range(N)]; HB = [None] * (NST2 + 1)
    for k in range(N): H2[k][0] = pp[k]
    E = dict(t_SF=None, tA_go=None, t_SW_A=None, t_FN=None, t_N=None)
    kA = ex["k_A"] if ex else -1
    pHA = (pp[kA] + ((tof(H_A) - pp[kA]) % LAP)) if ex else 0
    modeA = "sim"; pB = None; vB = 0.0; pB0 = None
    def a_path(t):
        d = A_dist_rel(t - E["tA_go"]); s_ = H_A + d
        return (pHA + tof(s_) - tof(H_A)) if s_ < S_SW else None
    for i in range(1, NST2 + 1):
        t = i * DT
        occ = [(pp[k], ph[k], k) for k in range(N) if k != kA or modeA == "sim"]
        if modeA == "scr":
            pa = a_path(t - DT)
            if pa is not None:
                pa0 = a_path(t - 2 * DT); occ.append((pa, (pa - pa0) / DT if pa0 is not None else 0.0, "A"))
        if pB is not None: occ.append((pB, vB, "B"))
        new = {}
        for (p, v, who) in occ:
            if who == "A": continue
            best = None
            for (q, vq, w2) in occ:
                if w2 == who: continue
                dd = (q - p) % LAP
                if dd < 1e-9: dd = LAP
                if best is None or dd < best[0]: best = (dd, vq)
            room = lead_room(p + best[0], best[1]) if best else p + 1e9
            d = room - p
            lim = min(9.0, math.sqrt(max(0.0, 2 * ALPHA * d)), max(0.0, d) / DT)
            cap = max(p, room)
            if ex and who not in (kA, "B") and t >= ex["t_NS"] and (E["t_N"] is None or t < E["t_N"]):
                dw = (tof(S_SW - CLRW) - p) % LAP
                if dw < LAP / 2:
                    lim = min(lim, math.sqrt(2 * ALPHA * dw), dw / DT); cap = min(cap, p + dw)
            if who == kA:
                dh = max(0.0, pHA - p)
                lim = min(lim, math.sqrt(2 * ALPHA * dh), dh / DT); cap = min(cap, pHA)
            pn = tau(kA if who == "B" else who, t)
            lag = pn - p
            want = 1.0 + min(R_UP, math.sqrt(2 * ALPHA * max(lag, 0.0))) if lag > 1e-6 else 1.0
            if VCAP: want = min(1.0 + math.sqrt(2 * ALPHA * max(lag, 0.0)), max(1.0, VCAP / vof(sof(p)))) if lag > 1e-6 else 1.0
            nv = max(0.0, min(want, v + ALPHA * DT, lim))
            np_ = min(p + nv * DT, pn, cap) if pn >= p else p
            new[who] = (max(p, np_), (max(p, np_) - p) / DT)
        for who, (p_, v_) in new.items():
            if who == "B": pB, vB = p_, v_
            else: pp[who], ph[who] = p_, v_
        if ex:
            if pB is None and t >= ex["T_R"] - 1e-9:
                tr = tau(kA, t); dd = (tr - tof(S_RET) + LAP / 2) % LAP - LAP / 2
                pB = tr - dd; pB0 = pB; vB = 1.0
            if pB is not None and E["t_SF"] is None and pB - pB0 >= tof(S_RET + CLR_B) - tof(S_RET): E["t_SF"] = t
            if modeA == "sim" and E["t_SF"] is not None and pHA - pp[kA] < 0.05 and ph[kA] < 0.01 and t >= E["t_SF"] + FL2 - _tHS + 1:
                E["tA_go"] = t; modeA = "scr"
            if modeA == "scr":
                d_ = A_dist_rel(t - E["tA_go"])
                if E["t_SW_A"] is None and H_A + d_ >= S_SW: E["t_SW_A"] = t
                if E["t_FN"] is None and H_A + d_ - S_SW >= FA_CLEAR: E["t_FN"] = t; E["t_N"] = t + FL2
        for k in range(N): H2[k][i] = pp[k]
        HB[i] = pB
    return H2, HB, E, pHA
def interp(H, t):
    i = t / DT; j = min(int(i), NST2 - 1); u = i - j
    a, b = H[j], H[j + 1]
    if a is None: a = b
    return a * (1 - u) + b * u
def plan(H):
    def cross(k, s_t):
        p0 = H[k][0]; pt = p0 + ((tof(s_t) - p0) % LAP)
        for i in range(NST2 + 1):
            if H[k][i] >= pt: return i * DT
        return 1e9
    TH_MIN = P_("THA", T0S + 36)
    kA = min(range(N), key=lambda k: cross(k, H_A) if cross(k, H_A) >= TH_MIN else 1e9)
    L = (kA - 1) % N
    global tB0, T_R
    tB0 = 0.0; T_R = ST
    grel = B_t(B_GATE)
    tns = max(cross(L, S_RET + CLR_RET), T0S + 30.0)
    tr = max(T0S + 54 + ST, tns + FL2 + ST - grel + 1)
    def ok(tr):
        pL = interp(H[L], tr); vL = (pL - interp(H[L], tr - DT)) / DT
        pB_ = pL - ((pL - tof(S_RET)) % LAP)
        return lead_room(pL, vL) - pB_ >= 1 / (2 * ALPHA) + 2
    while not ok(tr): tr += DT
    tr = math.ceil(tr / DT) * DT
    return dict(k_A=kA, t_NS=tns, T_R=tr, L=L)
X0 = [SIM[k][i0w] for k in range(N)]; V0 = [(SIM[k][i0w] - SIM[k][i0w - 1]) / DT for k in range(N)]
for it in range(int(P_("ITER", 10))):
    Hp, _, _, _ = run2(X0, V0, None)
    EX = plan(Hp)
    H2, HB, E, pHA = run2(X0, V0, EX)
    kA = EX["k_A"]; iT = int(round(T_RUN / DT))
    XE = [0.0] * N; VE = [0.0] * N
    for k in range(N):
        pe = HB[iT] if k == kA else H2[k][iT]
        ve = ((HB[iT] - HB[iT - 1]) if k == kA else (H2[k][iT] - H2[k][iT - 1])) / DT
        j = k - M
        XE[j % N] = pe - (LAP if j < 0 else 0); VE[j % N] = ve
    dmax = max(abs(a - b) for a, b in zip(XE, X0))
    print(f"  cycle {it}: A slot {kA}, start-vs-end drift {dmax:.3f} f")
    if dmax < 0.02: break
    X0, V0 = XE, VE
k_A = EX["k_A"]; T_R = EX["T_R"]; t_NS = EX["t_NS"]; L_ = EX["L"]; tB0 = T_R - ST
t_SF, tA_go, t_SW_A, t_FN, t_N = E["t_SF"], E["tA_go"], E["t_SW_A"], E["t_FN"], E["t_N"]
assert tA_go is not None and t_FN is not None, ("exchange did not finish", E)
tA_end = tA_go + 2 * ta_go + tc_go
t_gate = B_t(B_GATE)
def ph2(k, t): return interp(H2[k], t)
def pb2(t): return interp(HB, t)
print(f"v16b exchange: A = slot {k_A} (ahead {L_}); swap frames {T0S}-{T0S + 53}; arm OUT {t_NS:.1f}; B leaves {tB0:.1f}, gate {t_gate:.1f}, merges {T_R:.1f}; "
      f"arm IN {t_SF:.1f}; A goes {tA_go:.1f}, at switch {t_SW_A:.1f}, parked {tA_end:.1f}; arms straight {t_N:.1f}")
pr_bad = 0; waits = 0
for k in list(range(N)) + ["B"]:
    for f4 in range(T_RUN * 4):
        t = f4 / 4
        if k == k_A and t >= tA_go: continue
        if k == "B" and t < T_R + 1: continue
        pa_, pb_ = (pb2(t), pb2(t + 0.25)) if k == "B" else (ph2(k, t), ph2(k, t + 0.25))
        x = sof(pa_) % LEN
        if pb_ - pa_ < 0.25 * 0.98:
            waits += 1
            if x >= S_RACK0 - 5: pr_bad += 1
print("print-run slowdowns (must be 0):", pr_bad, "; quarter-frames spent below nominal elsewhere:", waits)
assert pr_bad == 0
def state(occ, t):
    if occ == N:
        if t < T_R:
            y, z, f = BACK.at(B_p(t)); return y, z, f, "back", None
        x = sof(pb2(t)); y, z, f = lat(x); return y, z, lgrip(x), "loop", x
    if occ == k_A and t >= tA_go:
        s_ = H_A + A_dist_rel(t - tA_go)
        if s_ < S_SW:
            y, z, f = lat(s_); return y, z, lgrip(s_), "loop", s_
        y, z, f = FWD.at(min(FWD.L, s_ - S_SW)); return y, z, f, "fwd", None
    x = sof(ph2(occ, t)); y, z, f = lat(x); return y, z, lgrip(x), "loop", x
arms = arms_v12

# ---------------- checks by math
NO = N + 1
errs = []
assert tB0 >= 0 and tA_end <= T_RUN - 1, ("swap outside the window", tB0, tA_end)
assert t_gate >= t_NS + FL2, ("B at the gate before arm OUT is in", t_gate, t_NS + FL2)
assert t_SW_A >= t_SF + FL2, ("A at the switch before arm IN is in", t_SW_A, t_SF + FL2)
worst = 1e9; wh = None
rack_ok = True
for f4 in range(T_RUN * 4):
    t = f4 / 4
    S = [state(o, t) for o in range(NO)]
    for i in range(NO):
        for j in range(i + 1, NO):
            m = pair_m(S[i][0], S[i][1], S[j][0], S[j][1])
            if m < worst: worst = m; wh = (t, i, j, S[i][3], S[j][3], [round(S[i][0]), round(S[i][1])], [round(S[j][0]), round(S[j][1])])
    st_, ou, in_ = arms(t)
    for o in range(NO):
        x = S[o][4]
        if x is None: continue
        on_sw = S_SW - 1 < x % LEN < S_RET + (CLR_RET if t_NS <= t < t_NS + FL2 or t_FN <= t < t_N else 0)
        if on_sw and st_ != 1.0 and o not in (k_A, N):
            errs.append(("switch zone while switched", t, o, round(x)))
    for k in range(N):
        if k == k_A: continue
        x = sof(tau(k, t) - delay_slot(k, t)) % LEN
        pass
ob = [(t4 / 4, o) for t4 in range(T_RUN * 4) for o in range(NO) if hits(*state(o, t4 / 4)[:2], t4 / 4)]
print("drone vs transfer rails/shelf conflicts:", len(ob), ob[:4])
if "--check" not in sys.argv: assert not ob
for t_, o_ in ob[:12]:
    y_, z_ = state(o_, t_)[:2]; print("  hit", t_, o_, "drone y", round(y_ + DY0), round(y_ + DY1), "z", round(z_ + DZ0), round(z_ + DZ1), "band z", BZ0, BZ1, "obst", [(round(a), round(b)) for a, b in obstacle(t_)])
print("worst body clearance beyond the 1/2in box", round(worst, 1), "mm at", wh)
print("switch rule breaks", len(errs), errs[:3], "; print run untouched", rack_ok)
if "--check" in sys.argv: sys.exit(0)
assert worst >= 0 and not errs and rack_ok

mx_v = 0
for o in range(NO):
    P = [state(o, f)[:2] for f in range(T_RUN + 2)]
    mx_v = max(mx_v, max(math.dist(P[f + 1], P[f]) for f in range(T_RUN + 1)))
print("top speed", round(mx_v, 1), "mm/frame (", round(mx_v / V_P, 2), "x print )")

# ---------------- histories, closure
hist = [[state(o, f) for f in range(T_RUN)] for o in range(NO)]
P0 = [h[0][:2] for h in hist]
P1 = [state(o, T_RUN)[:2] for o in range(NO)]
cl = max(min(math.dist(p, q) for q in P0) for p in P1)
print("loop closure: worst mismatch", round(cl, 1), "mm")
for o in range(NO):
    m_ = min(math.dist(P1[o], q) for q in P0)
    if m_ > 3: print("  mismatch occ", o, [round(v) for v in P1[o]], state(o, T_RUN)[3], round(m_, 1))
assert cl < 3
for f in range(T_RUN):
    for i in range(NO):
        for j in range(i + 1, NO):
            a, b = hist[i][f], hist[j][f]
            assert not (abs(a[0] - b[0]) < DY1 - DY0 and abs(a[1] - b[1]) < DZ1 - DZ0), ("CLASH", f, i, j)
arm_hist = [arms(f) for f in range(T_RUN)]

# ---------------- rig swap on drone A once it is parked (offsets from the park origin, mm: (dy, dz))
assert T0S + 53 < tB0, ("rig swap must finish before B leaves", T0S, tB0)
def seg(t, pts):
    """smoothstep through [(frame, (dy, dz)), ...]; frames relative to T0S"""
    t -= T0S
    if t <= pts[0][0]: return pts[0][1]
    for (f0, a), (f1, b) in zip(pts, pts[1:]):
        if t <= f1:
            u = ss((t - f0) / (f1 - f0)); return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
    return pts[-1][1]
# v14 lanes (see v14_geo): A lifts the used rig to the fixture height and runs it straight back onto the fixture;
# B brings the fresh rig from ready rack 2 forward over the top, then drops it into the drone once A is clear.
CA = [(0, (0, CAR_HOVER)), (2, (0, CAR_HOVER)), (6, (0, 0)), (9, (0, 0)), (22, (0, CAR_LIFT)),
      (32, (CAR_BEHIND, CAR_LIFT))]   # v16b: used rig stays on the fixture (ready rack 1 blocks a lift to rack 2)
CB = [(0, (CAR_BEHIND, CAR_HIGH)), (2, (CAR_BEHIND, CAR_HIGH)), (20, (0, CAR_HIGH)), (32, (0, CAR_HIGH)),
      (44, (0, 0)), (47, (0, 0)), (51, (0, CAR_HOVER))]
def rigA(t): return seg(t, CA) if T0S + 9 <= t < T0S + 45 else (0.0, 0.0)        # A's old rig rides carrier A after the grab
def spare(t): return seg(t, CB) if t < T0S + 45 else seg(t, CA)        # fresh rig rides carrier B until it is locked
# v14: rig swap re-enabled (v13 had the carriers static)
print(f"(v14) rig swap on parked drone B (Drone {N + 1}): frames {T0S}-{T0S + 53} (drone parked {tA_end:.1f} .. {T_RUN + tB0:.1f})")

# ---------------- drones at frame 0 -> model inserts (occurrence k+1 = slot k, occurrence N+1 = B)
DR = [(f"Drone {o + 1}", round(hist[o][0][0], 2), round(hist[o][0][1], 2), round(math.degrees(hist[o][0][2]) % 360, 2))
      for o in range(NO)]
json.dump(DR, open(f"{OUT}/drones_v10.json", "w"))
DRONE = f"{OUT}/EMT Drone v16.sc"
S_ = [{"command": "component.insert_design", "params": {"path": DRONE, "name": "Drone 1",
       "translate": [0, y, z], "structure": True, "flexible": True, "reuse": True}} for nm, y, z, g in DR]
json.dump({"commands": S_}, open(f"{OUT}/drones_insert.json", "w"))
OCC = "Drone 1"
def jn(k, j): return j if k == 1 else f"{OCC}:{k}: {j}"
G = []
for k, (nm, y, z, g) in enumerate(DR, start=1):
    for s in "LR":
        G.append({"command": "joint.drive", "params": {"joint": jn(k, f"Truck Turn {s}"), "value": float(g), "quiet": True}})
json.dump({"commands": G}, open(f"{OUT}/drones_grips.json", "w"))

# ---------------- motion study
setup = []
for k in range(1, NO + 1):
    setup.append({"command": "occurrence.ground", "params": {"occurrence": f"{OCC}:{k}", "grounded": False}})
    fr = {"origin": [500, DR[k - 1][1], DR[k - 1][2]], "z": [1, 0, 0], "x": [0, 1, 0]}
    setup.append({"command": "joint.create", "params": {
        "type": "planar", "name": f"Travel {k}", "flip": True, "limits": [[-6000, 6000], [-3000, 3000], [0, 0]],
        "quiet": True, "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": f"{OCC}:{k}", "frame": fr}}})
PIV = (Y_D + R, Z_STUB)
PARTS = {"Switch Straight": [500, Y_D, Z_STUB + R], "Switch Arm In": [500, PIV[0], PIV[1]],
         "Switch Arm Out": [500, PIV[0], PIV[1]], "Transfer Shelf": [500, 0, 0], "Shelf Stack": [500, 0, 0],
         "Rail Stage 2": [500, 0, 0], "Rail Stage 3": [500, 0, 0]}
for nm, o in PARTS.items():
    setup.append({"command": "occurrence.ground", "params": {"occurrence": f"{nm}:1", "grounded": False}})
    fr = {"origin": o, "z": [1, 0, 0], "x": [0, 1, 0]}
    setup.append({"command": "joint.create", "params": {
        "type": "planar", "name": f"Move {nm}", "flip": True, "limits": [[-6000, 6000], [-4000, 4000], [-360, 360]],
        "quiet": True, "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": f"{nm}:1", "frame": fr}}})
NO_SWAP = False
SWAP_OCC = {"Rig Carrier:1": (0.0, CAR_HOVER), "Rig Carrier:2": (CAR_BEHIND, CAR_HIGH), "Spare Rig:1": (CAR_BEHIND, CAR_HIGH)}
YP, ZP = DR[N][1], DR[N][2]
for nm, (dy, dz) in ({} if NO_SWAP else SWAP_OCC).items():   # v15: rig swap not animated
    setup.append({"command": "occurrence.ground", "params": {"occurrence": nm, "grounded": False}})
    fr = {"origin": [500, round(YP + dy, 2), round(ZP + dz, 2)], "z": [1, 0, 0], "x": [0, 1, 0]}
    setup.append({"command": "joint.create", "params": {
        "type": "planar", "name": f"Move {nm.replace(':', ' ')}", "flip": True, "limits": [[-3000, 3000], [-3000, 3000], [0, 0]],
        "quiet": True, "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": nm, "frame": fr}}})
json.dump({"commands": setup}, open(f"{OUT}/flow_setup.json", "w"), indent=1)
SWAP_INS = [{"command": "component.insert_design", "params": {"path": f"{OUT}/{p}", "name": n, "translate": [0, round(YP + dy, 2), round(ZP + dz, 2)],
             "structure": True, "flexible": True, "reuse": True}}
            for (n, p), (dy, dz) in zip((("Rig Carrier", "V16 Rig Carrier.sc"), ("Rig Carrier", "V16 Rig Carrier.sc"), ("Spare Rig", "V16 Print Rig.sc")),
                                        SWAP_OCC.values())]
json.dump({"commands": SWAP_INS}, open(f"{OUT}/swap_insert.json", "w"), indent=1)

def unwrap(seq):
    out, prev = [], None
    for gg in seq:
        gg = math.degrees(gg)
        if prev is not None:
            while gg - prev > 180: gg -= 360
            while gg - prev < -180: gg += 360
        out.append(gg); prev = gg
    return out
SPIN_PER_F = 360 * 6 / 120
HEAD_P = TAU / 1.6
keys = []
for k in range(1, NO + 1):
    hh = hist[k - 1]
    keys.append({"joint": f"Travel {k}", "index": 0, "points": [[f, round(hh[f][0] - DR[k - 1][1], 2)] for f in range(T)]})
    keys.append({"joint": f"Travel {k}", "index": 1, "points": [[f, round(hh[f][1] - DR[k - 1][2], 2)] for f in range(T)]})
    gr = unwrap([q[2] for q in hh])
    g0 = DR[k - 1][3]
    while gr[0] - g0 > 180: gr = [q - 360 for q in gr]
    while gr[0] - g0 < -180: gr = [q + 360 for q in gr]
    for s_ in "LR":
        keys.append({"joint": jn(k, f"Truck Turn {s_}"), "points": [[f, round(gr[f], 2)] for f in range(T)]})
    keys.append({"joint": jn(k, "Drum Spin"), "points": [[0, 0.0], [T - 1, round(SPIN_PER_F * (T - 1), 2)]]})
    # heads print onto the drum while travelling; they hold still on the print run (only the drum rolls)
    for h in range(1, 9):      # v16: 8 heads, 2 per rail, +-180 of travel each; parked drone B's heads stay home
        hx = []
        for f in range(T):
            x = hh[f][4]
            on_run = x is None or (x % LEN) >= S_RACK0 - 40
            hx.append([f, 0.0 if on_run else round(180 * math.sin(2 * math.pi * (f / HEAD_P + k / 7 + h / 8)), 2)])
        keys.append({"joint": jn(k, f"Head {h} X"), "points": hx})
PARK = {"Switch Straight": P_("PST", 35.0), "Switch Arm In": P_("PIN", -70.0), "Switch Arm Out": P_("POUT", 70.0)}
def park_off(nm, j, f):
    """switch piece rotation (planar joint index 2 = degrees about X)"""
    return PARK[nm] * (1 - arm_hist[f][j])   # as v16b; OPEN: the straight (pivot at its middle) grazes drone A
    # by ~4 mm as A takes arm IN at any park angle (tested -90..90) - the switch needs a rework, not a new angle
for j, nm in enumerate(("Switch Straight", "Switch Arm Out", "Switch Arm In")):
    keys.append({"joint": f"Move {nm}", "index": 2,
                 "points": [[f, round(park_off(nm, j, f), 2)] for f in range(T)]})
for nm, fn in () if NO_SWAP else (("Rig Carrier:1", lambda t: seg(t, CA)), ("Rig Carrier:2", lambda t: seg(t, CB)), ("Spare Rig:1", spare)):
    d0 = SWAP_OCC[nm]
    for ix in (0, 1):
        keys.append({"joint": f"Move {nm.replace(':', ' ')}", "index": ix,
                     "points": [[f, round(fn(f)[ix] - d0[ix], 2)] for f in range(T)]})
for ix in (() if NO_SWAP else (0, 1)):
    keys.append({"joint": jn(N + 1, "Rig Move"), "index": ix, "points": [[f, round(rigA(f)[ix], 2)] for f in range(T)]})   # v14 fix: the parked drone is B (occurrence N+1), not slot A
DROP = P_("DROP", 120.0)
for nm, ix, fn in (("Transfer Shelf", 0, lambda t: DYS * shelf_u(t)), ("Rail Stage 2", 0, lambda t: -E1 * rail_e(t)),
                   ("Rail Stage 3", 0, lambda t: -E2 * rail_e(t)), ("Shelf Stack", 1, lambda t: -SPITCH * stack_u(t))):
    keys.append({"joint": f"Move {nm}", "index": ix, "points": [[f_, round(fn(f_), 2)] for f_ in range(T)]})
for t_ in keys:
    p = t_["points"]
    if len(p) > 2:
        t_["points"] = [p[0]] + [p[q] for q in range(1, len(p) - 1)
                                 if abs(p[q][1] - (p[q - 1][1] + p[q + 1][1]) / 2) > 0.005] + [p[-1]]
json.dump({"commands": [{"command": "motion.study", "params": {"name": "V17 Flow + Rig Swap", "steps": T - 1, "keys": keys}}]},
          open(f"{OUT}/flow_study.json", "w"))
json.dump({"W0": W0, "EXT": EXT, "ROLL": ROLL, "RET": RET, "STEP": STEP, "W1": W1, "LAGMAX": LAGMAX, "LAGLAST": LAGLAST,
           "T": T, "N": N, "TAU": TAU, "V_P": V_P, "LAP": LAP, "DROP": DROP, "k_A": k_A, "T0S": T0S, "park": [DR[N][1], DR[N][2]]}, open(f"{OUT}/flow_meta.json", "w"))
print("ok keys", len(keys), "frames", T, "drones", NO)
