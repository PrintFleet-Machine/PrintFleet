"""v14 physics and engineering re-check (2026-12-07). Plain hand-calc numbers, no FEA.
Run: python physics_check.py   (prints a report; the README / feasibility report quote it)

Every input is listed in A. Change one and re-run. Units: SI inside, inches/feet in the printout.
"""
import math
IN = 25.4
A = dict(
    # ---- process (layer application)
    shelf_w=600.0, shelf_l=600.0,        # mm, the 24" x 24" print area
    layer=0.2,                           # mm layer height
    hotends=2, q_vol=12.0,               # mm3/s per Ender-class hotend (stock ~10-15)
    fill=0.25,                           # typical share of the layer area that has material
    drones=19,                           # printing drones (v14 full machine); prototype = 5
    E_bond=70e3,                         # J/m2 to bring the layer + part skin to welding temp (sim_heater: 69-91 kJ/m2)
    E_slow_factor=2.0,                   # extra conduction loss at slow nip speed (unknown -> x2 guess)
    drum_R=97.0,                         # mm (circumference ~ 24", one layer around the drum)
    nip_F=300.0,                         # N preload (2 springs)
    nip_w=3.0,                           # mm contact band (Kapton/PEI skin on metal drum)
    run_len=680.0,                       # mm print run (2'2.8")
    spacing=16 * IN,                     # mm between printing drones on the run
    # ---- power
    V=48.0, P_base=120.0,                # W per drone: 2 hotends, 6 steppers, electronics
    tube_od=23.4, tube_wall=1.65,        # 3/4" EMT
    rho_steel=1.7e-7,                    # ohm m (galvanized mild steel)
    feeder_span=2.0,                     # m, worst distance from a drone to the nearest feeder lug
    brush_face=(15.0, 7.0), brushes=2,   # mm, graphite brushes per pole
    J_brush=12.0,                        # A/cm2 continuous for electrographite on steel
    # ---- structure
    beam=(25.4, 50.8, 3.175),            # 2 x 1 x 1/8" steel tube on edge (b, h, t)
    beam_span=640.0, E_steel=200e3,      # mm, MPa
    drone_mass=9.0,                      # kg drone body + rig (estimate)
    # ---- screws
    mu=0.18,                             # brass nut on steel, dry-ish
)


def screw(lead, d_pitch, F, mu):
    lam = math.atan(lead / (math.pi * d_pitch)); phi = math.atan(mu)
    T_up = F * d_pitch / 2000 * math.tan(lam + phi)          # N m to raise
    return math.degrees(lam), math.degrees(phi), T_up, lam < phi


