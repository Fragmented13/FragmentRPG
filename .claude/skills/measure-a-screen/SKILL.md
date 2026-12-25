---
name: measure-a-screen
description: Use when a screen of FragmentRPG is laid out, shrunk or judged (a fight, a pick, the camp, a page), before and after the change. Counts what stands on it (share covered, words, boxes, air, letters) and holds it against the numbers of 43 other games.
---

# Measure a screen

"Too big", "too much", "too many words" are numbers. Measure the picture before a change and after it, on a whole
screen at its true size, never on one plate alone.

## The numbers to reach (Dec 25, 2026; measured on 43 turn-based games; the whole table is `swarm-2026-12-21/s7-refs/ui.md`, outside the repository)
A unit is one of 1920 by 1080. On Angel's screen it is 1.33 px.

| What | A fight at rest | With a move raised | A choice of three | The others' median |
|---|---|---|---|---|
| Screen covered | 15% | 18% | 35% | 24% (no hand of cards) |
| Middle covered (15-85% across, 15-65% down) | 5% | 5% | | 4.5% |
| Words | 12 | 25 | 45 | 17 |
| Closed boxes with an edge | 12 | 14 | 8 | 13 |
| Air: median way from a group to the nearest other | 24 units or more | 24 | 36 | 57 |
| Margin to the edge | 24 | 24 | 36 | 19 across, 14 down |
| Reading line, font | 18 units | 18 | 20 | 25 |
| Smallest letters, font | 13 | 13 | 15 | 18 |

## How
1. **Take the picture whole**: his still, or a scene of `tools/hud_proof.py` at 2480 by 1440.
2. **Grid it**: `python3 -I grid.py outdir picture.png` lays 5% lines with numbers over it.
3. **Write the boxes down**, one for each group, in percent `(left, top, right, bottom)`, in a file like `uidata.py`:
   `D = {"fight": ("party", words, numbers, boxes_with_an_edge, [(1,78,13,83), ...])}`. Count words by hand: letter
   strings only, numbers apart. A cell, a card, a pennant each count as one box if they have an edge.
4. `python3 -I cover.py uidata.py` prints share, middle, groups, words, boxes, margin.
5. `python3 -I letters.py list.txt` (a line: `/path/picture.png 0`) prints the heights of capitals in thousandths of
   the screen's height. Font in units = thousandths x 1.08 / 0.705 (Nunito Sans).
6. Put before, after and the goal into one small table. A number that got worse is said first.

## Laying out, in this order
1. List every fact on the screen with the question it answers. **Two places for one fact: delete one.**
2. Sort: what decides this turn (large, near the hand or the enemy), what he checks now and then (edge, small), what he
   asks for (only on pointing). The third kind is not on the screen.
3. **One step for all distances: 3 units** (4 whole px for him). Allowed: 3, 6, 9, 12, 24, 36, 48.
   Inside a group 3 to 9, between groups 24 or more: at least twice as far, better three times.
4. Distance before a box. A box only where the ground behind makes letters unreadable, and never a box in a box.
5. Text about a thing stands at the thing: a raised move's line above the bar, an enemy's number at the enemy.
6. Shrink frames, pictures and gaps in frames first, letters last. Fewer words, not smaller ones.
7. One thing on the screen may be large and beautiful. Choose it.

## Three quick looks
- **Squint** (shrink the picture to 200 px wide): is the first thing one sees the thing that decides?
- **Cover the letters**: is it still clear whose turn it is, who is hurt, what is coming?
- **The busiest moment**: five enemies, a boss, two ills each, the longest name. Quiet at rest is easy.
