# FragmentRPG: the story so far

This is the dated story CLAUDE.md carried from Nov 29 to Dec 16, 2026, moved here word for word when that file
was cut to what every session needs. It is the record of what Angel said, what was built and why. The build log
(`docs/build-log.md`) has each session in full; `docs/status.md` has where things stand now. Nothing is added
here: a new session writes the build log and rewrites the status file.

A turn-based dungeon RPG played inside Hytale with Hytale's own creatures: a server plugin (Java 25, Maven) that will
carry its own asset pack. The owner is Angel ("Aos" in game). Built (Nov 29): the turn rules (`dev.fragment.rpg.rules`,
equal to the model on every saved log and table), the stage player (`dev.fragment.rpg.stage`, a fight as timed cues by
the Motion tab's timings), both with no Hytale in them, and P2's world side (`dev.fragment.rpg.world`: `/rpg fight`,
`/rpg check 1-11`, 14 and 16 to 18, `/rpg stage` since P3.1). Angel ran the eight checks and a fight on Nov 29, and the checks again with 0.1.1 (build log): held
units stand and run, clips, numbers and the hero's clips work. His picks (a 0.50 s dash, a 0.27 s tint, enemies dying
Hytale's own death) are in the design doc and in 0.1.2, which played two fights cleanly. P2 is done. P3 (the same
fight, finished) is planned: Claude played and recorded two fights on Nov 29 and measured them against Angel's bar
(his Grimwilds pictures and the best-presented turn-based games); the gap, the engine's levers and eight steps
(P3.0 to P3.7) are in the doc's P3 tab. The first mock of the bar (a new stage, three looks for the interface, a hit
cut in blocks) went to Angel on Nov 29: he liked the screens and none of the three looks, and found stand-ins hard to
judge ("it isn't hytale"). A fourth look, D Native (Hytale's own interface language), and look A then went to him laid
over frames of a third fight played on his flat space, and he picked A (Hewn: dark iron and gold in block steps;
Decided). Its second pass (24 px pixel-art icons and heads) he found too simple and "like 8-16bit": Hytale draws
characters at 64 px a block and blocks at 32. The third pass (Nov 30; waits on his word) answers from the game's own
files: skill icons painted at 128 px as its ability icons are, its own portrait of each creature in the turn order
(`Icons/ModelsGenerated/<Role>.png`, shown by an `AssetImage` as its Memories page shows them), richer iron, gold and
fields, and effects as painted sprites and flipbooks in the manner of its particle art, never squares (rule 8 of the
P3 tab). He found it "a lot better" and said "maybe shadows": the fourth pass (Nov 30; waits on his word) puts one
light on every piece (hard shadows, plates with a thickness, sunk fields and faces, cloth in flat tones), and
proposes lighting the fight itself with a low sun, which the game can set for one player (untried; P3.1's check 14).
The fifth pass (Nov 30; waits on his word) answers his next note, that the mage's emblem and the skill icons miss
a lot beside the game's own creature pictures: a hero's face is now a render of a textured bust of our own
(`bust3.py`, on `blocky.py` copied from fragment-fishing), and a cell shows the game's own picture wherever it has
one (an item's, or one of its eight ability icons); our own move icons still need a repaint to that level.
The bust he found still "missing texture", and pointed at the fishing project's creatures: the sixth pass rebuilds
it with that project's craft, copied here (`sculpt.py`, `mat3.py`, `paint.py`: light baked from 3D into hue-shifted
ramps; never flat fills, never grain). Any model or texture made here starts from those tools and the fishing
bible's section 0.1.
The face he turned down ("I liked just the mage cap better, no face, although it could use some work") and asked
for more on the move icons: the seventh pass (Nov 30) makes the hero's mark the cap alone (take A, painted; take B,
a block model) and paints every move icon again with a brush of our own (`brush3.py`) that works as the game's
ability icons do. A cell's picture is painted with that brush, never drawn in flat shapes, and keeps its point
clear of the cell's upper left corner (the key) and the middle of its foot (the cost).
**He took it the same evening**: "a lot better, works for now ... I really like the A and B models I think they can
serve different purposes, so save both. New icons look better. Should be good for now to implant in hytale." So the
look is settled for now and the kit is committed (130 textures in `assets/.../Hud/FragmentRPG/Kit`, its manifest in
`src/main/resources/rpg/kit.json`): A is `Face_Mage`, the mark in the fight's interface; B is `Hat_Mage` and
`Hat_Mage_Cut`, kept for uses he has not named yet. No more art passes on the interface until it stands in the game.
He also asked for more animation than the creatures have (an acid breath, a boss's Last Rend): four ways that touch
none of Hytale's files are in the tech notes and the P3 tab (Proposed; check 13 before any move is built on one).
**The interface stands in the game** (Nov 30, his "pc on hytale open go ahead"; built by Fable as 0.1.3 and 0.1.4,
installed, two fights played on it): the turn rail, the party's plates, the enemies' plates docked down the right
edge, the skill bar, its card and the ribbon, all from the kit (`world/BattleHud`, `Deck`, `Kit`; tech notes, "The
interface in the game: P3.2 as built"). Check 11 showed what the client takes: 9-slices, whole panels, textures set
from the code, the @2x files, and the game's own picture of a creature in a HUD, cut to its head by a mask of ours
set from the code (`look.json` `kit.heads`). It also showed the price of a guess: a property the client will not
take drops the player from the world ("Failed to apply CustomUI HUD commands"). So an untried construct goes in no
`.ui` file and no fight; it is tried in check 11, by name, with Angel told first. It waits on his eyes.
**P3.0, the six faults, is built and was played** (Nov 30, 0.1.5, at his "Go ahead"; by Fable): a seat over a hole
is refused and named (it found a pit on his own flat space), the Shot flies an arrow, the Trork's Bite shows as Chop,
Defeat names no turn, no start line. The hero that stood up when a key was pressed stays down since 0.1.6 (seen Dec 4).
**P3.1, the stage and the lens, is built (0.1.6, 0.1.7) and was seen in his game on Dec 4**, by Claude at his "go
ahead take control": the stage, the fitted camera, the interface's places, the melee stance and the plugin on the
game's Java 27 all work. Seats are worked out for the units that are there from each one's box (its model's, at the
scale the game gave it): an echelon, the front unit deepest, each next one nearer the camera and further out, so
nobody covers anybody; the shot is fitted to the formation at lens 44 (`baseFov` is the picture's vertical angle:
check 10); an attacker stands beside its target and the target's line steps back for it. All of it is plain maths in
`dev.fragment.rpg.stage.Stage`. The look found four faults; **0.1.8 mends them, 0.1.9 mends two more that 0.1.8
showed, and 0.1.9 is installed and was seen the same afternoon** (his "Take control"): a bolt takes a way round
whoever stands between its caster and its target (`Stage.path`) and is kept until the client has shown it arrive;
the picture is centred on what shows; the overview is fitted again when one of the party falls; ice lands as ice
(`Rpg_Frost_Hit`, `Rpg_Chill`: systems of our own from the game's solid layers, because every ice effect of the game
has one see-through white layer that turns lime over a lawn); and a fight no longer sets the player's hotbar slot
(the client kept its own, so the key of the slot already in hand was dead): the bar raises the slot the client has.
The same day, at his word, **pixelfx** (MIT, pixel-art effects as code) was tried: the game's own effects are small
sprites played as flipbooks, so three of its effects were cut to that layout as trials (`Rpg_Trial_*`; in no fight;
`/rpg check 9 <name> [feet]` shows one), and they play in his game at the game's own texel size, their colour
holding on the lawn (tech notes, "Our own particles": a Scale of 1 is 32 px of texture to a block). He liked the
impact and the claw swipe and found that the flat ice spikes "really dont match with 2dness with the 3dness". So the
same evening the spikes were built again **in blocks, as a prop**: a model of ours with one clip that is its whole
life (out of the ground, a flash, every block flying, frost left on the ground), stood by `world/Prop.java` and
shown by `/rpg check 16` beside the flat picture (0.1.10 to 0.1.13, each seen in his game).
It works by both ways of starting a clip, in two models: lit as the world is lit, or making its own light (which by
night lights the ground and the creature in it). The rule it tries: light and motion are flipbooks, what stands on
the ground is a model in blocks, a mark on the ground lies flat. **Whether P3's effects are made that way, and
which of the two models, is his call**; he has the frames (`ice_spikes_blocks_vs_flat.jpg`,
`ice_spikes_own_light.jpg`) and can run the checks. The props are trials: in no fight. His word on them the same
evening: "Its really good makes me think if we could improve the 'flats'". A flat effect played as particles cannot
glow or light anything (the game's particle format has no key for it: tech notes, "What a particle cannot do"), so
the flats he likes (the ice impact, the claw swipe) were built again **as props** at his "Yea go ahead": the same
drawings on quads in a model, in front of the target, a flash behind it, blocks that fly and land, and a lamp the
server sets in steps so that it flares with the hit and dies (0.1.14 to 0.1.16, each seen in his game by day and by
night; **0.1.16 is installed**). `/rpg check 17 [slash]` plays the new one at one wolf and today's particles at
another; he has the frames (`ice_impact_new_vs_old.jpg`, `claw_swipe_new_vs_old.jpg`). **He took them the same
evening** ("Yes seems good", to: do these two pass, and should hit effects be made this way from here on): Decided
(main tab, Effects; P3 tab, rule 9: a hit glows and lit, until his "no lamp" of Dec 5, and what has a body stands in blocks). Which of the two
block spikes is still open. The two were trials until 0.1.17 (below).
**Before that step he sent four more Grimwilds pictures** (Dec 4, 21:03: three class cards, each with a role, a
weapon, attributes, a class level, six or seven skills with mana costs and passives that open at class levels; and
"The Reliquary", a book of ranked, tagged boons with what each leads to, what unlocks it and a record) and asked
whether a system like it would work with ours. Answered in the chat: yes in outline, since it is the finished form
of what the main tab already decides (level-up picks are its boons, mastery its class level; it is milestone 4, and
it fills "Spending mastery" and perhaps "Harder tiers" of Still to design). What to take: ranked and tagged picks,
one engine a class, the book, the class card at the camp; what not: every skill from the start, its volume, its
bonus for small parties, its names and look. **It is in the design doc as a proposal since Dec 4, late** (main tab,
"Classes and picks: a proposal", with three Proposed rows in Decisions so far and four open questions): one small
meter a class (first drafts: the mage's Weave, the warrior's Momentum), a trait in three ranks with a tag on every
pick and offers that lean toward the tags held, a pick that leads to another, mastery counted in levels on a class
card at the class's banner, and a book at the campfire. None of it is decided, and none of it is built before the
rules model has it (the proposal's last list). It was offered first.
His word on the order (22:00): "What ever you think is best". So: **the fight's effects first** (his own priority:
one fight finished before the game grows wider; that answer is also his go-ahead for the build in his game), **then
the proposal** in the design doc, which needs no PC.
**0.1.17 put the two hits into the real fight, and 0.1.18 mended what it showed** (Dec 5, his "alright pc back on go
ahead and continue": both builds booted, staged, installed and played by Claude; 0.1.19 has followed: below). The props
have their own names (`Rpg_Prop_Ice_Impact`, `Rpg_Prop_Claw_Swipe`; the models of 0.1.16 byte for byte). Ice lands as
the ice impact (`look.json` `effects.land.ice`); a wolf's Bite, Strike and Rend and a bear's Strike and Maul land as
the claw swipe (`look.json` `lands`: unit, the rules' name of the move, what it lands as; the Trork's Bite, a chop on
the screen, keeps the plain blow). A hit knows whose blow it is from the action it lies in (`Beat.move`,
`Segment.action`); a prop is scaled to what it hits (the unit's height over the wolf's it was drawn for, between 0.5
and 1.4 until 0.1.19 made it one size: below; a scaled model's clip is scaled with it, seen Dec 5); a fight that is
stopped takes its props with it (`Runner.drop`; seen Dec 5 late with `/rpg stop hit`); with motion reduced a hit had no lamp
(no hit has one since 0.1.19). **What the game showed and 0.1.18 mends: a hit faces the eye.** The overview sees the ends of
the line from up to 37 degrees to the side, so a drawing hung toward the lane's side was drawn beside its unit (the
claws missed the Trork Warrior). Since 0.1.18 a hit is turned to the eye of the shot in use, stood on the line from
the unit's feet (since 0.1.27: from the middle of its box) to that eye by the box's reach that way (`Stage.hit` with an eye, `Stage.reach`, `Prop.place`), and
shifted by its ink's lean (`props.json` `lean`, measured by `prop3.py`), and it lands on the unit by day and by
night. What that look left open (a miss on an enemy with no word, the hit at an upright unit's waist, its size on
big units, its lamp lighting the whole line by night, claws on every blow) went to him on four boards
(`hits_in_the_fight_by_day.jpg`, `hits_by_night_lamp_vs_calm.jpg`, `hit_on_the_far_unit_before_after.jpg`,
`hit_sizes_close_up.jpg`), and 0.1.19 (below) is his answer built.
**He asked for the plan the same afternoon** ("lets go over the plans, and get an idea whats next and next"), took
the order given ("alright go ahead") and made four calls on the boards (15:04): "sizes can be normal probably just
for special enemies would it change", the hit's height left to me, "no lamp", and "either claws or a bite would be
better". The order: (1) finish one hit on the two we have (a light hit, a heavy hit, a critical and a kill told
apart: rim then colour, shake, a hold, layered sound; with the small faults); (2) the four hits with no drawing yet
(a fire burst, a blade's slash, an arrow's hit, an arcane hit), each a trial first; (3) the party's moves, P3.4; (4)
the enemies' moves, P3.5, with P3.2's other half (plates over the units, check 12); (5) sound and music, then flow,
P3.6 and P3.7. After P3: two players in the one fight as a test, then milestone 2. A second lane that needs no PC:
classes and picks in the rules model, once he answers the proposal's four questions.
**0.1.19 carries his four calls and is installed** (Dec 5, 15:40; booted, staged, installed and played by Claude):
**a hit is one size** on every ordinary creature, the size drawn for a wolf (`Stage.scale`: smaller only on a unit
shorter than a wolf; up to 1.4 on a special enemy, which is the rules' role MINI or BOSS); **it hangs at the chest of
a creature that stands upright** and at a beast's flank, by a copy of the prop hung higher, never by a lift (each flat
prop has `_Mid` at 1.20 blocks and `_High` at 1.55, with its texture and with blocks that still fall to the floor;
`Stage.level`, `Prop.level`; `look.json` names the prop, never a copy); **a hit has no lamp** (rule 9 is now "A hit
glows, and what has a body stands in blocks"; the lamp code stays for trials and check 17's lamp word); **a miss on
an enemy stands over it as a word** (its nameplate says "Miss" for 0.9 s: `NumberCue.over`); and **a bite is drawn
and is a trial** (`Rpg_Trial_Bite`; our own drawing, `tools/fx_rpg.py` `bite_frames`; `/rpg check 17 bite [creature]`
plays it beside the claws; in no fight until he takes it, then `Rpg_Prop_Bite` and `look.json` `lands.Wolf.Bite`). He
has three boards (`hits_0_1_19_one_size_at_the_chest.jpg`, `bite_trial_beside_the_claws.jpg`,
`night_hit_lamp_before_and_after.jpg`).
**He took the bite the same afternoon** (15:40: "its good, think thats good enough for the art, lets work on the
next thing"): it is `Rpg_Prop_Bite` and a wolf's Bite lands as it since 0.1.20, and **the art of a hit is settled
for now**. The next thing was how a hit feels, and **0.1.23 has it and is installed** (0.1.21 to 0.1.23, each
booted, installed and played by Claude; proposed in the Motion tab, "A hit by weight", and waiting on his eyes and
ears): **a hit has one of four weights**, light or heavy by the move's multiplier in the rules (heavy from 1.3), a
critical by the roll, a kill by the outcome (`actions.json` `weights`, `Actions.weight`, `StagePlayer.land`;
`BarTest.everyHitHasItsWeight`). The weight sets how hard and how long the camera is thrown (10, 20, 30 and 42 px
on a 1440 px picture, measured; one to four swings), which layer lies under the hit's sound (`hit-heavy`,
`hit-crit`, `hit-kill`), how far the unit is shoved and how long it hangs before it answers. **The flash**: the
whole model white for a tenth of a second (`Rpg_Flash`, a ModelVFX of the pack's carried by the entity effect
`FragmentRPG_Flash`; `look.json` `flash`), then the element's colour, both added in the same instant; a plain blow
has the flash alone. **A shake rides on a glide**: `BattleCamera` keeps where the client's picture is by the
client's own law (it covers a share of what is left, the lerp speed, every sixtieth of a second) and throws the
view from there every tick; until then a shake snapped the rest of a glide in one frame at every party bolt.
Claws slash and a bite snaps (`sounds.lands`), and a bolt leaves early enough to be seen arriving with its hit
(`flight.lead`). **The game's own camera shakes do not move a server camera's picture**, by packet at any strength
(check 18). He has three boards (`a_hit_in_four_weights.jpg`, `hit_flash_before_and_after.jpg`,
`frost_bolt_in_the_fight.jpg`); `/rpg check 18 weights` plays the four on one wolf. The sounds were chosen by name
and by measuring their files: Claude cannot hear them.
**He said "alright next" that night (22:03), and 0.1.24 and 0.1.25 followed; 0.1.25 is installed** (each booted,
staged, installed and played by Claude). 0.1.24 tried three things in the game: a real stop on a hit, the hero's
body answering a hit, and a fight stopped in the middle of a hit. **The server can stop one player's time**: the
packet the game's own `/time dilation` sends a whole world, sent to one player (`world/Tempo.java`), holds both
creatures, the hit's picture and the camera's glide still on that player's machine, to the frame, while the
server runs on and the hit's sound plays through (check 18 `stop`; the Motion tab had said a mod cannot do this).
**A player's own character is moved by a Teleport a tick** (`Battle.place`): out and back exactly, the hurt clip
playing through; the game's shove (a velocity) threw the hero six blocks where a third of one was meant (check 18
`hero`). **`Runner.drop` is seen**: `/rpg stop hit` stops a fight 250 ms after its next hit's picture is stood, and
the next frame is an empty lawn. 0.1.25 builds the first two into the fight (the Motion tab, "The hold is a real
stop", "The hero is shoved too"; proposed and built, waiting on his eyes): time stops for the player a tick after a
heavy hit (66 ms), a critical (100) or a kill (133), never into the next hit of the same move (`actions.json`
`weights.<weight>.stop`, `stopAfter`; `Actions.stop`; the HOLD cue carries it; `HoldCue.Stop`); the flash and the
colour last as much longer; the camera keeps a clock of its own that a stop stops, so its swing comes after
(`BattleCamera.pause`, `resume`); a prop's clip is held with it (`Runner.held`); and the hero is shoved by a hit
and steps aside on a miss as every unit does. He has the film `hit_stop_and_hero_shove_0_1_25.mp4`.
**Step 2 followed the same night: the four hits with no drawing yet stand as trials in 0.1.26, which is installed**
(Dec 6, 00:20; built, booted, staged, installed and played by Claude; in no fight until he has seen them). A fire
burst (`Rpg_Trial_Fire_Burst`: a sun, a ball of flame that hollows into a ring, torn clumps, cinders), a blade's
slash (`Rpg_Trial_Blade_Slash`: pixelfx's sword slash in steel, drawn at a smaller radius so that its crescent is a
fat moon; the first build's was a hair across a wolf), an arrow's hit (`Rpg_Trial_Arrow_Hit`: a bold star, a
ring that breaks, splinters, a small red wound that stays) and an arcane hit (`Rpg_Trial_Arcane_Hit`: a star, a
circle of two rings, six runes that hang on it and pop one after another). Three are drawn in `tools/fx_rpg.py`
pixel by pixel as the bite was. `/rpg check 17 fire | blade | arrow | arcane [creature]` plays one beside what a
fight uses for that hit today (`Impact_Fire`, `Impact_Mace_Basic`, `Magic_Hit`: each small, short and saying
nothing of what struck), and `/rpg check 18 weights fire | ...` plays one as a whole hit. Seen by day, by night, at a
wolf's flank, a Trork's chest, a bear's and a zombie's: all four read from the first frame. Of the rules' 6,212
simulated hits 996 land as props of ours today; these four would take up to 2,825 more (fire 477, arcane 230, the
Shot 107, blades up to 2,011). He has two boards (`four_new_hits_new_vs_today.jpg`,
`four_new_hits_tall_creatures_and_night.jpg`) and the film `four_new_hits_0_1_26.mp4`.
**His word on them was "alright next" (Dec 6, 17:02), read as: they pass for now, move on. 0.1.27 puts the four
into the real fight, and is installed** (built twice, booted, staged, installed and played by Claude in three
fights). They are `Rpg_Prop_Fire_Burst`, `Rpg_Prop_Blade_Slash`, `Rpg_Prop_Arrow_Hit` and `Rpg_Prop_Arcane_Hit`,
the trials' files byte for byte, and `look.json` alone says where each lands: the fire burst on every fire hit
(`effects.land.fire`); the arcane hit on the Strike of the Mage, the Healer and the Owl (`lands`; arcane's own
landing stays `Magic_Hit`, which mends, wards and circles share); the arrow's hit on the Skeleton Archer's Shot;
the blade's slash on the blows of the Trork Warrior and the Trork Chieftain, the two units whose role in the
game's own files holds a blade (a battleaxe; a Zombie, a Ghoul and the Aberrant Brute hold nothing and keep the
plain blow, and so do the hero's plain blows until a class has a weapon in its hand). Those are calls made
without him, and his to overrule. The slash and the arrow have sounds of their own (`sounds.lands`: the Trork's
battleaxe's impact, the game's full-charge arrow hit; read and measured, not heard). 3,055 of the rules' 6,212
hits now land as props of ours. **The first fights showed one fault, and the second build mends it: a hit stands
over the middle of the unit's box, not over its feet** (`Stage.middle`, `Stage.reachFromMiddle`): a Trork stands
hunched, a third of a block ahead of its feet, and from the far end's angle the fire burst began over its back.
He has three boards (`four_hits_in_the_fight_0_1_27.jpg`, `hit_on_the_body_before_and_after.jpg`,
`found_for_the_partys_moves.jpg`) and the film `four_hits_in_the_fight_0_1_27.mp4`. The fights also showed three
things that belong to P3.4 and are not mended: a bolt lands before the camera is back from the cast (the unit at
the far end is cut by the screen's edge as it is hit, and the bolt crosses the lane in a fifth of a second); the
Strike's bolt is the game's lime orb beside a violet hit; and a hit's first tenth of a second is white on a white
creature.
**His word on that film (Dec 9): "i like the fire burst but i dont like the arcane hit cause its only seen for like
3/4 frames unlike the fire burst. like the arcane hit teleports through its animation". 0.1.28 draws the arcane hit
again, and is installed** (built, booted, staged, installed at his approval and played by Claude by day and by
night). Both hits play the same 0.93 s clip; the first arcane drawing held a readable picture for four of its
sixteen drawings (a circle in one-pixel lines), then left dark tiles and a pop that stood somewhere else in every
drawing. The new one is one motion: a point in a ring, a star that swells, a disc of light in a ring of six runes,
the light opening into rays, the ring widening, turning and breaking into arcs. It inks a tenth of its frame or
more in 10 of 16 drawings (the fire burst 9, the old one 4) and shows for 18 to 20 recorded frames in a fight
where the old circle showed for 4 to 6. The prop keeps its name (`Rpg_Prop_Arcane_Hit`): a mend of a drawing he
turned down, not a new hit. He has two boards and two films (`arcane_hit_before_and_now.jpg` and `.mp4`,
`arcane_hit_in_the_fight_before_and_now.jpg`, `arcane_hit_in_the_fight_0_1_28.mp4`). **The fire burst he likes.**
He has said nothing of the arrow's hit or the slash; by the same measure the arrow's hit is the thinnest drawing
(no drawing inks a tenth of its frame), which is by intent and has been named to him.
**The same evening he said which part he had meant: "the flying part is the one i meant ... but it is still an
improvement, lets see how fast you can update the flying part now".** His "3/4 frames" and "teleports" were the
Strike's bolt: three puffs of the game's lime `Flying_Orb` along the way, in a travel of 120 ms (the `strike`
template's, a fighter's step; the Fireball's is 200, the archer's arrow's 500). **0.1.29 and 0.1.30 answer it, and
0.1.30 is installed** (five and thirteen minutes after his word; booted, not seen by Claude: he was at his game
and looks himself). 0.1.29: `look.json` `flight.arcane` is `Eye_Void_Blast`, the game's own void projectile (its
Fireball model in the void texture, two violet ribbons), a stand-in in the landing's colours until arcane has a
bolt of our own. 0.1.30: a caster's Strike flies for 0.36 s and lasts 1.64 s (the Motion tab; `actions.json`
`templates.strike.flight`; `Actions.plan`: a shot takes its template's `flight` for its travel), because the first
build flew the new bolt in 60 ms and I had called it done. Fireball and Frost Bolt are untouched. **Two rules from
that evening: when his word names a move, say back which part is meant (the gather at the hand, the bolt, the
landing) with one picture before building, and send a new drawing as a board first; and read the stage's cue list
(`cues N`) for a move's beats before deciding what is wrong with how it shows.**
**His word after a fight on 0.1.30 (Dec 9, 19:56 his time): "100x better".** So the bolt reads at 0.36 s, the void
blast stays as the stand-in, and 0.36 s is the measure for the Fireball's and the Frost Bolt's flights (0.20 and
0.16 s today). Asked whether those two should fly as long, he said "think its good, look alright" (19:59), read
as: they stay as they are.
**On Dec 10 (14:22 his time) he stepped back from P3 to the game itself**: "i want to take a step back and look at
the game mechanics and core gamplay ... I'm thinking of changing things, before doing it I want to see what ideas
you can come up with ... I was thinking making it more DND however you want to interpret that." Ideas went to him
in the chat (build log, Dec 10: rests with a price, doors with tells, checks and fights on a visible d20, class
features on a rest clock, monsters with tricks, reactions, ranks; and what not to take from D&D). **Nothing is
decided, nothing of it is in the design doc, and P3.4 waits on it** (the list of moves may change). What he takes
goes the rules' way: the design doc as a proposal, `rules_v0.py`, the simulator, then Java. A number about how the
game plays is read off the simulator's own line before it is said (a repeat share worked back from `pace` was
four times too high).
**His answer the same afternoon (14:37): "I pretty much agree with all that, the die is a huge change and
back/front rank aswell but i dont think I dislike it, think it can really elevate everything"**, with the party
at four, and he asked for "a quick 'game' just in your self". One room was played on paper with dice from a fixed
tape (`rules/playtests/2026-12-10-d20-on-paper.md`: the napkin rules, the game, what it showed). It held up; four
things to change before a real draft (the back rank too safe under Taunt, whoever acts should roll, a roll rides
the wind-up, a failed check must cost something). **Still nothing decided or in the design doc**: the next step,
if he says so, is a rules draft there and the simulator.
**His calls on that game (14:57)**: an enemy with range may hit the back rank ("backline is really squishy so");
Taunt stays as it is ("a specialized skill ... no damage no nothing"); resisting may be a stat of its own (the
rules have Ward and Resolve: a spell rolls against Ward, so whoever acts still rolls); a quick roll is fine; and
no sneak check: what is behind a door is seen by a passive of a support or hunter role, or by an item. He then
asked for "more innovative ideas ... character passives, gear/item specs ... items? Crafting? Evolution? ...
before we really lock in": a second round went to him in the chat (build log, Dec 10, 13:57: the d20 as gear, a
flip for a reroll, buffs as small dice, the monster's trick as a trophy, a property for each weapon type, a
passive in front and another behind, reactions that fire by themselves, camp actions with cooking, a dungeon that
rolls too, evolution as forks). **He picks which go into the first draft; until then nothing is written into the
design doc.**
**He took them all (15:09: "Think these all work, think these are all good") and asked for the same test with all
of them in, and for a view on characters evolving.** The room was played again
(`rules/playtests/2026-12-10-d20-on-paper-2.md`; dice from `rules/playtests/dicebox.py`, which rolls blind): 4
rounds where the first game took 6, 47 damage taken where it took 151, and one plain d20 among the party's
fifteen rolls. Each idea works; all at once they take the risk out. Earned their place: the flip, a Seer's kept
dice, reactions that fire by themselves, one roll read against AC and against Ward, a weapon's property, the camp
and its meal, the nemesis. To change before a draft: one tool on the die a hero, advantage earned and never worn,
rank passives later, a Dungeon die with no blank and monsters that keep pace with the heroes' tools. Characters
evolving, as answered: a form at each act's boss, one of two offered from what the hero did, each a rule-changing
power, a visible change and a better die. **Asked of him: whether the first draft is written with that trimmed
set. Still nothing in the design doc.** A paper game is played with the dice box, never from an open tape.
**He objected (15:23), and was right: "did you change the enemies at all? This was like a starting fight ... but
you said things that that are most likey late game."** The second game had set a mid-run loadout against a
level-3 room. Played again fairly (`rules/playtests/2026-12-10-d20-on-paper-3.md`: party and enemies at level 9
in act 2 by the rules' own scaling), the same loadout made a tense fight: 199 damage taken, 47% of the party's
health, and the Tank from 158 to 68 in two blows. So "all at once they take the risk out" is withdrawn; what held
in both games is that advantage came on 12 of 15 party rolls (and left the flip unused) and that a short fight has
fewer turns than the party has tools. **A paper game sets party and enemies at the same point of a run, by the
rules' own multipliers, before anything is said of balance.** In the same message he put **styles** in place of
evolving forms: "mage can go to fire/ice mage, warrior can go to breasker/ crusader": one choice that bends a
class. Taken up as the better idea (one rule on the die, the keyword it leans on, a look). Asked of him: when a
style is picked. Still nothing in the design doc.
**His answers (15:44)**: a style is changed into during a run, "then once you unlock it you can start with it
forever"; and "the passives are passives right so they can stay". He asked for one more check of the whole. Given
in the chat (build log, Dec 10, 14:44): to change, advantage earned and never worn, turning and stunning that
break on damage, a hero who never loses a whole turn, kept dice placed on their owner's turn; to add, rank
attacks that Taunt cannot pull, the camp gate's keeper holding the Dungeon's dice with most spent at the boss,
tools and enemy tricks arriving by stage, the nine hotbar keys as the budget for anything active, numbers on the
die that never grow, one die and no damage dice; smaller, our own names, simple allies, acts of seven stages.
Asked of him: whether the draft goes into the design doc with these in.
**He said "Go ahead" (16:00), and the draft is in the design doc as its own tab, "The d20 draft"** (between the
main tab and Rules v0; copy `docs/design/d20-draft.md`): his calls of Dec 10 with his words, why (24 of a run's 27
fights are won 97.5% of the time or more and a camp heals for nothing), the die (one d20 by whoever acts against
Armour or Ward: crit, hit, graze, miss; a spell never misses outright; its odds by arithmetic: with +5 a blow
misses outright 20% of the time against Armour 14 and 30% against the Tank's 16), a fight (a rolled order, two
ranks, rank attacks past Taunt, the nine keys, holds that break on damage), enemies (a trick for each creature,
the Dungeon's dice at the gate keeper, the nemesis), the run (doors, a camp that costs a food, six camp actions,
events as checks), what a hero carries (die, weapon, reaction, trophies, rank passive, class power, style), what
changes in the other tabs, the three paper games, what is not taken, the order of work and six open questions.
**It is Proposed: nothing of it is simulated or built, and rules v0.3 and the other tabs stand until it has been
simulated and he has taken it.** Every row says where it comes from (his call, the first or second round of ideas
he took, a paper game, "my check"). New in the draft and not yet seen by him in the chat: "Armour" as the word
for the number a blade rolls against; working names of our own for the class powers (Grit, Onrush, Draw Deep,
Daybreak); styles for the Healer (Dawn Priest, Seer) and the Tank (Warden, Anvil) and one rule for each of the
eight styles; a first guess of which tool arrives in which act; a level-up chosen at a camp, so a party that goes
on carries its pick; and how today's stats carry over, which touches his Stats row (with Shape and Between
fights, three decided rows are touched, and the tab names them). The main tab has a Proposed row for it
("Core rules") and pointers; the P3 tab says P3.4 is on hold and that ranks would settle the echelon question.
Its order of work: (1) his read and his answers, (2) the core in the rules model beside v0.3 (the die, ranks, a
rolled order, Armour and Ward, camps with food, doors), tuned by the simulator to today's target, (3) the Java
rules and fixtures made again, (4) the fight in the game with the die and two ranks, then P3.4, (5) styles,
trophies, dice as gear and camp actions in slices. A borrowed name
(of the tabletop game's powers and tricks) goes into no doc and no file from here on: the paper games' files keep
the ones they were played under, as a record.
**He answered its six questions in the tab and said "Go ahead, and i answered" (16:28)**: nine stages stay ("Keep
9 for now"); the Healer's and the Tank's styles are good but "dont like anvil" (a draft in its place, Juggernaut,
is an open question); a style is changed "as a 'event' ... where it happens"; a fallen hero is "down until
revived/ passive/item says so"; "Breather is good"; and of the names he asked "What do you mean?" (asked again in
the tab, plainly). **Step 2 is done: the core is a rules model beside v0.3, `rules/rules_d20.py`, tuned by the
simulator** (the die, two dice, small dice, the flip, the rolled order, ranks and cover, range aiming at the back
rank, going on, a breather and a camp, food, the Dungeon's dice, doors; none of the heroes' tools or the enemies'
tricks yet). With enemy damage x 1.39 (boss x 1.60), enemy health a further 20% an act and 18.5% more damage for
each hero after the first, both test parties clear 66% of 1,000 runs (65.9 and 66.1). What it found (the tab's
section "The core in the simulator", `rules/results/d20/`): boss fights are 43% of the fights four heroes lose
(v0.3: 78%) and act 2's normal fights are lost 4.4% of the time; a newcomer clears 44% (24%) and a tier costs
about 10 points (15); without flips four heroes clear 41%; a free camp after every stage would give 94%, so the
rests carry the difficulty (12 camps where v0.3 has 17, 3 breathers, 12 stages gone on from); elites feed the
camps; without a healer a party clears one run in five (v0.3: 31% and 61%); a Stagger takes 13.5% of the enemies'
turns (3%); Guard as the lower die alone is pressed on 0.9% of turns (3.1%); the order roll fades with level
(the Tank before a Wolf 34% of the time at level 1, 4% at 15); acts 2 and 3's bosses are soft for four heroes.
Changed in the draft by those runs: a rider needs the die alone to meet the Ward; range keeps each move's own
aim within the back rank; a level-up comes where it is earned (my "chosen at a camp" cost 18 points); Armour
and Ward are set by the class or the creature. **Seven questions are open in the tab** (a Stagger kept or soft;
Guard also halving; a Speed that does not grow; a party without a healer; the Tank's second style; a second
change of style; the names). **Rules v0.3 is untouched and stays the game's rules: nothing under `src/` reads the
new model, and step 3 (the Java rules and fixtures) waits until he takes the core.**
**He answered the seven in the tab and said "alright answered and whatever you think is best is to start from"
(Dec 10, 18:37)**: a Stagger soft, "but i also think include a debuff of like minus 5 of roll"; Guard also halves
("yea i think so"); a Speed that does not grow ("maybe affected by like gear?"); a party without a healer waits
for the slices ("wait for 2ndry thing like you say mending/reactions"); Juggernaut "fine for now"; a second change
of style not for now; of the names only Armour confused him ("so i would need to roll a 12 armour to hit??": he
reads armour as defence, which it is; the tab now has a worked roll: the target's number, d20 + 5 must reach it).
**All three rule calls are in the model, and so is the first slice, my pick of what to start from: a class power
for each hero and a trick for each creature, tuned again** (`rules_d20.py`; `SET=core` puts step 2's model back,
and it still plays step 2's tables roll for roll: `results/d20/core`). A Staggered unit keeps its action and its
next roll is the lower of two dice with 5 off (read as: both; said back to him); Guard is the lower die and half
the damage; Speed is a number of the class or the creature (`NUM`: what 2 + Agility gave at level 1). Powers, two
uses until the next camp: Grit (quick, a fifth of the Tank's health), Onrush (a second action), Draw Deep (quick,
a quarter of the Mage's mana), Daybreak (the Healer's action: one roll against each undead's Ward, a hit holds it
for 2 turns until it is hurt). Tricks: a Trork Warrior's wild swings, a Wolf's pack and Pounce, a Zombie that
stands back up unless the killing blow's own die shows 11 or more (or fire, light, a crit), an Archer that blunt
blows hurt double, a Ghoul's numbing Rend (the member's next turn is a Strike or a Guard). At step 2's numbers the
three calls alone give 82% and 79%; with the slice and enemy damage x 1.50 (boss x 1.73, 19% for each further
hero) both parties clear 66% again (65.9 and 66.8 on 1,000 runs): the enemies hit as hard as under v0.3. Found
(the tab's section "Your calls and the first slice in the simulator", `rules/results/d20/`): Guard is pressed on
4.6% of turns and is worth 22 points; his Stagger cleared as many runs as the old one; the four powers are worth 21
points to four heroes (Grit 10, Onrush 6, Draw Deep 4, Daybreak 4) and one point to a hero with three allies; the
tricks cost four heroes 6 points; 64% of four heroes' lost fights are normal fights (act 2's: 5.9% lost); without
a healer 32.8% and 30.0% (19.9 and 21.5 at step 2). **Two parts are measured and left out, his to call**: the
Trork Chieftain's wild swings (both parties 42%, boss fights 65% and 76% of the losses) and the witch's chant (a
d4 on the others' rolls from act 2: 14 and 7 points; by the draft's rule a trick arrives with the heroes' tools,
and act 2's are not in). **Three questions are open in the tab**: what Agility feeds now that Speed is set by the
class (my proposal: how many times a rest a reaction fires, as Luck sets flips); the Chieftain plain or wild; and
whether he takes these rules as the game's once the first reactions are in, so that the Java port can start.
**His word of Dec 11 (09:16), with a screenshot of what agility usually does in RPGs (turn order, evasion and
dodge, accuracy and crits): "Amy pf these work? Chieftain for that so whatever you want. What are reactions
again?"** The Chieftain is mine to call: plain for now, and a later pass on bosses tries him wild only while he is
enraged. Agility, proposed in the tab and asked of him: of his three, evasion and dodge, as a count: sidesteps a
rest as Luck gives flips, each firing by itself and turning a hit on the hero into a graze (turn order is what his
call of Dec 10 took from it; accuracy and crits are numbers on the die, which never grow). Reactions were
explained to him in the chat from the draft's slots table. Two questions are open: Agility, and taking the rules.
**He said "Sure what you think is best" (Dec 11, 09:51), and the sidestep and a first reaction for each class are
in the model, tuned again** (`rules_d20.py`; `SET=slice1` puts the first slice back, `results/d20/slice1`). The
sidestep: every party member, hero or ally, has one a rest for every 5 Agility; it fires by itself on a blow that
would take a third of one's health or more, which grazes instead; a camp gives them back. Reactions (working
names): the Tank's Step In (the round's first attack on an ally in his rank keeps the lower die), the Warrior's
Payback (an attack on him that shows 5 or less is answered with a Strike, once a round), the Mage's Afterglow (a
spell she pays for that shows 15 or more lands again at half of what it did), the Healer's Vigil (a blow that
leaves an ally under a third is answered with a small mend for 5 mana, once a round). Four first drafts were
changed by the simulator and are kept behind keys: a sidestep for every 3 Agility for heroes alone (four heroes
went from 65% to 88% on that alone), Afterglow as mana back (worth nothing), Vigil as a fallen ally stood back up
(16 to 28 points, and nothing like it without a healer), Step In for either rank (the Warden's width). Enemy
damage is x 1.76 now (boss x 2.02, 20% for each further hero), the largest step so far, and both parties clear
67% (66.9 and 67.5 on 1,000 runs). Found (the tab's section "Sidesteps and the first reactions in the simulator"):
the sidestep is the biggest single tool (23 and 41 points; the party with allies lives on its allies'); the four
reactions are worth 7, 6, 5 and 4 points to four heroes; without a healer a party clears about one run in two
(48.1 and 53.8, from 32.8 and 30.0); four heroes lose 73% of their lost fights in normal fights and beat 85, 95
and 97% of bosses, so the boss needs its own pass; a full run is 122 and 118 minutes. A reaction or a tool whose grid row says it is worth
nothing while it fires often is a bug until shown otherwise (Step In was marked used before its roll was read).
A session can stall with nothing running (two hours on Dec 10, until he sent his message again): a background job
is waited for with an `until` loop under the call's time limit, never with one long `sleep`.
**He took the rules on Dec 11 (11:37 his time): "Go ahead"**, to "Do you take these rules as the game's rules, so
I can start porting them to Java and get the die into the fight?". So what `rules/rules_d20.py` plays is Decided
(the die, ranks, the rolled order, rests and doors, class powers, creature tricks, sidesteps and reactions; main
tab, Core rules), and it is the reference model. The rest of the draft tab (styles, trophies, dice as gear, weapon
properties, rank passives, camp actions, events as checks, the nemesis) stays Proposed. **Step 3 is done the same
hour: the d20 rules are in Java, `dev.fragment.rpg.d20`, equal to the model** on 50 fight logs line for line, the
six saved tables character for character, 1,200 runs one by one and one whole run of each party roll by roll (all
equal on the first run), with 33 rule and run tests worked by hand on loaded dice. It is a package of its own
**beside** `dev.fragment.rpg.rules` (v0.3), which the stage and the world still play: `main` still builds the
game as installed (0.1.30), nothing in the game has changed, and nothing outside the new package and its tests
imports it. The old package, its tests and v0.3's fixtures go, and the new one takes the name
`dev.fragment.rpg.rules`, when the fight in the game has moved (`docs/prompts.md`, last section). The model's
switches for drafts that were measured and left out have no twin in Java.
A line with a bear and a wolf in it is long, so it is seen from further away and its units are small: one echelon as
built, or two ranks under a higher eye, is Angel's call (P3 tab, "Open"). A player's own hour of the day works
(check 14) and was tried on the stage: it changes the picture's colour and gives no long shadows; none is chosen.
**He said "Next" the same afternoon (14:37 his time), and step 4's first board went to him: three tall pictures in
the chat** (`d20_board_1_the_roll.jpg`, `d20_board_2b_the_flip_and_keys.jpg`, `d20_board_3_two_ranks.jpg`; drawn by
`design/render/dice3.py`; the first two over frames of his game, so outside the repository). **Nothing of it is
decided or built; it waits on his word.** What it proposes (`docs/prompts.md`, "The d20 rules in the game", has it
point by point): the die lands in the move's ribbon with what it needed, and the result stands over the damage
number as a word; the card shows the need on the enemy under the pointer and the odds; a flip is offered in the
bar's place and only when the other face reads better, left-click to keep and right-click to flip (a number key
cannot answer: the game reports a key only when it changes the slot in hand); the class power is the sixth cell on
every class (the d20 tab's row), quick as the potion is, with Onrush armed before the Warrior's first blow; chips
over a hero's plate for flips, sidesteps and the power's uses; what fires by itself is a tag over the unit. Said
on the board and still to be designed: from level 9 (the Mage: 11) a hero knows five skills and the bar holds four beside the
power (a choice at a camp; not in the model), and the powers have no paintings (the Mage's cell wears her cap).
**The ranks went to him two ways, measured**: the line (today's echelon with 1.2 blocks free before each back
rank; every unit about 6% smaller than today, nothing else changed) and the columns (an eye 33 degrees down, each
rank across the lane; units about today's size, the fight 15.5 blocks end to end in place of 22.7, and a new
overview for everything built on today's). The columns are a sketch of mine, not a rule of Stage's. Asked of him:
whether both go into a trial build to be stood in his game, since block figures cannot show how his creatures look
from above. A layout's sizes are read off `python3 dice3.py <folder> seats` before they are said: my first try
fitted the rows against the wrong picture height and had the columns smaller than today.
**His word on the boards (Dec 11, 21:00 his time)**: "yes thats fine" to the trial build; "for moves that are
numbered i would like to be able to have the option to also click on them i dont like only having the option that
i have to press a number"; "yes onrush they decide before"; "i think the 2 columns are best. so the screen doesnt
stretch 100 blocks out". So: **a numbered move can also be clicked** (the game sends each click's screen point and
a HUD has no events of its own, so a cell is clicked by the point; the point's units and how the bar lies in his
window are measured in the trial build first), **Onrush is declared before the Warrior's first action** (the
model's player still decides after it: the model and the Java rules follow with the next change to the rules),
and **the two ranks stand as columns** (his pick; the trial build stands the columns and the line beside them in
his game before the fight is built on the columns).
**In the same message he proposed more results on the die and asked where stats come in**: "rolling a 1-4 misses
5-8 halfs 9-16 hits 17-19 crits and 20 is a better crit ... if you have a 1000 strength and you roll a 4 you still
miss. does that make sense?" Answered in the chat and in the d20 tab's section "More results on the die: your
ladder": yes, a miss is read against the target's Armour or Ward and no stat of the attacker moves it (Might is
damage and a crit's size, Luck flips, Agility sidesteps); nothing a hero grows makes a good roll more likely, and
his ladder can fill that. **It is in the model behind keys that are off** (`CRIT_FROM`, `CRIT_FROM_FOE`,
`CRIT_TOP`, `LUCK_PER_FACE`, `CRIT_FACES`; no twin in Java) **and measured** (`rules/results/d20/ladder.txt`): for
everyone from the start (A) both parties clear about 51% where they clear 67 (an enemy's crit costs more runs
than a hero's wins; it would need enemy damage about 7% lower); earned by Luck (B: a face for every 3 Luck, three
at the most, enemies at 20) 71 and 74%, and with a 20 that does a quarter more 68 and 70.
**On Dec 12 (10:34 his time) he picked B ("Think B is best") and changed the order of the work**: "i think am
looking for less art and more just trying to have the game done then we can fill in the design/art ... i just kind
of want basic models for now just done quickly". Decided, a row of its own in the main tab ("Art after the game"):
**anything new gets a basic model or drawing in one quick pass that still reads in the game** (who acted, the die,
hit or miss); what is built stays; the layout (the columns) and the controls (clickable moves, keys) are not art
and are done properly; the Motion tab's bar becomes the art pass's bar, and P3's art steps wait for that pass,
after the game stands whole; agents may draw the art in batches then (many drawings, one build, one look in his
game; one small batch first, to see what it costs). The plan he was given: (1) stand the columns in his game and
measure clicks; (2) his ladder and the Onrush declared first into the rules; (3) the d20 fight in the game; (4) a
whole run (doors, stages, camps, food, the boss, level-ups); then the rest of the draft; then the art.
**Steps 1 and 2 are done (Dec 12).** 0.1.31, the trial (the two ranks as a line and as columns behind `/rpg stage`,
the fight's interface on the stage, check 19 for clicks), was installed before Hytale's Update 8 reached his PC
(**the game is 0.8.1 since Dec 12**: the plugin as built runs on it unchanged, the pom builds against it; tech
notes, "The game's update of 2026-12-12") and **was stood in his game on 0.8.1**: the columns hold every unit whole
under an eye 33 degrees down, the line keeps today's low camera and small units, and **a click's screen point runs
from −1 to +1 across the picture with y growing downward**, so nine clicks read as the bar's nine cells (tech notes,
"Two ranks on the stage, and clicks on the bar"). Way B (a party member's crit one face lower for every 3 Luck, 17
at the most; enemies on a 20 alone; a natural 20 a quarter more) and the Onrush declared before the Warrior's
quick action and first action (lost if the first wins the fight) are in the model, tuned again (enemy damage x
1.79, boss x 2.05: both parties clear 68.2% and 66.3%), and in the Java rules, equal to the model on every fixture
(`Fight.Ask.ONRUSH` in place of `AGAIN`). `SET=slice2` keeps Dec 11's rules and tables (`rules/results/d20/slice2`).
The party crits twice as often (16.5% of its rolls), and **a party without a healer gains most** (60.2% and 63.6%,
from 48.1 and 53.8): a healer is worth 8 and 3 points where it was worth 19 and 14.
**Step 3, the d20 fight in the game, is built as 0.1.32** (Dec 12, his "Yes" to starting it; by Opus; tech notes,
"The fight on the d20 rules: 0.1.32"): the stage and the world play `dev.fragment.rpg.d20`; the fight stands in
columns; a move's dice land on the ribbon at half its wind-up and each reading over its target with the die it kept
(Crit 19, Graze 9, Miss 3, Sidestep 16); a flip is offered only when turning a die over reads better (left keeps,
right flips); cell 6 is the class power (an Onrush declared as the Warrior's turn starts); a cell is keyed or clicked;
what answers by itself is played (Payback as its own action, Vigil, Afterglow, standing back up, numbing, Cowers);
`/rpg fight coop` puts the four classes in one fight (stand-ins for the three the game has no model of). Basic looks
throughout. **0.1.32 was installed and played in his game the same evening** (at his "Yed its ready"; two fights by
Claude, filmed: `d20_fight_0_1_32.mp4`): clicks, keys, the die on the ribbon, readings, flips, the four powers, the
Afterglow and the columns work. **0.1.33 mends the four faults they showed** (a long die cut off on the ribbon, a flip
offered for the Afterglow that did not say so, the camera dropping to the echelon's low view when a hero fell, a fallen
stand-in standing again; tech notes, "0.1.32 in the game, and 0.1.33"): both boots exit 0, **installed at his
"yea go ahead" (19:34 his time)** and seen in a four-hero fight the same evening: the two-line ribbon, the camera
kept high on a fall and a fallen stand-in lying down work (the flip card naming the Afterglow did not come up).
**The rest of step 3 followed the same evening (0.1.34 to 0.1.38, at his "Yes, start that" of 20:00; each installed
without asking, as he said then, and played by Claude; tech notes, "0.1.34: ..." and "0.1.34 in the game, and 0.1.35
to 0.1.38")**: the Ghoul stands in an idle of ours (`Rpg_Ghoul`, a child of the game's model; `tools/stand_rpg.py`),
worn from the spawn (`Battle.spawnAs`), and from the first look since its slots are stopped again after the client
has it (`Battle.settleSoon`: the client plays a creature's Spawn set, which never ends on a held one); what a
splitting elite leaves arrives where it fell and the enemies stand again (seen); rules v0.3 is gone and the d20
rules are `dev.fragment.rpg.rules`; key bindings of our own on the number row (0.8.1's input actions: check 20, seen:
each press reaches us, the hotbar still moves too); a fallen member's row loses its words (0.1.38). **0.1.38 is
installed.** Still open in step 3: an interface that sends commands back (0.8.1), in a check first with Angel told
(set aside: clicks by the point work).
**Step 4, a whole run, is built and stands in his game (0.1.39 to 0.1.45, Dec 12 evening; 0.1.45 is installed;
tech notes, "A whole run in the game")**: `/rpg run [coop] [seed]` plays the rules' Run through `stage/Road` (doors
by their tells, a rest with its price, potions, the way on to a mini-boss or a boss, the feast, the checkpoint,
the end; `RoadTest` holds a run through the road equal to `Run.play`), the question on the bar, card and ribbon
(`world/Roadside`; keys or clicks; stand-in pictures in `look.json` `kit.road`), each stage's fight laid again on
the same arena, the party bound again after a level, a camp or a checkpoint (`Battle.rebind`). `/rpg win` wins a
fight at once, for testing. Seen in his game through stages 1 to 10. A click on a plate aims at its unit, and a
click is read against the picture where the game names no creature (`Input.plateAt`, `Input.unitAt`).
**His call of Dec 12 (22:06 his time) on the fifth skill: "replacing mechanic if learning new spell you can get rid
of one for that one"**: a hero carries four skills beside its Strike, and a level that brings one more asks which of
the five to let go (the new one too); the new one takes the key of the one let go. **Done the rules' way the same
night, as 0.1.46 and 0.1.47, installed and seen in his game** (d20 tab, "Four skills on the bar"; tech notes, "The bar's
four skills" and "0.1.46 and 0.1.47: a fifth skill is a pick"): the model's `CARRY` (4) and `LETS_GO` (each class's pick, the skill the simulated player used least from
level 9: Taunt, Rally, Circle, Explosion), `SET=slice3` and `results/d20/slice3` the rules before it; the Java rules'
`Run.learning`/`leave` (a level as the doors are drawn or at a camp; the checkpoint keeps each bar), `UnitDef.letsGo`,
`carriedAt`; the road's LEARN step; `/rpg skip <stage>` (a tester's tool: stages won by the rules alone up to that
stage, stopping where a hero has a skill to let go). On 20,000 runs a row (the simulator's `letsgo`, the model's
`tools/lets_go_d20.py`'s twin, equal to it on 1,000): every skill 67.8% and 66.9%, the four with the least used let
go 67.0% and 67.0%, always the new one let go (what the bar showed before) 62.6% and 64.6%: no retune. It comes once
a run for each hero today (the Tank, the Warrior and the Healer at 9, the Mage at 11). Mine to do when bosses get
their pass, in the model: the Chieftain wild only while enraged, a trick for the mini-boss, and a boss that is the
act's hardest fight for four heroes too.
**The plan of Dec 13 (00:06 his time, "whats next, need a plan")**, sent to him in the chat: (1) a run that saves;
(2) styles, the first slice of the draft's step 5 (the eight styles with their deeds, the change as an event, one
change a run, unlocked styles kept), model and simulator first, his calls, then Java and the road; (3) the other
slices (trophies and weapon properties; camp actions and events on the road; dice as gear and the nemesis); (4)
the bosses' pass, mine, with the act-2 and act-3 enemy gains; (5) two players in one fight (the co-op test; needs
him and a second player); (6) a dungeon to step into, a trial in his game first; (7) the art pass in batches.
**(1) is built and seen in his game: a run saves at every road question** (0.1.48, 0.1.49 installed; tech notes, "A
run that saves"): `Run.toJson`/`fromJson`, `Road.toJson`/`fromJson`, `RunSaves` (`runs/<uuid>.json` in the world's
`mods/Fragment_RPG`), `/rpg run` goes on, `/rpg run new` replaces, `/rpg stop` keeps it. He gave control at 00:10
("I could give you control right now you just wouldn't be able to quit controlling then do it again"): the Claude
app's window comes up over the game whenever control is taken, and he cannot minimize it while asleep, so control
was taken once, held through the test, and given back with his world closed at the main menu.
**(2) is in the model as a proposal, measured, and waits on his four questions** (Dec 13, night; d20 tab, "Styles in
the simulator" and the last questions; `rules/tools/styles_d20.py`, `results/d20/styles.txt`): `STYLES=0` and `START`
all 0 by default, nothing in Java. Taken as the simulated player takes them (the first style whose deed a won fight
saw, from stage 10, once a run), styles lift four heroes from 65.6% to 72.5% and leave the Mage with allies at 67.3%.
Worn from the start: Crusader +11.3, Warden +6.5, Seer +3.9, Fire Mage +3.7, Dawn Priest +3.6, Juggernaut +2.0, Ice
Mage +0.8, Berserker -3.6. Proposed second drafts (his calls): two dice against the Berserker only while he is under
half his health (+9.2); the Ice Mage's 13 to 15 also chill (+5.0); a hit on the Juggernaut is an Armour for the fight,
three at the most (+5.6; a d4, a quarter more damage or Taunt kept each add about 2: the Tank's blows count for
little); a style offered with "Not now". The chant (`AURA`) costs 8 points against styles, so it waits for the rest of
act 2's tools. A retune, when he takes them, is the step for each hero after the first. A study tool that plays
several rows in one worker puts the model's numbers back whole before each row (`copy.deepcopy` of `D`, `K` and any
module table a row changes): the first styles study left keys switched on from one row into the next.
**On Dec 13 (evening) he asked me to play Grimwilds, out since Dec 12, and learn it** ("we can apply that learning to
ours"): one run as his Wizard, recorded in two Game Bar clips in his Captures folder. The write-up is the design doc's
tab "Grimwilds study" (`docs/design/grimwilds-study.md`): what the game does, what it would mean for ours, an order
(the run's summary, telegraphed blows answered by Guard, objectives with a clock first), four names we share with it
(Grit, Afterglow, Momentum, Daybreak) and three questions for him. Nothing of it is decided. How to drive Roblox on his
PC is in the build log (Dec 13, evening); notes and stills of another game stay out of the repository.
**His four calls on styles came the same evening (19:49 his time), and styles are in the Java rules and the game as
0.1.50, installed** (build log, Dec 13, 18:50 Central; d20 tab, "Your calls on styles, as taken"; tech notes,
"Styles in the Java rules and on the road: 0.1.50"). He took all four proposals ("Whatever you think best" and the
like; "Sounds good" to the event that asks): two dice against the Berserker only while he is under half his health,
the Ice Mage's 13 to 15 also chill, each hit on the Juggernaut an Armour for the fight (three at most), and a deed's
event with "Not now". In the model `STYLES=1`, and the step for each hero after the first is 22.3% (from 20%), since
styles lift heroes alone: four heroes clear 66.9, the Mage with allies 66.6 (`SET=slice4` and `results/d20/slice4`
are the rules before). The Java rules equal the model on every fixture; the road asks on a STYLE step after the win
or the camp; the Seer's dice and the Crusader's smite fire by the model's player's rules for now. Not built: a record
per player of styles unlocked and a run started in one. His note "keep these things malleable, if you put a system
to expand these/upgrade" is answered in the tab (each style's numbers are rules of the data) with a draft of styles
that grow in ranks I to III, in the model behind `RANKS=1` (off) and measured: four heroes 69.5 against 66.9, most
styles reach III within a few fights and the Juggernaut stays at I (`tools/ranks_d20.py`).
**He then turned it round (21:04): "am thinking of taking that away and just having it like grimwilds"**: a style's
deed unlocks it as a subclass, picked in place of its class as a later run starts, and heroes grow during a run by
spell upgrades. At his "Yes" (21:08) it is a proposal in the d20 tab, "Subclasses and spell upgrades: a proposal",
measured in the model behind `TRADES=1` and `UPGRADES=1` (off; `tools/subclasses_d20.py`, `tools/upgrades_d20.py`,
`results/d20/subclasses*.txt`, `upgrades*.txt`): each subclass gives something up (`TRADE`) and sits within 2 points of
its plain class alone, though whole parties of subclasses add up past their parts (78.9 for Fire Mage, Crusader, Dawn
Priest and Warden); 24 upgrades, six a class, three offered at every even level, lift four heroes from 59.8 to 80.9,
and enemies x 1.04 with 25% for each further hero bring both parties back to 67. Three questions are his (the prices,
the deeds, the upgrades). Nothing of it is in Java; 0.1.50's styles stand until he takes it.
**On Dec 15 (23:48 his time) he asked for tools and research**: "find 15 skills/ repos that you think would really
help for this. And also research material, download images inspect all of that, swarm if you can." Seven research
agents ran, and every pick was then checked at its source. The result is the design doc's tab "Tools and research"
(`docs/design/tools-and-research.md`): 15 picks (eight to adopt, five to try once, two to read only), what was left
out and why, research on subclasses and upgrades, dice odds, interfaces and hit feel, and Hytale's own docs and art
rules. Its main findings: this file is more than four times the length Anthropic's docs ask for and the repository
has no `.claude/` folder (ten project skills are proposed); Hypixel publishes a sources jar and official docs
(tech notes, "Hytale's own sources and docs"); Update 9 will run the server on Java 27. **Nothing was installed or
changed: every step in the tab's last table waits on his word.** The downloads stay outside the repository.
Waiting for the art pass (Art after the game), and P3's own: of P3.4's first slice, the bolt, a camera that is on
the target before a bolt lands and an arcane bolt of our own in place of 0.1.29's stand-in; Fireball's and Frost
Bolt's flights stay as they are, at his word. Still his: his eyes on the new arcane hit, how the four weights and
the stop feel and sound, the flash (the full white, or the softer trial), the two new sounds, his pick between the
two block spikes, and anything of 0.1.27's mapping he would have otherwise. Not drawn yet: earth, wind and light
hits, and the support moves, which land on their target as a plain blow does. His condition for all of it: keep
the Hytale style, which is blocks in the world and paintings at the game's own densities on the screen.

## The working split, as it was told

As on the fishing project: Fable designs and polishes, Opus implements. Prompts for Opus are in `docs/prompts.md`.
Angel asked on Dec 4 what I think of "using a workflow" (Claude Code's dynamic workflows: a script Claude writes
that runs many subagents in the background, with no question to the user mid-run, at more usage than a session).
The view given: not for steps that wait on his game or his word (P3's fight); yes for wide work a machine can check
(the pick pool by the simulator, the creature catalog, research), run in Claude Code on his PC, one small slice
first to see what it costs. A chat session like this one has no workflow tool. None is set up.
On Dec 12 he asked about running agents for the art once the game has its characters and abilities, "so we dont
have to wait 30min for one drawing": the view given was yes, then, in batches (many drawings, one build, one look
in his game), since most of the 30 minutes was the round trip through his game; an agent starts cold and costs
more usage, so one small batch first.
P1 and the stage player were written by Fable on Nov 29, at Angel's word, because they needed no game; P2's world side
by Opus the same evening. The 0.1.31 trial, its look in his game and the rules' second change (Dec 12) by Opus.
