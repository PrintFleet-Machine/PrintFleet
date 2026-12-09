"""External heater arc on a cool drum (the user's layout).

Changes from sim_materials.py:
  - the heater is a bar wrapped around 1/8 or 1/4 of the drum (125 / 250 mm of a 1000 mm drum),
    a few mm off the surface, ending right at the nip. It heats ONLY the printed layer's outer face;
    the part top is not heated, it gets its heat from the hot layer in the nip.
  - the drum is held cool (20-90 C, water-cooled shell) so it can be printed on straight away.
  - after transfer, the new layer + part cool under air knives (h = 150 W/m2K, 35 C air) and we
    measure how long until the top is back to the part's start temperature (the next layer can come).
  - the old layout (short 20-100 mm heater shining into the wedge at both faces) is re-run with the
    same cooling so the two can be compared.

Run: python sim_heater.py <out.json>
"""
import json, sys, math
import numpy as np

SRC = open(__file__.replace("sim_heater.py", "sim_materials.py"), encoding="utf-8").read()
exec(SRC.split("# ---------------- run ----------------")[0].replace(
    'OUT = sys.argv[1] if len(sys.argv) > 1 else "sim_materials.json"', 'OUT = None'))

OUT = sys.argv[1] if len(sys.argv) > 1 else "sim_heater.json"
ARC = np.array([0.125, 0.25])                     # 1/8 and 1/4 of the circumference
TDc = np.arange(20.0, 91.0, 5.0)
Qc = np.array([1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20], float) * 1e4
H_KNIFE, T_KNIFE = 150.0, 35.0
SURF = ["Kapton 50 µm", "PEI sheet 0.2 mm", "Glass sleeve 1 mm"]
QP = np.array([0, 10, 20, 30, 40], float) * 1e4   # part-top preheat flux, 50 mm IR strip at the nip
LP = 0.05
MATS = ["PA12", "ABS", "ASA", "PC", "HIPS", "PLA", "PETG", "TPU 95A", "BVOH", "PVA"]


def cool_time(T, dom, ns, f, B, t_lim=60.0):
    """sheet+part cooling under air knives until the top (sheet outer face) is back to T_part0 + 5"""
    target = T_part0(f) + 5
    t = np.zeros(B); done = np.full(B, np.nan); dt = 0.01
    dh4 = np.zeros(B)
    while t[0] < t_lim:
        T = step(T, dom, dt, ("conv", H_KNIFE, T_KNIFE), ("ins",))
        t += dt
        Ti = face(T, dom, ns - 1); dh4 += dt / t_rep(f, Ti)
        top = T[:ns].max(axis=0)          # hottest point in the new layer
        hit = np.isnan(done) & (top <= target + 15)
        done[hit] = t[hit]
        if not np.isnan(done).any(): break
        if t[0] > 2: dt = 0.05
    return done, dh4


def run(f, s, mode):
    if mode == "arc":
        TD, QQ, HL, QPp = np.meshgrid(TDc, Qc, ARC, QP, indexing="ij")
    else:
        TD, QQ, HL = np.meshgrid(T_DRUM, Q, HEAT_LENS, indexing="ij"); QPp = QQ
    TD, QQ, HL, QPp = TD.ravel(), QQ.ravel(), HL.ravel(), QPp.ravel(); B = TD.size
    dl = drum_layers(s); sh = sheet_layer(f); pt = part_layer(f)
    nd = sum(len(l.w) for l in dl); ns = len(sh.w)
    drum_dom = stack(dl + [sh]); part_dom = stack([pt]); all_dom = stack(dl + [sh, pt]); sp_dom = stack([sh, pt])
    Td = np.empty((nd + ns, B)); Td[:] = TD
    Tp = np.full((len(pt.w), B), T_part0(f))
    Tmax = np.maximum(TD, T_part0(f)); Tcoat = TD.copy()
    t_h = HL / V; n = 80; dt = t_h / n
    for _ in range(n):
        Td = step(Td, drum_dom, dt, ("fix", TD), ("flux", QQ))
        if mode == "wedge":
            Tp = step(Tp, part_dom, dt, ("flux", QQ), ("ins",))
        else:   # part top: IR strip for the last LP of travel, chamber air before that
            on = (_ + 1) * dt > t_h - LP / V
            Tp = np.where(on, step(Tp, part_dom, dt, ("flux", QPp), ("ins",)),
                          step(Tp, part_dom, dt, ("conv", H_AIR, T_CH), ("ins",)))
            Tmax = np.maximum(Tmax, np.where(on, surf(Tp, part_dom, 0, QPp), 0))
        Tmax = np.maximum(Tmax, surf(Td, drum_dom, nd + ns - 1, QQ))
        if nd: Tcoat = np.maximum(Tcoat, face(Td, drum_dom, nd - 1))
    prof = Td[nd:].copy()                                   # sheet profile entering the nip
    T = np.vstack([Td, Tp]); dh4 = np.zeros(B)
    t_n = s["nip"] / V; n = 40; dtn = t_n / n
    Ti_max = np.zeros(B)
    for _ in range(n):
        T = step(T, all_dom, dtn, ("fix", TD), ("ins",))
        Ti = face(T, all_dom, nd + ns - 1); Ti_max = np.maximum(Ti_max, Ti)
        dh4 += dtn / t_rep(f, Ti)
        Tcoat = np.maximum(Tcoat, face(T, all_dom, nd - 1))
    T_peel = face(T, all_dom, nd - 1)
    tc, dh_cool = cool_time(T[nd:], sp_dom, ns, f, B)
    Dh = np.minimum(dh4 + dh_cool, 1e9) ** 0.25
    E = QQ * t_h * 2 if mode == "wedge" else QQ * t_h + QPp * LP / V            # J per m2 of layer put in
    return dict(QP=QPp, TD=TD, Q=QQ, HL=HL, Dh=Dh, T_peel=T_peel, Tmax=Tmax, Tcoat=Tcoat, t_cool=tc, E=E,
                Ti=Ti_max, prof=prof)


