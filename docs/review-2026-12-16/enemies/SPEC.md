# Enemies, elites and bosses: what to build, in order (lane `enemies`)

Every rule keeps the honest d20 and uses the model's parts (two dice, small dice, riders off the bare die, Guard,
Taunt, Stagger, ranks, `unit.intents`). Numbers are first guesses. Names are ours; creatures keep Hytale's.

## 0. Three engine pieces everything below uses (M)

**A. The Omen (a told wind-up).** *Why:* nothing lands later than its turn; Guard is 5% of turns (REPORT §1);
"slow startup" and break bars (§3.3). *Rule:* an Omen is a move shown with a wind-up of `wind` turns. While it winds
up the creature's plate shows the Omen, its target (one unit, a rank, or all) and **Brace pips**. Every hit (die
meets Armour or Ward; a crit counts two) on the creature during the wind-up takes a pip. All pips gone, or a Stagger
landing on it: the Omen **breaks**, does nothing, and the creature is Buffeted for its next turn. Otherwise it lands
on its turn with one roll read by each target (the one-roll rule). An Omen is a spell: it never misses outright.
*Keys:* `OMEN=1`; skill fields `"omen": true, "wind": 1, "brace": 3`; `BRACE_COOP` (pips = `brace` + 0 for now; the
four seats are always full). *Measure:* share of Omens broken / Guarded / eaten whole; damage an Omen does; Guard's
share of turns (target 10 to 15%). *Screen:* the Omen's name on the ribbon a round early, a wide glyph over the
creature, pips under its plate, the struck rank's plates edged. *Risk:* the simulated player must answer (Guard when an Omen will take a third of
my health; hit a winding boss when the pips are within reach), or bosses read as too hard.

**B. The countdown (Fuse).** *Why:* Wildfrost's counter (§3.4); Hytale's bombs and summons. *Rule:* a move with
`"fuse": n` is shown with n; it drops by one at the end of each round and lands at 0, even if its maker has fallen
unless the move says otherwise. Chill (a d4 off rolls) also holds a fuse for a round when it lands on the maker.
*Keys:* `FUSE=1`, `"fuse": 2`. *Measure:* fuses that land, are held, are cut. *Screen:* a number on the glyph.

**C. Summons.** *Rule:* `"kind": "summon", "unit": "<creature>", "n": 1, "rank": "front|back"`; a summoned unit
takes the next free seat (cap: 5 a side, seats from `Stage`), at the caller's stage, with `SUMMON_HP` (0.5) of a
normal's health, and no food. *Measure:* units added a fight; fight length. *Risk:* seats and the HUD already
struggle with Splitting (tech notes line 174); cap it.

**D. The second slot.** *Why:* the boss "acts between turns" (draft) and §3.5. *Rule:* in a boss's phase 2 it has
two places in the order: its roll, and its roll − `SLOT2` (10), both on the turn rail. It keeps one shown move per
slot (two intents), so nothing is a surprise. Replaces `acts()`'s two actions at one place. *Keys:* `SLOT2=10`,
`PHASES=[0.5]` per boss. *Measure:* damage taken between a hero's turn and the next; boss win rate against today's.

## 1. The Brute and the Chieftain get tricks; the six tricks judged (S)

**Aberrant Brute, mini-boss of act 1: "Bloat".** Each blade hit on it (read against Armour) adds a pip, a crit two;
spells add none. At `BLOAT` (3) pips its next shown move becomes **Burst** (an Omen with `wind 1, brace 0`: all of
the party, mult 0.8, Buffet on the bare die meeting Ward) and the pips clear. *Question:* mix spells with blades, and
keep a Guard for the turn Burst shows. Clip: none known for Zombie_Aberrant_Big's attacks; try Zombie_Default's
SwingDouble on it, Death set's Spawn for the Burst (check in his game).

