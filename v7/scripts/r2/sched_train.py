"""EMT v7 drone train, CENTRAL TIMETABLE (no drone reacts to another; nothing is simulated frame by frame).

The scheduling computer works out every drone's whole motion in advance, with formulas:
  1. speed map v(s) of the loop: VMAX, ACC, corner speeds (VARC 20, VARC_P 36 on the print corners and the jog).
  2. need(p): the path distance a drone at p must keep to the one ahead so their real boxes stay MARGIN apart
     (one table per print height, computed once, vectorised).
  3. every leg is the fastest profile between two rests (or rest -> print start at print speed -> print -> rest),
     integrated once from the speed map.
  4. departure of a leg = the earliest time it stays behind every drone ahead:
        tau = max_u [ T_ahead( x(u) + need(x(u)) ) - u ]        (one sweep: positions only ever increase)
     print slots: slot_k = max(slot_{k-1} + 15, tau_k + runtime_k).
  5. turntables: a drone parks on one only after the drone ahead is clear; a drone behind keeps clr back from
     a turned turntable (same formula, the parked drone counts as standing at the turntable).
Adding a drone = one more row of the same formulas. A last pass checks every pair of drones (the proof).

Run: python sched_train.py <out dir> [N=8]   -> the same emt_*.json files as gen_tower7_train.py
"""
import math, sys, time
import numpy as np

t_run = time.time()
WRITE = "--write" in sys.argv
ARGS = [a for a in sys.argv if a != "--write"]
_saved, sys.argv = sys.argv, ARGS[:3]          # the sim module reads out dir and N only
import gen_tower7_train as G
sys.argv = _saved
from gen_tower7_train import (boxes, gap, scene, ease, MARGIN, VMAX, ACC, PRINT_FR, PASS, TRAIN_FR, V_PRINT,
                              SW1, SW2, SWIV, BR, N, main_path, pass0, arcs, S_HOLD, obj_hits)
from _emt_path_tr import PZ_A, PZ_B

STEP, DMAX, BUF, SUB = 2.0, 1100.0, 1.0, 4
DEBUG = False
HOP = 120.0        # shortest queue move (mm)
TOL = 1e-6         # strict: the 10 mm margin is never touched
CORNER = float(ARGS[3]) if len(ARGS) > 3 else 36.0
                                    # every r150 corner at the print-corner speed (r140 already runs at 36): a
                                    # train 15 frames apart has 15 x 36 = 540 mm in a corner, the worst corner needs 534
# service / refill drones: pick_dests() (by queue place)
                                    # them, and the S drone passes the R turntable before the R drone parks on it


class Track:
    """main loop at one print height: speed map + need table"""

    def __init__(self, pz):
        self.pz, self.P = pz, main_path(pz)
        self.L, self.s0 = self.P.L, pass0(self.P)
        self.arcs = [(a0, a1, max(va, CORNER)) for a0, a1, va in arcs(self.P)]
        n0, K = int(math.ceil(self.L / STEP)), int(DMAX / STEP)
        B = np.array([[c for b in boxes(*self.P.at((i * STEP) % self.L)) for c in b] for i in range(n0 + K + 1)])
        B = B.reshape(-1, 3, 4)
        F = B[:n0]
        last = np.zeros(n0, dtype=int)
        for k in range(1, K + 1):
            A = B[k:k + n0]
            g = np.max(np.stack([F[..., 0] - A[..., 1], A[..., 0] - F[..., 1],
                                 F[..., 2] - A[..., 3], A[..., 2] - F[..., 3]]), axis=0).min(axis=1)
            last[g < MARGIN] = k
        assert last.max() < K, "need table too short"
        self.need = (last + 1) * STEP + BUF

    def need_at(self, x):
        x = np.asarray(x)
        return self.need[np.rint((x % self.L) / STEP).astype(int) % len(self.need)]

    def vmap(self, x):
        r, v = x % self.L, VMAX
        for a0, a1, va in self.arcs:
            if a0 - 1e-6 <= r < a1: return va
            v = min(v, math.sqrt(va * va + 2 * ACC * ((a0 - r) % self.L)))
        return v

    def drive(self, x0, v0, x1, v1, cap=VMAX, cap_to=-1e9):
        """fastest per-frame positions from (x0, v0) to x1, arriving at speed v1 (exactly on x1);
        no faster than cap before cap_to"""
        xs, x, v = [x0], x0, v0
        while x1 - x > 0.05:
            md = x1 - x
            v = min(v + ACC, VMAX if x >= cap_to else cap, self.vmap(x), math.sqrt(v1 * v1 + 2 * ACC * md), md)
            x += v
            xs.append(x)
        xs[-1] = x1
        return xs


