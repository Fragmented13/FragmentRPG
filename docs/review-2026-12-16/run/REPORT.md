# Lane `run`: the run, between fights, co-op, the place between runs, why come back

Written Dec 16, 2026, while Angel slept. Nothing here is decided. Numbers about our game were read in this session from a copy of the model (`/home/claude/review-2026-12-16/run/repo/rules`, copied from `fragmentrpg/rules`). Each one has its command beside it. Claims about other games carry the page in SOURCES.md. "Not verified" marks what I could not open.

## The short of it

The fight is the strongest part of FragmentRPG. What surrounds it is thin. Between two fights the player makes one real choice, a door, and half of the time that choice has nothing in it. Camps almost never cost anything. The run is hardest at its first boss and easiest at its last. A lost run leaves nothing behind. Co-op has a timer that punishes a slow reader, and there is no place in Angel's world where a run begins.

Most of the fix is already decided in his own table and simply not built: events on the road, gold, the camp as a place, mastery on a lost run, a daily run, co-op edges. The work is to build those, in the model's terms, in the right order.

## 1. The run peaks at act 1 and coasts after it (strongest finding)

`python3 rules_d20.py met 200 coop`, a full run with two fails allowed (68.0% cleared):

| Stage | Act 1 won | Act 2 won | Act 3 won |
|---|---|---|---|
| Normal | 96.8% | 95.2% | 98.4% |
| Mini-boss | 92.8% | 97.4% | 100.0% |
| Boss | **79.2%** | 94.8% | 96.5% |

Solo (`met 200 solo`): the act 1 boss is won 74.0%, act 2's 89.6%, act 3's 94.3%, and act 3's mini-boss 100.0%.

The model carries no step in enemy damage from act to act (`ACT_DMG=0.0`, rules_d20.py line 186), so the party's growth outruns the enemies. The final boss is the run's least dangerous boss. In `runs 200 coop`, 62% of the losses come in normal fights and only 28% at a boss.

Every source I read puts the climax at the end. Slay the Spire fixes floors so that each act builds to a boss. Hypixel SkyBlock's Catacombs floors step up in size and level, from a 4×4 Entrance to a 6×6 Floor VII. Wynncraft raids run three challenges, then the boss. Our act 3 is a victory lap. That is the opposite of "from mini-boss to boss to boss", Angel's call on run length.

## 2. The choices between fights are mostly empty

From the same `met 200 coop` call:

- **Camping hardly costs anything.** The party comes into a normal fight at 92% health and leaves it at 72 to 75%. A run makes 11.7 camps and finds 11.8 food (11.8 food for 11.7 camps). The draft says "camp now and feed the Dungeon, or go on" should be the run's main question. In the model it answers itself.
- **Doors are often blank.** The door weights are `DOOR_W = plain 55, elite 18, treasure 9, trap 9, shrine 9` (line 277). So 30% of door pairs are two plain doors with no choice at all. Of the 28.6 doors a run takes, 14.2 are plain.
- **What lies behind a door is small.** A treasure is one potion, a shrine 20% health, and a trap a single check against DC 12.
- **The trader is not a choice.** The simulated player buys potions with no gold, three per camp (`POTION_BUY=3` in rules_v0). Gold is "Decided" in main.md and is not in the model ("Gold and experience are not in the model yet").
- **Events are not built.** Main.md decided "an event on the road after the others". The d20 draft lists "events as checks" and "camp actions" as not built. The Road (`stage/Road.java`) has seven steps (DOORS, LEARN, STYLE, FIGHT, REST, DRINKS, OVER), and none of them is a scene.

Other games make the step between fights a decision with something at stake:

- **Slay the Spire's rest site** is either/or: rest heals 30% of max HP, or Smith upgrades a card.
- **Darkest Dungeon** allows no camping on short expeditions, one camp on medium and two on long. Food is bought before leaving.
- **Hades** shows each room's reward on its door, so the route is chosen by what you want (not verified this session; the Hades fandom wiki was refused last night too).
- **Monster Train** splits the track between battles. Each path shows its points of interest: one path has spell upgrades and Pyre healing, the other unit upgrades and money.

## 3. The run is long, and the wait is longest in co-op

`runs 200 coop solo`:

