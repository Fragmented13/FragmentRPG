# Landings, the ground, what a body wears, what flies (agent hits), Dec 21, 2026

Branch `lane/a2-hits`. Group 1 (the ten landings) is merged as 0.6.2. Group 2 is three commits (Ground, Worn, Mote; the last is `242c584`) and one that gives a clashing log line back to `main` (`217f311`).

- **Tests**: the whole suite at `242c584`, exit 0: 556 tests in 65 classes, none failing. `217f311` changes one line of text in the log.
- **Boots**: at `242c584`, validation boot exit 0 with no FAIL, and a full boot on a copy of RPGTEST exit 0. The validation boot was checked with a
  control: the same jar with one texture name broken ends with exit 6 and names the asset. (In that mode the log shows only warnings, so our
  pack is never named in a clean run.)
- **Not seen in the game**: all of group 2.
- **Merge**: `main` at `4771cab` merges without a conflict. The merged code was neither compiled nor tested by me: the machine was full.

Pictures, all our own drawings, through the fight's camera angle, from our own renderer: `sheet_landings.png`, `sheet_fit.png`, `sheet_grounds.png`
(plain coloured cubes, not the game's textures), `sheet_worn.png`, `sheet_motes.png`.

## The three parts

| Part | Rules (no game code) | Shown by | Data | What the stage says |
|---|---|---|---|---|
| Ground | `stage/Grounds` | `world/GroundCue` | `rpg/ground.json` | `Cue.lay(at, key, look, where, unit, other, rows)`, `Cue.rows(at, key, n)`; 0 rows takes it away |
| Worn | `stage/Wear` | `world/WornCue` | `rpg/worn.json` (from `design/render/worn3.py`) | `Cue.worn(at, unit, key, look, count)`, `Cue.count(at, unit, key, n)`; 0 takes it off |
| Mote | `stage/Motes` | `world/MoteCue` | `rpg/motes.json` (from `worn3.py`) | `Cue.fly(at, look, from, to, count, ms)`; `Motes.last(...)` says when the last lands |

What stands now can be asked at any moment: `Grounds.standing(now)` and `at(now)`, `Wear.worn(now)` and `keys(who)`, `Motes.at(now, where)`.

**Ground.** 24 looks. Fields under a rank: fire, frost, light, broken. Under one body: scorch, ice, cracked, blown, wet, bloom. Shapes: crater, pit, sink, wall,
bricks, tower, stones, coffin, furrow, split, swept, burnt, cross, hop. Where: spot, around, rank, side, before, line. Walls, towers, stones and
coffins lose rows. It is packets to the fight's players only; the world is never written, so there is nothing to restore after a stop or a crash and no
journal. The ground under a body stays at its height, except for pit and sink, which are meant to move it.

**Worn.** 15 things: burn, chill, numb, stagger, buffet, dazzled, ward, stone (Earth Armor's shield), marked, thorns, charge (3 sizes), target (3 rings), pins (up
to 6 arrows), coin, lantern. In a fight now, with no new cue: the statuses, the mark and shields, from the plates' own cues. A shield that is
struck and holds answers. The other six wait for a form to use them.

**Mote.** 9 things: light, blood, mana, fire, storm, stone, slab, coin, leaf. None is in a fight yet.

**Calm version.** Worn things are there at once, with no burst as they come. Ground and motes are the same for everybody: neither flashes nor shakes.

## Which form needs what (first cut)

| Form | Parts |
|---|---|
| Meteor | ground crater, then fire on the rank |
| Black Ice / Sunny Spot / Broken Ground | frost / light / broken on the rank |
| Obsidian Wall, Unbroken Line, Falling Wall | wall or bricks, `before` the rank, with rows |
| Fortress / Standing Stones / Ice Coffin | tower, coffin `around`; stones at a spot |
| Sinkhole, Pitfall | pit; the body's own fall is Body path, not built here |
| Avalanche / Clash / Whirlwind / Battle Cry / Cross Cut | furrow, split (`line`) / swept, burnt (`around`) / cross |
| Tremor, Ripple | hop |
| Slow Fuse / Bullseye / Pincushion / Bounty / Lantern | charge / target / pins / coin / lantern |
| Red Harvest, Blood Trail, Home Fire, Radiance, High Hopes | motes blood, mana, fire, light |
| Crackplate / Stolen Thunder / Stone Blood | motes slab / storm / stone |

Not covered: ropes, ribbons and links between two bodies, the seesaw of Upheaval, a hawk, numbers that hang (Not Yet), trophies.

## One film

| Command | About |
|---|---|
| `/rpg check 23 ground` | 77 s |
| `/rpg check 23 worn` | 54 s |
| `/rpg check 23 mote` | 26 s |

A word after any of them plays that one alone, three times (`/rpg check 23 ground crater`). Then one fight, for a burn, a chill and a shield.

## What only the game can show

- Whether the client takes shown blocks as it takes real ones: their soft edges, and no sound or dust as they change.
- Whether a worn thing keeps up with a body that dashes, and whether changing its clip is seen without a jump.
- Whether a player's own character is ever nudged by shown blocks (it should not be).
- How strongly the glow bleaches flames and plates; whether burn is calm enough for a whole round.
- Whether lava blocks shown so light anything (I expect not: light is worked out on the server).

## For the lead

- The log and tech notes: `TECH.md` has the facts. `new-hit-effect`: landings are drawn in `tools/fx_draw.py`, worn things and motes in
  `design/render/worn3.py`, looks of the ground are written by hand in `rpg/ground.json`.
- Still open from the first brief: a mend built in 3D, the die in the world, the day that turns on a Signature.
- Text addressed to agents: none met.
