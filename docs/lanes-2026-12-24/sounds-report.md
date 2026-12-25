# Lane y8: the sounds of the new looks (Dec 24, 2026)

Branch `lane/y8-sounds` at **ed5f538c**, with `join/090` (8d4ed868, version 0.9.0) merged in. Everything is synthesised by our own scripts (`tools/sfx_recipes6.py`, numpy alone); nothing recorded,
nothing of the game's. **I cannot hear: every sound was measured and looked at as a wave and a spectrum, and nobody has listened to one yet, nor was any heard in his game.**
The page for Angel: `listen.html` here (2.4 MB, one file, forty moments and a whole fight; built for a phone, looked at in a phone's size here, not on his).

## 1. What there is

- **271 new sounds** (events) and **9 old names made again**; 408 events and 588 files in all, from 170 and 314. The files are 7.2 MB, from 3.3: **the jar grows by 3.9 MB**.
- **Sound goes by what is seen.** Until now a blow sounded as its element or its weapon; now what gathers in the hand and flies is heard as the body it is, a blow as the picture it
  lands as, a gift and a mend as the picture that stands round somebody, a shield as what it is made of and how much is left of it, a wave row by row, a great move by its scenes.
  All of it is tables in `look.json` under `sounds` (casts, landings, ground, shields, pictures, worn, waves, great, pieces, goes, rim, guests), read by `world/SoundBook`, written in time by `world/SoundSheet`.
- **A gathering is whole in the moment it is let go of**, whatever the wind-up is long: a short and a long one of each, played up to 2 semitones lower or 5 higher. Over the lands' rooms and all films:
  6,891 gatherings, none more than 30 ms off.
- **The die is in the air until it lands, and what it says comes with its picture** (a 20 blazes after 45 ms, a 1 cracks after 30).
- **Nothing piles up.** A blow through a row is one blow (the second and third struck are 3 and 5 dB softer, unless struck harder), the ground breaks once, hits lie 4 dB under a great move's own strike,
  a quick wave is no louder than a slow one, what says the same as something beside it is left out (`mix.beside`). Five whole fights mixed (the ordinary one, three bosses, a mini-boss):
  the middle of the time at -31 to -34 LUFS, the loudest moment -16.7, louder than a kill (-20) for 0 to 1.6% of the time.

### What was mute before tonight

The ground under a heavy blow; the great moves' own scenes (only their element gathered); a shield that cracks down to its last plate or folds up; every wind-up of a weapon, of claws, of a bow; what evolutions and tricks put
on a body (thorns, stones, spores, mist, ash, roses, torn armour, blood, turned heads); the rim under a told blow; a body that breaks up; the stones of the map's road.

And what was one sound for many: a wave was one flight however far it ran, every gift was one cry, a mend was small or large and nothing else, every shield was the same shield, every victory the same, every evolution the same.

## 2. Every new sound

ms: how long it is; LUFS: how loud the game plays it (its loudest 0.4 s). The steps of a hit are as they were: graze -28, light -26, heavy -24, critical -22, kill -20; a contact stands at -22 here because the fight mixes it down.

**What gathers in the hand**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Gather_Fire | gathers: coals and flames | 587 | -31 |
| Gather_Fire_Long | gathers, slowly: coals and flames | 1271 | -28 |
| Gather_Ice | gathers: chips of ice | 619 | -31 |
| Gather_Storm | gathers: lightning between splinters of copper | 570 | -31 |
| Gather_Arcane | gathers: a gem in rings of marks | 703 | -31 |
| Gather_Light | gathers: petals that shut round a light | 780 | -31 |
| Gather_Light_Long | gathers, slowly: petals that shut round a light | 1404 | -28 |
| Gather_Earth | gathers: slabs the ground lets go of | 623 | -31 |
| Gather_Earth_Long | gathers, slowly: slabs the ground lets go of | 1271 | -28 |
| Gather_Void | gathers: a hole the world falls into | 833 | -31 |
| Gather_Void_Long | gathers, slowly: a hole the world falls into | 1497 | -28 |
| Gather_Mend | gathers: a sprig that grows | 731 | -32 |
| Gather_Mend_Long | gathers, slowly: a sprig that grows | 1336 | -29 |
| Gather_Dusk | gathers: a withered sprig | 791 | -31 |
| Gather_Steel | gathers: a glint along a weapon | 620 | -36 |
| Gather_Steel_Long | gathers, slowly: a glint along a weapon | 1269 | -33 |
| Gather_Dig | gathers: an animal that digs in | 591 | -34 |
| Gather_Dig_Long | gathers, slowly: an animal that digs in | 1218 | -31 |
| Gather_Arrow | gathers: a bow is drawn | 629 | -33 |
| Gather_Arrow_Long | gathers, slowly: a bow is drawn | 1231 | -31 |
| Gather_Arrow_Bone | gathers: a dead archer's bow is drawn | 570 | -32 |
| Gather_Spear_Long | gathers, slowly: a spear is drawn back | 1273 | -31 |
| Gather_Stone | gathers: a boulder is lifted | 641 | -31 |
| Gather_Bomb | gathers: a fuse burns in the hand | 552 | -31 |
| Gather_Bomb_Long | gathers, slowly: a fuse burns in the hand | 1271 | -30 |
| Gather_Web | gathers: thread is wound | 559 | -31 |
| Gather_Spores | gathers: toadstools swell | 592 | -31 |
| Gather_Song | gathers: a hand on the strings | 731 | -31 |
| Gather_Song_Long | gathers, slowly: a hand on the strings | 1377 | -29 |
| Gather_Arrow_Fire | a bow is drawn, and on it: coals and flames | 629 | -31 |
| Gather_Arrow_Ice | a bow is drawn, and on it: chips of ice | 629 | -31 |
| Gather_Arrow_Storm | a bow is drawn, and on it: lightning between splinters of copper | 629 | -31 |
| Gather_Arrow_Light | a bow is drawn, and on it: petals that shut round a light | 780 | -31 |
| Gather_Arrow_Arcane | a bow is drawn, and on it: a gem in rings of marks | 703 | -31 |
| Gather_Arrow_Earth | a bow is drawn, and on it: slabs the ground lets go of | 629 | -31 |
| Gather_Arrow_Void | a bow is drawn, and on it: a hole the world falls into | 833 | -31 |

**What flies**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Fly_Arrow_Fire | an arrow of fire goes over | 529 | -29 |
| Fly_Arrow_Ice | an arrow of ice goes over | 454 | -29 |
| Fly_Arrow_Storm | an arrow of lightning goes over | 502 | -29 |
| Fly_Arrow_Light | an arrow of light goes over | 655 | -29 |
| Fly_Arrow_Arcane | an arrow of arcane goes over | 604 | -29 |
| Fly_Arrow_Void | an arrow of void goes over | 795 | -29 |
| Fly_Arrow_Earth | an arrow of flint goes over | 671 | -29 |
| Fly_Arrow_Long | the long shaft goes over | 649 | -28 |
| Fly_Fire | a comet of coals goes over | 529 | -30 |
| Fly_Ice | a lance of ice goes over | 454 | -30 |
| Fly_Storm | a dart of lightning goes over in jumps | 502 | -30 |
| Fly_Arcane | the arcane bolt goes over | 604 | -30 |
| Fly_Light | a shaft of light goes over | 655 | -30 |
| Fly_Void | a hole goes over | 795 | -30 |
| Fly_Mend | a flower sails to a friend | 640 | -30 |
| Fly_Dusk | a withered one does | 686 | -30 |
| Fly_Arrow | an arrow leaves, and goes over | 447 | -30 |
| Fly_Arrow_Heavy | a fully drawn arrow does | 477 | -30 |
| Fly_Arrow_Bone | a crooked one does | 539 | -30 |
| Fly_Spear | a spear goes over | 649 | -30 |
| Fly_Stone | a boulder goes over | 671 | -30 |
| Fly_Bomb | a lit bomb goes over in a bow | 607 | -30 |
| Fly_Web | a net opens on its way | 585 | -30 |
| Fly_Song | notes fly | 658 | -30 |

**What a blow lands as (the contact alone: a hit mixes it down with its weight and what was hit)**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Hit_Slash light, heavy | a great sword goes through | 357, 636 | -22 |
| Hit_Great_Blade light, heavy | the executioner's cut | 636, 636 | -22 |
| Hit_Fiend light, heavy | the Fiend's sword | 513, 636 | -22 |
| Hit_Green_Blade light, heavy | the Fiend's executioner's cut | 636, 636 | -22 |
| Hit_Iron light, heavy | a mass of iron lands | 476, 807 | -22 |
| Hit_Iron_Fist light, heavy | a fist of iron lands | 476, 807 | -22 |
| Hit_Pick light, heavy | a pick's point goes in | 578, 578 | -22 |
| Hit_Lash light, heavy | a root or a tentacle cracks down | 292, 340 | -22 |
| Hit_Void_Lash light, heavy | a tentacle of the void cracks down | 513, 513 | -22 |
| Hit_Tongue light, heavy | a long wet tongue slaps down | 637, 637 | -22 |
| Hit_Web light, heavy | a net shuts | 541, 541 | -22 |
| Hit_Venom light, heavy | fangs, and what they leave | 761, 761 | -22 |
| Hit_Rot_Bite light, heavy | rotten teeth | 637, 637 | -22 |
| Hit_Rot_Fist light, heavy | a rotten fist | 637, 953 | -22 |
| Hit_Bile light, heavy | bile goes over him | 637, 953 | -22 |
| Hit_Cold_Hand light, heavy | a hand of ice closes | 577, 577 | -22 |
| Hit_Grave_Hand light, heavy | a hand of bone closes | 641, 641 | -22 |
| Hit_Numb_Claw light, heavy | claws as cold as the moon | 577, 577 | -22 |
| Hit_Void light, heavy | the air is slit and folds shut | 805, 839 | -22 |
| Hit_Void_Nip light, heavy | a small jaw of the void | 513, 513 | -22 |
| Hit_Void_Claw light, heavy | claws of the void | 513, 513 | -22 |
| Hit_Void_Club light, heavy | a club with something in it | 513, 513 | -22 |
| Hit_Void_Stomp light, heavy | a stomp that burns violet | 1087, 1132 | -22 |
| Hit_Stone light, heavy | stone lands, and its pieces come down | 1087, 1132 | -22 |
| Hit_Sand light, heavy | sand in the eyes | 417, 417 | -22 |
| Hit_Door light, heavy | a whole door | 594, 594 | -22 |
| Hit_Ram light, heavy | a hard head at a run | 708, 708 | -22 |
| Hit_Spear light, heavy | a spear goes in and stands | 958, 958 | -22 |
| Hit_Spray light, heavy | a stream of fire washes over him | 1057, 1057 | -22 |
| Hit_Blast light, heavy | a bomb of iron bursts | 1292, 1292 | -22 |
| Hit_Eruption light, heavy | it breaks out from below | 1118, 1118 | -22 |
| Hit_Thorns light, heavy | thorned vines are dragged across him | 464, 464 | -22 |
| Hit_Splat light, heavy | a goblin arrives | 1200, 1200 | -22 |
| Hit_Spores light, heavy | a puffball bursts on him | 439, 439 | -22 |

**The ground under a heavy blow**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Ground_Quake | under a heavy blow: cracks, slabs, dust | 1029 | -32 |
| Ground_Furrow | under a heavy blow: the cut runs on through the ground | 759 | -32 |
| Ground_Blaze | under a heavy blow: a ring of flames | 1008 | -32 |
| Ground_Rime | under a heavy blow: ferns of rime | 1450 | -32 |
| Ground_Void | under a heavy blow: it goes black, and shuts | 1434 | -32 |
| Ground_Bog | under a heavy blow: a sour pool | 1150 | -32 |
| Ground_Dust | under a heavy blow: a ring of dust | 718 | -32 |
| Ground_Light | under a heavy blow: plates of light | 1123 | -33 |
| Ground_Signs | under a heavy blow: a circle of signs | 1085 | -33 |
| Ground_Forks | under a heavy blow: lightning runs out | 945 | -32 |

**Where the storm lands (ice and earth were made again under their old names)**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Storm_Land_Light | the storm lands | 787 | -22 |
| Storm_Land_Heavy | the storm lands, hard | 957 | -22 |

**Waves (one row; a quick wave's rows are each softer, so that the whole is as loud as a slow one's)**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Row_Fire | a wave, step by step: a row of flames | 487 | -29 |
| Row_Ice | a wave, step by step: a row of spikes | 346 | -29 |
| Row_Earth | a wave, step by step: a row of slabs | 535 | -29 |
| Row_Storm | a wave, step by step: it strikes the ground | 421 | -29 |
| Row_Arcane | a wave, step by step: a round of marks | 514 | -29 |
| Row_Light | a wave, step by step: a flower of light | 634 | -29 |
| Row_Void | a wave, step by step: the ground tears | 636 | -29 |
| Row_Spores | a wave, step by step: a puffball | 439 | -29 |
| Row_Arrows | a wave, step by step: arrows stand in the ground | 355 | -29 |
| Whirls | whirls of wind run through them | 1253 | -28 |
| Wave_Blast | the heart of an explosion | 1507 | -24 |
| Wave_Hole | a hole over the middle of them | 1835 | -25 |

**The great moves of the big ones**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Great_Rift_Gathers | Earthsplitter gathers | 2000 | -27 |
| Great_Rift_Strikes | Earthsplitter strikes | 2246 | -20 |
| Great_Bile_Gathers | the Burst gathers | 1812 | -27 |
| Great_Bile_Strikes | the Burst strikes | 1810 | -20 |
| Great_Roots_Gathers | the Shriek gathers | 1845 | -27 |
| Great_Roots_Strikes | the Shriek strikes | 2192 | -20 |
| Great_Furnace_Gathers | Furnace Spin gathers | 1984 | -27 |
| Great_Furnace_Strikes | Furnace Spin strikes | 1878 | -20 |
| Great_Belly_Gathers | Belly Quake gathers | 1881 | -27 |
| Great_Belly_Strikes | Belly Quake strikes | 1828 | -20 |
| Great_Roar_Gathers | Rift Roar gathers | 2019 | -27 |
| Great_Roar_Strikes | Rift Roar strikes | 2363 | -20 |
| Great_Mountain_Gathers | Mountain Slam gathers | 2156 | -27 |
| Great_Mountain_Strikes | Mountain Slam strikes | 2120 | -20 |
| Great_Stare_Gathers | the Great Stare gathers | 2212 | -27 |
| Great_Stare_Strikes | the Great Stare strikes | 2213 | -20 |

**Shields**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Shield_Ward_Up | a shield of light locks round a body | 987 | -28 |
| Shield_Ward_Hit | a shield of light takes a blow | 527 | -22 |
| Shield_Ward_Cracks | a shield of light is down to its last plate | 1002 | -26 |
| Shield_Ward_Broken | a shield of light bursts | 1186 | -24 |
| Shield_Ward_Off | a shield of light folds up | 547 | -35 |
| Shield_Iron_Up | a shield of iron locks round a body | 873 | -28 |
| Shield_Iron_Hit | a shield of iron takes a blow | 540 | -22 |
| Shield_Iron_Cracks | a shield of iron is down to its last plate | 1029 | -26 |
| Shield_Iron_Broken | a shield of iron bursts | 1042 | -24 |
| Shield_Iron_Off | a shield of iron folds up | 509 | -35 |
| Shield_Rock_Up | a shield of rock locks round a body | 997 | -28 |
| Shield_Rock_Hit | a shield of rock takes a blow | 578 | -22 |
| Shield_Rock_Cracks | a shield of rock is down to its last plate | 985 | -26 |
| Shield_Rock_Broken | a shield of rock bursts | 1150 | -24 |
| Shield_Rock_Off | a shield of rock folds up | 500 | -35 |

**Mending**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Mend | leaves wind up, two buds open | 1197 | -28 |
| Mend_Great | a mend for the whole band | 1602 | -26 |
| Mend_Small | a turn's drop of health | 783 | -31 |
| Mend_Dark | a mend that is taken from somebody | 1722 | -28 |
| Mend_Light | a mend that comes as light | 1126 | -28 |
| Mend_Blood | a wound closes with what was taken | 1485 | -28 |
| Undo | the last hit is taken back | 1378 | -27 |
| Rises | one of ours stands up again | 2170 | -22 |

**What a friend gives, or he himself**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Gift_Edge | a stronger blow to come: a burning sword | 1502 | -28 |
| Gift_Shout | a cry that lifts the band | 1017 | -27 |
| Gift_Howl | a howl | 1771 | -28 |
| Gift_Fury | blood is up: great claws | 1190 | -28 |
| Gift_Swift | a move for free: wind round the feet | 1056 | -29 |
| Gift_Sidestep | a sidestep more: small wings | 997 | -31 |
| Gift_Song | a song: golden notes | 1527 | -28 |
| Gift_Chant | a chant: signs on the ground | 1899 | -28 |
| Gift_Taunt | here I am: a crest and two swords | 1019 | -27 |
| Gift_Line | the line holds: a tower of iron | 787 | -27 |
| Gift_Bastion | the fortress: four towers | 1621 | -25 |
| Gift_Sanctuary | shelter: a dome of light | 1778 | -27 |
| Gift_Die | a die is added to his next roll | 1461 | -30 |
| Gift_Keen | the better of two dice | 1532 | -30 |
| Gift_Flip | a flip is given back | 1145 | -30 |
| Gift_Mana | mana: blue drops | 1492 | -30 |
| Gift_Charge | his great move fills | 1506 | -30 |
| Gift_Aim | she has marked it | 1230 | -30 |
| Gift_Guard | a guard is set | 602 | -28 |

**What comes over a body and goes**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Frozen_On | a wall of ice shuts round it | 886 | -28 |
| Frozen_Off | the ice bursts off it | 957 | -31 |
| Thorns_On | brambles arch out of the ground | 833 | -30 |
| Thorns_Off | they draw back | 464 | -35 |
| Stones_On | stones go round him | 786 | -31 |
| Spores_On | puffballs come up | 657 | -31 |
| Spores_Off | they are gone | 471 | -36 |
| Mist_On | mist rolls round it | 1207 | -32 |
| Ash_On | ash comes down on it | 882 | -32 |
| Petals_On | roses open about it | 1043 | -32 |
| Bared | its armour is torn off | 782 | -29 |
| Bleeds | it bleeds | 594 | -32 |
| Turned | it is turned against its own | 975 | -30 |
| Cowers | it dares not | 638 | -33 |
| Rim_Tight | the rim round a told blow tightens | 218 | -36 |
| Rim_White | the rim goes white: it comes now | 517 | -28 |

**What a body breaks into**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Goes_Dust | a body breaks up to dust, and a light leaves it | 1441 | -33 |
| Goes_Bone | a body breaks up to bones, and a light leaves it | 1413 | -33 |
| Goes_Wood | a body breaks up to wood and leaves, and a light leaves it | 1405 | -33 |
| Goes_Void | a body breaks up to black glass, and a light leaves it | 1466 | -33 |
| Goes_Ember | a body breaks up to coals, and a light leaves it | 1415 | -33 |

**The die (its 20 and its 1 were made again under their old names)**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Die_Air | the d20 is thrown, and turns in the air | 297 | -35 |
| Die_Air_Long | it is a while in the air | 496 | -34 |
| Die_Dish | it falls into its dish and lies | 417 | -28 |

**Moments (the level was made again under its old name)**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Victory_Small | a fight is won: the standard in the ground | 2175 | -22 |
| Victory_Great | a great one is down: his trophy | 3738 | -21 |
| Victory_Land | a land is free | 6022 | -20 |
| Victory_Die | a fight is won: the great die | 2449 | -22 |
| Journey_Won | the whole way is walked: the gate, ten lights, the sun | 5689 | -20 |
| Gate_Opens | the gate of a land opens before them | 3316 | -26 |
| Standard_Falls | nobody holds the standard up any more | 2049 | -27 |
| Evolve_Fire | a spell becomes another: fire | 2748 | -21 |
| Evolve_Ice | a spell becomes another: ice | 2733 | -21 |
| Evolve_Storm | a spell becomes another: storm | 2744 | -21 |
| Evolve_Light | a spell becomes another: light | 2720 | -21 |
| Evolve_Earth | a spell becomes another: earth | 2721 | -21 |
| Evolve_Mend | a spell becomes another: mend | 2856 | -21 |
| Evolve_Steel | a spell becomes another: steel | 2789 | -21 |
| Evolve_Void | a spell becomes another: void | 2807 | -21 |
| Evolve_Wind | a spell becomes another: wind | 2807 | -21 |
| Evolve_Arcane | a spell becomes another: arcane | 2671 | -21 |
| Boss_Tooth | a tooth of his bar breaks: he has changed | 992 | -24 |
| Enters_Wall | a great one comes in: through a wall | 3077 | -21 |
| Enters_Plates | a great one comes in: plate by plate | 2880 | -21 |
| Enters_Feast | a great one comes in: through his own table | 3572 | -21 |
| Enters_Air | a great one comes in: out of the torn air | 3483 | -21 |
| Enters_Stone | a great one comes in: a giant wakes | 4371 | -21 |
| Enters_Sky | a great one comes in: the sky opens | 3887 | -21 |
| Enters_Roots | a great one comes in: out of the roots | 2437 | -21 |

**The lava wolf**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Wolf_Climbs | the lava wolf climbs out | 1467 | -26 |
| Wolf_Bites | he runs, and bites | 959 | -25 |
| Wolf_Sinks | the lava takes him back | 1189 | -30 |

**The map and the way**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Map_Opens | the map is taken out, its clouds blow off | 1245 | -31 |
| Map_Stone | a stone of the road is lit | 298 | -37 |
| Map_Folds | the map is folded | 420 | -34 |
| Way_Lifts | a way's sheet lifts | 360 | -35 |
| Found | what is found hops up | 643 | -29 |

**The camp**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Fire_Wakes | the camp's fire is lit | 2187 | -26 |
| Lamp_Lit | one lamp more is lit | 542 | -36 |

**Places on the road**

| Sound | What it is | ms | LUFS |
|---|---|---|---|
| Dice_Shaken | two bones shaken in a hand | 407 | -34 |
| Dice_Fall | bones fall on a box | 477 | -29 |

## 3. What was replaced

| Before | Now |
|---|---|
| Fire/Ice/Arcane/Earth/Wind/Light _Cast, _Cast_Long, _Fly; Loose_Light, Loose_Heavy | Gather_* and Fly_* by the body in the hand (19 kinds, and seven arrows that are also something else) |
| Wind_Land_Light, _Heavy | Storm_Land_* (the wind's landing is drawn as a storm's) |
| the weapon's contact alone | Hit_* by the picture the blow lands as (34 of them; what has none keeps its weapon's) |
| Shield_Up, Shield_Hit, Shield_Broken | Shield_Ward / Iron / Rock: Up, Hit, Cracks, Broken, Off |
| Heal, Heal_Big, Guard, Boost as "aid" | Mend, Mend_Great, _Small, _Dark, _Light, _Blood, Undo, Rises; the nineteen Gift_* |
| Die_Roll, Die_Land | Die_Air, Die_Air_Long, Die_Dish (the gamblers on the road keep the old two as Dice_Shaken, Dice_Fall) |
| Won, Evolution | Victory_Small, _Great, _Land, _Die, Journey_Won; Evolve_* by element |
| Form_Ember_Wolf | Wolf_Climbs, Wolf_Bites, Wolf_Sinks |
| made again under their names | Ice_Land, Earth_Land, Numb_On, Numb_Off, Die_Twenty, Die_One, Level |

