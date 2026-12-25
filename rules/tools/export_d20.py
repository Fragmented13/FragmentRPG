"""Writes the data files of the game's rules from the reference model, so that dev.fragment.rpg.rules reads the
model's own numbers: rules.json (the numbers of rules_d20's D, those of rules_v0's K that the d20 rules still
read, and the numbers the model keeps in its code), skills.json, classes.json (heroes and allies) and
creatures.json (enemies) and cards.json (rules/content/cards.json as it is, Dec 16), all under src/main/resources/rpg (until 0.1.34, when rules v0.3's Java package went and
the d20 rules took its name: src/main/resources/rpg/d20).

    python3 rules/tools/export_d20.py        from the repository's root; run it again whenever rules_d20.py changes
    python3 rules/tools/export_d20.py --check    writes nothing: exit 1 if the committed files are not what it would write

The Java rules play the rules as taken on 2026-12-11, with what was taken since (his ladder and the Onrush declared
first, Dec 12; the bar's four skills, Dec 12; styles, Dec 13): the model's switches for drafts that were measured and
left out (HELD below) have no twin in Java, and this script fails if one of them no longer has the value Java assumes.
A field left out of a skill takes the default S() gives it in the model."""
import copy
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M
import rules_v0 as R

HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "main", "resources", "rpg")
CHECK = "--check" in sys.argv[1:]
OUT = tempfile.mkdtemp(prefix="export_d20_") if CHECK else HOME
FILES = ("rules.json", "skills.json", "classes.json", "creatures.json", "cards.json", "play.json", "road.json", "events.json", "growth.json", "foes.json",
         "things.json", "base.json")
# what the d20 rules still read of rules_v0's K
FROM_K = """HERO_BASE ALLY_BASE ENEMY_BASE PER_LEVEL ENEMY_PER_LEVEL HP_BASE HP_PER_VIT STAT_BASE MANA_PER_SPI FLOW_BASE
FLOW_PER_SPI CRITPOW_BASE CRITPOW_PER_MIGHT START_MANA STRIKE_FLOW GUARD_FLOW STRIKE_MAGIC SIG_PER_ACTION SIG_PER_HIT
BURN_MULT PAYOFF RALLY STEADY_TURNS TRAIT_OUT TRAIT_IN HERO_TRAIT_EVERY ALLY_TRAIT_EVERY ACT_STEP TIER TIER_STEP
MAX_ROUNDS GEAR_LAG GETUP POTION POTIONS_START POTIONS_MAX POTION_BUY QUICK_BELOW DRINK_BELOW DRINK_KEEP
SEC_PARTY_ACTION SEC_ENEMY_ACTION MIN_CAMP MIN_LEVELUP REPEAT SEC_REPEAT MIN_BREATHER SLIP""".split()
# switches of the model with no twin in Java, and the value Java's one path stands for
HELD = dict(AIM_BACK=1, STAGGER_SOFT=1, SPEED_FIXED=1, ONE_ROLL=1, RAISE=0.0, LEVEL_AT=0, ON_RAISES=0,
            ONRUSH_BEFORE=1,        # the Onrush declared before the first action (Dec 12): Java plays that path alone
            JUG_DMG=0,              # the Juggernaut's second draft (a share more on his next blow): measured, not taken
            RANKS=0,                # styles that grow (Dec 13): a draft, set aside
            UPGRADES=0)             # spell upgrades (Dec 13): a proposal Java does not play (TRADES since Dec 16, the
                                    # cards' keys since C2, and the elements' (ELEMENTS, WEAK_MANA, RESIST_DMG, REACT,
                                    # REACT_STRIKE,
                                    # TOPPLE_BOSS, ALLY_ANSWER, DAZZLE_*) and the balance keys (SEATS, SEAT_W, SEAT_STEP,
                                    # FRONT_*, BOSS1, GUARD_SIDE, STRIKE_FLOW_BY) since EJ, and C3's six switches since C4, Dec 16; B1's (OMEN, BLOAT,
                                    # EARTHSPLIT, NUMB_ANY, CHIEF_WILD, AURA) since B2: Java plays them)
