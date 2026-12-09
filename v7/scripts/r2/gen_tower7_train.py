"""EMT v7 TRAIN: drones print in a train, print starts exactly TRAIN_FR frames apart (277 mm on the stretch).
Flats LI before / LO after the print stretch; the two print corners are taken at VARC_P. Based on gen_tower7_tt.py.

EMT v7 (turntables): 8 self-driving drones on EMT tubes (one tube per side, drive shaft, wheel + 2 idlers per side).
Main loop + two straight dead-end spurs (refill on top, service below), each reached through a turntable on
Down 1: the drone parks on it, the tube section swivels 90 deg, the drone drives out, stops, drives back the same
way, the section swivels back and the drone carries on. Shelf in/out (A -> B -> A) with the moving print track.

Run: python gen_tower7_tt.py <dir> [N=8] [N_ARM=4] [GSTEP=3]
  -> emt_inserts.json, emt_setup.json, emt_studies.json, emt_meta.json
"""
import json, math, sys
import _emt_path_tr as EP
from _emt_path_tr import (R, ZT, Y_FRONT, Y_UP, Y_END, Y_ST, Z_FIX, PZ_A, PZ_B, REF, SVC, Z_RT, Z_ST, Z_MAG,
                       Path, MAIN_V, s_down1, LI, LO, SHIFT)

d = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "."
N = int(sys.argv[2]) if len(sys.argv) > 2 else 8
N_ARM = int(sys.argv[3]) if len(sys.argv) > 3 else 4
GSTEP = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
DRONE = "EMT Drone v7"
TRACK = "Print Track Train v7"
OPER = "Operator v7"
TURN = "Turntable EMT v7"
Y_S = 1500.0
MARGIN = 10.0
VMAX, ACC, VARC = 50.0, 8.0, 20.0
PRINT_FR = 33
PASS = 610.0                           # print stretch; flats LI before and LO after it
TRAIN_FR = 15                          # frames between print starts in a train
VARC_P = 36.0                          # speed in the two r140 print corners (needed for the train, see calc_flats.py)
V_PRINT = PASS / PRINT_FR
DISK = 30.0
SW1, SW2 = 164, 173
DWELL_R = 50
SWIV = 16                              # turntable swivel, frames
CLR = 300.0                            # drones above a turned turntable wait this far back from it
REACH_FR, OP_HOLD = 18, 30
DWELL_S = 2 * REACH_FR + OP_HOLD
SHOULDER_Z, ARM_L, HAND_DY, HAND_DZ = 1450.0, 650.0, 175.0, 140.0
YP_IDLE = 2700.0
LOOK = 1400.0


def main_path(pz):
    V = list(MAIN_V)
    V[6] = ((Y_UP, pz), 140.0)
    V[7] = ((Y_FRONT, pz), 140.0)
    return Path(V, True)


def pass0(P): return P.s_of("seg6")[0] + LI


M = main_path(PZ_A)
L = M.L
PZ = PZ_A
S_PASS0 = pass0(M)
S_HOLD = M.s_of("seg5")[0] + (M.at(M.s_of("seg5")[0])[1] - (Z_FIX + 20.0))
assert abs(S_PASS0 - pass0(main_path(PZ_B))) > 1   # depends on pz
BR = {"R": dict(P=REF, tt=s_down1(Z_RT), z=Z_RT, dwell=DWELL_R, clr=430.0),    # wait on the top run, short of the corner
      "S": dict(P=SVC, tt=s_down1(Z_ST), z=Z_ST, dwell=DWELL_S, clr=CLR)}
CLEAR_S = 280.0     # a drone this far along a spur is clear of Down 1 traffic: the turntable may swing back
TT = {bk: dict(st="idle", own=None, t=0) for bk in BR}


def tt_angle(bk, D, f):
    t = TT[bk]
    for q in D:
        if q["rt"] == "T" + bk: return 90.0 * q["s"]
    if t["st"] == "back": return 90.0 * (1 - ease(min(1.0, (f - t["t"]) / SWIV)))
    if t["st"] == "turn": return 90.0 * ease(min(1.0, (f - t["t"]) / SWIV))
    if t["st"] in ("out_hold", "ready"): return 90.0
    return 0.0


JOG_FAST = 1800.0   # the jog on the way down to the print corner is taken at corner speed too, so a whole
                    # train of 8 can come down at 15 frames apart (0 = jog at VARC)


def arcs(P):
    """(start, end, speed) of every corner; the two next to the print stretch are fast"""
    s6 = P.s_of("seg6")
    out = []
    for i, p in enumerate(P.P):
        if p[0] != "A": continue
        a0, a1 = P.pc[i], P.pc[i + 1]
        fast = abs(a1 - s6[0]) < 1e-6 or abs(a0 - s6[1]) < 1e-6 or 0 < s6[0] - a1 < JOG_FAST
        out.append((a0, a1, VARC_P if fast else VARC))
    assert sum(1 for a in out if a[2] == VARC_P) == 2 + (2 if JOG_FAST else 0)
    return out


ARCS = {"M": arcs(M), "R": [], "S": []}


def set_pz(pz, D):
    global M, L, PZ, S_PASS0, ARCS
    if abs(pz - PZ) < 1e-9: return
    L_old = L
    M = main_path(pz)
    L, PZ = M.L, pz
    S_PASS0 = pass0(M)
    ARCS["M"] = arcs(M)
    for q in D:
        if q["rt"] != "M": raise RuntimeError("drone off the main loop while the print height changes")
        lap, r = divmod(q["s"], L_old)
        if r > S_HOLD + 0.5: raise RuntimeError("drone past the hold mark while the print height changes")
        q["s"] = lap * L + r


