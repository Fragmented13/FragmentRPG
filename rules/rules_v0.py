#!/usr/bin/env python3
"""Turn-based RPG mod, rules v0.3: the reference model and its simulator.

A design tool, not the plugin: plain rules with no game in them, small enough to read in one sitting. The Java
rules are written from the design doc's rules tab and checked against this file's numbers.

    python3 rules_v0.py fights [n=2000]     each kind of stage at each act's levels: win rate, rounds, minutes
    python3 rules_v0.py runs [n=2000]       whole 27-stage runs with one, two and three fails allowed
                                            (add party names to choose them: coop solo coop-nh solo-nh)
    python3 rules_v0.py met [n=1000]        the fights of those runs as the party meets them: health and potions going in
    python3 rules_v0.py tiers [n=500]       runs cleared at each difficulty tier, by how often the player slips
    python3 rules_v0.py tune [n=200]        whole runs with two fails allowed, for trying a number
    python3 rules_v0.py trace [seed=1]      the first boss fight for four heroes, every action printed

A trailing KEY=value (or KIND.key=value, as in BOSS.hp=5) changes one rule for that call, to try it. The word v0,
v01 or v02 anywhere on the line plays that earlier version of the rules, to compare (what changed is listed at
V02, OLD, V01 and V0 below).

Every random draw comes from SplitMix64 (class Rng), so a port that makes the same draws in the same order plays
the same fight.
"""
import copy
import sys

VERSION = "0.3"
EVENT_AFTER = (1, 3, 7)     # the stages of an act an event on the road follows; a camp follows every other stage
MASK = (1 << 64) - 1
ATTRS = ("might", "mind", "agility", "vitality", "spirit", "luck")

# Every tunable number of the rules. The doc's rules tab lists the same values.
K = dict(
    HERO_BASE=22, ALLY_BASE=21, ENEMY_BASE=18, PER_LEVEL=2, ENEMY_PER_LEVEL=3,   # attribute points
    HP_BASE=30, HP_PER_VIT=6, STAT_BASE=4, SPEED_BASE=2,
    EVA_PER_AGI=0.01, GUARD_PER_VIT=0.75, WARD_PER_SPI=0.75,
    MANA_PER_SPI=8, FLOW_BASE=3, FLOW_PER_SPI=0.5,
    CRIT_BASE=0.03, CRIT_PER_LUCK=0.01, CRITPOW_BASE=1.5, CRITPOW_PER_MIGHT=0.02,
    ACCURACY=1.0, HIT_MIN=0.55, DMG_FLOOR=0.2, VARIANCE=0.1,       # a miss comes only from the target's Evasion
    GUARD_CUT=0.5, START_MANA=0.25,
    STRIKE_FLOW=1.0, GUARD_FLOW=1.0,    # a Strike or a Guard brings this share of Flow on top of the turn's own
    STRIKE_MAGIC=0.6,                   # a Strike uses this share of Magic (against Ward) when that beats Power
    SIG_PER_ACTION=20, SIG_PER_HIT=5,
    BURN_MULT=0.4, CHILL_SPEED=0.7, CHILL_OUT=0.85, BUFFET_CUT=0.5, PAYOFF=1.25, RALLY=1.2,
    KW_PER_POINT=0.02, KW_MIN=0.05, STEADY_TURNS=2,
    TRAIT_OUT=0.06, TRAIT_IN=0.04, HERO_TRAIT_EVERY=2, ALLY_TRAIT_EVERY=3,
    NORMAL=dict(hp=0.8, dmg=1.48), MINIBOSS=dict(hp=2.25, dmg=1.48, resolve=4), BOSS=dict(hp=3.6, dmg=1.52, resolve=6, enrage=0.5),
    ACT_STEP=0.06, COOP_HP=0.06, COOP_DMG=0.12,                        # per act after the first; per hero after the first
    TIER=0, TIER_STEP=0.03,             # a difficulty tier adds this share to every enemy's damage. Tier 0 is the base game
    MAX_ROUNDS=30,
    RHYTHM=1,           # 1: every act has one rhythm, with levels and stops set by a stage's place in its act
    GEAR_LAG=1,         # gear is worth (level - GEAR_LAG) attribute points: at 1, a run starts with no gear
    CAMP_HEAL=1.0, GETUP=0.25,          # a camp's rest heals in full; anyone down gets up at this share after a win
    EVENT_SPRING=0.2, EVENT_HEAL=0.3, EVENT_CACHE=0.2,      # an event's outcomes the model tracks: a spring heals the
                                                            # party, a cache holds a potion (gold and experience: not modelled)
    POTION=0.4, POTIONS_START=0, POTIONS_MAX=5, POTION_BUY=3,   # potions are bought at a camp, this many at most
    POTION_QUICK=1, QUICK_BELOW=0.4,    # 1: a potion does not use the turn. The simulated player sips under this share
    DRINK_BELOW=0.5, DRINK_KEEP=1,      # between fights the weakest member drinks while under this share of health
                                        # and more than DRINK_KEEP potions are left
    # how long things take, for the minutes the simulator reports (they change no fight)
    SEC_PARTY_ACTION=10.0, SEC_ENEMY_ACTION=3.5, MIN_CAMP=1.5, MIN_EVENT=0.5, MIN_LEVELUP=0.33,
    REPEAT=1, SEC_REPEAT=4.0,           # an order repeated on the same target takes one press
    # v0 and v0.1 only: stops by the stage of the run, a breather on the road, a potion every third stage
    CAMP_EVERY=2, BREATHER=0.3, MIN_BREATHER=0.33, POTION_EVERY=0,
    # the simulated player
    SMART=1,            # values set-up (Buffet, Chill, mana) by what it buys later; 0 = v0's flat guesses
    SLIP=0.1,           # the share of its turns on which it slips: the member only Strikes a random enemy.
                        # The base game is tuned for this player, not for one who never slips
    # v0 only: the Focus action
    FOCUS=0, FOCUS_FLOW=2.0, SIG_FOCUS=15,
)

# What v0.3 changed, as the values v0.2 had: its numbers suited a player who never slips.
V02 = dict(SLIP=0.0, NORMAL=dict(hp=0.8, dmg=1.6), MINIBOSS=dict(hp=2.25, dmg=1.6, resolve=4),
           BOSS=dict(hp=3.6, dmg=1.62, resolve=6, enrage=0.5))
# What v0.2 changed, as the values v0 and v0.1 had. Why, in the doc's rules tab.
OLD = dict(SLIP=0.0, RHYTHM=0, GEAR_LAG=0, POTIONS_START=2, POTIONS_MAX=3, POTION_BUY=0, POTION_EVERY=3, POTION_QUICK=0,
           DRINK_BELOW=0.0, REPEAT=0, CAMP_HEAL=0.5)
