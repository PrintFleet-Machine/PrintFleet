"""Timetable animation for V7 Full Machine Anim2 (2026-12-05).
- Print stretch: fixed print speed V_P; drones leave the queue head every TAU frames -> 16" apart while printing.
- Elsewhere drones travel up to 2.7 x V_P, half that in bends; they bunch up in the queue at 14" pitch.
- Refill trip: the top switch goes straight (both arms flat), the refilled bay drone backs out into the
  overhead return, the switch sends the next up-column drone forward into the bay, switch back to normal.
- Shelf swap hold at the end (no printing): part removed, shelf on its dolly into storage, stack steps up 0.6",
  steps back down, (same, LIFO) shelf comes out.
Run: python gen_full_train.py <T dir>  -> train_setup.json, train_study.json, train_meta.json
"""
import json, math, sys

OUT = sys.argv[1].rstrip("/")
SHAFT, OFF, R, IN, DH = 125.0, 41.7, 76.2, 25.4, 125.0
def Y2(x): return IN * x + 115.8
DS = (37.7 - (-6.2) - 28.0) * IN   # 28" rack (see build_full_v7c.py)
O_UP, O_Q1, O_Q2 = Y2(-6.2), Y2(37.7) - DS, Y2(48.7) - DS
O_Q3 = O_Q2 + max(2 * R + 2 * OFF, 2 * DH + 30)
Y_UP = O_UP + OFF
Y_Q1, Y_Q2, Y_Q3 = O_Q1 - OFF, O_Q2 + OFF, O_Q3 - OFF
H = 2413.0; ZT = H - 140.0
STACK_TOP = 425.0
ZUB = STACK_TOP + 15 + SHAFT + OFF + 105
RET_BOT = ZT - (SHAFT - OFF) - 105
ZAP = RET_BOT - 27
ZD = 1000.0
Y_BAY = (O_UP - DH) - 20 - DH - OFF
O_BAY = Y_BAY + OFF
Z_BAYTUBE = 1800.0 + SHAFT
D90 = math.pi / 2
DR = json.load(open(f"{OUT}/drones_v7c.json"))

# ---------------- speeds (mm per frame) and timing
TAU = 40                       # frames between print slots
SPACE_P = 16 * IN              # 16" between printing drones
V_P = SPACE_P / TAU
import os
V_F = float(os.environ.get("VF_RATIO", "1.4")) * V_P   # slow, steady travel off the rack
V_B = float(os.environ.get("VB_RATIO", "1.0")) * V_F   # bends
ACC = float(os.environ.get("ACC", "1.2"))    # mm/frame^2: gentle starts and stops
V_UP = 2.7 * V_P                # up column, switch and refill moves stay brisk
V_UPB = 0.5 * V_UP
HZ = 400.0                     # look-ahead for braking, mm
QP = 14 * IN                   # queue pitch / minimum gap
M = 4                          # print slots per GIF run
T_RUN = M * TAU
T_HOLD = 80
T = T_RUN + T_HOLD
FL = 6                         # switch arm swing, frames
CLR = 150.0                    # switch clear distance
SUB = 4
BOX_Y = 2 * DH + 12            # body depth 250 + 1/2" clearance
BOX_Z = 270.0 + 12             # body height 270 + 1/2" clearance
LOOK = 41                      # leader look-ahead samples (10 mm apart, 16")

# ---------------- path helpers: samples (y, z, heading, speed)
STEP = 2.0
def line(pts, a, b, v):
    L = math.dist(a, b); n = max(1, int(L / STEP)); h = math.atan2(b[1] - a[1], b[0] - a[0])
    for k in range(n): pts.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, h, v))
def arc(pts, c, a1, a2, v):
    n = max(2, int(R * abs(a2 - a1) / STEP)); sg = 1 if a2 > a1 else -1
    for k in range(n):
        a = a1 + (a2 - a1) * k / n
        pts.append((c[0] + R * math.cos(a), c[1] + R * math.sin(a), a + sg * D90, v))
