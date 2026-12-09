"""Print-time simulation: a 6 ft (1829 mm) lean androgynous figure, drone fleet vs one large printer.

Run: python simulate_person.py <out_dir>
Writes results.json (summary + per-height series + silhouettes) and person_6ft.stl.

Body: union of elliptical cross-sections (feet/legs, torso, arms hanging slightly out,
neck, head) from piecewise-linear profiles of real-ish proportions (waist ~80 cm round).
Each slice's outline is the union boundary (exact for unions of ellipses, sampled),
giving wall length and area; infill, skins and supports follow from those.
Both machines use the same hotend and filament (same per-head speeds).
"""
import json, math, struct, sys

OUT = sys.argv[1]
H = 1829.0

# ---------------- body model ----------------
def lerp(pts, z):
    if z < pts[0][0] or z > pts[-1][0]: return None
    for (z0, v0), (z1, v1) in zip(pts, pts[1:]):
        if z0 <= z <= z1:
            return v0 if z1 == z0 else v0 + (v1 - v0) * (z - z0) / (z1 - z0)
    return pts[-1][1]

LEG_A = [(0, 50), (60, 50), (90, 33), (350, 50), (500, 48), (750, 75), (840, 85)]
LEG_B = [(0, 130), (60, 130), (90, 38), (350, 55), (500, 50), (750, 80), (840, 90)]
LEG_CY = [(0, 40), (60, 40), (90, 0), (840, 0)]
LEG_CX = [(0, 90), (840, 95)]
TOR_A = [(840, 180), (900, 175), (1100, 145), (1300, 165), (1350, 170), (1480, 215), (1530, 60)]
TOR_B = [(840, 110), (900, 115), (1100, 105), (1300, 120), (1350, 120), (1480, 100), (1530, 60)]
ARM_CX = [(690, 245), (1350, 205)]
ARM_A = [(690, 10), (700, 15), (840, 18), (860, 22), (1000, 38), (1100, 36), (1250, 45), (1350, 50)]
ARM_B = [(690, 30), (700, 40), (840, 48), (860, 30), (1000, 40), (1100, 36), (1250, 45), (1350, 50)]

def head_ab(z):
    if z < 1610 or z > H: return None
    if z <= 1720:
        t = (z - 1610) / 110
        return 60 + 18 * t, 75 + 23 * t
    s = math.sqrt(max(0.0, 1 - ((z - 1720) / (H - 1720)) ** 2))
    return max(78 * s, 0.5), max(98 * s, 0.5)

def parts_at(z):
    """[(name, cx, cy, a, b)] at height z (mm)."""
    p = []
    a, b = lerp(LEG_A, z), lerp(LEG_B, z)
    if a and z < 840:
        cy, cx = lerp(LEG_CY, z), lerp(LEG_CX, z)
        p += [("leg", -cx, cy, a, b), ("leg", cx, cy, a, b)]
    a, b = lerp(TOR_A, z), lerp(TOR_B, z)
    if a and z >= 840: p.append(("torso", 0, 0, a, b))
    a, b = lerp(ARM_A, z), lerp(ARM_B, z)
    if a and z < 1350:
        cx = lerp(ARM_CX, z)
        p += [("arm", -cx, 0, a, b), ("arm", cx, 0, a, b)]
    if 1530 <= z < 1610: p.append(("neck", 0, 0, 55, 55))
    hb = head_ab(z)
    if hb: p.append(("head", 0, 10, hb[0], hb[1]))
    return p

def inside(x, y, e):
    _, cx, cy, a, b = e
    return ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 < 1.0

def slice_metrics(z, M=96):
    """Union area, outline length, bbox and island count of the slice at z."""
    sh = parts_at(z)
    area = per = 0.0
    xs, ys = [], []
    for i, e in enumerate(sh):
        _, cx, cy, a, b = e
        pts = [(cx + a * math.cos(2 * math.pi * k / M), cy + b * math.sin(2 * math.pi * k / M)) for k in range(M + 1)]
        others = [o for j, o in enumerate(sh) if j != i]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            if any(inside(mx, my, o) for o in others): continue
            per += math.hypot(x2 - x1, y2 - y1)
            area += 0.5 * (x1 * y2 - x2 * y1)
        xs += [cx - a, cx + a]; ys += [cy - b, cy + b]
    if not sh: return dict(A=0, P=0, W=0, D=0, n=0)
    return dict(A=area, P=per, W=max(xs) - min(xs), D=max(ys) - min(ys), n=len(sh))

