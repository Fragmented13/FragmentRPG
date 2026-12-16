# Effects, props, a hit's feel, bolts and stops: the standing text

Moved word for word out of CLAUDE.md on 2026-12-16, when that file was cut to what every session needs.
The text is as it stood then; a line that is changed later is changed here.

- The pack's particle assets are generated: `python3 tools/fx_rpg.py` writes `assets/Server/Particles/FragmentRPG`
  (systems, flipbook spawners) and, with `--pixelfx <checkout outside the repo>`, the trial textures in
  `assets/Common/Particles/FragmentRPG`; `FxAssetsTest` checks them; neither is edited by hand. A name of the game's
  spawner goes into a system only after it was read in Assets.zip, and onto `FxAssetsTest`'s list. An effect of our
  own is looked at with `/rpg check 9 <name> [feet]` before `look.json` or a move names it; a trial (`Rpg_Trial_`)
  is in no fight. A pixelfx flipbook's `clip` keeps only a part of pixelfx's own frame (the slash: its sparks fly
  far, and a frame too tall makes a prop that dips under the floor). A sheet holds exactly the frames its spawner
  plays. A flipbook drawn here (`OWN`) is drawn with `Levels` (ramp levels; `put`, `disc`, `ring`, `ray`), one ramp
  of seven colours or two, and a shape that changes every frame; running the script with no checkout writes those
  again and leaves pixelfx's as they are. A hit that is to be followed is one motion (Angel, Dec 9, of the first
  arcane hit: "only seen for like 3/4 frames ... teleports through its animation"): each drawing is the last one a
  little further on and nothing appears at a new place; it inks a tenth of its frame or more through half its
  drawings; its first two drawings read on a white creature (the flash) and its last ones stay in colours that
  show on a lawn. `python3 tools/fx_rpg.py ink <name> [out.png]` prints the ink by drawing and lays the drawings
  on a lawn, on white and on a night ground: look at that before the game.
