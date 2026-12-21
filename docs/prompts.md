# Prompts for the code steps

Copied from the design doc on 2026-11-29. Run them in order. P1 and P2 are done. P3 is eight steps (the doc's P3 tab,
`docs/design/p3-plan.md`); a step's prompt is written when the step before it has been played.

## P1 (done)

As built, for whoever writes P2: the fight is `dev.fragment.rpg.rules.Fight`, driven by `advance()`, `sip()` and
`act(Order)`, and it tells a `FightLog` everything in order (`docs/tech-notes.md`, "The rules in Java"). P2's StagePlayer
is a `FightLog`. The simulated player and the simulator are under `src/test`. The prompt, as it was given:

```
P1: the turn rules (milestone 0)

New plugin FragmentRPG (dev.fragment.rpg), Java 25 and Maven, in its own repository, apart
from the lane engine, the forge and the fishing plugin. This step has no Hytale in it.

1. Port rules_v0.py as it stands (rules v0.3, the file's defaults; leave its v0, v01 and
   v02 presets out) to plain Java under dev.fragment.rpg.rules: Rng (SplitMix64), Stats
   (the formulas), Unit, Skill, Fight (order, upkeep, actions, the quick potion, attack,
   keywords), Intent (enemy moves and targets), Run (27 stages, camps and events, bought
   potions, checkpoints, two fails, difficulty tiers). Keep every constant of K in one
   Rules class, with a rules.json default, so a number changes without a new jar.
2. No class under rules imports com.hypixel. Skills, classes and creatures are data files
   (skills.json, classes.json, creatures.json), read the way the lane engine's PackData
   reads plants.json.
3. Port the simulated player (choose_action, its slips, and the drinking between fights)
   as a test helper, not as game code. Its slip draws come from the fight's own Rng, in
   the order the rules tab gives.
4. JUnit:
   a. the formulas, against the tables in the design doc's Rules v0 tab;
   b. for seeds 1 to 50, the Java fight's log equals `python3 rules_v0.py trace N` line
      for line (commit the Python logs as fixtures);
   c. 1,000 runs for each of the four test parties land within 3 points of the tab's
      clear rates.
5. A RulesSim main that prints the tab's two tables and its tier table.

Do not tune numbers in this step. If the port and the model disagree, the model is right
until the design doc says otherwise. Same order of floating-point operations as the model;
round with floor(x + 0.5).
```

## P2 (done: built and played, Nov 29)

Built on Nov 29 by Opus, points 1 to 8 (build log, "P2's world side"), booted cleanly on the real server, and played
the same evening in three sessions (0.1.0 to 0.1.2): the eight checks, then three fights. The checks' results are in the
Motion tab ("Checks to run"), and Angel's picks from them in its timings. P3 (the same fight, finished) is written from
them next. Changed on Nov 29 before that: the plain half of point 4 and its tests were built first
(`dev.fragment.rpg.stage`), so the world side moved to `dev.fragment.rpg.world` and point 4 became the mapping from
cues to the engine. The prompt as given:

```
P2: one fight in the world, and the eight checks (milestone 1)

Needs the game on the PC. The 16 creatures are Hytale's own models, the ones the Horde pack
names (packs/HytalePvZ_Horde/PvZ/zombies.json in the modding repo). No new art in this step:
it proves the routes the design doc's Motion tab depends on.

Built already, and not to be changed here: dev.fragment.rpg.rules (the fight, driven by
advance(), sip() and act(Order)) and dev.fragment.rpg.stage (StagePlayer listens to the
fight and writes a Segment of timed Cues for each stretch between two orders, from
rpg/actions.json). Neither imports com.hypixel, and a test keeps it so. docs/tech-notes.md
has both. `mvn -q test-compile exec:java -Dexec.args="cues 1"` prints a whole fight as cues.

1. The battle stage's world side (dev.fragment.rpg.world): a flat arena set up in front of
   the player, as the forge sets up its bench. Seats in two rows a side, four blocks between
   the sides (stage.json: seat offsets, camera spots). Units are NPCs that are never saved,
   held and moved by the plugin: copy the lane engine's AbilityRunner (hold, move, play a
   clip on the Action slot) and its Model key, not its lane logic.
2. One battle camera for the whole fight: copy the forge's ForgeCamera (set spot, glide
   speeds, cursor shown, mouse motion sent, the launch in front of the eyes) and its
   ForgeHands. Shots as data: overview, push, pull, follow, return, and the jolt as two
   updates a tick apart.
3. Input: Hytale's hotbar holds one item per skill (slots 1 to 6) and Guard, Signature
   and Potion (7 to 9). Copy the lane engine's hotbar swap and PlayerGuard, so the
   player's own items come back, also after a crash. A left-click on a unit aims and
   confirms, a right-click repeats the last order (Fight.lastOrder, if Fight.problem says
   it is still allowed); read press and release as the forge does.
4. Playing a Segment: a scheduler that runs its cues tick by tick (30 a second), and one
   small class for each kind of cue that does it in the engine: CAMERA, CLIP, MOVE, EFFECT,
   TINT, SOUND, NUMBER, HOLD, MARK, PLATE, PANEL (Cue's comment lists what each can say).
   A cue names a role, never a file. clips.json maps a role (windup, attack, cast, release,
   hurt, hurt-burn, guard, down, up, drink, dazed) to a clip for each creature and for the
   heroes' weapon sets; docs/tech-notes.md has the clip names read from the game. Effects
   and sounds use Hytale's own for now, by role and element, with the asset a cue names
   taking their place when actions.json gives one. After advance() returns, take() the
   segment, play it, and only then open the waiting member's input. A player with motion
   reduced does not get the cues for which Cue.motion() is true.
5. Panels: one custom HUD of flat-colour boxes, no textures yet: turn strip, corner panel,
   hero panel, skill bar and card, moved and filled in five steps as the fishing plugin's
   CatchCard is. Hytale's own HUD is hidden for the fight and put back after, also on quit.
6. The Motion tab's eight checks as commands. Each writes its result to the server log as
   one line starting [FragmentRPG check N]:
   /rpg check 1  list the animation sets of those 16 models, then play
                 Attack, Hurt and Death in turn on a held creature in front of the player
   /rpg check 2  kill a held creature three ways: held, let go a tick earlier, with a
                 clip of our own
   /rpg check 3  move a held creature 4 blocks in 5 ticks: straight, in an arc, by knockback
   /rpg check 4  unit plates two ways on the seven seats: nameplate text, and HUD boxes
                 placed from the camera's spot (log a click's screen point to fit the scale)
   /rpg check 5  a tint for 2, 4 and 8 ticks through an entity effect of our own
   /rpg check 6  list the item-animation sets a player can play, then play a named one
   /rpg check 7  log the time from a hotbar key to the server knowing the slot
   /rpg check 8  update seven plates, the bar and the strip every tick for 30 s and log
                 the tick times (run it with two players)
7. A fight that can be won and lost: /rpg fight starts a mage and a bear against a wolf,
   a skeleton archer and a trork warrior at level 3 from the rules' data, with Strike,
   Fireball, Frost Bolt, Guard and the potion. /rpg stop ends it and puts everything back.
8. From the first day: the fishing plugin's tools/check runner, Quiet and Compat. The
   rules' and the stage player's tests stay green (mvn -q test): they hold the Java rules
   to the model and every action's cue list to the Motion tab's bar. Add JUnit for the
   scheduler (a segment's cues fire on the right ticks, in order). Never guess an API
   name: javap on the server jar first, and note each verified name in docs/tech-notes.md
   with the version it was read from.

Ends with the validation boot and a play session. The owner runs the eight checks, and
their log lines go into the Motion tab's table before P3 (the same fight, finished) is
written.
```

## P3 (the same fight, finished): eight steps

The gap, the engine's levers, the rules of the bar and each step's "done when": `docs/design/p3-plan.md`. Fable leads a
step with a mock and the assets; the code is built from the step's prompt here.

| Step | In short | Prompt |
|---|---|---|
| P3.0 | Six faults: **built and played Nov 30 (0.1.5)**; the hero's pose on a key press and the ice bolt mended in 0.1.6, unseen | Below, with what was built |
| P3.1 | Stage and lens: **built (0.1.6, 0.1.7), seen in the game Dec 4; 0.1.8 and 0.1.9 mend what the looks found; 0.1.9 is installed and seen** | Below, with what was built |
| P3.2 | Interface kit, look A: **built Nov 30 (0.1.3, 0.1.4), plates docked**; its "over" half and check 12 follow P3.1 | Below, with what was built |
| P3.3 | Hit feel. **The ice impact, the claw swipe and the bite land in the fight as props (0.1.17 to 0.1.20, seen); a hit has four weights, a flash and a real stop (0.1.21 to 0.1.25, installed and seen, waiting on Angel's eyes and ears); the four hits of Dec 6 are in the fight since 0.1.27 (installed and played; a hit stands over the middle of a unit's box); he likes the fire burst and turned the arcane hit's drawing down, and 0.1.28 draws it again as one motion (Dec 9, installed and played)** | Below: each build's prompt and what it did |
| P3.4 | The party's moves. **Next; its first slice is the bolt** | Below, last: "P3.4, first slice" |
| P3.5 | The enemies' moves | After P3.4 |
| P3.6 | Sound and music | Alongside P3.4 and P3.5 |
| P3.7 | Flow | Last |

### P3.0: six faults (built Nov 30 as 0.1.5 by Fable, and played)

What was built and what the game showed: `docs/tech-notes.md`, "The six faults: P3.0 as built and played". Left for a
look in the game: the hero staying down across a key press (0.1.6) and the ice bolt's colour (0.1.6). The prompt as it
was written:

```
Read docs/design/p3-plan.md ("Faults found") and docs/tech-notes.md ("The third session", "Engine levers for P3").
Fix faults 1, 2, 4, 5, 6 and 7. No rule and no timing changes; mvn -q test stays green (128 or more). Never guess a
Hytale name: javap first, and note what you read in docs/tech-notes.md.

1. A seat over a hole. The Skeleton Archer stood one block down for two whole fights, only its head and shoulders
   showing: there was no block under its seat (Angel found it; Arena.grounded puts each unit on whatever ground is
   under its seat). Every seat must stand at the floor the player stands on: if the block under a seat is missing or
   a block stands in it, the fight does not start and says which seat (P3.1 will make a floor; this is the guard).
   Then the archer's Shot: check in the game that its windup and attack clips show now that it stands in sight, and
   give a Shot an arrow that flies (look.json has no travel effect for the plain element; pick a stand-in from the
   game's own files).
2. The hero stays upright at 0 health (seen in two fights). It must fall and stay down until it is revived or the
   fight ends, as the bear does (ClipCue.lieDown): find which of the player's sets holds a lying pose and why the
   present clips do not hold.
4. A shown name for a move by unit: a "names" map in look.json (unit, move, shown name), used by the banner, the
   plate's intent and the chat lines. The rules keep their names. Trork Warrior: Bite shows as Chop.
5. The strip's line is cleared when the fight ends, and never names a turn that is over.
6. No chat line at the start (the seed goes to the log; the card already tells the keys). The game's key hints are
   hidden for the length of the fight and given back after it, with whatever else the fight hides
   (HudComponent.InputBindings). Chat stays, for /rpg stop.
7. Frost Bolt: stand-ins that read as ice (white and pale blue, not green) for gather, travel and land, and a travel
   effect that moves from the caster to the target instead of a row that stands. Look at each candidate in the game
   before choosing: add /rpg check 9 <system> [scale], which plays a named particle system at the check's wolf, so
   P3.4 can use it too.

Then: a validation boot and a full boot on a copy of RPGTEST, the jar staged under a new name. Ask Angel before
installing. Log the session in docs/build-log.md with what each fault's cause turned out to be.
```

### P3.1: the stage and the lens (built as 0.1.6 and 0.1.7 by Fable; seen in the game Dec 4; mended in 0.1.8 and 0.1.9, installed)

What was built: `docs/tech-notes.md`, "The stage and the lens: P3.1 as built". It differs from this prompt in two
places, each because the prompt's own rule failed when it was worked out: the seats' depths do not alternate (a unit
further out and deeper is hidden behind the one before it; the formation is an echelon, the front unit deepest), and
the lens is the mock's 44, not 58. An attacker stands at its target's depth or deeper by what the eye needs, not
always 0.7, and the target's line steps back for it. Not done: the pictures from the game, a floor laid by the fight,
the hour, a check of the eye's line of sight. The first thing to do is look: `/rpg stage`, `/rpg stage solo`, a
fight; then the hour (`/rpg stage set light.hour <hour>`). The prompt as it was written:

```
Read docs/design/p3-plan.md (the gap's first row, "Measured", rule 6, P3.1's "done when") and docs/tech-notes.md
("Engine levers for P3", "A third fight"). design/render/stage3.py is the mock: seats in two arcs, 6.5 blocks between
the fronts, a camera across the lane. No rule changes, and no timing changes: a timing changes in the Motion tab
first. Never guess a Hytale name: javap, and note it.

1. The lens. BattleCamera sets ServerCameraSettings.baseFov (a Float; untried) from a new stage.json camera.fov.
   First value 58: the client's own 96 with the middle half of the picture kept, which is the proof Angel picked his
   look on. Find out what the number means before trusting it: /rpg check 10 stands two markers 4 blocks apart,
   10 blocks from the camera, at 96, 58 and 44 in turn, and logs where the server expects each on a 1920 by 1080
   screen for a vertical and for a horizontal reading; a screenshot says which is true. Note the answer.
2. Seats by footprint. Each creature in clips.json gets "long" and "tall" in blocks, read from its model's box in
   the game (the bear is about 3 long; do not guess). Battle works the seats out for the units that are there: the
   front unit of each side stands with its nose 3.25 from the middle; each next one stands behind the one before
   with 0.6 clear between footprints along the lane, on the other side of the lane's middle line (depths +0.9,
   -1.4, +2.1, -2.5, in that order; right is toward the camera). The party's order is by threat (classes.json),
   highest in front; the enemies' is the encounter's. The arena's middle is worked out from the hero's seat,
   wherever it falls, so the player still does not move. stage.json keeps every number.
3. Nobody covers anybody. From the camera, the lens and each unit's box the server can say how much of each unit
   another covers: Stage.covered(), plain maths with no Hytale in it. /rpg stage [party] [enemies] stands a fight's
   units at their seats under the battle camera without a fight and prints each unit's share shown and its height
   on a 1080p screen; /rpg stage set <key> <value> changes any number of stage.json at once; /rpg stage save prints
   the JSON to paste. Tune the camera's eye and target and the depths until, for the test fight (Mage, Bear against
   Wolf, Trork Warrior, Skeleton Archer) and for a full one (four against five), every unit is 90% shown or more
   and a unit at an enemy seat stands at least four fifths as tall as at the ally seat across from it. Start from
   the mock's camera: eye {f -1.5, r 12.6, u 3.5}, at {f -0.3, r 0.3, u 0.35}. If a low camera cannot do it for
   four against five, raise the eye before spreading the seats: say what you chose and why.
4. An attacker stops beside its target, never in front of it: a dash ends on the target's far side from the
   camera (0.7 block deeper), short of it by half of each one's length plus 0.3, and the attacker faces the target.
5. A cast's push and a hit's jolt keep the Motion tab's numbers at the client's lens and scale with ours (by
   tan(fov / 2) against tan(48 degrees)), so a push is the same share of the picture.
6. The fight's light (Angel, Nov 30: "maybe shadows"; docs/tech-notes.md, "Light, shadow and time"). At noon every
   shadow lies under its unit. /rpg check 14 <hour> gives the player alone an hour of the day, held still, the way
   the game's own trigger volumes do it (builtin.triggervolumes.effect.builtin.TimeEffect, its player-only mode:
   an UpdateEditorTimeOverride with paused true; read its bytecode for how the InstantData is made), and
   /rpg check 14 off clears it (ClearEditorTimeOverride). Try 7, 9, 16 and 17.5 on the stage with /rpg stage: which
   hour lays the units' shadows long across the floor toward the camera's side without putting their faces in the
   dark. Then, if the hour alone does not do it, the sun itself (ClientEffectWorldSettings.createSunSettingsPacket
   sent to that player: find out what heightPercentage and angleRadians mean, and whether the client honours them
   outside the editor). stage.json gets "light": {"hour": ..., "paused": true}; a fight sets it at its start and
   clears it at its end, and a player who was already under an override gets theirs back. Angel picks the hour from
   screenshots. Bloom (createPostFxSettingsPacket) is P3.3's, with the hit.
7. Tests: seats for one to four against one to five units of mixed sizes never overlap along the lane;
   Stage.covered() against three hand-worked cases; StagePlayerTest and BarTest unchanged.

Then the boots, a staged jar under a new name, and screenshots of /rpg stage for both fights at the chosen numbers
and hours. Ask Angel before installing. Log what baseFov turned out to mean and every number chosen.
```

### Check 13, before any move is built on a new clip (a stub: with P3.4)

```
Angel asked on Nov 30 for more animation than the creatures have (an acid breath, a boss's Last Rend).
docs/tech-notes.md, "More clips and parts for Hytale's own creatures", has the four ways and what each still needs
shown. One check shows it: /rpg check 13 <a|b|c|d> on a held Wolf_Black and a held Skeleton_Fighter.
a. A set of ours, Server/Item/Animations/NPC/FragmentRPG/FragmentRPG_Wolf.json, whose "HowlSlow" names Hytale's
   own Howl clip file (the path in the wolf's model asset, read in place) with Speed 0.5: played with
   AnimationUtils.playAnimation(ref, AnimationSlot.Action, "FragmentRPG_Wolf", "HowlSlow", true, acc).
b. A clip of ours in the same set: a nod, half a second, written from the wolf's own part names (read its
   .blockymodel in place; Fable writes the .blockyanim with the fishing tools and gives you the file; it sits under
   Common/NPC/FragmentRPG/).
c. A relative's clip: the Skeleton Elite's DownstrikeCharging (its file path, read in place) in a set of ours, on
   the Skeleton_Fighter.
d. A particle system tied to the wolf's head part for two seconds: an entity effect of ours whose
   ApplicationEffects.particles has one ModelParticle with targetNodeName (javap both first), with any of the
   game's small fire systems.
Log for each what showed. Nothing of Hytale's is copied into the pack: a path is a name. A .ui or an asset the
client cannot read can refuse a join: the boots first.
```

### P3.2: the interface kit, look A (built Nov 30 as 0.1.3 and 0.1.4, plates docked)

Built by Fable on Nov 30 at Angel's word, before P3.0 and P3.1. What stands: steps 0 to 3, the docked half of step 4,
and steps 5 to 7 (tech notes, "The interface in the game: P3.2 as built", has the pieces, what check 11 showed and the
tools). What is left for whoever builds after P3.1: step 4's "over" (each plate over its unit, from the camera and the
lens) behind look.json's `kit.plates`, and check 12, which shows both ways for Angel to pick. Two things the prompt
below did not know: a Group does not cut what sticks out of it, and a mask set from the code on an AssetImage does
(`kit.heads`, `HeadMask_x_y_side`): that is how a face shows a head. And one it must not be read to allow: an untried
property is never sent on a hunch, in a file or from the code; the client's answer to one it will not take is to drop
the player from the world. The prompt, as it was written:

```
Angel picked look A (Hewn: dark iron and gold cut in block steps) on Nov 29, on frames of his own game. The mock is
the spec: design/render/screen3.py (your turn, a hit), hud3.py (every piece) and paint3.py (the skill icons, painted
at 128 px); design/render/real3.py shows it on the real fight's units with the game's own portraits. Read the Decisions row "Interface look" and docs/design/p3-plan.md (rules 5, 6 and 8).
Before any markup, read how the fishing plugin's kit does each thing you need (fragment-fishing:
fishlab/docs/fishing-tech-plan.md, the rows on 9-patch backgrounds, textures set from Java, @2x files, Sprite and
fonts; fishlab/uikit3.py): copy a construct it proved, never invent one. No rule and no timing changes.

0. The kit is in the repository (Angel took the look on Nov 30: "a lot better, works for now ... good for now to
   implant in hytale"): assets/Common/UI/Custom/Hud/FragmentRPG/Kit holds 130 textures at 1x and @2x, and
   src/main/resources/rpg/kit.json each piece's size, its 9-slice border, its "pad" and its "face" (the manifest is
   kept out of the pack on purpose: everything under Common goes to every client). python3 design/render/kit3.py
   writes both again from the mock, and is the only thing that does: never edit either by hand. tools/hud_ui.py, the
   Java and UiMarkupTest read kit.json, so no size is typed twice. Every panel carries its own
   shadows round it (a soft one, and a hard one down and to the right: the fourth pass), so a piece with a "pad" is
   laid that many pixels up and left of its place and is that much larger on every side. Two kinds of panel: a
   piece named Panel... (and SlotOn) is a whole panel at the size the layout uses, never stretched. The others
   (PlateFoe, PlateAim, Tag..., Rail, Frame...) are 9-slice sources for what changes size: their "border" already
   counts the pad. Three kinds of piece are a shadow alone, laid before what throws it: PennantShadow_S under a
   70 by 90 pennant and PennantShadow_L under the acting one, CellShadow under a skill's cell and CellShadowUp
   under the chosen one. python3 design/render/kit3.py proof puts the turn order, two party plates and
   the skill bar together from the written files alone: your markup should match it.
1. Try each construct before building on it. docs/tech-notes.md, "What the game's own markup does", lists what
   the game's own .ui files use (read in its Assets.zip: among them a gallery page with a code sample for each
   construct). /rpg check 11 shows a throwaway HUD with one 9-slice frame at three sizes, one whole panel with its
   pad, one texture swapped from Java, one @2x piece, one baked word, and a creature's face: an AssetImage whose
   AssetPath the plugin sets to "Icons/ModelsGenerated/Wolf_Black.png" (128 px, a picture of each of 267
   creatures, on every client), with a FallbackTexturePath, exactly as the game's Memories page does it
   (builtin.adventure.memories.page.MemoriesPage and NPCMemory.getIconPath in the 0.7.7 jar). That page is a page:
   the check is whether a HUD shows it too. Try also showing only the head: an AssetImage larger than a Group that
   holds it (if a Group cuts what sticks out of it), then a MaskTexturePath on it. If neither cuts, the whole
   picture goes in the medallion. A .ui the client cannot parse refuses a join: the lint, then the boots, then
   that check in the game, then the rest.
2. The pieces, at 1920 by 1080. Anchor each to its own edge of the screen so other 16:9 sizes hold.
   - Turn rail, top centre. PanelRound (118 by 62) at top 22 with ROUND (live, 12 px) and the number from
     Digit_n. To its right the pennants hang from a Rail (top 20, 10 high), 70 by 90, top 28, 12 apart; the acting
     unit's is 92 by 118, with a TagGold 96 by 26 under it reading YOUR TURN or ACTING. Up to nine. The row is
     centred. A pennant is four layers, in this order: its shadow (PennantShadow_S or _L),
     PennantBack_<Ally|Foe|NowAlly|NowFoe> (the light behind the face), the face as a square at the piece's "face"
     in kit.json (x, y, side), then Pennant_<same> (the cloth, with a hole where the face shows, the gold ring and
     the ring's shade on the face). The cloth lies OVER the face: that is what cuts a square picture to the round. A unit that has acted wears Pennant_Done over all three. A face is the game's
     own picture of the creature (check 11), the head's square of it if the check found a way (real3.ROLES has
     four); else Mark_<Kind>. A hero's is Face_<Class> (128 px: its class's mark on a ground of its own, so it covers the
     light behind it: the Mage's is the painted cap). Hat_Mage and Hat_Mage_Cut are that mark's second take, kept
     for other uses: this step shows them nowhere.
   - Party plates, bottom left. One a member, 392 by 62, 70 apart, the lowest 8 above the screen's bottom, 24 from
     the left (the acting one 40, PanelPartyNow; the others PanelParty). In each: the unit's face, a 52 px square
     at 5, 5, and FaceEdge (FaceEdgeNow on the acting one) laid over it at the same place;
     the name (17 px bold at 66, 6) and its role in capitals (12 px) after it; TrackHp with FillHp, 214 by 15 at
     66, 28, and FillLost draining behind it as today; TrackMp with FillMp, 214 by 8 at 63, 45; health as "35"
     (15 px bold, red at a fifth or less) and "/54" (12 px) at 286, 25; mana "20/64" (12 px, blue) at 286, 41; for a
     unit with a Signature, TrackSig with FillSig, 52 by 6 at 332, 47, and its charge ("30%", 12 px, gold) ending at
     366, 13; a Badge (26 px) on the top left corner with the level; one TagAlly (64 by 20 at 196, 4) for a status.
   - Skill bar, bottom centre. PanelSkills (860 by 134) with its top at 938. Nine
     cells of 72, 92 apart, 16 more before the seventh, tops at 956; the chosen one stands 12 higher inside SlotOn
     (84 px). A cell: CellShadow (CellShadowUp for the chosen one), then its picture, then Key_n or KeyOff_n
     (26 px) on its top left corner. The picture is ours, Skill_<Key> (Skill_Lock below its level), which has its
     lip already: Angel took our paintings on Nov 30, so no cell shows one of the game's own pictures (CellBack_<Hue>
     and CellLip stay in the kit, unused, for the day one should). Then a
     Tag under it (34 or 44 by 20, over the cell's bottom edge by 9) with the cost live in 12 px (mana in blue, FREE,
     +7, a Signature's charge in gold, x2 for potions), the name live in 13 px centred 23 under the cell, a dark
     veil when it cannot be used, and TrackSig with FillSig (60 by 6) at the top of a Signature that is charging.
   - Skill card, bottom right. PanelCard (452 by 262) at 1444, 804. Skill_<Key> at 14, 12;
     Word_<Skill> at 100, 8; "SKILL . FIRE" (its kind and element, 12 px capitals) at 102, 54; a rule at 92; up to
     four lines from 102, 25 apart: a label (15 px, dim) at 46, a mark at 120, the value (15 px bold, in the
     element's or mana's colour) at 140; a rule at 208; what to do ("Click an enemy", 15 px bold gold) at 20, 220
     and "Right-click repeats" (12 px) ending at 432. The lines come from the skill's own data: damage (mult and
     stat), cost, target, a keyword with its chance and turns, a payoff. The small marks at 20 are not in the kit
     yet: leave their place empty.
   - Ribbon. A move's name while it plays, in place of the white text: PanelRibbon (420 by 54), centred, top 178,
     with Caps_<Move> centred in it. Victory and Defeat the same.
3. look.json gets a "kit" map: creature to its portrait (the role's picture and the head's square in it) and its
   mark, class to emblem, move to skill key. A move with no picture yet shows
   Skill_Strike and its name live in the game's font, in the card and the ribbon, so nothing is ever blank. Java
   sets textures by path under Hud/FragmentRPG/Kit (relative to Common/UI/Custom, as the fishing notes found), the
   fills' widths, texts and what shows.
4. Enemy plates. PlateFoe 204 by 46 (8 wider a letter past eight): the name (14 px) at 26, 5; TrackFoeHp with
   FillFoeHp at 24, 27; BadgeFoe (28 px) on the left edge with the level; what it will do as Skill_<Key> drawn 26 px
   at the right; the head of the unit it will hit (24 px) on its top right corner. The one aimed at or acting:
   PlateAim 252 by 60 with the health in numbers and TrackAimHp. Two ways to place them, by look.json "plates":
   "dock" (the default) is a column at the right edge from top 220, 54 apart, in turn order, the aimed one drawn
   16 px out, and each unit keeps a short nameplate (its name) so the eye can match them; "over" puts each plate
   over its unit from the camera, the lens (P3.1) and a 16:9 screen, and under its unit when it would cover
   another. /rpg check 12 shows both; Angel picks.
5. During a fight hide the game's own Hotbar, Health, Mana, Stamina, InputBindings, Compass, StatusIcons and
   Reticle, and give back exactly what was showing before. Chat stays.
6. No text under 12 px at 1080p; names and health 14 px or more.
7. UiMarkupTest: every texture a .ui or the Java names is in kit.json; every id the Java sets is in the markup;
   ids are letters and digits; the files are ASCII.

This step may be built before P3.1: then build "dock" alone, leave "over" and check 12's second half for after the
lens, and take the next free version number.

Then the boots, a staged jar under a new name, and screenshots of a turn and of a hit beside the mock's. Ask Angel
before installing. Log what each construct's check showed.
```

