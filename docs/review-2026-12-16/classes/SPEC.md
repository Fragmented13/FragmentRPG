# Lane `classes`: what to build, in order

Every new number is a starting guess for the simulator, set beside today's skill of the same level (`src/main/resources/rpg/skills.json`). New keys go in `D` in `rules_d20.py`. A class's stat weights `w` are six numbers in `rules_v0.ATTRS` order: might, mind (Magic), agility, vitality, spirit, luck. Today's four each sum to 22 (`classes.json`), so the new ones do too. The skills below use `skills.json`'s fields, and three new fields are flagged as new: `reach` on a hero skill, `twin`, `hits`. Subclass rows are in `subclasses.csv`.

## 1. A starvation count, and the four small fixes (S)

**What.** The simulator counts a "starved turn": a hero's turn where its wanted skill could not be paid and it struck or guarded instead. It reports this per class, beside kills that refunded mana. Then it measures the four one-key fixes from REPORT ("What today's four lack").
**Why.** Angel's complaint is a starved mage. Today the Mage's only mana tool is Draw Deep (`DRAW` 0.25, `POWER_USES` 2, in `rules.json`), and no count shows starving.
**Rule.** The Mage: a spell she pays for that brings a creature to 0, without it standing again, gives back `MAGE_KILL_REFUND` (0.5) of its cost. The Tank: an attack on him whose roll misses outright puts a d4 on his next roll, once a round (`HOLD_FAST` 1). The Warrior: his first kill in a fight gives a Strike at once (`WAR_KILL_STRIKE` 1). The Healer: Daybreak's roll read against a living foe Buffets it for 1 turn on a hit (`DAYBREAK_LIVING` 1).
**Measure.** Starved turns per fight by class, for coop and solo. Each fix alone and all four together, on 1,000 runs per row, two fails allowed.
**Screen.** A short "+5 mana" floater on a refund. A d4 pip on the Tank's plate.
**Risk.** All four together could lift coop several points, and the step for each hero (`COOP_DMG`) would then need a retune.

## 2. Hooks in the class and skill data (M)

