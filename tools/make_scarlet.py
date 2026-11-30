"""Write site/data/scarlet.json and add it to site/data/index.json.  python -I make_scarlet.py
Scarlet Monastery, the Graveyard and Library wings only, in the "rows" layout that Gnomeregan introduced.
Ability lines are worded from the live client's spell rows in work/sm/spells_live.json. Pulls come from the Classic
spawn table (work/sm/classic_spawns.json). work/sm/ledger.md names the source of each fact.
"""
import json
from pathlib import Path

R = Path("C:/Users/joshu/wow-atlas")
seed = {r["slug"]: r for r in json.load(open(R / "work/sm/roster_seed.json"))}
LIVE = json.load(open(R / "work/sm/spells_live.json", encoding="utf-8"))
RANK = {r["id"]: r["classification"] for r in json.load(open(R / "work/sm/wh/zone_npcs.json", encoding="utf-8"))}


def ab(spell, line, name=None):
    s = LIVE[str(spell)]
    return {"name": name or s["name"], "icon": s["icon"], "line": line, "spell": spell}


A = {
    # Graveyard, the cells
    "immolate": ab(9275, "burns its target for 21 seconds, and a magic dispel removes it."),
    "sleep": ab(1090, "is a short cast that puts a player to sleep until damage wakes them."),
    "sbolt": ab(9613, "is a 3-second cast that hits one player."),
    "swpain": ab(2767, "hurts its target every 3 seconds for 18 seconds, and a magic dispel removes it."),
    "immolate2": ab(9034, "burns his target for 21 seconds, and a magic dispel removes it."),
    # Graveyard, the graves
    "veil": ab(7068, "is a short cast, and the curse cuts a player's healing by three quarters."),
    "summon": ab(8986, "is a 2-second cast that calls a copy of itself for a minute."),
    "cleave": ab(15496, "hits his target and the player nearest to them."),
    "cloud": ab(3815, "hurts players within 8 yards every 5 seconds."),
    "weakness": ab(21007, "lowers the physical damage of players within 30 yards for 2 minutes. It is a curse."),
    "grave": ab(5137, "is a 2-second cast, and the curse hits its target a minute later."),
    "terrify": ab(7399, "makes one player run in fear for 4 seconds."),
    "siphon": ab(9373, "drains his target and the player nearest to them for 12 seconds and heals him."),
    "fshock": ab(8053, "burns his target at once and for 12 seconds more."),
    "fspike": ab(8814, "is a 3-second cast that sets a patch of ground on fire for 9 seconds."),
    "fnova": ab(12470, "burns every player within 10 yards of him."),
    # Library, the hound halls
    "hoj": ab(5589, "stuns its target for 5 seconds, and a magic dispel ends it."),
    "cstrike": ab(14517, "makes its target take more Holy damage, and it stacks five times."),
    "heal": ab(6063, "is a 3-second cast that heals an ally."),
    "smite": ab(9734, "is a 2.5-second cast that hits one player from up to 40 yards."),
    "shoot": ab(6660, "hits one player from range."),
    "exshot": ab(7896, "is a 1-second cast that burns its target and the players beside them."),
    "bloodlust": ab(6742, "speeds an ally's attacks by 30 percent for 30 seconds, and a magic dispel strips it."),
    "bshout": ab(6192, "makes him and his hounds hit harder."),
    # Library, the book halls
    "pws": ab(6066, "puts a shield on an ally for 30 seconds, and a magic dispel strips it."),
    "renew": ab(8362, "is a 2-second cast that heals an ally for 20 seconds."),
    "manaburn": ab(8131, "is a 3-second cast that burns a player's mana and hurts them for it."),
    "fireball": ab(9053, "is a 3-second cast that hits one player from up to 40 yards."),
    "kick": ab(11978, "stops a player's spell and locks it out for 6 seconds."),
    "thrash": ab(3391, "gives it two extra swings."),
    "silence": ab(8988, "is a 1.5-second cast that stops nearby players from casting for 10 seconds."),
    "aexp": ab(9433, "hits every player within 10 yards of him."),
    "deton": ab(9435, "is a 5-second cast that hits every player in sight within 30 yards."),
    "bubble": ab(9438, "makes him immune to everything for 8 seconds while he casts Detonation."),
    "poly": ab(13323, "is a 1.5-second cast that turns one player into a sheep for up to 20 seconds."),
}

E = []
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