def drive_straight(Lb):
    xs, x, v = [0.0], 0.0, 0.0
    while Lb - x > 0.05:
        md = Lb - x
        v = min(v + ACC, VMAX, math.sqrt(2 * ACC * md), md)
        x += v
        xs.append(x)
    xs[-1] = Lb
    return xs


def pick_dests(Q):
    """service / refill drone of phase A: the last drone in the queue whose place is at or past its turntable
    (it stops on the turntable, then moves on up to its place) and whose leader's place is clear of the turned
    turntable (so the turn never waits for a queue that cannot move)"""
    out = {}
    for bk in ("R", "S"):              # refill (first on the way back) takes the later drone
        tt = BR[bk]["tt"]
        ks = [k for k in range(1, N) if Q[k] >= tt - 1e-6 and Q[k - 1] >= tt + 331.0 and k not in out]
        out[max(ks)] = bk
    return out


def queue_slots(tr):
    """drones parked nose to tail behind the hold mark (static gap MARGIN + 8)"""
    Q = [S_HOLD]
    for _ in range(1, N):
        b0 = boxes(*tr.P.at(Q[-1]))
        s = Q[-1] - 200.0
        while gap(boxes(*tr.P.at(s)), b0) < MARGIN + 8: s -= 0.5
        Q.append(s)
    return Q


class Drone:
    def __init__(self, k, x0):
        self.k = k
        self.rec = []          # per frame: (track, rt, s, ps, still, stop_t)
        self.V = []            # per frame: virtual position on the main loop (a drone on a spur stands at its turntable)
        self.x0 = x0
        self.band = None       # (tt, clr) of its spur trip in the current phase
        self.ev, self.pl, self.p0 = [], [], 0

    def fill_to(self, f, tr):
        """stand still until frame f"""
        last = self.rec[-1] if self.rec else (tr, "M", self.x0, None, False, None)
        while len(self.rec) < f:
            self.rec.append((last[0], last[1], last[2], None, False, None))
            self.V.append(self.V[-1] if self.V else self.x0)

    def T_of(self, y):
        """first (fractional) frame the drone's virtual position reaches y; never (inf) beyond where its plan ends"""
        V = self.Varr
        beyond = y > V[-1] + 1e-9
        y = np.minimum(y, V[-1])
        i = np.searchsorted(V, y, side="left")
        i = np.clip(i, 1, len(V) - 1)
        a, b = V[i - 1], V[i]
        t = (i - 1) + np.where(b > a, (y - a) / np.maximum(b - a, 1e-12), 1.0)
        t = np.where(y <= V[0], 0.0, t)
        return np.where(beyond, np.inf, t)


def tau(X, tr, leaders):
    """earliest departure frame so that the leg X (per-frame positions) stays behind its leader.
    leaders = [(drone, offset)]: the drone ahead on the loop (offset L when it is a lap ahead in this phase's count)"""
    if not leaders: return -10 ** 9
    u = np.arange(0, len(X) - 1 + 1e-9, 1.0 / SUB)
    xs = np.interp(u, np.arange(len(X)), X)
    y0 = xs + tr.need_at(xs)
    best = -10 ** 9
    for o, off in leaders:
        y = y0
        if o.band is not None:
            tt, clr = o.band
            tt += off
            y = np.where((xs > tt - clr) & (xs <= tt), np.maximum(y0, tt + 0.01), y0)
        best = max(best, float(np.max(o.T_of(y - off) - u)))
    return best


