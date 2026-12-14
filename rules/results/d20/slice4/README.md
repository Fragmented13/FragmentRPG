# The d20 rules as they stood on Dec 13, before styles

This folder records the rules with the bar's four skills (Angel's call of Dec 12: a level that brings a fifth skill
lets one go), his ladder (way B) and the Onrush declared first. They were tuned on Dec 12, and the Java rules played
them in 0.1.46 to 0.1.49.

The model has moved on since: styles are in it (one folder up), as Angel called them on Dec 13. `SET=slice4` puts
these rules back. With it, no hero takes a style, and the step for each hero after the first is Dec 12's.

Each file is what `rules_d20.py` printed for one command, run from `rules/` with Python 3.13; add `SET=slice4` to a
command to make its file again. The model still plays these files roll for roll: `tools/check_d20.py` holds the
trace, and on Dec 13 `runs 60` of both parties, `fights 200` and `trace 1` were compared with the committed model,
character for character.

`../slice3/`, `../slice2/`, `../slice1/` and `../core/` hold the states before this one.

New in the model since `slice3/` (Dec 12, late): **the bar's four skills**. A hero carries four skills beside its
Strike (`CARRY=4`). A level that brings a fifth asks which of the five to let go, the new one included, and the new
one takes the key of the one let go. The simulated player lets go the skill it used least from level 9 (`LETS_GO`).
`lets_go.txt`, one folder up, measures the choice.

| File | Command |
|---|---|
| `runs.txt` | `python3 rules_d20.py runs 1000 SET=slice4` |
| `runs_nh.txt` | `python3 rules_d20.py runs 1000 coop-nh solo-nh SET=slice4` |
| `met.txt` | `python3 rules_d20.py met 1000 SET=slice4` |
| `fights.txt` | `python3 rules_d20.py fights 1000 SET=slice4` |
| `tiers_coop.txt`, `tiers_solo.txt` | `python3 rules_d20.py tiers 500 coop SET=slice4` (and `solo`) |
| `parts.txt` | `python3 tools/grid_d20.py 500 coop,solo "tuned:SET=slice4" ...` (each row's keys are in `tools/tables_d20.py`, `PARTS`, with `SET=slice4` before them) |
| `trace_001.txt` | `python3 rules_d20.py trace 1 SET=slice4` |