def origin(y, z, face):
    return (y - OFF * math.sin(face), z + OFF * math.cos(face) - SHAFT)

class Path:
    def __init__(s, samples, faces=None):
        s.p = samples
        s.face = faces or [q[2] for q in samples]
        s.o = [origin(q[0], q[1], f) for q, f in zip(samples, s.face)]
        s.S = [0.0]
        for i in range(1, len(s.o)): s.S.append(s.S[-1] + math.dist((s.p[i - 1][0], s.p[i - 1][1]), (s.p[i][0], s.p[i][1])))
        s.L = s.S[-1]
    def idx(s, x):
        lo, hi = 0, len(s.S) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if s.S[m] <= x: lo = m
            else: hi = m
        return lo
    def at(s, x):
        i = s.idx(x); j = min(i + 1, len(s.S) - 1)
        t = 0 if j == i else (x - s.S[i]) / (s.S[j] - s.S[i]); t = max(0, min(1, t))
        a, b = s.o[i], s.o[j]
        fa, fb = s.face[i], s.face[j]
        while fb - fa > math.pi: fb -= 2 * math.pi
        while fb - fa < -math.pi: fb += 2 * math.pi
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, fa + (fb - fa) * t
    def v(s, x): return s.p[s.idx(x)][3]
    def tube(s, x): q = s.p[s.idx(x)]; return q[0], q[1]

# ---------------- the loop (tube path; the rack is added as tube points one SHAFT above the origin line)
lp = []
line(lp, (Y_UP, ZD + SHAFT), (Y_UP, ZT - R), V_UP)                 # up column
S_SW = None
n_up = len(lp)
arc(lp, (R, ZT - R), math.pi, D90, V_UPB)                          # switch back arm
n_ret = len(lp)
line(lp, (R, ZT), (Y_Q3 - R, ZT), V_UP)                           # overhead return
arc(lp, (Y_Q3 - R, ZT - R), D90, 0.0, V_UPB)
line(lp, (Y_Q3, ZT - R), (Y_Q3, ZUB + R), V_F)                   # Q3 down
arc(lp, (Y_Q3 - R, ZUB + R), 0.0, -D90, V_B)
line(lp, (Y_Q3 - R, ZUB), (Y_Q2 + R, ZUB), V_F)
arc(lp, (Y_Q2 + R, ZUB + R), -D90, -math.pi, V_B)
line(lp, (Y_Q2, ZUB + R), (Y_Q2, ZAP - R), V_F)                  # Q2 up
arc(lp, (Y_Q2 - R, ZAP - R), 0.0, D90, V_B)
line(lp, (Y_Q2 - R, ZAP), (Y_Q1 + R, ZAP), V_F)
arc(lp, (Y_Q1 + R, ZAP - R), D90, math.pi, V_B)
line(lp, (Y_Q1, ZAP - R), (Y_Q1, ZD + SHAFT), V_F)               # Q1 down
n_rack = len(lp)
# rack: origin moves O_Q1 -> O_UP at ZD with heading 180 (origin = tube - OFF*n - SHAFT, n=(0,1)) -> tube z = ZD+SHAFT+OFF
# keep the origin exact: build rack samples whose origin() gives (y, ZD)
n = int((O_Q1 - O_UP) / STEP)
for k in range(n):
    y = O_Q1 + (O_UP - O_Q1) * k / n
    lp.append((y, ZD + SHAFT + OFF, math.pi, V_P))
