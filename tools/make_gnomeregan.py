"""Write site/data/gnomeregan.json and add it to site/data/index.json.  python -I make_gnomeregan.py
This is the first dungeon in the "rows" layout: each enemy is one line with the thing to do on it, and each section
opens with the pulls it holds. Ability lines are worded from the live client's spell rows in work/gno/spells_live.json.
Pulls come from the Classic spawn table (work/gno/classic_spawns.json). work/gno/ledger.md names the source of each fact.
"""
import json
from pathlib import Path

R = Path("C:/Users/joshu/wow-atlas")
seed = {r["slug"]: r for r in json.load(open(R / "work/gno/roster_seed.json"))}
LIVE = json.load(open(R / "work/gno/spells_live.json", encoding="utf-8"))
RANK = {r["id"]: r["classification"] for r in json.load(open(R / "work/gno/wh/zone_npcs.json", encoding="utf-8"))}


def ab(spell, line, name=None):
    s = LIVE[str(spell)]
    return {"name": name or s["name"], "icon": s["icon"], "line": line, "spell": spell}


A = {
    # trogg tunnels
    "radbolt": ab(9771, "is a 3-second cast that can leave a player irradiated."),
    "radiation": ab(9798, "hurts players near it every 3 seconds."),
    "enrage": ab(8269, "makes it hit harder and faster."),
    "cleave": ab(845, "hits its target and one more player beside them."),
    "arcing": ab(8374, "hits everyone in a cone in front of it."),
    "sunder": ab(7405, "cuts its target's armor, and it stacks five times."),
    "backstab": ab(2590, "is a heavy hit that it can only land from behind."),
    # the slimes
    "chainburn": ab(8211, "is a 3-second cast that burns a player's mana, hurts them for it and arcs to a second player."),
    "ooze": ab(9459, "lowers its target's physical damage for a minute, and a magic dispel removes it."),
    "cloud": ab(10341, "leaves a cloud for 30 seconds that hurts everyone within 8 yards every 3 seconds."),
    # the workshops
    "tuneup": ab(10348, "is a 7-second cast that speeds an ally's attacks by half."),
    "supercharge": ab(10732, "makes nearby machines hit harder."),
    "wrench": ab(13398, "hits one player from range."),
    "flamespray": ab(10733, "is a short cast that burns everyone in a cone in front of it."),
    "firenova": ab(11970, "burns every player within 10 yards."),
    "iceblast": ab(11264, "freezes players within 10 yards for up to 10 seconds, and a magic dispel frees them."),
    "hail": ab(10734, "slows a player by half."),
    "net": ab(6533, "holds one player in place for 10 seconds."),
    "pacify": ab(10730, "stops its target from attacking for 10 seconds, and a magic dispel ends it."),
    "shoot": ab(6660, "hits one player from range."),
    "multishot": ab(14443, "hits its target and the players near them."),
    "machinegun": ab(10346, "is a short cast that hits one player from range."),
    "megavolt": ab(11082, "is a 2-second cast that hits everyone in a cone in front of him."),
    "chainbolt": ab(11085, "is a 2.5-second cast that arcs through up to three players."),
    "shock": ab(11084, "hits one player at once."),
    "pummel": ab(10887, "hits every player within 10 yards and stops their spells for 5 seconds."),
    "trample": ab(5568, "hits every player near him."),
    # the Dark Iron halls
    "mine": ab(11802, "plants a mine that blows up when someone walks near it."),
    "field": ab(10831, "turns spells back on the caster for 5 seconds."),
    "nullify": ab(10832, "strips your group's debuffs off its allies."),
    "enet": ab(11820, "holds one player in place for 10 seconds and shocks them."),
    "fireball": ab(9053, "is a 3-second cast that hits one player from up to 40 yards."),
    "fireshield": ab(184, "burns players near the shielded ally every 3 seconds for a minute, and a magic dispel strips it."),
    "servant": ab(10870, "calls a Burning Servant to fight beside him."),
    "embers": ab(10869, "is a 2-second cast that calls three Embers for a minute."),
    "knock1": ab(10101, "hits his target and throws them back."),
    "knockall": ab(11130, "hits every player within 10 yards and throws them back."),
    "bomb": ab(11518, "opens one of the six dispensers, and it sends Walking Bombs until a player presses its button.", name="Activate Bomb"),
}