def put(o, tr, X, dep, ps_from=None, slot=None):
    """the drone stands until frame dep, then runs X (X[0] at frame dep)"""
    o.fill_to(dep, tr)
    del o.rec[dep:], o.V[dep:]
    for n, x in enumerate(X):
        ps = slot if ps_from is not None and ps_from <= n < ps_from + PRINT_FR else None
        o.rec.append((tr, "M", x, ps, ps is not None, None))
        o.V.append(x)


def spur_trip(o, tr, bk, start):
    """turntable out, along the spur, dwell, back, turntable in (the drone is at its turntable at frame start)"""
    b, L, k = BR[bk], tr.L, o.k
    tt = b["tt"] + L
    o.fill_to(start + 1, tr)
    del o.rec[start + 1:], o.V[start + 1:]
    nm = "refill" if bk == "R" else "service"
    o.ev.append((f"{nm} turntable out d{k + 1}", start))
    for n in range(1, SWIV + 1):
        o.rec.append((tr, "T" + bk, ease(n / SWIV), None, False, None)); o.V.append(tt)
    out = drive_straight(b["P"].L)
    for s in out[1:]:
        o.rec.append((tr, bk, s, None, False, None)); o.V.append(tt)
    stop = len(o.rec) - 1
    o.rec[stop] = (tr, bk, b["P"].L, None, True, stop)
    o.ev.append((f"{nm} stop d{k + 1}", stop))
    for n in range(b["dwell"]):
        o.rec.append((tr, bk, b["P"].L, None, n < b["dwell"] - 1, stop)); o.V.append(tt)
    for s in out[::-1][1:]:
        o.rec.append((tr, bk, s, None, False, None)); o.V.append(tt)
    for n in range(1, SWIV + 1):
        o.rec.append((tr, "T" + bk, 1 - ease(n / SWIV), None, False, None)); o.V.append(tt)
    o.rec[-1] = (tr, "M", tt, None, False, None)
    o.ev.append((f"{nm} back on main d{k + 1}", len(o.rec) - 1))


def max_target(f, lo, hi, ok):
    """largest t in [lo, hi] with ok(f(t)) (f monotone in t), or None"""
    if ok(f(hi)): return hi
    if not ok(f(lo)): return None
    for _ in range(22):
        mid = (lo + hi) / 2
        if ok(f(mid)): lo = mid
        else: hi = mid
        if hi - lo < 0.25: break
    return lo


def follow(tr, x0, v0, f0, goal, leaders):
    """the fastest motion from (x0, v0) at frame f0 to a stop at goal that can always stop behind the drone ahead
    (its known timetable; where that ends it stands). Per frame: v = min(v + ACC, speed map, stop at goal,
    stop behind the leader). Ends early (standing) when the leader's timetable gives no more room."""
    A = ACC
    xs, x, v, f = [x0], x0, v0, f0
    while goal - x > 0.05:
        R = np.inf
        for o, off in leaders:
            i = min(f + 1, len(o.Varr) - 1)
            vl = o.Varr[i] + off
            reach = v + A + (v + A) ** 2 / (2 * A) + 5.0                  # as far as it can get before stopping
            nd = float(np.max(tr.need_at(np.linspace(x, min(x + reach, goal), 24))))   # never past its goal
            b = vl - nd - 2.0
            if o.band is not None and vl <= o.band[0] + off:
                b = min(b, o.band[0] + off - o.band[1] - 1.0)
            R = min(R, b - x)
            past_end = f + 1 >= len(o.V)
        vb = -A + math.sqrt(A * A + 2 * A * R) if R > 0 else 0.0
        if v < 0.5 and R < HOP and goal - x > HOP: vb = 0.0          # standing: wait for a proper move
        v = min(v + A, VMAX, tr.vmap(x), math.sqrt(2 * A * (goal - x)), goal - x, vb)
        if v < 1e-6:
            v = 0.0
            if leaders and past_end: break                            # leader planned no further: stand here
        x += v
        xs.append(x)
        f += 1
    if goal - x <= 0.05: xs[-1] = goal
    return xs


