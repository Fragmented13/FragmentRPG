# The d20 rules in the simulator: the rules as taken, with the bar's four skills (2026-12-12)

Each file is what `rules_d20.py` printed for one command, run from `rules/` with Python 3.13. Angel took what the
model plays as the game's rules on Dec 11; on Dec 12 he picked way B of his ladder for the die, and that night made a
fifth skill a pick (a hero carries four beside its Strike); the Java rules
(`dev.fragment.rpg.rules`, `dev.fragment.rpg.d20` until 0.1.34) are held to these files: its `TablesTest` plays `runs.txt`, `runs_nh.txt`, `met.txt`,
`fights.txt` and the two tier tables and must print the same characters, and its `TraceTest` the 50 fight logs
below. So a file here changes only together with the model, and the Java tests then say whether the port still
follows. `parts.txt` and the folders `core/`, `slice1/`, `slice2/` and `slice3/` are the model's alone: their switches
have no twin in Java. `lets_go.txt` is the Java simulator's (below).
v0.3's tables, one folder up, went with the old Java rules in 0.1.34 (the git history before it has them). Four earlier states keep their tables and their own README,
and the model still plays each roll for roll: `core/` (step 2, the core alone: `SET=core`), `slice1/` (Angel's three
calls, class powers and creature tricks: `SET=slice1`) and `slice2/` (the rules as he took them on Dec 11, with
sidesteps and the first reactions, which the Java rules were first ported to: `SET=slice2`; his ladder as it was
measured that evening is there, `slice2/ladder.txt`) and `slice3/` (Dec 12 with his ladder, way B, and the Onrush
declared first, before the bar's four skills: `SET=slice3`; it has the tuning of Dec 12, which still stands).

The fixtures beside the tables, in `rules/traces/d20/` (made from the repository's root):

| File | Command |
|---|---|
| `trace_NNN.txt`, N from 1 to 50 | `python3 rules/rules_d20.py trace N` (from `rules/`: `for i in $(seq 1 50); do python3 rules_d20.py trace $i > traces/d20/trace_$(printf %03d $i).txt; done`) |
| `run_lines.txt` | `python3 rules/tools/run_lines_d20.py 300`: one line a run for each of the four parties |
| `run_log.txt` | `python3 rules/tools/run_log_d20.py 1`: one whole run of each party, fight by fight and roll by roll |

The Java simulator prints each of them too (`Sim`: `trace`, `lines`, `runlog`), so `diff` shows the first line
where a port and the model part ways; `runlog 3` against `run_log_d20.py 3` is the quickest wide check (about
15,700 lines). After a change to the model: `python3 tools/check_d20.py`, the tables (`tools/tables_d20.py`),
these three, `python3 rules/tools/export_d20.py` for the Java data, then `mvn -q test`.

New in the model since `slice3/` (Dec 12, late): **the bar's four skills** (his call: "if learning new spell you can
get rid of one for that one"; `CARRY=4`). A hero carries four skills beside its Strike, and its class power besides.
A level that brings a fifth lets one of the five go, the new one too, and the new one takes the key of the one let
go. Which one is `LETS_GO`'s, by class: the Tank's Taunt, the Warrior's Rally, the Healer's Circle, the Mage's
Explosion, each the skill the simulated player used least from level 9 when it carried every skill (600 runs of
both parties: 10.1%, 0.1%, 0.8% and 2.6% of that hero's actions). That is the simulated player's pick and what a
hero met at a level outside a run carries; a run in the model keeps no record of picks, since they follow from
the level. With today's kits a hero meets it once a run: the Tank, the Warrior and the Healer at level 9 (Hold the
Line, Sunder, Sanctuary), the Mage at 11 (Black Hole). `CARRY=0` plays the rules before it (`SET=slice3`), and the
model still plays `slice3/` roll for roll (`runs 60`, `fights 200` and `trace 1` were compared with the committed
model before its tables moved there, character for character). The 50 fight logs did not change: each is a fight at
level 5.

| File | Command |
|---|---|
| `runs.txt` | `python3 rules_d20.py runs 1000` |
| `runs_nh.txt` | `python3 rules_d20.py runs 1000 coop-nh solo-nh` |
| `met.txt` | `python3 rules_d20.py met 1000` |
| `fights.txt` | `python3 rules_d20.py fights 1000` |
| `tiers_coop.txt`, `tiers_solo.txt` | `python3 rules_d20.py tiers 500 coop` (and `solo`) |
| `trace_001.txt` | `python3 rules_d20.py trace 1` |
| `parts.txt` | `python3 tools/grid_d20.py 500 coop,solo "tuned:" "crits on a 20 alone (no ladder):LUCK_PER_FACE=0,CRIT_TOP=1.0" ...` (each row's keys are in `tools/tables_d20.py`, `PARTS`) |
| `lets_go.txt` | the Java simulator, from the repository's root: `mvn -q test-compile exec:java -Dexec.args="letsgo 20000"` (about 7 minutes). Its twin in the model is `python3 tools/lets_go_d20.py 1000` (about 8 minutes on two cores), whose 26 numbers `letsgo 1000` printed to the digit on Dec 12 |

`python3 tools/tables_d20.py` makes all but `lets_go.txt` again, two jobs at a time (about 14 minutes on two cores):
the two parties of a command run side by side and are joined in order, which prints what the one command does.

## What the bar's limit costs, and which skill goes (Dec 12)

Whole runs with two fails allowed, 20,000 a party in the Java rules (which play the model's runs draw for draw; on
1,000 runs a row a row is good to about 1.5 points, on 20,000 to about a third of a point):

| | four heroes | a hero with three allies | four heroes, no healer | a hero, no healer |
| --- | --- | --- | --- | --- |
| every skill (`CARRY=0`) | 67.8 | 66.9 | 59.4 | 62.9 |
| the bar's four, `LETS_GO`'s picks | 67.0 | 67.0 | 58.4 | 63.4 |

So the limit costs four heroes under a point and the others nothing that shows, and no number was tuned again: the
enemies stay at x 1.79, x 2.05 for a boss and 20% for each hero after the first. On 1,000 runs (`runs.txt`) the
same rules show 65.1 and 65.4: a 1,000-run row is that far from the 20,000-run one about one time in ten.

Which skill goes (`lets_go.txt`): every other pick of each class against `LETS_GO`'s (67.0 and 67.0), the other
classes keeping theirs. The least used is the best or within a point of it for every class: the Tank's other picks
65.1 to 66.6; the Warrior's 65.1 to 68.0 (Shatter 68.0, Sunder 67.3); the Healer's 66.3 to 67.2 (Mend 67.2); the
Mage's, four heroes and a hero with allies, Frost Bolt 67.1 and 67.0, Lava Wave 68.0 and 64.9, Earth Armor 67.7 and
66.8, Black Hole 65.5 and 64.6. Letting the new skill go every time, which is what the game's bar showed until
0.1.46 (it had room for four skills, so the fifth never showed), clears 62.6 and 64.6.

What it did in the runs (`met.txt` against `slice3/met.txt`, 1,000 runs each, so a row moves by its noise too):
fights last as long as before (every kind of fight within 0.2 rounds). The one row that moves past a few points is
act 2's boss (level 10), the first boss after the Tank, the Warrior and the Healer have each let a skill go: four heroes win it 92.7%
of the times they meet it (96.9% before). Their lost fights fall 71% in normal fights, 5% at a mini-boss and 24% at
a boss (71, 7 and 22 before).
`parts.txt` has the limit as a row ("every skill on the bar (no limit)": 68.8 and 64.2 against the tuned row's 64.8
and 66.8 on 500 runs, inside a row's noise of about 2 points there).

The tuning of Dec 12 (how the multipliers were found with the ladder and the Onrush declared first, and what those
two changes did) is in `slice3/README.md`.

## What is the model's own and not the draft's

Beside the lists in `core/README.md`, `slice1/README.md`, `slice2/README.md` and `slice3/README.md`:

- Which skill a hero lets go (`LETS_GO`): the simulated player's, by class, measured as above. A player in the
  game picks for itself; a hero met at a level outside a run (a fight of `/rpg fight`, the `fights` table) carries
  the class's pick.

- A crit face is counted from the member's own Luck at its level, allies included, and three faces is the most.
  A die of 17 to 19 is a crit only when the roll hits as well (the die with its small dice meets what it needed):
  a crit is a hit first. A natural 20 is a crit whatever it needed.
- The simulated player's sums take a crit's mean size (a natural 20's share of the crits at a quarter more).
- The simulated player declares the Onrush when the first action it would take is an attack it pays for, the
  Signature, or a blow likely to kill; once a fight, and at a mini-boss or a boss as often as it has a use. It
  judges the first action, where the first slice judged the second.

Not played: a trick for the mini-boss and the boss; anything an enemy's Agility would feed.
