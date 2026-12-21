# The art pass: references and rules

2026-12-21 · @Fragment

The game gets its look before any more work on its rules (your call of Dec 21). This tab holds what that look is built on: 509 references gathered on Dec 17 and written up on Dec 21, Hytale 0.8.3’s own effects, clips, camera shakes and sounds measured in place, and the tools picked for the work. Every rule below is a proposal read from those references. A rule binds only once it is in the Motion tab or held by a test, and each look is seen in your game before the next begins.

## The looks, in order

Six looks, built and tested in two or three large groups and not one at a time (your word of Dec 21: test a whole group, never one animation). The order is Claude’s proposal of Dec 17 and yours to change.

| # | Look | What changes | Seen in your game with |
| --- | --- | --- | --- |
| 1 | Creatures play their own clips | Each creature gets a wind-up, an attack or cast, two hurts and a heavy hurt from the game’s own clips. Today most play one “alerted” clip for all of these | `/rpg check 21 reel undead` (also `beasts`, `trorks`, `heroes`), then a fight |
| 2 | A hit’s beats | On the most used moves (a blade, a blunt blow, a bite or claw, an arrow, a bolt): the wind-up is held, the blow is up in a blink and slow to leave, the target flashes white, the camera answers by the blow’s weight, something stays behind | `/rpg check 17` and `18`, then a fight |
| 3 | Statuses on bodies | Burn, Chill, Numb, Stagger, Buffet and Dazzle each loop on the body with a tint, and say their name once when they land | `/rpg check 9 <system>`, then a fight |
| 4 | Boss moments | A wound-up blow is a held pose with one pulsing part and a mark on its targets. Its breaking is a word, a fall and a state that lasts | A Brute and a Chieftain fight (`/rpg skip`) |
| 5 | The interface | Thinner plates, a rail that shows side and round, intent as a glyph and a number, larger damage numbers, flat panels with one gold accent | Mocks over your screenshots first, then the game |
| 6 | Sound | Each hit built in layers by its weight, a swish for a miss, several takes of each sound | A fight with sound on |

Look 1 was filmed in your game on Dec 21: 74 of the game’s clips on 11 creatures. Most show and read well: the archer draws and looses, the zombie swings and bites, the bear rears and stomps, the wolf howls, the Trorks roar, rage and fall to their knees, the witch kneels with her staff lit, the Ghoul crawls out of the ground. Build 0.5.7 puts the surest of them into fights for the Trorks, the zombie and the archer; it is installed and not yet seen in a fight. A clip sent in a creature’s first second does not show, so thirteen clips are tried again in the next large check, with the owl’s flying and attacks for the Ghoul and the big zombie, which have none of their own.

## The numbers each look is held to

Times are in seconds or in ticks. A tick is a 30th of a second, the server’s own step; Hytale keys its clips at 60 a second. “Ours” is what the game plays today, read from `actions.json` on Dec 21. Numbers from other games are starting points for your eyes, not standards: none of the sources times a hit in a turn-based fight.

### 1. Creature clips

| Rule | Numbers | Rests on |
| --- | --- | --- |
| The wind-up grows with the blow’s weight, and the strike is about a third of it | Common 9 to 15 ticks, heavy 24 to 30, a boss 30 to 51 | Six references agree on the lengths, three on the ratio |
| The game already has the clips | A wolf’s bite 0.5 s with its reach halfway; sword, club and axe swings 0.42 s, a strong one 0.75 s, a mace 1 s; a bow’s draw 1 s, then its loose; a staff’s cast charges for 1 s | Hytale 0.8.3, measured in place |
| A hurt is short and carried by the head, ears, tail and arms | 10 to 15 ticks; two variants, never the same twice running; a heavy one for crits and Stagger | Hytale’s example clips. Its creatures carry four or five hurts, and skeletons and the zombie four heavy ones |
| A death holds its last pose | 15 ticks for a small body, 20 for a middle one, 30 for a big one | Four references agree |
| An idle moves small parts and has company | Loops of 1.3 to 3 s; variety from a set of clips, not one long loop | Five agree |
| Squash and stretch stay small | 0.7 to 1.3 on an axis | Hypixel’s own rule |

Clips our creatures have and do not play yet: the wolf’s Threaten and Howl; the bear’s Roar, Stomp and two swipes; the Trorks’ Taunt, Growl, Roar, Enraged and Knockedout; the zombie’s double swing and bite; the archer’s draw and loose. Whether each role can play each one is untried, and check 21 is that trial.

