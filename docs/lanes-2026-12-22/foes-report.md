# The enemies of three lands: report of the lane `enemies` (Dec 22, 2026)

Branch `lane/d-enemies`, worktree `/home/claude/wt/d-enemies`, commit 5b4e977 (`wip`: the enemies' own checks still hold the old sizes, 11 of 399 fail). `main` was last merged in at 2a6e66f and has moved on since.
**The model** (on main up to 7fd7f30), **the stage's data** for it, and since the morning of Dec 22 **how hard the enemies hit** (section 3). The Java twin of the rules is `journey`'s. Numbers were read off their tool on Dec 22.

**Not ready to be played by Angel with `FOES=2`**: the rules of section 3 are not in main's Java, nothing here was booted or seen in the game, and `TO_READ.md` waits on his PC. With `FOES=0` the numbers of section 3 can go out: they need only what main's Java has.

## 1. What is made

| Piece | Where |
|---|---|
| The model: 30 tricks, 36 creatures, 61 moves, 42 rooms, the log's lines, two sentences a creature | `rules/foes.py`, `rules/content/foes.json`; hooks behind `FOES=2` in `rules/rules_d20.py`, `growth.py`, `road_d20.py` |
| Its tools: checks, a fight's trace, every room, whole runs by land, the sentences | `rules/tools/check_foes_d20.py`, `foes_d20.py`; `same_d20.py REV` says whether a model still plays as an earlier one |
| The spec, and what a fight tells (63 events) | `docs/design/enemies.md`; `docs/design/enemies-events.md` (`foes/EVENTS.md` is a copy) |
| **28 bodies**: clips for every move with their contact, hurt, death, box, scale, lift, weight, voices | `clips.json` (from Trork Sentry on; its key `lands` explains), `clip_times.json` (249 entries marked `"from": "records"`) |
| Shapes for 39 moves, landings, marks, a picture for each of 61 moves | `actions.json`, `look.json` |
| **What each trick shows**: 30 tricks (what stands), 63 events (what happens once), 60 sounds, 12 drawings still to be made | `tricks.json`, read by `stage/Tricks`; as a table: `docs/design/enemies-stage.md` |
| Three new grounds: spores, a mound, a track | `ground.json` |
| `/rpg check 21 reel foes1`, `foes2`, `foes3`: a land's creatures doing their moves | `clips.json`, `check21` |
| In code: a creature may wear another role's body at a size of our choosing and be lifted; a heavy one gives way less to a blow; the enemies' side stands again on a changed row; a body goes under the floor and comes out; one runs off | `world/Look`, `Battle.spawnAs`, `BattleUnit`, `MoveCue` |
| What nobody has read yet, with a reader that fetches it in one run | `foes/TO_READ.md`, `foes/work/read_rest.py` |

`Tricks` takes the state and the events as plain records and gives cues. **Nothing calls it**: where the stage is to do so is section 5 of `enemies-stage.md` (seven points).

## 2. How it was checked

| Check | Result |
|---|---|
| `check_d20.py` on this commit's rules: all of the model, growth's, the texts' and the 393 of the enemies | 4,195 pass, 0 fail **on 51a67e2**. Not run on 5b4e977, where the enemies' own checks give 388 of 399: the 11 hold sizes, pips and rhythms that the tune changed |
| `FOES=0` against `main`: outputs of the runs, the fights and the journey's log | the same, byte for byte (on 8fe8d70: 10 of 11 outputs, 5,199 lines; the last was stopped) |
| Soak: every room, 8 bands, growth off and on | 16,800 fights and, after Hedera's mend, 5,376: no crash; 2 without an end in 100 rounds, both Hedera's (a Healer with three beasts) |
| 160 whole runs with evolutions, cards and elites | no crash (on an earlier commit) |
| Java, the stage's and the world's tests (`stage.*Test`, `world.*Test`) with the bodies in and `main` merged | exit 0 |
| Java, the same tests again with `Tricks` and the bodies' weight in (270 tests, tree of 91c50a1) | exit 0. **Not run since the rooms and sizes changed** (5b4e977): `LandsTest` must be, five stand in most rooms now |
| The numbers of section 3 | from the fast Java measure (`journey`'s tune.sh, my own copy in `/tmp/foes/jm`, rules of c-road at c6d6635 with its patch). On 12 journeys of each set it printed the same lines as `rules/tools/hits_d20.py` |
| **The whole Java suite** | **not run by me.** An earlier run on the model's commits had 2 failures in JourneyTest while I was merging into the tree; I did not find out which it was |
| Booted, or seen in the game | **no** |

`LandsTest` holds: every creature has a body, a size and a voice; every move a clip that strikes when it should, a picture and a shape; the reels show every creature; all 45 line-ups fit the picture for two bands
(the most covered body, in 3-1-2, shows 94% of itself). `TricksTest` holds: every event and trick has its line, every name is one the parts have, what stands follows the state and leaves nothing behind.

## 3. How hard they hit (Dec 22, 15:01 to 15:30)

Whole journeys (`ROAD=2`, the set the game plays, `GROWTH=2 AIM_SPREAD=1`), simulated. A share is one full hit on a hero who does not guard, of full health; the middle of all such blows.

| Clear rate, four heroes | New enemies (`FOES=2`), 250 runs each | Today's (`FOES=0`), 200 runs each |
|---|---|---|
| Tank, Warrior, Mage, Healer | 88.8% | 100% |
| Tank, Warrior, Mage, Ranger | 88.4% | 100% |
| Tank, Warrior, Ranger, Healer | 89.2% | 100% |
| Tank, Mage, Ranger, Healer | 85.2% | 100% |
| Warrior, Mage, Ranger, Healer | 85.6% | 100% |

One row carries about 2 points of noise either way. A second sample of 100 runs each, other seats, gave the new ones 87, 89, 88, 88, 87.

| Tank, Warrior, Mage, Healer, by land | New 1 | New 2 | New 3 | Today's 1 | Today's 2 | Today's 3 |
|---|---|---|---|---|---|---|
| Plain blow, Mage | 28% | 31% | 36% | 29% | 31% | 33% |
| Plain blow, Tank | 15% | 15% | 15% | 16% | 14% | 14% |
| Told blow, Mage | 49% | 57% | 55% | 21% | 22% | 22% |
| Told blow, Tank | 26% | 27% | 25% | 19% | 21% | 12% |
| Rounds: day, mini-boss, boss | 4.8, 8.7, 9.8 | 6.2, 9.8, 9.7 | 6.3, 10.5, 12.7 | 4.7, 8.9, 8.5 | 4.5, 8.8, 8.7 | 3.9, 8.8, 8.8 |
| Full to down in one round | 0.7% | 1.2% | 2.9% | 0.0% | 0.0% | 0.0% |

Today's enemies against the band without a Tank: full to down in one round in 1.1%, 2.7%, 1.1% of fights.

| With beasts, 100 runs each | New | Today's |
|---|---|---|
| Tank, Warrior, Mage, Healer or Ranger alone, with Bear, Wolf, Owl | 8, 0, 0, 0, 0% | 100, 98, 100, 100, 99% |
| Tank and Mage with Bear, Wolf | 47% | 100% |
| Tank, Mage, Healer with Wolf | 59% | 100% |

**Keys, today's enemies** (nothing that main's Java does not have):
`GROWTH=2 FOES=0 AIM_SPREAD=1 ROAD=2 RD.FOE1=0.35 RD.FOE2=0.38 RD.FOE3=0.41 RD.FOEHP1=1.8 RD.FOEHP2=2.3 RD.FOEHP3=2.4`

**Keys, the new enemies** (with foes.json of 5b4e977):
`GROWTH=2 FOES=2 AIM_SPREAD=1 WOUNDS=1 ROAD=2 RD.FOE1=0.38 RD.FOE2=0.48 RD.FOE3=0.50 RD.FOEHP1=1.9 RD.FOEHP2=2.7 RD.FOEHP3=2.7 RD.FOE_Tank=0.24 RD.FOE_Warrior=-0.08 RD.FOE_Mage=-0.20 RD.FOE_Healer=0.04 RD.FOE_Ranger=-0.05 RD.FOEHP_Tank=-0.11 RD.FOEHP_Warrior=0.01 RD.FOEHP_Mage=0.14 RD.FOEHP_Healer=-0.06 RD.FOEHP_Ranger=-0.04`

- **Today's enemies cannot be brought to 85 to 90% by sizes.** At `FOE` .38, .58, .70 (health as above) a plain blow takes 47 to 59% of the Mage in lands 2 and 3, and the four bands with a Tank still clear 100% (100 runs each), the one without 92%.
- The simulated player plays nearly without mistakes and hardly ever guards; a person will lose more often.
- **What makes the new ones hard at fair sizes** (rules new since 51a67e2, for the Java twin): one told blow at a time (`winding`, `else` in foes.json); **deep wounds** (`WOUNDS`: what a told blow takes cannot be mended before the fight ends); five bodies in most rooms of lands 2 and 3; **second winds** (`enrage`: under this share of health a big one acts twice a turn: Firesteel Golem and Feastmaster .85, Great Void Eye .7, Voidtaken Bear .6); the band's classes in the factors (`FOE_<class>`, `FOEHP_<class>`: a band without a Tank meets blows of .71); rhythms of Void Eye, Great Void Eye, Feastmaster, Voidtaken Bear (`Swipe, Rift Roar, Stomp`).
- **Second winds are the strong lever**: with the last boss at 1.0 and the other big ones at .5 to .7 the five bands fell from about 92 to about 79%.
- **What a journey gives back between fights: I would cut nothing.** Dusk, sleep, meal and the boss's rest all at 0: 91.5% beside 92.5% (Tank, Warrior, Mage, Healer), 83.5 beside 90.0 (no Tank); all at half: no difference; no potions to find or buy: 91.5 and 75.0. (200 runs each, on the step before the second winds were moved.)
- Tried and dropped: every blow of a big one as a deep wound (nothing for the band with a Tank, 6 points off the one without).

## 4. What I changed in last night's spec

- **The Chieftain stays on his knees till each of the band has had a turn.** "Until his next turn ends" gave no time when he was brought down just before it.
- **Hedera's fight ends**: a Root Spirit feeds her three times, she grows two at the most. A Healer with three beasts could neither win nor lose it.
- A Lobber killed with a lit bomb drops it too. The hit that draws the sword frees the giant even if it would have felled him. Whoever joins or is called back shows a move first.

## 5. What the lead must do

1. Merge once the checks are mended. `FOES` stays 0: no rule of the game changes, no asset is new. `clip_times.json`: `tools/clip_times.py` replaces my 249 entries with its own as it runs in the VM.
2. After `journey`'s twin: the seven points of `enemies-stage.md`, section 5. The Body path of lane `forms` serves four of the seven things the stage cannot do yet (its section 4).
3. After the bosses' lane: the lands' bosses need `enters` and `second` in `clips.json`; `moments.json` has a line for several of them already.
4. The keys of section 3 go into the played set, with the exporter's `HELD` in step (today it keeps `FOES`, `AIM_SPREAD`, `WOUNDS`, `FOEHP*` and the class keys out of rules.json).
5. Status and build log should gain a line each. Two mends in other lanes' files: `support_worth` (growth has the same line), `grown={}` in the journey's state.

## 6. First boot

| New | How it shows | How to switch it off |
|---|---|---|
| Creatures spawn through `Battle.spawnAs(store, role, model, scale, at, rot)`: a size of our choosing, a lift | `/rpg check 21 reel foes1` to `foes3`. Today's eight go the old way: no scale, no lift, the same call | nothing plays the new creatures but the reels |
| 17 bodies whose model we name (two on another creature's role: Void Necromancer, Void Guardian), 15 of them at a size of our choosing, 4 lifted | the same reels | take `wears`, `scale` or `lift` off their line in `clips.json` |
| MOVE `regroup`, `under`, `up`, `leave` | no cue gives them until the twin is in | - |
| Grounds `spores`, `mound`, `track`; `Effect_Poison` | `/rpg check 23 ground spores` and so on (blocks already read) | nothing calls them |

## 7. Open, a line each

- **A lone hero with beasts, or two heroes, against the new enemies** (section 3): no factor yet. An idea: `FOE_alone`, `FOEHP_alone`, by the number of heroes.
- Land 3 is a little over the mark: the last boss 12.7 rounds, a plain blow 36% of the Mage, 2.9% quick falls. Next to try: `FOEHP3` 2.5, `FOE3` .49, second winds .7 (Bear) and .8 (Great Void Eye).
- `check_foes_d20.py`: 11 checks to read their sizes, pips and rhythms from the data; new ones wanted for one told blow at a time, deep wounds, the class factors, second winds.
- Texts to follow the tune: Lobber, Miner, Mace, Fiend, Bear, Golem, Feastmaster ("From half health on" is 85% now), Eye, Great Eye, Hedera. `docs/design/enemies.md` does not say any of section 3 yet, nor that AIM_SPREAD stays on for good, with Angel's words of 08:04; `SPEC.md` and `EVENTS.md` here are copies from before the tune.
- Deep wounds need a dark part on the health bar.

- The places on the road (`road.json`: camp, seam, ruin) still name Trorks and the dead in every land. One list a land would do.
- Drawings first: a line between two bodies (silk, beam, root, tongue: five creatures, and the evolutions' ropes), then the blade, the door, the heat.
- The dinner has no bell: the game's Feastmaster claps, and has a voice for it. Clapping may be the better picture.
- The simulated player does not save its big moves for the kneel or the open sword; a person will do better there.
