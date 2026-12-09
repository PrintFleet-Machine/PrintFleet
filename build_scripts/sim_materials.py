"""Which filaments and which drum surfaces can work for drum-transfer printing?

The process for one point of a layer:
  1. PRINT    a 0.3 mm bead lands on the drum surface (drum at T_drum). It has to wet the
              surface (stay hot at the contact for a few ms) or it won't hold.
  2. DWELL    the sheet rides the drum for most of a lap and settles to T_drum.
  3. HEAT     just before the nip an IR/laser heater shines into the wedge between drum and part
              (like laser-assisted tape placement): flux q onto the sheet's outer face and onto
              the part top, for 20 mm of travel.
  4. NIP      sheet pressed onto the part for nip_width / v (perfect thermal contact).
  5. PEEL     drum lifts away. The sheet's drum-side face must be solid (cold) so it lets go
              of the drum and keeps its shape; the sheet-part interface must have welded.
  6. COOL     sheet + part cool in chamber air; the weld keeps healing while it is hot.

Physics: 1D transient conduction through the stack (drum shell, coating, sheet, part), finite
volumes, backward Euler, vectorised over a sweep of (T_drum, q). Weld = reptation healing
D_h = (int dt / t_rep(T))^1/4 (WLF above Tg for amorphous; only above Tm for semicrystalline).
Adhesion to the drum while printing comes from an FDM-practice stick table (not physics).

Run: python sim_materials.py <out.json>
"""
import json, math, sys
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else "sim_materials.json"

V = 0.175            # transfer speed, m/s (700 mm of contact in 4 s)
HEAT_LENS = np.array([0.02, 0.05, 0.10])   # heater zone lengths swept, m
T_CH = 50.0          # chamber air
H_AIR = 15.0         # W/m2K, chamber convection
SHEET = 0.3e-3       # layer thickness, m
PART = 4e-3          # modelled depth of the part below
T_REP_NOZ = 0.05     # s, reptation time at nozzle temperature (assumed, same for all)
DH_MIN = 0.7         # weld counts as made: FDM-grade layer bond (strength ~ D_h)
DH_STRONG = 0.9      # near-bulk weld
WET_MS = 10.0        # ms the bead must stay wet on the drum to hold

# ---------------- materials ----------------
# k W/mK, rho kg/m3, cp J/kgK, Tg, Tm (None = amorphous), Tc, nozzle, Tdeg (short exposure),
# L latent J/kg (as printed crystallinity), surface energy (dispersive, polar) mJ/m2, Gc J/m2
F = {
 "PLA":     dict(k=.13, rho=1240, cp=1800, Tg=60,  Tm=None, Tc=None, Tn=210, Tdeg=260, L=0,     g=(35, 8), Gc=2000, kind="build"),
 "PETG":    dict(k=.20, rho=1270, cp=1400, Tg=80,  Tm=None, Tc=None, Tn=240, Tdeg=300, L=0,     g=(38, 6), Gc=6000, kind="build"),
 "ABS":     dict(k=.17, rho=1050, cp=1500, Tg=105, Tm=None, Tc=None, Tn=245, Tdeg=300, L=0,     g=(36, 4), Gc=5000, kind="build"),
 "ASA":     dict(k=.17, rho=1070, cp=1500, Tg=100, Tm=None, Tc=None, Tn=250, Tdeg=300, L=0,     g=(34, 4), Gc=4500, kind="build"),
 "PC":      dict(k=.20, rho=1200, cp=1250, Tg=147, Tm=None, Tc=None, Tn=280, Tdeg=340, L=0,     g=(37, 6), Gc=8000, kind="build"),
 "PA12":    dict(k=.23, rho=1010, cp=1700, Tg=40,  Tm=178,  Tc=150,  Tn=260, Tdeg=320, L=50e3,  g=(34, 8), Gc=7000, kind="build"),
 "PP":      dict(k=.20, rho=900,  cp=1900, Tg=-10, Tm=165,  Tc=115,  Tn=230, Tdeg=290, L=80e3,  g=(30, 0), Gc=5000, kind="build"),
 "TPU 95A": dict(k=.20, rho=1200, cp=1800, Tg=-35, Tm=170,  Tc=100,  Tn=225, Tdeg=260, L=10e3,  g=(35, 8), Gc=20000, kind="build"),
 "PVA":     dict(k=.20, rho=1230, cp=1650, Tg=80,  Tm=None, Tc=None, Tn=200, Tdeg=225, L=0,     g=(30, 20), Gc=3000, kind="support"),
 "BVOH":    dict(k=.20, rho=1150, cp=1700, Tg=65,  Tm=None, Tc=None, Tn=210, Tdeg=245, L=0,     g=(30, 20), Gc=3000, kind="support"),
 "HIPS":    dict(k=.17, rho=1040, cp=1500, Tg=100, Tm=None, Tc=None, Tn=240, Tdeg=300, L=0,     g=(36, 2), Gc=4000, kind="support"),
}
PAIRS = [("PLA", "PVA"), ("PLA", "BVOH"), ("PETG", "PVA"), ("ABS", "HIPS"), ("ASA", "HIPS"),
         ("PA12", "PVA"), ("PA12", "BVOH"), ("TPU 95A", "PVA")]

