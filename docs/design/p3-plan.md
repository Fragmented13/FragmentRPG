# P3: the gap and the plan

Written Nov 29 after two fights in RPGTEST on 0.1.2 that Claude played and recorded (one won in 7 rounds, one lost in 4; 8 minutes of video studied frame by frame, the sound measured). The bar is Angel's: his reference pictures (Grimwilds and the floating-commands game; later the same night eleven more: a Grimwilds boss fight, a results tally, a skill ring, a Minecraft server's tooltip and effects) and the games he named to learn from (Path of Exile 1 and 2, Diablo, Minecraft servers), with one condition: keep Hytale's style, which is blocks. This tab says how far the fight is from that bar, what the engine lets us do about it, and the order of work. The Motion tab still holds the bar for a single skill and every timing.

## How far we are

| Area | In the game now | At the bar | Gap |
|---|---|---|---|
| Stage and camera | One fixed shot from behind the party, at the player's own field of view (96). Allies overlap in the near corner, enemies overlap in the distance, and a melee attacker covers its target. The ground is whatever was there: a trench and a bush sit in front of the party | Both sides the same size on screen, nobody covering anybody, a clean floor, a shot for each beat (entrance, turn, target, hit, Signature, win) | Large |
| Units and animation | Hytale's creatures attack well where they have clips: the bear rears and swipes, the trork runs in and swings. A unit that is hit stands still. No ready stance, guard pose or win pose | Every unit answers every hit; ready, guard, hurt, down and win all read at a glance | Medium |
| Effects | A hit paints the whole model flat white for 0.27 s and shows a number. Melee has no impact effect at all. Fireball is a small flame at the hand and a tint; Frost Bolt is a row of green wisps; Guard, Roar and the potion show nothing. Only Inferno has a real effect: a fire burst and an ember ring, 0.8 s inside a 5.2 s move | Each move builds up, travels, lands with a burst, debris and light, and leaves something behind; big moves own the screen | Very large |
| Sound | No music. A cast has one clear sound; a melee hit has no accent at the moment it lands; the potion and the menus are silent | Music under everything; wind-up, whoosh, impact and voice on each move; ticks on the interface; a sting for a win | Very large |
| Interface | Flat boxes and plain text: a turn strip of small boxes with cut-off names, one line of small grey text over each enemy, a party panel 300 px wide, nine text cells for skills, the skill's name in white over the sky. No frame, icon, portrait or texture anywhere. The game's own key hints stay on screen | Framed, textured panels; portraits in the turn order; an icon, key and cost on every skill; a skill card with coloured numbers; enemy plates with a bar, a level and what the enemy will do | Very large |
| Flow | A hard cut in and a hard cut out. Victory and Defeat are a word in the sky; no results | An entrance, a round card, a win moment, a results panel | Large |
| Abilities | Party: three or four moves each, plus Guard and the potion. Enemies: Bite, Shot, Heavy Swing. Every move but Inferno shares one of two looks (run in and hit, or a bolt) | Each move has a look of its own, enemy moves included, and an enemy shows what it will do | Large |

## Measured in the two fights

