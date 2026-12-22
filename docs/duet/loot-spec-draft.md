# Loot: your die is your gear

Lane `loot`, Dec 21, 2026. Stopped early at Angel's word; the last section says what is missing. Exact rules, engine rows,
stage notes and the simulated player's values are in `loot.json`. Pictures: `board_signs.png`, `board_dice.png`.
**[M]** measured in the model, **[A]** worked out from its odds, **[G]** a guess.

## In short
- Every hero throws a die of its own. Runes are cut into it over a run, and a rune does something when its number comes up.
- It never makes a hit likelier. It makes a number mean something, most of all the low ones.
- The band also finds charms (one a hero), road things (two for the band), weapons, potions and food.
- The band finds about 32 things a run, one every 4 minutes; a hero gets something of its own or shared about every 12 minutes [M on assumed minutes].

## 1. The die
| Question | Rule |
|---|---|
| Places | Ten, each two numbers side by side: 1-2, 3-4 ... 19-20. One rune a place. Ten cells read on a phone; twenty do not |
| When it wakes | On the number as it lies at the end, hit or miss. Each rune once a turn |
| **New rule** | **Every move throws the die.** A mend, a shield or a Guard needs no roll: the throw is read by the runes alone. Without it a Tank and a Healer hardly use their die. Replaces "Mending, shields and buffs: not rolled" |
| Where a rune may stand | Low runes on 3 to 8, high ones on 13 to 18, others on 3 to 18. The two ends take only a boss's heart |
| A flip | Turning a 3 into an 18 may wake the rune there, or lose the one here. The game must offer the flip for that too |
| Two dice | Only the die that counts wakes its rune (the charm Spare Eye changes that) |
| A 1 and a 20 | Still a sure miss and a sure crit. A heart cut there makes both a feast |
| Where it is cut | At the anvil, by night. One hero gives up its sleep and has three strokes, into anyone's die |
| A stroke | Cut a stone, move a rune, grind one off (it is lost), or melt two stones into one of three |
| Price | The night, no gold. Stones cost 30 at the trader |
| The same rune twice | On a second place: four numbers, still once a turn |
| How dice differ | Its body, its first rune, how often it is thrown, what is cut |

| Hero | The die | Born with | Throws a fight [M] |
|---|---|---|---|
| Tank | river stone, grey green, chipped edges | Tangle on 5-6 | 2.95 |
| Warrior | forged iron, dark, red in the cuts | Not Yet on 3-4 | 4.74 |
| Mage | blue crystal, light inside it | Open Hand on 3-4 | 2.99 |
| Healer | amber, warm, a leaf caught in it | Other Side on 5-6 | 3.06 |
| Ranger | antler, cream with brown rings | Pocket on 17-18 | 4.95 |

**What the player sees** [G]: ten cells under the hero's plate, low numbers left, the cut ones wearing their sign. On the ribbon the
die shows its number and, on a carved one, the sign over it with its line for about a second. The flip button shows both sides' signs.
At the anvil the die lies a block wide; you turn it, pick a place, and the hammer falls.

## 2. The thirty runes
### For a low number (3 to 8): the roll was poor, the rune is generous
| Rune | What it does | Who wants it | Wakes a fight |
|---|---|---|---|
| **Passed On** | The next foe rolls this number too. | Tank, Healer | 0.30 to 0.44 |
| **Other Side** | The next friend rolls its other side. | Healer, Mage | 0.36 to 0.56 |
| **Not Yet** | That one did not count: act again. | Warrior, Ranger | 0.32 to 0.49 |
| **Deep Breath** | Your Signature fills by a third. | Mage, Warrior | 0.32 to 0.51 |
| **Turncoin** | You get a flip back. | Healer, Ranger | 0.31 to 0.53 |
| **Open Hand** | Your next move costs nothing. | Mage, Healer | 0.35 to 0.64 |
| **Gone** | No foe can aim at you this round. | Mage, Healer | 0.35 to 0.51 |
| **Loose Change** | You find gold in the dirt. | Tank, Healer | 0.28 to 0.50 |
| **Dropped Torch** | You drop fire: its whole rank burns. | Tank, Warrior | 0.30 to 0.52 |
| **Tangle** | You trip, and take it down with you. | Tank, Warrior | 0.30 to 0.48 |

