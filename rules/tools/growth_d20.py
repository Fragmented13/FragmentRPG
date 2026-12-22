#!/usr/bin/env python3
"""What growth's forms and cards are worth (GROWTH=2), measured on the model. Everything runs under SET=play070 GROWTH=2.

    python3 tools/growth_d20.py rate <n> <parties> name:KEY=value;KEY=value ...    whole runs, one line a row: the clear
                                    rate, its noise, minutes of a full run, how it was lost
    python3 tools/growth_d20.py forms <n> [cls=Mage] [spell=Fireball] [KEY=value]  single fights with each form worn from
                                    the start, beside the same bar with the plain spell, on the same seeds
    python3 tools/growth_d20.py cards <n> [cls=Mage] [card=Twin Flame] [KEY=value] the same for each step of each card

    python3 tools/growth_d20.py worth <n> [cls=Mage] [KEY=value]                   what the simulated player thinks each form is
                                    worth beside its plain spell: over the turns of n fights a stage with the plain bar, its
                                    worth where it beats a Strike and the Strike's where it does not; how often it does

forms and cards play n fights at each of the stages in STAGES, a fresh band with its Signatures half full: the Mage in the
band of coop, the others in Tank+Warrior+Ranger+Healer. A row says how often the move was used a fight, the share of fights
won, "kept": the share of the band's health left as the fight ends (0 if it is lost), and "worth": how much more is kept
than with the plain spell (or without the card), with its noise (one standard error, seed by seed).
A party is a name of the model's or heroes joined by + (Tank+Warrior+Ranger+Healer). PROCS=2 uses both cores (1 if left
out). Noise: a clear rate near 65% on n runs is off by about 48 / sqrt(n) points, one standard error; the difference of two
rows by 1.4 times that. A difference under twice its noise says nothing."""
import copy
import math
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rules_d20 as M

G = M.G
BASE_D, BASE_K, BASE_NUM, SKBASE = copy.deepcopy(M.D), copy.deepcopy(M.K), dict(M.NUM), copy.deepcopy(M.SK)


def apply(over):
    """The model's numbers as they stand in the file, then the set that plays, growth, and this row's own."""
    M.D.clear()
    M.D.update(copy.deepcopy(BASE_D))
    M.K.clear()
    M.K.update(copy.deepcopy(BASE_K))
    M.NUM.clear()
    M.NUM.update(BASE_NUM)
    for name, skl in SKBASE.items():
        M.SK[name].clear()
        M.SK[name].update(copy.deepcopy(skl))
    M.setting("SET", M.BEFORE)
    M.setting("GROWTH", "2")
    for k, v in over:
        M.setting(k, v)
    M._CH.clear()
    G.forget()


def play(job):
    """n runs of a party under a row's changes: what the tables need, summed."""
    name, over, n, kind, seed = job
    apply(over)
    M.written_party(kind)
    rng, stages = M.Rng(seed), M.plan()
    out = dict(name=name, kind=kind, n=n, full=0, act1=0, act2=0, mins=0.0, lost={"normal": 0, "mini": 0, "boss": 0}, g={},
               fights=0, rounds=0)
    for _ in range(n):
        seen = []
        r = M.run(kind, rng, 2, seen)
        out["full"] += r["cleared"] == 27
        out["act1"] += r["cleared"] >= 9
        out["act2"] += r["cleared"] >= 18
        out["mins"] += r["mins"] if r["cleared"] == 27 else 0.0
        for s in r["lost_at"]:
            out["lost"][stages[s - 1]["kind"]] += 1
        out["fights"] += len(seen)
        for f in seen:
            out["rounds"] += f[2]["rounds"]
            for k, v in f[2].get("g", {}).items():
                out["g"][k] = out["g"].get(k, 0) + v
    return out


def se(p, n):
    return 100.0 * math.sqrt(max(1e-9, p * (1.0 - p)) / n)


def pool_of(procs, jobs, fn):
    if procs <= 1:
        for j in jobs:
            yield fn(j)
        return
    with mp.Pool(procs) as pool:
        for x in pool.imap(fn, jobs):
            yield x


