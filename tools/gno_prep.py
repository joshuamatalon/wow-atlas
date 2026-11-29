"""Gnomeregan: write the roster for wh_npcs.py and dump ForeverDB's dungeon record into readable text.
python -I gno_prep.py FDB_DUNGEON_90.json
Roster rule: the Classic ids (under 10000) on Wowhead's Forever zone 721 list, because ForeverDB records Forever kills
on those ids. The ids above 200000 are a second, raid-sized set (levels 41 and 9999). Left out by hand: two pets that
only share the zone tag, the three Holdout gnomes and the supply vendor.
"""
import json, sys
from pathlib import Path

W = Path("C:/Users/joshu/wow-atlas/work/gno")
rows = json.load(open(W / "wh/zone_npcs.json", encoding="utf-8"))
OUT = {2678, 6867, 6391, 6392, 6407, 9676, 8035}   # 8035 is the Land Mine, told on the Dark Iron Agent card
keep = [r for r in rows if r["id"] < 10000 and r["id"] not in OUT]
json.dump(keep, open(W / "wh/roster_npcs.json", "w", encoding="utf-8"), indent=1)
print("roster", len(keep))

d = json.load(open(sys.argv[1], encoding="utf-8"))
o = []
for b in d["bosses"]:
    o.append("BOSS " + json.dumps(b, ensure_ascii=False, indent=1))
for k in ("encounters", "gaps", "bossSpots", "entranceSpot", "floors", "levels", "highlights"):
    o.append(k.upper() + " " + json.dumps(d[k], ensure_ascii=False, indent=1))
o.append("VIDEOS " + json.dumps(d["videos"], ensure_ascii=False))
src = {}
for l in d["loot"]:
    key = json.dumps({k: v for k, v in l.items() if k not in ("id", "n", "q", "ic", "pct", "count", "kills", "classicPct", "il", "rl", "inv", "sc", "c")}, ensure_ascii=False)[:160]
    src[key] = src.get(key, 0) + 1
o.append("LOOT ROW SAMPLE " + json.dumps(d["loot"][:3], ensure_ascii=False))
o.append("LOOT SOURCES\n" + "\n".join(f"{n} {k}" for k, n in sorted(src.items(), key=lambda x: -x[1])))
(W / "fdb90.txt").write_text("\n".join(o), encoding="utf-8")
print("wrote", W / "fdb90.txt")
