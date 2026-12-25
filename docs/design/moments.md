# The moments round a fight (Claude's call of Dec 21 and 22, 2026, on Angel's word that the look comes first)

A boss comes in, does the thing it is feared for, turns at half its health, falls; a fight opens, is won, is lost. The scenes are data:
`src/main/resources/rpg/moments.json`, whose first lines name every verb. The stage writes them among the fight's cues (`StagePlayer`), `world/SceneCue`
plays them, `/rpg check 25 [brute | chieftain] [enters | told | half | falls | won | lost | opens ...]` shows them without a fight. **Not seen in the game yet.**

Since Dec 24 a scene also **stands things in the world** (verb `piece`): models of ours by design/render/moments6.py, named with the length of their clips in
`src/main/resources/rpg/pieces.json` (`stage/Pieces`), stood by `world/PieceCue`. What stays has the clips On, Loop and Off, what happens once has Play. Look at one:
`python3 design/render/moments6.py look <word>`; at a scene through its own camera: `Reel out.jsonl scene "<boss>" enters` or `victory <seed> <land> - <nth>` and `design/render/reel6.py`.

## What a scene may never do
| Rule | Who holds it | Test (`MomentsTest`) |
|---|---|---|
| Keep the player for longer than its length | The clock: what a scene took and did not give back is given back two ticks after its end, whatever failed (`stage/Held`) | `aSceneIsOverWhenItsTimeIsUp`: each cue lost, all of them lost from any moment on |
| Leave the sky, the camera, time, the title, the panels, broken ground or the boss's place behind when he leaves, dies or the plugin stops | `SceneCue.leave`, `handOver`, `cut` give back what `Held` says is out | `whoLeavesInTheMiddleHasEverythingBack`: left at every tick of every scene |
| Come twice for the same boss in a run | The profile keeps what each run has shown (`Profile.shown`); the second time the fight opens as any does, the fall is an ordinary one | `noBossComesTwiceInARun` |
| Hide who acts next | Panels, camera, title, sky and time are back before a round, a turn or a question opens; a title never stands on the turn rail | `whoActsNextIsNeverHidden` |
| Tell a player with motion reduced less | Only shake, creep, orbit, slowed time and the running sky are left out | `theCalmVersionTellsTheSame` |
| Promise what the rules do not do | The lines take their numbers from the rules; eight words at the most | `theLinesSayTheRulesNumbers`, `theFileIsWhole` |

A click cuts a scene short; a boss's first coming in ever, for this player, cannot be cut. A scene tells something about **that** boss: how it moves, what it does to
the place, what the band does. One that is only a name over a picture is not worth its seconds.

## A new boss
Its name in the rules under `bosses`: a line for each moment, its voice; then scenes of its own under `scenes` and its clips in `clips.json` (enters, glares, rages; its
company's hail and dread). Until then it plays the scenes of its rank (`enters-boss`, `enters-mini` ...). A moment of its own rules (`FOES=2`: the kneel, the blade drawn, the
goblin thrown) is one call where the rules tell it: `StagePlayer.moment(unit, "kneels")`, and a scene of that name. The plan for the five that wait is in the swarm's
`clips/SCENES.md`; the kneel's is below.

