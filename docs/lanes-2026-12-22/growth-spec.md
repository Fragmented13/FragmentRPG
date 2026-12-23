# Growth 2 for the Java twin

The original is `rules/growth.py` (branch `lane/b-cards`, worktree `/home/claude/wt/b-cards`) with its hooks in
`rules/rules_d20.py` (search `GROWTH`) and its content in `rules/content/growth.json`. This page says how it hangs
together, in which order things happen, where every die is drawn and what every line of the log says. Where a sentence
here and the code differ, the code is right; tell the lead.

`python3 rules/tools/check_growth_d20.py` holds one hand-worked check for every form, every step of every card, every
knot and trophy, on laid-out dice (838 lines at this writing). Port the checks first: each is a scene of a few lines, and
a scene fails on one die too many or too few, so it also holds the order of the draws.

## 1. Switches

| Key (D) | Play | Meaning |
|---|---|---|
| `GROWTH` | 2 | 0: today's rules, roll for roll; nothing below is called |
| `GROW_FORMS`, `GROW_CARDS`, `GROW_PLAIN` | 1 | measuring switches |
| `FORCE` | "" | `"Fireball:Meteor,Twin Flame:3"`, the simulated player's forms and cards |

With `GROWTH` on, `CARDS`' pool, upgrades and evolutions are never dealt. A subclass and its price stay as they are.

## 2. The content file

