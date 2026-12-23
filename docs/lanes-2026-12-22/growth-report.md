# Growth 2 in the reference model: report of the lane `growth`

**Closed Dec 22, 2026. The content is frozen at `aa75432`** on `lane/b-cards` (worktree `/home/claude/wt/b-cards`), `main` c4034aa merged in. **Merge the
branch at `7bdb2b5`**: after the freeze it only tidied `check_words.py` and took in `main` de25f42 (the journey's texts). The Java
twin's page is `SPEC.md` (its section 11: every change since d79d694). Numbers below were read off their tool on Dec 22 unless they say otherwise.

## What is built

| Piece | Where |
|---|---|
| The engine: parts, the simulated player, the run | `rules/growth.py` |
| Its hooks | `rules/rules_d20.py` (search `GROWTH`) |
| The content of all five classes | `rules/content/growth.json`: 92 forms, 50 cards, 15 knots, 8 trophies, 10 plain spells changed, plain growth |
| Checks on laid-out dice, and 60 whole runs of three parties | `rules/tools/check_growth_d20.py` |
| **New:** the player's texts held to the rules | `rules/tools/check_words.py`, on `src/main/resources/rpg/words.json` |
| Measuring | `rules/tools/growth_d20.py`: `rate`, `forms`, `cards`, `worth` |

One key, `GROWTH=2`. At 0 every trace, run and table plays as before, roll for roll. `growth.json` is edited by hand.

## Checks and their results (at aa75432; the ones marked * again at 7bdb2b5)

| Check | Result |
|---|---|
| `check_growth_d20.py` (every form, card step, knot, trophy, the run, 60 whole runs, 14 broken content files) | 844 checks pass, 0 fail |
| `check_words.py` * | 332 texts, 0 errors; of 110 digits made wrong one at a time it caught 109 |
| `check_d20.py` (all of the model, the two above included) * | 4193 checks pass, 0 fail |
| GROWTH=0 against nine outputs of `main` itself (`tools/same.sh`, `diff -r`) * | byte for byte the same (main de25f42) |
| `export_d20.py --check` * | the data files are what the model writes |
| 1,500 fights with random forms, cards, knots and trophies on every hero, five parties | none stopped |
| Java tests | not run: no Java was touched, and the two cores were needed elsewhere |

## What changed on Dec 22

- **The fault `enemies` found** is mended with the same line as theirs (`support_worth`), and 60 whole runs are played as a check now.
- **Settled in one pass**, the new thing cut or raised, never the headline: Obsidian Wall stops 2 blows (3); Red Harvest and Soak give back half (all);
  Thunderclap jumps for 0.6 (0.533); Through Me rolls three dice (two); Undying Light lasts 3 turns (2); Pincushion 0.145 an arrow (0.13).
- **Two forms were weaker than their spell**: the Veil and the Shared Burden had lost plain Sanctuary's halved first hit. They keep it now (field
  `haven`), and a blow aimed at someone in the Veil's mist strikes at nothing.
- **Texts**: the lead's 47 shorter ones laid in; 29 sentences mended where the rule says otherwise or a real number was missing (Landslide: up to
  {shield*0.3}; Giant: {powerhit*1.5}); 56 more only name their number another way (next line).
- **A fault in every evolution's number.** A hit is Power or Magic times what the hero's level adds (`out`: 1.12 at level 5), a mend is not. The texts
  wrote `{magic*1.6}` for both, so Fire Hawk said 24 beside Fireball's 27, though they hit alike. A text now names the move's own number
  (`{dmg}`, `{heal}`, `{shield}`, or a share of it), which also follows the data by itself; a hit that is not the move's own is `{powerhit*x}` or `{magichit*x}`.

## Measured

One row a spell. **Worth in a fight**: how much more of the band's health is left at the end than with the plain spell, in points of a hundred, ± one
standard error, on the same seeds (five stages of acts 2 and 3, 400 to 500 fights a row). **Used**: times a fight. **×**: what the simulated player
thinks it is worth beside the plain spell on the turns it could be cast.

