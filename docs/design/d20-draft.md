# The d20 draft: dice, ranks and rests

2026-12-10 · @Fragment

A draft of the game's core after your step back of Dec 10. Whoever acts rolls one d20, a fight has a front and a back rank, a rest has a price, and a class bends into a style. Its core has been through the simulator since Dec 10: the die, ranks, the order, rests and doors. So have your three calls on it, the first slice (class powers and creature tricks) and, since Dec 11, sidesteps and a first reaction for each class. You took these rules as the game's on Dec 11 ("Go ahead"): what the model plays is decided, and since the same day the Java rules match it roll for roll. Since Dec 12 they are in the game: a fight on the die in two ranks, and a whole run of doors, rests and camps. Styles went through the simulator on Dec 13, and you took them that evening: they are in the model and the game since (0.1.50). Later the same evening you proposed subclasses picked as a run starts, with spell upgrades during the run: a proposal, measured. The rest has not been simulated and stays a proposal: trophies, dice as gear, weapon properties, rank passives, camp actions, events as checks and the nemesis.

## Your calls of Dec 10

Every part of this draft rests on a call you made on Dec 10. What I added after the three paper games is marked "my check" in its section, for you to strike. "First round" and "second round" in the tables are the two rounds of ideas I offered that day and you took.

| Call | Your words | Where it sits here |
| --- | --- | --- |
| The step back | "I was thinking making it more DND however you want to interpret that" | Read as four things: dice you can see, a dungeon you make choices in, classes with a verb of their own, monsters with tricks |
| The d20 and two ranks, with a party of four | "the die is a huge change and back/front rank aswell but i dont think I dislike it, think it can really elevate everything" | The die; A fight |
| Enemies with range reach the back rank | "enemies that are ranged/ can attack from range could hit backline, backline is really squishy so" | A fight |
| Taunt stays as it is | "kind of a specialized skill so its fine, no damage no nothing" | A fight |
| Resisting as a stat | "Resists is interesting maybe another stat?" | The die: a spell rolls against Ward, which the rules already have |
| A quick roll | "Maybe like quick roll is something we can do" | The die |
| No sneak roll | "support role/hunter can see what enemies are on the other side passive? Item/Gear?" | The run |
| The second round of ideas | "Think these all work, think these are all good" | What a hero carries; Enemies; The run |
| Enemies at the party's own point of a run | "did you change the enemies at all? This was like a starting fight" | What a hero carries: when each tool arrives |
| Styles in place of evolving forms | "mage can go to fire/ice mage, warrior can go to breasker/ crusader" | What a hero carries: styles |
| A style is kept once unlocked | "you can change into it then once you unlock it you can start with it forever" | What a hero carries: styles |
| The passives stay | "The passives are passives right so they can stay can they do for now I think" | What a hero carries |
| Nine stages an act, for now | "Keep 9 for now" | The run. Your answer in this tab, the same evening |
| The Healer's and the Tank's styles, without Anvil | "Good dont like anvil" | What a hero carries: styles |
| A style is changed as an event, where its deed happens | "As a "event" I think is fine, its changed where it happens no?" | What a hero carries: styles |
| A fallen hero stays down until revived | "Down until revived/ passive/item says so" | A fight; The run |
| A breather between camps | "Breather is good" | The run |
| A Stagger weakens a roll and takes no turn | "yes i think so do that but i also think include a debuff of like minus 5 of roll" | A fight: a Stagger. Your answer in this tab, the same evening, as are the six below |
| Guard also halves the damage | "yea i think so" | A fight: Guard |
| A Speed that no level changes | "yes i think thats fine maybe affected by like gear?" | A fight: the order |
| A party without a healer waits for the slices | "i think wait for 2ndry thing like you say mending/reactions" | The core in the simulator |
| Juggernaut as the Tank's second style, for now | "thats fine for now" | What a hero carries: styles |
| One change of style in a run, for now | "if the opportunity is there i think or maybe not for now, maybe add it later after game is complete" | What a hero carries: styles |
| The working names stand, and Armour is explained | "am only confused on armour cause thats like 'deffense'" and "the others seem fine" | The die: a worked roll |
| The Chieftain's trick is mine to call | "Chieftain for that so whatever you want" | Dec 11, in the chat. Enemies; open questions |
| Agility gives sidesteps, built with each class's first reaction | "Sure what you think is best" | Dec 11, in the chat. What a hero carries |
| The rules the model plays are the game's rules: the die, ranks, the rolled order, rests and doors, class powers, tricks, sidesteps and reactions. The Java port starts | "Go ahead" | Dec 11, in the chat, to "Do you take these rules as the game's rules?". Order of work |
| A numbered move can also be clicked, not only pressed | "for moves that are numbered i would like to be able to have the option to also click on them i dont like only having the option that i have to press a number" | Dec 11, in the chat, on the first board. Order of work, step 4. The game reports where on the screen a click lands; how that point maps to the bar is measured in your game first |
| Onrush is decided before the Warrior's blow | "yes onrush they decide before" | Dec 11, in the chat. What a hero carries: the class power. In the model and the Java rules since Dec 12: he declares it before his quick action and his first action, and the second is lost if the first wins the fight |
| The two ranks stand as two columns | "i think the 2 columns are best. so the screen doesnt stretch 100 blocks out" | Dec 11, in the chat, on the first board. A fight: two ranks. A trial build stands the columns and the line in your game before the fight is built on either |
| More results on the die: a wider crit, and a 20 above it. A proposal of yours, not decided | "rolling a 1-4 misses 5-8 halfs 9-16 hits 17-19 crits and 20 is a better crit" | Dec 11, in the chat. More results on the die: your ladder, where it is measured; open questions |
| The die's ladder: B, earned by Luck (a party member crits one face lower for every 3 Luck, from 17 at the most; enemies on a 20 alone), and a natural 20 does a quarter more than a crit | "Yea I agree with you with that; Think B is best" | Dec 12, in the chat. More results on the die: your ladder; it goes into the model and the Java rules with Onrush declared before the blow |
| A hero carries four skills beside the Strike. A level that brings one more asks which of the five to let go, the new one too, and the new one takes the key of the one let go | "Well we can do replacing mechanic if learning new spell you can get rid of one for that one no? That would be a lot better i would think, cause what if we add more and more skills and whatnot" | Dec 12, in the chat. What a hero carries: four skills on the bar. It goes into the model, the Java rules and the road, in that order |

## Why change: most fights carry little risk today

Under rules v0.3 most fights are safe, a camp gives back what they cost, and a turn has few answers. Each number is the simulator's, for a player who slips on one turn in ten: Rules v0

| What today's rules show | The number |
| --- | --- |
| Fights won 97.5% of the time or more | 24 of a run's 27: the 21 normal fights and the three mini-bosses |
| Where a run is lost | 70 to 78% of lost fights are boss fights |
| What a camp costs | Nothing. It heals in full, after six stages of nine |
| Orders that repeat the last one on the same target | 11 to 12% of party actions |
| Verbs on a turn | Five: Strike, a skill, Guard, the Signature, a potion |

So the draft puts risk and choice in three places: the roll, where a unit stands, and when the party rests.

## The die: one d20, rolled by whoever acts

Every blow and every spell is one d20 rolled by the unit that acts. The same roll decides hit, graze, crit and keyword.

| The roll | A blade, a claw or an arrow, against Armour | A spell, against Ward |
| --- | --- | --- |
| A natural 20 | Crit: damage × 1.5 | Crit: damage × 1.5 |
| Meets the number | Hit: full damage. Its rider, such as Stagger, lands if the die alone, without the bonus, also meets the target's Ward | Hit: full damage and its keyword |
| Short by 1 to 4 | Graze: half damage, no rider | Graze: half damage, no keyword |
| Short by 5 or more, or a natural 1 | Miss | Still a graze. A spell never misses outright |

**A worked roll.** Armour is defence. It is the target's number, and the attacker's d20 + 5 must reach it. A Trork Warrior has Armour 14, so your Warrior hits it on a 9 or more on the die, grazes on a 5 to 8 and misses on a 1 to 4. Your Tank has Armour 16, so an enemy needs an 11 or more to hit him. Ward is the same number against spells.

The odds that follow, with the +5 everyone rolled on paper. This is arithmetic on the table above, not a simulation.

| A roll of +5 | Crit | Hit | Graze | Miss |
| --- | --- | --- | --- | --- |
| Against Armour 11, the Mage's | 5% | 70% | 20% | 5% |
| Against Armour 14, the Warrior's | 5% | 55% | 20% | 20% |
| Against Armour 16, the Tank's | 5% | 45% | 20% | 30% |
| Against 14 with two dice, the higher kept | 10% | 74% | 12% | 4% |
| Against 14 with two dice, the lower kept | under 1% | 36% | 28% | 36% |
| A spell against Ward 14 | 5% | 55% | 40% | none |

| Rule | In this draft | From |
| --- | --- | --- |
| Who rolls | Whoever acts, enemies too. A target never rolls to resist | Paper game 1; your call on resisting |
| The bonus | +5 for everyone, as played. A staff or a passive can add 1 | Paper games |
| The two numbers | Armour is a unit's defence against blades, claws and arrows, and Ward its defence against spells. A roll must reach the target's number. Armour runs from 9 to 16 and Ward from 10 to 17, set by the class or the creature. They do not rise with level: a level raises health and damage | My check |
| Damage | Power or Magic times the skill, as today. No flat defence comes off and no random spread is added: the d20 is the only chance in a blow | My check |
| Advantage | Two dice, the higher kept. Disadvantage keeps the lower, and one of each cancels. It is earned in the moment and never worn | Paper games 2 and 3; my check |
| Small dice | A d4 added to a roll or taken from it. A blessing adds one and never costs a whole turn: it rides on a heal or is a quick action. Chill takes one, and a chanting witch gives one to her side | Second round; paper game 3 |
| The flip | After your own roll you may turn the die over. Opposite faces add to 21, so a 4 becomes a 17. Luck sets the flips a rest: 0 to 2 at level 3 and 1 to 3 at level 9, as played | Second round; paper game 2 |
| A quick roll | The die is a prop in the world. It tumbles during the wind-up and lands with the hit, so a roll takes no time of its own | Your call |
| Not rolled | Mending, shields and buffs | As played |

**How today's stats carry over.** The six attributes stay. Several of the twenty stats merge into the die and its two numbers, which touches your call on Stats.

| Today | In this draft |
| --- | --- |
| Accuracy and Evasion | The roll against Armour |
| Guard and Ward, taken off a hit's damage | Armour and Ward, the numbers a roll must meet. Nothing is taken off the damage |
| Crit Chance, from Luck | A natural 20. A die's material can widen it |
| Luck | Flips a rest |
| Potency against Resolve, the chance of a keyword | The same roll, read against Ward |
| Speed order, with Initiative in round 1 | d20 + Speed, rolled once a fight. Speed is set by the class or the creature |
| Agility | Sidesteps a rest, as Luck gives flips. In the rules since Dec 11 |
| Health, Power, Magic, Mana, Flow, Threat, Crit Power, Signature charge | As today |

The simulator's answer on Armour and Ward: they are set by the class or the creature, as Resolve and Threat are today. Health and mana still come from the attributes. Speed is set the same way since your call of Dec 10, and gear may move it.

## A fight: a rolled order, two ranks, the same nine keys

A fight keeps its shown moves and its nine keys. It gains a rolled order and a front and a back rank on each side.

[diagram, two ranks a side and what melee and range reach: the party's back rank (Mage, Healer) and front rank (Tank, Warrior) face the enemies' front rank (Trork, Ghoul) and back rank (Archer, Witch). Melee goes front to front only. Arrows and spells reach anyone, and enemies with range aim at the back rank, at the weakest there.]

The units are the third paper game's. When a front rank is empty, its back rank becomes the front.

| Rule | In this draft | From |
| --- | --- | --- |
| Order | d20 + Speed, rolled once. That order holds for the whole fight. Speed is set by the class or the creature and no level changes it. Gear may move it | First round; paper game 1. Speed and gear: your call of Dec 10 |
| Ranks | A front and a back on each side, and no tiles. When a front is empty, its back becomes the front | First round |
| Melee | Reaches the enemy's front rank only | Paper game 1 |
| Arrows and spells | Reach anyone. Shot or cast from the front rank, they roll at a disadvantage | Paper game 1 |
| Enemies with range | Aim at the back rank. Within it each move keeps its own aim: an archer's Shot the weakest, a Hex by Threat | Your call |
| Cover | A back-rank target has +2 Armour against arrows while its front holds | Paper game 1 |
| Taunt | As today. It costs the Tank's turn, does no damage, and pulls shown single-target moves onto him for 2 turns | Your call |
| Rank attacks | A move aimed at a whole rank, such as a volley on the back. Taunt cannot pull it | My check |
| Shown moves | As today: every enemy shows its next move and its target a turn ahead | Unchanged |
| A turn | One action on the nine keys, one quick action (a potion or a quick class power), and reactions that fire by themselves | Paper games |
| The nine keys | Strike, five skills, Guard, Signature, potion. Anything new is a passive, a click in the world, or takes a skill's place | My check |
| Guard | Until your next turn, attacks on you roll at a disadvantage and do half damage. It brings a Flow | Paper game 1. Half damage: your call of Dec 10 |
| Holds | A creature that is turned or stunned is freed when it is hurt | My check |
| A Stagger | The Staggered unit keeps its action. Its next roll is the lower of two dice, with 5 taken off | Your call of Dec 10 |
| A hero's turn | A hero never loses a whole turn. Held, they still have a Strike or a Guard | My check |
| Co-op | Nothing interrupts another unit's turn. A flip is for your own roll, and dice kept from camp are placed on their owner's turn | My check |
| A fallen hero | Down until revived, or until a passive or an item says so. No roll to hold on | Your answer of Dec 10 |

The three paper games put one graze on the back rank between them, because Taunt and Threat kept the blows on the front rank. The rank attack is there so that the back line is in danger while Taunt stays as you want it.

## Enemies: a trick for each creature, and a Dungeon that rolls

Each creature has one trick you can learn and plan around. The Dungeon holds dice of its own, where you can see them.

| Creature | Its trick, as played on paper | What it asks of you |
| --- | --- | --- |
| Trork | Wild swings: its attacks roll two dice and keep the higher, and so do attacks on it | The target for a burst. Guard cancels its edge |
| Wolf | Two dice while another enemy shares its rank, and a pounce that reaches the back rank | Kill it early, or empty its rank |
| Zombie | Brought to 0 by anything but fire, light or a crit, it rolls: 11 or more and it stands at 1 | Keep fire for the last blow |
| Skeleton Archer | Stands in the back and shoots the weakest there. Blunt blows count double | A spell, or a broken front |
| Ghoul | Its Rend also numbs when the roll beats the target's Ward | Ward matters in the front rank |
| Trork Doctor Witch | Stands in the back and mends. While she stands, her side adds a d4 | The first target |

