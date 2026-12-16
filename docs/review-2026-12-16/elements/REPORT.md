# Elements, powers and statuses: report (lane `elements`, Dec 16)

Angel's words: "New traits, "elements"/powers". Below: what our game already has (read from the repository
tonight), what Hytale itself gives us to build on, and what the best games teach. Strongest evidence first.

## 1. What our game has today (read from files)

**The combination layer already exists in our data. Nobody named it.** `skills.json` has a `payoff` field. A move
with a payoff does `K["PAYOFF"]` = 1.25 times its damage to a target that already carries that status
(`rules_d20.py` line 677; `rules_v0.K`). Four moves have one:

| Move (who) | Its own kind | Pays off on | Usually laid by |
|---|---|---|---|
| Smite (Healer) | light | Burn | the Mage's fire |
| Maul (Bear) | a blow | Chill | the Mage's Frost Bolt, or a witch's Hex on us |
| Black Hole (Mage) | a pull | Burn | the Mage herself |
| Heavy Blow (Warrior) | a blade | Buffet | his own Sunder, the Owl's Gust, the Mage's Black Hole |

So two of the four already cross seats: the Healer cashes the Mage's Burn, and the Bear cashes her Chill. That is
the seed of reactions between party members. It is silent today: no icon, no word in the log, +25%, and it fires the
same whether one hero or two set it up.

**Statuses today and the lever each one pulls on the d20** (docstring of `rules_d20.py`):

| Status | From | Lever | Numbers |
|---|---|---|---|
| Burn | Mage's fire | damage at the turn's start, no die | 0.4 x Magic a tick (`K["BURN_MULT"]`), 2 or 3 turns |
| Chill | Frost Bolt, Hex | a d4 off its own rolls (Ice Mage: lower of two dice, loses the action on 4 or less) | `ICE_LOSE` 4, `ICE_FROM`-`ICE_TO` 13-15 |
| Stagger | Shatter, Shield Bash, Slam | next roll lower of two dice, 5 off | `STAGGER_OFF` 5 |
| Buffet | Sunder, Black Hole, Gust | rolls against it add a d4 | |
| numb | Ghoul's Rend (trick) | next turn is a Strike or a Guard | read off its die vs Ward |
| cower | Healer's Daybreak | undead do not act until hurt | `DAYBREAK` 2 |

The small dice share one table (`_SMALL` in `rules_d20.py`): at most two d4 on and one off. Any new status must fit
that table or use another lever.

**The die has six clean levers for a status** and five are in use: damage with no die (Burn), a d4 off (Chill), a d4
for whoever rolls against it (Buffet), two dice the lower (Stagger), a lost or narrowed turn (numb, cower). Two are
free: **a face that triggers** (the crit face; Luck already moves it, `LUCK_PER_FACE` 3, `CRIT_FACES` 3) and **the
sidestep and the flip** (the party's own defences; no enemy touches them). That gives a natural ceiling: about six
statuses a player can read, each with a different feel on the die.

**Elements are tagged inconsistently.** `skills.json` gives `"element"` to the four fire spells and Smite only.
Frost Bolt has no element. Shield Bash and Slam carry `"blunt": true` instead. The model keeps its own tuples
(`FIRE`, `LIGHT`, `BLUNT` near line 297) and the Zombie's `stays_down` and the Skeleton's `BLUNT` = 2.0 read those
tuples, not the data. Weakness exists in two creatures, written as one-off tricks.

**The `chance` field is vestigial.** In the d20 rules a keyword lands with a hit (a spell) or when the die alone
meets the Ward (a blade). `chance` is read only as "is it 1.0", which makes the keyword sure (Lava Wave, Inferno)
(`kw_lands`, line 717; AI value, line 1105). Values like 0.35 or 0.7 mean nothing to the game. A cleanup, and a
free slot: `chance` can become `sure: true`.

**The design doc already named four elements.** `docs/design/main.md`, Keywords: Burn = Fire, Chill = Ice,
Stagger = Earth, Buffet = Wind, "the forge's four elements", with "setup, then payoff" as the pattern. The forge
(`/home/claude/fhm-forge/docs/forge-elements.md`, `forge-elements.json`) built all four in Hytale: materials
`Ingredient_Fire_Essence`, `Ingredient_Ice_Essence`, `Ore_Onyxium` (earth), `Ingredient_Lightning_Essence` (used
for wind); effects `Burn`, `Ability_Frost_Chill`, our `Forge_Earth_Staggered`, `Forge_Wind_Buffeted`; damage causes
`Fire`, `Ice`, `Earth`, `Wind`. The same notes list `Ingredient_Void_Essence`, `Ingredient_Life_Essence` and
`Ingredient_Water_Essence` as in Hytale's item list (forge's reading, game version of that reading not checked tonight).