**Trork Chieftain, boss of act 1: "Bloodrage"** plus the boss template (§2). Under half health he swings wild: two
dice, the higher, on his attacks and on attacks on him; Guard cancels his edge (the Trork rule). *Why:* wild for the
whole fight cleared 42% (d20-draft line 555); the draft itself proposed "wild only while enraged". *Key:*
`CHIEF_WILD=2` (2 = under `enrage` only). *Question:* phase 2 is a race; save Guard and Signatures for it.

**The six that exist.**

| Trick | Fires (met.txt) | Verdict | Change |
|---|---|---|---|
| Wild (Trork Warrior) | every roll | Good, two-way, clear | Keep |
| Pack (Wolf) | while paired | Good: kill order, empty the rank | Keep |
| Stands (Zombie) | 0.05 a fight | Invisible | `STAND=16`, and the plate says "stands unless fire, light or a crit"; measure 0.3 to 0.6 a fight |
| Brittle (Skeleton Archer) | Tank only | Narrow but clear | Keep; blunt arrives with weapon properties |
| Numbs (Ghoul) | 0.06 a fight | Invisible | Rend numbs on any hit (drop the Ward read), Rend weight 2 of 4; Rend shown with its rider glyph |
| Chant (Witch) | off | Always-on aura cost 14 and 7 points | Make it a told move: **Chant** (weight 1, `when: late`) gives her side +d4 for one round; shown a turn ahead; a Stagger or a kill before it lands cancels it. `AURA=2` |

## 2. The boss template, and six bosses (L, in parts)

**Template.** (1) Phases by health, `PHASES` (act 1: [0.5]; act 2: [0.5]; act 3: [0.6, 0.25]); each phase changes its
moves and its helpers' rule, and the change is shown (Trork clips Enraged, Roar). (2) One Omen per phase, the fight's
big question, answered by Guard, Taunt (a single-target Omen), a Stagger or pips (break), a kill of a helper, or Chill
(holds a fuse). (3) Two helpers, each linked to the boss by a told rule; "kill the helpers first" is right for one
boss and wrong for another. (4) The second slot from phase 2. (5) Health stays `BOSS.hp`; damage is retuned after
Omens are in.

Fields as in `creatures.json` (`w` = Might, Magic, Agility, Vitality, Spirit, Luck). New fields: `phases`,
`helpers`, `links`, `omen`.

**Act 1 boss, Trork Chieftain** (role `Trork_Chieftain`, Trork clips known)
`{"name":"Trork Chieftain","w":[8,0,3,7,1,1],"resolve":4,"armour":15,"ward":15,"rank":"front","speed":5,"ai":[{"move":"Crush","weight":2},{"move":"Sweep","weight":1},{"move":"Earthsplitter","weight":1,"when":"omen"}],"trick":"bloodrage","role":"boss","phases":[0.5],"helpers":["Trork Warrior","Trork Doctor Witch"],"links":{"Trork Doctor Witch":"warcry"}}`
Move: `{"name":"Earthsplitter","cost":0,"mult":1.3,"target":"all","area":"front","omen":true,"wind":1,"brace":3,"kw":"stagger","chance":0.4,"turns":2}`.
Link **Warcry:** at the phase change, if the witch stands she Chants at once (a free shown move). Phase 2: Bloodrage,
second slot, Earthsplitter every third turn. *Answer:* kill the witch before half, or bring him to half when her
fuse is far; Guard the front for Earthsplitter or break it with three hits.

**Act 2 boss, Scarak Broodmother** (role `Scarak_Broodmother`; clips unread)
`{"name":"Scarak Broodmother","w":[5,6,3,9,3,1],"resolve":5,"armour":15,"ward":14,"rank":"back","speed":4,"ai":[{"move":"Acid Spit","weight":2},{"move":"Lay","weight":1},{"move":"Acid Deluge","weight":1,"when":"omen"}],"trick":"brood","role":"boss","phases":[0.5],"helpers":["Scarak Defender","Scarak Fighter"]}`
Moves: `Acid Spit` (mult 1.2, reach arrow, aim weak, kw buffet 0.5); `Lay` (summon `Scarak Clutch` in the front rank:
a unit of 0.25 normal health, Armour 8, Ward 8, no action, `fuse 2`: at 0 it becomes two Scarak Louse); `Acid
Deluge` (mult 0.9, all, omen, wind 1, brace 3, buffet 1.0). *Brood:* she stands in the back, so melee cannot reach
her while her front stands, and Clutches fill her front. Phase 2: Lay every other turn, second slot. *Answer:* kill
order under pressure (crack Clutches or push past the Defender), spells and arrows on her, a Guard for the Deluge.


