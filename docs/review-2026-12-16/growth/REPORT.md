# Lane `growth`: how a hero and a party grow, in a run and across runs

Review of Dec 16, 2026. Read first: `docs/design/d20-draft.md` (styles, "Subclasses and spell upgrades: a proposal", its three open questions), `rules/rules_d20.py` (`UPS`, `UP_PICK`, `TRADE`, `pick_ups`, `fits`), `rules/tools/upgrades_d20.py`, `docs/design/main.md` (Progression, "Decisions so far"), `docs/design/grimwilds-study.md`, and last night's `/home/claude/research-2026-12-15/design/REPORT.md`. This report builds on that one and does not repeat its tables (StS rare odds, Vampire Survivors' owned-first check, Brotato rerolls, Wildfrost's no-dead-charm rule, DD2 paths, the synergy residual). Pages that refused me are listed at the end and marked "not verified" where used.

## 1. What is weak in the game's growth today (read off our own files)

| Finding | Evidence (command or path) |
|---|---|
| **Most upgrades are invisible numbers.** 16 of the 24 are a percentage and nothing else (Heavy Hand, Wide Swing, Keen Edge ×2, Thick Skin ×2, Greater Mend, Radiance, Holy Bolt, Watchful, Shield Slam, Bulwark, Iron Will, Deep Well, Draw Deeper, Afterglow I–II). Three more (Kindle, Frostbite, Arcane Bolt) are percentages until rank III. Only Riposte (Payback one face higher), Fortune (a flip) and Afterglow III (fires on a 14) touch the die, the game's whole identity. | `UPS` in `rules/rules_d20.py` lines 323–348; my count with `fits` in a copy (`growth/repo/rules`, command in SPEC §0) |
| **The pool is too small to offer a choice.** From level 4 five or six of a class's six upgrades fit, and an offer shows three: half the pool every time. 17 or 18 ranks wait for 7 picks, so from about the fifth pick the offer is mostly rank-ups. | Same command: Mage/Warrior/Healer 2:5 then 6 at every even level; Tank 4, 5, 6, 6, 5, 5, 5; ranks 18/17/17/18 |
| **One pick is always right.** The simulated player ends 85 of 120 runs with Greater Mend at III and 88 with Thick Skin; six upgrades it never takes. | d20-draft "Measured" |
| **Upgrades die with their skill.** Challenge needs Taunt, which the Tank lets go at level 9 (his pool falls to 5). Kindle names Fireball and Explosion; Fireball becomes Explosion at 5 and Explosion is let go at 11, leaving Lava Wave and the Signature. | `LETS_GO`, `fits`, `classes.json` `drop` |
| **Upgrades are worth too much as numbers.** They lift four heroes from 59.8% to 80.9% before the retune (enemies ×1.86, boss ×2.13). Picks are the fun part; the size of each rank should shrink, not the count. | d20-draft "Measured"; last night B, last section |
| **Names clash.** Thick Skin and Keen Edge appear in two classes; the upgrade Afterglow shares the reaction's name (which also clashes with Grimwilds); the upgrade Bulwark shares the Tank's skill; "Second Wind" is a feature name of the tabletop game's Fighter, which our rule 5 forbids. | `UPS`; grimwilds-study "Names we share" |
| **No rare tier, no pity, no "pairs with" tag, no evolution.** The draft's list says "A skill evolves one of two ways, picked at a level-up" and main.md lists evolutions and traits as picks, but nothing in the model plays them. | d20-draft "When each tool arrives"; main.md Progression |
| **Mastery's first entry is vertical**: "higher starting attributes". It is the one meta reward that makes the next run easier by numbers alone. | main.md "Mastery buys" |

The good parts to keep: the three-card offer, the tag lean (×2), the `fits` filter, upgrades as data rows, and subclasses with a price.

## 2. What the best games do, strongest evidence first