E = []
# The thing to do, as one short order, and its kind. The page draws the kind as a coloured word in front of the order.
KINDS = {"kill": "Kill first", "kick": "Interrupt", "face": "Face away", "move": "Move", "tank": "Tank", "last": "Last"}


def enemy(slug, abilities, do=None, boss=False, kind=None, plain=None, packs=None):
    s = seed[slug]
    kind = kind or ("Boss" if boss else {0: "Normal", 1: "Elite", 2: "Rare elite", 4: "Rare"}.get(RANK[s["npc"]], "Enemy"))
    e = {"slug": slug, "name": s["name"], "boss": boss, "type": kind, "level": s["level"].replace(" - ", " to "),
         "abilities": [A[a] for a in abilities], "npc": s["npc"], "display": s["display"]}
    if do:
        assert do[0] in KINDS, do
        e["doKind"], e["do"] = do
    if plain:
        e["plain"] = plain
    if packs:
        e["packs"] = packs
    E.append(e)


NONE = "The game lists no ability for it."
# trogg tunnels
enemy("alarm-a-bomb-2600", [], do=("kill", "Kill it before it calls more troggs."), plain=NONE, packs="It walks the tunnels with two troggs.")
enemy("irradiated-pillager", ["radbolt", "radiation", "enrage"], do=("kick", "Interrupt Radiation Bolt."))
enemy("caverndeep-reaver", ["cleave", "arcing"], do=("face", "Point it away from the group."))
enemy("caverndeep-burrower", ["sunder"], do=("tank", "Expect your armor to drop."))
enemy("caverndeep-ambusher", ["backstab"], do=("tank", "Keep your back away from it."), packs="It walks alone.")
enemy("chomper", [], do=("kill", "Kill it before Grubbis."), plain="It arrives with Grubbis and only bites.")
enemy("grubbis", [], do=("tank", "Hold him away from Emi."), boss=True, plain="He only swings in melee, and he swings hard.",
      packs="Emi's event sends waves of troggs, and he arrives last with Chomper.")
# the slimes
enemy("irradiated-horror", ["chainburn"], do=("kick", "Interrupt Chain Burn."))
enemy("irradiated-slime", ["cloud"], do=("move", "Drag it out of its cloud."))
enemy("corrosive-lurker", ["ooze"], do=("tank", "Its ooze makes you hit softer."))
enemy("viscous-fallout", [], do=("tank", "Clear his path before you pull."), boss=True,
      plain="His melee is Nature damage, so your armor and your block do nothing against it.",
      packs="He walks the lower floor among the slimes.")
# the workshops
enemy("mobile-alert-system", [], do=("kill", "Kill it before it calls help."), plain=NONE, packs="It walks alone.")
enemy("leprous-technician", ["tuneup", "supercharge", "wrench"], do=("kill", "Kill it before the machines."))
enemy("leprous-machinesmith", ["tuneup", "supercharge", "wrench"], do=("kill", "Kill it before the machines."))
enemy("mechano-flamewalker", ["flamespray", "firenova"], do=("face", "Point its fire away."))
enemy("mechano-frostwalker", ["iceblast", "hail"], do=("move", "Keep the ranged players 10 yards from it."))
enemy("peacekeeper-security-suit", ["pacify", "net"], do=("tank", "Ask for a dispel on Pacify."), packs="Most of them walk alone.")
enemy("leprous-defender", ["shoot", "multishot"], do=("move", "Pull it around a corner."))
enemy("mechano-tank", ["machinegun"], do=("tank", "Walk to it, because it shoots from range."), packs="Two Leprous Technicians stand with it.")
enemy("mechanized-sentry", [], do=("last", "Hold it while the group kills the rest."), plain="It only swings in melee.")
enemy("leprous-assistant", [], do=("last", "Kill them last, four at a time."), plain="Four of them work at each bench, and they only swing in melee.")
enemy("electrocutioner-6000", ["megavolt", "chainbolt", "shock"], do=("face", "Point him away from the group."), boss=True)
enemy("crowd-pummeler-9-60", ["pummel", "arcing", "trample"], do=("face", "Put your back to a wall."), boss=True)
# the Dark Iron halls
enemy("dark-iron-agent", ["mine"], do=("move", "Drag the fight off its mines."), packs="Three stand together, or one or two stand with a machine.")
enemy("arcane-nullifier-x-21", ["field", "nullify"], do=("tank", "Your casters stop while its field is up."))
enemy("mechanized-guardian", ["enet"], do=("tank", "Its net holds one player."))
enemy("dark-iron-ambassador", ["fireball", "fireshield", "servant"], do=("kick", "Interrupt Fireball."), boss=True,
      kind="Rare boss", packs="He walks the corridor to the last room with a Dark Iron Agent, and he is not always there.")
