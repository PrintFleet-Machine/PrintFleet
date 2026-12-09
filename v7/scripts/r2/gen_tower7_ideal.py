"""Ideal-mode concept: every drone drives itself (no chains), all corners rounded, no dips, no refill/service trips.
Drones run nose to tail: close (~278 mm) on the straights and the print pass, spread out through the turns
(they speed up there, like a slinky), so the print pass gets a new drone every ~15 frames at the old print speed.
Run: python gen_tower7_ideal.py <dir> [G=300]
"""
import json, math, sys
from _ideal_path import *
from _ideal_slinky import make

d = sys.argv[1].rstrip("/")
G = int(sys.argv[2]) if len(sys.argv) > 2 else 300
DRONE = "Passive Drone v7 C50"
PULLER, CARR, OPER = "Refill Puller v7", "Service Carriage v7", "Operator v7"
Y_ST, Y_SV, Y_S = 1400.0, 1730.0, 1500.0
YP_IDLE = Y_SV + 800.0
V_PRINT = 890.0 / 48
SC = dict(pz=PZ_B, lift=130.0, a=1300.0, latch=35.0, by=0.0, bb=130.0, c=80.0)
DISK = 30.0

N, k, s_of, gfun = make(275.0, 420.0, 60.0)
GAP_PASS = 275.0 * k
rate = N / G                               # drones (spacing units) per render frame


def S(i, f): return s_of(i + rate * f)      # continuous arc length (laps add L)


def P(i, f): return pos(S(i, f))


def hits(f):
    Q = [P(i, f) for i in range(N)]
    n = 0
    for a in range(N):
        for b in range(a + 1, N):
            if overlap(Q[a], Q[b], 0.0): n += 1
    sc = SC
    objs = [(-300, 300, sc["a"] - 60, sc["a"] + 300), (sc["by"] - 300, sc["by"] + 300, sc["bb"] - 60, sc["bb"]),
            (Y_S - 300, Y_S + 300, 0, sc["c"] + 60), (Y_ST - 190, Y_ST + 190, 1640, 1900), (Y_S - 300, Y_S + 300, 0, 720)]
    for p in Q:
        for y0, y1, z0, z1 in objs:
            if p[0] + BOX[0] < y1 and y0 < p[0] + BOX[1] and p[1] - R < z1 - 0.5 and z0 < p[1] + BOX[3]: n += 1
    return n


def min_gap(f):
    Q = [P(i, f) for i in range(N)]
    best = 1e9
    for a in range(N):
        for b in range(a + 1, N):
            lo, hi = 0.0, 300.0
            if overlap(Q[a], Q[b], 0.0): return -1
            if not overlap(Q[a], Q[b], hi): continue
            for _ in range(20):
                m = (lo + hi) / 2
                if overlap(Q[a], Q[b], m): hi = m
                else: lo = m
            best = min(best, lo)
    return best


def on_pass(s): return S_PASS0 <= s % L <= S_PASS1