**Act 3 boss, Void Guardian** (role `Golem_Guardian_Void`; clips unread; alternative `Necromancer_Void`)
`{"name":"Void Guardian","w":[8,4,1,10,4,1],"resolve":6,"armour":16,"ward":16,"rank":"front","speed":3,"ai":[{"move":"Heavy Swing","weight":2},{"move":"Sweep","weight":1},{"move":"Collapse","weight":1,"when":"omen"}],"trick":"tethered","role":"boss","phases":[0.6,0.25],"helpers":["Void Eye","Void Eye"],"links":{"Void Eye":"tether"}}`
Move: `Collapse` (mult 1.6, all, omen, `fuse 3` in place of wind, brace 0: cannot be broken by hits). *Tethered:* each
Void Eye killed adds one to Collapse's fuse; while two Eyes stand, a Stagger cannot land on him. Phase 2 (60%): the
Eyes reopen (a summon of two, shown with `fuse 1`), second slot. Phase 3 (25%): **Last Collapse**, fuse 2, which only
a Stagger breaks. *Answer:* the Swine Prince inversion: killing Eyes buys turns but feeds phase 2's reopening; hold
damage on him past 60% while an Eye still stands, then spend Guards on the last Collapse.

**Act 1 mini, Aberrant Brute** (role `Zombie_Aberrant_Big`): today's line plus `"trick":"bloat"` and the Burst move
(§1).

**Act 2 mini, Burnt Praetorian** (role `Skeleton_Burnt_Praetorian`; clips unread; Skeleton_Elite_Sword's
DownstrikeCharging/Charged would suit a wind-up)
`{"name":"Burnt Praetorian","w":[8,0,4,8,2,1],"resolve":5,"armour":16,"ward":13,"rank":"front","speed":5,"ai":[{"move":"Heavy Swing","weight":2},{"move":"Lunge","weight":1},{"move":"Muster","weight":1,"when":"third"}],"undead":true,"trick":"muster","role":"mini"}`
Moves: `Lunge` (mult 1.3, leap: reaches the back rank, like Pounce); `Muster` (summon one `Burnt Soldier`, front,
fuse 1). Undead: Daybreak holds him. *Answer:* kill order (Soldiers or him), protect the back rank from Lunge.