**In the model since Dec 10**, with three changes from the paper games. A Zombie's fall is read off the killing blow's own die, so nobody rolls to resist: it stays down on fire, light, a crit, or a die of 11 or more. A numbed member's next turn is a Strike or a Guard, because a hero never loses a whole turn. The witch's chant waits for the heroes' own act-2 tools. The Trork Chieftain and the Aberrant Brute have no trick yet.

| Rule | In this draft | From |
| --- | --- | --- |
| Pace | A trick arrives at the stage the heroes' tools do | Your point about scale |
| The Dungeon's dice | It gains a die when the party camps without a watch, and when a camp roll fails | Second round; paper game 3 |
| Who holds them | The hooded keeper at the camp's gate, in view. A rest has a face and a price you can read | My check |
| How they are spent | In view, on a d6: one of the five elite affixes, or an ambush. No blank face. One in a room now and then, and all that is left at the act's boss | Paper games 2 and 3; my check |
| The nemesis | On the second try after a loss, the enemy that beat you returns with a name, a little stronger, and drops a trophy | Second round; paper game 2 |
| A boss | In its second phase it acts between the heroes' turns, in place of twice at the round's end | First round. Not played on paper |

The five affixes are the lane engine's: Armoured, Swift, Regenerating, Vengeful and Splitting. The names of the tricks are working names of our own.

## The run: doors, and rests with a price

After each stage the party goes on, takes a breather or camps, and then picks a door. A camp costs a food and hands the Dungeon a die.

[diagram, one stage of a run: pick a door (each shows a tell), then the stage (a fight, or what the door held), then the question "Rest?" with three ways on. Go on: nothing mends and the fallen stay down, back to the doors. A breather (once between two camps: some health back, the fallen up), then back to the doors. A camp (costs one food, heals in full, one camp action a member), then the Dungeon gains a die unless someone keeps watch (spent in view, most at the boss), then back to the doors.]

Going on costs nothing and mends nothing. A breather gives some health back, once between two camps. A camp gives health, flips and class powers back, and the Dungeon's dice are the bill.

| Rule | In this draft | From |
| --- | --- | --- |
| Doors | After a stage the party picks one of two or three doors. Each shows a tell: an elite, a treasure, a trap, a shrine | First round |
| Behind a door | No roll. A support's or a hunter's passive, or an item, shows who is inside | Your call |
| Fixed stages | An act's mini-boss and its boss stand where they do today | Unchanged |
| Going on | Nothing mends, spent powers stay spent, and the fallen stay down | First round |
| A camp | Costs one food. It heals in full, as a camp does today, and gives back flips and class powers | First round |
| The Dungeon's answer | It gains a die at every camp, unless a member keeps watch | Second round |
| Camp actions | One a member, from the six below | Second round |
| Food | Foraged at camp on a roll, found behind doors, bought from the trader. In the model so far: one from each mini-boss, boss and elite | Paper games 2 and 3 |
| Events | A check on a visible d20 plus an attribute. One member tries and another may help. A failure always costs something | First round; paper game 1 |
| The trader and potions | As today | Unchanged |
| Level-ups | Where they are earned, as today. The first wording, chosen at a camp, cost the party of one hero 18 points in the simulator | The simulator |
| A breather | Once between two camps. Part of the party's health comes back and the fallen get up. No flips or powers back, no food, no die for the Dungeon | Your answer of Dec 10. Once between camps is the model's rule |

| Camp action | What it gives |
| --- | --- |
| Cook | A meal for the next stage: 10 more health each at level 3, a tenth more at level 9 |
| Keep watch | The Dungeon gains no die from this camp |
| Track | Shows what stands behind the next doors, for a party with no scout. Not played on paper |
| Sharpen | Two dice on a first blow. Not played on paper |
| Study | The party's first roll against each enemy of one kind has two dice |
| Forage | A roll for a food. A failure gives the Dungeon a die |

The first paper game ended with the Tank at 27 of 96 health and four of six powers spent. Under today's rules the camp gives all of that back for nothing. Here it is the run's main question: camp now and feed the Dungeon, or go on.

## What a hero carries: six slots and a style

A hero's build is a die, a weapon, a reaction, up to three trophies, a rank passive, a class power and one style. All but the class power and the style come from the second round of ideas.

| Slot | What it is | As played on paper |
| --- | --- | --- |
| The die | A d20 of a material that changes its faces. It is found, crafted and upgraded, and it shows in every roll | Iron: a 1 to 3 counts as 4. Bone: crits on 19 and 20, misses on 1 and 2. Ember: a 13, 14 or 15 also Burns |
| Weapon | One property for each of Hytale's weapon types | Battleaxe: a hit sweeps a smaller blow onto the next enemy. Mace: blunt. Staff: +1 on spells. Not played: a spear that reaches the back rank, a sword that sets up two dice |
| Reaction | One equipped. It fires by itself off a roll, with no key | The round's first attack on an ally rolls at a disadvantage. A strike back when an attack on you rolls 5 or less. A narrow hit on you becomes a graze, for 3 mana |
| Trophies | A creature's trick, worn. Up to three, each once a fight | Wolf fang: two dice beside an ally. On paper it was always on, which is what this draft changes. Zombie heart: stand at 1, once. Trork tusk: a wild cast |
| Rank passive | One line in front and one behind. It asks nothing of you, so it stays | Tank in front: cover for the back. Warrior in front: a free Strike after a kill. Mage behind: +1 on spells. Healer behind: mends the first ally under half |
| Class power | Two uses until the next camp, as a first number. It takes a skill's place on the bar | Tank, Grit: a quick mend. Warrior, Onrush: a second action. Mage, Draw Deep: mana back. Healer, Daybreak: undead cower for 2 turns. In this draft they are freed when hurt |
| Style | One choice that bends the class | The table below |

The flip is every hero's tool on the die. Dice kept from camp are one style's mark, not a slot. The powers' names are working names of our own.

**The sidestep and the first reactions**, added on Dec 11 at your "Sure what you think is best". The sidestep is the party's answer to an enemy's die, as the flip is a hero's tool on their own. A reaction is the one a class brings. All five fire by themselves. The rules below are as the simulator left them: three first drafts changed on the way, and the section on the simulator says why.

| Tool | Whose | The rule, as a first draft |
| --- | --- | --- |
| Sidestep | Every party member, hero or ally | A blow that would take a third of your health or more grazes instead. Agility sets how many a rest: one for every 5 points. A camp gives them back |
| Step In | Tank | The round's first attack on an ally who stands in his rank rolls at a disadvantage. His Warden style widens it to either rank |
| Payback | Warrior | When an attack on him shows 5 or less on its die, he strikes back at once, if the attacker is in his reach. Once a round |
| Afterglow | Mage | When a spell she pays for shows 15 or more on its die, it lands again on whom it struck, at half of what it did |
| Vigil | Healer | When a blow leaves an ally under a third of their health, she mends them at once: a small mend for 5 mana, once a round |

The names are working names. Step In and Payback follow the paper games. The Mage's is new: on paper hers turned a narrow hit into a graze, which the sidestep now does for everyone. The Healer's on paper stood a fallen ally back up, which the simulator found far too strong for one reaction.

**Four skills on the bar.** Your call of Dec 12. The bar holds the Strike, four skills and the class power on keys 1 to 6; Guard, the Signature and the potion are 7 to 9. When a level brings a fifth skill, you pick which of the five to let go, the new one included. The new one takes the key of the one let go, so the other keys keep their skills. What is let go is gone for the run, and a loss that sends the party back to a checkpoint takes the pick back with the level.

With today's kits it comes once a run for each hero: the Warrior, the Healer and the Tank at level 9 (Sunder, Sanctuary, Hold the Line), the Mage at 11 (Black Hole). No ally learns more than three skills. The Mage's Explosion still takes her Fireball's place at level 5, as an upgrade, not a pick. The road asks where the level comes: before a stage's doors, or at a camp.

**Four skills in the simulator.** The bar's limit costs four heroes under a point and a hero with three allies nothing, so the enemies' numbers stay as they are. Whole runs, two fails allowed, 20,000 a row. The Java rules play the model's runs draw for draw here: on 1,000 runs a row they print its numbers to the digit.

| Which skill goes | Four heroes | A hero with three allies |
| --- | --- | --- |
| None: every skill, as before | 67.8% | 66.9% |
| The least used | 67.0% | 67.0% |
| Always the new one (what the bar showed until now, with room for four) | 62.6% | 64.6% |

The simulated player lets go the skill it used least from level 9 when it carried them all: the Tank's Taunt, the Warrior's Rally, the Healer's Circle, the Mage's Explosion. Against every other pick of its class, that is the best or within a point of it (the Warrior letting Shatter go: 68.0%), and a row is good to about a third of a point. Of the new skills, Black Hole is the one a party misses most when it alone goes: 65.5% and 64.6%. Without a healer the two parties clear 58.4% and 63.4% (every skill: 59.4% and 62.9%). A hero met at a level outside a run carries the same picks. `rules/tools/lets_go_d20.py` and the simulator's `letsgo` make the rows.

**Styles.** A style is one rule on the die, the keyword it leans on, and a look. A hero changes into it during a run, once its deed is done, as in your Nov 29 example of a boss killed with a fire spell. The change is an event, played where the deed happens: your answer of Dec 10. Once unlocked, a new run can start in it. A hero changes style once in a run for now. A second change may come when the game is complete: your call of Dec 10.

| Class | Style | Its one rule, as a first draft | Leans on |
| --- | --- | --- | --- |
| Mage | Fire Mage | Set faces of her die also Burn, and a kill spreads the fire | Burn |
| Mage | Ice Mage | Chill takes a die away, and a chilled enemy that rolls low loses its turn | Chill |
| Warrior | Berserker | Wild swings both ways: two dice for him, and for whoever strikes him. Stronger when hurt | His own health |
| Warrior | Crusader | A smite added after the roll is seen, and cover for whoever stands beside him | Light |
| Healer | Dawn Priest | Mending an ally earns two dice on her next Smite | Light |
| Healer | Seer | Two d20 rolled at camp and kept. On her turn she places one on her own roll or on an enemy's shown move | The camp |
| Tank | Warden | The round's first attack on any ally, in either rank, rolls at a disadvantage | Cover |
| Tank | Juggernaut | Each blow that lands on him puts a d4 on his next roll | Taunt |

The pairs for the Mage and the Warrior are yours. The pairs for the Healer and the Tank are my drafts, and so is every rule in the third column. On Dec 10 you took Dawn Priest, Seer and Warden, turned Anvil down, and took Juggernaut in its place for now.

**When each tool arrives**, as a first guess for the simulator. Enemies gain tricks at the pace heroes gain tools.

| Act | The heroes gain | The enemies gain |
| --- | --- | --- |
| 1 | The plain d20, ranks, the flip, the class power, a first reaction | One trick a creature |
| 2 | A die of a material, a weapon's property, a first trophy, a style once its deed is done | Casters in the back with an aura, rank attacks, more of the Dungeon's dice |
| 3 | A second and a third trophy, a forked skill | Two tricks on a mini-boss, a boss that acts between turns |

| Also | In this draft |
| --- | --- |
| Skills | A skill evolves one of two ways, picked at a level-up |
| Allies | They roll the plain d20, with no die gear and no flips. The creature's own trick is the ally's passive. By mastery an ally grows into the game's own stronger variant |
| Crafting | It serves the die, the trophies and the cooking pot. It is no tree of its own |
| Heirloom | One weapon a class that awakens across runs. Later |
| Smaller | Named in the first round and not drafted: loot that must be identified, scrolls, a narrator's line, a bestiary in the book |

## What changes in the other tabs

Rules v0.3 stays the game's rules, and the other tabs stay as they are, until this draft has been simulated and you have taken it. Then these rows change. Three of them are calls you made: Shape, Between fights and Stats.

| Where | Today | In this draft |
| --- | --- | --- |
| Main tab, Decisions: Shape | A ladder of stages | The ladder stays. The next stage is one of two or three doors |
| Main tab, Decisions: Between fights | A camp after most stages, an event after the others | The party chooses when to camp, and a camp costs a food |
| Main tab, Decisions: Stats | Six attributes feeding about twenty stats | Six attributes. Several stats merge into the die and its two numbers |
| Main tab, Decisions: Classes | Professions with branches, opened by what you do | Kept: styles are those branches |
| Main tab, Combat rules | Speed order. No rows. A hit lands unless Evasion makes it miss, and Guard or Ward comes off the damage | A rolled order. Two ranks, still no tiles. The d20 against Armour or Ward |
| Main tab, Classes and picks, proposed on Dec 4 | One small meter a class: Weave, Momentum | Styles take the meters' place. Ranks, tags, the class card and the book are untouched |
| Main tab, Items, camp and events | A rest heals in full for nothing. An event is a scene with a choice | The same heal at a price, with camp actions. An event is a check |
| Rules v0 tab | Rules v0.3, simulated | Stays the record. A new version is written beside it and simulated |
| Motion tab | Every beat of a move is timed | The roll rides the wind-up and adds no time. A graze needs a look of its own |
| P3 tab | One echelon as built, or two ranks: open | Two ranks. The stage's seats change in the stage's own maths, and P3.4 waits for the new list of moves |
| The code | The rules model, its Java twin and their fixtures | All three are made again: 50 fight logs, six tables, 1,200 runs |

What P3 built is not lost. Hits, bolts, the camera and the interface play whatever the rules decide.

## Three paper games: what they showed, and what they changed here

Three single rooms were played by hand on Dec 10, with dice. They show how the rules feel and prove nothing about balance: one fight each, rules written the same day, played by their author, and no boss among them.

|  | First | Second | Third |
| --- | --- | --- | --- |
| The set-up | Level 3, no tools | Every tool, against level-3 enemies | Every tool, against level-9 enemies in act 2 |
| Rounds | 6 | 4 | 4 |
| Damage the party took, and its share of the party's health | 151, 55% | 47, 15% | 199, 47% |
| The Tank at his lowest | 24 of 96 | 69 of 106 | 68 of 158, after two blows |
| Potions drunk | 1 | 0 | 1 |
| Enemy turns that came to an attack | 10 of 14 | 5 of 8 | 6 of 11 |
| Party rolls with two dice | 3 of 10 | 12 of 15 | 12 of 15 |

You pointed out that the second game was never scaled, and you were right: its enemies had gained nothing while the party had every tool. The third is the same loadout at scale, with party and enemies at one point of a run by the rules' own multipliers.

| What a game showed | What this draft does with it |
| --- | --- |
| A target's roll to resist made the caster's turn passive (first) | Whoever acts rolls |
| 42 rolls in one fight (first) | A roll rides the wind-up |
| A failed check changed nothing (first) | A failure always costs something |
| The back rank took one graze in three games | Enemies with range aim there, and rank attacks get past Taunt |
| Two dice on 12 of 15 party rolls, and none of eight flips used (third) | Advantage is earned in the moment, never worn |
| Turning the undead took four of eleven enemy turns (third) | A hold breaks when the creature is hurt |
| A kept die could go on any roll, so every roll asked "now?" (second) | It is placed on its owner's turn |
| The Dungeon's die rolled a blank (second) | No blank face |
| More tools than a fight of three or four rounds has turns for (second, third) | Tools arrive act by act |

