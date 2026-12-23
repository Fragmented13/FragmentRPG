# The lands' enemies, finished on the stage: report of the lane `foes3` (Dec 22)

Branch `lane/g-foes`, at 71179a0: `join/all` (e828c9d, and with it `main`) merged in, compiled, nothing left uncommitted. All six points of the page are done. With the new enemies on, a player can
see what each of the 36 does, read it on its plate and on its card, and look at every trick in one film without a journey. Still off for everybody (`FOES=0`).

## What is made

1. **What a player reads.**
   - **Deep wound**: the end of a hero's health bar that cannot come back is hatched dark red behind a pale mark, the number beside it is what
     that hero can still be brought to ("53/62"), and a small picture beside the plate has how much it is. A click on a hero's plate opens that hero's card, which
     says "Deep wound: 22 health can't come back until this fight is over." and one sentence for whatever else is there (tied up, stared at, in the spores).
   - **The trick's word on its creature's plate** ("Door: 3 hits", "Heat 2 of 3", "Pulled: you"), 22 letters at most; a plate without one stays low. The
     card of a creature that is pointed at says what it does and what to do about it.
   - **Whom a told blow reaches**: all of them are marked, its own friends too (Great Mace). An order a trick forbids says which
     ("Behind the door: break the door first", "It is under the ground: nobody can hit it").