| Spell (used a fight) | Its forms: worth in a fight, times used, what the player thinks it is worth beside the plain spell |
|---|---|
| **Mage** | |
| Fireball (0.40) | **Meteor** -0.5 ±0.4, 0.51, ×1.13 · **Ember Swarm** -0.0 ±0.3, 0.74, ×1.19 · **Fire Hawk** -0.2 ±0.2, 0.52, ×1.14 |
| Frost Bolt (1.22) | **Ice Coffin** +0.7 ±0.4, 1.47, ×1.19 · **Black Ice** +0.5 ±0.3, 1.55, ×1.27 · **Splinterfrost** +0.3 ±0.4, 1.55, ×1.13 |
| Explosion (0.05) | **Slow Fuse** -0.3 ±0.5, 0.70, ×1.38 · **Up in Flames** -0.1 ±0.2, 0.30, ×1.21 · **Heads or Tails** -0.1 ±0.1, 0.17, ×1.29 |
| Lava Wave (1.05) | **Obsidian Wall** +2.7 ±0.6, 1.59, ×1.33 · **Ashfall** +1.3 ±0.7, 1.40, ×1.23 · **Lava Wolf** -0.6 ±0.6, 1.60, ×1.33 |
| Earth Armor (0.02) | **Landslide** +0.1 ±0.2, 0.08, ×1.29 · **Standing Stones** -0.0 ±0.1, 0.05, ×1.29 · **Stone Fists** +0.1 ±0.2, 0.08, ×1.28 |
| Black Hole (0.28) | **Sinkhole** +0.6 ±0.2, 0.37, ×1.38 · **Hungry Dark** +0.1 ±0.2, 0.49, ×1.44 · **Weightless** +0.7 ±0.2, 0.40, ×1.30 |
| Inferno (0.31) | **Endless Fire** -0.2 ±0.2, 0.38, ×1.20 · **Home Fire** +0.3 ±0.3, 0.43, ×1.31 · **Ablaze** -0.2 ±0.2, 0.48, ×1.38 |
| **Warrior** | |
| Heavy Blow (2.60) | **Avalanche** -0.3 ±0.5, 3.00, ×1.17 · **Coiled Blow** -0.3 ±0.6, 2.23, ×1.15 · **Rodeo** +1.3 ±0.5, 3.24, ×1.27 |
| Cleave (0.41) | **Whirlwind** -0.2 ±0.5, 0.89, ×1.28 · **Red Harvest** +1.5 ±0.4, 0.69, ×1.18 · **Cross Cut** -0.2 ±0.6, 0.76, ×1.23 |
| Shatter (0.44) | **Clash** -0.4 ±0.5, 0.94, ×1.29 · **Broken Die** +0.3 ±0.4, 0.50, ×1.14 · **Breaking Point** -0.4 ±0.3, 0.81, ×1.15 |
| Rally (1.67) | **War Banner** -0.2 ±0.4, 1.88, ×1.14 · **Battle Cry** +0.2 ±0.5, 1.79, ×0.86 · **One Die** +0.6 ±0.6, 1.47, ×0.80 |
| Sunder (0.32) | **Thunderclap** -0.1 ±0.3, 0.55, ×1.12 · **Stolen Thunder** +0.1 ±0.5, 1.26, ×1.30 · **Crackplate** -0.1 ±0.4, 1.07, ×1.12 |
| Execute (0.90) | **Trophy** -0.0 ±0.1, 0.91, ×1.02 · **Old Wounds** -0.1 ±0.4, 0.92, ×1.24 · **Dread** -0.0 ±0.3, 0.91, ×1.13 |
| **Tank** | |
| Shield Bash (0.63) | **Battering Ram** +0.1 ±0.3, 0.72, ×1.06 · **Body Shield** +0.0 ±0.2, 0.78, ×1.18 · **Shield Throw** -0.5 ±0.4, 1.17, ×1.15 |
| Taunt (0.53) | **Red Rag** +0.7 ±0.5, 0.60, ×1.05 · **Laughing Stock** -0.1 ±0.4, 0.78, ×1.27 · **Leap Behind** -0.1 ±0.5, 0.60, ×1.10 |
| Bulwark (0.84) | **Beat That** +0.1 ±0.5, 1.20, ×1.33 · **Living Stone** +1.4 ±0.4, 0.84, ×1.25 · **Wide Shield** +1.9 ±0.4, 1.67, ×1.40 |
| Slam (0.47) | **Tremor** +0.1 ±0.3, 0.58, ×1.10 · **Upheaval** -0.0 ±0.5, 0.67, ×1.06 · **Broken Ground** +0.1 ±0.6, 1.05, ×1.34 |
| Hold the Line (0.63) | **Unbroken Line** +0.8 ±0.6, 0.67, ×1.37 · **Answer in Kind** +0.6 ±0.4, 0.92, ×1.17 · **Through Me** -0.5 ±0.5, 0.96, ×1.19 |
| Bastion (0.32) | **Fortress** +0.5 ±0.3, 0.49, ×1.60 · **Falling Wall** +0.4 ±0.2, 0.62, ×1.53 · **Giant** +0.3 ±0.2, 0.52, ×1.68 |
| **Healer** | |
| Mend (0.02) | **Firefly** +0.7 ±0.4, 0.38, ×1.20 · **High Hopes** +0.6 ±0.4, 0.25, ×1.11 · **Undo** +2.1 ±0.4, 0.37, ×1.23 |
| Smite (2.58) | **Change of Heart** +0.1 ±0.6, 2.86, ×1.28 · **Lantern** +1.4 ±0.4, 2.77, ×1.19 · **Reckoning** -0.6 ±0.5, 2.73, ×1.24 |
| Circle (0.00) | **Even Hands** +2.0 ±0.4, 0.48, ×1.49 · **Ripple** +1.3 ±0.4, 0.14, ×1.30 · **Sunny Spot** +1.2 ±0.4, 0.39, ×1.49 |
| Ward (0.22) | **Not Yet** -0.7 ±0.6, 0.72, ×1.33 · **Soak** +0.7 ±0.5, 0.73, ×1.22 · **Brave Face** -0.4 ±0.6, 0.92, ×1.25 |
| Sanctuary (0.34) | **Truce** +1.1 ±0.4, 0.68, ×1.41 · **Veil** -0.5 ±0.5, 0.55, ×1.28 · **Shared Burden** -0.3 ±0.4, 0.79, ×1.53 |
| Revival (0.46) | **Undying Light** -0.1 ±0.3, 0.47, ×1.20 · **New Friend** +1.1 ±0.3, 0.59, ×1.38 · **Noon** +1.7 ±0.3, 0.55, ×1.38 |
| **Ranger** | |
| Aimed Shot (1.33) | **Bullseye** +0.3 ±0.3, 1.94, ×1.15 · **Long Shot** -0.3 ±0.4, 1.45, ×1.06 · **Ricochet** -0.2 ±0.2, 1.59, ×1.07 |
| Pinning Shot (1.14) | **Harpoon** -0.4 ±0.5, 1.08, ×1.21 · **Pitfall** +0.6 ±0.6, 1.49, ×1.15 · **Dead Last** +0.4 ±0.5, 1.59, ×1.23 |
| Arrow Rain (0.49) | **Long Rain** -0.2 ±0.6, 1.06, ×1.36 · **Borrowed Fire** -0.3 ±0.4, 0.81, ×1.24 · **Pincushion** +0.3 ±0.4, 1.82, ×1.43 |
| Quarry (0.36) | **Pack Hunt** +1.4 ±0.4, 0.65, ×1.13 · **Blood Trail** -0.1 ±0.4, 0.63, ×1.07 · **Bounty** +0.0 ±0.5, 0.84, ×1.25 |
| Piercing Shot (0.66) | **There and Back** +0.1 ±0.3, 1.28, ×1.19 · **Skewer** +0.3 ±0.4, 1.33, ×1.28 · **Stormshaft** +0.1 ±0.4, 1.41, ×1.26 |
| Skyfall (0.22) | **Night Watch** +0.4 ±0.3, 0.42, ×1.34 · **Every Arrow** +0.1 ±0.1, 0.42, ×1.23 |