OLD_SKILLS = {"Mend": dict(mult=1.8), "Circle": dict(mult=0.9), "Soothe": dict(mult=1.5)}
V01 = dict(
    OLD,
    NORMAL=dict(hp=0.8, dmg=1.64), MINIBOSS=dict(hp=2.25, dmg=1.64, resolve=4), BOSS=dict(hp=3.6, dmg=1.55, resolve=6, enrage=0.5),
    COOP_DMG=0.10,
)
# What v0.1 changed, as the values v0 had.
V0 = dict(
    OLD,
    START_MANA=0.5, FLOW_PER_SPI=0.75, STRIKE_FLOW=0.0, GUARD_FLOW=0.0, STRIKE_MAGIC=0.0, FOCUS=1,   # mana never ran short
    ACCURACY=0.95, CHILL_OUT=1.0,
    NORMAL=dict(hp=0.85, dmg=1.7), MINIBOSS=dict(hp=2.4, dmg=1.7, resolve=4), BOSS=dict(hp=4.5, dmg=1.5, resolve=6, enrage=0.5),
    COOP_DMG=0.08, CAMP_EVERY=1, CAMP_HEAL=0.3, MIN_CAMP=1.25, SMART=0,
)
V0_SKILLS = {"Cleave": dict(mult=0.7), "Slam": dict(kw=None, chance=0.0)}


def use_v0():
    K.update(copy.deepcopy(V0))
    for name, fields in list(OLD_SKILLS.items()) + list(V0_SKILLS.items()):
        SK[name].update(fields)


def use_v01():
    K.update(copy.deepcopy(V01))
    for name, fields in OLD_SKILLS.items():
        SK[name].update(fields)


def use_v02():
    K.update(copy.deepcopy(V02))


class Rng:
    """SplitMix64. unit() is a double in [0, 1) from the top 53 bits."""

    def __init__(self, seed):
        self.s = seed & MASK

    def next(self):
        self.s = (self.s + 0x9E3779B97F4A7C15) & MASK
        z = self.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
        return z ^ (z >> 31)

    def unit(self):
        return (self.next() >> 11) / 9007199254740992.0

    def pick(self, weights):
        r = self.unit() * sum(weights)
        for i, w in enumerate(weights):
            r -= w
            if r < 0:
                return i
        return len(weights) - 1


def S(name, cost=0, kind="attack", stat="power", mult=1.0, target="one", kw=None, chance=0.0, turns=2, payoff=None, aim=None):
    return dict(name=name, cost=cost, kind=kind, stat=stat, mult=mult, target=target, kw=kw, chance=chance, turns=turns,
                payoff=payoff, aim=aim)


SK = {s["name"]: s for s in [
    S("Strike"),
    # mage
    S("Fireball", 10, stat="magic", mult=1.6, kw="burn", chance=0.35),
    S("Explosion", 16, stat="magic", mult=0.8, target="all", kw="burn", chance=0.45),
    S("Frost Bolt", 12, stat="magic", mult=1.4, kw="chill", chance=0.7),
    S("Lava Wave", 22, stat="magic", mult=0.7, target="all", kw="burn", chance=1.0, turns=3),
    S("Earth Armor", 14, kind="shield", stat="magic", mult=2.0, target="ally", turns=3),
    S("Black Hole", 30, stat="magic", mult=1.2, target="all", kw="buffet", chance=0.8, payoff="burn"),
    S("Inferno", 0, stat="magic", mult=1.6, target="all", kw="burn", chance=1.0),
    # warrior
    S("Heavy Blow", 6, mult=1.8, payoff="buffet"),
    S("Cleave", 9, mult=0.9, target="all"),
    S("Shatter", 8, mult=1.3, kw="stagger", chance=0.35),
    S("Rally", 8, kind="rally", target="allies", turns=2),
    S("Sunder", 10, mult=1.5, kw="buffet", chance=0.6),
    S("Execute", 0, mult=3.2),
    # healer
    S("Mend", 10, kind="heal", stat="magic", mult=1.2, target="ally"),
    S("Smite", 8, stat="magic", mult=1.3, payoff="burn"),
    S("Circle", 18, kind="heal", stat="magic", mult=0.6, target="allies"),
    S("Ward", 12, kind="shield", stat="magic", mult=1.6, target="ally", turns=3),
    S("Sanctuary", 14, kind="cover", mult=0.25, target="allies", turns=2),
    S("Revival", 0, kind="revive", stat="magic", mult=1.6, target="allies"),
    # tank
    S("Shield Bash", 6, mult=1.0, kw="stagger", chance=0.3),
    S("Taunt", 6, kind="taunt", target="self", turns=2),
    S("Bulwark", 8, kind="bulwark", mult=0.4, target="self", turns=2),
    S("Slam", 10, mult=0.6, target="all", kw="stagger", chance=0.2),
    S("Hold the Line", 12, kind="cover", mult=0.35, target="allies", turns=1),
    S("Bastion", 0, kind="bastion", mult=0.5, target="allies", turns=1),
    # allies: creatures in a party seat
    S("Maul", 6, mult=1.6, payoff="chill"),
    S("Roar", 6, kind="taunt", target="self", turns=1),
    S("Rend", 5, mult=1.4),
    S("Gust", 8, stat="magic", mult=1.1, kw="buffet", chance=0.4),
    S("Soothe", 10, kind="heal", stat="magic", mult=1.0, target="ally"),
    # enemy moves (enemies pay no mana)
    S("Bite"),
    S("Heavy Swing", mult=1.6),
    S("Shot", mult=1.2, aim="weak"),
    S("Hex", stat="magic", mult=1.2, kw="chill", chance=0.5),
    S("Dark Mend", kind="heal", stat="magic", mult=1.6, target="ally"),
    S("Howl", kind="rally", target="allies", turns=2),
    S("Sweep", mult=0.9, target="all"),
    S("Crush", mult=2.0),
]}

