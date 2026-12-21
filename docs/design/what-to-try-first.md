# What to try first

As of 2026-12-17. A copy of the design doc's tab "What to try first" (file `5a8e0c32-d9f1`, body `d717362b-c0fd`, rev 10).

Three short runs show everything built since you last played (0.1.49, Dec 13). The list is for build 0.5.3 or later. Build 0.5.7 is in your game since Dec 21, with the game's own clips for the Trorks, the zombie and the archer (not yet seen in a fight); you played 0.5.5 on Dec 17, a Mage run through stage 8. Tick a line when you have seen it, and comment on any line that looks wrong.

## Before you start

- Every run below uses the testers' commands, which your user holds in RPGTEST.
- **/rpg run new** starts a run and asks the class. **/rpg skip 5** on the road jumps to stage 5. **/rpg win** wins the fight in hand. **/rpg stop** ends the run.
- A run that used skip earns nothing toward unlocks. That is intended.
- If anything hangs or looks broken, use /rpg stop and say roughly when. The server log has the rest.

## Run 1: the Mage alone, to the first mini-boss (about 10 minutes)

Start with **/rpg run new**, pick the Mage, then the Mixed company.

- [ ] The class question shows five cells, each with its own picture (Tank, Warrior, Mage, Healer, Ranger).
- [ ] At level 2 you are offered three cards and pick one. Each has a picture and one line of text.
- [ ] Every enemy shows the move it will make, with that move's own picture. No enemy or ally move shows the Mage's staff.
- [ ] Your Owl's Strike shows its talons, not the staff.
- [ ] When a unit falls, the words on its plate go with it.
- [ ] With the card Scorch or Magma Tide, the Burn's tick shows its number as the bar drops.

Then **/rpg skip 5** to reach the Aberrant Brute.

- [ ] Each hit on the Brute that is not a spell raises the word on his plate: Bloat 1/3, 2/3, then Bloated.
- [ ] Once Bloated, the next move he shows is Burst, a whole round before it lands.
- [ ] Burst's plate reads Winds up 2. Each hit on him takes one away, and a Stagger breaks it at once.
- [ ] When it breaks, the word Broken shows over him and his turn does nothing.
- [ ] His card (click his plate before you pick a move) has a line such as: 2 hits or a Stagger break Burst.
- [ ] Guard's card says: Only grazes you while you guard.

## Run 2: the Tank alone, the first boss (about 10 minutes)

Start with **/rpg run new**, pick the Tank, then **/rpg skip 9** to reach the Trork Chieftain.

- [ ] The Chieftain sometimes shows Earthsplitter a round ahead, with Winds up 3 on his plate.
- [ ] At half health his plate says Bloodrage.
- [ ] Guarding through an Omen turns its hit into a graze.
- [ ] When a Ghoul is in the fight, its Rend that hits always leaves Numb.

## Run 3: the Ranger alone (about 10 minutes)

Start with **/rpg run new** and pick the Ranger, the fifth cell. Play one fight, then use /rpg skip 12: she is then level 7 and has Pinning Shot, Arrow Rain and Quarry.

- [ ] She stands in the back rank and her Strike flies an arrow.
- [ ] Aimed Shot and Pinning Shot fly arrows too. Arrow Rain lands on the enemy's back rank.
- [ ] Quarry plays a move, and the enemy's plate then says Quarry.
- [ ] Her power button arms Steady. The word Steady shows over her on that shot.
- [ ] When a blow leaves an enemy alive under a fifth of its health, she shoots it at once: the beat reads Follow Shot: Ranger.
- [ ] How she looks standing and falling. She borrows the Skeleton Archer's body for now.

## What I most want to hear

- Whether an Omen reads as a threat you can answer, or as noise.
- Whether the words on the plates are readable at your screen size, or too many.
- Whether a fight feels too long. On screen a full run is about 27 minutes of fights in the simulator.
- Which of the new move pictures do not read at a glance.
