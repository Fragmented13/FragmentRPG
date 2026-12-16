# FragmentRPG: notes for Claude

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

- Design doc (seven tabs; the d20 draft is the second): https://claude.ai/artifact/HT4z6yHfVeFph3org1xaAr
- Mockups canvas: https://claude.ai/artifact/LTePTHeQssoDujg7nDznRP

## Start of every session
1. Read `docs/build-log.md` (newest entry at the bottom) to see where things stand.
2. Then read the doc for the task:

| Task | Doc |
|---|---|
| The game: pillars, Angel's decisions, a run, combat, units, progression, the classes-and-picks proposal (Dec 4: meters, ranks and tags, mastery in levels, the book), camp, reuse map, engine limits, build order | `docs/design/main.md` |
| The turn rules, their numbers, what the simulator found | `docs/design/rules-v0.md`, then `rules/rules_v0.py` |
| The d20 tab (drafted Dec 10; what the model plays was taken as the game's rules on Dec 11, styles on Dec 13, the rest is proposed; in the game since Dec 12): his calls with his words (27 rows; his ladder, way B, since Dec 12), the die and its four results with their odds and a worked roll, ranks and reach, each creature's trick and the Dungeon's dice, doors, a breather and camps with a price, what a hero carries, the styles, what it would change in the other tabs, step 2 in the simulator (the core: tuned numbers, twelve findings, the model's own numbers), his calls and the first slice in the simulator (the powers and tricks as the model plays them, the tuned numbers, what each part is worth, ten findings, what is left out), sidesteps and the first reactions in the simulator (as the model plays them, the four first drafts it changed, the tuned numbers, what each part is worth, ten findings), styles in the simulator (Dec 13: the eight styles and their deeds as the model plays them, what each is worth worn from the start, second drafts, nine findings), his calls on styles as taken (Dec 13, evening: the three rules, the retune, what moved, what is in the game, a draft of styles that grow), subclasses and spell upgrades (Dec 13, late: a proposal, measured), its order of work and its open questions (three: the prices, the deeds, the upgrades); the three paper games behind it and the dice box | `docs/design/d20-draft.md`; `rules/playtests/` (three games, `dicebox.py`) |
| The d20 rules' reference model: what is in it and what is not, its numbers (`D`) and named sets (`SETS`), how a roll is made and read (two dice, small dice, a Stagger's 5 off), the ranks, the class powers and the tricks (`tricks`, `daybreak`, `onrush`, `stays_down`), the sidestep and the reactions (`sidesteps`, `steps_in`, and in `attack`), the styles (`STYLES`, `START`, `take_styles`, `wear`; `tools/styles_d20.py`), the run with its rests, food, dice and doors, the simulated player's rules; its saved tables and how each was made, step 2's beside them; its checks and tools | `rules/rules_d20.py` (its own description first); `rules/results/d20/README.md`, `slice4/README.md`, `slice2/README.md`, `slice1/README.md` and `core/README.md`; `rules/tools/check_d20.py`, `tables_d20.py`, `grid_d20.py`, `shape_d20.py`, `tune_d20.py`, `stagger_d20.py` |
| The d20 rules in Java: what each class is for, the three things a fight asks (an order, a flip, the Onrush as the Warrior's turn comes), what keeps the port equal to the model, what is not ported, the simulator and its player, the tests and their loaded dice, how the old package went (0.1.34) | `docs/tech-notes.md`, "The d20 rules in Java"; the package's own comments (`src/main/java/dev/fragment/rpg/rules`, `dev.fragment.rpg.d20` until 0.1.34); `rules/tools/export_d20.py`, `run_lines_d20.py`, `run_log_d20.py`; `rules/results/d20/README.md` (the fixtures and their commands) |
| How a turn looks and moves: the bar for a skill, timings, camera, clips, effects, interface, the eight in-game checks; the d20 rules on the stage (the die at half the wind-up, readings, a flip before the move, what answers by itself) | `docs/design/motion-vfx-gui.md` |
| Styles in the Java rules and on the road (0.1.50): `UnitDef.Style` and its numbers, what `Dice`, `Fight` and `Run` do for each style, the deeds, the offer and "Not now", the Seer's kept dice (`Supplies.kept`), a saved run's shape 2, the road's STYLE step, what the stage says, what is not built | `docs/tech-notes.md`, "Styles in the Java rules and on the road: 0.1.50"; `StylesTest`; `stage/Road.java` |
| The fight on the d20 rules (0.1.32, seen in the game Dec 12; 0.1.33's four mends): what the stage makes of the d20 log (an action open across a take while its roll waits, the die's ribbon, readings as words, Payback queued, Vigil, Afterglow, kills), Battle's three asks, Flips.worth, the bar's cells and clicks, /rpg fight coop and the stand-ins, the tests' helpers, what is not seen yet | `docs/tech-notes.md`, "The fight on the d20 rules: 0.1.32"; `stage/StagePlayer.java`, `world/Battle.java`, `world/Flips.java`, `world/Input.java`, `world/Deck.java`; `src/test/.../stage/Plays.java` |
| Rules v0.3 in Java, as it was until 0.1.34 (deleted then: its model `rules/rules_v0.py` stays): what each class was for, how the world side drove a fight | `docs/tech-notes.md`, "The rules in Java"; git history before 0.1.34 |
| The stage player: cues, segments, the timings file, which timings are the tab's and which are proposals | `docs/tech-notes.md`, "The stage player"; `src/main/resources/rpg/actions.json` |
| The fight's interface: its pieces, their ids, what the client takes and what it refuses (check 11), heads cut by a mask, the proof tools | `docs/tech-notes.md`, "The interface in the game: P3.2 as built"; `tools/hud_ui.py`, `tools/hud_proof.py` |
| The world side: every Hytale name it uses (verified), the data files (`stage.json`, `clips.json`, `look.json`), the HUD markup, the boots on the PC | `docs/tech-notes.md`, "The world side, as built for P2"; `tools/hud_ui.py` |
| P3: how far the fight is from the bar, the faults found, what the engine lets us do, the eight steps and each one's "done when" | `docs/design/p3-plan.md` |
| Looking at a recorded fight (timeline, contact sheets, sound levels) | `tools/study/fight_video.py`; `docs/tech-notes.md`, "The third session" |
| Where a fight stands and how its camera sees it: a unit's box, the echelon, the fitted shot, an attacker's stance, `/rpg stage`, what checks 10 and 14 showed | `docs/tech-notes.md`, "The stage and the lens: P3.1 as built" and "Checks 10 and 14"; `dev.fragment.rpg.stage.Stage`; `src/main/resources/rpg/stage.json` |
| What P3.0 changed and what its fight showed (a bolt that flies, the hero's fall, shown names, why ice read green) | `docs/tech-notes.md`, "The six faults: P3.0 as built and played" |
| What the game showed of P3.1 on Dec 4, a bolt's way round units, the centred overview and the room for a fall | `docs/tech-notes.md`, "P3.1 seen in the game", "A bolt's way", "The overview centred" |
| Particles of our own: the game's particle art and its flipbooks, why ice read green layer by layer, our systems, the trial flipbooks, what is not known yet; pixelfx and the other tools Angel pointed at | `docs/tech-notes.md`, "Our own particles", "The tools Angel pointed at"; `tools/fx_rpg.py` |
| Props: a model of ours with one clip (the ice spikes in blocks): what the game showed of models, clips, shading, a model's own light and bloom; how one is built, stood and dressed; check 16 | `docs/tech-notes.md`, "Props: a model of ours with one clip"; `design/render/prop3.py`; `world/Prop.java`; `src/main/resources/rpg/props.json` |
| Hits as props in the fight (0.1.17): what lands as what (`look.json` `lands`), whose blow a hit is (`Beat.move`), the fit to a unit (`Stage.hit`, its table), what a stopped fight takes away, how to switch back for a session, what only the game can show | `docs/tech-notes.md`, "Hits as props in the fight"; `world/EffectCue.java` (`stand`); `LandingTest`; `python3 prop3.py fit` |
| What the game showed of those hits on Dec 5 (a scaled clip, the hit drawn beside a far unit, the lamp and the calm version by night), how 0.1.18 places a hit for the eye (`Stage.hit` with an eye, `reach`, `lean`), and what is seen and not mended (a miss on an enemy, the tint, the waist, the bolt, the sound) | `docs/tech-notes.md`, "Hits as props, seen in the game; a hit faces the eye"; `StageTest`; `world/Prop.java` (`place`, `yaw`) |
| 0.1.19, Angel's four calls of Dec 5: one size and who is special, the copies by height (`_Mid`, `_High`) and which unit takes which, no lamp, a word over an enemy (the nameplate), the bite as a trial and how it is drawn, a seed that replays a fight, what the game showed | `docs/tech-notes.md`, "One size, a copy by height, no lamp, a word over an enemy, and a bite as a trial"; `Stage.scale`, `Stage.level`; `world/Prop.java` (`level`, `copies`); `world/NumberCue.java` (`over`); `tools/fx_rpg.py` (`bite_frames`) |
| How a hit feels (0.1.20 to 0.1.23): the bite taken; what a ModelVFX is and which ways of a flash the game showed; the game's camera shakes under a server camera; the client's glide law and a shake that rides it; the four weights, their cues and their measured sizes; the sound layers and how they were chosen; the bolt's lead; check 18; how to measure a fight's camera | `docs/tech-notes.md`, "How a hit feels: the flash, four weights, a shake that rides a glide"; `world/BattleCamera.java`, `world/TintCue.java`; `stage/Actions.java` (`Weight`); `BarTest`; `tools/study/camera_motion.py` |
| A hit's stop and the hero's shove (0.1.24, 0.1.25): how the server stops one player's time and what that holds still (clips, a prop, the camera's glide) and what it does not (what the server times, sound); how a player's own character is moved (a Teleport a tick) and why the game's shove is not used; the stop's ladder, its cue and its runner, the camera's own clock; `/rpg stop hit`; check 18 `stop` and `hero`; how a stop is measured in a recording | `docs/tech-notes.md`, "A hit's stop, the hero's shove, and a fight stopped on a hit"; `world/Tempo.java`, `world/HoldCue.java`, `world/BattleCamera.java` (`pause`, `clock`), `Battle.place`; `stage/Actions.java` (`stop`); `BarTest`; `tools/study/still_frames.py`, `frame_strip.py` |
| The four trial hits (0.1.26): what still lands as the game's systems, by system and move; how the fire burst, the arrow's hit and the arcane hit are drawn (`Levels`), the slash's two builds and the `clip` key; a strip's and a quad's limits; the checks' words; what the game showed by day, by night and on tall creatures; grabbing one frame at a true time | `docs/tech-notes.md`, "Four hits with no drawing yet, as trials"; `tools/fx_rpg.py` (`fire_frames`, `arrow_frames`, `arcane_frames`, `FLIPBOOKS` `Trial_Slash`); `design/render/prop3.py` (`FLATS`, `PAINTS`); `world/Checks.java` (`DRAWN`, `TRIALS` until 0.1.27); `PropAssetsTest`; `tools/study/hit_times.py` |
| The four hits in the fight (0.1.27): what lands as what and why (who holds a blade, read in the game's roles), their two sounds, the rename byte for byte, the count of hits by landing; a hit over the middle of a unit's box (the table of middles, `Stage.middle`, `reachFromMiddle`, no eye); what three fights showed; what was found for P3.4 (the camera late on a bolt's target, the lime orb, white on white); a full boot failing on the game's own file; finding a fight's hits in a recording | `docs/tech-notes.md`, "The four hits in the fight, and a hit over the middle of the body"; `look.json` (`effects.land`, `lands`, `sounds.lands`); `stage/Stage.java` (`hit`, `middle`); `StageTest`, `LandingTest`, `PropAssetsTest`; `tools/study/fight_flashes.py`, `frame_whites.py`, `sound_event.py` |
| The arcane hit drawn again (0.1.28): why the first drawing read for "3/4 frames" (ink by drawing, the white star, the pop that jumped), the new drawing part by part, the prop's `stretch`, what the game showed, and what a drawn hit is held to | `docs/tech-notes.md`, "The arcane hit, drawn again as one motion"; `tools/fx_rpg.py` (`arcane_frames`, `ink`); `design/render/prop3.py` (`FLATS` `Rpg_Prop_Arcane_Hit`) |
| The arcane bolt (0.1.29, 0.1.30): what Angel had meant on Dec 9 (the flying part), each bolt's travel and how long the server flies it, the game's void projectile as the stand-in and what a flown model carries of its asset, a caster's Strike at 0.36 s in flight (`flight` in a template), how to try another model or length | `docs/tech-notes.md`, "The arcane bolt: a flight that is seen"; `look.json` (`flight`); `actions.json` (`templates.strike.flight`); `stage/Actions.java` (`plan`); `world/EffectCue.java` (`fly`, `flightMs`, `carrier`); `BarTest`, `StagePlayerTest`; `/rpg check 9 <model> [ms]`, `/rpg look flight.arcane <name>` |
| Flats as props (the ice impact and the claw swipe as models): strips of drawings on quads, the flash behind, the lamp in steps (a DynamicLight), why an animation needs `BlendingDuration` 0, what a light's colour does on a lawn; check 17 and its lamp word | `docs/tech-notes.md`, "Flats as props"; `prop3.py` (`FLATS`); `world/Prop.java` (`Lamp`) |
| What Grimwilds does (played Dec 13) and what to take for ours; four names we share with it | `docs/design/grimwilds-study.md` (the doc's tab "Grimwilds study"); the build log, Dec 13 evening, for driving Roblox on his PC |
| Tools and research (Dec 16): 15 skills and repositories checked at the source, what was left out, our own setup against Anthropic's docs (the ten project skills proposed), research on subclasses and upgrades, exact dice odds, interfaces and hit feel, Hytale's own docs, Update 9 and art rules, the next steps that wait on Angel | `docs/design/tools-and-research.md` (the doc's tab "Tools and research"); `docs/tech-notes.md`, "Hytale's own sources and docs" |
| The next code steps | `docs/prompts.md` |
| Engine facts read from the game's files or the server jar | `docs/tech-notes.md` |

`docs/design/*.md` are copies of the claude.ai doc, taken on the date the build log gives. The doc is the original:
when it changes, copy it again (`docs/tools/xml2md.py` turns a saved read of a tab into Markdown).

## Rules
- The rules live in plain classes with no Hytale in them: nothing under `dev.fragment.rpg.rules` imports
  `com.hypixel` or leans on another package of the plugin (`DataTest` holds that). Since 0.1.34 that package is the
  d20 rules (until then `dev.fragment.rpg.d20`, beside rules v0.3's `dev.fragment.rpg.rules`, which went). World classes only play out what the rules decided, so a new skill cannot break the
  camera. The same holds for `dev.fragment.rpg.stage`. Classes that touch Hytale go under `dev.fragment.rpg.world`.
- A timing changes in the Motion tab first, then in `actions.json`. `BarTest` is the tab's bar for a skill: a skill
  whose cue list fails it is not built, however it looks.
- `rules/rules_d20.py` is the reference model of the game's rules since Dec 11 (it is built on `rules_v0.py`, which
  stays in the repository for that; v0.3's Java package, its tests and its fixtures went in 0.1.34). If a port and the model
  disagree, the model is right until the design doc says otherwise. A mock or a doc that names a number takes it
  from the model, never from memory.
- A fight's seats, its shot and an attacker's stance are worked out in `dev.fragment.rpg.stage.Stage`, which has no
  Hytale in it, and `Lineup` lays them in the world for a fight and for `/rpg stage` alike. Nothing in the world side
  places a unit by a number of its own.
- A rule or a number changes in this order: the design doc (the d20 tab), `rules_d20.py`, `python3
  tools/check_d20.py` and the tables (`tools/tables_d20.py`), `python3 rules/tools/export_d20.py` (it writes
  `src/main/resources/rpg/{rules,skills,classes,creatures}.json`), the Java rules if the change is more than a
  number, then the fixtures made again (`rules/results/d20/README.md` has each command: the tables, 50 fight logs,
  the run lines, the run log) and `mvn -q test`. The Java data files are never edited by hand. `rules_v0.py` is not
  changed any more.
- The simulated player (`src/test/.../rules/sim/SimPlayer.java`) is a test helper. Game code never calls it.
- A rule test worked by hand asks `Dice.damage` for what a blow does (a hero's traits are in it) and takes a
  creature's affix off before it sets its health to 0 to win a stage (a splitting elite leaves two).
- Never guess a Hytale API name. Check it with `javap` on the server jar and note it in `docs/tech-notes.md` with the
  version it was read from.
- Never commit Hytale's own files (anything out of Assets.zip, the server jar), downloaded reference pictures, jars or
  generated output. Clip and file names read from the game are facts and may be written down.
- Drawings and mocks use original stand-in creatures, never Hytale's own art.
- The game comes first and its art after (Angel, Dec 12; main tab, "Art after the game"). Anything new (a move, a
  creature, an effect, a screen) gets a basic model or drawing in one quick pass, and it must still read in the
  game: who acted, the die, hit or miss. What is built stays. The layout and the controls are not art and are done
  properly. The Motion tab's bar (wind-up, hit, something left behind, length, nothing covering it, a calm version)
  is the art pass's bar, held when that pass comes; `BarTest` still holds a skill's timings.
- A build is installed into his game without asking, with his world closed (Angel, Dec 12, 20:00: "skip asking me
  asking for perms to install a build"); say in the chat what went in. Every staged build gets a new file name.
- Log every session in `docs/build-log.md`: what changed, the numbers, what is open.
- Angel's calls are the "Decisions so far" table in `docs/design/main.md`. A row marked Proposed is not decided.

## Build and check
- JDK 25 and Maven. In the cloud workspace: `export JAVA_HOME=/opt/jdk25dl/jdk-25.0.5+8 PATH=$JAVA_HOME/bin:/opt/maven/bin:$PATH`
  (if the JDK is gone, Temurin 25 unpacks there; the system Java is 21 and cannot build this).
- `mvn -q test`: 215 tests in about a minute. They hold the Java rules to the model (115 tests, `src/test/.../rules`):
  50 fight logs line for line (`rules/traces/d20`), six tables character for character (`rules/results/d20`), 1,200
  runs one by one, one whole run of each party roll by roll (`run_log.txt`), and 51 rules worked by hand on loaded
  dice (`RulesTest`, `RunTest`, `StylesTest`: `Loaded` makes the next d20s and d4s show named faces). A failure there means the
  port and the model disagree; do not "fix" the fixture. (The fixtures keep their folders' old name, `d20`.) They also
  hold every action's cue list to the Motion tab (`StagePlayerTest`, `BarTest`), the scheduler (`CueScheduleTest`) and
  the interface to the client's rules (`UiMarkupTest`: it runs the interface's own code against the game's real
  `UICommandBuilder`, some 30,000 commands, and looks up every element id in the markup and every texture in
  `kit.json` and on disk; the pom's surefire `argLine` sets the game's log manager, without which those classes will
  not load).
- The simulator has the model's commands and prints the model's output (`rules/sim/Sim`, test side): `mvn -q test-compile exec:java -Dexec.args="runs 1000"` (also `met`, `fights`, `tiers`, `tune`,
  `trace N`; party names and `KEY=value` or `BOSS.dmg=2.5` as in the model; a key the Java rules do not have is
  refused). 6,000 runs take about 8 s; the model needs over 3 minutes. Two more: `lines n` (one line a run) and
  `runlog n` (whole runs fight by fight; `python3 rules/tools/run_log_d20.py n` prints the same from the model, so
  `diff` shows the first line where the two part ways). `cues N` prints a fight as the stage will play it, cue by
  cue, and `pace n` adds up how long whole runs take to play.
- The d20 model: `rules/rules_d20.py` (from `rules/`: `python3 rules_d20.py fights |
  runs | met | tiers | tune | trace`, party names and `KEY=value` as in v0.3's model; a key is one of its own `D` or of
  `rules_v0`'s `K`; `SET=core` is step 2's model, `SET=slice1` the first slice's, `SET=slice2` the rules as taken on
  Dec 11, before his ladder and the Onrush declared first, `SET=slice3` Dec 12's before the bar's four skills, and
  `SET=slice4` Dec 13's before styles). Its Java twin is
  `dev.fragment.rpg.rules`, which plays its default path only: a switch for a draft that was left out works in the
  model alone, and `export_d20.py` fails if one changes its value (port the rule first). A number of it changes in the draft tab first, then in `D`; `python3 tools/check_d20.py` must pass
  (3,716 checks, five of them that `SET=core`, `SET=slice1`, `SET=slice2`, `SET=slice3` and `SET=slice4` still play their traces: a new rule draws nothing
  and changes no choice while its key is off; before a slice's tables move to their own folder, `runs 60` and
  `fights 200` under the new set are compared with the committed model's), and
  `python3 tools/tables_d20.py` makes the tables in `rules/results/d20/` again (about 14 minutes, in the
  background; that folder's README has each command). `tools/grid_d20.py <n> <parties> name:KEY=value,...` plays
  named changes side by side on both cores (500 runs of two parties: about 40 s a row). `tune_d20.py` finds the
  neighbourhood of the base damage and the step for more heroes by bisection, and its last digits are noise: the
  last step is by hand, a few values on 1,000 runs each with `grid_d20.py`. 1,000 runs of one party take about
  40 s; 500 runs carry about 2 points of noise, so a difference between two rows under 4 says little, and a
  number is called on 1,000. A new part of the model gets a key that turns it off, a row in `tables_d20.py`
  `PARTS`, and a check; a trick that is the enemies' gain of a later act stays off until the heroes' tools of
  that act are in (the witch's chant, `AURA`). A check that leans on how hard a blow lands builds its own blow:
  two failed when the damage was retuned. A slice is sized before it is tuned: if its first drafts take a party
  past 90% at the old numbers, the drafts are too strong, and a tool that must be cut is cut in the tab too.
- The model's fixtures need Python 3.12 or later: its `sum()` carries the rounding error along, and the Java rules add
  up the same way (`Stats.sum`). With a plain sum a choice between two options equal to the last digit can go the
  other way: rare (one cell of the tier table changes), but every run after it in that stream then differs.
- `mvn -q -DskipTests package` builds the plugin, `target/FragmentRPG-<version>.jar`, against the server artifact from
  maven.hytale.com (0.8.1 since Dec 12, the same bytes as the installed `HytaleServer.jar`; after a Hytale update,
  `tools/game_names.py` in the VM checks every name of the game's we use). Bump the version in `pom.xml`,
  `src/main/resources/manifest.json` and `RpgPlugin.VERSION` together.
- The HUD markup is generated: edit `tools/hud_ui.py`, run it, and let `UiMarkupTest` check it. A .ui file the client
  cannot parse can refuse a join, and the server never reads them. The code sets seven properties and no others
  (`Anchor`, `Visible`, `Text`, `Background`, `Style.TextColor`, `AssetPath`, `MaskTexturePath`): each was seen to
  work in the game.
- The stage's maths is held the same way (`StageTest`: cover against cases worked by hand, 240 formations in which
  nobody stands in or covers anybody, 2,280 stances; `StageDataTest`: `stage.json` ships the numbers those tests
  hold, every unit of the rules has a box, the fights the rules can make stand clear). A number of the stage changes
  in `stage.json` and in those two tests' constants together. `StageTable` (a test-side main: `java -cp
  target/classes:target/test-classes:<gson jar> dev.fragment.rpg.world.StageTable [camera.fov=50 ...]`) prints how
  the named fights stand, away from the game; `/rpg stage` prints the same in it.
- The pack's particle assets are generated: `python3 tools/fx_rpg.py` writes `assets/Server/Particles/FragmentRPG`
  (systems, flipbook spawners) and, with `--pixelfx <checkout outside the repo>`, the trial textures in
  `assets/Common/Particles/FragmentRPG`; `FxAssetsTest` checks them; neither is edited by hand. A name of the game's
  spawner goes into a system only after it was read in Assets.zip, and onto `FxAssetsTest`'s list. An effect of our
  own is looked at with `/rpg check 9 <name> [feet]` before `look.json` or a move names it; a trial (`Rpg_Trial_`)
  is in no fight. A pixelfx flipbook's `clip` keeps only a part of pixelfx's own frame (the slash: its sparks fly
  far, and a frame too tall makes a prop that dips under the floor). A sheet holds exactly the frames its spawner
  plays. A flipbook drawn here (`OWN`) is drawn with `Levels` (ramp levels; `put`, `disc`, `ring`, `ray`), one ramp
  of seven colours or two, and a shape that changes every frame; running the script with no checkout writes those
  again and leaves pixelfx's as they are. A hit that is to be followed is one motion (Angel, Dec 9, of the first
  arcane hit: "only seen for like 3/4 frames ... teleports through its animation"): each drawing is the last one a
  little further on and nothing appears at a new place; it inks a tenth of its frame or more through half its
  drawings; its first two drawings read on a white creature (the flash) and its last ones stay in colours that
  show on a lawn. `python3 tools/fx_rpg.py ink <name> [out.png]` prints the ink by drawing and lays the drawings
  on a lawn, on white and on a night ground: look at that before the game.
- A prop (a model of ours that stands on the ground, with one clip) is generated too: `python3 design/render/prop3.py
  export` (run from `design/render`) writes its models, texture and clip under
  `assets/Common/Items/FragmentRPG/Props`, its model assets in `assets/Server/Models` and
  `src/main/resources/rpg/props.json`; `PropAssetsTest` holds them (every file there, the numbers the clip's, at rest
  nothing above the ground, the clip's end hides every shape, 255 nodes and 512 px at most, no fight's data names a
  trial); none is edited by hand. A sound a prop's beat names is read in Assets.zip first and goes onto that test's
  list. Its rest pose is under the ground and its last key hides everything: that is what keeps a prop from showing
  before and after its clip. A part that must show by night is fullbright (a model takes the world's light, not its
  own lamp's) and painted no lighter than it should glow (near-white blooms to white). A prop is looked at with
  `/rpg check 16 [glow] [full] [packet]` before a move stands one.
  A flat prop (drawings on quads, hung at a chest's height: `FLATS`) has `"BlendingDuration": 0` on its animation (the
  default blends it in from under the floor over 0.2 s), no `Light` in its model asset, and **no lamp** if it is a
  prop of a fight (Angel, Dec 5; `PropAssetsTest`). A trial may carry one in `props.json`, set by the server in steps
  and put out before the drawing ends: little green in it (a lawn gives green back), a radius of 3 or less, only
  dying down. The flash behind it is a little larger than the target, no more. It has two higher copies, written
  by `with_levels` (`_Mid`, `_High`: the same prop hung higher, lifted after it is painted so that it shows its
  prop's texture; `props.json` `chest` and `of`): a hit is one size, and a taller unit takes a copy. It is
  looked at with `/rpg check 17 [slash | bite | fire | blade | arrow | arcane] [a creature: bear, archer, warrior
  ...] [special] [dark | a lamp as one word: 0.39f.3_83.28c.3_417.off]` by day and by night (the last four words are
  the hits of Dec 6, `Checks.DRAWN`: each beside what a fight played for that hit until 0.1.26; a check will not
  start while another runs, so wait its 31 s out). A model's texture is 512 px at the most and a strip is one quad with
  its frames stacked: a 64 px drawing goes eight to a strip. A quad is as tall as its frame times its `stretch` over
  64 blocks and must stay under twice its `chest`, or the prop dips under the floor (`PropAssetsTest`). Its flash
  and its flying blocks take a ramp by name (`PAINTS`: hot, steel, bone, arc; ice is its own). It says what it is fitted by (`fits`: the wolf's height, read
  from `clips.json`; `front`: where its drawings hang), and its blocks' random numbers are seeds in `FLATS`, not
  drawn from its name: renaming one must leave its files the same bytes. A prop enters a fight by being named in
  `look.json` (`effects.land.<element>`, or `lands` for a unit's move); `LandingTest` and `LookTest` hold that
  every name there is a prop that is fitted and no trial. A new hit is a trial first (`Rpg_Trial_`, check 17,
  Angel's eyes), then renamed.
  A hit prop is placed for an eye, never for the lane: `Prop.place` asks `Stage.hit` with the eye of the shot in
  use, and a check passes its own camera's (no eye is Stage's own rule: square on to the unit). It stands over the
  middle of the unit's box, not over its feet (0.1.27: a Trork's body is a third of a block ahead of its feet), so
  a creature's box in `clips.json` must be true ahead of and behind its feet. Its size and its copy are Stage's too (`Stage.scale`, `Stage.level`,
  `stage.json` "hit"): the world passes the unit's box and whether the rules call it special, and no number of its
  own. A flipbook pixelfx does not have is drawn in `tools/fx_rpg.py` (`OWN`: the bite, the fire burst, the arrow's hit, the arcane hit), never by hand in a file. A new flat prop gets its `lean` from `prop3.py` (the ink's middle over
  the clip); `PropAssetsTest` holds it. Look at a new hit at both ends of the line in a real fight, not only in
  check 17, whose camera looks square at its target.
- A hit's feel is data and two rules. The timings and the weights are the stage's (`actions.json` `flash`,
  `weights`; the Motion tab first), what plays them the world's (`look.json` `flash`, `sounds.lands`, `hit-heavy`,
  `hit-crit`, `hit-kill`, `sounds.volume`, `flight.lead`; a sound's name is read in Assets.zip first and goes onto
  `LookTest.HIT_SOUNDS`). Rule one: a camera move during a fight goes through `BattleCamera` (`shot`, `shake`),
  which keeps where the client's picture is; a camera update sent past it at another speed snaps whatever glide is
  on its way. Rule two: a ModelVFX that should be there at once has `AnimationRange` 1 to 1; one that comes in
  through noise shows a frame of speckles. `/rpg check 18 [flash | weights | glide] [slash | bite | ice | fire |
  blade | arrow | arcane]` shows each (with a trial's word, the whole hit has that trial as its picture), and
  `tools/study/camera_motion.py` (run in the VM on a Game Bar clip) prints how the picture moved.
- A bolt is seen only if something flies and flies long enough. What flies is the world's (`look.json` `flight`:
  a model asset by element, the game's or ours; an element with none gets puffs of `effects.travel` along the
  way), how long is the stage's (a template's `travel`, or its `flight` when the move reaches its target as a
  shot: the Motion tab first, `BarTest`). The server flies a model in its travel less `flight.lead` (80 ms) and
  never under half of it, so a short travel leaves little to see: a caster's Strike had 120 ms, flown in 60,
  until 0.1.30. `cues N` prints every move's beats; read it before judging how a move shows.
- A hit's stop is the stage's number and one lever. The lengths are `actions.json` `weights.<weight>.stop` and
  `stopAfter` (the Motion tab first); `BarTest` holds that a stop never reaches the next hit of its move and that
  the flash lasts as much longer. Whatever stops the player's time goes through `world/Tempo.java` and gives it
  back on every way out (a fight's end, a player's leaving, a check's clear): a client left slow stays slow.
  Whatever is in step with the player's machine waits a stop out: the camera by its own clock
  (`BattleCamera.pause`), a prop's clip by `Runner.held`. What the server times (an entity effect's length) is not
  stopped, so the stage adds the stop to it. `/rpg check 18 stop [world] [still]` shows seven stops on one hit, and
  `tools/study/still_frames.py` reads a recording for the frames that stand still. The player's own character is
  moved only by `Battle.place` (a Teleport a tick), never by a velocity: `/rpg check 18 hero` shows why.
- Look before the game is opened: `src/test/.../world/HudScenes.java` writes moments of the fight as the commands a
  client would be sent (the class's comment has the `java` line), and `python3 tools/hud_proof.py <scene.json>
  <out.png> [backdrop] [--pics <folder outside the repo>]` lays them out from the markup and paints them. It proves our
  arithmetic, never the client.
- When a resource is deleted, move `target/classes` aside before `mvn package`: Maven keeps what was there (the first
  0.1.3 jar carried three deleted `.ui` files).
- Before staging a build: a validation boot and a full boot on a copy of a world in the PC's VM
  (`docs/tech-notes.md` has both). Stage under a new name each time in `UserData/FragmentDev/`; install (into
  `UserData/Mods/`, with the world closed; no question since Dec 12). A world the game opens loads only the mods ticked in its mod list
  (its `config.json` `Mods`); the boot from the server jar turns every mod on, so it cannot catch a world that skips
  the mod (`docs/tech-notes.md`). A boot that ends with exit 6 on FAIL lines that name only the game's own assets
  under a `ZipException` is a bad read through the mount (Dec 6): read the entry it names with `zipfile`, boot again.

## Angel's PC, when it is linked
- Hytale is at `C:\Users\angel\AppData\Roaming\Hytale`, which `device_bash` sees as `~/mnt/Hytale`.
  The game's files: `install/release/package/game/latest/` (`Assets.zip`, `Server`, `Client`). Mods, saves and logs:
  `UserData`.
- Read vanilla assets in place with Python's `zipfile`. Never copy them into this repository.
- A new creature needs its box in `clips.json` (`~/bounds.py` in the VM reads a `.blockymodel`'s rest pose) and, for
  its head in the turn order, its square in `look.json` `kit.heads`.
- The VM boots the server on its own Temurin 25 (`~/jdk/jdk-25.0.5.1+2`); the game itself runs on the launcher's
  runtime, 27.0.1.1 since Dec 4. Fetching anything into the VM needs Angel's word first.
- Computer use: a grant is dropped after two hours without computer use on the PC (Dec 6; not after a day), and a
  new one waits for Angel (14 and 22 minutes on Dec 6); his Esc stops it and drops every grant. The
  game resolves as `hytaleclient.exe` (by its full path if the name is refused). A Game Bar widget in front refuses
  every click until it is granted too (tech notes, "The game's update of 2026-12-04"): ask for
  `Microsoft.Edge.GameAssist_8wekyb3d8bbwe!App` with the game and the Game Bar whenever its window exists (it
  resolves as "not installed" while it does not), since nothing else gets past it once it holds the foreground. It
  comes forward again after a recording is stopped and the screen given back: record everything a session needs
  before releasing the lock. A batch whose waits add up to more than 50 s is refused whole. **Never open the game with
  `computer_open_application`**: it starts a second copy of the client, which stops at an authentication error
  (Dec 4). In a fight a number key only counts when it changes the slot in hand:
  look at which cell is raised before a click, and send the key with `hold_key` for 0.15 s (a plain key press is
  often lost by the game; Dec 5). Win+Alt+R records with the Game Bar (clips: `~/mnt/Captures` in the VM); the tech
  notes' "Driving a fight" has the rest.
  Staging a file under a name already used once sends the old bytes again: a new name every time, and check the hash.
  The Claude app's own window can lie over the game and take clicks while computer use's screenshots leave it out
  (Dec 12: clicks on the right of the picture reached nothing until he minimized it; I blamed the game first and was
  wrong). Ask him to minimize it before driving a fight, and read a click that did nothing in the server log (check
  15 logs every click it is sent) before blaming the game.
  Opening and leaving his worlds needs no question (Dec 12, 19:35: "you can open exit the game aswell, no need to ask
  me everytime"): RPGTEST opens by a double click on its tile in Worlds, and Escape, then Quit to main menu (the
  pointer moved onto it first) leaves it. Installing a build needs no question either (Dec 12, 20:00). The Game Bar's
  key (Win+Alt+R) needs the system-keys grant, which can drop on its own: ask for it again with the game's entry.

## The other repositories
`FragmentHytaleModding` (the lane engine and the forge) and `fragment-fishing` hold the code this plugin starts from
(the reuse map in `docs/design/main.md`). Copy classes from them. Never edit them from here.

## The mockup tools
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

## The working split so far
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
