# The band stands in the fight: report (Dec 21, 2026)

Branch `lane/d-heroes`, worktree `/home/claude/wt/d-heroes`. Five commits on top of 7e62540, ready to merge (see "To merge").

## What it does
Every hero's seat that no player fills is now one of the story's ten, in their own clothes, with their own weapon and under their own name. Which of
a class's two comes is picked by the run's seed, so a run keeps its people when it is saved and gone on with. When a fight is won they cheer. If one
cannot be brought in, the skeleton stand-in takes the seat and the log has one line. The Skald has nobody and keeps the stand-in.

**Since 21:41 the band is younger** (his word: "on the younger side"): ten grown people, 22 to 34, same names and files. The table is as they are now.

| Class | Person | Look | Nearest thing, where the game has no such part |
|---|---|---|---|
| Mage | Quince, 24 | dark tousled hair, blue star hat, spectacles, plum robe and coat with gold, flame staff | |
| Mage | Yarrow, 26 | long loose silver hair, blue eyes, night-blue gown and coat with gold, ice staff | a silver circlet with blue stones, more a tiara than a thin band |
| Warrior | Barnaby, 31 | the biggest, ginger, short beard, dark green with gold, red and gold gauntlets and greaves, great axe | |
| Warrior | Hester, 27 | dark skin, black high ponytail, wine-red coat over black, tall boots, longsword | |
| Healer | Linnet, 22 | long chestnut curls, yellow ribbon, white and gold dress, white cape, winged staff | |
| Healer | Cobb, 33 | dark hair tied up, stubble, rolled white sleeves, leather vest, long cream scarf, lamp on a staff | |
| Tank | Nell, 25 | tall, copper braids, freckles, bright silver plate, yellow scarf, our round shield with the daisy inside | |
| Tank | Otto, 34 | brown hair, short dark beard, blue plate, navy cape with chevrons, a shield like a door | |
| Ranger | Kit, 23 | long fair hair, green hat with an orange feather, orange shawl and cape, green sleeves, quiver, short bow | |
| Ranger | Amos, 30 | dark skin, short black hair in rows, small beard, long brown coat, quiver, longer bow | |

Pictures, with Hytale's art in them, so not in the repository: `ten_younger.png` (for Angel: the ten as they are now), and of the first ten `ten_in_a_row.png` and `ten_three_views.png`, in this folder.

## What was proven, and how
- The whole suite once on the final code (rebased on 0.6.0): 533 tests, none failing. `HeroesTest` (8 of them) holds the names, every class and beat, the box,
  the pack's files against heroes.json piece by piece, the stand-in's look, the pick by seed, the bare hands and check 22.
- The final jar in the VM: validation boot exit 0, no FAIL, nothing naming Fragment; full boot on a copy of RPGTEST exit 0, plugin enabled, "Shutdown completed!".
- A throwaway plugin (`proof/`, not in the repository) brought all ten in on that server: each with its own model, skin tone, scale, pieces and the right item in each
  hand. A role that does not exist gives nothing back, which is what the fall-back waits for.
- Not run anywhere: a fight itself with the band in it (it needs a player), so the seats, the cheer and the fall-back in `Battle` are read and tested in parts only.
- The pictures are from my own renderer, not from the game.

## What only the game can show
`/rpg check 22` (one of each class), `22 tank` (a class), `22 otto` (one), `22 band` (all ten): each beat of a fight in turn. To look for:
1. Do capes, coats and skirts swing, and do any legs come through them?
2. Does the fall end where the lying pose begins? (They fall on their back, by the clip chosen.)
3. Otto's shield is as tall as a person: does it sink into the ground?
4. Do the cheers stop when the run goes on?
5. Do the names read on the plates, and do the staffs' own sparks show?
Then `/rpg fight coop`, where three of them stand.

## To merge
- `Clips.java`: `barehanded(class)`. The player's own hero has an empty hand and the game's own model, so it keeps the clips lane's bare-handed clips from
  `clips.json`; the band plays `heroes.json`. Without it the player's character would be sent clips its model does not have.
- `clip_times.json`: 19 clips added by that lane's own tool, none changed; the tool learned to look in `Rpg_Hero`.
- `Checks`, `RpgCommand` and `RpgPlugin` say "16 to 22". Lanes that add checks 23 and 24 touch the same lines.
- Other lanes: a hero's name for the player is `BattleUnit.shown()`, the word beside it `calling()`; `look.heroes.named("Otto")` gives a person for a camp or a walk
  (role `Rpg_Hero_Otto`), and heroes.json has clips for `sit`, `lie`, `talk`, `watch`, `victory` and `low`.
- Lines the stage writes still say the class ("Warrior's Reaping Arc").
- Gained by the docs: TECH.md here for the tech notes; check 22 and `tools/heroes_rpg.py` for the index.

## Not built, as you asked
Signature clips of our own, the kneeling below a quarter (`low` is in the data and in check 22), the `dress` switch (0; nothing reads it but a test).