lp.append((O_UP, ZD + SHAFT + OFF, math.pi, V_P))
# faces: tube heading, except the rack->up corner / Q1->rack corner jumps are fine (gondola, quick)
LOOP = Path(lp)
# close the loop: last rack point -> first up point
LOOP.L_close = LOOP.L + math.dist(LOOP.o[-1], LOOP.o[0])
LEN = LOOP.L_close
S_SW = LOOP.S[n_up]                       # top of up column (switch centre below)
S_RET = LOOP.S[n_ret]                     # end of the back arm (start of the return)
S_RACK0 = LOOP.S[n_rack]                  # rack start (Q1 hand-off)
S_RACK1 = LOOP.L                          # rack end (front)
S_HEAD = S_RACK0 - QP                     # queue head: one pitch above the rack hand-off
S_HOLD = S_SW - 325.0                     # refill drone waits here while the refilled one crosses
def lat(x):
    x %= LEN
    if x > LOOP.L:
        t = (x - LOOP.L) / (LEN - LOOP.L); a, b = LOOP.o[-1], LOOP.o[0]
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, D90
    return LOOP.at(x)
def lv(x):
    x %= LEN
    return V_P if x > LOOP.L else LOOP.v(x)
def lgrip(x):                             # smoothed heading for the grips (as the earlier GIFs)
    a, b = lat(x - 60), lat(x + 60)
    return math.atan2(b[1] - a[1], b[0] - a[0])

travel = sum(STEP / q[3] for q in lp)
print("loop", round(LEN / 304.8, 1), "ft; travel time", round(travel), "frames; cycle 17 slots =", 17 * TAU)

# ---------------- forward path into the bay (A) and back-out path (B)
fa = []
arc(fa, (-R, ZT - R), 0.0, D90, V_UPB)                             # front curve (front arm down)
line(fa, (-R, ZT), (Y_BAY + R, ZT), V_UP)                         # front stub
arc(fa, (Y_BAY + R, ZT - R), D90, math.pi, V_UPB)                  # front bend
line(fa, (Y_BAY, ZT - R), (Y_BAY, Z_BAYTUBE), V_UPB)               # bay drop
fa.append((Y_BAY, Z_BAYTUBE, -D90, V_UPB))
FWD = Path(fa)
FA_CLEAR = R * D90 + CLR                                         # A past the front arm

bp = []
line(bp, (Y_BAY, Z_BAYTUBE), (Y_BAY, ZT - R), V_UPB)               # back up the drop
arc(bp, (Y_BAY + R, ZT - R), math.pi, D90, V_UPB)
B_GATE_I = len(bp)
line(bp, (Y_BAY + R, ZT), (-R, ZT), V_UP)                         # stub
B_X0 = len(bp)
line(bp, (-R, ZT), (R, ZT), V_UP)                                 # straight across the switch
B_X1 = len(bp)
bp.append((R, ZT, 0.0, V_UP))
faces = []
for i, q in enumerate(bp):
    if i < B_X0: faces.append(q[2] + math.pi)                    # backing: faces the other way
    elif i < B_X1: faces.append(math.pi - math.pi * (i - B_X0) / (B_X1 - B_X0))   # turns gradually across the switch
    else: faces.append(0.0)
BACK = Path(bp, faces)
B_GATE = BACK.S[B_GATE_I]

# ---------------- simulation
NL = 17
class D: pass
drones = []
for i in range(NL):
    d = D(); d.mode = "loop"; d.cross = 0; d.hist = []; d.v = 0.0
    s = S_HEAD if i == 0 else drones[-1].s - 1.2 * QP
    while any(abs(lat(s)[0] - lat(e.s)[0]) < BOX_Y and abs(lat(s)[1] - lat(e.s)[1]) < BOX_Z for e in drones):
        s -= 10.0                                   # start clear of every placed body box
    d.s = s
    drones.append(d)
bay = D(); bay.mode = "bay"; bay.p = 0.0; bay.hist = []
allowed = 0
crossed = [0]
sw = {"state": "N", "t_end": -1, "next": None}
arm_hist = []          # (back angle, front angle) per frame
BACK_ANG = {"N": 0.0, "S": -45.0, "F": -45.0}
FRONT_ANG = {"N": 0.0, "S": 0.0, "F": -45.0}
cur_arm = [0.0, 0.0]
refill = None          # dict once armed