### 2. A hit’s beats

| Rule | Numbers | Ours today |
| --- | --- | --- |
| Up fast, down slow | Full size within 1 to 3 ticks; leaving takes at least 1.5 times the rise | Held by the bar |
| The target’s body goes white, briefly | 1 to 3 ticks in most references, up to 6 for a heavy blow | 0.10 s, longer with a stop. Three skill sets say 0.05 s at most: to try at 0.03 and 0.05 s beside today’s in check 18 |
| Stop and shake grow with the blow | Stop: light none to 0.05 s, heavy 0.10 to 0.18 s. Shake: 1% to 3% of the screen’s short side, still within a second | Stops of 0, 0.066, 0.10 and 0.133 s; throws of 10 to 38 px on a 1,440 px picture (0.7% to 2.7%). In range |
| No more than three white flashes in any second over a large area | An accessibility guideline two skill sets cite | Not measured. A wave whitens up to four bodies in quick order: to measure, then hold in a test |
| A slash is one crescent, and it dies by breaking | 1.2 to 1.4 times the body, white on its leading edge; then pieces, slivers and dots over 4 to 9 ticks, never a plain fade | Hytale’s most used particle mode erodes a shape this way (1,429 of its 2,470 spawners) |
| Something stays behind | Cracks, embers or a stain for 9 to 16 ticks and longer | The bar’s third point |
| A big burst gets a dark frame first | One dark tick, then white; the hue walks from white through yellow and orange to red and dark | New |
| Few colours, in flat bands | 3 to 5 for steel and lightning, more only for fire | Hytale’s combat particles: 3 colours over a life of 0.2 s, in 32 px cells |
| Few sparks | 3 to 8 a hit | Hytale’s sword impact: nine layers, none longer than 0.5 s |
| The number lands with the contact mark | Within 0.07 s of it, and holds 0.5 to 0.8 s | Not measured |
| A guard answers round; a heal is soft | No shrapnel on a guard. A heal takes 1.2 to 1.8 s with no flash and no shake | To compare |

### 3. Statuses on bodies

| Rule | Numbers | Rests on |
| --- | --- | --- |
| A status is a loop on the body, a tint and a word | A loop of 1.2 to 2.4 s; the word big once as it lands, then an icon of 26 to 34 px with its count | Thirteen statuses in one effects library; five games for the icon |
| Told by shape as well as colour | At least two signs for each status | Six skill sets |
| A status that breathes stays calm | Scale 0.98 to 1.02 over 2 to 4 s | One set |
| Lightning flickers | Drawn and blank ticks in turn; a spark lives 3 ticks | Four references agree |
| Hytale has loops ready | `Effect_Fire`, `Effect_Poison`, `Effect_Snow`, `Hazard_Electric_Stun`, `Effect_Heal`: candidates to see with check 9 | Hytale 0.8.3 |

No source gives a numbered rule for a status worn on a body. The presentation spec of Dec 16 already goes further than anything read.

### 4. Boss moments

| Rule | Numbers | Ours today |
| --- | --- | --- |
| A told blow winds up longer than any other | 0.9 s or more, the last 0.05 to 0.11 s of it still. Hytale’s own boss slam charges 1.5 s, swings 0.5 s and recovers 1 s | Burst and Earthsplitter have no timing of their own: they play the ordinary sweep, announced 0.3 s and wound up 0.5 s |
| The telegraph is a held pose, one pulsing part and a mark | Its own looping pose for the whole round ahead; a pulse every 2 s, faster on its turn; a badge with a countdown | The plate tells it; the body does not yet |
| The ground warning is a rim, under everyone the blow reaches | A rim and a wipe, never a filled area | New |
| It reads with the sound off, and with the screen dimmed | Checked once each way | New as a check |
| Breaking it is a sequence | The word for 1.2 s, the fall in 0.8 s, then a state that lasts, with something circling the head until it rises | Two references only: the thinnest of the big topics |
| Hytale has the pieces | `Combat_Unblockable`, the game’s own warning on a creature, and `Buff_Enrage`; the Trorks’ Enraged, Roar and Knockedout clips | Hytale 0.8.3 |

### 5. The interface

Sizes are on a 1,920 by 1,080 screen. Whether our `.ui` units equal screen pixels is not established, so each is checked on a mock first.