| What | Number |
|---|---|
| Time on screen | Fireball 1.4 s, Frost Bolt 1.6 s, Maul 1.8 s, Roar 1.4 s, Guard 0.6 s; an enemy's Bite, Shot or Heavy Swing 2.2 s; Inferno 5.2 s; Victory and Defeat 2.4 s each |
| Inferno | 1.4 s before anything shows, a 0.8 s burst, a second pulse, then 2 s with nothing |
| Hit tint | Flat white (or the element's colour) over the whole model for 0.27 s, the 8 ticks picked in check 5 |
| Seats | 3.9 blocks between the two front units; the layout is 11 blocks deep and 4.7 wide. The bear's seat is 2 blocks behind the hero's, and the bear is longer than that |
| Camera | A push toward the caster for about 0.3 s, then back to the wide shot; none on enemy turns; no shake that shows in the frames |
| Interface at 1080p | Strip boxes about 90 by 30 px; party panel 300 px wide; skill-cell text about 12 px high |
| Sound | Between actions the game sits at -60 dB or lower (no music). A cast's release peaks about 14 dB over the action's own level. A melee action holds one level from start to end |

## Faults found

| # | Fault | Seen in | Fixed in |
|---|---|---|---|
| 1 | The Skeleton Archer stood one block down: there was no block under its seat (Angel's finding; Claude first read it as a pose it was stuck in). On Angel's flat space (fight 3) it stands. A Shot still shows no arrow: a ring under the archer is all there is | Fights 1 and 2; the arrow in all three | P3.0 (a seat over a hole is refused; the arrow), P3.1 (a level floor) |
| 2 | The hero stays standing at 0 health (the bear lies down as it should) | Fights 2 and 3 | P3.0 |
| 3 | A melee attacker covers its target from the camera: the bear stands over the wolf, the wolf bites from behind the hero. At rest the bear's head touches the hero's back and the wolf stands in front of the trork | All three | P3.1 |
| 4 | The Trork Warrior's plain attack is named Bite | All three | P3.0 |
| 5 | The strip's line still says "Your turn: Mage" under Victory | Fight 1 | P3.0 |
| 6 | The start message is a chat line across the left of the screen, and the game's key hints (Creative Tools, Inventory, Map) stay on | All three | P3.0 |
| 7 | Frost Bolt reads green, and its trail is a row of flames that stand still | Fight 1 | P3.0 (a stand-in that reads as ice), then P3.4 (its own look) |
| 8 | Enemy plates overlap each other and the models | All three | P3.2 |
| 9 | A fight takes the ground as it is: holes and bushes on the stage (fault 1 is one result) | Fights 1 and 2 | P3.1 |

## What the engine gives us

Read with `javap` in the 0.7.7 server jar on Nov 29, or already running in the fishing plugin (marked F). Names are in `docs/tech-notes.md`.

| Lever | Use in a fight |
|---|---|
| The camera's field of view and depth of field (`ServerCameraSettings.baseFov`, `depthOfField`) | A tighter lens so both sides are large; blur behind a close-up |
| Real camera shake (`CameraShakeEffect`, a CameraShake asset and a strength) | Weight on a hit, three levels |
| An outline, glow, colour wash or fade on a model (`ModelVFX`, carried by an entity effect) | A hit flash as a rim instead of flat white; a gold outline on the unit whose turn it is; red on the target; a fade for a death |
| Particles fixed to a model's parts (an entity effect's `particles`) | Auras, burning, chill, a shield that follows the unit |
| A full-screen overlay for the player (an entity effect's `screenEffect`) | A flash, an edge glow at low health, a dark stage under a Signature |
| Beams between two units (F) | Beam spells, a taunt's tether, a heal's link |
| Our own particle systems and textures (F) | Every effect in our own style |
| Our own sounds, played to one player at any volume and pitch (F) | Layered hits, interface ticks |
| Forced music (named in the fishing notes, untried) | A battle loop, a win sting |
| Hide any part of the game's interface (`HudComponent`, `InputBindings` and `Chat` among them) | A clean screen |
| Interface markup: 9-slice frames, textures set from Java, progress bars, sprite sheets that run by themselves (F) | A framed interface with icons and moving parts |
| Two fonts only (F) | Display words are baked into textures, numbers are glyph sheets |

Not there, or not known yet: freezing the client's clips for a true hit stop (a short hold in the cue list and a shake stand in); a 3D model inside the interface (the docs name a component, untried); new clips for Hytale's own creatures (a pack-made animation set on a vanilla model: the first test of P3.4); the client's window size (the interface is laid out for 16:9 and anchored to the edges).

## The bar, as rules

1. **One hit is many small answers at once.** A flash, a burst of particles, a sound, a camera shake and a short hold land together on the frame of impact ([hit feedback, layer by layer](https://uhiyama-lab.com/en/notes/unity/unity-game-feel-hit-feedback/)); a shove and a number complete it. Ours has the flash and the number.
2. **A flash is short.** Two or three frames of white, then the element's colour. A quarter second of flat white hides the model.
3. **Every move builds up, travels, lands and leaves something.** The Motion tab's bar already says so; a still frame of a move should be enough to name it.
4. **An effect is as big as the move is strong.** A Strike is small and quick; a Signature takes the screen. (Riot's style guide for effects, from the Nov 29 research.)
5. **The interface carries the game's identity, and stays readable first.** Atlus gives each Persona one main colour and has the battle interface checked frame by frame with its programmer ([Siliconera](https://www.siliconera.com/?p=668266), [PlayStation LifeStyle](https://www.playstationlifestyle.net/?p=615973)); its director says each menu must stay simple and usable ([Push Square](https://pushsquare.com/news/2024/10/making-metaphor-refantazio-personas-immaculate-menus-is-really-annoying-says-director)). One family of shapes, one main colour, health and mana the only other colours.
6. **Nothing covers the thing being shown.** Not a unit, not a plate, not a banner, not the effect itself: the target stays readable inside its own burst, and plates of units a move does not touch stand back while it plays.
7. **A calm version of everything, and a short version of anything long.** Already the Motion tab's rule; a Signature seen before plays its shorter cut.
8. **Everything is cut in blocks.** Angel, Nov 29: keep the Hytale style. An effect is squares of flat colour in a few steps from dark to white-hot, about the size of the world's own texels; a panel steps at its corners. Soft light belongs to what it lights (the floor, a body's rim), never to the effect's own shape.

## P3 in eight steps

Each step ends in a build Angel plays. Fable leads a step with a mock and the assets; Opus builds it from a prompt in `docs/prompts.md`.

| Step | What changes | Done when |
|---|---|---|
| P3.0 Fixes | Faults 1, 2, 4, 5, 6 and 7 (build 0.1.3) | A fight shows none of the six |
| P3.1 Stage and lens | Seats in two arcs so no unit covers another; 6 to 7 blocks between the two fronts (3.9 now); an attacker stops beside its target, never in front of it; a level floor under every seat; a tighter field of view; shots for the entrance, a turn, a target, a hit, a Signature and a win | In any still frame every unit and its plate are whole, and a unit at an enemy seat stands at least four fifths as tall as at the ally seat across from it (the mock: 89 to 94 in a hundred, every unit 98 in a hundred shown or more) |
| P3.2 Interface kit | Our own framed kit: a turn rail with portraits and a round badge; party plates; enemy plates with a bar, level, intent and status; a skill bar with an icon, key, cost and name on each cell; a skill card of label and value lines; a ribbon for a move's name; the game's hints hidden | Nothing on screen is a bare box or bare text; no text is under 12 px at 1080p, and names and health are 14 px or more |
| P3.3 Hit feel | Each hit by a recipe of six or more answers in three weights (light, heavy, critical): rim flash, impact burst, hurt clip and a small shove, real shake, a short hold, layered sound, the number | With the interface hidden, a viewer tells a light hit, a heavy hit, a critical and a kill apart |
| P3.4 The party's moves | A look of its own for Strike, Fireball, Frost Bolt, Maul, Roar, Guard, the potion and Inferno (a cut-in, a dark stage, a ground glyph, several beats), each cut in blocks | Each passes the Motion tab's bar, and a still frame names the move |
| P3.5 The enemies' moves | Bite, Shot and Heavy Swing with a wind-up pose and a ground mark; what an enemy will do shown on its plate | The same bar, and the player can tell who is about to be hit before it lands |
| P3.6 Sound and music | A battle loop, win and loss stings, interface ticks, a turn chime, a sound set by element | No action is silent; nothing clips; the mix holds with the music on |
| P3.7 Flow | An entrance, a round card, turn banners, a win with poses and a tally (damage dealt, biggest hit and its move, killing blows, healing, damage taken, turns, potions, the best in each row marked), a loss panel, the calm version of all of it | A fight reads as one piece from the first frame to the last |

## Open, for Angel

| What | Proposal |
|---|---|
| The interface's look | **Decided, Nov 29: look A, Hewn** (dark iron and gold cut in block steps), picked over D (Hytale's own navy style) with both laid over frames of his own game: "A is better, still could use some work but it works". A second pass followed the same night: each skill's icon as a 24 by 24 pixel picture in a dark iron cell lit by its element, a pixel head for each kind of creature in the turn order and on the plates, gold brackets and rivets on the frames, a keystone on the big panels, the cost on a tag under its cell. `design/render/kit3.py` cuts the look into the game's textures (110 pieces and a manifest). Waits on his word on what still needs work |
| Portraits | The turn order and the plates need a face for each unit, and we cannot ship Hytale's own art. Look A uses a pixel head drawn for each kind of creature (wolf, bear, skeleton, trork, mage so far). Proposed: these heads; each new creature gets one before it enters a fight |
| An effect's grain | The mocks' Fireball is squares of flat colour over soft light (rule 8). Say if that is the grain you want before the first real effects are made |
| Where a fight stands | Angel's flat space (a chequer of grass and stone tiles) works as a floor: nothing in the way, and the tiles give the eye depth. P3.1 builds on it: a fight lays or asks for a floor like it; a built arena room waits on the instance test that milestone 2 needs anyway |
| The hit tint | The 8 ticks you picked stay as the length; its first 2 or 3 frames become a white rim, the rest the element's colour. Check 5 will show both |
| Enemy plates | Over the unit (as in the proofs; one goes under its unit when another unit stands over it), or docked in a column at the screen's right edge: the server does not know the window's size, so P3.2 builds both behind a switch and a check shows them side by side |