def order():           # loop drones sorted by s, travel order
    return sorted([d for d in drones if d.mode == "loop"], key=lambda d: d.s)

def ahead_gap(d, loopers):
    best = None
    for e in loopers:
        if e is d: continue
        g = (e.s - d.s) % LEN
        if best is None or g < best: best = g
    return best

import os
WARM = int(os.environ.get("WARM_SLOTS", "40")) * TAU
ARM0 = WARM - 6 * T_RUN          # refills start 6 windows before the recorded one
t0 = None
rack_viol = 0
dbg = [0]
frame = 0
total_frames = WARM + T_RUN
while frame < total_frames:
    # one refill per GIF window, also during the warm-up, so the recorded window starts and ends
    # in the same (periodic) state: the last refilled drone becomes the bay drone for the next one
    if frame >= ARM0 and (frame - WARM) % T_RUN == 0 and refill is not None and refill["stage"] == 5:
        bay = refill["A"]; bay.mode = "bay"; bay.p = 0.0
        refill = None
    if frame >= ARM0 and refill is None and (frame - WARM) % T_RUN < T_RUN // 2:
        # arm the refill: A = loop drone on the up column with room to stop at S_HOLD
        cands = [d for d in drones if d.mode == "loop" and (d.s % LEN) < S_HOLD - 300]
        if cands:
            A = max(cands, key=lambda d: d.s % LEN)
            refill = {"A": A, "B": bay, "stage": 0, "f": frame - WARM}
            bay.mode = "back"
            if frame >= WARM: print("refill armed at frame", frame - WARM)
    for sub in range(SUB):
        t = frame + sub / SUB
        dt = 1.0 / SUB
        if (frame - WARM) % TAU == 0 and sub == 0 and frame >= 0:
            allowed += 1
            if os.environ.get("DIAG") and frame >= WARM - 3 * T_RUN and allowed - crossed[0] > 1:
                def sec(x):
                    x %= LEN
                    for nm, lo_, hi_ in (("up", 0, S_SW), ("sw", S_SW, S_RET), ("ret", S_RET, S_HEAD), ("rack", S_HEAD, LEN + 1)):
                        if lo_ <= x < hi_: return nm
                lst = sorted(((d.s % LEN), round(getattr(d, "v", -1), 1)) for d in drones if d.mode == "loop")
                print("MISS f", frame - WARM, "stage", refill and refill["stage"], "sw", sw["state"], [(sec(x), round(x), v) for x, v in lst])
        # switch state machine
        if sw["next"] and t >= sw["t_end"]:
            sw["state"] = sw["next"]; sw["next"] = None
        if refill and sw["next"] is None:
            A, B = refill["A"], refill["B"]
            others = [d for d in drones if d.mode == "loop" and d is not A]
            busy = any(S_HOLD - 5 <= (d.s % LEN) <= S_RET + CLR for d in others)
            if refill["stage"] == 0 and sw["state"] == "N" and not busy and (A.s % LEN) <= S_HOLD + 1:
                sw["next"] = "S"; sw["t_start"] = t; sw["t_end"] = t + FL; refill["stage"] = 1
            elif refill["stage"] == 1 and sw["state"] == "S" and B.mode == "loop":
                sw["next"] = "F"; sw["t_start"] = t; sw["t_end"] = t + FL; refill["stage"] = 2
            elif refill["stage"] == 3 and A.p > FA_CLEAR:
                sw["next"] = "S"; sw["t_start"] = t; sw["t_end"] = t + FL; refill["stage"] = 4
            elif refill["stage"] == 4 and sw["state"] == "S":
                sw["next"] = "N"; sw["t_start"] = t; sw["t_end"] = t + FL; refill["stage"] = 5
        # move loop drones
        loopers = [d for d in drones if d.mode == "loop"]
        new = {}; lim0 = {}; glim = {}
        for d in loopers:
            x = d.s % LEN
            step = max(lv(x) * dt, HZ)
            g = ahead_gap(d, loopers)
            lim = d.s + step
            gap_lim = d.s + g - QP if g is not None else lim
            # queue head release
            hx = (S_HEAD - x) % LEN
            if hx > LEN - 1e-6: hx = 0.0
            if hx <= step and crossed[0] >= allowed:
                lim = min(lim, d.s + hx)
            # switch gate
            if refill and d is refill["A"]:
                if refill["stage"] < 2 or sw["state"] != "F" or sw["next"]:
                    gx = (S_HOLD - x) % LEN
                    if gx > LEN - 1e-6: gx = 0.0
                    if gx < step + 1e-9: lim = min(lim, d.s + gx)
            else:
                gx = (S_SW - x) % LEN
                if gx > LEN - 1e-6: gx = 0.0
                if gx < step + 1e-9 and (sw["state"] != "N" or sw["next"]):
                    lim = min(lim, d.s + gx)
            lim = max(lim, d.s)
            glim[d] = lim                                  # gates and queue head (fixed stops)
            new[d] = max(d.s, min(lim, gap_lim)); lim0[d] = lim
        # body boxes (gondola drones stay level: Y +-DH, Z -105..+165): a drone may not move into
        # the box of a drone ahead of it on the path or of a drone off the loop (refill movers, bay)
        others = [o for o in drones + [bay] if o.mode != "loop"]
        opos = []
        for o in others:
            if o.mode == "fwd": opos += [FWD.at(min(FWD.L, o.p + k * 20.0))[:2] for k in range(30)]     # its next 24"
            elif o.mode == "back":
                b_go = refill is not None and refill["stage"] >= 1 and sw["state"] == "S"
                opos += [BACK.at(min(BACK.L, o.p + k * 20.0))[:2] for k in range(30 if b_go else 1)]
            else: opos.append(BACK.at(0.0)[:2])
        def hit(p, q): return abs(p[0] - q[0]) < BOX_Y and abs(p[1] - q[1]) < BOX_Z
        for d in loopers:
            ahead = [e for e in loopers if e is not d and 0 < (e.s - d.s) % LEN < 1000 + HZ]
            obst = [lat(e.s + k * 10.0)[:2] for e in ahead for k in range(LOOK)] + opos   # leader now + its next 16" (U-bend swing)
            def ok(s_):
                p = lat(s_)[:2]
                return not any(hit(p, q) for q in obst)
            if new[d] > d.s and not ok(new[d]):
                lo, hi = d.s, new[d]
                if not ok(lo): new[d] = d.s
                else:
                    for _b in range(12):
                        mid = (lo + hi) / 2
                        if ok(mid): lo = mid
                        else: hi = mid
                    new[d] = lo
            free = new[d] - d.s
            if os.environ.get("DIAG") and frame >= WARM and S_RACK0 + 1 < d.s % LEN < S_RACK1 - 1 and free < V_P * dt and dbg[0] < 4:
                dbg[0] += 1
                p0 = lat(d.s)[:2]
                hits = [(round(q[0] - p0[0]), round(q[1] - p0[1])) for q in obst if hit(p0, q)][:3]
                print("DBG f", frame - WARM, "x", round(d.s % LEN - S_RACK0), "free", round(free, 2), "lim0", round(lim0[d] - d.s, 1), "hits", hits,
                      "ahead", [(round((e.s - d.s) % LEN), [round(a - b) for a, b in zip(lat(e.s)[:2], p0)], round(getattr(e, 'v', -1), 1)) for e in ahead], "len_close", round(LEN - LOOP.L), "lat_end", [round(c) for c in lat(LOOP.L)[:2]], [round(c) for c in lat(0)[:2]], [round(c) for c in lat(50)[:2]])
            x = d.s % LEN
            on_rack = S_RACK0 - 1 <= x <= S_RACK1 + 1 or x > LOOP.L
            if on_rack: v = V_P
            elif x < S_RET: v = lv(x)                     # up column + switch: as before (brisk)
            else:
                # brake for a fixed stop exactly; behind a moving drone, allow for its own stopping distance
                fg = glim[d] - d.s
                vl = min((getattr(e, "v", 0.0) for e in ahead if (e.s - d.s) % LEN == min((q.s - d.s) % LEN for q in ahead)), default=0.0) if ahead else 0.0
                fl = free + vl * vl / (2 * ACC)
                v = min(lv(x), getattr(d, "v", lv(x)) + ACC * dt, math.sqrt(2 * ACC * max(min(fg, fl), 0.0)))
            mv = min(v * dt, free)
            d.v = mv / dt
            new[d] = d.s + mv
        for d in loopers:
            x = d.s % LEN
            if frame >= WARM and S_RACK0 + 1 < x < S_RACK1 - 1 and new[d] - d.s < V_P * dt - 1e-6:
                rack_viol += 1
                if rack_viol <= 3 and os.environ.get("DIAG"):
                    g = ahead_gap(d, loopers)
                    print("VIOL f", frame - WARM, "x", round(x - S_RACK0), "mv", round(new[d] - d.s, 2), "gap", round(g), "QP", round(QP), "bay/others", [(o.mode, round(getattr(o, 'p', 0))) for o in others])
        for d, s in new.items():
            hx = (S_HEAD - (d.s % LEN)) % LEN
            if hx > LEN - 1e-6: hx = 0.0
            if s - d.s > hx + 1e-9:
                crossed[0] += 1
            d.s = s
        # A leaves the loop at the switch
        if refill and refill["stage"] == 2 and (refill["A"].s % LEN) >= S_SW - 1e-6 and (refill["A"].s % LEN) < S_RET:
            A = refill["A"]; A.mode = "fwd"; A.p = (A.s % LEN) - S_SW; refill["stage"] = 3
        if refill and refill["A"].mode == "fwd":
            A = refill["A"]; A.p = min(FWD.L, A.p + FWD.v(A.p) * dt)
        # B backs out
        if refill and refill["B"].mode == "back":
            B = refill["B"]; step = BACK.v(B.p) * dt
            lim = B.p + step
            if not (sw["state"] == "S" and not sw["next"] and refill["stage"] >= 1):
                if B.p <= B_GATE: lim = min(lim, B_GATE)
            # B may not back into a loop drone's body box
            lpos = [lat(e.s)[:2] for e in drones if e.mode == "loop"]
            def okb(pp):
                q = BACK.at(min(BACK.L, pp))[:2]
                return not any(abs(q[0] - w[0]) < BOX_Y and abs(q[1] - w[1]) < BOX_Z for w in lpos)
            if lim > B.p and not okb(lim):
                lo, hi = B.p, lim
                if okb(lo):
                    for _b in range(10):
                        mid = (lo + hi) / 2
                        if okb(mid): lo = mid
                        else: hi = mid
                lim = lo
            B.p = lim
            if B.p >= BACK.L:
                B.mode = "loop"; B.s = S_RET + (B.p - BACK.L)
                # its print-slot count matches the drone it replaces
                if B not in drones: drones.append(B)
    # record
    if frame >= WARM:
        for d in drones + ([bay] if bay not in drones else []):
            if d.mode == "loop":
                y, z, f = lat(d.s); g = lgrip(d.s)
            elif d.mode == "fwd":
                y, z, f = FWD.at(d.p); g = f
            elif d.mode == "back":
                y, z, f = BACK.at(d.p); g = f
            else:
                y, z, f = BACK.at(0.0); g = f
            d.hist.append((y, z, g))
        # arm angles (linear during a swing)
        st, nx = sw["state"], sw["next"]
        if nx:
            u = max(0.0, min(1.0, (frame + 1 - sw["t_start"]) / FL))
            ba = BACK_ANG[st] + (BACK_ANG[nx] - BACK_ANG[st]) * u
            fa_ = FRONT_ANG[st] + (FRONT_ANG[nx] - FRONT_ANG[st]) * u
        else:
            ba, fa_ = BACK_ANG[st], FRONT_ANG[st]
        arm_hist.append((ba, fa_))
    frame += 1