## Where the camera stands
`stage/Shots`, plain maths over the seats that are there: before one body (low, belly, near, wide), or over the shoulder of the one of the front row the enemies look at most.
The eye is over the grass (1.35 blocks), inside nobody, on the side the fight is watched from; nobody stands before the one a shot is about, and its head is in the picture
(`ShotsTest`, over the formations a boss's fight has). What is told of it stands at the picture's foot, a boss's crest as he comes in, a card for everything else (`world/Title`), and its face is always seen over that (`itsTitleNeverLiesOnItsFace`). In the world a tree or a rise behind the eye brings it nearer; with too little room the shot is left out.

# The scenes, one line a second

## How each boss comes on (Dec 24: an entrance of its own for each of the eight; pieces of ours in the world, `rpg/pieces.json`)
| Boss | He sees | Length |
|---|---|---|
| Trork Chieftain | A wall of sharpened logs, roped together, fills the gap. It shakes at each of his three steps, harder each time; at 1.4 s **he walks through it**: the logs fly in two, the stumps stay. Then over the shoulder of whoever stands in front: the axe comes down and the ground splits from his feet to hers | 5.4 s |
| Aberrant Brute | The belly, level with the eye; two slow steps, the grass goes wet. It swells: **bubbles of bile come up round him**, more and more; over the shoulder of whoever stands in front, quite still; and it gives: a great splash, the grass flies off the ground, all four start | 4.5 s |
| Hedera | **A bud of roots** as thick as arms grows out of the grass where she is to stand; it swells, its thorns stand up; at 0.9 s it opens like a flower, leaves and petals burst out, and she stands in its middle | 3.6 s |
| Firesteel Golem | Iron plates lie about it in the grass. One after another they lift, hang, turn, go red at their edges and **fly home** onto its chest, its shoulders, its arms, a ring and a star at each; at 1.5 s the furnace in it opens | 4.2 s |
| Feastmaster | He comes up behind **his table**: a red cloth, a roast, pies, cups, two candles. It hops at each of his steps. At 2.1 s he brings both fists down on it, it breaks in the middle, and the feast flies | 4.9 s |
| Voidtaken Bear | Three claws go **through the air** from behind it, one, two, three; the gaps gape into one, black with stars in it, and the bear walks out of it; it shuts behind him | 4.0 s |
| Void Guardian | A heap of slabs with moss hanging over them. Violet comes up in the cracks of the ground, they tremble three times, and it straightens up: **the crust slides off it** and breaks at its feet | 5.2 s |
| Great Void Eye | A line of light in the air. It is an eyelid: at 0.55 s **an eye as wide as a gate opens in the sky**, black with stars going round in it, splinters for lashes; what looked out comes through, and it shuts | 5.2 s |

A boss that comes out of something (`"hidden": true` on `comes`) is nowhere to be seen before: it waits under the floor (`Battle.hides`). `StagePlayer`, `SceneCue.Comes` and
the clock of `stage/Held` treat it as any other that walks in.

## A fight is won
Three sizes (`wins`), and those of a size are taken in turn (`Options.won`: how many the run has won), so that no two running end alike. The interface's crest (`world/Moment`)
falls in the upper third as the scene begins and stands 2.5 s; the scenes' shots (`band ...`) keep every face and everything that matters **below 44 % of the picture**.

| Size | He sees | Length |
|---|---|---|
| A fight, 1 | The band before the lens. Their standard drives itself into the ground between them, its cloth drops open, light goes up behind it, all four lift what they carry | 1.45 s |
| A fight, 2 | The weapon of whoever felled the last of them, as tall as they are, falls out of the sky and stands in the ground; that hero cheers first, then the others | 1.45 s |
| A fight, 3 | A golden die as high as their knees falls, jumps twice, rolls and lies: a twenty | 1.6 s |
| A mini boss | What it leaves (fist, rose, heart, claws) comes down beside them with a jolt, then the standard; the eye goes a little round them | 3 s |
| A land's boss | The same, larger, slower, with a great light; the eye goes round them to the end | 5 s |

On the road he is his own again as the scene ends (`Options.walks`): the crest stands on over his walking, the friends cheer on for a second, and **what was won bursts up
where the last of them lay and flies to the band**, coin by coin (`stage/Spoils`, `world/SpoilsCue`).

## Beaten: 3.4 s
Time runs slowly, the light sinks to dusk. Over each who lies there their stone burns on. The band's standard shivers, leans, and goes down in the grass. "Carried back" stands over it. On the road it goes on where they
were carried to, last night's fire or the gate: the fire leaps up, the others are **on one knee round it**, each one's stone over them; from 1.5 s on, half a second apart, the
stones go up and open, and they get up. It keeps him from nothing: when he walks on they rise and come.

## On the road (no scenes of a fight: `world/Between`, `Grows`, `Fallen`)
| When | He sees |
|---|---|
| A land begins | Its gate stands shut before the band, twice as tall as they are (timber and leaves; sandstone, bronze and red cloth; old stone, ice and burning signs), the band's die on its leaves. As the land's name falls (0.9 s) it swings open, the land's own morning shines through and thins, and the road lies free. The band's new things are shown before it; the map unrolls after |
| Night falls | As he comes within thirty blocks of the camp its lamps come on one after another, on ahead of him to the fire, small lights going round each; as he reaches the fire it leaps as high as a man. When the camp is broken they go out one after another |
| A level | As its crest lands a ring of light in their own colour runs up each of the band, one after another, signs turning round it; he goes on walking |
| A spell evolves | As the page closes the camera is on that hero: the element gathers in the air round them, breaks over them, and what the spell is now stands there as it will in a fight (92 of them, `pieces.json` `grows`). About 2.6 s, or a click |
| A hero falls, in a fight | When the body is down a cut stone of their colour comes up over them and turns, a ring of light on the ground: they can be found, and raised. As they stand up it rises and opens |
| The journey is won | The band before the last gate, which opens; their standard comes down among them; ten lights come up round them, one for each who walks these roads; and at 2.6 s, out of a sun in the grass, **what one of them had lost** (Barnaby's temper in its jar, Kit's compass ...): the very thing that then stands on the shelf at home, one a journey. 6 s or a click, and it all stands on behind the page. The run is written down before the scene begins |

## The Brute is full (the first time he shows Burst, after the move that filled him): 2.3 s

| s | He sees | He hears |
|---|---|---|
| 0 | The panels go, the camera glides to his belly: swollen, beating twice a second (the pose he keeps until he bursts) | The stomach's growl |
| 0.2 | ABERRANT BRUTE, "His belly is full. 2 hits stop it" (the number is the blow's own) | |
| 1.7 | The camera goes back, the panels follow; his plate says "winds up 2" and the red rims lie under everyone | |

## Their halves (Dec 24, fourth round; Claude's call): one picture each, 2.6 to 2.8 s
A boss's second act is one sign on its body: its entrance has the beginning of it, its fall takes it up. Where the rules have it strike twice a turn from there on, what comes on it strikes, beats or kicks twice as it comes.
The panels go, dusk falls, the eye glides before it (`half`, `half near`, `half back`; nobody of the band before it, its head under the upper quarter, which is the name's), its line stands large. What it wears stays till it falls
(`wears`: `boss ...` in worn.json, drawn for that boss's own box, so it grows with the body), also where a click cuts the scene short, and where the run has shown the scene before.

| Boss | In the rules from here on | He sees | It wears from then on | Its fall |
|---|---|---|---|---|
| Aberrant Brute, a third lost | twice a turn | something in his belly kicks, left, right; light bursts from the seams | the belly with light in its seams | it bursts |
| Trork Chieftain, half lost | down until each has had a turn, every hit on him critical | his crown is struck off, turns over twice and lies before him, a tusk broken | (lying there) the crown, shining | |
| ... and as he gets up | twice a turn, two dice; so do you against him | he snatches it up and jams it on; two rings of heat | the crown, crooked, one tusk short | it is struck off and rolls to the band |
| Hedera, a third lost | twice a turn | two arms of thorn break out of the ground at her shoulders and strike, one, two | both, a red rose on each, over her | her bud shuts over all of it |
| Firesteel Golem, a seventh lost | twice a turn | a plate flies from its chest, the furnace stands open and beats, one, two | the open furnace, beating | the other plates, and the heart rolls out |
| Feastmaster, two dishes stopped | he throws the goblins beside him | a silver dish over his shoulder; a goblin looks out of it, the lid comes down, somebody knocks, twice | the dish, two ears under its lid | under his own table |
| Voidtaken Bear, two fifths lost | twice a turn | its back splits, two claws of black glass come out and strike, one, two | both claws, raised | the Void takes them back; they break off on the edge |
| Void Guardian, half lost | nothing new: he is told once more what helps ("Pull the blade out and it helps you") | the crust breaks from its chest, twice, light stands in the stone | the lines of light that run to the blade | the light runs along them, one flash |
| Great Void Eye, a third lost | its tentacles wither, twice a turn | two lids open in the air beside it, behind each an eye; they look at him, one, two | both eyes, looking about | the sky's lids take all of it |

## An elite is met (Dec 24, fourth round; Claude's call)
An enemy with a word before its name shows it as the fight opens (after a boss's coming in, before a stranger is shown): a ring goes out from its feet, its word stands over it, and its sign stays on it, small, for the fight.
Armoured: two shoulder plates with a spike. Swift: wings at its heels. Regenerating: green shoots round its feet, small crosses rising. Vengeful: a ring of thorns that are red-hot at their points. Splitting: a pale mask in two halves, one at each side.

## A land is behind them (Dec 24, fourth round; Claude's call): 4 s, and nobody holds his feet
Its boss is down and everybody has picked: the gate of the next land comes up out of the road eight to ten blocks before him, where he looks, stands shut for a breath, and its leaves open on the light of the other land. The strip says "Behind you: The Waking Wood. Ahead: The Golden Reach".
He walks through it, or stands and looks; at 4.2 s at the latest he is there, where the same gate stands before him and opens. Once a land; the third land has the journey's end instead. (`Between.farewell`, pieces `Way_Reach` and `Way_Cold`.)

## Their falls (Dec 24: one of its own for each of the eight; 3.4 to 4.3 s, a click ends each)
The last blow lands (time runs at 0.4 for a sixth of a second before it and stands for 0.4 s on it), then the picture is cut to the boss alone. **The fall begins clean** (`clean`):
the ribbon, dice and numbers go, what burns or lies there, hangs or is worn is not seen, whoever struck stands in their seat again, and the lens (`fall`, `alone`) is
fitted so that nobody of the band is before it. If the boss was the last of them the won scene is cut to from the fall's last picture, with no look over the empty
field and no panels between; if its company still stands, the light, the overview and the panels come back (beats marked `last`). With motion reduced nothing shakes and time does not slow.

| Boss | He sees | What stays till the end | Length |
|---|---|---|---|
| Aberrant Brute | His belly swells once more, and again, light stands in its seams, and it bursts: all he ever swallowed comes out, blades that fly up and come down round him, a helmet, a boot, bones, and small things of the Void that run for their lives | the blades in the ground round him | 3.4 s |
| Trork Chieftain | The crown is struck from his head; it turns over in the air, comes down on its rim, rolls out of the dust to the band's feet and goes round itself like a coin, faster and lower | the crown, lying still | 3.5 s |
| Hedera | The bud of roots she came out of shuts over her once more; for a breath it stands there green and red, then it withers from its tips down, drops its petals, sags and falls to dust | one small rose | 3.7 s |
| Firesteel Golem | Its plates tremble, steam blows out between them, and they burst off it ring after ring; its heart falls out of its chest, rolls, beats twice, slower, once more | a black stone with a thread of smoke | 3.4 s |
| Feastmaster | The leg he was eating rolls out of his hand; he sways and tips over on his own table, it breaks, both ends go up beside him, the whole feast flies higher than the trees and comes down on him | his bell: it falls, rings once, rolls and is still | 3.7 s |
| Voidtaken Bear | The air tears open behind it and the black hide comes off it in strips, faster and faster; the gap shuts with a snap and its claws break off on the edge | the claws in the ground, and a brown bear, asleep; it still sleeps beside the road when he walks on | 3.5 s |
| Void Guardian, the swords in it | Violet light runs along every line it was hit on, one flash; for a long breath it stands there hollow; then it comes down, stone by stone | the heap with the sword in it, and between the stones the Eye that opens (the fight goes on) | 4.3 s |
| Great Void Eye | The lids in the sky open behind it and look at it; it is drawn in, round and round, smaller and smaller; they shut, a line of light, a point, nothing; their lashes break like glass | the sun, through where the hole was | 3.9 s |

The things of the falls are drawn by `design/render/falls6.py` (exported by `moments6.py`), one clip each, timed to the beats: a sound that belongs to a thing of a fall has its time from that thing's frames.
Each falls with sounds of its own (since the night of Dec 24; `tools/sfx_recipes7.py`, `FALLS`), three to five of them, begun by the scene at the frames in which its things move, so that a click ends
what has not begun: the belly's three swells and the burst, the crown, her cry that is shut in, the heart that beats twice, the bell that strikes the ground and rings out, a bear's breath, the wind
through the hollow giant, the sun. What all eight had in common (`falls`: a boom and a bell) is only heard where a boss has no fall of its own. The scene says a boss's last cry too (`dies`).

## An enemy he has never met (since 0.8.3): 3.8 s, two of them 7 s
*What it tells: what this one does, and what to do about it. The three lands have 28 ordinary creatures, each with a trick of its own; nobody reads 28 cards before a fight.*

| s | He sees | He hears |
|---|---|---|
| 0 | The fight has opened, the band stands ready. The panels go, the camera glides to the stranger: whole from head to foot, over the heads of those before it if it stands in the back row (`whole`) | |
| 0.25 | It gathers for its blow and holds it | Its own voice |
| 0.3 to 3.2 | At the picture's foot, where the skill bar stands, its own card comes up: its head in a ring before the red pennant it has in the turn rail, its name, "Steals a potion and runs." and a moment later "**Kill it** before it is gone.", what to do in gold. It stands whole over it. (Until 0.9.0 the game's own title, which cut the sentence short.) | |
| 3.2 | If a second kind is new too, the camera goes straight on to it; else back over the fight, and the panels follow | |

Two kinds a fight at the most (the third waits for its next fight); a click cuts each short; once for good, by the player's profile (`met`). Whoever has met the Brute or the Chieftain knows the first eight.
The lines stand in `moments.json` under `meets`, thirteen words at the most, what to do between two stars, and say what the creature's card says. What led into the fight ("You strike first. ...") waits until the last is over.

## Round every fight
| Moment | Length | He sees |
|---|---|---|
| An ordinary fight opens | 1.3 s | The dead climb out of the ground, beasts and Trorks run in from behind their places one after another; the band readies itself, each in his own way |
| Won | 3.0 s | Each of the band does his own thing (axe on the shoulder, fist to the chest, staff up); the camera comes in and goes a third of the way round them |
| Won, a boss | 5.0 s | The same without panels, nearly the whole way round |
| Lost | 3.0 s | The picture stays on the last who fell; night falls, time runs at half; the enemies raise their weapons over them. Then the light comes back, as to one who wakes: on the road you wake at last night's fire |

## The Chieftain's kneel (rules of `FOES=2`, event FALLS_TO_HIS_KNEES), 2.4 s, in place of the scene at half
| s | He sees | He hears |
|---|---|---|
| 0 | He drops to his knees (`KnockedoutLaydown`), the axe falls out of his hand; the ground cracks under them | Everything stops: no drum, no wind |
| 0.8 | TRORK CHIEFTAIN, "On his knees. Every hit is critical now" | His breath |
| 1.6 | The camera goes back over the band: it is their round | |
| then | As he rises (`KnockedoutWake`): the scene above, "He attacks twice a turn now" | |

## The Feastmaster has had enough (two of his dishes were stopped): 2.8 s
| s | He sees | He hears |
|---|---|---|
| 0 | The move that did it is over. The panels go, the light sinks, the camera is close to his face | |
| 0.3 | He roars. FEASTMASTER, "Now he throws the goblins beside him" | His own voice |
| 0.9 | The goblins beside him cower, one after another; his fist comes down and the picture jumps | The slam |
| 2 | The day comes back and the camera goes over the band; the panels follow at 2.4 | |

## The giant is freed (the swords are struck out of it): 4.6 s
| s | He sees | He hears |
|---|---|---|
| 0 | The panels go, everything slows. The camera is wide before the giant | |
| 0.3 | It rises to its height. VOID GUARDIAN, "The giant is free and fights for you" | The stone wakes |
| 1.1 | It walks over the field to the band's side (`MOVE crosses`, 2.4 s), the ground shaking at each of four steps, and turns round | Four steps, louder each time |
| 3.2 | The band raises its weapons with it; then the Eye that sat in its chest comes up on the far side | |
| 3.5 | The day comes back; the panels at 4.2. From here it swings once a round, before the enemies move | |

A boss of a land has no rank of a boss in the rules (it is a creature like any other), so `moments.json` says which kind of scenes it has: `as` (`boss`, `mini`).