The three games round by round, and the dice box that rolled the second and the third: [rules/playtests in the repository](https://github.com/Fragmented13/FragmentRPG/tree/main/rules/playtests).

## The core in the simulator: it tunes, and what it found

The core of this draft went into a rules model beside v0.3 on Dec 10 and was tuned to today's target. Both test parties cleared 66% of runs. This section is the record of that step. Your calls on it and the first slice are in the section after it. Rules v0.3 is untouched and stays the game's rules.

**In the model**** at that step****:** the die and its four results, two dice, small dice for Chill and Buffet, the flip, the rolled order, two ranks with cover, enemies with range aiming at the back rank, going on, the breather and the camp, food, the Dungeon's dice, and doors.

**Not in it ****at that step****:** class powers, reactions, trophies, dice as gear, weapon properties, rank passives, styles, each creature's trick, camp actions, events as checks, the nemesis. With none of the heroes' tools in, none of the enemies' tricks is in either.

| The enemies' numbers | Rules v0.3 | The d20 core, tuned |
| --- | --- | --- |
| Damage of a normal enemy and of a mini-boss | × 1.48 | × 1.39 |
| Damage of a boss | × 1.52 | × 1.60 |
| Health of a normal enemy, a mini-boss, a boss | × 0.8, × 2.25, × 3.6 | The same |
| Health in acts 2 and 3 | × 1.06, × 1.12 | × 1.27, × 1.57 |
| Damage in acts 2 and 3 | × 1.06, × 1.12 | As in act 1 |
| For each hero after the first | 6% more health, 12% more damage | 6% more health, 18.5% more damage |

The health step is new. With nothing taken off a hit for Guard or Ward, heroes outgrow enemy health: without the step, act 3's fights lasted 3.4 rounds and its boss 6.6.

| Whole runs, 1,000 each, by a player who slips on one turn in ten | Rules v0.3 | The d20 core |
| --- | --- | --- |
| Four heroes, two fails allowed | 66.0% | 65.9% |
| One hero and three allies, two fails allowed | 66.9% | 66.1% |
| The same two parties with one fail | 31.7%, 35.6% | 34.0%, 33.5% |
| The same two parties with three fails | 84.7%, 87.3% | 85.9%, 83.7% |
| Four heroes without a healer | 30.8% | 19.9% |
| One hero and three allies without a healer | 61.1% | 21.5% |
| Share of the lost fights that are boss fights | 78%, 70% | 43%, 65% |
| Minutes of a full run | 143, 135 | 132, 133 |

| Fights as a run meets them, in acts 1, 2 and 3 | v0.3, four heroes | The core, four heroes | The core, one hero and three allies |
| --- | --- | --- | --- |
| Normal fights won | 99.4, 98.3, 99.2% | 98.5, 95.6, 98.0% | 99.4, 97.6, 98.1% |
| Mini-bosses won | 99.0, 100, 100% | 95.2, 99.6, 99.7% | 98.5, 99.1, 99.6% |
| Bosses won | 70.7, 73.7, 81.2% | 73.6, 90.3, 94.7% | 76.0, 76.9, 84.7% |
| Rounds of a normal fight | 4.6, 4.7, 4.2 | 4.4, 5.0, 4.3 | 4.0, 4.6, 4.2 |
| Rounds of a boss fight | 10.6, 10.8, 10.1 | 10.8, 11.3, 10.4 | 12.1, 11.5, 11.3 |
| Health left when a boss is beaten | 41, 42, 45% | 67, 68, 71% | 61, 58, 59% |

| The dice and the ranks in play, for four heroes | In 1,000 runs |
| --- | --- |
| The party's rolls | Crit 7.4%, hit 72.2%, graze 17.5%, miss 3.0% |
| The enemies' rolls | Crit 4.6%, hit 47.0%, graze 24.4%, miss 24.1% |
| Rolls read in a fight | 20 of the party's and 10 of the enemies' |
| Flips used in a fight | 1.8. One hero with three allies: 0.6 |
| Enemy attacks read against the back rank | 22%, for 23% of the damage taken |
| Of the members who fell, those who stood in the back rank | 43% |
| Party turns | A skill 69%, a Strike 15%, the Signature 15%, Guard 0.9% |
| Enemy turns lost to a Stagger | 13.5%. Under v0.3: 3.0% |
| Orders that repeat the last one | 10.8%. Under v0.3: 11.0% |

| In a full run | Rules v0.3 | The core, four heroes | The core, one hero and three allies |
| --- | --- | --- | --- |
| Camps | 17 | 12.0, two of them feasts after a boss | 14.0 |
| Breathers | None | 3.4 | 5.0 |
| Stages after which the party went on | 9, each with an event | 11.7 | 8.2 |
| Potions bought | 43 to 48 | 31 | 35 |
| Dice the Dungeon gained | None | 10.0 | 12.0 |
| Fights with an elite or an ambush from those dice | None | 27% | 30% |
| Doors taken: elite, treasure, trap, shrine | None | 5.9, 2.7, 2.6, 3.4 | 6.4, 2.8, 2.6, 3.3 |

The counts include the stages played again after a loss.

| Runs cleared by four heroes, with v0.3 in brackets | The player never slips | Slips on one turn in ten | Slips on one turn in five |
| --- | --- | --- | --- |
| The base game | 85% (89%) | 65% (68%) | 44% (24%) |
| Tier 1: 3% more enemy damage | 74% (85%) | 61% (53%) | 32% (13%) |
| Tier 2 | 65% (72%) | 45% (35%) | 26% (4%) |
| Tier 3 | 55% (49%) | 34% (17%) | 17% (1%) |
| Tier 4 | 49% (42%) | 26% (11%) | 12% (0%) |

Each cell is 500 runs.

| One change to the tuned core, 500 runs each | Four heroes | One hero and three allies |
| --- | --- | --- |
| None | 64.6% | 67.0% |
| No flips | 41.0% | 54.8% |
| Guard also halves the damage, as it does in v0.3 | 83.4% | 78.4% |
| A rider on the whole roll, as first drafted | 74.6% | 67.0% |
| A roll for each target of a move | 61.0% | 61.0% |
| No cover for the back rank | 64.4% | 62.6% |
| Enemies with range aim at anyone | 76.0% | 68.4% |
| No doors | 39.4% | 11.8% |
| An elite leaves no food | 42.4% | 20.4% |
| Three normal fights in ten leave a food as well | 68.4% | 71.0% |
| The Dungeon gains no dice | 72.2% | 81.0% |
| No breather | 58.2% | 45.0% |
| A level-up chosen at a camp | 65.2% | 49.2% |
| The fallen get up when the party goes on | 68.0% | 64.8% |
| A free camp after every stage, as in v0.3 | 93.8% | 93.2% |

**What it found**

1. **It tunes.** Both parties reach 66% with enemies that hit 6% softer, bosses that hit 5% harder, and a step of 18.5% for each further hero.
2. **Risk moves out of the boss fight.** Boss fights were 78% of the fights four heroes lost and are 43% now. Four heroes lose 4.4% of act 2's normal fights, where v0.3 has 1.7%.
3. **The die narrows the gap between players.** A newcomer who slips on one turn in five clears 44% of runs, where v0.3 gives 24%. A tier costs about 10 points, where it cost 15.
4. **The flip is the strongest tool in the core.** Without it four heroes clear 41%. It is also why four heroes need the larger step: allies have no flips.
5. **Rests carry the difficulty.** With a free camp after every stage the same enemies are beaten in 94% of runs. The party camps 12 times where v0.3 camps 17, and goes on after 12 stages.
6. **Food does not limit the camps, and elites feed them.** More food adds 4 points. Without an elite's food the two parties clear 42% and 20%.
7. **The Dungeon's dice cost 8 and 14 points.** The breather is worth 6 and 22.
8. **Without a healer a party clears one run in five.** Both causes were measured. A lone caster in the back rank draws every arrow: with range aiming at anyone, the two parties clear 41% and 30%. And rests have a price: with free camps they clear 68% and 73%.
9. **A Stagger takes 13.5% of the enemies' turns**, against 3.0% under v0.3.
10. **Guard is pressed on 0.9% of turns**, against 3.1% under v0.3.
11. **The order roll fades with level.** The Tank acts before a Wolf 34% of the time at level 1 and 4% at level 15, because Speed grows and the d20 does not.
12. **Bosses of acts 2 and 3 are soft for four heroes:** 90% and 95% of them are beaten.

**Changed in this draft by these runs**

- A blade's rider needs the die alone, without the bonus, to meet the Ward. On the whole roll, a Stagger took 18.5% of the enemies' turns.
- An enemy with range aims at the back rank, and within it each move keeps its own aim: an archer's Shot the weakest, a Hex by Threat.
- A level-up comes where it is earned, as today. Chosen at a camp, it cost the party of one hero 18 points, and three of its fights a run were fought a level behind.
- Armour and Ward are set by the class or the creature, as Resolve and Threat are today. Health and mana still come from the attributes. So did Speed at that step.
- Enemy health rises by a further 20% an act.

**The model's own numbers.** Where this draft had none, the model set one so that there was something to play. All of them are first numbers.

| Part | The model's number |
| --- | --- |
| Food | Two at the start. One from each mini-boss, boss and elite. Five held at most |
| A breather | 30% of health back and the fallen up at 25%, once between two camps |
| A feast | An act's boss leaves a camp that costs no food and gives the Dungeon no die |
| The Dungeon's dice | One for each paid camp. A 34% chance that one is spent in a room, and all at the act's boss |
| The five affixes, in turns | Armoured: health × 1.75. Swift: 10 more on its order roll. Regenerating: 10% of its health at its turn if nothing hurt it. Vengeful: its Power on whoever killed it. Splitting: two at 40% of its health |
| An ambush | The enemies all act before the party in round 1 |
| Doors | Two before each normal stage. By weight: no tell 55, elite 18, treasure 9, trap 9, shrine 9 |
| What a door gives | Elite: one enemy with an affix, and a food. Treasure: a potion. Shrine: 20% of health. Trap: d20 + 5 against 12. Passed, each enemy loses 15% of its health; failed, each member does |
| A Volley | Power × 0.7 on the whole back rank, from act 2 |
| Armour and Ward of units the paper games did not have | Bear 14 and 12, Owl 12 and 15, Aberrant Brute 13 and 14, Trork Chieftain 15 and 15. Ward of the Wolf 11 and of the Zombie 10 |

**Limits.** The simulated player follows fixed rules at doors and rests, and does not weigh the Dungeon's dice. None of the heroes' tools and none of the enemies' tricks is in, so every number moves again with each slice. Read the clear rates as where the dial stands, not as a forecast.

The model, its checks and every table: [rules/rules_d20.py](https://github.com/Fragmented13/FragmentRPG/blob/main/rules/rules_d20.py) and [rules/results/d20](https://github.com/Fragmented13/FragmentRPG/tree/main/rules/results/d20) in the repository.

## Your calls and the first slice in the simulator

Your three calls and the first slice went into the model on Dec 10, late: a class power for each hero and a trick for each creature. It is tuned again, and both test parties clear 66% of runs. The enemies now hit as hard as they do under v0.3.

**Your three calls, each alone at step 2's numbers.** Runs cleared, 500 runs each.

| The change | Four heroes | One hero and three allies |
| --- | --- | --- |
| None: the core as step 2 left it | 64.6% | 67.0% |
| A Stagger weakens the next roll: the lower of two dice, 5 off | 64.6% | 67.0% |
| The same with nothing taken off | 57.8% | 67.0% |
| Guard also halves the damage | 83.4% | 78.4% |
| Speed set by the class | 74.2% | 65.2% |
| All three calls | 82.0% | 79.0% |

The party of one hero has no move that Staggers, so its Stagger rows do not move. Your 5 off is what keeps a Stagger worth pressing: a Staggered blade does about 30% of its usual damage against Armour 14, and a Staggered spell about 70% against Ward 14.

**The class powers, as the model plays them.** Each has two uses until the next camp. A breather and going on give none back. A turn has one quick action, so a quick power takes the potion's place that turn. Allies have none.

| Class power | What it does | When the simulated player uses it |
| --- | --- | --- |
| Tank, Grit | Quick. A fifth of his health back | Under 55% of his health |
| Warrior, Onrush | A second action this turn | Once a fight, on a skill he pays for or a likely kill. At a mini-boss or a boss, every use he has |
| Mage, Draw Deep | Quick. A quarter of her mana back | Under a quarter of her mana |
| Healer, Daybreak | Her action. One roll, read against the Ward of each undead. On a hit it cowers for 2 turns: it does not act, and it is freed when hurt | Once a fight, when it holds more than her best skill would do |

The two quick mends follow the paper games: 20 health of the Tank's 96, and 16 mana of the Mage's 64, at level 3. Daybreak grazes like any spell, and a graze lands no keyword, so a graze holds nothing.

**The tricks, as the model plays them.** Each creature has its trick from the first stage.

| Creature | Its trick in the model |
| --- | --- |
| Trork Warrior | Two dice, the higher kept, on its attacks and on attacks on it. Guard cancels its edge |
| Wolf | Two dice, the higher kept, while another enemy shares its rank. About one move in four is a Pounce, a blow at the back rank. The party's own Wolf has the pack as its passive |
| Zombie | Brought to 0 it stands at 1, unless the blow was fire, light, a crit, or its die showed 11 or more |
| Skeleton Archer | A blunt blow counts double. Until a class holds a weapon, blunt means the Tank's Shield Bash and Slam |
| Ghoul | Its Rend numbs when the die alone meets the target's Ward. That member's next turn is a Strike or a Guard |
| Trork Doctor Witch | Stands in the back and mends, as in the core. Her chant waits for act 2's slice |

**Tuned again.** Enemy health is as at step 2. The damage was found on 1,000 runs for each party.

| The enemies' damage | Rules v0.3 | The core at step 2 | With your calls and the slice |
| --- | --- | --- | --- |
| A normal enemy and a mini-boss | × 1.48 | × 1.39 | × 1.50 |
| A boss | × 1.52 | × 1.60 | × 1.73 |
| For each hero after the first | 12% more | 18.5% more | 19% more |

| Whole runs, 1,000 each, by a player who slips on one turn in ten | Rules v0.3 | The core at step 2 | Now |
| --- | --- | --- | --- |
| Four heroes, two fails allowed | 66.0% | 65.9% | 65.9% |
| One hero and three allies, two fails allowed | 66.9% | 66.1% | 66.8% |
| The same two parties with one fail | 31.7%, 35.6% | 34.0%, 33.5% | 33.1%, 34.1% |
| The same two parties with three fails | 84.7%, 87.3% | 85.9%, 83.7% | 86.0%, 83.7% |
| Four heroes without a healer | 30.8% | 19.9% | 32.8% |
| One hero and three allies without a healer | 61.1% | 21.5% | 30.0% |
| Share of the lost fights that are boss fights | 78%, 70% | 43%, 65% | 33%, 57% |
| Minutes of a full run | 143, 135 | 132, 133 | 131, 125 |

| Fights as a run meets them, in acts 1, 2 and 3 | Four heroes | One hero and three allies |
| --- | --- | --- |
| Normal fights won | 98.5, 94.1, 97.8% | 99.5, 96.7, 97.9% |
| Mini-bosses won | 97.4, 99.4, 100% | 99.3, 98.3, 98.8% |
| Bosses won | 80.9, 91.2, 94.3% | 78.2, 80.5, 86.5% |
| Rounds of a normal fight | 4.2, 4.8, 4.0 | 3.8, 4.3, 3.8 |
| Rounds of a boss fight | 10.6, 10.9, 10.0 | 12.0, 11.4, 10.4 |
| Health left when a boss is beaten | 68, 69, 70% | 65, 60, 61% |

| In play, for four heroes | In 1,000 runs |
| --- | --- |
| Party turns | A skill 64%, a Strike 14%, the Signature 15%, Guard 4.6%, Daybreak 2.4% |
| Enemy turns whose roll a Stagger weakened | 7.0% |
| Enemy turns spent cowering | 5.0% |
| Class powers used in a full run | Grit 20, Onrush 24, Draw Deep 15, Daybreak 13, of about 26 each |
| A Zombie stands back up | Once in 17 fights |
| A Rend numbs | Once in 8 fights |
| Flips used in a fight | 1.7. One hero with three allies: 0.6 |
| Enemy attacks read against the back rank | 20%, for 22% of the damage taken |
| Camps, breathers and stages gone on from, in a full run | 11.9, 3.4 and 11.7 |

| One change to the tuned model, 500 runs each | Four heroes | One hero and three allies |
| --- | --- | --- |
| None | 67.6% | 65.4% |
| No class powers | 46.4% | 64.6% |
| No Grit | 57.2% | 65.4% |
| No Onrush | 61.2% | 65.4% |
| No Draw Deep | 63.4% | 64.6% |
| No Daybreak | 63.2% | 65.4% |
| One use of a power a camp | 57.6% | 67.4% |
| Three uses a camp | 72.6% | 66.2% |
| No tricks | 74.0% | 64.4% |
| No wild swings | 67.0% | 71.2% |
| No pack for any Wolf | 72.4% | 58.8% |
| No pack for the party's Wolf | 67.6% | 58.8% |
| No Pounce | 69.2% | 69.2% |
| Zombies fall like anyone | 66.4% | 66.4% |
| No numbing Rend | 64.2% | 70.0% |
| The witch chants from act 2 | 54.0% | 58.4% |
| The Chieftain swings wild too | 42.4% | 42.0% |
| A Stagger takes the action, as before your call | 70.6% | 65.4% |
| A Stagger with nothing taken off | 63.4% | 65.4% |
| Guard as the lower die alone | 45.4% | 44.8% |
| Speed from Agility, as before your call | 62.8% | 63.8% |
| No flips | 49.0% | 61.2% |

**What it found**

1. **It tunes again, at v0.3's own hit.** A normal enemy hits × 1.50 where v0.3 has × 1.48. Your Guard, the fixed Speed and the class powers pay for the tricks and more.
2. **Guard is a key worth pressing.** It is pressed on 4.6% of turns, against 0.9% at step 2 and 3.1% under v0.3. Without the halving both parties clear 45%.
3. **Your Stagger holds its worth.** At step 2's numbers it cleared as many runs as the Stagger that took a turn. In the tuned model that old Stagger would be 3 points better, which is inside the noise. With nothing taken off it is 4 points worse.
4. **The order roll matters in every act.** The Tank acts before a Wolf 34% of the time at any level. The fixed Speed is worth 5 points to four heroes.
5. **The four class powers are worth 21 points to four heroes.** Grit 10, Onrush 6, Draw Deep 4, Daybreak 4. One use a camp costs 10 points, and a third use adds 5.
6. **A hero with three allies gains almost nothing from them.** That party has one power, and Draw Deep is worth about a point. Its Wolf's pack is worth 7.
7. **The tricks cost four heroes 6 points together.** They cost the party with allies nothing, because its own Wolf has the pack. Wild swings cut both ways: they cost four heroes nothing and the party with allies 6 points.
8. **For four heroes the risk sits in normal fights.** 64% of their lost fights are normal fights, and 5.9% of act 2's are lost. Bosses of acts 2 and 3 are still soft for them: 91% and 94% are beaten.
9. **Without a healer: one run in three.** 32.8% and 30.0%, up from 19.9% and 21.5% at step 2. Four heroes are back at v0.3's 30.8%. The party with allies is at half of v0.3's 61.1%.
10. **The gap between players stays narrow.** A player who slips on one turn in five clears 40%, where v0.3 gives 24%. A tier costs about 9 points, where it cost 15.

**Left out, with what they would cost**

- **The Chieftain's wild swings.** He is a Trork. With them both parties clear 42%, and boss fights are 65% and 76% of the lost fights again. He stays plain for now: on Dec 11 you left the call to me. A later pass on bosses will try him wild only while he is enraged.
- **The witch's chant.** A d4 on every other enemy's roll from act 2 costs 14 and 7 points. The draft's rule is that a trick arrives with the heroes' tools, and act 2's tools are not in yet.

**Limits.** A row of 500 runs is good to about 2 points, so a difference under 4 says little. The simulated player uses each power by one fixed rule. The bar's limit of five skills is not played: a hero uses every skill of its level, and its power besides. The mini-boss and the boss have no trick. With Speed set by the class, Agility feeds nothing.

Every table, and the step-2 tables beside them: [rules/results/d20](https://github.com/Fragmented13/FragmentRPG/tree/main/rules/results/d20) in the repository.

## Sidesteps and the first reactions in the simulator

The sidestep and a first reaction for each class went into the model on Dec 11, and it is tuned again: both test parties clear 67% of runs. It took 17% more enemy damage, the largest step so far. Blows are heavy now, and the sidestep is what keeps the worst of them off.

**As the model plays them.** All five fire by themselves.

| Tool | In the model | How often, four heroes |
| --- | --- | --- |
| Sidestep, every party member | A hit or a crit that would take a third of your health or more, past any shield, grazes instead. One a rest for every 5 Agility. Back at a camp | 0.8 a fight. One hero with three allies: 1.5 |
| Step In, Tank | The round's first attack on an ally in his rank keeps the lower of two dice | 1.4 a fight |
| Payback, Warrior | An attack on him that shows 5 or less is answered with a Strike once it is done, if he can reach the attacker. Once a round | 0.7 a fight |
| Afterglow, Mage | A spell she pays for that shows 15 or more lands again, at half of what it did | 1.2 a fight |
| Vigil, Healer | A blow that leaves an ally under a third of their health is answered with a mend of 0.6 of her Magic, for 5 mana. Once a round | 1.2 a fight |

| Sidesteps a rest | Level 1 | Level 5 | Level 10 | Level 15 |
| --- | --- | --- | --- | --- |
| Tank | 0 | 0 | 1 | 1 |
| Warrior | 0 | 1 | 1 | 2 |
| Mage, Healer | 0 | 1 | 1 | 1 |
| The party's Wolf | 1 | 2 | 3 | 4 |
| The party's Owl | 0 | 1 | 2 | 2 |
| The party's Bear | 0 | 0 | 1 | 1 |

**Four first drafts the simulator changed.** Each is still in the model behind a key, and each row's numbers are in the table of single changes below.

| First draft | What the simulator found | Now |
| --- | --- | --- |
| A sidestep for every 3 Agility, for heroes alone | At the first slice's numbers it took four heroes from 65% to 88% on its own. In the tuned model it would give 83% and 89% | One for every 5. Allies have them too, since their Agility would feed nothing otherwise |
| Afterglow gives the spell's mana back | Worth nothing that shows: she is seldom out of mana | The spell lands again at half strength |
| Vigil stands the first fallen ally back up | Once a camp it is worth 16 points to four heroes, as much as the other three together, and a party without a healer has nothing like it | A small mend, worth 7 |
| Step In for either rank | Worth 11 points | His own rank, worth 5. The wide one stays the Warden's |

**Tuned again.** Enemy health is unchanged. The damage was found on 1,000 runs for each party.

| The enemies' damage | Rules v0.3 | The core at step 2 | The first slice | Now |
| --- | --- | --- | --- | --- |
| A normal enemy and a mini-boss | × 1.48 | × 1.39 | × 1.50 | × 1.76 |
| A boss | × 1.52 | × 1.60 | × 1.73 | × 2.02 |
| For each hero after the first | 12% more | 18.5% more | 19% more | 20% more |

| Whole runs, 1,000 each, by a player who slips on one turn in ten | Rules v0.3 | The first slice | Now |
| --- | --- | --- | --- |
| Four heroes, two fails allowed | 66.0% | 65.9% | 66.9% |
| One hero and three allies, two fails allowed | 66.9% | 66.8% | 67.5% |
| The same two parties with one fail | 31.7%, 35.6% | 33.1%, 34.1% | 33.4%, 33.4% |
| The same two parties with three fails | 84.7%, 87.3% | 86.0%, 83.7% | 87.3%, 86.3% |
| Four heroes without a healer | 30.8% | 32.8% | 48.1% |
| One hero and three allies without a healer | 61.1% | 30.0% | 53.8% |
| Share of the lost fights that are boss fights | 78%, 70% | 33%, 57% | 23%, 44% |
| Minutes of a full run | 143, 135 | 131, 125 | 122, 118 |

| Fights as a run meets them, in acts 1, 2 and 3 | Four heroes | One hero and three allies |
| --- | --- | --- |
| Normal fights won | 98.1, 93.3, 97.8% | 98.7, 95.5, 97.9% |
| Mini-bosses won | 96.6, 99.4, 99.9% | 97.8, 98.7, 99.7% |
| Bosses won | 84.6, 94.8, 97.4% | 76.7, 87.0, 94.1% |
| Rounds of a normal fight | 4.1, 4.6, 3.8 | 3.8, 4.1, 3.5 |
| Rounds of a boss fight | 9.5, 9.2, 8.3 | 11.1, 9.8, 8.9 |
| Health left when a boss is beaten | 70, 72, 74% | 65, 63, 65% |

| One change to the tuned model, 500 runs each | Four heroes | One hero and three allies |
| --- | --- | --- |
| None | 66.4% | 67.8% |
| No sidesteps | 43.2% | 27.2% |
| A sidestep for every 3 Agility | 83.4% | 88.8% |
| A sidestep for every 4 Agility | 75.0% | 73.8% |
| Sidesteps for heroes alone | 66.4% | 36.8% |
| No reactions | 38.2% | 56.6% |
| No Step In | 61.4% | 67.8% |
| Step In for either rank | 72.2% | 67.8% |
| No Payback | 62.2% | 67.8% |
| No Afterglow | 60.2% | 56.6% |
| Afterglow as mana back | 59.2% | 57.2% |
| No Vigil | 59.0% | 67.8% |
| A fallen ally stood back up once a camp, in Vigil's place | 74.6% | 67.8% |
| No class powers | 50.0% | 62.8% |
| No tricks | 74.0% | 64.6% |
| No flips | 54.2% | 56.8% |
| Guard as the lower die alone | 47.2% | 44.6% |
| The witch chants from act 2 | 51.2% | 57.2% |
| The Chieftain swings wild too | 44.2% | 44.6% |

**What it found**

1. **It tunes, with the largest step so far.** A normal enemy hits × 1.76: 17% more than at the first slice and 19% more than under v0.3. Five new ways to blunt a blow are paid for with heavier blows.
2. **The sidestep is the biggest single tool in the draft.** Without it four heroes clear 43% and the hero with allies 27%. One for every 4 Agility would add 9 and 6 points. One for every 3 would add 17 and 21.
3. **The party with allies lives on its allies' sidesteps.** With heroes alone sidestepping it clears 37%.
4. **The four reactions are close in worth to four heroes.** Vigil 7 points, Afterglow 6, Step In 5, Payback 4, and 28 together.
5. **Afterglow carries the hero with allies.** It is worth 11 points there, since her spells are most of that party's damage.
6. **Without a healer: about one run in two.** 48.1% and 53.8%, from 32.8% and 30.0% at the first slice. Sidesteps help every party alike. This is the first of the slices your answer on the healer waited for.
7. **For four heroes the risk sits in normal fights even more.** 73% of their lost fights are normal fights, and 6.7% of act 2's are lost. Their bosses are softer still: 85%, 95% and 97% are beaten. The boss needs its own pass.
8. **Runs are shorter.** 122 and 118 minutes, from 131 and 125.
9. **The earlier tools hold their worth for four heroes.** Class powers 16 points, flips 12, the halving in Guard 19.
10. **The gap between players stays narrow.** Four heroes who slip on one turn in five clear 44%. A tier costs about 8 points.

**Limits.** A row of 500 runs is good to about 2 points, so a difference under 4 says little. A sidestep fires on the first heavy blow that comes: nobody can save one for later, in the model or in the rule. The simulated player does not flip for an echo. Enemies have no sidesteps, so their Agility feeds nothing. The bar's limit of five skills is still not played.

Every table is in [rules/results/d20](https://github.com/Fragmented13/FragmentRPG/tree/main/rules/results/d20) in the repository. The first slice's tables and step 2's are in its folders slice1 and core.

## More results on the die: your ladder

**Decided on Dec 12: B, with a 20 that does a quarter more** (your words: "Yea I agree with you with that; Think B is best"). The rest of this section is the measure it was chosen by. It is in the model and the Java rules since Dec 12, with the Onrush declared first, and tuned again: enemy damage x 1.79 (a boss x 2.05; 20% more for each hero after the first, as before), and four heroes clear 68.2% of 1,000 runs, a hero with three allies 66.3% (Dec 11: 66.9 and 67.5 at x 1.76 and 2.02).

What it changed, by the model's tables: the party crits on 16.5% of its rolls (8.0% on Dec 11) and the enemies as before; without the ladder both parties clear about 5 points fewer runs at the new numbers; a 20 that does a quarter more is the enemies' too, and on Dec 11's numbers it cost the party about 4 points (the damage is tuned around it). Parties without a healer gain most: they clear 60.2% and 63.6% (Dec 11: 48.1 and 53.8), so a healer is worth about 8 and 3 points now, where it was worth 19 and 14. The Onrush declared first is worth about what it was taken after (inside the noise), and the Warrior uses it as often.

On Dec 11 you proposed a wider crit and a fifth result: 1 to 4 misses, 5 to 8 does half, 9 to 16 hits, 17 to 19 crits, and a 20 is a better crit. It is proposed, not decided. The model holds it behind switches that are off, and the simulator has played it both ways below.

| The die shows | Today, against Armour 14 | Your ladder |
| --- | --- | --- |
| 1 to 4 | Miss | Miss |
| 5 to 8 | Graze: half | Half |
| 9 to 16 | Hit | Hit |
| 17 to 19 | Hit | Crit |
| 20 | Crit | A better crit |

The lower bands move with the target: a 4 already hits a Zombie (Armour 9), and 1 to 6 miss the Tank (Armour 16). A spell never misses outright.

**Where stats come in.** You asked whether 1,000 Strength and a 4 should still miss. It does today. The die is read against the target's Armour or Ward, which belong to the class or the creature and never grow, and everyone adds the same 5. If Might moved the die, a strong hero would stop missing and the die would matter least late in a run, or enemy Armour would grow at the same pace and nothing would change.

| Stat | What it feeds in the model |
| --- | --- |
| Might | A blade's damage, and how big a crit is: 1.5 times and 0.02 more a point. The Warrior's crit is 1.64 times at level 1 and 1.90 at level 15 |
| Mind | A spell's damage |
| Vitality | Health |
| Spirit | Mana |
| Luck | Flips: one for every 2 points. The Warrior has 1 at level 1 and 4 at level 15 |
| Agility | Sidesteps: one for every 5 points |

No stat makes a good roll more likely. Your ladder can fill that gap, in one of two ways.

- **A, for everyone from the start.** Every die that shows 17 or more and hits is a crit, for heroes, allies and enemies. A 20 does a quarter more than a crit.
- **B, earned.** The die starts with a crit on 20 alone. A party member's crit starts one face lower for every 3 points of Luck, by three faces at the most. Enemies stay at 20. By that rule the Warrior crits from 19 at level 1, from 18 at level 8 and from 17 at level 15; the Tank from 19 at level 3 and 18 at level 15; the Mage from 19 at level 4 and 18 at level 14; the Healer from 19 at level 13.

**In the simulator.** Full runs cleared, of 1,000 for each party.

| The rule | Four heroes | A hero with three allies |
| --- | --- | --- |
| Today | 66.9% | 67.5% |
| A: everyone from 17, a 20 does a quarter more | 50.2% | 52.8% |
| The party alone from 17 | 81.3% | 87.4% |
| The enemies alone from 17 | 31.2% | 29.2% |
| A, with enemy damage 10% lower | 74.0% | 76.0% |
| B: by Luck, enemies at 20 | 71.3% | 73.5% |
| B, and a 20 does a quarter more | 67.6% | 69.7% |
| A 20 does a quarter more, nothing else | 65.4% | 66.9% |

1. For everyone, the ladder makes a run about 15 points harder. The enemies' crits cost more runs than the party's win: a crit on a hero is health lost, and a crit on a creature that was about to fall is wasted.
2. To stay as hard as today, A needs enemy damage about 7% lower, by the two rows above. Plain hits get softer and one blow in five is a crit: a swingier game. A full run is about 12 minutes shorter.
3. B is worth 4 to 6 points to the party and needs next to no tuning. With a stronger 20, both parties are within about 2 points of today.
4. A stronger 20 by itself moves about 1 point, which is inside the noise. Inside B it costs the party about 4: an enemy's 20 hurts more than a hero's helps.

Limits: 1,000 runs carry about 1.5 points of noise. One face for every 4 Luck gives the same as every 3 within that noise (72.0% and 71.8%). In B the allies have the rule too, by their own Luck.

## Styles in the simulator

Styles went into the model on Dec 13 as a proposal, off until your calls that evening; what they became is in the next section. Taken as the simulated player takes them, they lift four heroes from 65.6% to 72.5% of runs, and leave the Mage with three allies at 67.3%. As drafted, the Berserker, the Ice Mage and the Juggernaut do little or harm; a second draft for each is measured below, and your calls are at the end of this tab.

**How the model plays them.** A deed counts from stage 10, the start of act 2, where the tools table above has styles arrive. After a won fight, a hero with no style takes the first of its class's two whose deed that fight saw, once a run. A lost fight sends the run back to its checkpoint, and a style taken since then goes back with it.

| Style | Its rule in the model | Its deed | Four heroes, 4,000 runs: deed done, its median stage; style taken | How often, worn from the start (a fight) |
| --- | --- | --- | --- | --- |
| Fire Mage | A spell of hers whose die shows 13 to 15 also burns, as a Fireball does. A burning creature she kills passes its burn to the next in its rank | She kills a creature with a fire spell | 89%, stage 11; 60% | 1.0 burns, 0.3 passed on |
| Ice Mage | A creature she has chilled keeps the lower of two dice, in place of a d4 off, and loses its action on a 4 or less | A chilled creature is killed | 87%, stage 11; 35% | 0.15 actions lost |
| Berserker | He rolls two dice and keeps the higher, and so does whoever strikes him. Under half his health his blows do a quarter more | A fight is won after he fell under half his health | 86%, stage 12; 30% | Every roll of his and against him |
| Crusader | Once a fight, after a hit of his is seen, it does half again as much, as light. An ally in his rank has 2 more Armour against blows, claws and arrows | He kills an undead | 90%, stage 10; 66% | 0.8 smites |
| Dawn Priest | A mend of hers, Vigil included, owes her two dice on her next Smite | One Daybreak holds two undead | 88%, stage 11; 85% | 0.7 Smites on two dice |
| Seer | At each camp she rolls two d20 and keeps them. On her turn she may place one on an enemy's shown attack or on her own roll | A third camp in act 2 or later | 78%, stage 17; 4% | 0.2 dice on an enemy's attack, 0.4 on her own roll |
| Warden | His Step In covers an ally in either rank | He steps in three times in one fight | 78%, stage 17; 52% | 2.2 Step Ins, from 1.3 |
| Juggernaut | Each hit on him puts a d4 on his next roll, three at the most | Five hits on him in one fight | 51%, stage 13; 31% | 1.3 d4s |

For the Mage with three allies, the Fire Mage's deed is done in 88% of runs at stage 10 and taken in 77%; the Ice Mage's in 82% at stage 14, taken in 14%.

**What each style is worth, worn from the start**, as a run that unlocked it would start. Points of runs cleared against today's 65.6% for four heroes; in brackets, against 67.2% for the Mage with three allies. 4,000 runs a row.

| Class | First style | Worth | Second style | Worth |
| --- | --- | --- | --- | --- |
| Mage | Fire Mage | +3.7 (+1.8) | Ice Mage | +0.8 (+2.1) |
| Warrior | Berserker | −3.6 | Crusader | +11.3 |
| Healer | Dawn Priest | +3.6 | Seer | +3.9 |
| Tank | Warden | +6.5 | Juggernaut | +2.0 |

**Second drafts**, each worn from the start and measured the same way.

| Second draft | Worth |
| --- | --- |
| Berserker: two dice against him only while he is under half his health | +9.2 |
| Berserker: never two dice against him | +12.8 |
| Ice Mage: her die's 13 to 15 also chill, as the Fire Mage's burn | +5.0 (+4.7) |
| Fire Mage: her die's 11 to 15 burn, not 13 to 15 | +2.0 (+2.3) |
| Juggernaut: keeps his Taunt at level 9 and lets Slam go | +1.3 |
| Juggernaut: each hit on him adds a quarter to his next blow, in place of a d4 | +1.9 |
| Juggernaut: each hit on him is an Armour for the rest of the fight, three at the most, in place of a d4 | +5.6 |

**As a run takes them.** 4,000 runs each, two fails allowed.

| Whole runs | Four heroes | The Mage with three allies |
| --- | --- | --- |
| Today, no styles | 65.6% | 67.2% |
| Styles, the first whose deed is done | 72.5% | 67.3% |
| Styles, and the witch's chant from act 2 | 64.3% | 58.9% |

**What it found**

1. **Styles lift four heroes 7 points, and the Mage with allies none.** Four heroes take up to four styles. The other party takes the Mage's alone, from stage 10.
2. **The Berserker costs his party as drafted.** He stands in front and is struck most, so the second die against him outweighs his own. With it only while he is under half his health, he is worth 9.2, beside the Crusader's 11.3.
3. **The Ice Mage's rule seldom fires.** It needs a creature already chilled, and only her Frost Bolt chills: 0.15 actions lost a fight. With her die's 13 to 15 also chilling, she is worth 5.0, beside the Fire Mage's 3.7.
4. **The Tank's own blows count for little.** A Juggernaut whose blows grow, by a d4 or by a quarter, adds about 2 points, Taunt kept or not. One who hardens, an Armour for each hit up to three, adds 5.6, beside the Warden's 6.5.
5. **The Healer's two are even.** The Dawn Priest adds 3.6, the Seer 3.9.
6. **Most deeds are done early in act 2.** Five are done in 86 to 90% of runs, at a median stage of 10 to 12. The Seer's and the Warden's come at stage 17, the Juggernaut's in half the runs.
7. **The first deed done decides the style.** The model takes the first offered, so the Healer is a Seer in 4% of runs: her deed comes six stages after the Dawn Priest's.
8. **The witch's chant costs more than styles give.** With both, 64.3% and 58.9%. So the chant waits for the rest of act 2's tools, as the tools table pairs them.
9. **A retune would raise the step for each hero after the first.** Styles lift heroes alone, so more base damage would take from the party with allies what it never got. Nothing is tuned before your calls.

**Limits.** A row of 4,000 runs is good to under a point, so a difference under 2 says little. The simulated player does not seek a deed or choose a style; a player who does would have one sooner. It places the Seer's dice by two thresholds (a 6 or less on the shown attack that would hurt most, a 15 or more on her own roll), and the Crusader smites a crit, a big creature or a blow his smite makes a kill. A style unlocked is played as one worn from stage 1: the model keeps no record across runs.

The tables are `styles.txt`, `styles_fires.txt` and a row of `parts.txt` in [rules/results/d20](https://github.com/Fragmented13/FragmentRPG/tree/main/rules/results/d20) in the repository; `rules/tools/styles_d20.py` makes the first two.

## Your calls on styles, as taken

Your four answers of Dec 13 (evening) are at the end of this tab. They are the rules since, in the model and in the game (0.1.50).

| Style | Its rule now |
| --- | --- |
| Berserker | Two dice, the higher, on his own attacks. Under half his health his blows do 25% more, and whoever strikes him rolls two dice too |
| Ice Mage | A spell of hers whose die shows 13 to 15 also chills. A chilled foe keeps the lower of two dice, and loses its action on a 4 or less |
| Juggernaut | Each hit that lands on him is +1 Armour for the rest of the fight, 3 at the most |

The other five stand as measured in "Styles in the simulator". A style is offered after the fight or the camp where its deed was done, from stage 10, with "Not now", and a hero takes one a run.

**The retune.** Styles lift heroes and not allies, so the step that makes enemies hit harder for each hero after the first goes from 20% to 22.3%. Two fails allowed, 1,000 runs:

|  | Four heroes | A hero, three allies | Four heroes, no healer | A hero, no healer |
| --- | --- | --- | --- | --- |
| Before styles | 65.1 | 65.4 | 56.3 | 61.6 |
| Styles, retuned | 66.9 | 66.6 | 66.1 | 62.5 |

**What moved.**

- For four heroes act 1 is harder and acts 2 and 3 easier: the step counts from stage 1, styles from stage 10. Act 1's boss is won 81.4% of the times it is met (84.2% before), act 2's 95.2% (92.7%).
- Four heroes without a healer gain most: a second Warrior stands in her place, and two Crusaders cover each other. A healer is now worth under a point to four heroes (8.8 before).
- A full run takes 111 minutes (114).

If act 1 should not get harder, the step can grow by act instead, smaller in act 1 and larger from act 2. The bosses' pass can measure that.

**In the game (0.1.50).** After the fight or camp where a deed was done, the road asks: a cell for each style offered, and "Not now". The style shows on the hero's plate in place of "Hero". A smite, a frozen swing and the Seer's placed die show as words; their art waits for the art pass. Two parts fire by themselves for now, by the simulated player's rules: the Seer puts a 6 or less on the worst blow an enemy shows and uses a 15 or more as her own next roll, and the Crusader smites a crit, a big foe, or a blow his smite turns into a kill. Not in yet: styles you unlocked kept between runs, and starting a run in one.

**Keeping styles open to change** (your note). Each style's numbers are rules of their own in the game's data: the faces that burn or chill, the smite, the Armour a hit, how many at most. One changes with no new code, and the simulator says what it does. A way to upgrade them would sit on the same numbers. A first draft: ranks I to III, a rank each time the style's deed is done again in a later fight.

| Style | I, when taken | II | III |
| --- | --- | --- | --- |
| Fire Mage | 13 to 15 burn | 12 to 15 | 11 to 15 |
| Ice Mage | 13 to 15 chill | 12 to 15 | 11 to 15, frozen on 5 or less |
| Berserker | +25% under half | +35% | +45% |
| Crusader | One smite, +50% | +75% | Two smites a fight |
| Dawn Priest | Two dice on her next Smite | And a d4 on it | And her next Strike too |
| Seer | Two kept dice | Three | Four |
| Warden | Step In for either rank | +1 Armour on whom he covers | Twice a round |
| Juggernaut | 3 hits at most | 4 | 5 |

Measured on 1,000 runs (Dec 13, late): four heroes clear 69.5 with ranks (66.9 without), the Mage with allies 66.1 (66.6). Most styles reach III within a few fights: with four heroes, the Fire Mage ends a run at III in 76 of the 90 runs she is taken, the Crusader in 86 of 94, the Warden in 79 of 86. The Juggernaut, whose deed is five hits in one fight, stays at I in 26 of 33. So each style needs its own count to climb before the ranks are worth tuning.

## Subclasses and spell upgrades: a proposal

Your idea of Dec 13 (21:04): "am thinking of taking that away and just having it like grimwilds ... you unlock that "style" "subclass" for future runes so instead of running mage you run fire mage/ ice mage/ etc. After unlocking the specific requirement ... and just have in game run like spell evolution/ Spell upgrade instead". So no style is taken during a run. A style becomes a subclass: its deed unlocks it once, for that player, and from then on it can be picked in place of its class as a run starts. During a run, heroes grow by spell upgrades. Both are in the simulator, switched off, and nothing of it is in the game.

### Subclasses

- **Unlocking**: the style's deed, done once in any run, unlocks it for good. The deeds are today's.
- **Picking**: as a run starts, each player picks the class, or one of its subclasses they have unlocked.
- **Its rule**: the style's rule as taken on Dec 13, from stage 1.
- **Its price**: each gives something up, so the plain class stays a real pick. Without one, a subclass from stage 1 was worth up to 10 points (the Crusader).

| Subclass | Gives up | Alone, four heroes (the Mage with allies) | Beside the upgrades |
| --- | --- | --- | --- |
| Fire Mage | Earth Armor | −1.3 (+3.2) | −0.5 (+4.0) |
| Ice Mage | Fireball; Frost Bolt from level 1 | 0.0 (+4.0) | −2.5 (−2.3) |
| Berserker | 2 Armour | +0.3 | 0.0 |
| Crusader | Payback, and his cover is +1 Armour | −0.7 | +4.9 |
| Dawn Priest | Circle | +1.3 | −0.5 |
| Seer | Her flips | +0.4 | +0.7 |
| Warden | Grit | +1.7 | +2.5 |
| Juggernaut | Grit | −0.1 | +3.1 |

Points against the plain class, the rest of the party plain, 1,000 runs a row with two fails allowed: "Alone" at today's numbers with no style during a run, "Beside the upgrades" at the retune below. A difference under 3 points is within the noise. Three first drafts were off and were changed: the Fire Mage giving up Frost Bolt (−5.3 and −5.7), the Crusader giving up Payback alone (+4.4), and the Warden giving up Taunt, which he lets go at level 9 anyway (+6.8).

Two findings:

- **Subclasses add up past their parts.** With every hero in a subclass, and the upgrades, the Fire Mage, the Crusader, the Dawn Priest and the Warden clear 78.9 (11.7 over the plain classes), while the Ice Mage, the Berserker, the Seer and the Juggernaut clear 66.9. The Crusader's cover and the Warden's Step In both guard the party, so the prices need a second pass with whole parties of subclasses.
- **The Fire Mage's rule does little for four heroes.** Every fire spell of hers burns already, so her 13 to 15 matter on her other spells only. A stronger rule may suit her better than a lighter price, such as her Burn hitting half again as hard.

### Spell upgrades

- **When**: at every even level, 2 to 14: seven picks a run. Odd levels still bring a new skill.
- **The offer**: three of the class's six upgrades, among those of use to the hero (its skill on the bar, its reaction, its power), each twice as likely if its tag is one the hero already holds, or its subclass's.
- **Ranks**: each pick is one rank more, up to III (II for Second Wind and Fortune). Rank III of three of them adds a twist.

| Class | Upgrade | Tag | Each rank |
| --- | --- | --- | --- |
| Mage | Kindle | Fire | Fire spells +10%; III: their Burn lasts a turn longer |
| Mage | Frostbite | Ice | Frost Bolt +15%; III: its Chill lasts a turn longer |
| Mage | Arcane Bolt | Arcane | Her Strike +20%; III: it brings half again the mana |
| Mage | Afterglow | Arcane | Her Afterglow lands at 10% more; III: on a 14 too |
| Mage | Deep Well | Arcane | 15% more mana |
| Mage | Draw Deeper | Arcane | Draw Deep brings back 10% more of her mana |
| Warrior | Heavy Hand | Blade | Heavy Blow +15% |
| Warrior | Wide Swing | Blade | Cleave, Shatter and Sunder +10% |
| Warrior | Keen Edge | Blade | His Strike +15% |
| Warrior | Riposte | Guard | Payback on a die one higher |
| Warrior | Second Wind | Fury | Onrush once more |
| Warrior | Thick Skin | Guard | 5% less damage taken |
| Healer | Greater Mend | Mend | Her heals +15% |
| Healer | Radiance | Light | Smite +15% |
| Healer | Holy Bolt | Light | Her Strike +20% |
| Healer | Watchful | Mend | Her Vigil mends 25% more |
| Healer | Long Dawn | Light | Daybreak holds a turn longer |
| Healer | Fortune | Fate | One flip more |
| Tank | Shield Slam | Shield | Shield Bash and Slam +15% |
| Tank | Bulwark | Shield | His shields +15% |
| Tank | Iron Will | Guard | Grit mends 5% more of his health |
| Tank | Challenge | Taunt | Taunt lasts a turn longer |
| Tank | Thick Skin | Guard | 5% less damage taken |
| Tank | Keen Edge | Blade | His Strike +15% |

**Measured.** At today's numbers, with no style during a run, upgrades lift four heroes from 59.8 to 80.9 and the Mage with allies from 65.4 to 74.1. **Retuned**: enemies hit 4% harder (x 1.86, and x 2.13 for a boss), and the step for each hero after the first is 25%. Four heroes then clear 67.2 and the Mage with allies 67.0, and a full run takes about 105 minutes (112 to 116 before).

Which the simulated player ends a run with (120 runs of four heroes): Greater Mend at III in 85, Thick Skin in 88, Iron Will in 76, Kindle and Wide Swing in 72. Frostbite, Arcane Bolt, Keen Edge, Holy Bolt, Long Dawn and Challenge it never takes, since it picks by a fixed order; a player who builds otherwise will see other numbers.

### What it changes

- **Goes**: the event during a run and "Not now" (in the game since 0.1.50), and the ranks draft.
- **Stays**: the eight rules and their deeds, as subclasses.
- **To build**: the model switched over, then the Java rules (the prices, the upgrades and their pick at even levels), a record per player of the subclasses unlocked, the pick of class or subclass as a run starts, and the upgrade pick on the road. Each upgrade needs a picture in the art pass.

## Not taken from the tabletop game

Only the shape is taken: a die you can see, a dungeon of choices, classes with a verb of their own, monsters with tricks. These stay out.

- An attack roll that misses a third of the time. Against Armour 14 one blow in five misses outright, and a spell never does. The Tank's 16 is the edge of that.
- A grid. Two ranks are the whole of position.
- Spell slots and bookkeeping. Mana stays the only resource.
- Free rests.
- Damage dice. One d20 says how well a blow lands, and the damage follows from that.
- Numbers on the die that climb with level.
- A roll to sneak. Scouting is a passive or an item.
- Its names, words and look. Every power and trick gets a name of our own.

## Order of work

Nothing is built from this tab until the rules model has played it. Five steps, each waiting on the one before.

1. You read this draft and answer the open questions below. Done on Dec 10 for the first thirteen.
2. The core goes into the rules model beside v0.3: the die, ranks, a rolled order, Armour and Ward, camps with food, doors. The simulator tunes it to today's target: a player who slips on one turn in ten clears about two runs in three. Done on Dec 10: the section above.
3. Your calls on what the simulator found are settled in the model, and the first slice is in with them: class powers and creature tricks. Done on Dec 10. The sidestep and the first reactions followed on Dec 11, so act 1's set is whole. You took the rules on Dec 11, and the Java rules were made the same day. They play the model's fights and runs roll for roll: 50 fight logs, six tables, 1,200 runs and one whole run of each party come out equal, line for line. Done on Dec 11.
4. The fight in the game gets the die and two ranks. P3.4, the party's moves, follows from the new list of moves. It started with a board, sent on Dec 11. Your word: a numbered move can also be clicked, Onrush is decided before the Warrior's blow, and the two ranks stand as columns. Done on Dec 12: the fight plays these rules in two columns since 0.1.32, a whole run since 0.1.39 and the bar's four skills since 0.1.46. A run saves at every road question since 0.1.48 (Dec 13). P3.4's look waits for the art pass, by your call of Dec 12.
5. Styles, trophies, dice as gear and camp actions come in slices, each through the simulator first. Styles went through it on Dec 13; you took them that evening, and the Java rules and the road have them since 0.1.50. Subclasses and spell upgrades, your idea of the same night, are through the simulator as a proposal.

The clear rates stand on a narrow edge today: 3% more enemy damage costs about 15 points. So the die means a full retune, and step 2 is where this draft is most likely to change.

## Open questions for you

You answered all thirteen below on Dec 10. The last one, taking the rules, you answered on Dec 11.

- [x] **Acts of seven stages.** Three acts of seven in place of nine, 21 stages for 27? An estimate, not a simulation: it takes about a fifth off a run, and deeper turns put about that back. Keep 9 for now
- [x] **Styles for the Healer and the Tank.** My drafts are Dawn Priest and Seer, Warden and Anvil. Keep, rename or replace? Good dont like anvil
- [x] **Changing style.** Where is a style changed: at the class's banner in the next camp? May a hero change again in the same run? As a "event" I think is fine, its changed where it happens no?
- [x] **A fallen hero.** Down until the fight ends, as today, or holding on with a roll each turn until someone raises them? Down until revived/ passive/item says so
- [x] **A breather.** A short rest between camps, with some health back and no powers, or only "go on" and "camp"? Breather is good
- [x] **The words.** "Advantage", "Armour" and the working names of powers and tricks: keep, or yours? What do you mean?

- [x] **A Stagger.** It takes 13.5% of the enemies' turns from four heroes, against 3% today. Keep it as it is, or make it soft: the Staggered unit keeps its action and rolls the lower of two dice? Soft, four heroes clear 50% at these numbers, so the enemies would then hit less hard. yes i think so do that but i also think include a debuff of like minus 5 of roll
- [x] **Guard.** As the lower die alone it is pressed on 0.9% of turns. Should it also halve the damage, as it does today? yea i think so
- [x] **The order.** Should the order roll use a Speed that does not grow with level, as Armour does not? yes i think thats fine maybe affected by like gear?
- [x] **Without a healer.** One run in five. Wait for the slices that bring mending and reactions to every class, or let range aim at anyone when one unit stands alone in the back?i think wait for 2ndry thing like you say mending/reactions
- [x] **The Tank's second style.** Anvil is out. A draft in its place is Juggernaut: each blow that lands on him puts a d4 on his next roll. Keep, or another idea? thats fine for now
- [x] **A second change.** May a hero change style twice in one run? if the opportunity is there i think or maybe not for now, maybe add it later after game is complete
- [x] **The names, asked again.** I made up some names while writing this tab. "Armour" is the number a blade must roll to hit. "Advantage" is rolling two dice and keeping the better one. Grit, Onrush, Draw Deep and Daybreak are the four class powers. Are they fine as working names, or do you want to name them yourself? ok i think am only confused on armour cause thats like 'deffense'... so i would need to roll a 12 armour to hit?? that doesnt make sense the others seem fine

- [x] **Agility.** With Speed set by the class, Agility feeds nothing: its other stat, Evasion, already merged into the roll. On Dec 11 you sent three usual jobs for it: turn order, evasion and dodge, accuracy and crits. My proposal is the second, as a count: Agility gives sidesteps a rest, as Luck gives flips. A sidestep fires by itself and turns a hit on you into a graze. Turn order stays with the class's Speed, by your call of Dec 10. Accuracy and crits stay on the die, whose numbers never grow. When a sidestep fires is for the simulator to settle, with the reactions. Yes, or another job?
  Your word of Dec 11: "Sure what you think is best". So Agility gives sidesteps, and they go into the model with each class's first reaction.
- [x] **The Chieftain.** He is a Trork, and wild swings would make him the run's hardest fight by far: both parties clear 42% with them. Keep him plain, or give him the swings and let me tune the rest down around him?
  Your word of Dec 11: "Chieftain for that so whatever you want". My call: he stays plain for now. When bosses get their own pass, the simulator tries him wild only while he is enraged, under half his health.
- [x] **Taking the rules.** The first reactions are in since Dec 11, and act 1's set is whole. Do you take these rules as the game's, so that the Java port and the die in the fight can start?
  Your word of Dec 11: "Go ahead". These rules are the game's rules. The Java rules are made to match the model first; the die and the two ranks in the fight follow, and nothing is installed in your game without your word.

The question open since the evening of Dec 11 was answered on Dec 12.

- [x] **Your ladder.** For everyone from the start (A), earned by Luck (B), or the die left as it is? My proposal is B, with a 20 that does a quarter more. More Luck then means better odds at the top of the die, a 4 still misses, and your 17 to 20 is where the Warrior ends up. The numbers are under "More results on the die: your ladder".
  Your answer, Dec 12: "Yea I agree with you with that; Think B is best". Taken as B as proposed, a 20 that does a quarter more included.

Four questions on styles were asked on Dec 13 and answered that evening. What they became is in "Your calls on styles, as taken".

- [x] **The Berserker.** As drafted, whoever strikes him rolls two dice too, and he costs four heroes 3.6 points. My proposal: two dice against him only while he is under half his health, when his own blows grow too. He is then worth 9.2. Yes, or another way? Whatever you think best
  Taken as proposed: two dice against him only while he is under half his health.
- [x] **The Ice Mage.** As drafted she is worth 0.8 points, since her rule needs a creature already chilled. My proposal: her die's 13 to 15 also chill, as the Fire Mage's 13 to 15 burn. She is then worth 5.0 to four heroes and 4.7 to the Mage with allies. Yes, or another way? Whatever you think
  Taken as proposed: her die's 13 to 15 also chill.
- [x] **The Juggernaut.** A d4 on the Tank's roll adds 2 points, since his blows are small, and keeping Taunt changes nothing. My proposal: each hit on him is an Armour for the rest of the fight, three at the most. He is then worth 5.6, beside the Warden's 6.5. Yes, or another way? Whay you think is best
  Taken as proposed: each hit on him is an Armour for the rest of the fight, three at the most.
- [x] **Taking a style.** The model takes the first style whose deed is done, so the Healer is a Seer in 4% of runs. In the game the event could ask, "Become a Dawn Priest?", with "Not now". My proposal: it asks, and "Not now" waits for the next deed of either style. Yes, or take it at once? Sounds good
  Taken: the event asks, and "Not now" waits for the next deed of either style.
- [x] One thing I wanted to say is keep these things malleable, if you put a system to expand these/upgrade you know?
  Yes. Each style's numbers are rules of their own in the game's data, so one changes with no new code. A draft of styles that upgrade is in "Your calls on styles, as taken", measured, and the question below asks what next.

One question on styles is open since Dec 13 (evening).

- [x] **Styles that grow.** Ranks I to III (the draft's table), measured: 2.6 points to four heroes as drafted, and most styles reach III within a few fights. Give each style its own count to climb and tune it, or keep styles as they are for now?
  Your word of Dec 13 (21:04): "am thinking of taking that away and just having it like grimwilds". The ranks are set aside; spell upgrades take their place in "Subclasses and spell upgrades: a proposal".

Three questions on subclasses and spell upgrades are open since Dec 13 (late).

- [ ] **The prices.** Do the subclasses' prices suit you, or would you have others? The Crusader and the Warden still come out ahead, most of all together.
- [ ] **The deeds.** Unlock with today's deeds, which most runs do by stage 11 without trying, or with harder ones?
- [ ] **The upgrades.** Seven picks a run at even levels, from six a class with ranks up to III: right, or more picks and a bigger pool?

## Cards that paint, knots and evolutions (Claude's call, Dec 16; yours to overrule)

You asked on Dec 16 for the game to be reviewed and built on without questions. The review found the 24 upgrades proposed above weak: sixteen are a percentage and nothing else, and one pick is nearly always right. This section replaces that pool. Subclasses with a price, as proposed above, stay. The tab "The review (Dec 16)" has the reasons and the full pools.

**The rule under it: paint, never push.** Growth may change what a face of the die does once it is rolled, and may ration tools that change a face (a flip, a d4 earned in the moment). It never adds to a roll and never lowers a target's Armour or Ward.

| Part | Rule |
| --- | --- |
| Cards | At every even level a hero is offered three cards of its class and takes one. An upgrade has ranks I to III. A knot has no ranks and is offered only while the hero holds both cards it ties |
| The first pool | Five upgrades and two knots a class: 28 cards. The review tab lists ten a class; the other twelve wait |
| The offer | Half the time the first card is a rank-up of something held. A card whose tag the hero holds, or its subclass's tag, has twice the weight. A knot that can be taken shows a third of the time, a third more each offer it did not show. One card is always new to the hero while one is left. No card at all: a potion |
| Evolutions | After a mini-boss or a boss is won, a skill evolves if the hero carries it, holds the card it needs at rank II, and has done its deed in this run where it has one: Glacier Lance wants one chilled enemy killed, Noon Smite two undead smitten, Quake Blow and Bell Ringer nothing more (since 0.2.1; before it, rank III and a deed each). Four to start: Frost Bolt into Glacier Lance, Heavy Blow into Quake Blow, Smite into Noon Smite, Shield Bash into Bell Ringer. Two a hero a run |
| With it | No style is offered in the middle of a run. A hero starts as a subclass it unlocked by its deed in an earlier run, and pays that subclass's price |

In the model this is the key `CARDS`. With it off, the rules of Dec 13 play as they did, roll for roll. The cards themselves are one data file that the model and the game both read, so a new card is a row and not new code. Measured at 1,000 runs: with the cards at the enemies' numbers of Dec 13, four heroes clear 70.2% and the Mage with allies 71.8%. With enemies 2% harder, 67.7% and 66.4%: that was 0.2.0. Since 0.2.1 an evolution asks for its card at rank II, because rank III and a deed had put it out of reach (0.28 evolutions a run for four heroes and 0.01 for the Mage with allies; now 1.77 and 0.26). Enemies were tuned again to that, to 1.832 and the bosses to 2.098: four heroes clear 67.8% and the Mage with allies 66.0% at 3,000 runs. That is what the game plays since 0.2.1 (installed Dec 16, booted, not yet seen in your game), as a named set of the model called play; the model's own defaults are still the rules of Dec 13 until the tables are made again.

## Elements, a chosen defence and enemies that read the party (Claude’s call, Dec 16; yours to overrule)

Since 0.3.0 the game plays everything in this section on top of the cards. Each part is one key in the model, and with the key off the rules play as 0.2.1 had them. The model’s set `play021` holds the old numbers.

| Part | What plays | Key |
| --- | --- | --- |
| Elements | A move is fire, ice, earth, storm, light or plain. The Healer’s Strike is light | `ELEMENTS` |
| Weak | The status lands for sure, even on a graze. The blow does a quarter more. Half the move’s mana comes back | `WEAK_DMG` 1.25, `WEAK_MANA` 0.5 |
| Resists | Half the damage. The status is read as on any target | `RESIST_DMG` 0.5, `RESIST_RIDER` 0 |
| Reactions | One seat’s status, then another seat’s element. Icebreak (Chill, earth): the hit is a crit and the Chill ends. Sunburst (Burn, light): the rest of the Burn lands at once. Topple (Stagger, storm): it loses its next action; a boss does 70% on its next move instead. Wildfire (Burn, storm): the Burn spreads along its rank. A plain Strike sets nothing off | `REACT`, `REACT_STRIKE` 0, `TOPPLE_BOSS` 0.7 |
| Dazzle | The Healer’s Strike dazzles for 2 turns when its die meets the Ward, as any status does: blows on that enemy crit one face lower | `DAZZLE_TURNS` 2, `DAZZLE_FACE` 1 |
| Guard | A guarding member’s first blow that would take a third of its health grazes instead, at no cost | `GUARD_SIDE` |
| The Warrior’s Strike | Brings half again as much mana | `STRIKE_FLOW_BY.Warrior` 1.5 |
| The first boss | 12% less damage | `BOSS1` 0.88 |
| Nobody in front | The sturdiest member stands in front with 2 more Armour | `FRONT_STAND` |
| Enemies read the party | The next heading | `SEATS` |

| Creature | Weak to | Resists |
| --- | --- | --- |
| Zombie | Fire, light | Ice |
| Ghoul | Light | Ice |
| Wolf | Fire | Nothing |
| Skeleton Archer | Earth, light | Fire |
| Trork Warrior | Storm | Earth |
| Trork Doctor Witch | Earth | Nothing |
| Aberrant Brute | Light | Earth |
| Trork Chieftain | Ice | Fire |

On the screen, with a move raised, each enemy’s plate says Weak or Resists for that move, the move’s card counts them, and the word is said over the target when the blow lands. A reaction’s name is said over whoever struck.

### Enemies read the party

The weights and readings under this heading are 0.3.0’s. Since 0.4.0 the Healer’s seat is 0.90, the boss’s damage is 1.95 and twelve of the sixteen lone weights have moved: the numbers that play now are in the next section, under “The numbers that changed with the keys”.

Enemies used to grow by the number of heroes and nothing else. Measured at 1,000 runs, that left a Tank alone with Bear, Wolf and Owl at 14.9% and a Healer at 38.6%, beside the Warrior’s 58.5% and the Mage’s 64.8%. Now each seat has a weight, and enemy damage grows by 26.7% for each weight past the first (`SEAT_STEP`).

**Several heroes.** Tank 0.68, Warrior 1.08, Mage 1.30, Healer 0.94, an ally -0.20 (`SEAT_W`). The four classes together weigh 4.0, as four heroes did. The weights were fitted to the eleven measured parties that have no class twice.

**A hero alone.** What an ally is worth depends on the hero it walks with: two Wolves and an Owl are the Tank’s best company and the Mage’s worst. No sum of weights fits that, so each of the sixteen parties the game offers has its own number (`SEAT_LONE`), found by measuring that party at several enemy strengths. Under a weight of 1 the enemies also lose health in step (`SEAT_HP_LOW` 1.0): a party short of damage needs enemies that fall sooner more than enemies that hit softer.

| Alone with | Tank | Warrior | Mage | Healer |
| --- | --- | --- | --- | --- |
| Mixed: the weight | 0.79 | 1.05 | 1.02 | 0.94 |
| Mixed: clears, and a full run | 67.2%, 142 min | 66.2%, 117 min | 66.8%, 108 min | 67.8%, 161 min |
| Wolves: the weight | 0.91 | 0.97 | 0.88 | 0.82 |
| Wolves: clears, and a full run | 68.9%, 135 min | 66.5%, 105 min | 68.6%, 96 min | 65.7%, 129 min |
| Pack: the weight | 0.89 | 1.11 | 1.00 | 0.93 |
| Pack: clears, and a full run | 66.8%, 134 min | 66.5%, 107 min | 65.3%, 102 min | 66.3%, 135 min |
| Bears: the weight | 0.52 | 0.91 | 1.02 | 0.80 |
| Bears: clears, and a full run | 70.8%, 128 min | 66.8%, 124 min | 67.1%, 118 min | 66.8%, 187 min |

Mixed is Bear, Wolf, Owl; Wolves is two Wolves and the Owl; Pack is the Bear and two Wolves; Bears is two Bears and the Owl. Read in the Java simulator at 2,000 runs a party; the minutes are the simulator’s own count of a whole run. Four heroes (Tank, Warrior, Mage, Healer) clear 65.8% in 106 minutes.

Since every class now clears about what the Mage does alone, a run played alone asks the class and the company first (`firstQuestion` 2 in the stage’s file).

**Still off.**

| What | Measured at 1,000 runs | Why |
| --- | --- | --- |
| A class twice in a party | Two Mages with a Tank and a Healer 21.7%, with a Tank and a Warrior 36.4%; two Warriors with a Mage and a Healer 41.2% | A second hero of a class adds less than the first, and the weights count it whole. Needs a rule of its own |
| One hero in front of three in the back | A Mage, a Warrior, a Mage and a Healer 1.9% | Every blade goes at the Warrior. The game should say so when the party is chosen |
| A Tank and a Healer with Bear and Owl | 47.9% | Nobody deals damage |
| The Healer alone is slow | 129 to 187 minutes a run against the Mage’s 96 to 118 | Her kit has one attacking skill beside the Strike. Her cards and a second attack are the cure, not softer enemies |

The other parties of two and three heroes that were measured clear between 59.6% and 79.2%.

## Enemies that ask for an answer (Claude’s call, Dec 16; yours to overrule)

Two big enemies show a blow a whole round before it lands, and the party can stop it or blunt it. The rules are in the model and in Java, each behind a key. 0.4.0 plays them, and to go back is one set in the model (play031).

### An Omen

An Omen is a move shown like any other, a turn ahead, with pips beside its name.

| Part | Rule |
| --- | --- |
| The roll | One roll, read by every target against Ward. It never misses outright. From the front rank it still rolls one die. |
| Pips | Each hit on its maker takes one pip, a crit two, a graze none. |
| The break | With every pip gone, or when a Stagger lands on its maker, the Omen breaks. Its maker’s turn does nothing and it is Buffeted. |
| A Guard | A member who guards is only grazed by it: a quarter of what a hit would do, and no rider. |

### The two Omens

| Omen | Whose | When it is shown | The blow | Pips |
| --- | --- | --- | --- | --- |
| Burst | Aberrant Brute | Three blade hits on him fill his Bloat (a crit counts two, a spell none). The next move he shows is Burst. | 0.8 on the whole party, and a Buffet where the die meets Ward | 2 |
| Earthsplitter | Trork Chieftain | One of his moves: weight 1 beside Crush 2, Sweep 2 and Heavy Swing 1 | 1.4, earth, on the front rank | 3 |

No Bloat is added while Burst is due or shown. A move already shown is never replaced, so every Omen gives the party a whole round.

### Three smaller changes

| Enemy | Change | Key |
| --- | --- | --- |
| Trork Chieftain | Bloodrage: at or under half his health he swings wild. His attacks and attacks on him keep the higher of two dice. A Guard cancels his edge on that member. | `CHIEF_WILD` 2 |
| Ghoul | Rend numbs on any hit, and Rend is two of his four moves. | `NUMB_ANY` 1 |
| Trork Doctor Witch | Built and left off: a Chant shown a turn ahead gives her side a d4 for a round, and a Stagger on her cancels it. Parties clear 6 to 12 points more with it, so it waits for a tuning of its own. | `AURA` 2 |

The Zombie’s harder stand (`STAND` 16) is also left off.

### What the player is shown

- The Omen’s name over its maker as it is shown, and “Winds up 3” on its plate, counting down.
- “Broken” over it when it breaks. “Bloat 2/3”, then “Bloated”. “Bloodrage” while it holds.
- A line on the enemy’s card, such as “3 hits or a Stagger break Earthsplitter”, and on the Guard’s own card “Only grazes you while you guard”.

All of it uses pieces the HUD already had. The client parses nothing new.

**What the installed builds leave untold (found Dec 17).** In 0.4.0 and 0.5.0 the game does not pass every fight event on to the stage. The rules apply in full and the fight plays on, but the player is not shown an Omen breaking (the word Broken and its maker’s lost turn), the word Bloated on the Brute, or the turn a maker spends winding up, which passes with nothing said. The Omen’s name over its maker and the words on the plate (Winds up 3) do show. 0.5.2 passes every event on, and a test holds that it does. 0.5.2 is tested and waits for the PC to be booted and installed.

### The simulated player

1. A Stagger on the maker, when a skill of the member carries one and lands a quarter of the time or more.
2. Else a blow on the maker, when the members still to act can take the pips left.
3. Neither comes before saving a member: a heal, a revival, a shield on one about to fall.

It is never made to Guard. Its ordinary choice weighs a Guard, and that weighing knows the graze.

### Why the rules changed after the first build

Java simulator, the four keys on, the mean of six parties (four heroes with and without a healer, and the Mage, Tank, Healer and Warrior each with Bear, Wolf and Owl).

| Play | Mean clear rate | Runs a party |
| --- | --- | --- |
| As first built: Burst replaces a move already shown, and the player is made to Guard a blow worth a third of its health | 53.7% | 1,000 |
| The player is never made to Guard | 55.1% | 2,000 |
| And Burst is told a whole round ahead | 59.4% | 1,000 |
| And an Omen only grazes a Guard | 62.2% | 1,000 |
| The played set without the keys | 66.2% | 1,000 |

A forced Guard cost the party more turns than it saved. A Burst that replaced a shown move landed before anybody could answer, which also broke the rule that an enemy’s intent is shown a turn ahead.

### The keys

| Key | Set to | What it turns on |
| --- | --- | --- |
| `OMEN` | 1 | The Omen’s rules |
| `BLOAT` | 3 | The Brute’s Bloat and Burst, at this many pips |
| `EARTHSPLIT` | 1 | The Chieftain’s Earthsplitter |
| `CHIEF_WILD` | 2 | Bloodrage (1 is the old draft: wild all fight) |
| `NUMB_ANY` | 1 | The Ghoul’s sure Numb |
| `OMEN_GUARD` | 1 | An Omen only grazes a Guard (0: it lands on a Guard as any blow) |

Burst’s and Earthsplitter’s own numbers are fields of the two skills: `mult`, `brace` (the pips) and `wind` (the turns it winds up, 1).

### The numbers that changed with the keys

With the keys on and nothing else changed, four heroes cleared 61.5% (3,000 runs) against 65.8% before. The Healer alone lost 17 to 20 points and the Tank with two Wolves 14. Three numbers answer that. The model’s set `play031` keeps the old ones.

| Number | Was | Is | Why |
| --- | --- | --- | --- |
| `BOSS.dmg` | 2.098 | 1.95 | The Chieftain has Earthsplitter and Bloodrage now |
| `SEAT_W.Healer` | 0.94 | 0.90 | Parties with a Healer lost most: these bosses reward damage |
| `SEAT_LONE` | the 0.3.0 table | the table below | Every lone party was measured again at four weights; twelve of sixteen moved |

| Alone with | Tank | Warrior | Mage | Healer |
| --- | --- | --- | --- | --- |
| Mixed: the weight | 0.80 | 1.06 | 1.03 | 0.90 |
| Mixed: clears, and a full run | 64.0%, 141 min | 67.2%, 116 min | 65.1%, 107 min | 67.3%, 154 min |
| Wolves: the weight | 0.895 | 0.97 | 0.88 | 0.77 |
| Wolves: clears, and a full run | 64.9%, 132 min | 66.2%, 105 min | 64.5%, 95 min | 67.2%, 122 min |
| Pack: the weight | 0.90 | 1.11 | 0.99 | 0.88 |
| Pack: clears, and a full run | 65.3%, 133 min | 66.0%, 106 min | 65.3%, 100 min | 67.8%, 127 min |
| Bears: the weight | 0.57 | 0.95 | 1.05 | 0.80 |
| Bears: clears, and a full run | 65.5%, 134 min | 65.8%, 126 min | 66.3%, 116 min | 65.2%, 183 min |

Read in the Java simulator at 2,000 runs a party, with the set as it now plays.

| Party | Clears | Runs |
| --- | --- | --- |
| Four heroes | 69.4%, in 104 min. The two readings either side of this Healer seat were 65.2% and 66.8%, so the true rate is near 67% | 2,000 |
| Four heroes without a healer | 64.2% | 2,000 |
| Two heroes with Bear and Owl | 63.5% to 67.8%, but Tank and Warrior 79.1% and Tank and Healer 53.1% | 1,000 |
| Three heroes with a Bear | 63.4% to 69.2%, but Tank, Mage and Healer 78.9% | 1,000 |

### What the party does with an Omen

Four heroes meet 6.3 Omens a run. They break 2.4 by pips and 2.0 by a Stagger, and 1.2 land. The rest end with the fight. A hero alone meets 7 to 13.

Guard is 2% to 7% of the party’s actions. The review hoped for 10% to 15%. The break is the answer the simulated player takes, and a Guard is what it falls back on when a member would fall.

## The Ranger (Claude’s call, Dec 16; yours to overrule)

The Ranger is a fifth class. She stands in the back rank and shoots any enemy from there. Her rules, her cards and her pictures are built behind a key (`RANGER`). Since 0.5.0 the key is on in the set that plays: she is the fifth cell of the class question, and her moves play on the stage as shots from where she stands.

### Her numbers and her skills

Armour 12, Ward 13, Speed 7, back rank. Her Strike is an arrow: it reaches any enemy from the back rank, and cover does not turn it.

| Level | Skill | Mana | What it does |
| --- | --- | --- | --- |
| 1 | Aimed Shot | 6 | 1.7 on one enemy |
| 3 | Pinning Shot | 8 | 1.1, and a Stagger where the die meets the Ward |
| 5 | Arrow Rain | 12 | 0.7 on the enemy’s back rank |
| 7 | Quarry | 6 | No blow. For 3 turns the whole party crits 2 faces lower on that enemy, never below 16 |
| 9 | Piercing Shot | 10 | 1.5 on the target and on the one behind it |
| Signature | Skyfall | none | 1.3 on every enemy |

### Her three rules

| Rule | What it does |
| --- | --- |
| Kill Draw | A shot that kills gives its mana back, once a move, and her next shot keeps the higher of two dice |
| Follow Shot, her reaction | A blow that brings an enemy under a fifth of its health calls a free Strike from her, once a round |
| Steady, her power | Twice a rest, as a quick action: this turn’s shot keeps the higher of two dice |

None of them adds to a roll. Two dice are a tool she earns in the moment, as the rule under all growth allows.

### Her cards

| Card | Tag | Ranks | What it does |
| --- | --- | --- | --- |
| Keen Fletching | Bow | 3 | Aimed Shot does 10%, 20%, 30% more |
| Barbed Heads | Bow | 3 | Pinning Shot’s Stagger is read 2, 3, 4 lower; at rank III it also lands on a graze |
| Warning Shot | Hunt | 3 | A shot that hits on 16, 15, 14 or more Staggers an enemy whose shown move aims at your back rank |
| Deep Quiver | Hunt | 3 | 10%, 20%, 30% more mana |
| Second Shaft | Hunt | 2 | A crit of her shot gives her next shot the higher of two dice; at rank II also half the shot’s mana back |
| Swift Nock | Hunt | 3 | Follow Shot answers an enemy brought under 25%, 30%, 35% of its health |
| Steadier | Fate | 2 | Steady once, twice more a rest |
| Chain of Kills, a knot of Second Shaft and Keen Fletching | Hunt |  | The shot after a Kill Draw costs nothing |
| Pinning Rain, a knot of Barbed Heads and Deep Quiver | Bow |  | Arrow Rain Staggers each enemy it hits on 15 or more |
| Marked Prey, a knot of Swift Nock and Warning Shot | Mark |  | Her Follow Shot that hits her Quarry or a staggered enemy is a crit |

| Evolution | Of | Needs | What it does |
| --- | --- | --- | --- |
| Heartseeker | Aimed Shot | Keen Fletching II and two enemies killed by Aimed Shot | A hit on 17 or more is a crit against a staggered enemy or one whose shown move aims at your back rank |
| Hailstorm | Arrow Rain | Deep Quiver II | Every target after the first reads the better side of the die |

Two rows differ from the first draft. Quarry is the skill the simulated player lets go at level 9, so a Marked Prey and a Heartseeker that read only her Quarry did nothing. Barbed Heads III was to make the Stagger last a turn longer, but a Stagger has no length in these rules.

### What the installed build shows of her

In 0.5.0 the rules apply her whole kit, but the game leaves four parts unshown: Quarry plays no move and puts no mark on its target’s plate, her Follow Shot’s action is not played, and the words Steady and Kill Draw are not said. 0.5.2 shows all four. It is tested and waits for the PC to be booted and installed.

### How she measures

Java simulator, the set that plays with her key on. Her skills keep the review’s numbers.

| Alone with | Her weight | Clears | A full run | Runs |
| --- | --- | --- | --- | --- |
| Mixed | 0.96 | 67.0% | 116 min | 2,000 |
| Wolves | 0.845 | 66.0% | 98 min | 2,000 |
| Pack | 0.99 | 66.5% | 107 min | 2,000 |
| Bears | 0.92 | 66.3% | 130 min | 2,000 |

At a plain weight of 1 she cleared 54.4%, 20.9%, 65.3% and 43.8% (1,000 runs each), so each company has its own weight, as the four classes have.

| With other heroes (1,000 runs) | Clears |
| --- | --- |
| Tank, Warrior, Ranger, Healer: she takes the Mage’s seat | 68.1% |
| Tank, Warrior, Mage, Ranger: she takes the Healer’s seat | 58.4% |
| Tank, Ranger, Mage, Healer: she takes the Warrior’s seat | 39.6% |
| Two heroes with Bear and Owl: with the Warrior, the Tank, the Healer, the Mage | 75.2%, 71.1%, 61.1%, 50.8% |
| Tank, Ranger, Healer and a Bear | 67.3% |

Her seat weighs a plain 1 among several heroes. In the Mage’s seat she clears what four heroes do. In the Warrior’s seat the party has one hero in front of three, the weak shape named under “Still off” above.

Aimed Shot stays at 1.7. At 2.0 she read 12 to 17 points better alone in the model (300 runs), but her weights already level her alone, and in a party she needs no help.

## Cards that change what a move does (the first draft, Dec 21)

Every upgrade changes what a move does, and none only raises a number. This is your pattern of Dec 21 (“it could be +1 fireball or bigger fireball, or fire spreads, more aoe damage, longer lasting fire tick damage ... and then evolution could take that a step further”), worked through the five classes by Claude at your word (“do what you think would be best/fun no need to ask me”). Every card below is Claude’s call of Dec 21 and yours to overrule. Since Dec 22 the game plays the evolutions and cards that grew out of this list; the tab “Cards and evolutions” has them as they are.

### The five rules

1. **A card adds a thing you can see**: a count (one more bolt, target or use), a shape (the neighbour, the rank, a line), a spread (a status jumps), whole turns, or a trigger with its own result.
2. **Three ranks are three steps.** Each rank does something the last did not.
3. **Plain growth comes with the level, unasked.** The fourteen flat bumps of today are folded into the level curve, so no pick is ever spent on one.
4. **An evolution takes one move a step past its last rank** and changes its picture.
5. **Every card shows on the stage.** A second bolt is a second bolt. The art pass draws what the cards add.

### Mage

| Card | I | II | III |
| --- | --- | --- | --- |
| Twin Flame, for Kindle | Fireball throws a second bolt at another enemy, for half | The second bolt strikes in full | A third bolt, for half |
| Blast, for Spark Tap | The enemy beside Fireball’s target takes half | The target’s whole rank takes half | The splash can Burn |
| Wildfire, for Deep Well | When a burning enemy falls, its Burn jumps to a neighbour | It jumps to the whole rank | A Burn that jumps starts over |
| Long Burn, new | Burn lasts a turn longer | Two turns longer | Its last tick strikes twice |
| Afterglow’s Reach, for Long Glow | Afterglow also fires when your spell fells an enemy, on another | Its echo leaps on to a second enemy | The echo carries the spell’s status |

Frostbite, Scorch and the three knots stay. Undertow stays as whole mana back on a kill. New evolution, **Meteor**: Fireball becomes one great bolt on a whole rank and leaves burning ground there for two turns.

### Warrior

| Card | I | II | III |
| --- | --- | --- | --- |
| Follow Through, for Heavy Hand | What is left of a killing Heavy Blow goes into the enemy beside it | And into the one behind it | A kill with it gives a free Strike |
| Wide Arc, for Wide Swing | Cleave reaches one enemy of the back rank | Cleave strikes both ranks | Each enemy it fells adds one more swing |
| Stand Fast, for Scarred Hide | No Stagger or Buffet lands on you while you guard | Nor in the round of an Onrush | What you shrug off Buffets the attacker |
| Grudge, reworked | An enemy that hits you on 15 or more is marked: your next blow that hits it is a crit | The mark waits until you use it | You hold two marks |
| Bloodletter, for Keen Edge | Your crit Buffets its target | A crit on a buffeted target Staggers it | A crit gives back your sidestep |

Riposte, Hot Blood and the knots stay. New evolution, **Avalanche**: a Heavy Blow’s carried damage Buffets everyone it reaches, and it goes on for as long as enemies fall.

### Healer

| Card | I | II | III |
| --- | --- | --- | --- |
| Twin Mend, for Greater Mend | Mend also mends the ally beside its target, for half | For the same | It also ends one status on each |
| Long Vigil, for Watchful | Vigil answers twice a round | It also answers a status landing on an ally, and ends it | Its mend costs nothing |

Radiance, Kindly Light, Long Dawn, Fortune, Second Sight and the knots stay. New evolution, **Chorus**: Mend reaches the whole party for half and ends one status on each.

### Tank

| Card | I | II | III |
| --- | --- | --- | --- |
| Ringing Blow, for Shield Slam | A Shield Bash that Staggers also Buffets | Slam reaches the back rank | A Stagger you land lasts a turn longer |
| Spiked Shield, for Buckler | When your Bulwark stops a blow, you Shield Bash the attacker at once, once a round | Twice a round | That Bash Staggers on any hit |
| Shared Grit, for Stubborn | Grit also mends the ally beside you, for half | It also ends a status on you | It also leaves you a shield |
| Unbowed, for Iron Hide | The first blow of a fight cannot crit you | No blow crits you while you guard | An enemy that crits you is Dazzled |
| Anchor, reworked | While you guard, the ally beside you with the least health cannot be Staggered or Buffeted | Nor take a crit | And attacks on them roll at a disadvantage |

Goad, Watchman and the knots stay. New evolution, **Bastion**: Bulwark covers the ally beside you too, and every blow it stops is answered.

### Ranger

| Card | I | II | III |
| --- | --- | --- | --- |
| Split Shaft, for Keen Fletching | Aimed Shot’s arrow passes into the enemy behind its target, for half | In full | A kill with it nocks a second Aimed Shot at once, free |
| Volley, for Deep Quiver | Arrow Rain falls on both ranks | It falls twice on the rank you choose | Enemies it hits cannot sidestep next round |
| Swift Nock, reworked | Follow Shot answers a foe brought under a quarter of its health | It also answers when an ally fells a foe, at another | It answers twice a round |

Barbed Heads, Warning Shot, Second Shaft, Steadier and the knots stay. New evolution, **Stormshaft**: Aimed Shot passes through every enemy in a line, in full.

### What building it takes

- **Cards that shift a die face** (Long Glow, Keen Edge, Riposte, Barbed Heads) are small numbers in other clothes. At most two stay in a class, in steps of two faces or more.
- **The rules gain five things**: a second target for a single-target move, a splash to a neighbour or a rank, a status that jumps when its bearer falls, ground that burns for a count of turns, and damage carried over from a kill. Each is told on the plates before it is drawn.
- **The numbers** (half, a rank, a turn) are first guesses. The simulator sets them so four heroes and a hero alone clear as often as today.
- **Order**: this tab, then the model and its checks, the export, the Java rules, the fixtures and the tests, as every rule change goes.
- **Allies get no cards here.** Their picks wait: the work is on heroes and enemies first (your word of Dec 21).

## How enemies aim and hit since 0.8.0 (Claude’s call of Dec 22; yours to overrule)

The size of a hit is set first and the clear rate second. This answers your words of Dec 22: “I did taunt and my guy was killed in 3 hits”, and the archer “always targeting my mage and healer”.

| Rule | What it says | In play |
| --- | --- | --- |
| Never the same hero twice running | An enemy that went at one hero goes at another next time, while its move can reach one. A Taunt still wins | Yes |
| The size of a plain hit | It takes 28 to 33% of the Mage and 13 to 16% of the Tank, depending on the land | Yes |
| Enemy health | 1.8, 2.3 and 2.4 times what it was, land by land. Each day has its own share of that, and the first day’s is 0.6, so a journey begins brisk: plain fights last about 3 rounds on day one, 4 for the rest of the first land, and 5 after it. Before, the first day had the longest fights, when your heroes know the least | Yes |
| The first evolution | At the first night’s fire each hero’s first spell or big move evolves, about 11 minutes in. It used to come after the first mini-boss, about 26 minutes in. That mini-boss leaves a card instead, so a journey still brings five evolutions and seven cards a hero | Yes |
| Deep wounds | What a told blow takes of a hero’s health cannot be healed before the fight is over | With the new enemies |
| One told blow at a time | While one enemy winds up a told blow, the others do something else | With the new enemies |
| What each hero brings | With a Tank in the band, blows are larger and enemies have less health; with a Mage it is the other way round | With the new enemies |
| The big ones are over sooner | A mini-boss has half the health it had and a boss three quarters. Once a third of it is gone they attack twice a turn; before, only the boss did, at half. The Brute bursts after two sword hits, not three. Your first mini-boss took 14 rounds and six and a half minutes. In the simulator your four heroes now need 5 or 6 rounds for a mini-boss (before: 8 or 9) and 6 or 7 for a boss (before: 9) | Since 0.8.3 (Dec 23) |
| Each land has its own enemies | 36 creatures, each with a trick of its own that its card explains. To play against the first eight again: /rpg rules foes off | Since 0.8.3 (Dec 23) |
| How hard they hit | 35% softer than what suits a player who knows them, because you meet them for the first time. For full strength: /rpg rules hard on | Since 0.8.3 (Dec 23) |
| Fights in the second and third land | Claude’s call of Dec 23, yours to overrule. For a player like you a plain fight took half as long again in the second land as in the first, and twice as long in the third. The enemies there have a little over half the health now, so a fight is nearly as long as in the first land, and they hit harder for it: a plain blow takes 23, 31 and 36% of the Mage in the three lands | From the next build on (0.9.0) |
| The last one standing | When the others of your band are down, the one who is left hits twice as hard and is hit twice as hard, until somebody stands beside them again. Before, a Tank left alone could shield himself for twenty rounds and nobody could end the fight | With the new enemies |
| The last boss can be reached | Once the Great Void Eye has lost a third of its health, the Tentacles in front of it wither and it calls no more | With the new enemies |

How often the simulated player wins a whole journey of three lands with four heroes:

- **T****he first eight**** enemies: 99.8 to 100%** (1,000 journeys for each of five bands). That is easy on purpose while the look is what you are testing. A person makes mistakes the simulated player does not.
- **The ****lands’ own enemies: 1****00****%**** for ****a careful player, 9****9% for one who wastes three turns in ten, 86****% for one who wastes half of them** (your four heroes, 300 journeys each, blows 35% softer as they play from 0.9.0 on). At full strength it is 92, 66 and 14%.