def at(rt, s):
    """(y, z, dy, dz); dy, dz = the way the drone's grips face (on a spur always outward, also driving back)"""
    if rt == "M": return M.at(s)
    if rt[0] == "T":                  # on a turntable: s = swivel 0 (Down 1) .. 1 (spur)
        a = math.radians(-90.0 + 90.0 * s)
        return Y_END, BR[rt[1]]["z"], math.cos(a), math.sin(a)
    return BR[rt]["P"].at(s)


def adv(q, ds):
    """(route, s) of drone q after ds more along its way"""
    rt, s = q["rt"], q["s"]
    if rt == "M": return "M", s + ds
    if rt[0] == "T": return rt, s
    return rt, min(max(s + q["dir"] * ds, 0.0), BR[rt]["P"].L)


def boxes(y, z, dy, dz):
    """three X layers: body (-30..1261), shaft hanger (-103..-93), grip (-66..-42)"""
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
    g = 1e9
    for a, b in zip(A, B):
        g = min(g, max(a[0] - b[1], b[0] - a[1], a[2] - b[3], b[2] - a[3]))
    return g


FUT, FUT_STEP, LEAD_LOOK = 600.0, 5.0, 900.0


def sweep(q):
    """boxes swept by drone q over its next FUT mm (union of consecutive samples per layer)"""
    bs = [boxes(*at(*adv(q, FUT_STEP * k))) for k in range(int(FUT / FUT_STEP) + 1)]
    return [tuple((min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3])) for a, b in zip(x, y))
            for x, y in zip(bs, bs[1:])]


def key(rt, s): return (rt, s % L if rt == "M" else s)


def free_ahead(q, others, horizon):
    """others: list of box lists (a drone's current boxes, plus its next FUT mm if it leads q)"""
    b0 = boxes(*at(q["rt"], q["s"]))
    flat = [o for ob in others for o in ob]
    g0 = [gap(b0, o) for o in flat]
    near = [k for k, g in enumerate(g0) if g < MARGIN + horizon + 60]
    flat = [flat[k] for k in near]
    g0 = [g0[k] for k in near]

    def bad(ds):
        rt, s = adv(q, ds)
        b = boxes(*at(rt, s))
        for o, g0k in zip(flat, g0):
            g = gap(b, o)
            if g < MARGIN and g < g0k - 1e-6: return True
        return False
    step_, ds = 4.0, 0.0
    while ds < horizon:
        if bad(ds + step_):
            lo, hi = ds, ds + step_
            for _ in range(10):
                mid = (lo + hi) / 2
                if bad(mid): hi = mid
                else: lo = mid
            return lo
        ds += step_
    return horizon


def leaders(D, i):
    """drones on drone i's own way ahead (within LEAD_LOOK)"""
    q = D[i]
    ahead = [key(*adv(q, ds)) for ds in range(0, int(LEAD_LOOK) + 1, 10)]
    out = set()
    for j, o in enumerate(D):
        if j == i: continue
        kj = key(o["rt"], o["s"])
        if any(a[0] == kj[0] and abs(a[1] - kj[1]) < 6 for a in ahead): out.add(j)
    return out


def mark_dist(s, mark):
    t = s - (s % L) + mark
    return t - s if t >= s - 1e-6 else t + L - s


def arc_limit(q):
    rt, s = q["rt"], q["s"]
    v = VMAX
    if rt == "M":
        r = s % L
        for a0, a1, va in ARCS["M"]:
            if a0 - 1e-6 <= r < a1: return va
            v = min(v, math.sqrt(va ** 2 + 2 * ACC * ((a0 - r) % L)))
    return v


def ease(u): return u * u * (3 - 2 * u)


def lerp(a, b, t, t0, t1):
    if t <= t0: return a
    if t >= t1: return b
    return a + (b - a) * ease((t - t0) / (t1 - t0))


SCENE_A = dict(pz=PZ_A, lift=90.0, a=90.0, latch=0.0, by=Y_S, bb=80.0, c=140.0, keep=0.0)
SCENE_B = dict(pz=PZ_B, lift=130.0, a=1300.0, latch=35.0, by=SHIFT, bb=130.0, c=80.0, keep=1.0)


def scene(phase, t):
    if phase in ("A", "holdA"): return dict(SCENE_A)
    if phase in ("B", "holdB"): return dict(SCENE_B)
    if phase == "swap1":
        if t <= 68: lift = lerp(90, 1305, t, 0, 60)
        elif t < 152: lift = lerp(1305, 75, t, 68, 127)
        else: lift = lerp(75, 130, t, 152, 164)
        a = lift if t <= 68 else max(lift, 1300.0)
        c = lerp(140, 160, t, 0, 12) if t < 132 else lerp(160, 80, t, 132, 152)
        return dict(pz=lerp(PZ_A, PZ_B, t, 0, 30), lift=lift, a=a, latch=lerp(0, 35, t, 60, 68),
                    by=lerp(Y_S, SHIFT, t, 102, 152), bb=max(80.0, lift) if t >= 152 else 80.0, c=c, keep=1.0)
    if phase == "swap2":
        if t <= 12: lift = lerp(130, 75, t, 0, 12)
        elif t <= 113: lift = lerp(75, 1305, t, 45, 105)
        else: lift = lerp(1305, 90, t, 113, 173)
        a = max(lift, 1300.0) if t <= 113 else lift
        c = lerp(80, 160, t, 0, 20) if t < 72 else lerp(160, 140, t, 72, 80)
        return dict(pz=lerp(PZ_B, PZ_A, t, 0, 30), lift=lift, a=a, latch=lerp(35, 0, t, 105, 113),
                    by=lerp(SHIFT, Y_S, t, 20, 70), bb=max(80.0, lift) if t <= 12 else 80.0, c=c,
                    keep=lerp(1, 0, t, 20, 70))
    raise ValueError(phase)