# the run's economy (E1, Dec 17; the run lane's spec, items 1 and 3): gold, the trader, the GOLD-time food and potion
# values, the doors that promise (DOORS=2), the road behind EVENTS and the act's die are in the model alone until a
# Java step ports them. DOORS itself stays exported (1, today's doors); its value 2 is the model's only
HELD.update(GOLD=0, PAY_SPLIT=1, PAY_FIGHT=12, PAY_ELITE=24, PAY_MINI=36, PAY_BOSS=48, PAY_TRAP=12, P_POTION=25, P_FOOD=40,
            P_REROLL=30, GOLD_FREE_POTIONS=0, GOLD_FOOD_START=1, GOLD_FOOD_MINI=0, P_POT_WANT=3, P_FOOD_WANT=2,
            P_REROLL_BUY=1, DOOR_W2=dict(fight=40, elite=15, road=20, trader=7, shrine=9, trap=9),
            DOOR_PAY_W=dict(gold=70, food=15, potion=15), DOOR_THREE=(3, 7), DOOR_PITY=5, EVENTS=0,
            SHRINE2_HEAL=1.0 / 3, MIN_ROOM=0.5, ACT_DIE=0)
# events on the road (E2, Dec 17): the keys below and rules/content/events.json are the model's alone (the file is not
# copied to the Java data) until a Java step ports the road's events
HELD.update(EV_RECENT=0.25, HELP_DIE=4, EV_STATUS_TURNS=2)
# growth, the second version (Dec 21; rules/growth.py): Java plays it (rules.growth) while GROWTH is 2; growth.json is
# rules/content/growth.json as it is
# the enemies of three lands (Dec 21; rules/foes.py): Java plays them (rules.foes) while FOES is 2; foes.json is
# rules/content/foes.json as it is
# what a won fight leaves (Dec 25; rules/things.py): Java plays it (rules.growth.Treasure) while THINGS is 1; things.json is
# rules/content/things.json as it is
assert M.D["DOORS"] in (0, 1), "the Java rules play today's doors (DOORS 1) or none; DOORS=2 is the model's alone"
# numbers that only those switches read (START: a hero starts a run in a style; the Java rules take that from the
# game, Run.startIn, and not from rules.json)
UNREAD = {"RAISE_USES", "P_LEVEL", "START"}     # AURA_FROM and P_WITCH: read since B2 (AURA)
# numbers the models have in their code and not in D or K
IN_CODE = dict(
    ACTS=3, ACT_STAGES=9, MINI_AT=5, BOSS_AT=9,     # rules_v0.plan(): 27 stages, pos 5 and pos 9
    ACT_LEVELS=5, LEVEL_EVERY=2,                    # plan(): 5 * (act - 1) + 1 + (pos - 1) // 2
    NORMAL_COUNT=[3, 4, 4], ESCORTS=2,              # encounter(): 3 if act == 1 else 4; two beside a mini-boss or a boss
    REVIVE_HP=0.3,                                  # act(): a revived member stands at this share of health
    HURT_BELOW=0.7,                                 # choose_intent(): "hurt" means an ally under this share of health
)
# The elements (E1, Dec 16): every tag the model has is written; the Java rules read all six (Skill.Element), and
# Dice.staysDown keeps a Zombie down for fire and light alone, as the model's stays_down
DEFAULTS = dict(R.S(""), **M.FIELDS)     # rules_v0's S() and the d20 model's own fields (rules_d20.FIELDS)
TIMED = ("shield", "cover", "taunt", "bulwark", "bastion", "rally", "mark", "chant", "anthem")     # mark: the Ranger's Quarry (R2); chant: the witch's (B1); anthem: the Skald's (S2)
USES_MULT = ("attack", "heal", "shield", "bulwark", "cover", "bastion", "revive")


def rows(items):
    return "[\n" + ",\n".join(" " + json.dumps(i) for i in items) + "\n]\n"


def write(name, text):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(text)


def skill(s):
    d = dict(name=s["name"], cost=s["cost"])
    if s["kind"] != "attack":
        d["kind"] = s["kind"]
    if s["stat"] != "power":
        d["stat"] = s["stat"]
    if s["kind"] in USES_MULT:
        d["mult"] = s["mult"]
    if s["target"] != "one":
        d["target"] = s["target"]
    if s["kw"]:
        d.update(kw=s["kw"], chance=s["chance"])
    if s["kw"] or s["kind"] in TIMED:
        d["turns"] = s["turns"]
    for key in ("payoff", "aim"):
        if s[key]:
            d[key] = s[key]
    seen = dict(s)
    for key, default in M.FIELDS.items():          # the d20 model's own fields, where a skill has one
        if seen[key] != default:
            d[key] = seen[key]
    back = dict(DEFAULTS, **d)                      # what a reader with the defaults gets must be the model's skill
    assert back == seen, (back, seen)
    return d


