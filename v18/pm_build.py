"""Print-me variant of v18c: same machine, same drones; the print shelf + a 70-layer person ride one planar joint.
Writes PM/pm_all.json (open base, drones, extras, person, joints, 1-slot study, save 'V18c Print Me.sc')."""
import json, os, shutil, subprocess, sys
S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, S)
from pm_person import person_cmds, NL, IN
V18 = "C:/Users/USER/Documents/SolidCraft Projects/3D Print Fleet/v18"
T = "C:/Users/USER/AppData/Local/Temp/solidcraft-mcp-22600-b0166b0"
PM = T + "/printme"
os.makedirs(PM, exist_ok=True)
for f in ("EMT Drone v16.sc", "V13 Utility Drone.sc", "V16 Rig Carrier.sc", "V16 Print Rig.sc"):
    shutil.copy(f"{T}/{f}", f"{PM}/{f}")
# 1-slot flow study whose last step (TAU) equals step 0 shifted by one drone
src = open(f"{V18}/gen_flow_v18.py").read()
src = src.replace("range(T)", "range(T + 1)").replace("hh[:T]", "hh[:T + 1]").replace("[T - 1, round(SPIN_PER_F * (T - 1), 2)]",
      "[T, round(SPIN_PER_F * T, 2)]").replace('"steps": T - 1', '"steps": T')
src = src.replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {V18!r}")
open(f"{S}/pm_flow.py", "w").write(src)
subprocess.run([sys.executable, f"{S}/pm_flow.py", PM, "N=13", "M=1"], check=True)
subprocess.run([sys.executable, f"{V18}/build_full_v18c.py", PM], check=True)

sys.path.insert(0, V18)
from v18_geo import PRINT_TOP, SH_Y0, SH_Y1
DROP = {"Print Shelf (24 in deep)", "Part Being Printed (32 in so far)"}
base = json.load(open(f"{PM}/v18c_Base.json"))["commands"]
def dropped(n): return n in DROP or n.startswith("Shelf Lift Nut")
base = [s for s in base if not (s["command"] in ("solid.box", "solid.cylinder") and dropped(s["params"]["body_name"]))]
for s in base:
    if s["command"] == "appearance.assign":
        s["params"]["bodies"] = [b for b in s["params"]["bodies"] if not dropped(b)]
    if s["command"] == "file.save_as":
        s["params"]["path"] = f"{PM}/V18c PM Base.sc"
base = [s for s in base if not (s["command"] == "appearance.assign" and not s["params"]["bodies"])]
json.dump({"commands": base}, open(f"{PM}/pm_base.json", "w"))

ZS = PRINT_TOP - NL * IN                     # shelf top when the whole person is printed
SHX0, SHX1 = 615.5 - 490.0, 615.5 + 490.0
LIFT_Y = (SH_Y0 + 80, SH_Y1 - 80); LIFT_X = (-130.0, 1231.0 + 130.0)
def boxr(n, x0, x1, y0, y1, z0, z1):
    return {"command": "solid.box", "params": {"name": n, "length": round(x1 - x0, 3), "width": round(y1 - y0, 3), "height": round(z1 - z0, 3),
            "center": [round((x0 + x1) / 2, 3), round((y0 + y1) / 2, 3), round((z0 + z1) / 2, 3)], "operation": "new", "body_name": n}}
shelf = [boxr("Print Shelf (24 in deep)", SHX0, SHX1, SH_Y0, SH_Y1, ZS - 12, ZS)]
nuts = []
for x, s in zip(LIFT_X, "LR"):
    for y, f in zip(LIFT_Y, ("Front", "Back")):
        shelf.append(boxr(f"Shelf Lift Nut Arm {f} {s}", min(x, SHX0 if s == "L" else SHX1) - 15, max(x, SHX0 if s == "L" else SHX1) + 15,
                          y - 20, y + 20, ZS - 24, ZS - 12))
        shelf.append(boxr(f"Shelf Lift Nut {f} {s}", x - 18, x + 18, y - 18, y + 18, ZS - 24 + 12, ZS - 24 + 38))
SHB = [c["params"]["body_name"] for c in shelf]
person = person_cmds(ZS)
json.dump({"shelf": SHB, "ZS": ZS}, open(f"{PM}/pm_meta.json", "w"))

allc = json.load(open(f"{PM}/v18c_all.json"))["commands"]
cut = next(i for i, s in enumerate(allc) if s["command"] == "file.save_as")
head, tail = allc[:cut], allc[cut + 1:]
head[0]["params"]["path"] = f"{PM}/V18c PM Base.sc"
tail = [s for s in tail if s["command"] != "file.save_as"]
json.dump({"commands": head + shelf + person}, open(f"{PM}/pm_all_a.json", "w"))
json.dump({"commands": tail}, open(f"{PM}/pm_all_c.json", "w"))
print("ZS", round(ZS, 2), "head", len(head), "shelf", len(shelf), "person", len(person), "tail", len(tail),
      [s["command"] for s in tail][:3], tail[-1]["command"])
