# Enemies, elites and bosses: report (lane `enemies`, Dec 16)

Strongest evidence first. Numbers about our game come from the files named beside them, read this session; claims
about other games carry an address (also in SOURCES.md). Nothing was simulated in this lane (the brief: no long runs).
Pages were read with WebFetch before the coordinator's stop; the patent with curl (`ref/patent.html`).

## 1. Where the enemies stand today (our files)

**The bosses after act 1 are soft, and the mini-bosses after act 1 are no test.** From the saved table
`rules/results/d20/met.txt` (1000 runs each, the fights as the party meets them):

| Fight | coop won | solo won |
|---|---|---|
| act 1 mini / boss | 94.1% / 81.4% | 97.0% / 72.5% |
| act 2 mini / boss | 99.2% / 95.2% | 98.5% / 89.9% |
| act 3 mini / boss | 99.9% / 98.2% | 99.6% / 94.1% |

The same boss ends all three acts (`rules_d20.py` `encounter()`: `foe("Trork Chieftain", ...)` for every boss stage,
`foe("Aberrant Brute", ...)` for every mini). The run's only wall is act 1's boss; after it the heroes' tools outgrow
a creature that learns nothing. The d20 draft says it: "Their bosses are softer still: 85%, 95% and 97% are beaten.
The boss needs its own pass" (`docs/design/d20-draft.md`, line 674).

**Two of the six tricks almost never fire.** `met.txt`: "a Zombie stood back up 0.05 times, a Rend numbed 0.06
times" a fight. A trick seen once in twenty fights teaches nothing. The Zombie's stand needs the killing die under 11
(`STAND=11`) from a party that hits or crits on 82.7% of its rolls (crit 17.3 + hit 65.4, same file); the Ghoul's
numb needs Rend (weight 1 of 3) to hit and its bare die to meet the target's Ward.

**The witch's chant is off** (`AURA=0`): measured at 14 and 7 points of clear rate (d20-draft lines 554, 794). It was
an always-on aura the party could only answer by killing her.

**The shown moves seldom ask for anything.** Guard is 5.2% of coop party turns and 3.5% of solo turns (`met.txt`).
Intents exist (`unit.intents`; the model's `incoming()` sums them per hero), but every enemy move is a blow of 0.7 to
2.0 times power (`skills.json`: Bite 1.0, Heavy Swing 1.6, Crush 2.0, Sweep 0.9, Volley 0.7). Nothing winds up,
counts down or lands later.

**The boss's only rule is a number.** `BOSS=dict(hp=3.6, dmg=2.05, enrage=0.5)` (`rules_d20.py` line 183) and
`Unit.acts()` (`rules_v0.py` line 270): under half health it acts twice, both at its own place in the order. "A boss
that acts between turns" (d20-draft line 164) was never played.

**Elites are partly stat bumps.** `affix()` in `rules_d20.py`: Armoured is 1.75 times the health, Swift +10 on the
order roll. Regenerating (keep it hurt), Vengeful (who lands the last blow) and Splitting (rank moves) each ask a
question. The Dungeon's d6 is five affixes and an ambush (`dungeon()`).

**What we can stage today.** The tech notes list the 16 models read from 0.7.7's Assets.zip (Bear, Wolf, seven
Trorks, Ghoul, Skeleton Archer and Fighter, three Zombie_Aberrant, Zombie) with their animation sets: the Trorks share
Enraged, Roar, Rally, Taunt, Kneel; no attack set was found for the Ghoul or the Aberrants (`docs/tech-notes.md`, "The
16 creatures' models", "Creatures' attack clips"). Every new creature below needs its model and clips read from
Assets.zip first (the `hytale-facts` skill).

## 2. Hytale's creatures: enough for one faction per act

The community's list of every entity key (hytalemodding.dev "Entities"; last night's clone,
`/home/claude/research-2026-12-15/_verify/HytaleModding__site/content/docs/en/server/entities.mdx`; not checked
against Assets.zip) names among others: Trorks plus `Trork_Shaman`, `Trork_Sentry`, `Healing_Totem`,
`Wolf_Trork_Hunter`; nine Outlanders (Berserker, Brute, Cultist, Hunter, Marauder, Peon, Priest, Sorcerer, Stalker)
and `Wolf_Outlander_Priest`; Scaraks (`Scarak_Broodmother`, Defender, Fighter, Fighter_Royal_Guard, Louse, Seeker);
Goblins (Boss, Duke, Lobber, Miner, Ogre, Scrapper, Thief, `Bomb_Fire_Goblin`); undead in five finishes (Burnt, Frost,
Sand, Incandescent, Pirate; `Skeleton_Burnt_Praetorian`, `Skeleton_Sand_Assassin`); the Void (`Crawler_Void`,
`Eye_Void`, `Larva_Void`, `Spawn_Void`, `Spectre_Void`, `Golem_Guardian_Void`, `Necromancer_Void`); `Yeti`,
`Fen_Stalker`, `Emberwulf`, `Spider`, `Wraith`, `Shadow_Knight`, six crystal Golems.

