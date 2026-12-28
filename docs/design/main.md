# Turn-based RPG mod: design doc

2026-11-29 · @Fragment

A turn-based dungeon RPG played with Hytale's own creatures. Seventeen of its systems start from code you already have, and the turn engine is the one large piece that is new.

How a turn looks and moves, and how each piece is built: Motion, VFX and GUI

A draft of the core after your step back of Dec 10, with a d20, two ranks and rests that cost: The d20 draft

## The game in short

You step out of Hytale's world into a dungeon: a ladder of stages fought in turns against Hytale's own creatures. Your party of four is your hero, your friends' heroes and the creatures you recruit as allies. Between fights you stop at a camp or meet an event on the road, instead of opening menus. It plays solo or in co-op.

| Pillar | What it means |
| --- | --- |
| Hytale is the RPG | Its creatures are the enemies and the allies, its world is the stage, its gear matters |
| Readable turns | Every enemy shows its next move a turn ahead. Nothing tests reflexes |
| In the world, not in menus | The shop, the classes and the events are places you walk up to |
| Forever progress | How you play unlocks classes, and every character you play keeps earning mastery |
| Quality before count | A generator drafts units from the whole catalog, and only the ones you approve ship |

It is not creature collecting, not grid tactics, and not a real-time overhaul of the whole world.

## Decisions so far

Forty-two are your calls, and Difficulty you left to me. Presentation is your priority of Nov 29 and Interface look your pick of the same night; the rows after them come from your first play sessions in the game, the same day, Effects is your call of Dec 4, and seven are still proposals from before Dec 22: two from the first play sessions, three of Dec 4 on classes and picks and two of Dec 21 (picks for allies; heroes and enemies first). The last two rows are Claude’s calls of Dec 22. Core rules is the d20 draft of Dec 10, whose simulated rules you took on Dec 11, and Art after the game is your call of Dec 12, and the tifteen rows after it are of Dec 21 and 22. The Status column is a dropdown, so change it as you decide.