### For any number (3 to 18)
| Rune | What it does | Who wants it | Wakes a fight |
|---|---|---|---|
| **Chain Link** | Wakes the runes on both sides of it. | Warrior, Mage | 0.27 to 0.52 |
| **Parrot** | Does what the last rune did. | Healer, Ranger | 0.33 to 0.53 |
| **Pocket** | Keep this number. Lay it on any roll once. | Ranger, Healer | 0.50 to 0.89 |
| **Moss** | Mends you a little. Grows after each boss. | Tank, Warrior | 0.58 to 1.12 |
| **Skynail** | Lightning finds the foe with most health. | Healer, Tank | 0.35 to 0.83 |
| **Drum** | The next friend acts right away. | Healer, Mage | 0.35 to 0.78 |
| **Old Bones** | The last foe to fall strikes for you. | Warrior, Ranger | 0.35 to 0.65 |
| **Loan** | The next friend's throw reads your die too. | Healer, Mage | 0.34 to 0.70 |
| **Cold Snap** | The next foe freezes a while, and acts last. | Mage, Tank | 0.33 to 0.69 |
| **Catching** | What ails it jumps to the foe beside it. | Mage, Tank | 0.33 to 0.69 |

### For a high number (13 to 18): the roll was good, the rune is a plan
| Rune | What it does | Who wants it | Wakes a fight |
|---|---|---|---|
| **Kinstone** | Every foe of its kind feels it too. | Warrior, Ranger | 0.42 to 0.92 |
| **Forget** | It forgets the move it is showing, for good. | Tank, Healer | 0.41 to 0.83 |
| **Heavy Number** | The number itself falls on it. | Ranger, Tank | 0.37 to 0.81 |
| **Raise the Bar** | This round friends who beat it crit. | Healer, Tank | 0.40 to 0.84 |
| **Gap** | This round friends reach their back rank. | Warrior, Tank | 0.42 to 0.84 |
| **Campfire** | Your flips, steps and power come back. | Warrior, Tank | 0.39 to 0.85 |

### A boss's heart (1-2 or 19-20)
| Rune | What it does | Who wants it | Wakes a fight |
|---|---|---|---|
| **Wish** | Your Signature goes off, free. | Mage, Warrior | 0.24 to 0.41 |
| **Trapdoor** | The floor opens. It is gone for two rounds. | Tank, Healer | 0.32 to 0.42 |
| **Held Breath** | No foe acts again this round. | Healer, Warrior | 0.37 to 1.01 |
| **All Bells** | Every rune on your die wakes. | Mage, Ranger | 0.53 to 1.19 |

Wakes a fight: the lowest and highest of the five classes, 300 runs a party, five random runes on each die [M].

## 3. Three dice at the end of a run
| Die | Cut | How it plays |
|---|---|---|
| **The Mage hopes for little** | 1-2 Wish, 3-4 Open Hand, 5-6 Deep Breath, 7-8 Not Yet, 11-12 Skynail, 17-18 Kinstone, 19-20 All Bells | Everything up to 8 pays, so she keeps low rolls and saves her flips. 4.0 wakes a fight in the third land [M, 100 runs] |
| **The Healer gives it all away** | 3-4 Passed On, 5-6 Other Side, 7-8 Loan, 9-10 Drum, 11-12 Cold Snap, 13-14 Raise the Bar, 19-20 Held Breath | Her mends throw the die, so her turns move other people's. 2.1 wakes a fight [M, 100 runs] |
| **The Ranger wants it high** | 9-10 Old Bones, 11-12 Parrot, 13-14 Kinstone, 15-16 Pocket, 17-18 Heavy Number, 19-20 All Bells | Two dice, the higher kept. She pockets a 16 for the band's biggest blow. Not measured |