AL = dict(k=167, rho=2700, cp=900)
STEEL = dict(k=45, rho=7850, cp=470)
# coating: (k, rho, cp, thickness m) or None; shell; nip width m; max service T; surface energy
S = {
 "PTFE coat 25 µm":        dict(coat=(.25, 2200, 1000, 25e-6),  shell=AL,    nip=2e-3,  Tmax=260, g=(18, 0)),
 "Conductive silicone 0.5 mm": dict(coat=(1.5, 2500, 1000, .5e-3), shell=AL, nip=4e-3,  Tmax=200, g=(21, 1)),
 "Silicone 0.5 mm":        dict(coat=(.20, 1150, 1300, .5e-3),  shell=AL,    nip=4e-3,  Tmax=230, g=(21, 1)),
 "Silicone blanket 3 mm":  dict(coat=(.20, 1150, 1300, 3e-3),   shell=AL,    nip=10e-3, Tmax=200, g=(21, 1)),
 "PEI sheet 0.2 mm":       dict(coat=(.22, 1270, 1100, .2e-3),  shell=AL,    nip=2e-3,  Tmax=180, g=(40, 4)),
 "Kapton 50 µm":           dict(coat=(.12, 1420, 1090, 50e-6),  shell=AL,    nip=2e-3,  Tmax=260, g=(41, 5)),
 "Polished steel / chrome": dict(coat=None,                     shell=STEEL, nip=2e-3,  Tmax=500, g=(35, 10)),
 "Glass sleeve 1 mm":      dict(coat=(1.1, 2230, 830, 1e-3),    shell=AL,    nip=2e-3,  Tmax=450, g=(30, 30)),
}
# FDM-practice stick level when the surface is warm: 0 won't hold, 1 weak, 2 good, 3 fuses (tears surface / part)
STICK = {
 "PTFE coat 25 µm":         dict(PLA=0, PETG=0, ABS=0, ASA=0, PC=0, PA12=0, PP=0, **{"TPU 95A": 1}, PVA=0, BVOH=0, HIPS=0),
 "Conductive silicone 0.5 mm": dict(PLA=0, PETG=0, ABS=0, ASA=0, PC=0, PA12=0, PP=0, **{"TPU 95A": 1}, PVA=0, BVOH=0, HIPS=0),
 "Silicone 0.5 mm":         dict(PLA=0, PETG=0, ABS=0, ASA=0, PC=0, PA12=0, PP=0, **{"TPU 95A": 1}, PVA=0, BVOH=0, HIPS=0),
 "Silicone blanket 3 mm":   dict(PLA=0, PETG=0, ABS=0, ASA=0, PC=0, PA12=0, PP=0, **{"TPU 95A": 1}, PVA=0, BVOH=0, HIPS=0),
 "PEI sheet 0.2 mm":        dict(PLA=2, PETG=3, ABS=2, ASA=2, PC=2, PA12=1, PP=0, **{"TPU 95A": 3}, PVA=2, BVOH=2, HIPS=2),
 "Kapton 50 µm":            dict(PLA=2, PETG=2, ABS=2, ASA=2, PC=2, PA12=1, PP=0, **{"TPU 95A": 3}, PVA=1, BVOH=1, HIPS=2),
 "Polished steel / chrome": dict(PLA=1, PETG=1, ABS=1, ASA=1, PC=1, PA12=0, PP=0, **{"TPU 95A": 2}, PVA=1, BVOH=1, HIPS=1),
 "Glass sleeve 1 mm":       dict(PLA=2, PETG=3, ABS=1, ASA=1, PC=3, PA12=1, PP=0, **{"TPU 95A": 3}, PVA=2, BVOH=2, HIPS=1),
}