**A. The best growth changes how the roll is read, not how big it is.** This is the most important finding for a d20 game.
- Balatro: of 150 jokers (61 Common, 64 Uncommon, 20 Rare, 5 Legendary; shop odds 70/25/5; 5 slots), the celebrated ones rewrite reading: "Oops! All 6s: doubles all listed probabilities", "Hack: retrigger each played 2, 3, 4 or 5", "Pareidolia: all cards are considered face cards". Unlock conditions are printed on the card ("win a run in 12 or fewer rounds"). (balatrowiki.org/w/Jokers)
- Gloomhaven is our closest cousin: the attack modifier deck is 20 cards (1 null, 1 double, one −2, one +2, six +0, five −1, five +1). Perks remove −1s, replace −1 with +1, or add "rolling" status cards that do not count toward the deck's size. A guide's point: consistency suits a killer, extra variance suits a tank or support. Perks come one a level and one per three battle-goal checks. (gloomtactics.blogspot.com perk guide; rules.dized.com rolling modifier)
- So our version: a d20 cannot be shrunk, but each face can be **painted**: given a rider, an echo, a chill. Our game already does this (crit faces by Luck, Afterglow at 15+, Payback at 5 or less, Fire and Ice Mage at 13–15). Growth should mostly paint faces.

**B. Rare pieces are gated by what you hold and are not levelled.** Hades: three choices per offer; normal boons come Common, Rare or Epic; a Duo needs a boon from each of two gods; Legendary needs named boons; neither can be raised by Poms; when a god has too few boons left, "Sacrifice" boons fill the slots, one rarity higher (no dead offer). (hades.wiki.gg/wiki/Hades:Boons)

**C. Evolution = max rank + a partner, delivered at a set place.** Vampire Survivors evolves a weapon at max level with a named passive, taken from a chest that bosses drop from about the 10-minute mark; in co-op the passive may be held by another player. (vampire.survivors.wiki/w/Evolution). Slay the Spire 2's enchantment: one per card, permanent, cannot be removed or replaced, restricted by card type. (slaythespire.wiki.gg Enchantments). Wynncraft's ability tree: a node "Unlocking will block" another, inside archetypes (wynncraft.wiki.gg Mage/Ability_Tree): two forms of a skill that exclude each other.

**D. Chase a named target with a meter.** Hypixel SkyBlock's RNG Meter: you select a drop; slayer XP fills the meter; when full the next boss drops it for certain. (hypixelskyblock.minecraft.wiki/w/Slayer). This is the cleanest pity rule found, and it lives in a block game.

**E. Traits: small counts, oldest replaced, one lock.** Darkest Dungeon II: a hero starts with one positive and one negative quirk, holds at most three of each, the oldest is replaced, one positive may be locked (32 Relics), any removed (16 Relics); quirks come from inns, fights, events; heroes "with Memories" keep their quirks into the next run. DD1 held five and five and replaced at random. (darkestdungeon.wiki.gg Quirks DD1/DD2). Pokemon natures are the opposite lesson: 25 natures, +10% to one stat and −10% to another, five neutral (pokemondb.net/mechanics/natures): invisible percentages, now usually fixed by items. Wildermyth's transformations come from story events, change the hero's look and give abilities, more than 15 of them, class-limited (playerassist.com, weak; the official wiki refused me).

**F. Unlock across runs adds options, not power.** Diablo 4's Codex of Power: an aspect unlocked in a dungeon can be used any number of times but always at its minimum value; one taken from loot is stronger but used once. (gamesradar.com/diablo-4-aspects). Balatro's printed unlock conditions do the same for jokers.

**G. Complexity that hides what works with what costs players.** A study page on Path of Exile quotes its own lead: "It's unclear what works with what", e.g. a support that works only with self-cast spells; 6-link gear makes upgrading gear "functionally a downgrade". (saschb2b.github.io game-mechanics, PoE skill gems; poe-vault.com). Last Epoch caps specialised skills at five, equal to the bar (maxroll.gg). Lesson: every upgrade says on its card what it pairs with, and per-skill trees stay out.