What they do in Hytale (bisecthosting mob guide): the Outlander Priest and Sorcerer "summon two wolves"; the Trork
Hunter is "accompanied by a 38 HP wolf"; the Scarak Defender "stays put, spawns two to three Louse"; the Broodmother
"summons two Scarak Fighters, and periodically spawns Scarak Louse"; the Seeker fires "poison projectiles that cause
damage over time"; the Goblin Lobber "throws bombs ... and flees"; the Void Eye "summons two to four Void Crawlers";
the Void Spawn "blocks". A boss guide (thespike.gg): the Burnt Skeleton Praetorian "summons minions ... slow, heavy
wind-up attacks"; the Broodmother's "egg sacs spawn reinforcements and should be destroyed first"; the Yeti "throws
and slams, which arm movements telegraph. Fire is its weakness"; the Trork Chieftain's "charges ... leave it open
after a miss". Zones (nodecraft): Emerald Grove (Trorks, Kweebecs, swamp undead, Fen Stalkers), Howling Sands
(Scaraks, Ferans, Cactee), Borea (Outlanders, Yeti, Void eye), Devastated Lands (Emberwulf, Cave Rex, fire golem).

**Finding:** Hytale's own behaviours already are turn tricks: summoners, a blocker, a bomb thrower, a wind-up. The
acts map onto zones: act 1 the Emerald Grove (Trorks and the swamp dead: today's roster), act 2 the Howling Sands
(Scaraks, the sand and burnt dead, Goblins), act 3 Borea and the Void (Outlanders, Void). Kweebecs and Ferans are
mostly peaceful in Hytale and stay off the enemy list.

## 3. How the best turn-based games make a fight a puzzle

1. **Tell everything, then make the tell the problem.** Into the Breach: "we would sacrifice cool ideas for the sake
   of clarity every time"; an animation of a weapon is "a thousand times more effective" than text
   (gamedeveloper.com). A Slay the Spire lessons page calls shown intent "the single most-transferable Spire
   mechanic" that "removes feel-bad RNG, replaces it with planning skill". Angel's call is that rule; we lack intents
   worth reading.
2. **Kill order as the puzzle, sometimes inverted.** Darkest Dungeon's Swine Prince: hitting his helper Wilbur sets
   off a party-wide blow; killing Wilbur makes the Prince enrage every round; killing the Prince first ends the
   quest (darkestdungeon.wiki.gg). A helper should change its boss, and "kill the adds first" should not always win.
3. **A bar the party breaks.** Honkai Star Rail: toughness falls only to the right kind of hit; at zero the enemy is
   delayed 25% and takes the type's debuff; it refills on the enemy's next turn; some enemies lock it for a phase
   (honkai-star-rail.fandom.com). Octopath Traveler 2: a shield of N hits on a weakness; a break "skips its turn" and
   "drastically reduces their defenses" (destructoid.com). For our d20: a count of hits during a wind-up; no stat
   raises the chance.
4. **A visible countdown.** Wildfrost: each card shows a counter that drops by one a turn; at zero it acts; Snow stops
   the count (wildfrostwiki.com). A countdown is intent told several turns ahead, and gives statuses a new job.
5. **Bosses that act between the party's turns.** The "action-oriented monster" idea gives a lone boss extra actions
   on a three-round arc (position, escape, explode) so a party's numbers do not drown it (slyflourish.com). For us: a
   second slot in the turn order, shown on the rail.
6. **Co-op.** Slay the Spire 2's co-op raises enemy health with players and keeps each attack's damage "since enemies
   hit everyone at once" (gamesradar.com). MMO raid design avoids building around one class's ability and gives
   "devastating abilities that have a slow startup" (gamesradar.com, 2013).

Not verified (not opened, or the page lacked it): Monster Train's boss rules, Gloomhaven's boss cards (the rules
site gave an index only), Expedition 33, Chained Echoes, Sea of Stars, Across the Obelisk, For the King, the
tabletop game's lair actions.

## 4. The nemesis and the patent

Google Patents (curl, `ref/patent.html`): US 10,926,179 B2, claim 1: a processor detects "a predefined one of the
game events involving an interaction between the avatar and the first non-player character", changes "second
character parameters ... for control of a second non-player character" that opposes avatars, and outputs "an
indication of the second character parameters that are changed". Claim 2 names "the avatar death" as a trigger;
claims 3 and 4 add a faction and a ranked hierarchy. Priority 2015-03-26; anticipated expiration 2036-08-11 (Google's
dates, which it says are not legal conclusions).

The draft's nemesis ("the enemy that beat you returns with a name, a little stronger", line 163) has the shape of
claim 1 with claim 2's trigger. **It should not be built in that form.** This is a reading of claim text, not legal
advice. The SPEC gives a replacement (Bounties) in which nothing done in play changes any enemy.

## 5. What is weak, in one list

1. One boss and one mini-boss for three acts; act 2 and 3 bosses won 95 to 98% (coop).
2. The Brute and the Chieftain have no trick: bags of health.
3. Two tricks are near-invisible (0.05 and 0.06 a fight); the chant is off.
4. No enemy move lands later than its turn: no wind-up, countdown or summon. Guard is 5% of turns.
5. No helper changes its boss; the enrage is two actions at one place in the order.
6. Two of five elite affixes are only numbers.
7. Acts 2 and 3 have no faction of their own; eight creatures fill 27 stages.
8. The draft's nemesis matches a live patent's claims 1 and 2.

## 6. Red flags

No page or file read in this lane asked an agent to do anything.
