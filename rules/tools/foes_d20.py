#!/usr/bin/env python3
"""The enemies of three lands measured (FOES=2; rules/foes.py, rules/content/foes.json). Every command plays the set `play` with
FOES=2 and whatever KEY=value follows (GROWTH=2, FO.Goblin_Mace.hp=1.3, FM.Great_Mace.mult=1.2, SET=...).

  trace ROOM [SEED] [PARTY]   one fight in a room, every line of its log (a room's id, 1-2-3, or creatures: "Spider+Wolf")
  lands N [PARTY ...]         N whole runs with today's enemies and N with these, on the same seeds: by land, each kind of fight side by side,
                              and how the runs end (add ROAD=2 for the journey)
  rooms N [PARTY ...]         every room from full health at the level it is met: what it costs (x: beside what today's enemies cost there), won, rounds, falls
  worth N [PARTY ...]         each creature's worth beside a plain one: what a room of two Trork Warriors and it costs the band, less
                              what the two cost, over what a Zombie, a Ghoul, a Wolf, an Archer and a third Warrior cost on average
  tricks N [PARTY ...]        how often each trick's events happen, a fight in which its creature stands
  texts                       every creature's card as a player reads it, with its length
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M                   # noqa: E402

F = M.F
LEVEL = {"1": 0, "2": 3, "3": 6, "mini": 4, "boss": 8}      # a day's stage in its act: 1, 4, 7; the mini-boss 5, the boss 9


def stage_of(room):
    return M.plan()[9 * (room["land"] - 1) + LEVEL[room["day"]]]


def play(names, st, kind, seed, log=None, pots=None):
    """One fight of a party in full health; names None: a room of today's enemies for that stage, as a run would draw it."""
    rng = M.Rng(seed)
    big = {"mini": M.D["MINIBOSS"], "boss": M.D["BOSS"]}.get(st["kind"])
    party = M.make_party(kind, st["level"])
    for p in party:
        p.sigc = 50 if st["kind"] == "boss" else 0
    scale = M.party_scale(kind)
    foes = M.encounter(st, rng, scale) if names is None else [M.foe(n, st, scale, big if i == 0 else None) for i, n in enumerate(names)]
    state = {"potions": {"normal": 3, "mini": 4, "boss": 5}[st["kind"]] if pots is None else pots}
    res = M.fight(party, foes, rng, state, log=log)
    return party, res, state


def cost(names, st, kind, n, seed):
    """What a fight costs the band: the share of its health it loses, a fall and a lost fight counted whole, a potion as POTION."""
    tot = won = rounds = left = downs = 0.0
    for i in range(n):
        party, res, state = play(names, st, kind, seed + 7919 * i)
        s = M.share(party) if res["win"] else 0.0
        drunk = max(0, {"normal": 3, "mini": 4, "boss": 5}[st["kind"]] - state["potions"])
        tot += 1.0 - s + drunk * M.K["POTION"] / len(party)
        won += res["win"]
        rounds += res["rounds"]
        left += s
        downs += res["downs"]
    return tot / n, 100.0 * won / n, rounds / n, 100.0 * left / max(1.0, won), downs / n


def cmd_rooms(n, kinds):
    today = {}
    M.D["FOES"] = 0
    for k in kinds:
        for land in (1, 2, 3):
            for day in LEVEL:
                today[(k, land, day)] = cost(None, stage_of(dict(land=land, day=day)), k, 3 * n, 7000)[0]
    M.D["FOES"] = 2
    print("%-9s %-70s %s" % ("room", "who", "  ".join("%-34s" % (k + ": cost    x   won%  rounds fell") for k in kinds)))
    for land in (1, 2, 3):
        for day in LEVEL:
            tot = {k: [] for k in kinds}
            for r in (x for x in F.ROOMS if x["land"] == land and x["day"] == day):
                cells = []
                for k in kinds:
                    c = cost(r["foes"], stage_of(r), k, n, 1000 + 97 * F.ROOMS.index(r))
                    x = c[0] / max(0.01, today[(k, land, day)])
                    tot[k].append(x)
                    cells.append("%11.2f %5.2f %5.1f  %4.1f  %4.2f " % (c[0], x, c[1], c[2], c[4]))
                print("%-9s %-70s %s" % (r["id"], ", ".join(r["foes"]), "  ".join(cells)))
            print("%-9s %-70s %s" % ("", "      today's enemies there cost, and the mean x", "  ".join(
                "%11.2f %5.2f                    " % (today[(k, land, day)], sum(tot[k]) / len(tot[k])) for k in kinds)))


def cmd_worth(n, kinds):
    today = ("Zombie", "Ghoul", "Wolf", "Skeleton Archer", "Trork Warrior")
    for kind in kinds:
        print(kind)
        for land in (1, 2, 3):
            st = M.plan()[9 * (land - 1) + 3]
            two = cost(["Trork Warrior"] * 2, st, kind, n, 5000)[0]
            plain = sum(cost(["Trork Warrior"] * 2 + [x], st, kind, n, 5000)[0] - two for x in today) / len(today)
            rows = []
            for name, t in F.T.items():
                if t["land"] == land and not t.get("only") and name not in ("Hedera", "Firesteel Golem", "Feastmaster", "Trork Chieftain", "Voidtaken Bear", "Void Guardian"):
                    c = cost(["Trork Warrior"] * 2 + [name], st, kind, n, 5000)
                    rows.append("  %-20s %5.2f   (won %5.1f%%, %.1f rounds)" % (name, (c[0] - two) / plain, c[1], c[2]))
            print(" land %d: two Trork Warriors cost %.2f, a plain third %.2f more" % (land, two, plain))
            print("\n".join(rows))


