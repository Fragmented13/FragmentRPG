#!/usr/bin/env python3
"""The carved die, played inside the model (SET=play): how often each rune wakes, what it does to a run.

rules/rules_d20.py is read and never changed: count_rolls.load() makes a module of its own from its source, and this file
wraps four of its functions (attack, act, fight, choose_intent, crit_from, cands) to lay the runes over it. With no rune
cut nothing draws and nothing changes: the runs are the model's own, draw for draw (checked by `same`).

The rules it plays (SPEC.md, "The die"):
  - a hero's die has ten places, each two numbers side by side (1-2, 3-4 .. 19-20); one rune a place
  - every move throws the die. A move that needs no roll (a mend, a shield, a Guard, a Taunt) throws it for the runes alone
  - a rune wakes on the number as it lies at the end (after a flip, the kept one of two dice), hit or miss
  - each rune wakes at most once a turn
  - the player does not turn a number away that would wake a rune, unless the turn makes a kill (HOLD)

    python3 loot_sim.py same                  no runes: the model's own numbers, to the digit
    python3 loot_sim.py rate [runs] [party]   wakes a fight of every rune for every class (five random runes on each die)
    python3 loot_sim.py lift [runs] [names]   all four heroes hold one rune from the first fight: clears, health, rounds
    python3 loot_sim.py worth [fights]        what one waking a fight is worth, in points of the band's health left
    python3 loot_sim.py real [runs] [n]       stones found along the run (one a stage up to n, to the die with the fewest)
    python3 loot_sim.py die [runs] class=p:Rune,p:Rune ...     dice written out, from a stage (from=19)
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import count_rolls as C          # noqa: E402

OUT = C.OUT
LOW, ANY, HIGH, FOOL, CROWN = (2, 3, 4), tuple(range(2, 10)), (7, 8, 9), (1,), (10,)
HOME = {"Passed On": LOW, "Other Side": LOW, "Not Yet": LOW, "Deep Breath": LOW, "Turncoin": LOW, "Open Hand": LOW,
        "Gone": LOW, "Loose Change": LOW, "Dropped Torch": LOW, "Tangle": LOW,
        "Chain Link": ANY, "Parrot": ANY, "Pocket": ANY, "Moss": ANY, "Skynail": ANY, "Drum": ANY, "Old Bones": ANY,
        "Loan": ANY, "Cold Snap": ANY, "Catching": ANY,
        "Kinstone": HIGH, "Forget": HIGH, "Heavy Number": HIGH, "Raise the Bar": HIGH, "Gap": HIGH, "Campfire": HIGH,
        "Wish": FOOL, "Trapdoor": FOOL, "Held Breath": CROWN, "All Bells": CROWN}
BIRTH = {"Tank": (3, "Tangle"), "Warrior": (2, "Not Yet"), "Mage": (2, "Open Hand"), "Healer": (3, "Other Side"),
         "Ranger": (9, "Pocket")}

m = C.load([
    ("        for u, first in turns:\n            if u.hp <= 0:\n                continue\n",
     "        TURN['list'] = turns\n        for ti_, (u, first) in enumerate(turns):\n            TURN['i'] = ti_\n            if u.hp <= 0:\n                continue\n"),
    ("        if att.hero and att.flips > 0:\n            best, base = None, worth(out)",
     "        if att.hero and att.flips > 0 and not (HOLD and HOLD(att, skl, dice, out)):\n            best, base = None, worth(out)"),
])
m.HOLD = None
m.TURN = {}
for k, v in m.SETS["play"].items():
    m.setting(k, str(v))
m.setting("TEMPO_MAX", "99")        # Open Hand uses the state the code already has for a free move
B = {n: getattr(m, n) for n in ("attack", "act", "fight", "choose_intent", "crit_from", "cands")}
G = {}


def new_run(plan):
    """plan: a list of (stage, seat, place, rune); the dice are cut as the stage comes."""
    G.clear()
    G.update(plan=sorted(plan), dice={}, held={}, woke={}, did={}, stack=[], gold=0, fights=0)


def new_fight(party, foes):
    G.update(next_foe=None, next_friend=None, again=None, gone={}, pocket=G.get("pocket", {}), loan=None, bar=None, gap=None,
             last=None, mark={}, thrown=False, fallen=[], forgot={}, party=party, foes=foes)


def best(u):
    return max(u.power, u.magic) * u.out


def land(u):
    return min(3, 1 + (G["stage"] - 1) // 9)


def after():
    """The units still to act this round, in order."""
    t = m.TURN
    return [x for x, first in t["list"][t["i"] + 1:] if x.hp > 0]


def body(ctx):
    """'it': the enemy the move was aimed at; if it fell, or there was none, the enemy who acts next; else the stoutest."""
    f = ctx["it"]
    if f is not None and f.hp > 0:
        return f
    nxt = [x for x in after() if x.side == 1]
    live = [x for x in G["foes"] if x.hp > 0]
    return nxt[0] if nxt else max(live, key=lambda x: x.hp) if live else None


def harm(u, f, x):
    if f is None or f.hp <= 0:
        return False
    m.deal(f, max(1, int(x + 0.5)), u)
    if f.hp == 0:
        f.killer = u
    return True


def stagger(u, f):
    if f is None or f.steady > 0:
        return False
    f.stag, f.stag_by = True, u.slot
    o = m.omen_of(f)
    if o is not None:
        o[1]["broken"] = True
        f.buffet, f.buffet_by = max(f.buffet, 2), u.slot
    return True


def move_turn(who, to):
    t = m.TURN
    for j in range(t["i"] + 1, len(t["list"])):
        if t["list"][j][0] is who:
            e = t["list"].pop(j)
            if to == "next":
                t["list"].insert(t["i"] + 1, e)
            else:
                t["list"].append(e)
            return True
    return False


def signature(u, ctx):
    """The Signature goes off by itself: free, its charge kept."""
    s = u.sig
    if s["kind"] == "attack":
        live = [f for f in m.cands(u, s, G["foes"]) if f.hp > 0]
        if not live:
            return False
        tg = m.areas(u, s, G["foes"])[0] if s["target"] == "all" else [max(live, key=lambda f: f.hp)]
        m.attack(u, tg, s, G["rng"], None, G["res"], free=True)
        return True
    if s["kind"] == "revive":
        for p in G["party"]:
            if p.hp <= 0:
                p.hp = int(0.3 * p.max_hp + 0.5)
        for p in G["party"]:
            m.mend(u, p, int(u.magic * s["mult"] + 0.5))
        return True
    for p in G["party"]:
        if p.hp > 0:
            p.cover, p.cover_t = m.sparam(u, s, "mult"), m.sparam(u, s, "turns")
    u.taunt = max(u.taunt, m.sparam(u, s, "turns"))
    return True


def do(u, name, ctx):
    """One rune's effect. True if it did something."""
    n, f = ctx["n"], body(ctx)
    party, foes = G["party"], G["foes"]
    if name == "Passed On":
        G["next_foe"] = n
    elif name == "Other Side":
        G["next_friend"] = (21 - n, u.slot)
    elif name == "Not Yet":
        G["again"] = u
    elif name == "Deep Breath":
        u.sigc = min(100, u.sigc + 34)
    elif name == "Turncoin":
        u.flips += 1
    elif name == "Open Hand":
        u.tempo = True
    elif name == "Gone":
        G["gone"][u.slot] = True
        return any(f2.intents and f2.intents[0][1] is u for f2 in foes if f2.hp > 0)
    elif name == "Loose Change":
        G["gold"] += 10
    elif name == "Dropped Torch":
        if f is None:
            return False
        for x in foes:
            if x.hp > 0 and x.rank == f.rank:
                x.burn_t, x.burn_d, x.burn_by = max(x.burn_t, 2), max(x.burn_d, 0.4 * best(u)), u.slot
    elif name == "Tangle":
        return stagger(u, f)
    elif name == "Chain Link":
        p = ctx["place"]
        d = G["dice"].get(ctx.get("die", u.slot), {})
        return any([wake(u, d[q], dict(ctx, place=q)) for q in (p - 1, p + 1) if d.get(q) and d[q] != "Chain Link"])
    elif name == "Parrot":
        if G["last"] in (None, "Parrot", "Chain Link", "All Bells"):
            return False
        return do(u, G["last"], ctx)
    elif name == "Pocket":
        G["pocket"][u.slot] = n
    elif name == "Moss":
        if u.hp >= u.max_hp:
            return False
        u.hp = min(u.max_hp, u.hp + int(0.12 * u.max_hp + 0.5))
    elif name == "Skynail":
        live = [x for x in foes if x.hp > 0]
        if not live:
            return False
        t = max(live, key=lambda x: x.hp)
        if t.burn_t > 0:
            for o in foes:
                if o.hp > 0 and o.rank == t.rank:
                    o.burn_t, o.burn_d, o.burn_by = max(o.burn_t, t.burn_t), max(o.burn_d, t.burn_d), t.burn_by
        if t.stag and not t.big:
            t.stag, t.skip = False, max(t.skip, 1)
        harm(u, t, best(u))
    elif name == "Drum":
        a = [x for x in after() if x.side == 0 and x is not u]
        return bool(a) and move_turn(a[0], "next")
    elif name == "Old Bones":
        dead = [x for x in foes if x.hp <= 0]
        t = f if f is not None else None
        if not dead or t is None:
            return False
        d = dead[-1]
        harm(u, t, 1.3 * d.power * 0.55)          # its own swing; an enemy's Power is set against heroes, so a share of it
    elif name == "Loan":
        G["loan"] = u.slot
    elif name == "Cold Snap":
        a = [x for x in after() if x.side == 1]
        if not a:
            return False
        a[0].chill, a[0].chill_by = max(a[0].chill, 1), u.slot
        move_turn(a[0], "last")
    elif name == "Catching":
        if f is None or not m.statuses(f):
            return False
        near = [x for x in foes if x.hp > 0 and x is not f and x.rank == f.rank] or [x for x in foes if x.hp > 0 and x is not f]
        if not near:
            return False
        x = near[0]
        x.burn_t, x.burn_d = max(x.burn_t, f.burn_t), max(x.burn_d, f.burn_d)
        x.chill, x.buffet, x.dazzle = max(x.chill, f.chill), max(x.buffet, f.buffet), max(x.dazzle, f.dazzle)
        x.burn_by = x.chill_by = x.buffet_by = u.slot
        if f.stag:
            stagger(u, x)
    elif name == "Kinstone":
        d, t = ctx["dmg"], ctx["it"]
        if t is None or ctx["deg"] < 2 or d <= 0:
            return False
        kin = [x for x in foes if x.hp > 0 and x is not t and x.name == t.name]
        for x in kin or [t]:
            harm(u, x, 0.5 * d)
    elif name == "Forget":
        if f is None or not f.intents:
            return False
        it = f.intents[0]
        G["forgot"].setdefault(id(f), set()).add(it[0]["name"])
        f.omen_state.pop(id(it), None)
        f.intents[0] = m.choose_intent(f, party, foes, G["rng"])
    elif name == "Heavy Number":
        return harm(u, f, n * land(u))
    elif name == "Raise the Bar":
        G["bar"] = (n + 1, u.slot)
    elif name == "Gap":
        G["gap"] = u.slot
        return any(x.hp > 0 and x.rank == "back" for x in foes)
    elif name == "Campfire":
        u.flips, u.sides, u.cp_uses = max(u.flips, u.flips_max), max(u.sides, u.sides_max), max(u.cp_uses, u.cp_max)
    elif name == "Wish":
        return signature(u, ctx)
    elif name == "Trapdoor":
        if f is None:
            return False
        if f.big:
            f.topcut = 0.7
            stagger(u, f)
        else:
            f.skip = max(f.skip, 2)
    elif name == "Held Breath":
        t = m.TURN
        keep = [e for e in t["list"][t["i"] + 1:] if e[0].side == 0]
        lost = len(t["list"]) - t["i"] - 1 - len(keep)
        t["list"][t["i"] + 1:] = keep
        return lost > 0
    elif name == "All Bells":
        d = G["dice"].get(ctx.get("die", u.slot), {})
        return any([wake(u, r, dict(ctx, place=q)) for q, r in sorted(d.items()) if r not in ("All Bells", "Chain Link", "Parrot")])
    return True


