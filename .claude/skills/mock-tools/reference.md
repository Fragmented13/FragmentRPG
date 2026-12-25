# The mockup and render tools: the standing text

Moved word for word out of CLAUDE.md on 2026-12-16, when that file was cut to what every session needs.
The text is as it stood then; a line that is changed later is changed here.

The scripts under `design/` use absolute paths. Link them into place before running one:
`ln -sfn "$PWD/design/render" /home/claude/render && ln -sfn "$PWD/design/mockups" /home/claude/rpg-mockups`
(only where those two do not exist yet: over a real folder `ln` makes a stray link inside it; a workspace that
already has `/home/claude/render/out` needs neither, run the scripts from `design/render`).
`design/render/motion.py all` renders the battle stage in layers, `design/mockups/build_board.py` builds the motion
board from its template, and `design/mockups/preview/` plays a board outside the canvas with a local Chrome.
The P3 mock (Nov 29): `design/render/stage3.py all` (the new stage, its masks and portraits, the bar's two measures),
`hud3.py` (the interface kit in four looks, drawn from shapes; A, Hewn, is the one picked; its 24 px sprites are
superseded), `brush3.py` (the brush a cell's picture is painted with: cut shapes, a relief lit from the upper left,
rim bands, seven-stop ramps, a hewn slab for a ground, an uneven dark edge, glow and bloom; tech notes, the seventh
pass), `paint3.py` (look A's move icons and the Mage's cap, painted with it at 512 px and kept at 128;
`python3 paint3.py [name ...]` draws a sheet, each at 256, 128 and 72 px, and `emblem_mage.png` for a proof),
`vfx3.py` (effect sprites in the manner of the game's particle art: a blast as a flipbook, flame, smoke, a ring
and a scorch; `python3 vfx3.py` draws the sheet), `prop3.py` (effect props: the ice spikes in blocks with their
clip, built with `blocky.py`, `sculpt.py` and `mat3.py`; `python3 prop3.py` draws the clip in nine moments from two
sides over a stand-in beast, `flats` the flat props (the ice impact, the claw swipe, the bite and the trials: drawings on quads), `fit`
each hit on block figures the size of a wolf, a bear, the hero and a Trork Warrior as a fight fits it, `film` a
GIF, `export` the pack's files), `bust3.py` (models in Hytale's format, built with `blocky.py` and
painted with `sculpt.py` and `mat3.py`: the Mage's hat, take B of its mark, and the bust with a face that was
turned down; `python3 bust3.py [bust]` draws one and its sheet), `dice3.py` (the d20 rules on the screen, the board
of Dec 11: `python3 dice3.py <folder outside the repo> [roll] [flip] [ranks] [seats]` draws three tall boards for a
phone into `<folder>/out`, the first two over real3.py's frames; its dice, its tray and its bar are drawn there;
every rule number comes from `rules_d20.py` through `example()`; `seats` prints the ranks sketch's seats, shots and
sizes from its port of `Stage.side`, `Stage.fit` and `Stage.View`, whose "today" block must equal StageTable's
"solo" before any other line of it is believed) and `screen3.py all` (the screens: today's
interface, your turn in each look, a hit, the looks side by side), all into `/home/claude/render/out/p3/`. `kit3.py` cuts look A into the
game's textures and a manifest (default: the textures into `assets/.../Hud/FragmentRPG/Kit`, which is the pack's own
art and is committed, and `kit.json` into `src/main/resources/rpg/`, out of the pack on purpose; a scratch folder
gets both; `kit3.py sheet` to look it over; `kit3.py proof [folder]` puts a part of the interface together from the
written files alone, as the markup will). It also writes a mask for every head square in `look.json` (`kit.heads`:
`HeadMask_x_y_side`, 137 pieces in all on Nov 30). Run it again whenever a piece's art or a head square changes, and commit what it writes:
neither the textures nor `kit.json` is edited by hand. Whole panels carry their shadow (`pad`); a face is cut to its place by a
piece laid over it (tech notes, "Look A as textures").
`design/render/real3.py <folder>` lays the same kit over frames of Angel's own game (prep, turn, hit; `sun` after the
look fakes a low sun's long shadows and says so on the picture): a proof for his eyes in the chat, at his word that
stand-ins are hard to judge. Cells show our own paintings; `game` after the look shows the game's own picture for a
move where it has one (`real3.GAME` names them); the pictures
lie in `<folder>/icons`, as its creature portraits lie in `<folder>/portraits`. Its frames and its pictures show Hytale's own art, so
they live in a folder outside the repository (the script refuses one inside) and never go on the canvas.