res = {"assumptions": dict(v_mm_s=V * 1000, arc_mm=(ARC * 1000).tolist(), part_strip_mm=LP * 1000, part_q_Wcm2=(QP / 1e4).tolist(), drum_C=[float(TDc[0]), float(TDc[-1])],
                           knife_h=H_KNIFE, knife_air_C=T_KNIFE, layer_mm=SHEET * 1000), "pairs": {}}
for fn in MATS:
    f = F[fn]
    for sn in SURF:
        s = S[sn]
        out = {}
        for mode in ("wedge", "arc"):
            r = run(f, s, mode)
            # wetting on a drum at this temperature (printing the next layer straight away)
            wet = wetting(f, s); wet_at = dict(zip(T_DRUM.tolist(), wet.tolist()))
            wet_ok = np.array([wet_at.get(float(x), 0) >= WET_MS for x in r["TD"]])
            ok = (wet_ok & (r["Dh"] >= DH_MIN) & (r["T_peel"] <= release_T(f)) & (r["Tmax"] <= f["Tdeg"])
                  & (r["Tcoat"] <= s["Tmax"]))
            if STICK[sn][fn] == 0: ok[:] = False
            if not ok.any():
                out[mode] = None; continue
            # pick the setting that frees the part fastest, then lowest drum temperature
            tc = np.where(ok, np.nan_to_num(r["t_cool"], nan=99), 1e9)
            k = int(np.lexsort((r["TD"], r["E"], tc))[0])
            out[mode] = dict(cells=int(ok.sum()), drum_C=[float(r["TD"][ok].min()), float(r["TD"][ok].max())],
                             best=dict(drum_C=float(r["TD"][k]), q_Wcm2=float(r["Q"][k] / 1e4), part_q_Wcm2=float(r["QP"][k] / 1e4) if mode == "arc" else None, heater_mm=float(r["HL"][k] * 1000),
                                       Dh=round(float(min(r["Dh"][k], 9.99)), 2), T_peel=round(float(r["T_peel"][k]), 1),
                                       Tmax=round(float(r["Tmax"][k]), 1), T_interface=round(float(r["Ti"][k]), 1),
                                       drum_face_max=round(float(r["Tcoat"][k]), 1),
                                       kJ_m2=round(float(r["E"][k] / 1000), 1),
                                       kW_full_width=round(float(r["Q"][k] * r["HL"][k] / 1000 * 2 if mode == "wedge" else (r["Q"][k] * r["HL"][k] + r["QP"][k] * LP) / 1000), 1),
                                       t_cool_s=None if np.isnan(r["t_cool"][k]) else round(float(r["t_cool"][k]), 1),
                                       profile=[round(float(x), 1) for x in r["prof"][:, k]]))
        res["pairs"][f"{fn}|{sn}"] = out
        a, w = out.get("arc"), out.get("wedge")
        print(f"{fn:8s} {sn:18s} wedge {('%3d cells cool %ss %s kJ/m2' % (w['cells'], w['best']['t_cool_s'], w['best']['kJ_m2'])) if w else '-':34s}"
              f" arc {('%3d cells drum %s cool %ss %s kJ/m2 q %s+%s L %s peel %s' % (a['cells'], a['drum_C'], a['best']['t_cool_s'], a['best']['kJ_m2'], a['best']['q_Wcm2'], a['best']['part_q_Wcm2'], a['best']['heater_mm'], a['best']['T_peel'])) if a else '-'}")
json.dump(res, open(OUT, "w", encoding="utf-8"), indent=1)
