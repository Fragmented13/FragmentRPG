# Lane y1-casts: what gathers in the hand and what flies (Dec 24, 2026)

Branch `lane/y1-casts`. Pictures: `before_after.png` (what flies), `before_after_2.png` (the evolutions), `casts.gif`, `evolutions.gif`, `wolf.gif`; facts for the tech notes: `TECH.md`.

## What there is now
**One body from the hand to the mark.** A wind-up brings a model together in the hand (or at the feet, the bow, the raised weapon); it grows for the whole wind-up and is itself what leaves: the same entity changes its clip and flies. One entity a cast, whatever it
trails (the trail hangs on the model). A move of which nothing flies lets it go in the hand (`Go`). `stage/Casts.java` (plain rules), `world/FormCue` shows it, `rpg/casts.json` lists the bodies, look.json's new table **`casts`** says who throws what: gathers, flies, lobs (thrown into the middle of several), falls (comes down on each), or none.

| What | Where it is seen |
|---|---|
| fire (a comet of coals), ice (a snow star that folds into a lance), light (petals that shut into a spear), storm (four copper splinters round a ball of lightning, a dart that goes in jumps), arcane (a gem in two rings of marks; the bolt stays the game's own, he loves it), earth (six slabs lifted round the feet), a mend (a sprig that grows, opens its flower and flies), a mend that costs somebody (the same, withered), plain steel (slivers of light and a glint at the raised weapon), a song (notes) | the band |
| void (a hole with a lit rim that the ground falls into), a boulder, a spear, a lit bomb that is lobbed into the middle of them, a web that opens as it flies, toadstools that shoot up and split, digging in (dust and pebbles) for beasts and fists | the enemies; every enemy and hero gathers something, or by name nothing (a rest, a howl) |
| **Our arrow, ten looks**: ash and steel; burning, frosted, copper, lit, violet, flint, void; the long shaft; the dead archer's of rotten wood and bone | Ranger, Skeleton Archer, the evolutions. An arrow rain is five arrows round each body it hits, for 0.9 s |

**The eight evolutions**: Stormshaft (copper, lightning behind it), Borrowed Fire (the arrows wear the last spell's element: seven looks), Night Watch (a lit arrow with its own lamp goes up, and night falls), Skewer (one shaft, vanes at one end and the head at the
other, through both and before them, not behind), Rodeo (a new way `mounts`: he lands on the shoulders and is there 0.6 s, and goes where the body goes), Coiled Blow (down on one knee from the moment it is laid until the blow: a pose a form can hold, `BODY pose`), Trophy (eight
things: hand, claw, fang, tusk, bones, rattle, hide, crown of tusks), Lava Wolf (`wolf6.py`: ours, 63 nodes, five clips; climbs out of a pool of lava, runs, bites at 383 ms, lies down and sinks).
**Built in blocks where it was a sticker**: great die, great shield (whole, cracked, in pieces), banner, thrown shield, bomb, the arrows that stand in the ground.

## How it was checked
- `CastsTest` (new, eight tests): every body is in the pack with the clips it names; one thing a cast, the same key from hand to mark, no jump as it leaves, there on time, gone after; nothing of the game's gathers any more; forms hold what they shoot; the Rodeo's half
  second on the shoulders; the kneeling; a thing for every trophy.
- Classes run on the last code, all green: CastsTest, WornAssetsTest (14 tests), FormsTest, HawkTest, LookTest, TakesTest (after `takes.write`); EvolvedTest, BarTest, TricksTest, RangerPlayTest and FxAssetsTest were green one compile earlier (since then only `Casts.java` changed by the few lines
  that draw a bolt over from the hand to its way). **The whole suite was not run here** (your word of 01:38).
- The boot's reading of the pack (`boot_here.py pack`, port 5701): 0 faults, exit 0.
- What a cast costs (`reel6.py cost`): one model of 20 to 50 nodes in the air; a rain is one model a body it hits.
- Films of 32 moves and evolutions by `reel6.py`; every body on meadow, earth, sand and snow, at fight size and at half of it.
- `new_to_client.py 3d0eedd`: nothing new for models, clips, particles or .ui (the seven it names are Rpg_Road_Staff_Flame's, there before).

## What only his game can show
How strongly the fullbright parts bloom (I kept them in the middle of their ramps); whether the trail starts exactly behind the bolt; `HeroKneel` on the player's own hero, and on somebody's shoulders; where the bow and the raised weapon are in each class's own clips (the places are
`Casts.hand`: hand, bow, blade); the lamps on a real lawn.

## To know when you merge
- **Timings of mine** (actions.json): a bolt flies 360 ms (was 200) and Frost Bolt 320 (was 160), the time taken from recoil, linger and settle, so no move is longer. Rodeo's row holds him up for 620 ms. The Motion tab should say so.
- `Forms.Rope` has three fields more (first, last, near), `Casts.Look` two (falls, lies); `Bodies` reads BODY cues.
- `kin` on a line of a form's moment now means the element of the throw (what it borrowed first); before it was read only on events.
- `tools/fx_draw.py`: VOID, MOSS, SILK are y4's three lines, word for word.
- `worn4.py` lost the drawings I replaced; `worn3.py`/`worn4.py` export calls casts6 and wolf6. `python3 design/render/worn4.py export` then `tools/forms_rpg.py` writes everything; `takes.json` is written anew.
- `Reel` takes the Ranger, and `form "<name>" <n>` its nth scene; `reel6` lets a stand-in kneel.
- The page says the band is seen from its left: it is its **right** side (the drawings are made for that).
- Calm version: the lamps are off (`FormCue.unlit`); sparks flicker, but only on a hand's breadth.

## Left for a second round
The arrows that stick in a body (`Worn_Pins`, worn3) are still the plain old ones beside ours. The Skald's and the allies' own bolts could each have a colour; the meteor (`Rpg_Shot_Rock`), the sun beam and the lightning are still drawings; area spells (Explosion, Lava Wave, Black Hole) still send the game's own wave over the ground.