### Hits as props: 0.1.17 and 0.1.18 (built by Fable; seen in the game Dec 5, 0.1.18 installed), and the hits that follow

What was built and what its tests hold: `docs/tech-notes.md`, "Hits as props in the fight". Angel's PC was not
connected when it was built, so the first prompt was the look. **It was run on Dec 5** (build log; tech notes, "Hits
as props, seen in the game; a hit faces the eye"): steps 1 to 6 are done, 0.1.18 came out of step 4, and one thing
of step 4 is still unseen (a prop left behind when `/rpg stop` ends a fight mid-hit). It is kept as the pattern for
the look at any later hit:

```
Read docs/build-log.md (the two entries of Dec 4, 22:05 and 22:30) and docs/tech-notes.md, "Hits as props in the
fight". 0.1.17 is built and tested and has not met the game.

1. The validation boot and the full boot on a copy of the world in the PC's VM, with the jar of the current tree
   (build it again if the tree moved; compare its sha256 with the build log's). Stage it under a new name.
2. With the game closed and Angel's go-ahead (his "What ever you think is best" of Dec 4 covered this build; ask
   again if days have passed), install it. Never open the game by name.
3. /rpg check 17 bear, then /rpg check 17 slash bear: a scaled prop is untried. Does its clip play at its scale
   (drawings where they should hang, nothing under or over the floor), does its lamp behave? The log line names the
   scale. Then archer and warrior, for a narrow unit and a wide one.
4. /rpg fight by day and by night, with Frost Bolt, the bear's Maul and Strike and a wolf's Bite on the screen.
   Record; cut frames at each hit; look for: the hit a frame before its bolt, the claw's marks on the hero, the
   middle at an upright unit's waist, two hits at once, a prop left behind when /rpg stop ends a fight mid-hit.
   /rpg look effects.land.ice Rpg_Frost_Hit puts the particles back for a side by side.
5. /rpg calm on, one fight: a hit with no lamp. Put weather, hour and calm back; quit to the menu; release the lock.
6. Boards to Angel by name, with what he has to judge: the size on a bear, claws on every blow of a wolf and a
   bear, the calm version. Log it; write what the game showed into the tech notes' "Not known" list.
```

**The order given to Angel on Dec 5, which he took** ("alright go ahead"; the build log has it): first one hit
finished, then the hits that have no drawing yet. **0.1.19 did points 1 and 6 of the prompt below** (a miss says
so, over the unit; the hit at an upright unit's chest, by a copy hung higher) and his calls of the same message
(one size, no lamp, a bite as a trial): tech notes, "One size, a copy by height, no lamp, a word over an enemy, and
a bite as a trial". **0.1.20 to 0.1.23 did the rest the same day** (the bite taken at his word; points 2 to 5 and
7: the flash then the colour, four weights from the rules, the claws' and the bite's own sounds, the bolt in step,
seen at both ends of the line by day and by night): tech notes, "How a hit feels: the flash, four weights, a shake
that rides a glide". **0.1.24 and 0.1.25 did points 3 to 5 of the prompt below that night** (his "alright next"):
the stop is real and in the fight, the hero is shoved, and a fight stopped on a hit was seen: tech notes, "A hit's
stop, the hero's shove, and a fight stopped on a hit". Points 1 and 2 still wait on his eyes and ears, with the
stop's own lengths (`actions.json` `weights.<weight>.stop`; `/rpg check 18 stop` shows longer ones and a slow fall):

```
Step 1's tail (after Angel has played 0.1.23 and said how the four weights feel and sound).

1. His word first: turn the weights up or down in the Motion tab's table, then in actions.json (jolt, shake, shove,
   late), and the layers' volumes or sounds in look.json. /rpg check 18 weights shows the four on one wolf; he can
   try another layer for a session with /rpg look sounds.hit-crit <name>.
2. The flash: the full white stays unless he takes the softer trial (FragmentRPG_Trial_Flash_Hot70); then it is
   renamed, look.json names it, and the other goes.
3. A true hit stop, as a trial in check 18: the packet SetTimeDilation for the one player (tech notes, "Light,
   shadow and time") for the length of the hold, and back. Does it hold both units' clips, and what else does it
   slow (the interface, particles, the camera's glide)? If it works, the HOLD cue plays it; if not, say so in the
   Motion tab and leave the hold as it is.
4. The hero's answer to a hit: it is not shoved (MoveCue passes the player by) and so a hit on it has no body
   answer but its hurt clip. Check 3 left moving the player's character open: try a shove of a third of a block
   on the player in check 18 before any fight does it.
5. Runner.drop, seen: a check that stands a hit prop and stops itself a quarter second later, so that the stop
   cannot come late again.
```

```
One hit, finished (P3.3 on the ice impact and the claw swipe). Read the Motion tab's bar and the P3 tab's P3.3 row
first; a timing changes in the Motion tab, then in actions.json.

1. A miss on an enemy says so. NumberCue pops a word on a party member's row and drops an enemy's: give the docked
   enemy plates a place for it (tools/hud_ui.py; a label like the party's, nothing untried), and show "miss" there.
2. The tint: its first two or three frames a white rim, the rest the element's colour (P3 tab, "The hit tint"), so
   the claws are not drawn over a white unit.
3. Three weights and a kill, told apart with the interface hidden: light, heavy, critical. Scale and length of the
   prop, the hold, a real shake, the shove, and layered sound. A weight comes from the rules (the skill's power
   and the crit flag), never from the world side.
4. The claws' own sound: names read in Assets.zip first, by unit and move in a table beside `lands`.
5. A bolt and its hit in step: the hit shows two frames before the streak arrives.
6. On an upright unit the hit sits at the waist: raise it only if Angel says so (his eyes on the boards first).
7. Seen at both ends of the line in a real fight by day and by night, and on calm. Boards to Angel by name.
```

The bite is the first of the new drawings and waits on his eyes (`/rpg check 17 bite`; the board
`bite_trial_beside_the_claws.jpg`). When he takes it: `FLATS` `Rpg_Trial_Bite` becomes `Rpg_Prop_Bite` (the same
bytes), `look.json` `lands.Wolf.Bite` names it, `LandingTest`'s counts are made again, and a fight is looked at in
which a wolf bites the hero and the bear.

Then the hits that have no drawing yet, one at a time and each a trial first (`Rpg_Trial_`, check 17, his eyes),
renamed when he takes it: a fire burst (Fireball, Explosion, Lava Wave, Inferno), a blade's slash (Chop, Heavy
Swing, the Warrior's blows), an arrow's hit (Shot), an arcane hit (the Mage's Strike). pixelfx has the kinds (tech
notes, "The tools Angel pointed at"); `prop3.py` `FLATS` is where one is added, with a seed of its own, and
`look.json` (`effects.land.<element>` or `lands`) is where it enters the fight. A sound by unit and move wants the
same table as `lands` and names read in Assets.zip first.

**0.1.26 has the four as trials (Dec 6, by Fable; installed and seen by day, by night and on tall creatures; in
no fight)**: tech notes, "Four hits with no drawing yet, as trials". They wait on Angel's eyes
(`four_new_hits_new_vs_today.jpg`, `four_new_hits_tall_creatures_and_night.jpg`, the film
`four_new_hits_0_1_26.mp4`; `/rpg check 17 fire | blade | arrow | arcane`). What follows his word:

```
The trials he takes enter the fight (after Angel has said which of the four he takes).

1. For each one taken: FLATS Rpg_Trial_<Name> becomes Rpg_Prop_<Name> (prop3.py export must leave its files the
   same bytes but for their names; its seed stays), and the flipbook keeps its Trial_ name as the bite's did.
2. look.json: effects.land.fire and effects.land.arcane name the fire burst and the arcane hit. The Shot and the
   blades go into `lands`, unit by unit and move by move: read what each unit holds before calling its blow a
   blade's (the rules' unit, its clip in clips.json, the model in Assets.zip in place); a club's or a fist's blow
   keeps the plain landing until it has a drawing of its own. A heal or a ward that shares the arcane landing
   today must not burst into runes: give the support moves their own key first, or leave arcane's landing as it
   is and name the three Strikes in `lands`.
3. LandingTest's counts made again; LookTest and LandingTest hold every name.
4. Their sounds: a slash and an arrow's hit want their own in sounds.lands (names read in Assets.zip first, onto
   LookTest.HIT_SOUNDS). Claude cannot hear them: choose by name and by measuring, and say so.
5. A fight for each at both ends of the line, by day and by night, recorded: a fire hit on the near and the far
   enemy, the hero shot by the archer, the Mage's Strike, a Warrior's blow (the party needs a Warrior: /rpg fight
   with a party named). The fire burst hides a wolf's middle for a quarter second: if it is too much on a light
   hit, scale it by the weight in Stage (a number of the stage, never of the world).
6. Boards to Angel by name. Then P3.4.
```

**Done as 0.1.27 (Dec 6, by Fable, at his "alright next"; installed and played)**: tech notes, "The four hits in
the fight, and a hit over the middle of the body". All four were taken as one, and what the prompt left open was
settled so: arcane's landing stays `Magic_Hit` and the three Strikes are named in `lands`; a blade is the Trork
Warrior's and the Trork Chieftain's (the game's roles give them a battleaxe; nobody else holds one); the fire
burst is one size at every weight. Three fights were played (two on the first build by day and by night, one on
the second by day), not one for each hit, and no Warrior's blow was seen: the hero's other classes are not in the
world. The first fights showed that a hit over a hunched creature's feet lies off its body from the far end's
angle; the second build stands a hit over the middle of the unit's box (`Stage.middle`).

What those fights found for the party's moves is the first slice of P3.4:

```
P3.4, first slice: the bolt (Fireball, Frost Bolt, the Mage's Strike). Read the Motion tab's bar and timings, the
P3 tab's P3.4 row and the tech notes' "Found, and not mended" first. Timings change in the Motion tab before
actions.json; BarTest holds every cue list.

1. Measure before changing: /rpg fight 2057603408 recorded, the Fireball and the Strike at the far Trork Warrior.
   tools/study/fight_flashes.py for the hits, frame_whites.py for the flash's first frame, a whole-screen frame at
   the hit and each 33 ms after: how much of the target is in the picture, and for how many frames the bolt shows.
2. A flight as long as its way. Today a bolt's travel is 200 ms whatever the distance (Frost Bolt 160): across the
   lane that is nothing to see. Propose in the Motion tab a travel by distance (ms a block, with a least and a
   most), keep a move inside its length, and let BarTest hold the new numbers. Stage works the distance out; the
   world passes none. Done for the caster's Strike alone, as one number, on Dec 9 (0.1.30, at Angel's word on the
   arcane bolt): its travel was 120 ms and is 360 (templates.strike.flight; the Strike is 1.64 s). His word
   after a fight on it: "100x better". Asked whether the other two should fly as long, he said "think its good,
   look alright" (Dec 9; read as: they stay as they are). So this item is closed unless he says otherwise.
3. A camera that is there before the bolt lands. Today: a push toward the caster for the wind-up, then a follow
   shot that glides for the travel; the client's glide covers 12 in a hundred of what is left every sixtieth of a
   second, so 22 in a hundred of the push is left after 200 ms and the unit at the far end is cut by the screen's
   edge as it is hit (the overview has 4 in a hundred to spare at each side). Ways to try, cheapest first: leave
   for the follow shot when the gather ends, not at the release; a follow shot that is the overview itself when
   caster and target are at the two ends; a faster glide for that one move. Every camera move goes through
   BattleCamera. Done when the whole target is in the picture from the hit's first frame, at both ends of the
   line, measured in a recording.
4. An arcane bolt of our own. Since 0.1.29 (Dec 9, at Angel's word that the flying part was what he had meant) a
   stand-in flies: look.json flight.arcane is the game's Eye_Void_Blast, its Fireball model in the void texture
   with two violet ribbons, where three puffs of the lime Flying_Orb stood. Ours: a flight model in the arcane
   ramp (a model asset of the pack flies as the game's do: EffectCue.carrier takes any model asset, and a flown
   model carries its asset's trails, particles, attachments and light), with a trail of its own. A board first,
   his yes, then a trial (check 9 flies a model by name), then look.json.
5. The white on white of a hit's first tenth of a second is Angel's call on the flash: do not change the flash
   here. If he picks the softer white, look at a hit's star under it.
6. Then the moves themselves, one at a time to the bar (Strike, Fireball, Frost Bolt, Maul, Roar, Guard, the
   potion, Inferno): each with a mock first, as the P3 tab's row has it. Check 13 before any move is built on a
   clip a creature does not show today.
```

## The d20 rules in the game (the d20 tab's step 4; after the Java port of Dec 11)

**Built as 0.1.32 on Dec 12** (by Opus, at Angel's "Yes"; tech notes, "The fight on the d20 rules: 0.1.32"): points 1
to 7 below in basic looks (Art after the game), the columns, clicks on the cells, `/rpg fight coop`. Booted on 0.8.1
and staged; not installed or seen in the game yet. Left of this step: point 8's install and look, and point 9; 0.8.1's
key bindings and an interface that sends commands back, each tried in a check first with Angel told; seats for what a
splitting elite leaves; the Ghoul's standing idle. The text below is the plan as it was written.

The rules are ported and held to the model (`dev.fragment.rpg.rules`, named `dev.fragment.rpg.d20` until 0.1.34;
tech notes, "The d20 rules in Java"). The
stage and the world still play v0.3 (`dev.fragment.rpg.rules`). This step moves the fight in the game over. It is
a design step first (Fable), then a build, and it needs Angel's eyes: nothing of it is decided.

```
Before any code: a board for Angel (the mockup tools; look A's kit), then his word.
1. The die on the screen. A roll has dice (one or two), small dice, a number to meet and one of four results. Show:
   whose roll, the die as it lands, the need, the result as a word over the target (crit, hit, graze, miss; "graze"
   and "miss" are words today's fight does not have). Two dice: which one is kept and why (Guard, the front rank,
   a Stagger, wild swings, the pack, Step In). Keep a move inside its length in the Motion tab: the roll rides the
   wind-up (his call of Dec 10: "quick roll is fine").
2. The flip. A hero with a flip left may turn one of its dice over before the roll is carried out
   (Fight.Ask.FLIP, Roll.alt, Roll.read show what each choice does). Propose how it is offered and how long it
   waits, and what happens for a roll in an enemy's turn (the Warrior's Payback). An untried construct goes in
   no .ui file before check 11.
3. The turn's keys. The nine hotbar keys are the budget (the d20 tab): the skills, the Signature, the potion and
   the quick class power (Grit, Draw Deep) as the turn's one quick action, Daybreak as an action, and Onrush
   declared as the Warrior's turn comes, before his quick action (Fight.Ask.ONRUSH, since Dec 12). What a plate
   shows of what a hero carries: flips,
   sidesteps, power uses; numb; an enemy that cowers.
4. Two ranks on the stage. Stage.java seats one echelon today; the P3 tab left "one echelon or two ranks under a
   higher eye" open, and the rules now have a front and a back (UnitDef.rank). Propose the seats and the shot;
   a splitting elite adds two units in the middle of a fight, which need seats too; an ambush has the enemies
   act first. All of it in Stage, with StageTest's cases made again.
5. What fires by itself, as words and effects: a sidestep, Step In, Payback, Afterglow's second landing, Vigil's
   mend, a Zombie standing back up, a Ghoul's numbing, the elites (armoured, swift, regenerating, vengeful,
   splitting). Each to the bar, a trial first where it needs a drawing.
Then the build, in this order, each step with mvn test green:
6. StagePlayer on d20's FightLog (its events are a first cut: change them where the stage needs more, and keep
   TextLog printing the model's lines), Actions templates for Pounce, Volley, Daybreak and Payback's Strike,
   BarTest and StagePlayerTest on d20 fights.
7. Battle drives d20.Fight by what it asks (ORDER, FLIP, ONRUSH); Deck and Input for the new keys; BattleHud.
   /rpg fight keeps its fixed encounters (no doors, no dice) until the run exists in the game.
8. Boots, a staged build under a new name, Angel's word, install, played by Claude, boards to him.
9. Then: delete dev.fragment.rpg.rules, its tests, rules/traces/trace_*.txt, rules/traces/run_lines.txt and
   v0.3's tables; rename dev.fragment.rpg.d20 to dev.fragment.rpg.rules (the test package and rpg/d20/*.json
   with it); the pom's simulator loses its "v03". rules_v0.py stays: rules_d20.py is built on it.
   (Done in 0.1.34, Dec 12. So were the Ghoul's standing idle and seats for what a splitting elite leaves.)
P3.4 (the party's moves) follows on the d20 rules, with the list of moves as it then stands.
```

**The first board went to Angel on Dec 11** (three pictures in the chat, drawn by `design/render/dice3.py`; build
log, "the first board of the d20 fight"). Nothing of it is decided or built. What it proposes, point by point:

1. The die: in the move's ribbon, at its left end, with "needs N" at its right; two dice as a bright kept die and
   a faded one, the reason as a tag under them; the result as a word over the damage number; the skill's card
   shows the need on the enemy under the pointer and the odds (`Dice.odds`), and a rider as "on a hit".
2. The flip: the fight stops only when the other face reads better (more damage, a kill, a rider, Afterglow)
   and that hero has a flip left. The bar gives way to a tray with both faces and what each does. **Left-click
   keeps, right-click flips**: a number key cannot answer it, because the game only reports a key that changes
   the slot in hand, and the slot in hand is the move's own. The prompt takes no click for its first quarter of
   a second (the click that gave the order may be followed by another). With two dice the tray offers the
   better of the two flips.
3. The keys: **the class power is the sixth cell on every class** (the d20 tab's row: it takes a skill's place).
   Key 6 and a click: Grit and Draw Deep fire at once and the member still acts (the turn's one quick action, as
   the potion is); Daybreak is the action; Onrush is **armed before the Warrior's first blow** and answers
   `Fight.Ask.AGAIN` with yes. The rules would also let him decide after the blow, as the simulated player does;
   asked after every action while he has a use left, that is a question on most of his turns to a player who
   saves it for the boss.
   From level 9 (the Mage: 11) a hero knows five skills and the bar holds four beside the power: a choice at a camp, which
   neither the model nor the game has yet (the model plays every skill and the power besides).
   Over a hero's plate: chips for flips, sidesteps and the power's uses, each only while there is one to count.
4. The ranks, two ways, both measured with a port of `Stage.side` and `Stage.fit` (it prints StageTable's
   "solo" block exactly for today's numbers; `python3 dice3.py <folder> seats`):
   - the line: today's echelon with 1.2 blocks kept free before each back rank's first unit, and a strip of
     other floor under each front rank. The eye stands 1.54 times back in place of 1.46: every unit about 6%
     smaller (the Mage 132 px of 1080 in place of 140). Nothing else changes.
   - the columns: an eye 33 degrees down in place of 14, each rank a line across the lane with 2.4 blocks
     between its units and the tallest farthest from the eye, every unit clear of every other in the picture,
     and the whole between rows 260 and 860 of 1080 (the move's ribbon and the bar). The fight is 15.5 blocks
     end to end in place of 22.7, the eye 1.26 times back, and the units come out about as tall as today
     (Mage 131, Bear 163, Wolf 114, Trork Warrior 167, Skeleton Archer 133). It reads as ranks at a glance,
     and it is a new overview for everything built on today's (the cuts, the stance, hits drawn for a level
     eye, which a 33 degree eye sees about 13% shorter than today's does). With the rows 235 to 885 it is about
     8% larger again. Between 28 and 33 degrees the sizes hardly change; from 38 on they shrink.
   Asked of Angel: whether both go into a trial build to be stood in his game, since block figures cannot show
   how his creatures look from above.
5. What fires by itself: a tag over the unit, no key and no question (the board lists the sidestep and the four
   reactions; the tricks and the elites are not on it yet).

**His word on the board (Dec 11, evening)**, which changes four of its points:

- Point 2 and 3, **a move can also be clicked**: "i dont like only having the option that i have to press a
  number". A click on a cell does what its key does (raises the cell; the next click on a unit gives the order; a
  move with no target goes on a second click on its cell or anywhere). The flip's tray takes a click on KEEP or
  FLIP beside the two mouse buttons. How: the click's screen point (`PlayerMouseButtonEvent.getScreenPoint()`)
  against the bar's cells; a HUD has no event bindings (`CustomUIHud`: `show`, `update`, key, z-order), and a page,
  which has them, takes the keyboard. Before any of it: a check in his game that logs the point for clicks on
  marked places of the HUD (its units; whether a click over a HUD piece is sent at all; how the HUD's 1080 rows lie
  in his window). The server's own raised cell must not lean on the client's hotbar slot: after a click on a cell,
  the key of the slot still in the client's hand sends nothing (a number key counts only when it changes the slot).
  With `sendMouseMotion` the point of the pointer is known between clicks too, so a cell can light under it.
- Point 3, **Onrush is declared before the Warrior's first action** ("yes onrush they decide before"): the rules
  change with it (the model's `onrush()` decides after the first action; `Fight.Ask.AGAIN` becomes part of the
  order). It goes with the next change to the rules.
- Point 4, **the columns** ("i think the 2 columns are best. so the screen doesnt stretch 100 blocks out"). The
  trial stands them, and the line, behind `/rpg stage`; the fight is built on the columns after he has seen them.
  What the columns need beyond seats and an overview: the cuts that start from the overview, an attacker's stance
  (from above nobody covers the unit he stands before), a bolt's way, plates, and hits drawn for a level eye.
- Point 1, **the die's results are open again**: his ladder (17 to 19 a crit, a 20 a better crit) is measured
  (`rules/results/d20/slice2/ladder.txt`) and waits on his pick (for everyone, earned by Luck, or as it is). The
  board's first picture would gain a fifth word.

**Dec 12: what changed for this step** (build log, Dec 12; the model and the Java rules carry the first two):
- **His ladder, way B** ("Think B is best"): a party member's crit starts one face lower for every 3 Luck (17 at
  the most), an enemy's on a 20 alone, and a natural 20 does a quarter more than a crit. `Dice.critFrom(k, unit)`
  gives the face a hero's crit starts on, so the card can say "crit on 18+" beside the odds (`Dice.odds` counts it
  now). Whether a 20 gets a word of its own beside "crit" is to show him on the build, basic first.
- **The Onrush is asked as the Warrior's turn comes** (`Fight.Ask.ONRUSH`, before his quick action and his first
  action; `onrush(true | false)`), as the board proposed: armed on the power's cell, or a second press of it.
- **The order of the work**: the game first, its art after (main tab, "Art after the game"). The die, the words, a
  flip's tray, the chips: a basic look in one quick pass that reads in the game; no art passes in this step. The
  layout and the controls are done properly.
- **The columns are the fight's** (his pick; 0.1.31 stood them in his game on 0.8.1: every unit whole). They are in
  `Stage` already (`Ranks.COLUMNS`, `Stage.columns`, `fit`); the fight stands on them in place of the echelon, with
  what the columns need beyond seats (point 4 of his word above): the cuts from the overview, an attacker's
  stance, a bolt's way, plates, hits drawn for a level eye. The Ghoul crawls half under the ground in its own
  idle: give it a standing one.
- **A click is read from its point on the screen** (check 19): x from −1 at the left to +1 at the right, y from −1
  at the top to +1 at the bottom (it grows downward), straight onto the 1920 by 1080 layout; nine clicks read as
  the nine cells. A window of another size or shape is untried: try one before calling it done.
- **Hytale 0.8.1** (tech notes, "The game's update of 2026-12-12") has two things this step may lean on, each into a
  check first, by name, with Angel told: a mod's own key bindings (`InputActionDefinition`,
  `PlayerInputActionEvent`: they may end "a number key only counts when it changes the slot in hand") and an
  interface that sends commands back (`ExecuteServersideUICommand`, `NotifyServersideUIPropertyChanged`). Read how
  the game writes either before a check uses it. Also new: `Nameplate.setColor(NameColor)` (a coloured word over
  a unit), `HurtHeavy` on the Skeleton and the Zombie (a heavy hit).