**Act 3 mini, Yeti** (role `Yeti`; two tricks, the draft's act-3 ladder)
`{"name":"Yeti","w":[9,0,3,10,2,1],"resolve":5,"armour":14,"ward":13,"rank":"front","speed":4,"ai":[{"move":"Slam","weight":2},{"move":"Hurl","weight":1},{"move":"Avalanche","weight":1,"when":"omen"}],"trick":["fur","thaw"],"role":"mini"}`
Moves: `Slam` (mult 0.9, front rank); `Hurl` (mult 1.4, reach arrow, aim back, chill 0.6); `Avalanche` (mult 1.2,
back rank, omen, wind 1, brace 2). *Fur:* a blade hit that is not a crit does 0.75. *Thaw:* a fire hit takes two
Brace pips. *Answer:* the Mage's fire breaks its Omen; Guard the back.

**Measure for every boss:** win rate at its act for coop and solo (target: act 1 boss 80 to 85%, act 2 85 to 90%,
act 3 85 to 90%; minis 90 to 95%); rounds (6 to 9); share of losses that are boss fights (today's draft wants risk
spread); per Omen: broken / Guarded / eaten; helpers killed before the boss and in which order (the puzzle should
show as different orders winning on different bosses).

## 3. Seventeen normal enemies by act and faction (M each pass)

Shared field rule: like the eight today, `w` sums near 20; normal Armour 11 to 16, Ward 10 to 16. The question each
asks is in the last column. Every model and clip must be read from Assets.zip before use ("unread" below).

| Act | Creature (role) | Line | Trick: rule | Question |
|---|---|---|---|---|
| 1 | Trork Hunter (`Trork_Hunter`; Trork clips known) | `w[6,0,6,4,1,3] res2 a12 w12 back spd7 ai Throw(Shot) 3, Mark 1` | **Mark:** a told move; the next attack of its side on the marked hero rolls two dice, the higher | Guard the marked hero, or kill the Hunter first |
| 1 | Trork Guard (`Trork_Guard`) | `w[6,0,3,8,2,1] res4 a15 w12 front spd4 ai Bite 2, Brace 1` | **Spearwall:** the first melee attack each round on any unit of its rank keeps the lower die | Use spells and arrows there, or kill it first |
| 1 | Trork Shaman (`Trork_Shaman`, `Healing_Totem`), from stage 6 | `w[0,7,3,4,5,1] res3 a11 w15 back spd5 ai Hex 2, Raise Totem 1 once` | **Totem:** summons a Totem (back, 0.3 health, Armour 8) that mends the most hurt of its side by 0.8 Magic each round | Kill the small thing first |
| 1 | Fen Stalker (`Fen_Stalker`) | `w[7,0,7,4,1,1] res2 a13 w11 front spd9 ai Bite 2, Pounce 1` | **Lurker:** in round 1 it acts first and its first move is a Pounce on the back rank | Protect the back rank from the start |
| 2 | Scarak Fighter (`Scarak_Fighter`) | `w[7,0,5,5,1,2] res3 a14 w11 front spd7 ai Bite 3` | **Grip:** a Bite whose bare die meets the target's Ward grips: that hero's next attack must be at the Fighter | Kill order; a gripped Mage loses her aim |
| 2 | Scarak Defender (`Scarak_Defender`) | `w[5,0,2,10,2,1] res5 a17 w12 front spd3 ai Bite 1, Shell 2` | **Shell:** a told move; until its next turn attacks on others of its rank keep the lower die | Strike the turn it does not shell; spells (low Ward) |
| 2 | Scarak Seeker (`Scarak_Seeker`) | `w[5,3,6,3,1,2] res2 a12 w12 back spd8 ai Spit 3` | **Corrode:** Spit (reach arrow, aim back) Buffets on a hit: rolls on that hero add a d4 | Protect the back rank; kill fliers with arrows/spells |
| 2 | Scarak Louse (`Scarak_Louse`) | `w[4,0,5,2,0,1] res1 a10 w10 front spd8 ai Bite 1; hp 0.35` | **Swarm:** a pick of the Louse brings three | Rank moves (Sweep, Cleave, Explosion), not single blows |
| 2 | Goblin Lobber (`Goblin_Lobber`, `Bomb_Fire_Goblin`) | `w[5,2,5,4,1,3] res2 a11 w12 back spd6 ai Bomb 2, Shot 1` | **Fuse:** Bomb (mult 1.2, a whole rank, burn) has `fuse 2`; if the Lobber is Staggered or falls before it lands, it lands on its own front rank | Kill or Stagger it in time; Guard that rank |
| 2 | Sand Assassin (`Skeleton_Sand_Assassin`) | `w[7,0,8,3,1,3] res2 a13 w12 front spd9 ai Bite 2, Pounce 1; undead` | **Vanish:** after it acts, no single-target move can pick it until its next turn; rank moves can | Area moves; act before it does |
| 2 | Burnt Soldier (`Skeleton_Burnt_Soldier`) | `w[6,0,3,7,1,1] res3 a15 w12 front spd5 ai Bite 2, Heavy Swing 1; undead` | **Brittle**, as the archer's | The Praetorian's helper; blunt and Daybreak |
| 3 | Outlander Berserker (`Outlander_Berserker`) | `w[8,0,4,6,1,2] res3 a13 w12 front spd6 ai Bite 2, Heavy Swing 1` | **Frenzy:** each blow that lands on it adds a pip (3 at most); its next attack adds a d4 a pip, then clears | Kill it in one round, or leave it alone |
| 3 | Outlander Cultist (`Outlander_Cultist`) | `w[3,5,4,4,3,1] res2 a11 w14 back spd6 ai Shot 2, Offering 1 when hurt` | **Offering:** a told move; it falls and gives its strongest ally a shield of 1.5 times the health it had | Kill it now, or bring it low so the gift is small |
| 3 | Outlander Priest (`Outlander_Priest`, `Wolf_Outlander_Priest`) | `w[2,7,3,4,5,1] res3 a11 w15 back spd5 ai Hex 2, Call 1 once` | **Call:** summons a Wolf with `fuse 1`; the Wolf has its pack | Kill order before the fuse |
| 3 | Void Spawn (`Spawn_Void`) | `w[7,0,3,7,2,1] res4 a15 w13 front spd5 ai Heavy Swing 1, Hollow Guard 1 (alternates)` | **Rhythm:** every other turn it Guards (half, lower die), always shown | Time the burst for its open turn |
| 3 | Void Spectre (`Spectre_Void`) | `w[7,0,7,4,1,1] res2 a16 w10 front spd8 ai Bite 3` | **Unbodied:** a blade hit that is not a crit grazes | Spells, or wait for crits |
| 3 | Void Eye (`Eye_Void`) | `w[0,6,4,3,3,1] res2 a12 w14 back spd7 ai Gaze 2, Open 1` | **Open:** summons a Void Crawler (`Crawler_Void`, 0.5 health) with `fuse 2`; Gaze is Hex with Chill | Kill the source, not the spawn |

Acts' pools: act 1 = today's six + Hunter, Guard, Shaman, Fen Stalker; act 2 = Zombie and Skeleton Archer kept as
the sand dead + six Scarak/Goblin/Sand; act 3 = Wolf, Ghoul + the six Outlander/Void. A room draws one or two of its
act's "question" creatures at most, with fodder around them, so a room asks one question well (`encounter()` gains
`ACT_POOL` and a cap of one Shell, Fuse or summoner a room).