# weights: might, mind, agility, vitality, spirit, luck
HEROES = {
    "Mage": dict(w=(1, 7, 3, 3, 6, 2), resolve=2, threat=1.0, sig="Inferno", drop={"Explosion": "Fireball"},
                 kit=[(1, "Strike"), (1, "Fireball"), (3, "Frost Bolt"), (5, "Explosion"), (7, "Lava Wave"), (9, "Earth Armor"),
                      (11, "Black Hole")]),
    "Warrior": dict(w=(7, 1, 4, 5, 2, 3), resolve=4, threat=2.0, sig="Execute",
                    kit=[(1, "Strike"), (1, "Heavy Blow"), (3, "Cleave"), (5, "Shatter"), (7, "Rally"), (9, "Sunder")]),
    "Healer": dict(w=(1, 6, 3, 4, 7, 1), resolve=4, threat=1.0, sig="Revival",
                   kit=[(1, "Strike"), (1, "Mend"), (3, "Smite"), (5, "Circle"), (7, "Ward"), (9, "Sanctuary")]),
    "Tank": dict(w=(4, 1, 2, 9, 4, 2), resolve=6, threat=3.0, sig="Bastion",
                 kit=[(1, "Strike"), (1, "Shield Bash"), (3, "Taunt"), (5, "Bulwark"), (7, "Slam"), (9, "Hold the Line")]),
}
ALLIES = {
    "Bear": dict(w=(5, 0, 2, 9, 2, 2), resolve=5, threat=3.0, kit=[(1, "Strike"), (1, "Maul"), (2, "Roar"), (4, "Bulwark")]),
    "Wolf": dict(w=(7, 0, 7, 3, 1, 2), resolve=3, threat=1.5, kit=[(1, "Strike"), (1, "Rend"), (4, "Rally")]),
    "Owl": dict(w=(0, 6, 4, 3, 6, 1), resolve=3, threat=1.0, kit=[(1, "Strike"), (1, "Soothe"), (4, "Circle"), (6, "Gust")]),
}
# ai: (move, weight, condition). "hurt": only while an ally is under 70% health. "once": once a fight.
ENEMIES = {
    "Zombie": dict(w=(6, 0, 2, 8, 2, 2), resolve=3, ai=[("Bite", 1, None)]),
    "Ghoul": dict(w=(6, 0, 7, 4, 1, 2), resolve=2, ai=[("Bite", 2, None), ("Rend", 1, None)]),
    "Wolf": dict(w=(7, 0, 7, 3, 1, 2), resolve=2, ai=[("Bite", 3, None), ("Howl", 1, "once")]),
    "Skeleton Archer": dict(w=(7, 0, 5, 4, 1, 3), resolve=2, ai=[("Shot", 1, None)]),
    "Trork Warrior": dict(w=(7, 0, 3, 7, 1, 2), resolve=4, ai=[("Bite", 2, None), ("Heavy Swing", 1, None)]),
    "Trork Doctor Witch": dict(w=(0, 7, 3, 4, 5, 1), resolve=3, heals=True, ai=[("Hex", 2, None), ("Dark Mend", 3, "hurt")]),
    "Aberrant Brute": dict(w=(7, 0, 2, 9, 1, 1), resolve=4, ai=[("Heavy Swing", 2, None), ("Sweep", 1, None), ("Bite", 1, None)]),
    "Trork Chieftain": dict(w=(8, 0, 3, 7, 1, 1), resolve=4,
                            ai=[("Crush", 2, None), ("Sweep", 2, None), ("Heavy Swing", 1, None), ("Howl", 1, "once")]),
}
POOL = ["Zombie", "Ghoul", "Wolf", "Skeleton Archer", "Trork Warrior"]


def alloc(points, weights):
    """Share points by weight: whole parts first, then the largest remainders (ties to the earlier attribute)."""
    tot = sum(weights)
    raw = [points * w / tot for w in weights]
    out = [int(r) for r in raw]
    order = sorted(range(6), key=lambda i: (-(raw[i] - out[i]), i))
    for i in order[:points - sum(out)]:
        out[i] += 1
    return dict(zip(ATTRS, out))


class Unit:
    def __init__(self, name, tmpl, level, side, base, gear=0, mods=None, traits=0, per=None):
        m = mods or {}
        a = alloc(base + (per or K["PER_LEVEL"]) * (level - 1) + gear, tmpl["w"])
        self.name, self.t, self.level, self.side, self.a = name, tmpl, level, side, a
        self.slot = 0
        self.max_hp = int((K["HP_BASE"] + K["HP_PER_VIT"] * a["vitality"]) * m.get("hp", 1.0) + 0.5)
        self.power = (K["STAT_BASE"] + a["might"]) * m.get("dmg", 1.0)
        self.magic = (K["STAT_BASE"] + a["mind"]) * m.get("dmg", 1.0)
        self.speed = K["SPEED_BASE"] + a["agility"]
        self.evasion = K["EVA_PER_AGI"] * a["agility"]
        self.guard_stat = K["GUARD_PER_VIT"] * a["vitality"]
        self.ward = K["WARD_PER_SPI"] * a["spirit"]
        self.max_mana = K["MANA_PER_SPI"] * a["spirit"]
        self.flow = K["FLOW_BASE"] + K["FLOW_PER_SPI"] * a["spirit"]
        self.crit = K["CRIT_BASE"] + K["CRIT_PER_LUCK"] * a["luck"]
        self.critpow = K["CRITPOW_BASE"] + K["CRITPOW_PER_MIGHT"] * a["might"]
        self.potency = a["mind"]
        self.resolve = tmpl["resolve"] + m.get("resolve", 0)
        self.threat = tmpl.get("threat", 1.0)
        self.accuracy, self.pierce, self.init = K["ACCURACY"], 0.0, 0
        self.enrage = m.get("enrage", 0.0)
        self.out, self.inn = 1.0 + K["TRAIT_OUT"] * traits, 1.0 - K["TRAIT_IN"] * traits
        kit = [n for lv, n in tmpl.get("kit", []) if lv <= level]
        for new, old in tmpl.get("drop", {}).items():
            if new in kit and old in kit:
                kit.remove(old)
        self.kit = [SK[n] for n in kit]
        self.sig = SK[tmpl["sig"]] if tmpl.get("sig") else None
        self.hp, self.sigc = self.max_hp, 0
        self.reset()

    def reset(self):
        self.mana = self.max_mana * K["START_MANA"]
        self.burn_t, self.burn_d, self.chill, self.buffet, self.stag, self.steady = 0, 0.0, 0, 0, False, 0
        self.guard, self.shield, self.shield_t, self.rally, self.cover, self.cover_t, self.taunt = False, 0.0, 0, 0, 0.0, 0, 0
        self.intents, self.once = [], False

    def acts(self):
        """A boss acts twice a round once its health is at or under its enrage share."""
        return 2 if self.enrage and self.hp <= self.enrage * self.max_hp else 1

    def has(self, kw):
        return {"burn": self.burn_t > 0, "chill": self.chill > 0, "buffet": self.buffet > 0, "stagger": self.stag}[kw]


