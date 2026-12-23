# Home: the Near End (agent `home`, Dec 21, 2026; Claude's call, Angel's to overrule)

The Last Mile is where lost things go. Things, and also places: a ship, a lighthouse, a house nobody came back to.
They drift in from the dark and moor at the road's first stone. That is home. It is an island in the void, and after
every run, won or lost, it has grown by something you can see.

## 1. Five minutes at home
1. You come in **through the gate**, off the road, and see all of it at once: the fire, the golden tree behind it, the
   people, and whatever has come in since you left. (10 seconds)
2. If something moored, it is put up in front of you, lowest blocks first, in 8 seconds. Nothing to click.
3. Your band sits by the fire. Leave them, or walk up to someone else and ask them along. (30 seconds, or none)
4. You walk through the gate. The first fight is less than a minute away.

Nothing has to be collected, nothing runs down, no clock. A player who ignores all of it loses nothing but the view.

## 2. What brings him back after a run
- **What comes next is already in sight.** The next place hangs in the haze off the edge: first a shape, then nearer
  with each run, then moored. The progress bar is a ship.
- **The path.** From the fire to the gate lies one stone for every run: slate for a lost one, marble for a won one, gold
  for one walked with a burden. A lost run is a stone too.
- **The shelf.** Eleven places. A won run fills one, and the person whose thing it is changes what they do from then on.
- **The tree.** A seed somebody lost. It grows with every stage, from a sapling to 47 blocks.

## 3. What is built when
A lost run brings the next place one step nearer, a won run two (a run counts once it has seen its first camp).

| Stage | Steps in all | Reached after (4,000 simulated careers, 50 to 63% of runs won) | What moors | Seen in the blocks |
|---|---|---|---|---|
| 1 The gate and the fire | 0 | at once | | An island 40 across: the gate, the fire, a lean-to with the empty shelf, Tally's folding table, a sapling |
| 2 The ship | 2 | run 1 or 2 | A lost ship, with its ground tackle still out | She lies along the west side. Bunks below, a table on deck, new sails |
| 3 The lighthouse | 5 | run 3 or 4 | A lighthouse on its own rock | A rope bridge to it, its lamp turning at night, a jetty beside it |
| 4 The street | 10 | run 6 to 8 | Three houses, each still on the ground it stood on: sand, snow, ash | A street, a training yard, a well |
| 5 The village | 16 | run 10 to 12 | A bell tower and a market | The tree over all of it, lanterns from mast to branch to tower, water running off the edge |

After stage 5 the shelf is the last thing to fill (11 won runs).

## 4. What each part does for the next run
No part makes anybody stronger. Each gives a choice, or something to know.

| Part | What the player reads |
|---|---|
| The gate | Walk through it and a journey starts. |
| The people | Walk up to someone and ask them along. Four can walk with you. |
| The shelf | Pick whose thing you are going for. Win, and it stands here. |
| Tally's table | Take a stone in your pack: the road gets harder in one way you choose, and this run's path stone turns to gold. |
| The ship's hold | Each of the band has a chest with everything they ever brought home. They may take one thing along. |
| The lighthouse | From the top you see the next road: its three lands, and who waits at the end. Turn the lamp once to swap two lands. |
| The training yard | Fight anything you have already met. Nobody gets hurt and nothing is won. |
| The book of beasts | What a creature does, once you have beaten it. A creature that beat you writes its own page. |
| The bell | Ring it and your friends can come by. |

## 5. The ten, and what they do there
Each has a place that shows what they lost. When it is on the shelf, the place changes.

| | Where | Doing what | Once it is found |
|---|---|---|---|
| **Tally** | His folding table by the gate | Rolls against himself. "Somebody has to be at the gate when you get back." | His plate says Ned |
| **Otto** (his place) | The gate, on the left | Standing guard with nothing to guard | He stands on his own flagstone |
| **Cobb** (his patience) | The pot at the fire | Tells it to boil | He sits down while it cooks |
| **Barnaby** (his temper) | The chopping block | Says sorry to each log | The jar rattles, the wood is split in half the time |
| **Quince** (the thread) | The desk by the shelf | Starts the same page again | There is a second page |
| **Kit** (her way) | The ship's wheel; signposts that point at each other | Steers a ship that is tied up | The signs agree |
| **Hester** (an argument) | The table on deck, an empty chair across from her | Makes her point to the chair | A letter lies on the other side |
| **Yarrow** (sleep) | The top of the lighthouse | Keeps the lamp, since she is up anyway | Her bed is slept in, and the lamp has a clock |
| **Amos** (count) | The end of the jetty | Looks down the road his daughter would come | The stick has its last notch |
| **Nell** (her nerve) | The middle of the island, back to the tree | As far from every edge as one can stand | She sits on the edge |
| **Linnet** (her voice) | The bell | Writes on her slate | At night there is singing |

At stage 1 Tally, Otto, Cobb, Barnaby and Quince are there. Kit and Hester come with the ship, Yarrow and Amos with the
lighthouse, Nell with the street, Linnet with the bell. All ten can walk with you from the first run on: the home only
says where they live.

## 6. Two to four players
- Everyone has a home of their own. **You go to a friend's** and see theirs: their stones, their shelf, their ship.
- Whoever stands inside the gate when it opens walks along, four at most. Empty seats are filled from the band.
- **A run you walk together counts at everyone's home**: each lays a stone, each home's next place comes nearer, and a
  won thing stands on each player's own shelf.
- Nobody can change or take anything in a friend's home.

## 7. How it is built
- A world of its own, empty, made when you go there and thrown away when the last one leaves. Nothing in it is saved:
  it is put up again from the record of your runs, so it can never break. The record is one small file a player.
- `tools/home.py` writes the island, the pieces and the spots people stand on. What the game already has (the ship, the
  lighthouse, the houses, the tree) is fetched by its name when the place is built; only what we add is ours.
- It is late afternoon after a won run and night after a lost one: the same place, with its lamps lit.

## 8. Numbers behind it
- Runs won: 18.9 of 30 in 2,250 simulated runs of three parties (`tools/careers.py`; the model of Dec 21, noon).
- Steps at 2, 5, 10, 16: stage 5 after 10.1 runs on average at 63% won, 12.0 at 35% (4,000 careers).
- Burdens were priced with the model (`out/prices*.json`): walking with one camp an act less drops clears from 76 to 29
  in 100, so camps are not a burden to play with. The table's burdens and their prices are in `home.json`.