print("refill stage reached", refill["stage"], "; rack slow-downs", rack_viol)
assert os.environ.get("DIAG") or refill["stage"] == 5, "refill did not finish in the window"
assert os.environ.get("DIAG") or rack_viol == 0, "a printing drone was slowed on the rack"
all_d = drones if bay in drones else drones + [bay]
assert len(all_d) == 18
# queue size
inq = sum(1 for d in all_d if d.mode == "loop" and abs(d.hist[0][0] - O_Q1) < 1 and d.hist[0][1] > ZD + 10)
print("drones on Q1 at start", inq)

# ---------------- loop closure: set of positions at T_RUN vs frame 0
def pos_end(d):
    if d.mode == "loop": y, z, _ = lat(d.s); return (y, z)
    if d.mode == "fwd": y, z, _ = FWD.at(d.p); return (y, z)
    return d.hist[-1][:2]
P0 = [d.hist[0][:2] for d in all_d]
P1 = [pos_end(d) for d in all_d]
worst = 0
for p in P1:
    worst = max(worst, min(math.dist(p, q) for q in P0))
print("loop closure: worst mismatch", round(worst, 1), "mm")

# ---------------- clash check (origin distance, gondola drones)
for f in range(T_RUN):
    P = [d.hist[f] for d in all_d]
    for i in range(18):
        for j in range(i + 1, 18):
            if abs(P[i][0] - P[j][0]) < 2 * DH and abs(P[i][1] - P[j][1]) < 270.0:   # body boxes overlap
                print("CLASH f", f, i, j, [round(v) for v in P[i][:2]], [round(v) for v in P[j][:2]]); sys.exit(1)

