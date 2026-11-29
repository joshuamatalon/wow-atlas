"""Print the spawn groups of classic_spawns.py as short lines sorted by height band then position, and each
enemy family's bounding box, so a person can see which families share an area and which boss sits inside it.
python -I spawn_areas.py SPAWNS.json
"""
import json, sys
from collections import Counter

d = json.load(open(sys.argv[1], encoding="utf-8"))
FAM = [("trogg", ("Caverndeep", "Irradiated Pillager", "Kernobee", "Alarm-a-bomb", "Emi")), ("slime", ("Slime", "Lurker", "Horror", "Fallout")),
       ("darkiron", ("Dark Iron", "Nullifier", "Guardian", "Mekgineer")), ("leper", ("Leprous", "Mechan", "Mechano", "Peacekeeper", "Mobile", "Pummeler", "Electro")),
       ("holdout", ("Holdout", "Tink"))]


def fam(name):
    for f, keys in FAM:
        if any(k in name for k in keys):
            return f
    return "other"


box = {}
for s in d["spawns"]:
    f = fam(s["names"][0])
    b = box.setdefault(f, [1e9, -1e9, 1e9, -1e9, 1e9, -1e9, 0])
    b[0] = min(b[0], s["x"]); b[1] = max(b[1], s["x"]); b[2] = min(b[2], s["y"]); b[3] = max(b[3], s["y"])
    b[4] = min(b[4], s["z"]); b[5] = max(b[5], s["z"]); b[6] += 1
for f, b in box.items():
    print(f"{f:9} n={b[6]:3} x {b[0]:7.0f}..{b[1]:7.0f}  y {b[2]:7.0f}..{b[3]:7.0f}  z {b[4]:6.0f}..{b[5]:6.0f}")
print()
for g in sorted(d["groups"], key=lambda g: (g["y"] // 60, g["x"])):
    c = Counter(w.replace(" (walks)", "") for w in g["who"])
    walks = any("(walks)" in w for w in g["who"])
    short = ", ".join(f"{n}x {k.replace('Caverndeep ', 'C.').replace('Irradiated ', 'Irr.').replace('Leprous ', 'L.').replace('Mechanized ', 'Mz.').replace('Mechano-', 'M-')}" for k, n in c.items())
    print(f"x{g['x']:7.0f} y{g['y']:7.0f} z{g['z']:6.0f} {'W' if walks else ' '} {short}"[:150])
