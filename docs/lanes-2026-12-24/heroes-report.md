# Lane y6-heroes: the band grows before his eyes

Branch `lane/y6-heroes`. Pictures for Angel in this folder: `before_after.png` (his phone), `ten_in_three_steps.png` (the ten side by side), `grows.gif`, `in_a_fight.gif`, `at_the_gate.gif`. New facts: `TECH.md`. The script that draws the pictures: `board.py`.

## What there is now
- **Weapons of our own in three steps**, another shape at each: Mage's staff (hedge branch with a coal, brass moon with a crystal, burning crescent), Yarrow's the same in ice, Healer's (birch crook with a bud, blossom, two wings), Cobb's lantern, the Warrior's axe and Hester's long blade, sword and shield (Nell's with her daisy inside), bow. Thirty held models in `design/render/gear6.py`, 8 to 59 nodes. From step 2 on most play a clip of their own; at step 3 all but the bow's.
- **Clothes in three steps**: land 1 a belt, land 2 a shoulder piece on both arms, land 3 a cloak, in the class's colours; the Ranger's quiver has three steps too. Faces, hair and what they wore stay. A class's cloak takes the place of a cape of their own.
- **The step is the land's number.** It is read from the land they stand in, so a saved journey comes back with the right things and nothing is saved. Fights off the road take it from the level.
- **The player's own hero** holds his class's weapon of the step in a fight. On the road he carries the same shape without flames (`Rpg_Road_*`): a child of the game's weapon, so that a first blow still counts.
- **The moment** (`world/Arms`, 4.5 s, once): through the gate of the next land the others stand before him, one after another they lift what they carry in a burst of light, and one line says the names. It stops nothing: he can walk on.
- **Data**: `heroes.json`, block `steps` (who holds what, who wears what, the names). `"on": 0` brings back everything as it was.
- **To look at it at once in his game**: `/rpg check 22 band 1`, `band 2`, `band 3` (or `Nell 3`).
- **Films**: `reel6.py` now shows our own heroes instead of plain stand-ins; `--step 0|1|2|3` (default 1). Its GIFs are much smaller than they were.

## How it was checked
On the last Java and assets (96cdf583; after it only a comment in `reel6.py`):
- `StepsTest` (new), `HeroesTest`, `HandsTest`, `WornAssetsTest`: 24 pass.
- `new_to_client.py 3d0eedd`: nothing new. `heroes_rpg.py check`: 85 files as the data has them.

On earlier states of the branch, **not run again**:
- **The whole suite was stopped on your word, so it is not finished**: 805 passed, none failed, up to there. The last set never ran (`rules/`, 26 classes). After it came only the last bow's picture and the text of check 22.
- **Boot `pack`: 0 faults, but before** Cobb's lantern (three items, three models) came in and the three widest things were made narrower. It wants one more run on the joined branch.
- Boot `journey`: a robot walked the first land and through the gate (log: "better arms, step 2: Ember Staff, Watch Sword, Toothed Axe, Blossom Staff"), 0 faults. A second start with the saved journey came back in the things of land 2, without the moment. **Both before** the others were made to stand turned to him with their heads following him: that part of `Arms` is compiled, not booted. The third land's gate was never walked.
- The pictures and films are our renderer's, on our own bodies.

## What only his game can show
1. How each thing lies in the hand in the class's clips, above all the great axe, and the bow: its joints are those of the forge's short bow, but the fight plays the clips of the set `Bow`.
2. The worn pieces over the game's real coats and plate. They fit the measured body; a thick coat or a plate shoulder may poke through (look at Nell, Otto and Barnaby first).
3. How much of the picture the road weapon takes before his own eyes.
4. The moment at the gate: the places, the light, the line.

## What you must know to merge
- `worn4.py export` calls `gear6.export()`. After it: `tools/hands_rpg.py`, then `tools/heroes_rpg.py`.
- Shared files with small edits: `heroes.json` (`steps`), `OnFoot` (`arm`, `carries`, `step`, `crossed`), `Battle` (`step`, `member` takes one more argument), `Band.stand`, `Hands.of` (one more argument), `HomePeople`, `FightsReel`, `Checks` (22), `reel6.py`.
- `Rpg_Road_Staff_Flame` is now a child of the game's mithril staff, so `new_to_client.py` names nothing new any more, in items either.
- The scenes lane may take over `Arms.shows`.
- The Warrior's road weapon was the game's longsword; it is an axe now, like the one he fights with.
- Cost: what the band of four holds and wears is about 125 nodes in land 1, 250 in land 2, 335 in land 3.
- For the tech notes: `TECH.md`. For the design doc, as Claude's call of Dec 24: steps by land, the names, no flames on foot.

## A second round
The player's own hero gets the weapons but not the clothes: his look is his own. The game dresses players with armour items; belt, shoulders and cloak could be such items of ours. It needs one try in his game first. The rest is whole.
