# Presentation: what to build, in order (Dec 16, 2026)

Each item: what, why (REPORT finding), rule, keys, measure, proof, risk. Work: S under a session, M one session.

**Ground rules for every item**
- Timings change in the Motion tab first, then in `actions.json`. `BarTest` holds them.
- Each item sits behind a key, with today's behaviour one key away (the night's default 2).
- Anything the client renders and Angel has not seen is staged, not installed (the night's default 1).
- A boot proves that assets load and that classes and packets resolve. Only his eyes prove a look.

Our numbers are read from `src/main/resources/rpg/actions.json` (`minWindup` 300 ms, `dash` 500, `tint` 267,
`flash` 100, stops 0/66/100/133 ms by weight, `cameraReturn` 400) and the Motion tab (an enemy move 2.5 s; a
Signature 5.5 s the first time in a fight, 3 s after).

---

## 2. The ten upgrades, ranked by what a player feels against the work

### 1. The die gets a body: a sprite that tumbles in the HUD (M)
- **Why.** REPORT §2. The d20 is the heart of the rules and today it is text. Angel's answer of Nov 29 was "it
  tumbles in the wind-up and lands with the hit". A `Sprite` has already run in a HUD in his game (fishing).
- **Rule.** Every roll shows its die beside the move's ribbon. It tumbles from the action's start and lands at
  `max(windup/2, 250 ms)`. The reading word still lands over the target with the hit. §3 has the full staging.
- **Keys.** In `actions.json`, `dice`:

  | Key | Start | What it is |
  |---|---|---|
  | `tumbleFrames` | 8 | frames of the tumble |
  | `fps` | 32 | so the tumble lasts 250 ms |
  | `settleFrames` | 3 | a small bounce on landing |
  | `pairFade` | 66 | ms before the second die of two goes grey |
  | `d4Lag` | 200 | ms after the d20 lands that a d4 lands |
  | `flipFrames` | 8 | the turn-over, 266 ms |
  | `bigOn` | `["nat20", "flip", "signature"]` | when the large die is used |
  | `small` | 48 | px, the ordinary die on a 1080 px picture |
  | `large` | 96 | px, the large die |

- **Generated.** A new `design/render/dice_sprite.py`, painted with `brush3.py` at the kit's density:
  - a d20 seen from an eye 30° down, 8 tumble frames and 3 settle frames;
  - 20 landed faces, each in four finishes: plain, crit gold, graze amber, miss grey;
  - a crack overlay for a natural 1, a burst sheet for a natural 20, a d4 sheet, and the 8-frame turn-over;
  - all written into `kit.json` by `kit3.py`.

  The face number is painted into the picture. Live text stays for the "needs 12" beside it.
- **Measured.** A test: in every cue list of `cues 1000`, the die's PANEL cue lands at least 50 ms before the
  hit's HOLD.
- **Proof.** `UiMarkupTest` against the game's command builder, and `hud_proof.py` scenes for each case. Boot. His
  eyes: the tumble's speed and its size at 1440 px.
- **Risk.** A sprite starts from frame 0 when the HUD is built (fishing notes), so a restart may need the element
  re-sent. Treat that as unknown and use check 11 first. Changing the texture of a live Sprite is untried.

### 2. The camera moves on the client: eased camera sequences (M)
- **Why.** REPORT §1. A camera stepped 30 times a second cannot ease, punch or cut cleanly.
- **Rule.** A push, a follow, a return, a punch and a Signature's cut each play as a `CameraSequenceBuilder` track
  sent to each player in the fight. The overview stays a server camera while anyone chooses.
- **Starting numbers** (in `stage.json`, `sequence`):

  | Move | Keyframes | Length | Easing |
  |---|---|---|---|
  | push | 1, 6% closer | the wind-up | `CubicOut` |
  | follow | 1, `keyframeLookingAt` the target | the travel | `SineInOut` |
  | punch on a crit | FOV −4°, then back | 60 ms, then 200 ms | `ExpoOut`, then `QuadOut` |
  | punch on a kill | FOV −6°, then back | 60 ms, then 200 ms | `ExpoOut`, then `QuadOut` |
  | return | 1 | 400 ms (`cameraReturn`) | `CubicInOut` |

  - Flags: `ReturnToGameplayCameraOnEnd` off; `LockInput` on only during a Signature.
  - Key `camera.mode`: `steps` (today) or `sequence`.
- **Generated.** Nothing new. `Stage` already works out the spots, and a new `SequenceCue` world class turns them
  into keyframes. `Stage` stays free of Hytale.
- **Measured.** A unit test builds every action's track with the real builder (it is plain Java in the server jar)
  and checks:
  - the lengths add up to the cue's;
  - no keyframe is more than 8 blocks from the stage.
- **Proof.** Boot, plus a new `/rpg check 21 seq` that plays the five moves in turn. Only his eyes can show:
  - that it plays over the battle camera and hands back without a jump;
  - that the time stop freezes it;
  - that the cursor survives.
- **Risk.** If the time stop does not freeze it, a hit's stop runs under a moving camera. Then a punch is sent only
  after the stop ends (`stopAfter` plus the stop). If it fights the server camera, keep `steps`.

### 3. The last blow: a slow fall and a freeze (S)
- **Why.** REPORT §3, Expedition 33. Quarter-speed time was already tried in his game and works.
- **Rule.** When a blow wins the fight:
  - its kill stop (133 ms) is followed by time at a quarter speed for 400 ms, for that player alone;
  - the camera pushes 8% toward the one that falls (`ExpoOut`, 600 ms);
  - a title "Victory" shows when the fall ends (`EventTitleStyle.Major`, fade in 0.2, hold 1.2, fade out 0.4);
  - a boss's fall also gets a 300 ms freeze at the fall's end.
- **Keys** (`actions.json`, `ending`): `slow` 0.25, `slowMs` 400, `push` 0.08, `bossFreeze` 300, `title` true.
- **Proof.** Boot. His eyes, once with each kind of fall.
- **Risk.** Time dilation also scales NPC cooldowns (Update 8); one-player, but watch co-op.

### 4. Anticipation and the answer: held wind-ups, faster releases, hurt by weight (M)
- **Why.** REPORT §3. In Dark Souls 3 the signal plus the attack last at least 340 ms. Our enemy wind-ups are at
  the 300 ms floor, with no held pose and one hurt clip for every weight.
- **Rule.**
  - A wind-up is a rise and a held pose. The held pose is 35% of the wind-up and at least 120 ms.
  - An enemy's shown move has a wind-up of at least 400 ms. The enemy template's `settle` of 660 gives up the
    100 ms, so the move stays at 2.5 s.
  - A heavy hit or a crit plays the unit's heavy hurt clip where it has one. A light hit plays `Hurt`.
  - A melee attacker holds its end pose for 240 ms before it goes home.
- **Keys and data.**
  - `actions.json`: `holdShare` 0.35, `holdMin` 120, `enemyMinWindup` 400, `endPose` 240.
  - `clips.json`: a new role `hurt-heavy`, and a set of our own for each unit, `Rpg_<Unit>_Timed`. Its entries
    name Hytale's own clip files with `speed` (the held pose at 0.12) and `blendingDuration` (0.05 for a snapped
    release).