2. **The moves the stage could not do**, as ways of lane `forms`' own `Paths` and `Going` (no second one of any): in among the band and thrown out again, pulled
   to the front (the player's own character too), thrown and walking back, out of the ground beneath whom it strikes, over to our side for good,
   in at its own seat or running in from behind, called back where it fell. A creature's turn that strikes nobody (a chant, a bell, a dish, a sprout) is an action
   now: its name is shown, it gathers and lets go, and what came of it is seen as that lands.
3. **The drawings** (`design/render/worn5.py`; blocks at 64 pixels, all our own): sword and lit sword, door, spear, dish, flask, blue drop, bump, spore cloud; five lines
   between two bodies (silk, gaze, void, root, tongue); nine colours of a body (cold, three heats, ice, storm, steel, arrow, spell); the hatched wound and its picture.
   Mist, lantern, mark and lit charge were there already and are used.
4. **The lands' bosses' last moments**: the Chieftain on his knees, the Feastmaster has had enough, the giant freed, the giant in rubble (`docs/design/moments.md`). These bosses
   had no scenes at all before, because the rules hold them for common creatures; now they come in with a name and a line as the others do.
5. **`/rpg check 21 foes`** (`foes 1`, `foes 2`, `foes 3`, `foes Spider`): 29 takes, one line of plain words over each, `/rpg stop` ends it. A land takes about a
   minute and a half, all three 4.7 minutes here (page: three): 160 seconds are the takes themselves. It changes no rule and nothing of a journey.
6. **On the real server here**: the boots below. `boot_here.py film` is new: a robot is shown the whole film.

## Pictures (`/home/claude/swarm-2026-12-21/foes3/`)

`land_1.png`, `land_2.png`, `land_3.png`: every take in its moments, through the fight's own camera (bodies are our stand-ins).
`foes_worn.png`, `foes_lines.png`: every new drawing beside its creature's box at the size it has in a fight. `hud_board.png`: plates, wounded bars, cards. `work/`: the logs of the boots, and the program that holds two builds against each other.

## How it was checked

| What | Result |
|---|---|
| The whole suite | **not run on this branch**: stopped at the lead's word, who runs it at the join |
| The 27 test classes of what was touched, on the merged tree (21dae7e) | 222 ok, 1 red: `FoeTakesTest`, red by chance (the stage gives what two bodies do at one moment in an order that differs from start to start). It compares without that order now (625836a) and was green in every run since. After the last change (33c2a88) four classes again: 16 ok; on the last tree (71179a0) five: 26 ok |
| `boot_here.py pack` with the new assets | 0 faults; every name it stood in for is the game's |
| `boot_here.py film`, all 29 takes on the real server | twice, before the merge and on the merged build: DONE in 299 and 287 s, 0 lines of fault; noted were only names of the game's files, which are not here |
| `boot_here.py journey 7 --rules FOES=2,WOUNDS=1,RD.FOE=0.4 --until 2.1.1` | DONE after 1140 s: the whole first land, 7 fights won (Spider, Sentry, Doctor Witch, Root Spirit, Fen Stalker, Brute, Ghoul ...), at its end the Chieftain in 12 rounds with his kneeling, his rage and his fall. Three lines of fault: the second land was still being made as the server stopped |
| 126 fights on the test board (`FoesPlayedTest`) | everybody stands where the rules have them at every question; every way of moving occurs |
| The markup against the client's rules (`UiMarkupTest`, `UiFitTest`, `hud_proof.py` on 38 screens, all 36 cards) | 0 faults |
| Every sheet and board | looked at with Read, and mended until it read |

**With FOES=0 nothing changes.** Whole journeys were played by the same little program on both trees, and every cue with every one of its fields written to a file: 413 fights,
647,322 cues, my branch and `main` the same byte for byte (the set the game plays, and 0.7.0's); on the merged build against `join/all` once more, 148 fights, 326,490 cues, the same. Beyond that the
new code of the world side asks `FOES` or `WOUNDS` first, and `FoesHudTest` holds that today's enemies are drawn with the commands they had. What is there either way: hidden elements in the markup,
and assets nobody uses.

## First boot

**This build changes what the client parses** (`Foes.ui`: a hidden label in each row, `Party.ui`: two hidden groups on each health bar; both are copies of kinds that stand beside
them). By the project's rule it is staged until his game has been seen to start with it.

Then `/rpg check 21 foes 1`, `2`, `3`. What only the game can show, and what turns it off:

| Look at | If it is wrong |
|---|---|
| Colours a creature wears (Golem's heat, Bear's hide): the tint on Hytale's own textures | `/rpg stage set forms.extras 0` |
| The player's own character pulled by the Toad: it is moved by a teleport a tick | `/rpg stage set forms.hero 0` |
| The Fen Stalker behind the band: is it still in the picture, and can it be clicked there | `/rpg stage set forms.ways 0` (bodies stay and slide) |
| A joiner (Root Spirit, Tentacle) is made under the ground and put into its seat a tick later: does the client draw a slide up | `comes` in `tricks.json` |
| The Larva's growth in steps, and whether the Crawler that follows fits its size | `/rpg stage set forms.grow 0` |
| The freed giant beside the band: the picture is the widest there is (21 blocks to the side) | `crosses` in `stage/Paths` |
| How the drawings sit on Hytale's real bodies: sword in the chest, door before the goblin (fitted to the boxes of `creatures.json` only) | `at` in `worn.json` |
| Sounds: names are the game's, measured by the sound lane, but never heard with these pictures | `tricks.json` |
| All of it | `/rpg rules foes off` |

## What the lead must do

- Run the whole suite at the join. `TakesTest` (the evolutions' takes) compares cues in their order as `FoeTakesTest` did; I have not seen it red, but if it ever is by chance, this is why.
- Merge the branch. `CLAUDE.md`'s list of generated files gains `rpg/foe_takes.json` (`FoeTakesTest` with `-Dtakes.write=true` writes it, whenever `tricks.json` or the stage changes);
  `design/render/worn5.py` belongs with `worn4.py`; `boot_here.py film` belongs in the `ship-build` and `new-hit-effect` skills.
- `docs/status.md`: "the new enemies are finished on the stage, off until his look: `/rpg check 21 foes`". `docs/tech-notes.md` gains `TECH.md`. A line for the build log is the first paragraph above.
- After his look: `foes` on for everybody (the set `foes` laid with `play`), and with it the balance numbers of lane `foes`.

## Weak, or left

- The takes stand on flat ground with a band at full strength; a trick in a fight comes with whatever else is going on. Only a filmed journey shows whether it still reads.
- On the sheets the Fen Stalker stands at the left edge: the sheet keeps the first picture. In the game the picture is fitted again when it lands there.
- Six creatures have no trick and no take (Wolf, Trork Warrior, Aberrant Brute, Zombie, Ghoul, Skeleton Archer); the Food Bearer and the Great Void Eye are seen in their bosses' takes.
- The robot walked the first land only, and did not meet Mosshorn and Hedera there; they and lands 2 and 3 were on the real server in the film alone.
- `forms.ways 0` with `FOES=2`: who lands among the band stays where it struck until it is thrown out, then slides home.
