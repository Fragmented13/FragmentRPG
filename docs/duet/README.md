# For Claude Duet: a piece of FragmentRPG to finish by itself (Dec 22, 2026)

You help Angel with **FragmentRPG**, a turn-based RPG played inside Hytale. He does not write code and reads on a phone. Another Claude (his main
session) leads the project and works on `main` and the `lane/...` branches today with several helpers. This branch, `duet/loot`, is yours alone.
You need **Python 3.12 or later and nothing else**: no Java, no Hytale, no pictures.

## Rules
- Write only on the branch `duet/loot`. Never on `main` or a `lane/...` branch, no force push, no new branch, no pull request.
- Do not ask Angel anything: decide, and write the decision into `docs/duet/REPORT.md` with its reason.
- Commit each finished step, in plain words, and push it. A step that is half done says `wip` first.
- **A number is read off its tool before it is written.** Never from memory.
- **Our own names**: no name from another game or a tabletop game, anywhere.
- Never edit a generated file by hand (`src/main/resources/rpg/*.json` except `words.json`, `rules/results`, `rules/traces`).
- Everything the loot does stays behind the key `LOOT` (0 by default): with `LOOT=0` every fight must play as before, line for line.

## What this piece is
**What a run finds: "your die is your gear".** Every hero throws a die of its own. Runes are cut into it over a run, and a rune does something when
its number comes up, hit or miss. It never makes a hit likelier; it gives the low numbers a meaning. Beside it: charms, weapons, bottles, the day's food and
the anvil at night. The rules exist in the Python model: `rules/loot.py`, `rules/content/loot.json`, hooks marked `(LOOT)` in `rules/rules_d20.py` and
`rules/growth.py`. They were joined with today's model this morning: they load and whole runs play, no more is checked.

Read, in this order: `docs/duet/loot-report.md` (what was made), `docs/duet/loot-spec-draft.md` (the design, an older draft: where it differs from
`rules/content/loot.json`, the data is right), `docs/duet/road.md` (what a run is), `docs/duet/growth-spec.md` (the spells' evolutions the loot sits on; look
things up there), the top of `rules/rules_d20.py`.

## The work, in this order
1. **Nothing changes when it is off.** Compare `LOOT=0` with `main`: the same 300 fights and 20 runs under several settings (`GROWTH=0`, `GROWTH=2`,
   `FOES=2`, `ROAD=2`), line for line. Mend what differs.
2. **Checks on laid-out dice**, `rules/tools/check_loot_d20.py`: every rune, charm, weapon, bottle and food once, with the dice given, so that what it does is
   proven to be what its text says. See how `rules/tools/check_growth_d20.py` does it, and do it the same way. Add it to `rules/tools/check_d20.py`.
3. **Names.** A rune is called "Not Yet"; an evolution of the Healer has that name already. Rename the rune. No name twice among `rules/content/*.json`,
   `src/main/resources/rpg/words.json` and `rules/content/foes.json`: write a check for it.
4. **The words.** Every rune, charm, weapon, bottle and food gets its text in `rules/content/loot.json` by Angel's rule: *what happens, in order, with the real
   number, as you would tell a friend.* The first sentence says what it does, in 12 words or fewer; 28 words in all; no percentage, no formula, no riddle, no
   half sentence; a made-up word is explained where it stands. (He said of the old texts: "to little or too much. not enough explain or over complicating".)
5. **None is a must, none is a dud.** Write `rules/tools/loot_d20.py` after the example of `rules/tools/growth_d20.py`: each one's worth in fights with four heroes (`LOOT_GEAR` puts a thing
   on a hero from the start) and how often it wakes. Cut or lift the outliers; no small percentages ever: he does not like them.
6. **What a run finds and when**, on the journey (`ROAD=2`, `rules/road_d20.py`): about one find a stop that is worth stopping for, three strokes at the anvil
   a night. Whole journeys play with `ROAD=2 GROWTH=2 LOOT=1` without a stop: 100 for the four heroes.
7. **`docs/duet/loot-spec.md`**: the rules written so that somebody can write them in Java from that page and the data alone.

Try it: `cd rules; python3 rules_d20.py runs 20 coop GROWTH=2 LOOT=1`; the checks: `python3 rules/tools/check_d20.py` (some minutes).

When it is done, or when you must stop: `docs/duet/REPORT.md` says what is made, how each thing was checked, what is open, and what the main session
must do to take it over. Then stop; the main session joins it.