T_DRUM = np.arange(20.0, 171.0, 5.0)
Q = np.array([5, 8, 10, 12, 15, 18, 20, 25, 30, 35, 40, 50, 60, 80], float) * 1e4   # W/m2

# ---------------- mesh helpers ----------------
def graded(t, h0, r=1.2):
    """cell widths from a fine first cell growing by r until thickness t (first cell at the 'fine' end)"""
    w, s = [], 0.0
    h = h0
    while s + h < t - 1e-12:
        w.append(h); s += h; h *= r
    w.append(t - s)
    if len(w) > 1 and w[-1] < 0.3 * w[-2]:
        w[-2] += w.pop()
    return w

class Layer:
    def __init__(self, widths, k, rho, cp, latent=None):
        self.w = np.array(widths); self.k = k; self.rho = rho; self.cp = cp; self.latent = latent

def stack(layers):
    w = np.concatenate([l.w for l in layers])
    k = np.concatenate([np.full(len(l.w), l.k) for l in layers])
    rc = np.concatenate([np.full(len(l.w), l.rho * l.cp) for l in layers])
    lat = []   # (slice, rho*L, Tm)
    i = 0
    for l in layers:
        if l.latent: lat.append((slice(i, i + len(l.w)), l.rho * l.latent[0], l.latent[1]))
        i += len(l.w)
    return w, k, rc, lat

def cap(w, rc, lat, T):
    """heat capacity per area of each cell (N,B), with an apparent-cp melting peak"""
    C = (w * rc)[:, None] * np.ones_like(T)
    for sl, rL, Tm in lat:
        sig = 6.0
        C[sl] += (w[sl])[:, None] * rL * np.exp(-0.5 * ((T[sl] - Tm) / sig) ** 2) / (sig * math.sqrt(2 * math.pi))
    return C

def tri(a, b, c, d):
    n = b.shape[0]
    cp = np.empty_like(b); dp = np.empty_like(b)
    cp[0] = c[0] / b[0]; dp[0] = d[0] / b[0]
    for i in range(1, n):
        m = b[i] - a[i] * cp[i - 1]
        cp[i] = c[i] / m; dp[i] = (d[i] - a[i] * dp[i - 1]) / m
    x = np.empty_like(b); x[-1] = dp[-1]
    for i in range(n - 2, -1, -1):
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x