- **Generated.** A new `tools/timed_sets.py` writes the sets from `clips.json` and the clip paths read in
  Assets.zip. Check the clip names with `game_names.py`.
- **Measured.** `BarTest`: every wind-up is at least its floor and has its hold. `pace` shows how a fight's length
  moves (expected: none for enemies, under 0.1 s per party action).
- **Proof.** Boot: the sets load, and the heavy hurt names exist in 0.8.1. His eyes: whether a held pose reads, or
  looks frozen.
- **Risk.** A set of ours on a Hytale creature is untried (check 13's open row). Run check 13 first.

### 5. The target and the threat are outlined in the world (S)
- **Why.** REPORT §4. Today only a ring on the ground marks a target. Plates are nameplates and can be coloured.
- **Rule.**
  - While a skill is picked, its targets are outlined in the party's gold.
  - When an enemy's shown move fires, that enemy is outlined in red for 300 ms, with a progressive highlight.
  - Plates take a colour for one state at a time: Ember while it Burns, Sky while it is Chilled, Rose while it is
    Staggered, Teal while it is shielded, LegendaryGold for an elite, Red while its shown move is aimed at a
    player's hero.
- **Keys.** `look.json`, `outline`: `target`, `threat`; `plateColour` by keyword.
- **Generated.** Two ModelVFX assets, `Rpg_Outline_Target` and `Rpg_Outline_Threat`, each carried by an entity
  effect, written by the script that writes `Rpg_Flash`. Read the fields' defaults on docs.hytale.com/assets
  first, and try three thicknesses.
- **Proof.** Boot (the assets load). His eyes: readable by day and by night, and it does not fight the white
  flash.
- **Risk.** An entity's outline and the flash may both be ModelVFX and replace each other. Try them together.

### 6. The boss has the game's boss bar and a phase beat (S)
- **Why.** REPORT §4. Today a boss looks like an elite with a bigger number.
- **Rule.**
  - The mini-boss and the boss show Hytale's boss bar: their name, their health as `Progress`, and `hardMode` on
    act 3.
  - When the boss first falls under half its health, a 1.6 s beat plays after the blow's answer: a title
    (`Major`, its name and a line of our own), a Roar or Enraged clip, and the music state for a boss.
- **Keys and names.** `stage.json` `boss`: `phaseAt` 0.5, `phaseMs` 1600. `UpdateBossBar`, with
  `HudComponent.BossBar` shown during the fight.
- **Proof.** His eyes. The bar needs `HudComponent.BossBar` left visible while we hide the game's HUD.

### 7. Statuses wear models (M)
- **Why.** REPORT §4. "Something left behind" (point 3 of the bar) is particles and a tint today.
- **Rule.** A keyword's entity effect carries `ModelAttachments`, and ends with the status:
  - Chill: a frost crust on the head and the back.
  - Earth Armor and Bastion: stone plates.
  - Taunt: a banner over the Tank.
  - Stagger: three stars in orbit.
  - Burn stays as particles. Its loop is stopped by `CancelParticleSystems` when the keyword goes off.
- **Generated.** `prop3.py` builds the attachments at 32 px a unit, in cubes, at most 40 nodes each.
  `tools/fx_rpg.py` writes the effects.
- **Proof.** Boot (the assets load and validate). His eyes: an attachment on Hytale's skeleton is untried, and
  the bone names must be read from each model.

### 8. Smears (M)
- **Why.** REPORT §4 and the principles: a fast arc needs a shape, and a bolt's head must lead.
- **Rule.** A claw, a blade or a shield blow leaves a `Trail` arc for 120 ms on the swing. A bolt model carries a
  `trails` entry in its element's colour.
- **Generated.** Trail assets `Rpg_Trail_<Element>` from `fx_rpg.py`, three widths.
- **Proof.** Boot. His eyes.
- **Risk.** On Hytale's own creatures a trail needs a model asset of ours that names theirs. Start with the bolts
  and our props.

### 9. The floor answers (S)
- **Why.** REPORT §4: the stage is blocks, and blocks can crack.
- **Rule.**
  - Under the target of a heavy blow, a crit or a kill, its block cracks for each player in the fight:
    `UpdateBlockDamage` with damage 0.3, 0.6 or 0.9.
  - Cracks clear when the fight ends.
  - The Tank's Slam and the Warrior's Execute always crack.
- **Keys.** `actions.json` `weights.<w>.crack`.
- **Proof.** His eyes.
- **Risk.** Damage may need resetting; try on a copy of the arena floor.

### 10. The room for a boss (M)
On a boss stage, for the fight's players only: a weather override (an overcast index read in Assets.zip, 3 s
transition), the low sun of checks 10 and 14, a bloom swell on a Signature (`UpdatePostFxSettings` up a third for
600 ms) and the boss music state. Proof: his eyes. Risk: weather or bloom may wash out the flash and tints.