- **In fights the three forms of a spell are within two points of each other for 30 of 31 spells.** The one that is not: Obsidian Wall is 3.3 above
  Lava Wolf. If it is felt in play, its three turns are the thing to cut.
- By the player's guess nine spells are still more than 15% apart (Rally, Sunder, Execute, Taunt, Slam, Hold the Line, Sanctuary, Quarry; Arrow Rain by a hair). In fights these are
  0.1 to 1.6 points apart, so the guess is what is rough there, not the form. Trophy is worth nothing in a single fight by nature: its trick begins with the next.
- Where a spell is hardly used (Earth Armor, Mend, Circle, Explosion) its row says little.
- Rows of Lava Wave, Cleave, Sunder, Hold the Line, Slam, Ward, Revival and Arrow Rain are from the run after the settling, Sanctuary's from aa75432, the rest from
  d79d694's numbers; Fireball's four rows were played again at aa75432 and came out the same to the digit.

Whole runs against today's enemies, 200 a party:

| Party | Clears a run without growth 2 | With it |
|---|---|---|
| Tank, Warrior, Mage, Healer | 70.0% ± 3.2 | 91.0% ± 2.0 |
| the Mage with Bear, Wolf, Owl | 65.0% ± 3.4 | 78.0% ± 2.9 |
| Tank, Warrior, Ranger, Healer | 67.0% ± 3.3 | 91.5% ± 2.0 |

That is what the lead's one raise of the enemies at the end has to take back.

## First boot

Nothing: the lane is the Python model, its content and one text file. No asset, no Java, no new `.ui`. `GROWTH=0` is the switch and the default. No new
engine fact was learned (no `TECH.md`).

## What the lead must do

1. **Merge** `lane/b-cards`. No other lane has touched `words.json`; `enemies` carries the same mend in `growth.py`.
2. **a3-hud, `stage/Words.java`**: two new places in `NUMBERS` and `number()`: `powerhit` = `u.power * u.out`, `magichit` = `u.magic * u.out`. Until then the 13
   sentences that have them are left out. And a form's text is filled with the form's own move, on the evolution screen too.