def unit(name, t, seat=None, extra=None, enemy=False):
    d = dict(name=name)
    if seat:
        d["seat"] = seat
    d.update(w=list(t["w"]), resolve=t["resolve"])
    for key in ("threat", "sig", "drop", "heals"):
        if key in t:
            d[key] = t[key]
    armour, ward, rank, speed = M.NUM[name]
    d.update(armour=armour, ward=ward, rank=rank, speed=M.ENEMY_SPEED.get(name, speed) if enemy else speed)
    if "kit" in t:
        d["kit"] = [dict(level=lv, skill=n) for lv, n in t["kit"]]
    if enemy:
        d["ai"] = [dict(move=m, weight=wt, **({"when": c} if c else {})) for m, wt, c in M.AI[name]]
        if t.get("undead"):
            d["undead"] = True
        if t.get("trick"):
            d["trick"] = t["trick"]
        if t.get("weak"):                           # E2: what it is weak to and resists, read with ELEMENTS
            d["weak"] = list(t["weak"])
        if t.get("resist"):
            d["resist"] = list(t["resist"])
    d.update(extra or {})
    return d


for key, val in HELD.items():
    assert M.D[key] == val, "the Java rules stand for %s=%r, and the model now has %r" % (key, val, M.D[key])
assert not any(M.D["START"].values()), "the Java rules start no hero in a style"
assert M.D["JUG_ARMOUR"] >= 1, "the Java rules play the Juggernaut's Armour (Angel, Dec 13); 0 is the model's first draft, d4s"
k = {key: R.K[key] for key in FROM_K}
for key, val in M.D.items():
    if key in HELD or key in UNREAD:
        continue
    assert key not in k, key
    k[key] = [val[d] for d in M.DOORS] if key == "DOOR_W" else val
k.update(IN_CODE)
write("rules.json", "{\n" + ",\n".join(" %s: %s" % (json.dumps(key), json.dumps(val)) for key, val in k.items()) + "\n}\n")
write("skills.json", rows([skill(s) for s in M.SK.values()]))     # the Skald's six too (S2): Java reads them, behind SKALD     # the Ranger's six too (R2), and B1's three (B2): Java reads them
def trade(tr):
    """A subclass's price (TRADE, played under TRADES=1): kit changes, what it gives up, its modifiers."""
    d = {}
    for key in ("lose", "early"):
        if tr.get(key):
            d[key] = tr[key]
    if "react" in tr:
        assert tr["react"] is None, tr
        d["noReaction"] = True
    if "power" in tr:
        assert tr["power"] is None, tr
        d["noPower"] = True
    for key in ("mods", "worn"):
        if tr.get(key):
            for m in tr[key]:
                assert set(m) - {"key"} <= {"add", "mul", "set"} and len(m) == 2, m      # Java's Mod: one of the three
            d[key] = [dict(m) for m in tr[key]]
    assert set(tr) <= {"lose", "early", "react", "power", "mods", "worn"}, tr
    return d


heroes = [unit(n, t, "hero", dict(power=M.POWER[n], reaction=M.REACT[n][0], letsGo=list(M.LETS_GO.get(n, ())),
                                  styles=list(M.STYLE_OF.get(n, ())),
                                  trades={st: trade(M.TRADE[st]) for st in M.STYLE_OF.get(n, ()) if st in M.TRADE}))
          for n, t in M.HEROES.items()]
# the Ranger (R2, Dec 17): her class with "needs": "RANGER", which the Java rules read only with RANGER=1 (the model's
# class_t); her Signature is set in the model's hero(), her Strike's reach in STRIKE_REACH
heroes.append(unit("Ranger", dict(M.RANGER_T, sig="Skyfall"), "hero", dict(
    power=M.POWER["Ranger"], reaction=M.REACT["Ranger"][0], letsGo=list(M.LETS_GO["Ranger"]), styles=[], trades={},
    strikeReach=M.STRIKE_REACH["Ranger"], needs="RANGER")))
# the Skald (S2): her class with "needs": "SKALD", which the Java rules read only with SKALD=1 (the model's class_t);
# her Signature is set in the model's hero()
heroes.append(unit("Skald", dict(M.SKALD_T, sig="Anthem"), "hero", dict(
    power=M.POWER["Skald"], reaction=M.REACT["Skald"][0], letsGo=list(M.LETS_GO["Skald"]), styles=[], trades={},
    needs="SKALD")))