**What is weak today**
- A status is a solo tool. Nothing tells a second player "your blow now does something special here".
- Weakness is two hard-coded tricks. There is no rule for resisting, so no enemy pushes the party off its best move.
- The Healer's only element is light, and light only matters against undead (Zombie, Ghoul, Skeleton Archer).
- The Aberrant Brute and the Trork Chieftain have no trick. No enemy uses an element on the party except the witch's Hex.
- Solo with three allies: the allies act by their own rule. Nothing makes an ally finish what the hero started.

## 2. Hytale's world: what fits

- **Hytale's zones each carry a climate:** Emerald Grove (forest, swamp, Temple of Gaia; Kweebecs, Trorks), Howling
  Sands (desert; Feran, Scarak), Borea (snow and ice caves; Outlanders, Yeti, Wolf, Void Eye), Devastated Lands
  (corrupted, fire golems, dinosaurs) (nodecraft zone overview, a host's wiki, not Hypixel's). Fire, Frost, Stone and
  Storm each have a home zone.
- **The Void is Hytale's enemy force.** Hypixel's own Chapter I post (saved,
  `research-2026-12-15/hytale/fetched/news/2026_10_chapter-i-out-of-the-breach.txt`): "an unstable fragment of Orbis
  that the goblins have claimed with the Void pressing in around the edges". Update 7's notes list Void Anomalies,
  Void Crawlers, Void Tentacles and Void Eyes. Essence of Void drops from void creatures and feeds the Arcanist's
  Workbench (nerdschalk guide). **Void is the right element for enemies and bosses, not for the party at first.**
- **Magic in Hytale's story belongs to the Outlander priests**, with rites tied to water and "a measure of mastery
  over death" (hytale.com, "Outlanders revealed", 2019, marked outdated by Hypixel). Light against the undead and
  frost from the north both fit.
- A host's wiki lists eight "elements" (fire, water, ice, earth, wind, lightning, void, gaia) and hedges on them
  (g-portal). Not Hypixel's word: treat as a fan list. What is solid is the essence items.

Read: our five party elements are Hytale's own essences (Fire, Ice, Lightning, Life, plus the earth ore), and the Void
is the world's corruption that the party fights.

## 3. What the best games do (each opened tonight unless marked)