# ---------------- occurrences: bay occurrence 18 = B, loop drones 1..17 = the rest
occ = [d for d in all_d if d is not bay][:17] + [bay]
for d in occ:
    while len(d.hist) < T_RUN: d.hist.append(d.hist[-1])
    d.hist = d.hist[:T_RUN]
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

# ---------------- keys
keys = []
def unwrap(seq):
    out, prev = [], None
    for g in seq:
        g = math.degrees(g)
        if prev is not None:
            while g - prev > 180: g -= 360
            while g - prev < -180: g += 360
        out.append(g); prev = g
    return out
SPIN_PER_F = 360 * 6 / 120
HEAD_P = TAU / 1.6
for k, d in enumerate(occ, start=1):
    H_ = d.hist + [d.hist[-1]] * T_HOLD
    ys = [[f, round(H_[f][0] - DR[k - 1][1], 2)] for f in range(T)]
    zs = [[f, round(H_[f][1] - DR[k - 1][2], 2)] for f in range(T)]
    keys.append({"joint": f"Travel {k}", "index": 0, "points": ys})
    keys.append({"joint": f"Travel {k}", "index": 1, "points": zs})
    gr = unwrap([h[2] for h in H_])
    for s in "LR":
        keys.append({"joint": jn(k, f"Grip Turn {s}"), "points": [[f, round(gr[f], 2)] for f in range(T)]})
    keys.append({"joint": jn(k, "Drum Spin"), "points": [[0, 0.0], [T_RUN - 1, round(SPIN_PER_F * (T_RUN - 1), 2)], [T - 1, round(SPIN_PER_F * (T_RUN - 1), 2)]]})
    hx = [[f, round(260 * math.sin(2 * math.pi * (min(f, T_RUN) / HEAD_P + k / 7)), 2)] for f in range(T)]
    keys.append({"joint": jn(k, "Build Head X"), "points": hx})
    keys.append({"joint": jn(k, "Support Head X"), "points": [[f, -v] for f, v in hx]})
