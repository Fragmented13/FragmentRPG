# Hytale's creatures, read out of Assets.zip 0.8.3 (agent `creatures`, Dec 21, 2026)

Stopped early on the lead's word; the last section says what is missing.

## What there is
- `creatures.json`: 357 model records, one per model asset (every creature a role wears, and 45 models no role wears, some of them projectiles), field names explained at its top: roles, box, scale, every clip set with its seconds, attack clips with contact times, sounds, colours, light, particles, what it holds, spawn places. It also holds the three acts in machine form.
- `sheets/`: every candidate in its idle at one scale beside the Trork Warrior (`sheet_beasts1`, `beasts2`, `factions1`, `factions2`, `undead1`, `undead2`, `void`, `giants`), 38 poses at contact (`sheet_contact`), film strips of clips (`mont_*`), and the acts lined up beside a hero (`lineup_act1` to `act3`, spare acts `frost` and `burnt`). Hytale's art: never into the repository.
- The readers and the renderer are in the VM, `~/swarm/creatures/*.py` (copy in `work/vm/`).

**How it was checked.** Boxes: our eight enemies, the bear and the player come out within 0.03 blocks of the rest-pose boxes in the notes (the Ghoul against its old rest pose, since `clips.json` now holds our stand's); only the Owl's half width differs, 0.29 against 0.48 (`bounds.py` takes no notice of which way a flat quad faces, which I take to be the cause; not proved). Contact times come from posing the skeleton at 60 frames a second and following the striking part; 172 of the 193 clip timings that could be compared fall inside Hytale's own hit window (from the interaction files), give or take 0.05 s. The pictures were looked at; the Trork Warrior and the archer agree with the film of Dec 21. **Nothing here was seen in the game.**

## Facts to know at once
1. **Attack clips for the two that have none.** Ghoul: `Outlander_Brute_Default:Grab` (1.0 s, contact 0.55), `Zombie_Default:SwingDouble` (0.5, 0.30). Aberrant Brute: `Outlander_Brute_Default:GroundSlam` (1.5, 0.80), `Zombie_Default:SwingDouble`, `Outlander_Brute_Default:Grab`. Drawn on their bodies they read well.
2. **Hytale's skeletons share their part names** (Pelvis, Chest, Head, R-Arm...), so nearly any set lies on any creature by name. Whether it looks right depends on the rest pose: look at a strip first.
3. **An Abstract role cannot be spawned by the command** ("a variant needs to be created", `NPCSpawnCommand`). Our `Battle.spawnAs(role, model)` gets round it: a spawnable role wearing the model. So do models with no role.
4. The Trorks' battleaxe `SwingDown/Left/Right` last 0.42 s and pass the target at 0.22 to 0.23, while Hytale deals the damage at 0.40. `SwingUpLeft/UpRight` (1.0 s, contact 0.47) agree with it and are easier to read.
5. Spirits and the Void Eye hang below their origin: lift them (0.7 and 0.94 blocks at the scales below).
6. A player with Hytale's spider phobia setting on is meant to see a Crab in the Spider's place (the model asset names it).

## The earlier draft's creatures
| Draft | Truth in 0.8.3 |
|---|---|
| Scarak Broodmother (act 2 boss) | Role spawns, but its model has **no clip sets at all**, and is 7.0 x 5.3 x 6.3 blocks. With the Scarak Fighter's clips she idles, bites, is hurt and dies passably; the swipe folds her in two. Not a boss without our own clips |
| Void Guardian `Golem_Guardian_Void` | Abstract role; own clips only idle, alerted, hurt, death. The crystal golem's slam, swing and spin fit it very well |
| `Spawn_Void`, `Spectre_Void`, `Necromancer_Void` | No such roles. The roles are `Void_Spawn` (model `Spawn_Void`) and `Void_Spectre`; the Necromancer is a model with four cast clips and no role |
| `Void_Spectre` | No attack clip (it hurts by running through you); the Void Crawler's scratch fits |
| `Healing_Totem` | A model without clips, not a creature |
| Yeti | Real; 3.6 wide, 4.7 high at its own scale; four arm swings, no slam or throw of its own |
| Burnt Praetorian, Trork Hunter, Guard, Shaman, Fen Stalker, Scarak Fighter, Defender, Seeker, Louse, Goblin Lobber, Sand Assassin, Burnt Soldier, Outlander Berserker, Cultist, Priest, Void Eye, Void Crawler | Real, spawnable, with usable clips |
| Also unusable as they are | Magma Slug and Snapdragon (no hurt, no death), Tuluk (no clips), the dragons (placeholder roles that cannot be hurt, no attack clips) |

## The three acts I propose
Sizes are long x wide x high in blocks at the scale named (none named: Hytale's own). Times: length, contact.

### Act 1: the green woods (`lineup_act1.png`)
| Creature (role) | Size | Clips | Trick, and the answer |
|---|---|---|---|
| Trork Warrior | 1.8 x 2.1 x 2.7 | Growl; `Trork_Battleaxe:SwingUpLeft` 1.0, 0.47 | Wild, as today |
| Trork Sentry | 1.7 x 2.1 x 2.4 | Growl; `Trork_Spear:Throw` 0.42, 0.27; `Stab` 0.56, 0.33 | Throws its only spear at the back rank, then is bare-handed for a turn: guard the one it eyes, then ignore it |
| Trork Doctor Witch | 1.5 x 2.8 x 2.9 | `KneelStaff` (held), Rally | Kneels and chants for her side while she kneels: any hit breaks it |
| Trork Wolf (`Wolf_Trork_Hunter`) | 2.6 x 1.1 x 1.5 | Threaten; `Wolf_Black_Default:Bite` 0.5, 0.25; Howl | Pack, as today |
| Spider | 2.1 x 2.4 x 0.9 at 1.1 | `Spider_Default:Web` 1.0, about 0.6; `Bite` 0.83, 0.38 | Webs one hero to the spot: burn or cut it loose, or kill the spider |
| Fen Stalker | 1.3 x 1.5 x 2.0 | Alerted (a crouch and a leap); `ScratchLeft` 1.0, 0.42 | Leaps the front rank in round 1: set a guard at the back first |
| Mosshorn | 3.2 x 2.5 x 2.3 at 1.05 | `Mosshorn_Default:RamPrepare` 2.0, `RamCharge` 0.5, `RamImpact` 0.5, 0.18 | Paws the ground a turn, then runs down front and back: Stagger it, or step out of its line. Its model names no sounds |
| Root Spirit (`Spirit_Root`) | 1.1 x 2.9 x 1.4 at 1.15 | `Spirit_Root_Default:SporeGas` 1.0, cloud at 0.5 | Its gas stays on a rank's ground: move out, or burn or blow it off |
| Mini: Aberrant Brute | 2.0 x 3.1 x 2.5 | see fact 1 | Raises the great arm a turn ahead: Guard the slam, strike while it is bent over |
| Mini: Hedera | 2.1 x 2.9 x 3.7 at 1.15 | `Hedera_Default:ScratchLeft` 1.5, 0.93; `Scream` 2.0, 0.58; `Summon` 3.0, comes at 2.0 | Root Spirits feed her: kill them first, or burn her and race |
| Boss: Trork Chieftain | 2.6 x 2.6 x 3.6 at 1.35 | Enraged 2.0, Rally 3.0, `SwingUpRight` 1.0, 0.47, Knockedout, KnockedoutWake 2.5 | At half health he drops to his knees for one round, then rises enraged: save the biggest blows for the kneel |

### Act 2: the goblin works (`lineup_act2.png`)
Mines and forges under the hill. The best-animated people in the game: four hurts, four heavy hurts and six deaths each.
| Creature (role) | Size | Clips | Trick, and the answer |
|---|---|---|---|
| Goblin Scrapper | 0.7 x 1.2 x 1.6 | `Goblin_Club:SwingLeftRightDown` 1.75, hits 0.42, 0.75, 1.25; Scared, Startled | Comes in threes; when one falls the next cowers for a turn: fell them one by one |
| Goblin Thief | 0.8 x 1.2 x 1.7 | StoreItem 1.5, Sneak, Flee. No attack | Takes a potion and is gone in two turns: catch it or let it go |
| Goblin Lobber | 1.2 x 1.2 x 1.8 | PrepareBomb 1.0; `Goblin_Bomb:Throw` 1.0, leaves at 0.4; JuggleFail | Its bomb lands a turn later on the marked rank: move, or Stagger it and it drops among its own |
| Goblin Miner | 1.4 x 1.4 x 2.2 | `Goblin_Pickaxe:DownstrikeCharging` 1.5, `DownstrikeCharged` 0.07, `DownstrikeStuck` | Leaps at the back rank and its pick sticks: guard, then punish |
| Goblin Guardian | 1.3 x 1.5 x 2.3 | `Goblin_Shield:GuardPrepare`, `Guard`, `GuardBroken` 1.0, `GuardBash` 0.83 | Takes the blows for the one behind until its door breaks: heavy blows, or go over it |
| Goblin Burner | 1.7 x 1.8 x 2.4 | `Goblin_Flamethrower:Burn` 0.6 loop, `Overheat` 2.5 | Sprays the front twice, then overheats: hit the tank that turn and it burns its own |
| Goblin Mace (`Dungeon_Goblin_Mace`) | 1.6 x 1.8 x 2.9 | `Goblin_Club_Slam:MaceSlam` 2.5, 1.97; `WipeSweat` 2.0 | A slam through both ranks, told a turn ahead, then it wipes its brow: Guard, then spend everything |
| Magma Toad (`Toad_Rhino_Magma`) | 2.2 x 2.4 x 2.2 | `Toad_Rhino_Magma_Default:Tongue` 1.17, 0.58; `Headbutt` 1.25, 0.58 | Its tongue pulls a hero from the back to the front: mind who stands there |
| Mini: Firesteel Golem | 1.5 x 3.5 x 3.2 at 1.1 | `Golem_Firesteel_Default:GroundSlam` 1.5, 0.80; `SpinHeavy` 4.0 | Heats up each round, then spins through everyone: ice cools it |
| Boss: Feastmaster (`Dungeon_Feastmaster_Boss`) | 3.2 x 4.0 x 3.4 at 1.15 | `Goblin_Feastmaster_Default:Slam` 3.0, 1.17; `GrabMinionThrow` 1.25, 0.75; `GuardBroken`; Stunned | Picks up the goblin beside him and throws it: leave him none to throw; break his guard and he is stunned |

### Act 3: the void (`lineup_act3.png`)
| Creature (role) | Size | Clips | Trick, and the answer |
|---|---|---|---|
| Void Larva | 1.3 x 0.6 x 0.7 at 1.2 | `Larva_Void_Default:Bite` 0.5, 0.32 | Becomes a Crawler after two rounds: kill the small thing first |
| Void Crawler | 2.0 x 1.8 x 0.8 at 1.1 | Despawn and Spawn 1.0 (digs in and out); `ScratchLeft` 0.67, 0.32 | Goes under, comes up at the marked hero: guard them, strike it as it surfaces |
| Voidtaken Goblin (`Voidtaken_Goblin_Surge`) | 0.9 x 1.3 x 1.6 | the Scrapper's | A Larva crawls out of it when it falls: do not fell three at once |
| Void Spectre | 1.6 x 2.3 x 1.8 at 1.1 | `Crawler_Void_Default:ScratchLeft` 0.67, 0.32 (borrowed) | Blades pass through it except the turn after it struck: spells, or wait |
| Void Eye | 1.9 x 3.4 x 1.8 at 0.8 | `Eye_Void_Default:Blast` 0.67, 0.50; `Summon` 1.0 | Whoever it stares at is easier to hit: hit the eye and it blinks |
| Void Necromancer (model `Necromancer_Void`, any role) | 1.1 x 1.2 x 2.5 | `Necromancer_Void_Spellbook:CastPushCharging` 1.0 (held), `CastPushCharged` 0.33 | Calls back the last of hers to fall: hit her in the chant, or choose who falls last |
| Void Tentacle | 1.5 x 2.0 x 3.2 at 0.9 | `Void_Tentacle_Default:Bite` 1.5, 0.67; `GuardIn` 1.0, `Guard` | Curled it turns blows, stretched it is open: time the burst |
| Void Spawn (`Void_Spawn`) | 2.2 x 2.1 x 3.1 at 1.1 | `Spawn_Void_Sword:SwingLeftHeavy` 2.0, 1.12 | A second of wind-up you can break; also fit for a mini-boss |
| Mini: Voidtaken Bear (`Bear_Voidtaken`) | 3.7 x 2.4 x 3.1 at 1.4 | `Bear_Voidtaken_Default:ConeSlam` 2.0, 1.02; `ChargeRoar` 5.0 | A charge told for a turn that enough hits cancel, as in Hytale; tentacles rise where it slams |
| Boss: Void Guardian (model `Golem_Guardian_Void`, on role `Golem_Crystal_Earth`) | 2.3 x 4.6 x 4.7 at 1.0 | `Golem_Crystal_Earth_Default:GroundSlam` 1.5, 0.80; `Spin` 1.67, 1.0 (borrowed) | After a slam it stays bent and the void blade in its chest is in reach: keep the best single blow for that turn |

The two big bosses are wider than 3 blocks: give each the front rank alone, or draw the Guardian at 0.65 and the Feastmaster at 0.86.
**Spare acts.** Frozen heights: White Wolf, Snow Leopard, four Outlanders, Frost Spirit; Frost Golem and Outlander Brute; Yeti at 1.25. Burnt lands: burnt and ember skeletons, Emberwulf, Scorpion; Burnt Praetorian; `Skeleton_Elite` (giant sword, a leap that sticks in the ground, a second phase with two swords), the best-animated single fighter I saw.

## Unchecked
In the game: every clip, borrowed clip, scale, lift and model on another role. How the client blends a clip over the stance, and its exact easing between keys (mine is a smoothstep). Particles are named, not drawn. Mosshorn is an animal that is peaceful until struck. The tricks are ideas, not rules tried in the model.

## Text addressed to agents
None met.

## What the lead must do to use it
Pick the roster off the line-ups; copy names, boxes and times from `creatures.json` into `clips.json`; film the borrowed clips first (Ghoul, Brute, Guardian, Spectre, Necromancer).

## Where I stopped, what is next
1. The records in `creatures.json` are the reader's own output: complete, but not yet tidied (humanoids still list the player's rowing and swimming sets; small goblins list the big goblins' sets).
2. Not written: a line on what each creature does in Hytale for every record (only the ones above were read closely), a verdict field, and entries ready for `clips.json`.
3. `sheet_factions1` and `sheet_undead1` were drawn before I found where goblins and the Ruined Knight keep their weapons, so they stand empty-handed there; the line-ups and strips have them armed.
4. The table below is made by script from the records and was not proofread.

## Every model whose role plays an attack clip
Size at Hytale's own scale; hurt clips/heavy ones; death in seconds; attack clips as contact/length.

| Model | Role | Size | Hurts | Death | Attacks |
|---|---|---|---|---|---|
| Bear_Grizzly | Bear_Grizzly | 2.8 x 1.8 x 2.4 | 1/0 | 2.0 | SwipeLeft 0.58/1, SwipeRight 0.58/1, Stomp 0.78/1.2 |
| Bear_Grizzly_Voidtaken | Bear_Voidtaken | 2.6 x 1.7 x 2.2 | 1/0 | 2.0 | SwipeLeft 0.58/1, SwipeRight 0.58/1, Stomp 0.78/1.2, ConeSlam 1.02/2, Roar 1.97/2.5 |
| Bear_Polar | Bear_Polar | 2.9 x 1.6 x 2.0 | 1/0 | 2.0 | SwipeLeft 0.56/1, SwipeRight 0.56/1, Stomp 0.78/1.2 |
| Cactee | Cactee | 0.7 x 1.1 x 1.8 | 1/0 | 0.667 | SpikeBurstLeft 0.75/1, SpikeBurstRight 0.75/1, SpikeNova 0.17/1.2, SwingUpLeft 0.22/0.5 |
| Emberwulf | Emberwulf | 3.3 x 2.1 x 2.2 | 1/0 | 1.0 | Bite 0.38/0.67 |
| Fox | Fox | 2.3 x 1.1 x 1.3 | 1/0 | 1.0 | SwipeLeft 0.56/1, SwipeRight 0.56/1, Stomp 0.72/1.2, ConeSlam 0.88/2, Roar 2.02/2.5 |
| Hyena | Hyena | 2.3 x 0.8 x 1.5 | 1/0 | 1.0 | Bite 0.25/0.5 |
| Larva_Silk | Larva_Silk | 1.1 x 0.5 x 0.4 | 1/0 | 1.0 | Bite 0.32/0.5 |
| Larva_Void | Larva_Void | 1.1 x 0.5 x 0.6 | 1/0 | 1.0 | Bite 0.32/0.5 |
| Molerat | Molerat | 2.3 x 1.5 x 0.8 | 1/0 | 1.0 | Bite 0.28/0.5 |
| Raptor_Cave | Raptor_Cave | 3.8 x 1.7 x 2.6 | 2/0 | 2.0 | Bite 0.25/0.5 |
| Rat | Rat | 1.9 x 0.6 x 1.0 | 4/4 | 0.683 | Bite 0.20/0.42 |
| Rex_Cave | Rex_Cave | 7.0 x 2.6 x 4.7 | 3/0 | 1.667 | Bite 0.33/0.5 |
| Scarak_Defender | Scarak_Defender | 3.5 x 3.0 x 2.4 | 1/0 | 1.0 | Bite 0.60/0.83, Shake 1.12/1.5 |
| Scarak_Fighter | Scarak_Fighter | 3.8 x 2.0 x 2.2 | 1/0 | 1.333 | SwipeLeft 0.27/0.5, SwipeRight 0.25/0.5, Bite 0.32/0.5 |
| Scarak_Fighter_Royal_Guard | Scarak_Fighter_Royal_Guard | 3.8 x 2.0 x 2.2 | 1/0 | 1.333 | SwipeLeft 0.27/0.5, SwipeRight 0.25/0.5, Bite 0.32/0.5 |
| Scarak_Louse | Scarak_Louse | 1.2 x 0.7 x 0.9 | 1/0 | 1.0 | SwingLeft 0.17/0.28, Bite 0.32/0.5 |
| Scorpion | Scorpion | 2.7 x 2.9 x 2.0 | 1/0 | 1.833 | SnapLeft 0.33/0.67, SnapRight 0.33/0.67, Sting 0.33/0.67 |
| Slug_Magma | Slug_Magma | 4.2 x 3.8 x 1.7 | 0/0 | none | Bite 0.30/0.5 |
| Snake_Cobra | Snake_Cobra | 2.5 x 0.9 x 1.0 | 1/0 | 1.167 | Bite 0.38/0.67 |
| Snake_Marsh | Snake_Marsh | 2.5 x 0.9 x 1.0 | 1/0 | 1.167 | Bite 0.38/0.67 |
| Snake_Rattle | Snake_Rattle | 2.5 x 0.9 x 1.0 | 1/0 | 1.167 | Bite 0.38/0.67 |
| Snapdragon | Snapdragon | 1.9 x 1.9 x 2.2 | 0/0 | none | Bite 0.40/0.67 |
| Spider | Spider | 1.9 x 2.2 x 0.8 | 4/4 | 1.667 | Bite 0.38/0.83 |
| Spider_Cave | Spider_Cave | 2.0 x 2.4 x 0.9 | 4/4 | 1.667 | Bite 0.40/0.83 |
| Spider_Cave_Spiderling | Spider_Cave_Spiderling | 1.0 x 1.2 x 0.8 | 4/4 | 1.667 | Bite 0.42/0.83 |
| Leopard_Snow | Leopard_Snow | 2.9 x 1.2 x 1.9 | 2/0 | 0.833 | Bite 0.30/0.67 |
| Tiger_Sabertooth | Tiger_Sabertooth | 2.9 x 1.2 x 1.9 | 2/0 | 0.833 | Bite 0.30/0.67 |
| Toad_Rhino | Toad_Rhino | 2.2 x 2.4 x 2.2 | 1/0 | 1.0 | Tongue 0.58/1.2, Headbutt 0.58/1.2 |
| Toad_Rhino_Magma | Toad_Rhino_Magma | 2.2 x 2.4 x 2.2 | 1/0 | 1.0 | Tongue 0.58/1.2, Headbutt 0.58/1.2 |
| Wolf_Black | Wolf_Black | 2.6 x 0.8 x 1.5 | 5/0 | 0.667 | Bite 0.25/0.5 |
| Wolf_Outlander_Priest | Wolf_Outlander_Priest | 2.6 x 1.1 x 1.5 | 5/0 | 0.667 | Bite 0.25/0.5 |
| Wolf_Outlander_Sorcerer | Wolf_Outlander_Sorcerer | 2.6 x 1.1 x 1.5 | 5/0 | 0.667 | Bite 0.25/0.5 |
| Wolf_Trork_Hunter | Wolf_Trork_Hunter | 2.6 x 1.1 x 1.5 | 5/0 | 0.667 | Bite 0.25/0.5 |
| Wolf_Trork_Shaman | Wolf_Trork_Shaman | 2.6 x 1.1 x 1.5 | 5/0 | 0.667 | Bite 0.25/0.5 |
| Wolf_White | Wolf_White | 2.6 x 0.8 x 1.5 | 5/0 | 0.667 | Bite 0.25/0.5 |
| Yeti | Yeti | 2.4 x 3.6 x 4.7 | 1/0 | 1.5 | SwingLeft 0.80/1.5, SwingRight 0.80/1.5, BackswingRight 0.85/1.5, BackswingLeft 0.85/1.5 |
| Goblin_Gobliterator_Phase1 | Goblin_Gobliterator_Phase1 | 6.0 x 5.9 x 5.3 | 1/0 | 3.0 | UppercutEntry 0.17/0.5, ClubSlamSwing 0.25/0.25, ClubSlamRecover 0.07/1, ClubSwingCombo 1.20/2.5, ClubSwingStraight 0.88/2 |
| Goblin_Gobliterator_Phase2 | Goblin_Gobliterator_Phase2 | 5.6 x 6.9 x 5.3 | 1/0 | 3.0 | OutOfControlChargeSpin 0.75/1, OutOfControlRecovery 0.33/1, SawSwingLeft 0.88/1.5, SawSwingUp 1.00/2 |
| Outlander_Berserker | Outlander_Berserker | 0.8 x 1.1 x 2.0 | 4/0 | 0.667 | SwingLeft 0.31/0.56, SwingRight 0.29/0.56, SwingDown 0.31/0.56, SwingUpLeft 0.33/0.56 |
| Outlander_Cultist | Outlander_Cultist | 0.7 x 1.1 x 2.0 | 4/0 | 0.667 | SwingLeftRight 0.21/0.49, SwingRightLeft 0.35/0.49, StabLeftRight 0.21/0.49, StabRightLeft 0.35/0.49, Throw 0.22/0.42 |
| Outlander_Hunter | Outlander_Hunter | 0.8 x 1.1 x 2.0 | 4/0 | 0.667 | Shoot 0.15/1.2, SwingLeftRight 0.21/0.49, SwingRightLeft 0.21/0.49, Throw 0.32/0.42 |
| Outlander_Marauder | Outlander_Marauder | 1.1 x 1.2 x 2.4 | 4/0 | 0.667 | SwingLeft 0.21/0.4, SwingRight 0.21/0.4, SwingDown 0.23/0.42 |
| Outlander_Peon | Outlander_Peon | 0.7 x 1.1 x 2.0 | 4/0 | 0.667 | SwingLeft 0.22/0.4, SwingDown 0.23/0.42 |
| Outlander_Priest | Outlander_Priest | 1.0 x 1.2 x 2.1 | 4/0 | 0.667 | SwingLeft 0.33/0.56, SwingRight 0.31/0.56, SwingDown 0.33/0.56, SwingUpLeft 0.33/0.56, CastHurlCharging 0.07/1 |
| Outlander_Sorcerer | Outlander_Sorcerer | 1.1 x 1.3 x 2.3 | 4/0 | 0.667 | CastSummon 1.17/1.5, Throw 0.30/0.42 |
| Outlander_Stalker | Outlander_Stalker | 1.1 x 1.1 x 2.0 | 4/0 | 0.667 | Shoot 0.01/0.17, SwingLeftRight 0.25/0.49, SwingRightLeft 0.39/0.49, StabLeftRight 0.25/0.49, StabRightLeft 0.25/0.49 |
| Golem_Crystal_Earth | Golem_Crystal_Earth | 2.0 x 3.0 x 3.0 | 2/0 | 1.333 | GroundSlam 0.80/1.5, SwingLeft 0.80/1.5, SwingRight 0.78/1.5, Spin 1.02/1.7, SpinHeavy 1.12/4 |
| Golem_Crystal_Flame | Golem_Crystal_Flame | 2.1 x 3.0 x 3.0 | 2/0 | 1.333 | GroundSlam 0.80/1.5, SwingLeft 0.80/1.5, SwingRight 0.78/1.5, Spin 1.02/1.7, SpinHeavy 1.12/4 |
| Golem_Crystal_Frost | Golem_Crystal_Frost | 2.0 x 3.0 x 3.0 | 2/0 | 1.333 | GroundSlam 0.80/1.5, SwingLeft 0.80/1.5, SwingRight 0.78/1.5, Spin 1.02/1.7, SpinHeavy 1.12/4 |
| Golem_Crystal_Sand | Golem_Crystal_Sand | 1.9 x 3.0 x 3.0 | 2/0 | 1.333 | GroundSlam 0.80/1.5, SwingLeft 0.80/1.5, SwingRight 0.78/1.5, Spin 1.02/1.7, SpinHeavy 1.12/4 |
| Golem_Crystal_Thunder | Golem_Crystal_Thunder | 1.9 x 3.0 x 3.0 | 2/0 | 1.333 | GroundSlam 0.80/1.5, SwingLeft 0.80/1.5, SwingRight 0.78/1.5, Spin 1.02/1.7, SpinHeavy 1.12/4 |
| Golem_Firesteel | Golem_Firesteel | 1.4 x 3.2 x 2.9 | 3/0 | 1.0 | GroundSlam 0.80/1.5, SwingLeft 0.80/1.5, SwingRight 0.78/1.5, Spin 1.02/1.7, SpinHeavy 1.12/4 |
| Spirit_Ember | Spirit_Ember | 0.8 x 2.0 x 1.6 | 1/0 | 0.833 | SporeGas 0.45/1 |
| Spirit_Root | Spirit_Root | 0.9 x 2.5 x 1.2 | 1/0 | 0.833 | SporeGas 0.45/1 |
| Feran_Burrower | Feran_Burrower | 1.4 x 1.1 x 1.8 | 1/0 | 1.0 | SwingLeft 0.21/0.4, SwingRight 0.10/0.4, SwingDown 0.20/0.42 |
| Feran_Civilian | Feran_Civilian | 1.4 x 1.1 x 1.8 | 1/0 | 1.0 | ScratchLeft 0.22/0.5, ScratchRight 0.22/0.5, Bite 0.25/0.5 |
| Feran_Longtooth | Feran_Longtooth | 1.5 x 1.1 x 2.1 | 1/0 | 1.0 | SwingLeft 0.31/0.56, SwingRight 0.31/0.56, Stab 0.33/0.56, Throw 0.25/0.42, SwingDown 0.23/0.42 |
| Feran_Sharptooth | Feran_Sharptooth | 1.4 x 1.1 x 2.0 | 1/0 | 1.0 | Throw 0.25/0.42, SwingLeft 0.22/0.4, SwingRight 0.21/0.4, SwingDown 0.23/0.42 |
| Feran_Windwalker | Feran_Windwalker | 1.5 x 1.1 x 2.1 | 1/0 | 1.0 | CastSummon 1.25/1.5 |
| Feran_Cub | Feran_Cub | 1.0 x 1.1 x 1.0 | 1/0 | 1.0 | ScratchLeft 0.22/0.5, ScratchRight 0.22/0.5, Bite 0.28/0.5 |
| Dungeon_Goblin_Mace | Dungeon_Goblin_Mace | 1.6 x 1.8 x 2.9 | 4/4 | 1.167 | MaceSlam 1.97/2.5, WipeSweat 0.35/2, SwingLeft 0.58/1.3, SwingRight 0.67/1.3, SwingDown 0.75/1.5 |
| Dungeon_Goblin_Scrapper_Enrage | Dungeon_Goblin_Scrapper_Enrage | 0.9 x 1.3 x 1.6 | 4/4 | 1.167 | SwingLeft 0.14/0.28, SwingLeftRight 0.45/1.2, SwingLeftRightDown 1.33/1.8, Throw 0.23/0.42 |
| Goblin_Burner | Goblin_Burner | 1.7 x 1.8 x 2.4 | 4/4 | 1.167 | Overheat 0.88/2.5, Reload 0.67/2.5 |
| Goblin_Guardian | Goblin_Guardian | 1.3 x 1.5 x 2.3 | 4/4 | 1.167 | SwingLeft 0.48/0.83, SwingRight 0.47/0.83, SwingDown 0.45/0.83, MaceSlam 1.98/2.5, WipeSweat 0.35/2 |
| Goblin_Lobber | Goblin_Lobber | 1.2 x 1.2 x 1.8 | 4/4 | 1.167 | Throw 0.53/1 |
| Goblin_Miner | Goblin_Miner | 1.4 x 1.4 x 2.2 | 4/4 | 1.167 | SwingDownLeft 0.93/1.5, SwingDownRight 0.95/1.5, DownstrikeCharging 0.85/1.5, DownstrikeCharged 0.07/0.5, DownstrikeStuckEnd 0.05/0.75 |
| Goblin_Scrapper | Goblin_Scrapper | 0.9 x 1.3 x 1.6 | 4/4 | 1.167 | SwingLeft 0.14/0.28, SwingLeftRight 0.45/1.2, SwingLeftRightDown 1.33/1.8, Throw 0.23/0.42 |
| Goblin_Spectator | Goblin_Spectator | 1.2 x 1.3 x 1.6 | 4/4 | 1.167 | SwingLeft 0.14/0.28 |
| Voidtaken_Goblin | Voidtaken_Goblin_Surge | 0.9 x 1.3 x 1.6 | 4/4 | 1.167 | SwingLeft 0.14/0.28, SwingLeftRight 0.45/1.2, SwingLeftRightDown 1.33/1.8, Throw 0.23/0.42 |
| Goblin_Duke | Goblin_Duke | 1.9 x 2.3 x 3.3 | 1/0 | 1.25 | SwingLeft 0.14/0.28, SwingLeft 0.48/0.83, Throw 0.53/1 |
| Goblin_Duke_Large | Goblin_Duke_Phase_3_Slow | 2.6 x 3.3 x 4.9 | 1/0 | 1.25 | SwingLeft 0.47/0.83, Throw 0.53/1 |
| Dungeon_Feastmaster_Boss | Dungeon_Feastmaster_Boss | 3.9 x 4.9 x 4.1 | 4/0 | 2.5 | PunchLeft 0.40/1, PunchRight 0.42/1, Slam 1.17/3, Clap 0.68/1.5, Uppercut 0.55/1.5 |
| Goblin_Glutton | Goblin_Glutton | 3.9 x 4.8 x 3.4 | 6/0 | 2.5 | PunchLeft 0.40/1, PunchRight 0.42/1, Slam 1.17/3, Clap 0.68/1.5, Uppercut 0.55/1.5 |
| Hedera | Hedera | 2.3 x 3.3 x 4.2 | 2/0 | 1.167 | SwingLeft 0.14/0.28, SwingRight 0.14/0.28, ScratchLeft 0.93/1.5, Scream 0.58/2, Summon 0.75/3 |
| Klops_Gentleman | Klops_Gentleman | 1.7 x 1.1 x 1.8 | 1/0 | 0.833 | SwingLeft 0.14/0.28 |
| Klops_Miner | Klops_Miner | 1.6 x 1.1 x 1.7 | 1/0 | 0.833 | SwingLeft 0.14/0.28 |
| Kweebec_Sapling_Razorleaf | Kweebec_Razorleaf | 1.6 x 1.0 x 1.4 | 1/0 | 0.833 | SwingLeft 0.33/0.67, SwingRight 0.33/0.67, Stab 0.58/1 |
| Outlander_Brute | Outlander_Brute | 1.6 x 3.1 x 3.1 | 1/0 | 1.667 | SwingLeft 0.97/1.5, SwingRight 0.77/1.5, SwingDown 1.20/2.5, BackswingLeft 0.82/1.5, Grab 0.55/1 |
| Trork_Brawler | Trork_Brawler | 1.4 x 2.0 x 2.4 | 2/0 | 1.167 | SwingLeft 0.22/0.42, SwingRight 0.22/0.42, SwingDown 0.23/0.42, SwingUpLeft 0.45/1, SwingUpRight 0.45/1 |
| Trork_Chieftain | Trork_Chieftain | 2.2 x 2.2 x 3.1 | 2/0 | 1.167 | SwingLeft 0.22/0.42, SwingRight 0.22/0.42, SwingDown 0.23/0.42, SwingUpLeft 0.47/1, SwingUpRight 0.47/1 |
| Trork_Doctor_Witch | Trork_Doctor_Witch | 1.5 x 2.8 x 2.9 | 2/0 | 1.167 | Throw 0.30/0.42 |
| Trork_Guard | Trork_Guard | 1.5 x 1.8 x 2.3 | 2/0 | 1.167 | Throw 0.27/0.42, SwingLeft 0.22/0.42, SwingRight 0.22/0.42, SwingDown 0.23/0.42 |
| Trork_Hunter | Trork_Hunter | 1.2 x 2.3 x 2.7 | 2/0 | 1.167 | SwingLeft 0.22/0.42, SwingRight 0.22/0.42, SwingDown 0.23/0.42, SwingUpLeft 0.47/1, SwingUpRight 0.47/1 |
| Trork_Mauler | Trork_Mauler | 1.6 x 1.9 x 2.2 | 2/0 | 1.167 | SwingLeft 0.22/0.42, SwingRight 0.22/0.42, SwingDown 0.23/0.42, SwingUpLeft 0.47/1, SwingUpRight 0.47/1 |
| Trork_Sentry | Trork_Sentry | 1.7 x 2.1 x 2.4 | 2/0 | 1.167 | SwingLeft 0.31/0.56, SwingRight 0.31/0.56, SwingUpLeft 0.33/0.56, Stab 0.33/0.56, Throw 0.27/0.42 |
| Trork_Shaman | Trork_Shaman | 1.3 x 2.6 x 2.4 | 2/0 | 1.167 | Throw 0.30/0.42 |
| Trork_Warrior | Trork_Warrior | 1.8 x 2.1 x 2.7 | 2/0 | 1.167 | SwingLeft 0.22/0.42, SwingRight 0.22/0.42, SwingDown 0.23/0.42, SwingUpLeft 0.47/1, SwingUpRight 0.47/1 |
| Bison | Bison | 3.4 x 1.5 x 2.7 | 1/0 | 0.667 | Kick 0.13/0.5 |
| Boar | Boar | 1.6 x 0.8 x 1.2 | 1/0 | 0.667 | Kick 0.17/0.5 |
| Camel | Camel | 2.6 x 1.0 x 3.0 | 2/0 | 1.467 | Kick 0.13/0.5 |
| Camel_Calf | Camel_Calf | 2.2 x 0.8 x 1.9 | 2/0 | 1.467 | SwingLeft 0.14/0.28 |
| Cow | Cow | 2.8 x 1.7 x 2.0 | 1/0 | 0.667 | Kick 0.13/0.5 |
| Goat | Goat | 1.9 x 1.0 x 2.0 | 2/0 | 1.0 | Kick 0.13/0.5 |
| Horse | Horse | 3.2 x 0.8 x 2.6 | 2/0 | 1.467 | Kick 0.13/0.5 |
| Ram | Ram | 2.2 x 1.5 x 1.9 | 1/0 | 1.0 | Kick 0.13/0.5 |
| Sheep | Sheep | 1.8 x 1.0 x 1.4 | 1/0 | 1.0 | GuardIn 0.65/1, GuardOut 0.60/1, Bite 0.62/1.5, BiteLeft 0.62/1.5, BiteRight 0.62/1.5 |
| Warthog | Warthog | 2.3 x 1.0 x 1.4 | 1/0 | 0.667 | Kick 0.02/0.5 |
| Crocodile | Crocodile | 5.2 x 2.7 x 1.2 | 1/0 | 1.0 | Bite 0.37/0.67 |
| Fen_Stalker | Fen_Stalker | 1.3 x 1.5 x 2.0 | 1/0 | 1.0 | ScratchLeft 0.42/1 |
| Piranha | Piranha | 1.3 x 1.0 x 0.4 | 1/0 | 1.0 | Bite 0.37/0.67 |
| Piranha_Black | Piranha_Black | 1.7 x 1.3 x 0.6 | 1/0 | 1.0 | Bite 0.37/0.67 |
| Chicken_Undead | Chicken_Undead | 1.2 x 0.7 x 1.1 | 1/0 | 0.583 | Bite 0.32/0.5 |
| Cow_Undead | Cow_Undead | 2.8 x 2.0 x 2.0 | 1/0 | 0.667 | Bite 0.23/0.5 |
| Ghoul | Ghoul | 1.7 x 2.1 x 1.7 | 1/0 | 1.333 | Bite 0.35/0.5 |
| Horse_Skeleton | Horse_Skeleton | 3.2 x 0.9 x 2.8 | 2/0 | 1.467 | Kick 0.13/0.5 |
| Horse_Skeleton_Armored | Horse_Skeleton_Armored | 3.2 x 1.4 x 2.8 | 2/0 | 1.467 | Kick 0.13/0.5 |
| Hound_Bleached | Hound_Bleached | 2.5 x 0.9 x 1.6 | 5/0 | 1.0 | Bite 0.25/0.5 |
| Pig_Undead | Pig_Undead | 1.2 x 0.9 x 0.9 | 2/0 | 0.667 | Bite 0.23/0.5 |
| Shadow_Knight | Shadow_Knight | 2.9 x 6.3 x 4.4 | 2/0 | 4.167 | Bite 0.37/0.5 |
| Skeleton | Skeleton | 0.8 x 1.0 x 1.9 | 4/4 | 1.167 | SwingLeft 0.14/0.28 |
| Skeleton_Archer | Skeleton_Archer | 1.0 x 1.1 x 2.0 | 4/4 | 1.167 | Shoot 0.15/1.2 |
| Skeleton_Archmage | Skeleton_Archmage | 1.4 x 1.3 x 2.0 | 4/4 | 1.167 | CastSummon 1.25/1.5 |
| Skeleton_Burnt_Alchemist | Skeleton_Burnt_Alchemist | 0.9 x 1.0 x 1.9 | 4/4 | 1.167 | Throw 0.22/0.42 |
| Skeleton_Burnt_Archer | Skeleton_Burnt_Archer | 1.2 x 1.3 x 2.0 | 4/4 | 1.167 | Shoot 0.15/1.2 |
| Skeleton_Burnt_Gunner | Skeleton_Burnt_Gunner | 1.3 x 1.5 x 2.2 | 4/4 | 1.167 | ShootFlintlock 0.60/2.3 |
| Skeleton_Burnt_Knight | Skeleton_Burnt_Knight | 1.3 x 1.3 x 2.4 | 4/4 | 1.167 | SwingLeft 0.22/0.4, SwingRight 0.21/0.4, SwingDown 0.23/0.42 |
| Skeleton_Burnt_Lancer | Skeleton_Burnt_Lancer | 1.2 x 1.0 x 2.2 | 4/4 | 1.167 | SwingLeft 0.48/1, SwingRight 0.47/1 |
| Skeleton_Burnt_Soldier | Skeleton_Burnt_Soldier | 0.8 x 1.3 x 2.0 | 4/4 | 1.167 | SwingLeft 0.22/0.4, SwingRight 0.21/0.4, SwingDown 0.23/0.42 |
| Skeleton_Burnt_Wizard | Skeleton_Burnt_Wizard | 1.7 x 1.5 x 2.2 | 4/4 | 1.167 | CastSummon 1.25/1.5 |
| Skeleton_Fighter | Skeleton_Fighter | 0.8 x 1.0 x 1.9 | 4/4 | 1.167 | SwingLeft 0.31/0.56, SwingRight 0.29/0.56, SwingDown 0.31/0.56, SwingUpLeft 0.33/0.56 |
| Skeleton_Frost_Archer | Skeleton_Frost_Archer | 1.0 x 1.2 x 2.1 | 4/4 | 1.167 | Shoot 0.15/1.2 |
| Skeleton_Frost_Archmage | Skeleton_Frost_Archmage | 1.4 x 1.3 x 2.5 | 4/4 | 1.167 | CastSummon 1.17/1.5 |
| Skeleton_Frost_Fighter | Skeleton_Frost_Fighter | 0.8 x 1.1 x 1.8 | 4/4 | 1.167 | SwingLeft 0.33/0.56, SwingRight 0.31/0.56, SwingDown 0.33/0.56, SwingUpLeft 0.33/0.56 |
| Skeleton_Frost_Knight | Skeleton_Frost_Knight | 0.9 x 1.3 x 2.3 | 4/4 | 1.167 | SwingLeft 0.22/0.4, SwingRight 0.21/0.4, SwingDown 0.23/0.42 |
| Skeleton_Frost_Mage | Skeleton_Frost_Mage | 0.8 x 1.1 x 2.1 | 4/4 | 1.167 | CastHurlCharging 0.12/1 |
| Skeleton_Frost_Ranger | Skeleton_Frost_Ranger | 1.0 x 1.2 x 2.0 | 4/4 | 1.167 | Shoot 0.03/0.17 |
| Skeleton_Frost_Scout | Skeleton_Frost_Scout | 1.0 x 1.1 x 2.0 | 4/4 | 1.167 | Shoot 0.15/1.2 |
| Skeleton_Frost_Soldier | Skeleton_Frost_Soldier | 0.7 x 1.2 x 2.0 | 4/4 | 1.167 | SwingLeft 0.31/0.56, SwingRight 0.29/0.56, SwingDown 0.31/0.56, SwingUpLeft 0.33/0.56 |
| Skeleton_Incandescent_Fighter | Skeleton_Incandescent_Fighter | 1.1 x 1.2 x 2.5 | 4/4 | 1.167 | SwingLeft 0.22/0.4, SwingRight 0.21/0.4, SwingDown 0.23/0.42 |
| Skeleton_Incandescent_Footman | Skeleton_Incandescent_Footman | 1.2 x 1.0 x 2.1 | 4/4 | 1.167 | SpinSwingLeft 0.51/1, SpinSwingRight 0.49/1, SpinSwingLeftHeavy 1.51/2, SpinSwingRightHeavy 1.49/2 |
| Skeleton_Incandescent_Mage | Skeleton_Incandescent_Mage | 0.9 x 1.0 x 1.9 | 4/4 | 1.167 | CastHurlCharging 0.12/1 |
| Skeleton_Knight | Skeleton_Knight | 0.8 x 1.2 x 1.9 | 4/4 | 1.167 | SwingLeft 0.22/0.4, SwingRight 0.21/0.4, SwingDown 0.23/0.42 |
| Skeleton_Pirate_Captain | Skeleton_Pirate_Captain | 0.8 x 1.2 x 2.2 | 4/4 | 1.167 | SwingLeft 0.22/0.4, SwingRight 0.21/0.4, SwingDown 0.23/0.42 |
| Skeleton_Pirate_Gunner | Skeleton_Pirate_Gunner | 1.1 x 0.9 x 2.0 | 4/4 | 1.167 | ShootFlintlock 0.60/2.3 |
| Skeleton_Pirate_Striker | Skeleton_Pirate_Striker | 0.8 x 1.2 x 2.1 | 4/4 | 1.167 | SwingLeft 0.22/0.4, SwingRight 0.21/0.4, SwingDown 0.23/0.42 |
| Skeleton_Ranger | Skeleton_Ranger | 1.1 x 1.0 x 2.0 | 4/4 | 1.167 | Shoot 0.03/0.17 |
| Skeleton_Sand_Archer | Skeleton_Sand_Archer | 1.0 x 1.1 x 2.0 | 4/4 | 1.167 | Shoot 1.08/1.2 |
| Skeleton_Sand_Archmage | Skeleton_Sand_Archmage | 1.0 x 1.4 x 2.3 | 4/4 | 1.167 | CastSummon 1.25/1.5 |
| Skeleton_Sand_Assassin | Skeleton_Sand_Assassin | 0.8 x 1.2 x 2.1 | 4/4 | 1.167 | SwingLeft 0.16/0.28, SwingLeftRight 0.21/0.49, SwingRightLeft 0.35/0.49, StabLeftRight 0.21/0.49, StabRightLeft 0.35/0.49 |
| Skeleton_Sand_Guard | Skeleton_Sand_Guard | 0.7 x 1.2 x 1.9 | 4/4 | 1.167 | SwingLeft 0.21/0.4, SwingRight 0.21/0.4, SwingDown 0.23/0.42 |
| Skeleton_Sand_Mage | Skeleton_Sand_Mage | 0.8 x 1.0 x 1.9 | 4/4 | 1.167 | CastHurlCharging 0.12/1 |
| Skeleton_Sand_Ranger | Skeleton_Sand_Ranger | 1.1 x 1.0 x 2.0 | 4/4 | 1.167 | Shoot 0.03/0.17 |
| Skeleton_Sand_Scout | Skeleton_Sand_Scout | 0.9 x 1.1 x 1.8 | 4/4 | 1.167 | Shoot 0.15/1.2 |
| Skeleton_Sand_Soldier | Skeleton_Sand_Soldier | 0.8 x 1.0 x 1.8 | 4/4 | 1.167 | SwingLeft 0.14/0.28, SwingLeft 0.31/0.56, SwingRight 0.31/0.56, SwingUpLeft 0.33/0.56, Stab 0.33/0.56 |
| Skeleton_Scout | Skeleton_Scout | 1.0 x 1.1 x 2.0 | 4/4 | 1.167 | Shoot 0.15/1.2 |
| Skeleton_Soldier | Skeleton_Soldier | 0.7 x 1.2 x 1.8 | 4/4 | 1.167 | SwingLeft 0.31/0.56, SwingRight 0.29/0.56, SwingDown 0.31/0.56, SwingUpLeft 0.33/0.56 |
| Skeleton_Burnt_Praetorian | Skeleton_Burnt_Praetorian | 1.5 x 3.0 x 3.9 | 2/0 | 1.5 | SummonAbility 1.50/3, SwingLeft 0.14/0.28, SwingLeft 0.21/0.4, SwingRight 0.21/0.4, SwingDown 0.23/0.42 |
| Skeleton_Elite | Skeleton_Elite | 3.6 x 3.2 x 3.8 | 2/0 | 1.5 | GuardPrepare 0.10/1.2, GuardEnd 0.50/1.5, SwingLeft 0.88/2, SwingRight 0.90/2, DownstrikeCharging 1.20/1.5 |
| Skeleton_Incandescent_Head | Skeleton_Incandescent_Head | 1.0 x 0.8 x 1.3 | 1/0 | 0.833 | SporeGas 0.45/1 |
| Werewolf | Werewolf | 3.1 x 2.9 x 3.0 | 3/0 | 2.167 | Grab 0.53/1 |
| Wraith | Wraith | 2.2 x 1.9 x 3.1 | 4/0 | 0.667 | SpinSwingLeft 0.49/1, SpinSwingRight 0.49/1, SpinSwingLeftHeavy 1.49/2, SpinSwingRightHeavy 1.49/2 |
| Zombie | Zombie | 1.0 x 1.0 x 1.9 | 4/4 | 0.5 | SwingLeft 0.23/0.5, SwingRight 0.27/0.5, SwingDouble 0.23/0.5, Bite 0.25/0.5 |
| Zombie_Burnt | Zombie_Burnt | 1.0 x 1.0 x 1.9 | 4/4 | 0.5 | SwingLeft 0.23/0.5, SwingRight 0.27/0.5, SwingDouble 0.23/0.5, Bite 0.25/0.5 |
| Zombie_Frost | Zombie_Frost | 1.0 x 1.0 x 1.9 | 4/4 | 0.5 | SwingLeft 0.23/0.5, SwingRight 0.27/0.5, SwingDouble 0.23/0.5, Bite 0.25/0.5 |
| Zombie_Sand | Zombie_Sand | 1.0 x 1.0 x 1.9 | 4/4 | 0.5 | SwingLeft 0.23/0.5, SwingRight 0.27/0.5, SwingDouble 0.23/0.5, Bite 0.25/0.5 |
| Zombie_Aberrant | Zombie_Aberrant | 2.3 x 3.2 x 2.7 | 3/0 | 2.5 | Bite 0.37/0.5 |
| Zombie_Aberrant_Big | Zombie_Aberrant_Big | 2.0 x 3.1 x 2.5 | 3/0 | 1.5 | Bite 0.37/0.5 |
| Zombie_Aberrant_Small | Zombie_Aberrant_Small | 1.3 x 1.0 x 1.9 | 4/4 | 0.5 | Bite 0.37/0.5 |
| Crawler_Void | Crawler_Void | 1.9 x 1.6 x 0.8 | 4/4 | 1.0 | ScratchLeft 0.32/0.67, ScratchRight 0.32/0.67, Bite 0.32/0.67 |
| Eye_Void | Eye_Void | 3.4 x 6.0 x 3.2 | 4/4 | 1.333 | Blast 0.50/0.67, Summon 0.42/1 |
| Spawn_Void | Void_Spawn | 2.4 x 2.3 x 3.4 | 4/4 | 1.167 | SwingRight 0.14/0.28, SwingLeftHeavy 1.12/2, SwingRightHeavy 1.15/2, SwingDownHeavy 0.54/1 |
| Bear_Voidtaken_Tentacle | Bear_Voidtaken_Tentacle | 1.1 x 1.5 x 2.3 | 4/4 | 1.5 | Bite 0.67/1.5, BiteLeft 0.68/1.5, BiteRight 0.68/1.5 |
| Bear_Voidtaken_Tentacle_Model | - | 1.1 x 1.5 x 2.3 | 4/4 | 1.5 | Bite 0.67/1.5, BiteLeft 0.68/1.5, BiteRight 0.68/1.5 |
| Void_Tentacle | Void_Tentacle | 1.7 x 2.2 x 3.5 | 4/4 | 1.5 | GuardIn 0.90/1, GuardOut 0.20/1, Bite 0.67/1.5, BiteLeft 0.68/1.5, BiteRight 0.68/1.5 |
| Antelope | Antelope | 1.9 x 1.3 x 2.7 | 2/0 | 1.0 | Kick 0.13/0.5 |
| Model_Deer_Stag | Deer_Stag | 1.7 x 1.5 x 2.4 | 1/0 | 1.0 | RamImpact 0.10/0.5 |
| Moose_Bull | Moose_Bull | 3.5 x 2.2 x 2.7 | 1/0 | 1.5 | Kick 0.13/0.5 |
| Moose_Cow | Moose_Cow | 3.3 x 1.0 x 2.2 | 1/0 | 1.5 | Kick 0.13/0.5 |
| Mosshorn | Mosshorn | 3.3 x 2.7 x 2.4 | 1/0 | 1.0 | Bite 0.40/0.67 |
| Mosshorn_Plain | Mosshorn_Plain | 3.3 x 2.7 x 2.4 | 1/0 | 1.0 | Bite 0.40/0.67 |
