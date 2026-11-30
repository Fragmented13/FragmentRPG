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
| P3.0 | Six faults (0.1.3) | Below |
| P3.1 | Stage and lens | After the stage mock |
| P3.2 | Interface kit | After Angel picks a look |
| P3.3 | Hit feel | After P3.1 |
| P3.4 | The party's moves | After P3.3 |
| P3.5 | The enemies' moves | After P3.4 |
| P3.6 | Sound and music | Alongside P3.4 and P3.5 |
| P3.7 | Flow | Last |

### P3.0: six faults (0.1.3)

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

