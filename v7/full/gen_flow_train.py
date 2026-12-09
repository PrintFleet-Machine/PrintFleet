"""Smooth timetable animation for V7 Full Machine (2026-12-05), positions by formula, no step simulation.
- One speed profile s*(t) for the whole loop: print speed on the rack, fast in the bends and on the up column,
  slower on the queue straights; lap = 17 print slots, so the drones never stop or bunch up.
- Drone k runs the profile TAU*k frames behind drone 0; clearances are checked by math for every frame.
- Refill: B backs out of the bay into A's timetable slot, A (held just below the switch) goes forward into
  the bay, A's follower takes a small scheduled delay and catches up on the overhead return.
Run: python gen_flow_train.py <T dir>  -> train_setup.json, train_study.json, train_meta.json
"""
import json, math, sys, io, contextlib, bisect, os

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "gen_full_train_before_smooth.py"), encoding="utf-8").read()
g = {"__name__": "geo"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src[:src.index("# ---------------- simulation")], "geo", "exec"), g)
globals().update({k: v for k, v in g.items() if not k.startswith("__")})
OUT = sys.argv[1].rstrip("/")
ARGS = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
def P_(k, d): return float(ARGS.get(k, d))

# ---------------- speed profile (mm per frame)
VC, CZ = P_("VC", 22), P_("CZ", 120)        # bends
V1, SG1 = P_("V1", 25), P_("SG1", 400)      # last stretch of Q1 before the rack
V2, SG2 = P_("V2", 25), P_("SG2", 350)      # first stretch of the up column after the rack
VU = P_("VU", 18)                           # rest of the up column
VH = P_("VH", 6.8)                          # horizontal straights
W = P_("W", 60)                             # smoothing window, mm
DX = 2.0
NS = int(round(LEN / DX))
XS = [i * DX for i in range(NS)]
PT = [lat(x)[:2] for x in XS]
corner = [False] * NS
for i in range(1, NS - 1):
    a = math.atan2(PT[i][1] - PT[i - 1][1], PT[i][0] - PT[i - 1][0])
    b = math.atan2(PT[i + 1][1] - PT[i][1], PT[i + 1][0] - PT[i][0])
    if abs((b - a + math.pi) % (2 * math.pi) - math.pi) > 1e-3: corner[i] = True
groups = []
for i in range(NS):
    if not corner[i]: continue
    if groups and i - groups[-1][1] <= 3: groups[-1][1] = i
    else: groups.append([i, i])
vert = [abs(PT[(i + 1) % NS][1] - PT[i][1]) > abs(PT[(i + 1) % NS][0] - PT[i][0]) for i in range(NS)]
near = [False] * NS
for a, b in groups:
    for j in range(max(0, a - int(CZ / DX)), min(NS, b + int(CZ / DX))): near[j] = True
base = []
for i, x in enumerate(XS):
    if x >= S_RACK0: base.append(V_P)
    elif x < SG2: base.append(V2)
    elif x < S_SW: base.append(max(VU, VC if near[i] else 0))
    elif x >= S_RACK0 - SG1: base.append(V1)
    elif near[i]: base.append(VC)
    elif not vert[i]: base.append(VH)
    else: base.append(None)
if P_("UNI", 0) == 3:            # gentle: rack, up column VU, corners VC (zone CZ), everything else one solved speed
    base = [V_P if x >= S_RACK0 else (VU if x < S_SW else (VC if near[i] else None)) for i, x in enumerate(XS)]
elif P_("UNI", 0):                  # 2026-12-05: one steady speed everywhere off the rack (no fast bends / slow straights)
    base = [V_P if x >= S_RACK0 else (VU if (P_("UNI", 0) == 2 and x < S_SW) else None) for x in XS]
VS = 8.0
for it in range(80):
    v = [b if b is not None else VS for b in base]
    h = int(W / DX / 2)
    if h > 0:
        ext = v[-h:] + v + v[:h]; pre = [0.0]
        for q in ext: pre.append(pre[-1] + q)
        v = [V_P if XS[i] >= S_RACK0 else (pre[i + 2 * h + 1] - pre[i]) / (2 * h + 1) for i in range(NS)]
    LAP = sum(DX / q for q in v)
    if abs(LAP - 17 * TAU) < 1e-4: break
    VS *= 1 + (LAP - 17 * TAU) / (17 * TAU) * 2