| Game | Elements | How the player learns pairs | What stops one pick being always right | Take for us |
|---|---|---|---|---|
| Honkai Star Rail | 7, Physical among them | weakness icons over the head; fixed | each enemy has its own weaknesses; a break needs that element; each element's break does a different thing (Burn DoT, Freeze no action, Imprisonment delay) (icy-veins) | Physical counts as an element. Each element's "big moment" does a different job |
| Genshin Impact | 7 | aura then trigger; same pair gives 2x or 1.5x by order (Vaporize, Melt) (KQM library) | reactions need two elements, so a team needs variety | Order can matter, but keep one result per pair |
| Octopath Traveler | 6 weapons + 6 elements | "?" over unknown weaknesses; shield count shown; Break = stunned a turn, takes double, then acts first (gamerguides) | many weaknesses per foe, some only on one traveller | Shown shield count. A revealed weakness as lasting knowledge |
| Sea of Stars | Sword, Blunt, Sun, Moon, Venom, Arcane | an enemy's cast shows locks, each a damage-type icon, with a timer; each broken lock weakens it, all broken cancels it (fandom) | the locks change cast by cast | **Locks on the shown move**: fits our "intent a turn ahead" exactly |
| Persona / SMT | about 10 | Down on a weakness or crit gives One More; Guard stops it (megamitensei wiki) | resist, null, drain cost turns | An extra action is too strong for us; a smaller reward on a weakness |
| Pokemon | 18, 324 cells, about 40% not neutral (pokemondb) | the chart | Dragon was too strong to fix by tuning, so a new type was added (Siliconera, Masuda) | A big chart is for a thousand creatures. Fix a "best pair" with a counter, not by growing the chart |
| Divinity OS2 | fire, water, poison, oil, blood, electric, plus bless and curse | surfaces on the ground; water + air = electrified, fire + poison explodes, ice freezes water (gamepressure) | every combo also hurts friends; enemies make surfaces too | Combos are a shared board, enemies can clear them |
| Epic Battle Fantasy | many | Wet: thunder and ice +50%, fire -50%, freeze chance doubled, a stack spent per boosted hit (EBF wiki) | a status helps two elements and hurts one | A primer is spent when cashed |
| Darkest Dungeon 2 | burn, bleed, blight as DoT; tokens | token icons; Combo token "triggers additional skill effects when targeted" (gameskinny) | tokens are consumed | Tokens as small icons with a count. Consumed when used |
| Magicka | about 10 | opposites cancel (fire and cold), water + cold = ice, water + fire = steam (strategywiki) | cancelling pairs | Opposed elements can wipe each other: a cost, not only a bonus |
| Triangle Strategy | fire, ice, thunder on tiles | fire melts ice into a puddle; thunder spreads through puddles (touchtapplay) | terrain changes each fight | "Spread" is a clean, visible reaction |
| Monster Hunter | 5 blights | each blight hampers a different resource: health, stamina, stun, element (Capcom manual MH4U) | one blight per resource | **One status per lever**: our six levers |
| Slay the Spire, Defect | 4 orbs | passive each turn, evoke when pushed out (wiki.gg) | slots force a mix | a primer as a stored charge a second move "evokes" |
| Chained Echoes | n/a | a marked skill type each turn lowers heat and gets a green-zone bonus: +25% damage, -15% taken, half cost (gameranx) | the mark changes | a reward that is **mana**, not hit chance |
| Expedition 33 | several | Burn, Mark, Break (maxroll page did not give the detail: partly not verified) | resist and absorb | |
| FFX, Noita, Wildfrost, Tactics Ogre | | not opened tonight: not verified | | |
| Tabletop | damage types, resistance halves, vulnerability doubles | conditions as named states | | ideas only: half and double are readable numbers |

## 4. Findings

1. **Our data already holds the reactions.** Smite on Burn, Maul on Chill and Black Hole on Burn are three of the
   six reactions proposed in the spec. Turning `payoff` into named reactions between two seats is a small change
   with a large visible gain.
2. **Six levers, six statuses.** Each status should own one lever on the die (MH's one blight per resource). The two
   free levers (a crit face, the party's sidestep and flip) give exactly one new party status (Glare, light) and one
   enemy status (Hollow, void).
3. **Five party elements plus Blade and Void (7 tags) is the right size**, the same count as Star Rail with Physical
   inside it. Four classes and three allies; every party must cover each enemy's weakness. Pokemon shows that a
   bigger chart does not fix a dominant type.
4. **Sea of Stars' locks are the best fit for Angel's "intent a turn ahead"**: the shown move carries element seals
   that two players break together. It is the strongest planning tool found, and it needs no new screen.
5. **A weakness must not raise the hit chance.** What it can give, in our terms: the status lands sure (as Lava
   Wave's does), half the mana back (Chained Echoes pays in cost; Angel hates a starved mage), and a seal broken.
6. **Void belongs to the enemies.** It is Hypixel's own antagonist and the one lever left (the sidestep and flip)
   makes it feel different from everything else.
7. **The Healer and the solo player are the gaps.** Light only works on undead, and allies do not answer the hero.
   Glare fixes the first; an ally that prefers to complete a primed pair fixes the second.

## 5. Notes
- Not run: no simulation tonight (brief). Every new number in the spec is a first number to be measured.
- No page asked an AI agent to do anything.
- Fetches after the coordinator's note were not needed; all pages above were read before it.