RARE = "He is not always there. One of three rares can stand among the graves."
# Graveyard, the cells
enemy("scarlet-sentry", [], do=("tank", "Pull the two at the door one at a time."), plain="It only swings in melee.")
enemy("scarlet-scryer", ["sleep", "sbolt"], do=("kick", "Interrupt Sleep and Shadow Bolt."), packs="One stands in each cell with Torturers.")
enemy("scarlet-torturer", ["immolate"], do=("last", "Hold them while the Scryer dies."), packs="Two to four stand in each cell.")
enemy("interrogator-vishas", ["swpain", "immolate2"], do=("tank", "Clear the cells around him first."), boss=True,
      packs="A Scryer and a Torturer stand with him, and they die before he does.")
# Graveyard, the graves and the crypt
enemy("anguished-dead", ["veil"], do=("kick", "Interrupt Veil of Shadow."), packs="It stands alone, or with spirits in the crypt.")
enemy("haunting-phantasm", ["summon"], do=("kick", "Interrupt its summon."), packs="It floats alone or beside a rare.")
enemy("illusionary-phantasm", [], do=("kill", "One hit kills a copy."), kind="Summoned", plain="A Haunting Phantasm calls it, and it only swings in melee.")
enemy("unfettered-spirit", [], do=("last", "Gather the three and cleave them."), plain="They come in threes, and they only swing in melee.")
enemy("ironspine", ["cloud", "weakness"], do=("move", "Hold him away from the group."), boss=True, kind="Rare boss", packs=RARE)
enemy("azshir-the-sleepless", ["terrify", "siphon", "grave"], do=("tank", "Clear the graves near him before you pull."), boss=True,
      kind="Rare boss", packs=RARE)
enemy("fallen-champion", ["cleave"], do=("face", "Point him away from the group."), boss=True, kind="Rare boss", packs=RARE)
enemy("bloodmage-thalnos", ["sbolt", "fspike", "fnova", "fshock"], do=("kick", "Interrupt Shadow Bolt."), boss=True,
      packs="He stands alone at the bottom of the crypt.")
# Library, the hound halls
enemy("scarlet-adept", ["heal", "smite"], do=("kick", "Interrupt Heal."))
enemy("scarlet-beastmaster", ["shoot", "exshot"], do=("move", "Pull it around a corner."), packs="A Tracking Hound stands beside each one.")
enemy("scarlet-gallant", ["hoj", "cstrike"], do=("tank", "Expect a 5-second stun."), packs="They stand alone or in pairs, and an Adept joins some.")
enemy("scarlet-tracking-hound", [], do=("last", "Kill it after its handler."), plain="It only bites.")
enemy("houndmaster-loksey", ["bloodlust", "bshout"], do=("tank", "Hold all four, and kill the hounds first."), boss=True,
      packs="Three Tracking Hounds stand with him in his courtyard.")
# Library, the book halls
enemy("scarlet-chaplain", ["pws", "renew"], do=("kill", "Kill it before it shields the rest."))
enemy("scarlet-diviner", ["manaburn", "fireball"], do=("kick", "Interrupt Mana Burn and Fireball."))
enemy("scarlet-monk", ["kick", "thrash"], do=("last", "Hold them while the casters die."))
enemy("arcanist-doan", ["deton", "bubble", "aexp", "silence", "poly"], do=("move", "Leave his room when he casts Detonation."), boss=True,
      packs="He walks his round room alone, and the book for Past Due is on his body.")

# Kill order for the skull mark, judged inside a section against the pulls that section really holds.
# Three: it heals or shields the enemies beside it. Two: it takes a player out of the fight or cuts the healing on
# one. One: it is worse than the plain melee beside it. Bosses carry none.
SKULLS = {
    "scarlet-scryer": (2, "It dies first, because Sleep takes a player out of the fight."),
    "anguished-dead": (2, "It dies before the spirits, because its curse cuts the healing you get."),
    "haunting-phantasm": (1, "It dies before a rare beside it, because it keeps calling copies."),
    "scarlet-adept": (3, "It dies first, because it heals the others."),
    "scarlet-beastmaster": (1, "It dies before its hound, because Exploding Shot burns the group."),
    "scarlet-chaplain": (3, "It dies first, because it shields and heals the others."),
    "scarlet-diviner": (2, "It dies before the Monks, because Mana Burn empties your healer."),
}
for e in E:
    if e["slug"] in SKULLS:
        e["skull"], e["why"] = SKULLS[e["slug"]]
assert not set(SKULLS) - {e["slug"] for e in E}