def wake(u, name, ctx):
    key = (u.slot, name)
    if G["mark"].get(key) == m._CLOCK[1]:           # once a turn
        return False
    G["mark"][key] = m._CLOCK[1]
    k = (u.name, name)
    G["woke"][k] = G["woke"].get(k, 0) + 1
    ok = do(u, name, ctx)
    G["did"][k] = G["did"].get(k, 0) + bool(ok)
    if name not in ("Parrot", "Chain Link", "All Bells"):
        G["last"] = name
    return ok


def read(u, n, ctx):
    """A thrown number: the rune on its place wakes; a lent die is read beside it."""
    if FORCE and FORCE["left"] > 0:                 # `worth`: one waking a fight, at the band's third throw
        FORCE["left"] -= 1
        if FORCE["left"] == 0:
            q = LOOT.choice(HOME[FORCE["rune"]])
            wake(u, FORCE["rune"], dict(ctx, n=2 * q - LOOT.randint(0, 1), place=q, die=u.slot))
        return
    p = (n + 1) // 2
    G["throws"][u.name] = G["throws"].get(u.name, 0) + 1
    d = G["dice"].get(u.slot, {})
    if d.get(p) and not (d[p] == "Pocket" and G.get("laid") == u.slot):
        wake(u, d[p], dict(ctx, n=n, place=p, die=u.slot))
    if G["loan"] is not None and G["loan"] != u.slot:
        o = G["dice"].get(G["loan"], {})
        lent = G["loan"]
        G["loan"] = None
        if o.get(p) and o[p] != "Loan":
            wake(u, o[p], dict(ctx, n=n, place=p, die=lent))


