"""Read one map's creature spawns out of the CMaNGOS Classic database dump and group them into pulls by distance.
python -I classic_spawns.py DUMP.sql.gz MAP_ID OUT.json [LINK_YARDS]
The dump is text; nothing in it is run. Spawns closer than LINK_YARDS (default 11, and 6 yards of height) are chained
into one group. The output lists every group with its members, its centre and the dump's own linking rows, and prints
a tally of group make-ups. These are CLASSIC positions; a Forever dungeon marked "classic" may still differ.
"""
import gzip, json, re, sys
from collections import Counter, defaultdict

dump, MAP, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
LINK = float(sys.argv[4]) if len(sys.argv) > 4 else 11.0
WANT = {"creature", "creature_template", "creature_linking", "creature_linking_template", "creature_spawn_entry",
        "pool_creature", "pool_creature_template", "creature_movement", "creature_spawn_data"}
cols, rows = {}, defaultdict(list)
cur = None


def split_rows(s):
    """Yield the value tuples of one INSERT statement's VALUES text."""
    i, n = 0, len(s)
    while i < n:
        if s[i] != "(":
            i += 1
            continue
        i += 1
        vals, buf, q = [], [], False
        while i < n:
            c = s[i]
            if q:
                if c == "\\":
                    buf.append(s[i + 1]); i += 2; continue
                if c == "'":
                    if i + 1 < n and s[i + 1] == "'":
                        buf.append("'"); i += 2; continue
                    q = False
                else:
                    buf.append(c)
            elif c == "'":
                q = True
            elif c == ",":
                vals.append("".join(buf).strip()); buf = []
            elif c == ")":
                vals.append("".join(buf).strip()); i += 1
                break
            else:
                buf.append(c)
            i += 1
        yield vals


with gzip.open(dump, "rt", encoding="utf-8", errors="replace") as f:
    stmt = None
    for line in f:
        m = re.match(r"CREATE TABLE `(\w+)`", line)
        if m:
            cur = m.group(1) if m.group(1) in WANT else None
            if cur:
                cols[cur] = []
            continue
        if cur and line.startswith("  `"):
            cols[cur].append(re.match(r"  `(\w+)`", line).group(1))
            continue
        if cur and line.startswith(")"):
            cur = None
        if stmt is None:
            m = re.match(r"INSERT INTO `(\w+)`[^V]*VALUES\s*(.*)", line, re.S)
            if m and m.group(1) in WANT:
                stmt = [m.group(1), m.group(2)]
        else:
            stmt[1] += line
        if stmt is not None and line.rstrip().endswith(";"):
            rows[stmt[0]].extend(split_rows(stmt[1]))
            stmt = None

print({t: (len(cols.get(t, [])), len(rows[t])) for t in WANT})


def table(t):
    return [dict(zip([c.lower() for c in cols[t]], r)) for r in rows[t]]


names = {int(r["entry"]): r["name"] for r in table("creature_template")} if True else \
        {int(r["entry"]): r["name"] for r in table("creature_template")}
multi = defaultdict(list)
for r in table("creature_spawn_entry"):
    multi[int(r["guid"])].append(int(r["entry"]))
sp = []
for r in table("creature"):
    if int(r["map"]) != MAP:
        continue
    g = int(r["guid"])
    ids = [int(r["id"])] if int(r["id"]) else multi.get(g, [0])
    sp.append({"guid": g, "ids": ids, "names": [names.get(i, str(i)) for i in ids], "x": float(r["position_x"]), "y": float(r["position_y"]),
               "z": float(r["position_z"]), "move": int(r.get("movementtype", r.get("movement_type", 0)) or 0)})
print("spawns on map", MAP, len(sp))
guids = {s["guid"] for s in sp}
links = [r for r in table("creature_linking") if int(r["guid"]) in guids or int(r["master_guid"]) in guids]
tl = [r for r in table("creature_linking_template") if int(r["map"]) == MAP]
pools = [r for r in table("pool_creature") if int(r["guid"]) in guids]
ptemp = [r for r in table("pool_creature_template") if int(r["id"]) in {i for s in sp for i in s["ids"]}]
way = Counter(int(r["id"]) for r in table("creature_movement") if int(r["id"]) in guids)

# chain spawns into groups
par = {s["guid"]: s["guid"] for s in sp}


def find(a):
    while par[a] != a:
        par[a] = par[par[a]]
        a = par[a]
    return a


for i, a in enumerate(sp):
    for b in sp[i + 1:]:
        if abs(a["z"] - b["z"]) < 6 and (a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2 < LINK * LINK:
            par[find(a["guid"])] = find(b["guid"])
for r in links:
    a, b = int(r["guid"]), int(r["master_guid"])
    if a in par and b in par:
        par[find(a)] = find(b)
groups = defaultdict(list)
for s in sp:
    groups[find(s["guid"])].append(s)
G = []
for members in groups.values():
    cx = sum(m["x"] for m in members) / len(members); cy = sum(m["y"] for m in members) / len(members)
    cz = sum(m["z"] for m in members) / len(members)
    G.append({"n": len(members), "x": round(cx, 1), "y": round(cy, 1), "z": round(cz, 1),
              "who": sorted("/".join(m["names"]) + (" (walks)" if way.get(m["guid"]) or m["move"] == 2 else "") for m in members)})
G.sort(key=lambda g: (round(g["z"] / 25), g["x"], g["y"]))
json.dump({"groups": G, "links": links, "template_links": tl, "pools": pools, "pool_templates": ptemp, "spawns": sp},
          open(out, "w", encoding="utf-8"), indent=1)
by = Counter(s["names"][0] if len(s["names"]) == 1 else "/".join(s["names"]) for s in sp)
print("SPAWN COUNT", dict(by.most_common()))
tally = Counter(" + ".join(f"{c}x {n}" for n, c in sorted(Counter(re.sub(r" \(walks\)", "", w) for w in g["who"]).items())) for g in G)
print("GROUP MAKE-UPS (count x make-up)")
for k, v in tally.most_common():
    print(f"  {v} x [{k}]")
print("links", len(links), "template links", len(tl), "pool rows", len(pools), "pool template rows", len(ptemp))
for r in tl:
    print("  template link", names.get(int(r["entry"])), "->", names.get(int(r["master_entry"])), "flag", r["flag"])