def plan_drone(o, tr, Q, t_ready, bk, leaders, prev_slot, label):
    """one drone's whole phase, given its leader's current timetable. Rolling queue (FIFO, nobody passes anybody):
    after printing it follows the drone ahead up the queue as far as its own place; a service / refill drone stops
    on its turntable (any drone may stand on a turntable that is not turned) and turns it only when the drone ahead
    is clear of it; the band keeps the drone behind back while it is turned."""
    L, k = tr.L, o.k
    del o.rec[o.p0:], o.V[o.p0:]
    o.ev, o.pl = [], []
    o.band = (BR[bk]["tt"] + L, BR[bk]["clr"]) if bk else None
    legP = [tr.s0 + V_PRINT * n for n in range(1, PRINT_FR + 1)]
    home = Q[k] + L
    goal = BR[bk]["tt"] + L if bk else home
    want_slot = prev_slot + TRAIN_FR
    # creep: while waiting its turn the drone closes up behind the drone ahead, as far as the hold mark
    f0 = len(o.rec) - 1
    x0 = o.V[-1]
    C = follow(tr, x0, 0.0, f0, S_HOLD, leaders) if x0 < S_HOLD - 0.05 else [x0]
    # leave for the print rail from wherever it is (standing or rolling): the first frame that keeps the rhythm
    # and keeps the drone behind the one ahead
    def state(j):
        if j < len(C):
            return C[j], (C[j] - C[j - 1]) if j > 0 else 0.0
        return C[-1], 0.0
    f = max(f0, t_ready, want_slot - 400)
    while True:
        j = f - f0
        x, v = state(j)
        legA = tr.drive(x, v, tr.s0, V_PRINT)
        runA = len(legA) - 1
        if f + runA >= want_slot and f >= t_ready:
            X = legA + legP
            if tau(X, tr, leaders) <= f + TOL:
                break
        f += 1
        if f > f0 + 6000: raise RuntimeError(f"d{k + 1}: cannot leave for the print rail")
    dep, slot = f, f + runA
    why = "train" if slot == want_slot else "spacing"
    nm = next((i for i, xx in enumerate(C[:j + 1]) if xx > x0 + 1e-9), None)
    if nm is not None: o.ev.append((f"{label}: d{k + 1} closes up the queue", f0 + nm - 1))
    o.ev.append((f"{label}: d{k + 1} leaves for the print rail, prints at {slot} ({why})", dep))
    o.pl.append((k, slot, label))
    for xx in C[1:j + 1]:
        o.rec.append((tr, "M", xx, None, False, None)); o.V.append(xx)
    put(o, tr, X, dep, runA, slot)
    R = follow(tr, X[-1], V_PRINT, len(o.rec) - 1, goal, leaders)
    for x in R[1:]:
        o.rec.append((tr, "M", x, None, False, None)); o.V.append(x)
    o.ret = R[-1]
    stage = "tt" if bk else "home"
    for _ in range(400):
        o.Varr = np.array(o.V + [o.V[-1]] * 4000)
        r, e = o.V[-1], len(o.rec) - 1
        if stage == "tt" and r >= goal - 1e-6:
            clear = BR[bk]["tt"] + L + 331.0                         # drone ahead clear of the turned turntable
            ts = max(float(q.T_of(np.array([clear - off]))[0]) for q, off in leaders) if leaders else 0
            if ts == np.inf: break
            spur_trip(o, tr, bk, max(e, math.ceil(ts - TOL)))
            stage, goal = "home", home
            continue
        if r >= goal - 0.05: break
        C = follow(tr, r, 0.0, e, goal, leaders)
        if len(C) < 2 or C[-1] <= r + 1e-6: break                    # the drone ahead has not moved yet
        n0 = next(i for i, x in enumerate(C) if x > r + 1e-9) - 1   # leave out the standing start
        o.ev.append((f"{label}: d{k + 1} moves up the queue", e + n0))
        for x in C[1:]:
            o.rec.append((tr, "M", x, None, False, None)); o.V.append(x)
    o.Varr = np.array(o.V + [o.V[-1]] * 4000)
    return slot