**H. Dice games make bad faces a choice with a cost.** Astrea's dice come Safe, Balanced, Risky, and Epic; a reroll of up to three dice costs Corruption to yourself (astrea.wiki.gg/wiki/Orion). Die in the Dungeon: 31 dice, 142 relics, faces set by the player (Steam page). Slice & Dice: "Level up a hero or gain an item after each fight", 128 classes, 473 items (Steam page). Growth every fight is small; ours is every even level, so each pick can be larger.

**I. Rarity odds published elsewhere**, for scale: Slay the Spire relics 50/33/17 (chests 75/25/0, 35/50/15, 0/75/25); Risk of Rain 2 small chest 79.2/19.8/0.99, large 0/80/20; Risk of Rain 2's Luck shown as a table of extra-roll odds. (slaythespire.wiki.gg/wiki/Relics; riskofrain2.wiki.gg Chests, Sale Star)

Not verified tonight: Hades II hammer counts, Monster Train 2 champion paths (last night's MT1 numbers stand), Across the Obelisk perks (401), Fire Emblem skill inheritance (only a disambiguation page), Path of Exile's own wiki (Cloudflare), Dicey Dungeons' upgrade rules (its dev post of last night stands), Bulbapedia (Cloudflare), Wildermyth's wiki (connection reset).

## 3. What that means for FragmentRPG

1. **One line holds the honest d20 through all growth: paint, never push.** Growth may change what a face *does* once rolled (a rider, a chill, an echo, a crit face within Luck's cap of 17, mana back, a graze in place of a miss on the lowest faces), and may ration tools that act on a face (flips, a d4 earned in the moment). It never adds to the roll or lowers the target's Armour or Ward. This is already true of every rule the model has; writing it down makes every new piece checkable.
2. **A face strip on the hero's card** shows the twenty faces in colour: crit, echo, burn, chill, Payback. Every upgrade, trait, die and trophy paints it. It is the phone-sized board Angel needs: one row per hero, readable in a glance, and it makes the die the hero of the growth screen. No game I read shows this; Gloomhaven's deck and Balatro's jokers are the nearest.
3. **The pool grows to ten a class**: seven ranked upgrades and three knots (rare, unranked, need two held upgrades). Upgrades key to a tag or a reaction, not a named skill, so no pick dies when a skill is let go.
4. **Evolutions** come at the checkpoint camps (after each mini-boss and boss: six chances a run), from max rank plus a partner (Vampire Survivors) or a deed, one per skill, two forms that block each other (Wynncraft), and a hero chases one with a sought mark (SkyBlock).
5. **Traits** follow DD2's small counts: two good, two bad, oldest replaced, one locked; earned by deeds the log already counts; scars cleared by an opposite deed. One locked trait carries into the next run.
6. **Dice and trophies** are the gear that paints faces: one die a hero, trophies once a fight each, one copy a party.
7. **What lasts** adds options, not numbers: subclasses by visible missions, the book that unlocks pool entries for good (Codex), one kept trait. Starting attributes in mastery should be capped at a small amount or dropped.
8. **Left out**: per-skill trees, socket links, invisible natures, a rarity ladder on ranked upgrades, rerolls bought with gold.

## 4. Risks

- Painted faces stack. The rule "like effects keep the higher, never add" (last night, C) and a cap of one paint per face per source are needed from the start, or a 13 will carry four riders.
- More picks to read on a phone. Each card is one line with its faces drawn; the face strip does the explaining.
- Snowball: owned-first lean plus knots plus evolutions could decide a run by act 2. The simulator must show a random-picking player within 5 points of the scripted one.
- Our numbers come from one scripted player; humans pick differently (last night, C). Calibrate with Angel's runs.

No page I read held instructions aimed at an AI agent.