## 4. Trinkets
One charm a hero. A second slot would double what four heroes ask you to remember, so the walk gets a place of its own instead: the
band's belt holds **two road things**. A charm for the fight never competes with a lantern.
### Sixteen charms
| Charm | What it does | What it changes |
|---|---|---|
| **Spare Eye** | The die you set aside wakes its rune too. | Two dice are worth having even when both are good or both are bad: the Ranger's Steady, a wild foe, a Stagger on you. |
| **Fool's Cap** | On a 1 or a 2, wake any rune you like. | The worst roll becomes the one you plan for; one strong rune is worth more than three fair ones. |
| **Morning Bell** | Your first throw each fight wakes a rune. | What do you want to happen first? You cut runes for the opening, and choose the first move with care. |
| **Long Candle** | When you fall, you act once more first. | A dying hero is a last move: keep its Signature or a mend for it. |
| **Black Ribbon** | When a friend falls, you act at once. | Who wears it is who stands up for the others: a Healer with Revival, a Warrior with a full Signature. |
| **Red Cord** | What you drink, the friend beside drinks. | You drink when two are hurt, not when you are; who stands beside whom begins to matter. |
| **Dancing Shoes** | After your move you may change rank. | Strike in front, stand behind: a Warrior ends out of reach, a Ranger steps up to bait an archer. |
| **Grey Cloak** | No foe aims at you until you strike one. | Stay unseen and useful, or strike and be seen: the Healer's best friend and hardest choice. |
| **Cat Bell** | When you Guard, your die is thrown twice. | A Guard becomes a turn you choose, not one you are left with: a carved Tank waits and lets the die work. |
| **Sling** | What you throw hits both ranks. | One hero becomes the band's thrower; potions are hoarded for the big rooms. |
| **Glass Ring** (bargain) | All hits crit: yours, and those on you. | Never be hit in full: stand behind, Guard, keep sidesteps. Then nobody strikes harder. |
| **Hollow Tooth** (bargain) | Roll two, keep the lower. Both wake. | A hero that does not need to hit wakes twice as many runes: a Healer whose turns are mends, a Tank who shields. |
| **Short Wick** (bargain) | Act twice in round one. Rest in round two. | Win before the second round or be caught standing: who can end a fight early wears it. |
| **War Horn** (bargain) | You act first. They all come for you. | On a Tank it is a gift, on a Mage a dare: strike first, then live through it. |
| **Empty Cup** (bargain) | Signature ready at the start. No mana. | Your biggest move first, then Strikes until the mana comes: the opposite of a normal fight. |
| **Owl's Lid** (bargain) | The fire mends you whole. No potion does. | One hero is free every night: whose night is worth most? And by day it lives on what the Healer spares. |

### Fourteen road things
| Thing | What it does | What it changes |
|---|---|---|
| **Soft Soles** (bargain) | Walk, and none hear you. Run, and all do. | You choose where to run. In a place with sleepers you can take one thing more, if you have the patience. |
| **Trork Mask** | Trorks take you for one, till you strike. | Walk through their camp, take what you like, and choose who is struck first. Of no use against anyone else. |
| **Meat on a String** | Throw it: beasts go after it, not you. | Pull a pack off a chest, off the road, or into one heap before you strike. |
| **Hazel Fork** | It hums near hidden things. Listen. | You walk by ear: go off the path or not? It costs time in a place where time is counted. |
| **Moth Lantern** (bargain) | Hidden doors glow. Foes see you sooner. | More to find, less chance to surprise anyone. |
| **Cow Bell** | Ring it: one foe comes to look, alone. | Take a pack apart: which one is nearest when you ring, and where do you stand? |
| **Brass Spyglass** | Look at foes from afar: see their plans. | You pick the fork, the first target and who stands in front knowing the first round. |
| **Smoke Pot** | Once a day, walk past a fight. | Which of today's fights is not worth it? You must know before you are hurt. |
| **Climbing Hook** | Reach the ledges others only see. | Up for the find, or down on their heads: one throw a place. |
| **Fox Cub** | It runs ahead and digs up one thing a day. | Wait for it or go? Its yelp is the only warning there is. |
| **Thief's Key** (bargain) | Opens every lock. One in four bites back. | More chests, and each one a small wager. |
| **Torn Map** (bargain) | Shows every chest, and none of the guards. | You go straight for the best thing, and find out why it was still there. |
| **Field Hammer** | Cut one stone a day by the road. | The stone you find at noon works at dusk; the anvil is free for the night. |
| **Tinder Box** | Once a land, light a fire by day and rest. | The one rest you can place yourself: before the mini-boss, or kept for the boss's morning? |

Their walking rules lean on `ROAD.md` (noise, being seen, first strike) and wait for lane `walk` [G].