def plan_phase(tr, D, Q, t_ready, dests, label, ev, PL):
    """timetable of one phase, worked out until it no longer changes: every drone is planned behind its leader's
    current timetable (the first drone's leader is the last one, a lap ahead). Returns the frame of the last print."""
    L = tr.L
    for o in D:
        o.p0 = len(o.rec)
        o.Varr = np.array(o.V + [o.V[-1]] * 4000)
    runs = [len(tr.drive(Q[k], 0.0, tr.s0, V_PRINT)) - 1 for k in range(N)]
    first = max(t_ready[k] + runs[k] - TRAIN_FR * k for k in range(N)) - TRAIN_FR
    for rnd in range(12):
        old = [list(o.V) for o in D]
        prev = first
        for o in D:
            k = o.k
            leaders = [(D[k - 1], 0.0)] if k > 0 else ([(D[N - 1], L)] if rnd > 0 else [])
            prev = plan_drone(o, tr, Q, t_ready[k], dests.get(k), leaders, prev, label)
        moved = sum(a != o.V for a, o in zip(old, D))
        if DEBUG: print("   slots", [p[1] for o in D for p in o.pl], "  rest", [round(o.ret - L) for o in D])
        print(f"  phase {label} round {rnd + 1}: {moved} drones changed")
        if rnd > 0 and moved == 0: break
    else:
        print("  WARNING: timetable did not settle")
    for o in D:
        ev.extend(o.ev); PL.extend(o.pl)
        r = o.V[-1]
        if abs(r - (Q[o.k] + L)) > 0.5: print(f"  WARNING d{o.k + 1} ends at {r:.0f}, not in its queue place")
    return prev


def build():
    TA, TB = Track(PZ_A), Track(PZ_B)
    t_tab = time.time() - t_run
    Q = queue_slots(TA)
    D = [Drone(k, Q[k]) for k in range(N)]
    for o in D: o.fill_to(1, TA)
    ev, PL, marks = [], [], {"A": 0}
    # ---- phase A ----
    dests = pick_dests(Q)
    print("service / refill drones:", {f"d{k + 1}": b for k, b in dests.items()})
    last_A = plan_phase(TA, D, Q, [0] * N, dests, "A", ev, PL)
    marks["holdA"] = last_A
    # swap 1 may start once every drone is back on the part of the loop the print height does not touch
    ts1 = max(next(f for f, x in enumerate(o.V) if x >= TA.L + 1.0) for o in D)
    marks["swap1"] = ts1
    tb = ts1 + SW1
    marks["B"] = tb
    # re-base every drone to phase B (same slots: the queue is above the print height)
    end_A = [len(o.rec) - 1 for o in D]
    for o in D:
        o.fill_to(max(tb, len(o.rec)), TA)
        o.V = [v - TA.L for v in o.V]                 # keeps every timeline increasing
        o.band = None
    last_B = plan_phase(TB, D, Q, [max(tb, e) for e in end_A], {}, "B", ev, PL)
    marks["holdB"] = last_B
    ts2 = max(next(f for f, x in enumerate(o.V) if x >= TB.L + 1.0 and f > tb) for o in D)
    marks["swap2"] = ts2
    T = max(ts2 + SW2, max(len(o.rec) - 1 for o in D))
    for o in D: o.fill_to(T + 1, TB)
    t_plan = time.time() - t_run
    return TA, TB, Q, D, ev, PL, marks, T, t_tab, t_plan