*Measure:* each creature's clear-rate cost added alone, its trick's fires a fight (0.5 or more), the party's answer.

## 4. Elite affixes (S)

| Today | Verdict |
|---|---|
| Armoured (1.75 health) | A bag of health. Replace with **Plated**: its first 3 hits graze; a Stagger or a blunt blow strips all plates |
| Swift (+10 order) | Clear but silent. Keep, and its first blow each fight reaches the back rank |
| Regenerating | Good: keep it hurt each round. Keep |
| Vengeful | Good: who lands the last blow. Keep; show it on the plate |
| Splitting | Good: rank moves. Keep, from act 2 (seats) |

New: **Warded** (+4 Ward, spells graze unless a crit: asks for blades), **Commanding** (its side adds a d4 while it
stands: the chant on an elite, from act 3), **Watchful** (the first attack on it each round is answered with a
Strike: a told reaction). The Dungeon's d6 by act (face 6 stays the ambush):

| Act | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 1 | Plated | Swift | Regenerating | Vengeful | Warded |
| 2 | Plated | Watchful | Regenerating | Vengeful | Splitting |
| 3 | Plated | Commanding | Regenerating | Vengeful | Splitting |

An act-3 mini-boss rolls one affix of its own. *Keys:* `AFFIX_TABLE` by act; `PLATES=3`. *Measure:* each affix's
win-rate cost on an elite door (aim: all within 3 points of each other) and how often the elite door is taken.

## 5. What an intent can say, and how four read it (M, the HUD)