## 5. Weapons
Three a class besides the plain one. Found as one of three after a mini-boss, or on the trader's cart from the second land; the old one is sold or left.
| Weapon | For | The Strike becomes | When you want it |
|---|---|---|---|
| **Iron Sword** (plain) | Warrior | One clean cut at a foe in front. | to start with |
| **Battleaxe** | Warrior | The Strike sweeps: half to the foe beside. | their front rank is full |
| **Twin Daggers** | Warrior | Two quick stabs, each with its own die. | his die is well cut, or two foes are nearly down |
| **Long Spear** | Warrior | The Strike reaches their back rank. | an archer or a witch stands behind a front |
| **Club and Shield** (plain) | Tank | A plain blow, blunt. | to start with |
| **Great Mace** | Tank | Lands last in the round, twice as hard. | a big one is winding up, or nothing will be left of the small ones by then |
| **Tower Shield** | Tank | What the Strike does, he wears as a shield. | he is out of mana and still the one they want |
| **Trork Club** | Tank | Hits every foe that is aiming at him. | after a Taunt |
| **Wooden Staff** (plain) | Mage | A bolt at anyone. | to start with |
| **Quick Wand** | Mage | A paid spell is followed by a small bolt. | she has mana and casts every turn |
| **Spellbook** | Mage | Each Strike turns a page: fire, ice, storm. | a friend has laid the ill the next page answers |
| **Crystal Staff** | Mage | Gathers a spark a turn. A Strike looses all. | she has cast for three turns and the mana is gone |
| **Birch Staff** (plain) | Healer | A bolt of light at anyone. | to start with |
| **Friend's Wand** | Healer | Point it at a friend: their next is light. | something burns and the next friend strikes hard |
| **Hymn Book** | Healer | The Strike mends whoever that foe aims at. | one of them is after the weakest of you |
| **Bell Mace** | Healer | What the Strike does joins her next mend. | nobody is hurt yet |
| **Short Bow** (plain) | Ranger | An arrow at anyone. | to start with |
| **Crossbow** | Ranger | One bolt through two foes. Then reload. | a foe stands behind a foe, and once at the start of every fight |
| **Throwing Spear** | Ranger | It sticks. The next friend drives it in. | a friend is about to strike the same foe |
| **Throwing Knives** | Ranger | One flies before each fight begins. | one hit fells the weakest before it moves; an ambush makes it two |

Their damage beside the plain Strike is in `out/weapons.txt` [A]. Item names were read from other lanes' files, not by me in Assets.zip.

## 6. Potions and food
| Potion | What it does | When | Gold |
|---|---|---|---|
| **Red Draught** | Drink: much of your health comes back. | you are hurt and nobody can mend you | 25 |
| **Blue Draught** | Drink: your mana is full. | the big spell, now, not in two turns | 25 |
| **Firepot** (thrown) | Throw: their rank burns, and the ground too. | a full rank, or a Healer with a Smite waiting | 30 |
| **Fog Bottle** (thrown) | Throw: this round nobody can aim far. | two archers and a witch, and your Mage under half | 25 |
| **Smelling Salts** | A fallen friend sits up and is back in. | the one with the full Signature is on the ground | 40 |
| **Turning Drop** | Turn over any one die, theirs or yours. | the boss's told blow has just rolled a 19 | 30 |

| Food at the fire | What it does | When |
|---|---|---|
| **Bread** | Tomorrow fights start at half your mana. | a day of many fights |
| **Roast Meat** | Everyone gets a sidestep more tomorrow. | the mini-boss's day |
| **Berry Pie** | The first of you to fall tomorrow gets up. | the morning of a boss |
| **Mushroom Stew** | Each die dreams up a rune for one day. | when the dice have room and nothing else tempts you |
| **Hard Cheese** | Tomorrow no ill holds you past one turn. | when tomorrow's fork smells of poison, frost or ghouls |

## 7. Where it comes from
| Source | Gives |
|---|---|
| A fight | 12 gold, and one thing: a stone 55 in 100, a charm 5, a potion 22, food 5, nothing 13 |
| An elite | 24 gold, and one of three: stones and charms |
| A mini-boss | 36 gold, and one of three weapons |
| A boss | 48 gold, and two of its four hearts, for two dice, there and then |
| A place | one to three things carried out; the first is always a find |
| The trader | a stone 30, a charm 45, a road thing 35, a weapon 60, a potion 25 to 40, food 40 |

