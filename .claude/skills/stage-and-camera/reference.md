# Seats, shots and stances: the standing text

Moved word for word out of CLAUDE.md on 2026-12-16, when that file was cut to what every session needs.
The text is as it stood then; a line that is changed later is changed here.

- A timing changes in the Motion tab first, then in `actions.json`. `BarTest` is the tab's bar for a skill: a skill
  whose cue list fails it is not built, however it looks.
- A fight's seats, its shot and an attacker's stance are worked out in `dev.fragment.rpg.stage.Stage`, which has no
  Hytale in it, and `Lineup` lays them in the world for a fight and for `/rpg stage` alike. Nothing in the world side
  places a unit by a number of its own.
- The stage's maths is held the same way (`StageTest`: cover against cases worked by hand, 240 formations in which
  nobody stands in or covers anybody, 2,280 stances; `StageDataTest`: `stage.json` ships the numbers those tests
  hold, every unit of the rules has a box, the fights the rules can make stand clear). A number of the stage changes
  in `stage.json` and in those two tests' constants together. `StageTable` (a test-side main: `java -cp
  target/classes:target/test-classes:<gson jar> dev.fragment.rpg.world.StageTable [camera.fov=50 ...]`) prints how
  the named fights stand, away from the game; `/rpg stage` prints the same in it.