def hook(att, skl, dice, out, flipped, free, follow, res):
    if att.side == 0 and att.hero and G["stack"]:
        G["thrown"] = True
        o = out[0]
        G["stack"][-1].append((att, dict(it=o[0], dmg=o[2], deg=o[1], n=o[6])))


def hold(att, skl, dice, out):
    """A player keeps a number that wakes a rune, unless turning it would fell the target."""
    d = G["dice"].get(att.slot, {})
    if not d.get((out[0][6] + 1) // 2):
        return False
    o = out[0]
    return not (o[0].hp <= m.damage(att, o[0], skl) and o[1] < 2)


def attack(att, targets, skl, rng, log, res, free=False, follow=False):
    if att.side == 1 and targets:
        t = targets[0]
        if skl["target"] == "one" and G["gone"].get(t.slot):
            G["did"][("spared", "Gone")] = G["did"].get(("spared", "Gone"), 0) + 1
            return
        if att.fate is None and G["next_foe"] is not None:
            att.fate, G["next_foe"] = G["next_foe"], None
        elif att.fate is None:
            for s, n in list(G["pocket"].items()):
                if n <= 8 and (att.big or m.damage(att, t, skl) >= 0.3 * t.max_hp):
                    att.fate = n
                    del G["pocket"][s]
                    break
    elif att.side == 0 and att.hero and att.fate is None:
        nf = G["next_friend"]
        if nf is not None and nf[1] != att.slot:
            att.fate, G["next_friend"] = nf[0], None
        elif G["pocket"].get(att.slot, 0) >= 13 and (skl["cost"] > 0 or skl is att.sig):
            att.fate = G["pocket"].pop(att.slot)
            G["laid"] = att.slot                    # the number laid down does not wake Pocket again
    G["stack"].append([])
    B["attack"](att, targets, skl, rng, log, res, free, follow)
    for u, ctx in G["stack"].pop():
        if u.hp > 0:
            read(u, ctx["n"], ctx)
    G["laid"] = None


def act(u, party, foes, rng, state, log, res, again=False):
    G.update(rng=rng, state=state, res=res)
    if G["gone"].pop(u.slot, None):
        pass
    if G["bar"] and G["bar"][1] == u.slot:
        G["bar"] = None
        m._CH.clear()
    if G["gap"] == u.slot:
        G["gap"] = None
    G["thrown"] = False
    key = B["act"](u, party, foes, rng, state, log, res, again)
    if u.hero and not G["thrown"] and u.hp > 0 and G["dice"].get(u.slot):
        read(u, 1 + int(LOOT.random() * 20), dict(it=None, dmg=0, deg=0))
    if G["again"] is u:
        G["again"] = None
        m.the_fallen(foes, party, log)
        if u.hp > 0 and any(f.hp > 0 for f in foes):
            res["pa"] += 1
            B["act"](u, party, foes, rng, state, log, res, True)
            G["again"] = None
    return key


def choose_intent(e, party, foes, rng):
    it = B["choose_intent"](e, party, foes, rng)
    bad = G.get("forgot", {}).get(id(e))
    for _ in range(8):
        if not bad or it[0]["name"] not in bad:
            return it
        e.omen_state.pop(id(it), None)
        it = B["choose_intent"](e, party, foes, rng)
    return [m.SK["Bite"], m.pick_target(e, m.SK["Bite"], party, rng)]


def crit_from(att, tgt=None):
    frm = B["crit_from"](att, tgt)
    if att.side == 0 and G.get("bar") and G["bar"][1] != att.slot:
        return min(frm, G["bar"][0])
    return frm


def cands(u, skl, team):
    if G.get("gap") is not None and u.side == 0:
        return [x for x in team if x.hp > 0]
    return B["cands"](u, skl, team)


def fight(party, foes, rng, state=None, log=None, ambush=False):
    G["stage"] = foes[0].stage
    while G["plan"] and G["plan"][0][0] <= G["stage"]:
        _, s, p, r = G["plan"].pop(0)
        G["dice"].setdefault(s, {})[p] = r
        if r == "Moss":
            G.setdefault("moss", []).append((s, p))
    for s, p in G.get("moss", ()):                   # Moss grows a place for each boss behind it, where there is room
        want = 1 + sum(1 for b in (9, 18) if G["stage"] > b)
        d = G["dice"][s]
        have = sum(1 for r in d.values() if r == "Moss")
        for q in (p + 1, p - 1, p + 2, p - 2):
            if have < want and 2 <= q <= 9 and not d.get(q):
                d[q] = "Moss"
                have += 1
    new_fight(party, foes)
    G["fights"] += 1
    for s, p in enumerate(party):
        for r in set(G["dice"].get(s, {}).values()):
            G["held"][(p.name, r)] = G["held"].get((p.name, r), 0) + 1
    res = B["fight"](party, foes, rng, state, log, ambush)
    TALLY["rounds"] += res["rounds"]
    TALLY["n"] += 1
    TALLY["win"] += res["win"]
    TALLY["left"] += m.share(party) if res["win"] else 0
    TALLY["by"].setdefault(land(None), [0, 0])
    w = sum(v for v in G["woke"].values())
    TALLY["by"][land(None)][0] += 1
    TALLY["by"][land(None)][1] += w - G.get("w0", 0)
    G["w0"] = w
    return res


LOOT = random.Random(5)
TALLY = {}


def on():
    for n in B:
        setattr(m, n, globals()[n])
    m.HOOK, m.HOLD = hook, hold


def runs(n, party, planner, seed=77):
    """n runs; planner(rng) gives each run's cuts. Returns the totals."""
    TALLY.clear()
    TALLY.update(rounds=0, n=0, win=0, left=0.0, by={})
    rng, pl = m.Rng(seed), random.Random(seed)
    tot = dict(held={}, woke={}, did={}, clear=0, mins=0.0, gold=0, throws={}, fights=0)
    for _ in range(n):
        new_run(planner(pl))
        G["throws"] = {}
        r = m.run(party, rng, 2, None)
        tot["clear"] += r["cleared"] == 27
        tot["mins"] += r["mins"]
        tot["gold"] += G["gold"]
        tot["fights"] += G["fights"]
        for k in ("held", "woke", "did", "throws"):
            for a, b in G[k].items():
                tot[k][a] = tot[k].get(a, 0) + b
    tot.update(n=n, rounds=TALLY["rounds"] / TALLY["n"], left=TALLY["left"] / max(1, TALLY["win"]),
               won=TALLY["win"] / TALLY["n"], by=dict(TALLY["by"]))
    return tot


def line(name, t):
    return "%-16s clears %5.1f%%  fights won %5.2f%%  health left %4.1f%%  rounds %4.2f  min %5.1f" % (
        name, 100.0 * t["clear"] / t["n"], 100 * t["won"], 100 * t["left"], t["rounds"], t["mins"] / t["n"])


def heroes(party):
    if party not in m.PARTIES:
        m.written_party(party)
    return m.PARTIES[party][0]


def random_cuts(pl, party, each, frm=1, birth=False, ends=True):
    out = []
    for s, h in enumerate(heroes(party)):
        d = {}
        if birth:
            d[BIRTH[h][0]] = BIRTH[h][1]
        names = [x for x in HOME if ends or HOME[x] not in (FOOL, CROWN)]
        pl.shuffle(names)
        for r in names:
            if len(d) >= each:
                break
            free = [p for p in HOME[r] if p not in d]
            if free and r not in d.values():
                d[pl.choice(free)] = r
        out += [(frm, s, p, r) for p, r in d.items()]
    return out


def found_cuts(pl, party, stones, bosses=True):
    """Stones found along the road: one birth rune each, then stones spread evenly over the stages up to the last boss,
    each to the die with the fewest; after each of the first two bosses, one stone for an end."""
    hs = heroes(party)
    dice = [{BIRTH[h][0]: BIRTH[h][1]} for h in hs]
    out = [(1, s, p, r) for s, d in enumerate(dice) for p, r in d.items()]
    stages = sorted(2 + int(25 * (i + pl.random()) / stones) for i in range(stones))
    todo = [(st, False) for st in stages] + ([(10, True), (19, True)] if bosses else [])
    for st, end in sorted(todo):
        s = min(range(len(hs)), key=lambda i: (len(dice[i]), pl.random()))
        names = [r for r in HOME if (HOME[r] in (FOOL, CROWN)) == end and r not in dice[s].values()]
        pl.shuffle(names)
        for r in names[:3] and sorted(names[:3], key=lambda r: pl.random()):
            free = [p for p in HOME[r] if p not in dice[s]]
            if free:
                p = pl.choice(free)
                dice[s][p] = r
                out.append((st, s, p, r))
                break
    return out


FORCE = {}


def worth(name, stages, n, kind="coop"):
    """The band's health left after n fights a stage (0 for a lost one) with one waking of `name` a fight; None: none.
    The same seeds for every rune, so the rooms and the first throws are the same."""
    left = []
    for sg in stages:
        st = m.plan()[sg - 1]
        for i in range(n):
            rng = m.Rng(1000 * sg + i)
            LOOT.seed(i)
            new_run([])
            G["throws"] = {}
            party, foes = m.make_party(kind, st["level"]), m.encounter(st, rng, m.party_scale(kind))
            G["dice"] = {s: {5: "Tangle", 7: "Skynail", 3: "Deep Breath"} for s in range(4)} if name in ("Chain Link", "All Bells") else {}
            FORCE.clear()
            if name:
                FORCE.update(rune=name, left=3)
            res = m.fight(party, foes, rng, {"potions": 0})
            left.append(m.share(party) if res["win"] else 0.0)
    FORCE.clear()
    return left


def main(a):
    nums = [int(x) for x in a if x.isdigit()]
    cmd = a[0] if a else "same"
    party = next((x for x in a[1:] if "+" in x or x in m.PARTIES), "coop")
    if cmd == "same":
        rng = m.Rng(77)
        x = [m.run("coop", rng, 2, None)["cleared"] for _ in range(100)]
        on()
        rng, got = m.Rng(77), []
        for _ in range(100):
            new_run([])
            TALLY.update(rounds=0, n=0, win=0, left=0.0, by={})
            G["throws"] = {}
            got.append(m.run("coop", rng, 2, None)["cleared"])
        print("no runes, 100 runs: %s" % ("the same, run for run" if x == got else "DIFFERENT"), sum(c == 27 for c in x), sum(c == 27 for c in got))
        return
    on()
    if cmd == "rate":
        n = nums[0] if nums else 300
        t = runs(n, party, lambda pl: random_cuts(pl, party, 5))
        print(line("five random", t), " fights a run %.1f" % (t["fights"] / t["n"]))
        print("throws a fight:", {h: round(t["throws"][h] / t["fights"], 2) for h in heroes(party)})
        print("%-14s %s   all   did" % ("wakes a fight", " ".join("%8s" % h for h in heroes(party))))
        rows = {}
        for r in HOME:
            by = [(t["woke"].get((h, r), 0), t["held"].get((h, r), 0), t["did"].get((h, r), 0)) for h in heroes(party)]
            w, h_, d = (sum(x[i] for x in by) for i in range(3))
            rows[r] = dict(all=w / max(1, h_), did=d / max(1, w), by={h: x[0] / max(1, x[1]) for h, x in zip(heroes(party), by)})
            print("%-14s %s  %.3f  %3.0f%%" % (r, " ".join("%8.3f" % (x[0] / max(1, x[1])) for x in by), w / max(1, h_), 100 * d / max(1, w)))
        json.dump(dict(party=party, runs=n, throws={h: t["throws"][h] / t["fights"] for h in heroes(party)}, runes=rows),
                  open(os.path.join(OUT, "rate_%s.json" % party.replace("+", "-")), "w"), indent=1)
    elif cmd == "lift":
        n = nums[0] if nums else 300
        names = [r for r in HOME if any(r.replace(" ", "") == x for x in a)] or list(HOME)
        base = runs(n, party, lambda pl: [])
        print(line("no rune", base), flush=True)
        rows = {"": dict(clear=base["clear"] / n, left=base["left"], rounds=base["rounds"], won=base["won"])}
        for r in names:
            p = {LOW: 3, ANY: 5, HIGH: 8, FOOL: 1, CROWN: 10}[HOME[r]]
            t = runs(n, party, lambda pl: [(1, s, p, r) for s in range(len(heroes(party)))] + (
                [(1, s, p + 1, "Tangle") for s in range(len(heroes(party)))] if r in ("Chain Link", "All Bells") and p < 10 else []))
            print(line(r, t), "wakes a run a hero %.1f" % (sum(v for k, v in t["woke"].items() if k[1] == r) / n / len(heroes(party))), flush=True)
            rows[r] = dict(clear=t["clear"] / n, left=t["left"], rounds=t["rounds"], won=t["won"])
        json.dump(dict(runs=n, party=party, rows=rows), open(os.path.join(OUT, "lift.json"), "w"), indent=1)
    elif cmd == "worth":
        n = nums[0] if nums else 300
        TALLY.update(rounds=0, n=0, win=0, left=0.0, by={})
        rooms = {"normal": (4, 14, 23), "boss": (9, 18, 27)}
        base = {k: worth(None, v, n if k == "normal" else n // 2) for k, v in rooms.items()}
        mean = lambda x: sum(x) / len(x)
        print("the band's health left with no waking: " + ", ".join("%s %.1f%%" % (k, 100 * mean(v)) for k, v in base.items()), flush=True)
        rows = {}
        for r in HOME:
            rows[r] = {}
            for k, v in rooms.items():
                x = worth(r, v, n if k == "normal" else n // 2)
                d = [a_ - b_ for a_, b_ in zip(x, base[k])]
                mu = mean(d)
                rows[r][k] = (100 * mu, 100 * (mean([(q - mu) ** 2 for q in d]) / len(d)) ** 0.5)
            print("%-14s normal %+5.1f (+-%.1f)   boss %+5.1f (+-%.1f)" % ((r,) + rows[r]["normal"] + rows[r]["boss"]), flush=True)
        json.dump(rows, open(os.path.join(OUT, "worth.json"), "w"), indent=1)
    elif cmd == "real":
        n = nums[0] if nums else 300
        stones = nums[1] if len(nums) > 1 else 16
        for name, pl in (("no runes", lambda p: []), ("birth runes", lambda p: found_cuts(p, party, 1, False)[:4]),
                         ("%d stones" % stones, lambda p: found_cuts(p, party, stones)),):
            t = runs(n, party, pl)
            print(line(name, t), " wakes a fight by land: " + ", ".join("%.1f" % (t["by"][k][1] / t["by"][k][0]) for k in sorted(t["by"])),
                  " gold %.0f" % (t["gold"] / n), flush=True)
    elif cmd == "die":
        n = nums[0] if nums else 300
        frm = int(next((x[5:] for x in a if x.startswith("from=")), "1"))
        hs = heroes(party)
        cuts = []
        for x in a[1:]:
            if "=" in x and not x.startswith("from="):
                h, rs = x.split("=")
                for z in rs.split(","):
                    p, r = z.split(":")
                    cuts.append((frm, hs.index(h), int(p), next(k for k in HOME if k.replace(" ", "") == r)))
        t = runs(n, party, lambda pl: list(cuts))
        print(line("these dice", t), " wakes a fight by land: " + ", ".join("%.1f" % (t["by"][k][1] / t["by"][k][0]) for k in sorted(t["by"])))
        for k in sorted(t["woke"]):
            print("  %-8s %-14s %.2f a fight, did something %3.0f%%" % (k[0], k[1], t["woke"][k] / max(1, t["held"].get(k, 1)), 100 * t["did"].get(k, 0) / t["woke"][k]))


if __name__ == "__main__":
    main(sys.argv[1:])