def new_drone(s):
    return dict(rt="M", s=s, v=0.0, dest=None, lap=0.0, stop_t=None, served=False, dir=1, t_sw=None,
                ps=None, pb=0.0, slot=None, tgt=0.0)


_ARR = {}


def arr(k):
    """steady-train arrival profile: how far before the print start a drone is k frames before its slot (it
    comes round the r140 corner at VARC_P and brakes on the lead-in flat to reach the stretch at V_PRINT).
    k <= 0: it is printing, -k * V_PRINT past the start."""
    if k <= 0: return k * V_PRINT
    key_ = (round(S_PASS0, 3), round(L, 3))
    A = _ARR.get(key_)
    if A is None:
        A, s, v = [0.0], S_PASS0, V_PRINT
        for _ in range(800):
            r, lim = s % L, VMAX
            for a0, a1, va in ARCS["M"]:
                if a0 - 1e-6 <= r <= a1 + 1e-6: lim = va; break
                lim = min(lim, math.sqrt(va * va + 2 * ACC * ((r - a1) % L)))
            v = min(v + ACC, lim)
            s -= v
            A.append(S_PASS0 - s)
        _ARR[key_] = A
    return A[k] if k < len(A) else A[-1] + (k - len(A) + 1) * VMAX


def t_fast(s, v, tgt, nmax):
    """frames a drone at (s, v) needs, flat out, to reach the print start tgt at no more than print-speed-plus-
    braking (it arrives at V_PRINT or slower, never overshoots); nmax + 1 if more than nmax"""
    n = 0
    while tgt - s > 0.05:
        if n > nmax: return nmax + 1
        md = tgt - s
        v = min(v + ACC, VMAX, arc_limit(dict(rt="M", s=s)), math.sqrt(V_PRINT ** 2 + 2 * ACC * md), md)
        s += v
        n += 1
    return n


def reach(s, v, f, slot, tgt):
    """can a drone at (s, v) at frame f be at the print start tgt on frame slot? (it can always wait there)"""
    return t_fast(s, v, tgt, slot - f) <= slot - f


def slot_v(q, f, vcap):
    """train slot: go as slowly as possible (furthest from the drone ahead) while still making the slot. The drone
    waits, launches as late as it can and rides the fastest way in from there, so it comes round the corner at
    corner speed, brakes on the lead-in flat and meets the print start at print speed on its frame."""
    s, v, slot, tgt = q["s"], q["v"], q["slot"], q["tgt"]
    vcap = min(vcap, math.sqrt(V_PRINT ** 2 + 2 * ACC * max(0.0, tgt - s)), max(0.0, tgt - s))
    lo = min(max(0.0, v - ACC), vcap)
    if not reach(s + vcap, vcap, f + 1, slot, tgt): return vcap
    if reach(s + lo, lo, f + 1, slot, tgt): return lo
    hi = vcap
    for _ in range(14):
        mid = (lo + hi) / 2
        if reach(s + mid, mid, f + 1, slot, tgt): hi = mid
        else: lo = mid
    return hi


WAIT_BACK = 900.0       # drones without a slot wait this far before the print start
SLOT_LOOK = 3000.0      # drones closer than this to the print start get a slot
SLOT_SPAN = 120         # look this many frames ahead for the earliest slot a drone can make


def assign_slots(D, f, ctx, last_start, events):
    """keep the line of slotted drones: each slot TRAIN_FR after the one ahead (same train) or, if the drone
    cannot make that, at least PRINT_FR after it (the stretch is empty again: a new train)"""
    def cand(j, o):
        return (o["rt"] == "M" and o["ps"] is None and o["dest"] is None
                and not (ctx["hold_on"] and j not in ctx["exempt"]))
    # drones that can no longer make their slot lose it, and so does everyone slotted behind them
    sl = sorted((o["slot"], j) for j, o in enumerate(D) if o["slot"] is not None)
    for k, (t, j) in enumerate(sl):
        o = D[j]
        if f >= t or (cand(j, o) and slot_ok(o["s"], o["v"], o["tgt"], t, f)): continue
        for _, jj in sl[k:]:
            D[jj]["slot"] = None
        events.append((f"slot dropped d{j + 1} (+{len(sl) - k - 1} behind)", f))
        break
    while True:
        sl = [(o["slot"], j) for j, o in enumerate(D) if o["slot"] is not None]
        ref = max([t for t, _ in sl] + [last_start])
        free = [(mark_dist(o["s"], S_PASS0), j) for j, o in enumerate(D) if o["slot"] is None and cand(j, o)]
        if not free: return
        md, j = min(free)
        o = D[j]
        if md > SLOT_LOOK: return
        tgt = o["s"] + md
        if ref + TRAIN_FR > f and slot_ok(o["s"], o["v"], tgt, ref + TRAIN_FR, f):
            t = ref + TRAIN_FR
        else:
            t = new_train(D, f, ref, free, cand)
            if t is None: return
        o["slot"], o["tgt"] = t, tgt


