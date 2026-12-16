# Spec `growth`: upgrades, evolutions, traits, dice and trophies, what lasts

Names are working names of our own. New numbers are starting values for the simulator. Order of work: §7.

## 0. The rule under all of it, and the shared data shape (S)

**Paint, never push** (Claude's call, Dec 16; for the d20 tab): *Growth may change what a face does once it is rolled, and may ration tools that change a face (flips, a d4 earned in the moment). It never adds to a roll and never lowers a target's Armour or Ward.* Crit faces stay capped at 17 to 20, the cap Luck already uses (`CRIT_FACES=3`, `rules_d20.py`).

**One row for every growth piece**, so that a new one is data, not code (Angel: "keep these things malleable"):

```
GROW = {name: dict(kind="up|knot|evo|trait|die|trophy", cls=None|"Mage"..., tag="fire|ice|arcane|blade|guard|fury|mend|light|fate|shield|taunt",
                   faces=(lo, hi) or None, on="own|enemy_on_me|ally", when="hit|any|graze|miss|kill|crit",
                   does={...}, ranks=(r1, r2, r3) or None, needs=(...), uses_a_fight=None|1, ...)}
```

One function, `paint(att, tgt, face, outcome)`, reads them where riders are read today. **Stacking**: like paints on one face keep the larger, never add (last night's C); one paint per face per source kind.

Counts of today's pool: `fits` and `carried` at each even level, run on a copy in `growth/repo/rules`.

## 1. Spell upgrades, second draft (M)

**Why**: report §1.

**The rule, as it would read**: *At every even level a hero is offered three cards from its class's ten. Seven are upgrades with ranks I to III; three are knots, rare and without ranks, offered only once both upgrades they tie are held. A card names what it pairs with and draws the faces it paints. A hero may refuse all three and take a potion. Once an act, a hero may reshuffle an offer.*

**The offer, with numbers** (keys in `D`):

| Key | Start | Rule |
|---|---|---|
| `UP_OFFER` | 3 | cards an offer |
| `UP_LEAN` | 0.5 | the first card is a rank-up of a held upgrade below its cap with this chance (if any); otherwise drawn like the rest |
| `UP_TAG_W` | 2 | weight of an upgrade whose tag is held or is the subclass's (today's rule) |
| `KNOT_START`, `KNOT_STEP` | 1/3, 1/3 | an eligible knot takes the third card with this chance, +1/3 each offer it was not shown: sure by its third offer (SkyBlock's meter, StS's pity) |
| `SOUGHT_W` | 3 | weight of the parents of a knot or evolution the hero marked as sought at a camp |
| `UP_NEW_MIN` | 1 | at least one card is an upgrade the hero does not hold, while any is left |
| `RESHUFFLE` | 1 an act | redraw all three; never the same three |
| `SKIP_GIFT` | a potion | refusing all three |

No dead card: `fits` stays; every upgrade keys to a tag, reaction or power, never a named skill; when fewer than three fit, the rest are gifts (Hades' Sacrifice boons).

**Size**: ranks a third smaller (15% becomes 10%); the old set's 21 points (59.8 to 80.9, d20-draft) spread over more choice; retune after.

**The pools.** "Faces" are the acting unit's die as it lies after any flip. Tags in brackets.

**Mage**

| Upgrade | Rank I / II / III |
|---|---|
| Kindle [fire] | fire spells +10% / +20% / +30%, and at III their Burn lasts a turn longer |
| Frostbite [ice] | her Chill lands on a graze too / and lasts a turn longer / a chilled enemy whose die shows 1–2 loses its action |
| Spark Tap [arcane] | her Strike brings 20 / 35 / 50% more mana; at III a Strike showing 15+ fires Afterglow though unpaid |
| Long Glow [arcane] | Afterglow fires from 14 / 13 / 12 (today 15) |
| Deep Well [arcane] | 10 / 20 / 30% more mana |
| Undertow [arcane] | a kill by her spell gives back 8 / 12 / 16% of her mana (Angel's note: a class that resets on a kill feels strong) |
| Scorch [fire] | a burning target she hits on 16+ / 15+ / 14+ takes its next Burn tick at once |
| *Knot* Scald Snap | Kindle + Frostbite: a spell on a target both Burning and Chilled ends both and does +50% |
| *Knot* Wildfire | Kindle + Long Glow: an Afterglow on a burning target passes the Burn to one more enemy |
| *Knot* Echo Well | Long Glow + Undertow: an Afterglow that kills refunds the spell's mana |

**Warrior**

| Upgrade | Rank I / II / III |
|---|---|
| Heavy Hand [blade] | his single-target blows +10 / 20 / 30% |
| Wide Swing [blade] | his blows on all +8 / 16 / 24% |
| Keen Edge [blade] | his crit starts one face lower / two / and at III a crit Staggers (cap 17 with Luck) |
| Riposte [guard] | Payback on 6 / 7 / 8 or less (today 5) |
| Hot Blood [fury] | Onrush once more / twice more (cap II) |
| Scarred Hide [guard] | 4 / 8 / 12% less damage taken |
| Grudge [fury] | a blow on him whose die shows 15+ marks its attacker: his next blow on it +20 / 30 / 40% |
| *Knot* Counterweight | Riposte + Heavy Hand: his Payback is a Heavy Blow, Buffet included |
| *Knot* Unbroken | Hot Blood + Scarred Hide: Onrush also gives back a sidestep |
| *Knot* Reaping Arc | Wide Swing + Keen Edge: a kill by a blow on all gives a free Strike at another, once a turn |

**Healer**

| Upgrade | Rank I / II / III |
|---|---|
| Greater Mend [mend] | heals +8 / 16 / 24% (today's 15 a rank was the always-right pick) |
| Radiance [light] | Smite on 16+ / 15+ / 14+ also mends the most hurt ally a third of its damage |
| Kindly Light [light] | her Strike on 15+ / 13+ / 11+ gives the most hurt ally a d4 on its next roll |
| Watchful [mend] | Vigil mends 20 / 40 / 60% more |
| Long Dawn [light] | Daybreak holds a turn longer / two (cap II) |
| Fortune [fate] | a flip more a rest / two (cap II) |
| Second Sight [fate] | once / twice a fight she may spend her flip on an ally's die; at III the ally keeps a d4 too |
| *Knot* Mercy's Edge | Greater Mend + Radiance: a mend's excess becomes a shield, up to a fifth of the ally's health |
| *Knot* Thread Turner | Fortune + Second Sight: she may spend a flip on an enemy's shown attack |
| *Knot* Dawnward | Long Dawn + Watchful: Daybreak also mends each ally by Vigil's amount |

**Tank**

| Upgrade | Rank I / II / III |
|---|---|
| Shield Slam [shield] | Shield Bash and Slam +10 / 20 / 30% |
| Brace [shield] | his shields +10 / 20 / 30% |
| Stubborn [guard] | Grit mends 4 / 8 / 12% more of his health |
| Glare [taunt] | a blow of his on 16+ / 15+ / 14+ taunts its target for a turn (replaces Challenge, which died with Taunt at 9) |
| Iron Hide [guard] | 4 / 8 / 12% less damage taken |
| Watchman [guard] | Step In covers the round's first two attacks / three; at III a covered attack showing 1–5 lands on him instead |
| Anchor [shield] | while he guards, the ally beside him with the least health takes 10 / 20 / 30% less |
| *Knot* Shield Wall | Brace + Watchman: an ally Step In covers gets a shield of a third of his Bulwark |
| *Knot* Unmoved | Stubborn + Iron Hide: once a fight, Grit below a third of his health costs no use |
| *Knot* Lightning Rod | Glare + Shield Slam: Slam on 15+ taunts all it hits |

18 of the 40 paint faces or act on a die (today: 3 of 24); the numbers left are what a new player reads first.

**Simulator**: pick rate when offered and clear rate when picked, per upgrade (flag over 60% picked, or a gap over 8 points; last night B.1); dead-card rate (target 0); share of offers that are all rank-ups (under 20%); knots per hero per run (target: a median of one, 15 to 35% of runs with none); clear rate with a random picker against the scripted one (within 5 points); the retune back to 67 ± 1 for `coop` and `solo`. The scripted player needs a better pick rule than a fixed order: score a card by what it would have changed in the last fight's log.

**Screen**: a small page at the campfire (the level-up page that exists), three cards side by side, keys 1 to 3, a "pairs with" line, rank pips, and the face strip of §2 with the faces this card would paint lit. No new full screen.

**Risks**: 40 pictures for the art pass (a tag icon until then); stacking must be in the first build.

## 2. The face strip (S to M)

**What**: twenty cells a hero, one row, on the hero card and under each upgrade card, coloured by what the face does: crit gold, Afterglow violet, burn, chill, taunt; a second row "on you" for the enemy's die (Payback red). Hover shows a cell's source.

**Why**: report §2 A, §3.2: growth on the die is shown on the die, and the honest d20 shows: only colours move, never the number. It draws the model's `paint` table.

**Screen**: one HUD strip by the portrait in a fight (no mouse), the same strip on the camp page. **Risk**: a twentieth of a phone's width per cell; a hero with more than six paints needs the long press.

## 3. Evolutions (M)

**Why**: Angel, Dec 13: "spell evolution/ Spell upgrade"; the draft's "a skill evolves one of two ways"; report §2 C.

**The rule, as it would read**: *A skill evolves when its condition is met: two of its upgrades at rank III, or one upgrade with a trait, or a deed done with it. It is offered at the next checkpoint camp (after a mini-boss or a boss), with "Not now". An evolved skill keeps its key and its upgrades, and changes what it does. Each skill has at most two evolutions, and taking one blocks the other for the run. A hero holds at most two evolutions a run.* A hero may mark one evolution as sought (`SOUGHT_W`). Fireball into Explosion at level 5 stays as it is.

Keys: `EVOLVE=1`, `EVO_MAX=2`, `EVO_AT=("miniboss","boss")`. A deed counts within the run and is kept on a lost run's checkpoint.

| Class | Skill → evolution | Condition | Rule on the die |
|---|---|---|---|
| Mage | Frost Bolt → Glacier Lance | Frostbite III + 3 kills of chilled enemies by Frost Bolt | Chills on any face; a chilled target hit on 17+ loses its next action |
| Mage | Lava Wave → Magma Tide | Kindle III + Scorch II | Burning enemies it hits take their Burn tick at once; its grazes on 1–4 still burn |
| Mage | Strike → Mana Lash | Spark Tap III + the trait Clear Mind | Becomes a spell against Ward; Afterglow can fire on it; its mana back ×1.5 |
| Warrior | Heavy Blow → Quake Blow | Heavy Hand III + 5 Buffets landed in the run | Its Buffet lands if the die alone meets Ward − 3; 18+ also Staggers |
| Warrior | Cleave → Whirling Edge | Wide Swing III + Keen Edge I | The front target reads the die; every other target reads the higher of the die and its flip (21 − f) |
| Warrior | Strike → Counter Stance | Riposte III + the trait Last Stand | Payback twice a round, and on 8 or less |
| Healer | Mend → Green Mend | Greater Mend II + Watchful II | Also ends Burn or Chill on its target; on 15+ the excess becomes a shield |
| Healer | Smite → Noon Smite | Radiance III + 3 undead destroyed by Smite | Against undead its crit starts at 16 (it ignores the cap of 17 for undead only) |
| Healer | Daybreak → Long Morning | Long Dawn II + two undead held by one Daybreak (today's Dawn Priest deed) | Held undead take a Burn each turn they cower |
| Tank | Shield Bash → Bell Ringer | Shield Slam III | Its Stagger rider lands if the die alone meets Ward − 3; 18+ Staggers the enemy beside it too |
| Tank | Bulwark → Keepwall | Brace III + 3 fights where his shields took 50+ damage | His shield also covers the ally beside him, at half |
| Tank | Taunt → Iron Challenge | Glare II, and Taunt kept past level 9 | Each attack on him while Taunting that hits gives +1 Armour for the fight, 2 at most |

A second form per skill (Wynncraft's block) waits for a second pass.

**Simulator**: share of runs where each hero evolves 0, 1, 2 (target: one in 50 to 70% of runs, mostly by act 2's mini-boss; a first evolution reachable by act 1's boss in at least 20%, against Monster Train's late-only trap); clear rate per evolution against its plain skill (±4); runs lost before any evolution.

**Screen**: the event plays where the camp is (as the styles' event does today): the hero's skill card turns over to the new one, "Evolve / Not now". In the fight, the skill's cell gets a border. Basic look first (Dec 12 call).

**Risks**: deeds need counters in the run state (the log has the events); the two conditions that name a trait tie §3 to §4: swap them for deeds if §4 comes later.

## 4. Traits (L)

**What**: a lasting mark on a hero. **Marks** are good, **scars** bad. Earned in a run from what happened to that hero (a deed the log can count), or chosen as a run starts.

**Why**: Angel: "New traits"; report §2 E (DD2's small counts and the lock), against Pokemon's invisible natures.

**The rule, as it would read**: *A hero holds at most two marks and two scars. A new one past that replaces the oldest of its kind. Once a run a hero may lock one mark; a locked mark is not replaced and goes home with the hero into the next run. Every other trait fades when the run ends. A scar clears when its own clearing deed is done, or for gold at a camp's trader. As a run starts a hero may take one scar of its choice for +25% mastery.*

Keys: `TRAITS=1`, `MARK_MAX=2`, `SCAR_MAX=2`, `LOCK=1`, `SCAR_PRICE` (gold, from the trader's table), `VOW_MASTERY=0.25`.

| Mark | Earned by | Rule |
|---|---|---|
| Giant-Slayer | the killing blow on a boss | against a mini-boss or boss, crit one face lower (cap 17) |
| Quick Draw | first to act in 5 fights | order roll keeps the higher of two dice |
| Grave-Warden | 10 undead destroyed | riders on undead land if the die alone meets Ward − 2 |
| Lucky Streak | three 20s in a run | +1 flip a rest |
| Stoic | survive a crit | the first crit on you each fight is a hit |
| Last Stand | win a fight under a tenth of your health | once a fight, under a third, your next roll takes a d4 |
| Clear Mind | end 3 fights at full mana | start each fight with 20% more mana |
| Shield-Friend | 5 Step Ins or covers that saved an ally | spend your sidestep on a blow at an ally beside you |
| Nerve | 5 sidesteps in a run | +1 sidestep a rest |
| Beastwise | 8 Wolves killed | against beasts your crit one face lower |
| Hard Lesson | lose a run's first try at a boss | your rolls against that boss: a 1 is a graze, not a miss |
| Iron Gut | drink 10 potions in a run | potions heal 25% more |

| Scar | Earned by | Rule | Cleared by |
|---|---|---|---|
| Shaken | fell twice in one fight | your first roll each fight keeps the lower of two | a fight won without falling |
| Fumbler | three 1s in a fight | a 2 also reads as a natural 1 | two crits in one fight |
| Haunted | felled by an undead | undead crit you one face lower | an undead destroyed by your crit |
| Spent | out of mana in 3 fights | 15% less mana | 2 fights ended at half mana or more |
| Rattled | cowered twice | order roll keeps the lower of two | first to act in 2 fights |
| Limp | fell to a blow from the back rank | one sidestep fewer a rest | a camp with food |
| Butterfingers | a potion drunk at full health | potions heal 20% less | 3 fights with no potion |
| Bitter | your Payback, Vigil or Afterglow missed its chance 5 times | your reaction fires once a fight only | the reaction fires 3 times in one fight |

Twenty traits. A mark is about one upgrade rank, a scar about half.

**Readable on a phone**: four pips under the portrait (two gold, two grey), each one line of eight words at most, faces in numerals. A trait that fires prints its name over the actor (Grimwilds study, "Words over the actors"). A trait's progress shows only past half its count ("Giant-Slayer: 1 boss blow").

**Simulator**: traits per hero at a run's end (target: 2 to 3, a scar in about half of runs); clear rate with traits on against off (within ±3: traits flavour, not power); how often a scar is cleared by its deed against bought.

**Risks**: needs a per-character save (planned in main.md "Reuse map"); scars can spiral after a loss, so no scar comes from a fight that ended the run.

## 5. Dice and trophies as gear (M)

**Why**: the draft's list ("dice as gear", "trophies"); report §2 A, H.

**The rule, as it would read**: *A hero carries one die and, from act 2, up to two trophies (three from act 3, as the draft has it). A die is always on. A trophy works once a fight. A party never wears two of the same trophy. Dice and trophies drop from mini-bosses, bosses and elites, and the trader sells dice.* Keys: `DIE_GEAR=1`, `TROPHY_MAX=(0,2,3)` by act, `TROPHY_UNIQUE=1`.

**Dice** (paper rules from the d20 draft's "What a hero carries" kept where they fit the paint rule):

| Die | Rule |
|---|---|
| Iron | a 1 to 3 that misses grazes instead (a graze, not a hit: Armour still decides) |
| Bone | crit one face lower (cap 17); a 2 also reads as a natural 1 |
| Ember | 13 to 15 also Burn |
| Rime | 6 to 8 also Chill |
| Gilded | a 20 also gives gold; a 1 loses some |
| Quartz | once a fight, keep the face shown and use it for a later roll instead of rolling |
| Hollow | no flips; a natural 20 does its crit twice |
| Thorn | an enemy whose die shows 1 to 3 against you takes a tenth of its blow back |

**Trophies** (a Hytale creature's trick, once a fight):

| Trophy | From | Rule |
|---|---|---|
| Wolf Fang | Wolf | your next roll beside an ally keeps the higher of two |
| Zombie Heart | Zombie | a blow that would fell you leaves you at 1 |
| Trork Tusk | Trork Warrior | your next blow rolls two dice: the higher if both are 10+, else the lower |
| Ghoul Tooth | Ghoul | a kill mends you a sixth of your health |
| Archer's Knuckle | Skeleton Archer | your next blow ignores back-rank cover |
| Witch's Rattle | Trork Doctor Witch | your side keeps the chant's d4 for a round |
| Brute's Hide | Aberrant Brute | the next blow on you grazes |
| Chieftain's Horn | Trork Chieftain | every ally's next roll takes a d4 |
| Bear Claw | Bear (ally) | your next hit also Buffets |
| Owl Quill | Owl (ally) | flip an enemy's shown attack |

**Simulator**: each die's lift against plain (all within ±3 of each other; no die always taken); each trophy's lift and how often it fires; a party with full gear against none (≤ +8 points, then retune).

**Screen**: the die prop shows its material; its faces paint the strip. Trophies are HUD icons, lit until used. Who wears what: the camp's chest, a small page.

**Risk**: Iron's rule touches the miss band; if Angel reads it as pushing the roll, drop it (Thorn takes its place).

## 6. What lasts between runs (M)

**Why**: Angel's "progress that lasts", "nothing pay-to-win"; report §2 F; last night's A.

| Lasts | Rule | Keys |
|---|---|---|
| Subclasses | unlocked by a visible mission on the class banner; counts across runs, never by accident: aim at 30 to 60% of runs when tried, under 15% when not (last night's A.2) | `TRADES`, mission counters |
| The book | a pool entry (upgrade, knot, evolution, die, trophy) is unlocked for good the first time its deed is done. A class starts with 7 of its 10 (5 upgrades, 2 knots) and one evolution a skill | `POOL_START` |
| One kept mark | §4's lock | `LOCK` |
| Mastery | buys options: a starting die, a starting skill choice, a pool entry. Starting attributes: +2 in all at most, or dropped (Claude's call, Dec 16; main.md's line stays one key away) | `MASTERY_ATTR_MAX=2` |
| Vows | harder tiers (Grimwilds study) pay mastery, not power | later |

**Simulator**: everything lasting at its maximum clears 80% at most (last night D.4); the plain class still picked a quarter of the time.

**Screen**: the book at the campfire (main.md "The book"), entries greyed until found, each with its deed printed (Balatro's cards).

## 7. Order of work

| # | Item | Size | Waits on |
|---|---|---|---|
| 1 | §0 paint rule into the d20 tab; `GROW` rows and `paint` in the model; today's upgrades moved onto it with no change in numbers (the model must print today's tables to the digit) | S | — |
| 2 | §1 pool and offer in the model; retune to 67 | M | 1 |
| 3 | §2 face strip on the HUD and camp page | M | 1 (Java side only) |
| 4 | §3 evolutions, deeds as counters | M | 2 |
| 5 | §5 dice, then trophies | M | 1 |
| 6 | §4 traits | L | 4's counters; per-character save |
| 7 | §6 the book and missions | M | 2, 4, 5, 6 |

Each step: model, then Java held to it (`mvn -q test`), then the game.

**Left out on purpose**: a tree for every skill (Last Epoch; more menus, his call); socket links (Path of Exile: "unclear what works with what"); rarity tiers on ranked upgrades (Hades' Common to Epic; knots are the only rare tier); natures as hidden percentages (Pokemon); rerolls bought with gold.