`growth.json`: `base` (what changes of a plain spell), `forms`, `cards`, `knots`, `trophies`, `plain`. The engine knows
parts, never names: the only names in it are Strike, Heavy Blow (Payback's, as today), Rally (a stolen howl) and
Daybreak. `errors(data)` is the validator: port it whole, a file with an unknown word is refused at start.

- **form**: `id, cls, base` (the spell), `line`, `fields`, `rows`. A form names only what differs from its plain spell.
- **card**: `id, cls, tag, cap` (steps), `steps`, `mods`, `rows`, and maybe `on` (spells: offered
  only while one is on the bar or is the Signature), `of` (`react`, `power`, `lays`: the same for a reaction, a class
  power, a status), `as` (by form id: other `mods` and/or `rows` for that form in place of the card's).
- **knot**: a card with `needs` (two cards), one step.
- **trophy**: `id` = the creature's name, `name`, `line`, `mods`, `rows`; worn by whoever has the form with the verb `trophy`.
- The player's texts are in `words.json`. `line` and `steps` are short names for whoever reads this file; `cap` (a knot: 1) is
  how many steps a card has.
- **mod**: `{"key", "add"|"mul"|"set": [one value a step]}`; null leaves that step alone. A key is `field@Spell`,
  `field@kw:burn`, `field@ground:fire`, one of `OWN` (below), or one of today's `PARAM_KEYS` / `STAT_KEYS`.
- **row**: `{"when", "faces"?, "if"?, "do": [verbs], "from"?, "to"?}`; `from`/`to`: the steps on which the card has it.
- **verb**: `{"verb", "who"?, its arguments, "big"?: [verbs for a mini-boss or boss in its place], "alone"?: [verbs when it
  could not be done]}`; `x, turns, n, max` may be a list, one value a step.

The words are listed, each with its meaning, in section 1 of `growth.py`: `FIELDS` (what a move may have, with its
default), `OWN` (a hero's numbers), `WHENS`, `IFS`, `WHO`, and the enums beside them. Copy those comments: they are the
rules of each field.

### How a hero's move is made (`move`, `regrow`)
1. `FIELDS`' defaults, today's spell over them, then `base[spell].fields`, then the form's `fields`.
2. The mods of the hero's cards in the order taken (`as[form]` in place of the card's own), folded per field: the last
   `set`, else base and adds, then the muls. `add` on a list appends.
3. `rows`: the cards' in the order taken, then the form's, or the plain spell's base rows if it has no form. Rows of the
   fight's moments (`turn, struck, spared, ally_spared, falls, combo, react, power, sidestep, stone, guard, bite,
   sprung`) go to the hero's `ev`, by moment: the cards' and the trophy's first, then those of the moves on the bar.
4. `skill` and `reach` in a row's `if` are settled here: a row that cannot apply to this move is not on it.
5. `by[field]` = which card or form set a field; `own_by[number]` = which card gave a number. The log and the stage name it.
6. A trophy's mods and rows are laid over every move last.

A hero carries four spells of all it has learned (`carried`): as a fifth comes, the first of `LET_GO`'s order that has no
form goes. The Mage's Explosion no longer takes Fireball's place.

## 3. What a unit and a fight carry

On a unit: `at` (the rank it was moved into, `"away"`, or null), `worn` (marks by name: `{turns, by, src, ...}`; a mark
counts down as its bearer's turn starts, 99 = until used), `aegis` (its shield's traits), `things` (what it has laid, a
list in order), `gn` (counters of this fight, by name), `own`, `own_by`, `ev`, `gold` (kept over fights), `cast`.
All but `gold`, `own`, `own_by`, `ev`, `grown` are new each fight.

- **Field**: the fight: sides, dice, log, tallies `res.g`, `todo` (below), `lent`, `gone`, `nailed`.
- **Cast**: one use of a move, whole, however many rolls: `shares` and `mains` of the roll in hand; `landed, struck, hits,
  grazes, kills, rolls`; what counts once a cast (`glowed` Afterglow, `fed` the weakness's mana, `drawn` Kill Draw, `pips`:
  two at most off a told blow); `die` (a face given to the next roll); `forced`; `first, last, other` (its dice); `paid`
  (the mana it cost; 0 for whatever comes again by itself or is called by a card: such a cast has no Afterglow, no
  weakness's mana, no Kill Draw mana).
- **Blow**: one reading on one body, as rows see it. `before` = the ills the body wore before the blow. `rider` = the die
  alone met its Ward (or a crit, or a weakness).
- **Thing**: `kind` one of cast, coil, perch, beast, wall, pool, banner, die, snare, watch, held, link, shaft, shut, stance,
  ground, lantern; `turns` counts down as its owner's turn starts; it ends when its owner falls.

**`todo` and `whole(f)`.** What a move calls while it is being read (free Strikes, bolts, Follow Shots, dives, lightning,
a bomb that goes off, a second roll on all) waits in `todo` and runs, first in first out, when the move is whole: at the
end of `play`, of a turn's start, of an enemy's action, and once more after each member's action in the fight loop. What
those ask for is added at the end.

## 4. The attack, hook by hook (`rules_d20.attack` with GROWTH)

Order of draws in one roll, unchanged but for the marked ones: **[given die: nothing drawn]** the d20 · a second d20 if any
target has a reason · the attacker's Chill d4 · a chant's d4 · (a subclass's) · its owed d4 · **[a banner's or a Rally's
die, then each die it is owed, in the order given]** · each target's Buffet d4.

1. `in_hand`: a member's roll without a Cast gets one (an ally's move); its spell gets the default fields.
2. Step Ins read as today (`STEP_SELF`: he covers himself too; not while he is `away`).
3. Terms (`rolled`): `terms()` changes the number (plates off an enemy, plates on him; `GUARD_PHALANX`) and the reasons:
   higher: a brave shield, two wild turns; lower: Clumsy, a taunt with `jeer`, wary, a goad with `GOAD_CLUMSY`. All reasons
   are counted; one of each cancels. `standing_die` gives the size of a lent die (`_D4` code + 100 x sides for the odds).
4. `take_die`: the cast's own die; else the band's open die; else a die held over an enemy. A given die is not flipped,
   nor is a move of two passes.
5. The roll, `outcome`: per body, `other_way` first (one rank reads the die, the other 21 less it), then `degree`, then
   `reading` (halves, count, a quarry's 1 and 2, gold faces, a contest won, a pair: crits; for enemies cracked, pinned, shut
   faces). A count does damage x the face, no crit factor. Damage x the body's share.
6. `spent`: Clumsy goes, wary bodies are noted. A Stagger is spent at the end of the attack, but only one that was there
   when it began.
7. Flips as today, then `flipped` (`FLIP_FATE`). Second Sight as today. An enemy's roll: `turned` (`FOE_FLIP`, once a fight).
8. `rolled_on`: the cast keeps its dice; a miss paints gold; walls that count or are beaten; a cracked die has a roll
   less; lucky numbers. Then `slips` (ice): the attack is lost.
9. Afterglow is lit (`glows`) by the first body's face (of a move read both ways, by any), once a cast, if it was paid for.
10. Each body, in order: `blow` (the Blow, tallies) · a covering Step In's rows of `react` · whose Payback answers
    (`payer`) · a miss: `missed`, next body · `before` (rows that make a crit; the fourth beat; ice; a lone shaft) ·
    the reaction between seats (a splash only with `splash_reacts`; `keeps_ill`) · a told blow on a Guard, a haven, a
    Guard's sidestep, a stone or sidestep (`saver`, `saves`), in this order, each making it a graze · damage: `land` ·
    log line · the reaction's effect, then `combo` · Vigil · a Zombie stands up · `killed` · the move's status if `brings`
    says so, then `laid` · a splash stops here after `after` · pips of a told blow (two a cast) · `after`.
11. Then: the weakness's mana (paid casts), the Stagger, Afterglow (`echo_share` of what was done to each, `echoed`,
    `echo_more`), Paybacks, Kill Draw, Follow Shots into `todo`.

`after`, for a member's blow, in this order: a splash's own status by name · a branded shield's Stagger · half of it mends
him (`LAST_STRAW` 2) · the rows (cards first) · the arrow stays in the body · counts · a perch settles · lanterns · links ·
the quarry · a shaft calls its lightning. For an enemy's blow: `told_of`.

`told_of`: keep the last blow and the wound · a wary striker that failed is dazzled · the stance `answer` · `struck` (hit,
crit) or `spared` (graze, miss) rows of who was struck; on a graze also its `struck` rows that ask `shield_took` · the great
shield's owner's rows that ask it · of a blow that did not hit, every other hero's `ally_spared`, in seat order.

`fallen(t)`: once a body. A member's things end. An enemy: whoever held its place steps back · what sat on it dives, a
bomb on it goes off (todo) · its mark pays and jumps · every hero's `falls` rows in seat order · Swift-Nock-like Follow Shot.

## 5. A move's shape (`cast`, `throw`)

`cast`: `coil` is rolled now (d20, a second for a reason) and laid; `later` is laid, nothing rolled; else `throw`; `lasts`
lays it to come again at `lasts_x` of its size. `throw`, in order: rows of `cast` · a contest (his d20, a second for a reason; its d20 or the die held
over it, a second for a reason; his Chill's d4; its Chill's d4; a tie is his; he may flip) · the volley at the place · for
each `extra` a volley at `next_place` (a move of many dice throws more dice instead) · after each, the casts its rows asked
for (`repeats`) · the way back (`passes`: the hindmost first, 21 less the die, or of two dice 21 less the other) · the spins
(one d20 each; it must beat the last; each at `spin_x`) · rows of `whole` (they read the cast's first die) and what those ask for · ground ·
a second move (`then`, todo) · what stays (`leaves`) · its stance · its aftershock.

- **Place**: `("body", b)`, `("rank", r)` or `("all")`. A body that fell gives its place to the next in **ring order**: its
  rank by seat from it on and round, then the other rank by seat. A rank that emptied, to whoever is left.
- **volley**: n dice; `pairs`: all drawn before the first is read (one flip may make a pair). `spread` round, one, sides.
- **roll**: targets, then the splashed bodies (`splashed`), all off one die, each against its own number.
- A bomb whose bearer has fallen reaches the others at its splash only.

## 6. Turns

Start of a fight: flips and stones (`fight_starts`), the order, round 1's showing, then `opens` (a mark, a free Strike).
Each round: `round_starts`. A body nailed last (`order` = -101, -102, ...) in a round before its turn moves to that round's
end (`late`, asked once).

A unit's turn: `upkeep_before` (its Burn and shield are kept in mind; fire or light ground under it: harm or mend, no
roll) · today's upkeep · `turn_starts`: `bite` rows of who laid a Burn that bit · its fall · a shield run out ends · marks
count down · a shield grows · a hero's `run_things`, in the order laid · its `turn` rows · `whole`. After a hero's turn:
`turn_ends` (wounds that wait, the lights' count).

`run_things`, each a turn less: a cast lands (`n` 0 every turn, 1 when due; a mend finds the most hurt), an open die climbs
and may fall, a beast bites, a perch goes, a shaft calls its lightning, a wall's rows go down, a banner's die
grows by 2; at 0 turns it ends (a wall with `crash` falls on their front; `away` runs home).

An enemy's action: `holds_back` (a watch shoots it; ice; the walk back) · the move is taken from its showing ·
`comes_to_nothing` (void, hush, float) · `enemy_blow`: barbs bite · `on_its_way`, in this order: bare hands, turned on its
own side, a veil, a pit, one who takes every blow, a held body, a wall of stone · the attack · `whole` · last straws · `acted`.

A moved enemy (`at`) walks back with its next action while another of its side stands in front, and is then braced: not
moved for two of its turns. A mini-boss or boss is never moved and never loses an action: its next move does 0.7.

A member's action: Grit or Draw Deep (then rows of `power`), a potion, then `quick`: a stolen move, a quick Daybreak, a
thrown potion, a quick spell. Then `play`: `pay` (mana, or half as much health: `OVERDRAW`) · the rhythm (`BEATS`) · Steady ·
rings · `cast` · `both_dice` · `next_time` · a second swing; or `play_support`; then `whole`. An Onrush's turn: `more_actions`.

## 7. The run

- Plain growth: `plain[cls][number] = [points, every]`: points x floor((level - 1) / every) on health, Power, Magic, mana.
- `offer`, each even level, each hero in seat order. Draws: if it holds a card with a step left, one unit against `UP_LEAN`
  (under it one pick among those); if a knot may be taken, one unit against `KNOT_START + KNOT_STEP x` the offers since the
  last that showed one (under it one pick); one weighted pick for each open slot of `UP_OFFER` (`UP_TAG_W` for a tag held);
  if every slot is a step more and something new is left, one pick for the last slot; then the taker's own weighted pick
  (a player chooses instead).
- `evolve`, after a mini-boss and a boss is beaten, each hero: one pick of the spell among those on the bar and the
  Signature that have no form, one pick of the form. A player chooses both.
- `after_fight`: a trophy is worn from the next fight on. Gold faces go at a camp (`GOLD` 3) or with the fight.
- State: `grown[seat] = {forms: {spell: form}, cards: {card: step} in the order taken, trophy}`, in the checkpoint too.

## 8. The log

A card's or form's own line is `"    <hero>'s <card or form>: <what>"` (`Field.tell`; four spaces). Other lines (`say`) are
as they stand in the code. A cast's own line shows the form's name in place of the spell's; a splash adds ", a splash", a
haven ", in the haven: a graze", a die read on its other side ", reads a N". `res.g` tallies are for measuring: the twin
needs them only to print the measuring tool's tables.

`grep -n 'f.tell(\|f.say(' rules/growth.py` lists all 145; the text is part of the rules (traces compare it).

## 9. What the game needs and what only the simulator needs

Sections 1 to 11 of `growth.py` are the rules. Section 12 (`worth_at`, `attack_worth`, `support_worth`, `choose`, ...) and the
choices marked "the simulated player" in the others (which flips, when a coiled blow falls, which die is taken, when stones
are thrown, when a quick move is used) are the player's own choices in the game: the twin asks the player there. They are
needed line for line only for run traces. Suggested order: moves and data (2), the state and hooks (3, 4), the shape (5),
turns (6), the checks; then the run (7); the simulated player last.

A player's choices that need a question or a key in the interface: which form of which spell; the card; a flip; which rank or
enemy (as today); Coiled Blow: let it fall or wait; One Die and Frozen Die: take that die; Heads or Tails: which rank reads
the die; Rockfall: throw the stones; Swift-like answers fire by themselves.

## 10. Changed after the first version (100d56c)

Rules: `spin_x` (a later spin's share), `lasts_x` (the share at which a move or mend comes again), `perch` is 1 or 0 (the hawk no
longer pecks as it goes), `soak` and `sears` are shares, a slip on ice loses that attack alone, a Circle that lights ground mends
the band as well, Borrowed Fire without a lender is the plain Arrow Rain, Pack Hunt's arrow is a whole Strike. `rule` left the file.
Everything else is numbers in `growth.json`.

## 11. Changed after d79d694 (the content is frozen; the commit is in REPORT.md)

No name of a form, card, knot, trophy, verb, moment or condition changed; no draw was added or moved. One field is new: `haven`.

**Rules**
- `on_its_way`, the veil: a blow at one member whom the veil hides (`hidden(tg[0])`, he does not taunt, the striker is not big) strikes at
  nothing: tally `lost in the mist`, the line `    <hero>'s Veil: <enemy> strikes at nothing`, no roll, its action is spent. It is asked before
  the older branch, which stands for a big one and for a member who is `unseen`: that blow turns to who can be seen, Clumsy.
- `haven` (field, 0; Veil and Shared Burden have 1): `take_stance` lays the haven as a second thing right after the move's own stance, with the same
  turns and the same source: a form of Sanctuary keeps what the plain one does (the first blow at each member a round only grazes). It returns
  the first of the two (the veil's `rank` is set on that one). Both end in the order laid: two lines `stance over`.
- `support_worth`: `p` is worked out before the `if` that asks whether a wall stands already (it stopped a run; found by `enemies`).

**The simulated player** (needed for run traces only)
- `worth_at`: a move whose status is for their front rank alone (`kw_on`) is weighed without it on a back body.
- `attack_worth`: broken ground counts 0.1 of a turn for each on it (it was 0.15).
- `support_worth`, `cover`: `haven` = 0.4 of all that is shown (half as much again if somebody is doomed), for the stance haven or the field; a veil is
  worth 0.6 of the shown blows **at one** (`one`) aimed at the rank it hides, those doomed twice, and half of `haven`, and hides the rank where the
  former is most; a shared burden y = 0.25 + x / (n + x) of all that is shown (1.8 times if somebody is doomed), x the light's shares, n who stands,
  and 1 - y of `haven`.
- `heal_worth`: an undying light 0.3 x its turns x the full health of whoever is doomed.

**Numbers**

| Form | Field | Was | Is |
|---|---|---|---|
| Obsidian Wall | `leaves.n` | 3 | 2 |
| Red Harvest (and with Torn Ground) | `reap` x | 1.0 | 0.5 |
| Soak | `soak` | 1 | 0.5 |
| Thunderclap | `splash` | 0.533 | 0.6 |
| Through Me | `shut_dice` | 2 | 3 |
| Veil, Shared Burden | `haven` | (new) | 1 |
| Undying Light | `turns` | 2 | 3 |
| Pincushion | `mult` | 0.13 | 0.145 |

**Texts** (`src/main/resources/rpg/words.json`): a form's text is filled with **the form's own move** (`move(spell, {spell: form}, cards, cls)`): its places
are now `{dmg}`, `{heal}`, `{shield}`, also times a share of it (`{dmg*0.4}`), so they follow the data. Two new places, for a hit that is not the move's
own: `{powerhit*x}` = x times Power times `out`, `{magichit*x}` = x times Magic times `out`. (`{power*x}`, `{magic*x}` stay without `out`: mends and shields
are counted so. At level 5 `out` is 1.12: a text that writes a hit as `{magic*1.6}` says 24 where 27 lands.) `rules/tools/check_words.py` holds every number
in the texts to the content; `check_words.py show Meteor` prints a text with a level 5 hero's numbers.