| Topic | Decision | Status |
| --- | --- | --- |
| Shape | A ladder of stages inside step-in dungeons, with new enemies and events as you climb and bosses at milestones | Decided |
| Run length | Long runs: more battles, from mini-boss to boss to boss, so a hero has time to grow and the whole team can be geared | Decided |
| Combat | Pure turn-based: no timed blocks or dodges | Decided |
| Battle screen | In the spirit of Grimwilds, with floating commands like your second reference. No grid | Decided |
| Roster | Any Hytale creature can be an enemy or an ally. It is not a collecting game. A new unit you earn unlocks for future runs, and recruiting by exploring is skipped for now | Decided |
| Party | Four seats. Each player picks a class, then allies fill the other seats, and you choose their actions. One press repeats a member's last order | Decided |
| Unit generator | A generator drafts each creature from its stats and family. Nothing ships until you approve it | Decided |
| Families | Bonuses for those who want to play that way. A mixed party is never punished | Decided |
| Ally power | No point costs. Allies grow through the mastery they earn (your "evolve") | Decided |
| Classes | Professions with branches, opened by what you do: 10 Speed opens Ninja, a boss killed with a fire spell opens Flame Mage. Open from the start: warrior, mage, healer, tank and maybe a few more | Decided |
| Level-ups | Each level-up is a choice among skills, evolutions, traits and passives. Skills do not come only from items | Decided |
| Resource | Mana, for now | Decided |
| Focus | Not on the bar. It comes back as something stronger that you earn at a level-up | Decided |
| Reading the fight | Enemies show their next move a turn ahead. Co-op turns run on a timer | Decided |
| Menus | Few full screens. The shop and the class menu are places in a camp, as in the camp test | Decided |
| Stats | Six attributes feeding about twenty stats, scaling as you level | Decided |
| Gear | More than three slots. A spell book is an item, not a slot. Several pieces drop, and you decide what to keep. A run starts with no gear and no items unless mastery unlocked some, and most of it comes from fights and the shop | Decided |
| Gold | Earned and spent inside one run | Decided |
| Between fights | A camp after most stages and an event on the road after the others: gold won or lost, experience and more. Health potions are bought at camp, so a party without a healer can still mend | Decided |
| Content | Gear (weapons, armor, spells), shops, random events, set pieces and world events | Decided |
| Losing | A checkpoint at the mid-boss. Fail twice and the run is over | Decided |
| Code | A new plugin in its own repository, kept apart from the others | Decided |
| What resets | A new run resets almost everything. Each character you use banks experience at the end of the run and keeps it as mastery: higher starting attributes, an added passive, a new starting skill, an evolution unlocked, a piece of starting gear. Unlocked classes and units also stay | Decided |
| Difficulty | The base game is set for a player who makes mistakes: one who slips on one turn in ten clears about two runs in three. Harder tiers sit above it. Going without a healer is not tuned to a number: it costs about as much as that slip | Decided |
| Presentation | Animation, effects and the interface carry top importance. One fight is finished before the game grows wider (P3), to the bar of your reference pictures and of the turn-based games praised most for their look and sound. You said on Nov 29 that P3 may take longer than a normal step. The gap and the plan are in the P3 tab | Decided |
| Interface look | Look A, Hewn: dark iron and gold cut in block steps (stepped corners, square badges, square-ended bars, serif titles). You picked it on Nov 29 over D, Hytale's own navy style, with both laid over frames of your own game: "A is better, still could use some work but it works". It keeps the Hytale style: blocks in the world, and on the screen art at the game's own densities (64 px a block for characters, 32 for blocks), never 8 or 16 bit: your note on its second pass. Its seventh pass (Nov 30: the hero's mark is the mage's cap alone, as you asked, and every move icon is painted again) you took the same evening: "a lot better, works for now", good to go into the game. It has stood in the game since Nov 30 (plugin 0.1.4): the turn rail, the party's and the enemies' plates, the skill bar, its card and the ribbon, with each creature's head from the game's own picture in the turn order. Both takes of the cap are kept, the painted one (A, the mark in the fight's interface) and the block model (B): "they can serve different purposes, so save both" | Decided |
| Dash | A unit that runs at its target takes 0.50 s for about 4 blocks (15 ticks): your pick in the game on Nov 29, after 5, 10 and 15 ticks side by side | Decided |
| Hit tint | A unit that is hit is tinted for 0.27 s (8 ticks): your pick in the game on Nov 29 | Decided |
| Enemy deaths | An enemy dies Hytale's own death, let go a tick before it dies: your lean in the game on Nov 29. It drops none of Hytale's loot; a fight's rewards come from the run | Decided |
| Effects | What has a body and stands on the ground is built in blocks, and a hit's effect is a model too, not a flat particle: its drawings lie on quads so that they glow, with a flash behind the target and blocks that fly and land. Until Dec 5 a hit also lit the target and the ground; shown a night fight in which a Maul's light turned the whole enemy line red, you said "no lamp", so a hit glows and lights nothing. The same day you set its size ("sizes can be normal probably just for special enemies would it change": one size on every ordinary creature, larger only on a mini-boss or a boss) and asked that a Bite look like a bite ("either claws or a bite would be better": the bite was drawn as a trial, and you took it the same afternoon, "its good, think thats good enough for the art, lets work on the next thing": a wolf's Bite is a bite since 0.1.20, and the art of a hit is settled for now). The next thing is how a hit feels: four weights, proposed and built the same day (Motion tab, A hit by weight). Your calls in the game on Dec 4, each seen beside the flat version: the flat ice spikes "really dont match with 2dness with the 3dness", the block ones are "really good", and the ice impact and the claw swipe as models "seems good" for hit effects from here on. The drawings stay painted flipbooks at the game's own densities. Which of the two block spikes (lit as the world is lit, or making their own light) is still open. P3 tab, rule 9 | Decided |
| Plates | A unit's plate is nameplate text over it: boxes placed from the camera cannot follow the units, since the server knows neither the client's field of view nor its window (check 4) | Proposed |
| Hand-off | An enemy's hand-off shortens from 1.00 to 0.66 s, so its move stays 2.5 s with the slower dash | Proposed |
| Class mechanics | Each class has one small meter of its own on its plate, fed by its skills and bent by its traits. Mana stays the only resource. First drafts: the mage's Weave and the warrior's Momentum, to be tested in the rules model before anything is drawn. Classes and picks, part 1 | Proposed |
| Pick ranks and tags | A trait can be taken up to three times in a run, each rank stronger. Every pick carries a tag, the picks offered lean toward the tags you hold, and a pick can lead to another that mastery or a feat opens. Classes and picks, part 2 | Proposed |
| Class card and book | Mastery is counted in levels: a point a level to spend, and set levels that open new picks. A class card at the class's banner in the camp shows it, and a book at the campfire lists every pick you have found, with your record. Classes and picks, parts 3 and 4 | Proposed |
| Core rules | A d20 rolled by whoever acts, a front and a back rank, camps that cost a food, doors between stages, and a style for each class. Drafted on Dec 10 after your step back toward "more DND", at your "Go ahead". Played three times on paper. Its core, your three calls on it and the first slice (class powers, creature tricks) were put through the simulator the same day, sidesteps and a first reaction for each class on Dec 11, and they tune to today's target. You took what the model plays as the game's rules on Dec 11 ("Go ahead"): the die, ranks, the rolled order, rests and doors, class powers, creature tricks, sidesteps and reactions. Styles went through the simulator on Dec 13, and you took them with four calls that evening: the Berserker struck with two dice only while hurt, the Ice Mage's 13 to 15 also chill, each blow on the Juggernaut an Armour, and a deed's event that asks, with "Not now". The model plays them since; the rest of the draft is not simulated and stays a proposal. Since the same day the Java rules match the model roll for roll, and since Dec 12 the d20 fight and a whole run stand in the game; styles are in the Java rules and the game since 0.1.50 (Dec 13). It touches Shape, Between fights and Stats above. The d20 draft tab | Decided |
| Art after the game | The game is built whole first, with basic models done quickly; the art pass comes after (your words of Dec 12: "less art and more just trying to have the game done then we can fill in the design/art", "basic models for now just done quickly"). A new thing gets a basic model or drawing in one quick pass and must still read in the game: who acted, the die, hit or miss. What is built stays. The layout (the columns) and the controls (clickable moves, keys) are not art and are done properly. The Motion tab's bar becomes the art pass's bar, and the P3 tab's art steps wait for it. Later, agents may draw the art in batches: many drawings, one build, one look in the game. | Decided |
| Look before rules | What exists is made to look good first: creatures’ motion, hits, statuses on bodies, boss moments, the interface and sound, one look at a time, each seen in your game before the next. Balancing waits. At 16:02 the same day you brought the upgrades forward and left the order to Claude (“do what you think would be best/fun no need to ask me”), so the cards are reworked alongside the look. The rules are reworked afterwards (your words of Dec 21, 15:20 Central: “we should focus less on combat and Game Balance, Asymmetric Balance, etc.”, “we got something right now lets try and make it look good and then come back and fix up all of that”). Parked with them: the Skald, the run’s economy and traits. | Decided |
| The art pass covers everything | Every part of the game gets its look before anything new is added: spells and evolutions, what a body wears, the ground, the enemies’ blows, the interface, the heroes, camp and places, sounds, and the moments between fights. It reaches your game as one large build. Your words of Dec 23: “try to do the art pass for everything” (21:12 Central) and “The entire art pass for everything? … Like I said to do?” (22:57). | Decided |
| No small percentages | An upgrade that only raises a number by a small percentage goes (your words of Dec 21, of the card that reads “Fire spells do 10% more”: “seems like its just a waste”; “i really dont like really like small % increases, and that goes for like almost upgrade i saw”). Today 18 of the 50 cards open with a percentage, and 14 of those are a plain bump of 4% to 20% with three ranks each. Evolutions stay the grand design. What replaces the plain cards is not designed yet; your pattern for it, at 16:02: “it could be +1 fireball or bigger fireball, or fire spreads, more aoe damage, longer lasting fire tick damage”, with an evolution taking each a step further. The cards are redesigned on that pattern in the d20 tab’s last section (Claude’s call at your word), and not built yet. | Decided |
| Picks for allies | At a level-up only heroes are offered cards; an ally grows with its level and nothing is chosen for it. You noticed it on Dec 21 (“i also saw level ups but you didnt choose upgrades for your allies?”). Read as: allies should get picks of their own. Not designed; it belongs to the rules pass, after the look. | Proposed |
| More than fights | A run today is one fight after another and nothing else (your words of Dec 21, 16:02 Central: “I feel like we have battle --> battle but nothing else”). You want what Grimwilds did, “and more and better”: free movement at camp, and some levels or areas walked freely too (“I think I eventually want to do that thing grimwilds did with at camp you have free movement and also some ‘levels/areas’ you also have free movement”). Not designed yet: the next sessions study it and propose. | Decided |
| Heroes and enemies first | The allies are set aside for now, and the work goes into the enemies and the heroes, the classes (your words of Dec 21: “another thing could be forgetting the ‘allies’ for now and just working on the enemies and ‘heros’(classes)”). You said “could be” and left the choice open; Claude takes it as the working rule from Dec 21. The allies stay in the game as they are, and get no new art, cards or picks until you say. | Proposed |
| Large checks | A test in your game covers a whole group at once, never one animation or one effect (your words of Dec 21: “we shouldn’t test one animation or something and instead test a whole group”). Work is gathered into one build and one filmed session; the looks of the art pass are grouped, not shown one by one. | Decided |
| Quality over the engine’s defaults | Where Hytale’s own pieces hold the quality back, we add or change what it takes (your words of Dec 21, 16:06: “for hytale if you gotta add some stuff change some things go ahead what ever makes it better quality”). The game’s own creatures, clips and effects are a start, not a limit. | Decided |
| Evolutions for every spell | Every spell gets two or three evolutions, and cards and evolutions must make sense and differ from each other (your words of Dec 21, 16:30 Central: “For cards just make sure they make sense and are different from each other and also i was thinking maybe 2-3 evolutions per spell”; “be different be innovated in all areas”). Claude’s call on how: after each mini-boss and boss a hero evolves one of its spells into one of three forms, one form a spell for the run, and cards sit on top of whatever the spell has become. | Decided |
| Claude leads | Claude may change or remove any rule of the game when something better replaces it, without asking (your words of Dec 21, 16:35 Central: “if you think you could make it better by changing a rule, removing a rule go ahead your in charge now. you can change things even now if you think you could come up with a better idea dont worry”). Each such change is written down as Claude’s call with its date, and stays yours to overrule. | Decided |
| More areas of work | Beside the cards, the time between fights, enemies and heroes, and the look, Claude adds areas of its own (your words of Dec 21, 16:39 Central: “do more if you want, i could only think of those right now, but you go ahead and do more categories if you can think of them”). Added the same day: loot and dice, the band’s story, a home between runs, sound and music, the first ten minutes, boss moments. | Decided |
| Plain descriptions | The interface is worked on now, and what a move, a card or an evolution does is written plainly (your words of Dec 21, 21:20 Central: “i dont like how you wrote the descriptions, for me it seems to little or too much. not enough explain or over complicating”). Read as: the first sentence says what it does with its real number, a second explains it, and a made-up word is explained where it stands. No formulas, percentages or riddles. All 332 texts were rewritten that night. | Decided |
| A young band that has just met | The heroes are young, the women more attractive, some of the men in their thirties, and they meet for the first time as a run begins, which is why they start at level 1: fate brings them together, in older times (your words of Dec 21, 21:41 Central: “i was thinking more of the heros kind of just meeting each other for the first time hense they start lvl 1 ... the opportunity was right and fate led them together”). Built as ten people of 22 to 34, two a class, strangers at the gate on one morning. | Decided |
| Fairer hits, flat ground, a wider road | After the first run on foot (your words of Dec 22, 08:04 Central): the map is “great visualy”, the path “could be a few blocks wider”, places with fights and events “could be more flat”, and fights are “pretty hard”: “i did taunt and my guy was killed in 3 hits”, and the archer kept shooting the Mage and the Healer, who died “in like 2 shots”. Measured the same morning: one arrow took 77% of a Mage’s full health in the first land. Read as: a plain blow takes a third of a Mage or less and an eighth of a Tank, nobody falls from full health in one round, enemies live longer instead, and no enemy aims at the same hero twice running. | Decided |
| How hard a journey is | Claude’s call of Dec 22, yours to overrule. The size of a hit comes first: a plain blow takes 28 to 33% of the Mage and 13 to 16% of the Tank, nobody falls from full health in one round, and fights begin short and grow: about 3 rounds on the first day, 4 to 5 later, 6 or 7 for a boss since Dec 23. With today’s enemies every band of four finishes the three lands in the simulator, which makes almost no mistakes, so a person loses more often. The new enemies of the three lands (36 creatures with tricks of their own) are harder: 85 to 88% of 2,000 simulated journeys a band. Since 0.8.3 (Dec 23) they are the game’s own enemies, with blows 35% softer until you type /rpg rules hard on: a simulated player who wastes three turns in ten then wins 99 of 100 journeys, one who wastes half of them 86. /rpg rules foes off brings today’s enemies back. | Proposed |
| One journey, three lands | Claude’s call of Dec 22, yours to overrule. A journey is walked from the gate to the last boss: The Waking Wood, The Golden Reach and The Standing Cold, ten stops and three nights in each. Between the fights stand events, a trader, shrines, and places you walk into. Each land has a camp of its own to walk about in. A robot walked it on the real server on Dec 22; nobody has seen it in the game yet. | Proposed |
| Five places to walk into | Claude’s call of Dec 22, yours to overrule, from your words of Dec 21: free movement in some areas was “real great, and more and better”. Creep through the Sleeping Camp, climb the Watch Ruin, dig in the Old Seam. New: the Singing Stones sing a tune and you walk it back over five plates, one note longer each time; the second wrong note wakes the dead. The Lantern Fox runs ahead and digs up gifts if you keep up; the last lies in a den of wolves. A journey shows each once before any comes again. | Proposed |
| Home between journeys | Claude’s call of Dec 22, yours to overrule. A journey ends, won or lost, on an island of your own, and the next begins at its gate. Your band sits at the fire and talks. Every run brings something nearer: a ship, a lighthouse, a street, a village. A won run brings one of eleven lost things home to its owner. It makes nobody stronger and nothing has to be collected. | Proposed |
| Somebody stands there | Claude’s call of Dec 22, yours to overrule. The events were words alone. Now ten people and seven kinds of creature stand at them, look up as you come and do something about your answer. Tally, who keeps the road and the count, sits at every camp. Pockets, the trader, sells what others have lost. | Proposed |
| Fewer words | What a move, a card or a thing does is said in at most 60 letters, the number first. The longer sentence waits behind a right click, and nothing is written that a picture already shows (your words of Dec 25, 11:43 Central: “there still feels like theres to much words, like for one; on a good roll stagger ... thats just one example”). Where it differs from “Plain descriptions”, this one holds. | Decided |
| Nobody talks unasked | The band says nothing by itself, in a fight or on the road (your words of Dec 25, 11:43 Central: “I dont really like the allies talking”). Claude reads it so that a friend you walk up to at the camp may still answer with one line. | Decided |
| A smaller, calmer interface | Everything on the screen is 30% smaller, and each fact stands in one place (your words of Dec 25, 11:43 Central: “think the ui is too big maybe like 30% smaller”; “the enemies have all this clutter above their names”). Over an enemy stand only a small picture with its number and a thin line for its health. The chance to hit shows for the enemy under the pointer. | Decided |
| Attribute points | You place them yourself, hero by hero, as they level up (your words of Dec 25, 11:52 Central: “Didn’t we talk about having the people level up their natural stats? Like giving plus 1 strength to the warrior/ attribute points?”). It was decided early (Stats, Level-ups) and never built: up to 0.9.0 the points went in by themselves. How many there are and what a full attribute gives is Claude’s call of Dec 25. | Decided |
| A base of operations | Home becomes a base you walk through, where everything is: the heroes’ stats and moves, upgrades, and more (your words of Dec 25, 11:52 Central: “I was thinking maybe building a base of operations and their we could have everything; stats, upgrades, heros ability/stats/ and more, and lot more you can think of. Like other games”). It replaces the part of “Home between journeys” that says it makes nobody stronger and nothing has to be collected. | Decided |
| Card pictures with texture | The pictures on the spell cards are made anew (your words of Dec 25, 11:52 Central: “the art for the spell cards think they are not good enough like too little texture in a way”). | Decided |
| Treasure after a fight | Claude’s call of Dec 25, yours to overrule, after your words (“the rewards are to empty like 25 gold and one bread doesnt feel like enough maybe other things?”). A won fight leaves a chest. Its gold flies to you, and three things rise out of it: weapons, charms, bottles, and relics after a boss. The band takes one. It also holds timber, stone and crystals that go home and build the base. | Proposed |

## A run, start to finish

A run is one long adventure in three acts. Every act has the same rhythm: a camp follows six of its nine stages, an event on the road follows the other three, and it ends at a boss.

| Act | Stages, as a first draft | Levels | Ends with | A mage by then, for example |
| --- | --- | --- | --- | --- |
| 1 | 9, with a mini-boss at stage 5 | 1 to 5 | A boss | Fireball, Frost Bolt, then Explosion |
| 2 | 9, with a mini-boss at stage 5 | 6 to 10 | A boss | Lava Wave and Earth Armor |
| 3 | 9, with a mini-boss at stage 5 | 11 to 15 | The final boss | Black Hole |

| After stage | You reach | There |
| --- | --- | --- |
| 1, 3 and 7 | An event on the road | A choice: gold won or lost, experience, a find, a spring. Nobody rests |
| 2, 4, 6 and 8 | A camp | Rest, the trader, and a level-up to choose |
| 5, the mini-boss | A camp | Rest, the trader, and a checkpoint |
| 9, the boss | A camp | Rest, the trader, a checkpoint and a level-up |

That is 27 stages with 17 camps and 9 events between them, and the order of the spells is yours: every level-up offers three picks. The simulator puts a full run at about 2 hours 20 minutes, so the run saves after every stage and can be played over several sessions.

[diagram: see the design doc]

You enter at a gate, pick your class and party, then go from fight to stop to fight until the last boss. Every mini-boss and boss you beat is a checkpoint. After a first loss you restart from the last one. A second loss ends the run. You keep your unlocks and the mastery your characters earned.

## Difficulty

The base game is set for a player who makes mistakes, and harder tiers sit above it for the one who rarely does. The table gives full runs cleared by four heroes with a healer.

| The player | Base game | Tier 2 | Tier 4 |
| --- | --- | --- | --- |
| Slips on 1 turn in 5, a newcomer | 24% | 4% | 0% |
| Slips on 1 turn in 10 | 68% | 35% | 11% |
| Never slips | 89% | 72% | 42% |

A slip is a turn spent on a plain Strike in place of the best move. Each tier adds 3% to every enemy's damage. Mastery works the other way: it makes the base game easier the more you play, which is what lifts a newcomer. Going without a healer costs about as much as slipping on one turn in ten, so it needs no number of its own. The rules tab has the same table without a healer.

## Combat rules

A fight is rounds of single actions in Speed order. Everything below is a first draft for the simulator to tune, not a final number.

The rules with exact numbers, as simulated: Rules v0

Proposed on Dec 10, and simulated in its core the same day: a d20 rolled by whoever acts, a rolled order and two ranks would replace the Order, Targets and Hit and damage rows below. Until then this table stands: The d20 draft

| Rule | First draft |
| --- | --- |
| Order | Every unit acts once a round, fastest first. Speed sets the order, and Initiative adds to it in round 1 |
| Your turn | One action: Strike, a skill, Guard, or the Signature once it is charged. Each of your party members takes its own turn, and you choose its action |
| Repeat | One press gives a party member the same order on the same target as its last turn. A wrong repeat is the player's own doing |
| Mana | A fight starts with a quarter of your Mana, and Flow comes back at the start of each of your turns. Skills cost more than Flow brings, so a big one is saved up for |
| Strike | Free: a light hit that brings one more Flow. It is how you build up to a skill |
| Guard | Take less damage until your next turn, draw more Threat and gain one more Flow |
| Signature | The class's big move, on its own key. Its charge fills as you act and get hit, and it fires at 100% |
| Potion | A quick sip: 40% of your health back without using your turn, at most one a turn |
| Intent | Each enemy shows its next action and its target one turn ahead |
| Targets | Enemies choose by Threat. There are no rows and no tiles |
| Hit and damage | A hit lands unless the target's Evasion makes it miss. Power or Magic times the skill, less Guard or Ward after Pierce, decides the damage |
| Co-op timer | 30 seconds a turn, as a setting. On a time-out the hero Guards |
| End | You win when every enemy is down and lose when the whole party is down |

Health, mana and signature charge can sit on Hytale's own Health, Mana and Signature Energy stats. Lane enemies already keep their health there and take damage through the game's own damage system.

**Keywords** are the shared language between kits: one unit applies a keyword and another pays off on it. The first four are the forge's four elements. Each already has an effect in the game, and its damage uses Hytale's own damage cause, so the coloured number and the armour resistances follow.

| Keyword | Element | Proposed meaning in a turn-based fight | In the forge today |
| --- | --- | --- | --- |
| Burn | Fire | Damage at the start of the target's turn | Hytale's `Burn` |
| Chill | Ice | Lower Speed, so it acts later, and weaker hits | Hytale's frost chill, 60% speed |
| Stagger | Earth | Loses its next action | `Forge_Earth_Staggered` |
| Buffet | Wind | Off balance: hits on it ignore part of its Guard and Ward | `Forge_Wind_Buffeted` |

The forge's top tier already does 10 to 15% more damage to a target under its own effect. That is the pattern for skills: setup, then payoff.

## Units

One unit definition serves both sides: a creature is the same unit as an ally and as an enemy.

| Kind | What it is | Its kit |
| --- | --- | --- |
| Hero | A player's character | Class skills, gear and talents |
| Ally | A creature in a party seat, commanded by its owner | Its family's skills plus one of its own |
| Enemy | The same creature on the other side | The same kit, played by the intent rules |

**The generator drafts, you approve.**

1. It reads each creature's role and model from the game's own files: health, damage, size, family and which clips the model has.
2. It drafts a unit: stats, a tier, a family kit and a cost for the ladder's budget.
3. A draft ships only once you approve it. A creature with no attack, hurt or death clip is flagged, not shipped.

The Horde pack is this job done by hand for 16 creatures: Zombie, Ghoul, three Aberrants, two Skeletons, seven Trorks, Wolf and Grizzly Bear. Each is one role wearing a vanilla model, with a health and a cost. `/pvz models --find` already searches every loaded model, effect and role id.

**Elites** keep the lane engine's five affixes, reworded for turns.

| Affix | In the lane engine today | Proposed for turns |
| --- | --- | --- |
| Armoured | 1.75 times the health | The same |
| Swift | Walks 1.5 times as fast | More Speed |
| Regenerating | Heals 2% a second after 2 s unhurt | Heals at the start of its turn if nothing hit it last round |
| Vengeful | On death, hurts plants within a tile for 300 | On death, hits whoever killed it |
| Splitting | On death, two copies at 40% health | The same |

**Mastery replaces point costs.** Every ally starts close to the others in power. Using it in runs earns its mastery, which raises its starting stats and opens its own skill and its evolution. A dragon is gated by when you can recruit it, not by a price. Tier still makes some difference, which you said is fine.

**Families** give a small bonus for two or more of a kind in the party. A mixed party loses nothing.

## Progression

A run grows a hero from one skill to a full kit, and then it resets. What stays is each character's mastery, along with the classes and units you unlocked.

| Layer | What it holds | Lasts |
| --- | --- | --- |
| The run | Level, attribute points, the skills, evolutions and traits you picked, gear and gold | One run |
| Mastery, one track per character | The experience that character banked at the end of each run, and what you spent it on | Forever |
| Unlocks | Classes and their branches, units, feats and bests | Forever |

Feats done in any run open the unlocks: 10 Speed opens Ninja, and a boss killed with a fire spell opens Flame Mage.

**Mastery is the forever track.** At the end of a run, every character you used banks experience: your hero's class and each party member. You spend it on that character.

| Mastery buys | Example |
| --- | --- |
| Higher starting attributes | The mage begins a run with more Mind |
| An added passive | Burn lasts one more turn, from the first stage |
| A new starting skill | Begin with Frost Bolt beside Fireball |
| An evolution unlocked | Fireball can now grow into Explosion during a run |
| Starting gear or items | Begin the run with a worn staff, or with a potion in the bag. Without it a run starts with nothing |

Three proposals to keep it healthy. Keep the attribute part small and capped, so act 1 stays a fight and a new friend can play beside a veteran. Add harder tiers of a run for mastered characters. Pay mastery on a lost run too, by how far it got.

**A level-up is a choice.** At the campfire you are offered three picks from your class's pool, with attribute points on top.

| Pick | What it is | A mage's example |
| --- | --- | --- |
| Skill | A new action on the bar, which holds Strike and up to five skills | Frost Bolt, Earth Armor |
| Evolution | A skill you have takes its next form | Fireball grows into Explosion |
| Trait | A passive that changes how the kit plays | Burning targets take more from your next spell. Or Focus: you begin each fight at half mana |

**Focus comes back here, as a trait.** You asked for a stronger version to earn. As a button it failed the test twice: a Focus worth three Flows of mana and 40 Signature charge, then four and 60, was pressed on 3% and then 9% of a mage's turns and cleared no more runs. As a passive it earns its place. Starting every fight at half mana, not a quarter, was worth 7 to 10 points of clear rate when the whole party had it.

A level-up follows stages 2, 4, 6 and 8 of every act and each act's boss: five levels an act, and level 15 at the last boss. A full run gives fourteen picks: enough to go from one Fireball to Explosion, Lava Wave, Black Hole, Frost Bolt and Earth Armor.

Allies level with the party. Proposed: their stats rise on their own and each gets a pick at a few set levels, so camp stays quick.

**Each attribute raises two stats**, as in the hero menu mockup.

| Attribute | Raises |
| --- | --- |
| Might | Power, Crit Power |
| Mind | Magic, Potency |
| Agility | Speed, Evasion |
| Vitality | Health, Guard |
| Spirit | Mana, Ward |
| Luck | Crit Chance, loot |

| Group | Stats |
| --- | --- |
| Offense | Power, Magic, Accuracy, Crit Chance, Crit Power, Pierce |
| Tempo | Speed, Initiative, Mana, Flow, Signature charge |
| Defense | Health, Guard, Ward, Evasion, Resolve |
| Support | Potency, Mending, Threat, element bonuses |

Nine entries no attribute raises, such as Accuracy, Pierce, Flow and Resolve, come from gear, talents and class. That is what makes two heroes of one class differ.

**What never runs out**

- Depth: an endless ladder and a daily run, with your best saved. The lane engine already has both.
- Feats: the list grows with every creature family and boss added, and a feat can add skills and traits to a class's pool.
- Mastery: one track for every class and every creature you play.

Two lessons from your fishing game shape this. Its review found a water's whole page filling in about an hour, so the pace gets a simulator before any content is written. Its rank never stores points and works them out from what you did, so a retune reaches every player at once. Use the same rule here.

## Classes and picks: a proposal

Proposed on Dec 4 and not decided: each class gets a mechanic of its own, a trait can be taken in three ranks and carries a tag, mastery is counted in levels on a class card, and a book at the campfire records every pick you find. You sent four more Grimwilds pictures that day (three class cards and its book of boons) and asked whether a system like it would work with ours. It does, because it is the finished form of what Progression above already decides: its boons are our level-up picks, and its class level is our mastery. It is milestone 4's work, after the one fight is finished (P3). Only the shape is taken: its names, numbers, words and look stay its own.

On Dec 10 you put styles in place of evolving forms: a Mage becomes a Fire or an Ice Mage, a Warrior a Berserker or a Crusader. In the draft of that day a style takes the meter's place, so part 1 below is kept as the record. Parts 2 to 4 are untouched: The d20 draft

| Their pictures show | We have | The proposal |
| --- | --- | --- |
| A class card: role, weapon, main attribute, one line on how the class wins | Classes opened by feats, six attributes, no card | A card for each class, at its banner in the camp |
| A mechanic of the class's own that its skills and passives feed | Keywords and pay-offs that every class shares, and the Signature | One small meter a class, on its plate |
| Every skill from the first fight | One skill at the start, the rest picked during the run | No change: a run that grows a hero is your call |
| A class level that opens passives | Mastery: banked experience, spent on a list | Mastery counted in levels: a point a level, and set levels that open new picks |
| Boons in three ranks, each with a tag | Traits, taken once | A trait in ranks I to III, and a tag on every pick |
| A boon that leads to a stronger one at a class level | Evolutions for skills, and feats that add picks to a pool | The same for traits, opened by mastery or a feat |
| A book of every boon: found, taken, best rank | Unlocks, feats and bests, with nowhere to read them | A book at the campfire |
| A second kind of card that makes a run harder | Harder tiers: 3% more enemy damage a tier | Perhaps a tier made of burdens you choose. An idea, not drafted |

**1. One mechanic a class.** Today a mage and a warrior differ by their skills and their numbers, and both play the same loop: lay a keyword, then pay it off. Each class would get one small meter of three pips on its plate, fed by its skills and bent by its traits. It is not a second resource to spend: mana stays the only one, and the Signature stays as it is. Two first drafts, under working names:

| Class | Meter | Rises when | Gives | Falls when |
| --- | --- | --- | --- | --- |
| Mage | Weave | You cast a spell of another element than your last one | Potency for each thread, so keywords land more often | You cast the same element twice running |
| Warrior | Momentum | A blow of yours lands | Power for each, and at three a Heavy Blow that cannot miss | A turn passes in which you do not attack |

Weave asks a mage to use the whole bar, which is what a run builds for it. Momentum makes Guard a real price, and an enemy's shown move is what you weigh it against. This is the part most likely to be wrong, so it is drafted to be tested, not to be drawn.

**2. Ranks, tags and what a pick leads to.**

- A trait can be taken up to three times in a run, each rank a step stronger. A skill and an evolution are taken once, as now.
- Every pick carries one or two tags from a short list: the four keywords, Shield, Mana, Crit, Signature, Guard and the class's meter. A build is read by its tags.
- The three picks offered at a level-up lean toward the tags you hold. A run has fourteen picks and a full bar takes five of them, so nine are left for traits: three traits at their third rank, or nine at their first. Without the lean a third rank would be luck. How far the offers lean is a number for the simulator.
- A pick can lead to another: a trait that changes a rule and not a number, added to the pool for good when your mastery of the class reaches a level or a feat is done. Until then the book shows it as a locked line under the pick it follows.

**3. Mastery in levels, on a class card.** Mastery stays what you decided: every character banks experience when a run ends and keeps it. It would be counted in levels, worked out from what was banked, as the fishing rank is. Each level gives one point to spend on the list Progression has (starting attributes, a passive, a starting skill, an evolution, starting gear), and set levels open the picks that others lead to. The class card shows the class's role, weapon and main attribute, its meter in one line, its level and what the next one opens, and its skills and passives. It is the screen that Spending mastery, under Still to design, asks for, and it stands at the class's banner in the camp.

**4. The book.** A place at the campfire, named by you ("the journal" until then). It lists every pick you have been offered, class by class: its ranks, its tags, what it leads to, what opens it, and your record with it (times taken, best rank). A count for each class says how much of its pool you have found.

**Not taken**

- Every skill from the first fight.
- Its size: the book in your picture counts over four hundred boons. Quality before count is a pillar here, so the first pool for the mage and the warrior is as small as fourteen picks a run can keep interesting.
- A bonus for a smaller party: our four seats are always filled.
- Its names, numbers, words and look. Ours is Hewn.

**Before any of it is built**

1. The rules model gets the pool, the ranks, the tags, the offer rule and both meters, and its player picks by a stated rule.
2. A pick that is never taken, or always taken, is changed or cut. A third rank has to be reachable by a player who builds toward it and rare for one who does not.
3. A meter has to be read in one glance at the plate. If it slows a turn, it goes.
4. Every pick needs its picture in the kit's manner before it ships: content does not run ahead of its look.

## Items, camp and events

Gear fills six slots and comes with choices, the camp is where you decide and spend, and an event is a data file a stage can draw.

| Piece | Design | Starts from |
| --- | --- | --- |
| Gear slots | Six for a hero: weapon, shield, head, chest, hands and legs. The last five are Hytale's own slots, so what you find shows on your character. A run starts with none of it. Three simpler slots for an ally: attack, defense and a charm (proposed) | Hytale's own inventory. Your plugins only touch the hotbar so far |
| Loot | A fight drops several pieces. You decide who wears what, and sell the rest to the trader | New |
| Spell books | An item you find or buy. Reading one at camp teaches its skill | New |
| Gold | Earned and spent inside one run | New |
| Gear quality | Hytale's own quality scale, plus elements in three tiers | The forge: grades up to Mythic, element tiers, bonuses written into the item |
| Crafted gear | Later: a Legendary or better weapon is forged, not bought | The forge already opens when such a blade is crafted at a bench |
| Camp trader | Walk to the counter, look at a ware, press F. Prices sit on the wares | The fishmonger: an NPC whose F prompt opens a stall |
| Campfire | Rest heals the party in full, and the level-up is chosen here. A camp follows six of an act's nine stages | New |
| Events on the road | After stages 1, 3 and 7 of an act there is no camp. An event meets you with a choice in it. Nobody rests on the road, so the party drinks what it carries | New. Data files, like the lane engine's levels |
| Class banners | Show your classes and what opens the next one | New. The feat check is plain rules |
| Potions | A quick sip that heals 40% of your health and does not use your turn. Bought from the trader: up to three a camp, five held. The test's parties drink about 45 in a run | New |
| Set pieces | Scripted stages, and bosses with phases | The fishing game's two boss fights |
| World events | Timed events in the open world that open special dungeons | Blood Moon nights and the Leviathan Storm: forced weather, a warning ahead, a forecast |

An event is a short scene with a choice in it. Six kinds, as a first draft:

| Event | Example | What it can bring |
| --- | --- | --- |
| Windfall | A broken cart on the road | Gold |
| Toll | The toll keeper at a bridge | Pay gold to pass, or fight him for a reward |
| Wager | A stranger's game of chance | Double your stake, or lose it |
| Lesson | A wandering master | Experience toward the next level |
| Cache | A chest off the path | A potion or a piece of gear |
| Spring | Clear water in the rocks | 30% of the party's health |

The test counts only the last two, each as one event in five. Gold and experience are not in the model yet.

Hytale gives every character four armor slots and a separate shield slot ([G-Portal's armor guide](https://www.g-portal.com/wiki/en/hytale-armor/)). With about 27 stages and several drops a fight, there is room to gear all four party members.

Co-op loot is per player. Your boss fights already work this way: every fighter lands their own catch.

## Look and controls

A battle is played with the mouse in the world: the camera pulls back, the cursor appears, and you click a unit to target it.

| Element | How it works | Starts from |
| --- | --- | --- |
| Battle camera | A server camera glides between the overview, the acting unit and its target, with a jolt on heavy hits | The forge's camera: glides, cursor, hover and roll jolts |
| Targeting | Hover lights a unit, a tip card names what a click will do, and a click confirms | The forge's hover highlight and tip card |
| Skill bar | Your hotbar becomes the skill bar. Number keys pick a skill and a click on a target casts it. Your own items come back after the run | The lane engine's seed packets and hotbar guard |
| Guard, Signature, Potion | On hotbar keys 7, 8 and 9 at first. Floating buttons beside the hero come later, as clickable props | The forge's clickable props |
| Turn strip, timer, hero panel | Flat HUD panels that never take the mouse. Their motion is sprite sheets the client plays | The forge's tracker and ledger HUDs |
| Unit plates | First version: name, health and affixes as nameplate text, and intent as a billboard over the head. Art plates are a later test | Elite nameplates, and the fishing game's tells |
| Damage numbers | Hytale's own, coloured by element, because damage goes through the game's damage system | The forge's element hits |
| Hytale's HUD | Hidden for the fight and put back after | The forge's bench close-up |
| Camp | First person and free to walk, with F prompts on the trader, the fire, the banners and the gate | The fishmonger's F prompt |
| Event | A short scene on the road. Someone speaks, the choices float beside the party with what each costs or pays, and you look at one and press F | The fishmonger's F prompt and the forge's clickable props |

Two limits shape all of it. Live text has only the game's two fonts, so display words are baked into textures and numbers are digit textures. A value the server moves changes 15 to 20 times a second, so anything smooth is a client-side sprite or a model clip.

Six boards are on the [screen mockups canvas](https://claude.ai/artifact/LTePTHeQssoDujg7nDznRP): one turn of a battle [played in motion](https://claude.ai/artifact/LTePTHeQssoDujg7nDznRP#artboard-BattleMotion), and five stills drawn in a block world (battle, event on the road, camp, level-up and hero menu). They are the look to follow, and their labels use the numbers of the rules tab. The battle still and the motion board share one picture and one formation. The two flat first drafts sit below them. How each piece moves and how it is built: Motion, VFX and GUI

The camp without its labels, by firelight. From the left: the trader's stall with its wares, the campfire, three class banners, and the gate to the next stage with the toll keeper beside it.

## Feel, pace and art

A turn should take about ten seconds to choose and three to watch. The test counts about 540 party actions and 310 enemy actions in a full run, so each second saved on an action is about 14 minutes saved on a run.

| Lever | What it does | Worth, from the test |
| --- | --- | --- |
| Short actions | One action plays in 3 seconds or less: wind-up, hit, number, done. A kill or a Signature may take 4 | Enemy turns at 2.5 seconds instead of 3.5 save about 5 minutes a run |
| Repeat, decided | One press gives a party member the same order on the same target as its last turn | About one order in nine is a repeat, which saves about 6 minutes a run. My earlier 40 minutes was the ceiling, if every ally turn took one press |
| Plan ahead in co-op | Choose while the others act. Your choice fires on your turn if it is still possible | Hero turns at 6 seconds instead of 10 would take about 37 minutes off a four-player run |
| Events, not camps | After three stages of every act an event takes the camp's place | 9 of the 26 stops take about 30 seconds instead of 90 |
| Fast mode | A setting that halves every wait, for a player who knows the act | Not measured |

**The camera has four beats an action**, and never more than two moves.

1. While you choose: the overview, held still.
2. As a unit winds up: a push toward it.
3. During travel: a glide to the targets, with a jolt on every hit and a larger one on a crit or a kill. A cut is kept for a Signature and a boss's second phase.
4. Back to the overview before the next choice.

The forge's camera already glides and jolts, so this is choreography, not new code. The Motion tab times every beat.

**Colour belongs to the element.** Orange is fire and Burn, blue is ice and Chill, earth is amber and brown as the forge's earth hits already are, and wind is proposed as white and pale teal. Gold is the interface's own: whose turn it is, what you picked, a passive. Each keyword keeps one colour, one icon and one sound on the plate, on the skill's card, on the model and in the damage number. Colour is never the only sign.

**The screens follow five rules**, as the mockups are drawn.

- Flat dark panels with a hard edge. No blur and no gradients.
- One gold button on a screen: the thing to do next.
- The world speaks first, the rule your fishing game's tells follow: a plate over a unit, a ring under the one acting, a price on a ware. The HUD repeats only what you need at a glance.
- Nothing covers the unit that is acting or its target.
- A choice shows before and after: the evolution card puts Fireball beside Explosion, each with its number.

## Reuse map

Seventeen of the RPG's systems start from code you already have. It lives in three plugins and their asset tools: the [lane engine](https://github.com/Fragmented13/FragmentHytaleModding/tree/forge/v0.4-crafting/lane-engine), the [forge](https://github.com/Fragmented13/FragmentHytaleModding/tree/forge/v0.4-crafting/forge) and the [fishing plugin](https://github.com/Fragmented13/fragment-fishing/tree/main/fishplugin).

The State column uses three words. **Played**: your notes record it working in the real game. **Installed**: it is in an installed build, and I found no note of it being watched. **Built**: written and checked, never run in the real game.

| RPG system | Starts from | State | What changes |
| --- | --- | --- | --- |
| Run, lobby and co-op join | Lane engine: `Session`, `Lobby`, `LaneEnginePlugin` | Played solo. Co-op is built | A lawn becomes a battle stage. Today it runs one session per world |
| Stage ladder and unlocks | Lane engine: `Adventure`, `LevelDef`, `Progress`, the level select and end pages | Played | Levels become dungeon stages. Rewards become loot and experience |
| Endless, daily and elites | Lane engine: `EndlessGen`, `Affixes` | Played, unit tested | The wave budget becomes an encounter budget |
| A unit that acts only on command | Lane engine: `AbilityRunner` freezes the NPC, moves it and plays its clips | Played | This becomes the stage's main job. Your notes flag two rough edges: a frozen NPC that dies without its death clip, and stutter while it is moved |
| Any creature as a unit | Lane engine: the `Model` key, the Horde pack, `/pvz models` | Played. The pack holds 16 creatures | Needs the generator, and a clip map for each model |
| Skill bar on the hotbar | Lane engine: the hotbar swap in `Session`, `Hotbars`, `PlayerGuard` | Played | Seed packets become skills. The stash grows from the hotbar to the whole inventory |
| Battle camera, clicks and hover | Forge: `ForgeCamera`, the mouse events in `ForgePlugin`, `ForgeScene`. Lane engine: `TopDown` | Played | One camera for a whole fight, not for a bench |
| HUD panels, notes and numbers | Forge: `ForgeTrackerHud`, `ForgeLedgerHud`, `ForgeTip`, `ForgeHintCard`. Lane engine: `PvZHud`. Fishing: `ui/Glyphs` | Played | New layouts: the turn strip and the hero panel |
| Content as data packs | Lane engine: `PackData`, `Text`, `DataFilesTest` | Played | New files: units, skills, stages, events |
| Bosses | Fishing: `boss/WyrmFight` (data-run phases, health per fighter) and `boss/KingFight` (run wholly by the plugin) | Wyrm: Played. King: Installed | Attacks become turn actions with intent |
| Saves | Fishing: `data/Ledger` (whole-file writes, one IO thread, versioned migrations). Lane engine: `Progress` | Played | New records: each character's mastery, your unlocks, and the run in progress |
| Shop NPC | Fishing: `npc/Fishmonger`, `ui/ShopPage` | Played | The stall becomes a counter in camp |
| Gear and elements | Forge: `ForgeElements`, `ForgeDamageHook`, `ForgeCraftHook`. Fishing: `fishing/Tackle` | Forge: Played. Tackle box: Installed | Gear feeds the stat table |
| World events | Fishing: `event/BloodMoon`, `event/LeviathanStorm`, each with a plain `Rules` class | Installed | An event opens a dungeon |
| Long-game pace | Fishing: `rank/RankRules`, `Pity`, `Meter`, `Rewards` | Installed | New tables, same method |
| Checks and version safety | Fishing: `tools/check` (1,281 passing lines at 0.45.0), `Compat`, `Quiet`, `FishConfig`. JUnit in the lane engine (62 tests) and the forge (68) | Running | Wired in from the first day |
| Models, clips, sounds and FX | `fishlab`'s generators and validators. `tools/placeholders` and `tools/mc2hytale` | In use for 138 species and 41 plants | New art only for hero gear, camp props and UI |

## New to build

The turn engine is the largest piece with no starting point, and it needs no game to write or to test. Skill pools are the largest content job.

| New piece | What it is | Size | How it is checked |
| --- | --- | --- | --- |
| Turn engine | Order, actions, mana, damage, keywords and the end of a fight, as plain classes | Large | Unit tests, and a simulator that plays thousands of fights |
| Intent rules | How an enemy picks its next action and target | Medium | The same simulator |
| Skill pools | About 18 picks a class as a first guess: skills, evolutions and traits, each with a clip and an effect | Large, and it grows with every class | The simulator for balance, the real game for looks |
| Unit generator | Reads the game's roles and models, writes drafts, keeps your approvals | Medium | A report per creature: stats, kit, missing clips |
| Clip map | Which clip each model plays to attack, cast, get hit and die | Medium | Against each model's own clip list |
| Battle stage | Where units stand, the camera's shots, plates and intent marks | Large | Only in the real game |
| Progression rules | Level-up picks, attributes to stats, feats, mastery | Medium | Unit tests and a pace simulator |
| Run save | The party's run saved after every stage, so a long run survives quitting | Medium | Unit tests: save, load, compare |
| Gear in Hytale's slots | Reads a hero's shield and armor, tracks the weapon, and stashes the player's own items for the run | Medium | The inventory calls checked with javap first. Open point: how a hero holds a weapon while the hotbar shows skills |
| Camp | The counter, campfire, banners, gate and event spot as props with F prompts | Medium | Only in the real game |
| Events and gold | The stops on the road: a scene, a choice and an outcome in gold, experience, items or health. Rewards and prices as data | Medium | Unit tests for the outcomes, and a gold simulator beside the fight one. The scene only in the real game |
| Party | Who is in the run, whose turn it is, the timer, leaving and rejoining. Hytale has no party API | Medium | Unit tests for the rules, then two players |
| Dungeon spaces | One arena per party, or an instance per run | Unknown | A test boot. Your notes name the instance calls and had not tried them |

**One rule keeps it stable.** Rules live in plain classes with no world in them, as `EndlessGen`, `Affixes`, `ForgeRules`, `RankRules` and `StormRules` already do. The world classes only play out what the rules decided, so a new skill cannot break the camera.

**Where the code lives (your call).** A new plugin beside the other three, started by copying the classes it needs from the lane engine. Leave the three working plugins untouched. A shared library can come later, once the RPG shows which pieces are truly common.

## Engine limits to design around

Every limit here comes from your own notes, where you found it by building. None of them blocks the design.

| Limit | What it means for the RPG |
| --- | --- |
| Everything runs on the server. Players install nothing, and the pack downloads when they join | Keep the pack lean. The fishing jar is 27.8 MB |
| A `.ui` file the client cannot parse refuses the join. Element ids are letters and digits only | Few `.ui` files, and the lint runs on every build |
| All packs share one UI texture atlas of about 67 megapixels, and Hytale's menus use about 17.5. Overflow drops images at random | Give the RPG a texture budget. The first seed book used 65.9 and broke 302 images; the shipped one uses 9.7 |
| Live text has two fonts | Display words are baked into textures. Numbers are digit textures |
| A value the server moves changes 15 to 20 times a second | Smooth motion is a client-side sprite or a model clip |
| A click reaches the server only while a server camera shows the cursor | A battle always runs under the battle camera |
| No click arrives while the cursor is over an intangible entity, and a click lands on the hit box | Every clickable unit and prop stays tangible, with a click box that fits it |
| A HUD never takes the mouse and a page always does. Hytale's toasts land at the bottom right | Battle uses HUDs and clicks in the world. Pages are for camp. Keep the bottom right clear |
| NPCs are saved with their chunk | Battle units are marked as not saved. A fight does not survive a reload today |
| An NPC's sensors do not detect a Creative player by default | Test F prompts in Adventure mode |
| There is no party API, in 0.7.5 or in Update 8's third pre-release | The party is our own service |
| Update 8 calls `.ui` pages legacy, beside a new UI still marked as in development | Keep screens few and thin, and expect one port |
| Update 8 removes `World.scheduleAfter` | The lane engine and the forge never call it, though I found no Update 8 check for either. The fishing plugin's `Compat` shows how to run one jar on both versions |
| Instances are named in your notes and used in none of the three plugins | Milestone 2 needs a test boot before dungeons depend on them |
| Your plugins read and write only the hotbar so far | Gear in the shield and armor slots needs its inventory calls checked with javap before milestone 3 |

## Build order

Nine milestones, each one playable, with the new work kept to a few pieces a step.

| # | Milestone | You can play | Reuses | New |
| --- | --- | --- | --- | --- |
| 0 | Rules on paper | A simulator plays thousands of fights and whole runs. Done as a reference model, in the Rules v0 tab. The Java rules are built and play the same fights, draw for draw (Nov 29) | The check and simulator setup | Turn engine, intent rules |
| 1 | One fight | Your hero and an ally against three creatures, in the world | Units on command, the `Model` key, camera and clicks, hotbar skills, HUD panels | Battle stage, the clip map for those creatures |
| 1b | The same fight, finished | A mage and a bear against three creatures, with Strike, Fireball, Frost Bolt, Lava Wave and Guard, each with its clips, effects, sounds, camera and panels in motion. You play it before anything wider is built | The forge's camera, particles and panels, the fishing plugin's ground marks, the asset generators | The eight checks of the Motion tab, the first effect and sound assets, unit plates |
| 2 | An act | Nine stages with a mini-boss and a boss, rewards, elites, and a run that saves after every stage | Ladder and unlocks, the budget, affixes, saves | Encounter tables, the dungeon space, run save |
| 3 | The camp | Trader, campfire and gate, with events on the road between. Loot drops, gold and potions, and gear in Hytale's own slots | Shop NPC, forge gear | Camp props, loot tables, gear slots, gold |
| 4 | Your hero | Level-up picks at the campfire for a mage and a warrior, mastery banked at the end of a run, and the first class opened by a feat | The rank's method, saves with migrations | Progression rules, two skill pools |
| 5 | The catalog | A first set of approved creatures on both sides, each with its mastery track | The Horde pack, `/pvz models` | Generator and approval tool |
| 6 | Friends | Two to four players, the turn timer, leaving and rejoining | The lobby | Party service |
| 7 | The long game | All three acts, the healer and the tank, random events, endless and daily runs, a world event | Both boss fights, endless and daily, the Blood Moon pattern | Event files, boss intents, more skill pools |

Every milestone ends the same way: the validation boot, then a play session in the real game. Your fishing review counted 14 versions that had never been booted, and each one made a failure harder to trace.

Co-op is the least proven part of your code: it is built in the lane engine and has never been played. Put two players into one fight right after milestone 1, as a test, even though the party service comes at 6.

## Still to design

Ten things this doc does not cover yet. None of them blocks milestones 0 to 2.

- [ ] **Encounter shapes.** Every test fight is three or four enemies of one strength. In a side test, a swarm of six weak enemies was won 89% of the time against 99% for the usual line, in 4.1 rounds against 5.4, and the warrior's Cleave rose from 15% of his turns to 22%. Shapes to write: a swarm, a pair of elites, a guarded healer, an ambush.
- [ ] **A boss for each act.** The test fights one boss three times. Each act's boss needs its own shown moves and its own second phase.
- [ ] **The first ten minutes.** One idea a fight: a shown move and Strike, then a skill and mana, then the first camp and pick, then Guard against a heavy hit.
- [ ] **Sound.** A sound for each keyword, three weights of hit, a turn chime, a level-up sting, and music for camp, fight and a boss's second phase. Your fishlab's sound generator is the place to start.
- [ ] **Spending mastery.** The screen where a character's banked experience is spent is not drawn. Proposed on Dec 4: the class card (Classes and picks, part 3).
- [ ] **Co-op edges.** A player who leaves mid-run, one who is away, and joining a run in progress.
- [ ] **Harder tiers.** Their first rule is in: each tier adds 3% to enemy damage. Still to decide: what opens a tier, and whether it changes more than damage. One idea, not drafted: a tier made of burdens you choose (Classes and picks, the table's last row).
- [ ] **A name.** The Opus prompt calls the plugin FragmentRPG as a placeholder.

- [ ] **Gold.** The test has no gold in it yet. A party drinks about 45 potions a run, so a potion's price against a fight's reward decides how much healing a party can afford, and how much a healer is worth.
- [ ] **Mending in every class.** Four heroes without a healer clear 31% of runs against 66% with one. Each class's pool needs a way to mend or shield itself, and a party without a healer needs a way to get a fallen member up.

## Open questions for you

You answered twelve, and six are still open: the run's size, what gear and picks allies get, and four on classes and picks. The d20 draft's own questions are all answered in that tab.

- [x] **Losing.** Retry the stage, restart at the mid-boss checkpoint, or lose the dungeon?   One mid boss check point fail twice run over
- [x] **Recruit turns.** Does a recruit take its own turn in the order, or act on its owner's turn? Recruit? As in getting new unit? Then for that it u locks for future runs. Recruit as in your party member? That's you choosing what to do for them
- [x] **Party size.** Four seats by default, with the setting going up to six? Yea that seems fine
- [x] **Gold.** Does it carry between runs, or is it earned and spent inside one run? One run .
- [x] **Starting classes.** Which classes are open from the first run, before any feat? Basic ones like warrior, mage, healer, tank, and maybe a few others.
- [x] **Where the code lives.** A new plugin copied from the lane engine's skeleton, or a shared library first? Think new plugin I wouldn't want everything mixed together
- [x] **What waits.** Which of your other projects pauses while milestones 0 and 1 are built? What do you mean? Just working on this rpg thing for now

New, from your last message:

- [x] **What resets.** Does a new run start your hero at level 1 with one skill, keeping only what you unlocked? The doc is written that way. Answered: yes. Everything resets except each character's mastery.
- [ ] **Run size.** Three acts of about nine stages each, about 2 hours 20 minutes in all by the simulator and saved after every stage: is that the right size?
- [ ] **Allies.** Do allies get the lighter gear and level-ups described above, or the same six slots and picks as a hero?

From the quality pass and the healer test of Nov 29:

- [x] **Repeat.** You chose to command every party member. May one press repeat a member's last order? Answered: yes, and a wrong repeat is the player's own doing.
- [x] **What v0.1 changed.** Answered: Focus stays off the bar and comes back as a pick, an event takes the camp's place after some stages, and battle length stays as it is.
- [x] **Without a healer.** Four heroes without one clear 31% of runs against 66% with one. How hard should that be? Answered: hard to say, because it is a matter of knowledge and skill. The skill test agrees: going without a healer costs about as much as slipping on one turn in ten.
- [x] **Who the base game is for.** Answered: you left it to me. Enemy damage came down 6 to 8%, so a player who slips on one turn in ten clears two runs in three and one who never slips about nine in ten. Harder tiers sit above.

From the Grimwilds pictures of Dec 4 (Classes and picks):

- [ ] **A mechanic for each class.** Should each class have one small meter of its own on its plate (first drafts: the mage's Weave, the warrior's Momentum), or do skills, keywords and the Signature say enough? In the d20 draft of Dec 10 a style takes the meter's place.
- [ ] **Ranks.** May a trait be taken up to three times in a run, each rank stronger, with the picks offered leaning toward the tags you hold?
- [ ] **Mastery in levels.** Should mastery be counted in levels, with a point a level to spend and set levels that open new picks, shown on a class card in the camp?
- [ ] **The book.** A place at the campfire that lists every pick you have found, with your record: do you want it, and what is it called?

## Sources

I read the documents below and the opening comments of every class the reuse map names. I did not read the fishing game's design doc, its waters design, most of its build log, or the Java method by method.

- [Lane engine manual](https://github.com/Fragmented13/FragmentHytaleModding/blob/forge/v0.4-crafting/lane-engine/README.md): what it does, what was tested in game, what is not done
- [Design-session notes](https://github.com/Fragmented13/FragmentHytaleModding/blob/forge/v0.4-crafting/docs/design-session.md): the seed book, the forge rounds, the UI facts
- [Forge plan](https://github.com/Fragmented13/FragmentHytaleModding/blob/forge/v0.4-crafting/forge/PLAN.md) and [forge elements](https://github.com/Fragmented13/FragmentHytaleModding/blob/forge/v0.4-crafting/docs/forge-elements.md)
- [Horde pack builder](https://github.com/Fragmented13/FragmentHytaleModding/blob/forge/v0.4-crafting/tools/horde/build_horde_pack.py): the 16 creatures
- [Fishing tech plan](https://github.com/Fragmented13/fragment-fishing/blob/main/fishlab/docs/fishing-tech-plan.md): UI, HUD and NPC findings, the engine-fit table
- [Fishing review, Nov 9](https://github.com/Fragmented13/fragment-fishing/blob/main/fishlab/docs/review-2026-11-09.md)
- [Fishing build log](https://github.com/Fragmented13/fragment-fishing/blob/main/fishlab/docs/fishing-build-log.md): the 0.45.0 entry, for Update 8 and the Hollow King
- [The checks' README](https://github.com/Fragmented13/fragment-fishing/blob/main/fishplugin/tools/check/README.md)
- [Engine-fit notes](https://github.com/Fragmented13/fragment-fishing/blob/main/research_notes/Hytale%20engine%20fit%20for%20big%20features/engine_fit.md): instances and parties

Outside your repos: [G-Portal's Hytale armor guide](https://www.g-portal.com/wiki/en/hytale-armor/), for the armor and shield slots.

The lane engine and forge links point at the branch `forge/v0.4-crafting`, the newest when this was written.