- A prop (a model of ours that stands on the ground, with one clip) is generated too: `python3 design/render/prop3.py
  export` (run from `design/render`) writes its models, texture and clip under
  `assets/Common/Items/FragmentRPG/Props`, its model assets in `assets/Server/Models` and
  `src/main/resources/rpg/props.json`; `PropAssetsTest` holds them (every file there, the numbers the clip's, at rest
  nothing above the ground, the clip's end hides every shape, 255 nodes and 512 px at most, no fight's data names a
  trial); none is edited by hand. A sound a prop's beat names is read in Assets.zip first and goes onto that test's
  list. Its rest pose is under the ground and its last key hides everything: that is what keeps a prop from showing
  before and after its clip. A part that must show by night is fullbright (a model takes the world's light, not its
  own lamp's) and painted no lighter than it should glow (near-white blooms to white). A prop is looked at with
  `/rpg check 16 [glow] [full] [packet]` before a move stands one.
  A flat prop (drawings on quads, hung at a chest's height: `FLATS`) has `"BlendingDuration": 0` on its animation (the
  default blends it in from under the floor over 0.2 s), no `Light` in its model asset, and **no lamp** if it is a
  prop of a fight (Angel, Dec 5; `PropAssetsTest`). A trial may carry one in `props.json`, set by the server in steps
  and put out before the drawing ends: little green in it (a lawn gives green back), a radius of 3 or less, only
  dying down. The flash behind it is a little larger than the target, no more. It has two higher copies, written
  by `with_levels` (`_Mid`, `_High`: the same prop hung higher, lifted after it is painted so that it shows its
  prop's texture; `props.json` `chest` and `of`): a hit is one size, and a taller unit takes a copy. It is
  looked at with `/rpg check 17 [slash | bite | fire | blade | arrow | arcane] [a creature: bear, archer, warrior
  ...] [special] [dark | a lamp as one word: 0.39f.3_83.28c.3_417.off]` by day and by night (the last four words are
  the hits of Dec 6, `Checks.DRAWN`: each beside what a fight played for that hit until 0.1.26; a check will not
  start while another runs, so wait its 31 s out). A model's texture is 512 px at the most and a strip is one quad with
  its frames stacked: a 64 px drawing goes eight to a strip. A quad is as tall as its frame times its `stretch` over
  64 blocks and must stay under twice its `chest`, or the prop dips under the floor (`PropAssetsTest`). Its flash
  and its flying blocks take a ramp by name (`PAINTS`: hot, steel, bone, arc; ice is its own). It says what it is fitted by (`fits`: the wolf's height, read
  from `clips.json`; `front`: where its drawings hang), and its blocks' random numbers are seeds in `FLATS`, not
  drawn from its name: renaming one must leave its files the same bytes. A prop enters a fight by being named in
  `look.json` (`effects.land.<element>`, or `lands` for a unit's move); `LandingTest` and `LookTest` hold that
  every name there is a prop that is fitted and no trial. A new hit is a trial first (`Rpg_Trial_`, check 17,
  Angel's eyes), then renamed.
  A hit prop is placed for an eye, never for the lane: `Prop.place` asks `Stage.hit` with the eye of the shot in
  use, and a check passes its own camera's (no eye is Stage's own rule: square on to the unit). It stands over the
  middle of the unit's box, not over its feet (0.1.27: a Trork's body is a third of a block ahead of its feet), so
  a creature's box in `clips.json` must be true ahead of and behind its feet. Its size and its copy are Stage's too (`Stage.scale`, `Stage.level`,
  `stage.json` "hit"): the world passes the unit's box and whether the rules call it special, and no number of its
  own. A flipbook pixelfx does not have is drawn in `tools/fx_rpg.py` (`OWN`: the bite, the fire burst, the arrow's hit, the arcane hit), never by hand in a file. A new flat prop gets its `lean` from `prop3.py` (the ink's middle over
  the clip); `PropAssetsTest` holds it. Look at a new hit at both ends of the line in a real fight, not only in
  check 17, whose camera looks square at its target.
- A hit's feel is data and two rules. The timings and the weights are the stage's (`actions.json` `flash`,
  `weights`; the Motion tab first), what plays them the world's (`look.json` `flash`, `sounds.lands`, `hit-heavy`,
  `hit-crit`, `hit-kill`, `sounds.volume`, `flight.lead`; a sound's name is read in Assets.zip first and goes onto
  `LookTest.HIT_SOUNDS`). Rule one: a camera move during a fight goes through `BattleCamera` (`shot`, `shake`),
  which keeps where the client's picture is; a camera update sent past it at another speed snaps whatever glide is
  on its way. Rule two: a ModelVFX that should be there at once has `AnimationRange` 1 to 1; one that comes in
  through noise shows a frame of speckles. `/rpg check 18 [flash | weights | glide] [slash | bite | ice | fire |
  blade | arrow | arcane]` shows each (with a trial's word, the whole hit has that trial as its picture), and
  `tools/study/camera_motion.py` (run in the VM on a Game Bar clip) prints how the picture moved.
- A bolt is seen only if something flies and flies long enough. What flies is the world's (`look.json` `flight`:
  a model asset by element, the game's or ours; an element with none gets puffs of `effects.travel` along the
  way), how long is the stage's (a template's `travel`, or its `flight` when the move reaches its target as a
  shot: the Motion tab first, `BarTest`). The server flies a model in its travel less `flight.lead` (80 ms) and
  never under half of it, so a short travel leaves little to see: a caster's Strike had 120 ms, flown in 60,
  until 0.1.30. `cues N` prints every move's beats; read it before judging how a move shows.
- A hit's stop is the stage's number and one lever. The lengths are `actions.json` `weights.<weight>.stop` and
  `stopAfter` (the Motion tab first); `BarTest` holds that a stop never reaches the next hit of its move and that
  the flash lasts as much longer. Whatever stops the player's time goes through `world/Tempo.java` and gives it
  back on every way out (a fight's end, a player's leaving, a check's clear): a client left slow stays slow.
  Whatever is in step with the player's machine waits a stop out: the camera by its own clock
  (`BattleCamera.pause`), a prop's clip by `Runner.held`. What the server times (an entity effect's length) is not
  stopped, so the stage adds the stop to it. `/rpg check 18 stop [world] [still]` shows seven stops on one hit, and
  `tools/study/still_frames.py` reads a recording for the frames that stand still. The player's own character is
  moved only by `Battle.place` (a Teleport a tick), never by a velocity: `/rpg check 18 hero` shows why.