**What.**
- A class gets `rule` (its own mechanic's key) and `strikeReach` (`"arrow"` for the Ranger).
- A skill may carry `reach: "arrow"` on a hero, `twin: true`, `hits: n`, `area: "line"` (the target and the one behind it), and the keyword `bane`.
- New kinds: `chant`, `tempo`, `mark`, `stance`, `anthem`, `transfer`.
- An enemy's roll gets a hook after it is rolled and before it is read. The Seer's placed die already needs one, and the Hexwright and the Lamenter use it.

**Why.** Without these hooks, every class below needs its own code path.
**Risk.** The Java rules must match the model draw for draw. Each new draw is written into the order line of the docstring, after the Buffet d4.

## 3. The Skald (M), back rank, buffs the party's rolls

**Why first of the four.** It fills the buff role nobody holds. It reuses the witch's side d4, which is already in the model. It is the clearest new verb on the die: a d4 matches the graze band exactly (`GRAZE` 4).

`w` [2, 5, 3, 4, 6, 2]. Armour 12, Ward 15, Speed 5, rank back, resolve 4, threat 1.0. Strike as the Mage's (`STRIKE_MAGIC`).

| Level | Skill |
| --- | --- |
| 1 | `{"name": "War Chant", "cost": 8, "kind": "chant", "target": "allies"}`: fills the pool by `CHANT_VERSES` (2) |
| 3 | `{"name": "Jeer", "cost": 6, "stat": "magic", "mult": 1.1, "kw": "buffet", "chance": 0.5, "turns": 2}` |
| 5 | `{"name": "Rousing Air", "cost": 14, "kind": "heal", "stat": "magic", "mult": 0.5, "target": "allies"}` (Circle: 18, 0.6) |
| 7 | `{"name": "Tempo", "cost": 10, "kind": "tempo", "target": "ally"}`: that ally's next skill costs no mana, up to `TEMPO_MAX` 20 |
| 9 | `{"name": "Dirge", "cost": 14, "stat": "magic", "mult": 0.8, "target": "all", "area": "rank", "kw": "chill", "chance": 0.6, "turns": 2}` |
| Sig | `{"name": "Anthem", "cost": 0, "kind": "anthem", "target": "allies", "turns": 1}`: each ally's next roll keeps the higher of two dice, and the pool fills |

`letsGo` ["Jeer"].

- **Her rule, Verses.** She holds a pool of d4s: `VERSE_START` 1 at a fight's start and at most `VERSE_MAX` 3.
- **How the die is read.** A party member's roll, as it lies after any flip and small dice, can fall short of the target's Armour or Ward by 1 to 4. A Verse then fires at once (her reaction, **Refrain**, once per roll): a d4 is rolled and added. If the total now meets the number, the graze is a hit and its keyword lands. A rider still reads the die alone, and a Verse never makes a crit. On a heal or a shield nothing is rolled, so no Verse fires.
- **Power, Encore.** Quick, 2 uses a camp. The pool fills to its maximum.
- **Mana.** Her songs are cheap, and Tempo gives a starved Mage a free spell.

Upgrades, ranks I to III:

| Upgrade | Tag | A rank |
| --- | --- | --- |
| Deep Lungs | Verse | pool max +1 (cap II) |
| Bright Voice | Verse | War Chant gives +1 Verse (cap I) |
| Rousing | Mend | Rousing Air +15% |
| Sharp Tongue | Jeer | Jeer +15%; at III its Buffet lasts a turn more |
| Battle Rhythm | Verse | a Verse that makes a hit gives her 2 mana |
| Lingering Note | Verse | one unspent Verse carries to the next fight (cap II) |
| Counterpoint | Fate | once a fight, an ally's natural 1 is turned over by her (cap I) |
| Echoing Hall | Dirge | Dirge +10% |
| Tempo Master | Tempo | Tempo also gives her 3 mana |
| Steady Voice | Guard | 5% less damage taken |

Rare (no ranks): **Grand Chorus** (needs Deep Lungs and Bright Voice): a Verse spent also puts a d4 on every ally's next roll. **Last Stanza** (needs Counterpoint and Lingering Note): once a fight, a blow that would fell an ally grazes instead.

Subclasses Warcrier and Lamenter. `TRADE`: `warcrier=dict(lose="Rousing Air", rank="front", armour=2)`, `lamenter=dict(verses="enemy")`.
**Screen.** Three d4 pips on her plate. A small d4 tumbles into the roll that it saves.
**Risk.** The enemy chant cost about 8 points when it was on (72.5 to 64.3, d20-draft "Styles in the simulator"), so this is worth that much at most. Start with `VERSE_MAX` 3, not more.

## 4. The Hexwright (M), back rank, debuffs on the enemy's die

**Why.** It fills the debuff role. It uses the 21 − f machinery the flip already has. It counters the Trork's wild swings: a Trork keeps the higher die more often, so Bane fires on it more often.

`w` [1, 7, 2, 3, 6, 3]. Armour 11, Ward 16, Speed 6, rank back, resolve 3, threat 1.0.

| Level | Skill |
| --- | --- |
| 1 | `{"name": "Hex Bolt", "cost": 8, "stat": "magic", "mult": 1.3, "kw": "bane", "chance": 0.6, "turns": 2}` |
| 3 | `{"name": "Sap", "cost": 10, "stat": "magic", "mult": 1.2, "kw": "chill", "chance": 0.7, "turns": 2}` |
| 5 | `{"name": "Curse of Many", "cost": 16, "stat": "magic", "mult": 0.6, "target": "all", "area": "rank", "kw": "bane", "chance": 0.45, "turns": 2}` |
| 7 | `{"name": "Mirror Hex", "cost": 10, "kind": "transfer", "target": "ally"}`: moves Chill, Stagger, numb or Burn from an ally to the foe of highest Threat |
| 9 | `{"name": "Ruin", "cost": 12, "stat": "magic", "mult": 1.6, "payoff": "bane"}` |
| Sig | `{"name": "Black Omen", "cost": 0, "stat": "magic", "mult": 0.8, "target": "all", "kw": "bane", "chance": 1.0, "turns": 2}` |

`letsGo` ["Sap"].

- **Her rule, Bane.** A baned foe's die, as it lies after its own two dice, that shows `BANE_FROM` (17) or more is read turned over (21 − f): a 17 reads as 4, a natural 20 as 1. A turned face is not a natural one, so it cannot crit.
- **The odds.** For a foe that needs an 11, the hit chance falls from 50% to 30%, beside 25% for the lower of two dice (exact sums on the single d20).
- **Mana.** Each miss by a baned foe gives her `HEX_MANA` 2.
- **Reaction, Backlash.** A baned foe whose die as rolled shows 1 to 3 (`BACKLASH` 3) has its move land on itself at `BACKLASH_DMG` 0.5. Once a round.
- **Power, Unravel.** Quick, 2 uses. A baned foe's next roll keeps the lower of two dice, and Bane is read after.

Upgrades:

| Upgrade | Tag | A rank |
| --- | --- | --- |
| Deeper Hex | Bane | `BANE_FROM` one lower (cap II) |
| Long Curse | Bane | Bane a turn longer (cap I) |
| Black Bolt | Hex | Hex Bolt +15% |
| Ruinous | Hex | Ruin +15% |
| Spite | Hex | Curse of Many +10% |
| Siphon | Bane | `HEX_MANA` +1 |
| Recoil | Bane | Backlash on a die one higher (cap I) |
| Mirror Craft | Hex | Mirror Hex costs 3 less |
| Long Thread | Fate | Unravel once more (cap II) |
| Hollow Ward | Guard | +1 Ward |

Rare: **Ill Wind** (needs Deeper Hex and Long Curse): when a baned foe dies, its Bane passes to the next in its rank. **Self-Undoing** (needs Recoil and Siphon): a Backlash also numbs.

`TRADE`: `hollow=dict(lose="Curse of Many", bane_from=15)`, `thornhex=dict(ward=-2)`.
**Screen.** A turned-die mark over a baned foe and on its shown intent. On a turned roll the die turns over in the world.
**Risk.** At `BANE_FROM` 15 it is close to a disadvantage that lasts. Hollow Eye sits right at that edge, and the simulator decides it.

## 5. The Ranger (M), back rank, physical damage on any target, reset on a kill

**Why.** No hero strikes physically from the back. Angel likes a class that resets on a kill. The enemy Shot already has arrow reach and Cover (`COVER` 2, `rules_d20.py` line 586). The Ferans give the flavour.

`w` [5, 1, 6, 3, 4, 3]. Armour 12, Ward 13, Speed 7, rank back, resolve 3, threat 1.5. `strikeReach` "arrow".

| Level | Skill |
| --- | --- |
| 1 | `{"name": "Aimed Shot", "cost": 6, "mult": 1.7, "reach": "arrow"}` (Heavy Blow: 6, 1.8, front only) |
| 3 | `{"name": "Pinning Shot", "cost": 8, "mult": 1.1, "kw": "stagger", "chance": 0.35, "turns": 2, "reach": "arrow"}` |
| 5 | `{"name": "Arrow Rain", "cost": 12, "mult": 0.7, "target": "all", "area": "back", "reach": "arrow"}` (the enemy Volley: 0.7) |
| 7 | `{"name": "Quarry", "cost": 6, "kind": "mark", "target": "enemy", "turns": 3}`: the party's crit face is `QUARRY_FACES` 2 lower against it |
| 9 | `{"name": "Piercing Shot", "cost": 10, "mult": 1.5, "area": "line", "reach": "arrow"}` |
| Sig | `{"name": "Skyfall", "cost": 0, "mult": 1.3, "target": "all", "reach": "arrow"}`: one roll, read by each foe |

`letsGo` ["Quarry"].

- **Her rule, Kill Draw.** A shot of hers, her Strike included, that brings a creature to 0 without it standing again gives back that skill's cost (`KILL_DRAW` 1.0). Her next shot keeps the higher of two dice, which cancels against one reason for the lower, as every advantage does. Her arrows ignore `COVER`. Shooting from the front rank still keeps the lower die.
- **Reaction, Follow Shot.** When anyone's blow leaves a foe under `FOLLOW_AT` (a fifth) of its health, she looses a Strike at it at once, on its own d20. Once a round.
- **Power, Steady.** Quick, 2 uses. This turn's shot keeps the higher of two dice.

Upgrades:

| Upgrade | Tag | A rank |
| --- | --- | --- |
| Keen Fletching | Bow | Aimed Shot +15% |
| Barbed Heads | Bow | Pinning Shot +10%; at III its Stagger lasts a turn more |
| Wide Rain | Bow | Arrow Rain +10% |
| Long Shot | Bow | +10% against the back rank |
| Hawk Eye | Mark | Quarry one face more (cap I) |
| Deep Quiver | Hunt | 15% more mana |
| Second Shaft | Hunt | Kill Draw also on a crit (cap I) |
| Swift Nock | Hunt | `FOLLOW_AT` +5% |
| Steadier | Fate | Steady once more (cap II) |
| Trailwise | Road | the doors show one more tell (cap I) |

Rare: **Chain of Kills** (needs Second Shaft and Keen Fletching): the shot after a Kill Draw costs nothing. **Pinning Rain** (needs Wide Rain and Barbed Heads): Arrow Rain carries Pinning Shot's Stagger rider.

`TRADE`: `longeye=dict(lose="Arrow Rain")`, `snarewright=dict(react=None)`.
**Screen.** A second die glows on her plate while a Kill Draw waits. She needs a bow from Hytale, whose name must be read with `hytale-facts` (not verified).
**Risk.** Kill Draw snowballs against packs of weak foes. Measure the refunds per fight.

## 6. The Brawler (M), front rank, steady damage, never starved

**Why.** It gives a third front choice. His rule, one die read twice, is the most novel verb here, and it smooths the d20's swing, which a player who hates misses will like. Mana from hits makes him the opposite of a starved class.

`w` [6, 1, 6, 5, 2, 2]. Armour 13, Ward 14, Speed 7, rank front, resolve 4, threat 2.0.

| Level | Skill |
| --- | --- |
| 1 | `{"name": "One-Two", "cost": 5, "mult": 1.0, "twin": true}` |
| 3 | `{"name": "Gut Punch", "cost": 7, "mult": 1.1, "kw": "stagger", "chance": 0.35, "turns": 2, "blunt": true}` (Shatter: 8, 1.3) |
| 5 | `{"name": "Sweep Kick", "cost": 9, "mult": 0.8, "target": "all", "area": "front", "kw": "buffet", "chance": 0.3, "turns": 2}` (Cleave: 9, 0.9) |
| 7 | `{"name": "Iron Stance", "cost": 8, "kind": "stance", "target": "self", "turns": 2}`: attacks on him keep the lower die, without Guard's halving, and he keeps his action |
| 9 | `{"name": "Storm of Fists", "cost": 12, "mult": 0.7, "twin": true, "hits": 2}` |
| Sig | `{"name": "Breaker", "cost": 0, "mult": 2.6, "twin": true, "blunt": true}` (Execute 3.2; the twin's half blow makes up the rest) |

`letsGo` ["Iron Stance"].

- **His rule, Twin.** A twin skill rolls one d20. The face f, after any two dice, flip or small dice, lands the full blow. The face 21 − f lands a second blow at `TWIN` (0.5).
- **How each blow is read.** Each blow is read on its own against the same Armour: hit, graze or miss. A small die applies to both reads.
- **Crits.** The first blow crits by his crit face. The second crits when 21 − f reaches it, so a natural 1 misses and then lands a crit (not a natural 20, so no `CRIT_TOP`).
- **Riders.** Only the first face reads the rider against Ward.
- **The flip.** A flip only swaps which face lands full. `hits` 2 rolls two d20, each read twice.
- **Mana.** Every blow of his that hits gives `BRAWL_FLOW` 2.
- **Reaction, Roll With It.** A blow on him that grazes gives him 4 mana and a d4 on his next roll. Once a round.
- **Power, Knuckle Down.** Quick, 2 uses. His next twin skill's second blow is full.

Upgrades:

| Upgrade | Tag | A rank |
| --- | --- | --- |
| Heavy Hands | Fist | One-Two +15% |
| Second Fist | Fist | `TWIN` +0.1 |
| Bone Breaker | Fist | Gut Punch +15% |
| Wide Kick | Fist | Sweep Kick +10% |
| Flowing | Flow | `BRAWL_FLOW` +1 |
| Roll Further | Guard | Roll With It +2 mana |
| Iron Hide | Guard | Iron Stance a turn longer (cap I) |
| Thick Skin | Guard | 5% less damage taken |
| Quick Feet | Guard | +1 sidestep a rest (cap I) |
| Pressing | Fury | Knuckle Down once more (cap II) |

Rare: **Both Faces** (needs Second Fist and Heavy Hands): the second face also reads the rider. **Rhythm** (needs Flowing and Roll Further): a twin skill whose two blows both hit costs nothing.

`TRADE`: `stonefist=dict(lose="Sweep Kick")`, `windstep=dict(armour=-2)`.
**Screen.** The die shows two numbers, f and 21 − f, and the second fist lands 0.2 s after the first. No weapon: the fists, in Hytale's own unarmed clip.
**Risk.** Twin makes total misses rare, so tune `TWIN` before the damage numbers.

### Why these four first

Together they fill the four missing roles: buff, debuff, physical damage from the back, and a front that is neither tank nor burst. Each one reuses machinery the model already has:

- the Skald, the witch's side d4;
- the Hexwright, the flip's 21 − f, plus the enemy-roll hook the Seer needs;
- the Ranger, the enemy Shot's reach and Cover;
- the Brawler, the flip's 21 − f and Strike Flow.

None needs a new seat, creature, camp action or weapon property. Together they also make a whole new test party.

## 7. Balance: a guess, marked as a guess (S, for the simulator)

| Change | Guess |
| --- | --- |
| Skald in place of the Healer in coop | +2 to +5 points (the Healer is worth under a point to four heroes since styles: d20-draft "Your calls on styles") |
| Hexwright in place of the Mage | −2 to +3 |
| Ranger in place of the Warrior | −3 to +1 |
| Brawler in place of the Tank | −5 to −1: no Taunt |
| A new party (Brawler, Ranger, Skald, Hexwright), "coop2" | 55 to 65%: one front, no Taunt, a thin heal |
| solo with a Skald and the three allies | near 70%: Verses lift three allies at once |
| The four fixes of item 1 | coop +2 to +4, solo +1 to +2 from the Mage refund |

**Measure.** Swap one hero at a time in coop. Add `coop2` as a third test party. Report starved turns, Verses and Bane fires per fight, Kill Draws, and how often twin's second blow hits. With subclasses, measure the plain class's pick share, which should stay over a quarter (last night's design REPORT).

## 8. Unique in the party (S, optional)

**What.** A class held by only one hero in the party gets its class power once more a camp (`UNIQUE_USES` 1).
**Why.** In SkyBlock, a class held by one player alone has its abilities doubled. A smaller form fits four seats.
**Measure.** coop against two Warriors.
**Risk.** Allies never get it, so it widens the gap between coop and solo.

## 9. Later classes and what each needs (L)

| Class | Needs |
| --- | --- |
| Rogue | crit faces per target; a status count on a target |
| Lancer | `area: "line"` (item 2); melee that reaches the back rank, as the draft's spear |
| Wilder | the Bear, Wolf and Owl rows of `classes.json` as forms; a rank change in a fight |
| Barrow-caller | a thrall: a Zombie or Skeleton Archer from `creatures.json` in an empty seat or outside the four, for 2 turns, which never counts as a fallen member |
| Alchemist | camp actions (not built); flask charges; riders on an ally's faces |
| Chancer | the Odd or Even call as a toggle on the bar (no click per roll); flips given across the party |
| Void-sworn | an `hpCost` on a skill; the natural 1 read as a Rift |
| Storm Mage, Grove Keeper, Rampart, Reaver | one rule and one `TRADE` row each |

**Risk.** Each class adds about 10 skills, 10 upgrades and 2 subclasses, and each needs a picture in the art pass. By Angel's Dec 12 call, a basic look comes first.
