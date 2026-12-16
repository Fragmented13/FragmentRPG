# Lane `run`: what to build around the fights, in order

Each item: size (S a day, M a few days, L a week or more), why, the rule as the design doc would read, keys and first numbers, what to measure, the screen, the risks. Keys in `rules_d20.py` today: `DOOR_W`, `TRAP_DC`, `FOOD_*`, `BREATHER`, `ACT_DMG`, `POTION_BUY`; all others are new, every number a guess for the simulator to move. A check is d20 + `BONUS` (5) against a DC: DC 12, 15, 18 pass 70%, 55%, 40% plain and 91%, 79.75%, 64% with two dice. Claude's call, Dec 16; nothing decided.

---

## 1. Doors that promise, and a run that rises (S)

**Why.** 30% of door pairs are two plain doors; the act 1 boss is the hardest stage (79.2% won), act 3's 96.5% (`met 200 coop`).

**Rule.** Every door shows what stands behind it and what it pays; no blank door. Fight (pays gold, food or a potion), Elite (food, and a pick or trinket), The road (an event, item 2), Trader (outside camp), Shrine (a third of health, no fight), Trap (a check, then gold). Stages 3 and 7 of an act show three doors. One kind never fills a pair. A kind not yet seen gains weight until it shows (Slay the Spire's unknown rooms). Each act's enemies hit a step harder than the last, so the last boss is the peak.

**Keys.** `DOOR_W = fight 40, elite 15, road 20, trader 7, shrine 9, trap 9`; `DOOR_THREE = (3, 7)`; `DOOR_PITY = 5`; `ACT_DMG = 0.06`; `ACT_DIE = 1` (the Dungeon starts acts 2 and 3 holding a die); `PAY_GOLD = 12` per hero a fight.

**Measure.** Boss won per act (aim 85/85/80 co-op); full clear held at 67%; how often the pick is not the first door offered (under 25% means an empty choice).

**Screen.** The door's cell gets two pictures (kind, pay) and a one-line card: the Road's existing `Choice`.

**Risks.** Snowballing on rewards; `ACT_DMG` and `COOP_DMG` retuned together with the fewest values changed.

## 2. Events on the road, as checks on the d20 (M)

**Why.** Decided by Angel; the draft: "a check on a visible d20 ... a failure always costs something"; none built; a die in view is our identity.

**Rule.** A speaker, one line of what is seen, two or three answers, one of them with no roll. A check names its DC and who fits. One member rolls; a member who fits (class, style or ally, never a stat) rolls two dice, the higher. Another may help: +d4, and shares a failure's cost. Flips work. The die is read as a blow: crit (crit face or natural 20), hit (DC or more), graze (short by `GRAZE` 4 or less: success with a cost), miss (the cost). No repeat within a run; across runs an event's weight falls to a quarter once seen and doubles back after a run without it (Wildermyth's rule).

**Keys.** `EVENTS = 1`, `EV_RECENT = 0.25`, `HELP_DIE = 4`; an event is data: `dc`, `fits`, four outcome lists from a short vocabulary (gold, food, potion, heal/hurt share, flips, mana share, Dungeon die ±, ambush, elite next, reveal doors, two dice on first roll, Chill at start).

**Fifteen events** ("fits" = two dice; "each" = every member; "next" = the next fight):

| # | Event | Answers | DC, fits | Crit | Hit | Graze | Miss |
|---|---|---|---|---|---|---|---|
| 1 | The Sunken Cart | heave / leave | 12, Tank, Warrior, Bear | 30 gold each + potion | 30 gold each | 30 each, roller −10% health | roller −15% health |
| 2 | The Rope Toll | pay 15 each / bluff | 15, Seer, Crusader | pass, +10 gold each | pass | pass, Dungeon +1 die | pay 25 each or ambush next |
| 3 | The Weeping Shrine | kneel / pass | 12, Healer, Dawn Priest | +30% health and a flip each | +20% each | +20%, roller's mana halved | roller's mana halved |
| 4 | The Trork Dicers | stake 20 / walk on | open roll: your d20 against theirs, flips allowed | win 60 | win 40 | draw | lose stake |
| 5 | The Caged Owl | free it / leave | 13, Owl, Seer, Mage | doors revealed to act's end | next 2 doors revealed | next 1, roller −10% | ambush next |
| 6 | The Cold Forge | whet blades / rest (+10% each) | 12, Warrior, Juggernaut | each hero's first blow next: two dice, crit face −1 | first blow two dice | one hero only | roller starts next Staggered |
| 7 | The Bone Heap | search / burn (nothing) | 15, Crusader, Dawn Priest | 2 food | 1 food | food, a Zombie joins next | a Zombie and a Ghoul join next |
| 8 | The Hermit's Lesson | listen / go | 15, any Mage | next level offers 4 | one reroll of next offer | reroll, −15% mana each at start next | −25% mana each at start next |
| 9 | The Fallen Tunnel | dig / go round (no breather next) | 15, Tank, Bear | through, 1 food | through | through, −10% each | go round, Dungeon +1 die |
| 10 | The Wolf Den | slip past / fight now | 13, Wolf, Seer | past, 1 food | past | past, a Wolf joins next | next is an elite pack |
| 11 | The Rock Spring | drink (+30% each) / bottle it | 13, Healer, Owl | 2 potions | 1 potion | potion, roller −10% | spoiled |
| 12 | The Trork Runaway | bargain / drive off | 15, Seer, Crusader | next trader half price, 1 food | half price | quarter off, Dungeon +1 die | ambush next |
| 13 | The Witch's Pot | taste / tip over | 15, Healer, Ice Mage | a flip each for the act | a flip each until camp | roller +1 flip | all start next Chilled |
| 14 | The Hooded Keeper | give 1 food: Dungeon −1 die / dice with him | 18, Seer, Luck 6+ | Dungeon −3 dice | −2 | −1, lose 1 food | +1 die |
| 15 | The Fallen Climber | search the pack / bury him (a flip each) | 12, anyone | 40 gold each + trinket | 25 each | 25 each, a Ghoul joins next | Ghoul ambush next |

**Measure.** Gold, food, health in and out per event; each answer's share (over 85% = fake choice); an event replacing a fight saves about 2.5 min (normal fights 2.4 to 2.8 min in `met`).

**Screen.** The camp mock's road scene: the speaker over the party, answers as cells with DC and who fits, the roll on the fight's die, the outcome as a line in the ribbon.

**Risks.** Writing (two lines a scene: he reads on a phone); uneven fits (every class fits at least four).

## 3. Gold, the trader, and food that costs (M)

**Why.** Gold is decided, not modelled; potions are free (`POTION_BUY = 3` a camp); 11.8 food for 11.7 camps makes camping free.

**Rule.** Gold per hero; nobody else's purse is touched. The trader sells a potion (party stock) 25, food 40 (one a visit), a trinket of three shown 60 to 90, a reroll of the next level offer 30. Food from elites, bosses, doors, events, Forage and the trader; no longer from mini-bosses.

**Keys.** `GOLD = 1`; pay: fight 12, elite 25, mini 30, boss 50; `P_POTION = 25`, `P_FOOD = 40`, `P_REROLL = 30`; `POTION_BUY = 0`; `FOOD_START = 1`; `FOOD_BIG` 0 for minis, 1 for bosses.

**Measure.** Camps a run about 8 (now 11.7); health into normal fights about 80% (now 92%); then retune to 67%.

**Screen.** A counter in camp, prices on the wares, F to buy (main.md); gold on each plate.

**Risks.** Starving the party: measure before retuning enemies.

## 4. Camp actions, one a member (M)

**Why.** In the draft, not built; makes a camp a set of choices, not a full heal.

**Rule.** A camp costs a food and heals as today; then each member, allies too, takes one action:

| Action | Effect | Key |
|---|---|---|
| Cook | +10% health over max at the next stage's start, lost when hurt | `COOK = 0.10` |
| Keep watch | the Dungeon gains no die from this camp | drafted |
| Track | every door's contents shown until next camp | `TRACK = 1` |
| Sharpen | two dice on the member's first blow next fight | drafted |
| Study | name a kind: the party's first roll on each has two dice | drafted |
| Forage | DC 13: hit a food, miss the Dungeon gains a die | `FORAGE_DC = 13` |
| Mend | one more use of the hero's power before next camp | `MEND = 1` |
| Drill | the member's order roll next fight takes the higher of two | `DRILL = 1` |
| Tell tales | +d4 on the party's next event check | `TALES = 4` |
| Haggle | 20% off one ware at this camp | `HAGGLE = 0.2` |

**Keys.** `CAMP_ACTS = 1`; `CAMP_PICK` per class.

**Measure.** Each action's share; under 5% or over 50% flagged.

**Screen.** Stations as props with F prompts (fire, watch post, whetstone, map table, bushes); in co-op each player walks to their own; a key list on the HUD for anyone who won't walk.

**Risks.** Camp time (`MIN_CAMP` 1.5 min); four players walking at once keep it short.

## 5. Co-op for two to four players (M)

**Why.** A 30 s timer forces Guard; a fallen player has no part; leaving takes a seat; co-op never played.

1. **Seats.** Each player commands their own hero only; allies fill empty seats, commanded by the leader or by the player beside them (a setting).
2. **Votes** for doors, rests and events: one a player; open until all have voted or chosen "with the party"; no timer, but after 60 s the leader may close it with a majority. A tie: a d20 in view for each tied choice, highest wins (Across the Obelisk settles ties at random; ours shows the die). An event's roller is chosen the same way, volunteers first.
3. **Turns.** No fight timer by default: choose while others act, the order fires on your turn ("ready" on the plate). Opt-in "brisk" 45 s; a time-out repeats the last order, else Guard. Measure Baldur's Gate 3's way as a variant (`PARTY_BLOCK = 1`): party members who come one after another in the order act as one block, in any order. It changes the order, so it is measured before it is offered.
4. **A word from the ground.** A fallen hero keeps its flips and may spend one on an ally's die once a round (`DOWN_FLIP = 1`). Over 3 points of clear rate: once a fight.
5. **Loot nobody loses.** Gold, trinkets, picks and level offers are per hero. Food and potions are the party's, spent by vote at camp and by anyone for themselves in a fight. No loot rolls between players.
6. **Joining and leaving.** Join at a camp or the Gate, into an ally's seat at the party's level, with your mastery and the seat's gold share. A player who leaves is played by the steward (the model's simulated player, `SMART`, labelled on the plate) until the next camp, then an ally takes the seat. A dropped connection returns to its seat; the road saves at every question.
7. **The party save** holds seats and who sat in them; any of its players may resume, with allies in the missing seats until they return.

**Measure.** `DOWN_FLIP` and `PARTY_BLOCK` clear rates and minutes; minutes choosing per player in a four-player run.

**Screen.** Voters' faces over the door they chose, in the world; "ready" on the plate; the fallen flip button on that player's HUD only; the steward's label.

**Risks.** No Hytale party API: start from the lane engine's `Lobby`; two players play the existing stage before item 6.

## 6. The Gatehouse: the place between runs (L)

**Why.** No place to start a run; "in the world, not in menus" is a pillar; SkyBlock's Dungeon Hub and Minecraft Dungeons' camp are forms Hytale's audience knows.

**What stands there** (a prefab placed once in his world):

| Piece | What you do |
|---|---|
| The Gate, an arch with a ring of stones | stand in the ring, F to ready; when all in the ring are ready the run begins on the stage beside it (Wynncraft raids start "after everyone ... readies up") |
| Four class banners | F takes the class; its card shows level, mastery, styles and subclasses, what opens next |
| The Keeper | burdens and the day's road (item 8), cells on his table |
| The Contract board | one contract each (item 9) |
| The Ledger, a lectern | the last ten run summaries, deeds done and not, bests |
| The Practice ring | `/rpg stage` against any enemy met; nothing saves |
| The Trophy shelf | a model of each boss beaten, at the highest rung |

**Two minutes.** Walk in, F at a banner, F on a notice, F on a burden if wanted, step into the ring, F. The only pages are the class card and the Ledger, on request.

**Instances.** Update 7 notes name `PortalType` (`TimeLimitSeconds`, `AllowedEntryCount`), `TeleportInstanceInteraction` and persistent portal worlds: not verified in our 0.8.1 jar. First form: the run on the ground beside the Gatehouse. Second: an instance per party after a test boot (javap first).

**Risks.** Prefab placement in his world; the UI atlas budget; building it before co-op is played.

## 7. What a run leaves behind (M)

**Why.** A lost run leaves nothing; mastery is decided and not built; Hades, Darkest Dungeon II and Wynncraft pay something always and more for going further.

**Rule.** Won or lost, each hero banks mastery for its class: 10 a normal stage, 30 a mini-boss, 60 a boss, 100 more for a win; +10% a burden rung; +50% on the day's first run with a class. Deeds count in a lost run. Mastery buys a starting skill, a style or subclass to start in, a starting trinket, a fourth card in level offers, and a capped attribute part (2 points at most); nothing that raises a hit chance.

**Keys.** `MASTERY = 1`, `M_STAGE = 10`, `M_MINI = 30`, `M_BOSS = 60`, `M_WIN = 100`, `M_CAP_ATTR = 2`.

**Measure.** Runs to each mastery level at a 67% clear rate; clear rate with all mastery capped at most 80% (cut the attribute part first).

**Screen.** The run summary on one page (the road as a track, mastery gained, deeds, each player's tally; every number is in the log) and the banner's card.

**Risks.** Pace (the fishing game's pages filled in an hour): measure before shipping.

## 8. Rungs after the first clear, and the day's road (M)

**Why.** Harder tiers are only "+3% damage", with what opens them undecided; chosen pieces (Hades' Heat), earned tiers (Dead Cells' cells) and stacked stakes (Balatro) are the known forms.

**Burdens.** A run's rung is the sum of its burdens' weights; rung n+1 opens when rung n is cleared with that class; the first clear at each new rung per class pays a trophy grade and a mastery bonus once.

| Burden | Rule | Weight |
|---|---|---|
| Sharp Teeth | +6% enemy damage a rank, 3 ranks | 1 a rank |
| Lean Larder | `FOOD_START = 0`, elites leave no food | 2 |
| Restless Dungeon | a die at every camp, watch or not | 2 |
| No Breather | `BREATHER = 0` | 1 |
| Keen Foes | enemies crit on 19 | 2 |
| Thin Purse | gold −33% | 1 |
| Crowned Guards | every mini-boss has an affix | 2 |
| Short Rest | a camp heals 70% | 1 |

**The day's road.** One act (about 37 min, a third of the 112-min run: an estimate), a fixed seed and one burden for the day (`/rpg run` takes a seed already); the first try counts in the Ledger, later tries are practice. **The week's road:** the whole run on a fixed seed, for a party.

**Measure.** Each burden's price alone; the rung that gives 50% to a player who never slips; drop day seeds more than 15 points from the mean clear rate.

**Risks.** A burden never felt: measure and cut.

## 9. Contracts (M)

**Why.** They make a subclass deed a goal you choose, not an accident or a chore (last night's report), and they steer votes at doors.

**Rule.** Three notices; each player takes one. A contract pays mastery and progress toward a named deed, never gold, and is kept after a loss if met before it. Examples: beat 3 elites; win act 2's boss with no camp after stage 5; finish a fight with every enemy Chilled; clear act 1 with a Bear; pass 4 event checks; lose no member in act 3; win a fight after the Warrior fell under half health.

**Keys.** `CONTRACTS = 1`; the simulated player weights doors toward its contract.

**Measure.** Met 30 to 60% when trying, under 15% when not.

**Screen.** A notice on the board; a counter tag on the HUD.

**Risks.** A contract that bends a party into a bad run: each must be doable inside a normal winning run.

---

## Build order

1. Doors and act pressure (1). 2. Events (2), a new Road step `EVENT`. 3. Gold and trader (3), then camp actions (4), one retune after both. 4. Run summary and mastery (7). 5. Co-op, played by two players (5). 6. The Gatehouse (6). 7. Burdens and the day's road (8). 8. Contracts (9).

## What `met` should add

Boss won per act; losses by stage kind; health into normal fights; camps, breathers, going on; food and gold in and out; doors by kind and how often the pick is not the first; each event answer's and camp action's share; mastery a run; minutes a run and minutes choosing per player in a four-player run (party actions ÷ 4 × `SEC_PARTY_ACTION`).

## Risks across the plan

Churn (items 1, 3, 4 all move the clear rate: retune once after all three); text and art (every event, prop and card needs a basic look; art after the game, Angel Dec 12); instances unproven (the Gatehouse's first form must not need them); the 67% target is a scripted player's (calibrate with Angel's own runs).
