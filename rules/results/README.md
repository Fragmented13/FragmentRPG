# The model's saved tables

Each file is what `rules_v0.py` (rules v0.3, Python 3.13) printed for one command, from `rules/`. The Java port's
`TablesTest` plays the same command and must print the same characters.

| File | Command |
|---|---|
| `runs.txt` | `python3 rules_v0.py runs 1000` |
| `runs_nh.txt` | `python3 rules_v0.py runs 1000 coop-nh solo-nh` |
| `met.txt` | `python3 rules_v0.py met 1000` |
| `fights.txt` | `python3 rules_v0.py fights 1000` |
| `tiers_coop.txt` | `python3 rules_v0.py tiers 500 coop` |
| `tiers_nh.txt` | `python3 rules_v0.py tiers 500 coop-nh` |

`rules/traces/trace_NNN.txt` is `python3 rules_v0.py trace N` for N from 1 to 50, and `rules/traces/run_lines.txt` is
`python3 rules/tools/run_lines.py 300` from the repository's root.

The model adds lists up with Python's `sum()`, which since Python 3.12 carries its rounding error along. An older
Python gives slightly different sums, and now and then a different choice by the simulated player, so make these
files with Python 3.12 or later. The Java rules add up the same way (`Stats.sum`).