A run by these tables, 1,500 simulated roads: 20.6 fights, 460 gold; 17.2 stones, 4.0 hearts, 4.7 charms, 3.1 road things,
3.0 weapons, 14.0 potions; 6.3 runes on each die at the end. Minutes for places, forks and nights are assumed.

## 8. How a find feels [G]
1. **It drops.** The last foe falls; its stone hops out of the body and rolls like a die, sign up, in a thin column of its colour.
2. **You hear it** before you see it: one low note for a stone, a bell for a heart. Nothing else in the game makes these sounds.
3. **You pick it up** by walking over it: it turns once in the hand, its name and one line, a second and a half.
4. **You put it on.** At the anvil: three blows, red light in the cut, and the die is thrown once on the bench, landing on its new sign.
5. **It wakes the first time** in a fight a little slower and louder than ever after.

## 9. What was measured, and how far to trust it
| Claim | Number | Trust |
|---|---|---|
| The engine leaves the game alone without runes | 100 runs equal to the model's, run for run | sure |
| A rune wakes about once in two or three fights | 0.32 to 0.71 a fight, mean of four heroes, 300 runs | good |
| A run with runes found along the road | clears 69.2% without, 78.3% with the birth runes alone, 74.2% with 17 stones; 120 runs each, so 4 points of noise on each | **does not tell them apart** |
| Five runes on every die from the first fight | clears 88.3%, 300 runs | good: enemies must be retuned |
| Wakes a fight, whole band, by land | 2.4, 5.3, 8.3 | good, and **8.3 may be too many to watch** |
| What one waking is worth | cut off after the lines below | thin |

```
the band's health left with no waking: normal 69.7%, boss 56.2%
Passed On      normal  +2.6 (+-0.6)   boss  +1.7 (+-1.6)
Other Side     normal  -0.9 (+-0.6)   boss  +0.9 (+-1.5)
Not Yet        normal  +2.6 (+-0.7)   boss  +2.5 (+-1.6)
Deep Breath    normal  +0.3 (+-0.2)   boss  -0.3 (+-0.9)
Turncoin       normal  +0.1 (+-0.1)   boss  -0.0 (+-0.5)
Open Hand      normal  +0.1 (+-0.2)   boss  +1.0 (+-0.8)
```
Points of the band's health left after a fight. **Other Side reads as worth nothing in a normal fight**, and it is the Healer's birth rune:
perhaps the simulated friend spends the handed number on a plain Strike. That cause is not checked.

## 10. To build, in order
1. Every move throws; ten places on a die; the runes that use words the growth engine already has (`new_part` is null in `loot.json`).
2. Stones in the pack, the anvil's strokes in the journey, the fight's and the place's drops.
3. The strip, the ribbon's sign, and a flip offered when its other side wakes a rune (`Flips.worth`).
4. The new words: hand, keep, wake, lend, free, forget, banish, hurry, ghost, three stances. Then the hearts.
5. Weapons, then charms, then road things once places can be walked. Potions and food with the camp.

## 11. What could go wrong
- Too much at once in the third land. Cure: cap the band's wakes shown in full, or fewer stones.
- Runes lift the band; enemies need one retune after all of growth is in.
- Loops: held by "once a turn"; Pocket woke itself in my first build and is barred from it now.
- A lone player decides for four heroes: that is why stones are cut three a night, not one after every fight.

## Where I stopped, what is next
1. **Finish `worth`** (`python3 tools/loot_sim.py worth 260`): only the runes printed above are measured. Then tune the rest; their strengths are guesses.
2. **Find out why Other Side is worth nothing**, or give the Healer another birth rune.
3. **Rerun `real` with 600 runs or more** to say how far enemies must be retuned, and decide on 8.3 wakes a fight.
4. **Check for ideas used twice** against `cards/<class>.json`: none existed when I looked.
5. **Look at the boards again**: four signs were recut and the dice board drawn without my looking at them.
6. **Finish the study table** to fifteen games (pages are in `study/`; wiki.gg and Fandom refused).
7. Fit the road things to lane `walk`'s report.
