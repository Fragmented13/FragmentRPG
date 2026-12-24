# Motion, VFX and GUI

2026-11-29 · @Fragment

How a turn looks and moves, and how each piece is built in Hytale. The board [Battle in motion](https://claude.ai/artifact/LTePTHeQssoDujg7nDznRP#artboard-BattleMotion) on the mockups canvas plays the timings below. None of it is in the game yet. Where a row says Proven, your forge, lane engine or fishing plugin already does it in the real game.

## Where it stands

The interface is the furthest along. Animation and effects were the thinnest part of the design until this tab, and they are still only on paper.

| Part | In place | Missing |
| --- | --- | --- |
| Interface | Six boards on the canvas: five stills and one turn in motion. Rules for panels, for colour and for what may cover what | Camp, level-up and events in motion. Unit plates tried in the game |
| Animation | One turn timed beat by beat, with the camera's moves and a formation that keeps the lanes clear. The timings are a data file now, and tests hold every action to the bar | The clip list checked against each creature's own clips. Hero clips |
| Effects | The recipe, the building blocks your plugins already use, the four keywords and the mage's kit on paper | Every effect as a built asset. The other classes |
| Sound | Named beat by beat in the tables below | The sounds themselves |

The first thing to build is one fight finished to the bar below. The last section changes the build order to say so.

## The bar

A strike, a skill or an enemy move counts as built when it has all six.

1. A wind-up you can read. For at least 0.3 s the unit and its effect show what is coming.
2. A hit that lands in one instant: the hold, the tint, the knock-back, the number, the sound and the camera's jolt together.
3. Something left behind. The keyword shows on the unit and on the ground, not only on a plate.
4. A length inside its budget.
5. Nothing over the unit acting or its targets while it plays.
6. A calm version. With motion reduced the jolt and the tint go, and the holds stay.

| Action | Length | Note |
| --- | --- | --- |
| Strike | 1.64 s as a caster's bolt; 1.78 s when the striker runs in | A caster's bolt flies for 0.36 s, which makes its Strike 1.64 s: proposed and built Dec 9 (0.1.30). Until then it flew for 0.12 s and its Strike lasted 1.40 s. Angel, after a fight on it the same evening: "100x better". A fighter runs in at the dash of One turn, timed (0.50 s, Angel's pick), which makes its Strike 1.78 s: proposed, Nov 29 |
| Skill on one target | 2.0 to 2.4 s |  |
| Skill on every enemy | 2.7 s | The board's Lava Wave |
| Enemy move | 2.5 s | The board's Charge. The rules test assumed 3.5 s. At 2.5 s a run is about 5 minutes shorter, as the main tab's pace table says |
| Signature | Up to 5.5 s the first time in a fight, 3 s after | Hold the left mouse button to cut it short |

Fast mode halves the wind-up and the settle. It never shortens the hit.

**The bar is a test now.** The stage player (under Build order) writes each action's list of timed cues, and 168 simulated fights check every list against the six points: a wind-up of at least 0.3 s with its effect; each hit with its tint, jolt, sound, effect and bar drop in the same instant, then a knock-back or a fall; a keyword on the unit and on the ground; a length inside the table above; the plates of the uninvolved hidden and returned; and with motion reduced no jolt and no tint, with the same holds. A skill whose timings break the bar fails before anyone has to look at it.

Two readings I made where this section says two things. Fast mode halves a wind-up, but never under 0.3 s. The hold goes to the first and the last hit that land, and it ends before the next hit.

### A hit by weight

**Proposed**** and built, Dec 5 (P3.3): in Angel's game since 0.1.23, played and measured there. It waits on his eyes and ears****.** Until now every hit that was not a critical felt the same. A hit now has one of four weights, and the weight sets how large its answers are. The hit's picture stays one size (Angel, Dec 5).

- **Light or heavy** is the move's. A move whose multiplier in the rules is 1.3 or more lands heavy: Fireball, Frost Bolt, Maul, Rend, Heavy Swing, Crush, Execute. Any other lands light: a Strike, a Bite, a Shot, and each hit of a skill that strikes everyone.
- **A critical** is the roll's and **a kill** is the outcome's. Each takes the place of the move's weight, a kill first.

| Answer | Light | Heavy | Critical | Kill |
| --- | --- | --- | --- | --- |
| Flash | The whole creature white for 0.10 s, then the element's colour until 0.27 s. A plain blow has the flash alone | The same | The same | The same |
| The camera's throw (1.0 was every hit until now). Measured in the game on a 1440 px tall picture: 10, 20, 30 and 42 px | 0.6 | 1.2 | 1.8 | 2.4 |
| How long it swings | 0.07 s: one throw | 0.13 s: a throw and one back | 0.20 s: three beats | 0.27 s: four beats |
| Sound under the hit's own | None | A low thud | The thud and a sharp crack | The thud and a deep boom |
| Shove, as a share of the full 0.55 block | 0.6 | 1.0 | 1.3 | None: it falls |
| The unit answers (its hurt clip and shove, or its fall) | As the hold ends | As the hold ends | 0.04 s later | 0.08 s later |

The answer never comes later than 0.2 s after the hit, nor after the next hit has landed. With motion reduced the flash, the colour and the camera's throw go; the sounds, the shove and the wait stay, as the holds do.

**The hold is a real stop (proposed and built, Dec 5 late, 0.1.25; it waits on Angel's eyes).** Until now the hold was only a wait, because this tab said a mod cannot slow the player's game. It can. The server can send one player the packet the game's own time command sends a whole world, and that player's picture stops while the server and everyone else run on. Check 18 stop showed it in Angel's game with 0.1.24, measured frame by frame: both creatures and the hit's picture stood still for the 66, 133 and 200 ms asked for, and the struck one answered when time ran again. So a hit with weight now stops time for the player, one tick (0.03 s) after it lands, when its picture, its flash and the camera's throw have begun:

|  | Light | Heavy | Critical | Kill |
| --- | --- | --- | --- | --- |
| Time stops for | Not at all | 0.07 s | 0.10 s | 0.13 s |

- The stop sits inside the wait the fight already had, so no action gets longer. The unit's answer is sent when it always was, and shows as time runs again.
- It never runs into the next hit of the same move: it is cut to whole ticks that end a tick before that hit, and under two ticks it is dropped. When several hits land in one instant, the heaviest sets it.
- The flash and the colour last as much longer as the stop, so the creature is white through it.
- The camera's glide stops with time on the player's machine (measured: a camera thrown a tick before a stop stayed thrown until time ran again). So the camera's own clock waits the stop out, and a shake's swings come after it.
- A hit's sound is not stopped.
- With motion reduced the stop stays, as the holds did.

Also tried and not built: time at a quarter speed for 0.4 s, and a kill that stops and then runs slow. Both work. A slow fall on the blow that wins a fight is a use for them (not proposed yet).

**The hero is shoved too (built, 0.1.25).** A hit shoved every unit but the hero, because the server does not move a player's own character as it moves a creature. Check 18 hero tried two ways in the game. Moving it a small step every tick, each step a teleport, reads as a shove: out and back in 0.3 s, exact, with the hurt clip playing through. The game's own shove, a velocity, threw the hero about six blocks where a third of one was meant. So the hero's knock-back and its sidestep on a miss are steps a tick, by the same numbers as every unit's. A hero that runs to its target is P3.4's question.

A hit that lands as a picture of our own sounds as that picture: claws slash and a bite snaps, where every plain blow was a mace's thud. A bolt that is a flying model leaves early enough to be seen arriving as its hit lands (the client shows a moving model about 0.08 s late).

What the game showed (check 18 and two fights, 0.1.21 to 0.1.23, Dec 5, recorded and measured frame by frame):

- **The flash.** The game's own model effects were tried as the flash. White that comes in through noise breaks up in speckles on its way, and a band from the middle or from the feet reads as lightning. The whole creature white from its first frame is clean and is the flash: two to three frames, by day and by night. White laid over the creature at seven tenths lets its coat show through and is softer; it is kept as a trial beside it. The flat tint alone painted the creature one pale colour for the whole 0.27 s.
- **The colour** is added in the same instant as the flash, which lies over it while it lasts, so no frame between the two shows the creature as it was. By night the colour is nearly lost, as it always was; the flash still shows.
- **The shake.** The game's own camera shakes, sent to the player at strength 1 and 4, and one of our own sent the same way, did not move the picture at all under the battle camera. So a shake stays a camera move. The jolt every hit had moved the picture 16 px for a tenth of a second (33 px on a kill): there, and small. A throw that lasts one tick is cancelled by the next, so a swing's beats are two ticks each.
- **A shake on a glide.** A bolt's hit lands while the camera is still gliding to its target. The shake used to be thrown from the glide's end, which snapped the rest of the glide in one frame (65 px sideways at a Frost Bolt) and lost most of its dip. Now it rides on the glide: the camera keeps where the client's picture is (the client covers a share of what is left every sixtieth of a second: at the glide's 0.12, 0.77 of it is left after a thirtieth), throws the view from there every tick, and lets the glide go on when the shake is over. Seen in the fight: the glide runs smoothly through the hit and the picture only dips.
- **A bolt and its hit.** A Frost Bolt now reaches the wolf one frame before the flash; it used to show two frames after the hit.
- **The four weights** are told apart in the picture's motion (10, 20, 30 and 42 px, with one to four swings) and in the sound (a kill carries the most under 200 Hz, a critical the most between 2 and 8 kHz). Whether they feel right is Angel's to say: `/rpg check 18 weights` plays the four on one wolf.

## One turn, timed

The board plays this on a loop. Times are seconds from the start of each action.

**Enemy move: the boar's Charge on Kira, 2.5 s**

| Beat | From | Lasts | On screen | Sound | Built with |
| --- | --- | --- | --- | --- | --- |
| The shown move fires | 0.00 | 0.30 | The move shown a turn ago lights up, the target is marked on the ground, the camera glides to both | A low horn | Ground mark, camera glide |
| Wind-up | 0.30 | 0.50 | The boar draws back and paws the ground | Snort, hooves scraping | The first half of its attack clip, dust particles |
| Dash | 0.80 | 0.50 | It crosses the gap along its lane | Hoofbeats rising | The plugin moves it a tick at a time while it runs. 0.50 s is Angel's pick in check 3 (Nov 29): 15 ticks over 4 blocks read best, then 10; 0.16 s read as a jump |
| Hold on the hit | 1.30 | 0.10 | Both freeze. Kira is tinted, sparks start, the camera jolts, the number appears | One heavy thud on metal | A hold in both clips, a tint of 0.27 s (8 ticks, Angel's pick in check 5), one camera jump and back |
| Recoil | 1.40 | 0.44 | Kira is knocked back and returns. Her bar drops and its white part drains. The boar hops home | Armour rattle | Hurt clip, the bar in five steps |
| Hand-off | 1.84 | 0.66 | Camera back, the boar's next move slides in, the turn strip moves one place, your ring appears | A soft chime for your turn | Panels moved in steps. Proposed: 0.66 s, down from 1.00, so the move stays 2.5 s with the slower dash |

**Your turn, while you choose**

- Mana flows in: the number counts from 19 to 28 in steps.
- Picking a skill lifts its slot and marks every target on the ground. Each target's health bar shows the damage as a striped part, and your mana bar shows the cost the same way.
- Confirming sends away the skill bar and the plates of units that are not involved.
- The camera holds still for as long as you choose.

**Your action: Lava Wave, 2.7 s**

| Beat | From | Lasts | On screen | Sound | Built with |
| --- | --- | --- | --- | --- | --- |
| Wind-up | 0.00 | 0.40 | Staff raised, a light grows on it, embers are drawn in, the camera pushes toward you, mana drains from 28 to 6 | A rising hum | Cast clip, a light on the staff, particles |
| Release and travel | 0.40 | 0.20 | A burst on the staff. The ground opens at the front line and the wave rises | A crack, then a roar | A one-shot burst. The wave is one model with its own clip |
| Hits | 0.60 | 0.40 | Boar at 0.60, Lobber at 0.81, Wolf at 0.93. Each is tinted and knocked back and shows its number. Its bar drops and drains | A thump for each, a note higher each time | Holds of 0.08 s on the first hit and 0.06 s on the last |
| Linger | 1.00 | 0.60 | The wave sinks, the ground stays scorched, flames stay on all three | Crackle | An effect of our own on each unit, with the look of Hytale's Burn and none of its damage. Ground particles |
| Settle | 1.60 | 1.10 | Camera back, plates return, Signature fills from 60 to 80% in steps, the strip moves one place | A tick for the Signature | Panels moved in steps |

**A Strike****: 1.64 s as a caster's bolt, 1.78 s when a fighter runs in****.** Proposed: the bar gives only its length. A fighter who runs in takes the Charge's dash, 0.50 s, for its Travel, so its Strike lasts 1.78 s (proposed, Nov 29). A caster's bolt flies for 0.36 s, so its hit lands at 0.66, its recoil starts at 0.74, its settle at 1.04 and its Strike lasts 1.64 s (proposed and built Dec 9, 0.1.30). Angel's word that evening: the arcane bolt was "only seen for like 3/4 frames" and "teleports through its animation". At a Travel of 0.12 s the bolt was flown in 0.06 s, two of the server's ticks, and nothing that crosses a lane that fast can be followed, whatever is drawn. Nobody takes the 0.12 s of the table below any more: it stays as the first timing.

| Beat | From | Lasts | On screen |
| --- | --- | --- | --- |
| Wind-up | 0.00 | 0.30 | A fighter draws back, or a spark grows on the staff. The camera pushes in |
| Travel | 0.30 | 0.12 | A fighter runs in: 0.50 (Nov 29). A caster's bolt flies: 0.36 (Dec 9). The beats after it start that much later than this table says |
| Hold on the hit | 0.42 | 0.08 | Tint, number, jolt and sound together |
| Recoil | 0.50 | 0.30 | The target is knocked back and returns, its bar drains, a fighter steps home |
| Settle | 0.80 | 0.60 | Camera back, plates return, mana and Signature count up, the strip moves. The next unit's ring comes at 0.90 |

**Next unit.** An ally's turn opens with its last order: Maul on Armored Boar again? A right-click repeats it.

The server acts 30 times a second. Anything finer than that (a hold, a tint, the wave's roll) is played by a clip or a particle system on the player's own machine, and the server only starts it.

Every number on the board comes from rules v0.3. The round's order is by Speed: Wolf 20, Lobber 15, Owl 13, Boar 10, you 9, Bear 8, Kira 7. Charge is 37 against Kira before the damage roll (33 to 41 after it), and the board shows 36. Lava Wave is 18 with your Magic of 21 (16 to 20), and the board shows 18, 17 and 19. Crits are left out. The Bear's Maul on the boar is 19. Mana goes 19, plus 9, less 22. Signature gains 20.

## Camera

| Shot | When | Move | Built with |
| --- | --- | --- | --- |
| Overview | While anyone chooses | Still | The forge's server camera at a set spot, with the cursor shown |
| Push | Wind-up | Glides 5 to 7% closer to the unit acting | The same packet's glide speeds |
| Follow | Travel | Glides to the targets | The same |
| Jolt | A hit | Thrown a few pixels with a roll under a degree, and back two ticks later. A heavier hit is thrown harder and swings back and forth before it settles (The bar, A hit by weight; proposed Dec 5) | Camera updates two ticks apart, as the forge's hammer blow |
| Return | Settle | Glides back to the overview | The same |
| Closer | A round opens and fewer enemies stand than a round ago | Those that are left step to the middle of their side, and the overview comes nearer. On average a hero of the front is 138 px tall as a fight opens and 195 px with one enemy left (Claude’s call, Dec 23, yours to overrule) | The same, fitted to the seats that are left |
| A stranger | A fight opens with a kind of enemy you have never met | Glides to it until it stands whole under its name and a line that says what to do about it, then back. Two kinds a fight at the most; a click skips one (Claude’s call, Dec 23, yours to overrule) | The same |

- One move at a time, and none while a player chooses: a click has to land where the player sees it.
- Every jolt is a camera move. Your forge notes found that Hytale's own camera-shake assets move only the first-person layer, so under a server camera the scene stays still. Seen again in the game on Dec 5 (check 18): its shakes sent to the player by packet, at strength 1 and 4, left the picture still.
- A cut is kept for a Signature and for a boss's second phase. The main tab's "cut to the target" on every hit becomes a glide.

**Formation.** Two rows a side, with about four blocks between the sides. A melee unit stands across from what it hits most, so its run crosses nobody. A skill that hits a whole side starts at the front line, never behind your own party. The still Battle board is redrawn in this formation, from the same picture as the motion board.

## Clips

Six clips a unit: Idle, Attack (with its wind-up and its hold), Cast, Hurt, Guard and Down.

| Unit | Clips come from | Known from your notes | Still to check |
| --- | --- | --- | --- |
| Hytale's creatures | Their own models | The lane engine plays a clip by name on a creature and skips one that lacks it. Your boss research found the Gobliterator's Idle, Walk, Run, Hurt and Death on its model, and its attack clips in a separate item-animation set | Which of the six each of the 16 Horde creatures has, and whether ordinary creatures split their clips the same way (check 1) |
| Heroes, who are the players | Hytale's item-animation sets, played on the player by the plugin | The fishing plugin plays a spear throw on the player this way | Which sets suit Strike, Cast and Guard, and whether a pack can add its own (check 6) |
| Our own models: effect props, later creatures | fishlab's generators | 138 species and 41 plants are built this way | Nothing new |

**What the game's files say.** Read on Nov 29 from the installed game's `Assets.zip`. The clip names are Hytale's own.

| Creature | On its model | Attack clips, in its own set | Useful extras on the model |
| --- | --- | --- | --- |
| Grizzly bear | Idle, Hurt, Death | Stomp, SwipeLeft, SwipeRight | Roar |
| Black wolf | Idle, Hurt, Death | Bite | Howl, Threaten |
| Zombie | Idle, Hurt, Death | Bite, SwingLeft, SwingRight, SwingDouble | HurtBurn, four Dash clips, Spawn, Despawn |
| The seven Trorks | Idle, Hurt, Death | By weapon. Sword and battleaxe: SwingDown, SwingLeft, SwingRight. Axe: three downward swings. The club, mace and spear sets list none of their own | Roar, Taunt, Growl, Enraged, Rally, Cheer, HurtBurn, four Dash clips, Knockedout with its wake-up |
| Skeleton archer and fighter | Idle, Hurt, Death | None in their own sets, so probably the players' weapon sets | HurtBurn, four Dash clips, Spawn, Despawn |
| Ghoul and the three Aberrants | Idle, Hurt, Death | None found under their own names | Spawn, Despawn. The small Aberrant also has HurtBurn and the Dash clips |

For heroes, the Staff set has SwingLeft and SwingRight for a Strike, and CastSummonCharging then CastSummonCharged for a cast. The Spellbook has CastHurlCharging and CastHurlCharged. Shield, Sword and bare hands each have Guard, and the Shield also has GuardHurt and GuardBash.

- All 16 have Idle, Hurt and Death on the model, so a recoil and a fall come free.
- Attacks are named clips in a separate set for each creature or weapon, as your boss research found. The bear, the wolf, the zombie and the trorks have theirs. The skeletons, the ghoul and the aberrants need a second look.
- Wind-ups are there already: a bear's Roar, a wolf's Howl and Threaten, a trork's Taunt and Enraged.
- A cast is two clips, charging and charged, so its wind-up can last as long as the timing says.
- Eleven of the 16 have HurtBurn, a reaction made for Burning. The trorks have Knockedout with a wake-up, which suits a fallen unit that gets back up.
- The roles carry Hytale's own numbers: a black wolf has 70 health, a grizzly 100, and a trork warrior has 61 and hits for 23. The unit generator can start from these.
- Still unproven: playing these clips by name on a held creature. That is the in-game half of check 1.

- **The hold on a hit** is a real stop since 0.1.25. A mod can slow one player's game after all: the server sends that player the packet SetTimeDilation, which the game's own time command sends a whole world, and the player's picture stands still while the server runs on (check 18 stop, Dec 5). Hytale's clips need no hold drawn in.
- **Moving a unit** is the lane engine's method: the plugin holds the creature and moves it tick by tick while its clip plays. Its notes say to watch for two things: a held creature that dies without its death clip, and stutter while it is moved (checks 2 and 3).
- **Squash and stretch** work on our own models only. A clip can stretch a part of a model we built, and Hytale's creatures keep their shape.

## Effects

Every skill has four layers: **Gather** (the wind-up), **Travel**, **Land** and **Stay**. Each layer names what moves, its light, its sound and what the camera does.

**Building blocks.** Your plugins already use every one of these in the real game.

| Block | Used for | Proven in |
| --- | --- | --- |
| A particle system built from our own spawners | Sparks, embers, dust, smoke, shards, heat haze | The forge's blows, quench and element hits, and the fishing plugin |
| Particles that lie on the ground | Rings, target marks, scorch, warnings | The fishing plugin's boss warnings and tells |
| A prop model with its own clip | The wave, a wall of stone, an ice spike | Every prop of the forge, and the 3D seed book |
| A light on a model | The staff's glow, fire on the ground | The forge's hot steel |
| Drawings on quads in a prop, with a light the server sets in steps | A hit's burst (Land): it glows, lights the target and the ground for the length of the hit, has the target between two layers and throws blocks that land. Your call of Dec 4 for hit effects | This plugin: the ice impact and the claw swipe, seen in the game on Dec 4 beside their particle versions (check 17, build 0.1.16) |
| An entity effect with a tint | The keyword on the unit | The forge's element hits, the lane engine's elites |
| A damage number in the element's colour | Numbers | The forge's fire, ice, earth and wind hits |
| A sound event, pitched each time it plays | Every beat, and rising notes on a run of hits | The forge and the fishing plugin |
| A big centred title | A Signature's name, a boss's second phase | All three plugins |

Lessons your notes already paid for:

- By day, additive embers over grass turn green. Blend them normally.
- A particle that starts fully transparent is never drawn.
- A spawner alone draws nothing. Every effect is a system.
- A loop started by the server cannot be stopped. Loops ride on a model's idle clip.
- Your model check allows 255 nodes a model and textures up to 512 px, and the forge found that texture sides must be multiples of 32. The wave on the board is nearly 700 boxes at its peak, so in the game it becomes about 40 columns that rise and sink, with its sparks as particles.
- A particle can neither glow nor light anything: the game's particle format has no key for it. What must glow or light is a model.
- A light written into a model's own file is on for as long as the model is there. A hit's light is the server's, set in steps so that it flares and dies. With much green in it a lawn turns daylight green, so a lamp's colour has little. Since Dec 5 a hit has no light at all (Angel, on a night fight in which it lit the whole enemy line: "no lamp"); what is said here stands for any other effect that is given one.
- A model's clip is blended in from its rest pose over a fifth of a second unless its file says otherwise. A prop that waits under the floor says 0, or it rises through the lawn.

**Keywords.** One colour, one shape and one sound each. All four start from element looks the forge already has in the game.

| Keyword | Colour | On the unit | On the ground | Starts from |
| --- | --- | --- | --- | --- |
| Burn | Orange and yellow | Flames rising | Scorch and embers | The forge's fire hits |
| Chill | Pale blue | A blue tint, snowflakes falling | A patch of frost | The forge's ice hits: shards, frost mist, snowflakes |
| Stagger | Amber and brown | Stars and a puff of dust | Stone chips that lie a moment | The forge's earth stagger |
| Buffet | White and pale teal, proposed | A swirl that blows apart | Curved streaks | The forge's wind gust |

**The mage's kit.**

| Skill | Gather | Travel | Land | Stay | Length |
| --- | --- | --- | --- | --- | --- |
| Strike | A spark on the staff | A small bolt, 0.36 s in flight | A puff and the number | Nothing | 1.64 s |
| Fireball | Embers drawn in | A ball of fire in a low arc | A burst and a small scorch | Burning | 2.0 s |
| Explosion, Fireball evolved | The same, longer, and the staff shakes | The ball drops among the enemies | A ring of fire outward, every enemy knocked back | Burning | 2.4 s |
| Frost Bolt | Frost mist on the staff | One shard, straight and fast | It shatters and the target turns blue | Chilled: snow falls on it | 2.0 s |
| Lava Wave | Embers and a growing light | The ground opens at the front line and the wave rolls | Hits one after another | Scorched ground, Burning | 2.7 s |
| Earth Armor | Stones lift around an ally | They close in | They lock on with a thud | Plates of stone on the ally for 3 turns | 1.8 s |
| Black Hole | The light on the staff dims | A dark ball grows over the enemies | Everything is pulled toward it, then let go. Flames on Burning enemies are sucked in, which is the extra damage | Buffeted | 3.0 s |
| Inferno, the Signature | Its name as a title, the camera pulls back | Three waves, each larger | A pillar of fire on every enemy | Burning | 5.5 s, then 3 s |

An evolution looks like its parent grown. Explosion keeps Fireball's gather and colour and changes what lands, so a pick at the campfire shows in the next fight. Black Hole's pull can use the distortion particles the forge uses for heat haze.

## Interface

The world speaks first. What belongs to a unit is drawn at the unit, and panels repeat only what you need at a glance.

| Element | Where | How it moves | Built with | Proven |
| --- | --- | --- | --- | --- |
| Ring under the unit acting, mark under a target | In the world | The ring scales in. Marks drop in, one target after another | Ground particles or a flat prop | Yes: the fishing plugin's ground marks |
| Unit plate: name, health, keyword, shown move | Over the unit | Shakes on a hit. Hides while its unit is not part of the action | Not settled | No: check 4 |
| Health bar | On the plate | Drops at once, then a white part drains in five steps. A striped part shows a hit before you commit | A bar value and two flat boxes | As a panel, yes: the forge's ledger |
| Damage number | Over the unit | Pops and rises | Hytale's own number, in the element's colour | Yes: the forge's element hits |
| Skill slot | Skill bar | Lifts 6 px when picked and flashes on confirm. A slot you cannot afford is dimmed and says what it needs | Hytale's hotbar takes the keys and stays hidden. Our own panel draws the bar | Keys and click, yes: the lane engine's seed packets. The lift before the click: check 7 |
| Skill bar and its card | Bottom | Up on your turn, away while a skill plays, in five steps over a quarter second | The panel's place, sent by the server | Yes: the fishing catch card |
| Guard, Signature, Potion | Beside the party | Shown while you choose, folded away on confirm | Keys 7 to 9 at first, clickable props later | Props, yes: the forge |
| Hero panel | Bottom left | Mana and Signature count in steps, with a light part for what just changed | Bar values | Yes |
| Turn strip | Top | Moves one place when a turn ends | Places sent by the server | Yes: the forge's step tracker |
| Corner panel | Top right | Whose turn it is. Your timer stops when you confirm | Text | Yes |
| Skill name | Top centre | Slides in for the length of the skill | A panel, and a title for a Signature | Yes |
| Repeat card | Bottom | Slides up on an ally's turn. A right-click takes it | A panel | Yes |
| Tip card: what a click will do | By the panels | Changes in place as the cursor moves | The server camera's mouse-motion events | Yes: the forge's tip card |
| Flares, glints, stamps | On panels | Play once | A sprite sheet the player's game plays | Yes: the forge's seal and tracker |

**Costs and limits**

- Flat panels are free. A flat-colour box needs no texture, so the panel rule (flat, dark, hard edge) keeps the RPG almost out of the shared interface atlas. The forge's ledger and tracker use about 1.1 megapixels together. I propose 3 for the whole RPG.
- A panel the server moves changes 15 to 20 times a second. Panels step, and the board steps them the same way. Anything that must be smooth is a sprite.
- A one-shot sprite vanishes when it ends, so a still of its last frame goes on top.
- Live text has two fonts. Skill names stay live text, and only a few display words are baked into pictures.
- Hytale's new interface is in the 0.7.7 files and switched off, and Update 8 calls today's pages legacy. So this tab fixes timings and states, which carry over, and nothing that depends on one markup.

**Settings**

- Motion: full or reduced. Reduced drops the jolt and the tint.
- Speed: 1, 1.5 or 2 times.
- Hold the left mouse button to cut a Signature short after its first play in a fight.
- Colour is never the only sign: every keyword also has a shape, and a picked slot also lifts.

**Inputs.** Under a battle camera your plugins have read three things: the two mouse buttons with press and release, where the cursor is, and the hotbar keys through the slot they select. The battle uses only those. Keys 1 to 9 pick, a left-click aims and confirms, and holding the left button skips. For Repeat I propose the right-click, since its key was still open.

## Checks to run first

Eight short tests in the real game. They decide how the pieces above are built, so they come before any of it is built wide. Check 4 goes first: it decides how the battle screen is put together.

| # | Check | Decides | If it fails | In the game (Nov 29) |
| --- | --- | --- | --- | --- |
| 1 | Play each creature's attack, Hurt and Death by name on a held creature (the clips are listed in Clips) | How much animation comes free | Start with the creatures that have all three | Every clip played by name on a held wolf. A held creature ran on the spot until 0.1.1 set its legs: Hytale skips frozen creatures when it works out how they move |
| 2 | Kill a held creature | Whether its death clip plays | Let it go a tick before it dies, or play a Down clip of our own | A real death plays Hytale's fall; Angel liked letting it go a tick first a little better. It dropped loot, so 0.1.2 turns loot off. Our Death clip stood up again, so a fallen ally lies in Sleep after it |
| 3 | Move a creature 4 blocks in 0.16 s | Whether a dash reads at 30 ticks a second | A leap in an arc, or a shorter dash under dust | 0.16 s read as a jump. Side by side, 15 ticks (0.50 s) read best, then 10: Angel's pick, now the Dash in One turn, timed |
| 4 | Unit plates two ways: nameplate text, and panel boxes placed from the camera's known position | The largest interface risk | Names as nameplate text, and health bars in a target panel | Nameplates follow the units. Boxes placed from the camera landed well off them: the server knows neither the client's field of view nor its window size. Plates stay nameplates |
| 5 | A very short tint through an entity effect | The flash on a hit | A particle flash at the unit | Tints of 4, 8 and 16 ticks all showed; 8 ticks (0.27 s) looked best, Angel's pick. Damage numbers show in each element's colour once the player is the hit's source |
| 6 | Play the hero's clips (Default, Staff and Shield sets) on a player from the plugin, and see whether a pack can add a set | How heroes move | Hytale's weapon moves only | All seven of the hero's clips played on Angel's own character, once they were sent to him too. Whether a pack can add a set is still open |
| 7 | Press a hotbar key and time how soon the server knows the slot | Whether a slot can lift and targets can light before the click | The first click shows the skill, the second confirms it | The server saw all 9 keys pressed. Angel felt a lag spike now and then |
| 8 | Seven plates, the bar and the strip updating in a two-player fight | Whether panels stay smooth in co-op | Send only what changed | With one player: ticks 33 ms apart on average and 66 at worst, the plugin's work about 0.1 ms a tick, no stutter seen. Two players not tried yet |

## Build order

Milestone 1 of the main tab splits in two. Nothing after it starts until you have played the second half.

| # | Milestone | You can play | Done when |
| --- | --- | --- | --- |
| 1 | One fight | Your hero and an ally against three creatures, plain | It can be won and lost |
| 1b | The same fight, finished | A mage and a bear against three creatures, with Strike, Fireball, Frost Bolt, Lava Wave and Guard, each at the bar above: clips, effects, sounds, camera, and panels in motion | You have played it in the game, and it looks and feels right to you |

- The eight checks run during milestone 1, because they need a fight on screen.
- From 1b on, a skill counts as built only with its four layers and its sounds. Content never runs ahead of its look.
- The assets for 1b (effects, sounds, the wave's model, panel sprites) come from the generators you already have, fishlab's and the forge's, copied into the new repository.
- The prompt for 1b is written once the checks are in, because they decide how plates and dashes are built.

**The stage player** is built (Nov 29), since it needs no game. It listens to a fight and writes, for each stretch between two orders, every camera move, clip, move, effect, tint, sound, number, hold, ground mark, plate change and panel change at its millisecond. The timings are a data file: the two tables under "One turn, timed" to the millisecond, every length this tab gives, and proposals for the rest. It names roles such as wind-up, land and hurt, never Hytale's files, so it runs and is tested without the game. P2's world side maps each cue to the engine.

| By its cue lists, 1,000 runs for each party | Four heroes | One hero, three allies |
| --- | --- | --- |
| A party action plays in | 2.2 s | 1.9 s |
| An enemy action plays in | 2.5 s | 2.5 s |
| A normal fight, a mini-boss, a boss | 66 s, 98 s, 135 s | 59 s, 86 s, 129 s |
| A full run, fights on screen | 37 minutes | 33 minutes |
| What the rules test's run length leaves for choosing | 7.5 s a party action | 7.7 s |

The rules test's 135 to 143 minutes for a full run are 33 to 37 minutes of fights on screen, 31.5 of camps and events, 4.6 of level-ups and about 66 to 70 of choosing. A run's length hangs mostly on how fast people choose, which only play can tell.

Proposals in it, for you to judge in the game and not on paper:

- The beats inside a Strike (the table under "One turn, timed").
- Timings for the shapes this tab does not time: a single-target skill, a melee area skill, an enemy's area move, a heal or shield, a self skill, and the three other Signatures.
- An attack lingers only if its keyword landed. A Fireball that does not Burn is 0.26 s shorter.
- With four or five enemies, the wave's later hits land with the back row.
- In co-op a fight plays once for everyone, so its speed is one setting. Whose is open. Reduced motion can differ by player.

**Getting into the game.** Five steps, in this order. Steps 1 to 4 are done, and step 5's results are in this tab.

| Step | Who | What |
| --- | --- | --- |
| 1 | You | Done: the repository is FragmentRPG, and it is attached |
| 2 | Opus | Done on Nov 29, by me and not by Opus: the turn rules in Java, equal to the model (Rules v0 tab) |
| 3 | You | In the Claude desktop app on your PC, open this chat and add the folder `AppData\Roaming\Hytale`. Done on Nov 29 |
| 4 | Opus, then you | P2 below: one plain fight in the world, with the eight checks as commands. You run them in the game. Its plain half, the stage player above, is built. Done on Nov 29: built by Opus and played in three sessions (0.1.0 to 0.1.2), the eight checks and three fights, one lost and two won |
| 5 | Me, then Opus | The results go into this tab, the prompt for 1b is written from them, and the first effect assets are made. The results are in: Checks to run, and Angel's picks in One turn, timed |

**Prompt for Opus**

```
P2: one fight in the world, and the eight checks (milestone 1)

Needs the game on the PC. The 16 creatures are Hytale's own models, the ones the Horde pack
names (packs/HytalePvZ_Horde/PvZ/zombies.json in the modding repo). No new art in this step:
it proves the routes the design doc's Motion tab depends on.

Built already, and not to be changed here: dev.fragment.rpg.rules (the fight, driven by
advance(), sip() and act(Order)) and dev.fragment.rpg.stage (StagePlayer listens to the
fight and writes a Segment of timed Cues for each stretch between two orders, from
rpg/actions.json). Neither imports com.hypixel, and a test keeps it so. docs/tech-notes.md
has both. `mvn -q test-compile exec:java -Dexec.args="cues 1"` prints a whole fight as cues.

1. The battle stage's world side (dev.fragment.rpg.world): a flat arena set up in front of
   the player, as the forge sets up its bench. Seats in two rows a side, four blocks between
   the sides (stage.json: seat offsets, camera spots). Units are NPCs that are never saved,
   held and moved by the plugin: copy the lane engine's AbilityRunner (hold, move, play a
   clip on the Action slot) and its Model key, not its lane logic.
2. One battle camera for the whole fight: copy the forge's ForgeCamera (set spot, glide
   speeds, cursor shown, mouse motion sent, the launch in front of the eyes) and its
   ForgeHands. Shots as data: overview, push, pull, follow, return, and the jolt as two
   updates a tick apart.
3. Input: Hytale's hotbar holds one item per skill (slots 1 to 6) and Guard, Signature
   and Potion (7 to 9). Copy the lane engine's hotbar swap and PlayerGuard, so the
   player's own items come back, also after a crash. A left-click on a unit aims and
   confirms, a right-click repeats the last order (Fight.lastOrder, if Fight.problem says
   it is still allowed); read press and release as the forge does.
4. Playing a Segment: a scheduler that runs its cues tick by tick (30 a second), and one
   small class for each kind of cue that does it in the engine: CAMERA, CLIP, MOVE, EFFECT,
   TINT, SOUND, NUMBER, HOLD, MARK, PLATE, PANEL (Cue's comment lists what each can say).
   A cue names a role, never a file. clips.json maps a role (windup, attack, cast, release,
   hurt, hurt-burn, guard, down, up, drink, dazed) to a clip for each creature and for the
   heroes' weapon sets; docs/tech-notes.md has the clip names read from the game. Effects
   and sounds use Hytale's own for now, by role and element, with the asset a cue names
   taking their place when actions.json gives one. After advance() returns, take() the
   segment, play it, and only then open the waiting member's input. A player with motion
   reduced does not get the cues for which Cue.motion() is true.
5. Panels: one custom HUD of flat-colour boxes, no textures yet: turn strip, corner panel,
   hero panel, skill bar and card, moved and filled in five steps as the fishing plugin's
   CatchCard is. Hytale's own HUD is hidden for the fight and put back after, also on quit.
6. The Motion tab's eight checks as commands. Each writes its result to the server log as
   one line starting [FragmentRPG check N]:
   /rpg check 1  list the animation sets of those 16 models, then play
                 Attack, Hurt and Death in turn on a held creature in front of the player
   /rpg check 2  kill a held creature three ways: held, let go a tick earlier, with a
                 clip of our own
   /rpg check 3  move a held creature 4 blocks in 5 ticks: straight, in an arc, by knockback
   /rpg check 4  unit plates two ways on the seven seats: nameplate text, and HUD boxes
                 placed from the camera's spot (log a click's screen point to fit the scale)
   /rpg check 5  a tint for 2, 4 and 8 ticks through an entity effect of our own
   /rpg check 6  list the item-animation sets a player can play, then play a named one
   /rpg check 7  log the time from a hotbar key to the server knowing the slot
   /rpg check 8  update seven plates, the bar and the strip every tick for 30 s and log
                 the tick times (run it with two players)
7. A fight that can be won and lost: /rpg fight starts a mage and a bear against a wolf,
   a skeleton archer and a trork warrior at level 3 from the rules' data, with Strike,
   Fireball, Frost Bolt, Guard and the potion. /rpg stop ends it and puts everything back.
8. From the first day: the fishing plugin's tools/check runner, Quiet and Compat. The
   rules' and the stage player's tests stay green (mvn -q test): they hold the Java rules
   to the model and every action's cue list to the Motion tab's bar. Add JUnit for the
   scheduler (a segment's cues fire on the right ticks, in order). Never guess an API
   name: javap on the server jar first, and note each verified name in docs/tech-notes.md
   with the version it was read from.

Ends with the validation boot and a play session. The owner runs the eight checks, and
their log lines go into the Motion tab's table before P3 (the same fight, finished) is
written.
```

## Sources

Every engine fact in this tab is from your own notes. The clip names in the Clips section are the exception: I read them from the installed game's files on Nov 29. The server jar was not opened, so no API name here is newly verified.

- Forge and lane engine: `docs/design-session.md`, rounds 4 to 11 (camera glides and jolts, particles, panels, sprites, clicks), and `lane-engine/README.md` (enemy abilities, "Hytale details that mattered", what to watch for).
- Fishing: `fishing-tech-plan.md` sections 3b (effects and sounds), 3e (pages, panels, sprites, the 30 ticks), 3f and 3g (models, lights, panel slides), `boss-research-gobliterator.md` section 10 (clips), and the build log's entry of Nov 7 (interface, effects and game-feel research).
- Numbers: `rules_v0.py` v0.3.
- Boards: [the mockups canvas](https://claude.ai/artifact/LTePTHeQssoDujg7nDznRP). Its pictures are drawn outside the game with stand-in creatures, as a timing mock to hold beside the game later.

## The d20 rules on the stage (0.1.32, Dec 12)

The fight in the game plays the d20 rules since 0.1.32, with basic looks until the art pass (the main tab, Art after the game). What they add to a move's beats, none of which moves a timing above:

- **The die lands at half the wind-up.** The move's dice go on the ribbon beside its name ("Fireball 14", "7 / 15, keeps 15 · needs 12") from the middle of the wind-up to the move's end, so the result is read before the move reaches anyone.
- **Each reading lands with its hit.** Over the target, its word and the die it kept: Crit 19, Hit 14, Graze 9, Miss 3, Sidestep 16. A graze is a hit by the bar (a tint, a jolt, a number, a shove).
- **A flip waits before the move plays.** When a hero's roll would read better with a die turned over, the fight stops after the order and before the wind-up, the card shows both faces, and the move plays once the answer is in. Otherwise the dice are kept at once.
- **What answers by itself.** A Payback plays as an action of its own after the blow it answers. The Mage's Afterglow lands again a quarter of a second after the hit's answer. The Healer's Vigil mends 0.2 s after the blow it answers. A Zombie stands back up 0.35 s after its hurt. A Ghoul's numbing, Cowers and Regenerates are words over the unit.
- **A class power that is quick** (Grit, Draw Deep, an Onrush declared) is a short beat of the potion's length, with the power's name on the ribbon; a Daybreak is a move like a skill on every enemy.
- **What a splitting elite leaves arrives where it fell (0.1.34).** 0.6 s after the elite's fall the two come in at its place, their plates up as its plate goes, and the enemies stand again with them in 0.5 s, each sliding to its new seat. The blow's hand-off waits until they stand, so no turn opens while they slide (actions.json small.arrive 600, small.regroup 500).

## Numbers changed on Dec 21 (0.6.0)

Every blow now starts early enough that the clip’s own moment of contact falls on the hit. These numbers replace the ones above where they differ.

| What | Was | Is | Why |
| --- | --- | --- | --- |
| The white flash of a hit | 100 ms | 50 ms, and at most three flashes in a second | Shorter reads as harder, and three a second is the limit that is safe for eyes |
| An enemy’s heavy blow on one hero | Wind-up 500 ms, settle 660 ms | 800 ms and 360 ms, still 2.5 s in all | The wait before a heavy blow is what makes it heavy |
| Told blows (Burst, Earthsplitter) | Played like a sweep | Announced 300 ms, wound up 1,300 ms, 3.6 and 3.9 s in all | A blow told a turn ahead has to look like one |
| Howl | Wind-up 500 ms | 600 ms | The wolf’s head is back at 0.6 s |
| Volley | The archer ran in | Shot from where he stands | It is a bow |
| The fourth target of a sweep | 10 to 40 ms after the third | With the third | Three flashes a second |
| A broken blow | A word | “Broken” for 1.2 s, a fall, stars, and it gets up as its lost turn | The best moment of a fight should be the longest |