def new_train(D, f, ref, free, cand):
    """slot of the first drone of a new train: the earliest it can make, or later if waiting lets more of the
    drones behind it join the train 15 frames apart (each one that joins saves PRINT_FR - TRAIN_FR frames)"""
    line = sorted(x for x in free if x[0] <= SLOT_LOOK)
    first = []
    for md, j in line[:N]:
        o = D[j]
        e = next((t for t in range(max(f + 1, ref + PRINT_FR), f + 3 * SLOT_SPAN)
                  if slot_ok(o["s"], o["v"], o["s"] + md, t, f)), None)
        if e is None: break
        first.append(e)
    if not first: return None
    best, t_best = 0.0, first[0]
    for m in range(1, len(first) + 1):
        t0 = max(first[0], max(first[k] - TRAIN_FR * k for k in range(m)))
        gain = (first[0] + PRINT_FR * (m - 1)) - (t0 + TRAIN_FR * (m - 1))
        if gain > best + 1e-9: best, t_best = gain, t0
    return t_best


def slot_ok(s, v, tgt, slot, f):
    """can a drone at (s, v) on the main loop make the slot, on its own (no other drone in the way)?"""
    return reach(s, v, f, slot, tgt)


def step(D, f, ctx):
    """one frame of motion for every drone (printers move on the pass, the rest drive with the gap rule)"""
    pos = [at(q["rt"], q["s"]) for q in D]
    bx = [boxes(*p) for p in pos]
    fut = [sweep(q) for q in D]
    for j, q in enumerate(D):            # printers move exactly: others see where they will be, no sweep
        if q["ps"] is not None:
            ns = q["pb"] + min((f + 1 - q["ps"]) * V_PRINT, PASS)
            bx[j] = boxes(*at("M", ns))
            fut[j] = []
    new = [0.0] * len(D)
    order = ([i for i, q in enumerate(D) if q["ps"] is not None] +
             [i for _, i in sorted((q["slot"], i) for i, q in enumerate(D) if q["ps"] is None and q["slot"] is not None)] +
             [i for i, q in enumerate(D) if q["ps"] is None and q["slot"] is None])
    LD = [leaders(D, i) for i in range(len(D))]
    for i in order:
        q = D[i]
        ld = LD[i]
        others = [[bx[j]] + (fut[j] if j in ld else []) for j in range(len(D))       # a drone right behind
                  if j != i and math.dist(pos[i][:2], pos[j][:2]) < LOOK and i not in LD[j]]   # looks after itself
        if q["ps"] is not None:
            p = f + 1 - q["ps"]
            ns = q["pb"] + min(p * V_PRINT, PASS)
            q["v"] = ns - q["s"]
            if p >= PRINT_FR: q["ps"] = None
            new[i] = ns - q["s"]
            continue
        if q["rt"][0] == "T":
            q["v"] = 0.0
            continue
        holds = []
        if q["rt"] == "M":
            r = q["s"] % L
            if q["slot"] is None:                 # no slot yet: wait WAIT_BACK before the print start, so a
                md0 = mark_dist(q["s"], S_PASS0)   # train can launch from there already moving
                holds.append(md0 - WAIT_BACK if md0 >= WAIT_BACK - 0.5 else md0)
            if ctx["hold_on"] and i not in ctx["exempt"]: holds.append(mark_dist(q["s"], S_HOLD))
            if q["dest"]: holds.append(mark_dist(q["s"], BR[q["dest"]]["tt"]))
            for bk, b in BR.items():
                md = mark_dist(q["s"], b["tt"])
                busy = TT[bk]["st"] != "idle" and TT[bk]["own"] != i
                bound = any(o is not q and o["dest"] == bk and o["rt"] == "M" and mark_dist(o["s"], b["tt"]) < md
                            for o in D)                # a drone ahead is on its way into that turntable
                if (busy or bound) and md < 2500:
                    holds.append(md - b["clr"])
        else:
            bk = q["rt"]
            Lb = BR[bk]["P"].L
            if q["dir"] > 0: holds.append(Lb - q["s"])
            elif TT[bk]["st"] == "ready" and TT[bk]["own"] == i: holds.append(q["s"])
            else: holds.append(q["s"] - CLEAR_S)
        vcap = min(q["v"] + ACC, VMAX, arc_limit(q))
        for h in holds:
            vcap = min(vcap, math.sqrt(2 * ACC * max(0.0, h)), max(0.0, h))
        if vcap <= 1e-9:
            q["v"] = 0.0
            continue
        if q["slot"] is not None: vcap = slot_v(q, f, vcap)
        if q["slot"] is not None:          # train: planned moves, coordinated stop -> only next-frame clearance
            fr = free_ahead(q, others, vcap + 4)
            v = max(0.0, min(vcap, fr))
        else:
            fr = free_ahead(q, others, vcap + vcap * vcap / (2 * ACC) + 4)
            v = max(0.0, min(vcap, math.sqrt(2 * ACC * fr), fr))
        q["v"] = v
        new[i] = v
        if q["slot"] is not None:          # slotted: drones behind see where it will be and its way on from there
            nq = dict(q)
            nq["rt"], nq["s"] = adv(q, v)
            bx[i] = boxes(*at(nq["rt"], nq["s"]))
            fut[i] = sweep(nq)
    # apply after everyone decided
    for q, ds in zip(D, new):
        if ds <= 0: continue
        q["rt"], q["s"] = adv(q, ds)


def packed():
    D = [new_drone(S_HOLD)]
    for k in range(1, N):
        s = D[-1]["s"] - 260.0
        while True:
            q = new_drone(s)
            b = boxes(*at("M", s))
            ok = True
            for o in D:
                ob = sweep(o)
                if min(gap(b, x) for x in ob) < MARGIN + 8: ok = False; break
            if ok: break
            s -= 5.0
        D.append(q)
    ctx = dict(hold_on=True, exempt=set())
    for f in range(3000):
        step(D, f, ctx)
        if f > 5 and max(q["v"] for q in D) < 1e-9: return D
    raise RuntimeError("packing did not settle")