| Piece | Rule | Numbers |
| --- | --- | --- |
| Unit plate | Holds the bar, n/m, one guard badge and one status row. A boss gets a longer bar, not a new frame | Bar 10 to 14 px high, 90 to 200 wide; a boss up to 3 times |
| Turn rail | The side by colour and one more cue, the actor larger, a divider where the round turns | Portraits about 60 by 80 px, the actor 1.3 times |
| Skill bar | The key digit always shown; a cell that cannot be used is darkened and says why | Cells 72 to 86 px; the picked one ringed in gold, 3 px |
| Enemy intent | A glyph and a number on every living enemy all turn, its target marked; a wound-up blow gets a countdown | Glyph about 40 px, number 32 px or more |
| Damage numbers | One style with a dark outline, never over another number; a natural 20 one size up | 56 to 90 px, outline 4 px |
| Words over a unit | They stay long enough to read | 0.4 s plus 0.05 s a letter |
| Card pick | Three equal cards, one big glyph and number each, a skip in sight | About 280 by 400 px, the picture 45% of it or more |
| Panels | Flat dark fill, a thin edge, one gold accent; nothing over bodies but numbers and intent | Edge 1 to 3 px; no text under 16 px; Hytale’s own fill `#151f2b` and header `#1f3450` |
| Proof | `hud_proof.py` fails a scene whose pieces overlap, are covered or leave the screen | Scenes: two words at once, the longest name, the largest number |

Where a plate sits is split in the references: under the feet in eight games, over the head in four, in the screen’s corners in four. That is a layout call and stays yours.

### 6. Sound

| Rule | Numbers | Rests on |
| --- | --- | --- |
| Every sound starts at once | A file reaches within 20 dB of its peak inside 5 ms. Stock sounds were found starting up to 0.16 s late | Measured on a free sound pack |
| Weight is length and low end | Light: two layers, gone in 0.25 s. Heavy: three with a low layer, up to 0.6 s. A critical adds a ring; it is not just louder | The lengths are measured, the layer recipes proposed |
| A low thud needs a part small speakers can play | A sound with 80% of its weight under 200 Hz gets a layer above that | One team’s measured fault. Our heavy thud is mostly that low |
| Blade high, blunt low | A slice sits at 2 to 6 kHz, a punch under 500 Hz | Measured |
| A miss is a swish alone | No body, no low layer, no shake | Proposed |
| Repeats vary | Four takes or more, pitch within 2 to 3 semitones | Hytale’s own events: 4 files a layer and 3.5 semitones at the median |
| A bigger outcome is louder by a step | Hit, strong hit and kill about 2 loudness units apart | One skill set |
| A die is a knock and fading bounces | 3 or 4 bounces, 0.6 s in all | Measured |
| Interface sounds are tiny | A click is gone in 0.02 s, and quieter than any hit | Measured |

Every sound measurement comes from one maker’s packs, and no reference isolates a game’s hit sound. Each row is a starting point.

### How a look is checked

1. A sheet of frames at the look’s beats, then closer around anything odd.
2. Once at quarter speed and once at full speed: faults of pace show only at speed.
3. Once with the sound off. A telegraph also once with the screen dimmed.
4. The forced moments first: two words at once, a unit at each end of the line, the busiest instant, the longest name, the largest number.
5. Each effect turned off in turn: one that nobody misses is cut or made stronger.
6. Then your eyes, in your game. Our recordings run near 30 frames a second, so nothing shorter than a tick can be proved from one.

## New tools

### Picked on Dec 17

Sixteen picks from 50 candidates, none of them among the fifteen of Dec 16. Each licence and last commit was checked in the cloned repository. Nothing of them is installed or run yet.

