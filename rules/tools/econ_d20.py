"""The run's economy, read (GOLD, DOORS=2; the run lane's spec, items 1 and 3, and "What `met` should add"): for each
party, n runs from Rng(77) with two fails allowed, as cmd_runs plays them.

    python3 rules/tools/econ_d20.py [n=300] [KEY=value ...] [parties=coop,solo,...]

Prints, per party: the full-run clear rate and minutes; where runs are lost (normal, mini-boss, boss); and over the
full runs: camps, breathers, went on; food found (every room's, the fight doors' pay among them), bought and eaten
(camps that cost one); potions bought (free or from the trader) and drunk (in fights and between them); gold earned,
spent on each ware and left at the end; the health going into normal fights (every run); doors shown and taken by
kind, and the share of picks that were not the first door shown. Food found, eaten and drunk count every stretch
played, a stretch lost and played again from the checkpoint too (the run's tally); gold and the wares bought count the
path the run kept (state's ledger, which a lost fight puts back with the rest), so earned - spent = left.

With EVENTS=1 (E2) it adds, over every run played (lost runs too, every stretch played): events met a run; for each
event, how often it was met, each answer's share (an answer taken over 85% of the time is a false choice, listed at
the end), each degree's share of its checks, and the mean gold, food, potions, health (the party's share) and Dungeon
dice it moved at once (the next fight's words are not in these); and beside them, what a fight behind a fight door
did over the same runs: the health it cost, the potions drunk in it, its minutes."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M

args = [a for a in sys.argv[1:] if "=" not in a]
kinds = ["coop", "solo"]
keys = []
for a in sys.argv[1:]:
    if a.startswith("parties="):
        kinds = a.split("=", 1)[1].split(",")
    elif "=" in a:
        M.setting(*a.split("=", 1))
        keys.append(a)
for kind in kinds:
    M.written_party(kind)
n = int(args[0]) if args else 300
stages = M.plan()
print("econ_d20: %d runs a party, %s" % (n, " ".join(keys) or "defaults"))
for kind in kinds:
    rng = M.Rng(77)
    runs, seen = [], []
    for _ in range(n):
        runs.append(M.run(kind, rng, 2, seen))
    full = [r for r in runs if r["cleared"] == 27]
    m = float(max(1, len(full)))
    lost = {"normal": 0, "mini": 0, "boss": 0}
    for r in runs:
        for s in r["lost_at"]:
            lost[stages[s - 1]["kind"]] += 1
    tot = float(max(1, sum(lost.values())))

    def avg(key):
        return sum(r["tally"].get(key, 0) for r in full) / m

    def led(key):
        return sum(r["state"].get("ledger", {}).get(key, 0) for r in full) / m
    norm = [f for f in seen if f[0]["kind"] == "normal"]
    print("%s: full run %.1f%% (%d of %d), %.1f min; losses normal %.0f%% mini %.0f%% boss %.0f%% (%d fights lost)" % (
        kind, 100.0 * len(full) / n, len(full), n, sum(r["mins"] for r in full) / m,
        100 * lost["normal"] / tot, 100 * lost["mini"] / tot, 100 * lost["boss"] / tot, sum(lost.values())))
    print("  a full run: camps %.2f, breathers %.2f, went on %.2f; food found %.2f, bought %.2f, eaten %.2f; "
          "potions bought %.2f, drunk %.2f (in fights %.2f)" % (
              avg("camp"), avg("breather"), avg("on"), avg("food"), led("foods"), avg("ate"),
              sum(r["bought"] for r in full) / m, avg("sipped") + avg("drank"), avg("sipped")))
    if M.D["GOLD"]:
        print("  gold a full run: earned %.1f, spent on potions %.1f, food %.1f, rerolls %.1f, left %.1f; rerolls bought "
              "%.2f, used %.2f" % (led("earned"), led("potion"), led("food"), led("reroll"),
                                    sum(M.purse(r["state"]) for r in full) / m, led("rolls"), led("used")))
    print("  health into a normal fight %.1f%% (%d fights)" % (100.0 * sum(f[1][0] for f in norm) / max(1, len(norm)), len(norm)))
    if M.D["DOORS"] == 2:
        deals = sum(r["tally"]["deals"] for r in full)
        print("  doors a full run, shown: " + ", ".join("%s %.2f" % (k, avg("shown") if False else sum(
            r["tally"]["shown"][k] for r in full) / m) for k in M.DOORS2))
        print("  taken: " + ", ".join("%s %.2f" % (k, avg(k)) for k in M.DOORS2)
              + "; not the first door shown %.1f%% of %d picks; traps passed %.2f" % (
                  100.0 * sum(r["tally"]["notfirst"] for r in full) / max(1, deals), deals, avg("trap_pass")))
    elif M.D["DOORS"]:
        print("  doors taken: " + ", ".join("%s %.2f" % (d, avg(d)) for d in M.DOORS))
    if M.D["EVENTS"] and M.D["DOORS"] == 2:
        evs = [x for r in runs for x in r["tally"].get("events", [])]
        print("  events met a run %.2f (a full run %.2f); %d met in all; checks %d, rolled with help %.0f%%, with a flip %.0f%%" % (
            len(evs) / float(n), sum(len(r["tally"].get("events", [])) for r in full) / m, len(evs),
            sum(1 for x in evs if x["deg"]), 100.0 * sum(1 for x in evs if x["helper"]) / max(1, sum(1 for x in evs if x["deg"])),
            100.0 * sum(1 for x in evs if x["flipped"]) / max(1, sum(1 for x in evs if x["deg"]))))
        degs = [x["deg"] for x in evs if x["deg"]]
        print("  degrees of all checks: " + ", ".join("%s %.1f%%" % (g, 100.0 * degs.count(g) / max(1, len(degs)))
                                                    for g in ("crit", "hit", "graze", "miss")))
        fd = [f for f in seen if f[5] == "fight" and f[0]["kind"] == "normal"]
        print("  a fight door's fight (%d): health %+.1f%% of the party's, potions drunk in it %.2f, %.2f min" % (
            len(fd), 100.0 * sum(f[3] - f[1][0] for f in fd) / max(1, len(fd)), sum(f[4] for f in fd) / max(1, len(fd)),
            sum(M.minutes(f[2]) for f in fd) / max(1, len(fd))))
        print("  %-20s %5s  %-28s %-31s %6s %5s %5s %6s %5s" % ("event", "met", "answers", "degrees c/h/g/m", "gold", "food",
                                                               "pots", "health", "dice"))
        false = []
        for e in M.EVENT_DATA["events"]:
            xs = [x for x in evs if x["id"] == e["id"]]
            if not xs:
                print("  %-20s %5d" % (e["name"], 0))
                continue
            k = float(len(xs))
            ans = [(a["id"], sum(1 for x in xs if x["ans"] == a["id"]) / k) for a in e["answers"]]
            ch = [x["deg"] for x in xs if x["deg"]]
            dg = "/".join("%.0f" % (100.0 * ch.count(g) / len(ch)) for g in ("crit", "hit", "graze", "miss")) if ch else "-"
            print("  %-20s %5d  %-28s %-31s %+6.1f %+5.2f %+5.2f %+5.1f%% %+5.2f" % (
                e["name"][:20], len(xs), " ".join("%s %.0f%%" % (a, 100 * sh) for a, sh in ans), "%s (%d)" % (dg, len(ch)),
                sum(x["gold"] for x in xs) / k, sum(x["food"] for x in xs) / k, sum(x["pots"] for x in xs) / k,
                100.0 * sum(x["hp"][1] - x["hp"][0] for x in xs) / k, sum(x["dice"] for x in xs) / k))
            top = max(ans, key=lambda a: a[1])
            if top[1] > 0.85 and len(xs) >= 10:
                false.append("%s (%s %.0f%%)" % (e["name"], top[0], 100 * top[1]))
        print("  answers over 85%%: %s" % (", ".join(false) or "none"))
    sys.stdout.flush()