## 4. What fell silent, on purpose

- The cry (Boost) on every move on one's own side: the picture that lands says it. It is still heard on a class power, by its name on the ribbon; **not on an evolution's own wind-up, nor on Payback and Follow Shot**.
- While a great move plays: its hand's own gathering, its swing, the wave's rows, what a heavy blow does to the ground, the white rim.
- The turn's note when an evolution throws dice (it rang with every throw).
- The ground under the second and third struck by one blow; a word or a look that comes over several at one moment is heard once.
- What `look.json` sounds.mix.beside lists: a guard beside a shield that comes, a mark beside the one who aims, a small mend beside one who stands up, frost beside the ice that shuts.
- On the way: "find" for food, potions, dice and redraws is the softer Found; the map no longer uses the panels' open and close.

## 5. For the lead: merging and wiring

1. `git merge-tree` finds no conflict with `lane/y7-scenes` (f34fc03f), `lane/z1-forms` (7519e162), `lane/y9-camp` (a7afb74d) or `lane/y5-screens` (bc97b85c); `join/090` is in.
2. **When y7-scenes is in, apply `after-y7.patch`** (here; `git apply after-y7.patch`, three files): the gate of a land, the lamps, the camp's fire, the journey's end, an evolution by its element, coins. Without it those play the older sounds they play now.
   Proven on a trial merge with f34fc03f: it compiles, and SoundTest, MomentsTest and PiecesTest pass. It was not booted.
   What a scene of a fight stands (a wall that breaks, a torn sky, the fallen standard, the great die) needs nothing: `sounds.pieces` hears it by itself, and the scene's own blow, crack and step are left out up to the piece's great moment.