enemy("burning-servant", ["embers"], do=("tank", "Pick it up when it appears."), kind="Summoned")
enemy("mekgineer-thermaplugg", ["knock1", "knockall", "bomb"], do=("tank", "Taunt after each Knock Away."), boss=True,
      packs="Six bomb dispensers ring his room, and each has a button on its right side.")
enemy("walking-bomb", [], do=("move", "Send a player to the button."), kind="Summoned",
      plain="A dispenser sends it at the group during the Thermaplugg fight.")
# friends
enemy("blastmaster-emi-shortfuse", [], kind="Friendly", plain="Her event brings the trogg waves, then Grubbis and Chomper.")
enemy("kernobee", [], kind="Friendly", plain="He stands among the troggs and gives the escort quest A Fine Mess.")

# Kill order for the skull mark, judged inside a section against the pulls that section really holds.
# Three: it calls more enemies, or it makes every machine beside it stronger and dies fast. Two: it hurts the whole
# group at once. One: it is worse than the plain melee beside it. Slimes come one at a time, so only the Horror
# carries a mark, for the times a walker joins. Bosses carry none.
SKULLS = {
    "alarm-a-bomb-2600": (3, "It dies first, because an alarm bot calls more enemies."),
    "irradiated-pillager": (2, "It dies before the other troggs, because it casts."),
    "caverndeep-reaver": (1, "It dies before the Burrowers, because its swings hit two players."),
    "irradiated-horror": (1, "It dies first if a second slime walks in, because Chain Burn eats mana."),
    "mobile-alert-system": (3, "It dies first, because it calls more enemies."),
    "leprous-technician": (3, "It dies first, because it is not elite and it speeds up every machine."),
    "leprous-machinesmith": (3, "It dies first, because it is not elite and it speeds up every machine."),
    "mechano-flamewalker": (2, "It dies after the gnomes, because Fire Nova burns the whole group."),
    "mechano-frostwalker": (2, "It dies after the gnomes, because Ice Blast freezes the group."),
    "peacekeeper-security-suit": (1, "It dies before the plain machines, because Pacify stops your attacks."),
    "leprous-defender": (1, "It dies before the Sentry beside it, because it shoots the group."),
    "dark-iron-agent": (3, "It dies first, because it hits hardest and plants mines."),
    "arcane-nullifier-x-21": (2, "It dies after the Agents, because it cleans your debuffs off them."),
    "mechanized-guardian": (1, "It dies last, because its net holds only one player."),
}
for e in E:
    if e["slug"] in SKULLS:
        e["skull"], e["why"] = SKULLS[e["slug"]]
assert not set(SKULLS) - {e["slug"] for e in E}