# Pulls: [label, [[slug, count], ...]]. Make-ups and counts are the Classic spawn table's.
GROUPS = [
    {"name": "Graveyard: the cells",
     "note": "Scarlet humans run when they are nearly dead, so finish each one before it reaches the next cell.",
     "pulls": [["The door, one at a time", [["scarlet-sentry", 1]]],
               ["A cell", [["scarlet-scryer", 1], ["scarlet-torturer", 2]]],
               ["The big cell", [["scarlet-scryer", 1], ["scarlet-torturer", 4]]],
               ["The boss's cell", [["scarlet-scryer", 1], ["scarlet-torturer", 1], ["interrogator-vishas", 1]]]],
     "slugs": ["scarlet-scryer", "scarlet-torturer", "scarlet-sentry", "interrogator-vishas"]},
    {"name": "Graveyard: the graves and the crypt",
     "note": "The dead stand apart among the graves and in mixed packs inside the crypt.",
     "pulls": [["Three spirits", [["unfettered-spirit", 3]]],
               ["Alone", [["anguished-dead", 1]]],
               ["Alone", [["haunting-phantasm", 1]]],
               ["In the crypt", [["anguished-dead", 1], ["unfettered-spirit", 3]]],
               ["A rare and its company", [["haunting-phantasm", 1], ["ironspine", 1]]],
               ["The bottom of the crypt", [["bloodmage-thalnos", 1]]]],
     "slugs": ["anguished-dead", "haunting-phantasm", "illusionary-phantasm", "unfettered-spirit", "ironspine",
               "azshir-the-sleepless", "fallen-champion", "bloodmage-thalnos"]},
    {"name": "Library: the hound halls",
     "note": "Gallants and handlers hold the first halls, and Loksey's courtyard opens off them.",
     "pulls": [["One or two Gallants", [["scarlet-gallant", 2]]],
               ["Gallants with a healer", [["scarlet-adept", 1], ["scarlet-gallant", 2]]],
               ["A handler and a hound", [["scarlet-beastmaster", 1], ["scarlet-tracking-hound", 1]]],
               ["The first hall, if the walkers join", [["scarlet-adept", 2], ["scarlet-beastmaster", 1], ["scarlet-gallant", 1], ["scarlet-tracking-hound", 1]]],
               ["Loksey's courtyard", [["scarlet-tracking-hound", 3], ["houndmaster-loksey", 1]]]],
     "slugs": ["scarlet-adept", "scarlet-beastmaster", "scarlet-gallant", "scarlet-tracking-hound", "houndmaster-loksey"]},
    {"name": "Library: the book halls",
     "note": "Mythology of the Titans lies on the floor to your left in one of the two rooms with benches.",
     "pulls": [["A caster and two Monks", [["scarlet-diviner", 1], ["scarlet-monk", 2]]],
               ["One of each", [["scarlet-chaplain", 1], ["scarlet-diviner", 1], ["scarlet-monk", 1]]],
               ["Two healers", [["scarlet-chaplain", 2], ["scarlet-monk", 1]]],
               ["Two casters", [["scarlet-diviner", 2]]],
               ["The round room", [["arcanist-doan", 1]]]],
     "slugs": ["scarlet-chaplain", "scarlet-diviner", "scarlet-monk", "arcanist-doan"]},
]
have = {e["slug"] for e in E}
assert not {s for g in GROUPS for s in g["slugs"]} ^ have
assert not {s for g in GROUPS for p in g.get("pulls", []) for s, _ in p[1]} - have
for g in GROUPS:
    g["pulls"] = [{"label": l, "who": w} for l, w in g.get("pulls", [])]

# What he rolls need on: gear_sources.py against the gear Scribe saved on 2026-11-29 20:19, level 35, ForeverDB file of
# 2026-11-28 plus dungeon 189 fetched 2026-11-29. Points are in work/sm/ledger.md.
NEEDS = [
    {"item": 7688, "name": "Ironspine's Ribcage", "icon": 132750, "slot": "Chest", "from": "ironspine",
     "where": "Ironspine, a Graveyard rare who is not always there", "odds": "Rare"},
    {"item": 3456, "name": "Dog Whistle", "icon": 132161, "slot": "Trinket", "from": "houndmaster-loksey",
     "where": "Houndmaster Loksey, and it calls a hound to fight for you for 3 minutes", "odds": "5 of 12"},
]

data = {"dungeon": {"name": "Scarlet Monastery"}, "assets": "sm/", "layout": "rows", "enemies": E,
        "groups": GROUPS, "needs": NEEDS, "needTitle": "Roll need",
        "needNote": "Your second trinket slot is empty, so the whistle costs you nothing. No other drop in these two wings beats what you wear.",
        "kinds": KINDS,
        "skullNote": "Skulls are the kill order inside a pull. More skulls die first."}
out = R / "site/data/scarlet.json"
json.dump(data, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
ip = R / "site/data/index.json"
idx = [r for r in json.load(open(ip, encoding="utf-8")) if r["d"] != "scarlet"]
idx.append({"d": "scarlet", "name": "Scarlet Monastery", "short": "SM"})
json.dump(idx, open(ip, "w", encoding="utf-8"), indent=1)
print("enemies", len(E), "->", out)
print("roster without a card:", [s for s in seed if s not in have])