## Growth as data: cards that paint (the review of Dec 16)

The review's call ("Paint, never push"; the design doc's tab "The review (Dec 16)", section "Growth"): growth may
change what a face of the die does once it is rolled, and may ration tools that change a face; it never adds to a
roll and never lowers Armour or Ward. The first pool is `rules/content/cards.json`: 28 cards (five upgrades with
ranks and two knots a class) and four evolutions. The model and the Java rules both read that one file. A new card
is a row there; a new verb is code on both sides, with a case in the checks.

### The file

| Field | Meaning |
|---|---|
| `id`, `cls`, `tag` | The card's name on the screen, its class, and the tag offers lean on |
| `kind`, `cap` | `up`: ranks 1 to `cap`. `knot`: one rank, offered only while every card in `needs` is held |
| `text` | One line a rank, for the card on the screen |
| `mods` | Numbers through `param`/`sparam`: `{"key": K, "add" or "mul" or "set": [one value a rank]}` |
| `paints` | Rows that say what a face does (below). A row with `"from": 3` exists from rank 3 |

Keys a mod may name, beside every class number that goes through `param` (PAYBACK, AFTERGLOW, VIGIL, GRIT, DAYBREAK
and the rest): `taken` (a share less damage taken), `heal` (a share more on heals the holder makes), `shield` (a share
more on shields the holder makes), `crit_face` (the holder's crit starts this many faces lower; with Luck never
below 17), and a skill's `mult`, `cost`, `turns`, `chance`, `graze_kw` (1: its rider is read on a graze too) and
`rider_off` (its rider is read against the number plus this) behind `@<skill>`, `@element:<e>`, `@kw:<status>`,
`@target:one`, `@target:all`, `@kind:<kind>` or `@all`. A skill that evolved still answers to its base's name.
Four switches are plain numbers read where their rule lives: `PAYBACK_HEAVY` (Payback is a Heavy Blow, unpaid),
`OVERHEAL_SHIELD` (what a mend heals past full is a shield, up to this share of the ally's health), `DAWN_MEND`
(Daybreak also mends each ally by Vigil's amount), `GRIT_FREE` (once a fight, Grit under a third of his health
costs no use).

### A paint row

`{"on": who rolls, "faces": [lo, hi] (one pair, or one a rank), "when": the reading, "if": {...}, "do": [verbs]}`

- **`on`**: `own` (the holder's roll against a target), `foe_any` (any enemy's own roll; every living party member's
  rows are asked, in seat order).
- **`faces`**: the kept die as it lies after any flip, never the die with its small dice.
- **`when`**: `any`, `lands` (a graze or better), `hit` (a hit or a crit), `crit`, `graze`, `miss`, `kill` (this
  target died of this blow).
- **`if`**, all of which must hold: `skill` (a list of names; an evolved skill also matches its base), `reach`
  (`spell`, `blade` or `arrow`), `element`, `target` (`one` or `all`), `tgt_status` (every status listed was on the
  target before this blow's own rider), `att_status` (on the roller), `tgt_kind` (`undead`), `afterglow` (this blow
  is an Afterglow), `once` (`turn`, `round` or `fight`: the row fires once in that span for its holder).
- **When it is read.** For each target of a blow: before its damage is dealt, the rows whose verbs are `more` or
  `crit`; after its damage and the model's own rider, every other row; after the model finds the target dead, the
  rows with `when: kill`. On an enemy's own roll, `foe_any` rows are read where the Ice Mage's frozen die is read
  today. Rows are read in the file's order, a hero's cards in the order it took them.
- **Stacking.** One blow fires a row once a target. Two `more` verbs on one target keep the larger, never the sum.
- **A paint draws nothing unless its verb says so.** A d4 it gives is drawn when the roll it sits on is made. A
  free Strike is queued and played when the move is whole, as Payback is, and can itself fire no free Strike.

| Verb | What it does |
|---|---|
| `more x` | This blow does a share more on this target, after every other factor, rounded as damage is |
| `crit` | A hit is read as a crit |
| `status s turns [who]` | The status on the target (`who`: `beside` the enemy next to it in its rank, `all_hit` every target this blow hit). Burn burns as the holder's own Burn does |
| `tick` | A burning target takes one Burn now, and its Burn is a turn shorter |
| `end [s]` | Those statuses leave the target |
| `goad turns [who]` | The target's next attack goes at the holder, if it can reach him and he stands |
| `skip turns` | The target loses its next action, and a blow does not free it |
| `lose_action` | (`foe_any`) the roller loses this action, as a frozen die does |
| `mend who of x` | `most_hurt`: the living party member with the smallest share of its health is mended by `x` of the damage this blow did to this target |
| `d4 who` | That member's next attack roll takes a d4 on, once |
| `mana of x` | The holder gets mana: `x` of its full mana (`of: max`) or of what the move cost (`of: cost`) |
| `strike at` | A free Strike at `another` living enemy, the one the simulated player would strike |

### The offer, exactly (every draw is the run's own Rng, in this order)

At every even level, for each hero in seat order, with `UP_OFFER` (3) slots:
1. The ups it may take are its class's with a rank under their cap; the knots, those not held whose `needs` are held.
2. If it holds an up under its cap: one draw; under `UP_LEAN` (0.5) the first slot is one of those, picked evenly.
3. If a knot may be taken: one draw; under `KNOT_START` (1/3) plus `KNOT_STEP` (1/3) for each offer since one first
   could be taken that showed none, the last slot is one of them, picked evenly.
4. The open slots are filled one at a time from the ups not yet shown, by weight: `UP_TAG_W` (2) for a tag the hero
   holds or its subclass's tag, 1 otherwise.
5. If every slot is a rank-up and an up it does not hold is left, the last slot that is not a knot becomes one of
   those, picked evenly (`UP_NEW_MIN`).
6. Fewer than three is fine. None at all: a potion.

The simulated player takes one by weight: 1, times `PICK_KNOT` (3) for a knot, times `PICK_HELD` (1.5) for a rank-up
of a card it holds, times the card's own `w` if it has one. One draw.

### Evolutions

After a mini-boss or a boss is won, for each hero in seat order: an evolution of its class is offered when the hero
carries its `base` skill, holds the cards in `needs` at those ranks, and its `deed` count is reached (counted per
hero within the run: `chill_kills` kills by the holder of an enemy that was chilled before the blow; `buffets`
Buffets the holder laid; `undead_smites` undead killed by its Smite). The simulated player takes it while it holds
fewer than `EVO_MAX` (2). The skill keeps its place on the bar and its base's name for every `@<skill>` key; the
evolution's `fields` replace the base's, and its `paints` are read for that skill only.

### Keys

`CARDS` (0: nothing here draws a die or changes a choice; 1: the pool is live, the Dec 13 pool `UPGRADES` is not
used, and with it `STYLES=0`, `TRADES=1`), `UP_OFFER`, `UP_LEAN`, `UP_TAG_W`, `KNOT_START`, `KNOT_STEP`,
`UP_NEW_MIN`, `PICK_KNOT`, `PICK_HELD`, `EVOLVE`, `EVO_MAX`.

### Lines in the logs

A paint that fires: `    <holder>'s <card>: <what happened>` (for example `    Mage's Scorch: Zombie burns for 6
now`). An offer in a run's log: `  <hero> at level <n>: <a> | <b> | <c>, takes <x> <rank>`. An evolution:
`  <hero>: <base> becomes <evolution>`.

### Proof (the model, prompt C1)

With `CARDS=0` every fixture is reproduced byte for byte and `check_d20.py` passes. New checks: one a verb and one a
condition on loaded dice; the stacking rule; 2,000 offers with no dead card, a knot shown by the third offer it
could be, and never the same card twice in one offer; every row of the file names a key, a verb and a status the
model knows. `tools/cards_d20.py <n> <parties>`: for each card how often it is offered and taken, the clear rate of
runs that took it against those that did not, knots and evolutions a run. Then the retune (the `tune-balance`
skill) is the main session's.

### The Java side (prompt C2, after C1 is merged and tuned)

`Cards` reads the same file (the exporter copies it to `src/main/resources/rpg/cards.json`); `Paint` reads rows where
the model does, verb for verb; the offer and the pick draw in the model's order. The road gets two questions built
from the pieces the learn and style questions use: the cards at an even level, and an evolution at a camp. Proof:
the fixtures made again from the model, every test green.

## Elements, reactions, weak and resist (the review of Dec 16; after the cards)

The review tab's section "Elements and reactions" is the design; the elements lane's spec
(`docs/review-2026-12-16/elements/SPEC.md`) has the research and more detail, with two names changed there to the
game's own: its frost is our **ice**, its stone our **earth**, and Light's status is **Dazzle**. Every part sits
behind `ELEMENTS` (0: nothing here draws or changes a choice).

**E1. Tags.** Every skill carries `element`: `fire`, `ice`, `earth`, `storm`, `light`, `void` or none. First
picks: Fireball, Explosion, Lava Wave, Inferno fire; Frost Bolt ice; Shield Bash, Slam, Shatter, Maul, Earth Armor
earth; Sunder, Black Hole, Gust storm; Smite, Daybreak, Revival and the Healer's Strike light. `blunt` stays the
Skeleton's own flag. A status remembers the seat that laid it.

**E2. Weak and resist.** A creature has `weak` (one or two elements) and `resist` (one). A blow of an element it is
weak to that lands (a graze or better): its status rider lands for sure, and the attacker gets `WEAK_MANA` (0.5) of
the move's cost back, once a move. A blow of an element it resists: `RESIST_DMG` (0.5) of the damage, and its rider
never lands. Neither changes how the die is read. First picks: Zombie weak fire and light, resists ice; Ghoul weak
light, resists ice; Wolf weak fire, resists ice; Skeleton Archer weak earth and light, resists ice; Trork Warrior
weak storm, resists earth; Trork Doctor Witch weak earth, resists ice; Aberrant Brute weak light, resists earth;
Trork Chieftain weak ice, resists fire. The simulated player's worth of a move counts both.

**E3. Reactions** (`REACT=1`). A hit or a crit (never a graze) on an enemy that carries the primer, by a seat other
than the one that laid it, with the pairing element. One reaction a blow a target, the first that applies in this
order. A reaction draws no die.

| Primer, then element | Name | Result |
|---|---|---|
| Chill, then earth | Icebreak | The hit is read as a crit. The Chill is spent |
| Burn, then light | Sunburst | All the Burn that is left lands now. The Burn is spent |
| Stagger, then storm | Topple | If the kept die alone meets the target's Ward: the Stagger is spent, and the target loses its next action (a mini-boss or boss instead does `TOPPLE_BOSS` (0.7) of its next move's damage) |
| Burn, then storm | Wildfire | Every other enemy in the target's rank gets the same Burn. The Burn stays |

