# y2-wards: shields, mends, gifts

Branch `lane/y2-wards`, `join/084` (1100cd2a) merged in, everything committed.

## What there is now

**Shields** (worn; `design/render/wards6.py`). Six, each with a model for a person and one for a beast:

| Word | Who | What |
|---|---|---|
| ward | Ward, and every shield nobody else claims | three golden heater shields |
| iron | Bulwark, Shield Bash (Shield Throw), Guard | tower shields that slam down |
| rock | Earth Armor | standing stones, moss, an ember seam |
| slabs, fists, face | Landslide, Stone Fists, Brave Face | broad slabs, two raised fists, shields with a brave face |

Whole above two thirds of what it held, cracked above one third, one plate below that. It comes in 0.53 s with a flash, answers a blow (0.43 s, chips), falls to its last plate, bursts under the blow it cannot hold, folds up when its time is over. Living Stone, Crackplate's plates and Loose Stones are redone in the same rock and iron.

**Mends** (props that stand round a body, `props.json` "round", and all end): Mend 1.6 s, the great one 1.8 s (Circle, Revival, Rousing Air, High Hopes, Even Hands), a small one 1.2 s for a tick, a potion or Grit; dark (Dark Mend, Call Back), by light (Lantern, Soak, Firefly, three cards), of blood (Red Harvest), Undo (a clock that runs back). Who stands up again, or is caught at the last of his health, gets a shaft of light and wings.

**Gifts**, a face each: burning sword (Rally), claws (Howl), a cry (whoever gives those), song, chant, taunt, guard, wall (Hold the Line), fortress (Bastion), dome (Sanctuary), wind (free move, acts at once, Tempo), die, two dice, flip, mana, dodge, great move fills, aim (Quarry).

`Effect_Heal`, `Magic_Hit`, `Buff_Windstrikes` and `Void_Shield` are gone from what a friend is given, in `look.json` and in `forms.json`. The creatures' own rites (Gets Up, Cooling Off, Burrow ...) used to land as a mend; they now show nothing.

## How it was checked

- Tests: 15 classes, 96 ok, 0 failed: Wear, WornAssets, PropAssets, Landing, Look, Forms, Takes, FormSheet, Evolved, FormsPlayed, FoesPlayed, FightsReel, Stage, FxAssets, Sound. **The whole suite was not run** (your word).
- `boot_here.py pack`: 0 faults, on the final state. `new_to_client.py 3d0eedd`: 7 new keys, all from `Rpg_Road_Staff_Flame.json`, none mine.
- Films (`reel6`) of 14 moves and 18 evolutions, looked at close up at the true size of a 1080p screen. No film of Quarry: `reel.sh` gave no file, cause not found; its picture was only seen on a sheet.
- Tests changed on purpose: `PropAssetsTest` now poses moving things between their keys; `LandingTest` is stricter (own side: a "round" prop or nothing).

Cost at the worst moment, whatever else stands there counted (models / nodes): Red Harvest 55 / 285, Circle 9 / 266, Revival 9 / 219, Sanctuary 5 / 193, Bastion 9 / 173, Even Hands 18 / 153, Rally 10 / 148, High Hopes 19 / 138, Undo 31 / 122, Undying Light 7 / 121. Circle is a little over the 250 of a plain move. Red Harvest, Even Hands, High Hopes and Undo are over 12 models by their motes and threads, which were there before.

## What only his game can show

- How bright the gold and the mint get with the client's bloom.
- Whether the shield's clips change cleanly (On, Loop, Hit, Break) through a hit stop.
- Whether the flat drawings on the ground flicker on uneven ground (neighbours lie 0.012 blocks apart).
- Four mends or domes at once on his PC.

## To merge

1. Generated files: do not merge by hand. Run `prop3.py export`, `worn3.py export`, `tools/forms_rpg.py`, then `TakesTest -Dtakes.write=true`. The first two call `wards6.py`.
2. `Prop.Def` has a new last part `round`; `Wear.Look` has `hit, fall, bursts`. Taught the same: `Board`, `Reel`, `FormSheetTest`, `reel6.py`, `forms_sheet.py`.
3. `look.json`: new `effects.gives` (what is seen on the giver) and `aid.rises`; `effects.shield` and `seconds.shield` are gone.
4. One picture round a body at a time: a second within 0.6 s is left out (`Look.APART`).
5. The old builders of these words in `worn3.py` and `worn4.py` are dead code now, left alone so the other lanes do not collide.
6. Not mine and still the game's: `gather.wind`, `ground.arcane`, `stay-unit.buffet`. `Rpg_Prop_Guard_Round` is only used by `tricks.json` "learns".
7. Two skills name the new module (`new-hit-effect`, `mock-tools`).
8. Seen on the way, not mine: Standing Stones' blocks (a ground look) are plain grey-green cubes, and one stands between the eye and the Tank and hides half of him.

## A rule in the way

The cracked and the last-plate looks will be seen rarely. With the Healer asked to cast Ward whenever she could, 2 of 150 simulated fights of land 1, and 2 of 150 of land 2, had a ward go down in steps; Bulwark, 1 of 150. A shield that is larger or lasts longer would show more of this. No number was changed.

## Pictures

- `before_after.png` (1080 x 12802, 9.5 MB) and the same as `before_after.jpg` (3.2 MB). Left side: the pack as it was. The game's own particles are not drawn there, only named.
- `ward.gif` (a real simulated fight, cut to its four beats), `mends.gif`, `gifts.gif`; all under 3 MB.
- `closeup.py`, `clip.py`, `faces.py`, `board.py` made them.

A second round is not needed before he has seen it.
