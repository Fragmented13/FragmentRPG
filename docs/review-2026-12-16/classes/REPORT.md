# Lane `classes`: a roster past four, and the road to fifty ways to start a run

Dec 16, 2026. Angel's words: "like other classes, like dnd has over 50". The tabletop game has about a dozen classes and well over a hundred subclasses, so I read "over 50" as ways to start a run: classes times subclasses. Game names below are evidence only. Every name I propose is our own or a plain word in common use. Sources are in `SOURCES.md`; numbers about our game carry their file.

## What the best rosters do (strongest evidence first)

1. **One personal mechanic a character, met every turn.** In Expedition 33 each of the six playable characters owns one gauge or rule (Xbox Wire's combat preview; sportskeeda). Gustave's Overload is built by landing hits. Lune makes stains and spends them. Maelle changes stance. Sciel lays Foretell stacks and then spends them. Monoco learns skills from foes he beats. Verso's rank grows with good play. Our four classes each have a reaction and a power, but no rule of their own that every turn reads. *So each new class gets one rule on the die, named and shown on its plate.*
2. **A subclass is a second counter, not a bigger number.** Wynncraft's 15 archetypes (5 classes times 3) each add a resource with a cost (minecraft-guides, weak). Focus is lost by half on a miss. Corrupted blocks healing. Blood Pool is paid from health. Mana Bank. Four Marks power up a Backstab. Block-game players, Hytale's likely audience, already know "class, then archetype with its own meter". *Our subclasses should each change how the die or the ranks are read, as today's eight do, with a price.*
3. **A subclass can be a change of rank.** In Darkest Dungeon II, the Highwayman's Sharpshot path moves him to the back rank with ranged damage, while Rogue ties him to the front (gamebanshee). *With two ranks, "which rank" is half a class. Several of the subclasses below move a class to the other rank.*
4. **Party roles come from a short list.** Honkai Star Rail's paths are roles (icy-veins, weak): one target, area, damage paid with own health, debuff, buff, shield, heal, summon. Our four cover one target (Warrior), area (Mage), heal (Healer) and shield (Tank). **Missing today: debuff, buff, summon, health as the cost, and any physical damage from the back rank.**
5. **Combinations multiply cheaply.** Monster Train's 5 clans, picked as primary and secondary, give 25 combinations (PC Gamer). Path of Exile 2 plans 12 classes with 3 ascendancies each (mobalytics). Bravely Default II has 23 jobs, plus sub-jobs and passives that carry across jobs (TheGamer). *Fifty needs no fifty classes: 15 classes with 2 subclasses each give 45 ways to start a run, and a third subclass on ten of them gives 55.*
6. **A resource that carries over cannot starve.** Slay the Spire 2's Regent keeps Stars between turns with no cap, beside energy that resets (PCGamesN). Wynncraft's Battle Monk casts a 1-mana spell after three different spells. *Angel's complaint, the starved mage against the class that resets on a kill, has known answers: refund on a kill, mana from hits, carry-over, or paying in health.*
7. **A unique class is worth more in a party.** In Hypixel SkyBlock, a class held by only one player has its abilities doubled (fan wiki). *That rewards a varied party of four seats. A small version fits us (SPEC item 8).*
8. **The count is not the depth.** Wildermyth has three classes and gets its range from builds (gamerjournalist). Gloomhaven's six starters each have a verb: backstab beside an ally, possession, summons and traps, attacks that hurt friends (Wargamer). Octopath II's latent powers each bend one rule (Destructoid). *A new class earns its place by a verb on the die, not by a new damage number.*
9. **Hytale gives us the flavour without borrowed names.** Gaia is tied to five of six elements (fire, water, lightning, wind, earth); the Void is the sixth, which corrupts (g-portal, weak). The Ferans are nomadic hunters with light, fast weapons, and the Outlanders are traders and mercenaries (gameservercheck, weak). These seed the Ranger, the Alchemist, a Storm Mage and the Void-sworn.

Not opened, so not used as evidence: Baldur's Gate 3, Divinity Original Sin 2, Final Fantasy Tactics, Dragon Quest, Chained Echoes, For the King, Last Epoch, and the SRD.

## What is weak today

- **The Mage is the starved class Angel described.** Her only mana tool is Draw Deep: a quarter back, two uses a camp (`rules.json` `DRAW` 0.25, `POWER_USES` 2). Fireball costs 10 and Black Hole 30 (`skills.json`). Nothing gives her mana on a kill.
- **No class owns small dice, crit faces, flips shared with allies, or the enemy's die.** Only the enemy witch gives a side a d4 (docstring, "tricks"). The Seer's placed dice are a subclass's (docstring, "styles").
- **Every class but the Tank is single-rank.** No party move changes rank, and no melee reaches the back.
- **Nobody makes the enemy's die worse except the Tank (Step In) and Guard.** No class owns a debuff on the die.
- **The two healthy subclass pairs guard the same thing.** The Crusader's cover and the Warden's Step In both protect the party, and four strong subclasses reach 78.9% together (d20-draft, "Subclasses").

## The roster: 15 classes

The first four are today's. Rank is where the class stands. "Mana" is how it avoids starving.

| # | Class | Rank | Job in a party of four | Its own rule on the die | Mana |
| --- | --- | --- | --- | --- | --- |
| 1 | Tank | front | holds blows off the others | Step In: the round's first attack on an ally in his rank keeps the lower of two dice | Guard brings Flow |
| 2 | Warrior | front | burst on one target | Payback: an enemy die of 5 or less is answered with a Strike | Strike Flow |
| 3 | Mage | back | area and elements | Afterglow: her die of 15 or more lands again at half | Draw Deep (starved: item 5 of SPEC) |
| 4 | Healer | back | mends, holds the undead | Daybreak: one roll read against every undead | cheap mends |
| 5 | **Ranger** | back | physical damage on any target | Kill Draw: a shot that kills refunds its cost, and her next shot rolls two dice; arrows ignore Cover | refund on a kill |
| 6 | **Skald** | back | buffs the party's rolls | Verses: a pool of d4s she fills by singing and spends by herself on any party roll short by 1 to 4 (the graze band) | cheap songs |
| 7 | **Hexwright** | back | debuffs, the enemy's die | Bane: a hexed foe's die showing 17 or more is read turned over (21 − f) | a hexed foe's misses feed her |
| 8 | **Brawler** | front | steady damage, Stagger | Twin: his skills read one d20 twice, the face f for a full blow and 21 − f for a half blow | every hit gives mana |
| 9 | Rogue | front | finishes the hurt | Openings: her crit face is 3 lower against a target carrying any status | a crit refunds the cost |
| 10 | Lancer | front | reach across ranks | Line: one roll read against an enemy in front and the one behind it; his melee reaches the back rank | Strike Flow |
| 11 | Wilder | either | changes rank by form | Forms: Bear (front), Wolf (front, the pack's two dice) or Owl (back), using the ally creatures' own data and tricks | a form change is free |
| 12 | Barrow-caller | back | extra bodies | Raise: a kill whose die shows 11 or more raises the foe as a thrall for 2 turns | mana on any death |
| 13 | Alchemist | back | rider faces for allies | Catalyst: a flask makes an ally's faces 13 to 15 carry its element (burn, chill, stagger) for 2 turns; flasks are sure, not rolled | flasks brewed at camp |
| 14 | Chancer | back | luck for the party | Calls: she sets Odd or Even; a roll of hers that matches doubles its rider and refunds its cost. She may spend her flips on allies' dice | refund on a matched call |
| 15 | Void-sworn | front | damage paid in health | Rift: a natural 1 is a crit that also hurts her; faces 2 to 4 graze and drain | pays health, not mana |

Ranks: six front, seven back, two either. No class needs an attacker stat to raise its hit chance. Advantage is earned in the moment, small dice are given by others, and riders and crit faces read the die alone.

### Coverage of roles and die mechanics

| Covered | Today | With the 15 |
| --- | --- | --- |
| Protect | Tank | Tank, Lancer (Phalanx), Wilder (Bear) |
| One target | Warrior | + Ranger, Rogue, Void-sworn |
| Area | Mage | + Alchemist (Bombardier), Brawler (Sweep Kick) |
| Heal | Healer | + Skald (Rousing Air), Alchemist (Apothecary) |
| Buff the party's rolls | none | Skald, Chancer |
| Debuff the enemy's die | Tank (Step In) | + Hexwright |
| Summon, extra bodies | none | Barrow-caller |
| Physical damage from the back | none | Ranger |
| Changes rank | none | Wilder, Lancer (Skirmisher), Ranger (Fleetfoot) |
| Advantage | Berserker (subclass) | Ranger, Skald (Anthem) |
| Small dice | enemy witch only | Skald, Brawler (Roll With It) |
| Flips shared with others | none | Chancer, Skald (Counterpoint upgrade) |
| Crit faces | Luck only | Rogue, Ranger (Quarry, Longeye) |
| Riders read off the die | Fire and Ice Mage | + Alchemist, Brawler, Hexwright (Backlash) |
| The enemy's die read or turned | Payback, Seer | + Hexwright, Skald (Lamenter) |
| One die read twice | none | Brawler |
| The natural 1 used | none | Void-sworn, Brawler (its second face is a 20) |
| A kill as a reset | none | Ranger, Barrow-caller, Warrior (Reaver) |

Still missing with 15: a class that acts between turns (left to bosses), and a class tied to camp actions (the Alchemist half fills it once camp actions are built).

## The road to fifty

Plain class plus subclasses. Two each gives 15 + 30 = **45**. A third subclass on ten classes gives **55**, and on all fifteen **60**. Every subclass is unlocked by a visible deed, done once in any run, and gives something up, as in the Dec 13 proposal (d20-draft, "Subclasses"). Deeds aim at last night's target: done in 30 to 60% of runs when tried, under 15% when not (`research-2026-12-15/design/REPORT.md`). A price is a `TRADE` entry (`rules_d20.py` line 313: `lose`, `armour`, `react`, `power`, `flips`, `cover`). The third subclasses (marked 3) come later.

The full list (40 subclasses: rule, deed, price) is `subclasses.csv` in this folder, kept as data so it can feed the model's `TRADE` table. `wave` is `built` for today's eight, `2` for the two of each new class, `3` for the later third.

That is 15 classes and 40 subclasses here, **55** ways to start a run. The ten third subclasses can be dropped, or five more added, without touching the rules engine. A third subclass is one row of data and one deed.

## What today's four lack beside the new ones

| Class | Lacks | Smallest fix | Key |
| --- | --- | --- | --- |
| Mage | starves; no reset on a kill | a spell of hers that kills refunds half its cost | `MAGE_KILL_REFUND` 0.5 |
| Tank | his own die does nothing of note (d20-draft finding 4) | an attack on him that misses puts a d4 on his next roll (Hold Fast), once a round | `HOLD_FAST` 1 |
| Warrior | nothing on a kill; the Reaver needs a plain hook | the draft's rank passive: a Strike at once after a kill, once a fight | `WAR_KILL_STRIKE` 1 |
| Healer | Daybreak is blank against the living (Wolves, Trorks) | Daybreak Buffets each living foe it hits, for 1 turn | `DAYBREAK_LIVING` 1 |

Each fix is one key, each needs a simulator row, and each fits a rule already in the model. The Seer and the Skald both touch the party's dice: keep the Seer's dice placed by her, and the Skald's spent by themselves, so the two never do the same job.