**The vocabulary** (one glyph each, read off the move's data):
1. *Blow* at one unit (its face shown), and the number it needs ("needs 13", the Ward or Armour it reads).
2. *Rank* (front or back) or *All*.
3. *Rider*: Burn, Chill, Stagger, Buffet, numb, grip, mark.
4. *Omen*: the move, pips, its wind-up or fuse number.
5. *Fuse / Summon*: a number, and the creature it calls.
6. *Mend*, *Chant/Rally*, *Shell/Guard*, *Offering* (support moves; the target's face if one).
7. Plate badges for passive rules: Bloodrage, Vanish, Plated pips, Frenzy pips, Bloat pips, Vengeful.

**Reading three or four at once** (Into the Breach: "who was doing what"):
- Over each enemy a single glyph and, for a blow, the target's face (the small portrait `Icons/ModelsGenerated` or the
  class mark): no lines across the field.
- On each **party plate** a threat strip: the sum the model's `incoming()` already computes, in pips of one fifth of
  that hero's health, and the faces of who aims at it. A player reads their own plate first; that is where four
  people look.
- The **ribbon** shows the fight's one Omen with its pips or fuse, above everything; rule: one Omen live a fight.
- The **turn rail** shows every slot in order, the boss's second slot included, each with its glyph.
- Hover or the number key on an enemy opens its move card (the card exists). Nothing needs a full-screen menu.
*Risk:* the HUD markup is generated and unseen `.ui` constructs are staged, not installed (CLAUDE.md).

## 6. The nemesis: replace it with Bounties (S, last)

The draft's nemesis has the shape of US 10,926,179's claims 1 and 2 (REPORT §4). **Do not build it.**

**Bounties, clear of it:** a fixed list of named champions written by us in `creatures.json` (`"role":"bounty"`), each
an existing creature with an authored name, one extra trick and one affix, all fixed in data. At the run's gate a
player may take one Bounty as a burden (like a tier); it then waits at a set stage of its act and drops a trophy.
How it stays clear: no event in play (death, a loss, a kill, a zone) changes any enemy's numbers or picks which
champion comes; nothing is stored about the enemy between runs; there is no hierarchy or rank among enemies; what is
kept across runs is the **player's** record (which Bounties he has beaten). Not legal advice. *Measure:* clear rate with a
Bounty taken (aim: about 10 points under).

## 7. Order of work

| # | Item | Size | Why first | Simulator measures |
|---|---|---|---|---|
| 1 | Omen and Brace, fuse, summons in the model (§0 A to C), and the simulated player's answers | M | Every boss and half the normals use them | Guard share, Omens broken/Guarded/eaten, fight rounds |
| 2 | Brute's Bloat, Chieftain's Bloodrage and Earthsplitter, the second slot (§0 D, §1) | S | Fixes the act 1 pair now with the game's known clips | act 1 mini and boss win rates; Guard share |
| 3 | Zombie, Ghoul and Chant fixes (§1) | S | Cheap; tricks visible | fires a fight, clear-rate cost each |
| 4 | Elite table (§4) | S | Data and one function | cost of each affix |
| 5 | Intent glyphs, threat strip, Omen on the ribbon (§5) | M | Without it the new rules cannot be read | n/a; seen in his game |
| 6 | Act 2: models and clips read; Scarak/Goblin/Sand creatures; Praetorian; Broodmother | L | A new faction and boss | each creature's cost; boss targets §2 |
| 7 | Act 3: Outlanders, Void, Yeti, Void Guardian | L | The same | the same, and phase-3 damage |
| 8 | Bounties | S | Last; needs trophies | clear rate with one taken |

**Risks.** (1) Omens and helpers add damage: lower `BOSS.dmg` and `COOP_DMG` one change at a time with `tune`.
(2) A boss that wins because the bot never Guards an Omen is a bot bug: write the answer rules before reading any win
rate. (3) Summons and Splitting can overfill a side: the cap must match `Stage`'s seats. (4) None of the new
creatures' models or clips has been read from Assets.zip; some may lack attack clips, as the Ghoul does. (5) Each
act's roster is about a day of work by the `change-rule` skill's order.

Assumed without Angel: factions by Hytale's zones; Kweebecs and Ferans not enemies; the Void Guardian over the
Necromancer (both unread); the nemesis replaced.