def base_damage(att, tgt, skl):
    magic = skl["stat"] == "magic"
    stat = att.magic if magic else att.power
    if skl["name"] == "Strike" and K["STRIKE_MAGIC"] * att.magic > att.power:
        magic, stat = True, K["STRIKE_MAGIC"] * att.magic
    raw = stat * skl["mult"]
    if att.rally > 0:
        raw *= K["RALLY"]
    dfn = tgt.ward if magic else tgt.guard_stat
    if tgt.buffet > 0:
        dfn *= K["BUFFET_CUT"]
    dfn = max(0.0, dfn - att.pierce)
    dmg = max(K["DMG_FLOOR"] * raw, raw - dfn)
    if skl["payoff"] and tgt.has(skl["payoff"]):
        dmg *= K["PAYOFF"]
    dmg *= att.out * tgt.inn
    if att.chill > 0:
        dmg *= K["CHILL_OUT"]
    if tgt.guard:
        dmg *= K["GUARD_CUT"]
    if tgt.cover_t > 0:
        dmg *= 1.0 - tgt.cover
    return dmg


def hit_chance(att, tgt):
    return min(1.0, max(K["HIT_MIN"], att.accuracy - tgt.evasion))


def expect(att, tgt, skl):
    return hit_chance(att, tgt) * base_damage(att, tgt, skl) * (1.0 + att.crit * (att.critpow - 1.0))


def kw_chance(att, tgt, skl):
    return min(1.0, max(K["KW_MIN"], skl["chance"] + K["KW_PER_POINT"] * (att.potency - tgt.resolve)))


def deal(tgt, dmg):
    soak = min(tgt.shield, dmg)
    tgt.shield -= soak
    tgt.hp = max(0, tgt.hp - int(dmg - soak + 0.5))


def strike(att, tgt, skl, rng, log):
    """One attack on one target. Draws in order: hit; then variance and crit; then the keyword, if any."""
    if rng.unit() >= hit_chance(att, tgt):
        log and log("  %s misses %s" % (att.name, tgt.name))
        return
    dmg = base_damage(att, tgt, skl) * (1.0 - K["VARIANCE"] + 2.0 * K["VARIANCE"] * rng.unit())
    crit = rng.unit() < att.crit
    if crit:
        dmg *= att.critpow
    dmg = max(1, int(dmg + 0.5))
    deal(tgt, dmg)
    tgt.sigc = min(100, tgt.sigc + K["SIG_PER_HIT"])
    log and log("  %s %s %s for %d%s (%d left)" % (att.name, skl["name"], tgt.name, dmg, " crit" if crit else "", tgt.hp))
    if skl["kw"] and tgt.hp > 0 and rng.unit() < kw_chance(att, tgt, skl):
        kw = skl["kw"]
        if kw == "burn":
            tgt.burn_t, tgt.burn_d = max(tgt.burn_t, skl["turns"]), max(tgt.burn_d, K["BURN_MULT"] * att.magic * att.out)
        elif kw == "chill":
            tgt.chill = max(tgt.chill, skl["turns"])
        elif kw == "buffet":
            tgt.buffet = max(tgt.buffet, skl["turns"])
        elif kw == "stagger" and tgt.steady == 0:
            tgt.stag = True
        log and log("    %s: %s" % (tgt.name, kw))


def incoming(party, foes):
    """Expected damage each party member takes from the moves the enemies have shown."""
    inc = {id(p): 0.0 for p in party}
    one = {id(p): 0.0 for p in party}
    for e in foes:
        if e.hp <= 0 or e.stag:
            continue
        for skl, tgt in e.intents:
            if skl["kind"] != "attack":
                continue
            if skl["target"] == "all":
                for p in party:
                    if p.hp > 0:
                        inc[id(p)] += expect(e, p, skl)
            elif tgt is not None and tgt.hp > 0:
                inc[id(tgt)] += expect(e, tgt, skl)
                one[id(tgt)] += expect(e, tgt, skl)
    return inc, one


def pick_target(e, skl, party, rng):
    alive = [p for p in party if p.hp > 0]
    if not alive:
        return None
    taunters = [p for p in alive if p.taunt > 0]
    if taunters:
        return taunters[0]
    if skl["aim"] == "weak":
        return min(alive, key=lambda p: (p.hp / p.max_hp, p.slot))
    return alive[rng.pick([p.threat * (2.0 if p.guard else 1.0) for p in alive])]


def choose_intent(e, party, foes, rng):
    opts = []
    for name, wt, cond in e.t["ai"]:
        if cond == "hurt" and not any(0 < f.hp < 0.7 * f.max_hp for f in foes):
            continue
        if cond == "once" and e.once:
            continue
        opts.append((name, wt, cond))
    name, _, cond = opts[rng.pick([o[1] for o in opts])]
    if cond == "once":
        e.once = True
    skl = SK[name]
    tgt = pick_target(e, skl, party, rng) if skl["kind"] == "attack" and skl["target"] == "one" else None
    return [skl, tgt]


def attack_value(u, f, s):
    e = expect(u, f, s)
    v = min(e, f.hp + f.shield)
    if e >= f.hp + f.shield:
        v += 0.8 * f.power
    if s["kw"]:
        ch = kw_chance(u, f, s)
        if s["kw"] == "stagger" and f.steady == 0 and not f.stag:
            v += ch * 1.2 * f.power
        elif s["kw"] == "burn" and f.burn_t == 0:
            v += ch * min(f.hp, K["BURN_MULT"] * u.magic * s["turns"])
        elif s["kw"] == "chill" and f.chill == 0:
            v += ch * 2.0
            if K["SMART"]:      # a Chilled enemy's hits are weaker for as long as it lasts
                v += ch * s["turns"] * (1.0 - K["CHILL_OUT"]) * max(f.power, f.magic) * f.acts()
        elif s["kw"] == "buffet" and f.buffet == 0:
            if K["SMART"]:      # about two more hits a round land on it, each past half its defence
                v += ch * min(f.hp, s["turns"] * 2.0 * K["BUFFET_CUT"] * 0.5 * (f.guard_stat + f.ward))
            else:
                v += ch * 4.0
    return v * (1.15 if f.t.get("heals") else 1.0)