def step(T, dom, dt, left, right):
    """one backward-Euler step. left/right: ('fix', T) | ('flux', q[B]) | ('conv', h, Tinf) | ('ins',)"""
    w, k, rc, lat = dom
    N, B = T.shape
    G = 1.0 / (w[:-1] / (2 * k[:-1]) + w[1:] / (2 * k[1:]))         # (N-1,)
    C = cap(w, rc, lat, T) / np.asarray(dt)
    a = np.zeros((N, B)); c = np.zeros((N, B)); b = C.copy(); d = C * T
    a[1:] = -G[:, None]; c[:-1] = -G[:, None]
    b[1:] += G[:, None]; b[:-1] += G[:, None]
    for side, idx in ((left, 0), (right, N - 1)):
        kind = side[0]
        if kind == "fix":
            g0 = 2 * k[idx] / w[idx]; b[idx] += g0; d[idx] += g0 * side[1]
        elif kind == "flux":
            d[idx] += side[1]
        elif kind == "conv":
            g0 = 1.0 / (1.0 / side[1] + w[idx] / (2 * k[idx])); b[idx] += g0; d[idx] += g0 * side[2]
    return tri(a, b, c, d)

def face(T, dom, i):
    """temperature of the face between cells i and i+1"""
    w, k, _, _ = dom
    g1 = 2 * k[i] / w[i]; g2 = 2 * k[i + 1] / w[i + 1]
    return (g1 * T[i] + g2 * T[i + 1]) / (g1 + g2)

def surf(T, dom, i, q):
    """outer-face temperature of edge cell i with flux q going in"""
    w, k, _, _ = dom
    return T[i] + q * w[i] / (2 * k[i])

# ---------------- weld healing ----------------
def t_rep(f, T):
    T = np.asarray(T, float)
    if f["Tm"] is None:
        def log_aT(x): return -17.44 * (x - f["Tg"]) / (51.6 + x - f["Tg"])
        x = np.maximum(T, f["Tg"] + 1.0)
        tr = T_REP_NOZ * 10 ** (log_aT(x) - log_aT(f["Tn"]))
        return np.where(T > f["Tg"] + 1.0, tr, np.inf)
    Ea = 50e3
    tr = T_REP_NOZ * np.exp(Ea / 8.314 * (1 / (T + 273.15) - 1 / (f["Tn"] + 273.15)))
    return np.where(T > f["Tm"], tr, np.inf)

def release_T(f):
    """drum-side face must be below this at peel"""
    return f["Tg"] - 5 if f["Tm"] is None else f["Tc"] - 10

def wet_T(f):
    """the bead wets the drum while its contact face is above this"""
    return f["Tg"] + 20 if f["Tm"] is None else f["Tc"]

# ---------------- domains ----------------
def drum_layers(s, fine=10e-6):
    sh = s["shell"]
    if s["coat"] is None:
        shell = Layer(graded(3e-3, fine, 1.3)[::-1], sh["k"], sh["rho"], sh["cp"])
        return [shell]
    kc, rhoc, cpc, tc = s["coat"]
    shell = Layer([1e-3] * 3, sh["k"], sh["rho"], sh["cp"])
    cw = [tc / 4] * 4 if tc <= 60e-6 else graded(tc, fine, 1.25)[::-1]
    return [shell, Layer(cw, kc, rhoc, cpc)]

def sheet_layer(f, n=30):
    return Layer([SHEET / n] * n, f["k"], f["rho"], f["cp"], (f["L"], f["Tm"]) if f["L"] else None)

def part_layer(f):
    return Layer(graded(PART, 10e-6, 1.15), f["k"], f["rho"], f["cp"], (f["L"], f["Tm"]) if f["L"] else None)

def T_part0(f):
    return max(T_CH, min(f["Tg"] - 25, 120)) if f["Tm"] is None else 60.0

# ---------------- 1) print: does the bead wet the drum? ----------------
def wetting(f, s):
    dl = drum_layers(s)
    bead = Layer([SHEET / 30] * 30, f["k"], f["rho"], f["cp"], (f["L"], f["Tm"]) if f["L"] else None)
    dom = stack(dl + [bead])
    nd = sum(len(l.w) for l in dl)
    B = len(T_DRUM)
    T = np.empty((len(dom[0]), B)); T[:nd] = T_DRUM; T[nd:] = f["Tn"]
    wet = np.zeros(B); tw = wet_T(f)
    t, dt = 0.0, 1e-4
    Tf = face(T, dom, nd - 1); wet += (Tf > tw) * 0   # t=0
    while t < 0.3:
        T = step(T, dom, dt, ("fix", T_DRUM), ("conv", 30.0, T_CH))
        t += dt
        Tf = face(T, dom, nd - 1)
        wet += (Tf > tw) * dt
        if t > 0.02: dt = 1e-3
    Tmax_coat = None
    return wet * 1000