| Pick | What it gives the art pass | Licence |
| --- | --- | --- |
| [ColorAide](https://github.com/facelessuser/coloraide) | Colour ramps walked in OKLCh with the shadow’s hue shifted; checks for contrast and for colour-blind pairs | MIT |
| [PyFastNoiseLite](https://github.com/tizilogic/PyFastNoiseLite) | Cellular and ridged noise: cracks in the ground, frost veins, crackle | MIT |
| [stable-fluids](https://github.com/GregTJ/stable-fluids) | A 60-line fluid solver: puffs, smoke and dust as flipbook frames | Public domain |
| A model and clip page of our own, on [three.js](https://github.com/mrdoob/three.js) | Plays a clip on one of our models in a browser, and films it frame by frame | MIT. Loader after [blockymodel-web](https://github.com/ZacxDev/blockymodel-web) (MIT); the clip rules are rewritten, since the skin viewer they come from is GPL |
| [Bfxr2](https://github.com/increpare/bfxr2)’s synths, ported | Swing, impact and boom sounds built by script, the same on every build | MIT |
| A damper and one easings table | One set of motion curves for the mocks and the Java | Our own lines |
| An ffmpeg GIF recipe | Clean GIFs of flat flipbooks to send you | A method |
| The playground pattern | A phone page where you pick a variant of an effect and copy one line back | Apache-2.0; the pattern only |
| [Emil Kowalski’s motion skills](https://github.com/emilkowalski/skills) | Interface motion as numbers: 0.15 to 0.25 s, easing out, uneven staggers | MIT; reading |

To try once: skia-python (blur, blend modes, lit relief), Pyxelate’s edge-keeping reduction for icons, colour-science with Pylette to measure our art against a reference, pedalboard and pyfxr for sound. Read only: a way to push an asset into a running server, an example mod’s squash and stretch timings, curl noise, growing a bolt by dielectric breakdown, ordered dithering.

### The skills search of Dec 21

You pointed at the [skills](https://github.com/vercel-labs/skills) tool on Dec 21. Run in the workspace for 36 topics, its search listed 2,830 skills. Two agents read the 27 sets that bear on the art pass. Nothing was installed: a skill is instructions written for an agent by a stranger, so each was read as text and its claims checked. What holds is rewritten into our own project skills.

| Set | Verdict | What we take |
| --- | --- | --- |
| [abagames/agentic-gamedev-skills](https://github.com/abagames/agentic-gamedev-skills) (MIT) | Adapt | A screen audit of six checks a frame, run at forced moments; how long a word must stay |
| [opengamehq/opengame](https://github.com/opengamehq/opengame) (Apache-2.0) | Adapt | Faults a team measured and what fixed them: one stop per 0.6 s, a danger area drawn by its rim, a low sound that small speakers lost |
| [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) (Apache-2.0) | Adapt three | Game feel, game interface and audio design: flash limits, contrast, text sizes, layers |
| [bindaksu/gamedev-skills](https://github.com/bindaksu/gamedev-skills) (MIT) | Adapt two tables | A boss’s wind-up of 0.7 to 1.2 s; the glance test for a HUD |
| majidmanzarpour/threejs-game-skills (MIT) | Adapt one idea | The five beats of a big effect, with a still dip before its peak |
| lottiefiles/motion-design-skill (MIT) | Adapt | Panel timings: leaving is faster than arriving |
| [jasonjgardner/blockbench-mcp-project](https://github.com/jasonjgardner/blockbench-mcp-project) (Apache-2.0) | Keep as reference | Its Hytale page: 9 of 9 checked claims held |
| [mnkyarts/hytale-skills](https://github.com/mnkyarts/hytale-skills) (MIT) | Keep one skill | Its `.ui` reference: 98 of 98 names match Hypixel’s own. Its asset pages are mostly invented |
| z3nlotus/hytale-agent-skills (MIT) | Ignore | None of the 13 Java methods it names exists in the server |

The other sets were read and left: web pages, phone business, other engines, or art made by AI services, which our rules exclude.

Checking the wrong claims against the server’s code turned up four facts worth more than any skill. Each is read in the 0.8.3 server and untried in your game:

1. A pack kept as an unzipped folder is watched and reloaded while the server runs; a jar is not. Effects could be tried with no rebuild and no restart. Whether your client redraws at once is the first thing to try, with you told.
2. A particle system can be put on one creature’s bone by a single packet (`SpawnModelParticles`). A status would then move with the body.
3. The server can tell how long a clip is (`BlockyAnimationCache`). A test can hold our timings to the real clips.
4. A sound event takes a volume up to +10 dB and a pitch within 12 semitones either way.

## The library

509 reference lines in five lanes, each with what it shows and the lesson taken, plus Hytale’s own assets read in place. The four picture lanes were gathered on Dec 17 and stopped before their reports; on Dec 21 each was written up by an agent that opened a sample again.

| Lane | Saved | Opened again on Dec 21 | Mind |
| --- | --- | --- | --- |
| Interface | 209 pictures and frames, from 58 games and Hytale | 19 pictures; 9 lines corrected | Sizes in px are good to about a fifth |
| Hits and elements | 110: 66 trailer strips from 21 games, two open effect libraries, tutorials, free packs | 18 pictures; 11 lines corrected | The strips show every second frame |
| Sound and feel | 76: 31 free sounds measured, 45 trailer strips | 17 sheets; 11 lines corrected, one lesson thrown out | Every sound is from one maker |
| Creature motion | 64: trailers, Hytale and Blockbench pages, a wiki; and 123 of Hytale’s example clips | 13 sheets; 7 lines corrected | No Trork, wolf or bear clip in the lane: the next row has them |
| Hytale’s own assets | 802 particle systems, the creatures’ clips, 54 camera shakes, 1,576 sound events, 306 interface textures | Read in place by Claude; 223 particle and 195 interface textures looked at | In the tech notes |
| Tools | 50 candidates, 16 picks | Licences and dates checked in the clones | Above |
| Skills | 27 sets | Claims checked against the server’s code and our notes | Above |

Everything is kept in the workspace, outside every repository. Other people’s pictures are studied only: never committed, shown here or copied.

## What the references lack or disagree on

- **Nothing times a hit in a turn-based fight seen from a fixed camera.** Trailers are edited, and the skill sets draw on action, web and phone games.
- **The check found faults.** The Dec 21 agents opened 67 pictures and sheets and corrected 38 lines, mostly sizes and frame counts. Lines nobody reopened carry the same risk, so a number is measured again before a look is built on it.
- **Thin**: a bite or a claw, an arrow’s landing, poison on a body, a critical beside an ordinary hit, the breaking of a boss’s blow, a party member’s fall and rising, a d20 on a ribbon. Nothing shows which interfaces are praised most; the interface lessons rest on how common a thing is.
- **No data**: hit stop in a played game, and silence before a boss’s blow.
- **They disagree** on the hold at the hit (a posed cut-in of 0.9 to 1.7 s against a field camera that keeps moving; ours is a field camera, so the short hold stays), on the white flash (0.03 to 0.2 s), on where a plate sits, on whether the number comes with the contact mark or 0.15 s later, and on how many colours a ramp takes (2 to 9).

## Sources

The references worth opening again. Tools and skill sets are linked where they are named above.

- Hits: [spritefx](https://github.com/HoangLong256/spritefx) and its [craft rules](https://github.com/HoangLong256/spritefx/blob/main/references/craft.md) (MIT); [pixelfx](https://github.com/patch-gg/pixelfx) and its [authoring notes](https://github.com/patch-gg/pixelfx/blob/main/docs/AUTHORING.md) (MIT); Saint11’s tutorials on [impact](https://saint11.art/img/pixel-tutorials/Impact-export.gif), [explosions](https://saint11.art/img/pixel-tutorials/Explosion.gif) and [electricity](https://saint11.art/img/pixel-tutorials/Electric.gif); the trailers of [Chained Echoes](https://store.steampowered.com/app/1229240/), [Loop Hero](https://store.steampowered.com/app/1282730/) and [Minecraft Dungeons](https://store.steampowered.com/app/1672970/).
- Motion: Hypixel’s [introduction to making models](https://hytale.com/news/2025/12/an-introduction-to-making-models-for-hytale), its [model documentation](https://docs.hytale.com/assets/models/) and the [Update 8 notes](https://hytale.com/news/2026/12/update-8-patch-notes); [the 12 principles of animation in video games](https://www.gameanim.com/2019/05/15/the-12-principles-of-animation-in-video-games/); the Minecraft Wiki on the [Warden](https://minecraft.wiki/w/Warden) and the [Evoker](https://minecraft.wiki/w/Evoker); the trailers of [Monster Hunter Stories 2](https://store.steampowered.com/app/1277400/) and [Sea of Stars](https://store.steampowered.com/app/1244090/).
- Interface: the store pictures of [Darkest Dungeon II](https://store.steampowered.com/app/1940340), [Slay the Spire 2](https://store.steampowered.com/app/2868840), [Divinity: Original Sin 2](https://store.steampowered.com/app/435150), [Final Fantasy Tactics](https://store.steampowered.com/app/1004640), [Wildermyth](https://store.steampowered.com/app/763890), [Into the Breach](https://store.steampowered.com/app/590380), [Cobalt Core](https://store.steampowered.com/app/2179850) and [Inkbound](https://store.steampowered.com/app/1062810).
- Sound: Kenney’s free packs of [impact sounds](https://kenney.nl/assets/impact-sounds), [RPG audio](https://kenney.nl/assets/rpg-audio), [interface sounds](https://kenney.nl/assets/interface-sounds) and [casino audio](https://kenney.nl/assets/casino-audio) (CC0).
- Hytale’s own assets and server code were read on your PC and in the workspace’s copy of the 0.8.3 server; their numbers are in the repository’s tech notes.