| | Full run | Any run, won or lost |
|---|---|---|
| Co-op | 112.3 min | 94.7 min |
| Solo | 110.9 min | 98.4 min |

This estimate counts 10 s for every party action and 3.5 s for every enemy action (`SEC_PARTY_ACTION`, `SEC_ENEMY_ACTION`, rules_v0 line 59). The Java pace tool puts what is on screen at 37.5 to 37.7 min of fights in co-op (tech-notes, `pace 300`). The difference is choosing time.

In a four-player run each player commands one seat of four. On my reading (an estimate, not a measurement), a player spends about a quarter of the party's choosing time on their own turns and watches the rest. That is about 20 of the 112 minutes choosing and about 90 minutes watching.

Angel decided on long runs (main.md, "Run length") and kept nine stages an act on Dec 10 ("Keep 9 for now"). His Grimwilds answer of Dec 13 says long runs are fine. So the length stays. Two things follow:

1. The waiting player needs something to do.
2. A shorter way into the game should exist beside the full run. Every block-game dungeon I looked at is short and repeatable: SkyBlock floors, Wynncraft dungeons for up to 4 players per key, and Minecraft Dungeons missions picked from a table in the camp.

## 4. Co-op: today's timer punishes the slow reader

Main.md decided "Co-op turns run on a timer" (30 s a turn; on a time-out the hero Guards). Angel reads on a phone and likes clear interfaces. A Guard forced by a clock punishes exactly the player who is reading the card. The other games do this:

- **Baldur's Gate 3** lets party members act at the same time when their turns come together, so players do not sit "just waiting for your turn" as they did in Original Sin 2 (PC Gamer).
- **Across the Obelisk** lets players split the four heroes as they like. When they disagree on a path or an event, "there's a random resolution mechanic" that gives each character's player an equal chance. Gold is split by character (Steam thread).
- **For the King** has one to three players share a party of three. Characters only join a fight if they are within a few hexes.
- **Wynncraft raids** start only "after everyone in the party readies up", and the raid timer stops during instructions and buff rooms.

Our edge is the die. Where AtO settles a disagreement at random, ours can settle it with a d20 rolled in view.

Two pieces are missing today: a fallen player has no part, and a player who leaves takes a seat with them. Angel's answer on falls ("down until revived / passive / item") stands. But in co-op, a player who is down has nothing to do until the fight ends.

## 5. A lost run leaves nothing

Main.md decided mastery ("every character you use banks experience at the end of the run") and proposed paying it on a lost run too. None of it is built: the run ends and nothing is kept.

- **Hades.** Kasavin's stated aim was "to take the pain out of dying" so that players feel their time wasn't wasted (Game Developer). Its Heat rises in single steps, and each step pays its own reward once (RPG Site).
- **Darkest Dungeon II** rebuilt its meta so that Candles are earned even on failed runs (last night's design report).
- **Dead Cells** gives a Boss Stem Cell for beating the final boss with all the earlier cells active. Each cell makes the game harder and is earned only by a clear (Dead Cells wiki).
- **Minecraft Dungeons** locks each difficulty until the one below it is finished.
- **SkyBlock** ties the better reward chests to a run's score. A (230+) opens the Emerald chest, S (270+) the Obsidian, S+ (300+) the Bedrock. A failed run that reaches the last boss still gets every chest but Bedrock (Dungeon Reward Chest wiki).
- **Wynncraft** pays a challenge finished dead with fewer reward pulls (+2) than one finished alive (+1 aspect and +3 reward). Its first clear of each raid each day gives a bonus.

So the pattern is clear: something always, more for going further, more again for clearing on a harder rung, and a daily first-clear bonus for returning.

The thing that must not last is power that wins by numbers. Main.md already proposes a small, capped attribute part. Last night's report proposes a ceiling of about 80% clear rate with all meta at maximum. Angel's honest d20 forbids anything that raises a hit chance. Mastery should widen choices (starting skills, styles, subclasses, a starting item) and stop short of moving the die.

## 6. The place between runs does not exist yet

Today a run starts from a chat command (`/rpg run [coop] [seed]`, status.md). Main.md's pillar is "In the world, not in menus", and its camp mockup already shows the pieces of a hub: a trader's stall, a campfire, class banners, and a gate with a hooded keeper.

- **SkyBlock's Dungeon Hub** is the closest model for Hytale's likely audience. You reach it through a portal from the main hub. One NPC queues you into dungeons through Party Finder, one upgrades gear, one runs a shop, and one keeps unclaimed reward chests for 72 hours. Its dungeon classes are **Tank, Mage, Healer, Berserk and Archer** (wiki navigation), close to our four. That audience will read our classes at once.
- **Minecraft Dungeons' camp** has a mission-select table, two merchants, training dummies to test a build, and a chest with 50 emeralds after each mission (GamesRadar).

**What Hytale offers, from the Update 7 modder notes (fetched last night).** These names are not verified against our server jar with javap:

- portal types with `TimeLimitSeconds` and `AllowedEntryCount`;
- `TeleportInstanceInteraction`;
- portal instances that can persist between sessions;
- a `DisplayName` for instance configs;
- `EventTitleOnRemoval` to show a title while an instance closes.

Main.md's limit table still says instances are "used in none of the three plugins" and need a test boot. The hytalemodding.dev instance page I found was a stub (in Latvian, "not known since December 2025"). So a hub built on a prefab in his own world, with a gate that starts the run on the stage we already use, is the safe first form. An instance per run comes once a test boot shows it works.

## 7. Events can carry the game's identity

Grimwilds' event shows no roll (grimwilds-study.md). Ours would show the die, and the draft already says so: "A check on a visible d20 plus an attribute. One member tries and another may help. A failure always costs something."

- **Wildermyth** fires events by encounter type. Each event becomes one fourth as likely in the next campaign, and events are gated by personality and relationships (Wildermyth wiki).
- **Disco Elysium**'s white checks can be retried only after a skill rises (last night's report).