def cmd_lands(n, kinds):
    """cost: the share of its health a fight takes off the band, a lost fight all it came with, a potion drunk as its worth."""
    for kind in kinds:
        table, ends = {}, {}
        for foes in (0, 2):
            M.D["FOES"] = foes
            seen, runs = [], []
            for i in range(n):
                runs.append(M.run(kind, M.Rng(4000 + i), 2, seen))
            full = 100.0 * sum(r["cleared"] == 27 for r in runs) / n
            lost = {}
            for f in seen:
                if not f[2]["win"]:
                    lost[(f[0]["act"], f[0]["kind"])] = lost.get((f[0]["act"], f[0]["kind"]), 0) + 1
            ends[foes] = "%.1f%% cleared, %.2f fights lost a run" % (full, sum(lost.values()) / float(n))
            size = len(M.make_party(kind, 1))
            for act in (1, 2, 3):
                for k in ("normal", "mini", "boss"):
                    fs = [f for f in seen if f[0]["act"] == act and f[0]["kind"] == k]
                    m = float(max(1, len(fs)))
                    cost = sum(f[1][0] - (f[3] if f[2]["win"] else 0.0) + f[4] * M.K["POTION"] / size for f in fs) / m
                    table[(foes, act, k)] = (cost, 100.0 * sum(f[2]["win"] for f in fs) / m, sum(f[2]["rounds"] for f in fs) / m,
                                             sum(f[2]["downs"] for f in fs) / m, sum(M.minutes(f[2]) for f in fs) / m)
        M.D["FOES"] = 2
        print("%s, %d runs each: today's enemies %s; the lands' %s" % (kind, n, ends[0], ends[2]))
        print("  land fight   cost: today, lands'  (x)     won%%: today, lands'   rounds         falls a fight  minutes")
        for act in (1, 2, 3):
            for k in ("normal", "mini", "boss"):
                a, b = table[(0, act, k)], table[(2, act, k)]
                print("  %d    %-6s        %.2f   %.2f  (%.2f)         %5.1f  %5.1f   %4.1f  %4.1f     %.2f  %.2f     %.1f  %.1f" % (
                    act, k, a[0], b[0], b[0] / max(0.01, a[0]), a[1], b[1], a[2], b[2], a[3], b[3], a[4], b[4]))


def cmd_tricks(n, kinds):
    for kind in kinds:
        met, seen = {}, {}
        for r in F.ROOMS:
            st = stage_of(r)
            for i in range(n):
                party, res, state = play(r["foes"], st, kind, 9000 + 31 * i)
                for w in set(r["foes"]):
                    met[w] = met.get(w, 0) + 1
                for what, k in res.get("fo", {}).items():
                    seen[what] = seen.get(what, 0) + k
        print(kind, "fights:", n * len(F.ROOMS))
        for what in F.SAY:
            print("  %-20s %7.2f a fight" % (what, seen.get(what, 0) / float(n * len(F.ROOMS))))


def main():
    args = [a for a in sys.argv[1:] if "=" not in a]
    for a in ["SET=play070", "FOES=2"] + [a for a in sys.argv[1:] if "=" in a]:
        M.setting(*a.split("=", 1))
    cmd = args[0] if args else "rooms"
    kinds = [a for a in args[1:] if a in M.PARTIES or "/" in a or (a.count("+") and a.split("+")[0] in M.CLASSES)]
    for k in kinds:
        M.written_party(k)
    rest = [a for a in args[1:] if a not in kinds]
    if cmd == "trace":
        r = next((x for x in F.ROOMS if x["id"] == rest[0]), None)
        st = stage_of(r) if r else M.plan()[3]
        play(r["foes"] if r else rest[0].split("+"), st, (kinds or ["coop"])[0], int(rest[1]) if len(rest) > 1 else 1, log=print)
        return
    if cmd == "texts":
        for name, t in F.T.items():
            u = M.foe(name, M.plan()[9 * (max(1, t["land"]) - 1) + 3], M.party_scale((kinds or ["coop"])[0]), M.D["BOSS"] if t.get("trick") in ("kneel", "feast", "stone") else M.D["MINIBOSS"] if t.get("trick") in ("fed", "iron", "learns") else None)
            print("%s: %s" % (name, F.says(u)))
            if "then" in t:
                print("    then: " + t["then"])
            if F.says(u, "more"):
                print("    more: " + F.says(u, "more"))
        return
    n = int(rest[0]) if rest else 40
    {"lands": cmd_lands, "rooms": cmd_rooms, "worth": cmd_worth, "tricks": cmd_tricks}[cmd](n, kinds or ["coop"])


if __name__ == "__main__":
    main()