def choose_action(u, party, foes, state):
    """A decent player: reads the enemies' shown moves, then takes the action worth the most."""
    allies = [p for p in party if p.hp > 0]
    live = [f for f in foes if f.hp > 0]
    inc, one = incoming(party, foes)
    mine = inc[id(u)]
    opts = []

    def consider(v, kind, skl=None, tgt=None):
        opts.append((v, -len(opts), kind, skl, tgt))

    def doomed(p):
        return inc[id(p)] >= p.hp + p.shield

    best_locked, locked_cost, strike_at = 0.0, 0.0, None
    kit = list(u.kit) + ([u.sig] if u.sig and u.sigc >= 100 else [])
    for s in kit:
        k = s["kind"]
        v, tgt = 0.0, None
        if k == "attack":
            if s["target"] == "all":
                v = sum(attack_value(u, f, s) for f in live)
            else:
                v, tgt = max(((attack_value(u, f, s), f) for f in live), key=lambda x: (x[0], -x[1].slot))
        elif k == "heal":
            amt = u.magic * s["mult"]

            def worth(p):
                return min(amt, p.max_hp - p.hp) * (2.5 if doomed(p) else 1.2 if p.hp < 0.5 * p.max_hp else 0.5)
            if s["target"] == "allies":
                v = sum(worth(p) for p in allies)
            else:
                v, tgt = max(((worth(p), p) for p in allies), key=lambda x: (x[0], -x[1].slot))
        elif k == "shield":
            amt = u.magic * s["mult"]
            v, tgt = max(((min(amt, inc[id(p)]) * (2.0 if doomed(p) else 1.0) if p.shield == 0 else 0.0, p) for p in allies),
                         key=lambda x: (x[0], -x[1].slot))
        elif k == "bulwark":
            v = min(s["mult"] * u.max_hp, mine) * (2.0 if doomed(u) else 1.0) if u.shield == 0 else 0.0
        elif k == "taunt":
            if u.taunt == 0:
                v = sum(one[id(p)] * (2.0 if doomed(p) else 0.6) for p in allies if p is not u) * 0.7
        elif k == "cover":
            v = sum(inc.values()) * s["mult"] * 1.5 if not any(p.cover_t > 0 for p in allies) else 0.0
        elif k == "bastion":
            v = sum(inc.values()) * s["mult"] * 1.5
        elif k == "rally":
            if not any(p.rally > 0 for p in allies) and sum(f.hp for f in live) > 40:
                v = 0.2 * s["turns"] * sum(1.2 * max(p.power, p.magic) for p in allies)
        elif k == "revive":
            v = sum(0.6 * p.max_hp for p in party if p.hp <= 0) + sum(
                min(u.magic * s["mult"], p.max_hp - p.hp) * 0.8 for p in allies)
        if s["cost"] <= u.mana:
            if s["name"] == "Strike":
                strike_at = len(opts)
            consider(v, "skill", s, tgt)
        elif v > best_locked:
            best_locked, locked_cost = v, s["cost"]
    short = locked_cost - u.mana - u.flow           # what next turn's Flow alone leaves missing

    def gain(g):
        return 0.5 * best_locked * min(1.0, g / short) if K["SMART"] and short > 0 and g > 0 else 0.0
    if mine > 0:
        consider(mine * K["GUARD_CUT"] * (2.5 if doomed(u) and mine * K["GUARD_CUT"] < u.hp + u.shield else 0.5)
                 + gain(K["GUARD_FLOW"] * u.flow), "guard")
    if state["potions"] > 0 and u.hp < u.max_hp and not K["POTION_QUICK"]:
        heal = min(K["POTION"] * u.max_hp, u.max_hp - u.hp)
        consider(heal * (2.5 if doomed(u) else 1.0 if u.hp < 0.35 * u.max_hp else 0.0), "potion")
    if strike_at is not None:
        v, o, kind, skl, tgt = opts[strike_at]
        opts[strike_at] = (v + gain(K["STRIKE_FLOW"] * u.flow), o, kind, skl, tgt)
    if K["FOCUS"]:
        consider(0.45 * best_locked, "focus")
    return max(opts)


def act(u, party, foes, rng, state, log):
    """One action of a party member."""
    if K["POTION_QUICK"] and state["potions"] > 0 and u.hp < K["QUICK_BELOW"] * u.max_hp:
        state["potions"] -= 1           # a quick sip before the action, once a turn
        u.hp = min(u.max_hp, u.hp + int(K["POTION"] * u.max_hp + 0.5))
        log and log("  %s drinks a potion (%d)" % (u.name, u.hp))
    v, _, kind, s, tgt = choose_action(u, party, foes, state)
    live = [f for f in foes if f.hp > 0]
    allies = [p for p in party if p.hp > 0]
    if K["SLIP"] > 0 and rng.unit() < K["SLIP"]:        # a slip: a plain Strike on a random enemy, whatever was best
        kind, s, tgt = "skill", SK["Strike"], live[rng.pick([1] * len(live))]
    if kind == "guard":
        u.guard = True
        u.mana = min(u.max_mana, u.mana + K["GUARD_FLOW"] * u.flow)
        log and log("  %s guards" % u.name)
    elif kind == "potion":
        state["potions"] -= 1
        u.hp = min(u.max_hp, u.hp + int(K["POTION"] * u.max_hp + 0.5))
        log and log("  %s drinks a potion (%d)" % (u.name, u.hp))
    elif kind == "focus":
        u.mana = min(u.max_mana, u.mana + K["FOCUS_FLOW"] * u.flow)
        u.sigc = min(100, u.sigc + K["SIG_FOCUS"])
        log and log("  %s focuses" % u.name)
        return ("focus", None, None)
    else:
        if s is u.sig:
            u.sigc = -K["SIG_PER_ACTION"]
        u.mana -= s["cost"]
        if s["name"] == "Strike":
            u.mana = min(u.max_mana, u.mana + K["STRIKE_FLOW"] * u.flow)
        k = s["kind"]
        if k == "attack":
            for f in (live if s["target"] == "all" else [tgt]):
                strike(u, f, s, rng, log)
        elif k in ("heal", "revive"):
            amt = int(u.magic * s["mult"] + 0.5)
            if k == "revive":
                for p in party:
                    if p.hp <= 0:
                        p.hp = int(0.3 * p.max_hp + 0.5)
                allies = [p for p in party if p.hp > 0]
            for p in (allies if s["target"] == "allies" else [tgt]):
                p.hp = min(p.max_hp, p.hp + amt)
            log and log("  %s %s (%d each)" % (u.name, s["name"], amt))
        elif k == "shield":
            tgt.shield, tgt.shield_t = max(tgt.shield, u.magic * s["mult"]), s["turns"]
            log and log("  %s %s on %s" % (u.name, s["name"], tgt.name))
        elif k == "bulwark":
            u.shield, u.shield_t = max(u.shield, s["mult"] * u.max_hp), s["turns"]
            log and log("  %s %s" % (u.name, s["name"]))
        elif k in ("cover", "bastion"):
            for p in allies:
                p.cover, p.cover_t = s["mult"], s["turns"]
            log and log("  %s %s" % (u.name, s["name"]))
        elif k == "rally":
            for p in allies:
                p.rally = s["turns"]
            log and log("  %s %s" % (u.name, s["name"]))
        if k in ("taunt", "bastion"):
            u.taunt = max(u.taunt, s["turns"])
            for f in live:
                for it in f.intents:
                    if it[0]["kind"] == "attack" and it[0]["target"] == "one":
                        it[1] = u
            k == "taunt" and log and log("  %s %s" % (u.name, s["name"]))
    u.sigc = min(100, u.sigc + K["SIG_PER_ACTION"])
    return (kind, s["name"] if s else None, tgt.slot if tgt is not None else None)