VPRO = v
FT = [0.0]
for i in range(NS): FT.append(FT[-1] + DX / VPRO[i])
LAP = FT[-1]
def sof(t):                       # loop position at profile time t
    t %= LAP
    i = min(max(bisect.bisect_right(FT, t) - 1, 0), NS - 1)
    return (i + (t - FT[i]) / (FT[i + 1] - FT[i])) * DX
def tof(x):                       # profile time at loop position x
    x %= LEN; i = min(int(x / DX), NS - 1)
    return FT[i] + (x - i * DX) / VPRO[i]
def vof(x): return VPRO[min(int((x % LEN) / DX), NS - 1)]
print("profile: straights", round(VS, 2), "horizontal", VH, "up column", VU, "bends", VC, "lap", round(LAP, 2))

# ---------------- slots: slot k runs the profile k*TAU frames behind slot 0
T_SLOT0 = (tof(S_RET) - P_("TR", 58.4)) % LAP   # slot 0 reaches S_RET exactly at frame TR (any phase, not 40-frame steps)
def tau(k, t): return T_SLOT0 + t - k * TAU

# ---------------- refill plan (times in frames)
T_R_WANT = P_("TR", 62)           # wanted time of A's slot at the return start S_RET
k_A = min(range(17), key=lambda k: abs(((tof(S_RET) - tau(k, 0)) % LAP) - T_R_WANT))
T_R = (tof(S_RET) - tau(k_A, 0)) % LAP
k_A2 = (k_A + 1) % 17
H_A = P_("HA", 820)               # A's hold position on the up column
ACC = P_("ACC", 2.0)              # mm/frame^2 for the planned starts and stops
V_GO = P_("VGO", 28)              # A into the bay
V_BK = vof(S_RET)                 # B backs out at the loop speed it joins with
FL2 = 6                           # arm swing frames
CLR_RET = P_("CLRR", 100)         # loop drone past S_RET before the arms move
CLR_B = P_("CLRB", 40)            # B past S_RET before the front arm drops

class Mover:                      # 1-D plan: list of (t0, s0, v0, a) pieces
    def __init__(self): self.pc = []
    def add(self, t0, s0, v0, a): self.pc.append((t0, s0, v0, a))
    def at(self, t):
        i = max(0, bisect.bisect_right([p[0] for p in self.pc], t) - 1)
        t0, s0, v0, a = self.pc[i]; dt = t - t0
        return s0 + v0 * dt + 0.5 * a * dt * dt
def stop_dist(v, a): return v * v / (2 * a)

# A: nominal until the braking point, stops at H_A, waits, goes up through the switch into the bay
tA_brk_s = H_A - stop_dist(vof(H_A), ACC)
tA_brk = T_R - (tof(S_RET) - tof(tA_brk_s))
vA = vof(tA_brk_s)
tA_stop = tA_brk + vA / ACC
# B: from rest in the bay, accelerate to V_BK, arrive at S_RET at T_R
LB = BACK.L
V_BF = max(V_BK, P_("VBF", 20))   # B's quick run down the bay track, easing to loop speed for the merge
_ta1 = V_BF / ACC; _d1 = 0.5 * ACC * _ta1 ** 2
_td = (V_BF - V_BK) / ACC; _d3 = (V_BF ** 2 - V_BK ** 2) / (2 * ACC)
_tc = (LB - _d1 - _d3) / V_BF
assert _tc >= 0, "bay track too short for VBF"
tB0 = T_R - (_ta1 + _tc + _td)
def B_p(t):
    if t <= tB0: return 0.0
    dt = t - tB0
    if dt < _ta1: return 0.5 * ACC * dt * dt
    if dt < _ta1 + _tc: return _d1 + V_BF * (dt - _ta1)
    u = dt - _ta1 - _tc
    if u < _td: return _d1 + V_BF * _tc + V_BF * u - 0.5 * ACC * u * u
    return LB + V_BK * (u - _td)
def B_t(p):                        # time B reaches p
    lo, hi = tB0, T_R + 1
    for _ in range(60):
        mid = (lo + hi) / 2
        if B_p(mid) >= p: hi = mid
        else: lo = mid
    return hi
# leader of A passes S_RET + CLR_RET -> arms N->S
t_L = T_R - TAU + (tof(S_RET + CLR_RET) - tof(S_RET))
t_NS = max(t_L, 0.0)
t_gate = B_t(B_GATE)
# B on the loop past S_RET + CLR_B -> front arm drops (S->F)
t_SF = T_R + (tof(S_RET + CLR_B) - tof(S_RET))
# A leaves the hold: TGO after the front arm is down it reaches S_SW
tA_go = P_("TGO", t_SF + FL2 - 8)
A_total = (S_SW - H_A) + FWD.L
def A_plan():
    m = Mover()
    m.add(-1e9, None, None, None)
    # accelerate to V_GO, cruise, stop at the bay end
    ta = V_GO / ACC; da = 0.5 * ACC * ta * ta
    tc = (A_total - 2 * da) / V_GO
    return ta, da, tc