def cmd_rate(n, kinds, rows, procs):
    jobs = [(name, over, n, kind, 77) for name, over in rows for kind in kinds]
    print("%-28s %-30s %6s %5s  %5s %5s  %5s  %s" % ("row", "party", "full", "+-", "act1", "act2", "min", "lost at"))
    for o in pool_of(procs, jobs, play):
        p = o["full"] / float(o["n"])
        tot = max(1, sum(o["lost"].values()))
        print("%-28s %-30s %6.1f %5.1f  %5.1f %5.1f  %5.0f  normal %2.0f%% mini %2.0f%% boss %2.0f%%, %.1f rounds a fight" % (
            o["name"], o["kind"], 100 * p, se(p, o["n"]), 100.0 * o["act1"] / o["n"], 100.0 * o["act2"] / o["n"],
            o["mins"] / max(1, o["full"]), 100.0 * o["lost"]["normal"] / tot, 100.0 * o["lost"]["mini"] / tot,
            100.0 * o["lost"]["boss"] / tot, o["rounds"] / float(max(1, o["fights"]))), flush=True)


STAGES = (12, 14, 18, 21, 23)           # acts 2 and 3, where every spell is known: two rooms, two mini-bosses, a boss
SPECIAL = {"Mage": "coop"}


def bouts(job):
    """n fights at each stage with this growth on one class: a list of (kept, won, rounds), and the tallies summed."""
    cls, forms, cards, n, over = job
    apply(over)
    kind = M.written_party(SPECIAL.get(cls, "Tank+Warrior+Ranger+Healer"))
    plan, out, g = M.plan(), [], {}
    for stage in STAGES:
        st = plan[stage - 1]
        for i in range(n):
            rng = M.Rng(1000 * stage + i)
            party = M.make_party(kind, st["level"])
            for p in party:
                if p.name == cls:
                    p.grown["forms"].update(forms)
                    p.grown["cards"].update(cards)
                    G.grow(p, p.grown)
                    p.hp = p.max_hp
                p.sigc = 50
            res = M.fight(party, M.encounter(st, rng, M.party_scale(kind)), rng, {"potions": 1})
            kept = sum(p.hp for p in party) / float(sum(p.max_hp for p in party)) if res["win"] else 0.0
            out.append((kept, res["win"], res["rounds"]))
            for k, v in res.get("g", {}).items():
                g[k] = g.get(k, 0) + v
    return out, g


def table(rows, n, over, procs):
    """rows: (class, name, forms, cards, the row it is measured against (its index), the tallies that count its use)."""
    jobs = [(r[0], r[2], r[3], n, over) for r in rows]
    got = list(pool_of(procs, jobs, bouts))
    m = float(n * len(STAGES))
    print("%-9s %-28s %6s %6s %6s %6s  %6s %5s" % ("class", "row", "used", "won", "rounds", "kept", "worth", "+-"))
    for r, (out, g) in zip(rows, got):
        used = sum(g.get(k, 0) for k in r[5]) / m
        line = "%-9s %-28s %6.2f %6.1f %6.2f %6.1f" % (r[0], r[1], used, 100 * sum(x[1] for x in out) / m, sum(x[2] for x in out) / m,
                                                       100 * sum(x[0] for x in out) / m)
        if r[4] is not None:
            d = [100 * (a[0] - b[0]) for a, b in zip(out, got[r[4]][0])]
            mean = sum(d) / m
            line += "  %+6.1f %5.1f" % (mean, math.sqrt(sum((x - mean) ** 2 for x in d) / m / m))
        print(line, flush=True)


