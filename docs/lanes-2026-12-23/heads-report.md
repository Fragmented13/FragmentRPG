# Lane x3-heads: a face of our own for every creature you fight (Dec 23, 2026)

Branch `lane/x3-heads`, worktree `/home/claude/wt/x3-heads`, from 9a145a2. **All 38 creatures have one**: the ten of the
default road, then the first, the second and the third land's own (your two messages). Pictures beside this file:
`sheet.png` (the band's ten on blue, ours on red, at 96, 75, 48 and 34 px round; under them each one large) and `rails.png`
(five turn bars as the interface's own code lays them for his window's height, painted by `tools/hud_proof.py`).

## What was made
| Set | Heads, and what tells each at 34 px |
|---|---|
| Default road, beasts | Wolf: black, ears, amber, fangs. Zombie: a green block, blue eyes far back, a piece of the crown gone. Ghoul: pale, wet hair, the mouth down its whole face. Skeleton Archer: a skull in a dark gabled hood. Trork Warrior: blue, an iron cap, a tail of hair. Doctor Witch: a bone mask, red feathers. Chieftain: ember hide, red mane, tusks ringed with gold (boss's ground). Aberrant Brute: one side swollen, the other's jaw sewn on (mini's ground). Bear: broad, brown, pale muzzle. Owl: two discs, round eyes |
| First land | Trork Sentry: fur cap, a white ring round the eye it aims with, its spear. Spider: eight red eyes. Fen Stalker: a comb of fins, a pale lip. Mosshorn: a hill of hair with moss. Root Spirit: green light in a knot of roots. Hedera: ivy that stands, flower-coloured eyes (mini) |
| Second land | One goblin's head, then what it wears. Scrapper: a tuft. Mace: a black cooking pot, its feet in the air. Lobber: round glasses, a lit bomb. Guardian: a helm made of a door, a candle. Miner: a lamp, a beard. Thief: a night hood, a cloth, somebody's potion. Burner: a mask of holes in a red hood, a flame. Food Bearer: a cook's cap, worried. Magma Toad, Firesteel Golem (mini), Feastmaster: a crown whose points are forks (boss) |
| Third land | Void Larva: a grub with bulbs, a round mouth, lime. Crawler: a beast's skull, cyan. Voidtaken Goblin: one eye its own, one not. Spectre: a cowl, tears of black, ice blue. Void Eye: one eye, magenta. Necromancer: bone face, red hair, horns, a small flame at her shoulder. Tentacle: a flower of teeth, blue throat. Fiend: a helm of blades, a green sword. Voidtaken Bear: crystal through its brow (mini). Void Guardian: white stone, the sword's hilt (boss). Great Void Eye: gold and blood, horns, lesser eyes (boss) |

- `design/render/creatures5.py`: every head from our own boxes and paint, on the band's tools (`faces5.py`, `bust3.py`,
  `mat3.py`, `sculpt.py`, `blocky.py`, none of them changed). Drawn after words; Hytale's pictures were only looked at.
  `python3 creatures5.py [name ...]` a sheet, `beside` ours under the band's, `board <out.png>` both, `views <name>`.
  A row of `CREATURES` says how the picture is taken; each portrait is cached by its own words, so one redrawn costs seconds.
- `design/render/kit3.py` writes `Face_`, `FaceS_` and `FaceR_<Kit.key(name)>`: `python3 kit3.py only Face_ FaceS_ FaceR_`.
- `world/Faces.java` is the one place that chooses a creature's face: ours, else the game's picture, else a plain mark.
  `StagePicture.face` chose for itself; it asks `Faces` now. A creature without a painting keeps what it had.
- `FacesTest` (3 tests): all 38 at 128, 48 and 34; asked for first; one we never painted keeps the game's picture. One line
  of `UiMarkupTest` asked for the game's picture of the Wolf and asks for ours now.

## How it was checked
- Looked at after every round at 96, 75, 48 and 34 px beside the band's, and blown up four times at 48 and 34. Redrawn most:
  the Wolf (3 times), the Trorks (their eyes were too small), the Bear and the Owl (they looked like wood), the three goblins in iron.
- Measured which two are most alike at a glance (34 px, blurred, in Lab): our nearest pair is 24.5 apart (Scrapper and
  Guardian), the band's nearest 24.4 (Cobb and Otto). It was 20.2 before the Mace, the Guardian and the Burner were set apart.
- The whole suite in the worktree (`mvn -o test`, at d71960d): 1,139 tests, 0 failures, 0 errors, 2 skipped (both in
  `LandOnPaperTest`, not mine). After it three heads were redrawn (Spider, Void Tentacle, Void Fiend) and unused code left
  `creatures5.py`; on that last kit `FacesTest`, the manifest test, the stage's picture and the band's face test were run
  again: 6 ok. Running the generator again changed those three heads' files and no other.
- `rails.png`: the five bars pass `tools/hud_proof.py` (nothing overlaps, nothing is cut).
- **Not seen in the game**: how the client shrinks a 96 px texture to its place is its own affair.

## What the lead must do
- Nothing but merge. If another lane touched the kit, run the `kit3.py only` line above once more after merging.
- The kit grew by 1.9 MB (12.1 to 14.1). 1.45 MB of it is the large `Face_`: the turn bar (50 and 66 units) and the plates
  (56) take `FaceS_`, and only a page shows the large one, for a member of the band, so of these 38 only a beast can need it.
  If a join feels slow, the enemies' large ones are the first thing to thin (`Faces.painted` asks for `Face_` by name).
- `look.json` `kit.heads` and the `HeadMask_` textures now serve only a creature without a painting: none that is fought.
- For the status and the log: "Every creature shows our own painting of its head on the turn bar and the plates
  (creatures5.py, Faces); the game's pictures are the fallback." The `mock-tools` skill could name `creatures5.py`.

## Open
- The beasts got heads because the prompt named them; nothing else of them was touched.
- The Goblin Duke (a spare, not built) has none.
