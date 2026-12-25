# Facts for the tech notes (lane y6-heroes, Dec 24, 2026; server 0.8.3)

**What an item takes from its `Parent`** (read by `javap` in `Item`'s codec): everything but `Recipe` and `Quality`. So a child of a weapon of the game's strikes, sounds and is held as its parent does, and nothing of it can be crafted. Model, Texture, Animation, Particles, Trails, Light, Interactions, InteractionVars, Weapon, Utility, PlayerAnimationsId and ItemAppearanceConditions do come with it. The forge's weapons (`Parent: Weapon_Battleaxe_Mithril`, `Weapon_Shortbow_Mithril`, a model of its own) are made this way and were played with in his game.

**An item's own clip**: `"Animation": "Items/....blockyanim"` in an item plays for as long as the item is held or lies on the ground. The fishing game's rods, creels and baits use it, with moved drawings (`shapeUvOffset`) and `fullbright` boxes. The path may lie under Blocks, Items, NPC, Resources or VFX (`CommonAssetValidator`).

**Where a held thing lies**: the hand is at the model's origin, the thing stands along +y, its broad side is the y-z plane, +z is the way its bearer looks. Root node: `R-Attachment` for staff, sword, axe; `L-Attachment` for bow and shield (outside to +x); each root `isPiece: true`. Sizes that fit a fight, in texels (64 to a block; a person is 121 high):

| height by breadth | step 1 | step 2 | step 3 |
|---|---|---|---|
| Mage's staff | 118 by 24 | 136 by 46 | 176 by 61, its flame with it |
| Healer's staff | 110 by 37 | 135 by 49 | 168 by 74 |
| Cobb's lantern | 113 by 29 | 120 by 39 | 154 by 60 |
| axe | 90 by 32 | 118 by 50 | 146 by 69 |
| Hester's blade | 103 by 27 | 133 by 43 | 149 by 58 |
| sword | 72 by 21 | 92 by 46 | 116 by 51 |
| shield | 49 by 50 | 66 by 51 | 101 by 84 |
| bow | 110 by 26 | 103 by 22 | 136 by 32 |

An axe of 78 hid the two who stand behind it in the films of a fight, so the widest three were made narrower.

**A bow's joints**: `L-Attachment > Origin_Projectile (0,41,-8) > Origin_Item (0,-41,2) > Handle (0,0,6), turned (0.5,-0.5,-0.5,0.5)`, then along the handle's own x: `Bow-Top` / `Bow-Bot` at 17 and turned 22.5 degrees, `Bow-Top2` / `Bow-Bot2` at (19, 2) turned 67.5, `Rope-Top` / `Rope-Bot` 44 long, `ARROW-PLACEHOLDER` at (0,-24,5). Read off the forge's short bow. That the clips of the set `Bow` move the same names is taken from the fact that both sets' shots were measured by the string; it was not seen.

**A worn piece may have several roots**, each named after a body node and `isPiece` (both shoulders in one model: `R-Arm` and `L-Arm`). It is measured from the middle of that node's box. The boxes are in `design/render/band6.py` (`BONES`).

**A step of the band** is the land's number (`OnFoot.step`, `Heroes.step`); nothing of it is saved, a journey gone on with stands in its land again.
