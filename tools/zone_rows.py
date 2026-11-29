"""Print the rows of a saved Wowhead zone NPC list, one per line, for picking a dungeon roster by hand.
python -I zone_rows.py ZONE_NPCS.json [FDB_DUNGEON.json]
With a ForeverDB dungeon file it also prints that file's top-level keys and its boss rows.
"""
import json, sys

rows = json.load(open(sys.argv[1], encoding="utf-8"))
for r in sorted(rows, key=lambda r: r["id"]):
    print(r["id"], "|", r["name"], "|", r.get("tag", ""), "| lvl", r.get("minlevel"), r.get("maxlevel"), "| cls", r.get("classification"),
          "| boss", r.get("boss"), "| react", r.get("react"), "| type", r.get("type"), "| loc", r.get("location"))
if len(sys.argv) > 2:
    d = json.load(open(sys.argv[2], encoding="utf-8"))
    print("KEYS", {k: (type(v).__name__, len(v) if hasattr(v, "__len__") else v) for k, v in d.items()})
    for k, v in d.items():
        if isinstance(v, list) and v and isinstance(v[0], dict) and k != "loot":
            for x in v:
                print(k, json.dumps(x, ensure_ascii=False)[:400])
        elif not isinstance(v, list):
            print(k, json.dumps(v, ensure_ascii=False)[:600])
    loot = d.get("loot") or []
    print("loot rows", len(loot), "sample", json.dumps(loot[:2], ensure_ascii=False)[:600])