# ---------------- process settings (same head for both machines) ----------------
LH, LW = 0.3, 0.65                 # layer height, line width (0.6 mm nozzle)
FLOW = 25.0                        # mm^3/s hotend limit
V_MAX = FLOW / (LH * LW)           # ~128 mm/s
V_OUTER = 80.0
WALLS, INFILL = 3, (float(sys.argv[2]) if len(sys.argv) > 2 else 0.15)   # pass 0 for a hollow shell
OVERHEAD = 1.15                    # acceleration, travel, retracts
TOOLCHANGE = 10.0                  # s per layer that needs support on a one-at-a-time dual-extruder printer
STD_HEIGHT = 457.0                 # 18 in build height
STD_SETUP = 20 * 60                # s per part: plate prep, start, removal
ASSEMBLY = 4 * 3600                # s: pins/glue, cure, seam filling for 3 joints (rough)
# drone transfer
V_CONTACT = {"conservative": 50.0, "optimistic": 100.0}   # mm/s rolling speed during transfer
V_FAST = 300.0                     # mm/s moving without contact
DRONE_LEN = 450.0                  # mm drum-to-drum minimum spacing (436 mm frame + gap)
HANDOFF = 0.90                     # next drone starts at 90% of the last one's contact
LANE_Z = 2400.0                    # height of the return lane over the top
LOOP_DEPTH = 1000.0
SPOOL_G = 1000.0                   # g per mini spool (build and support each)
PLA = 1.24e-3                      # g/mm^3
REFILL_S = 10 * 60

# supports needed by the shape itself (both machines): hand columns, chin
def model_support(z):
    s = []
    if z < 690:  s += [math.pi * 15 * 40] * 2               # columns under the hanging hands
    if 1530 <= z < 1610: s.append(math.pi * (60 * 75 - 55 * 55))  # under the chin
    return s   # list of areas

# ---------------- slice ----------------
mm = [slice_metrics(z + 0.5) for z in range(int(H))]
def at(z):
    i = min(max(int(z), 0), len(mm) - 1)
    return mm[i]

layers = []
n_layers = int(H / LH)
for i in range(n_layers):
    z = (i + 0.5) * LH
    m = at(z)
    A, P = m["A"], m["P"]
    a_in = max(0.0, A - P * WALLS * LW)
    up, dn = at(z + 1.2)["A"], at(z - 1.2)["A"] if z > 1.2 else 0.0
    skin = min(a_in, max(0.0, A - up) + max(0.0, A - dn))
    build_len = WALLS * P + skin / LW + (a_in - skin) * INFILL / LW
    t_build = (P / V_OUTER + ((WALLS - 1) * P + skin / LW + (a_in - skin) * INFILL / LW) / V_MAX) * OVERHEAD
    sup = model_support(z)
    sup_len = sum(s * INFILL / LW + 2 * math.sqrt(math.pi * s) for s in sup)
    t_sup_model = sup_len / V_MAX * OVERHEAD
    # drone: support head also lays the transfer border (2 lines round every outline + 1 tie frame)
    border_len = 2 * P + 2 * (m["W"] + m["D"]) if A > 0 else 0.0
    t_sup_drone = (sup_len + border_len) / V_MAX * OVERHEAD
    t_print_drone = max(t_build, t_sup_drone)            # two heads on their own gantries
    t_std = t_build + t_sup_model + (TOOLCHANGE if sup else 0.0)
    L = m["D"] + 10.0                                     # pass along front-back depth, plus border
    vol_build = build_len * LW * LH
    vol_sup_d = (sup_len + border_len) * LW * LH
    layers.append(dict(z=z, A=A, P=P, L=L, t_build=t_build, t_print_drone=t_print_drone, t_std=t_std,
                       vb=vol_build, vs_d=vol_sup_d, vs_std=sup_len * LW * LH))

def drone_run(v_c, N):
    total, need_max, ints = 0.0, 0, []
    for l in layers:
        tc = l["L"] / v_c
        t_adv = (DRONE_LEN / v_c) if l["L"] >= DRONE_LEN else (l["L"] / v_c + (DRONE_LEN - l["L"]) / V_FAST)
        interval = max(HANDOFF * tc, t_adv)
        t_trav = (2 * (LANE_Z - l["z"]) + LOOP_DEPTH) / V_FAST
        cycle = tc + max(l["t_print_drone"], t_trav)      # printing happens while travelling
        need = math.ceil(cycle / interval)
        need_max = max(need_max, need)
        eff = max(interval, cycle / N) if N else interval
        total += eff; ints.append(eff)
    return total, need_max

res = {"layers": n_layers}
std_print = sum(l["t_std"] for l in layers)
parts = math.ceil(H / STD_HEIGHT)
res["standard"] = dict(parts=parts, print_h=std_print / 3600, setup_h=parts * STD_SETUP / 3600,
                       assembly_h=ASSEMBLY / 3600, total_h=(std_print + parts * STD_SETUP + ASSEMBLY) / 3600)