# switch arms
keys.append({"joint": "Move Switch Back Arm", "index": 2, "points": [[f, round(arm_hist[f][0] if f < T_RUN else 0.0, 2)] for f in range(T)]})
keys.append({"joint": "Move Switch Front Arm", "index": 2, "points": [[f, round(arm_hist[f][1] if f < T_RUN else 0.0, 2)] for f in range(T)]})
# shelf swap hold (frames relative to T_RUN)
ST_YM = O_Q3 + DH - 12 * IN; SH_YM = (O_UP + O_Q1) / 2
SHIFT_Y = ST_YM - SH_YM; LIFT = 15.0
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def seg(f, a, b): return ease((f - a) / (b - a))
shelf_y, shelf_z, stack_z, part_z = [], [], [], []
for f in range(T):
    h = f - T_RUN
    if h < 0:
        shelf_y.append([f, 0.0]); shelf_z.append([f, 0.0]); stack_z.append([f, 0.0]); part_z.append([f, 0.0]); continue
    y = SHIFT_Y * (seg(h, 6, 30) - seg(h, 54, 76))
    z = LIFT * (seg(h, 32, 40) - seg(h, 44, 52))
    shelf_y.append([f, round(y, 2)]); shelf_z.append([f, round(z, 2)]); stack_z.append([f, round(z, 2)])
    part_z.append([f, -3000.0 if 3 <= h < T_HOLD - 1 else 0.0])