def phase_at(f, marks):
    ph = "A"
    for p in ("A", "holdA", "swap1", "B", "holdB", "swap2"):
        if p in marks and f >= marks[p]: ph = p
    return ph


def pos(rec):
    tr, rt, s = rec[0], rec[1], rec[2]
    if rt == "M": return tr.P.at(s % tr.L)
    return G.at(rt, s)


def tt_deg(D, f, bk):
    for o in D:
        rt, s = o.rec[f][1], o.rec[f][2]
        if rt == "T" + bk: return 90.0 * s
        if rt == bk: return 90.0
    return 0.0


def history(D, marks, T):
    H = []
    for f in range(T + 1):
        ph = phase_at(f, marks)
        sc = scene(ph, f - marks[ph])
        d_ = []
        for o in D:
            r = o.rec[f]
            y, z, dy, dz = pos(r)
            s = r[2] % r[0].L if r[1] == "M" else r[2]
            d_.append(dict(y=y, z=z, dy=dy, dz=dz, rt=r[1], s=s, ps=r[3], still=r[4], stop_t=r[5]))
        trk = D[0].rec[f][0]
        H.append(dict(d=d_, sc=sc, ph=ph, L=trk.L, tt={bk: tt_deg(D, f, bk) for bk in BR}))
    return H


def proof(D, H, T):
    """every pair of drones at 1/SUB frame steps, the scene objects, and the turntables"""
    gmin, worst, hits = 1e9, None, 0
    for f in range(T):
        for j in range(SUB):
            u = j / SUB
            P = []
            for o in D:
                a, b = o.rec[f], o.rec[f + 1]
                if a[1] == b[1] and a[0] is b[0]:
                    r = (a[0], a[1], a[2] + (b[2] - a[2]) * u)
                else:
                    r = a
                P.append(pos(r))
            bx = [boxes(*p) for p in P]
            for a in range(N):
                for b in range(a + 1, N):
                    g = gap(bx[a], bx[b])
                    if g < gmin: gmin, worst = g, (f + u, a + 1, b + 1)
        hits += obj_hits([(q["y"], q["z"], q["dy"], q["dz"]) for q in H[f]["d"]], H[f]["sc"])
    tt_bad = 0
    for f in range(T + 1):
        for bk, b in BR.items():
            if H[f]["tt"][bk] <= 0.0: continue
            for o in D:
                r = o.rec[f]
                if r[1] == "M" and b["tt"] - b["clr"] < r[2] % r[0].L < b["tt"] + 330: tt_bad += 1
    return gmin, worst, hits, tt_bad


if __name__ == "__main__":
    TA, TB, Q, D, ev, PL, marks, T, t_tab, t_plan = build()
    print(f"N = {N}: need tables {t_tab:.2f} s, timetable {t_plan - t_tab:.2f} s, T = {T} frames")
    print("queue slots", [round(q) for q in Q])
    print("need on the print stretch", round(float(TA.need_at(TA.s0 + 300))), "max need", round(float(TA.need.max())))
    pa = [f for _, f, p in PL if p == "A"]
    pb = [f for _, f, p in PL if p == "B"]
    print("print starts A", pa, "\nprint starts B", pb, "\nmarks", marks)
    for e in sorted(ev, key=lambda e: e[1]): print("  ", e[1], e[0])
    H = history(D, marks, T)
    t0 = time.time()
    gmin, worst, hits, tt_bad = proof(D, H, T)
    print(f"proof ({time.time() - t0:.1f} s): closest pair gap {gmin:.1f} mm at {worst}, scene hits {hits}, "
          f"turntable band hits {tt_bad}")
    c0 = sorted(round(q["s"], 1) for q in H[0]["d"])
    c1 = sorted(round(q["s"], 1) for q in H[T]["d"])
    print("end state = start state:", max(abs(a - b) for a, b in zip(c0, c1)) < 0.5)
    if gmin < MARGIN - 0.5 or hits or tt_bad:
        sys.exit("PROOF FAILED")
    if WRITE:
        G.write(H, PL, marks, T, ev)