res["drone"] = {}
for name, v in V_CONTACT.items():
    _, need = drone_run(v, 0)
    rows = []
    for N in (6, 10, 15, 20, 30, need):
        t, _ = drone_run(v, N)
        rows.append(dict(N=N, hours=t / 3600))
    res["drone"][name] = dict(v_contact=v, drones_for_full_speed=need, fleet=rows)

waist = min(layers, key=lambda l: abs(l["z"] - 1100))
res["waist"] = dict(z=1100, area_cm2=waist["A"] / 100, outline_mm=waist["P"], depth_mm=waist["L"] - 10,
                    print_s=waist["t_print_drone"], std_layer_s=waist["t_std"],
                    contact_s={k: waist["L"] / v for k, v in V_CONTACT.items()})
avg_print = sum(l["t_print_drone"] for l in layers) / n_layers
res["avg_layer_print_s"] = avg_print
vb = sum(l["vb"] for l in layers); vs_d = sum(l["vs_d"] for l in layers); vs_s = sum(l["vs_std"] for l in layers)
res["material"] = dict(build_kg=vb * PLA / 1000, support_drone_kg=vs_d * PLA / 1000, support_std_kg=vs_s * PLA / 1000)
# refills: grams per sheet, sheets per spool, how many drones are out refilling at once
need_cons = res["drone"]["conservative"]["drones_for_full_speed"]
g_sheet = vb * PLA / n_layers
res["refill"] = dict(g_per_sheet_avg=g_sheet, sheets_per_build_spool=SPOOL_G / g_sheet,
                     refills_total=vb * PLA / SPOOL_G + vs_d * PLA / SPOOL_G, refill_min=REFILL_S / 60)
# per-height series for the chart (every 10 mm)
res["series"] = [dict(z=round(l["z"]), t=round(l["t_print_drone"], 1)) for l in layers[::33]]
# silhouettes (front: x vs z, side: y vs z) per part, every 10 mm
def outline(kind, axis):
    polys = {}
    for z in range(0, int(H) + 1, 10):
        for idx, (nm, cx, cy, a, b) in enumerate(parts_at(min(z, H - 0.5))):
            c, r = (cx, a) if axis == "x" else (cy, b)
            key = (nm, round(cx) if axis == "x" else 0, idx if axis == "x" else 0)
            key = f"{nm}:{'L' if cx < 0 else 'R'}" if nm in ("leg", "arm") and axis == "x" else nm
            polys.setdefault(key, []).append((z, c - r, c + r))
    out = []
    for k, rows in polys.items():
        left = [(lo, z) for z, lo, hi in rows]; right = [(hi, z) for z, lo, hi in reversed(rows)]
        out.append([[round(x, 1), round(z, 1)] for x, z in left + right])
    return out
res["silhouette"] = dict(front=outline("front", "x"), side=outline("side", "y"))
json.dump(res, open(f"{OUT}/results.json", "w"), indent=1)

# ---------------- STL of the figure (separate shells per part) ----------------
tris = []
def loft(rings):
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(len(r0)):
            a0, a1, b0, b1 = r0[k], r0[(k + 1) % len(r0)], r1[k], r1[(k + 1) % len(r1)]
            tris.append((a0, a1, b1)); tris.append((a0, b1, b0))
    for ring, up in ((rings[0], False), (rings[-1], True)):
        c = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring), ring[0][2])
        for k in range(len(ring)):
            p, q = ring[k], ring[(k + 1) % len(ring)]
            tris.append((c, p, q) if up else (c, q, p))
def ring(cx, cy, a, b, z, n=48):
    return [(cx + a * math.cos(2 * math.pi * k / n), cy + b * math.sin(2 * math.pi * k / n), z) for k in range(n)]
for nm, zr, side in (("leg", (0, 839), -1), ("leg", (0, 839), 1), ("torso", (840, 1529), 0),
                     ("arm", (690, 1349), -1), ("arm", (690, 1349), 1), ("neck", (1530, 1609), 0),
                     ("head", (1610, H - 0.5), 0)):
    rs = []
    zs = list(range(int(zr[0]), int(zr[1]), 10)) + [zr[1]]
    for z in zs:
        for e in parts_at(z):
            if e[0] == nm and (side == 0 or (e[1] < 0) == (side < 0)):
                rs.append(ring(e[1], e[2], e[3], e[4], z)); break
    if len(rs) > 1: loft(rs)
with open(f"{OUT}/person_6ft.stl", "wb") as f:
    f.write(b"6ft androgynous figure, union of elliptical sections".ljust(80, b" "))
    f.write(struct.pack("<I", len(tris)))
    for t in tris:
        f.write(struct.pack("<12fH", 0, 0, 0, *t[0], *t[1], *t[2], 0))
print(json.dumps({k: v for k, v in res.items() if k not in ("series", "silhouette")}, indent=1))