def main():
    a = A; out = []
    p = out.append
    # ---------------- 1. throughput and print-run speed
    layer_vol = a["shelf_w"] * a["shelf_l"] * a["layer"] * a["fill"]          # mm3
    t_layer = layer_vol / (a["hotends"] * a["q_vol"])                         # s per drone per layer
    lap = t_layer                                                             # the lap must be >= the print time
    v_run = a["spacing"] / (lap / a["drones"]) if a["drones"] else 0          # mm/s on the run
    z_rate = a["drones"] / lap * a["layer"] * 3600                            # mm of Z per hour
    kg_h = a["drones"] * a["hotends"] * a["q_vol"] * 1.24e-6 * 3600           # PLA
    p("1. THROUGHPUT (one 24x24\" layer, %d%% filled, 0.2 mm)" % (a["fill"] * 100))
    p(f"   layer volume {layer_vol / 1000:.0f} cm3 -> {t_layer / 60:.1f} min per drone with 2 hotends at {a['q_vol']:.0f} mm3/s")
    p(f"   lap >= {lap / 60:.1f} min; print-run speed {v_run:.1f} mm/s ({v_run / IN * 60:.0f} in/min)")
    p(f"   fleet of {a['drones']}: {z_rate:.0f} mm of Z per hour ({z_rate / IN:.2f} in/h), ~{kg_h:.1f} kg/h PLA at full flow")
    p(f"   prototype of 5: {5 / lap * a['layer'] * 3600:.0f} mm/h ({5 / lap * a['layer'] * 3600 / IN:.2f} in/h)")
    # ---------------- 2. heater
    E = a["E_bond"] * a["E_slow_factor"]
    P_full = E * a["shelf_w"] / 1000 * v_run / 1000
    P_typ = P_full * a["fill"] / 0.25 * 0.4 if a["fill"] else 0   # zones on where there is material (~40% of zones for 25% fill)
    t_nip = a["run_len"] / v_run
    duty = t_nip / (lap / 1)                                       # share of the lap a drone heats
    p("\n2. NIP HEATER (24 zones, only zones over material switch on)")
    p(f"   energy {E / 1000:.0f} kJ/m2 (sim 70 kJ/m2 x {a['E_slow_factor']} for slow-speed losses)")
    p(f"   all 24 zones on: {P_full:.0f} W; typical part (~40% zones on): {P_typ:.0f} W")
    p(f"   heating time {t_nip:.0f} s per lap of {lap:.0f} s -> duty {duty * 100:.0f}%")
    # ---------------- 3. power through the EMT and brushes
    I_peak = (a["P_base"] + P_full) / a["V"]; I_avg = (a["P_base"] + P_full * duty) / a["V"]
    area = math.pi * (a["tube_od"] - a["tube_wall"]) * a["tube_wall"]          # mm2
    R_m = a["rho_steel"] / (area * 1e-6)                                       # ohm per m
    n_on_run = math.ceil(a["run_len"] / a["spacing"])
    I_seg = n_on_run * I_peak + 3 * I_avg                                      # worst segment: run drones + 3 others
    dV = 2 * R_m * a["feeder_span"] * I_seg
    br_area = a["brush_face"][0] * a["brush_face"][1] / 100 * a["brushes"]     # cm2 per pole
    I_total = a["drones"] * I_avg + n_on_run * (I_peak - I_avg)
    p("\n3. 48 V ON THE EMT (L tube +, R tube -)")
    p(f"   per drone: peak {I_peak:.1f} A (heater on), average {I_avg:.1f} A; fleet ~{I_total:.0f} A ({I_total * a['V'] / 1000:.1f} kW)")
    p(f"   EMT steel section {area:.0f} mm2 -> {R_m * 1000:.2f} mOhm/m per tube")
    p(f"   worst segment {I_seg:.0f} A over {a['feeder_span']:.0f} m: drop {dV:.2f} V ({dV / a['V'] * 100:.1f}%) - fine IF every joint is bonded")
    p(f"   brushes: {br_area:.1f} cm2 per pole -> {br_area * a['J_brush']:.0f} A continuous vs {I_peak:.1f} A peak "
      f"({'OK' if br_area * a['J_brush'] > I_peak * 1.5 else 'TIGHT'})")
    p(f"   battery buffer: carries the heater peak and the 3\" bends; average from the rail {I_avg:.1f} A")
    # ---------------- 4. nip pressure and print-run stiffness
    pr_full = a["nip_F"] / (a["shelf_w"] * a["nip_w"])
    pr_typ = pr_full / max(a["fill"], 0.05)
    b, h, t = a["beam"]
    I = (b * h ** 3 - (b - 2 * t) * (h - 2 * t) ** 3) / 12
    Pside = a["nip_F"] / 2 * n_on_run + a["drone_mass"] * 9.81 / 2 * n_on_run
    d_mid = Pside * a["beam_span"] ** 3 / (48 * a["E_steel"] * I)
    p("\n4. NIP + PRINT RUN STIFFNESS")
    p(f"   nip pressure {pr_full:.2f} MPa (full line) to {pr_typ:.2f} MPa (on the roads only) - fusion bonding wants ~0.1-1 MPa: OK")
    p(f"   backing beam I = {I / 1e3:.0f} x10^3 mm4; {Pside:.0f} N per side at mid-span -> {d_mid:.3f} mm sag "
      f"({d_mid / a['layer'] * 100:.0f}% of a layer)")
    p(f"   drum runout must stay under ~{a['layer'] / 4:.2f} mm: a rolled-and-riveted sheet drum will NOT hold that -> turned tube")
    # ---------------- 5. lead screws
    p("\n5. LEAD SCREWS (self-locking = holds with the power off)")
    for name, lead, dp, F in (("store T8x2 (10 shelves, 4 screws)", 2.0, 7.0, 10 * 4.0 * 9.81 / 4),
                              ("lift T8x2 (shelf + 30 kg part, 4 screws)", 2.0, 7.0, 34 * 9.81 / 4),
                              ("tilt T8x8 donor screw", 8.0, 7.0, 2 * a["drone_mass"] * 9.81 / 2 + 60)):
        lam, phi, T, lock = screw(lead, dp, F, a["mu"])
        p(f"   {name}: lead angle {lam:.1f} deg vs friction {phi:.1f} deg -> {'self-locking' if lock else 'BACK-DRIVES'}; "
          f"{F:.0f} N, {T:.3f} N m to raise")
    # ---------------- 6. registration
    steps = 200 * 16; pulley = 51 * 2.0
    p("\n6. LAYER REGISTRATION")
    p(f"   GT2 belt lock: {pulley / steps * 1000:.0f} um per microstep along the run; belt is shared by all drones -> same reference")
    p(f"   drum surface must match travel: slip < 0.1 mm over 680 mm = 0.015% (drum motor synced to belt teeth)")
    p(f"   layer strain from drum curvature: {a['layer'] / 2 / a['drum_R'] * 100:.2f}% - negligible")
    return "\n".join(out)


if __name__ == "__main__":
    print(main())