## Films and fast looking (Dec 24, 2026)

- `design/render/reel6.py` films any move, evolution, creature's trick or whole fight by the stage's own cues, without the game:
  `src/test/java/dev/fragment/rpg/world/Reel.java` writes the data tick by tick (`form "Fire Hawk"`, `trick "Goblin Lobber"`, `move Mage "Lava Wave" 1`,
  `fight 7 2`), then `python3 reel6.py strip | one | film data.jsonl out.png|.mp4|.gif` with `--ground meadow|earth|sand|snow`, `--hour 21`, `--whole` (his whole
  screen), `--slow 2`. Bodies are stand-ins (stand5.py) with a few poses; the game's own particle systems are not drawn, and their names are printed.
- `design/render/fast3.py` with `fast3.c` draws models of the pack in C, about 40 ms a picture (`Model.pack("Rpg_...")`, `Scene`); the library is built by gcc on
  first use into `~/.cache/fragment`. `blocky.render` stays the reference for the still boards.
- `design/render/wards6.py`: the shields a body wears, in their moments (`shield [names]`, `big <name>`), what of stone and iron has a count (`rig`), and what a friend is
  given (`gift [names]`, `near <name> f1,f2`), on stand-ins at fight size; `export` writes them.
- `design/render/moments6.py`: what stands in the world between the blows (Dec 24): the band's standard and great weapons, trophies, what is won, the ring of a level, what
  each of the 92 evolutions shows, the bosses' entrances, the lands' gates, a camp's lamps and fire. `look <word>[,<word>] [out.png]` draws one in its moments, `export
  [<word>,..]` writes the pack's files and `rpg/pieces.json` (never by hand). A scene through its own camera: `Reel out.jsonl victory <seed> <land> - <nth>`,
  `scene "<boss>" enters|falls|won|lost`, then `reel6.py`. The last blow, the boss's fall and the victory in one: `victory` with `-Dreel.tail=230`.
- `design/render/falls6.py`: what the eight bosses leave as they fall (a belly that bursts, a crown that rolls, ...); `moments6.py look|export` knows its words.
- `design/render/halves6.py`: what a boss wears from its half on (`boss ...`) and what marks an elite (`elite ...`), into `worn.json` after worn3's: `look "boss belly,elite swift" out.png` shows them on a body, `export` writes them.
  Films: `scene "<boss>" half` (`kneels+rises` for the Chieftain, `enough` for the Feastmaster), `scene "Swift Wolf" opens "Armoured Trork Warrior"` for elites.
- `design/render/hawk5.py`: the Fire Hawk (poses, `grounds`, `gif`, `export`); the best example of a creature of ours in blocks.
- `design/render/map6.py` with `map6.c`: lands and small pieces built of blocks and drawn by casting a ray a pixel (sun, soft shadow, sky, lamps, block patterns).
  `land wood|reach|cold out.png [--quick]`, `pieces`, `bits` (paper, boards, seals, needles), `road`, `export [lands] [pieces] [paper]`; a land's raw picture is kept in
  `~/.cache/fragment/map6` until its description changes (25 s to 2 minutes each). `map6.stand_in(...)` is a view of ours from a walker's eyes, for the ground behind a proof.
