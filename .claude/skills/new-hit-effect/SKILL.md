---
name: new-hit-effect
description: Use when a hit effect, flipbook, particle system, prop, bolt, flash, camera shake or hit stop of FragmentRPG is drawn, changed, tried or put into a fight. Gives the path from a trial to a fight, the generators, the tests that hold them, and the rules a drawing is held to.
---

# A new hit effect, from trial to fight

Everything here is generated and held by tests: no asset is edited by hand. `reference.md` beside this file is the
standing text (particles, props, flat props, a hit's feel, bolts, stops) and must be read before a generator is
changed. Until the art pass (Angel, Dec 12: the game first, its art after) a new effect gets one quick pass that
still reads in the game.

1. **Say back which part is meant** when Angel names a move: the gather at the hand, the bolt, or the landing, with
   one picture, before building. Read the stage's cue list (`cues N` of the simulator) for the move's beats first.
2. **Draw.** A flipbook pixelfx does not have is drawn in `tools/fx_rpg.py` (`OWN`) with `Levels`: one ramp of seven
   colours or two, a shape that changes every drawing. A prop or a flat prop is built in `design/render/prop3.py`
   (`FLATS`, `PAINTS`).
3. **Hold the drawing to the rules** before the game: `python3 tools/fx_rpg.py ink <name> [out.png]`.
   - One motion: each drawing is the last one a little further on; nothing appears at a new place.
   - It inks a tenth of its frame or more through half its drawings.
   - Its first two drawings read on a white creature; its last ones show on a lawn.
   - Lines are 2 px or wider in a 64 px frame.
   - More measures to add are in the design doc's tab "Tools and research" (the checklist).
4. **A trial first.** Name it `Rpg_Trial_<Name>`. `python3 design/render/prop3.py export` writes the pack's files and
   `props.json`; `python3 tools/fx_rpg.py` writes the particle assets. `PropAssetsTest`, `FxAssetsTest` pass. A trial
   is in no fight.
   What a body wears or holds is made by `design/render/worn3.py`, `worn4.py` (the evolutions), `worn5.py` (the new enemies), `wards6.py` (shields,
   stone, iron) and `gear3.py`. What a friend is given (a mend, a stronger blow, a die, mana) is no hit: it stands round the body (`props.json` "round",
   drawn by `wards6.py`), is named in `look.json` `effects.aid`, `gives`, `heal` and `guard` or in a row of `tools/forms_rpg.py`, and ends by itself.
   `python3 tools/boot/boot_here.py film` plays the enemies' takes to a robot on the real server here: no fault may be left in the log.
5. **Look in the game** (the `drive-fight` skill): `/rpg check 9 <name> [feet]` for particles, `/rpg check 16` for a
   block prop, `/rpg check 17 <word> [creature] [special] [dark]` for a flat prop by day and by night,
   `/rpg check 18 [flash | weights | glide | stop | hero] [word]` for the feel. Then a real fight, at both ends of
   the line.
6. **Angel's eyes.** A new drawing goes to him as a board before it is called done.
7. **Into the fight.** Rename to `Rpg_Prop_<Name>` (the files stay the same bytes) and name it in `look.json`
   (`effects.land.<element>`, or `lands` for one unit's move). `LandingTest` and `LookTest` hold that every name
   there is a fitted prop and no trial. A sound's name is read in Assets.zip first and goes onto the test's list.
8. **Timings** change in the Motion tab first, then in `actions.json`; `BarTest` holds them.

Standing calls of Angel's: a hit glows and has no lamp; what has a body stands in blocks; a hit is one size, larger
only on a special enemy; it hangs at the chest of what stands upright; keep the Hytale style.