def enemy_act(e, party, foes, rng, log):
    skl, tgt = e.intents.pop(0)
    k = skl["kind"]
    if k == "attack":
        if skl["target"] == "all":
            for p in [p for p in party if p.hp > 0]:
                strike(e, p, skl, rng, log)
        else:
            taunters = [p for p in party if p.hp > 0 and p.taunt > 0]
            if taunters:
                tgt = taunters[0]
            elif tgt is None or tgt.hp <= 0:
                tgt = pick_target(e, skl, party, rng)
            if tgt is not None:
                strike(e, tgt, skl, rng, log)
    elif k == "heal":
        hurt = [f for f in foes if f.hp > 0]
        f = min(hurt, key=lambda f: (f.hp / f.max_hp, f.slot))
        f.hp = min(f.max_hp, f.hp + int(e.magic * skl["mult"] + 0.5))
        log and log("  %s %s on %s (%d)" % (e.name, skl["name"], f.name, f.hp))
    elif k == "rally":
        for f in foes:
            if f.hp > 0:
                f.rally = skl["turns"]
        log and log("  %s %s" % (e.name, skl["name"]))
    if len(e.intents) < e.acts():
        e.intents.append(choose_intent(e, party, foes, rng))


def upkeep(u, log):
    u.mana = min(u.max_mana, u.mana + u.flow)
    u.guard = False
    if u.burn_t > 0:
        u.hp = max(0, u.hp - max(1, int(u.burn_d + 0.5)))
        u.burn_t -= 1
        log and log("  %s burns (%d left)" % (u.name, u.hp))
    for f in ("chill", "buffet", "rally", "cover_t", "taunt", "steady"):
        if getattr(u, f) > 0:
            setattr(u, f, getattr(u, f) - 1)
    if u.shield_t > 0:
        u.shield_t -= 1
        if u.shield_t == 0:
            u.shield = 0.0


def fight(party, foes, rng, state=None, log=None):
    """Plays one fight. Party members keep their health and signature charge; everything else starts fresh."""
    state = state if state is not None else {"potions": 0}
    for i, u in enumerate(party + foes):
        u.slot = i
        u.reset()
    res = dict(win=False, rounds=0, pa=0, ra=0, ea=0, downs=0, rep=0)
    last = {}
    for rnd in range(1, K["MAX_ROUNDS"] + 1):
        res["rounds"] = rnd
        log and log("round %d" % rnd)
        for e in foes:
            while e.hp > 0 and len(e.intents) < e.acts():
                e.intents.append(choose_intent(e, party, foes, rng))
        order = [u for u in party + foes if u.hp > 0]
        order.sort(key=lambda u: (-(u.speed * (K["CHILL_SPEED"] if u.chill > 0 else 1.0) + (u.init if rnd == 1 else 0)),
                                  u.side, u.slot))
        turns = [(u, True) for u in order] + [(u, False) for u in order if u.acts() > 1]
        for u, first in turns:
            if u.hp <= 0:
                continue
            if first:
                upkeep(u, log)
                if u.hp <= 0:
                    res["downs"] += u.side == 0
                    if not any(f.hp > 0 for f in foes):
                        res["win"] = True
                        return res
                    if not any(p.hp > 0 for p in party):
                        return res
                    continue
            if u.stag:
                u.stag, u.steady = False, K["STEADY_TURNS"]
                log and log("  %s is staggered and loses the action" % u.name)
                if u.side == 1:
                    u.intents.pop(0)
                    if len(u.intents) < u.acts():
                        u.intents.append(choose_intent(u, party, foes, rng))
                continue
            before = [p.hp > 0 for p in party]
            if u.side == 0:
                res["pa"] += 1
                res["ra"] += u.sig is None
                key = act(u, party, foes, rng, state, log)
                res["rep"] += last.get(u.slot) == key       # the same order on the same target as its last turn
                last[u.slot] = key
            else:
                res["ea"] += 1
                enemy_act(u, party, foes, rng, log)
            res["downs"] += sum(1 for b, p in zip(before, party) if b and p.hp <= 0)
            if not any(f.hp > 0 for f in foes):
                res["win"] = True
                return res
            if not any(p.hp > 0 for p in party):
                return res
    return res


# ---- the run: 27 stages in three acts

def plan():
    out = []
    for s in range(1, 28):
        pos = (s - 1) % 9 + 1
        act = (s - 1) // 9 + 1
        level = 5 * (act - 1) + 1 + (pos - 1) // 2 if K["RHYTHM"] else 1 + (s - 1) // 2
        out.append(dict(stage=s, act=act, pos=pos, kind="boss" if pos == 9 else "mini" if pos == 5 else "normal", level=level))
    return out


def foe(name, st, heroes, mods=None):
    """An enemy of this stage: its kind's multipliers, steeper each act and for each hero after the first."""
    m = dict(mods or K["NORMAL"])
    act = 1.0 + K["ACT_STEP"] * (st["act"] - 1)
    m["hp"] = m.get("hp", 1.0) * act * (1.0 + K["COOP_HP"] * (heroes - 1))
    m["dmg"] = m.get("dmg", 1.0) * act * (1.0 + K["COOP_DMG"] * (heroes - 1)) * (1.0 + K["TIER_STEP"] * K["TIER"])
    return Unit(name, ENEMIES[name], st["level"], 1, K["ENEMY_BASE"], mods=m, per=K["ENEMY_PER_LEVEL"])


def encounter(st, rng, heroes=1):
    act = st["act"]
    pool = POOL + (["Trork Doctor Witch"] if st["stage"] >= 4 else [])
    foes = []
    if st["kind"] == "normal":
        n = 3 if act == 1 else 4
    elif st["kind"] == "mini":
        foes.append(foe("Aberrant Brute", st, heroes, K["MINIBOSS"]))
        n = 2
    elif st["kind"] == "boss":
        foes.append(foe("Trork Chieftain", st, heroes, K["BOSS"]))
        n = 2
    for _ in range(n):
        name = pool[rng.pick([1] * len(pool))]
        foes.append(foe(name, st, heroes))
    return foes