keys.append({"joint": "Move Print Shelf", "index": 0, "points": shelf_y})
keys.append({"joint": "Move Print Shelf", "index": 1, "points": shelf_z})
keys.append({"joint": "Move Dolly", "index": 0, "points": shelf_y})
keys.append({"joint": "Move Stack", "index": 1, "points": stack_z})
keys.append({"joint": "Move Part", "index": 1, "points": part_z})
for t in keys:
    p = t["points"]
    t["points"] = [p[0]] + [p[q] for q in range(1, len(p) - 1)
                            if abs(p[q][1] - (p[q - 1][1] + p[q + 1][1]) / 2) > 0.005] + [p[-1]]
json.dump({"commands": [{"command": "motion.study", "params": {"name": "V7 Train", "steps": T - 1, "keys": keys}}]},
          open(f"{OUT}/train_study.json", "w"))
json.dump({"T": T, "T_RUN": T_RUN, "TAU": TAU, "V_P": V_P, "V_F": V_F, "V_B": V_B}, open(f"{OUT}/train_meta.json", "w"))
print("ok keys", len(keys), "frames", T)
if "--dbg" in sys.argv:
    A = refill["A"]; print("A p", round(A.p), "of", round(FWD.L), "end", [round(v) for v in A.hist[-1][:2]])
    for d in all_d:
        p = pos_end(d); m = min(math.dist(p, q) for q in P0)
        if m > 5: print("mismatch", [round(v) for v in p], round(m, 1), d.mode)
    ch = [f for f in range(1, T_RUN) if arm_hist[f] != arm_hist[f - 1]]
    print("arm moves at frames", ch[0], "...", ch[-1])

# ---------------- smoothness report: stops per drone in the recorded window (excluding the parked bay drone)
stops = 0; jerks = 0
for d in all_d:
    sp = [math.dist(d.hist[f][:2], d.hist[f + 1][:2]) for f in range(T_RUN - 1)]
    for f in range(1, len(sp)):
        if sp[f - 1] > 0.5 and sp[f] <= 0.05: stops += 1
        if abs(sp[f] - sp[f - 1]) > 3.0: jerks += 1
print("stop events in window", stops, "; sudden speed changes", jerks, "; slots missed", allowed - crossed[0])