A seat that strikes its own primer keeps today's payoff. An ally is a seat. The simulated player counts a reaction's
worth both when it lays a primer a partner can answer this round and when it answers one; an ally answers a primer
when it can, unless a member is under a third of its health and the ally can mend or guard it (`ALLY_ANSWER=1`).
Log: `    Icebreak: <who laid> then <who struck>`.

**E4. Dazzle.** The Healer's Strike is light, and its rider (read off the die against the target's Ward like every
rider) leaves Dazzle for `DAZZLE_TURNS` (2): blows on a dazzled target crit `DAZZLE_FACE` (1) face lower than the
roller's own crit face, never below 16. A dazzled Zombie cannot stand.

**Proof.** With `ELEMENTS=0` every fixture is reproduced. New checks: each reaction on loaded dice (and that the
laying seat does not react with itself); weak and resist; Dazzle's face; a reaction changes no draw. Measures for
the tables: fights with a reaction, each pair's share, enemy turns lost to Topple, weak blows' share, clear rates.

## Parties, the acts and the chosen defence (the review of Dec 16; with the elements)

The core lane's spec (`docs/review-2026-12-16/core/SPEC.md`, items 1 to 6) has the measurements. Each part is a key
that is off or neutral by default, ported to Java before it is tuned, because the fit needs the 26 parties
(`tune 1000 study`) and the Java simulator plays them in two minutes.

| Part | Rule | Keys, and where to start |
|---|---|---|
| Seats | Enemies grow by what the party brings: the sum of its seats' weights, where today only heroes after the first count. `SEATS=0` is today's rule | `SEATS`, `SEAT_W` by class and ally (Tank 0.7, Warrior 1.0, Mage 1.3, Healer 1.0, an ally 0.5), `SEAT_STEP` |
| The front | A party with no front-rank member puts its sturdiest in front, with Armour while it stands there | `FRONT_STAND`, `FRONT_ARMOUR` 2 |
| The acts | More health and damage an act, a gentler first boss | `ACT_HP` 0.2 to 0.3, `ACT_DMG` 0 to 0.04, `BOSS1` 0.88 |
| Guard | A guarding member's first blow that would take a third of its health grazes, as a sidestep does, at no cost; sidesteps come slower | `GUARD_SIDE` 1, `AGI_PER_SIDE` 5 to 8 |
| The Warrior's mana | His Strike brings more | `STRIKE_FLOW` by class (Warrior 1.5) |

Targets: every party of `study` with its best allies between 55 and 75%; `coop` and `solo` at 67 within 2; the
first boss won about 88% as met and the last about 83%; Guard on 8 to 15% of turns in every act; the Warrior
unable to pay on under 5% of his turns. Which allies a party takes is the party's choice as a run starts.

## The rest of the pools: twelve cards and four evolutions (prompts C3 and C4; Claude's call, Dec 16)

The review's pools have ten cards a class (seven upgrades and three knots) and eight evolutions that need no trait.
`rules/content/cards.json` has held seven a class and four evolutions since 0.2.0. This section is the rest. Every
new verb, condition, switch and field is code in the model first (C3) and in Java after (C4), does nothing for a
hero who does not hold the card, and gets a check on loaded dice. Where the model already has a key for a number,
the row uses it: never a second key for one number. The names in the "Rows" column marked (new) are proposals; the
model's own naming wins, and the report says what each became.

### The twelve cards

| Card | Class, kind, tag, cap | Text, one line a rank | Rows |
|---|---|---|---|
| Spark Tap | Mage, up, arcane, 3 | Your Strike brings 20% / 35% / 50% more mana; at III a Strike that hits on 15 or more fires Afterglow | A mod on the mana her Strike brings, `mul [1.2, 1.35, 1.5]`. Paint `own`, `from 3`, faces 15 to 20, `when hit`, `if skill [Strike]`, verb `afterglow` (new) |
| Deep Well | Mage, up, arcane, 3 | 10% / 20% / 30% more mana | Mod `max_mana mul [1.1, 1.2, 1.3]` |
| Cinder Trail | Mage, knot of Kindle and Long Glow, fire | An Afterglow on a burning target passes its Burn to one more enemy | Paint `own`, faces 1 to 20, `when hit`, `if afterglow, tgt_status [burn]`, verb `spread s burn` (new) |
| Hot Blood | Warrior, up, blade, 2 | Onrush once more a rest / twice more | A mod on the uses of his class power, `add [1, 2]` |
| Grudge | Warrior, up, guard, 3 | An enemy that hits you on 15 or more is marked: your next blow that hits it does 20% / 30% / 40% more | Paint `foe_any`, faces 15 to 20, `when hit`, `if at self` (new), verb `mark` (new). Paint `own`, faces 1 to 20, `when hit`, `if tgt_marked` (new), verbs `more [0.2, 0.3, 0.4]` and `unmark` (new) |
| Unbroken | Warrior, knot of Hot Blood and Scarred Hide, guard | Onrush also gives back a sidestep | Switch `ONRUSH_SIDE set [1]` (new) |
| Fortune | Healer, up, fate, 2 | A flip more a rest / two more | Mod `flips add [1, 2]` |
| Second Sight | Healer, up, fate, 3 | Once a fight you may spend your flip on an ally's die / twice a fight / and that ally takes a d4 on its next roll | Switches `ALLY_FLIPS add [1, 2, 2]` (new) and `ALLY_FLIP_D4 add [0, 0, 1]` (new) |
| Thread Turner | Healer, knot of Fortune and Second Sight, fate | Once a round you may spend your flip on an enemy's attack as it shows | Switch `FOE_FLIP set [1]` (new) |
| Watchman | Tank, up, guard, 3 | Step In covers the round's first two attacks / first three / and a covered attack that shows 10 or less is turned on you | A mod on how many attacks a round Step In covers (base 1), `add [1, 2, 2]`. Paint `foe_any`, `from 3`, faces 1 to 10, `when any`, `if covered` (new), verb `turn_on_holder` (new) |
| Anchor | Tank, up, guard, 3 | While you guard, the ally beside you with the least health takes 10% / 20% / 30% less | Switch `ANCHOR add [0.1, 0.2, 0.3]` (new) |
| Shield Wall | Tank, knot of Buckler and Watchman, shield | An ally Step In covers gets a shield of a tenth of your health | Switch `STEP_SHIELD set [0.1]` (new) |