def gear(level):
    return max(0, level - int(K["GEAR_LAG"]))


def hero(name, level):
    return Unit(name, HEROES[name], level, 0, K["HERO_BASE"], gear=gear(level), traits=level // K["HERO_TRAIT_EVERY"])


def ally(name, level):
    return Unit(name, ALLIES[name], level, 0, K["ALLY_BASE"], gear=gear(level), traits=level // K["ALLY_TRAIT_EVERY"])


# The test parties: heroes, then allies (creatures in a party seat). -nh: the same without a healer.
PARTIES = {
    "coop": (("Tank", "Warrior", "Mage", "Healer"), ()),
    "solo": (("Mage",), ("Bear", "Wolf", "Owl")),
    "coop-nh": (("Tank", "Warrior", "Mage", "Warrior"), ()),
    "solo-nh": (("Mage",), ("Bear", "Wolf", "Wolf")),
}
HEROES_IN = {k: len(v[0]) for k, v in PARTIES.items()}


def make_party(kind, level, old=None):
    heroes, allies = PARTIES[kind]
    party = [hero(n, level) for n in heroes] + [ally(n, level) for n in allies]
    if old:
        for p, o in zip(party, old):
            p.hp, p.sigc = max(1, int(p.max_hp * o.hp / o.max_hp + 0.5)) if o.hp > 0 else 0, o.sigc
    return party


def minutes(res):
    sec = res["pa"] * K["SEC_PARTY_ACTION"] + res["ea"] * K["SEC_ENEMY_ACTION"]
    if K["REPEAT"]:
        sec -= res["rep"] * (K["SEC_PARTY_ACTION"] - K["SEC_REPEAT"])
    return sec / 60.0


def is_camp(st):
    """A camp follows this stage. In v0.2 that is every stage of an act but the 1st, 3rd and 7th, which an event on
    the road follows. (v0.1: every CAMP_EVERY-th stage of the run and every mini-boss and boss.)"""
    if K["RHYTHM"]:
        return st["pos"] not in EVENT_AFTER
    return st["kind"] != "normal" or st["stage"] % int(K["CAMP_EVERY"]) == 0


def after_win(party, st, state, rng):
    """Between two fights: a camp (rest, and potions from the trader) or an event on the road. Then the party
    drinks what it needs before it walks on."""
    camp = is_camp(st)
    heal = K["CAMP_HEAL"] if camp else 0.0 if K["RHYTHM"] else K["BREATHER"]
    if camp:
        new = min(K["POTIONS_MAX"], state["potions"] + int(K["POTION_BUY"]))
        state["bought"] = state.get("bought", 0) + new - state["potions"]
        state["potions"] = new
    elif K["RHYTHM"]:
        x = rng.unit()                  # one draw an event
        if x < K["EVENT_SPRING"]:
            heal = K["EVENT_HEAL"]
        elif x < K["EVENT_SPRING"] + K["EVENT_CACHE"]:
            state["potions"] = min(K["POTIONS_MAX"], state["potions"] + 1)
    for p in party:
        if p.hp <= 0:
            p.hp = int(K["GETUP"] * p.max_hp + 0.5)
        p.hp = p.max_hp if st["kind"] == "boss" else min(p.max_hp, p.hp + int(heal * p.max_hp + 0.5))
    if K["POTION_EVERY"] and st["stage"] % K["POTION_EVERY"] == 0:
        state["potions"] = min(K["POTIONS_MAX"], state["potions"] + 1)
    while state["potions"] > K["DRINK_KEEP"]:
        p = min(party, key=lambda p: (p.hp / p.max_hp, p.slot))
        if p.hp >= K["DRINK_BELOW"] * p.max_hp:
            break
        state["potions"] -= 1
        p.hp = min(p.max_hp, p.hp + int(K["POTION"] * p.max_hp + 0.5))


def run(kind, rng, fails_allowed=2, seen=None):
    """Plays one run. seen, if given, collects every fight as the run met it."""
    stages = plan()
    party = make_party(kind, 1)
    state = {"potions": K["POTIONS_START"]}
    saved = (0, [(1.0, 0) for _ in party], K["POTIONS_START"])
    i, fails, mins, lost_at = 0, 0, 0.0, []
    while i < len(stages):
        st = stages[i]
        if party[0].level != st["level"]:
            party = make_party(kind, st["level"], party)
            mins += K["MIN_LEVELUP"]
        before = (sum(p.hp for p in party) / sum(p.max_hp for p in party), state["potions"])
        res = fight(party, encounter(st, rng, HEROES_IN[kind]), rng, state)
        mins += minutes(res)
        if seen is not None:
            seen.append((st, before, res, sum(p.hp for p in party) / sum(p.max_hp for p in party), before[1] - state["potions"]))
        if res["win"]:
            after_win(party, st, state, rng)
            mins += K["MIN_CAMP"] if is_camp(st) else K["MIN_EVENT"] if K["RHYTHM"] else K["MIN_BREATHER"]
            i += 1
            if st["kind"] != "normal":
                saved = (i, [(p.hp / p.max_hp, p.sigc) for p in party], state["potions"])
        else:
            fails += 1
            lost_at.append(st["stage"])
            if fails >= fails_allowed:
                return dict(cleared=i, mins=mins, lost_at=lost_at, bought=state.get("bought", 0))
            i = saved[0]
            party = make_party(kind, stages[i]["level"])
            for p, (frac, sig) in zip(party, saved[1]):
                p.hp, p.sigc = max(1, int(p.max_hp * frac + 0.5)), sig
            state["potions"] = saved[2]
    return dict(cleared=27, mins=mins, lost_at=lost_at, bought=state.get("bought", 0))


def cmd_fights(n, kinds=("coop", "solo")):
    stages = plan()
    picks = [1, 4, 5, 9, 13, 14, 18, 22, 23, 27]
    print("%-6s %-22s %5s %6s %6s %7s %6s" % ("party", "stage", "win%", "rounds", "min", "hp left", "downs"))
    for kind in kinds:
        for s in picks:
            st = stages[s - 1]
            rng = Rng(1000 + s)
            w = rounds = mins = left = downs = 0
            for _ in range(n):
                party = make_party(kind, st["level"])
                for p in party:
                    p.sigc = 50 if st["kind"] == "boss" else 0
                pots = {"normal": 3, "mini": 4, "boss": 5}[st["kind"]] if K["RHYTHM"] else 1
                res = fight(party, encounter(st, rng, HEROES_IN[kind]), rng, {"potions": pots})
                w += res["win"]
                rounds += res["rounds"]
                mins += minutes(res)
                downs += res["downs"]
                if res["win"]:
                    left += sum(p.hp for p in party) / sum(p.max_hp for p in party)
            label = "act %d %s, level %d" % (st["act"], st["kind"], st["level"])
            print("%-6s %-22s %5.1f %6.1f %6.1f %6.0f%% %6.2f" % (kind, label, 100.0 * w / n, rounds / n, mins / n,
                                                                 100.0 * left / max(1, w), downs / n))


def cmd_runs(n, allowed_list=(1, 2, 3), kinds=("coop", "solo")):
    for kind in kinds:
        for allowed in allowed_list:
            rng = Rng(77)
            acts = [0, 0, 0]
            mins_full = mins_all = 0.0
            lost = {"normal": 0, "mini": 0, "boss": 0}
            stages = plan()
            for _ in range(n):
                r = run(kind, rng, allowed)
                for a in range(3):
                    acts[a] += r["cleared"] >= 9 * (a + 1)
                mins_all += r["mins"]
                if r["cleared"] == 27:
                    mins_full += r["mins"]
                for s in r["lost_at"]:
                    lost[stages[s - 1]["kind"]] += 1
            tot = max(1, sum(lost.values()))
            print("%-5s fails allowed %d: act 1 %5.1f%%  act 2 %5.1f%%  full run %5.1f%%   a full run takes %5.1f min, "
                  "any run %5.1f   losses: normal %2.0f%% mini %2.0f%% boss %2.0f%%" % (
                      kind, allowed, 100.0 * acts[0] / n, 100.0 * acts[1] / n, 100.0 * acts[2] / n, mins_full / max(1, acts[2]),
                      mins_all / n, 100.0 * lost["normal"] / tot, 100.0 * lost["mini"] / tot, 100.0 * lost["boss"] / tot))


def cmd_met(n, kinds=("coop", "solo")):
    """Fights as a run meets them, with the health and potions the party has by then."""
    for kind in kinds:
        rng, seen = Rng(77), []
        for _ in range(n):
            run(kind, rng, 2, seen)
        print("%s: %d runs with two fails allowed, %.1f%% of party actions repeat the last order" % (
            kind, n, 100.0 * sum(f[2]["rep"] for f in seen) / sum(f[2]["pa"] for f in seen)))
        print("  stage   act  fights  won%  rounds   min  health in  health left  potions in  drunk  downs")
        for act in (1, 2, 3):
            for k in ("normal", "mini", "boss"):
                fs = [f for f in seen if f[0]["act"] == act and f[0]["kind"] == k]
                won = [f for f in fs if f[2]["win"]]
                m = len(fs)
                print("  %-6s %4d  %6d  %4.1f  %6.1f  %4.1f  %8.0f%%  %10.0f%%  %10.1f  %5.1f  %5.2f" % (
                    k, act, m, 100.0 * len(won) / m, sum(f[2]["rounds"] for f in fs) / m, sum(minutes(f[2]) for f in fs) / m,
                    100.0 * sum(f[1][0] for f in fs) / m, 100.0 * sum(f[3] for f in won) / max(1, len(won)),
                    sum(f[1][1] for f in fs) / m, sum(f[4] for f in fs) / m, sum(f[2]["downs"] for f in fs) / m))


def cmd_tiers(n, kinds=("coop", "coop-nh")):
    """Full runs cleared with two fails allowed, at each tier, by a player who slips never, 1 turn in 10 and 1 in 5."""
    slip0, tier0 = K["SLIP"], K["TIER"]
    print("tier  enemy damage   " + "   ".join("%-24s" % k for k in kinds) + "   (never slips / 1 turn in 10 / 1 turn in 5)")
    for tier in (0, 1, 2, 3, 4):
        cells = []
        for kind in kinds:
            row = []
            for slip in (0.0, 0.1, 0.2):
                K["SLIP"], K["TIER"] = slip, tier
                rng = Rng(77)
                row.append(100.0 * sum(run(kind, rng, 2)["cleared"] == 27 for _ in range(n)) / n)
            cells.append("%5.1f%% / %5.1f%% / %5.1f%%" % tuple(row))
        print("%4d  x %.2f         %s" % (tier, 1.0 + K["TIER_STEP"] * tier, "   ".join(cells)))
    K["SLIP"], K["TIER"] = slip0, tier0


def cmd_trace(seed):
    st = plan()[8]
    rng = Rng(seed)
    party = make_party("coop", st["level"])
    foes = encounter(st, rng, HEROES_IN["coop"])
    for u in party + foes:
        print("%-18s L%d hp %3d power %4.1f magic %4.1f speed %2d guard %4.1f ward %4.1f mana %3d flow %4.1f" % (
            u.name, u.level, u.max_hp, u.power, u.magic, u.speed, u.guard_stat, u.ward, u.max_mana, u.flow))
    res = fight(party, foes, rng, {"potions": 1}, log=print)
    print(res)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if "=" not in a]
    if "v0" in args:
        args.remove("v0")
        use_v0()
    if "v01" in args:
        args.remove("v01")
        use_v01()
    if "v02" in args:
        args.remove("v02")
        use_v02()
    kinds = [a for a in args if a in PARTIES] or ["coop", "solo"]
    args = [a for a in args if a not in PARTIES]
    for a in sys.argv[1:]:              # KEY=value or KIND.key=value changes a rule for this run, to try a number
        if "=" in a:
            key, val = a.split("=")
            if key.startswith("SK."):           # SK.Mend.mult=1.4 changes one skill's number
                SK[key.split(".")[1].replace("_", " ")][key.split(".")[2]] = float(val)
            elif "." in key:
                K[key.split(".")[0]][key.split(".")[1]] = float(val)
            else:
                K[key] = float(val)
    cmd = args[0] if args else "fights"
    arg = int(args[1]) if len(args) > 1 else None
    if cmd == "tune":
        cmd_runs(arg or 200, (2,), kinds)
    elif cmd == "fights":
        cmd_fights(arg or 2000, kinds)
    elif cmd == "runs":
        cmd_runs(arg or 2000, kinds=kinds)
    elif cmd == "met":
        cmd_met(arg or 1000, kinds)
    elif cmd == "tiers":
        cmd_tiers(arg or 500, [a for a in sys.argv[1:] if a in PARTIES] or ["coop", "coop-nh"])
    else:
        cmd_trace(arg or 1)