def snapshot(D):
    out = []
    for q in D:
        y, z, dy, dz = at(q["rt"], q["s"])
        still = q["ps"] is not None or (q["rt"] in BR and q["stop_t"] is not None and not q["served"])
        out.append(dict(y=y, z=z, dy=dy, dz=dz, rt=q["rt"], s=q["s"], ps=q["ps"], still=still,
                        stop_t=q["stop_t"]))
    return out


def canon(D): return sorted(round(q["s"] % L, 1) for q in D)


def below_clear(D, i, bk):
    """nothing on Down 1 just below the turntable (its swinging tube section and the drone it carries)"""
    t = BR[bk]["tt"]
    return all(not (o["rt"] == "M" and 0 < (o["s"] % L) - t < 330) for j, o in enumerate(D) if j != i)


def tt_clear(D, i, bk):
    """below clear, and every drone coming down to the turntable can still stop CLR short of it"""
    if not below_clear(D, i, bk): return False
    t = BR[bk]["tt"]
    for j, o in enumerate(D):
        if j == i or o["rt"] != "M": continue
        md = mark_dist(o["s"], t)
        if md < 2500 and md - BR[bk]["clr"] < o["v"] ** 2 / (2 * ACC) + o["v"] - 1e-6: return False
    return True


def simulate(fmax=6000):
    D = packed()
    for q in D: q["s"] = q["s"] % L
    state0 = canon(D)
    phase, t0, prints, last_start = "A", 0, 0, -10 ** 9
    starts_train = starts_rest = 0
    ctx = dict(hold_on=False, exempt=set())
    hist, prints_log, marks, events = [], [], {"A": 0}, []
    trips_assigned, trips_done = [], 0
    for f in range(fmax):
        sc = scene(phase, f - t0)
        set_pz(sc["pz"], D)
        hist.append(dict(d=snapshot(D), sc=sc, ph=phase, L=L, tt={bk: tt_angle(bk, D, f) for bk in BR}))
        # ---- phases ----
        if phase in ("holdA", "holdB") and not ctx["exempt"] and \
                all(q["rt"] == "M" and q["s"] % L <= S_HOLD + 0.5 for q in D):
            phase, t0 = ("swap1" if phase == "holdA" else "swap2"), f
            marks[phase] = f
        if phase in ("swap1", "swap2"):
            ln = SW1 if phase == "swap1" else SW2
            if f - t0 >= ln and max(q["v"] for q in D) < 1e-9:
                if phase == "swap2":
                    c = canon(D)
                    err = max(abs(a - b) for a, b in zip(c, state0))
                    print("loop end state error (mm):", round(err, 2), "| train starts", starts_train,
                          "starts from rest", starts_rest)
                    if err > 2.0: raise RuntimeError("state at release differs from frame 0")
                    return hist, prints_log, marks, f, events
                phase, t0, prints, last_start = "B", f, 0, -10 ** 9
                ctx.update(hold_on=False, exempt=set())
                marks["B"] = f
        # ---- turntables and spurs: a turntable is turned only while it carries a drone or swings empty ----
        for bk, t in TT.items():
            if t["st"] == "back" and f - t["t"] >= SWIV: t.update(st="idle", own=None)
            elif t["st"] == "turn" and f - t["t"] >= SWIV: t["st"] = "ready"
            elif t["st"] == "out_hold":
                q = D[t["own"]]
                if q["rt"] == bk and q["s"] >= CLEAR_S - 0.5:
                    t.update(st="back", t=f)
                    events.append((("refill" if bk == "R" else "service") + f" turntable back to main (d{t['own'] + 1} on spur)", f))
        for i, q in enumerate(D):
            rt = q["rt"]
            if rt == "M":
                if not q["dest"]: continue
                bk, b = q["dest"], BR[q["dest"]]
                r = q["s"] % L
                if TT[bk]["st"] == "idle" and abs(r - b["tt"]) < 0.5 and q["v"] < 0.5 and tt_clear(D, i, bk):
                    TT[bk].update(st="carry", own=i, t=f)
                    q.update(rt="T" + bk, lap=q["s"] - r, s=0.0, dir=1, t_sw=f, v=0.0)
                    events.append((("refill" if bk == "R" else "service") + f" turntable out d{i + 1}", f))
            elif rt[0] == "T":
                bk = rt[1]
                u = min(1.0, (f - q["t_sw"]) / SWIV)
                q["s"] = ease(u) if q["dir"] > 0 else 1.0 - ease(u)
                if u >= 1.0:
                    if q["dir"] > 0:
                        q.update(rt=bk, s=0.0, v=0.0)
                        TT[bk]["st"] = "out_hold"
                    else:
                        q.update(rt="M", s=q["lap"] + BR[bk]["tt"], v=0.0, dest=None, stop_t=None, served=False,
                                 dir=1)
                        TT[bk].update(st="idle", own=None)
                        trips_done += 1
                        events.append((("refill" if bk == "R" else "service") + f" back on main d{i + 1}", f))
            else:
                b = BR[rt]
                if q["dir"] > 0:
                    if q["stop_t"] is None and abs(q["s"] - b["P"].L) < 0.5 and q["v"] < 0.5:
                        q["stop_t"] = f
                        events.append((("refill" if rt == "R" else "service") + f" stop d{i + 1}", f))
                    if q["stop_t"] is not None and f - q["stop_t"] >= b["dwell"]:
                        q.update(served=True, dir=-1)
                elif TT[rt]["st"] == "idle" and abs(q["s"] - CLEAR_S) < 0.5 and q["v"] < 0.5 and tt_clear(D, i, rt):
                    TT[rt].update(st="turn", own=i, t=f)
                    events.append((("refill" if rt == "R" else "service") + f" turntable out empty for d{i + 1}", f))
                elif TT[rt]["st"] == "ready" and TT[rt]["own"] == i and q["s"] < 0.5 and q["v"] < 0.5:
                    TT[rt]["st"] = "carry"
                    q.update(rt="T" + rt, s=1.0, t_sw=f, v=0.0)
        # ---- train slots ----
        assign_slots(D, f, ctx, last_start, events)
        # ---- print starts ----
        if phase in ("A", "B", "holdA", "holdB"):
            for i, q in enumerate(D):
                if q["rt"] != "M" or q["ps"] is not None: continue
                if q["slot"] is not None:
                    if f != q["slot"]: continue
                    if abs(q["s"] - q["tgt"]) > 0.5:
                        events.append((f"missed slot d{i + 1} by {q['tgt'] - q['s']:.1f}", f))
                        q["slot"] = None
                        if q["v"] ** 2 / (2 * ACC) > mark_dist(q["s"], S_PASS0) + 0.5:
                            raise RuntimeError(f"d{i + 1} missed its slot and cannot stop at the print start")
                        continue
                    q["s"] = q["tgt"]
                    starts_train += 1
                elif abs(q["s"] % L - S_PASS0) < 0.5 and q["v"] < 0.5 and f >= last_start + PRINT_FR:
                    q["s"] = q["s"] - (q["s"] % L) + S_PASS0
                    starts_rest += 1
                else:
                    continue
                if True:
                    q["ps"] = f
                    q["pb"] = q["s"]
                    q["slot"] = None
                    if f - last_start < PRINT_FR and f - last_start != TRAIN_FR or f - last_start < TRAIN_FR:
                        raise RuntimeError(f"print start {f - last_start} frames after the last one")
                    last_start = f
                    prints_log.append((i, f, "A" if phase in ("A", "holdA") else "B"))
                    if phase in ("A", "B"):
                        prints += 1
                        if phase == "A" and len(trips_assigned) < 2:
                            q["dest"] = "R" if not trips_assigned else "S"
                            trips_assigned.append(i)
                            events.append((("refill" if q["dest"] == "R" else "service") + f" -> d{i + 1}", f))
                        if prints >= N_ARM and (phase == "B" or trips_done == 2):
                            ctx["hold_on"] = True
                            phase = "hold" + phase
                            marks[phase] = f
                            for j, o in enumerate(D):
                                r = o["s"] % L
                                if j == i or not (o["rt"] == "M" and r < S_HOLD and
                                                  o["v"] ** 2 / (2 * ACC) < S_HOLD - r - 0.5):
                                    ctx["exempt"].add(j)
                    break
        # ---- motion ----
        laps = [q["s"] // L for q in D]
        step(D, f, ctx)
        for j, q in enumerate(D):
            if j in ctx["exempt"] and q["rt"] == "M" and q["s"] // L > laps[j]:
                ctx["exempt"].discard(j)
        if phase in ("A",) and prints >= N_ARM and trips_done == 2 and not ctx["hold_on"]:
            pass
    for e in events: print("  ", e)
    print("phase", phase, marks, "trips", trips_assigned, trips_done)
    for i, q in enumerate(D): print(i + 1, q["rt"], round(q["s"] % L if q["rt"] == "M" else q["s"], 1), round(q["v"], 2), q["dest"], q["dir"])
    raise RuntimeError("no loop end")


def obj_hits(P, sc):
    n = 0
    for a in range(N):
        for b in range(a + 1, N):
            if gap(boxes(*P[a]), boxes(*P[b])) < -0.5: n += 1
    objs = [(SHIFT - 300, SHIFT + 300, sc["a"] - 60, sc["a"] + 300), (sc["by"] - 300, sc["by"] + 300, sc["bb"] - 60, sc["bb"]),
            (Y_S - 300, Y_S + 300, 0, sc["c"] + 60), (Y_S - 300, Y_S + 300, 0, 720)]
    for y, z, _, _ in P:
        for y0, y1, z0, z1 in objs:
            if y - 125 < y1 and y0 < y + 125 and z - R < z1 - 0.5 and z0 < z + 166: n += 1
        if y - 125 < 1590 and 1210 < y + 125 and z - 102 < 1900 + Z_MAG and 1650 + Z_MAG < z + 166: n += 1
    return n


def pose_for(y, z):
    hy, hz = y + HAND_DY, z + HAND_DZ
    th = math.acos(max(-1.0, min(1.0, (SHOULDER_Z - hz) / ARM_L)))
    return hy + ARM_L * math.sin(th), math.degrees(th)


def operator(H):
    out = []
    for h in H:
        p = (YP_IDLE, 0.0)
        for q in h["d"]:
            if q["rt"] == "S" and q["stop_t"] is not None:
                t = len(out) - q["stop_t"]
                if 0 <= t <= DWELL_S:
                    g = pose_for(q["y"], q["z"])
                    if t < REACH_FR: u = ease(t / REACH_FR)
                    elif t <= REACH_FR + OP_HOLD: u = 1.0
                    else: u = 1 - ease((t - REACH_FR - OP_HOLD) / REACH_FR)
                    p = (YP_IDLE + (g[0] - YP_IDLE) * u, g[1] * u)
        out.append(p)
    return out


def write(H, PL, marks, T, EV):
    print("marks:", marks, "T =", T)
    for e in EV: print("  ", e)
    pa = [p for p in PL if p[2] == "A"]
    pb = [p for p in PL if p[2] == "B"]
    print("prints A:", len(pa), "B:", len(pb))
    clash = 0
    for f in range(T):
        P = [(q["y"], q["z"], q["dy"], q["dz"]) for q in H[f]["d"]]
        c = obj_hits(P, H[f]["sc"])
        if c and clash < 5: print("clash at", f, H[f]["ph"], c)
        clash += c
    print("clashes:", clash)
    if clash: sys.exit(1)
    disk = []
    for f in range(T):
        ph = H[f]["ph"]
        if ph in ("B", "holdB"):
            disk.append(DISK * sum(min(1.0, max(0.0, (f - ps) / PRINT_FR)) for _, ps, _ in pb) / max(1, len(pb)))
        elif ph == "swap2":
            disk.append(DISK * H[f]["sc"]["keep"])
        else:
            disk.append(0.0)
    OP = operator(H[:T])
    G = round(T / GSTEP)
    FR = [round(g * T / G) for g in range(G)]
    print("GIF frames:", G)

    H0 = H[0]
    sc0 = H0["sc"]
    op0 = OP[0]
    ins = []
    for i in range(N):
        q = H0["d"][i]
        p = {"path": f"{d}/{DRONE}.sc", "translate": [0, round(q["y"], 3), round(q["z"], 3)], "structure": True,
             "flexible": True}
        if i: p["reuse"] = True
        ins.append({"command": "component.insert_design", "params": p})
    parts = [("Shelf A v7", [0, SHIFT, sc0["a"] - 130], False),
             ("Shelf B v7", [0, sc0["by"], sc0["bb"] - 130], True),
             ("Shelf Lift v7", [0, SHIFT, sc0["lift"]], False),
             ("Park Latch v7", [0, SHIFT, 0], True),
             ("Storage Stack v7", [0, Y_S, sc0["c"]], False),
             ("Stack Lift v7", [0, Y_S, sc0["c"]], False),
             (TRACK, [0, 0, sc0["pz"]], False),
             (OPER, [0, op0[0], 0], True),
             (TURN, [0, Y_END, Z_RT + 125.0], True),
             (TURN, [0, Y_END, Z_ST + 125.0], True)]
    for name, tr, flex in parts:
        p = {"path": f"{d}/{name}.sc", "translate": [round(x, 3) for x in tr], "structure": True}
        if flex: p["flexible"] = True
        if name == TURN and any(c["params"]["path"].endswith(f"{TURN}.sc") for c in ins): p["reuse"] = True
        ins.append({"command": "component.insert_design", "params": p})
    json.dump({"commands": ins}, open(f"{d}/emt_inserts.json", "w"), indent=1)

    def jn(k, j): return j if k == 1 else f"{DRONE}:{k}: {j}"

    def planar(name, occ, origin):
        fr = {"origin": origin, "z": [1, 0, 0], "x": [0, 1, 0]}
        return {"command": "joint.create", "params": {
            "type": "planar", "name": name, "flip": True, "limits": [[-6000, 6000], [-3000, 3000], [0, 0]],
            "quiet": True, "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": occ, "frame": fr}}}

    setup = [{"command": "occurrence.ground", "params": {"occurrence": f"{DRONE}:{k}", "grounded": False}}
             for k in range(1, N + 1)]
    movers = {"Shelf A v7": ("Shelf A Travel", [500, SHIFT, sc0["a"]]),
              "Shelf B v7": ("Shelf B Travel", [500, sc0["by"], sc0["bb"]]),
              "Shelf Lift v7": ("Shelf Lift Travel", [500, SHIFT, sc0["lift"]]),
              "Storage Stack v7": ("Stack Travel", [500, Y_S, sc0["c"]]),
              "Stack Lift v7": ("Stack Lift Travel", [500, Y_S, sc0["c"]]),
              TRACK: ("Print Track Travel", [500, 0, sc0["pz"]]),
              OPER: ("Operator Travel", [500, op0[0], 0])}
    for name in movers:
        setup.append({"command": "occurrence.ground", "params": {"occurrence": f"{name}:1", "grounded": False}})
    setup.append({"command": "occurrence.ground", "params": {"occurrence": "Park Latch v7:1", "grounded": True}})
    for i in range(N):
        q = H0["d"][i]
        setup.append(planar(f"Travel {i + 1}", f"{DRONE}:{i + 1}", [500, q["y"], q["z"]]))
    for name, (jname, org) in movers.items():
        setup.append(planar(jname, f"{name}:1", org))
    for k, (jname, z) in enumerate((("TT Refill Turn", Z_RT), ("TT Service Turn", Z_ST)), 1):
        setup.append({"command": "occurrence.ground", "params": {"occurrence": f"{TURN}:{k}", "grounded": False}})
        pt = [500, Y_END, z + 125.0]
        setup.append({"command": "joint.create", "params": {
            "type": "revolute", "name": jname, "flip": True, "quiet": True,
            "a": {"occurrence": 0, "point": pt, "z": [1, 0, 0]},
            "b": {"occurrence": f"{TURN}:{k}", "point": pt, "z": [1, 0, 0]}}})
    json.dump({"commands": setup}, open(f"{d}/emt_setup.json", "w"), indent=1)

    # ---- heads + drum: still on the pass and at the refill / service stops, moving everywhere else ----
    key0 = {round(H[0]["d"][j]["s"] % H[0]["L"], 1): j for j in range(N)}
    PERM = []
    for i in range(N):
        r = H[T]["d"][i]["s"] % H[T]["L"]
        PERM.append(min(key0, key=lambda k: abs(k - r)))
    PERM = [key0[k] for k in PERM]
    INV = [PERM.index(j) for j in range(N)]
    RAMP = 6.0
    still = [[f for f in range(T) if H[f]["d"][i]["still"]] for i in range(N)]
    env = []
    for i in range(N):
        ev = sorted(still[i] + [f + T for f in still[PERM[i]]] + [f - T for f in still[INV[i]]])
        e, q = [], 0
        for f in range(T + 1):
            while q + 1 < len(ev) and abs(ev[q + 1] - f) <= abs(ev[q] - f): q += 1
            e.append(min(1.0, abs(ev[q] - f) / RAMP) if ev else 1.0)
        env.append(e)
    P_HEAD = T / max(1, round(T / 24.0))
    W0 = 2.0
    ang = []
    for i in range(N):
        roll, act = [0.0], [0.0]
        for f in range(T):
            r_, a_ = 0.0, 0.0
            if H[f]["d"][i]["ps"] is not None:
                r_ = (H[f + 1]["d"][i]["s"] - H[f]["d"][i]["s"]) / R * 180 / math.pi
            else:
                a_ = env[i][f]
            roll.append(roll[-1] + r_)
            act.append(act[-1] + a_)
        kk = round((W0 * act[-1] + roll[-1]) / 120.0)
        w = (120.0 * kk - roll[-1]) / act[-1]
        ang.append([roll[f] + w * act[f] for f in range(T + 1)])
    # grips turn with the heading (unwrapped)
    grip = []
    for i in range(N):
        a, prev = [], None
        for f in range(T + 1):
            q = H[f]["d"][i]
            g = math.degrees(math.atan2(q["dz"], q["dy"]))
            if prev is not None:
                while g - prev > 180: g -= 360
                while g - prev < -180: g += 360
            a.append(g)
            prev = g
        grip.append(a)
    print("head period", round(P_HEAD, 2), "perm", PERM)

    def vals_at(f):
        h, sc = H[f], H[f]["sc"]
        out = {}
        for i in range(N):
            q = h["d"][i]
            k = i + 1
            out[(f"Travel {k}", 0)] = q["y"] - H0["d"][i]["y"]
            out[(f"Travel {k}", 1)] = q["z"] - H0["d"][i]["z"]
            out[(jn(k, "Drum Spin"), None)] = ang[i][f]
            hx = 260.0 * env[i][f] * math.sin(2 * math.pi * f / P_HEAD)
            out[(jn(k, "Build Head X"), None)] = hx
            out[(jn(k, "Support Head X"), None)] = -hx
            out[(jn(k, "Grip Turn L"), None)] = grip[i][f]
            out[(jn(k, "Grip Turn R"), None)] = grip[i][f]
        out[("Shelf A Travel", 0)] = 0.0
        out[("Shelf A Travel", 1)] = sc["a"] - sc0["a"]
        out[("Shelf B Travel", 0)] = sc["by"] - sc0["by"]
        out[("Shelf B Travel", 1)] = sc["bb"] - sc0["bb"]
        out[("Shelf Lift Travel", 0)] = 0.0
        out[("Shelf Lift Travel", 1)] = sc["lift"] - sc0["lift"]
        out[("Stack Travel", 0)] = 0.0
        out[("Stack Travel", 1)] = sc["c"] - sc0["c"]
        out[("Stack Lift Travel", 0)] = 0.0
        out[("Stack Lift Travel", 1)] = sc["c"] - sc0["c"]
        out[("Print Track Travel", 0)] = 0.0
        out[("Print Track Travel", 1)] = sc["pz"] - sc0["pz"]
        out[("Latch L", None)] = sc["latch"]
        out[("Latch R", None)] = sc["latch"]
        out[("Part B Rise", None)] = disk[f]
        out[("Operator Travel", 0)] = OP[f][0] - op0[0]
        out[("Operator Travel", 1)] = 0.0
        out[("Shoulder", None)] = -OP[f][1]          # + about X swings the hand to +Y; the drone is at -Y
        for bk, jname in (("R", "TT Refill Turn"), ("S", "TT Service Turn")):
            out[(jname, None)] = h["tt"][bk]
        return out

    V = [vals_at(f) for f in FR]
    CH = 128
    chunks = [(a, min(a + CH, G)) for a in range(0, G, CH)]
    if chunks[-1][1] - chunks[-1][0] < 2:
        a, b = chunks.pop()
        pa_, _ = chunks.pop()
        chunks += [(pa_, pa_ + CH - 2), (pa_ + CH - 2, b)]
    studies = []
    for ci, (a, b) in enumerate(chunks):
        keys = []
        for (j, idx) in V[0]:
            pts = [[g - a, round(V[g][(j, idx)], 3)] for g in range(a, b)]
            keep = [pts[0]] + [pts[q] for q in range(1, len(pts) - 1)
                               if abs(pts[q][1] - (pts[q - 1][1] + pts[q + 1][1]) / 2) > 0.005] + [pts[-1]]
            t = {"joint": j, "points": keep}
            if idx is not None: t["index"] = idx
            keys.append(t)
        studies.append({"command": "motion.study", "params": {"name": f"V7 EMT {ci + 1}", "steps": b - a - 1,
                                                              "keys": keys}})
    json.dump({"commands": studies}, open(f"{d}/emt_studies.json", "w"), indent=1)
    json.dump({"T": T, "G": G, "chunks": chunks, "marks": marks, "events": EV,
               "prints_A": len(pa), "prints_B": len(pb)}, open(f"{d}/emt_meta.json", "w"), indent=1)
    print("chunks:", chunks)


if __name__ == "__main__":
    write(*simulate())