if __name__ == "__main__":
    clash = sum(hits(f / 4.0) for f in range(G * 4))
    mg = min(min_gap(f / 2.0) for f in range(G * 2))
    print("N", N, "gap on pass", round(GAP_PASS, 1), "L", round(L), "clashes", clash, "min clearance", round(mg, 1))
    if clash: sys.exit(1)
    # print rate at the old print speed (V_PRINT mm per sim frame on the pass)
    fr_per_layer = GAP_PASS / V_PRINT
    print("sim frames per layer", round(fr_per_layer, 1), "(old: 75)  speed-up x", round(75 / fr_per_layer, 2),
          "corner/pass speed ratio", round(420 / 275, 2))
    over = sum(1 for i in range(N) if on_pass(S(i, 0)))
    print("drones over the bed at f=0:", over)

    H0 = [P(i, 0) for i in range(N)]
    ins = []
    for i in range(N):
        y, z = H0[i]
        p = {"path": f"{d}/{DRONE}.sc", "translate": [0, round(y, 3), round(z, 3)], "structure": True, "flexible": True}
        if i: p["reuse"] = True
        ins.append({"command": "component.insert_design", "params": p})
    parts = [("Shelf A v7", [0, 0, SC["a"] - 130], False), ("Shelf B v7", [0, SC["by"], SC["bb"] - 130], True),
             ("Shelf Lift v7", [0, 0, SC["lift"]], False), ("Park Latch v7", [0, 0, 0], True),
             ("Storage Stack v7", [0, Y_S, SC["c"]], False), ("Stack Lift v7", [0, Y_S, SC["c"]], False),
             ("Print Track v7", [0, 0, SC["pz"]], False), (PULLER, [0, Y_ST, ZT], False),
             (CARR, [0, Y_SV, ZT], False), (OPER, [0, YP_IDLE, 0], False)]
    for name, tr, flex in parts:
        p = {"path": f"{d}/{name}.sc", "translate": [round(x, 3) for x in tr], "structure": True}
        if flex: p["flexible"] = True
        ins.append({"command": "component.insert_design", "params": p})
    json.dump({"commands": ins}, open(f"{d}/animI_inserts.json", "w"), indent=1)

    def jn(kk, j): return j if kk == 1 else f"{DRONE}:{kk}: {j}"

    def planar(name, occ, origin):
        fr = {"origin": origin, "z": [1, 0, 0], "x": [0, 1, 0]}
        return {"command": "joint.create", "params": {
            "type": "planar", "name": name, "flip": True, "limits": [[-6000, 6000], [-3000, 3000], [0, 0]],
            "quiet": True, "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": occ, "frame": fr}}}

    setup = [{"command": "occurrence.ground", "params": {"occurrence": f"{DRONE}:{kk}", "grounded": False}}
             for kk in range(1, N + 1)]
    for i in range(N):
        setup.append(planar(f"Travel {i + 1}", f"{DRONE}:{i + 1}", [500, H0[i][0], H0[i][1]]))
    json.dump({"commands": setup}, open(f"{d}/animI_setup.json", "w"), indent=1)

    # heads still on the print pass (ramped), moving everywhere else; drum rolls on the pass, spins elsewhere
    RAMP = 5.0
    env = []
    for i in range(N):
        e = []
        for f in range(G + 1):
            dist = min(abs(f - g) for g in range(f - 40, f + 41) if on_pass(S(i, g))) if any(
                on_pass(S(i, g)) for g in range(f - 40, f + 41)) else 99
            e.append(min(1.0, dist / RAMP))
        env.append(e)
    P_HEAD = G / max(1, round(G / 24.0))
    W0 = 4.0
    ang = []
    for i in range(N):
        roll, act = [0.0], [0.0]
        for f in range(G):
            r_ = a_ = 0.0
            if on_pass(S(i, f)): r_ = (S(i, f + 1) - S(i, f)) / R * 180 / math.pi
            else: a_ = env[i][f]
            roll.append(roll[-1] + r_); act.append(act[-1] + a_)
        kk = round((W0 * act[-1] + roll[-1]) / 120.0)
        w = (120.0 * kk - roll[-1]) / act[-1]
        ang.append([roll[f] + w * act[f] for f in range(G + 1)])

    def vals(f):
        out = {}
        for i in range(N):
            y, z = P(i, f)
            kk = i + 1
            out[(f"Travel {kk}", 0)] = y - H0[i][0]
            out[(f"Travel {kk}", 1)] = z - H0[i][1]
            out[(jn(kk, "Drum Spin"), None)] = ang[i][f]
            hx = 260.0 * env[i][f] * math.sin(2 * math.pi * f / P_HEAD)
            out[(jn(kk, "Build Head X"), None)] = hx
            out[(jn(kk, "Support Head X"), None)] = -hx
        out[("Latch L", None)] = SC["latch"]
        out[("Latch R", None)] = SC["latch"]
        out[("Part B Rise", None)] = DISK * f / G
        return out

    V = [vals(f) for f in range(G)]
    CHK = 128
    chunks = [(a, min(a + CHK, G)) for a in range(0, G, CHK)]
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
        studies.append({"command": "motion.study", "params": {"name": f"V7 I {ci + 1}", "steps": b - a - 1, "keys": keys}})
    json.dump({"commands": studies}, open(f"{d}/animI_studies.json", "w"), indent=1)
    json.dump({"N": N, "G": G, "chunks": chunks, "gap_pass": GAP_PASS, "frames_per_layer": fr_per_layer, "min_clear": mg},
              open(f"{d}/animI_meta.json", "w"), indent=1)
    print("chunks", chunks, "head period", P_HEAD)