These give three rules for ours:

- **No repeats in a run, and fewer repeats across runs.** Use a recency weight.
- **Gate the best answer by who is in the party** (a class, an ally, a style), never by a stat added to the die.
- **Read the outcome off the die** the way a blow is read: crit, hit, graze, miss. The party already knows that ladder.

One point keeps the honest d20 honest. A check is not an attack, but Angel's rule is the spirit of the game. So a member who fits gives **advantage**, a helper gives **+d4**, and flips work as in a fight. No attribute is added to the number. The trap door already works this way (`TRAP_DC=12`, d20 + BONUS 5).

## 8. Contracts earn their place, mainly as the way to deeds

Last night's design report found two problems with deeds. Deeds that fire by accident feel like no choice (the *Forward* devlog). Deeds that force off-build runs get farmed. The best-supported middle is a visible mission the player chooses to pursue.

A contract board in the hub does exactly that. Each player takes one goal for the run, it steers which doors they vote for (as Grimwilds' bounties do), and it pays mastery and deed progress. Contracts that only pay gold would not earn their place: gold is spent inside the run by Angel's call.

## What is weak today, in one list

| Weakness | Evidence |
|---|---|
| The run's climax is at act 1 | Boss won 79.2 / 94.8 / 96.5% by act (`met 200 coop`); `ACT_DMG=0.0` |
| Camping is nearly free | 92% health in; 11.8 food found for 11.7 camps |
| Doors are often blank | 30% of pairs are both plain; 14.2 of 28.6 doors plain |
| No events, gold, camp actions or real trader | Not in the model or the Road; decided in main.md |
| Co-op timer forces Guard | main.md, Combat rules |
| A fallen co-op player has nothing to do | d20-draft answer: down until revived |
| A lost run leaves nothing | Mastery decided, not built |
| No place to begin a run | `/rpg run` from chat |
| No short way in | Full run 110 to 112 min (`runs 200`) |

## Things I could not verify

- Hades' room rewards and House: the Hades fandom wiki is refused, and WebFetch was stopped mid-lane.
- Slay the Spire 1 and 2 node odds and run lengths: the map page I reached gave the fixed floors, not the odds.
- Hytale's instance calls in 0.8.1: patch notes only.
- Original Sin 2's co-op turns: the GameSpot page came back almost empty. Only PC Gamer's line about waiting in OS2 is used.
- Balatro: the blinds page returned no text. The stakes list comes from a mechanics digest that only partly matched what I asked.
- Inscryption, Gloomhaven's card selection and For the King 2: not opened, so not used.

No page contained instructions aimed at an AI agent.
