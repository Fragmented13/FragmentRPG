# bosses: the moments round a fight, the hand, stances (branch lane/a5-bosses)

**Tested only. Not booted, not seen in the game.** Commit, count and time of the suite: at the bottom. The clips lane's report of Dec 21 is `REPORT-a1-clips.md`.

## What is made

| Part | What it is | Where |
|---|---|---|
| Two bosses' own scenes | The Chieftain comes in (5.4 s), rages at half (2.7), falls (3.4); the Brute comes in (4.5), is full (2.3), falls (2.3). Every other boss or mini plays its rank's | `rpg/moments.json`, `stage/Moments`, `StagePlayer.write`, `world/SceneCue` |
| Every fight | Opens (1.3 s: the dead climb out, the rest run in), won (3.0; a boss 5.0), lost (3.0) | the same |
| One line a second, to judge by | The two built, a plan for the five that wait, the Chieftain's kneel; two storyboards out of the code's own seats and shots | `SCENES.md`, `scenes_chieftain.png`, `scenes_brute.png` |
| What a scene takes is kept in a ledger | Sky, camera, time, title, panels, ground, the boss's place: each is given back by the clock two ticks after the scene's end, whatever failed | `stage/Held` |
| Once a run | A player's profile keeps what each run has shown (the last six runs) | `stage/Profile.shown` |
| A click cuts a scene short | Not a boss's first coming in ever. What the band was to say after it comes sooner by as much | `Battle.skipScene`, `Saying.sooner` |
| The player's weapon in hand | Six items of ours with the game's models that can do nothing; his own things are on disk first, and given back at the end, on leaving, at the next login | `world/Hands`, `heroes.json` hands |
| Nobody stands as their neighbour does | Four different idles whoever is picked (400 bands tried); while the player thinks, now and then one stirs | `stage/Idles` |
| The camera | Low, belly, near, wide, over a shoulder: worked out from the seats | `stage/Shots` |

## What a scene may never do: one test each

| Never | Test |
|---|---|
| Hold the player longer than its length | `MomentsTest.aSceneIsOverWhenItsTimeIsUp`: each cue lost, and all of them lost from any moment on |
| Leave anything of his behind | `whoLeavesInTheMiddleHasEverythingBack`: left at every tick of every scene |
| Come twice in a run | `noBossComesTwiceInARun` |
| Hide who acts next | `whoActsNextIsNeverHidden` |
| Tell less in the calm version | `theCalmVersionTellsTheSame` |
| Say a number the rules do not have | `theLinesSayTheRulesNumbers` |
| Have somebody stand before the boss, or the name over its face | `ShotsTest`, 576 shots and 240 shoulders |

These hold the plain side. The world side (`SceneCue`, `Hands`, `Battle`) compiles and was read, nothing more.

## First boot

`/rpg check 25` plays the Brute's moments without a fight, `/rpg check 25 chieftain` the Chieftain's; `enters told half falls won lost opens` pick some.

| Look at | If it is wrong |
|---|---|
| **The log, first**: six new items `Rpg_Hand_*` and five new clip sets (`Rpg_Archer, Rpg_Band, Rpg_Trork, Rpg_Wolf, Rpg_Zombie`; `Rpg_Brute` grew). The model paths inside were read in Assets.zip on Dec 21 and could not be read again here | Items: `heroes.json` hands `"on": 0`, or delete the folder `Item/Items/FragmentRPG/Hands`: the hand stays empty, as before. Sets: the clip does not show, the rest plays |
| The weapon in the hand at rest and in a strike; the hotbar and off hand back after the fight, after leaving in the middle, after `/rpg stop` | the same switch |
| The staffs' idle for the two who hold them otherwise (`Longsword:Idle`, `Spear:Idle`): their 2000 ms are copied by hand from `heroes/CONTACT.tsv` | run `tools/clip_times.py` in the VM |
| Where the game puts the name (style `Major`) and whether it covers the head | the `title` lines of `moments.json` |
| The camera in a clearing: low shots behind grass, trees behind the eye | the `shot` and `creep` lines |
| The sky to dusk and back; the night of a journey still there after it | the `light` lines, with `light-back` |
| The ground broken by steps and the axe, and whole again | the `lay` lines, `leaves` in `comes` |
| Time: a third, a half, never stuck | the `slow` lines |

Every part of a scene is a line in `moments.json`: taken out, it is not there, and the scene is as long as before. `/rpg calm on` takes shake, creep, orbit, slow time and sky away in the game, without a build.

## What the lead must do

1. **Merge.** Main is in it. What clashes with the open lanes because of this branch (git merge-tree, Dec 22, 13:10; what already clashes with main is left out): a4-sound: SoundCue; a6-forms: Cue, StagePlayer; b-java: RpgCommand; c-foot: BattleCamera; c-road and d-enemies: Cue, Battle, clip_times.json, clips.json.
2. **Check numbers**: 24 is sound's, 25 the moments'. The help texts in `Checks`, `RpgCommand` and `RpgPlugin` list both or neither.
3. **A new piece of the interface that is up while moves play** goes into `SceneCue.PANELS` (now `#RpgRail`, `#RpgParty`, `#RpgFoes`; `UiMarkupTest` holds the names). Marks are away by themselves; numbers follow the body.
4. **The five new bosses** (`FOES=2`): the plan is in `SCENES.md`; a new moment is one call where the rules tell it, `StagePlayer.moment(unit, "kneels")`, and a scene of that name.

## Open (not in this merge)

- `Rpg_Brute:Getup` is made and not used.
- `OnFoot.leftWorld` does not take back a journey's own night hour or camera when he leaves between fights (the fight's part is done).
- `moments.json` could have one line that leaves a part (title, sky, camera, time) out of every scene.
- The other three idles that are the same file as another's stay as they are for people who are never in one band.

## For status, the log and the Motion tab

- Status: bosses come in, have a moment and fall in scenes of their own (check 25); the hero holds his class's weapon; not seen yet.
- Motion tab: a boss's last blow stops time for 0.4 s, the longest stop in the game (`actions.json` last); a fight opens in 1.3 s, a boss's in 5.4 at most; after a win the fight ends with its scene (3.0 s; it was 2.6 s of standing).
- Facts for the tech notes: `TECH.md`, "The moments".

## The proof

- Commit df72607 on `lane/a5-bosses`, then main's log merged in (documents only).
- The suite once, without TablesTest (the wrapper leaves it out): 81 classes, 897 tests, **1 failed**: `UiMarkupTest.noSourceNamesAnElementTheMarkupLacks`, because `SceneCue` put
  the panels' names together in code. They are written out now, and that class passed after it with MomentsTest, ShotsTest and HandsTest (38 tests). The whole suite was **not** run a second time.
- Nothing was booted. Nothing was seen in the game. The storyboards are drawings of boxes, not renders of the game.