---

## 3. Staging the d20

Today the die is on the ribbon from half the wind-up, and the word lands over the target with the hit. Keep that
order: the result is read before the move arrives, as Angel's ladder asks. The sprite (item 1) gives it a body.

### Timings, a caster's Strike (wind-up 300 ms)

| ms | Beat |
|---|---|
| 0 | The die appears beside the ribbon, small (48 px). Live text beside it: "needs 12" |
| 0 to 250 | Tumble: 8 frames, its sound a short wooden rattle, quiet (Baldur's Gate 3: the dice sound must not cover the blow) |
| 250 | Lands on its face. 3 settle frames (94 ms). The face takes its finish by reading |
| 250 to the hit | The die rests. "needs 12" turns green (it met the number) or grey (it did not), with a mark as well as the colour |
| the hit | The word over the target ("Hit 14") |
| the action's end | The die fades in 3 steps |

### Each case

| Case | On screen | Sound | Extra time |
|---|---|---|---|
| Hit | White face, a pop of 2 frames | A click | none |
| Graze (short by `GRAZE` or less) | Amber face, a hairline crack. The word "Graze 9" in amber | A dull tick | none |
| Miss | Grey face; the die sinks 2 frames | none | none |
| Crit (the crit face or more) | Gold edge, a gold glint of 4 frames | A bright chime | none; the hit's weight is a crit's already |
| Natural 20 | The large die (96 px). The burst sheet (8 frames, 266 ms). A stamp "20" over the target with the hit | A crack and a chime | +33 ms to the hit's stop: a crit's 100 ms becomes 133, a kill's length |
| Natural 1 | Grey, a crack across it; the roller plays `dazed` for 300 ms if it has the clip | A thud | inside the recoil |
| Advantage (two dice, keep the higher) | Two dice tumble together. At landing the kept one stays bright and the other goes grey 66 ms later. A tag names the reason: "Pack", "Wild swings" | Two rattles | none |
| Disadvantage | The same, keeping the lower. Tags: "Guarded", "Staggered", "Front rank" | | none |
| Both cancel | One die. Both tags show, struck through | | none |
| A small die (d4) | A d4 lands 200 ms after the d20, beside it, "+3" or "−2". Then the total: "15 − 2 = 13" | A tick | none if the wind-up is 450 ms or more; otherwise it lands with the travel |
| A flip offered | The fight waits after the order, as built. The die lies landed, and beside it a ghost of the other face, "21 − f", painted at half strength | | the wait for the answer |
| A flip taken | The turn-over plays (8 frames, 266 ms) to the face 21 − f. The plate's flip chip counts down. Then the move plays | A coin's turn | 266 ms, inside the wait |
| Sidestep | The word "Sidestep 16" and the 200 ms step | | as built |
| One roll on several targets | One die. Each target's word lands with its own hit | | none |
| An enemy's roll | The same die, on the enemy's side of the ribbon. It is never the large die | | none |

**Rules for size, after Baldur's Gate 3:**
- The large die is used only on a natural 20, a flip and a Signature.
- In calm mode the burst and the pop go. The faces and the words stay.

---

## 4. Signature moments

Each Signature stays inside the Motion tab's budget: up to 5.5 s the first time in a fight and 3 s after. Its
second play drops the camera's cut and the title. Every beat uses items 1 to 9.

### Mage, Inferno (every enemy, Burn for sure; `skills.json`, mult 1.6)

| ms | Beat |
|---|---|
| 0 | Camera cut to a low view of the Mage (item 2). Title "Inferno" (`Major`, 1.2 s). Bloom swell |
| 0 to 900 | `CastSummonCharging`, slowed so its last 300 ms are a held pose. Embers drawn in to the staff |
| 900 | `CastSummonCharged`. A burst at the staff. The large die lands (one roll for everyone) |
| 1100 to 1900 | The camera moves along the enemy rank. Columns of fire rise left to right. Hits at 1300, then every 150 ms, each at its weight |
| 1900 to 3000 | Flames stay on each unit. Floor cracks under each |
| 3000 to 4200 | Settle, and the camera returns |

### Warrior, Execute (one target; mult 3.2)

| ms | Beat |
|---|---|
| 0 | Camera behind the Warrior. FOV narrows 4° (`QuadIn`) |
| 0 to 700 | Draws back. The last 300 ms are a held pose. The large die lands at 350 |
| 700 to 1200 | The run in (`dash`, 500) |
| 1200 | The hit, never lighter than heavy. A trail arc. A crack of 0.9. FOV punch +6° |
| 1200 to 1440 | The end pose is held 240 ms, while the target is shoved (or falls: item 3 if it ends the fight) |
| 1440 to 2900 | Home, and settle |

### Healer, Revival (raises the fallen; not rolled)

| ms | Beat |
|---|---|
| 0 to 800 | The camera tilts up. Hands rise. A beam (`BeamComponent`) from the Healer to each fallen ally |
| 800 to 1600 | Each fallen ally plays `up`, 200 ms apart. Its plate's colour clears. Its health bar fills with the effect texture |
| 1600 to 2600 | A ring of light on the ground. A rising chord |
| 2600 to 3600 | Settle |

### Tank, Bastion (allies take half for a turn)

| ms | Beat |
|---|---|
| 0 to 600 | `GuardBash`. The camera pushes in low. A crack under the Tank |
| 600 to 1200 | Stone plates attach to each ally, left to right, 150 ms apart, with a thud each (item 7) |
| 1200 to 2000 | The allies are outlined in Sky. Their plates turn Teal |
| 2000 to 3000 | Settle. The plates stay through the turn |

### A boss's shown move: the Chieftain's Crush (mult 2.0)

**When it is shown, a turn ahead:**
- The Chieftain's plate turns Red.
- A ground mark appears under the target.
- The ribbon says "Crush → Kira", and under it, "Guard halves it". That is the rules' own answer, shown as Sea of
  Stars shows its locks.

**When it fires:**

| ms | Beat |
|---|---|
| 0 to 300 | A horn. The red outline flares |
| 300 to 1100 | Wind-up of 800 ms: the Roar, re-timed, then 300 ms held. Dust. The camera pulls out so both are seen. The die lands at 700 |
| 1100 to 1600 | The run in |
| 1600 | The hit, at least heavy. A crack of 0.9 |
| 1600 to 2100 | Recoil |
| 2100 to 3000 | Settle |

A boss's shown move gets a 3.0 s budget, not 2.5. That is a new row in the Motion tab's table, proposed here.

---

## 5. The least a new thing needs to read in the game (the Dec 12 quick pass)

### A new class
1. In `clips.json`, a role for each of `windup`, `attack` or `cast`, `release`, `hurt`, `guard`, `down` and
   `drink`, taken from the Staff, Spellbook, Sword, Shield or Default sets (motion tab, Clips). Read each name with
   `game_names.py`.
2. In `actions.json`, a template for each skill: `strike`, `bolt` or a skill template. The Signature gets its own
   entry, inside 5.5 s and 3 s.
3. An element for each damaging skill, from the four that exist. That alone gives a flash colour, a land prop and
   a bolt.
4. A plate colour (`NameColor`), so the class can be told apart from the others in co-op.
5. A kit cell for each skill, painted by `kit3.py` with a stand-in picture from the class's element.
6. Its Signature row in §4's form: four beats, one camera move, one title.
7. Run `BarTest` and `UiMarkupTest`, then `cues 50` for the class's party. Boot.

### A new status
1. A colour, a shape and a sound (the motion tab's Keywords table). It may not be told by colour alone.
2. An entity effect: a tint (top and bottom), and either particles or one attachment of at most 40 nodes.
3. A plate colour, and a word over the unit when it lands, and again when it ends.
4. Something on the ground: a ring or patch of particles that lies flat (`soft=False`, normal blending, as the
   fishing notes say).
5. Its loop stops when the status goes (`CancelParticleSystems`).
6. `LookTest` passes. Boot.

### A new element
1. A colour ramp of seven colours for `fx_rpg.py` `Levels`, with no pure black or white.
2. A flash colour (`look.json` `flash` and the tint), a bolt model from `Server/Models/Projectiles` (read in
   Assets.zip) or our own, and a land prop, as a trial first.
3. A trail (item 8) and a hit sound read in Assets.zip.
4. A plate colour for its status, if it has one.
5. `fx_rpg.py ink <name>` passes. Then the trial goes into `look.json`.

---

## 6. For Angel's eyes: a ten-minute list in the game

By day, then once at night. Checks marked new are this spec's to build.

1. `/rpg check 18 weights`: do the four weights feel different? And the flash: full white, or the softer trial?
   (already built)
2. `/rpg check 21 seq` (new): does an eased push and return look smooth, and does it hand back without a jump?
   During a crit's stop, does the camera stop too?
3. `/rpg check 22 die` (new): is the tumbling die the right size and speed at 1440 px? Natural 20, flip,
   advantage: can each be told at a glance?
4. `/rpg check 13` (proposed Nov 30, never run): a Howl at half speed, and a held pose. Does the held wind-up read
   as a threat, or as a freeze?
5. `/rpg check 23 outline` (new): the target's gold outline and the threat's red one. Readable by night? Does it
   fight the flash?
6. `/rpg check 24 boss` (new): the boss bar and the phase title. Is the bar in the way of the ribbon?
7. `/rpg check 25 status` (new): a frost crust and stone plates on a wolf and a trork. Do they sit on the right
   bones?
8. `/rpg check 26 floor` (new): a crack under a heavy hit. Does it clear afterwards?
9. Win one fight with `/rpg fight`: is the slow fall on the last blow too long or just right?
10. Night: are the Burn and Chill colours, and the plate colours, still readable?