ta_go, da_go, tc_go = A_plan()
tA_end = tA_go + 2 * ta_go + tc_go
def A_dist(t):                     # distance past H_A after leaving the hold
    if t <= tA_go: return 0.0
    dt = t - tA_go
    if dt < ta_go: return 0.5 * ACC * dt * dt
    if dt < ta_go + tc_go: return da_go + V_GO * (dt - ta_go)
    u = min(dt - ta_go - tc_go, ta_go)
    return da_go + V_GO * tc_go + V_GO * u - 0.5 * ACC * u * u
def A_state(t):                    # ("loop", s) or ("fwd", p)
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
t_FN = A_time_at_fwd(FA_CLEAR)
t_N = t_FN + FL2
# A2: delay so it reaches S_SW - CLR2 only after the arms are back to N, then catch up
CLR2 = P_("CLR2", 40)
tA2_nom = T_R + TAU - (tof(S_RET) - tof(S_SW - CLR2))
t_A_drop = A_time_at_fwd(P_("PDROP", 395))      # A down the bay drop, clear of the up column
tA2_hold = T_R + TAU - (tof(S_RET) - tof(H_A))   # A2 nominal at the hold height
D2 = max(0.0, t_N - tA2_nom, t_A_drop - tA2_hold) + P_("D2X", 1)
R2 = P_("R2", 1.0)                 # delay ramp rate (fraction of nominal speed taken away at most)
C2 = P_("C2", 0.3)                # catch-up: extra speed fraction at most
a1 = tA2_nom - D2 / R2 * 1.5 - P_("A2E", 15)  # delay builds before A2 reaches the switch
a2 = a1 + D2 / R2 * 1.5
b1 = max(a2, t_A_drop) + P_("B1", 0)
b2 = b1 + D2 / C2 * 1.5
def ss(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def delay(t): return D2 * (ss((t - a1) / (a2 - a1)) - ss((t - b1) / (b2 - b1)))
def delay_slot(k, t):              # periodic: the refill of cycle c works on slot k_A2 + 4c
    d = 0.0
    for c in (-1, 0, 1):
        if (k - k_A2 - 4 * c) % 17 == 0: d += delay(t - 160 * c)
    return d

print(f"slot A {k_A}: T_R {T_R:.1f}; A brakes {tA_brk:.1f} stops {tA_stop:.1f} goes {tA_go:.1f} at switch {t_SW_A:.1f} in bay {tA_end:.1f}")
print(f"B starts {tB0:.1f} gate {t_gate:.1f}; arms N->S {t_NS:.1f}, S->F {t_SF:.1f}, F->N {t_FN:.1f}; A2 delay {D2:.1f} ({a1:.0f}-{a2:.0f}, back {b1:.0f}-{b2:.0f})")

# ---------------- positions at any time
def loop_pos(x): return lat(x)
def state(occ, t):
    """occ 0..16 = slot k, 17 = B. Returns (y, z, grip, label, s-or-None)."""
    if occ == 17:
        if t < T_R:
            p = B_p(t); y, z, f = BACK.at(min(p, BACK.L)); return y, z, f, "back", None
        x = sof(tau(k_A, t)); y, z, f = lat(x); return y, z, lgrip(x), "loop", x
    k = occ
    if k == k_A:
        st = A_state(t)
        if st[0] == "loop":
            x = st[1]; y, z, f = lat(x); return y, z, lgrip(x), "loop", x
        y, z, f = FWD.at(st[1]); return y, z, f, "fwd", None
    x = sof(tau(k, t) - delay_slot(k, t)); y, z, f = lat(x); return y, z, lgrip(x), "loop", x

def arms(t):
    """(back, front) angles; linear during a swing."""
    def sw(t0, a, b): u = max(0.0, min(1.0, (t - t0) / FL2)); return a + (b - a) * u
    if t < t_NS: return 0.0, 0.0
    if t < t_SF: return sw(t_NS, 0.0, -45.0), 0.0
    if t < t_FN: return -45.0, sw(t_SF, 0.0, -45.0)
    return sw(t_FN, -45.0, 0.0), sw(t_FN, -45.0, 0.0)

# ---------------- checks by math
errs = []
assert tB0 >= 0 and tA_end <= T_RUN - 1, ("refill outside the window", tB0, tA_end)
assert t_gate >= t_NS + FL2, ("B at the gate before the arms are straight", t_gate, t_NS + FL2)
assert t_SW_A >= t_SF + FL2, ("A at the switch before the front arm is down", t_SW_A, t_SF + FL2)
worst = 1e9; wh = None
NSUB = 4
rack_ok = True
for f4 in range(T_RUN * NSUB):
    t = f4 / NSUB
    S = [state(o, t) for o in range(18)]
    for i in range(18):
        for j in range(i + 1, 18):
            m = max(abs(S[i][0] - S[j][0]) - BOX_Y, abs(S[i][1] - S[j][1]) - BOX_Z)
            if m < worst: worst = m; wh = (t, i, j, S[i][3], S[j][3], [round(S[i][0]), round(S[i][1])], [round(S[j][0]), round(S[j][1])])
    # switch rules: nobody on the arc while the arms are not N; A2 below the switch until N
    ba, fa_ = arms(t)
    for o in range(18):
        x = S[o][4]
        if x is None: continue
        on_arc = S_SW - 1 < x % LEN < S_RET + (CLR_RET if t_NS <= t < t_NS + FL2 or t_FN <= t < t_N else 0)
        if on_arc and (ba != 0.0 or fa_ != 0.0) and not (o == k_A) and not (o == 17):
            errs.append(("arc while switched", t, o, round(x)))
    # rack at print speed: delayed slots must not be on the rack while delayed
    for k in range(17):
        if k == k_A: continue
        x = sof(tau(k, t) - delay_slot(k, t)) % LEN
        if x > S_RACK0 - 1 and abs(delay_slot(k, t)) > 1e-6: rack_ok = False
print("worst body clearance beyond the 1/2in box", round(worst, 1), "mm at", wh)
print("switch rule breaks", len(errs), errs[:3], "; rack untouched", rack_ok)
if "--check" in sys.argv: sys.exit(0)
assert worst >= 0 and not errs and rack_ok

# ---------------- smoothness report: speed and accel per drone
mx_v = mx_a = 0
for o in range(18):
    P = [state(o, f)[:2] for f in range(T_RUN + 2)]
    V = [math.dist(P[f + 1], P[f]) for f in range(T_RUN + 1)]
    mx_v = max(mx_v, max(V)); mx_a = max(mx_a, max(abs(V[f + 1] - V[f]) for f in range(T_RUN)))
print("top speed", round(mx_v, 1), "mm/frame (", round(mx_v / V_P, 2), "x print ); top change per frame", round(mx_a, 2))

# ---------------- histories, closure
hist = [[state(o, f)[:3] for f in range(T_RUN)] for o in range(18)]
P0 = [h[0][:2] for h in hist]
P1 = [state(o, T_RUN)[:2] for o in range(17)] + [FWD.at(FWD.L)[:2]]
P1[k_A] = FWD.at(FWD.L)[:2]; P1[17] = state(17, T_RUN)[:2]
cl = max(min(math.dist(p, q) for q in P0) for p in P1)
print("loop closure: worst mismatch", round(cl, 1), "mm")
assert cl < 3
# final clash check with the real bodies (250 x 270)
for f in range(T_RUN):
    for i in range(18):
        for j in range(i + 1, 18):
            a, b = hist[i][f], hist[j][f]
            assert not (abs(a[0] - b[0]) < 2 * DH and abs(a[1] - b[1]) < 270.0), ("CLASH", f, i, j)
arm_hist = [arms(f + 1) for f in range(T_RUN)]

# ---------------- occurrences 1..17 = slots, 18 = B (the bay drone at frame 0)
occ_h = hist
def jn(k, j): return j if k == 1 else f"Drone Up 1:{k}: {j}"
setup = []
for k in range(1, 19):
    setup.append({"command": "occurrence.ground", "params": {"occurrence": f"Drone Up 1:{k}", "grounded": False}})
    fr = {"origin": [500, DR[k - 1][1], DR[k - 1][2]], "z": [1, 0, 0], "x": [0, 1, 0]}
    setup.append({"command": "joint.create", "params": {
        "type": "planar", "name": f"Travel {k}", "flip": True, "limits": [[-6000, 6000], [-3000, 3000], [0, 0]],
        "quiet": True, "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": f"Drone Up 1:{k}", "frame": fr}}})