# Pulls: [label, [[slug, count], ...]]. The page orders each pull by skulls. Make-ups and counts are the Classic spawn
# table's; where a spawn point holds one of two enemies, the pull names the one with more to say.
GROUPS = [
    {"name": "Trogg tunnels", "note": "Troggs fill the first tunnels, and the Grubbis event is at their far end.",
     "pulls": [["Most pulls, one to three in any mix", [["irradiated-pillager", 1], ["caverndeep-reaver", 1], ["caverndeep-burrower", 1]]],
               ["With the alarm bot", [["alarm-a-bomb-2600", 1], ["irradiated-pillager", 1], ["caverndeep-burrower", 1]]],
               ["Alone, on a walk", [["caverndeep-ambusher", 1]]],
               ["The event's end", [["chomper", 1], ["grubbis", 1]]]],
     "slugs": ["alarm-a-bomb-2600", "irradiated-pillager", "caverndeep-reaver", "caverndeep-burrower", "caverndeep-ambusher",
               "chomper", "grubbis"]},
    {"name": "Hall of Gears", "note": "Slimes stand and walk one at a time on the lower floor.",
     "pulls": [["One at a time", [["irradiated-horror", 1]]], ["The boss walks among them", [["viscous-fallout", 1]]]],
     "slugs": ["irradiated-horror", "irradiated-slime", "corrosive-lurker", "viscous-fallout"]},
    {"name": "Leper workshops", "note": "Gnomes work at benches beside their machines. Bleeds do nothing to a machine.",
     "pulls": [["A bench", [["leprous-technician", 1], ["mechanized-sentry", 1], ["leprous-assistant", 4]]],
               ["A big bench", [["leprous-machinesmith", 2], ["mechano-flamewalker", 1], ["mechanized-sentry", 1], ["leprous-assistant", 4]]],
               ["A tank and its crew", [["leprous-technician", 2], ["mechano-tank", 1]]],
               ["A smith and a walker", [["leprous-machinesmith", 1], ["mechano-frostwalker", 1]]],
               ["A guard post", [["leprous-defender", 1], ["mechanized-sentry", 1]]],
               ["Alone, on a walk", [["mobile-alert-system", 1]]],
               ["Alone, on a walk", [["peacekeeper-security-suit", 1]]]],
     "slugs": ["mobile-alert-system", "leprous-technician", "leprous-machinesmith", "mechano-flamewalker", "mechano-frostwalker",
               "peacekeeper-security-suit", "leprous-defender", "mechano-tank", "mechanized-sentry", "leprous-assistant",
               "electrocutioner-6000", "crowd-pummeler-9-60"]},
    {"name": "Dark Iron halls", "note": "Dark Iron dwarves and their machines hold the way to Thermaplugg.",
     "pulls": [["Three Agents", [["dark-iron-agent", 3]]],
               ["Agents and a machine", [["dark-iron-agent", 2], ["arcane-nullifier-x-21", 1]]],
               ["Two machines and an Agent", [["dark-iron-agent", 1], ["arcane-nullifier-x-21", 1], ["mechanized-guardian", 1]]],
               ["One room near the end", [["leprous-machinesmith", 5], ["arcane-nullifier-x-21", 1], ["mechanized-guardian", 1]]],
               ["The rare boss, on a walk", [["dark-iron-ambassador", 1], ["dark-iron-agent", 1]]]],
     "slugs": ["dark-iron-agent", "arcane-nullifier-x-21", "mechanized-guardian", "dark-iron-ambassador", "burning-servant",
               "mekgineer-thermaplugg", "walking-bomb"]},
    {"name": "Friends", "slugs": ["blastmaster-emi-shortfuse", "kernobee"]},
]
have = {e["slug"] for e in E}
assert not {s for g in GROUPS for s in g["slugs"]} ^ have
assert not {s for g in GROUPS for p in g.get("pulls", []) for s, _ in p[1]} - have
for g in GROUPS:
    g["pulls"] = [{"label": l, "who": w} for l, w in g.get("pulls", [])]

# What he rolls need on: gear_sources.py and fdb_dquests.py against the gear Scribe saved on 2026-11-28 22:23, level 32,
# ForeverDB file of 2026-11-28. No drop beats a worn piece. One quest reward does. Points are in work/gno/ledger.md.
NEEDS = [
    {"item": 9625, "name": "Dual Reinforced Leggings", "icon": 134583, "slot": "Legs", "from": "mekgineer-thermaplugg",
     "where": "pick it as the reward of The Grand Betrayal", "odds": "Sure", "label": "Quest reward"},
]

data = {"dungeon": {"name": "Gnomeregan"}, "assets": "gno/", "layout": "rows", "enemies": E, "groups": GROUPS, "needs": NEEDS,
        "needTitle": "Gear for you",
        "needNote": "No drop in here beats what you wear, so roll greed on all of it. One quest reward is better than your legs.",
        "kinds": KINDS,
        "skullNote": "Skulls are the kill order inside a pull. More skulls die first."}
out = R / "site/data/gnomeregan.json"
json.dump(data, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
ip = R / "site/data/index.json"
idx = [r for r in json.load(open(ip, encoding="utf-8")) if r["d"] != "gnomeregan"]
idx.append({"d": "gnomeregan", "name": "Gnomeregan", "short": "Gnomer"})
json.dump(idx, open(ip, "w", encoding="utf-8"), indent=1)
print("enemies", len(E), "->", out)
print("roster without a card:", [s for s in seed if s not in have])