allies = [unit(n, t, "ally", dict(trick=t["trick"]) if t.get("trick") else None) for n, t in M.ALLIES.items()]
write("classes.json", rows(heroes + allies))
# encounter(): the pool of normal enemies in the model's order, the witch from stage 4, one mini-boss and one boss
ROLE = {n: dict(role="normal") for n in M.POOL}
ROLE["Trork Doctor Witch"] = dict(role="normal", fromStage=4)
ROLE["Aberrant Brute"] = dict(role="mini")
ROLE["Trork Chieftain"] = dict(role="boss")
assert list(M.ENEMIES)[:5] == M.POOL and set(ROLE) == set(M.ENEMIES)
# the cards (Dec 16): rules/content/cards.json, copied as it is; both sides read that one file. A class whose cards the
# Java rules cannot read yet (CARDS_HELD) has its cards and evolutions left out of the copy: the Ranger's pool (C5,
# Dec 17) is in the model alone until C6 ports its verb (edge), its conditions (tgt_aims, follow, tgt_quarry) and its
# switch (KILL_FREE); C6 empties this list, and the copy is then the file itself again. The file is kept in
# json.dumps(indent=1)'s own form, so that the copy without those rows is byte for byte what it would be had they
# never been written.
CARDS_HELD = ()                     # (C6, Dec 17) Java reads the Ranger's pool: nothing is held
with open(M.CARD_FILE, encoding="utf-8") as f:
    card_text = f.read()
card_data = json.loads(card_text)
assert json.dumps(card_data, indent=1) + "\n" == card_text, "rules/content/cards.json is not in json.dumps(indent=1)'s form"
if CARDS_HELD:
    card_data["cards"] = [c for c in card_data["cards"] if c["cls"] not in CARDS_HELD]
    card_data["evolutions"] = [e for e in card_data["evolutions"] if e["cls"] not in CARDS_HELD]
    card_text = json.dumps(card_data, indent=1) + "\n"
write("cards.json", card_text)
with open(M.G.FILE, encoding="utf-8") as f:       # growth's content (Dec 21), copied as it is: both sides read that one file
    write("growth.json", f.read())
with open(M.F.FILE, encoding="utf-8") as f:       # the lands' creatures (Dec 21), copied as they are
    write("foes.json", f.read())
with open(M.T.FILE, encoding="utf-8") as f:
    write("things.json", f.read())
import road_d20                         # noqa: E402  (it binds the base, which reads and checks its file)
with open(road_d20.B.FILE, encoding="utf-8") as f:     # the base of operations (Dec 25), copied as it is
    write("base.json", f.read())
write("creatures.json", rows([unit(n, t, extra=ROLE[n], enemy=True) for n, t in M.ENEMIES.items()]))
# the set the game plays (Dec 16): the model's SETS[PLAY], its keys as setting() takes them (KIND.key for an enemy
# kind's number); Java's Rules.play() lays it over the defaults, which every test and fixture still uses
# switches: a part of the game a word turns on or off (/rpg rules foes on): the numbers of its set that differ from play's, and the
# same as play has them; before: play070, which the older fixtures are made on


def as_laid(key):
    """The number behind a key of setting(), as it stands."""
    head, _, tail = key.partition(".")
    return M.D[head][tail] if tail else M.D[key]


was, ks = copy.deepcopy(dict(M.D)), copy.deepcopy(dict(M.K))
M.setting("SET", M.PLAY)
on = {k: v for k, v in M.SETS[M.FOES_SET].items() if k not in M.SETS[M.PLAY] or v != M.SETS[M.PLAY][k]}
off = {k: as_laid(k) for k in on}
for now, then in ((M.D, was), (M.K, ks)):
    now.clear()
    now.update(then)
write("play.json", json.dumps({"set": M.PLAY, "keys": M.SETS[M.PLAY], "switches": {"foes": {"on": on, "off": off}}, "before": M.SETS[M.BEFORE]}, indent=1) + "\n")
# the journey (Dec 21): its content as it is, and the events' "road" list, which is all of that file the Java rules play
with open(os.path.join(os.path.dirname(M.CARD_FILE), "road.json"), encoding="utf-8") as f:
    write("road.json", f.read())
write("events.json", json.dumps({"version": M.EVENT_DATA["version"], "note": "The road list of rules/content/events.json, written by export_d20.py",
                                 "events": M.EVENT_DATA["road"]}, indent=1) + "\n")
if CHECK:
    stale = []
    for n in FILES:
        with open(os.path.join(OUT, n), encoding="utf-8") as new, open(os.path.join(HOME, n), encoding="utf-8") as old:
            if new.read() != old.read():
                stale.append(n)
    if stale:
        print("NOT CURRENT: the model would write another", ", ".join(stale), "(run rules/tools/export_d20.py and commit)")
        sys.exit(1)
    print("the data files are what the model writes:", ", ".join(FILES))
else:
    print("wrote", ", ".join(sorted(n for n in os.listdir(OUT) if n in FILES)), "from the model:", M.VERSION)
