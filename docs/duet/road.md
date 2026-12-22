# The road, second version (the lead's design, Dec 21, 2026)

A run is a journey on foot through three lands. By day the band walks, and what it meets it meets on the road. By night it
makes camp and has a few hours until dawn. This replaces today's string of 27 fights with a menu between them, and it removes
two rules: the rest question after every fight (camp, breather, or go on: the simulator showed it answers itself, 92% health
going into a normal fight and 11.8 food found for 11.7 camps) and the two doors.

## 1. The shape

A land (an act) is three days. A day is three stops, a night is a camp.

| Day | Stop 1 | Stop 2 | Stop 3 | Night |
|---|---|---|---|---|
| 1 | a fight, seen ahead on the road | a **fork**: two ways, three in lands 2 and 3 | a **place**, walked freely | camp |
| 2 | a fight | a fork | the **mini-boss**, then an evolution | camp |
| 3 | a place, or an **event** on the road | a fight | a fork | **the last fire**: camp in sight of the boss |
| dawn | the **boss**, then an evolution, then the way into the next land | | | |

That is ten stops a land with 4 to 7 fights, two or three places and up to one event, instead of nine fights. A whole run
has about 20 fights (27 today) and about 8 other things. Aim: the same two hours or less, a third of it not fighting.

- **A fork** is a choice you walk into. Each way shows what stands behind it by what is seen at its mouth (a banner, smoke, bones,
  a lantern, a cart's tracks) and its name on a signpost: a fight and what it pays, an elite (an affix; it carries a find), a
  place, an event, a trader's cart, a shrine. Never two of a kind.
- **A place** is a small land of its own to explore: two to four things to find, one danger, a way out. It ends in one of three
  ways: you leave with what you took; you are caught, and it becomes a fight you did not choose (they act first); or you
  strike first (you act first). Every place asks "one more, or go?".
- **An event** is a scene on the road with a roll of the d20 in sight (`rules/content/events.json`).

## 2. Meeting enemies

The next enemies stand in sight, doing something (eating, sleeping, sharpening, on watch). How you meet them decides who
begins:

| How | What it does |
|---|---|
| You walk up and they see you | as today: everyone rolls for order |
| **You strike first** (you reach them unseen, from behind or crouching, and hit one) | the band acts before them in the first round, and the one you hit starts staggered |
| **They catch you** (you wait too long in their sight, wake them, or run into a patrol) | they act before the band in the first round |

In the rules it is one word handed to the fight: `met` = `seen`, `ambush`, `caught`.

## 3. What lasts through a day

A day is one stretch: health, mana spent, flips, sidesteps and the class powers' uses are to last from dawn to the fire.
After a won fight the fallen are helped up at a quarter of their health, and that is all. Potions are for the day. The
night gives everything back except the health you do not sleep for.

## 4. The night (changed 17:00: hero by hero, not hours)

You arrive at dusk. The fire is lit: every hero mends half of what it lacks, all flips, sidesteps and power uses come back, the
fallen are up. Then **each hero does one thing until dawn**: it **sleeps** (mends all it still lacks, and wakes with one flip more
for the day) or takes **one task**, each station open to one hero a night. The question is who can afford not to sleep. The band
is seen doing it: each hero stands at its station, and the sky turns as the night goes.

| Station | The task |
|---|---|
| The pot | cook (one food): tomorrow every fight starts with half your mana instead of a quarter |
| The training post | that hero takes the next step of a card it holds |
| The anvil | that hero's first blow of each of tomorrow's fights keeps the higher of two dice (runes come here later) |
| The lookout | tomorrow's forks show all that stands behind them, and tomorrow's first enemies are met unseen |
| The edge of the light | keep watch: the road gains no die tonight |
| The fire, two heroes | talk: their bond grows; tomorrow each may turn one of the other's dice, once |

Nobody's night: the **trader** (gold), the **pack** (potions, who carries what), the **training dummy** (try a form), the **road out** (dawn).

The road gains a die each night, as now at a camp, and spends it as now: an affix on an enemy, an ambush (`caught`), all it
has left at the boss.

## 5. Losing

A lost fight: the band wakes at last night's fire with that day to walk again, as today's checkpoint. The second loss ends
the run.

## 6. Pay

Gold is the band's. A fight pays 12, an elite 24 and a find, a mini-boss 36, a boss 48; a place pays what you carry out; the
trader sells potions, food and a new draw of a card offer, later runes, trinkets and weapons. Food: a run starts with one; places,
elites and the trader give more; a mini-boss and a boss each leave one.

## 7. The first places

| Place | What you do | The question | The danger |
|---|---|---|---|
| **The Sleeping Camp** | creep among sleeping Trorks to three chests | one more chest? | each chest and every careless step is heard; at the third noise they wake |
| **The Old Seam** | an old mine; three seams glint in the walls, you have five swings of a pick | which seam, and when to stop | each swing is a d20 in sight: 5 or less and the roof answers |
| **The Watch Ruin** | climb a broken tower, block by block | the short broken way or the long one | a fall costs health; from the top you see tomorrow's road and strike first |

More are chosen from the swarm's ideas (`between/REPORT.md`).

## 8. Who builds what

- **The rules side** (agent `journey`, worktree `wt/c-road`): the model's `ROAD=2` in a module of its own (`rules/road_d20.py`), the plain Java
  `Journey` that plays it, the events in Java, saving and coming back, tests. No Hytale in it.
- **The world side** (after `walk`'s report): the land, the clearings, the camp and its stations, the walk, the followers, the places.
