# r1-card: for whoever works on what a scene tells

## What draws what
| Thing | Java | Markup | Pictures |
|---|---|---|---|
| An enemy's card (the first time it is met; the lines of a boss's other moments) | `world/Title` | `Title.ui` (`tools/hud_ui.py title`) | `Foe_<Name>`, `Name_<Name>`, `FoeCardL`, `FoeCardR`, `FoeShade` (`design/render/foe6.py`) |
| A boss's crest as he comes in | `Moment.boss`, `Moment.draw` | `Moment.ui`: `RpgMomentStrip`, `RpgMomentSay`, `RpgRaysBlood`, `RpgMotesEmber` | `Crest_<Boss>`, `VeilFoe_0..2`, `Rays_Blood`, `Motes_Ember`; its burst is the one of an enemy's 20 (`TwentyFoe_`) |
| The way out | `Title.show`: the game's event title, where `look.json` `kit.titles` is false or the kit has no `Foe_`/`Crest_` of that name | | |

## How it hangs together
- `StagePlayer` writes the cue SCENE `title`: `from` 1 = a boss comes in (crest), `to` 1 = an ordinary enemy (`small`), `text` = the sentence **with its stars**.
- **Stars**: in `moments.json` (`meets`, `bosses.lines`) what stands between two `*` is what to do about it, and is gold. `Moments.plain` takes them out. A star stands at a word's edge, a full stop goes inside it (`*hit it then.*`), because each colour is a label of its own and the client puts a space between two labels.
- A sentence has a line of its own; one that is too long for the plate is parted in two (`Title.lines`).
- The plate is two pictures of 560 units: the right one lies over the left, so far along as the words need (560 to 1,120 units). Both are cut out of one painting (`foe6.card_whole`), so their rims meet.
- `Battle.titled` is the newest title's end; `Title.hide` takes all of it away (`Held.Thing.TITLE`: a click that cuts the scene, the clock, the end of a fight). `Title.AFTER` (250 ms) is how long it stands beyond its beat: always less than `Held.TITLE_OUT`.
- `Voices.tick` hushes the caption while `Held` has the TITLE: a talk and the keeper's word wait, a shout is lost.
- The shots `whole` and `belly` of `moments.json` look lower on the body than before (0.40 and 0.56 of its height, were 0.72 and 0.76), so that the body stands over the card. `ShotsTest.itsTitleNeverLiesOnItsFace` holds every scene with a title to that.

## Making more
- A new enemy: a head in `creatures5.py`, its name in `foe6.FOES`, a row in `moments.json` `meets`, then `python3 kit6.py export Foe_<Key> Name_<Key>` and `python3 tools/hud_ui.py`. A new boss: `kit6.BOSSES`, and `Crest_<Key>` as well.
- To look: `python3 foe6.py look medals|card|crests|light <out.png> [names]`; every card as the code draws it: `dev.fragment.rpg.world.TitleScenes <folder> [film "Name" moment]`, painted by `tools/hud_proof.py`.
- In this folder: `tools/sc.sh`, `over.py` (a card over a still of our films), `film.py`, `board.py`.
