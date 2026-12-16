# Elements, statuses and reactions: spec (lane `elements`, Dec 16)

What to build, in order. Every number of ours below was read tonight from `rules/rules_d20.py`, `rules/rules_v0.py`
or `src/main/resources/rpg/*.json`, or is marked **first number** (to be measured). Findings are numbered as in
REPORT.md section 4.

## The shape in one table

| Element | Hytale source | Status it leaves | Lever on the d20 | Status today? |
|---|---|---|---|---|
| **Fire** | `Ingredient_Fire_Essence`; Devastated Lands | **Burn**: 0.4 x caster's Magic at the start of its turn | damage, no die | kept |
| **Frost** | `Ingredient_Ice_Essence`; Borea | **Chill**: a d4 off its own rolls | small die off | kept |
| **Stone** | `Ore_Onyxium`; mountains of the Grove | **Stagger**: next roll the lower of two dice, 5 off | two dice | kept |
| **Storm** | `Ingredient_Lightning_Essence`; Howling Sands | **Buffet**: rolls against it add a d4 | small die on | kept |
| **Light** | `Ingredient_Life_Essence`; Temple of Gaia | **Glare** (new): blows on it crit one face lower; a Zombie under Glare cannot stand | a face that triggers | new |
| **Void** (enemies only) | `Ingredient_Void_Essence`; Hypixel's Void | **Hollow** (new): no sidestep and no flip until its next turn ends | the party's own dice | new |
| **Blade** (plain) | every blade, claw, bite and arrow | none | | kept |