The simulated pick gives `w: 2.0` to Kindle, Wide Swing, Greater Mend and Buckler too (they gate the four
evolutions below), as it does to Frostbite, Heavy Hand, Radiance and Shield Slam.

### What each new piece does

- **`afterglow`**: the blow fires an Afterglow on this target as her reaction would (the same share, the same
  line, and it counts as an Afterglow for rows with `if afterglow`). It cannot fire another, and a blow whose own
  face already fired one fires no second.
- **`spread s`**: the target's status, with the turns it has left and its strength, is laid on one other living
  enemy that does not have it: the one `strike at another` would pick. None such: nothing happens, nothing is said.
- **`mark`, `unmark`, `if tgt_marked`, `if at self`**: a mark sits on an enemy for one holder (by seat) until his
  next blow that hits it, or the fight's end. `at self`: the roll is an attack whose target is the holder.
- **`ONRUSH_SIDE`**: when Onrush is declared he gets one sidestep back, never above his most.
- **`ALLY_FLIPS`, `ALLY_FLIP_D4`** (Second Sight): when another party member, hero or creature, has made an attack
  roll and its own flip is decided, a living holder with a flip in hand and a use left this fight may turn one of
  that roll's dice over. The simulated player does so by the rule a hero's own flip follows (the kill, or the
  `FLIP_GAIN` share), and only when the roller did not flip. It costs her a flip and a use. With `ALLY_FLIP_D4`
  the roller takes a d4 on its next attack roll, as Kindly Light gives one.
- **`FOE_FLIP`** (Thread Turner): when an enemy's attack roll on a party member is read as a hit or a crit, once a
  round, a living holder with a flip in hand may turn its kept die over (a face f becomes 21 less f), before any
  `foe_any` row is read; the rows then see the turned face. The simulated player does so when the turned die no
  longer lands, and the blow would have downed its target or done a fifth of the target's full health or more.
- **Step In's count, `if covered`, `turn_on_holder`** (Watchman): an attack is covered when Step In acts on it.
  `turn_on_holder`: the attack's target becomes the holder, if he lives and is not its target already; the same die
  is read against him (his Armour or Ward, his sidestep, his shield), and his own reactions may answer it.
- **`ANCHOR`**: from his Guard until his next turn starts, damage to the living party member in a seat next to his
  with the smallest share of health (a tie: the lower seat) is cut by that share, after every other factor.
- **`STEP_SHIELD`**: an ally whose attack Step In covers first gets a shield of that share of the Tank's full
  health (his `shield` mods apply); the covered attack then meets it.

### The four evolutions

| Skill becomes | Needs | Deed | Text | Rows |
|---|---|---|---|---|
| Lava Wave: Magma Tide | Kindle II | `kills:Lava Wave` at 1 ("an enemy killed by Lava Wave") | Burning enemies it hits take their Burn at once | Paint `own`, faces 1 to 20, `when hit`, `if tgt_status [burn]`, verb `tick` |
| Cleave: Whirling Edge | Wide Swing II | none | Every target after the first reads the better side of the die | Field `rest_best_side: 1` (new): for each target after the first the kept die is read as the larger of the face and 21 less the face |
| Mend: Green Mend | Greater Mend II | none | Also ends Burn and Chill; what it heals past full is a shield, up to a tenth of the ally's health | Fields `cleanse: [burn, chill]` (new) and `overheal: 0.1` (new; with Mercy's Edge the larger share holds) |
| Bulwark: Keepwall | Buckler II | none | Your shield also covers the ally beside you with the least health, at half | Field `share_shield: 0.5` (new) |

Rank II and few deeds follow what 0.2.1 learned: at rank III and a deed each, four heroes reached 0.28 evolutions
a run. Turning a die over is the game's own verb for a die, so Whirling Edge paints and does not push.

### Lines