# ---------------- 2) heat + nip + peel + cool, swept over (T_drum, q) ----------------
def transfer(f, s, keep_trace=None):
    TD, QQ, HL = np.meshgrid(T_DRUM, Q, HEAT_LENS, indexing="ij")
    TD = TD.ravel(); QQ = QQ.ravel(); HL = HL.ravel(); B = TD.size
    dl = drum_layers(s); sh = sheet_layer(f); pt = part_layer(f)
    nd = sum(len(l.w) for l in dl); ns = len(sh.w)
    drum_dom = stack(dl + [sh]); part_dom = stack([pt]); all_dom = stack(dl + [sh, pt]); sp_dom = stack([sh, pt])
    Td = np.empty((nd + ns, B)); Td[:] = TD           # sheet settled to drum temperature
    Tp = np.full((len(pt.w), B), T_part0(f))
    Tmax = np.maximum(TD, T_part0(f)); Tcoat = TD.copy()
    trace = []
    # heat
    t_h = HL / V; n = 60; dt = t_h / n; t = np.zeros(B)
    for _ in range(n):
        Td = step(Td, drum_dom, dt, ("fix", TD), ("flux", QQ))
        Tp = step(Tp, part_dom, dt, ("flux", QQ), ("ins",))
        t += dt
        Tmax = np.maximum(Tmax, np.maximum(surf(Td, drum_dom, nd + ns - 1, QQ), surf(Tp, part_dom, 0, QQ)))
        if nd: Tcoat = np.maximum(Tcoat, face(Td, drum_dom, nd - 1))
        if keep_trace is not None:
            trace.append((float(t[keep_trace]), float(surf(Tp, part_dom, 0, QQ)[keep_trace]), float(surf(Td, drum_dom, nd + ns - 1, QQ)[keep_trace]),
                          float(face(Td, drum_dom, nd - 1)[keep_trace])))
    # nip
    T = np.vstack([Td, Tp]); dh4 = np.zeros(B)
    t_n = s["nip"] / V; n = 40; dt = t_n / n
    for _ in range(n):
        T = step(T, all_dom, dt, ("fix", TD), ("ins",))
        t += dt
        Ti = face(T, all_dom, nd + ns - 1)
        dh4 += dt / t_rep(f, Ti)
        Tmax = np.maximum(Tmax, T[nd:].max(axis=0)); Tcoat = np.maximum(Tcoat, face(T, all_dom, nd - 1))
        if keep_trace is not None:
            trace.append((float(t[keep_trace]), float(Ti[keep_trace]), float(Ti[keep_trace]), float(face(T, all_dom, nd - 1)[keep_trace])))
    T_peel = face(T, all_dom, nd - 1)                     # sheet face against the drum, at lift-off
    # cool (sheet now on the part, its drum side faces the chamber)
    T = T[nd:]; dt = 2e-3
    for i in range(400):
        T = step(T, sp_dom, dt, ("conv", H_AIR, T_CH), ("ins",))
        t += dt
        Ti = face(T, sp_dom, ns - 1)
        dh4 += dt / t_rep(f, Ti)
        if keep_trace is not None and i % 3 == 0:
            Tt = T[0] - H_AIR * (T[0] - T_CH) * sp_dom[0][0] / (2 * sp_dom[1][0])
            trace.append((float(t[keep_trace]), float(Ti[keep_trace]), float(Tt[keep_trace]), None))
    Dh = np.minimum(dh4, 1e9) ** 0.25
    return dict(TD=TD, Q=QQ, HL=HL, Dh=Dh, T_peel=T_peel, Tmax=Tmax, Tcoat=Tcoat), trace