3. **growth-java**: `SPEC.md` section 11.
4. **The journey and growth do not play together yet**: `ROAD=2 GROWTH=2` stops with `KeyError: 'grown'` (`road_d20.py` keeps no such state, and its lesson, its
   redraw and its night know only the old cards in `state["cards"]`). Somebody has to join them in the model before the Java can.

## My calls on rules (the first five stand by the lead's word)

1. A moved enemy spends its next action walking back, and is not moved again for two of its turns.
2. A mini-boss or boss never loses an action to a form: its next move does 0.7; where another is moved it is Staggered.
3. What a hero laid ends when it falls.
4. One cast takes at most two pips off a told blow; Afterglow, the weakness's mana and Kill Draw count once a cast.
5. Explosion no longer takes Fireball's place: the Mage learns six spells and carries four.
6. A body that has fallen gives its place to the next in ring order (its rank by seat from it on, then the other rank), for every
   move. The content asked for "the weakest", "the healthiest" or "the one worth most" in different places.
7. What comes again by itself, or is called by a card, is free: no Afterglow, no mana back, no Kill Draw mana.
8. A die that its own move has set (a coiled blow, a thrown handful, a turned die) is not flipped.
9. A Stagger that lands on an enemy while it strikes is not spent by that strike.
10. Where all that is left of a Burn lands at once, four bites are left of an endless one.
11. A blow at one member in the Veil's mist strikes at nothing; a mini-boss's or boss's turns to who can be seen, with the worse of two dice.
12. Every form of Sanctuary keeps the halved first hit.

## Cut from the content's rules, and why

A last clause went where it cost a part of its own or a sentence nobody would remember.

- **Mage.** Ember Swarm: Afterglow answers the first bolt that calls it, not the highest. Fire Hawk: no peck as it leaves.
  Black Ice: a slip loses that attack, not the next action too. Ice Coffin: a graze does nothing more. Steam Burst: whoever
  cannot be thrown is Staggered.
- **Warrior.** Rodeo: Clumsy, however long it waits. Whirlwind: a later spin is one die, whatever the reasons for two. Cross
  Cut: if the first swing fells its target, the second goes to the next. Breaking Point: a Buffet's d4 ends with the Buffet.
  Torn Ground: the stones Stagger but are not earth; Cross Cut's are not rolled. Trophy: worn from the next fight on, no question
  whether to keep the old one; Wolf, Trork Warrior, Witch and Chieftain are simpler than written.
- **Tank.** Body Shield: the held body comes before a wall. Loose Stones: no extra one for Broken Ground. Come On, Then: no
  two-turn rest. Shared Grit: the ill with the most turns, not the newest.
- **Healer.** Sanctuary: once a round, not once a turn. Undo: the status stays. Change of Heart: a kill by the turned blow is not hers.
  New Friend: strikes as her turn starts; no larger mend against a lone boss. Not Yet: a status lands as ever. Spillover: a plain
  shield. Rainbow: once a cast.
- **Ranger.** Quarry and its forms: three of the marked one's own turns. Skewer: with nobody behind it the lone shaft. Barbed
  Heads: nothing more for Harpoon and Stormshaft. Cloudburst: the second arrow in the rank she picks; a free rain frees nothing.

## The step up (the lead's rule of Dec 21)

A form keeps its plain spell's own number and adds its new thing. 65 of 92 forms played differently for it on Dec 21 (64 by their data, Pack Hunt by its
arrow); where a form was too strong beside its siblings its new thing was cut.

## What a text leaves out on purpose

`check_words.py notes` lists it: the three Black Holes make burning enemies burn once more; Heavy Blow's forms hit an exposed enemy harder; Smite's forms set
off a friend's fire; the Hungry Dark weakens a boss's next move. All are what the plain spell does, or small print for a second look.

## What is weak

- The simulated player judges many parts by a rough guess: marks, Truce, Veil, a banner's later turns, what a trophy is worth. Where
  the table says a form is weak, look at how often it was used before the form is changed.
- It never waits for a better turn: it does not save a Meteor for a full rank or set up a combo for another hero.
- Every fight in the table starts fresh. What a form does for a band that is worn down (Undying Light, Undo) shows less there.
- The cards were not measured one by one (`growth_d20.py cards` does it; about half an hour of one core).
- Enemies are as they are today.

## What the docs should gain

- `docs/design/d20-draft.md`: growth 2 in place of the pool of flat cards; the ten plain spells; the twelve calls above.
- `docs/index.md` and the d20 row of `CLAUDE.md`: `rules/growth.py`, `growth.json`, the three tools.
- The skills `change-rule` and `tune-balance`: a form, card or trophy changes in `growth.json`, then its check, then its sentence in `words.json`
  (`check_words.py` fails when a number moved), then the tools.
- `docs/status.md`: GROWTH=2 exists in the model only; the game plays GROWTH=0 until the twin is in.