As the cards' lines: `    <holder>'s <card>: <what happened>`. Second Sight: `    Healer's Second Sight: Bear's 4
becomes a 17`. Thread Turner: `    Healer's Thread Turner: Brute's 16 becomes a 5`. Whirling Edge marks a turned
die in the roll's own line the way a flip is marked.

### Proof (the model, prompt C3)

With `CARDS=0` every fixture is reproduced byte for byte and `check_d20.py` passes. New checks: one on loaded dice
for each new verb, condition, switch and field; the offers again over 2,000 (no dead card, no card twice in an
offer, a knot shown by the third offer it could be). `card_errors` knows every new name. The card fixtures
(`run_log_cards.txt`, `run_lines_cards.txt`) are made again by their tools, since the pool grew. `cards_d20.py`
also prints each evolution's count a run by name. Measured with `cards_d20.py 300 coop solo SET=play`: every card
offered and taken, no dead offer, knots and evolutions a run. The retune is the main session's.

### The Java side (prompt C4, after C3 is read and merged into the Java branch)

`Paint` gets the same verbs and conditions, `Param` the switches, the skills the three fields. Second Sight and
Thread Turner each ask the player with the pieces the flip's question already uses ("Turn Bear's die with your
flip?", "Turn the Brute's die with your flip?"), and are offered only when the turned die reads better, as a
hero's own flip is. Proof: the fixtures made again from the model and printed by Java line for line, every test
green from fresh reports.

## The Ranger's pool: ten cards and two evolutions (prompts C5 and C6; Claude's call, Dec 16)

The Ranger's core is in the model behind `RANGER` (`night/m4`, prompt R1; the review's class spec, section 5). The
spec's own upgrade table is not built: most of its rows are a percentage only, and growth paints (the cards'
section above). This is her pool in the cards' format. Names are working names and wait on Angel with the class's.
C5 is the model's side, C6 Java's, as C3 and C4 were. Everything here is offered only to a Ranger, so with
`RANGER=0` no offer, draw or fixture moves.

### The ten cards

| Card | Kind, tag, cap | Text, one line a rank | Rows |
|---|---|---|---|
| Keen Fletching | up, bow, 3 | Aimed Shot does 10% / 20% / 30% more | Mod `mult@Aimed Shot mul [1.1, 1.2, 1.3]`; `w: 2.0` |
| Barbed Heads | up, bow, 3 | Pinning Shot's Stagger is read 2 / 3 / 4 lower; at III it lasts a turn longer | Mods `rider_off@Pinning Shot add [-2, -3, -4]`, `turns@Pinning Shot add [0, 0, 1]` |
| Warning Shot | up, hunt, 3 | A shot of yours that hits on 16 / 15 / 14 or more an enemy whose shown move aims at your back rank Staggers it | Paint `own`, faces one pair a rank, `when hit`, `if reach arrow, tgt_aims back` (new), verb `status stagger 1` |
| Deep Quiver | up, hunt, 3 | 10% / 20% / 30% more mana | Mod `max_mana mul [1.1, 1.2, 1.3]`; `w: 2.0` |
| Second Shaft | up, hunt, 2 | A crit of yours gives your next shot the higher of two dice / and half this shot's cost back | Paint `own`, faces 1 to 20, `when crit`, `if reach arrow`, verb `edge` (new); from rank 2 also `mana of cost x 0.5` |
| Swift Nock | up, hunt, 3 | Follow Shot answers a foe brought under 25% / 30% / 35% of its health | Mod `FOLLOW_AT add [0.05, 0.10, 0.15]` |
| Steadier | up, fate, 2 | Steady once more a rest / twice more | Mod on her power's uses, `add [1, 2]` |
| Chain of Kills | knot of Second Shaft and Keen Fletching, hunt | The shot after a Kill Draw costs nothing | Switch `KILL_FREE set [1]` (new) |
| Pinning Rain | knot of Barbed Heads and Deep Quiver, bow | Arrow Rain Staggers each enemy it hits on 15 or more | Paint `own`, faces 15 to 20, `when hit`, `if skill [Arrow Rain]`, verb `status stagger 1` |
| Marked Prey | knot of Swift Nock and Warning Shot, mark | Your Follow Shot that hits your Quarry is a crit | Paint `own`, faces 1 to 20, `when hit`, `if follow, tgt_quarry` (both new), verb `crit` |

### What each new piece does

- **`if tgt_aims back`**: the target's shown move, as the party sees it this round, aims at a back-rank member of
  the holder's party or at the back rank as an area. A creature that shows nothing, or whose shown move is spent,
  does not match.
- **`edge`**: the holder's next shot keeps the higher of two dice, exactly as a Kill Draw's does (the same state:
  one waiting, not two; it cancels against one reason for the lower as hers does). It draws nothing itself.
- **`KILL_FREE`**: while a Kill Draw's die waits, the shot that will spend it costs no mana (a Signature is free
  already). The simulated player knows the shot is free.
- **`if follow`**: this blow is a Follow Shot. **`if tgt_quarry`**: the target carries a Quarry laid by the holder.

### The two evolutions

| Skill becomes | Needs | Deed | Text | Rows |
|---|---|---|---|---|
| Aimed Shot: Heartseeker | Keen Fletching II | `kills:Aimed Shot` at 2 | A hit on 17 or more is a crit against a staggered enemy or your Quarry | Paint `own`, faces 17 to 20, `when hit`, `if tgt_status [stagger]`, verb `crit`; the same row again with `if tgt_quarry` |
| Arrow Rain: Hailstorm | Deep Quiver II | none | Every target after the first reads the better side of the die | Field `rest_best_side: 1` (Whirling Edge's) |

### Her numbers, to try while the cards go in

The first measure (R1, 300 runs, the review's numbers, no cards): alone with Bear, Wolf and Owl she clears 40.3%
beside the Mage's 65.3%, and with two Wolves and the Owl 6.7%: short of damage and of staying power, while Kill
Draw (about two refunds a fight) is not the risk the review feared. Try, each as its own measured row before both:
Aimed Shot's weight 2.0 (1.7) and Piercing Shot's 1.8 (1.5). Do not bring her to a rate by her numbers alone: a
hero alone gets her own weights (`SEAT_LONE`) from the main session, as the four classes did.

### Proof (C5, the model)

With `RANGER=0` every fixture byte for byte. Checks on loaded dice for each card and each new piece. `card_errors`
knows the new names. The offers over 2,000 for a Ranger: no dead card, no card twice, a knot by the third offer it
could show. `cards_d20.py 300 Ranger/Bear+Wolf+Owl Tank+Warrior+Ranger+Healer SET=play RANGER=1`: every card
offered and taken, knots and evolutions a run by name.

## The Skald's pool: ten cards and two evolutions (prompts C7 and C8; Claude's call, Dec 17, on the kit S4 left)

**Where she stands** (main after S4's merge; `S1-REPORT.md`, sections S3 and S4): behind `SKALD`, in the model and
in Java. Her kit is Strike (a spell), Jeer at level 1 (1.4, Buffet), War Chant at 3 (the skill she lets go at 9),
Rousing Air at 5, Tempo at 7, Dirge at 9 (1.0 on a rank, Chill), the Signature Anthem, the power Encore. Her rule:
a pool of Verses (`VERSE_START` 1, `VERSE_MAX` 3); a party attack roll that misses is rolled again for a Verse and
the better die stands (`REFRAIN` 2), a roll that only grazes while her pool is full (`REFRAIN_GRAZE` 1); her hits
feed the pool (`VERSE_ON_HIT` 1). This is her pool in the cards' format. Names are working names and wait on
Angel with the class's. C7 is the model's side, C8 Java's. Everything here is offered only to a Skald, so with
`SKALD=0` no offer, draw or fixture moves.

### The ten cards

| Card | Kind, tag, cap | Text, one line a rank | Rows |
|---|---|---|---|
| Deep Lungs | up, verse, 2 | The pool holds 1 / 2 more Verses | Mod `VERSE_MAX add [1, 2]` |
| Bright Voice | up, verse, 2 | A fight starts with 1 / 2 more Verses | Mod `VERSE_START add [1, 2]`, never past the pool's most |
| Battle Rhythm | up, verse, 3 | A Verse that turns a roll into a hit gives her 2 / 3 / 4 mana | Paint on the roll a Verse turned (new condition `verse`: the new die stands and reads a hit or a crit), verb `mana` of a plain amount (new if the verb only knows a share of a cost) |
| Sharp Tongue | up, jeer, 3 | Jeer's Buffet is read 2 / 3 / 4 lower | Mod `rider_off@Jeer add [-2, -3, -4]` |
| Lingering Note | up, verse, 2 | 1 / 2 unspent Verses carry into the next fight | Switch `VERSE_CARRY add [1, 2]` (new): a fight's pool starts at the larger of its start and what was left, up to this many more |
| Counterpoint | up, fate, 1 | When a Verse's die also fails, a second Verse may roll again | Switch `VERSE_TWICE set [1]` (new): Refrain spends a second Verse on the same roll when the die that stands after the first still misses (or still grazes, where a graze is answered) |
| Marching Beat | up, tempo, 3 | Tempo frees a skill of up to 24 / 28 / 32 mana | Mod `TEMPO_MAX add [4, 8, 12]` |
| Grand Chorus | knot of Deep Lungs and Bright Voice, verse | A Verse whose die shows 15 or more is not spent | Switch `VERSE_KEEP set [15]` (new): the Verse returns to the pool when its own d20 shows this face or higher |
| Last Stanza | knot of Counterpoint and Lingering Note, fate | Once a fight, a blow that would fell an ally grazes instead | Switch `LAST_STANZA set [1]` (new): the first hit or crit of a fight that would take a party member to 0 is a graze, as a sidestep makes one; if the graze still fells, it fells |
| Driving Beat | knot of Marching Beat and Battle Rhythm, tempo | The skill Tempo frees keeps the higher of two dice | Switch `TEMPO_EDGE set [1]` (new): the state Kill Draw and `edge` use, laid on the ally Tempo is cast on and spent by the freed skill's roll |

No card reads War Chant alone: she lets it go at level 9, and a card that reads only a skill let go is dead (the
Ranger's first draft had two).

### What each new piece does

- **`if verse`**: this roll was turned by a Verse (its new die stands and reads a hit or a crit). The card's holder
  is the Skald whose Verse it was, whoever rolled.
- **`VERSE_CARRY`**, **`VERSE_TWICE`**, **`VERSE_KEEP`**: read where the pool is filled at a fight's start, where
  Refrain fires, and where a spent Verse is taken off. `VERSE_TWICE` adds one draw, a second new d20 right after
  the first: write it into the order of draws, and `odds_d20.py` works its chances out again. The simulated
  player's price of a Verse (`verse_value_miss`) learns the three where they change it; say how.
- **`LAST_STANZA`**: read where a guard's sidestep is read, after it. It is the Skald's, for any party member, her
  included. Told in the log as the sidestep is, with her card's name.
- **`TEMPO_EDGE`**: draws nothing new; the freed skill's roll reads one more reason for the higher of two dice.

### The two evolutions

| Skill becomes | Needs | Deed | Text | Rows |
|---|---|---|---|---|
| Jeer: Cutting Rhyme | Sharp Tongue II | `buffets:Jeer` at 3 (three enemies Buffeted by Jeer; a new count if none like it exists) | A Jeer that hits on 15 or more also Staggers | Paint `own`, faces 15 to 20, `when hit`, `if skill [Jeer]`, verb `status stagger 1` |
| Dirge: Requiem | Deep Lungs II | none | Each enemy Dirge hits on 12 or more gives the pool a Verse | Paint `own`, faces 12 to 20, `when hit`, `if skill [Dirge]`, verb `verse 1` (new: one Verse into her pool, up to its most) |

### Proof (C7, the model), then C8 as C6 was

With `SKALD=0` every fixture byte for byte. Checks on loaded dice for each card and each new piece. `card_errors`
knows the new names. The offers over 2,000 for a Skald: no dead card, no card twice, a knot by the third offer it
could show. `cards_d20.py 300 Skald/Bear+Wolf+Owl Tank+Warrior+Skald+Healer SET=play SKALD=1`: every card offered
and taken, knots and evolutions a run by name, and beside them how many Verses a run were spent, kept (Grand
Chorus), carried (Lingering Note) and rolled twice (Counterpoint). C8: the export with her cards, the Java port
line for line (her two fixtures made again by their README commands must match the port), `SkaldTest` for each
card, the simulated player. Then **her weights with the cards in**, by the Java simulator (`tune 1000 play
SKALD=1 ...`, then each fitted weight read at 2,000 runs, and a second reading 0.01 either side of each lone
weight, because their slope is steep: about 2 to 3 points a hundredth): `SEAT_W.Skald` for Tank, Warrior, Skald,
Healer near 67%, and the four `SEAT_LONE.Skald/...` near 66%. Measured and fitted, not set: the set the game
plays stays as it is.

## The Skald's second rule: a Verse rolls a failed blow again (prompt S3; Claude's call, Dec 16)

**Why.** As the spec has her (S1, S2: `night/m6`, merged behind `SKALD=0`), she clears 0.8, 0.0, 6.6 and 0.1% alone
and 30.4% in the Mage's seat (Java, 1,000 runs), and her Verses are worth 0 to 8 points to a party. The ceiling is
in the rule, not her numbers: a d4 can only lift a graze (a fifth of the party's rolls, already worth half a blow)
and does so 2 times in 3. One Verse is then worth about a twelfth of a blow. A seat has to be worth about one
member's turn every round.

**The second rule** (model first, then Java, in the change-rule order; every number a key):
1. **Refrain rolls again.** A party member's attack roll that misses or grazes spends one Verse of the first living
   Skald in seat order who has one: one more d20 is drawn and the better of the dice stands (the small dice stay as
   drawn; the roll is then read once more, so a crit, a rider and every card read the die that stands). Once per
   roll; a roll read by several targets fires if any target's reading misses or grazes, and the one new die counts
   for all. Never on a heal, a shield or an enemy's roll. The draw: one d20 after the roll's Buffet d4s. `REFRAIN`
   2 selects it; 1 keeps the d4 as built (for the record and the checks); the played value is 2.
2. **Her blows feed the pool.** An attack of hers that hits or crits (Strike, Jeer, Dirge) adds a Verse
   (`VERSE_ON_HIT` 1), up to the pool's maximum. War Chant adds 3 (`CHANT_VERSES` 3, the pool's size).
3. **Her Strike is always a spell** (read against Ward, a bolt), whatever her Might and Mind say.
4. **The simulated player** prices a Verse by what it does: for each party roll before her next turn, the chance
   it misses or grazes with no Verse already answering it, times what a second die adds on average (work it out
   from `odds()`: the better of two rolls against the roll that failed), and a Verse kept past this round at the
   same price while the pool has room. War Chant, Encore and Anthem are priced from that; Tempo by the turn of
   Strikes it saves an ally who cannot pay for its best skill.
   Counterpoint's card (the pool's draft) then reads: a second Verse may follow a first that failed again.
5. Checks on loaded dice (a miss rolled again into a hit, a graze into a crit, a worse second die leaves the first,
   once per roll, the several-target case, nothing on a heal or an enemy's roll, the pool's feed and its cap, the
   draw's place), her two fixtures made again, `SkaldTest` in step, every `SKALD=0` fixture byte for byte.
6. **Readings** (Java, `tune 1000 play SKALD=1`): the eight parties of S1, and per run the Verses spent, the rolls
   they turned (miss to graze, to hit, to crit; graze to hit, to crit) and how often each song was sung. Then
   three more rows to show where her numbers stand: Jeer at 1.4 (1.1), Dirge at 1.0 (0.8), `VERSE_MAX` 4.
   The aim is the Mage's seat: Tank, Warrior, Skald, Healer near what four heroes clear (67%). Alone she gets
   her own weights from the main session, as every class did. Do not tune past those rows.

## The Skald's numbers and how a Verse is spent (prompt S4; Claude's call, Dec 17)

**Where S3 left her** (main `6972b7a`; `S1-REPORT.md`, section "S3"): the second rule lifts the Mage's seat from 30.4%
to 35.9% (Java, 1,000 runs; four heroes 69.4%). A run spends 47.8 Verses and 27 of every 34 readings they turn are
a graze made a hit, so a Verse is still worth under half a blow. Her own blows are small (her Strike 0.6 of her
Magic, Jeer 1.1 from level 3 and let go at 9, Dirge 0.8 on a rank) and until level 3 she has no blow but the
Strike. Jeer at 1.4 read 42.3% and Dirge at 1.0 read 39.7%; a larger pool read nothing.

**S4, in the change-rule order, model then Java, each number a key or a field as its kind is:**
1. **Her kit**: Jeer at level 1 and War Chant at 3 (they swap), and the skill she lets go at 9 is War Chant, not
   Jeer. Jeer 1.4. Dirge 1.0.
2. **A Verse answers a miss first.** `REFRAIN_GRAZE` 1 (the played value): Refrain fires on a roll that misses
   any target; on a roll that only grazes it fires only while her pool is full (a Verse her next hit would
   otherwise waste). 2 keeps S3's play (any miss or graze); 0 never answers a graze. The simulated player's price
   of a Verse follows the rule it plays under.
3. Checks and `SkaldTest` in step, her two fixtures made again, every `SKALD=0` fixture byte for byte, `skald1`
   still S1's play roll for roll.
4. **Readings** (Java, `tune 1000 play SKALD=1`): S3's eight parties, with per run the Verses spent and what they
   turned. Then her weights, measured and not set: `SEAT_W.Skald` at 0.5, 0.7 and 0.9 for Tank+Warrior+Skald+Healer,
   Tank+Skald+Mage+Healer and Tank+Warrior+Mage+Skald; and each of her four lone parties at
   `SEAT_LONE.Skald/<allies sorted by name>` 0.4, 0.55, 0.7 and 0.85 (a lone party's key is written as the table's
   others are, for example `SEAT_LONE.Skald/Bear+Owl+Wolf`). From those rows give, by a straight line between the
   two readings either side of 66%, the seat weight that puts the Mage's seat at 66% and the four lone weights,
   then read each fitted weight once at 2,000 runs. Do not write any of them into `SETS["play"]`.

## The run's economy, second step: the party's pay, then events as checks (prompt E2; Claude's call, Dec 17)

**Where E1 left it** (`E1RUN-REPORT.md`; main after its merge): gold, the trader and doors that promise are in the
model behind `GOLD` and `DOORS=2`, off and held from the export. Its readings showed the pay is wrong in kind:
gold is paid to each hero while a potion or a food is priced for the party's stock, so four heroes end a run with
about 1,471 gold unspent and a hero alone spends everything (the Mage alone 66.7% to 51.3%, four heroes 70.0% to
72.7%, 300 runs).

**Step 0, the party's pay** (`PAY_SPLIT` 1 the new default under `GOLD`; 0 keeps E1's pay to each hero): a fight's
pay is the party's, split evenly among its heroes, the remainder to the first heroes in seat order; an ally
carries none. So a hero alone and four heroes earn the same. Pays become multiples of twelve so every split is
whole: `PAY_FIGHT` 12, `PAY_ELITE` 24, `PAY_MINI` 36, `PAY_BOSS` 48, `PAY_TRAP` 12. Every later amount of gold in
this prompt is the party's and is split the same way. Read the four parties again with `econ_d20.py`, then at
`P_POTION` 15 and 20, and say which price leaves each party within about 8 points of its rate without the keys.

**Events on the road, as checks on the d20** (the run lane's item 2: `docs/review-2026-12-16/run/SPEC.md`; Angel
decided long ago that an event on the road stands between fights, with gold won or lost; a check on a visible d20
whose failure always costs something is the draft's line). Behind `EVENTS` 1, the road's door that E1 left empty:
- An event is data (`rules/content/events.json`, a new file with its loader and a checker of its own, as the
  cards have): a name, one line of what is seen, two or three answers, one of them with no roll. An answer with a
  roll names its DC and who fits.
- The check: one member rolls a d20 and adds `BONUS`; a member who fits (a class, a style or an ally by name,
  never a stat) rolls two dice and keeps the higher; one other member may help: a d4 is added (`HELP_DIE` 4) and
  the helper shares a failure's cost. A hero's flips work as on any die. The die is read as a blow is: a crit
  (the roller's crit face or a natural 20), a hit (the DC or more), a graze (short by `GRAZE` or less: the hit's
  gain with a cost), a miss (the cost).
- No event twice in a run. Across runs an event's weight falls to `EV_RECENT` 0.25 once seen and comes back after
  a run without it: the model's `run()` takes the seen list as an argument, and the tools pass none.
- The outcomes use a short vocabulary, each word a function: gold (the party's), food, a potion, a share of health
  healed or hurt (each member or the roller), a share of mana, a flip each, the Dungeon gains or loses a die, an
  ambush or an elite at the next fight, a named creature joins the next fight, the next doors shown for what they
  are, two dice on each hero's first blow of the next fight, a status on the party or the roller at the next
  fight's start, a reroll or a fourth card at the next level's offer, the next trader's prices cut. A word the
  model cannot do yet (a trinket) is left out of the event that names it, and said so.
- The fifteen events of the spec's table, with these changes: every "gold each" is the party's gold as Step 0
  splits it; fits that name a style or a class that does not exist (Crusader, Dawn Priest, Juggernaut, Ice Mage,
  "Luck 6+") are replaced by what exists, so that each of the six classes and each of the three ally kinds fits
  at least three events; names are our own.
- The simulated player: which answer it takes (the roll's expected gain against the sure answer, by the party's
  state), who rolls (a member who fits, else the best crit face), who helps (the member with the most health to
  share a cost). Written down as rules.
- Draws: each new draw's place in the description's order. With `EVENTS=0` no draw moves and every fixture is
  byte for byte.
- Checks on loaded dice for the engine (each degree's outcome, the fit's two dice, the help die and the shared
  cost, a flip, no repeat, the recent weight) and one for each event's four outcomes; two fixtures (`run_log_events`
  seeds 1 and 2, `run_lines_events` 100 runs, both `SET=play GOLD=1 DOORS=2 EVENTS=1`, coop and solo) with their
  README lines; everything new held from the export; nothing under `src/`.
- Readings (300 runs, the four parties of E1): clear rate and minutes; events met a run; each answer's share (over
  85% is a false choice: list those events); each degree's share; gold, food, health and potions in and out by
  event; what an event costs or pays on average against the fight it stands in for. No retune.

## Traits in the model: marks and scars a hero earns (prompt T1; Claude's call, Dec 17)

**Why**: Angel, Dec 16: "New traits". The growth lane's spec is `docs/review-2026-12-16/growth/SPEC.md` §4 (its
tables are the draft this prompt changes) and §0 (paint, never push; growth as data). Nothing of it is built.

**What a trait is.** A lasting line on one hero: a **mark** helps, a **scar** hinders. A hero earns one from what
happened to that hero in a run, as the log can count it. Allies hold none.

**The rule, as built** (behind `TRAITS` 1; the default 0 moves no draw and keeps every fixture byte for byte;
every new key is held from the export, as E1's are):
- A hero holds at most `MARK_MAX` 2 marks and `SCAR_MAX` 2 scars. A new one past that replaces the oldest of its
  kind. A hero never holds the same trait twice.
- A trait is earned by a **deed**: a count per hero that reaches a number, over the run or inside one fight (the
  evolutions' deed counters, `cdeeds`, are the pattern: widen them, do not build a second engine). It is given
  at the end of a fight that was won, with a log line ("Mage earns Clear Head"). A fight that was lost gives no
  scar and counts no deed toward one, so a loss cannot spiral; the one trait a lost fight gives is Hard Lesson.
- A scar leaves when its own clearing deed is done (a log line), and with `GOLD` the trader sells the clearing of
  one scar for `SCAR_PRICE` 30 of the party's gold (the simulated player buys it when no potion or food is
  wanted first).
- **The lock** (`LOCK` 1): once a run a hero may lock one mark. A locked mark is never replaced and is the one
  thing that goes home: `run()` takes `kept` (seat: mark id; the tools pass none) and returns each hero's locked
  mark. The simulated player locks the first mark a hero earns. No other trait outlasts the run.
- Left out and said so: a scar taken by choice as a run starts for more mastery (mastery is not in the model).
- **Traits are data.** `rules/content/traits.json` with its loader and checker, as the cards have: an id, mark or
  scar, one line of text of eight words at most with faces as numerals, `earn` (the deed, its count, run or
  fight), for a scar `clear`, and what it does as a card's rank says it: `mods` through `param`/`sparam` and
  `paints` through the verbs `paint` already has. A trait's paints follow the cards' stacking (like paints on one
  face keep the larger). Where a trait needs a word the verbs lack, add the verb once, for cards too.
- **Paint, never push**: a trait changes what a face does once rolled, or rations a tool (a flip, a d4, a second
  die kept), and never adds to a roll or lowers Armour or Ward. Crit faces stay capped at 17.

**The twenty**, from the spec's tables with these changes. Names are our own: any name here that you know as a
perk, quirk, feat or trait of another game or of the tabletop game gets a new plain name, listed in the report.

| Mark | Earned by | Rule |
|---|---|---|
| Greatfeller | the killing blow on a mini-boss or boss | against a mini-boss or boss, crit one face lower |
| First Foot | first to act in 5 fights | the order roll keeps the higher of two dice |
| Grave-Warden | 10 undead destroyed | a blow's status lands on an undead on a graze as well |
| Lucky Streak | three natural 20s in a run | one more flip a rest |
| Stoic | a crit survived | the first crit on you each fight is a hit |
| Back to the Wall | a fight won under a tenth of your health | once a fight, under a third, your next roll takes a d4 |
| Clear Head | 3 fights ended at full mana | each fight starts with 20% more mana |
| Shield-Friend | 5 blows meant for an ally taken by you (a Taunt, a cover, a goad) | once a fight, a blow that would fell an ally beside you is a graze |
| Nerve | 5 sidesteps in a run | one more sidestep a rest |
| Beastwise | 8 Wolves killed | against Wolves and Bears, crit one face lower |
| Hard Lesson | a boss or mini-boss fight lost and tried again | against that creature a natural 1 is a graze, not a miss |
| Iron Gut | 10 potions drunk in a run | potions heal 25% more |

| Scar | Earned by | Rule | Cleared by |
|---|---|---|---|
| Shaken | fell twice in one fight | your first roll each fight keeps the lower of two | a fight won without falling |
| Fumbler | three natural 1s in one fight | a 2 also reads as a natural 1 | two crits in one fight |
| Haunted | felled by an undead | undead crit you one face lower | an undead destroyed by your crit |
| Spent | out of mana in 3 fights | 15% less mana | 2 fights ended at half mana or more |
| Rattled | cowered or lost a turn to a status twice | the order roll keeps the lower of two | first to act in 2 fights |
| Limp | felled by a blow from the back rank | one sidestep fewer a rest | a camp with food |
| Butterfingers | a potion drunk at nine tenths of health or more | potions heal 20% less | 3 fights with no potion |
| Bitter | your class's reaction missed its chance 5 times | it fires once a fight only | it fires 3 times in one fight |

A rule here that the model cannot say within about thirty lines of its own, or a deed the log cannot count, is
replaced by one of the same theme that it can, and the swap is listed. Bitter's reaction is the class's own
(Payback, Afterglow, Vigil, the Tank's cover or Taunt answer, the Ranger's Follow Shot, the Skald's Refrain when
`SKALD` is on); a class with none gets no Bitter. Counts are first guesses: move a count when a trait is earned in
under 5% or over 60% of runs, and say the count used and why.

**The simulated player**: its rules for the lock, for buying a clearing, and for any trait that asks a choice,
written down in words in the model's description.

**Draws**: where each new draw sits in the description's order (a second order die, a d4, a second first roll).

**Proof**: checks on loaded dice for the engine (the caps, the oldest replaced, a locked mark kept, a lost fight
gives no scar, `kept` in and out, the trader's clearing) and one for each trait's earning, rule and clearing;
`check_d20.py` passes; `export_d20.py --check` current with every new key held; with `TRAITS=0` the existing
fixtures are byte for byte (run their commands); two new fixtures (`run_log_traits` seeds 1 and 2,
`run_lines_traits` 100 runs, `SET=play TRAITS=1`, coop and solo) with their README lines; nothing under `src/`.

**Readings** (a small tool, `rules/tools/traits_d20.py`; 300 runs a party; coop, solo, Tank and Healer each with
Bear, Wolf and Owl, the Ranger with the same): traits a hero holds at a run's end (the aim: 2 to 3 earned in a
full run, a scar held at the end in about half of runs); each trait's share of runs it is earned in, and for a
scar how it left (its deed, gold, never); the clear rate with `TRAITS` on against off (the aim: within 3 points,
which at 300 runs is inside the noise, so say so); the same with each hero starting with a kept mark. No retune.

## The Skald through the stage, the road and the HUD (prompt R6; Claude's call, Dec 17)

As R3 did for the Ranger (`R3-REPORT.md` is the pattern): with `SKALD` on in a copy of the rules, a whole run
plays as the Skald from the class question to the last boss, through the road, the stage player and the HUD's
command builder. No rule changes (a log event may gain arguments, as R4 and R5 did). With `SKALD=0`, which is what
the game plays, nothing a player sees changes. Nothing new for the client to parse: no markup change, no new
`.ui` construct, no new texture (her twelve pictures are in the kit since K3), and no Hytale name that is not
already in the repository (the PC is off: no asset can be read, so she stands as the stand-in the first four
classes use).

- **The class question**: `Road.classes(k)` gives "Skald" as the sixth cell while `k.SKALD != 0` (the bar has
  nine). Her card: rank the back, power Encore, reaction Refrain.
- **Her moves** (`actions.json`, hand-written; reach and area are read from the rules, never from her name): her
  Strike and Jeer fly as a spell at one enemy; Dirge rolls over a rank; War Chant, Rousing Air and the Signature
  Anthem are the party's (the support templates, Anthem with its title); Tempo goes to one ally. Timings inside
  `BarTest`'s budgets.
- **Verses, the thing to get right**: the player must see the pool and see a Verse work.
  - Her plate's tag says "Verses 2" (nothing at none), one of the plate's words in `StagePlayer.words`, so
    `PlateTruthTest` holds it at every ask. It moves when a Verse is spent, when her hit feeds the pool
    (`verseFed`), and when War Chant, Encore or Anthem fills it (`verses`).
  - A Refrain (`refrainAgain`): the roll's first die is shown failing as today; then "Refrain" is said over the
    Skald, the die is shown again with the new face, and the blow is read on the die that stands, with one
    outcome, one number and one bar change. The move's length grows by one short beat and stays inside the
    budgets. If the new die does not stand, the first reading stays and the Verse is seen to be spent.
  - `refrain` (S1's d4, which the game does not play) gets the same word and no more.
- **Tempo and Anthem**: a plate word on each member who holds one ("tempo", "anthem") until its roll spends it,
  from the rules' own state; the freed skill's cost shows as free on the bar if the bar can say it with pieces it
  has, else a line on the skill's card.
- **Encore**: her power on the power button as the four powers and Steady are (`Battle.power`): quick, the pool
  fills, a note says so. The simulated player in the tests presses it where the rules' player does.
- **`Deck`**: lines for her kinds (War Chant: the Verses it adds; Tempo: the ally's next skill up to its mana is
  free; Anthem: each ally's next roll keeps the higher of two and the pool fills; Encore; Refrain on her class
  card as the other reactions are), each within the card's width.
- **Tests**: a whole-run test as `RangerPlayTest` (the six cells, her run, each of her moves seen, a Refrain seen
  with its two dice, a count of each); `PlateTruthTest` gains Skald/Bear+Wolf+Owl and Tank+Warrior+Skald+Healer
  under a copy of the played rules with `SKALD` on, cards on and off, and reads zero with no net sync;
  `TeeTest` holds the forwards; `UiMarkupTest` holds six cells and that "Verses 3, Tempo +1" fits under every
  plate; `BarTest` her timings. The pace: `pace 200 play SKALD=1` with her in the Mage's seat against without.

## The run's economy, third step: events that can fail, then camp actions (prompt E3; Claude's call, Dec 17)

**Where E2 left it** (`E2RUN-REPORT.md`; main after its merge): events on the road are in the model behind
`EVENTS` 1 with `DOORS=2`, fifteen of them as data. Its readings: ten of the fifteen are false choices for every
party (one answer taken over 85% of the time), because a check almost never fails (misses 1% to 4%, grazes 3% to
9%): a member who fits rolls two dice, a helper adds a d4 on top, and a flip lifts nearly every graze or miss
(a natural 1 turns into a 20). And in nine events the answer with no roll is "nothing".

**Step 1, a check that can fail** (two rule changes, each a key that keeps E2's rule one value away):
- `EV_FLIP` 0: no flip is spent on an event's die. The die is read as it falls; a flip belongs to a fight.
  (1 is E2's rule.)
- `EV_HELP` 1: a helper's d4 is offered only when the roller does not fit, so two dice and the d4 never stack.
  (2 is E2's rule; 0 is no help.)
- Read the four parties again (`econ_d20.py`, 300 runs each): each degree's share, and which events are still
  false choices. `check_chances` and `odds_d20.py events` follow the two keys.

**Step 2, two answers worth taking** (content: `rules/content/events.json`, with its checker and the table of
outcomes in the checks): go through the fifteen and change what the first step left false, by these rules.
- The answer with no roll pays something small and sure, in another coin than the roll's gain (health, mana, a
  flip, a potion, a food, a little gold), worth about a third of the roll's hit: a sure sip against a gamble.
  "Nothing" stays only where walking away is the story (the Dicers, the Keeper).
- A miss costs about what a hit pays, and a graze gives the gain with about half the miss's cost. A cost may be
  the next fight's (an ambush, a creature that joins, a status at its start) so that it is felt.
- Where a third answer fits the story, add one that rolls for another member's fit (a second way in for another
  class or ally), so that who is in the party changes which answer is best.
- DCs stay on the three steps 12, 15, 18. Move an event a step only when its answers cannot be made even.
- Aims, read at 300 runs a party over coop, solo, Tank and Healer each with Bear, Wolf and Owl: at most three of
  the fifteen with one answer over 85% in every party; no answer under 5% in every party; of all checks rolled,
  misses 10% to 25% and grazes 10% to 20%; an event still costs or pays less than the fight it stands in for.
- Each of the six classes and three ally kinds still fits at least three events.

**Step 3, camp actions** (the run lane's item 4: `docs/review-2026-12-16/run/SPEC.md` §4; behind `CAMP_ACTS` 1,
default 0, held from the export): a camp costs a food and heals as today; then each standing member, allies
too, takes one action, and no action is taken twice at one camp (`CAMP_ONCE` 1), so a party of four picks four of
the ten. The ten as the spec has them, with these changes: Track shows a door more at each deal until the next
camp (every door is already shown under `DOORS=2`); Tell tales and Haggle exist only with `EVENTS` and `GOLD`;
Forage's check is an event's check (its DC 13, no flip, a fit for the Ranger, the Wolf and the Bear). The
simulated player's pick is a rule in words (what the party lacks: health, food, dice held by the Dungeon, a boss
ahead), not a table by class. Draws in the description's order; with `CAMP_ACTS=0` every fixture is byte for
byte. Checks on loaded dice for each action. Readings: each action's share by party (under 5% or over 50% is
flagged, with what would mend it), and the clear rate with the key on against off. No retune: one retune of the
whole economy comes after this step, and it is the main session's.

**Proof**: `check_d20.py` passes; `odds_d20.py` 0 differ with the two keys covered; `export_d20.py --check`
current with every new key held; every fixture with the new keys off is byte for byte (the two events fixtures
are made again, because their defaults moved: say so in the README rows); two new fixtures for camp actions
(`run_log_camp` seeds 1 and 2, `run_lines_camp` 100 runs, `SET=play GOLD=1 DOORS=2 EVENTS=1 CAMP_ACTS=1`, coop
and solo); nothing under `src/`.

## H1 and U1 (Dec 21): the handover, and cards that change what a move does

**H1.** `docs/handover-2026-12-21.md` is the brief for the session that takes the project on: Angel's words of
Dec 21, the seven standing instructions read from them, where things stand, four lanes of work each delivered as
one large group, and the first session's plan. A prompt for that session needs three lines: read `CLAUDE.md`, read
the brief, carry it out.

**U1.** Build the d20 tab's last section, "Cards that change what a move does" (`docs/design/d20-draft.md`), in
the order of the `change-rule` skill. Behind a key (`CARDS2`), so today's set plays roll for roll with it off.
1. The model first: the five new rule pieces (a second target for a single-target move; a splash to a neighbour or
   a rank; a status that jumps when its bearer falls; ground that burns for a count of turns; damage carried over
   from a kill), each with a check in `check_d20.py`, then the cards and the five evolutions as rows of
   `rules/content/cards.json`.
2. Fold the fourteen flat bumps into the level curve and retune (`tune`), until four heroes and each hero alone
   clear within a point of today's rates on 2,000 runs. Print which cards the simulated player takes: a card
   taken in over 70% of offers, or under 5%, is mended or cut.
3. The export, the Java rules line for line, the fixtures, `mvn -q test`, `odds_d20.py`.
4. Each new thing is told on the plates and the cards (`PlateTruthTest`) and gets its beat on the stage, at first
   with the picture of the move it belongs to.