PARTS = {"Switch Back Arm": [500, R, ZT], "Switch Front Arm": [500, -R, ZT],
         "Print Shelf": [500, 0, 0], "Part": [500, 0, 0], "Dolly": [500, 0, 0], "Stack": [500, 0, 0]}
for nm, o in PARTS.items():
    setup.append({"command": "occurrence.ground", "params": {"occurrence": f"{nm}:1", "grounded": False}})
    fr = {"origin": o, "z": [1, 0, 0], "x": [0, 1, 0]}
    setup.append({"command": "joint.create", "params": {
        "type": "planar", "name": f"Move {nm}", "flip": True, "limits": [[-6000, 6000], [-4000, 4000], [-360, 360]],
        "quiet": True, "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": f"{nm}:1", "frame": fr}}})
json.dump({"commands": setup}, open(f"{OUT}/train_setup.json", "w"), indent=1)

keys = []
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
for k in range(1, 19):
    hh = occ_h[k - 1]
    H_ = hh + [hh[-1]] * T_HOLD
    keys.append({"joint": f"Travel {k}", "index": 0, "points": [[f, round(H_[f][0] - DR[k - 1][1], 2)] for f in range(T)]})
    keys.append({"joint": f"Travel {k}", "index": 1, "points": [[f, round(H_[f][1] - DR[k - 1][2], 2)] for f in range(T)]})
    gr = unwrap([q[2] for q in H_])
    for s_ in "LR":
        keys.append({"joint": jn(k, f"Grip Turn {s_}"), "points": [[f, round(gr[f], 2)] for f in range(T)]})
    keys.append({"joint": jn(k, "Drum Spin"), "points": [[0, 0.0], [T_RUN - 1, round(SPIN_PER_F * (T_RUN - 1), 2)], [T - 1, round(SPIN_PER_F * (T_RUN - 1), 2)]]})
    hx = [[f, round(260 * math.sin(2 * math.pi * (min(f, T_RUN) / HEAD_P + k / 7)), 2)] for f in range(T)]
    keys.append({"joint": jn(k, "Build Head X"), "points": hx})
    keys.append({"joint": jn(k, "Support Head X"), "points": [[f, -v_] for f, v_ in hx]})