def survey(job):
    """What each form of a class's spells would be worth on every turn of n fights a stage with the plain bar."""
    cls, n, over = job
    apply(over)
    kind = M.written_party(SPECIAL.get(cls, "Tank+Warrior+Ranger+Healer"))
    plan, got, real = M.plan(), {}, G.choose
    spells = [s for s in G.spells_of(cls) if s in G.OF_SPELL]

    def value(u, s, party, foes):
        return G.best_attack(u, s, foes)[0] if s["kind"] == "attack" else G.support_worth(u, s, party, foes)[0]

    def stands(u, sp):              # (the plain bar's own rally or mark still holds: a turn that would weigh no form against it fairly)
        k = M.SK[sp]["kind"]
        return (k == "rally" and "lent" in u.worn) or (k == "mark" and any(e.quarry > 0 and e.hp > 0 for e in u.opp))

    def look(u, party, foes, state, worth_only=False):
        if u.name == cls and not worth_only:
            base = value(u, u.kit[0], party, foes)
            for sp in spells:
                if sp == u.sig["name"] and u.sigc < 100 or stands(u, sp):
                    continue
                for fid in [None] + G.OF_SPELL[sp]:
                    s = G.move(sp, {sp: fid} if fid else {}, {}, cls)
                    v = value(u, s, party, foes) - (base if s["quick"] < 99 else 0.0)       # (a quick move is no turn)
                    x = got.setdefault((sp, fid), [0, 0.0, 0])
                    x[0], x[1], x[2] = x[0] + 1, x[1] + max(0.0, v) + (base if s["quick"] < 99 else 0.0), x[2] + (v > 0)
        return real(u, party, foes, state, worth_only)
    G.choose = look
    try:
        for stage in STAGES:
            for i in range(n):
                rng = M.Rng(1000 * stage + i)
                party = M.make_party(kind, plan[stage - 1]["level"])
                for p in party:
                    p.sigc = 50
                M.fight(party, M.encounter(plan[stage - 1], rng, M.party_scale(kind)), rng, {"potions": 1})
    finally:
        G.choose = real
    return cls, got


def cmd_worth(n, want, over, procs):
    classes = [c for c in ("Mage", "Warrior", "Tank", "Healer", "Ranger") if want.get("cls", c) == c]
    for cls, got in pool_of(procs, [(c, n, over) for c in classes], survey):
        for sp in dict.fromkeys(k[0] for k in got):
            turns, plain, better = got[(sp, None)]
            print("%-9s %-15s %5.1f a turn, the better move on %2.0f%% | " % (cls, sp, plain / turns, 100.0 * better / turns) + " | ".join(
                "%s x%.2f (%2.0f%%)" % (f, got[(sp, f)][1] / max(1e-9, plain), 100.0 * got[(sp, f)][2] / turns) for f in G.OF_SPELL[sp]), flush=True)


def cmd_forms(n, want, over, procs):
    rows = []
    for spell, forms in G.OF_SPELL.items():
        cls = G.FORMS[forms[0]]["cls"]
        if want.get("cls", cls) != cls or want.get("spell", spell) != spell:
            continue
        at = len(rows)
        rows.append((cls, spell, {spell: None}, {}, None, ("cast:" + spell, "quick:" + spell)))
        rows += [(cls, "  " + f, {spell: f}, {}, at, ("cast:" + f, "quick:" + f)) for f in forms]
    table(rows, n, over, procs)


def cmd_cards(n, want, over, procs):
    rows = []
    for cid, c in G.CARDS.items():
        if want.get("cls", c["cls"]) != c["cls"] or want.get("card", cid) != cid:
            continue
        keep = {s: None for s in c.get("on", ())}
        with_ = {k: G.CARDS[k]["cap"] for k in c.get("needs", ())}
        at = len(rows)
        rows.append((c["cls"], "(%s)" % ", ".join(list(keep) + list(with_)), keep, with_, None, ()))
        for step in range(1, len(c["steps"]) + 1):
            rows.append((c["cls"], "  %s %d" % (cid, step), keep, dict(with_, **{cid: step}), at, ("fired:" + cid, "free:" + cid, "laid:" + cid)))
    table(rows, n, over, procs)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("PROCS=")]
    procs = next((int(a[6:]) for a in sys.argv[1:] if a.startswith("PROCS=")), 1)
    cmd, n = args[0], int(args[1])
    if cmd in ("forms", "cards", "worth"):
        want = dict(a.split("=", 1) for a in args[2:] if a.split("=", 1)[0] in ("cls", "spell", "card"))
        rest = [tuple(a.split("=", 1)) for a in args[2:] if a.split("=", 1)[0] not in ("cls", "spell", "card")]
        dict(forms=cmd_forms, cards=cmd_cards, worth=cmd_worth)[cmd](n, want, rest, procs)
    elif cmd == "rate":
        kinds = args[2].split(",")
        rows = []
        for a in args[3:]:
            name, _, rest = a.partition(":")
            rows.append((name, [tuple(kv.split("=", 1)) for kv in filter(None, rest.split(";"))]))
        cmd_rate(n, kinds, rows or [("as it stands", [])], procs)