def owens_wendt(g1, g2):
    return 2 * (math.sqrt(g1[0] * g2[0]) + math.sqrt(g1[1] * g2[1]))

# ---------------- run ----------------
NT, NQ, NH = len(T_DRUM), len(Q), len(HEAT_LENS)
res = {"assumptions": dict(v_mm_s=V * 1000, heater_mm=(HEAT_LENS * 1000).tolist(), chamber_C=T_CH, sheet_mm=SHEET * 1000,
                           t_rep_nozzle_s=T_REP_NOZ, Dh_min=DH_MIN, Dh_strong=DH_STRONG, wet_ms_min=WET_MS),
       "T_drum": T_DRUM.tolist(), "q_Wcm2": (Q / 1e4).tolist(), "pairs": {}, "filaments": {}, "surfaces": {}}
for fn, f in F.items():
    res["filaments"][fn] = dict(Tg=f["Tg"], Tm=f["Tm"], Tn=f["Tn"], Tdeg=f["Tdeg"], kind=f["kind"],
                                release_T=release_T(f), wet_T=wet_T(f), T_part0=T_part0(f))
for sn, s in S.items():
    res["surfaces"][sn] = dict(nip_mm=s["nip"] * 1000, Tmax=s["Tmax"])

def window(mask, r, wet):
    if not mask.any(): return None
    M = mask.reshape(NT, NQ, NH).astype(int)
    best, bk = -1, None
    for h in range(NH):
        P = np.pad(M[:, :, h], 1)
        sc = sum(np.roll(np.roll(P, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1))[1:-1, 1:-1] * M[:, :, h]
        i, j = np.unravel_index(np.argmax(sc), sc.shape)
        if sc[i, j] > best: best, bk = sc[i, j], (i, j, h)
    i, j, h = bk; k_ = (i * NQ + j) * NH + h
    return dict(cells=int(M.sum()),
                T_drum=[float(T_DRUM[M.any(axis=(1, 2))].min()), float(T_DRUM[M.any(axis=(1, 2))].max())],
                q=[float(Q[M.any(axis=(0, 2))].min() / 1e4), float(Q[M.any(axis=(0, 2))].max() / 1e4)],
                heater_mm=[float(x * 1000) for x in HEAT_LENS[M.any(axis=(0, 1))]],
                best=dict(T_drum=float(T_DRUM[i]), q=float(Q[j] / 1e4), heater_mm=float(HEAT_LENS[h] * 1000),
                          Dh=round(float(min(r["Dh"][k_], 9.99)), 2), T_peel=round(float(r["T_peel"][k_]), 1),
                          Tmax=round(float(r["Tmax"][k_]), 1), wet_ms=round(float(wet[i]), 1)),
                grid=M.tolist())

for fn, f in F.items():
    for sn, s in S.items():
        wet = wetting(f, s)
        r, _ = transfer(f, s)
        c = dict(wet=np.repeat(wet >= WET_MS, NQ * NH), weld=r["Dh"] >= DH_MIN, release=r["T_peel"] <= release_T(f),
                 degrade=r["Tmax"] <= f["Tdeg"], coating=r["Tcoat"] <= s["Tmax"])
        ok = np.logical_and.reduce(list(c.values()))
        okth = c["weld"] & c["release"] & c["degrade"] & c["coating"]    # thermal only (vacuum drum holds the sheet)
        ok_strong = ok & (r["Dh"] >= DH_STRONG)
        # what blocks it: constraints whose removal opens a window
        blocked = []
        if not ok.any():
            for name in c:
                others = np.logical_and.reduce([v for k_, v in c.items() if k_ != name])
                if others.any(): blocked.append(name)
            if not blocked: blocked = ["several"]
        res["pairs"][f"{fn}|{sn}"] = dict(stick=STICK[sn][fn], W_a=round(owens_wendt(f["g"], s["g"]), 1),
                                          W_self=round(owens_wendt(f["g"], f["g"]), 1),
                                          wet_ms=[round(float(x), 1) for x in wet],
                                          window=window(ok, r, wet), thermal_window=window(okth, r, wet),
                                          strong_window=window(ok_strong, r, wet), blocked=blocked)
        p = res["pairs"][f"{fn}|{sn}"]; w = p["window"]; ws = p["strong_window"]
        print(f"{fn:8s} {sn:27s} st{STICK[sn][fn]} win {w['cells'] if w else 0:3d} strong {ws['cells'] if ws else 0:3d}"
              + (f" T {w['T_drum']} q {w['q']} H {w['heater_mm']} best {w['best']}" if w else f" blocked by {blocked}"))

res["support"] = []
for a, b in PAIRS:
    for sn in S:
        wa = res["pairs"][f"{a}|{sn}"]["window"]; wb = res["pairs"][f"{b}|{sn}"]["window"]
        if not (wa and wb): continue
        Ma = np.array(wa["grid"]); Mb = np.array(wb["grid"])
        # same drum temperature and heater length; q may differ (scanned/zoned heater)
        A = Ma.any(axis=1); Bm = Mb.any(axis=1); both = A & Bm          # (NT, NH)
        if both.any():
            td = T_DRUM[both.any(axis=1)]
            res["support"].append(dict(build=a, support=b, surface=sn, T_drum=[float(td.min()), float(td.max())],
                                       n_T=int(both.any(axis=1).sum()), same_q=int((Ma & Mb).sum())))
            print(f"pair {a}+{b} on {sn}: T_drum {td.min()}-{td.max()} same-q cells {(Ma & Mb).sum()}")

# trace for a chart: PLA on its best held surface
cands = [(p["window"]["cells"], k_) for k_, p in res["pairs"].items() if k_.startswith("PLA|") and p["window"] and p["stick"] in (1, 2)]
if cands:
    _, key = max(cands); sn = key.split("|")[1]
    f = F["PLA"]; s = S[sn]; best = res["pairs"][key]["window"]["best"]
    i = list(T_DRUM).index(best["T_drum"]); j = list(Q / 1e4).index(best["q"]); h = list(HEAT_LENS * 1000).index(best["heater_mm"])
    _, tr = transfer(f, s, keep_trace=(i * NQ + j) * NH + h)
    res["trace"] = dict(material="PLA", surface=sn, **best, t_heat=best["heater_mm"] / 1000 / V, t_nip=s["nip"] / V,
                        points=[[round(a, 4), round(b, 1), round(c_, 1), None if d is None else round(d, 1)] for a, b, c_, d in tr])

# heater power: q x zone length x 1 m width x 2 faces, at 100 % fill
res["power"] = {}
for fn in F:
    ps = [p for k_, p in res["pairs"].items() if k_.startswith(fn + "|") and p["window"]]
    if ps:
        b = max(ps, key=lambda p: p["window"]["cells"])["window"]["best"]
        res["power"][fn] = round(b["q"] * 1e4 * b["heater_mm"] / 1000 * 1.0 * 2 / 1000, 1)
w_line = 1.0          # N/mm nip line load (about 0.5 MPa over a 2 mm nip)
D, t_sh, L = 318.0, 3.0, 1000.0
I = math.pi / 64 * (D ** 4 - (D - 2 * t_sh) ** 4)
res["drum_deflection_um"] = round(5 * w_line * L ** 4 / (384 * 70000 * I) * 1000, 1)
res["bend_strain_pct"] = round(SHEET * 1000 / (2 * (500 / math.pi)) * 100, 3)
json.dump(res, open(OUT, "w"), indent=1)
print("power kW", res["power"], "drum deflection um", res["drum_deflection_um"], "bend strain %", res["bend_strain_pct"])