keys.append({"joint": "Move Switch Back Arm", "index": 2, "points": [[f, round(arm_hist[f][0] if f < T_RUN else 0.0, 2)] for f in range(T)]})
keys.append({"joint": "Move Switch Front Arm", "index": 2, "points": [[f, round(arm_hist[f][1] if f < T_RUN else 0.0, 2)] for f in range(T)]})
ST_YM = O_Q3 + DH - 12 * IN; SH_YM = (O_UP + O_Q1) / 2
SHIFT_Y = ST_YM - SH_YM; LIFT = 15.0
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def seg(f, a, b): return ease((f - a) / (b - a))
shelf_y, shelf_z, stack_z, part_z = [], [], [], []
for f in range(T):
    h_ = f - T_RUN
    if h_ < 0:
        shelf_y.append([f, 0.0]); shelf_z.append([f, 0.0]); stack_z.append([f, 0.0]); part_z.append([f, 0.0]); continue
    y = SHIFT_Y * (seg(h_, 6, 30) - seg(h_, 54, 76))
    z = LIFT * (seg(h_, 32, 40) - seg(h_, 44, 52))
    shelf_y.append([f, round(y, 2)]); shelf_z.append([f, round(z, 2)]); stack_z.append([f, round(z, 2)])
    part_z.append([f, -3000.0 if 3 <= h_ < T_HOLD - 1 else 0.0])
keys.append({"joint": "Move Print Shelf", "index": 0, "points": shelf_y})
keys.append({"joint": "Move Print Shelf", "index": 1, "points": shelf_z})
keys.append({"joint": "Move Dolly", "index": 0, "points": shelf_y})
keys.append({"joint": "Move Stack", "index": 1, "points": stack_z})
keys.append({"joint": "Move Part", "index": 1, "points": part_z})
for t_ in keys:
    p = t_["points"]
    t_["points"] = [p[0]] + [p[q] for q in range(1, len(p) - 1)
                             if abs(p[q][1] - (p[q - 1][1] + p[q + 1][1]) / 2) > 0.005] + [p[-1]]
json.dump({"commands": [{"command": "motion.study", "params": {"name": "V7 Train", "steps": T - 1, "keys": keys}}]},
          open(f"{OUT}/train_study.json", "w"))
json.dump({"T": T, "T_RUN": T_RUN, "TAU": TAU, "V_P": V_P, "LAP": LAP}, open(f"{OUT}/train_meta.json", "w"))
print("ok keys", len(keys), "frames", T)