3. Ready by name and played by nothing yet: `tooth` (Boss_Tooth, for the tooth of a boss's bar; the sting of his change plays at the same time, so one of the two), `enters` (the seven entrances by word).
4. z1-forms: a new look on a body is heard if its word is in `sounds.worn`; a new thing that flies if its model is in `sounds.casts`; a new picture that lands if it is in `landings` or `pictures`. What is in no table says nothing; `SoundTest.whatIsSeenHasItsSound` names what is missing of look.json's own tables.
5. The limit of the sounds' size in SoundTest went from 6 to 8 MB.
6. Two looks I noticed while listening on paper: the Mage's Black Hole lands as a storm's hit (its element is wind; `Rpg_Prop_Void_Tear` would fit), and the Healer's Strike gathers the arcane gem and lands as light.
7. The log should say: 0.9.0's sounds, sizes as above, page to listen on. status.md: "sounds of the art pass wait for Angel's ear".

## 6. How it was checked

- **Tests, all green, on ed5f538c**: 169 ok, 0 failed, in SoundTest (18), LookTest, WearTest, WavesTest, MarkedTest, WayHudTest, FoesPlayedTest, FormsTest, TricksTest, MomentsTest, FolkTest, HomeTest, CastsTest, WaveAssetsTest, WornAssetsTest, FxIdsTest, FormsPlayedTest, TempoTest, WayFxTest,
  DiceTest, LifecycleTest, StageDataTest, MomentTest, StagePlayerTest, RehearsalTest, GroundCueTest. **The whole suite was not run.** New in SoundTest: what is seen has its sound; what gathers is whole as it is let go of; a wave is heard row by row;
  the rooms of the five lands with three bands and every film, 90,326 sounds held to the rules of the mix.
- `boot_here.py pack` on ed5f538c: 0 faults. `boot_here.py journey --quick --until 1.2.1`, some commits earlier (before the count of a wave's rows and the last files made again): the robot fought, reached level 2 and went home; 0 lines of a fault, exit 0.
- `new_to_client.py 3d0eedd`: 0 things his client has never read from us (no new keys; .ogg was there).
- Every new file: starts within 5 ms (faint at most 1 ms), loses less than 5 dB of its loudness on a small loudspeaker (nothing under 300 Hz), looked at as wave and spectrum; the forty moments again as mixed.
- **Committed is what the generators make**: all 588 files made again from their recipes give the committed bytes, and `sfx_rpg.py events` leaves the tree clean. (That check earned its keep: nine sounds had kept their old files and two were from before a last change; they were made again.)

## 7. What is not proven

- **How any of it sounds.** Pictures show that a thing is there, when, how loud and how high, not whether it is beautiful or annoying. Tones and voices (mends, light, horns of the victories) are the likeliest to be wrong.
- The game's own mixer, its distance and its doubling of instances; the start delays that 44 events now use to keep a slow beginning in time were read by the server's code but not yet heard from his client.
- In the rooms and films some sounds never came up, so only their tables say they are right: the Burst of the Aberrant Brute, the puffball that bursts on somebody, arrows of ice, void and the arcane, the waves of storm, void and spores, the whirls of wind, four gifts (Sidestep, Song, Keen, Charge).