Seven tags. Five for the party (four classes and three allies must cover every enemy's weakness), Void for the
enemies, Blade as the plain kind (Star Rail counts Physical as one of seven). The die has six levers; each status
owns one (finding 2). numb and cower stay what they are: a creature's trick and a class power, not elements.
Taunt, Guard and the shield stay out of this system.

Names: Fire, Frost, Stone, Storm, Light, Void and Blade are plain words; Glare and Hollow are ours. Reaction names
below are ours too. Storm and Stone replace the design doc's Wind and Earth, because the forge already pours
lightning essence for wind and onyx ore for earth: say so to Angel; the words are his to change.

---

## E1. Every move carries one element, read from the data (S)

**Why:** finding 1 and REPORT section 1: `element` is set on five skills only, Frost Bolt has none, blunt is a
separate flag, and the model reads its own tuples (`FIRE`, `LIGHT`, `BLUNT`).

**Rule (design doc):** Every move has exactly one element: Fire, Frost, Stone, Storm, Light, Void or Blade. A move
that leaves a status is of that status's element. Blunt blows are Stone.

**Data changes, `skills.json`** (`element`; `blunt` removed; `chance` replaced by `sure: true` where it was 1.0,
since `kw_lands` reads nothing else, line 717):

| Skill | element | Note |
|---|---|---|
| Strike, Heavy Blow, Cleave, Execute, Rend, Bite, Heavy Swing, Shot, Volley, Sweep, Crush, Pounce | blade | |
| Fireball, Explosion, Lava Wave, Inferno | fire | Lava Wave, Inferno `sure` |
| Frost Bolt | frost | missing today |
| Hex (witch) | frost | |
| Black Hole | storm | a pull that throws off balance (buffet) |
| Gust (Owl) | storm | |
| Sunder (Warrior) | storm | buffet; a name to revisit |
| Shatter (Warrior), Shield Bash, Slam (Tank), Maul (Bear) | stone | Maul was a plain blow |
| Smite, Daybreak | light | |
| Earth Armor | stone | a shield; no hit, no reaction |

**Keys:** none new. `FIRE`, `LIGHT`, `BLUNT` become `[s for s in SK if SK[s]["element"] == ...]`. The Zombie's
`stays_down` reads `element in ("fire", "light")`; the Skeleton's `BLUNT` (2.0) reads `element == "stone"` until E2
replaces it.

**Simulator:** every table identical roll for roll before and after (a pure refactor; `check_d20.py` and the Java
fixtures must not move). Maul becoming Stone changes nothing until E2 or E3.

**Screen:** the skill card shows the element glyph in its corner.

**Risk:** none in play; the Java data loader needs the field.

---

## E2. Weak and resist, shown on the plate (M)

**Why:** finding 5; today weakness is two one-off tricks and nothing resists.

**Rule:** A creature may be weak to one or two elements and resist one. A hit or a graze of an element it is weak
to: (1) its status lands sure, as Lava Wave's does, even on a graze; (2) the attacker gets back WEAK_MANA (half) of
the move's mana cost. An element it resists: half damage, and its status never lands. The die is read as always:
nothing changes the chance to hit (Angel's honest d20).

Why these two rewards: the status makes the weak element a setup tool (it feeds E3), and the mana answers Angel's
"a class must not feel starved" with no change to hit or damage. Chained Echoes pays a marked skill type in cost
(+ half TP), not in accuracy.

**Keys (D):** `ELEMENTS=1` (0: off), `WEAK_MANA=0.5`, `RESIST_DMG=0.5`, `WEAK_SURE=1`. First numbers.

**`creatures.json`** (new fields `weak`, `resist`; first picks, by their Hytale home and their trick):

| Creature | weak | resist | Note |
|---|---|---|---|
| Zombie | fire, light | frost | its stand trick stays (STAND 11) |
| Ghoul | light | frost | |
| Wolf | fire | frost | Borea |
| Skeleton Archer | stone, light | frost | `BLUNT` 2.0 stays as its trick; weak adds the sure Stagger |
| Trork Warrior | storm | stone | Buffet against wild swings |
| Trork Doctor Witch | stone | frost | a Stagger spoils her mend |
| Aberrant Brute (mini) | light | stone | Void-touched (E6) |
| Trork Chieftain (boss) | frost, storm (phase 1); light, stone (phase 2) | fire | E6 |

Allies take none in v1.

Coverage check (to hold in `check_d20.py`): `coop` brings blade, fire, frost, stone, storm, light; `solo` (Mage,
Bear, Wolf, Owl) brings fire, frost, stone (Maul), storm (Gust), blade. Light is missing for solo: the Ghoul and the
Brute have no weakness solo can reach. Accept (the plain hit still works) or give the Owl Light later.

**Simulator:** clear rate `coop` and `solo` (target stays about 67%, retune `COOP_DMG` only if it moves more than
3 points); share of party blows on a weakness; mana-empty turns for the Mage (should fall); share of blows into a
resist (the simulated player should avoid them: its value function multiplies by `RESIST_DMG`).

**Screen (no colour-only cue):** on each enemy plate, a row of element glyphs. Weak: the glyph in an open frame with
an up chevron. Resist: the glyph inside a small shield outline. Each glyph is its own silhouette (flame, six-point
flake, cube, bolt, sun ray, eye for Void, blade). The tip card for a move says "Weak: status sure, 5 mana back" or
"Resists: half, no Chill" before the click. Learning: in a hero's first run a weakness shows "?" until hit with that
element once; after that it is known for good (the book). Off by default in v1 (always shown); Angel's call.

**Risks:** glyphs too small at plate size (test at the game's 64 px a block; game-icons silhouettes from last
night's research); the simulated player becoming a pure "hit the weakness" machine (measure the variety per class).

---

## E3. Reactions between two seats (M) — the core of the request

**Why:** finding 1. Three payoffs in the data already pair seats; make them named, visible and bigger when two
seats make them.

**Rule:** A status on an enemy is a **primer**, marked with the seat that laid it. When a *different* seat hits that
enemy with an element that pairs with the primer, a **reaction** happens: the primer is spent, the reaction's effect
follows, and the trigger's own status does not land (it went into the reaction). A graze triggers nothing and spends
nothing. Allies are seats: a solo hero reacts with her allies. One seat on its own primer keeps today's `payoff`
(1.25), so solo play loses nothing. One pair, one result, whichever comes first (Genshin's 2x and 1.5x by order is
one rule too many for a d20 board).

**v1: four reactions** (each class has a partner in `coop`, the solo Mage has two):

| Pair | Name | Effect, and how the die decides | Who makes it in `coop` / `solo` |
|---|---|---|---|
| Frost + Stone | **Shatter** | the hit is a crit (a face that triggers: any hit becomes a crit; a natural 20 stays the better crit) | Mage + Tank or Warrior / Mage + Bear |
| Fire + Light | **Sunburst** | all the Burn's turns left deal at once, then Burn ends; on undead the blow's damage also counts as light (no stand) | Mage + Healer / none |
| Stone + Storm | **Topple** | if the trigger's die alone meets the target's Ward (the rider rule), the target loses its shown move: it shows a new one next turn. Otherwise the primer stays | Tank + Warrior / Bear + Owl |
| Fire + Storm | **Wildfire** | the Burn (as it stands, or the fire's new one) goes on every other enemy in the target's rank | Mage + Warrior / Mage + Owl |

**v2: two more** once v1 is measured:

| Pair | Name | Effect |
|---|---|---|
| Fire + Frost | **Scald** | the blow does SCALD (1.5) times; both statuses end. Needs two seats with fire and frost (a Fire Mage and an Ice Mage in one party, or a future class) |
| Frost + Storm | **Whiteout** | the Ice Mage's chill for one roll: the lower of two dice, and the action lost if the kept die shows `ICE_LOSE` (4) or less |

Left out on purpose: Fire + Stone, Frost + Light, Stone + Light, Storm + Light. Four pairs without a reaction keep
the table to six and leave Light and Stone as partners, not hubs. Opposites do not cancel in v1 (Magicka's rule):
a Fire blow on a Chilled target is a reaction only in v2.

Payoff today becomes: Smite on Burn by another seat = Sunburst; Maul on Chill by another seat = Shatter; Black Hole
on another seat's Burn = Wildfire; Heavy Blow (blade) on Buffet stays a payoff.

**Keys (D):** `REACT=1` (0: off, payoff as today), `SHATTER=1`, `SUNBURST=1.0` (share of the remaining Burn dealt
at once), `TOPPLE=1` (0: off; 2: no rider needed), `WILDFIRE=1`, `SCALD=0` (v2: 1.5), `WHITEOUT=0`,
`REACT_SAME=0` (1: a seat may react with its own primer, for measuring). Primer owner: a field `burn_by`,
`chill_by`, `stag_by`, `buffet_by` on each unit (the seat's index).

**Draw order** (the docstring's rule): a reaction draws nothing new. Shatter and Topple read the dice already rolled;
Wildfire copies values. The Java rules stay roll for roll with the model.

**Simulator should measure:**
- reactions a fight, by pair, `coop` and `solo`; share of fights with one or more (aim: most fights have one);
- **no pair above 40% of all reactions** (a solved pair), and no class whose partner pair falls under 10%;
- enemy shown moves lost to Topple: cap at about the share Stagger took when it was hard (`STAGGER_SOFT=0`
  measured and left out on Dec 10; results/d20). If Topple goes over 8% of enemy turns, require the target to be
  Staggered *and* Buffeted, or let bosses ignore it;
- clear rate with `REACT=1` vs `REACT=0`, both parties; then retune `COOP_DMG` back to the target;
- the simulated player that sets up on purpose (a value term: a primer's worth to a partner who acts before the
  target) against one that does not. The gap is how much planning pays. If it is under 2 points, the reactions are
  too small to plan around.

**Screen:** the primer glyph on the enemy plate with a small seat mark (the hero's own mark, or the ally's head).
When the hovered move would react, the tip card says the reaction's name and what it does ("Shatter: a hit is a
crit"), and the target's primer glyph pulses. In the world: one short effect per reaction (a crack, a flare, a
toppled body, flames jumping along the rank), a basic first look (Angel, Dec 12). The log line names both seats:
"Tank's Stone shatters the Mage's Chill".

**Risks:** a reaction nobody notices (the tip card and log line are the cure); Topple too strong; Shatter making
Frost the only right opener (watch the pair shares); four icons on a plate at once (a plate shows at most two
statuses plus the weakness row; more collapse to "+1").

---

## E4. Glare, Light's status (S)

**Why:** finding 7: the Healer's element matters only on undead; the crit face is a free lever.

**Rule:** Smite leaves Glare for GLARE_TURNS (1) turn. Party blows on a Glared enemy crit one face lower than the
roller's own crit face (GLARE_FACE 1; past the `CRIT_FACES` cap by one, 16 at most). A Zombie under Glare cannot
stand. The hit chance is untouched: Glare turns hits into crits, never misses into hits.

**Keys:** `GLARE_FACE=1`, `GLARE_TURNS=1`; `skills.json` Smite gets `kw: "glare"`, `turns: 1`. Daybreak stays a
class power with no status.

**Simulator:** crits a fight on Glared targets; Healer's share of the party's damage (it should rise a little);
whether the simulated player Smites more often.

**Screen:** a sun-ray glyph; the tip card for an attack on a Glared target shows "crit on 17+" with the number.

**Risk:** small and hard to feel. If the gain is under one crit a fight, make it two faces.

---

## E5. Allies answer (S) — the solo player

**Why:** finding 7; the brief's "a solo player with three allies".

**Rule:** An ally that can make a reaction on an enemy primed by another seat takes that move, unless a party
member is under a third of its health and the ally can mend or guard it. The ally's move for the coming turn is
shown on its plate as the enemies' are, so the player can prime for it.

**Keys:** `ALLY_ANSWER=1`. Allies' elements come from E1 (Bear Stone, Owl Storm, Wolf Blade).

**Simulator:** reactions a fight in `solo` (compare to `coop`); solo clear rate.

**Screen:** the ally's next move on its plate with its element glyph; nothing else new.

**Risk:** the Wolf has no element, so it never answers. Give its Howl or Rend an element in a later pass (Storm, a
howl that throws off balance) if solo reactions fall short.

---

## E6. Void, Hollow, and the two big enemies (M)

**Why:** findings 6 and 7; the Brute and the Chieftain have no trick; Void is Hypixel's own antagonist.

**Rules:**
- **Aberrant Brute: Void-touched.** Its Sweep is Void: a hero it hits is Hollow until the end of its next turn (no
  sidestep, no flip). And it **feeds**: at the start of its turn it eats one primer on itself (the oldest) and mends
  VOID_FEED (0.05) of its health. A primer on the Brute must be cashed the same round: it teaches reactions by
  punishing a slow setup.
- **Trork Chieftain: war paint.** At ENRAGE (`BOSS.enrage` 0.5 today) his paint changes: his weaknesses and resist
  swap to the phase 2 row of E2, shown a turn ahead on his plate ("next turn: weak to Light, Stone"). His Howl
  clears every primer on his side (a counter that is shown, as his move, a turn ahead).
- Bosses ignore Topple's lost move; a Topple on a boss takes his move's damage down by TOPPLE_BOSS (0.3) instead.

**Keys:** `VOID=1`, `HOLLOW_TURNS=1`, `VOID_FEED=0.05`, `PAINT=1`, `TOPPLE_BOSS=0.3`, `HOWL_CLEARS=1`.
`creatures.json`: Brute `trick: "void"`, Chieftain `trick: "paint"`, `weak2`, `resist2`. `skills.json`: Sweep stays
blade for the Chieftain; the Brute gets its own `Void Sweep` (`element: "void"`, `kw: "hollow"`, same `mult` 0.9).

**Simulator:** mini-boss and boss win rates (from `fights`); sidesteps lost to Hollow; primers eaten; boss fights
with a Topple. Retune `MINIBOSS.dmg` and `BOSS.dmg` only if the act clear moves.

**Screen:** Hollow as an eye glyph on the hero plate, its sidestep pips struck through. The paint change as a
shown move on the boss's plate.

**Risk:** Hollow hurts most the heroes with the most Agility; a cruel feel if it lands before a big blow. Measure
sidesteps lost a fight; cap at one Hollow on the party at a time if needed.

---

## E7. Seals on the shown move (L) — the strongest planning tool, after v1 is proven

**Why:** finding 4 (Sea of Stars' locks: a shown cast with typed locks; each lock broken lowers it, all broken
cancel it).

**Rule:** A mini-boss's and a boss's big shown move (Heavy Swing, Crush, Void Sweep) carries SEALS seals, each an
element from the creature's `weak` list, shown with the move a turn ahead. A hit (not a graze) of a seal's element
breaks it. Each seal broken takes SEAL_CUT off the move's damage; all broken: the move is spent and the creature is
Staggered. Seals are not a new resource and nothing changes the hit chance: four seats plan who breaks which.

**Keys:** `SEALS=0` (v2: mini 2, boss 3), `SEAL_CUT=0.2`, `SEAL_BREAK_STAG=1`. The creatures' old `resolve` field
(2 to 6, from rules v0, unread by the d20 rules) could hold the count; I would add `seals` instead, to avoid a
second meaning.

**Simulator:** boss moves weakened and cancelled; boss win rate; boss fight length; a party missing an element
(solo against the Ghoul) must still clear.

**Screen:** the seals as glyphs in a row under the boss's shown move; each broken one goes dark with a crack. No new
panel.

**Risk:** the most icons on one plate; build it only if E3 shows that players read primers.

---

## Order of work and what the first version is

| Step | Item | Size | Makes two players plan together? |
|---|---|---|---|
| 1 | E1 tags | S | no, groundwork |
| 2 | E3 v1: the four reactions, with REACT_SAME 0 | M | **yes: this is the smallest version that does** |
| 3 | E2 weak and resist | M | yes (a weakness feeds a primer) |
| 4 | E4 Glare, E5 allies answer | S each | Healer and solo join in |
| 5 | E6 Void and the two big enemies | M | bosses push back on reactions |
| 6 | E3 v2 (Scald, Whiteout) with subclasses | S | Fire and Ice Mage together |
| 7 | E7 seals | L | the deepest |

**The smallest first version** is E1 + E3 v1: one data field and four rules. It already makes the Tank wait for the
Mage's Chill, the Healer Smite after the Mage's Fireball, and the Warrior hit the Tank's Staggered target with
Sunder. It changes nothing on the plate but one glyph and a tip line.

## What the simulator should measure first (for the `core` lane or the next session)
1. E1 alone: identical tables (refactor check).
2. E1 + E3 v1, `fights n=1000`, both parties: reactions a fight by pair, Topple's share of enemy turns, damage share
   by class.
3. `runs n=1000` with `REACT=0` and `1`: clear rate both parties; retune `COOP_DMG`.
4. A setup-aware simulated player against today's: the planning gap.

## Risks for the whole system
- **Too many icons.** Budget per plate: two statuses, the weakness row (at most three glyphs), one seal row on big
  enemies. Shapes, never colour alone.
- **A solved best pair.** The 40% rule above; Void feeding and the Chieftain's Howl are the built-in counters;
  resists move the best pair fight by fight.
- **A status nobody can read in the game.** Each one owns a different lever and says its number on the tip card
  ("d4 off", "crit on 17+"). If a status cannot be said in four words, it is cut.
- **The Java rules must stay roll for roll**: no reaction may draw a die of its own.
- **Angel's words.** Element names (Storm and Stone for the doc's Wind and Earth) and Void as enemies-only are my
  calls tonight; the doc should mark them Proposed.
