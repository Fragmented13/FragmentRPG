#!/usr/bin/env python3
"""Turn-based RPG mod, the d20 rules: the reference model and its simulator.

The design doc's tab "The d20 draft" (2026-12-10): its core (step 2 of its order of work), Angel's three calls on
what the simulator found (a soft Stagger with 5 off the roll, Guard that also halves, a Speed no level changes),
the first slice after the core (a class power for each hero, a trick for each creature) and the second (Dec 11:
the sidestep that Agility gives, and a first reaction for each class). Angel took what this file plays as the
game's rules on 2026-12-11, and on Dec 12 his ladder for the die (way B: a crit earned by Luck, a natural 20 a
quarter more) and the Warrior's Onrush declared before his first action. So it is the reference for the Java rules (dev.fragment.rpg.rules since 0.1.34, dev.fragment.rpg.d20 before, which plays its fights
and runs draw for draw; tools/export_d20.py writes their data from here, and results/d20/README.md lists the saved
logs and tables they are held to). This file takes from rules_v0.py whatever the d20 rules leave alone: the kits,
the creatures, attribute points and the stats they give, mana, the Signature, the potion, the 27 stages, the
simulated player's slips. The switches for drafts that were measured and left out (the hard Stagger, a Speed from
Agility, a roll a target, the Chieftain's wild swings, the witch's chant, a raise for the Healer, a level-up at a
camp; Onrush taken after the first action; his ladder for everyone) work here only: the Java rules play the one
path that was taken.

    python3 rules_d20.py fights [n=1000]    each kind of stage from full health: win rate, rounds, minutes
    python3 rules_d20.py runs [n=1000]      whole runs with one, two and three fails allowed
    python3 rules_d20.py met [n=1000]       the fights of those runs as the party meets them, the dice, the rests
    python3 rules_d20.py tiers [n=500]      runs cleared at each difficulty tier, by how often the player slips
    python3 rules_d20.py tune [n=200]       whole runs with two fails allowed, for trying a number
    python3 rules_d20.py trace [seed=1]     the first boss fight for four heroes, every roll printed

Party names choose the parties (coop solo coop-nh solo-nh). A trailing KEY=value (or KIND.key=value, as in
BOSS.dmg=1.2) changes one number for that call: a key of D below, or of rules_v0's K. SET=core puts back the model
as step 2 tuned it, before the three calls and the slices, SET=slice1 the model as the first slice left it,
SET=slice2 the rules as Angel took them on Dec 11, before his ladder and the Onrush declared first, SET=slice3 the
rules as they stood on Dec 12 before the bar's four skills, and SET=slice4 the rules as they stood on Dec 13 before
styles (results/d20/core, slice1, slice2, slice3 and slice4 hold their tables, and the model still plays them roll
for roll).

What is in it
  the die       One d20 by whoever acts, plus BONUS, against the target's Armour (a blade, a claw, an arrow) or its
                Ward (a spell). The number or more is a hit; short by GRAZE or less is a graze (half the damage, no
                rider, no keyword); anything lower, or a natural 1, is a miss. A hit is a crit when the die as it
                lies shows the roller's crit face or more: 20, one face lower for every LUCK_PER_FACE (3) points of
                a party member's Luck, by CRIT_FACES (3) at the most; an enemy's stays at 20. A natural 20 is a crit
                whatever it needed and does CRIT_TOP (a quarter) more than a crit (Angel's ladder, way B, Dec 12). A spell
                never misses outright: under a hit it grazes. A blade's rider (Stagger, Buffet) lands when the die
                alone, without the bonus, also meets the target's Ward (RIDER; the draft first had the whole roll).
                A spell's keyword lands with its hit; one that v0.3 calls sure lands with a graze too. Nothing is
                taken off the damage for Armour or Ward and nothing random is added to it: the d20 is the only
                chance in a blow.
  two dice      The higher of two (an advantage) or the lower (a disadvantage). Every reason for each is counted,
                and one of each cancels. The lower: the target Guards; an arrow or a spell is loosed from the front
                rank; the roller is Staggered. The higher: a Trork Warrior's wild swings (its own rolls and rolls
                on it); a Wolf in a pack.
  small dice    A Chilled unit takes a d4 off its rolls. Rolls against a Buffeted unit add a d4. While a witch
                chants (act 2 on), the others of her side add a d4 to theirs.
  a Stagger     The Staggered unit keeps its action. Its next roll is the lower of two dice with STAGGER_OFF (5)
                taken off; then it is steady for a while, as in v0.3. (Angel, Dec 10. Before: it lost its action.)
  Guard         Until the unit's next turn, attacks on it keep the lower die and do GUARD_CUT (half) the damage.
                (Angel, Dec 10. Before: the lower die alone.)
  the flip      A hero may turn one of its own dice over (a face f becomes 21 - f): Luck // 2 flips a rest.
  one roll      A move on several targets rolls once, and each target reads that roll against its own number.
  the order     d20 + Speed, rolled once a fight. Speed is the class's or the creature's number (NUM), which no
                level changes. (Angel, Dec 10. Before: 2 + Agility, which grew.) Gear may move it later.
  ranks         A front and a back on each side. Melee reaches the enemy's front only; arrows and spells reach
                anyone. An enemy with range aims at the back rank; within it the move keeps its own aim (an
                archer's Shot the lowest share of health, a Hex by Threat). A back-rank target has COVER more
                Armour against arrows while its front holds. When a front is empty its back is the front. A move
                on a whole rank (Sweep, Volley) is not pulled by Taunt.
  the bar       A hero carries CARRY (4) skills beside its Strike, and its class power besides. A level that brings
                one more lets one of the five go, the new one too, and the new one takes the key of the one let go
                (Angel, Dec 12). Which one is LETS_GO's, by class: the simulated player's pick, and what a hero met at
                a level outside a run carries; a run needs no record of its picks, since they follow from the level.
                An upgrade (the Mage's Explosion over her Fireball) still takes what it upgrades, as in v0.3.
  the run       27 stages as in v0.3. After a stage the party goes on (nothing mends and the fallen stay down),
                takes a breather (once between two camps: part of its health back, the fallen up) or camps (one
                food: the fallen up, health and flips back, the trader, and the Dungeon gains a die). A mini-boss,
                a boss and an elite each leave a food. An act's boss leaves a feast: a camp that costs none.
                Before a normal stage the party picks one of two doors by their tells: an elite (one enemy with an
                affix, and a food), a treasure (a potion), a trap (a check that hurts one side), a shrine (some
                health), or no tell. The Dungeon spends a die in a room now and then (an elite affix on one enemy,
                or an ambush) and all it has left at the act's boss.
  the economy   (Claude's call, Dec 17, on the run lane's spec, items 1 and 3; every number a key, off by default.
                Angel's own calls: gold is earned and spent inside one run; potions are bought at camp.) GOLD=1: each
                hero has its own purse (allies none). A won room pays the party PAY_FIGHT (12), an elite PAY_ELITE
                (24), a mini-boss PAY_MINI (36), a boss PAY_BOSS (48); a trap passed PAY_TRAP (12). With PAY_SPLIT (1,
                E2) a pay, and every other gold the party gains, is split evenly among its heroes, the remainder one
                each to the first in seat order, so a hero alone and four heroes earn the same; PAY_SPLIT=0 pays
                each hero the whole (E1, whose pays were 12, 25, 30, 50, 12). The trader, at
                every camp (the feast too) and behind a trader's door: a potion P_POTION (25), a food P_FOOD (40, one
                a visit), a reroll of a hero's next card offer P_REROLL (30, with CARDS alone). No trinkets: none exists
                yet. With GOLD the camp gives GOLD_FREE_POTIONS (0) free potions in place of POTION_BUY, a run starts
                with GOLD_FOOD_START (1) food in place of FOOD_START, a mini-boss leaves GOLD_FOOD_MINI (0) food in
                place of FOOD_BIG (a boss still leaves FOOD_BIG). The simulated player spends the party's gold
                together, the richest purse first, and buys in this order (trader()): a food if it has none; potions
                up to P_POT_WANT (3); a food while it holds under P_FOOD_WANT (2); a reroll for each hero who holds a
                card and none; the rest is kept. A reroll is spent at the hero's next offer that builds on nothing
                (no rank more of a card it holds, no knot, no card of a tag it holds): the offer is dealt again.
                ACT_DIE: the Dungeon starts acts 2 and 3 holding this many dice (0). ACT_DMG (0) already makes each
                later act's enemies hit harder (the spec's 0.06 is passed as ACT_DMG=0.06).
  doors (2)     DOORS=2: doors that promise, before every normal stage: two, three at an act's stages DOOR_THREE (3
                and 7), never one kind twice. Each shows its kind and its pay: a fight (pays gold, or a food, or a
                potion: DOOR_PAY_W 70/15/15, in place of its gold), an elite (an affix, a food and PAY_ELITE), a
                trader, a shrine (SHRINE2_HEAL, a third of each standing member's health, and no fight), a trap
                (today's check, d20 + BONUS against TRAP_DC, and no fight: failed, it hurts each member TRAP_HURT;
                passed, it pays PAY_TRAP), and with EVENTS=1 the road (an event, below). DOOR_W2: 40, 15, 20 (the
                road), 7, 9, 9; a kind never shown this run gains DOOR_PITY
                (5) for each deal that did not show it, until it shows. A room with no fight passes its stage (no
                Dungeon die is spent there) and takes MIN_ROOM. The simulated player takes the door door_worth()
                prices highest, the first shown on a tie.
  events        (E2, Dec 17; Claude's call on the run lane's spec, item 2: Angel decided that an event on the road
                stands between fights, with gold won or lost; the draft's line, a check on a visible d20 whose failure
                always costs something.) EVENTS=1 with DOORS=2: behind the road's door, an event of
                rules/content/events.json, never one already met this run; an event met in the run before weighs
                EV_RECENT (a quarter; run()'s recent). An event is a speaker, two short lines and two or three answers,
                one with no roll. A check names its DC (or is an opposed roll: the other side's d20 + BONUS is the
                number) and who fits: a class, a style or an ally by name, never a stat. One standing member rolls a
                d20 + BONUS; a member who fits rolls two and keeps the higher; one other standing member may help: a
                d4 (HELP_DIE) is added, and a roller's cost on a graze or a miss lands on the helper too. A hero's
                flip turns a die over as on any roll. The die is read as a blow is (degree): a crit (the roller's
                crit face, hitting, or a natural 20), a hit (the DC or more), a graze (short by GRAZE or less: the
                hit's gain with a cost), a miss (a natural 1, or shorter: the cost). Each outcome is a list of words
                (ev_word): gold (the party's, split; lost as far as the purses go), food, a potion, health healed or
                hurt (each member or the roller), mana at the next fight's start, a flip, the Dungeon's dice, an
                ambush or an elite at the next fight, a creature that joins it, a door more at the next deals, two
                dice on the first blow of the next fight (each hero, or the roller), a status at its start (a Chill of
                EV_STATUS_TURNS, a Stagger), a reroll or a fourth card at the next card offer, a cut at the next
                trader, no breather until the next camp, and pay or else. The simulated player takes the answer of
                greatest worth (ev_plan, ev_worth: a check's worth is each degree's chance times its words' worth),
                rolls with a member who fits, else the best crit face, helps with the healthiest other member when that
                is worth more, flips when that lifts a miss or a graze, and prices the road's door at 1 and the mean
                of what the events left are worth to it.

  class powers  One a hero, POWER_USES (2) uses until the next camp; going on and a breather give none back. A turn
                has one quick action: a potion or a quick power. The Tank's Grit: quick, GRIT (a fifth) of his
                health back. The Warrior's Onrush: a second action this turn,
                declared before his first (Angel, Dec 11), and lost if the first wins the fight. The Mage's Draw Deep: quick, DRAW (a
                quarter) of her mana back. The Healer's Daybreak: her action; one roll, read against the Ward of
                each undead (Zombie, Ghoul, Skeleton Archer): a hit or a crit and it cowers for DAYBREAK (2) turns,
                not acting, until it is hurt. Allies have none.
  tricks        One a creature, from stage 1. Trork Warrior, wild swings: two dice, the higher, on its attacks and
                on attacks on it (Guard cancels its edge). Wolf, the pack: two dice, the higher, while another of
                its side shares its rank; and a Pounce, a blow at the back rank (the party's Wolf has the pack as
                its passive). Zombie: brought to 0 it stands at 1, unless the blow was fire, light or a crit or
                its die showed STAND (11) or more: read off the killing blow's own die, so nobody rolls to resist.
                Skeleton Archer: a blunt blow (the Tank's Shield Bash and Slam, until weapons) counts double.
                Ghoul: its Rend numbs when its die alone meets the target's Ward: that member's next turn is a
                Strike or a Guard. Trork Doctor Witch: from act 2, while she stands, the others of her side add a
                d4 to their rolls. The Aberrant Brute and the Trork Chieftain have none yet.

  the sidestep  Every party member, hero or ally, has one a rest for every AGI_PER_SIDE (3) points of Agility, as
                Luck gives a hero flips; a camp gives them back. It fires by itself: a blow (a hit or a crit) that
                would take SIDE_AT (a third) of one's health or more, past any shield, grazes instead, and a graze
                lands no keyword. (Angel, Dec 11: Agility's job, of the three he sent, is to dodge.) Enemies have
                none, so their Agility feeds nothing.
  reactions     One a class, firing by itself, with no key. The Tank's Step In: the round's first attack on an
                ally who stands in his rank keeps the lower of two dice. The Warrior's Payback: an attack on him
                whose die shows PAYBACK (5) or less is answered, when it is done, with a Strike at the attacker if
                he can reach it, once a round. The Mage's Afterglow: a spell she pays for whose die, as it lies
                after any flip, shows AFTERGLOW (15) or more lands again on whom it struck, at ECHO (half) of what
                it did. The Healer's Vigil: when a blow leaves an ally under VIGIL_AT (a third) of its health, she
                mends it at once for VIGIL (0.6) of her Magic and VIGIL_MANA (5) mana, once a round. Three first
                drafts were measured and are kept behind keys: Step In for either rank (STEP_IN=2), Afterglow as
                mana back (ECHO=0), and a Vigil that stood a fallen ally back up (RAISE).

  styles        Proposed on Dec 13 and measured; Angel made his four calls that evening, and they are the rules
                (STYLES=1; START all 0; the Java rules play them since 0.1.50, where START is the game's: a style
                unlocked, Run.startIn), with the step for each hero after the first retuned (COOP_DMG 0.223). A
                hero changes into one of its class's two styles once its deed is done, from STYLE_FROM (act 2), once
                a run (the simulated player takes the first offered; take_styles), or starts a run in one (START,
                as a style unlocked would). Each style's rule: the Fire Mage's spells whose die shows FIRE_FROM to
                FIRE_TO also Burn, and a burning creature she kills passes its Burn on; the Ice Mage's Chill makes a
                chilled enemy keep the lower of two dice (no d4 off) and lose the action when its die shows
                ICE_LOSE or less, and a spell of hers whose die shows ICE_FROM to ICE_TO (13 to 15) also chills;
                the Berserker rolls two dice, the higher, and so does whoever strikes him while he is under
                BERSERK_AT of his health (BERSERK_BOTH=0.5), when his own blows do BERSERK; the Crusader smites once a
                fight (a hit of his does SMITE more, as light) and an ally in his rank has CRUSADE_COVER more
                Armour; a mend owes the Dawn Priest two dice on her next Smite; the Seer keeps two d20 rolled at a
                camp and places them (a low one on an enemy's shown attack, a high one on her own roll); the Warden
                steps in for either rank; each blow that lands on the Juggernaut gives him JUG_ARMOUR (1) more
                Armour for the rest of the fight, JUG_MAX (3) blows at the most. Deeds:
                a creature killed by her fire; a creature killed while chilled; a fight won after the Warrior fell
                under half his health; an undead destroyed by his blow; two undead held by one Daybreak; a third
                camp from STYLE_FROM; three Step Ins in one fight; five blows on the Tank in one fight. The first
                drafts of the three that did little or harm stay behind keys (tools/styles_d20.py has the numbers):
                two dice against the Berserker always (BERSERK_BOTH=1), no chill on her die (ICE_FROM=0), a d4 on
                the Juggernaut's next roll for each blow (JUG_ARMOUR=0), or a share more on his next blow's damage
                (JUG_DMG). In the game the deed's event asks, with "Not now", which waits for the next deed of
                either style (Angel); the simulated player takes the first style offered. Styles that grow, a draft
                for his note "keep these things malleable" (RANKS=1, off; widen, ice_rank, climb): a style climbs to
                rank II and III each time its deed is done again in a later fight (the Seer's: a later camp), and
                its numbers follow its rank (tools/ranks_d20.py says how far each climbs). Subclasses and spell
                upgrades, Angel's idea of Dec 13 (late), a proposal: no style during a run (STYLES=0); a style
                worn from stage 1 (START) as a subclass the player unlocked, giving up TRADE's part (TRADES=1); and
                every even level three of the class's UPS offered, the simulated player taking the first of
                UP_PICK's order among them (UPGRADES=1; pick_ups, fits, up_mods). tools/subclasses_d20.py and
                tools/upgrades_d20.py measure them.

  params, mods  (Dec 16) Growth is data. Each unit has u.mods, a list of {"key": K, "add" | "mul" | "set": x};
                param(u, K) is D[K] changed by them: the last set, else (D[K] + the adds) times each mul, and with
                none D[K] itself. Every number of one unit's class, style, power or reaction is read as param of
                its owner (PARAM_KEYS); the die's and the run's numbers, and the switches that turn a part off with
                0, stay plain D. A unit's own stats (STAT_KEYS: armour, ward, max_hp, max_mana, flips, sides, taken,
                flow, taunt) go through ustat and restat; a skill's mult, cost, turns and chance through sparam, with
                keys "<field>@<skill>", "@element:<e>", "@kind:<k>" or "@all". An upgrade (UPS) is a list of such
                modifiers a rank and more at rank III; a subclass's price (TRADE) its kit changes and modifiers.
                The run's state (styles, ranks, upgrades, the Seer's dice) and the reactions are kept per seat.

What is not in it yet, by the draft's own order: trophies, dice as gear, weapon properties, rank passives,
camp actions, trinkets (an event's trinket is left out), the nemesis, a boss that acts between turns.

Every random draw comes from rules_v0's Rng (SplitMix64). A d20 is 1 + int(unit() * 20), a d4 is 1 + int(unit() * 4).
A move draws in this order: its d20; a second d20 if any of its targets makes it two dice; the attacker's Chill d4;
the d4 of its side's chant; then, target by target, the Buffet d4.
The Ranger (RANGER=1) adds no draw to a move's own order: Kill Draw and Steady give her shot two dice, which the rule
above draws as its second d20. After a move is whole, in this order: Payback's Strike, then each Follow Shot it called
(a Strike of the Ranger's, drawing as any move), then the cards' free Strikes.
The Skald (SKALD=1) adds one draw to a party member's attack roll: when the roll, as it lies after any flip and its
small dice, misses or grazes a target (any target, for a roll read by several) and a Skald has a Verse, her Refrain's
second d20 (REFRAIN=2, S3; since S4, REFRAIN_GRAZE=1, a roll that only grazes draws it only while her pool is full), after the roll's Buffet d4s, once a roll, whatever the number of its targets; the better
of the die that stands and the new one stands. With REFRAIN=1 (S1, SET=skald1) the draw in that place is a d4, when the
roll falls 1 to 4 short. Anthem gives a roll two dice, which the rule above draws.
An Omen (B1: OMEN, BLOAT, EARTHSPLIT) draws nothing new: it lands as one roll, read by each target, drawn as any move;
its pips and its break read dice already rolled. The witch's told Chant (AURA=2) gives the chant's d4 above for a round.
A Burst that Bloat made due (B4) is shown at the Brute's next showing with no draw at all: no pick of a move or a target.
The economy (GOLD, DOORS=2, EVENTS; E1, Dec 17) draws only with DOORS=2, and only before a normal stage, where today's
two door picks stood: door by door, its kind (one weighted pick) and, for a fight, its pay (one weighted pick); then,
for a trap, its d20 at once (there is no fight, so no encounter is drawn), and for a shrine or a trader nothing. A room
with no fight draws no encounter, no Dungeon die and no FOOD_DROP unit. A fight's door is followed by the stage's draws
as today (the encounter, an elite's affix, the Dungeon's dice, the fight, the FOOD_DROP unit). Gold, the trader and
door_worth() draw nothing. A reroll deals a card offer again: its draws are the offer's own, made a second time
straight after the first deal and before the pick.
Events (EVENTS=1, E2) draw only behind the road's door, in place of nothing: the event (one weighted pick); for an
opposed roll the other side's d20; the roller's d20; a second d20 if the roller fits; the helper's die if anyone helps.
The answer, the roller, the helper, a flip and the words draw nothing; an elite an event promised draws its affix at
the next fight, after the elite door's and before the Dungeon's dice, and a creature that joins it is added after the
encounter with no draw. A deal an event gave a door more draws one kind more; an offer it gave a fourth card one slot
more.
"""
import sys

import rules_v0 as R0
from rules_v0 import K, S, Rng, HEROES, ALLIES, ENEMIES, POOL, PARTIES, HEROES_IN, plan, minutes

VERSION = "d20 rules: the core, Angel's three calls, class powers and tricks, sidesteps and reactions, his ladder (way B), the Onrush declared first, the bar's four skills and styles, 2026-12-13"

# The draft's numbers, and this model's own where the draft has none (results/d20/README.md lists which).
D = dict(
    BONUS=5,            # added to every roll, by everyone, at every level
    GRAZE=4,            # a blade, a claw or an arrow that falls short by this much or less still grazes
    GRAZE_DMG=0.5,      # a graze does this share of the damage
    # Angel's ladder of Dec 11, a proposal ("17-19 crits and 20 is a better crit"): measured in results/d20, and off
    CRIT_FROM=20,       # a party member's die that shows this or more, and hits, is a crit (his way A: 17). A 20
    CRIT_FROM_FOE=20,   # is a crit whatever it needed, as before. ... and an enemy's die
    CRIT_TOP=1.25,      # what a natural 20 does, as a multiple of what a crit does (the "better crit"; Dec 12: taken)
    LUCK_PER_FACE=3,    # his way B, taken on Dec 12: a party member's crit starts one face lower for every so many
    CRIT_FACES=3,       # points of Luck (0: no), by this many faces at the most (17 to 20)
    COVER=2,            # more Armour for a back-rank target against arrows, while its front holds
    AIM_BACK=1,         # 1: an enemy with range aims at the back rank; 0: at anyone, by its move's own aim
    WOUNDS=0,           # 1: what an enemy's told blow takes of a member's health is a deep wound: it cannot be mended before the
                        # fight is over (Dec 22). A share: 0.5 is half of it; 0: none
    AIM_SPREAD=0,       # 1: no enemy goes at the same member twice running while another its move can reach stands (Dec 22, after
                        # Angel's play: an archer had the Mage down in two shots). Taunt, a goad and a trick's own aim still win
    RIDER=5,            # a blade's rider lands when the roll meets the target's Ward and this much more: at 5 (the
                        # bonus) that is the die alone meeting the Ward. The draft had 0; what that does is in results/d20
    GUARD_CUT=0.5,      # the share of a blow's damage a guarding target takes, beside the lower die (Angel,
                        # Dec 10: "yea i think so"; 1.0 is the lower die alone, as played on paper)
    STAGGER_SOFT=1,     # 1: a Staggered unit keeps its action, and its next roll is the lower of two dice with
    STAGGER_OFF=5,      # this much taken off (Angel, Dec 10); 0: it loses its next action, as in v0.3
    SPEED_FIXED=1,      # 1: the order roll adds the Speed of NUM, which no level changes (Angel, Dec 10);
                        # 0: 2 + Agility, as in v0.3
    ONE_ROLL=1,         # 1: a move on several targets rolls once; 0: once a target
    FLIP_PER_LUCK=0.5,  # a hero's flips a rest: this share of its Luck, rounded down
    FLIP_GAIN=0.5,      # the simulated player flips when that wins this share of the move's full damage or more
    # the enemies' health and damage, as the simulator tuned the damage (results/d20). v0.3: 1.48, 1.48 and 1.52;
    # the core alone, at step 2: 1.39, 1.39 and 1.60; with class powers and tricks: 1.50, 1.50 and 1.73
    # ... enrage: at or under this share of its health such an enemy acts twice a round (MINIBOSS has none here: never; "play" gives it one)
    NORMAL=dict(hp=0.8, dmg=1.79), MINIBOSS=dict(hp=2.25, dmg=1.79), BOSS=dict(hp=3.6, dmg=2.05, enrage=0.5),
    ACT_HP=0.2,         # more enemy health each act after the first, on top of rules_v0's ACT_STEP: with nothing
                        # taken off a hit for Guard or Ward, heroes outgrow health alone
    ACT_DMG=0.0,        # more enemy damage each act after the first (v0.3: ACT_STEP, 0.06)
    COOP_HP=0.06,       # more enemy health for each hero after the first (v0.3: 0.06)
    COOP_DMG=0.223,     # more enemy damage for each hero after the first (v0.3: 0.12; step 2: 0.185; slice 1: 0.19;
                        # Dec 11 to 13: 0.20; with styles, which lift heroes alone: 0.223)
    VOLLEY_FROM=10,     # the stage from which an archer may loose a Volley on the whole back rank (act 2 on)
    # the first slice: a class power for each hero, a trick for each creature. First numbers, all of them
    POWERS=1,           # 0: no class powers
    POWER_USES=2,       # uses of a class power until the next camp
    GRIT=0.2,           # the Tank's Grit: a quick mend of this share of his health (0: none). On paper: 20 of 96
    GRIT_BELOW=0.55,    # ... which the simulated player takes under this share of health
    ONRUSH=1,           # the Warrior's Onrush: a second action this turn (0: none)
    ONRUSH_BEFORE=1,    # ... declared before his turn's first action (Angel, Dec 11: "onrush they decide before");
                        # 0: taken after it, as the first slice played
    DRAW=0.25,          # the Mage's Draw Deep: this share of her mana back, quick (0: none). On paper: 16 of 64
    DRAW_BELOW=0.25,    # ... which the simulated player takes under this share of mana
    DAYBREAK=2,         # the Healer's Daybreak: undead her roll hits cower for this many turns, until hurt (0: none)
    TRICKS=1,           # 0: no creature has its trick
    TRICKS_FROM=1,      # the stage from which they have them
    WILD=1,             # a Trork Warrior's wild swings: two dice, the higher, on its attacks and on attacks on it
    CHIEF_WILD=0,       # 1: the Trork Chieftain swings wild too (measured and left out: results/d20)
    PACK=1,             # a Wolf rolls two dice, the higher, while another of its side shares its rank
    ALLY_PACK=1,        # ... and so does a Wolf of the party (the creature's trick is the ally's passive)
    POUNCE=1,           # the weight of a Wolf's Pounce, a blow that reaches the back rank (0: none; its Bite is 3)
    STAND=11,           # a Zombie brought to 0 stands at 1 unless the blow was fire, light, a crit, or its die
                        # showed this much or more (0: it falls like anyone)
    BLUNT=2.0,          # what a blunt blow does to a Skeleton Archer (1: nothing more)
    NUMB=1,             # a Ghoul's Rend numbs when its die alone meets the target's Ward: the target's next turn
                        # is a Strike or a Guard (0: no)
    AURA=0,             # 1: while a Trork Doctor Witch stands, the others of her side add a d4 to their rolls.
    AURA_FROM=10,       # She chants from this stage (act 2 on). Off until the heroes' own act-2 tools are in: the
                        # draft's rule is that a trick arrives at the stage the heroes' tools do (results/d20)
    # the second slice (Dec 11): the sidestep, and a first reaction for each class. First numbers, all of them
    AGI_PER_SIDE=5,     # a party member has one sidestep a rest for every so many points of Agility (0: none)
    ALLY_SIDES=1,       # 0: heroes alone have them. 1: the allies too, whose Agility would feed nothing otherwise
    SIDE_AT=1.0 / 3,    # a blow that would take this share of one's health or more is sidestepped: it grazes
    REACTIONS=1,        # 0: no class has its reaction
    STEP_IN=1,          # the Tank's Step In: the round's first attack on an ally who stands in his rank keeps
                        # the lower die (2: on any other party member, in either rank: his Warden style's width)
    PAYBACK=5,          # the Warrior's Payback: an attack on him whose die shows this or less is answered with a
                        # Strike, once a round (0: none)
    AFTERGLOW=15,       # the Mage's Afterglow: a spell she pays for whose die shows this or more lands again,
    ECHO=0.5,           # at this share of what it did (AFTERGLOW 0: none; ECHO 0: its mana comes back, the first draft)
    VIGIL=0.6,          # the Healer's Vigil: when a blow leaves an ally under VIGIL_AT of its health, she mends
    VIGIL_AT=1.0 / 3,   # it at once for this share of her Magic, for VIGIL_MANA of her mana, once a round (0: none)
    VIGIL_MANA=5,
    RAISE=0.0,          # the first draft of her reaction, measured and left out (results/d20): an ally who falls
    RAISE_USES=1,       # stands back up at this share of its health, so many times until the next camp and once a
                        # fight at most (RAISE_USES 0: once every fight)
    # the bar (Dec 12)
    CARRY=4,            # a hero carries this many skills beside its Strike: keys 2 to 5, with its class power on 6.
                        # A level that brings one more lets one of them go, the new one too, and the new one takes
                        # the key of the one let go (Angel, Dec 12). 0: every skill of its level, as before
    # styles (the draft's step 5, its first slice: proposed on Dec 13, measured, and taken with Angel's four calls)
    STYLES=1,           # 1: a hero changes into a style of its class once its deed is done (from STYLE_FROM), once a run
    STYLE_FROM=10,      # the first stage a deed counts at: act 2, where the draft's tools table has styles arrive
    START=dict(Tank=0, Warrior=0, Mage=0, Healer=0),    # a run that starts in a style, as one unlocked would (1 or 2:
                        # STYLE_OF's first or second; such a hero changes no more)
    FIRE_FROM=13, FIRE_TO=15,       # the Fire Mage: a spell of hers whose die shows these faces also Burns
    ICE_LOSE=4,         # the Ice Mage: a chilled enemy keeps the lower of two dice (in place of a d4 off), and loses
                        # the action when its die shows this or less
    BERSERK=1.25, BERSERK_AT=0.5,   # the Berserker: wild swings both ways; under this share of his health his
                        # blows do this many times as much
    BERSERK_BOTH=0.5,   # ... whoever strikes him rolls two dice: 1 always (the first draft), 0.5 only while he is under
                        # BERSERK_AT of his health, 0 never
    ICE_FROM=13, ICE_TO=15,     # the Ice Mage: a spell of hers whose die shows these faces also Chills (0: none)
    SMITE=0.5,          # the Crusader: once a fight, after a hit of his is seen, it does this much more, as light
    CRUSADE_COVER=2,    # ... and an ally in his rank has this much more Armour against blows, claws and arrows
    JUG_MAX=3,          # the Juggernaut: each blow that lands on him puts a d4 on his next roll, up to this many
    JUG_DMG=0,          # ... a second draft: each such blow adds this share to his next blow's damage, in place of a d4
    JUG_ARMOUR=1,       # ... a third, Angel's call: each such blow gives him this much Armour for the rest of the fight, in place of
                        # a d4 (up to JUG_MAX blows)
    UPGRADES=0,         # spell upgrades (Angel, Dec 13, late: in place of styles during a run): 1, every even level a hero
                        # is offered three of its class's upgrades (UPS) and takes one, a rank more each time
    TRADES=0,           # subclasses (Angel, Dec 13, late): a style unlocked by its deed is picked as a run starts (START),
                        # in place of its class, and gives something up (TRADE): 1 on
    RANKS=0,            # styles that grow (a draft for Angel's "keep these things malleable", Dec 13): 1, a style climbs a
                        # rank, II then III, each time its deed is done again in a later fight (the Seer's: a later camp)
    # cards that paint (the review of Dec 16; docs/prompts.md "Growth as data"; rules/content/cards.json), a proposal
    CARDS=0,            # 1: the card pool is live at every even level, in place of UPGRADES; no style is taken mid-run
                        # (as STYLES=0) and a hero that starts in a subclass pays its price (as TRADES=1). 0: nothing
                        # of the cards draws a die or changes a choice
    UP_OFFER=3,         # cards offered at an even level
    UP_LEAN=0.5,        # the chance that the first is a rank more of a card the hero holds
    UP_TAG_W=2,         # an offered card's weight when its tag is one the hero holds, or its subclass's (1 otherwise)
    KNOT_START=1.0 / 3, KNOT_STEP=1.0 / 3,  # the chance a knot that may be taken fills the last slot, and its step for
                        # each offer since one first could be taken that showed none
    UP_NEW_MIN=1,       # 1: an offer of rank-ups alone shows one card the hero does not hold, when one is left
    PICK_KNOT=3, PICK_HELD=1.5,     # the simulated player's weights for a knot and for a rank more of a card it holds
    EVOLVE=1,           # 1: evolutions are offered after a mini-boss or a boss is won (with CARDS)
    EVO_MAX=2,          # the simulated player takes evolutions while it holds fewer than this
    PAYBACK_HEAVY=0,    # the cards' switches, each read where its rule lives (a card sets them on its holder): 1, his
    OVERHEAL_SHIELD=0,  # Payback is a Heavy Blow, unpaid; what a mend heals past full is a shield, up to this share of
    DAWN_MEND=0,        # the ally's health; 1, Daybreak also mends each other ally by Vigil's amount; 1, once a fight
    GRIT_FREE=0,        # Grit under a third of his health costs no use
    # the Ranger (the classes lane's spec, section 5; working names, a proposal): her class exists only with RANGER=1
    RANGER=0,           # 1: the Ranger may sit in a party written out (Ranger/Bear+Wolf+Owl); 0: she is not there at all
    KILL_DRAW=1.0,      # her rule, Kill Draw: a shot of hers that kills gives back this share of its cost, and her next
                        # shot keeps the higher of two dice
    FOLLOW_AT=0.2,      # her reaction, Follow Shot: a blow that leaves a foe under this share of its health is answered
                        # with a Strike of hers at it, once a round (0: none)
    QUARRY_FACES=2,     # Quarry: the party's crit face is this many lower against her quarry (never below 16)
    # the Skald (the classes lane's spec, section 3; working names, a proposal): her class exists only with SKALD=1
    SKALD=0,            # 1: the Skald may sit in a party written out (Skald/Bear+Wolf+Owl); 0: she is not there at all
    VERSE_START=1,      # her rule, Verses: a pool of d4s, this many at a fight's start,
    VERSE_MAX=3,        # ... this many at most (her reaction Refrain spends one; 0: no Refrain)
    CHANT_VERSES=3,     # War Chant adds this many Verses (S3: 3, the pool's size; S1 had 2)
    REFRAIN=2,          # (S3) how Refrain answers a party roll: 2, a miss or a graze is rolled again, the better of the
                        # standing die and one more d20 stands; 1, S1's d4 on a roll 1 to 4 short (SET=skald1)
    VERSE_ON_HIT=1,     # (S3) an attack of hers that hits or crits adds this many Verses, never past VERSE_MAX (0: none)
    SKALD_SPELL=1,      # (S3) 1: her Strike is always a spell (against Ward, a bolt, 0.6 of her Magic); 0: the Mage's rule
    REFRAIN_GRAZE=1,    # (S4) which failed rolls Refrain answers (REFRAIN=2): 1, a roll that misses any target, and a roll
                        # that only grazes while her pool is full; 2, any miss or graze (S3); 0, a miss alone
    JEER_FIRST=1,       # (S4) 1: Jeer at level 1, War Chant at 3, and War Chant is the skill she lets go at 9; 0: S1's
                        # kit (War Chant at 1, Jeer at 3, Jeer let go)
    TEMPO_MAX=20,       # Tempo: the ally's next skill that costs this much or less costs nothing
    ONRUSH_SIDE=0,      # (C3) 1: declaring Onrush gives a sidestep back, never above his most (Unbroken)
    ALLY_FLIPS=0,       # (C3) uses a fight of the holder's flip on another party member's attack roll (Second Sight)
    ALLY_FLIP_D4=0,     # (C3) 1: that member also takes a d4 on its next attack roll
    FOE_FLIP=0,         # (C3) 1: once a round the holder's flip may turn an enemy's hit on a party member (Thread Turner)
    ANCHOR=0,           # (C3) while he guards, the neighbour with the smallest share of health takes this share less
    STEP_SHIELD=0,      # (C3) an ally Step In first covers in a round gets a shield of this share of his full health
    KILL_FREE=0,        # (C5) 1: while a Kill Draw's die waits, the shot that will spend it costs no mana (Chain of Kills)
    # parties, the acts and the chosen defence (the review of Dec 16; docs/prompts.md), each neutral by default
    SEATS=0,            # 1: enemies grow by the party's seats' weights (SEAT_W): health by COOP_HP and damage by SEAT_STEP
    SEAT_STEP=0.223,    # for each weight past the first; 0: today's rule, heroes after the first by COOP_HP, COOP_DMG
    SEAT_W=dict(Tank=0.7, Warrior=1.0, Mage=1.3, Healer=1.0, ally=0.5),
    SEAT_HP_LOW=0.06,   # with SEATS, enemies of a party that weighs under 1 lose health by this for each weight under 1
                        # (0.06, COOP_HP's own step: nothing new; never under a quarter of their health). A party short of damage needs enemies that fall
                        # sooner more than enemies that hit softer: at 0.06 the Tank's and the Healer's runs alone
                        # took 140 to 207 minutes against the Mage's 100 to 117 (2,000 runs, Java)
    SEAT_LONE={},       # with SEATS, a hero alone with these companions: the enemies grow by this instead of the weights'
                        # sum. A table by "Class/Ally+Ally+Ally", the allies' names in the alphabet's order (measured:
                        # what an ally is worth depends on the hero it walks with, so no sum of weights fits)
    FRONT_STAND=0,      # 1: a party with no front-rank member puts its sturdiest in front, with FRONT_ARMOUR more Armour
    FRONT_ARMOUR=2,
    BOSS1=1.0,          # a factor on the first act's boss's damage
    GUARD_SIDE=0,       # 1: a guarding party member's first blow that would take SIDE_AT of its health grazes, as a
                        # sidestep does, at no cost (once a Guard)
    STRIKE_FLOW_BY=dict(Tank=1.0, Warrior=1.0, Mage=1.0, Healer=1.0),  # a class's Strike brings this many times the Flow
                        # (named apart from rules_v0's K STRIKE_FLOW, the share every Strike brings, which it multiplies)
    # the elements (the review of Dec 16; docs/prompts.md "Elements, reactions, weak and resist"), all off
    ELEMENTS=0,         # 1: weak and resist count (WEAK_MANA, WEAK_DMG, RESIST_DMG), the Healer's Strike is light and Dazzles
    WEAK_MANA=0.5,      # a blow on a weakness that lands: its rider lands for sure, and this share of the move's cost
                        # comes back, once a move
    WEAK_DMG=1.25,      # ... and it does this many times its damage (the second draft, Dec 16; 1.0: the first draft)
    RESIST_DMG=0.5,     # a blow of an element the target resists does this share
    RESIST_RIDER=0,     # 1: ... and its rider never lands (the first draft); 0: the rider is read as on any target.
                        # The first draft cost the Mage with allies 16 points and four heroes 3 (1,000 runs, Java)
    REACT=0,            # 1: reactions between seats (Icebreak, Sunburst, Topple, Wildfire); 0: none
    REACT_STRIKE=0,     # 0: a plain Strike never makes a reaction (a move that costs mana, or an ally's or an enemy's
                        # named move, does); 1: a Strike may too. The Healer's light Strike still lays Dazzle
    TOPPLE_BOSS=0.7,    # a toppled mini-boss or boss does this share of its next move's damage (others lose the action)
    DAZZLE_TURNS=2,     # with ELEMENTS: the Healer's light Strike's rider leaves Dazzle for this many turns; blows on a
    DAZZLE_FACE=1,      # dazzled target crit this many faces lower than the roller's own crit face (never below 16),
                        # and a dazzled Zombie cannot stand
    ALLY_ANSWER=0,      # 1, with REACT: an ally answers a primer when it can, unless a member is under a third of its
                        # health and the ally can mend or guard it; 0 (Dec 16, after measuring): it counts a
                        # reaction's worth like any member and takes its best move
    # enemies that ask for an answer (the enemies lane's spec, sections 0 and 1; Dec 17), each off by default
    OMEN=0,             # 1: the Omen engine (a told wind-up, Brace pips, broken by pips or a Stagger); BLOAT and
                        # EARTHSPLIT turn it on for their own moves, and nothing else carries an Omen yet
    BLOAT=0,            # the Aberrant Brute: this many blade-hit pips (a crit two) make his next shown move Burst (0: off)
    EARTHSPLIT=0,       # 1: the Trork Chieftain may show Earthsplitter, an Omen on the front rank
    OMEN_GUARD=1,       # (B4) 1: an Omen's hit or crit on a guarding party member is a graze (the Guard's answer to it);
                        # 0: it lands on a Guard as any blow (B3's play). Read only where an Omen is
    NUMB_ANY=0,         # 1: the Ghoul's Rend numbs on any hit, and Rend weighs 2 of 4 in its moves
    SEER_LOW=6, SEER_HIGH=15,       # the Seer, as the simulated player keeps her: a kept die this low goes on an
                        # enemy's shown attack, one this high on her own next roll
    # the run. The model's own numbers, all of them
    LEVEL_AT=0,         # 0: a level-up comes where it is earned, as in v0.3; 1: it is chosen at a camp, so a party
                        # that goes on carries it (the draft's first wording; what it costs is in results/d20)
    FOOD_START=2, FOOD_MAX=5,
    FOOD_BIG=1,         # the food a mini-boss or a boss leaves
    FOOD_ELITE=1,       # the food an elite behind a door leaves
    FOOD_DROP=0.0,      # the chance that a normal fight leaves a food
    BREATHER=1, BREATHER_HEAL=0.3, BREATHER_RAISES=1,
    ON_RAISES=0,        # 1: the fallen get up (at rules_v0's GETUP) even when the party goes on, as after any win in v0.3
    DICE_PER_CAMP=1,    # what a camp gives the Dungeon
    DICE_SPEND=0.34,    # the chance that it spends a die in a room that is not an act's boss
    ARMOURED=1.75, SWIFT=10, REGEN=0.10, VENGE=1.0, SPLIT=0.4,      # the five elite affixes, in turns
    DOORS=1, DOOR_W=dict(plain=55, elite=18, treasure=9, trap=9, shrine=9),
    TRAP_DC=12,         # a trap is a check: d20 + BONUS against this. Passed, the trap takes TRAP_HURT of each
    TRAP_HURT=0.15,     # enemy's health; failed, of each party member's
    SHRINE_HEAL=0.2,    # a shrine gives each member this share of its health back. A treasure is a potion
    MIN_DOOR=0.2,       # minutes, for the estimate only
    # the run's economy (the run lane's spec, items 1 and 3; Claude's call of Dec 17, every number a key and Angel's
    # to overrule; his own calls: gold is earned and spent inside one run, potions are bought at camp). Each part is
    # off by default, and off it draws nothing and changes no choice
    GOLD=0,             # 1: gold, counted per hero (allies carry none), paid by each won room, spent at the trader
    PAY_SPLIT=1,        # (E2) 1: a room's pay is the party's, split evenly among its heroes, the remainder to the first
                        # in seat order (a hero alone and four heroes earn the same); 0: each hero is paid it (E1)
    PAY_FIGHT=12, PAY_ELITE=24, PAY_MINI=36, PAY_BOSS=48,  # what a won room pays: a normal fight, an elite (its
                        # door), a mini-boss, a boss (E2: multiples of twelve, so a split is whole; E1: 12, 25, 30, 50)
    PAY_TRAP=12,        # ... and a trap passed (DOORS=2)
    P_POTION=25,        # the trader's wares: a potion (the party's stock),
    P_FOOD=40,          # a food (one a visit),
    P_REROLL=30,        # a reroll of a hero's next card offer (with CARDS alone). No trinkets yet: none exists
    GOLD_FREE_POTIONS=0,    # with GOLD: the potions a camp gives free (in place of rules_v0's POTION_BUY, 3)
    GOLD_FOOD_START=1,  # with GOLD: the food a run starts with (in place of FOOD_START, 2)
    GOLD_FOOD_MINI=0,   # with GOLD: the food a mini-boss leaves (in place of FOOD_BIG, 1; a boss still leaves FOOD_BIG)
    P_POT_WANT=3,       # the simulated player at the trader: potions up to this stock,
    P_FOOD_WANT=2,      # ... a food while the stock is under this (first of all when it is 0),
    P_REROLL_BUY=1,     # ... then a reroll for each hero who holds a card and none (1; 0: never), and keeps the rest
    # doors that promise (DOORS=2): every door shows its kind and its pay; normal stages only
    DOOR_W2=dict(fight=40, elite=15, road=20, trader=7, shrine=9, trap=9),
    DOOR_PAY_W=dict(gold=70, food=15, potion=15),   # what a fight door pays: one of these, drawn with the door
    DOOR_THREE=(3, 7),  # the stages of an act that show three doors
    DOOR_PITY=5,        # a kind not yet shown this run gains this much weight each time a deal does not show it
    EVENTS=0,           # 1: the road is dealt, and behind it an event (E2: rules/content/events.json, a check on the
                        # d20); 0: never dealt, and the other five share the draw
    EV_RECENT=0.25,     # (E2) an event met in the run before weighs this in the draw (1 otherwise); run()'s recent
    HELP_DIE=4,         # (E2) the die a helper adds to an event's check (a d4); the helper shares a failure's cost
    EV_STATUS_TURNS=2,  # (E2) the turns a status an event lays at the next fight's start lasts
    SHRINE2_HEAL=1.0 / 3,   # a shrine (a room with no fight): each standing member gets this share of its health back
    MIN_ROOM=0.5,       # minutes in a room with no fight (a shrine, a trap, a trader, the road), for the estimate
    ACT_DIE=0,          # the Dungeon starts acts 2 and 3 holding this many dice (the spec's act pressure; 0: none)
    # growth, the second version (Claude's call, Dec 21; rules/growth.py and rules/content/growth.json): forms, cards, knots
    GROWTH=0,           # 2: the second version, in place of CARDS' pool and evolutions; 0: today's play, roll for roll
    GROW_FORMS=1,       # with GROWTH: 0, no form is ever taken (a measuring switch)
    GROW_CARDS=1,       # ... 0, no card
    GROW_PLAIN=1,       # ... 0, no plain growth
    FOES=0,             # 2: the enemies of three lands (Claude's call, Dec 21; rules/foes.py and rules/content/foes.json): each
                        # with a trick of its own, in rooms by land and day; 0: today's enemies, roll for roll
    LAST=1.0,           # (FOES) the last of the band still standing does this many times the damage, and takes this many times as much (1: nothing
                        # new). Claude's call, Dec 23: nearly every fight that ran to the limit of rounds was a Tank left alone, who shielded himself every
                        # second turn and hit for 17: nobody could end it
    FORCE="",           # ... "Fireball:Meteor,Twin Flame:3,Cleave:plain": the simulated player's forms and cards, for measuring
    THINGS=0,           # 1: what a won fight leaves (Claude's call, Dec 25; rules/things.py and rules/content/things.json, over GROWTH): weapons,
                        # charms, relics and a belt of bottles, out of a chest; 0: a potion is a potion, and nothing lies there, roll for roll
    # the simulated player between fights
    P_CAMP=0.65,        # it camps when the party's health is under this share
    P_BIG=0.9,          # ... or under this share before a mini-boss or a boss
    P_LEVEL=1,          # ... or when a level-up waits (1) or not for that alone (0)
    P_KEEP=1,           # it keeps this much food back for the camp before the next mini-boss or boss
    P_DIRE=0.35,        # unless the party's health is under this share, or someone is down
    P_BREATHE=0.75,     # it takes its breather when the party's health is under this share
    P_WITCH=1.5,        # in a fight, what a blow on a chanting witch is worth to it beside any other (a healer: 1.15)
    # the journey (Dec 21; road_d20.py plays it and says what each number does; rules/content/road.json is its content)
    ROAD=0,             # 2: a run is a journey on foot: three lands of three days, forks, places, events, and nights spent
                        # hero by hero (road_d20.py). 0: the 27 stages with doors and rests, as before, draw for draw
    RD=dict(
        # a fork: ways shown in lands 1 to 3, each kind's weight in the deal, and what a kind not yet met gains a deal
        WAYS1=2, WAYS2=3, WAYS3=3, D_FIGHT=34, D_ELITE=16, D_PLACE=14, D_EVENT=14, D_TRADER=10, D_SHRINE=12, PITY=5,
        SCENE_PLACE=0.5,                # day 3's first stop: the chance of a place (else an event)
        # what a fight pays, what a fork's fight pays besides (one of four, by weight), what bigs leave
        PAY_FIGHT=10, PAY_ELITE=20, PAY_MINI=25, PAY_BOSS=35, X_GOLD=40, X_FOOD=20, X_POTION=20, X_LESSON=20,
        N_GOLD=35, N_FOOD=2, N_POTION=2, N_LESSON=1, E_LESSON=1,        # how much of each; an elite's lesson beside its find
        FOOD_START=1, FOOD_MINI=1, FOOD_BOSS=1,
        FOE=1.0, FOE1=0.85, FOE2=1.2, FOE3=1.8,         # the enemies' blows on a journey: one factor for all, and each land's own beside it
        FOEHP=1.0, FOEHP1=1.0, FOEHP2=1.0, FOEHP3=1.0,  # ... and their health, the same way (Dec 22)
        # what each hero of the band adds to both (a share, on top of SEAT_W's): a band without a Tank meets smaller blows ...
        FOE_Tank=0.0, FOE_Warrior=0.0, FOE_Mage=0.0, FOE_Healer=0.0, FOE_Ranger=0.0, FOE_Skald=0.0,
        FOEHP_Tank=0.0, FOEHP_Warrior=0.0, FOEHP_Mage=0.0, FOEHP_Healer=0.0, FOEHP_Ranger=0.0, FOEHP_Skald=0.0,
        FOE_ally=0.0, FOEHP_ally=0.0,   # ... and each ally: a hero alone with three of them meets smaller ones
        # ... and a land's day its own on the health of its plain fights and elites (Dec 22: the first day of a journey had its longest fights,
        # while the heroes know the least; a mini-boss and a boss keep their land's)
        FOEHP1D1=1.0, FOEHP1D2=1.0, FOEHP1D3=1.0, FOEHP2D1=1.0, FOEHP2D2=1.0, FOEHP2D3=1.0, FOEHP3D1=1.0, FOEHP3D2=1.0, FOEHP3D3=1.0,
        SCATTER=0, SCATTER_PAY=0.5,     # a weak pack met unseen scatters: SCATTER is how weak (0: none does), its pay
        FIRST_FORM=0,                   # (GROWTH) 1: the first level-up, at the first night's fire, evolves a spell of each hero, and the first
                                        # mini-boss leaves the card that level would have brought (Dec 22)
        # the night
        DUSK=0.5, LATE=0.25, SLEEP=1.0, SLEEP_FLIP=1, COOK=0.2, TALK=1, DIE=1, FEAST=1.0,
        LOOKS=1,        # (GROWTH) how often a land lets the band turn an offer of cards over for three others
        HOME=0,         # (BASE) 1: the gate a land's boss leaves behind leads home, and the next land begins as the band walks out again (base.py)
        # the trader (at every camp), his cart on the road, a shrine
        P_POTION=30, P_FOOD=40, P_REDRAW=30, CART_CUT=0.4, SHRINE=0.25, BOWL=20, BOWL_DIE=1,
        P_THING=60, P_BOTTLE=25, OLD=10, UNTOUCHED=10,      # (THINGS) ... a weapon or a charm at the trader's, a bottle; what one brings that another
                                        # takes the place of; what a chest leaves the band for each thing it could have taken and did not
        GREAT=0.5,      # ... the chance that a chest from the second land on holds the great version of one that is worn, while somebody has an empty place
        STAR_ROUNDS=3, STAR_BIG=6,      # ... a star for a fight won in so many rounds, one against a mini-boss or a boss in so many
        # the places. PLACES: 1, the three of 0.7.0; 2, with the Singing Stones and the Lantern Fox (Dec 22; road.json's "set")
        PLACES=1,
        QUIET=15, ROOF=5, RICH=15, STONES=0.1, SHORT=0.35, LONG=0.08, FALL=0.15,
        # events
        HELP=4, RECENT=0.25, CHILL=2,
        # minutes, for the estimate only
        T_WALK=0.5, T_FORK=0.25, T_PLACE=1.5, T_EVENT=0.6, T_CART=0.5, T_SHRINE=0.25, T_NIGHT=2.0, T_EVOLVE=0.5, T_HOME=3.0,
        # the simulated player (no rule): what things are worth to it, 1 being the band's whole health; what fights cost it;
        # how much of today's health it still needs with 0, 1 and 2 stops to come; its habits and its feet
        W_GOLD=0.0025, W_IDLE=0.0005, W_POTION=0.07, W_FOOD=0.04, W_SPARE=0.01, W_STEP=0.14, W_FLIP=0.015, W_DIE=0.1, W_EDGE=0.007,
        W_MANA=0.01, W_MEAL=0.09, W_UNSEEN=0.09, W_SHOWN=0.04, W_REDRAW=0.04, W_WAY=0.03, W_CAUGHT=0.07, W_ELITE=0.1, W_JOIN=0.07, W_STATUS=0.02,
        W_LOW=1.0, W_BOND=0.02, C_FIGHT=0.2, C_ELITE=0.22, M_AMBUSH=0.5, M_CAUGHT=1.25, R_FROM=0.5, R_LOSS=1.0,
        DAY0=0.55, DAY1=0.8, DAY2=1.0, S_SPOT=0.3, S_POTIONS=3, S_FOOD=2, S_FORK=0.5, S_PLACE=0.4, S_BOSS=1.5,
    ),
)

SK = dict(R0.SK)
SK["Volley"] = S("Volley", mult=0.7, target="all")      # an archer's move on the whole back rank. First number
SK["Pounce"] = S("Pounce", mult=1.0)                    # a Wolf's blow that reaches the back rank. First number
SK["Daybreak"] = S("Daybreak", kind="hold", stat="magic", target="all")        # the Healer's class power: a roll, no damage
# The d20 model's own fields of a skill, beside rules_v0's S() (frozen): reach ("arrow"; None: a blade's or a spell's,
# by its stat), element ("fire" or "light", as actions.json has them), blunt (a blow that counts double on the brittle;
# until a class holds a weapon: a mace's blows will be blunt too), area (what a move on several covers: "front", "back"
# or "rank", one of the caster's choice; None: everyone if it is a spell, the front rank if it is a blow) and leap (a
# blow that lands in the back rank while there is one). The skill dicts are rules_v0's own, shared, so the fields are
# set on them in place. export_d20.py writes a field only where it differs from FIELDS. Two more, for the cards (none
# has them yet): graze_kw (1: its rider is read on a graze too) and rider_off (its rider is read against the number
# plus this).
FIELDS = dict(reach=None, element=None, blunt=False, area=None, leap=False, graze_kw=0, rider_off=0,
              omen=False, wind=0, brace=0,     # an Omen (B1): a told wind-up of wind turns, broken by brace pips
              rest_best_side=0, cleanse=None, overheal=0, share_shield=0)     # the last four: evolutions (C3)
_OWN = {"Shot": dict(reach="arrow"), "Volley": dict(reach="arrow", area="back"),
        "Fireball": dict(element="fire"), "Explosion": dict(element="fire", area="rank"),
        "Lava Wave": dict(element="fire"), "Inferno": dict(element="fire"), "Smite": dict(element="light"),
        "Shield Bash": dict(blunt=True, element="earth"), "Slam": dict(blunt=True, area="front", element="earth"),
        "Cleave": dict(area="front"), "Sweep": dict(area="front"), "Pounce": dict(leap=True),
        # the elements (Dec 16, E1): every other tag of the review's first picks. They change no play while ELEMENTS
        # and REACT are 0 (the model reads only fire and light without them); the Healer's Strike is light only with
        # ELEMENTS (elem()). export_d20.py writes fire and light on attacks alone until the Java rules read the rest
        "Frost Bolt": dict(element="ice"), "Shatter": dict(element="earth"), "Maul": dict(element="earth"),
        "Earth Armor": dict(element="earth"), "Sunder": dict(element="storm"), "Black Hole": dict(element="storm"),
        "Gust": dict(element="storm"), "Daybreak": dict(element="light"), "Revival": dict(element="light")}
for _s in SK.values():
    _s.update(FIELDS, **_OWN.get(_s["name"], {}))
# A creature's own fields: undead (Daybreak holds it; a Warrior's blow that destroys it is the Crusader's deed) and
# trick (wild, pack, stands, brittle, numbs: tricks() gives it; the party's Wolf has the pack as its passive). The
# witch's chant and the Chieftain's wild swings are drafts that were left out, kept by name in tricks().
for _n, _t in ENEMIES.items():
    _t["undead"] = _n in ("Zombie", "Ghoul", "Skeleton Archer")
    _t["trick"] = {"Trork Warrior": "wild", "Wolf": "pack", "Zombie": "stands", "Skeleton Archer": "brittle",
                   "Ghoul": "numbs"}.get(_n)
ALLIES["Wolf"]["trick"] = "pack"
# Enemies that ask for an answer (B1): the moves, outside the creatures' own AI lists (choose_intent adds them while
# their keys are on), so that creatures.json does not change
for _sk in (S("Burst", mult=0.8, target="all", kw="buffet", turns=2), S("Earthsplitter", mult=1.4, target="all"),
            S("Chant", kind="chant", target="self", turns=1)):
    _sk.update(FIELDS)
    SK[_sk["name"]] = _sk
SK["Burst"].update(omen=True, wind=1, brace=2)                       # the Brute's, at BLOAT pips: the whole party (B3:
                                                                     # brace 2, two hits or a crit break it; was 0)
SK["Earthsplitter"].update(omen=True, wind=1, brace=3, area="front", element="earth")    # the Chieftain's: the front
B1_SKILLS = ("Burst", "Earthsplitter", "Chant")
# Weak and resist (E2, the review's first picks; read only with ELEMENTS): one or two elements a creature is weak to,
# one it resists. Allies and heroes have none.
# (Second picks, Dec 16: ice was resisted by five of eight; now ice, fire and earth each by two, storm and light by none.)
WEAK_RESIST = {"Zombie": (("fire", "light"), ("ice",)), "Ghoul": (("light",), ("ice",)), "Wolf": (("fire",), ()),
               "Skeleton Archer": (("earth", "light"), ("fire",)), "Trork Warrior": (("storm",), ("earth",)),
               "Trork Doctor Witch": (("earth",), ()), "Aberrant Brute": (("light",), ("earth",)),
               "Trork Chieftain": (("ice",), ("fire",))}
for _n, (_w, _r) in WEAK_RESIST.items():
    ENEMIES[_n]["weak"], ENEMIES[_n]["resist"] = list(_w), list(_r)
POWER = {"Tank": "Grit", "Warrior": "Onrush", "Mage": "Draw Deep", "Healer": "Daybreak", "Ranger": "Steady",
         "Skald": "Encore"}  # working names
REACT = {"Tank": ("Step In", "STEP_IN"), "Warrior": ("Payback", "PAYBACK"), "Mage": ("Afterglow", "AFTERGLOW"),
         "Ranger": ("Follow Shot", "FOLLOW_AT"), "Skald": ("Refrain", "VERSE_MAX"),
         "Healer": ("Vigil", "VIGIL")}          # a class's first reaction and the key that turns it off
# What a class lets go when a level brings a skill past CARRY: the first of these it carries, else the new skill.
# It is the simulated player's pick, and what a hero met at a level outside a run carries. Each is the skill the
# simulated player used least from level 9 when it carried every skill (tools/lets_go_d20.py measures the others)
LETS_GO = {"Tank": ("Taunt",), "Warrior": ("Rally",), "Mage": ("Explosion",), "Healer": ("Circle",), "Ranger": ("Quarry",),
           "Skald": ("War Chant",)}     # (S4; JEER_FIRST=0: Jeer, lets_go())
# The Ranger (RANGER=1; the classes lane's spec, section 5): back rank, blows on any target from the back. Her Strike
# is an arrow (STRIKE_REACH), her arrows ignore COVER, a kill by her shot gives its cost back (Kill Draw). Her skills
# are in SK (inert: nobody else carries them), her template is apart from rules_v0's HEROES.
RANGER_T = dict(w=(5, 1, 6, 3, 4, 3), resolve=3, threat=1.5,
                kit=[(1, "Strike"), (1, "Aimed Shot"), (3, "Pinning Shot"), (5, "Arrow Rain"), (7, "Quarry"),
                     (9, "Piercing Shot")])
STRIKE_REACH = {"Ranger": "arrow"}      # a class whose Strike is a shot (the hook strikeReach)
for _sk in (S("Aimed Shot", 6, mult=1.7), S("Pinning Shot", 8, mult=1.1, kw="stagger", chance=0.35, turns=2),
            S("Arrow Rain", 12, mult=0.7, target="all"), S("Quarry", 6, kind="mark", target="enemy", turns=3),
            S("Piercing Shot", 10, mult=1.5), S("Skyfall", 0, mult=1.3, target="all")):
    _sk.update(FIELDS, reach="arrow")
    SK[_sk["name"]] = R0.SK[_sk["name"]] = _sk    # rules_v0's Unit reads a template's kit from its own SK
SK["Arrow Rain"]["area"] = "back"
SK["Piercing Shot"]["area"] = "line"   # the target and the one behind it
RANGER_SKILLS = ("Aimed Shot", "Pinning Shot", "Arrow Rain", "Quarry", "Piercing Shot", "Skyfall")
# The Skald (SKALD=1; the classes lane's spec, section 3): back rank, her Strike as the Mage's (STRIKE_MAGIC: her Mind
# outweighs her Might; S3, SKALD_SPELL: always). Her rule, Verses: a pool her reaction, Refrain, spends on a party
# roll: S3 (REFRAIN=2) rolls a miss or a graze again; S1 (REFRAIN=1) added a d4 to a roll short by 1 to 4. S3: her own
# hits add a Verse (VERSE_ON_HIT).
# Her songs are kinds of their own: "verse" (War Chant; the spec's "chant", which the witch's told Chant already names
# with other rules), "tempo" and "anthem". Her skills are in SK (inert: nobody else carries them).
# (S4) Jeer at level 1 and War Chant at 3, and at 9 War Chant is let go; Jeer 1.4 and Dirge 1.0 (S1 to S3: 1.1, 0.8).
# JEER_FIRST=0 swaps the two skills' places back (SKALD_SWAP: the kit's levels and the one let go).
SKALD_T = dict(w=(2, 5, 3, 4, 6, 2), resolve=4, threat=1.0,
               kit=[(1, "Strike"), (1, "Jeer"), (3, "War Chant"), (5, "Rousing Air"), (7, "Tempo"), (9, "Dirge")])
SKALD_SWAP = {"Jeer": "War Chant", "War Chant": "Jeer"}
SKALD_T1 = dict(SKALD_T, kit=[(lv, SKALD_SWAP.get(n, n)) for lv, n in SKALD_T["kit"]])     # S1's kit (JEER_FIRST=0)
for _sk in (S("War Chant", 8, kind="verse", target="allies"),
            S("Jeer", 6, stat="magic", mult=1.4, kw="buffet", chance=0.5, turns=2),
            S("Rousing Air", 14, kind="heal", stat="magic", mult=0.5, target="allies"),
            S("Tempo", 10, kind="tempo", target="ally"),
            S("Dirge", 14, stat="magic", mult=1.0, target="all", kw="chill", chance=0.6, turns=2),
            S("Anthem", 0, kind="anthem", target="allies", turns=1)):
    _sk.update(FIELDS)
    SK[_sk["name"]] = R0.SK[_sk["name"]] = _sk
SK["Dirge"]["area"] = "rank"
SKALD_SKILLS = ("War Chant", "Jeer", "Rousing Air", "Tempo", "Dirge", "Anthem")


def class_t(name):
    """A hero class's template: rules_v0's HEROES, and the Ranger's with RANGER=1."""
    if name == "Ranger":
        if not D["RANGER"]:
            raise ValueError("the Ranger needs RANGER=1")
        return RANGER_T
    if name == "Skald":
        if not D["SKALD"]:
            raise ValueError("the Skald needs SKALD=1")
        return SKALD_T if D["JEER_FIRST"] else SKALD_T1
    return HEROES[name]
# Subclasses (TRADES=1): what each gives up, as measured on Dec 13 (tools/subclasses_d20.py; the first drafts that
# were far from the plain class were the Fire Mage's Frost Bolt, the Crusader's Payback alone and the Warden's Taunt).
# Kit changes: lose, a skill it never learns; early, a skill it learns at level 1 in place of the one lost; react: None,
# no reaction; power: None, no class power. Numbers, as modifiers (param): mods, the subclass's own from the run's
# start (armour, flips); worn, on whoever wears the style while TRADES is on, as the model has always played the
# Crusader's cover (an ally beside him has 1 Armour in place of CRUSADE_COVER, also for a Crusader taken mid-run).
TRADE = {"fire": dict(lose="Earth Armor"), "ice": dict(lose="Fireball", early="Frost Bolt"),
         "berserker": dict(mods=[{"key": "armour", "add": -2}]),
         "crusader": dict(react=None, worn=[{"key": "CRUSADE_COVER", "set": 1}]), "dawn": dict(lose="Circle"),
         "seer": dict(mods=[{"key": "flips", "set": 0}]), "warden": dict(power=None), "juggernaut": dict(power=None)}
# Spell upgrades (UPGRADES=1), first drafts: each class's pool as (name, tag, entry). An entry's "mods" are what one rank
# does, as modifiers (param): at rank r an "add" puts r times its value, a "more" multiplies by 1 + r times its value
# (a share more a rank, not compounded), a "mul" by its value to the power r, a "set" sets; "iii" are put on at rank
# III; "cap" is its last rank (3 if none). An upgrade is offered to a hero only if one of its "mods" is of use to it
# (fits: a skill it carries, its reaction or its class power; any other key always is).
UPS = {
    "Mage": [("Kindle", "fire", dict(mods=[{"key": "mult@element:fire", "more": 0.10}],
                                     iii=[{"key": "turns@element:fire", "add": 1}])),
             ("Frostbite", "ice", dict(mods=[{"key": "mult@Frost Bolt", "more": 0.15}],
                                       iii=[{"key": "turns@Frost Bolt", "add": 1}])),
             ("Arcane Bolt", "arcane", dict(mods=[{"key": "mult@Strike", "more": 0.20}], iii=[{"key": "flow", "add": 0.5}])),
             ("Afterglow", "arcane", dict(mods=[{"key": "ECHO", "add": 0.10}], iii=[{"key": "AFTERGLOW", "add": -1}])),
             ("Deep Well", "arcane", dict(mods=[{"key": "max_mana", "more": 0.15}])),
             ("Draw Deeper", "arcane", dict(mods=[{"key": "DRAW", "add": 0.10}]))],
    "Warrior": [("Heavy Hand", "blade", dict(mods=[{"key": "mult@Heavy Blow", "more": 0.15}])),
                ("Wide Swing", "blade", dict(mods=[{"key": "mult@" + n, "more": 0.10} for n in ("Cleave", "Shatter", "Sunder")])),
                ("Keen Edge", "blade", dict(mods=[{"key": "mult@Strike", "more": 0.15}])),
                ("Riposte", "guard", dict(mods=[{"key": "PAYBACK", "add": 1}])),
                ("Second Wind", "fury", dict(mods=[{"key": "POWER_USES", "add": 1}], cap=2)),
                ("Thick Skin", "guard", dict(mods=[{"key": "taken", "add": 0.05}]))],
    "Healer": [("Greater Mend", "mend", dict(mods=[{"key": "mult@kind:heal", "more": 0.15},
                                                   {"key": "mult@kind:revive", "more": 0.15}])),
               ("Radiance", "light", dict(mods=[{"key": "mult@Smite", "more": 0.15}])),
               ("Holy Bolt", "light", dict(mods=[{"key": "mult@Strike", "more": 0.20}])),
               ("Watchful", "mend", dict(mods=[{"key": "VIGIL", "more": 0.25}])),
               ("Long Dawn", "light", dict(mods=[{"key": "DAYBREAK", "add": 1}])),
               ("Fortune", "fate", dict(mods=[{"key": "flips", "add": 1}], cap=2))],
    "Tank": [("Shield Slam", "shield", dict(mods=[{"key": "mult@Shield Bash", "more": 0.15}, {"key": "mult@Slam", "more": 0.15}])),
             ("Bulwark", "shield", dict(mods=[{"key": "mult@kind:shield", "more": 0.15},
                                              {"key": "mult@kind:bulwark", "more": 0.15}])),
             ("Iron Will", "guard", dict(mods=[{"key": "GRIT", "add": 0.05}])),
             ("Challenge", "taunt", dict(mods=[{"key": "taunt", "add": 1}])),
             ("Thick Skin", "guard", dict(mods=[{"key": "taken", "add": 0.05}])),
             ("Keen Edge", "blade", dict(mods=[{"key": "mult@Strike", "more": 0.15}]))],
}
# what a key needs of a hero to be of use to it (fits): its reaction, its class power (None: any), a skill of a kind
OWNER = {"ECHO": ("react", "Afterglow"), "AFTERGLOW": ("react", "Afterglow"), "PAYBACK": ("react", "Payback"),
         "VIGIL": ("react", "Vigil"), "VIGIL_AT": ("react", "Vigil"), "VIGIL_MANA": ("react", "Vigil"),
         "STEP_IN": ("react", "Step In"), "POWER_USES": ("power", None), "GRIT": ("power", "Grit"),
         "GRIT_BELOW": ("power", "Grit"), "DRAW": ("power", "Draw Deep"), "DRAW_BELOW": ("power", "Draw Deep"),
         "DAYBREAK": ("power", "Daybreak"), "ONRUSH": ("power", "Onrush"), "taunt": ("kind", "taunt"),
         "PAYBACK_HEAVY": ("react", "Payback"), "OVERHEAL_SHIELD": ("kinds", ("heal", "revive")),
         "DAWN_MEND": ("power", "Daybreak"), "GRIT_FREE": ("power", "Grit"), "heal": ("kinds", ("heal", "revive")),
         "shield": ("kinds", ("shield", "bulwark")),
         "ONRUSH_SIDE": ("power", "Onrush"), "STEP_SHIELD": ("react", "Step In"), "step_count": ("react", "Step In"),
         "FOLLOW_AT": ("react", "Follow Shot"), "KILL_FREE": ("shooter", None)}
FLIP_KEYS = ("flips", "ALLY_FLIPS", "ALLY_FLIP_D4", "FOE_FLIP")    # of no use to a hero whose price sets its flips to 0

# ---- cards that paint (the review of Dec 16): rules/content/cards.json, read at import
import json as _json
import os as _os

CARD_FILE = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "content", "cards.json")
with open(CARD_FILE, encoding="utf-8") as _f:
    CARD_DATA = _json.load(_f)
CARDS = {c["id"]: c for c in CARD_DATA["cards"]}          # in the file's order
EVOS = {e["id"]: e for e in CARD_DATA["evolutions"]}
VERBS = ("more", "crit", "status", "tick", "end", "goad", "skip", "lose_action", "mend", "d4", "mana", "strike",
         "afterglow", "spread", "mark", "unmark", "turn_on_holder", "edge")       # edge (C5): Second Shaft
STATUSES = ("burn", "chill", "buffet", "stagger")
WHENS = ("any", "lands", "hit", "crit", "graze", "miss", "kill")
IFS = ("skill", "reach", "element", "target", "tgt_status", "att_status", "tgt_kind", "afterglow", "once", "at",
       "tgt_marked", "covered", "tgt_aims", "follow", "tgt_quarry")     # the last three (C5): the Ranger's cards
DEEDS = ("chill_kills", "buffets", "undead_smites")     # and "kills:<skill name>": enemies that skill killed


CLASSES = tuple(HEROES) + ("Ranger",)    # the classes a card may belong to (the Ranger's are dealt only with RANGER=1)

# ---- events on the road (E2, Dec 17): rules/content/events.json, read at import; event_errors() checks it
EVENT_FILE = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "content", "events.json")
with open(EVENT_FILE, encoding="utf-8") as _f:
    EVENT_DATA = _json.load(_f)
EVENT = {e["id"]: e for e in EVENT_DATA["events"]}       # in the file's order
EV_WORDS = ("gold", "food", "potion", "heal", "hurt", "mana", "flip", "dice", "ambush", "elite", "join", "doors", "edge",
            "status", "reroll", "fourth", "price", "no_breather", "pay_or")
EV_WHO = ("each", "roller")
EV_COSTS = ("hurt", "mana", "status")   # a roller's word of these kinds lands on the helper too, on a graze or a miss
EV_LINE = 48                            # the longest line of an event's text, for a phone


def card_errors(data):
    """Every name in the card file the model does not know: keys, selectors, verbs, statuses, skills."""
    err = []
    skills = set(SK)

    def key_ok(key):
        if key in PARAM_KEYS or key in STAT_KEYS:
            return True
        field, at, sel = key.partition("@")
        if not at or field not in SKILL_FIELDS:
            return False
        if sel == "all" or sel in skills:
            return True
        kind, _, val = sel.partition(":")
        return (kind == "element" and val in ("fire", "light")) or (kind == "kw" and val in STATUSES) or (
            kind == "target" and val in ("one", "all")) or (kind == "kind" and val in {x["kind"] for x in SK.values()})

    def rows_ok(where, rows):
        for i, r in enumerate(rows):
            at = "%s row %d" % (where, i)
            if r.get("on") not in ("own", "foe_any"):
                err.append("%s: on %r" % (at, r.get("on")))
            if r.get("when") not in WHENS:
                err.append("%s: when %r" % (at, r.get("when")))
            for k, v in r.get("if", {}).items():
                if k not in IFS:
                    err.append("%s: if %r" % (at, k))
                if k in ("tgt_status", "att_status") and any(x not in STATUSES for x in ([v] if isinstance(v, str) else v)):
                    err.append("%s: status %r" % (at, v))
                if k == "skill" and any(x not in skills for x in v):
                    err.append("%s: skill %r" % (at, v))
                if k == "once" and v not in ("turn", "round", "fight"):
                    err.append("%s: once %r" % (at, v))
                if k == "tgt_aims" and v != "back":
                    err.append("%s: tgt_aims %r" % (at, v))
            for d in r.get("do", []):
                if d.get("verb") not in VERBS:
                    err.append("%s: verb %r" % (at, d.get("verb")))
                for x in ([d["s"]] if isinstance(d.get("s"), str) else d.get("s", [])):
                    if x not in STATUSES:
                        err.append("%s: status %r" % (at, x))
    for c in data["cards"]:
        if c.get("kind") not in ("up", "knot") or c.get("cls") not in CLASSES:
            err.append("%s: kind or class" % c.get("id"))
        for m in c.get("mods", []):
            if not key_ok(m.get("key", "")):
                err.append("%s: key %r" % (c["id"], m.get("key")))
            ops = [o for o in ("add", "mul", "set") if o in m]
            if len(ops) != 1 or len(m[ops[0]]) != c["cap"]:
                err.append("%s: %r needs one of add, mul, set with one value a rank" % (c["id"], m.get("key")))
        for n in c.get("needs", []):
            if n not in {x["id"] for x in data["cards"]}:
                err.append("%s: needs %r" % (c["id"], n))
        rows_ok(c["id"], c.get("paints", []))
    for e in data["evolutions"]:
        if e.get("base") not in skills:
            err.append("%s: base %r" % (e["id"], e.get("base")))
        for n in e.get("needs", {}):
            if n not in {x["id"] for x in data["cards"]}:
                err.append("%s: needs %r" % (e["id"], n))
        count = (e.get("deed") or {}).get("count")
        if e.get("deed") and count not in DEEDS and not (isinstance(count, str) and count.startswith("kills:")
                                                         and count[len("kills:"):] in skills):
            err.append("%s: deed %r" % (e["id"], e["deed"]))
        for k in e.get("fields", {}):
            if e.get("base") in SK and k not in SK[e["base"]]:
                err.append("%s: field %r" % (e["id"], k))
        rows_ok(e["id"], e.get("paints", []))
    return err


def card_mods(u):
    """The modifiers u's cards put on it, card by card in the order taken, one value a rank."""
    out = []
    for cid, r in u.cards.items():
        for m in CARDS[cid]["mods"]:
            op = next(o for o in ("add", "mul", "set") if o in m)
            out.append({"key": m["key"], op: m[op][r - 1]})
    return out

UP = {name: e for pool in UPS.values() for name, tag, e in pool}
UP_TAG = {name: tag for pool in UPS.values() for name, tag, e in pool}
# the simulated player's pick among the three offered: the first of its class's list
UP_PICK = {"Mage": ("Kindle", "Afterglow", "Deep Well", "Draw Deeper", "Frostbite", "Arcane Bolt"),
           "Warrior": ("Wide Swing", "Heavy Hand", "Second Wind", "Riposte", "Thick Skin", "Keen Edge"),
           "Healer": ("Greater Mend", "Watchful", "Radiance", "Fortune", "Long Dawn", "Holy Bolt"),
           "Tank": ("Thick Skin", "Iron Will", "Bulwark", "Shield Slam", "Challenge", "Keen Edge")}
# a subclass's offers lean to its own tag
SUB_TAG = {"fire": "fire", "ice": "ice", "berserker": "fury", "crusader": "blade", "dawn": "light", "seer": "fate",
           "warden": "guard", "juggernaut": "guard"}
# Each class's two styles (the d20 tab, "What a hero carries: styles"), and the names they are shown by
STYLE_OF = {"Mage": ("fire", "ice"), "Warrior": ("berserker", "crusader"), "Healer": ("dawn", "seer"),
            "Tank": ("warden", "juggernaut")}
STYLE_NAME = {"fire": "Fire Mage", "ice": "Ice Mage", "berserker": "Berserker", "crusader": "Crusader",
              "dawn": "Dawn Priest", "seer": "Seer", "warden": "Warden", "juggernaut": "Juggernaut"}
AI = {name: t["ai"] for name, t in ENEMIES.items()}
AI["Skeleton Archer"] = [("Shot", 3, None), ("Volley", 1, "late")]
AI["Wolf"] = [("Bite", 3, None), ("Pounce", 1, "pounce"), ("Howl", 1, "once")]      # Pounce's weight is D's POUNCE

# Armour, Ward, rank and Speed: set by the class or the creature, as Resolve and Threat are, and never by level.
# The heroes', the Trork Warrior's, the Ghoul's, the Archer's and the Witch's Armour and Ward are the paper games';
# the Zombie's and the Wolf's Armour too; the rest are first numbers. Speed is what 2 + Agility gives each at level 1
# (check_d20.py holds that), kept for good: the Wolf of the party has 9 and the enemies' Wolf 8, as there.
NUM = {
    "Tank": (16, 14, "front", 4), "Warrior": (14, 13, "front", 6), "Mage": (11, 16, "back", 5), "Healer": (12, 17, "back", 5),
    "Ranger": (12, 13, "back", 7), "Skald": (12, 15, "back", 5),
    "Bear": (14, 12, "front", 4), "Wolf": (13, 11, "front", 9), "Owl": (12, 15, "back", 6),
    "Zombie": (9, 10, "front", 4), "Ghoul": (14, 12, "front", 8), "Skeleton Archer": (13, 13, "back", 6),
    "Trork Warrior": (14, 14, "front", 5), "Trork Doctor Witch": (11, 16, "back", 5),
    "Aberrant Brute": (13, 14, "front", 4), "Trork Chieftain": (15, 15, "front", 5),
}
ENEMY_SPEED = {"Wolf": 8}       # where a creature of the enemies' differs from the party's of the same name
# Named sets of numbers. core: the model as step 2 tuned it on Dec 10, before Angel's three calls and the first slice
# (results/d20/core holds its tables)
# slice1: as tuned on Dec 10 with his three calls, class powers and tricks, before sidesteps and reactions
# (results/d20/slice1)
SETS = {
    "core": {"STYLES": 0, "STAGGER_SOFT": 0, "GUARD_CUT": 1.0, "SPEED_FIXED": 0, "POWERS": 0, "TRICKS": 0, "AGI_PER_SIDE": 0,
             "REACTIONS": 0, "NORMAL.dmg": 1.39, "MINIBOSS.dmg": 1.39, "BOSS.dmg": 1.60, "COOP_DMG": 0.185,
             "LUCK_PER_FACE": 0, "CRIT_TOP": 1.0, "ONRUSH_BEFORE": 0, "CARRY": 0},
    "slice1": {"STYLES": 0, "AGI_PER_SIDE": 0, "REACTIONS": 0,
               "NORMAL.dmg": 1.50, "MINIBOSS.dmg": 1.50, "BOSS.dmg": 1.73, "COOP_DMG": 0.19,
               "LUCK_PER_FACE": 0, "CRIT_TOP": 1.0, "ONRUSH_BEFORE": 0, "CARRY": 0},
    # the rules as taken on Dec 11, before his ladder and Onrush declared before the blow (Dec 12)
    "slice2": {"STYLES": 0, "NORMAL.dmg": 1.76, "MINIBOSS.dmg": 1.76, "BOSS.dmg": 2.02, "COOP_DMG": 0.20,
               "LUCK_PER_FACE": 0, "CRIT_TOP": 1.0, "ONRUSH_BEFORE": 0, "CARRY": 0},
    # the rules as they stood on Dec 12 with his ladder and the Onrush declared first, before the bar's four skills
    "slice3": {"STYLES": 0, "COOP_DMG": 0.20, "CARRY": 0},
    # the rules as they stood on Dec 13 with the bar's four skills, before styles
    "slice4": {"STYLES": 0, "COOP_DMG": 0.20},
    # what 0.2.0 and 0.2.1 played (Dec 16): the cards, and enemies retuned to them. 0.2.0: enemies 2% harder
    # (1.826 / 2.091), four heroes 67.7%, the Mage with allies 66.4% at 1,000 runs. 0.2.1, with the four evolutions
    # made reachable (a card at rank II; cards.json): 1.832 / 2.098 and COOP_DMG 0.227, measured in the Java simulator
    # at 3,000 runs: four heroes 67.8%, the Mage with allies 66.0%, without a healer 68.8% and 61.7%. (The pool has
    # grown since, so this set no longer plays those builds roll for roll.)
    "play021": {"CARDS": 1, "NORMAL.dmg": 1.832, "MINIBOSS.dmg": 1.832, "BOSS.dmg": 2.098, "COOP_DMG": 0.227},
    # what 0.3.0 and 0.3.1 played (Dec 16), over play021's numbers: the full pools; the elements in their
    # second draft with the four reactions; a Guard that readies a sidestep; the Warrior's Strike bringing half again
    # as much mana; the first boss 12% softer; a party with nobody in front standing its sturdiest there; and enemies
    # that read the party (SEATS). For parties of several heroes: weights by class, fitted to the eleven measured
    # parties with no class twice (an ally's weight is under nothing: two heroes with two allies are weaker than two
    # heroes' weights say). For a hero alone: a number for each of the sixteen parties the companions question
    # offers, with enemies that lose health in step with the weight under 1 (SEAT_HP_LOW 1.0), each found by
    # measuring that party at several strengths. The readings are in docs/design/d20-draft.md and the build log.
    "play031": {"CARDS": 1, "NORMAL.dmg": 1.832, "MINIBOSS.dmg": 1.832, "BOSS.dmg": 2.098, "COOP_DMG": 0.227,
                "ELEMENTS": 1, "REACT": 1, "GUARD_SIDE": 1, "FRONT_STAND": 1, "STRIKE_FLOW_BY.Warrior": 1.5, "BOSS1": 0.88,
                "SEATS": 1, "SEAT_STEP": 0.267, "SEAT_HP_LOW": 1.0,
                "SEAT_W.Tank": 0.68, "SEAT_W.Warrior": 1.08, "SEAT_W.Mage": 1.3, "SEAT_W.Healer": 0.94, "SEAT_W.ally": -0.2,
                "SEAT_LONE.Tank/Bear+Owl+Wolf": 0.79, "SEAT_LONE.Tank/Owl+Wolf+Wolf": 0.91,
                "SEAT_LONE.Tank/Bear+Wolf+Wolf": 0.89, "SEAT_LONE.Tank/Bear+Bear+Owl": 0.52,
                "SEAT_LONE.Warrior/Bear+Owl+Wolf": 1.05, "SEAT_LONE.Warrior/Owl+Wolf+Wolf": 0.97,
                "SEAT_LONE.Warrior/Bear+Wolf+Wolf": 1.11, "SEAT_LONE.Warrior/Bear+Bear+Owl": 0.91,
                "SEAT_LONE.Mage/Bear+Owl+Wolf": 1.02, "SEAT_LONE.Mage/Owl+Wolf+Wolf": 0.88,
                "SEAT_LONE.Mage/Bear+Wolf+Wolf": 1.0, "SEAT_LONE.Mage/Bear+Bear+Owl": 1.02,
                "SEAT_LONE.Healer/Bear+Owl+Wolf": 0.94, "SEAT_LONE.Healer/Owl+Wolf+Wolf": 0.82,
                "SEAT_LONE.Healer/Bear+Wolf+Wolf": 0.93, "SEAT_LONE.Healer/Bear+Bear+Owl": 0.8},
    # what 0.4.0 to 0.7.0 played (Dec 16), over play031: the enemies that ask for an answer (the Omen
    # with OMEN_GUARD at its 1; the Brute's Bloat and Burst; the Chieftain's Earthsplitter and Bloodrage; the Ghoul's
    # sure Numb). With those keys alone four heroes read 61.5% at 3,000 runs in the Java simulator (65.8% before),
    # the Healer alone 17 to 20 points less and the Tank with two Wolves 14 less. So the boss's damage is 1.95 (four
    # heroes 65.3% at 3,000 runs), the Healer's seat 0.90 (parties with a Healer lost most: the bosses reward damage
    # now), and each of the sixteen lone weights was measured again at four weights. The witch's told Chant (AURA 2)
    # and STAND 16 stay off. The readings are in docs/design/d20-draft.md and the build log.
    "play070": {"CARDS": 1, "NORMAL.dmg": 1.832, "MINIBOSS.dmg": 1.832, "BOSS.dmg": 1.95, "COOP_DMG": 0.227,
             "ELEMENTS": 1, "REACT": 1, "GUARD_SIDE": 1, "FRONT_STAND": 1, "STRIKE_FLOW_BY.Warrior": 1.5, "BOSS1": 0.88,
             "OMEN": 1, "BLOAT": 3, "EARTHSPLIT": 1, "CHIEF_WILD": 2, "NUMB_ANY": 1,
             "SEATS": 1, "SEAT_STEP": 0.267, "SEAT_HP_LOW": 1.0,
             "SEAT_W.Tank": 0.68, "SEAT_W.Warrior": 1.08, "SEAT_W.Mage": 1.3, "SEAT_W.Healer": 0.9, "SEAT_W.ally": -0.2,
             "SEAT_LONE.Tank/Bear+Owl+Wolf": 0.8, "SEAT_LONE.Tank/Owl+Wolf+Wolf": 0.895,
             "SEAT_LONE.Tank/Bear+Wolf+Wolf": 0.9, "SEAT_LONE.Tank/Bear+Bear+Owl": 0.57,
             "SEAT_LONE.Warrior/Bear+Owl+Wolf": 1.06, "SEAT_LONE.Warrior/Owl+Wolf+Wolf": 0.97,
             "SEAT_LONE.Warrior/Bear+Wolf+Wolf": 1.11, "SEAT_LONE.Warrior/Bear+Bear+Owl": 0.95,
             "SEAT_LONE.Mage/Bear+Owl+Wolf": 1.03, "SEAT_LONE.Mage/Owl+Wolf+Wolf": 0.88,
             "SEAT_LONE.Mage/Bear+Wolf+Wolf": 0.99, "SEAT_LONE.Mage/Bear+Bear+Owl": 1.05,
             "SEAT_LONE.Healer/Bear+Owl+Wolf": 0.9, "SEAT_LONE.Healer/Owl+Wolf+Wolf": 0.77,
             "SEAT_LONE.Healer/Bear+Wolf+Wolf": 0.88, "SEAT_LONE.Healer/Bear+Bear+Owl": 0.8,
             # since 0.5.0 the Ranger is offered (RANGER 1; with it at 0 this set plays 0.4.0's game roll for roll).
             # Her skills' numbers are the review's (Aimed Shot 1.7): in the Mage's seat among four she read 68.1% at
             # 1,000 runs, so her seat weighs a plain 1; alone, each company was measured at five weights
             "RANGER": 1, "SEAT_W.Ranger": 1.0,
             "SEAT_LONE.Ranger/Bear+Owl+Wolf": 0.96, "SEAT_LONE.Ranger/Owl+Wolf+Wolf": 0.845,
             "SEAT_LONE.Ranger/Bear+Wolf+Wolf": 0.99, "SEAT_LONE.Ranger/Bear+Bear+Owl": 0.92},
    # (S3) the Skald as S1 built her (Dec 16), over any set: Refrain's d4 on a roll 1 to 4 short, no Verse for her
    # hits, War Chant's 2, her Strike a spell by the Mage's rule, and S1's simulated player. With SKALD=1 it plays
    # S1's fixtures roll for roll
    # (S4) and S1's kit: War Chant at 1, Jeer at 3 and let go at 9, Jeer 1.1, Dirge 0.8
    "skald1": {"REFRAIN": 1, "VERSE_ON_HIT": 0, "CHANT_VERSES": 2, "SKALD_SPELL": 0, "REFRAIN_GRAZE": 2, "JEER_FIRST": 0,
               "SK.Jeer.mult": 1.1, "SK.Dirge.mult": 0.8},
}
# what the game plays since 0.8.0 (Dec 22), over play070: growth, no enemy at the same hero twice running, and today's enemies at fair
# sizes on a journey (after Angel's play, "pretty hard": killed in three hits, his Mage and Healer down in two shots)
SETS["play"] = dict(SETS["play070"], **{
    "GROWTH": 2, "AIM_SPREAD": 1, "RD.FIRST_FORM": 1, "RD.PLACES": 2,
    "RD.FOE1": 0.35, "RD.FOE2": 0.38, "RD.FOE3": 0.41, "RD.FOEHP1": 1.8, "RD.FOEHP2": 2.3, "RD.FOEHP3": 2.4,
    # a journey begins brisk: a plain fight takes 3.2 rounds on the first day, 4 to 4.3 on the next two, 4.7 to 5.1 in lands 2 and 3
    # (without these 5.3 on the first day and 3.1 on the third: rounds of the simulated player, 48 journeys)
    "RD.FOEHP1D1": 0.6, "RD.FOEHP1D2": 0.95, "RD.FOEHP1D3": 1.4, "RD.FOEHP2D1": 0.9, "RD.FOEHP2D2": 0.95, "RD.FOEHP2D3": 1.2,
    "RD.FOEHP3D1": 1.1, "RD.FOEHP3D2": 1.2, "RD.FOEHP3D3": 1.35})
# what 0.8.0 to 0.8.2 played: the set as it stood until Angel's play of Dec 23
SETS["play082"] = dict(SETS["play"])
# Dec 23 (Claude's call, after that play: his first mini-boss took 14 rounds and 395 s, ten of the rounds on the Brute alone): the big ones
# have about half and three quarters of the health they had, and do in that time what they did in all of it. Under two thirds of its health a
# mini-boss acts twice a round, as the Chieftain did at half of his, and he from two thirds too; the Brute bursts after two sword hits, not three
SETS["play"].update({"MINIBOSS.hp": 1.1, "MINIBOSS.enrage": 0.667, "BOSS.hp": 2.65, "BOSS.enrage": 0.667, "BLOAT": 2})
# ... and with the enemies of three lands in their place ("/rpg rules foes on"): their numbers were set for sizes first (a plain blow
# takes 28 to 33% of the Mage, nobody goes from full to down in one round in more than 2% of fights), then for the rate (85 to 90% of
# journeys for four heroes; since Dec 23, when they became the game's own enemies, 90 to 95%, with the shorter fights against the big ones of
# "play": the lands' health is lower and their days' factors higher by as much, so that a big one's helpers are hardly sturdier than on the road).
# The same night plain fights of lands 2 and 3 took a player like Angel 52 and 66 segments against 33 in the first: whoever is no big one has 0.55 of
# that health since, the big ones about 0.85 (their own "hp" in foes.json), and the blows are larger for it (RD.FOE2, RD.FOE3; land 1's by default as before).
# RD.FOE stands for how hard they hit in the end: 1 suits a player who knows them, the game plays less by default (world/Switches.GENTLE, for these numbers 0.65)
# The readings are in rules/results/d20/README.md
SETS["foes"] = dict(SETS["play"], **{
    "FOES": 2, "WOUNDS": 1, "LAST": 2.0,
    "RD.FOE1": 0.452, "RD.FOE2": 0.715, "RD.FOE3": 0.76, "RD.FOEHP1": 1.9, "RD.FOEHP2": 1.6, "RD.FOEHP3": 1.5,
    "RD.FOEHP1D1": 0.7, "RD.FOEHP1D2": 1.05, "RD.FOEHP1D3": 1.35, "RD.FOEHP2D1": 0.834, "RD.FOEHP2D2": 0.79, "RD.FOEHP2D3": 0.79,
    "RD.FOEHP3D1": 0.84, "RD.FOEHP3D2": 0.84, "RD.FOEHP3D3": 0.889,    # the middle of a plain fight: 4 to 5 rounds in land 1, 3 to 4 after it
    "RD.FOE_Tank": 0.255, "RD.FOE_Warrior": 0.015, "RD.FOE_Mage": -0.225, "RD.FOE_Healer": -0.01, "RD.FOE_Ranger": -0.03,
    "RD.FOEHP_Tank": -0.11, "RD.FOEHP_Warrior": 0.01, "RD.FOEHP_Mage": 0.14, "RD.FOEHP_Healer": -0.06, "RD.FOEHP_Ranger": -0.04,
    "RD.FOE_ally": -0.09, "RD.FOEHP_ally": -0.152})         # without these a hero alone with three allies cleared 0 to 6%
# play070 is what the fixtures older than growth are made on
PLAY, FOES_SET, BEFORE = "play", "foes", "play070"


def lay_set(args):
    """For a tool: the set its command names (SET=play070), or else the one the game plays, laid; its name."""
    name = next((a[4:] for a in args if a.startswith("SET=")), PLAY)
    setting("SET", name)
    return name
AFFIXES = ("armoured", "swift", "regenerating", "vengeful", "splitting")
DOORS = ("plain", "elite", "treasure", "trap", "shrine")
DOORS2 = ("fight", "elite", "road", "trader", "shrine", "trap")     # DOORS=2's kinds, in the draw's order
ROOMS = ("road", "trader", "shrine", "trap")                         # ... those with no fight behind them
MISS, GRAZE, HIT, CRIT = 0, 1, 2, 3
DEG = ("miss", "graze", "hit", "crit")


class Unit(R0.Unit):
    def __init__(self, name, tmpl, level, side, base, gear=0, mods=None, traits=0, per=None, hero=False):
        self.mods = []                      # its own modifiers (param): upgrades, a subclass's price, traits
        self.price = []                     # a subclass's own modifiers (TRADE's mods), from the run's start
        # (GROWTH) its forms, cards and trophy; its rows of the fight's moments; its numbers only growth reads; the gold
        # faces of its die, kept from fight to fight; the use of a move in hand
        self.grown, self.ev, self.own, self.own_by, self.gold, self.cast = None, {}, {}, {}, [], None
        self.bare = None                    # ... its Strike as a card calls it (THINGS: beside a weapon that lands late)
        # (FOES) its trick and the trick's state, the fight's Ring; a mana flow the spores hold back; how it was made, its Power
        # then; called back once, gone without a fall
        self.trk = self.tk = self.ring = self.flow_was = self.made = None
        self.power0, self.called, self.left_us = 1.0, False, False
        self.style = None
        R0.Unit.__init__(self, name, tmpl, level, side, base, gear=gear, mods=mods, traits=traits, per=per)
        self.armour, self.wardn, self.rank, self.speedn = NUM[name]
        if side == 1:
            self.speedn = ENEMY_SPEED.get(name, self.speedn)
        self.at = None                      # (GROWTH) the rank it was moved into; None: it stands in its own
        self.hero = hero
        self.flips_max = int(D["FLIP_PER_LUCK"] * self.a["luck"]) if hero else 0
        self.flips = self.flips_max         # kept from fight to fight, as health and Signature charge are
        self.cp = POWER.get(name) if hero and D["POWERS"] else None        # its class power
        self.cp_max = int(param(self, "POWER_USES")) if self.cp else 0
        self.cp_uses = self.cp_max          # kept from fight to fight too: a camp gives them back
        dodges = side == 0 and (hero or D["ALLY_SIDES"]) and D["AGI_PER_SIDE"] > 0
        self.sides_max = int(self.a["agility"] // D["AGI_PER_SIDE"]) if dodges else 0
        self.sides = self.sides_max         # sidesteps: kept from fight to fight, back at a camp
        name_key = REACT.get(name) if hero and D["REACTIONS"] else None
        self.react = name_key[0] if name_key and (param(self, name_key[1]) or (name == "Healer" and param(self, "RAISE"))) else None
        self.vigils_max = int(param(self, "RAISE_USES")) if self.react == "Vigil" and param(self, "RAISE") else 0
        self.vigils = self.vigils_max       # the first draft's raises: kept from fight to fight, back at a camp
        self.steppers, self.keepers = [], []    # whose Step Ins and whose Vigils stand by it, in seat order: set for a fight
        self.affix, self.big, self.team, self.stage = None, False, None, 1
        self.undead = bool(tmpl.get("undead"))
        self.weak, self.resist = tuple(tmpl.get("weak", ())), tuple(tmpl.get("resist", ()))
        self.wild = self.pack = self.pounces = self.stands = self.brittle = self.numbs = self.aura = False
        self.style, self.opp, self.portent = None, [], None     # a hero's style; the other side; the Seer's kept dice
        self.srank = 1                      # its style's rank (RANKS): I, II or III
        self.ups = {}                       # its upgrades and their ranks (UPGRADES)
        self.cards, self.evos = {}, []      # its cards (id to rank, in the order taken) and evolutions (CARDS)
        self.base_mana, self.base_flips, self.base_cp = self.max_mana, self.flips_max, self.cp_max
        self.base_armour, self.base_ward, self.base_hp, self.base_sides = self.armour, self.wardn, self.max_hp, self.sides_max

    wound = 0                               # (WOUNDS) health that nothing mends before the fight is over
    aimed = None                            # (AIM_SPREAD) an enemy's: whom its last move on one member went at
    hpx = 1.0                               # (ROAD) the journey's factor on this enemy's health, for whoever joins it

    def reset(self):
        R0.Unit.reset(self)
        self.aimed, self.wound = None, 0
        self.smote = self.dawn = False      # the Crusader's smite used this fight; the Dawn Priest's two dice owed
        self.jug, self.fate, self.steps, self.blows, self.lowest = 0, None, 0, 0, 1.0    # the Juggernaut's d4s owed; a
        # die the Seer placed on this unit's next roll; Step Ins fired, blows taken and the lowest share of health this fight
        self.jugd = 0                       # the blows the Juggernaut's blow in hand carries as damage (JUG_DMG)
        self.jugh = 0                       # the blows that have hardened him this fight (JUG_ARMOUR)
        self.order, self.unhurt, self.killer, self.gone = 0, True, None, False
        self.cower, self.numb, self.surged, self.dawned = 0, 0, False, False
        self.stepped = self.paid = self.vigiled = self.raised = False      # a reaction used: this round (three), this fight
        self.stepped2, self.smites = False, 0       # a Warden's second Step In this round, smites this fight (RANKS)
        self.grit_free = False              # the cards' GRIT_FREE used this fight
        self.guard_sided = False            # GUARD_SIDE's free sidestep used this Guard
        self.marks = set()                  # (C3) the seats whose Grudge marks it
        self.omen_state, self.bloat, self.chant_left = {}, 0, 0     # (B1) Omens shown, Bloat's pips, Chant's round
        self.burst_due = False              # (B4) Bloat filled: his next shown move is Burst
        self.steps_round = 0                # (C3) attacks its Step In covered this round
        self.allyflips_used, self.foeflip_round = 0, None     # (C3) Second Sight's uses, Thread Turner's round
        self.killdraw = self.steadied = self.followed = False    # (Ranger) Kill Draw waiting; Steady this turn; Follow
        self.quarry = 0                     # Shot used this round. Turns a Ranger's Quarry has left on this enemy
        self.quarry_by = None               # (C5) the seat of the Ranger who laid it
        self.verses = int(param(self, "VERSE_START")) if sings(self) else 0     # (Skald) her pool of Verses this fight
        self.anthem = False                 # (Skald) Anthem: its next roll keeps the higher of two
        self.tempo = False                  # (Skald) Tempo: its next skill that costs TEMPO_MAX or less is free
        self.killfree = False               # (C5) the waiting higher of two came from a Kill Draw (not a card's edge)
        self.painted, self.skip, self.d4_owed = {}, 0, False    # rows fired (once), actions to lose, a d4 owed
        # the seat that laid each status (E1): a party member's index, or an enemy's slot; None: nobody yet
        self.burn_by = self.chill_by = self.buffet_by = self.stag_by = self.dazzle_by = None
        self.dazzle, self.topcut = 0, None      # Dazzle's turns (E4); a Topple's cut on a big enemy's next move (E3)
        self.goad_by, self.goad_n = None, 0     # whose goad its next attacks go at, and how many
        # growth's second version (GROWTH=2; rules/growth.py): the rank it was moved into, the marks it wears by name, its
        # shield's traits, what it has laid (delayed blows, ground, stances, beasts, walls), and the fight's own counters
        self.at, self.worn, self.aegis, self.things, self.gn, self.f, self.cast = None, {}, None, [], {}, None, None
        self.tied, self.pulled, self.lit, self.ring = None, False, False, None      # (FOES) the Spider that holds it, pulled to the front, on fire

    def acts(self):
        return 1 if self.trk == "kneel" and self.tk.n == 1 else R0.Unit.acts(self)      # (FOES) on his knees: one, to rise


# ---- one parameter lookup per unit (Dec 16)
# A unit's numbers are D's, changed by its own modifiers, u.mods: a list of dicts {"key": K, "add": x}, {"key": K,
# "mul": x} or {"key": K, "set": x}. The result is the last "set" if any, else (the base + the sum of the adds) times
# each "mul" in turn. With no modifier the base itself comes back, untouched (an int stays an int). Keys:
#   a number of D that belongs to one unit's class, style, power, reaction or upgrade: param(u, "ECHO") and the like
#     (PARAM_KEYS lists them; the die's and the run's numbers stay plain D, and so does a switch that turns a part
#     off with 0 at its gate, ECHO, GRIT, DRAW and DAYBREAK, so that an upgrade adding to it never turns it back on);
#   a unit's own stats, base its own value: armour, ward, max_hp, max_mana, flips, sides (the most a rest),
#     taken (a share less damage taken, base 0), flow (the share of its Flow a Strike brings, base 1), taunt (turns
#     more a Taunt or a Bastion holds the enemies, base 0);
#   a field of a skill (mult, cost, turns, chance): "<field>@<skill name>", "<field>@element:<element>",
#     "<field>@kind:<kind>", "<field>@all" (sparam). A skill's mult keeps today's order in damage(): the stat times the
#     base, then each "mul".
PARAM_KEYS = ("POWER_USES", "GRIT", "GRIT_BELOW", "ONRUSH", "DRAW", "DRAW_BELOW", "DAYBREAK", "STEP_IN", "PAYBACK",
              "AFTERGLOW", "ECHO", "VIGIL", "VIGIL_AT", "VIGIL_MANA", "RAISE", "RAISE_USES", "FIRE_FROM", "FIRE_TO",
              "ICE_LOSE", "ICE_FROM", "ICE_TO", "BERSERK", "BERSERK_AT", "BERSERK_BOTH", "SMITE", "CRUSADE_COVER",
              "JUG_MAX", "JUG_DMG", "JUG_ARMOUR", "SEER_LOW", "SEER_HIGH",
              "PAYBACK_HEAVY", "OVERHEAL_SHIELD", "DAWN_MEND", "GRIT_FREE",
              "ONRUSH_SIDE", "ALLY_FLIPS", "ALLY_FLIP_D4", "FOE_FLIP", "ANCHOR", "STEP_SHIELD",
              "FOLLOW_AT", "KILL_FREE",
              "VERSE_START", "VERSE_MAX", "CHANT_VERSES", "TEMPO_MAX", "VERSE_ON_HIT")        # (S1) the Skald's numbers         # (C5) the Ranger's reaction's threshold, Chain of Kills
STAT_KEYS = ("armour", "ward", "max_hp", "max_mana", "flips", "sides", "taken", "flow", "taunt", "step_count",
             "crit_face", "heal", "shield")    # crit_face: the crit starts this many faces lower (never below 17);
#                                              heal, shield: a share more on the heals and shields the unit makes
SKILL_FIELDS = ("mult", "cost", "turns", "chance", "graze_kw", "rider_off")
SELECTORS = ("element:", "kw:", "target:", "kind:")     # beside a skill's name and "all"


def parts(base, ms):
    """(the base with its adds, or the last set; the product of the muls, 1.0 if none)."""
    sets = [m["set"] for m in ms if "set" in m]
    if sets:
        return sets[-1], 1.0
    adds = [m["add"] for m in ms if "add" in m]
    b = base + sum(adds) if adds else base
    mul = 1.0
    for m in ms:
        if "mul" in m:
            mul = mul * m["mul"]
    return b, mul


def combine(base, ms):
    if not ms:
        return base
    b, mul = parts(base, ms)
    return b if all("mul" not in m for m in ms) or any("set" in m for m in ms) else b * mul


def bare(u):
    """Has u no modifier at all, neither its own nor its style's price? Then every number of it is the plain one."""
    return u is None or (not u.mods and not (u.style in TRADE and TRADE[u.style].get("worn") and trades()))


def mods_of(u, keys):
    if u is None:
        return []
    ms = u.mods
    if trades() and u.style in TRADE and TRADE[u.style].get("worn"):     # a style's price, on whoever wears it
        ms = ms + TRADE[u.style]["worn"]
    return [m for m in ms if m["key"] in keys] if ms else []


def scaled(m, r):
    """One modifier of an upgrade's entry at rank r."""
    if "add" in m:
        return {"key": m["key"], "add": m["add"] * r}
    if "more" in m:
        return {"key": m["key"], "mul": 1.0 + m["more"] * r}
    if "mul" in m:
        return {"key": m["key"], "mul": m["mul"] ** r}
    return dict(m)


def up_mods(u):
    """The modifiers a hero's upgrades put on it, rank by rank (UPGRADES)."""
    out = []
    for name, r in u.ups.items():
        if r:
            e = UP[name]
            out += [scaled(m, r) for m in e["mods"]] + (list(e.get("iii", ())) if r >= 3 else [])
    return out


def param(u, key):
    """D[key] changed by u's modifiers (u None: D[key])."""
    if bare(u):
        return D[key]
    return combine(D[key], mods_of(u, (key,)))


def pparts(u, key):
    """param's two parts, for a sum that multiplies in its own order (the Vigil's mend)."""
    return parts(D[key], mods_of(u, (key,)))


def ustat(u, key, base):
    """One of u's own stats (STAT_KEYS), from its base."""
    if bare(u):
        return base
    return combine(base, mods_of(u, (key,)))


def skill_keys(skl, field):
    keys = ["%s@%s" % (field, skl["name"]), "%s@kind:%s" % (field, skl["kind"]), "%s@all" % field,
            "%s@target:%s" % (field, skl["target"])]
    if skl["element"]:
        keys.append("%s@element:%s" % (field, skl["element"]))
    if skl["kw"]:
        keys.append("%s@kw:%s" % (field, skl["kw"]))
    return keys


def sparam(u, skl, field):
    """A field of a skill as u uses it: the skill's own value changed by u's modifiers on it. (A move made by growth has
    them folded in already: it says by whom.)"""
    if "by" in skl or bare(u):
        return skl[field]
    return combine(skl[field], mods_of(u, skill_keys(skl, field)))


def sparts(u, skl, field):
    if "by" in skl or bare(u):
        return skl[field], 1.0
    return parts(skl[field], mods_of(u, skill_keys(skl, field)))


def trades():
    """Is a subclass's price paid? TRADES, or CARDS (a hero that starts in a subclass pays it)."""
    return bool(D["TRADES"] or D["CARDS"])


def seen_turns(u, s):
    """The turns of a skill's keyword as the simulated player values it: with CARDS its holder's (a card's longer Burn
    or Chill), else the skill's own, as the model has always played it. (GROWTH: of an endless one, four.)"""
    if D["GROWTH"]:
        return min(G.BURN_LEFT, sparam(u, s, "turns"))
    return sparam(u, s, "turns") if D["CARDS"] else s["turns"]


def beside(u):
    """The living party member in a seat next to u's (the party's order is its seats) with the smallest share of its
    health; a tie, the lower seat. None if none."""
    i = u.team.index(u) if u in u.team else -1
    near = [p for j, p in enumerate(u.team) if abs(j - i) == 1 and p.hp > 0]
    return min(near, key=lambda p: (p.hp / float(p.max_hp), p.slot)) if near else None


def mend_more(u):
    """A share more on the heals u makes (a card's "heal"): 1.0 with none."""
    h = ustat(u, "heal", 0)
    return 1.0 + h if h else 1.0


def shield_more(u):
    h = ustat(u, "shield", 0)
    return 1.0 + h if h else 1.0


def vigil_amount(h):
    """The Vigil's mend: h's Magic times VIGIL times its muls, in that order."""
    b, mul = pparts(h, "VIGIL")
    return int(h.magic * b * mul + 0.5)


def top(p):
    """How far p can be mended now: its health, less its deep wounds."""
    return p.max_hp - p.wound


def mend(h, p, amt, overheal=0):
    """h mends p by amt. With h's OVERHEAL_SHIELD (or a skill's overheal, the larger holds) what heals past full is a
    shield, up to that share of p's health."""
    over = p.hp + amt - top(p)
    p.hp = min(top(p), p.hp + amt)
    o = max(param(h, "OVERHEAL_SHIELD"), overheal) if overheal else param(h, "OVERHEAL_SHIELD")
    if o and over > 0:
        p.shield, p.shield_t = max(p.shield, min(float(over), o * p.max_hp)), max(p.shield_t, 2)


def restat(u):
    """u's own stats from their bases and its modifiers (after u.mods changed). Health, flips and sidesteps in hand
    are the caller's to set."""
    u.armour, u.wardn = ustat(u, "armour", u.base_armour), ustat(u, "ward", u.base_ward)
    full = u.hp == u.max_hp
    u.max_hp = ustat(u, "max_hp", u.base_hp)
    if full:
        u.hp = u.max_hp
    u.max_mana = ustat(u, "max_mana", u.base_mana)
    u.flips_max, u.sides_max = ustat(u, "flips", u.base_flips), ustat(u, "sides", u.base_sides)


# ---- paint: what a face does once rolled (cards and evolutions; docs/prompts.md "A paint row")
_CLOCK = [0, 0]                         # a round and a turn counter, for a row's "once"
PRE = ("more", "crit")                  # verbs read before a blow's damage is dealt


def painter(u, skl):
    return bool(u.cards) or bool(skl.get("evo"))


def rows_for(u, skl, on):
    """(card, rank, index, row) of u's rows on this side, its cards in the order taken (each card's rows in the
    file's order), then the evolution's rows of this skill."""
    for cid, r in u.cards.items():
        for i, row in enumerate(CARDS[cid]["paints"]):
            if row["on"] == on and r >= row.get("from", 1):
                yield cid, r, i, row
    evo = skl.get("evo") if skl is not None else None
    if evo and on == "own":
        for i, row in enumerate(EVOS[evo]["paints"]):
            yield evo, 1, i, row


def statuses(u):
    return {k for k, on in (("burn", u.burn_t > 0), ("chill", u.chill > 0), ("buffet", u.buffet > 0), ("stagger", u.stag)) if on}


def _listed(v):
    return [v] if isinstance(v, str) else list(v)


def row_fires(u, cid, r, i, row, c):
    """Does this row fire? c: the blow (att, tgt, skl, deg, kept, before, afterglow)."""
    f = row["faces"]
    lo, hi = f[r - 1] if isinstance(f[0], list) else f
    if not lo <= c["kept"] <= hi:
        return False
    deg, w = c["deg"], row["when"]
    if not (w == "any" or (w == "lands" and deg >= GRAZE) or (w == "hit" and deg >= HIT) or (w == "crit" and deg == CRIT)
            or (w == "graze" and deg == GRAZE) or (w == "miss" and deg == MISS) or (w == "kill" and c.get("kill"))):
        return False
    cond, att, tgt, skl = row.get("if", {}), c["att"], c["tgt"], c["skl"]
    if "skill" in cond and skl["name"] not in cond["skill"]:
        return False
    if "reach" in cond and {"melee": "blade"}.get(reach(att, skl), reach(att, skl)) != cond["reach"]:
        return False
    if "element" in cond and skl["element"] != cond["element"]:
        return False
    if "target" in cond and skl["target"] != cond["target"]:
        return False
    if "tgt_status" in cond and not set(_listed(cond["tgt_status"])) <= c["before"]:
        return False
    if "att_status" in cond and not set(_listed(cond["att_status"])) <= statuses(att):
        return False
    if cond.get("tgt_kind") == "undead" and not tgt.undead:
        return False
    if cond.get("tgt_marked") and att.slot not in tgt.marks:
        return False
    if "afterglow" in cond and bool(cond["afterglow"]) != bool(c.get("afterglow")):
        return False
    if cond.get("tgt_aims") == "back" and not aims_back(tgt):
        return False
    if cond.get("follow") and not c.get("follow"):
        return False
    if cond.get("tgt_quarry") and not (tgt.quarry > 0 and tgt.quarry_by == att.slot):
        return False
    if "once" in cond:
        mark = {"fight": 1, "round": _CLOCK[0], "turn": _CLOCK[1]}[cond["once"]]
        if u.painted.get((cid, i)) == mark:
            return False
        u.painted[(cid, i)] = mark
    return True


def aims_back(e):
    """(C5) Does this enemy's shown move, as the party sees it this round, aim at a back-rank member of the other side
    (a member not in_front: with no front standing nobody is behind) or take the back rank in its area? A creature
    that shows nothing, or will not act on it (it cowers; a hard Stagger), does not."""
    if e.hp <= 0 or not e.intents or e.cower > 0 or (e.stag and not D["STAGGER_SOFT"]):
        return False
    skl, tgt = e.intents[0]
    if skl["kind"] != "attack":
        return False
    if skl["target"] == "all":
        return any(not in_front(p) for p in areas(e, skl, e.opp)[0])
    return tgt is not None and tgt.hp > 0 and not in_front(tgt)


def most_hurt(team):
    live = [p for p in team if p.hp > 0]
    return min(live, key=lambda p: (p.hp / float(top(p)), p.slot)) if live else None


def lay(u, tgt, st, turns):
    """Status st on tgt, laid by u: a Burn burns as u's own does; a Stagger, as the model's, waits for a steady unit."""
    if st == "burn":
        tgt.burn_t, tgt.burn_d = max(tgt.burn_t, turns), max(tgt.burn_d, K["BURN_MULT"] * u.magic * u.out)
        tgt.burn_by = u.slot
    elif st == "chill":
        tgt.chill, tgt.chill_by = max(tgt.chill, turns), u.slot
    elif st == "buffet":
        tgt.buffet, tgt.buffet_by = max(tgt.buffet, turns), u.slot
    elif st == "stagger" and tgt.steady == 0:
        tgt.stag, tgt.stag_by = True, u.slot


def do_verbs(u, cid, r, row, c, verbs, log, res):
    """The row's verbs (those in verbs) on this blow's target. Returns the share more and whether a hit is a crit."""
    more, crit, tgt, skl = 0.0, False, c["tgt"], c["skl"]
    say = lambda what: log and log("    %s's %s: %s" % (u.name, cid, what))
    for d in row["do"]:
        v = d["verb"]
        if v not in verbs:
            continue
        x = d.get("x")
        x = x[r - 1] if isinstance(x, list) else x
        if v == "more":
            more = max(more, x)
        elif v == "crit":
            crit = True
        elif v == "status":
            who = d.get("who")
            hit = [tgt] if not who else [t for t in c["hit"]] if who == "all_hit" else [
                f for f in tgt.team if f.hp > 0 and f is not tgt and f.rank == tgt.rank][:1]
            for t in hit:
                if t.hp > 0:
                    lay(u, t, d["s"], d.get("turns", 1))
                    say("%s: %s" % (t.name, d["s"]))
        elif v == "tick" and tgt.hp > 0 and tgt.burn_t > 0:
            n = max(1, int(tgt.burn_d + 0.5))
            tgt.hp = max(0, tgt.hp - n)
            tgt.burn_t -= 1
            tgt.cower = 0
            if tgt.hp == 0:
                tgt.killer = u
            say("%s burns for %d now (%d left)" % (tgt.name, n, tgt.hp))
        elif v == "end":
            for st in _listed(d.get("s", STATUSES)):
                if st == "burn":
                    tgt.burn_t = 0
                elif st == "chill":
                    tgt.chill = 0
                elif st == "buffet":
                    tgt.buffet = 0
                elif st == "stagger":
                    tgt.stag = False
            say("%s: %s end" % (tgt.name, " and ".join(_listed(d.get("s", STATUSES)))))
        elif v == "goad":
            for t in (c["hit"] if d.get("who") == "all_hit" else [tgt]):
                if t.hp > 0 and t.side != u.side:
                    t.goad_by, t.goad_n = u, max(t.goad_n, d.get("turns", 1))
                    it = next((it for it in t.intents if it[0]["kind"] == "attack" and it[0]["target"] == "one"), None)
                    if it is not None:          # its shown attack turns to him, so the simulated player sees it
                        it[1] = u
                    say("%s is goaded" % t.name)
        elif v == "skip" and tgt.hp > 0:
            tgt.skip = max(tgt.skip, d.get("turns", 1))
            say("%s loses its next action" % tgt.name)
        elif v == "mend":
            p = most_hurt(u.team)
            if p is not None:
                mend(u, p, int(c["dmg"] * x + 0.5))
                say("%s mended (%d)" % (p.name, p.hp))
        elif v == "d4":
            p = most_hurt(u.team)
            if p is not None:
                p.d4_owed = True
                say("%s has a d4 on its next roll" % p.name)
        elif v == "mana":                   # of cost: what the move cost (C5: nothing, when Chain of Kills made it free)
            got = x * (u.max_mana if d.get("of") == "max" else c.get("paid", sparam(u, skl, "cost")))
            u.mana = min(u.max_mana, u.mana + got)
            say("%d mana back" % got)
        elif v == "afterglow" and not c.get("afterglow"):
            c["glows"].append((tgt, c["dmg"], c["deg"], c["kept"]))     # fired when the move is whole
        elif v == "spread":
            for st in _listed(d.get("s", [])):
                if st not in statuses(tgt):
                    continue
                pool = [f for f in cands(u, SK["Strike"], u.opp) if f.hp > 0 and f is not tgt and st not in statuses(f)]
                if not pool:
                    continue
                f = max(((attack_value(u, f, SK["Strike"]), f) for f in pool), key=lambda x: (x[0], -x[1].slot))[1]
                if st == "burn":
                    f.burn_t, f.burn_d, f.burn_by = max(f.burn_t, tgt.burn_t), max(f.burn_d, tgt.burn_d), tgt.burn_by
                elif st == "chill":
                    f.chill, f.chill_by = max(f.chill, tgt.chill), tgt.chill_by
                elif st == "buffet":
                    f.buffet, f.buffet_by = max(f.buffet, tgt.buffet), tgt.buffet_by
                elif st == "stagger" and f.steady == 0:
                    f.stag, f.stag_by = True, tgt.stag_by
                say("%s's %s passes to %s" % (tgt.name, st, f.name))
        elif v == "unmark":
            tgt.marks.discard(u.slot)
        elif v == "edge":                   # (C5) the holder's next shot keeps the higher of two: Kill Draw's own state
            if not u.killdraw:
                u.killdraw = True
                say("the next shot keeps the higher of two")
        elif v == "strike" and not c.get("free"):
            if u not in c["strikes"]:
                c["strikes"].append(u)
    res["st"]["paint"] = res["st"].get("paint", 0) + 1
    return more, crit


def paint(u, c, phase, log, res):
    """Reads u's own rows for one target of a blow. phase "pre": rows with more or crit fire (their other verbs wait
    for "post"); "post": every other row, and the waiting verbs; "kill": rows with when kill. One blow fires a row
    once a target. Returns (the largest share more, a crit)."""
    more, crit = 0.0, False
    fired = c.setdefault("fired", {})
    for cid, r, i, row in rows_for(u, c["skl"], "own"):
        verbs = {d["verb"] for d in row["do"]}
        key = (cid, i)
        if phase == "kill":
            if row["when"] == "kill" and key not in fired and row_fires(u, cid, r, i, row, c):
                fired[key] = True
                do_verbs(u, cid, r, row, c, VERBS, log, res)
            continue
        if row["when"] == "kill":
            continue
        if phase == "echo":                     # an Afterglow reads only the rows that ask for one
            if row.get("if", {}).get("afterglow") and key not in fired and row_fires(u, cid, r, i, row, c):
                fired[key] = True
                do_verbs(u, cid, r, row, c, VERBS, log, res)
            continue
        pre = bool(verbs & set(PRE))
        if phase == "pre" and pre and key not in fired and row_fires(u, cid, r, i, row, c):
            fired[key] = True
            m, k = do_verbs(u, cid, r, row, c, PRE, log, res)
            more, crit = max(more, m), crit or k
        elif phase == "post":
            if pre and fired.get(key):
                do_verbs(u, cid, r, row, c, [v for v in VERBS if v not in PRE], log, res)
            elif not pre and key not in fired and row_fires(u, cid, r, i, row, c):
                fired[key] = True
                do_verbs(u, cid, r, row, c, VERBS, log, res)
    return more, crit


def foe_paint(att, out, steps, log, res):
    """An enemy's own roll: every living party member's foe_any rows, in seat order, on the kept die. A row with a
    "when" other than any is read against each target's degree ("at self": the target is the holder). Returns "lose"
    (it loses this action), a unit (Watchman: the attack turns on him) or None. A mark is laid on the way."""
    kept = out[0][6]
    for p in att.opp:
        if p.hp <= 0 or not p.cards:
            continue
        for cid, r, i, row in rows_for(p, None, "foe_any"):
            hits = [o for o in out if row["when"] == "any" or (
                row["when"] == "hit" and o[1] >= HIT) or (row["when"] == "lands" and o[1] >= GRAZE) or (
                row["when"] == "crit" and o[1] == CRIT) or (row["when"] == "miss" and o[1] == MISS)]
            if row.get("if", {}).get("at") == "self":
                hits = [o for o in hits if o[0] is p]
            if not hits or not _foe_row(p, cid, r, i, row, dict(att=att, kept=kept, covered=p in steps)):
                continue
            verbs = [d["verb"] for d in row["do"]]
            res["st"]["paint"] = res["st"].get("paint", 0) + 1
            if "mark" in verbs:
                att.marks.add(p.slot)
                log and log("    %s's %s: %s is marked" % (p.name, cid, att.name))
            if "lose_action" in verbs:
                log and log("    %s's %s: %s loses its action" % (p.name, cid, att.name))
                return "lose"
            if "turn_on_holder" in verbs and len(out) == 1 and out[0][0] is not p:
                log and log("    %s's %s: %s's attack turns on %s" % (p.name, cid, att.name, p.name))
                return p
    return None


def _foe_row(p, cid, r, i, row, c):
    """A foe_any row reads the roller's kept die, its own statuses, and whether the holder's Step In covers it."""
    f = row["faces"]
    lo, hi = f[r - 1] if isinstance(f[0], list) else f
    if not lo <= c["kept"] <= hi:
        return False
    cond = row.get("if", {})
    if "att_status" in cond and not set(_listed(cond["att_status"])) <= statuses(c["att"]):
        return False
    if cond.get("covered") and not c["covered"]:
        return False
    if "once" in cond:
        mark = {"fight": 1, "round": _CLOCK[0], "turn": _CLOCK[1]}[cond["once"]]
        if p.painted.get((cid, i)) == mark:
            return False
        p.painted[(cid, i)] = mark
    return True


def tricks(u):
    """Gives an enemy its creature's trick, from the stage they arrive at."""
    on = bool(D["TRICKS"]) and u.stage >= D["TRICKS_FROM"]
    n, tr = u.name, u.t.get("trick")
    u.wild = on and bool(D["WILD"]) and (tr == "wild" or (n == "Trork Chieftain" and D["CHIEF_WILD"] == 1))
    u.pack = on and bool(D["PACK"]) and tr == "pack"
    u.pounces = on and D["POUNCE"] > 0 and any(c == "pounce" for _, _, c in AI.get(n, ()))
    u.stands = on and D["STAND"] > 0 and tr == "stands"
    u.brittle = on and D["BLUNT"] != 1.0 and tr == "brittle"
    u.numbs = on and bool(D["NUMB"]) and tr == "numbs"
    u.aura = on and D["AURA"] == 1 and n == "Trork Doctor Witch" and u.stage >= D["AURA_FROM"]   # 2: a told Chant
    if D["FOES"]:
        F.give(u)
    return u


def d20(rng):
    return 1 + int(rng.unit() * 20)


def d4(rng):
    return 1 + int(rng.unit() * 4)


# ---- ranks

def rank_of(u):
    """The rank u stands in now: the one it was moved into (GROWTH), else its own."""
    return u.at or u.rank


def front(team):
    """The units melee can reach: the living front rank, or everyone left once it is empty."""
    f = [u for u in team if u.hp > 0 and (u.at or u.rank) == "front"]
    return f or [u for u in team if u.hp > 0 and u.at not in ("away", "under")] or [u for u in team if u.hp > 0]


def back(team):
    """The living back rank, while a front stands before it."""
    if not any(u.hp > 0 and (u.at or u.rank) == "front" for u in team):
        return []
    return [u for u in team if u.hp > 0 and (u.at or u.rank) == "back"]


def in_front(u):
    return (u.at or u.rank) == "front" or not any(x.hp > 0 and (x.at or x.rank) == "front" for x in u.team)


def reach(u, skl):
    if skl["omen"]:                     # an Omen is a spell: read against Ward, it never misses outright
        return "spell"
    if skl["stat"] == "magic" or (skl["name"] == "Strike" and bolt(u)):
        return "spell"
    if skl["name"] == "Strike" and u.hero and STRIKE_REACH.get(u.name):     # a class whose Strike is a shot
        return STRIKE_REACH[u.name]
    return "arrow" if skl["reach"] == "arrow" else "thrown" if skl["reach"] == "thrown" else "melee"


def bolt(u):
    """Is u's Strike a spell (against Ward, a bolt, at STRIKE_MAGIC of its Magic)? The Mage's rule: when that share
    of its Magic passes its Power; (S3, SKALD_SPELL) the Skald's always."""
    return K["STRIKE_MAGIC"] * u.magic > u.power or (bool(D["SKALD_SPELL"]) and sings(u))


def behind(t):
    """A line's second target: the first living enemy of the back rank behind a front-rank target (none behind a back)."""
    if (t.at or t.rank) != "front" or (D["THINGS"] and T.fog(t)):
        return []
    return [f for f in t.team if f.hp > 0 and (f.at or f.rank) == "back"][:1]


def steady_pays(u, s, t):
    """The simulated player's Steady: only on a shot whose roll it makes the higher of two (not already so by Kill
    Draw, or cancelled), and only on a shot she pays for, her Signature, or one at a mini-boss or a boss."""
    if not (s["kind"] == "attack" and reach(u, s) == "arrow" and (sparam(u, s, "cost") > 0 or s is u.sig or t.big)):
        return False
    before = rolled(u, t, s)[3]
    u.steadied = True
    after = rolled(u, t, s)[3]
    u.steadied = False
    return after > before


def shoots(u):
    """Is u a hero whose shots ignore COVER and carry Kill Draw (the Ranger)?"""
    return u.hero and u.name == "Ranger"


def sings(u):
    """Is u a hero whose Verses its reaction, Refrain, spends (the Skald)?"""
    return getattr(u, "hero", False) and u.name == "Skald"


def tempo_frees(u, s):
    """(Skald) Does a Tempo on u make this skill free: one that costs something, and no more than TEMPO_MAX of the
    Skald's numbers (D's: the ally holds the Tempo, not her)."""
    c = sparam(u, s, "cost")
    return bool(u.tempo) and 0 < c <= D["TEMPO_MAX"]


def cost_of(u, s):
    """What a move costs u: its cost, or nothing for a shot that will spend a Kill Draw's waiting die while u holds
    Chain of Kills (KILL_FREE; C5). A die a card's edge set (Second Shaft) does not make it free."""
    c = sparam(u, s, "cost")
    if D["GROWTH"] and u.hero and u.grown is not None:
        c = G.move_cost(u, s, c)
    if c and u.tempo and tempo_frees(u, s):     # (S1) a Tempo on it: free wherever a cost is read
        return 0
    if c and u.killdraw and u.killfree and param(u, "KILL_FREE") and shoots(u) and s["kind"] == "attack" and (
            reach(u, s) == "arrow"):
        return 0
    return c


def cands(u, skl, team):
    """Whom a move on one target may reach. A Pounce is a blow that lands in the back rank while there is one."""
    foggy = bool(D["THINGS"]) and T.fog(u)      # (THINGS) nobody reaches a back rank through it
    if skl["leap"] and not foggy:
        return back(team) or front(team)
    melee = reach(u, skl) == "melee"
    pool = front(team) if melee or foggy else [x for x in team if x.hp > 0]
    return F.reached(u, skl, pool, melee) if D["FOES"] else pool


def mates(u):
    """Does another living unit of its side share its rank? (When no front stands, everyone left is the front.)"""
    others = [x for x in u.team if x.hp > 0 and x is not u]
    if (u.at or u.rank) == "back" and not any((x.at or x.rank) == "front" for x in others):
        return bool(others)
    return any((x.at or x.rank) == (u.at or u.rank) for x in others)


def chanted(u):
    """Does a witch of its side, another unit than itself, chant for it?"""
    return any((x.aura or x.chant_left > 0) and x.hp > 0 and x is not u for x in u.team)


def live_intents(e):
    """e's shown moves the simulated player reads: a broken Omen (B1) is no longer a threat."""
    if D["GROWTH"]:
        return G.will(e)
    if not e.omen_state:
        return e.intents
    return [it for it in e.intents if not e.omen_state.get(id(it), {}).get("broken")]


def omen_on():
    return bool(D["OMEN"] or D["BLOAT"] or D["EARTHSPLIT"] or D["FOES"])


def omen_of(e):
    """The first of e's shown moves that is an Omen still winding (its intent and its state), or None."""
    for it in e.intents:
        st = e.omen_state.get(id(it))
        if st is not None and not st["broken"]:
            return it, st
    return None


def omen_state_of(e, it):
    """An Omen's state as e shows it (for the checks), or None."""
    return e.omen_state.get(id(it))


def bloodrage(u):
    """CHIEF_WILD=2: the Trork Chieftain swings wild only under his enrage share of health."""
    return (D["CHIEF_WILD"] == 2 and u.side == 1 and u.name == "Trork Chieftain" and bool(D["TRICKS"])
            and u.stage >= D["TRICKS_FROM"] and u.enrage > 0 and u.hp <= u.enrage * u.max_hp
            and not (D["FOES"] and u.trk == "kneel" and u.tk.n == 1))      # (FOES) not while he kneels


def areas(u, skl, team):
    """The sets of targets a move on several may cover: one set, or two to choose from (a rank of one's choice)."""
    return F.covered(u, skl, _areas(u, skl, team), reach(u, skl) == "melee") if D["FOES"] else _areas(u, skl, team)


def _areas(u, skl, team):
    a = skl["area"] or "all"
    if a == "all" and reach(u, skl) == "melee":
        a = "front"
    if D["THINGS"] and T.fog(u):        # (THINGS) a move on the back rank finds nobody, one on more the front alone
        return [[] if a == "back" and back(team) else front(team)]
    if a == "front":
        return [front(team)]
    if a == "back":
        return [back(team) or front(team)]
    if a == "rank":
        return [r for r in (front(team), back(team)) if r]
    return [[x for x in team if x.hp > 0]]


# ---- the die

def crit_from(att, tgt=None, skl=None):
    """The lowest face of att's die that is a crit when it hits: 20, unless Angel's ladder is on. skl: the move, for what
    growth gives one move alone."""
    if att.side == 1:
        return int(D["CRIT_FROM_FOE"])
    frm = int(D["CRIT_FROM"])
    if D["LUCK_PER_FACE"] > 0:
        frm = min(frm, 20 - min(int(D["CRIT_FACES"]), int(att.a["luck"] // D["LUCK_PER_FACE"])))
    cf = ustat(att, "crit_face", 0)        # a card's faces lower, never below 17
    if cf:
        frm = max(17, frm + int(cf))
    if tgt is not None and tgt.quarry > 0 and not D["GROWTH"]:  # a Ranger's quarry: the party's crit QUARRY_FACES lower, never below 16
        frm = max(16, frm - int(D["QUARRY_FACES"]))
    if tgt is not None and tgt.dazzle > 0:  # a dazzled target (E4): a face lower, never below 16
        frm = max(16, frm - int(D["DAZZLE_FACE"]))
    if D["GROWTH"]:
        frm = max(2, frm - G.faces(att, tgt, skl))
    return frm


def degree(kept, face, need, spell, frm=20):
    """kept: the die as it lies. face: the die with its small dice. need: the number to meet, less the bonus.
    frm: the lowest die that is a crit when it hits."""
    if kept == 20:
        return CRIT
    if kept == 1 and not spell:
        return MISS
    if face >= need:
        return CRIT if kept >= frm else HIT
    return GRAZE if spell or need - face <= D["GRAZE"] else MISS


def crit_mult(att, kept):
    """What a crit of att's does to the damage: a natural 20 may do more than a crit on a lower face."""
    return att.critpow * (D["CRIT_TOP"] if kept == 20 else 1.0)


def crit_mean(att, c):
    """What att's crits do on average, for the odds c: the simulated player's sums."""
    if D["CRIT_TOP"] == 1.0 or c[0] <= 0:
        return att.critpow
    return att.critpow * ((c[0] - c[7]) + c[7] * D["CRIT_TOP"]) / c[0]


def steps_in(att, tgt):
    """Whose Step In stands by this target (None: nobody's): the round's first attack on an ally in a Tank's rank.
    Each party member with the reaction has its own, once a round; the first in seat order that can, stands by."""
    if att.side != 1:
        return None
    for s in tgt.steppers:
        if ((s is not tgt or (D["GROWTH"] and G.own(s, "STEP_SELF"))) and s.at != "away" and (s.steps_round < ustat(s, "step_count", 1) or (
                D["RANKS"] and s.style == "warden" and s.srank >= 3 and not s.stepped2))
                and s.hp > 0 and (param(s, "STEP_IN") == 2 or s.style == "warden" or in_front(s) == in_front(tgt))):
            return s
    return None


_SMALL = {(0, False): 0, (1, False): 1, (0, True): -1, (1, True): 2, (2, False): 3, (2, True): 4}


def rolled(att, tgt, skl, guard=None):
    """How att's move is rolled against tgt: is it a spell; the face it needs; the face its rider needs (None: it
    has none, or it is a spell); the dice (+1 the higher of two, -1 the lower, 0 one: every reason for the higher
    and every reason for the lower is counted, and one of each cancels); the small dice (0 none, 1 a d4 on, -1 a
    d4 off, 2 one of each, 3 two on, 4 two on and one off); and what a Stagger takes off the roll."""
    r = reach(att, skl)
    spell = r == "spell"
    number = tgt.wardn if spell else tgt.armour
    if r == "arrow" and (tgt.at or tgt.rank) == "back" and any(x.hp > 0 and (x.at or x.rank) == "front" for x in tgt.team) and not shoots(att):
        number += D["COVER"]
    if not spell and tgt.side == 0 and guarded_by_crusader(tgt):
        number += crusade_cover(tgt)
    if not spell and tgt.style == "juggernaut" and tgt.jugh:
        number += int(param(tgt, "JUG_ARMOUR")) * tgt.jugh
    step = steps_in(att, tgt) if D["RANKS"] and not spell else None
    if step is not None and step.style == "warden" and step.srank >= 2:
        number += 1
    mode = off = 0
    if tgt.guard if guard is None else guard:
        mode -= 1
    if r not in ("melee", "thrown") and in_front(att) and not skl["omen"]:     # (B3) an Omen is no shot from the front rank
        mode -= 1
    if att.stag and D["STAGGER_SOFT"]:
        mode -= 1
        off = int(D["STAGGER_OFF"])
    if att.wild or bloodrage(att):
        mode += 1
    if tgt.wild or bloodrage(tgt):
        mode += 1
    if att.pack and mates(att):
        mode += 1
    if shoots(att) and r == "arrow" and (att.killdraw or att.steadied):     # Kill Draw or Steady: the higher of two
        mode += 1
    if att.anthem:                      # (Skald) her Anthem: this unit's next roll keeps the higher of two
        mode += 1
    if steps_in(att, tgt) is not None:
        mode -= 1
    if att.style == "berserker":
        mode += 1
    if tgt.style == "berserker" and (param(tgt, "BERSERK_BOTH") >= 1 or (
            param(tgt, "BERSERK_BOTH") > 0 and tgt.hp < param(tgt, "BERSERK_AT") * tgt.max_hp)):
        mode += 1
    if att.style == "dawn" and att.dawn and (skl["name"] == "Smite" or (
            D["RANKS"] and att.srank >= 3 and skl["name"] == "Strike")):
        mode += 1
    ice = att.chill > 0 and att.side == 1 and icy(att)      # the Ice Mage's Chill: the lower die, not a d4 off
    if ice:
        mode -= 1
    if D["GROWTH"]:
        number, mode = G.terms(att, tgt, skl, r, number, mode)
    if D["FOES"]:
        mode = F.terms(att, tgt, skl, r, mode)
    small = _SMALL[((tgt.buffet > 0) + (att.side == 1 and chanted(att)), att.chill > 0 and not ice)]
    if D["GROWTH"]:
        small += 100 * G.standing_die(att)
    rider = skl["kw"] or (att.numbs and skl["name"] == "Rend")
    rneed = None if (spell and not skl["omen"]) or not rider else tgt.wardn + int(D["RIDER"]) - D["BONUS"] + sparam(att, skl, "rider_off")
    return spell, number - D["BONUS"], rneed, max(-1, min(1, mode)), small, off


_CH = {}
_R4 = (1, 2, 3, 4)
_D4 = {0: (0,), 1: _R4, -1: (-1, -2, -3, -4), 2: tuple(a - b for a in _R4 for b in _R4),
       3: tuple(a + b for a in _R4 for b in _R4), 4: tuple(a + b - c for a in _R4 for b in _R4 for c in _R4)}


def chances(need, rneed, mode, small, spell, frm=20):
    """The odds of one roll, counted face by face: a crit, a hit, a graze, a miss, that a blade's rider lands, a
    hit and a graze whose die as it lies shows STAND or more (what puts a Zombie down for good), and a natural 20.
    frm: the lowest die that is a crit when it hits."""
    key = (need, rneed, mode, small, spell, frm)
    if key not in _CH:
        faces = range(1, 21)
        kept = list(faces) if mode == 0 else [max(a, b) if mode > 0 else min(a, b) for a in faces for b in faces]
        n = [0, 0, 0, 0]
        rider = high_hit = high_graze = top = 0
        for k in kept:
            for s in _D4[small]:
                deg = degree(k, k + s, need, spell, frm)
                n[deg] += 1
                top += k == 20
                if deg >= HIT and rneed is not None and (deg == CRIT or k + s >= rneed):
                    rider += 1
                if k >= D["STAND"]:
                    high_hit += deg == HIT
                    high_graze += deg == GRAZE
        tot = float(len(kept) * len(_D4[small]))
        _CH[key] = (n[CRIT] / tot, n[HIT] / tot, n[GRAZE] / tot, n[MISS] / tot, rider / tot, high_hit / tot, high_graze / tot,
                    top / tot)
    return _CH[key]


def again_chances(need, rneed, mode, small, spell, frm=20, upto=GRAZE):
    """(S3) The odds of one roll that a Verse answers (REFRAIN=2): as chances(), but a roll that misses or grazes is
    rolled again, one more d20, and the better of the die as it lies and the new one stands, the small dice as drawn.
    The same eight odds, counted face by face. (S4) upto: the worst reading answered, GRAZE (a miss or a graze) or MISS
    (a miss alone: a Verse held while her pool is not full, REFRAIN_GRAZE 1, or any Verse with 0)."""
    key = ("again", need, rneed, mode, small, spell, frm, upto)
    if key not in _CH:
        faces = range(1, 21)
        kept = list(faces) if mode == 0 else [max(a, b) if mode > 0 else min(a, b) for a in faces for b in faces]
        n = [0, 0, 0, 0]
        rider = high_hit = high_graze = top = 0
        for k0 in kept:
            for s in _D4[small]:
                failed = degree(k0, k0 + s, need, spell, frm) <= upto
                for nd in faces:
                    k = max(k0, nd) if failed else k0
                    deg = degree(k, k + s, need, spell, frm)
                    n[deg] += 1
                    top += k == 20
                    if deg >= HIT and rneed is not None and (deg == CRIT or k + s >= rneed):
                        rider += 1
                    if k >= D["STAND"]:
                        high_hit += deg == HIT
                        high_graze += deg == GRAZE
        tot = float(len(kept) * len(_D4[small]) * 20)
        _CH[key] = (n[CRIT] / tot, n[HIT] / tot, n[GRAZE] / tot, n[MISS] / tot, rider / tot, high_hit / tot, high_graze / tot,
                    top / tot)
    return _CH[key]


def odds_again(att, tgt, skl, upto=GRAZE):
    """(S3) The odds of att's move on tgt with a Verse answering it if it fails (again_chances); (S4) upto MISS: if it
    misses."""
    spell, need, rneed, mode, small, off = rolled(att, tgt, skl)
    return spell, again_chances(need + off, None if rneed is None else rneed + off, mode, small, spell, crit_from(att, tgt),
                                upto)


def hit_in(att, tgt, skl, lo, hi):
    """(C5) The chance that att's move on tgt is a hit or a crit whose die, as it lies, shows lo to hi: a paint row's
    faces and its "when hit", for the simulated player."""
    spell, need, rneed, mode, small, off = rolled(att, tgt, skl)
    key = ("in", need + off, mode, small, spell, crit_from(att, tgt), lo, hi)
    if key not in _CH:
        faces = range(1, 21)
        kept = list(faces) if mode == 0 else [max(a, b) if mode > 0 else min(a, b) for a in faces for b in faces]
        n = sum(1 for k in kept for x in _D4[small] if lo <= k <= hi and degree(k, k + x, need + off, spell,
                                                                                    crit_from(att, tgt)) >= HIT)
        _CH[key] = n / float(len(kept) * len(_D4[small]))
    return _CH[key]


def odds(att, tgt, skl, guard=None):
    """Is att's move on tgt a spell, and the odds of its roll (a Stagger's 5 off is 5 more to meet)."""
    if D["FOES"]:
        spell, c = _odds(att, tgt, skl, guard)
        return spell, F.odds(att, tgt, skl, c)
    return _odds(att, tgt, skl, guard)


def _odds(att, tgt, skl, guard):
    spell, need, rneed, mode, small, off = rolled(att, tgt, skl, guard)
    odd = G.odd(att, tgt, skl) if D["GROWTH"] else None     # (GROWTH) a die read another way: counted by growth's reading
    if odd is not None:
        return spell, G.chances(att, tgt, skl, need + off, None if rneed is None else rneed + off, mode, small, spell,
                                crit_from(att, tgt, skl), odd)
    return spell, chances(need + off, None if rneed is None else rneed + off, mode, small, spell, crit_from(att, tgt, skl))


def damage(att, tgt, skl):
    """What a full hit does: Power or Magic times the move. Nothing is taken off for Armour or Ward."""
    stat = att.magic if skl["stat"] == "magic" else att.power
    if skl["name"] == "Strike" and bolt(att):
        stat = K["STRIKE_MAGIC"] * att.magic
    b, mul = sparts(att, skl, "mult")      # the skill's mult as att uses it: its base, then its "mul" modifiers
    raw = stat * b
    if mul != 1.0:
        raw *= mul
    taken = ustat(tgt, "taken", 0.0)         # a share less damage taken
    if taken:
        raw *= 1.0 - taken
    if att.rally > 0:
        raw *= K["RALLY"]
    if skl["payoff"] and tgt.has(skl["payoff"]):
        raw *= K["PAYOFF"]
    raw *= att.out * tgt.inn
    if tgt.cover_t > 0:
        raw *= 1.0 - tgt.cover
    if tgt.guard:
        raw *= D["GUARD_CUT"]
    if tgt.brittle and skl["blunt"]:
        raw *= D["BLUNT"]
    if att.style == "berserker" and att.hp < param(att, "BERSERK_AT") * att.max_hp:
        raw *= param(att, "BERSERK") + (0.10 * (att.srank - 1) if D["RANKS"] else 0.0)
    if att.style == "juggernaut" and att.jugd:
        raw *= 1.0 + param(att, "JUG_DMG") * att.jugd
    if D["GROWTH"] and att.side == 0:
        raw *= G.swelled(att, tgt, skl)
    if D["FOES"]:
        raw *= F.factor(att, tgt)
    if att.topcut is not None:                  # a toppled big enemy's next move (E3)
        raw *= att.topcut
    if D["CARDS"] and tgt.side == 0:            # (C3) Anchor: a guarding holder's weakest neighbour takes less
        for h in tgt.team:
            if h.guard and h.hp > 0 and param(h, "ANCHOR") and beside(h) is tgt:
                raw *= 1.0 - param(h, "ANCHOR")
    if D["ELEMENTS"] and tgt.resist and elem(att, skl) in tgt.resist:      # a resisted element (E2)
        raw *= D["RESIST_DMG"]
    if D["ELEMENTS"] and tgt.weak and elem(att, skl) in tgt.weak:          # a weakness (the second draft)
        raw *= D["WEAK_DMG"]
    return raw


def sidesteps(tgt, dmg):
    """Does a hero sidestep a blow of this damage? One that would take SIDE_AT of its health or more, past any
    shield, while it has a sidestep left."""
    return tgt.sides > 0 and dmg - tgt.shield >= D["SIDE_AT"] * tgt.max_hp


def guard_steps(tgt, dmg, guard=None):
    """GUARD_SIDE: a guarding party member's first blow that would take SIDE_AT of its health grazes, at no cost."""
    return (bool(D["GUARD_SIDE"]) and tgt.side == 0 and (tgt.guard if guard is None else guard) and not tgt.guard_sided
            and dmg - tgt.shield >= D["SIDE_AT"] * tgt.max_hp)


def expect(att, tgt, skl, guard=None):
    spell, c = odds(att, tgt, skl, guard)
    cut = D["GUARD_CUT"] if guard and not tgt.guard else 1.0
    if skl["omen"] and D["OMEN_GUARD"] and tgt.side == 0 and (guard or tgt.guard):    # (B4) it only grazes a Guard
        return damage(att, tgt, skl) * cut * D["GRAZE_DMG"] * (c[0] + c[1] + c[2])
    crit = crit_mean(att, c)
    gs = bool(D["GUARD_SIDE"]) and tgt.side == 0 and bool(guard or tgt.guard) and not tgt.guard_sided
    if tgt.sides <= 0 and not gs:
        return damage(att, tgt, skl) * cut * (c[0] * crit + c[1] + c[2] * D["GRAZE_DMG"])
    full, g = damage(att, tgt, skl) * cut, D["GRAZE_DMG"]       # a blow big enough is sidestepped: it grazes
    return full * (c[0] * (g if steps_out(tgt, full * crit, gs) else crit)
                   + c[1] * (g if steps_out(tgt, full, gs) else 1.0) + c[2] * g)


def steps_out(tgt, dmg, gs):
    return (gs or tgt.sides > 0) and dmg - tgt.shield >= D["SIDE_AT"] * tgt.max_hp


def stays_down(tgt, skl, deg, kept):
    """A Zombie brought to 0 stands at 1, unless the blow was fire, light, a crit, or its die showed STAND or more."""
    return (not tgt.stands or deg == CRIT or kept >= D["STAND"] or skl["element"] in ("fire", "light")
            or tgt.dazzle > 0)


def elem(u, skl):
    """The element of u's move: the skill's own; with ELEMENTS the Healer's Strike is light (E4). (GROWTH) A shield may
    give its bearer's blows one."""
    if D["GROWTH"] and u is not None and u.aegis is not None and G.aegis(u, "brand"):
        return u.aegis["brand"]
    if D["ELEMENTS"] and skl["name"] == "Strike" and u is not None and u.hero and u.name == "Healer":
        return "light"
    return skl["element"]


# Reactions (E3), in the order they are tried: (name, primer, element). A hit or a crit (never a graze) by a party
# seat other than the one that laid the primer; one a blow a target; no die drawn.
REACTIONS = (("Icebreak", "chill", "earth"), ("Sunburst", "burn", "light"), ("Topple", "stagger", "storm"),
             ("Wildfire", "burn", "storm"))
_PRIMED = {"chill": lambda u: u.chill > 0, "burn": lambda u: u.burn_t > 0, "stagger": lambda u: u.stag}
_BY = {"chill": "chill_by", "burn": "burn_by", "stagger": "stag_by"}


def reaction(att, tgt, skl, kept=None):
    """The reaction att's move makes on tgt (REACT), or None. kept: the die as it lies (Topple needs it to meet the
    target's Ward, as a rider does); None: the simulated player's question, the die not yet known."""
    if not D["REACT"] or att.side != 0 or tgt.side != 1:
        return None
    if skl["name"] == "Strike" and not D["REACT_STRIKE"] and not (D["GROWTH"] and G.strike_reacts(att)):      # a plain Strike reacts with nothing
        return None
    e = elem(att, skl)
    for name, primer, need in REACTIONS:
        by = getattr(tgt, _BY[primer])
        if (e != need and not (D["GROWTH"] and G.answers(att, e, name))) or not _PRIMED[primer](tgt) or by is None or by == att.slot:
            continue
        if name == "Topple" and kept is not None and kept < tgt.wardn + int(D["RIDER"]) - D["BONUS"]:
            continue
        if name == "Topple" and D["GROWTH"] and "toppled" in tgt.worn:      # its Stagger was kept: once until it has acted
            continue
        return name
    return None


def seat_name(team, seat):
    return next((p.name for p in team if p.slot == seat), "seat %s" % seat)


def weak_to(att, tgt, skl):
    """With ELEMENTS: 1 the target is weak to this move's element, -1 it resists it, 0 neither."""
    if not D["ELEMENTS"] or tgt is None:
        return 0
    e = elem(att, skl)
    return 0 if e is None else 1 if e in tgt.weak else -1 if e in tgt.resist else 0


def kw_lands(skl, spell, deg, face, rneed, att=None, tgt=None):
    """Does the move's keyword land with this roll? A sure one (Lava Wave's Burn) lands with any blow that lands."""
    w = weak_to(att, tgt, skl)
    if w < 0 and D["RESIST_RIDER"]:     # a resisted element: in the first draft its rider never lands
        return False
    if w > 0 or sparam(att, skl, "chance") >= 1.0:  # a weakness: its rider lands for sure, as a sure one does
        return deg > MISS
    if deg < HIT and not (deg == GRAZE and sparam(att, skl, "graze_kw")):
        return False
    return (spell and not skl["omen"]) or deg == CRIT or face >= rneed


def deal(tgt, dmg, att=None):
    soak = min(tgt.shield, dmg)
    tgt.shield -= soak
    was = tgt.hp
    tgt.hp = max(0, tgt.hp - int(dmg - soak + 0.5))
    tgt.lowest = min(tgt.lowest, tgt.hp / float(tgt.max_hp))
    tgt.unhurt = False
    if tgt.hp < was:
        tgt.cower = 0               # a creature that cowers is freed when it is hurt
    if was > 0 and tgt.hp == 0:
        tgt.killer = att


def outcome(att, targets, skl, dice, chill, bless, buffs, terms=None, again=0, shares=None):
    """What a roll as it lies does to each target: (target, degree, damage, face, the face its rider needs, is it a
    spell, the die kept, the face needed, does it kill). again: (S3) a Refrain's second die; each target reads the
    better of the die that stands for it and this one (0: none). shares: (GROWTH) each body's share of the blow, by id."""
    out = []
    sides = G.other_way(att, targets, skl, dice, chill, bless, buffs, terms) if D["GROWTH"] and skl.get("other_side") else None
    for n, (tgt, b4) in enumerate(zip(targets, buffs)):
        # terms: each target's reading as the roll was made (rolled()), so that a second reading of the same roll (a
        # flip, Second Sight, Thread Turner) keeps a cover already spent and draws nothing again; None: read them now
        spell, need, rneed, mode, small, off = terms[n] if terms is not None else rolled(att, tgt, skl)
        kept = dice[0] if mode == 0 or len(dice) < 2 else max(dice) if mode > 0 else min(dice)
        if n and skl["rest_best_side"]:         # (C3) Whirling Edge: the better side of the die after the first
            kept = max(kept, 21 - kept)
        if again:                               # (S3) Refrain's second die: the better of the two stands
            kept = max(kept, again)
        if sides is not None:                   # (GROWTH) one rank reads the die, the other its other side
            kept = sides[n]
        face = kept - chill + bless + b4 - off
        deg = degree(kept, face, need, spell, crit_from(att, tgt, skl))
        times = None
        if D["GROWTH"]:                         # faces that are shut, gold or blank; halves; counts
            deg, times = G.reading(att, tgt, skl, kept, deg)
        if D["FOES"]:                           # on his knees every hit is a crit; mist, and a hide that knows the blow, take a graze
            deg = F.reading(att, tgt, skl, deg)
        dmg = damage(att, tgt, skl) * (crit_mult(att, kept) if deg == CRIT else 1.0 if deg == HIT else D["GRAZE_DMG"] if deg == GRAZE else 0.0)
        if times is not None:                   # a count: so many times the blow, whatever the reading
            dmg = damage(att, tgt, skl) * times
        if shares is not None:
            dmg *= shares.get(id(tgt), 1.0)
        dmg = max(1, int(dmg + 0.5)) if deg > MISS else 0
        out.append((tgt, deg, dmg, face, rneed, spell, kept, need, dmg >= tgt.hp + tgt.shield and stays_down(tgt, skl, deg, kept)))
    return out


def called(skl):
    """What the log calls a move: its form, or what the Strike is struck with, or its own name."""
    return skl.get("form") or skl.get("weapon") or skl["name"]


def worth(out):
    """What the simulated player sees in a roll: the damage that counts, and a kill above all."""
    return sum(min(o[2], o[0].hp + o[0].shield) + (1000.0 if o[8] else 0.0) for o in out)


def spent(att, res):
    """A Stagger is used up by the roll it weakened; the unit is steady for a while after."""
    if att.stag and D["STAGGER_SOFT"]:
        att.stag, att.steady = False, K["STEADY_TURNS"]
        res["lost"][att.side] += 1


def short_by(o):
    """How far a reading lies short of its number (0: it met it), as it lies after any flip and the small dice. A
    natural 1 that is no spell is a miss whatever the total: no Verse lifts it."""
    tgt, deg, dmg, face, rneed, spell, kept, need, kill = o
    if deg >= HIT or (kept == 1 and not spell):
        return 0
    return need - face


def refrain(att, group, skl, out, rng, log, res):
    """(S1) The Skald's reaction, Refrain: when a party member's attack roll lies 1 to 4 short of a target's number,
    the first living Skald in seat order with a Verse spends one: a d4 is drawn (after the roll's Buffet d4s and any
    flip) and added to that roll for every target it lies 1 to 4 short of. A total that meets the number is a hit,
    never a crit; a spell's keyword lands with the hit, a blade's or an arrow's rider still reads the die alone (the face
    as it was). Returns (the readings, the d4 or 0)."""
    if not any(1 <= short_by(o) <= 4 for o in out):
        return out, 0
    sk = next((p for p in att.team if sings(p) and p.hp > 0 and p.verses > 0), None)
    if sk is None:
        return out, 0
    sk.verses -= 1
    v = d4(rng)
    res["st"]["verse"] = res["st"].get("verse", 0) + 1
    new, made = [], 0
    for o in out:
        tgt, deg, dmg, face, rneed, spell, kept, need, kill = o
        if 1 <= short_by(o) <= 4 and face + v >= need:
            dmg = max(1, int(damage(att, tgt, skl) + 0.5))
            o = (tgt, HIT, dmg, face, rneed, spell, kept, need, dmg >= tgt.hp + tgt.shield and stays_down(tgt, skl, HIT, kept))
            made += 1
        new.append(o)
    if made:
        res["st"]["verse_hit"] = res["st"].get("verse_hit", 0) + 1
    log and log("    %s's Refrain: a d4 of %d, %s (%d Verse%s left)" % (sk.name, v, "a hit" if made else "still short",
                                                                         sk.verses, "" if sk.verses == 1 else "s"))
    return new, v


def answers_graze(sk):
    """(S4) Does the Skald sk's Refrain answer a roll that only grazes? REFRAIN_GRAZE 2: always (S3); 1: while her pool is
    full (a Verse her next hit would otherwise waste); 0: never."""
    g = D["REFRAIN_GRAZE"]
    return g >= 2 or (g == 1 and sk.verses >= param(sk, "VERSE_MAX"))


def refrain_again(att, group, skl, dice, chill, bless, buffs, terms, out, rng, log, res):
    """(S3, REFRAIN=2) The Skald's reaction, Refrain: when a party member's attack roll misses or grazes a target (as
    it lies after any flip and its small dice; a roll read by several targets fires if any reading fails), the first
    living Skald in seat order with a Verse spends one: one more d20 is drawn (after the roll's Buffet d4s; once a
    roll) and each target reads the better of the die that stands for it and the new one. The small dice stay as drawn
    and the roll is read once more, so a crit, a rider and every row read the die that stands. Returns (the readings,
    the new die or 0).
    (S4) REFRAIN_GRAZE says which failures she answers: 1, a roll that misses any target, and a roll that only grazes
    while that Skald's pool is full; 2, any miss or graze (S3); 0, a miss alone."""
    if not any(o[1] < HIT for o in out):
        return out, 0
    sk = next((p for p in att.team if sings(p) and p.hp > 0 and p.verses > 0), None)
    if sk is None:
        return out, 0
    if not any(o[1] == MISS for o in out) and not answers_graze(sk):
        return out, 0
    sk.verses -= 1
    n = d20(rng)
    res["st"]["verse"] = res["st"].get("verse", 0) + 1
    new = outcome(att, group, skl, dice, chill, bless, buffs, terms, again=n)
    for o, x in zip(out, new):          # what the Verse turned, reading by reading: "verse_<from>_<to>" (DEG's words)
        if o[1] < HIT and x[1] > o[1]:
            key = "verse_%s_%s" % (DEG[o[1]], DEG[x[1]])
            res["st"][key] = res["st"].get(key, 0) + 1
    if any(x[1] >= HIT and o[1] < HIT for o, x in zip(out, new)):
        res["st"]["verse_hit"] = res["st"].get("verse_hit", 0) + 1
    stands = any(x[6] != o[6] for o, x in zip(out, new))
    log and log("    %s's Refrain: a second die, %d, %s (%d Verse%s left)" % (
        sk.name, n, "it stands" if stands else "the first stands", sk.verses, "" if sk.verses == 1 else "s"))
    return new, n


def attack(att, targets, skl, rng, log, res, free=False, follow=False, cast=None):
    """One move against its targets. Draws: the d20; a second one if a target makes it two dice; the attacker's
    Chill d4; then the Buffet d4 of each target that has one. A hero may then flip one of its dice. cast: (GROWTH) the
    use of a move this roll belongs to: each body's share, which are splashes, what counts once a cast."""
    gf = shares = held = None           # (GROWTH) the fight in hand, for growth's hooks; None: none of them is called
    if D["GROWTH"]:
        gf = G.field(att, rng, log, res)
        skl, cast = G.in_hand(att, targets, skl, free or follow, cast)
        held, att.cast = att.cast, cast
        shares = cast.shares if cast is not None and cast.shares else None
    groups = [targets] if D["ONE_ROLL"] or skl["omen"] else [[t] for t in targets]
    shaky = att.stag                    # (GROWTH) a Stagger that comes as it strikes is not spent by this roll
    pay = glow = None
    strikes = []                        # free Strikes a paint queued, played when the move is whole
    pglow = []                          # (C3) the Afterglows a paint fires, played when the move is whole
    follows = []                        # (Ranger) Follow Shots this move called, played when it is whole
    shot = shoots(att) and reach(att, skl) == "arrow"     # a Ranger's shot: Kill Draw's terms
    paid = cost_of(att, skl) if cast is None else cast.paid     # what the move cost (C5: nothing when Chain of Kills made the shot free)
    costs = sparam(att, skl, "cost") > 0 if cast is None else cast.paid > 0     # a move that was paid for: Afterglow, a weakness's mana
    pays, did = [], {}                  # (GROWTH) whose Paybacks answer; what the roll did to each, for an Afterglow
    weak_hit = False                    # a blow of this move landed on a weakness (E2)
    paints = painter(att, skl)
    fed = False                         # (S3) an attack of the Skald's that hit or crit: a Verse when the move is whole
    for group in groups:
        steps = []                      # whose Step Ins stand by this roll, each once
        for t in group:
            s = steps_in(att, t)
            if s is not None and s not in steps:
                steps.append(s)
                if s.steps_round == 0 and param(s, "STEP_SHIELD"):     # Shield Wall: his first cover this round
                    t.shield = max(t.shield, param(s, "STEP_SHIELD") * s.max_hp * shield_more(s))
                    t.shield_t = max(t.shield_t, 1)
                    log and log("    %s's Shield Wall: %s is shielded" % (s.name, t.name))
        terms = [rolled(att, t, skl) for t in group]       # the roll's terms, read once, before a Step In is spent
        if shot and att.killdraw:       # Kill Draw's higher of two is spent by the shot it sits on
            att.killdraw = att.killfree = False
        if att.anthem:                  # (Skald) Anthem's higher of two is spent by the roll it sits on
            att.anthem = False
        modes = [t[3] for t in terms]
        given = gf is not None and G.take_die(att, group, skl, cast, gf)     # (GROWTH) a die its move or the band has set:
        given = given or (gf is not None and skl.get("passes", 1) > 1)       # it is not flipped, nor one read both ways
        fate = att.fate
        if fate is None and att.style == "seer" and att.portent and max(att.portent) >= param(att, "SEER_HIGH"):
            fate = max(att.portent)         # the Seer's kept die, high enough to be her own roll
            att.portent.remove(fate)
        if fate is not None:            # a die placed on this roll is the roll: nothing is drawn for it
            att.fate = None
            dice = [fate]
            res["st"]["fate"] += 1
        else:
            dice = [d20(rng)]
            if any(modes):
                dice.append(d20(rng))
        ice = att.chill > 0 and att.side == 1 and icy(att)
        chill = d4(rng) if att.chill > 0 and not ice else 0
        bless = d4(rng) if att.side == 1 and chanted(att) else 0
        if att.style == "juggernaut" and att.jug:       # the blows he took: each a d4 on this roll, or a share
            if param(att, "JUG_DMG"):                   # more on this blow's damage (JUG_DMG, the second draft)
                att.jugd = att.jug
            else:
                bless += sum(d4(rng) for _ in range(att.jug))
            res["st"]["jug"] += att.jug
            att.jug = 0
        if att.style == "dawn" and att.dawn and skl["name"] == "Smite":
            res["st"]["dawn"] += 1                      # a Smite on the two dice a mend owed her
            if D["RANKS"] and att.srank >= 2:
                bless += d4(rng)                        # ... and a d4 on it (rank II)
        if att.d4_owed:                                 # a card's d4, drawn with the roll it sits on
            att.d4_owed = False
            bless += d4(rng)
        if gf is not None and att.side == 0:            # (GROWTH) a banner's die, then each it is owed
            bless += G.dice_on(att, rng)
        buffs = [d4(rng) if t.buffet > 0 else 0 for t in group]
        out = outcome(att, group, skl, dice, chill, bless, buffs, terms, 0, shares)
        if gf is not None:
            G.spent(att, group, gf)
        for step in steps:              # the round's first attack on another party member: read, and so used
            if step.stepped:
                step.stepped2 = True
            step.stepped = True
            step.steps_round += 1
            step.steps += 1
            res["re"]["step"] += 1
            if step.steps >= 3:
                res["deeds"].add("warden")
        flipped = ""
        if att.hero and att.flips > 0 and not given:
            best, base = None, worth(out)
            full = damage(att, group[0], skl)
            for i in range(len(dice)):
                alt = list(dice)
                alt[i] = 21 - alt[i]
                o = outcome(att, group, skl, alt, chill, bless, buffs, terms, 0, shares)
                gain = worth(o) - base
                kills = gain >= 1000.0
                if (kills or (gain >= D["FLIP_GAIN"] * full and (sparam(att, skl, "cost") > 0 or skl is att.sig))) and (
                        best is None or gain > best[0]):
                    best = (gain, alt, o, dice[i])
            if best:
                att.flips -= 1
                res["flips"] += 1
                flipped = ", flips a %d" % best[3]
                dice, out = best[1], best[2]
                if gf is not None:
                    G.flipped(att, att, best[3], gf)
        if D["CARDS"] and att.side == 0 and not flipped and not given:     # Second Sight: another's flip on this roll (C3)
            for h in att.team:
                if h is att or h.hp <= 0 or h.flips <= 0 or h.allyflips_used >= int(param(h, "ALLY_FLIPS")):
                    continue
                best, base = None, worth(out)
                full = damage(att, group[0], skl)
                for i in range(len(dice)):
                    alt = list(dice)
                    alt[i] = 21 - alt[i]
                    o = outcome(att, group, skl, alt, chill, bless, buffs, terms, 0, shares)
                    gain = worth(o) - base
                    if (gain >= 1000.0 or (gain >= D["FLIP_GAIN"] * full and (sparam(att, skl, "cost") > 0 or skl is att.sig))) and (
                            best is None or gain > best[0]):
                        best = (gain, alt, o, dice[i])
                if best:
                    h.flips -= 1
                    h.allyflips_used += 1
                    res["flips"] += 1
                    log and log("    %s's Second Sight: %s's %d becomes a %d" % (h.name, att.name, best[3], 21 - best[3]))
                    flipped = ", %s flips a %d" % (h.name, best[3])
                    dice, out = best[1], best[2]
                    if param(h, "ALLY_FLIP_D4"):
                        att.d4_owed = True
                    if gf is not None:
                        G.flipped(att, h, best[3], gf)
                    break
        again = 0
        if att.side == 0 and out and D["REFRAIN"] == 2:     # (S3) Refrain: a failed party roll rolled again, once a roll
            out, again = refrain_again(att, group, skl, dice, chill, bless, buffs, terms, out, rng, log, res)
            if again:
                flipped += ", a Verse rolls a %d" % again
        elif att.side == 0 and out:     # (S1) Refrain: a Verse on a party roll short by 1 to 4, once a roll
            out, sung = refrain(att, group, skl, out, rng, log, res)
            if sung:
                flipped += ", a Verse +%d" % sung
        if sings(att) and any(o[1] >= HIT for o in out):
            fed = True                  # (S3) a hit or a crit of hers, as the roll reads after any Refrain
        if ice and out and out[0][6] <= param(ice_mage(att), "ICE_LOSE") + (1 if D["RANKS"] and ice_rank(att) >= 3 else 0):     # frozen
            res["st"]["frozen"] += 1
            log and log("  %s %s: rolls %s, chilled by the Ice Mage: frozen, the action is lost" % (
                att.name, skl["name"], "/".join(str(d) for d in dice)))
            continue
        if gf is not None and out and att.side == 1:
            out = G.turned(att, group, skl, dice, chill, bless, buffs, terms, shares, out, gf)      # a flip of a hero's on it
        if gf is not None and out:
            G.rolled_on(att, group, out, dice, cast, gf)
            if D["THINGS"]:
                T.glass(att, skl, out, gf)
            if att.side == 1 and G.slips(att, out[0][6], gf):       # ice under its feet
                continue
        if att.side == 1 and out and D["CARDS"] and gf is None:
            for h in att.opp:                   # Thread Turner: a holder's flip on an enemy's hit, once a round (C3)
                o0 = out[0]
                if (h.hp <= 0 or h.flips <= 0 or not param(h, "FOE_FLIP") or h.foeflip_round == _CLOCK[0]
                        or o0[1] < HIT or o0[0].side != 0):
                    continue
                alt = list(dice)
                alt[alt.index(o0[6])] = 21 - o0[6]
                o = outcome(att, group, skl, alt, chill, bless, buffs, terms)
                tg = o0[0]
                if o[0][1] == MISS and (o0[2] >= tg.hp + tg.shield or o0[2] >= 0.2 * tg.max_hp):
                    h.flips -= 1
                    h.foeflip_round = _CLOCK[0]
                    res["flips"] += 1
                    log and log("    %s's Thread Turner: %s's %d becomes a %d" % (h.name, att.name, o0[6], 21 - o0[6]))
                    dice, out = alt, o
                    break
            fp = foe_paint(att, out, steps, log, res)
            if fp == "lose":                    # a card's lose_action
                continue
            if fp is not None:                  # Watchman: the attack turns on the holder, read off the same die
                group, buffs = [fp], [0]
                out = outcome(att, group, skl, dice, chill, bless, buffs)
        if (att.react == "Afterglow" and glow is None and costs and out and out[0][5]
                and not (cast is not None and cast.glowed)):
            glow = out[0][6] >= param(att, "AFTERGLOW") if gf is None else G.glows(att, skl, out)    # her spell's die, as it lies
        hit = [o[0] for o in out if o[1] > MISS]
        for tgt, deg, dmg, face, rneed, spell, kept, need, kill in out:
            rx = None
            was_stag = tgt.stag
            if skl["omen"] and deg > MISS:      # (B1) an Omen landing: guarded or eaten, and its damage
                res["st"]["omen_guarded" if tgt.guard else "omen_eaten"] = res["st"].get(
                    "omen_guarded" if tgt.guard else "omen_eaten", 0) + 1
            c = dict(att=att, tgt=tgt, skl=skl, deg=deg, kept=kept, before=statuses(tgt), hit=hit, strikes=strikes,
                     free=free, dmg=dmg, glows=pglow, follow=follow, paid=paid) if paints else None
            sh, gb = 1.0, None                  # (GROWTH) this body's share of the blow, and its reading as growth reads it
            if gf is not None:
                sh = shares.get(id(tgt), 1.0) if shares is not None else 1.0
                gb = G.blow(att, tgt, skl, deg, kept, dmg, cast, sh, face)
                for h in steps:                 # a Step In that covers this roll: his rows of a reaction
                    G.reacted(h, G.Blow(h, att, skl, deg, kept, ally=tgt), gf)
            res["deg"][att.side][deg] += 1
            if tgt.side == 0:
                res["at"][0 if in_front(tgt) else 1] += 1
            roll = "%s%s%s" % ("/".join(str(d) for d in dice), flipped, (" %+d" % (face - kept)) if face != kept else "")
            if (skl["rest_best_side"] or skl.get("other_side")) and tgt is not out[0][0] and kept not in dice and kept != again:     # a turned die, marked as a flip is
                roll += ", reads a %d" % kept
            if gf is not None and att.side == 1 and tgt.side == 0:
                h = G.payer(tgt, att, kept)
                if h is not None and h not in pays:
                    pays.append(h)
            elif tgt.react == "Payback" and not tgt.paid and att.side == 1 and kept <= param(tgt, "PAYBACK"):
                pay = tgt                   # a clumsy blow at the Warrior: he answers it when it is done
            if deg == MISS:
                log and log("  %s %s %s: rolls %s, needs %d: a miss" % (att.name, called(skl), tgt.name, roll, need))
                if c is not None:
                    paint(att, c, "post", log, res)
                if gb is not None:
                    G.missed(att, gb, gf)
                if D["FOES"]:
                    F.landed(att, tgt, skl, deg)
                continue
            word = DEG[deg]
            g_more = 0.0
            if gb is not None:                  # (GROWTH) what makes a hit a crit or adds a share, read before damage
                g_more, g_crit = G.before(att, gb, gf)
                if g_crit and deg == HIT:
                    deg, word = CRIT, "crit"
                    if skl["read"] != "count":
                        dmg = max(1, int(damage(att, tgt, skl) * crit_mult(att, kept) * sh + 0.5))
            if c is not None:                   # the rows that make a hit a crit or add a share, read before damage
                c_more, c_crit = paint(att, c, "pre", log, res)
                if c_crit and deg == HIT:
                    deg, word = CRIT, "crit (painted)"
                    dmg = max(1, int(damage(att, tgt, skl) * crit_mult(att, kept) + 0.5))
            rx = reaction(att, tgt, skl, kept) if deg >= HIT and (gb is None or gb.main or skl["splash_reacts"]) else None     # E3: decided on the blow as it is read
            keeps = False                       # (GROWTH) the reaction does not use up the ill (KEEP_ILL)
            if rx:
                layer = getattr(tgt, _BY[dict((r[0], r[1]) for r in REACTIONS)[rx]])
                laid = seat_name(att.team, layer)
                keeps = gf is not None and G.keeps_ill(att, tgt, rx, gf)
                res.setdefault("rx", {})[rx] = res.setdefault("rx", {}).get(rx, 0) + 1
                if rx == "Icebreak":                # the hit is read as a crit; the Chill is spent
                    if deg == HIT:
                        if gb is None or skl["read"] != "count":
                            dmg = max(1, int(damage(att, tgt, skl) * crit_mult(att, kept) * sh + 0.5))
                        deg, word = CRIT, "crit"
                    if not keeps:
                        tgt.chill = 0
            if D["THINGS"] and gf is not None and att.side == 1 and deg >= HIT and tgt.side == 0 and T.crowned(tgt, dmg, gf):
                log and log("  %s %s %s: rolls %s, needs %d: %s, and nothing comes of it" % (att.name, called(skl), tgt.name, roll, need, word))
                if D["FOES"]:               # (THINGS) the first big blow of a fight: no health, no status, no trick
                    F.landed(att, tgt, skl, MISS)
                continue
            if skl["omen"] and D["OMEN_GUARD"] and deg >= HIT and tgt.side == 0 and tgt.guard:
                deg, dmg = GRAZE, max(1, int(damage(att, tgt, skl) * D["GRAZE_DMG"] * sh + 0.5))     # (B4) an Omen only
                word += ", guarded: a graze"                                                    # grazes a Guard
            elif gf is not None and att.side == 1 and deg >= HIT and tgt.side == 0 and G.havened(tgt, gf):      # (GROWTH) a haven
                deg, dmg = GRAZE, max(1, int(damage(att, tgt, skl) * D["GRAZE_DMG"] * sh + 0.5))
                word += ", in the haven: a graze"
            elif deg >= HIT and guard_steps(tgt, dmg):    # a guard's free sidestep (GUARD_SIDE)
                tgt.guard_sided = True
                res["re"]["side"] += 1
                deg, dmg = GRAZE, max(1, int(damage(att, tgt, skl) * D["GRAZE_DMG"] * sh + 0.5))
                word += ", guarded: a graze"
            elif (gf is not None and deg >= HIT and tgt.side == 0 and dmg - tgt.shield >= D["SIDE_AT"] * tgt.max_hp
                    and G.saver(tgt) is not None):          # (GROWTH) a stone before it, its own sidestep, or a neighbour's
                G.saves(tgt, att, gf)
                res["re"]["side"] += 1
                deg, dmg = GRAZE, max(1, int(damage(att, tgt, skl) * D["GRAZE_DMG"] * sh + 0.5))
                word += ", sidestepped: a graze"
            elif deg >= HIT and sidesteps(tgt, dmg):    # a hero steps out of a heavy blow: it grazes
                tgt.sides -= 1
                res["re"]["side"] += 1
                deg, dmg = GRAZE, max(1, int(damage(att, tgt, skl) * D["GRAZE_DMG"] + 0.5))
                word += ", sidestepped: a graze"
            light = False
            if att.style == "crusader" and deg >= HIT and (not att.smote or (
                    D["RANKS"] and att.srank >= 3 and att.smites < 2)):
                more = int(dmg * (1.0 + param(att, "SMITE") + (0.25 if D["RANKS"] and att.srank >= 2 else 0.0)) + 0.5)
                left = tgt.hp + tgt.shield
                if deg == CRIT or tgt.big or dmg < left <= more:     # the simulated player smites a crit, a big
                    att.smote = light = True                         # one, or a blow the smite makes a kill
                    att.smites += 1
                    dmg = more
                    res["st"]["smite"] += 1
                    word += ", smitten"
            if c is not None and c_more:        # after every other factor; two keep the larger
                dmg = max(1, int(dmg * (1.0 + c_more) + 0.5))
                word += ", %d%% more" % int(round(100 * c_more))
            if gb is not None:
                if g_more:
                    dmg = max(1, int(dmg * (1.0 + g_more) + 0.5))
                gb.deg, gb.dmg = deg, dmg
                did[id(tgt)] = dmg
                if not gb.main:
                    word += ", a splash"
            if tgt.style == "juggernaut" and deg >= HIT:
                if param(tgt, "JUG_ARMOUR"):
                    tgt.jugh = min(int(param(tgt, "JUG_MAX")) + (tgt.srank - 1 if D["RANKS"] else 0), tgt.jugh + 1)
                else:
                    tgt.jug = min(int(param(tgt, "JUG_MAX")), tgt.jug + 1)
            if tgt.name == "Tank" and tgt.hero and deg >= HIT:
                tgt.blows += 1
                if tgt.blows >= 5:
                    res["deeds"].add("juggernaut")
            burning = tgt.burn_t > 0
            was_hp = tgt.hp
            chilled = tgt.chill > 0
            if tgt.side == 0:
                res["hurt"][0 if in_front(tgt) else 1] += min(dmg, tgt.hp + tgt.shield)
            if skl["omen"]:                     # (B1) for the tables: what an Omen does, as dealt
                res["st"]["omen_dmg"] = res["st"].get("omen_dmg", 0) + dmg
            if gb is None:
                deal(tgt, dmg, att)
            else:
                G.land(tgt, dmg, att, gb, gf)
            if D["WOUNDS"] and skl["omen"] and att.side == 1 and tgt.side == 0 and 0 < tgt.hp < was_hp:     # a deep wound
                tgt.wound = min(tgt.max_hp - tgt.hp, tgt.wound + int(D["WOUNDS"] * (was_hp - tgt.hp) + 0.5))
            if tgt.side == 1 and tgt.hp > 0 and not follow:      # Follow Shot: a foe left under FOLLOW_AT of its health
                for r in tgt.opp:
                    fa = param(r, "FOLLOW_AT")
                    if (r.react == "Follow Shot" and r.hp > 0 and not r.followed and fa > 0
                            and was_hp >= fa * tgt.max_hp > tgt.hp):
                        r.followed = True if gf is None else G.follows(r)
                        follows.append((r, tgt))
                        break
            tgt.sigc = min(100, tgt.sigc + K["SIG_PER_HIT"])
            log and log("  %s %s %s: rolls %s, needs %d: %s for %d (%d left)" % (
                att.name, called(skl), tgt.name, roll, need, word, dmg, tgt.hp))
            if D["FOES"]:                       # what the blow does to a trick: cuts a thread, breaks a door, draws a blade
                F.landed(att, tgt, skl, deg, gb is None or gb.main)
            if rx:
                log and log("    %s: %s then %s" % (rx, laid, att.name))
                if rx == "Sunburst" and tgt.hp > 0:     # all the Burn that is left lands now; the Burn is spent
                    n = (tgt.burn_t if gf is None else G.burn_left(tgt)) * max(1, int(tgt.burn_d + 0.5))
                    tgt.hp, tgt.burn_t = max(0, tgt.hp - n), tgt.burn_t if keeps else 0
                    if tgt.hp == 0:
                        tgt.killer = att
                    log and log("    %s burns for %d at once (%d left)" % (tgt.name, n, tgt.hp))
                elif rx == "Topple":                    # the Stagger is spent; it loses its next action
                    tgt.stag = keeps
                    if tgt.big:
                        tgt.topcut = D["TOPPLE_BOSS"]
                    else:
                        tgt.skip = max(tgt.skip, 1)
                        res["st"]["toppled"] = res["st"].get("toppled", 0) + 1
                elif rx == "Wildfire":                  # every other enemy in its rank gets the same Burn
                    for o in tgt.team:
                        if o is not tgt and o.hp > 0 and rank_of(o) == rank_of(tgt):
                            o.burn_t, o.burn_d, o.burn_by = max(o.burn_t, tgt.burn_t), max(o.burn_d, tgt.burn_d), tgt.burn_by
                if gf is not None:
                    G.combo(att, tgt, rx, layer, skl, cast, gf)
            # a Healer's Vigil: a blow that leaves an ally low is answered with a mend, by the first in seat order
            # whose Vigil is ready (each has her own, once a round)
            h = next((k for k in tgt.keepers if k is not tgt and param(k, "VIGIL") > 0 and not k.vigiled and k.hp > 0
                      and att.side == 1 and 0 < tgt.hp < param(k, "VIGIL_AT") * tgt.max_hp
                      and k.mana >= param(k, "VIGIL_MANA")), None)
            if h is not None:
                h.vigiled = True
                h.mana -= param(h, "VIGIL_MANA")
                mend(h, tgt, vigil_amount(h))
                if h.style == "dawn":
                    h.dawn = True
                res["re"]["vigil"] += 1
                log and log("    %s: Vigil, %s mended (%d)" % (h.name, tgt.name, tgt.hp))
                if gf is not None:
                    G.vigil(h, tgt, att, gf)
            if tgt.hp == 0 and not light and not stays_down(tgt, skl, deg, kept):
                tgt.hp, tgt.killer = 1, None
                res["tr"]["stood"] += 1
                log and log("    %s stands back up at 1" % tgt.name)
            if tgt.hp == 0 and tgt.side == 1 and tgt.chill > 0:
                res["deeds"].add("ice")
            if tgt.hp == 0 and att.hero:
                if att.name == "Mage" and skl["element"] == "fire":
                    res["deeds"].add("fire")
                if att.name == "Warrior" and tgt.undead:
                    res["deeds"].add("crusader")
                if att.style == "fire" and burning:     # the fire spreads: its Burn goes on to the next in its rank
                    near = [f for f in tgt.team if f.hp > 0 and rank_of(f) == rank_of(tgt)] or [f for f in tgt.team if f.hp > 0]
                    if near:
                        n = near[0]
                        n.burn_t, n.burn_d = max(n.burn_t, tgt.burn_t), max(n.burn_d, tgt.burn_d)
                        n.burn_by = tgt.burn_by     # the spread Burn is still hers
                        res["st"]["spread"] += 1
                        log and log("    the fire spreads to %s" % n.name)
                if D["CARDS"]:                      # the evolutions' deeds, counted per hero (seat) in the run
                    got = res.setdefault("cdeeds", {}).setdefault(att.slot, {})
                    if chilled and tgt.side == 1:
                        got["chill_kills"] = got.get("chill_kills", 0) + 1
                    if tgt.undead and skl["name"] == "Smite":
                        got["undead_smites"] = got.get("undead_smites", 0) + 1
                    k = "kills:" + skl["name"]      # any skill's kills (an evolved skill keeps its base's name)
                    got[k] = got.get(k, 0) + 1
            if c is not None and tgt.hp == 0:
                c["dmg"], c["kill"] = dmg, True
                paint(att, c, "kill", log, res)
            if gb is not None and tgt.hp == 0:
                G.killed(att, gb, gf)
            if att.numbs and skl["name"] == "Rend" and tgt.hp > 0 and deg >= HIT and (D["NUMB_ANY"] or deg == CRIT or face >= rneed):
                tgt.numb = 1
                res["tr"]["numb"] += 1
                log and log("    %s: numb" % tgt.name)
            if deg > MISS and weak_to(att, tgt, skl) > 0:
                weak_hit = True
            if D["ELEMENTS"] and att.side == 0:     # counts for the tables: party rolls on a weakness, into a resist
                w = weak_to(att, tgt, skl)
                res["st"]["rolls"] = res["st"].get("rolls", 0) + 1
                if w:
                    res["st"]["weak" if w > 0 else "resisted"] = res["st"].get("weak" if w > 0 else "resisted", 0) + 1
            if skl["kw"] and tgt.hp > 0 and kw_lands(skl, spell, deg, face, rneed, att, tgt) and (
                    gb is None or G.brings(gb, gf)):
                kw = skl["kw"]
                lit = tgt.burn_t > 0
                if kw == "burn":
                    tgt.burn_t, tgt.burn_d = max(tgt.burn_t, sparam(att, skl, "turns")), max(tgt.burn_d, K["BURN_MULT"] * att.magic * att.out)
                    tgt.burn_by = att.slot
                elif kw == "chill":
                    tgt.chill = max(tgt.chill, sparam(att, skl, "turns"))
                    tgt.chill_by = att.slot
                elif kw == "buffet":
                    tgt.buffet = max(tgt.buffet, sparam(att, skl, "turns"))
                    tgt.buffet_by = att.slot
                    if D["CARDS"] and att.hero:
                        got = res.setdefault("cdeeds", {}).setdefault(att.slot, {})
                        got["buffets"] = got.get("buffets", 0) + 1
                elif kw == "stagger" and tgt.steady == 0:
                    tgt.stag, tgt.stag_by = True, att.slot
                log and log("    %s: %s" % (tgt.name, kw))
                if gb is not None and tgt.side == 1:
                    G.laid(att, tgt, kw, lit, gf)
            if gb is not None and not gb.main:      # (GROWTH) a splash brings no style's status and takes no pip
                G.after(att, gb, gf)
                continue
            if att.style == "fire" and spell and tgt.hp > 0 and param(att, "FIRE_FROM") - widen(att) <= kept <= param(att, "FIRE_TO"):
                turns = SK["Fireball"]["turns"]         # her die's set faces: this spell burns too
                tgt.burn_t, tgt.burn_d = max(tgt.burn_t, turns), max(tgt.burn_d, K["BURN_MULT"] * att.magic * att.out)
                tgt.burn_by = att.slot
                res["st"]["burn"] += 1
                log and log("    %s: burn (the Fire Mage's %d)" % (tgt.name, kept))
            if att.style == "ice" and spell and tgt.hp > 0 and param(att, "ICE_FROM") and param(att, "ICE_FROM") - widen(att) <= kept <= param(att, "ICE_TO"):
                tgt.chill = max(tgt.chill, SK["Frost Bolt"]["turns"])      # her die's set faces: this spell chills too
                tgt.chill_by = att.slot
                res["st"]["chill"] = res["st"].get("chill", 0) + 1
                log and log("    %s: chill (the Ice Mage's %d)" % (tgt.name, kept))
            if tgt.side == 1 and tgt.hp > 0 and omen_on():
                o = omen_of(tgt)
                if o is not None:               # (B1) a hit takes a pip, a crit two; all gone or a Stagger: it breaks
                    it, st = o
                    took = 2 if deg == CRIT else 1 if deg == HIT else 0
                    if cast is not None:        # (GROWTH) one cast takes two at the most, however many its rolls
                        took = min(took, 2 - cast.pips)
                        cast.pips += took
                    st["pips"] -= took
                    if (st["brace"] > 0 and st["pips"] <= 0) or (tgt.stag and not was_stag):
                        st["broken"] = True
                        tgt.buffet, tgt.buffet_by = max(tgt.buffet, 2), att.slot
                        res["st"]["omen_broken"] = res["st"].get("omen_broken", 0) + 1
                        log and log("    %s's %s is broken" % (tgt.name, it[0]["name"]))
                if (D["BLOAT"] and tgt.name == "Aberrant Brute" and not spell and deg >= HIT and not tgt.burst_due
                        and not any(i[0]["name"] == "Burst" for i in tgt.intents)):
                    tgt.bloat += 2 if deg == CRIT else 1        # (B1) Bloat: blade hits, a crit two, spells none
                    if tgt.bloat >= D["BLOAT"]:                 # (B4) the move he shows stays; Burst is his next showing
                        tgt.bloat, tgt.burst_due = 0, True
                        log and log("    %s bloats: Burst is coming" % tgt.name)
            if (D["ELEMENTS"] and att.hero and att.name == "Healer" and skl["name"] == "Strike" and tgt.hp > 0
                    and deg >= GRAZE and (weak_to(att, tgt, skl) >= 0 or not D["RESIST_RIDER"])
                    and (weak_to(att, tgt, skl) > 0 or (deg >= HIT and (deg == CRIT or face >= tgt.wardn + int(D["RIDER"]) - D["BONUS"])))):
                tgt.dazzle, tgt.dazzle_by = max(tgt.dazzle, int(D["DAZZLE_TURNS"])), att.slot     # E4: her light Strike's rider
                res["st"]["dazzle"] = res["st"].get("dazzle", 0) + 1
                log and log("    %s: dazzled" % tgt.name)
            if c is not None:                   # every other row, after the damage and the model's own rider
                c["dmg"], c["deg"] = dmg, deg
                paint(att, c, "post", log, res)
            if gb is not None:
                G.after(att, gb, gf)
    if fed and param(att, "VERSE_ON_HIT") and att.verses < int(param(att, "VERSE_MAX")):     # (S3) her blows feed the pool
        att.verses = min(int(param(att, "VERSE_MAX")), att.verses + int(param(att, "VERSE_ON_HIT")))
        res["st"]["verse_fed"] = res["st"].get("verse_fed", 0) + 1
        log and log("    %s: a Verse for the hit (%d Verses)" % (att.name, att.verses))
    if weak_hit and costs and not (cast is not None and cast.fed):      # a weakness gives back a share of the move's cost, once a move
        if cast is not None:
            cast.fed = True
        back = D["WEAK_MANA"] * sparam(att, skl, "cost")
        att.mana = min(att.max_mana, att.mana + back)
        res["st"]["weak_mana"] = res["st"].get("weak_mana", 0) + 1
        log and log("    %s: a weakness, %d mana back" % (att.name, back))
    if att.style == "dawn" and (skl["name"] == "Smite" or (D["RANKS"] and att.srank >= 3 and skl["name"] == "Strike")):
        att.dawn = False
    att.jugd = 0
    if gf is None or shaky:
        spent(att, res)
    if glow:
        res["re"]["afterglow"] += 1
        if cast is not None:
            cast.glowed = True
        if D["ECHO"] > 0:               # (a switch: 0 is the first draft) the spell lands again on whom it struck, at a share of what it did
            for tgt, deg, dmg, face, rneed, spell, kept, need, kill in out:
                if deg > MISS and tgt.hp > 0:
                    more = max(1, int((dmg * param(att, "ECHO") if gf is None else did.get(id(tgt), dmg) * G.echo_share(att)) + 0.5))
                    deal(tgt, more, att)
                    log and log("    %s: Afterglow, %d more on %s (%d left)" % (att.name, more, tgt.name, tgt.hp))
                    if tgt.hp == 0 and not stays_down(tgt, skl, deg, kept):
                        tgt.hp, tgt.killer = 1, None
                        res["tr"]["stood"] += 1
                    if paints:                      # an Afterglow is a blow of its own: its rows are read
                        ec = dict(att=att, tgt=tgt, skl=skl, deg=deg, kept=kept, before=statuses(tgt), hit=[tgt],
                                  strikes=strikes, free=free, dmg=more, afterglow=True, glows=[])
                        paint(att, ec, "echo", log, res)
                        if tgt.hp == 0:
                            paint(att, dict(ec, kill=True), "kill", log, res)
                    if gf is not None:
                        G.echoed(att, tgt, skl, deg, kept, more, cast, gf)
            if gf is not None:
                G.echo_more(att, skl, out, did, cast, gf)
        else:
            att.mana = min(att.max_mana, att.mana + sparam(att, skl, "cost"))
            log and log("    %s: Afterglow, %d mana back" % (att.name, sparam(att, skl, "cost")))
    if pglow and not glow:              # (C3) a paint's Afterglow, as her reaction would land it; never a second
        res["re"]["afterglow"] += 1
        for tgt, dmg, deg, kept in pglow:
            if D["ECHO"] <= 0 or tgt.hp <= 0:
                continue
            more = max(1, int(dmg * param(att, "ECHO") + 0.5))
            deal(tgt, more, att)
            log and log("    %s: Afterglow, %d more on %s (%d left)" % (att.name, more, tgt.name, tgt.hp))
            if tgt.hp == 0 and not stays_down(tgt, skl, deg, kept):
                tgt.hp, tgt.killer = 1, None
                res["tr"]["stood"] += 1
            ec = dict(att=att, tgt=tgt, skl=skl, deg=deg, kept=kept, before=statuses(tgt), hit=[tgt], strikes=strikes,
                      free=free, dmg=more, afterglow=True, glows=[])
            paint(att, ec, "echo", log, res)
            if tgt.hp == 0:
                paint(att, dict(ec, kill=True), "kill", log, res)
    if pay is not None and pay.hp > 0 and att.hp > 0 and att in cands(pay, SK["Strike"], att.team):
        pay.paid = True
        res["re"]["payback"] += 1
        log and log("  %s: Payback" % pay.name)
        attack(pay, [att], SK["Heavy Blow"] if param(pay, "PAYBACK_HEAVY") else SK["Strike"], rng, log, res)
    for h in pays:                      # (GROWTH) whoever answers this attack, when it is whole
        G.payback(h, att, gf)
    if shot and any(t.hp == 0 and t.killer is att for t in targets) and not (cast is not None and cast.drawn):     # Kill Draw: the shot's cost back, and the next
        if cast is not None:
            cast.drawn = True
        back = D["KILL_DRAW"] * paid                                         # shot keeps the higher of two
        att.mana = min(att.max_mana, att.mana + back)                        # (what it cost: a free shot gives none)
        att.killdraw = att.killfree = True
        res["st"]["killdraw"] = res["st"].get("killdraw", 0) + 1
        log and log("    %s's Kill Draw: %d mana back" % (att.name, back))
    for r, f in follows:                # Follow Shot: a Strike of hers at the foe, on its own d20
        if r.hp > 0 and f.hp > 0 and f in cands(r, SK["Strike"], r.opp):
            res["re"]["follow"] = res["re"].get("follow", 0) + 1
            if gf is not None:
                gf.todo.append(lambda r=r, f=f: G.follow(r, f, gf, "Follow Shot"))
                continue
            log and log("  %s: Follow Shot" % r.name)
            attack(r, [f], SK["Strike"], rng, log, res, follow=True)
    for u in strikes:                   # a paint's free Strike at another living enemy: the simulated player's pick
        pool = [f for f in cands(u, SK["Strike"], u.opp) if f.hp > 0] if u.hp > 0 else []
        if pool:
            f = max(((attack_value(u, f, SK["Strike"]), f) for f in pool), key=lambda x: (x[0], -x[1].slot))[1]
            log and log("  %s: a free Strike" % u.name)
            attack(u, [f], SK["Strike"], rng, log, res, free=True)
    if gf is not None:
        att.cast = held


# ---- the enemies

def spread(e, pool, acting=False):
    """(AIM_SPREAD) The pool without whom e's move before this one goes at, while anybody else is in it; for a move that is aimed anew
    as it acts, without whom the next one shows as well."""
    if not D["AIM_SPREAD"]:
        return pool
    ahead = [it[1] for it in e.intents if it[1] is not None]
    for x in [e.aimed] + ahead[:1] if acting else ahead[-1:] or [e.aimed]:
        pool = [p for p in pool if p is not x] or pool
    return pool


def pick_target(e, skl, party, rng, acting=False):
    alive = [p for p in party if p.hp > 0]
    if not alive:
        return None
    foggy = bool(D["THINGS"]) and T.fog(e)
    taunters = [p for p in alive if p.taunt > 0 and (not foggy or in_front(p))]
    if taunters:
        return taunters[0]
    if D["GROWTH"]:                     # (GROWTH) who is veiled or away is not aimed at
        party = G.seen_only(party)
        alive = [p for p in party if p.hp > 0]
    # an enemy with range aims at the back rank, and so does a Pounce; any other blow reaches the front only.
    # Within the rank, the move's own aim: the weakest (an archer's Shot), or by Threat
    if skl["leap"] and not foggy:
        pool = back(party) or front(party)
    else:
        pool = front(party) if foggy or reach(e, skl) == "melee" else ((D["AIM_BACK"] and back(party)) or alive)
    pool = spread(e, pool, acting)
    if skl["aim"] == "weak":
        return min(pool, key=lambda p: (p.hp / p.max_hp, p.slot))
    return pool[rng.pick([p.threat * (2.0 if p.guard else 1.0) for p in pool])]


def choose_intent(e, party, foes, rng):
    if e.burst_due:                     # (B4) Bloat filled: this showing is Burst, told a whole round ahead; no draw
        e.burst_due = False
        it = [SK["Burst"], None]
        e.omen_state[id(it)] = dict(pips=SK["Burst"]["brace"], brace=SK["Burst"]["brace"], wind=SK["Burst"]["wind"], broken=False)
        return it
    if D["FOES"]:                       # a creature with a trick has its own rhythm; None: it chooses as below
        it = F.intent(e, party, foes, rng)
        if it is not None:
            return it
    opts = []
    moves = list(AI[e.name])
    if D["EARTHSPLIT"] and e.name == "Trork Chieftain":     # (B1) his Omen on the front rank, weight 1
        moves.append(("Earthsplitter", 1, None))
    if D["AURA"] == 2 and e.name == "Trork Doctor Witch":    # (B1) her Chant, a told move, weight 1, late
        moves.append(("Chant", 1, "late"))
    if D["NUMB_ANY"] and e.name == "Ghoul":                  # (B1) Rend weighs 2 of 4
        moves = [(n, 2 if n == "Rend" else w, c) for n, w, c in moves]
    for name, wt, cond in moves:
        if cond == "hurt" and not any(0 < f.hp < 0.7 * f.max_hp for f in foes):
            continue
        if cond == "once" and e.once:
            continue
        if cond == "late" and e.stage < D["VOLLEY_FROM"]:
            continue
        if cond == "pounce":
            if not e.pounces:
                continue
            wt = D["POUNCE"]
        opts.append((name, wt, cond))
    name, _, cond = opts[rng.pick([o[1] for o in opts])]
    if cond == "once":
        e.once = True
    skl = SK[name]
    tgt = pick_target(e, skl, party, rng) if skl["kind"] == "attack" and skl["target"] == "one" else None
    it = [skl, tgt]
    if skl["omen"]:                     # (B1) shown with its wind-up and its Brace pips
        e.omen_state[id(it)] = dict(pips=skl["brace"], brace=skl["brace"], wind=skl["wind"], broken=False)
    return it


def enemy_act(e, party, foes, rng, log, res):
    gf = G.field(e, rng, log, res) if D["GROWTH"] else None
    if gf is not None and G.holds_back(e, gf):      # shot by who keeps watch, shut in ice, or walking back to its rank
        return
    if D["FOES"] and F.held(e, res):    # its pick is stuck: the action is lost, the shown move waits
        return
    it = e.intents.pop(0)
    skl, tgt = it
    k = skl["kind"]
    st = e.omen_state.pop(id(it), None)
    if st is not None and st["broken"]:         # (B1) a broken Omen does nothing
        k = None
        log and log("  %s's %s breaks: nothing" % (e.name, skl["name"]))
    elif st is not None and st["wind"] > 1:     # still winding: it waits a turn more
        st["wind"] -= 1
        e.intents.insert(0, it)
        e.omen_state[id(it)] = st
        k = None
        log and log("  %s winds up %s" % (e.name, skl["name"]))
    elif st is not None:
        res["st"]["omen_landed"] = res["st"].get("omen_landed", 0) + 1
    if gf is not None and G.comes_to_nothing(e, skl, k is None, gf):
        k = None
    if D["FOES"] and k is not None:     # what its trick makes of the move; k None: done, or come to nothing
        skl, tgt, k = F.begins(e, skl, tgt, k, party, foes, rng, res)
    if k == "chant":                            # (B1) the Chant: her side adds a d4 for a round; a Stagger cancels it
        if e.stag:
            e.stag, e.steady = False, K["STEADY_TURNS"]
            log and log("  %s's Chant is cancelled" % e.name)
        else:
            e.chant_left = 1
            log and log("  %s chants" % e.name)
    if k == "attack":
        if skl["target"] == "all":
            tg = areas(e, skl, party)[0]
            res["erank"] += 1
            if tg and gf is not None:
                G.enemy_blow(e, tg, skl, rng, log, res)
            elif tg:
                attack(e, tg, skl, rng, log, res)
        else:
            taunters = [p for p in party if p.hp > 0 and p.taunt > 0 and not (D["THINGS"] and T.fog(e) and not in_front(p))]
            if taunters:
                tgt = taunters[0]
            elif e.goad_n > 0 and e.goad_by is not None and e.goad_by.hp > 0 and e.goad_by in cands(e, skl, party):
                tgt = e.goad_by                 # a card's goad: its next attack goes at him
                e.goad_n -= 1
            elif tgt is None or tgt.hp <= 0 or tgt not in cands(e, skl, party):
                tgt = pick_target(e, skl, party, rng, True)
            if tgt is not None:
                res["eone"] += 1
                e.aimed = tgt
                tg = F.along(e, skl, tgt) if D["FOES"] else [tgt]
                if gf is not None:
                    G.enemy_blow(e, tg, skl, rng, log, res)
                else:
                    attack(e, tg, skl, rng, log, res)
        if D["FOES"]:                   # what its trick does with how the blow was read
            F.ends(e, skl, party, foes)
    elif k == "heal":
        hurt = [f for f in foes if f.hp > 0]
        f = min(hurt, key=lambda f: (f.hp / f.max_hp, f.slot))
        f.hp = min(f.max_hp, f.hp + int(e.magic * sparam(e, skl, "mult") + 0.5))
        log and log("  %s %s on %s (%d)" % (e.name, skl["name"], f.name, f.hp))
    elif k == "rally":
        for f in foes:
            if f.hp > 0:
                f.rally = sparam(e, skl, "turns")
        log and log("  %s %s" % (e.name, skl["name"]))
    e.topcut = None                     # a Topple's cut lasts one move
    if gf is not None:
        G.acted(e)
    if D["FOES"]:
        F.acted(e, skl)
        if e.left_us:                   # gone, not fallen: it shows nothing more
            return
    if len(e.intents) < e.acts():
        e.intents.append(choose_intent(e, party, foes, rng))


# ---- the simulated player in a fight: rules_v0's, reading the die

def incoming(party, foes, me):
    """Expected damage each member takes from the moves the enemies have shown; and what `me` would take guarding."""
    inc = {id(p): 0.0 for p in party}
    one = {id(p): 0.0 for p in party}
    grd = 0.0
    for e in foes:
        if e.hp <= 0 or e.cower > 0 or (e.stag and not D["STAGGER_SOFT"]):
            continue
        for skl, tgt in live_intents(e):
            if skl["kind"] != "attack":
                continue
            if skl["target"] == "all":
                for p in areas(e, skl, party)[0]:
                    inc[id(p)] += expect(e, p, skl)
                    if p is me:
                        grd += expect(e, p, skl, True)
            elif tgt is not None and tgt.hp > 0:
                x = expect(e, tgt, skl)
                inc[id(tgt)] += x
                one[id(tgt)] += x
                if tgt is me:
                    grd += expect(e, tgt, skl, True)
                for p in behind(tgt) if skl["area"] == "line" else ():     # (FOES) a charge: the one behind too
                    inc[id(p)] += expect(e, p, skl)
                    if p is me:
                        grd += expect(e, p, skl, True)
    if D["FOES"]:
        grd = F.guarding(me, foes, inc, grd)
    return inc, one, grd


def shown(e, party, first=False):
    """The damage an enemy's shown moves are expected to do (first: of its next attack alone)."""
    tot = 0.0
    for skl, tgt in live_intents(e):
        if skl["kind"] != "attack":
            continue
        if skl["target"] == "all":
            tot += sum(expect(e, p, skl) for p in areas(e, skl, party)[0])
        elif tgt is not None and tgt.hp > 0:
            tot += expect(e, tgt, skl)
            if skl["area"] == "line":
                tot += sum(expect(e, p, skl) for p in behind(tgt))
        if first:
            break
    return tot


def stagger_worth(f, party):
    """What a soft Stagger takes from an enemy: the damage its next shown attack loses by the weaker roll."""
    now = shown(f, party, True)
    if now <= 0.0:
        return 0.4 * max(f.power, f.magic)      # it shows no attack: the Stagger waits for its next roll
    f.stag = True
    then = shown(f, party, True)
    f.stag = False
    return now - then


def blow(u, f, s):
    """What a blow is worth in damage that counts, and the chance that it kills."""
    spell, c = odds(u, f, s)
    pc, ph, pg = c[0], c[1], c[2]
    full, left = damage(u, f, s), f.hp + f.shield
    low = f.stands and s["element"] not in ("fire", "light")        # a low die leaves a Zombie standing
    v = kill = 0.0
    for p, d, k in ((pc, full * crit_mean(u, c), pc), (ph, full, c[5] if low else ph), (pg, full * D["GRAZE_DMG"], c[6] if low else pg)):
        v += p * min(d, left)
        if d >= left:
            kill += k
    if u.react == "Afterglow" and spell and sparam(u, s, "cost") > 0 and D["ECHO"] > 0:
        v *= 1.0 + param(u, "ECHO") * (21 - param(u, "AFTERGLOW")) / 20.0      # about what its echo adds, on a die that shows enough
    return v, kill, spell, c


def attack_value(u, f, s, wake=True):
    """wake: count what it costs to free a creature that cowers (not when nothing else is in reach)."""
    v, kill, spell, c = blow(u, f, s)
    pc, ph, pg, pm, pr = c[0], c[1], c[2], c[3], c[4]
    v += kill * 0.8 * max(f.power, f.magic)
    if D["REACT"]:
        v += react_worth(u, f, s, pc, ph)
    if weak_to(u, f, s) > 0 and sparam(u, s, "cost") > 0:  # the mana a weakness gives back, at half a point of damage each
        v += (1.0 - pm) * D["WEAK_MANA"] * sparam(u, s, "cost") * 0.5
    if f.cower > 0 and wake:    # a blow frees a creature that cowers, unless it kills it
        v -= (1.0 - pm - kill) * f.cower * 0.7 * max(f.power, f.magic)
    own_st = 0.0                # the chance its own rider Staggers f, beside which a card's Stagger is counted (C5)
    if s["kw"]:
        w = weak_to(u, f, s)
        ch = (0.0 if w < 0 and D["RESIST_RIDER"] else (1.0 - pm) if w > 0 or sparam(u, s, "chance") >= 1.0
              else (pc + ph) if spell else pr)
        if D["REACT"]:
            v += lay_worth(u, f, s, ch)
        if s["kw"] == "stagger" and f.steady == 0 and not f.stag:
            own_st = ch
            v += ch * (stagger_worth(f, u.team) if D["STAGGER_SOFT"] else 1.2 * max(f.power, f.magic))
        elif s["kw"] == "burn" and f.burn_t == 0:
            v += ch * min(f.hp, K["BURN_MULT"] * u.magic * seen_turns(u, s))
        elif s["kw"] == "chill" and f.chill == 0:       # a d4 off its rolls: about an eighth of what it would do
            v += ch * seen_turns(u, s) * 0.125 * max(f.power, f.magic) * f.acts()
        elif s["kw"] == "buffet" and f.buffet == 0:     # about two more blows a round land on it, each a d4 better
            v += ch * min(f.hp, seen_turns(u, s) * 2.0 * 0.125 * max(u.power, u.magic) * 1.3)
    if u.cards and f.steady == 0 and not f.stag:     # (C5) Warning Shot: a card's Stagger on an enemy aiming at the back
        ps = warning_stagger(u, f, s)
        if ps > own_st:
            v += (ps - own_st) * (stagger_worth(f, u.team) if D["STAGGER_SOFT"] else 1.2 * max(f.power, f.magic))
    if D["FOES"]:                       # what a hit does to a trick beside its damage
        v += F.more(u, f, s, c)
    if f.aura and any(x.hp > 0 and x is not f for x in f.team):
        return v * D["P_WITCH"]         # a witch who chants for the others is the first target
    return v * (1.15 if f.t.get("heals") else 1.0)


def warning_stagger(u, f, s):
    """(C5) The simulated player's reading of a card that Staggers an enemy whose shown move aims at the back rank
    (Warning Shot): the chance one of u's own rows that asks "tgt_aims back" and lays a Stagger on its target fires
    on this move at f (its faces at u's rank, a hit or a crit, its skill and reach). Other rows are not read here."""
    p = 0.0
    for cid, r, i, row in rows_for(u, s, "own"):
        cond = row.get("if", {})
        if cond.get("tgt_aims") != "back" or row["when"] != "hit" or not any(
                d["verb"] == "status" and d.get("s") == "stagger" and not d.get("who") for d in row["do"]):
            continue
        if "skill" in cond and s["name"] not in cond["skill"]:
            continue
        if "reach" in cond and {"melee": "blade"}.get(reach(u, s), reach(u, s)) != cond["reach"]:
            continue
        if not aims_back(f):
            continue
        fc = row["faces"]
        lo, hi = fc[r - 1] if isinstance(fc[0], list) else fc
        p = max(p, hit_in(u, f, s, lo, hi))
    return p


_ANSWERS = {"chill": ("earth",), "burn": ("light", "storm"), "stagger": ("storm",)}


def react_worth(u, f, s, pc, ph):
    """What the reaction u's move would make on f is worth to the simulated player (E3)."""
    rx = reaction(u, f, s)
    if rx == "Icebreak":
        return ph * damage(u, f, s) * (u.critpow - 1.0)
    if rx == "Sunburst":
        return (pc + ph) * min(f.hp, (G.burn_left(f) if D["GROWTH"] else f.burn_t) * max(1.0, f.burn_d))
    if rx == "Topple":
        meet = max(0.0, min(1.0, (21 - (f.wardn + int(D["RIDER"]) - D["BONUS"])) / 20.0))
        return (pc + ph) * meet * shown(f, u.team) * ((1.0 - D["TOPPLE_BOSS"]) if f.big else 1.0)
    if rx == "Wildfire":
        return (pc + ph) * sum(min(o.hp, f.burn_t * f.burn_d) for o in f.team
                               if o is not f and o.hp > 0 and rank_of(o) == rank_of(f) and o.burn_t == 0)
    return 0.0


def lay_worth(u, f, s, ch):
    """A primer u's move lays on f is worth something when another party member who acts later this round carries a
    move that answers it: the chance it lands times half the target's own strength (a first, plain guess)."""
    want = _ANSWERS.get(s["kw"])
    if not want or ch <= 0.0 or _PRIMED[s["kw"]](f):
        return 0.0
    for p in u.team:
        if p is not u and p.hp > 0 and p.order < u.order and any(
                k["kind"] == "attack" and elem(p, k) in want for k in p.kit):
            return ch * 0.5 * max(f.power, f.magic)
    return 0.0


def omen_answer(u, party, foes, opts):
    """The simulated player's answer to a shown Omen (B1), in this order: (1) a Stagger on the winding creature, when
    a skill it can pay for carries one, reaches it, and its rider lands a quarter of the time or more; (2) a blow on
    it, when the pips left can be taken before it lands by the members still to act, itself included (each member
    counted by its Strike: a hit one pip, a crit's chance twice, a graze nothing). None: no answer, the usual choice,
    whose Guard option knows an Omen only grazes a Guard (B4: the forced Guard, once step 3, went)."""
    if u.numb > 0:
        return None
    kit = [s for s in u.kit if G.free(u, s)] if D["GROWTH"] else u.kit
    for e in foes:
        o = omen_of(e) if e.hp > 0 else None
        if o is None:
            continue
        it, st = o
        for s in kit:
            if (s["kind"] == "attack" and s["target"] == "one" and s["kw"] == "stagger" and sparam(u, s, "cost") <= u.mana
                    and e in cands(u, s, foes) and e.steady == 0 and not e.stag and odds(u, e, s)[1][4] >= 0.25):
                return (attack_value(u, e, s), 0, "skill", s, e)
        if st["brace"] > 0:
            before = [p for p in u.team if p.hp > 0 and p.numb == 0 and (
                p is u or (e.order < p.order < u.order if u.order > e.order else p.order < u.order or p.order > e.order))]
            pips = 0.0
            for p in before:
                if e in cands(p, SK["Strike"], foes):
                    c = odds(p, e, SK["Strike"])[1]
                    pips += c[1] + 2.0 * c[0]
            if pips >= st["pips"]:
                best = max(((attack_value(u, e, s), s) for s in kit if s["kind"] == "attack" and s["target"] == "one"
                            and sparam(u, s, "cost") <= u.mana and e in cands(u, s, foes)), key=lambda x: x[0], default=None)
                if best is not None:
                    return (best[0], 0, "skill", best[1], e)
    return None


def saves(o, inc, u):
    """(B3) Is this option the saving of a member, which an answer to an Omen never outranks: a heal or a revival, or a
    shield (Shield, Bulwark) on a member the shown moves would put down (inc: their expected damage by member)?"""
    if o[2] != "skill":
        return False
    k = o[3]["kind"]
    if k in ("heal", "revive"):
        return True
    if k in ("shield", "bulwark"):
        p = o[4] if k == "shield" else u
        return p is not None and inc[id(p)] >= p.hp + p.shield
    return False


def refrain_chance(att, tgt, skl):
    """(S1) The chance that a Verse turns att's roll on tgt from short to a hit: it lies 1 to 4 short (a natural 1 that
    is no spell aside) and the d4 meets it. Counted face by face, as chances() counts."""
    spell, need, rneed, mode, small, off = rolled(att, tgt, skl)
    key = ("verse", need + off, mode, small, spell, crit_from(att, tgt))
    if key not in _CH:
        faces = range(1, 21)
        kept = list(faces) if mode == 0 else [max(a, b) if mode > 0 else min(a, b) for a in faces for b in faces]
        n = 0.0
        for k in kept:
            for x in _D4[small]:
                face = k + x
                short = need + off - face
                if degree(k, face, need + off, spell, crit_from(att, tgt)) < HIT and not (k == 1 and not spell) and 1 <= short <= 4:
                    n += (5 - short) / 4.0
        _CH[key] = n / float(len(kept) * len(_D4[small]))
    return _CH[key]


def struck(u, f, s, c):
    """(S3) What a roll of u's on f with the odds c does in damage that counts (blow()'s sums, no kill or echo)."""
    full, left = damage(u, f, s), f.hp + f.shield
    v = 0.0
    for p, d in ((c[0], full * crit_mean(u, c)), (c[1], full), (c[2], full * D["GRAZE_DMG"])):
        v += p * min(d, left)
    return v


def verse_gain(p, f, s):
    """(S3) What a Verse adds to p's roll on f (REFRAIN=2), and the chance the roll fails (a miss or a graze): the
    roll's worth with a second die on a failure, less its worth without, both from the odds (odds(), odds_again())."""
    c = odds(p, f, s)[1]
    return struck(p, f, s, odds_again(p, f, s)[1]) - struck(p, f, s, c), c[2] + c[3]


def turns_after(u, party):
    """(S3) The other living party members in the order they act before u's next turn: those after u this round, then
    those before it (the round's order: the higher order first, then the seat)."""
    others = [p for p in party if p is not u and p.hp > 0]
    after = sorted((p for p in others if (-p.order, p.slot) > (-u.order, u.slot)), key=lambda p: (-p.order, p.slot))
    before = sorted((p for p in others if (-p.order, p.slot) < (-u.order, u.slot)), key=lambda p: (-p.order, p.slot))
    return after + before


def verse_value(u, party, foes, gained):
    """The simulated player's worth of `gained` more Verses for the Skald u.
    REFRAIN=2 (S3): each other living member rolls a Strike before her next turn, in turn order, on the enemy where a
    Verse adds most (verse_gain: g its gain, q its chance to fail). The Verses she holds answer the first failures, the
    new ones the next: a new Verse is worth g of each roll times the chance that between H and H+gained-1 of the rolls
    before it failed (H: the Verses she holds). A new Verse left after the round is worth the same price as one spent,
    the round's gains over its failures (sum g / sum q), counted as the chance fewer than H+j rolls fail, j = 1..gained.
    REFRAIN=1 (S1): for each other living party member, the chance its Strike on the enemy where it counts most lies
    short and a Verse lifts it, times what a hit does more than a graze; sorted from the most, the Verses she holds
    cover the first rolls and the new ones the next."""
    if gained <= 0:
        return 0.0
    if D["REFRAIN"] == 2 and D["REFRAIN_GRAZE"] != 2:
        return verse_value_miss(u, party, foes, gained)
    if D["REFRAIN"] == 2:
        held = u.verses
        rolls = []
        for p in turns_after(u, party):
            best = None
            for f in cands(p, SK["Strike"], foes):
                if f.hp > 0:
                    g, q = verse_gain(p, f, SK["Strike"])
                    if best is None or g > best[0]:
                        best = (g, q)
            if best is not None:
                rolls.append(best)
        dist = [1.0]                    # the chance that j of the rolls so far failed
        spent = tot_g = tot_q = 0.0
        for g, q in rolls:
            room = 0.0
            for j in range(held, min(held + gained, len(dist))):
                room += dist[j]
            spent += g * room
            tot_g += g
            tot_q += q
            nxt = [0.0] * (len(dist) + 1)
            for j in range(len(dist)):
                nxt[j] += dist[j] * (1.0 - q)
                nxt[j + 1] += dist[j] * q
            dist = nxt
        kept = 0.0
        for j in range(1, gained + 1):
            for i in range(min(held + j, len(dist))):
                kept += dist[i]
        return spent + (kept * (tot_g / tot_q) if tot_q > 0 else 0.0)
    w = []
    for p in party:
        if p is u or p.hp <= 0:
            continue
        pool = [f for f in cands(p, SK["Strike"], foes) if f.hp > 0]
        if pool:
            w.append(max(refrain_chance(p, f, SK["Strike"]) * damage(p, f, SK["Strike"]) * (1.0 - D["GRAZE_DMG"]) for f in pool))
    w.sort(reverse=True)
    return sum(w[u.verses:u.verses + gained])


def verse_value_miss(u, party, foes, gained):
    """(S4) verse_value under REFRAIN_GRAZE 1 or 0, where a Verse held while her pool is not full waits for a miss.
    Each other living member rolls a Strike before her next turn, in turn order, on the enemy where a Verse that
    answers a miss adds most: gm, that gain (odds_again upto MISS), and m, the chance it misses; g and q as verse_gain
    (a miss or a graze answered). The pool is followed roll by roll as a chance over its counts v: with v at the pool's
    most and REFRAIN_GRAZE 1 a Verse is spent with chance q and adds g, else (v > 0) with chance m and adds gm. The worth
    is what the rolls gain starting from H + gained less starting from H (H: the Verses she holds), plus the Verses left
    after the round, more by the same difference, each at the price of a Verse that waits for a miss, sum gm / sum m."""
    s = SK["Strike"]
    most = int(param(u, "VERSE_MAX"))
    rolls = []
    for p in turns_after(u, party):
        best = None
        for f in cands(p, s, foes):
            if f.hp > 0:
                c = odds(p, f, s)[1]
                plain = struck(p, f, s, c)
                gm = struck(p, f, s, odds_again(p, f, s, MISS)[1]) - plain
                if best is None or gm > best[0]:
                    best = (gm, c[3], struck(p, f, s, odds_again(p, f, s)[1]) - plain, c[2] + c[3])
        if best is not None:
            rolls.append(best)
    tot_g = tot_m = 0.0
    for gm, m, g, q in rolls:
        tot_g += gm
        tot_m += m
    price = tot_g / tot_m if tot_m > 0 else 0.0

    def play(start):
        dist = [0.0] * (most + 1)
        dist[min(start, most)] = 1.0
        gain = 0.0
        for gm, m, g, q in rolls:
            nxt = [0.0] * (most + 1)
            nxt[0] += dist[0]
            for v in range(1, most + 1):
                fire, worth = (q, g) if v >= most and D["REFRAIN_GRAZE"] == 1 else (m, gm)
                gain += dist[v] * fire * worth
                nxt[v - 1] += dist[v] * fire
                nxt[v] += dist[v] * (1.0 - fire)
            dist = nxt
        left = 0.0
        for v in range(1, most + 1):
            left += dist[v] * v
        return gain, left

    held = u.verses
    g1, l1 = play(held + gained)
    g0, l0 = play(held)
    return (g1 - g0) + price * (l1 - l0)


def encore_pays(u, foes, party=None):
    """The simulated player's Encore. REFRAIN=1 (S1): with her pool empty, when a mini-boss or a boss stands or three
    enemies do. REFRAIN=2 (S3): when a mini-boss or a boss stands or three enemies do, and the Verses it fills are
    worth at least her best Strike now (verse_value; attack_value)."""
    live = [f for f in foes if f.hp > 0]
    if D["REFRAIN"] != 2:
        return u.verses <= 0 and bool(live) and (any(f.big for f in live) or len(live) >= 3)
    room = int(param(u, "VERSE_MAX")) - u.verses
    if room <= 0 or not live or not (any(f.big for f in live) or len(live) >= 3):
        return False
    turn = max((attack_value(u, f, SK["Strike"]) for f in cands(u, SK["Strike"], foes) if f.hp > 0), default=0.0)
    return verse_value(u, party, foes, room) >= turn


def tempo_value(u, party, foes, state):
    """(S3) The simulated player's Tempo (REFRAIN=2): for each other living member without one, the turn it saves,
    its best option's worth with the Tempo less without (choose_action, worth_only): nothing for one that can already
    pay for its best skill. Returns (the most, that member), or (0.0, None)."""
    best = None
    for p in party:
        if p is u or p.hp <= 0 or p.tempo:
            continue
        plain = choose_action(p, party, foes, state, True)[0]
        p.tempo = True
        freed = choose_action(p, party, foes, state, True)[0]
        p.tempo = False
        w = freed - plain
        if w > 0 and (best is None or w > best[0]):
            best = (w, p)
    return best if best else (0.0, None)


def choose_action(u, party, foes, state, worth_only=False):
    """A decent player: reads the enemies' shown moves, then takes the action worth the most. worth_only: (S3) the
    best option by worth alone, before any answer to an Omen or a primer, and with no Tempo weighed (the Skald's
    Tempo asks it of an ally)."""
    if D["GROWTH"] and u.hero and u.grown is not None:
        return G.choose(u, party, foes, state, worth_only)
    allies = [p for p in party if p.hp > 0]
    live = [f for f in foes if f.hp > 0]
    inc, one, grd = incoming(party, foes, u)
    mine = inc[id(u)]
    opts = []

    def consider(v, kind, skl=None, tgt=None):
        opts.append((v, -len(opts), kind, skl, tgt))

    def doomed(p):
        return inc[id(p)] >= p.hp + p.shield

    best_locked, locked_cost, strike_at = 0.0, 0.0, None
    kit = list(u.kit) + ([u.sig] if u.sig and u.sigc >= 100 else [])
    if u.numb > 0:              # numbed: a Strike or a Guard, nothing else
        kit = [s for s in u.kit if s["name"] == "Strike"]
    elif u.cp == "Daybreak" and u.cp_uses > 0 and D["DAYBREAK"] > 0:
        und = [f for f in live if f.undead and f.cower == 0]
        if und and (not u.dawned or any(f.big for f in live)):         # one a fight, unless a big one stands there
            v = 0.0
            for f in und:
                spell, c = odds(u, f, SK["Daybreak"])
                v += (c[0] + c[1]) * (param(u, "DAYBREAK") if D["CARDS"] else D["DAYBREAK"]) * 0.65 * shown(f, party)
                # (without CARDS the class number, the Dec 13 upgrades unseen, as the model has always played it)
            consider(v, "power", SK["Daybreak"], und)
    for s in kit:
        k = s["kind"]
        v, tgt = 0.0, None
        if k == "attack":
            if s["target"] == "all":
                v, tgt = max(((sum(attack_value(u, f, s) for f in g), g) for g in areas(u, s, foes)),
                             key=lambda x: (x[0], -x[1][0].slot))
            else:           # the cowering are left alone while anyone else is in reach; if not, one is woken
                pool = cands(u, s, foes)
                wake = any(f.cower == 0 for f in pool)
                v, tgt = max(((attack_value(u, f, s, wake) + (sum(attack_value(u, b, s) for b in behind(f))
                                                              if s["area"] == "line" else 0.0), f) for f in pool),
                             key=lambda x: (x[0], -x[1].slot))
        elif k == "heal":
            b, mul = sparts(u, s, "mult")
            amt = u.magic * b * mul * mend_more(u)

            def worth_heal(p):
                return min(amt, top(p) - p.hp) * (2.5 if doomed(p) else 1.2 if p.hp < 0.5 * p.max_hp else 0.5)
            if s["target"] == "allies":
                v = sum(worth_heal(p) for p in allies)
            else:
                v, tgt = max(((worth_heal(p), p) for p in allies), key=lambda x: (x[0], -x[1].slot))
        elif k == "shield":
            b, mul = sparts(u, s, "mult")
            amt = u.magic * b * mul * shield_more(u)
            v, tgt = max(((min(amt, inc[id(p)]) * (2.0 if doomed(p) else 1.0) if p.shield == 0 else 0.0, p) for p in allies),
                         key=lambda x: (x[0], -x[1].slot))
        elif k == "bulwark":
            b, mul = sparts(u, s, "mult")
            v = min(b * u.max_hp * mul * shield_more(u), mine) * (2.0 if doomed(u) else 1.0) if u.shield == 0 else 0.0
        elif k == "taunt":
            if u.taunt == 0:
                v = sum(one[id(p)] * (2.0 if doomed(p) else 0.6) for p in allies if p is not u) * 0.7
        elif k == "cover":
            v = sum(inc.values()) * sparam(u, s, "mult") * 1.5 if not any(p.cover_t > 0 for p in allies) else 0.0
        elif k == "bastion":
            v = sum(inc.values()) * sparam(u, s, "mult") * 1.5
        elif k == "rally":
            if not any(p.rally > 0 for p in allies) and sum(f.hp for f in live) > 40:
                v = 0.2 * s["turns"] * sum(1.2 * max(p.power, p.magic) for p in allies)
        elif k == "mark":                   # Quarry: on the enemy that will live longest, while none is marked
            if live and not any(f.quarry > 0 for f in live):
                tgt = max(live, key=lambda f: (f.hp + f.shield, -f.slot))
                v = (D["QUARRY_FACES"] / 20.0) * sparam(u, s, "turns") * 0.5 * sum(
                    max(p.power, p.magic) * (p.critpow - 1.0) for p in allies)
        elif k == "verse":                  # (S1) War Chant: what the Verses it adds are worth
            v = verse_value(u, party, foes, min(int(param(u, "VERSE_MAX")) - u.verses, int(param(u, "CHANT_VERSES"))))
        elif k == "tempo" and D["REFRAIN"] == 2:     # (S3) Tempo: the turn it saves an ally (tempo_value)
            if not worth_only:
                v, tgt = tempo_value(u, party, foes, state)
        elif k == "tempo":                  # (S1) Tempo: on the ally whose dearest skill it frees is worth most
            best = None
            for p in allies:
                if p is u or p.tempo:
                    continue
                c = max([sparam(p, x, "cost") for x in p.kit if 0 < sparam(p, x, "cost") <= D["TEMPO_MAX"]] or [0])
                w = 0.5 * c * (2.0 if p.mana < c else 1.0)
                if c and (best is None or w > best[0]):
                    best = (w, p)
            if best:
                v, tgt = best
        elif k == "anthem":                 # (S1) Anthem: two dice on each ally's Strike, and the pool filled
            v = verse_value(u, party, foes, int(param(u, "VERSE_MAX")) - u.verses)
            for p in allies:
                live_ = [f for f in cands(p, SK["Strike"], foes) if f.hp > 0]
                if not live_ or p.anthem:
                    continue
                plain = max(blow(p, f, SK["Strike"])[0] for f in live_)
                p.anthem = True
                two = max(blow(p, f, SK["Strike"])[0] for f in live_)
                p.anthem = False
                v += two - plain
        elif k == "revive":
            v = sum(0.6 * p.max_hp for p in party if p.hp <= 0) + sum(
                min(u.magic * sparts(u, s, "mult")[0] * sparts(u, s, "mult")[1] * mend_more(u), top(p) - p.hp) * 0.8
                for p in allies)
        if cost_of(u, s) <= u.mana:     # (C5) a shot Chain of Kills makes free is within reach, and she knows it
            if s["name"] == "Strike":
                strike_at = len(opts)
            consider(v, "skill", s, tgt)
        elif v > best_locked:
            best_locked, locked_cost = v, cost_of(u, s)
    short = locked_cost - u.mana - u.flow           # what next turn's Flow alone leaves missing

    def gain(g):
        return 0.5 * best_locked * min(1.0, g / short) if short > 0 and g > 0 else 0.0
    if mine > 0:                # Guard: attacks on you keep the lower of two dice
        consider((mine - grd) * (2.5 if doomed(u) and grd < u.hp + u.shield else 0.5) + gain(K["GUARD_FLOW"] * u.flow), "guard")
    if strike_at is not None:
        v, o, kind, skl, tgt = opts[strike_at]
        opts[strike_at] = (v + gain(K["STRIKE_FLOW"] * u.flow * ustat(u, "flow", 1.0) * D["STRIKE_FLOW_BY"].get(u.name, 1.0)), o, kind, skl, tgt)
    if worth_only:
        return max(opts, key=lambda o: (o[0], o[1]))
    ans = omen_answer(u, party, foes, opts) if omen_on() and not saves(max(opts, key=lambda o: (o[0], o[1])), inc, u) else None
    if ans is not None:
        return ans
    if D["REACT"] and D["ALLY_ANSWER"] and not u.hero and u.numb == 0:
        # an ally answers a primer when it can, unless a member is under a third and it can mend or guard it
        def reacts(o):
            return o[2] == "skill" and o[3]["kind"] == "attack" and any(
                reaction(u, f, o[3]) for f in (o[4] if isinstance(o[4], list) else [o[4]]) if f is not None)
        low = [p for p in allies if p.hp < p.max_hp / 3.0]
        helps = any(o[2] == "skill" and o[3]["kind"] in ("heal", "revive", "shield", "bulwark") and o[0] > 0 for o in opts) or (
            u in low and any(o[2] == "guard" for o in opts))
        answers = [o for o in opts if reacts(o)]
        if answers and not (low and helps):
            return max(answers, key=lambda o: (o[0], o[1]))
    return max(opts, key=lambda o: (o[0], o[1]))


def daybreak(u, targets, rng, log, res):
    """The Healer's Daybreak: one roll, read against the Ward of each undead in the room. Where it is a hit or a
    crit the creature cowers for DAYBREAK turns: it does not act, and it is freed the moment it is hurt. A graze
    lands no keyword, so it does nothing. Draws as an attack does: the d20, a second if a target makes it two
    dice, her Chill d4, then each target's Buffet d4."""
    skl = SK["Daybreak"]
    dice = [d20(rng)]
    if any(rolled(u, t, skl)[3] for t in targets):
        dice.append(d20(rng))
    chill = d4(rng) if u.chill > 0 else 0
    buffs = [d4(rng) if t.buffet > 0 else 0 for t in targets]

    def read(dice):
        out = []
        for t, b4 in zip(targets, buffs):
            spell, need, rneed, mode, small, off = rolled(u, t, skl)
            kept = dice[0] if mode == 0 or len(dice) < 2 else max(dice) if mode > 0 else min(dice)
            out.append((t, degree(kept, kept - chill + b4 - off, need, True) >= HIT, kept, need))
        return out
    out, flipped = read(dice), ""
    if u.flips > 0:             # a flip for one more creature held, or more
        best = None
        for i in range(len(dice)):
            alt = list(dice)
            alt[i] = 21 - alt[i]
            o = read(alt)
            gain = sum(x[1] for x in o) - sum(x[1] for x in out)
            if gain >= 1 and (best is None or gain > best[0]):
                best = (gain, alt, o, dice[i])
        if best:
            u.flips -= 1
            res["flips"] += 1
            flipped = ", flips a %d" % best[3]
            dice, out = best[1], best[2]
    if sum(1 for o in out if o[1]) >= 2:
        res["deeds"].add("dawn")
    for t, held, kept, need in out:
        res["deg"][0][HIT if held else GRAZE] += 1
        if held:
            t.cower = int(param(u, "DAYBREAK"))
            res["tr"]["cowed"] += 1
        log and log("  %s Daybreak %s: rolls %s%s, needs %d: %s" % (
            u.name, t.name, "/".join(str(d) for d in dice), flipped, need, "it cowers" if held else "it stands"))
    if param(u, "DAWN_MEND"):               # a card's knot: Daybreak also mends each other ally by Vigil's amount
        for p in u.team:
            if p.hp > 0 and p is not u:
                mend(u, p, vigil_amount(u))
        log and log("    %s's Dawnward: the party is mended" % u.name)
    u.anthem = False                    # (Skald) Anthem's higher of two is spent by this roll
    spent(u, res)


def act(u, party, foes, rng, state, log, res, again=False):
    """One action of a party member. A turn has one quick action before it: a potion or a quick class power."""
    quick = again               # a second action from an Onrush has no quick action of its own
    grown = bool(D["GROWTH"]) and u.hero and u.grown is not None
    if not quick and u.cp == "Grit" and u.cp_uses > 0 and D["GRIT"] > 0 and u.hp < param(u, "GRIT_BELOW") * u.max_hp:
        quick = True
        if param(u, "GRIT_FREE") and not u.grit_free and u.hp < u.max_hp / 3.0:
            u.grit_free = True              # a card's knot: once a fight, Grit under a third costs no use
        else:
            u.cp_uses -= 1
        u.hp = min(top(u), u.hp + int(param(u, "GRIT") * u.max_hp + 0.5))
        res["power"]["Grit"] += 1
        log and log("  %s: Grit (%d)" % (u.name, u.hp))
        if grown:
            G.powered(u, G.field(u, rng, log, res))
    if not quick and state["potions"] > 0 and u.hp < K["QUICK_BELOW"] * u.max_hp and top(u) - u.hp >= 0.5 * K["POTION"] * u.max_hp:
        quick = True
        state["potions"] -= 1           # a quick sip before the action, once a turn
        if D["THINGS"] and grown:
            T.sip(u, G.field(u, rng, log, res))
        else:
            u.hp = min(top(u), u.hp + int(K["POTION"] * u.max_hp + 0.5))
            log and log("  %s drinks a potion (%d)" % (u.name, u.hp))
    if not quick and D["THINGS"] and grown and state.get("belt"):       # (THINGS) or another bottle of the belt
        quick = T.reaches_for(u, party, foes, state, G.field(u, rng, log, res))
    if not quick and u.cp == "Draw Deep" and u.cp_uses > 0 and D["DRAW"] > 0 and u.mana < param(u, "DRAW_BELOW") * u.max_mana:
        u.cp_uses -= 1
        u.mana = min(u.max_mana, u.mana + param(u, "DRAW") * u.max_mana)
        res["power"]["Draw Deep"] += 1
        log and log("  %s: Draw Deep (%d mana)" % (u.name, u.mana))
        if grown:
            G.powered(u, G.field(u, rng, log, res))
        quick = True
    if not quick and u.cp == "Encore" and u.cp_uses > 0 and encore_pays(u, foes, party):     # (S1) Encore: quick, the pool fills
        quick = True
        u.cp_uses -= 1
        u.verses = int(param(u, "VERSE_MAX"))
        res["st"]["encore"] = res["st"].get("encore", 0) + 1     # (as Steady's: not among the four powers' tallies)
        log and log("  %s: Encore (%d Verses)" % (u.name, u.verses))
    if grown:
        quick = G.quick(u, party, foes, state, quick, G.field(u, rng, log, res))
        if u.hp <= 0 or not any(f.hp > 0 for f in foes):
            return ("quick", None, None)
    v, _, kind, s, tgt = choose_action(u, party, foes, state)
    live = [f for f in foes if f.hp > 0]
    allies = [p for p in party if p.hp > 0]
    if K["SLIP"] > 0 and rng.unit() < K["SLIP"]:        # a slip: a plain Strike on a random enemy in reach
        pool = cands(u, SK["Strike"], foes)
        kind, s, tgt = "skill", G.strike_of(u) if grown else SK["Strike"], pool[rng.pick([1] * len(pool))]
        if grown and not G.free(u, s):      # (THINGS) nothing is loaded: the turn is gone, and it is loaded again
            kind, s, tgt = "guard", None, None
    if kind == "guard":
        u.guard, u.guard_sided = True, False
        u.mana = min(u.max_mana, u.mana + K["GUARD_FLOW"] * u.flow)
        log and log("  %s guards" % u.name)
        if grown:
            G.out_of_step(u)
            G.event(u, "guard", G.Blow(u, None), G.field(u, rng, log, res))
    elif kind == "power":
        u.cp_uses -= 1
        u.dawned = True
        res["power"]["Daybreak"] += 1
        if grown:
            G.daybreak(u, tgt, G.field(u, rng, log, res))
        else:
            daybreak(u, tgt, rng, log, res)
    elif grown:
        G.play(u, s, tgt, quick, G.field(u, rng, log, res))
    else:
        if s is u.sig:
            u.sigc = -K["SIG_PER_ACTION"]
        tempo_used = tempo_frees(u, s)      # (S1) a Tempo frees this skill: it is spent when the move is whole
        u.mana -= cost_of(u, s)
        if s["name"] == "Strike":
            u.mana = min(u.max_mana, u.mana + K["STRIKE_FLOW"] * u.flow * ustat(u, "flow", 1.0) * D["STRIKE_FLOW_BY"].get(u.name, 1.0))
        k = s["kind"]
        if k == "attack":
            tg = tgt if isinstance(tgt, list) else [tgt] + (behind(tgt) if s["area"] == "line" else [])
            if not quick and u.cp == "Steady" and u.cp_uses > 0 and steady_pays(u, s, tg[0]):
                u.cp_uses -= 1              # Steady: quick, this turn's shot keeps the higher of two
                u.steadied = True
                res["st"]["steady"] = res["st"].get("steady", 0) + 1
                log and log("  %s: Steady" % u.name)
            attack(u, tg, s, rng, log, res)
            u.steadied = False
        elif k in ("heal", "revive"):
            b, mul = sparts(u, s, "mult")
            amt = int(u.magic * b * mul * mend_more(u) + 0.5)
            if k == "revive":
                for p in party:
                    if p.hp <= 0:
                        p.wound, p.hp = 0, int(0.3 * p.max_hp + 0.5)
                allies = [p for p in party if p.hp > 0]
            for p in (allies if s["target"] == "allies" else [tgt]):
                mend(u, p, amt, s["overheal"])
                for st in s["cleanse"] or ():   # (C3) Green Mend ends these
                    if st == "burn":
                        p.burn_t = 0
                    elif st == "chill":
                        p.chill = 0
            if u.style == "dawn":
                u.dawn = True
            log and log("  %s %s (%d each)" % (u.name, s["name"], amt))
        elif k == "shield":
            b, mul = sparts(u, s, "mult")
            tgt.shield, tgt.shield_t = max(tgt.shield, u.magic * b * mul * shield_more(u)), sparam(u, s, "turns")
            log and log("  %s %s on %s" % (u.name, s["name"], tgt.name))
        elif k == "bulwark":
            b, mul = sparts(u, s, "mult")
            u.shield, u.shield_t = max(u.shield, b * u.max_hp * mul * shield_more(u)), sparam(u, s, "turns")
            nb = beside(u) if s["share_shield"] else None      # (C3) Keepwall: the weakest neighbour, at a share
            if nb is not None:
                nb.shield = max(nb.shield, s["share_shield"] * b * u.max_hp * mul * shield_more(u))
                nb.shield_t = max(nb.shield_t, sparam(u, s, "turns"))
            log and log("  %s %s" % (u.name, s["name"]))
        elif k in ("cover", "bastion"):
            for p in allies:
                p.cover, p.cover_t = sparam(u, s, "mult"), sparam(u, s, "turns")
            log and log("  %s %s" % (u.name, s["name"]))
        elif k == "rally":
            for p in allies:
                p.rally = sparam(u, s, "turns")
            log and log("  %s %s" % (u.name, s["name"]))
        elif k == "mark":                   # Quarry
            tgt.quarry = max(tgt.quarry, int(sparam(u, s, "turns")))
            tgt.quarry_by = u.slot
            log and log("  %s %s on %s" % (u.name, s["name"], tgt.name))
        elif k == "verse":                  # (S1) War Chant: the pool grows by CHANT_VERSES, never past VERSE_MAX
            u.verses = min(int(param(u, "VERSE_MAX")), u.verses + int(param(u, "CHANT_VERSES")))
            res["st"]["chant"] = res["st"].get("chant", 0) + 1
            log and log("  %s %s (%d Verses)" % (u.name, s["name"], u.verses))
        elif k == "tempo" and tgt is not None:      # (S1) Tempo: that ally's next skill of TEMPO_MAX or less is free
            tgt.tempo = True
            res["st"]["tempo"] = res["st"].get("tempo", 0) + 1
            log and log("  %s %s on %s" % (u.name, s["name"], tgt.name))
        elif k == "anthem":                 # (S1) Anthem: each ally's next roll keeps the higher of two; the pool fills
            for p in allies:
                p.anthem = True
            u.verses = int(param(u, "VERSE_MAX"))
            res["st"]["anthem"] = res["st"].get("anthem", 0) + 1
            log and log("  %s %s (%d Verses)" % (u.name, s["name"], u.verses))
        if tempo_used:
            u.tempo = False
        if k in ("taunt", "bastion"):
            u.taunt = max(u.taunt, sparam(u, s, "turns") + ustat(u, "taunt", 0))
            for f in live:
                for it in f.intents:
                    if it[0]["kind"] == "attack" and it[0]["target"] == "one":
                        it[1] = u
            k == "taunt" and log and log("  %s %s" % (u.name, s["name"]))
    u.sigc = min(100, u.sigc + K["SIG_PER_ACTION"])
    one = tgt[0] if isinstance(tgt, list) else tgt
    return (kind, s["name"] if s else None, one.slot if one is not None else None)


def onrush(u, party, foes, state):
    """Does the simulated player spend the Warrior's Onrush? Since Dec 12 he declares it before his turn's first
    action (ONRUSH_BEFORE), judging that action; the first slice took it after the first action, judging the next.
    Either way: once a fight, on a blow that is likely to kill or on a skill he pays for; at a mini-boss or a boss,
    as often as he has it."""
    if u.cp != "Onrush" or u.cp_uses <= 0 or not param(u, "ONRUSH") or u.numb > 0 or u.hp <= 0:
        return False
    live = [f for f in foes if f.hp > 0]
    if not live or (u.surged and not any(f.big for f in live) and not (D["GROWTH"] and G.own(u, "HOT_BLOOD"))):
        return False
    v, _, kind, s, tgt = choose_action(u, party, foes, state)
    if kind != "skill" or s["kind"] != "attack":
        return False
    if sparam(u, s, "cost") > 0 or s is u.sig:
        return True
    return blow(u, tgt[0] if isinstance(tgt, list) else tgt, s)[1] >= 0.5


def upkeep(u, log):
    if u.affix == "regenerating" and u.unhurt and 0 < u.hp < u.max_hp:
        u.hp = min(u.max_hp, u.hp + int(D["REGEN"] * u.max_hp + 0.5))
        log and log("  %s regenerates (%d)" % (u.name, u.hp))
    u.unhurt = True
    was = u.hp
    if D["GROWTH"] and u.f is not None:
        G.upkeep_before(u, u.f)
    R0.upkeep(u, log)
    if u.chant_left > 0:                # (B1) a Chant lasts until her next turn
        u.chant_left -= 1
    if u.dazzle > 0:                    # Dazzle wears off as a Chill does (E4)
        u.dazzle -= 1
    if u.quarry > 0:                    # so does a Quarry
        u.quarry -= 1
    if u.hp < was:
        u.unhurt, u.cower = False, 0


def raise_up(p, party, log, res):
    """The first draft of the Healer's reaction, off unless RAISE is set: an ally who falls stands back up at RAISE
    of its health, RAISE_USES times until the next camp and once a fight at most."""
    for h in party:
        if (param(h, "RAISE") > 0 and h.react == "Vigil" and h is not p and h.hp > 0 and not h.raised
                and (h.vigils > 0 or not param(h, "RAISE_USES"))):
            h.raised = True
            h.vigils -= 1
            p.wound, p.hp = 0, max(1, int(param(h, "RAISE") * p.max_hp + 0.5))
            res["re"]["raise"] += 1
            log and log("  %s: %s stands back up (%d)" % (h.name, p.name, p.hp))
            return


def the_fallen(foes, party, log):
    """What an elite leaves as it falls: a Vengeful one hits whoever killed it, a Splitting one leaves two."""
    if D["FOES"]:                       # who is brought low changes first; then what each fall does
        F.settle(foes, party)
    for f in list(foes):
        if f.hp > 0 or f.gone:
            continue
        f.gone = True
        if D["FOES"]:
            F.fell(f, foes, party)
        if f.affix == "vengeful" and f.killer is not None and f.killer.hp > 0:
            dmg = max(1, int(D["VENGE"] * f.power + 0.5))
            if D["GROWTH"]:
                G.lower(f.killer, dmg, None, f.f)
                G.fallen(f.killer, None, f.f)
            else:
                deal(f.killer, dmg)
            log and log("  %s, dying, hits %s for %d (%d left)" % (f.name, f.killer.name, dmg, f.killer.hp))
        elif f.affix == "splitting":
            for _ in range(2):
                if D["FOES"] and not F.room_left(f.ring):
                    break
                c = Unit(f.name, f.t, f.level, 1, K["ENEMY_BASE"], per=K["ENEMY_PER_LEVEL"])
                c.power, c.magic, c.stage, c.team, c.opp, c.f = f.power, f.magic, f.stage, foes, party, f.f
                c.ring, c.made, c.power0 = f.ring, f.made, f.power0
                tricks(c)
                c.max_hp = c.hp = max(1, int(D["SPLIT"] * f.max_hp + 0.5))
                c.order, c.slot = f.order, len(party) + len(foes)
                foes.append(c)
            log and log("  %s splits in two" % f.name)


def fight(party, foes, rng, state=None, log=None, ambush=False, met=None, struck=None):
    """Plays one fight. Party members keep their health, Signature charge and flips; everything else starts fresh.
    met (ROAD=2): how the enemies were met. "caught", as ambush: they act before the party in round 1; "ambush": the party
    acts before them, and struck, (an enemy's index, the seat that hit it), starts Staggered; "seen" or None: as rolled."""
    opens = 1 if ambush or met == "caught" else 0 if met == "ambush" else None        # the side that opens round 1
    state = state if state is not None else {"potions": 0}
    for i, u in enumerate(party + foes):
        u.slot = i
        u.reset()
        u.team = party if u.side == 0 else foes
        u.opp = foes if u.side == 0 else party
        u.portent = (state.get("portent") or {}).get(i) if u.style == "seer" else None
    if D["GROWTH"]:
        field = G.Field(party, foes, state)
        for u in party + foes:
            u.f = field
        G.fight_starts(field)
    steppers = [p for p in party if p.react == "Step In"]
    keepers = [p for p in party if p.react == "Vigil"]
    for p in party:
        p.steppers, p.keepers = steppers, keepers
    if state.get("evstart"):            # (E2) what an event left for this fight's start; no draw
        ev_start(party, state.pop("evstart"), log)
    if met == "ambush" and struck is not None:
        foes[struck[0]].stag, foes[struck[0]].stag_by = True, struck[1]
    for u in party + foes:              # the order: d20 + Speed, rolled once
        u.order = d20(rng) + (u.speedn if D["SPEED_FIXED"] else u.speed) + (D["SWIFT"] if u.affix == "swift" else 0)
    res = dict(win=False, rounds=0, pa=0, ra=0, ea=0, downs=0, rep=0, flips=0, eone=0, erank=0,
               deg=[[0, 0, 0, 0], [0, 0, 0, 0]], at=[0, 0], hurt=[0.0, 0.0],
               did=dict(strike=0, skill=0, guard=0, sig=0, power=0), lost=[0, 0], fell=[0, 0],
               power={"Grit": 0, "Onrush": 0, "Draw Deep": 0, "Daybreak": 0},
               tr=dict(cowed=0, held=0, stood=0, numb=0),
               re=dict(side=0, step=0, payback=0, afterglow=0, vigil=0, **{"raise": 0}),
               deeds=set(), st=dict(frozen=0, smite=0, spread=0, fate=0, burn=0, placed=0, dawn=0, jug=0))
    last = {}
    if D["GROWTH"]:
        field.rng, field.log, field.res = rng, log, res
    ring = F.starts(party, foes, state, log, res) if D["FOES"] else None
    if log:
        log("order: " + ", ".join("%s %d" % (u.name, u.order) for u in sorted(
            (u for u in party + foes if u.hp > 0), key=lambda u: (-u.order, u.side, u.slot))) + (" (an ambush)" if opens == 1 else " (you strike first)" if opens == 0 else ""))
    for rnd in range(1, K["MAX_ROUNDS"] + 1):
        res["rounds"] = rnd
        _CLOCK[0] += 1
        log and log("round %d" % rnd)
        for p in party:
            p.stepped = p.paid = p.vigiled = p.stepped2 = False
            p.steps_round = 0
            p.followed = False
        if ring is not None and state.get("late") and rnd == state["late"][0]:      # (BASE) a burden: more of them come
            F.reinforce(ring, state["late"][1])
        if ring is not None and ring.giant is not None:     # (FOES) the giant that was freed stands with the band
            F.round_starts(ring)
            the_fallen(foes, party, log)
            if not any(f.hp > 0 for f in foes):
                res["win"] = True
                return res
        if rnd == 1 and D["THINGS"]:
            T.starts(field)
        for e in foes:
            while e.hp > 0 and len(e.intents) < e.acts():
                e.intents.append(choose_intent(e, party, foes, rng))
        if D["GROWTH"]:
            G.round_starts(field)
            if D["THINGS"]:
                T.rounds(field)
            if rnd == 1:
                G.opens(field)
                the_fallen(foes, party, log)
                if not any(f.hp > 0 for f in foes):
                    res["win"] = True
                    return res
        order = [u for u in party + foes if u.hp > 0]
        order.sort(key=lambda u: (-(u.order + (1000 if rnd == 1 and u.side == opens else 0) + (T.ahead(u, rnd) if D["THINGS"] else 0)), u.side, u.slot))
        turns = [(u, True) for u in order] + [(u, False) for u in order if u.acts() > 1]
        while turns:
            u, first = turns.pop(0)
            if u.hp <= 0:
                continue
            if first and D["GROWTH"] and G.late(u):     # nailed to the end of the order since the round began
                turns = [x for x in turns if x[0] is not u] + [(u, True)] + [x for x in turns if x[0] is u]
                continue
            if first:
                if ring is not None:        # (FOES) spores under a member, food for Hedera, a giant that straightens up
                    F.turn_starts(u)
                upkeep(u, log)
                if D["GROWTH"]:             # what waits for a unit's turn to start: ground, charges, delayed blows, beasts
                    stood = [p.hp > 0 or p is u for p in party]
                    G.turn_starts(u, field)
                    the_fallen(foes, party, log)
                    for b, p in zip(stood, party):
                        if b and p.hp <= 0 and p is not u:
                            res["downs"] += 1
                            res["fell"][0 if rank_of(p) == "front" else 1] += 1
                    if u.hp > 0 and not any(f.hp > 0 for f in foes):
                        res["win"] = True
                        if any(p.name == "Warrior" and p.hero and p.lowest < 0.5 for p in party):
                            res["deeds"].add("berserker")
                        return res
                if u.hp <= 0:
                    if ring is not None:
                        F.flows_again(u)
                    res["downs"] += u.side == 0
                    if u.side == 0:
                        raise_up(u, party, log, res)
                    the_fallen(foes, party, log)
                    if not any(f.hp > 0 for f in foes):
                        res["win"] = True
                        if any(p.name == "Warrior" and p.hero and p.lowest < 0.5 for p in party):
                            res["deeds"].add("berserker")
                        return res
                    if not any(p.hp > 0 for p in party):
                        return res
                    continue
            _CLOCK[1] += 1
            if u.skip > 0:          # a card's skip: no action, and a blow does not free it
                u.skip -= 1
                res["tr"]["held"] += 1
                log and log("  %s loses its action" % u.name)
                continue
            if u.cower > 0:         # it cowers: no action, and the move it showed waits
                u.cower -= 1
                res["tr"]["held"] += 1
                log and log("  %s cowers" % u.name)
                continue
            if u.stag and not D["STAGGER_SOFT"]:
                u.stag, u.steady = False, K["STEADY_TURNS"]
                res["lost"][u.side] += 1
                log and log("  %s is staggered and loses the action" % u.name)
                if u.side == 1:
                    u.intents.pop(0)
                    if len(u.intents) < u.acts():
                        u.intents.append(choose_intent(u, party, foes, rng))
                continue
            if D["THINGS"] and u.side == 0 and T.rests(u, rnd, field):      # (THINGS) its turn passes, and what counts turns counts it
                G.turn_ends(u, field)
                if ring is not None:
                    F.turn_ends(u)
                continue
            before = [p.hp > 0 for p in party]
            if u.side == 0 and u.style == "seer" and u.portent and min(u.portent) <= param(u, "SEER_LOW"):
                shown = [(expect(e, it[1], it[0]), e) for e in foes if e.hp > 0 and e.fate is None and e.intents
                         for it in e.intents[:1] if it[0]["kind"] == "attack" and it[1] is not None and it[1].hp > 0]
                if shown:
                    low = min(u.portent)
                    u.portent.remove(low)
                    worst = max(shown, key=lambda x: (x[0], -x[1].slot))[1]
                    worst.fate = low
                    res["st"]["placed"] += 1
                    log and log("  %s places a %d on %s's %s" % (u.name, low, worst.name, worst.intents[0][0]["name"]))
            if u.side == 0:
                again, more, felled = False, 0, 0
                # Onrush declared before the turn's first action: two actions, the second lost if the fight is won
                # by the first, or if he falls in between (Angel, Dec 11)
                declared = bool(D["ONRUSH_BEFORE"]) and onrush(u, party, foes, state)
                if declared:
                    u.cp_uses -= 1
                    u.surged = True
                    res["power"]["Onrush"] += 1
                    if param(u, "ONRUSH_SIDE"):     # (C3) Unbroken: a sidestep back
                        u.sides = min(u.sides_max, u.sides + 1)
                    log and log("  %s: Onrush" % u.name)
                    more = 1                    # the turn's actions still to come after this one
                if D["THINGS"]:
                    more += T.rushes(u, rnd, field)
                while True:
                    if D["GROWTH"]:
                        felled = u.gn.get("felled", 0)
                    res["pa"] += 1
                    res["ra"] += u.sig is None
                    key = act(u, party, foes, rng, state, log, res, again)
                    if ring is not None:    # (FOES) whoever is under the ground felt that, unless it was a guard
                        F.moved(u, key[0])
                    res["did"]["guard" if key[0] == "guard" else "power" if key[0] == "power" else
                               "strike" if key[1] == "Strike" else
                               "sig" if u.sig is not None and key[1] == u.sig["name"] else "skill"] += 1
                    res["rep"] += last.get(u.slot) == key   # the same order on the same target as its last turn
                    last[u.slot] = key
                    if D["GROWTH"]:
                        G.whole(field)
                        if declared and u.hero and u.grown is not None:
                            more += G.more_actions(u, felled)
                    the_fallen(foes, party, log)
                    if D["ONRUSH_BEFORE"]:
                        if more <= 0 or u.hp <= 0 or not any(f.hp > 0 for f in foes):
                            break
                        more -= 1
                        again = True
                        continue
                    if not onrush(u, party, foes, state):
                        break
                    u.cp_uses -= 1
                    u.surged = again = True
                    res["power"]["Onrush"] += 1
                    if param(u, "ONRUSH_SIDE"):     # (C3) Unbroken: a sidestep back
                        u.sides = min(u.sides_max, u.sides + 1)
                    log and log("  %s: Onrush" % u.name)
                if u.numb > 0:
                    u.numb -= 1
                if D["GROWTH"] and u.hero and u.grown is not None and u.hp > 0:
                    G.turn_ends(u, field)
                if ring is not None:        # (FOES) mana flows again, one pulled forward steps back, a fire jumps
                    F.turn_ends(u)
            else:
                res["ea"] += 1
                enemy_act(u, party, foes, rng, log, res)
                if D["GROWTH"]:
                    G.whole(field)
            the_fallen(foes, party, log)
            for b, p in zip(before, party):
                if b and p.hp <= 0:
                    res["downs"] += 1
                    res["fell"][0 if rank_of(p) == "front" else 1] += 1
                    raise_up(p, party, log, res)
            if not any(f.hp > 0 for f in foes):
                res["win"] = True
                if any(p.name == "Warrior" and p.hero and p.lowest < 0.5 for p in party):
                    res["deeds"].add("berserker")
                return res
            if not any(p.hp > 0 for p in party):
                return res
    return res


# ---- the run

def foe(name, st, heroes, mods=None):
    m = dict(mods or D["NORMAL"])
    act = 1.0 + K["ACT_STEP"] * (st["act"] - 1)
    hp_step = D["SEAT_HP_LOW"] if D["SEATS"] and heroes < 1 else D["COOP_HP"]
    m["hp"] = m.get("hp", 1.0) * act * (1.0 + D["ACT_HP"] * (st["act"] - 1)) * max(0.25, 1.0 + hp_step * (heroes - 1))
    m["dmg"] = m.get("dmg", 1.0) * (1.0 + D["ACT_DMG"] * (st["act"] - 1)) * (
        1.0 + (D["SEAT_STEP"] if D["SEATS"] else D["COOP_DMG"]) * (heroes - 1)) * (1.0 + K["TIER_STEP"] * K["TIER"])
    if D["BOSS1"] != 1.0 and mods is D["BOSS"] and st["act"] == 1:        # a gentler first boss
        m["dmg"] *= D["BOSS1"]
    tmpl = F.template(name) if D["FOES"] else ENEMIES[name]
    if D["FOES"]:                       # a creature's own size beside a plain enemy's
        m["hp"], m["dmg"] = m["hp"] * F.T[name].get("hp", 1.0), m["dmg"] * F.T[name].get("dmg", 1.0)
    u = Unit(name, tmpl, st["level"], 1, K["ENEMY_BASE"], mods=m, per=K["ENEMY_PER_LEVEL"])
    u.stage, u.big = st["stage"], mods is not None
    if D["FOES"]:
        u.made, u.power0, u.enrage = (st, heroes), u.power, F.T[name].get("enrage", u.enrage)       # (today's creatures too: the Chieftain)
    return tricks(u)


def sturdier(u, x):
    """An enemy with x times the health it was made with (the journey's FOEHP), for whoever joins it later as well."""
    u.max_hp, u.hp, u.hpx = max(1, int(u.max_hp * x + 0.5)), max(1, int(u.hp * x + 0.5)), u.hpx * x


def encounter(st, rng, heroes=1, met=None):
    """The enemies of a stage. met: (FOES) the rooms this run has met, by id; the one drawn is added."""
    if D["FOES"]:
        return F.encounter(st, rng, heroes, met)
    pool = POOL + (["Trork Doctor Witch"] if st["stage"] >= 4 else [])
    foes = []
    if st["kind"] == "normal":
        n = 3 if st["act"] == 1 else 4
    elif st["kind"] == "mini":
        foes.append(foe("Aberrant Brute", st, heroes, D["MINIBOSS"]))
        n = 2
    else:
        foes.append(foe("Trork Chieftain", st, heroes, D["BOSS"]))
        n = 2
    for _ in range(n):
        foes.append(foe(pool[rng.pick([1] * len(pool))], st, heroes))
    return foes


def known(tmpl, level):
    """The skills a class knows at a level, in its kit's order: an upgrade takes the place of what it upgrades."""
    out = [n for lv, n in tmpl.get("kit", []) if lv <= level]
    for new, old in tmpl.get("drop", {}).items():
        if new in out and old in out:
            out.remove(old)
    return out


def template(name, style=None):
    """A hero class's template; a subclass's (TRADES) without the skill it gives up, and with any it learns early."""
    t = class_t(name)
    tr = TRADE.get(style) if trades() and style else None
    if not tr or not (tr.get("lose") or tr.get("early")):
        return t
    kit = [(1 if n == tr.get("early") else lv, n) for lv, n in t["kit"] if n != tr.get("lose")]
    return dict(t, kit=sorted(kit, key=lambda x: x[0]))


def lets_go(name):
    """What a class lets go past CARRY, by LETS_GO; (S4) the Skald's with JEER_FIRST=0 is S1's (SKALD_SWAP)."""
    picks = LETS_GO.get(name, ())
    if name == "Skald" and not D["JEER_FIRST"]:
        picks = tuple(SKALD_SWAP.get(x, x) for x in picks)
    return picks


def carried(name, level, style=None):
    """The skills a hero carries at a level, its Strike first: learned a level at a time, and once it carries CARRY
    beside its Strike, each new one lets one go by LETS_GO and takes its place."""
    tmpl, out = template(name, style), []
    for lv in range(1, level + 1):
        now, before = known(tmpl, lv), known(tmpl, lv - 1)
        out = [n for n in out if n in now]
        for n in now:
            if n in before:
                continue
            if len(out) < 1 + D["CARRY"]:
                out.append(n)
                continue
            five = [x for x in out if x != "Strike"] + [n]
            let = next((x for x in lets_go(name) if x in five), n)
            if let != n:
                out[out.index(let)] = n
    return out


SIG_OF = {"Ranger": "Skyfall"}      # a class whose Signature is not in its template


def hero(name, level):
    style = started(name)
    u = Unit(name, template(name, style), level, 0, K["HERO_BASE"], gear=R0.gear(level), traits=level // K["HERO_TRAIT_EVERY"], hero=True)
    if D["CARRY"]:
        u.kit = [SK[n] for n in carried(name, level, style)]
    if name == "Ranger":
        u.sig = SK["Skyfall"]           # her Signature: one roll, read by each foe
    if name == "Skald":
        u.sig = SK["Anthem"]            # her Signature: each ally's next roll keeps the higher of two, the pool fills
    u.style = style
    tr = TRADE.get(style) if trades() and style else None
    if tr:                              # a subclass gives something up: kit changes, then its numbers (TRADE)
        if "react" in tr:
            u.react = tr["react"]
        if "power" in tr:
            u.cp, u.cp_max, u.cp_uses = None, 0, 0
        u.price = list(tr.get("mods", ()))
        u.mods = list(u.price)
        restat(u)
        u.flips, u.sides = u.flips_max, u.sides_max
    if D["GROWTH"] and name != "Skald":
        G.grow(u, None)
    return u


def started(name):
    """The style a hero starts a run in (D's START), or None."""
    n = int(D["START"].get(name, 0)) if name in STYLE_OF else 0
    return STYLE_OF[name][n - 1] if n else None


def icy(u):
    """Does an Ice Mage stand on the side u fights against?"""
    return any(p.style == "ice" and p.hp > 0 for p in u.opp)


def widen(u):
    """How many faces lower a style's set faces start: its rank less one (RANKS), else none."""
    return u.srank - 1 if D["RANKS"] else 0


def ice_rank(u):
    """The rank of the Ice Mage who stands against u (the highest, if two)."""
    return max([p.srank for p in u.opp if p.style == "ice" and p.hp > 0] or [1])


def crusade_cover(tgt):
    """The Armour a Crusader beside tgt gives it: CRUSADE_COVER, or his subclass's (TRADES), the most of any."""
    return int(param(crusader_by(tgt), "CRUSADE_COVER"))


def crusader_by(tgt):
    """The first Crusader in seat order who stands in tgt's rank, beside it (not tgt itself), or None."""
    return next((p for p in tgt.team if p.style == "crusader" and p.hp > 0 and p is not tgt
                 and in_front(p) == in_front(tgt)), None)


def guarded_by_crusader(tgt):
    """Does a Crusader stand in tgt's rank, beside it (not tgt itself)?"""
    return crusader_by(tgt) is not None


def ice_mage(u):
    """The first Ice Mage in seat order who stands against u (whose ICE_LOSE is read), or None."""
    return next((p for p in u.opp if p.style == "ice" and p.hp > 0), None)


def ally(name, level):
    u = Unit(name, ALLIES[name], level, 0, K["ALLY_BASE"], gear=R0.gear(level), traits=level // K["ALLY_TRAIT_EVERY"])
    u.pack = bool(D["TRICKS"] and D["PACK"] and D["ALLY_PACK"]) and ALLIES[name].get("trick") == "pack"     # the creature's trick, as its passive
    return u


def party_scale(kind):
    """What the enemies grow by (foe's heroes): the heroes, or with SEATS the sum of the seats' weights (SEAT_W)."""
    heroes, allies = PARTIES[kind]
    if not D["SEATS"]:
        return HEROES_IN[kind]
    if len(heroes) == 1:                # a hero alone: the table's own number for this company, if it has one
        lone = D["SEAT_LONE"].get("%s/%s" % (heroes[0], "+".join(sorted(allies))))
        if lone is not None:
            return lone
        if D["SEAT_LONE"]:              # the table is in use and does not name this company: a plain 1, the weight
            return 1.0                  # the Mage's own company has. (The weights below are fitted to parties of
                                        # several heroes: summed for one hero they gave a Ranger alone 0.4 and every run.)
    # an ally of a kind SEAT_W names weighs that; any other, "ally"
    return sum(D["SEAT_W"].get(h, 1.0) for h in heroes) + sum(D["SEAT_W"].get(a, D["SEAT_W"]["ally"]) for a in allies)


def make_party(kind, level, old=None, state=None):
    heroes, allies = PARTIES[kind]
    party = [hero(n, level) for n in heroes] + [ally(n, level) for n in allies]
    if state is not None:               # the run's styles and upgrades first, so that what is carried fits them
        wear(party, state)
    if old:
        for p, o in zip(party, old):
            p.hp = max(1, int(p.max_hp * o.hp / o.max_hp + 0.5)) if o.hp > 0 else 0
            p.sigc, p.flips, p.cp_uses = o.sigc, min(p.flips_max, o.flips), min(p.cp_max, o.cp_uses)
            p.sides, p.vigils = min(p.sides_max, o.sides), min(p.vigils_max, o.vigils)
            p.gold = list(o.gold)
    if D["FRONT_STAND"] and not any(p.rank == "front" for p in party):     # the sturdiest stands in front
        s = max(party, key=lambda p: (p.max_hp, -party.index(p)))
        s.rank = "front"
        s.armour += int(D["FRONT_ARMOUR"])
    return party


def affix(foes, rng, face=None):
    """One elite affix on an enemy of the room that has none: a normal enemy first, then the big one, which never
    splits. Armoured: more health. Swift: SWIFT more on its order roll. Regenerating: heals at the start of its turn
    if nothing hurt it since its last. Vengeful: dying, it hits whoever killed it. Splitting: dying, it leaves two."""
    name = AFFIXES[(face if face is not None else 1 + int(rng.unit() * 5)) - 1]
    free = [f for f in foes if f.affix is None and not f.big] or [f for f in foes if f.affix is None]
    if not free:
        return None
    f = free[rng.pick([1] * len(free))]
    if f.big and name == "splitting":
        name = "armoured"
    f.affix = name
    if name == "armoured":
        f.max_hp = f.hp = int(f.max_hp * D["ARMOURED"] + 0.5)
    return name


def dungeon(st, foes, state, rng):
    """The Dungeon spends its dice: one in a room now and then, all it has left at an act's boss. A die is a d6:
    five faces are the elite affixes, the sixth an ambush (the enemies all act before the party in round 1)."""
    if st["kind"] == "boss":
        n = state["dice"]
    else:
        n = 1 if state["dice"] > 0 and rng.unit() < D["DICE_SPEND"] else 0
    state["dice"] -= n
    ambush, got = False, []
    for _ in range(n):
        face = 1 + int(rng.unit() * 6)
        if face == 6:
            ambush = True
            got.append("ambush")
        else:
            got.append(affix(foes, rng, face) or "nothing")
    return ambush, got


def share(party):
    return sum(p.hp for p in party) / float(sum(p.max_hp for p in party))


def pick_door(a, b, party, state):
    """The simulated player at two doors, by their tells. A shrine when hurt, a treasure when there is room for a
    potion, an elite when the party is whole and can carry the food, a trap when it can afford to lose the check."""
    sh, down = share(party), any(p.hp <= 0 for p in party)

    def want(d):
        if d == "shrine":
            return 3.0 if sh < 0.9 else 1.5
        if d == "treasure":
            return 2.0 if state["potions"] < K["POTIONS_MAX"] else 1.0
        if d == "elite":
            return 2.5 if sh >= 0.75 and not down and state["food"] < D["FOOD_MAX"] else -1.0
        if d == "trap":
            return 1.2 if sh >= 0.6 and not down else 0.5
        return 1.0
    return a if want(a) >= want(b) else b


def rest(party, nxt, state, level, log=None):
    """The simulated player after a stage: camp, breather or on."""
    sh, down = share(party), any(p.hp <= 0 for p in party)
    big = nxt["kind"] != "normal"
    waits = D["LEVEL_AT"] and nxt["level"] > level
    want = down or sh < D["P_CAMP"] or (big and sh < D["P_BIG"]) or (waits and D["P_LEVEL"])
    keep = 0 if big or down or sh < D["P_DIRE"] else int(D["P_KEEP"])
    if want and state["food"] > keep:
        return "camp"
    if D["BREATHER"] and not state["breathed"] and (down or sh < D["P_BREATHE"]):
        return "breather"
    return "on"


# ---- the run's economy (GOLD, DOORS=2; the run lane's spec, items 1 and 3; Claude's call of Dec 17)

def econ_state(party):
    """The run's economy as state keeps it: each hero's purse by seat (allies carry none), each hero's rerolls, the
    doors' pity (a kind's count of deals that did not show it; None once it was shown), and the ledger."""
    return dict(gold={s: 0 for s, p in enumerate(party) if p.hero}, rerolls={},
                pity={k: 0 for k in DOORS2}, ledger=dict(earned=0, potion=0, food=0, reroll=0, pots=0, foods=0,
                                                         rolls=0, used=0))


def econ_copy(state):
    """The economy's state, copied for a checkpoint (a lost fight puts it back with the rest)."""
    if "gold" not in state:
        return {}
    out = dict(gold=dict(state["gold"]), rerolls=dict(state["rerolls"]), pity=dict(state["pity"]),
               ledger=dict(state["ledger"]))
    if "evnext" in state:               # (E2) events: the next fight's words, a door more, a cut, a fourth card
        nx = state["evnext"]
        out.update(evnext=None if nx is None else dict(nx, join=list(nx["join"]), start=list(nx["start"])),
                   evdoors=state["evdoors"], evprice=state["evprice"], evmore=dict(state["evmore"]))
    return out


def purse(state):
    return sum(state["gold"].values())


def give(state, amount):
    """Gold the party gains (E2): split evenly among its heroes, the remainder one each to the first heroes in seat
    order."""
    seats = sorted(state["gold"])
    if not seats:
        return
    each, rest = divmod(int(amount), len(seats))
    for i, s in enumerate(seats):
        state["gold"][s] += each + (1 if i < rest else 0)
    state["ledger"]["earned"] += int(amount)


def take(state, amount):
    """Gold the party loses (E2): paid as spend() pays, the richest purse first, and never more than the purses hold.
    What was taken."""
    amount = min(int(amount), purse(state))
    left = amount
    for s in sorted(state["gold"], key=lambda s: (-state["gold"][s], s)):
        t = min(left, state["gold"][s])
        state["gold"][s] -= t
        left -= t
    state["ledger"]["lost"] = state["ledger"].get("lost", 0) + amount
    return amount


def earn(state, each):
    """A won room's pay: with PAY_SPLIT the party's, split (give); without it, each hero's own (E1)."""
    if D["PAY_SPLIT"]:
        give(state, each)
        return
    for s in state["gold"]:
        state["gold"][s] += each
    state["ledger"]["earned"] += each * len(state["gold"])


def spend(state, price, ware):
    """The simulated player spends the party's gold together: the richest purse pays first (the lower seat on a
    tie), the next richest any rest. False, and nothing paid, when the purses together hold less."""
    if purse(state) < price:
        return False
    left = price
    for s in sorted(state["gold"], key=lambda s: (-state["gold"][s], s)):
        take = min(left, state["gold"][s])
        state["gold"][s] -= take
        left -= take
        if not left:
            break
    state["ledger"][ware] += price
    return True


def wants(state):
    """What the buying rules would buy now with gold enough, as a price: potions up to P_POT_WANT, a food while the
    stock is under P_FOOD_WANT."""
    pots = max(0, min(int(D["P_POT_WANT"]), K["POTIONS_MAX"]) - state["potions"])
    return pots * D["P_POTION"] + (D["P_FOOD"] if state["food"] < D["P_FOOD_WANT"] and state["food"] < D["FOOD_MAX"] else 0)


def trader(party, state, where):
    """The simulated player at the trader (GOLD), in this order: a food if the stock is 0; potions up to P_POT_WANT;
    a food while the stock is under P_FOOD_WANT (one food a visit in all); then, with CARDS and P_REROLL_BUY, a
    reroll for each hero in seat order that holds a card and no reroll; the rest is kept. No draw."""
    got = []
    fed = False
    pf, pp, pr = D["P_FOOD"], D["P_POTION"], D["P_REROLL"]
    if state.get("evprice"):            # (E2) an event's word: this visit's prices cut by a share, rounded
        cut = 1.0 - state["evprice"]
        pf, pp, pr = int(pf * cut + 0.5), int(pp * cut + 0.5), int(pr * cut + 0.5)
        state["evprice"] = 0.0
    if state["food"] == 0 and spend(state, pf, "food"):
        state["food"] += 1
        fed = True
        got.append("food")
    while state["potions"] < min(int(D["P_POT_WANT"]), K["POTIONS_MAX"]) and spend(state, pp, "potion"):
        state["potions"] += 1
        state["bought"] += 1
        state["ledger"]["pots"] += 1
        got.append("potion")
    if not fed and state["food"] < D["P_FOOD_WANT"] and state["food"] < D["FOOD_MAX"] and spend(state, pf, "food"):
        state["food"] += 1
        fed = True
        got.append("food")
    state["ledger"]["foods"] += fed
    if D["CARDS"] and D["P_REROLL_BUY"]:
        for s, p in enumerate(party):
            if (p.hero and not state["rerolls"].get(s) and any(state["cards"].get(s, {}).values())
                    and spend(state, pr, "reroll")):
                state["rerolls"][s] = 1
                state["ledger"]["rolls"] += 1
                got.append("reroll for %s" % p.name)
    NOTE and NOTE("  trader (%s): %s; gold %s" % (where, ", ".join(got) or "nothing",
                                                 " ".join("%s %d" % (party[s].name, g) for s, g in state["gold"].items())))
    return got


def deal_doors(st, state, rng):
    """DOORS=2: the doors before a normal stage, two (three at DOOR_THREE's stages of an act). Draws, door by door:
    its kind, one weighted pick among the kinds not yet on the table (DOOR_W2, the road only with EVENTS, and
    DOOR_PITY for each deal that did not show a kind never shown); then, if it is a fight, its pay, one pick of
    DOOR_PAY_W. An elite pays food and gold and a trap gold if passed, with no draw. Then the pity is counted."""
    pos = (st["stage"] - 1) % 9 + 1
    n = 3 if pos in D["DOOR_THREE"] else 2
    kinds = [k for k in DOORS2 if D["DOOR_W2"][k] > 0 and (k != "road" or D["EVENTS"])]
    if state.get("evdoors"):            # (E2) an event's word: this deal shows a door more
        state["evdoors"] -= 1
        n = min(n + 1, len(kinds))
    pity = state["pity"]
    shown = []
    for _ in range(n):
        left = [k for k in kinds if k not in [d[0] for d in shown]]
        k = left[rng.pick([D["DOOR_W2"][x] + D["DOOR_PITY"] * (pity[x] or 0) for x in left])]
        pay = None
        if k == "fight":
            pays = list(D["DOOR_PAY_W"])
            pay = pays[rng.pick([D["DOOR_PAY_W"][x] for x in pays])]
        elif k == "elite":
            pay = "food+gold"
        elif k == "trap":
            pay = "gold"
        shown.append((k, pay))
    on = [d[0] for d in shown]
    for k in kinds:
        if k in on:
            pity[k] = None
        elif pity[k] is not None:
            pity[k] += 1
    return shown


def trap_pass():
    """The chance a trap's check passes: d20 + BONUS against TRAP_DC."""
    return max(0, min(20, 21 - int(D["TRAP_DC"] - D["BONUS"]))) / 20.0


def door_worth(door, party, state, tally=None):
    """The simulated player's worth of a door (DOORS=2). Gold is worth what it can still buy: 0.6 while the purses
    hold less than wants() costs, 0.1 when they hold enough, nothing without GOLD. A fight: 1 and its pay (gold as
    above; a food 1.0 under P_FOOD_WANT, 0.3 under FOOD_MAX; a potion 0.8 under P_POT_WANT, 0.2 under POTIONS_MAX). An
    elite: today's rule (2.5 when the party is at 75% or more, nobody down and room for the food; else -1). A shrine:
    1 + 4 x the share of health missing. A trap: 1 + its pass chance x gold - its fail chance x 1.5 (0.4 when the
    party is at 60% or more and nobody down). A trader: 1.8 when the purses cover a ware it wants, else 0.5. The
    road: 1; with EVENTS (E2), 1 and the mean, over the events not yet met this run, of the worth of the answer the
    simulated player would take (ev_plan; it cannot know which event waits)."""
    kind, pay = door
    sh, down = share(party), any(p.hp <= 0 for p in party)
    gold = (0.6 if purse(state) < wants(state) else 0.1) if D["GOLD"] else 0.0
    if kind == "fight":
        if pay == "gold":
            return 1.0 + gold
        if pay == "food":
            return 1.0 + (1.0 if state["food"] < D["P_FOOD_WANT"] else 0.3 if state["food"] < D["FOOD_MAX"] else 0.0)
        return 1.0 + (0.8 if state["potions"] < D["P_POT_WANT"] else 0.2 if state["potions"] < K["POTIONS_MAX"] else 0.0)
    if kind == "elite":
        return 2.5 if sh >= 0.75 and not down and state["food"] < D["FOOD_MAX"] else -1.0
    if kind == "shrine":
        return 1.0 + 4.0 * (1.0 - sh)
    if kind == "trap":
        p = trap_pass()
        return 1.0 + p * gold - (1.0 - p) * (0.4 if sh >= 0.6 and not down else 1.5)
    if kind == "trader":
        cheapest = min(D["P_POTION"] if state["potions"] < D["P_POT_WANT"] else 1e9,
                       D["P_FOOD"] if state["food"] < D["P_FOOD_WANT"] else 1e9)
        return 1.8 if D["GOLD"] and purse(state) >= cheapest else 0.5
    if kind == "road" and D["EVENTS"] and "evnext" in state:
        met = {m["id"] for m in (tally or {}).get("events", [])}
        left = [e for e in EVENT_DATA["events"] if e["id"] not in met]
        if left:
            return 1.0 + sum(max(ev_plan(a, party, state)[0] for a in e["answers"] if ev_can(a, state))
                             for e in left) / len(left)
    return 1.0


def room(door, party, state, rng, tally, recent=None, stage=0):
    """DOORS=2: a room with no fight. A trap: today's check (one d20); failed, it hurts each standing member TRAP_HURT
    of its health (never under 1); passed, it pays PAY_TRAP (with GOLD; split by PAY_SPLIT). A shrine: SHRINE2_HEAL of each
    standing member's health back. A trader: the trader (with GOLD). The road: nothing yet (EVENTS)."""
    if door == "trap":
        passed = d20(rng) + D["BONUS"] >= D["TRAP_DC"]
        if passed:
            if D["GOLD"]:
                earn(state, int(D["PAY_TRAP"]))
        else:
            for u in party:
                if u.hp > 0:
                    u.hp = max(1, u.hp - int(D["TRAP_HURT"] * u.max_hp + 0.5))
        tally["trap_pass"] = tally.get("trap_pass", 0) + passed
        NOTE and NOTE("  trap: %s" % ("passed" if passed else "failed"))
    elif door == "shrine":
        for p in party:
            if p.hp > 0:
                p.hp = min(p.max_hp, p.hp + int(D["SHRINE2_HEAL"] * p.max_hp + 0.5))
    elif door == "trader" and D["GOLD"]:
        trader(party, state, "road")
    elif door == "road" and D["EVENTS"]:
        road(party, state, rng, tally, recent, stage)


def pick_door2(shown, party, state, tally=None):
    """The door of greatest worth; the first shown on a tie."""
    ws = [door_worth(d, party, state, tally) for d in shown]
    return ws.index(max(ws))


# ---- events on the road (EVENTS=1 with DOORS=2; E2, Dec 17: the run lane's spec, item 2; Claude's call)

_EV_FIELDS = {"gold": ("n",), "food": ("n",), "potion": ("n",), "heal": ("share", "who"), "hurt": ("share", "who"),
              "mana": ("share", "who"), "flip": ("n", "who"), "dice": ("n",), "ambush": (), "elite": (), "join": ("name",),
              "doors": ("n",), "edge": ("who",), "status": ("s", "who"), "reroll": ("who",), "fourth": ("who",),
              "price": ("share",), "no_breather": (), "pay_or": ("n", "else")}


def event_errors(data):
    """Everything in the event file the model cannot play: an unknown word or field, a creature, a status, a fit; an
    event without two or three answers, or without one answer that has no roll; a check without its four outcomes or
    whose miss costs nothing; a line longer than EV_LINE; and a class (of six) or an ally kind that fits fewer than
    three events."""
    err = []
    classes = tuple(HEROES) + ("Ranger", "Skald")
    known = set(classes) | set(ALLIES) | set(STYLE_NAME) | {"any"}
    fit_n = {n: 0 for n in classes + tuple(ALLIES)}
    ids = set()

    def words_ok(at, ws):
        if not isinstance(ws, list):
            err.append("%s: not a list" % at)
            return
        for w in ws:
            d = w.get("do")
            if d not in EV_WORDS:
                err.append("%s: word %r" % (at, d))
                continue
            if set(w) - {"do"} != set(_EV_FIELDS[d]):
                err.append("%s: %s takes %s" % (at, d, ", ".join(_EV_FIELDS[d]) or "nothing"))
                continue
            if "who" in w and w["who"] not in EV_WHO:
                err.append("%s: who %r" % (at, w["who"]))
            if "n" in w and (not isinstance(w["n"], int) or isinstance(w["n"], bool) or w["n"] == 0):
                err.append("%s: %s n %r" % (at, d, w["n"]))
            if "share" in w and not (isinstance(w["share"], (int, float)) and 0 < abs(w["share"]) <= 1):
                err.append("%s: %s share %r" % (at, d, w["share"]))
            if d in ("heal", "hurt", "price") and w["share"] < 0:
                err.append("%s: %s share below 0" % (at, d))
            if d in ("doors", "flip", "pay_or") and w["n"] < 0:
                err.append("%s: %s n below 0" % (at, d))
            if d == "status" and w["s"] not in ("chill", "stagger"):
                err.append("%s: status %r" % (at, w["s"]))
            if d == "join" and w["name"] not in ENEMIES:
                err.append("%s: creature %r" % (at, w["name"]))
            if d == "pay_or":
                words_ok(at + " else", w["else"])
    for e in data["events"]:
        at = e.get("id")
        if not isinstance(at, str) or at in ids:
            err.append("event %r: id" % at)
        ids.add(at)
        for k in ("name", "speaker"):
            if not isinstance(e.get(k), str) or not e[k]:
                err.append("%s: %s" % (at, k))
        text = e.get("text")
        if not isinstance(text, list) or not 1 <= len(text) <= 2 or any(
                not isinstance(t, str) or not t or len(t) > EV_LINE for t in text):
            err.append("%s: text is one or two lines of at most %d characters" % (at, EV_LINE))
        ans = e.get("answers", [])
        if not 2 <= len(ans) <= 3:
            err.append("%s: two or three answers" % at)
        if len({a.get("id") for a in ans}) != len(ans):
            err.append("%s: answer ids" % at)
        if not any("check" not in a for a in ans):
            err.append("%s: no answer without a roll" % at)
        fits = set()
        for a in ans:
            aa = "%s/%s" % (at, a.get("id"))
            if not isinstance(a.get("text"), str) or not a["text"]:
                err.append("%s: text" % aa)
            for k in ("pay", "hold"):
                for x, v in a.get(k, {}).items():
                    if x not in ("gold", "food") or not isinstance(v, int) or v <= 0:
                        err.append("%s: %s %r" % (aa, k, x))
            if set(a) - {"id", "text", "pay", "hold", "do", "check"} - set(DEG):
                err.append("%s: fields" % aa)
            if "check" in a:
                c = a["check"]
                if c.get("opposed") is True:
                    if "dc" in c:
                        err.append("%s: an opposed roll has no DC" % aa)
                elif not isinstance(c.get("dc"), int) or not 5 <= c["dc"] <= 30:
                    err.append("%s: dc" % aa)
                if set(c) - {"dc", "opposed", "fits"}:
                    err.append("%s: check's fields" % aa)
                for f in c.get("fits", []):
                    if f not in known:
                        err.append("%s: fits %r" % (aa, f))
                fits |= set(c.get("fits", []))
                if "do" in a:
                    err.append("%s: a check has outcomes, not do" % aa)
                for g in DEG:
                    if g not in a:
                        err.append("%s: no %s" % (aa, g))
                    else:
                        words_ok("%s %s" % (aa, g), a[g])
                if not a.get("miss"):
                    err.append("%s: a miss must cost something" % aa)
            else:
                if any(g in a for g in DEG) or "do" not in a:
                    err.append("%s: an answer with no roll has do and no outcomes" % aa)
                else:
                    words_ok(aa, a["do"])
        for n in fit_n:
            fit_n[n] += n in fits
    for n, c in fit_n.items():
        if c < 3 and data["events"]:
            err.append("%s fits %d events (three at least)" % (n, c))
    return err


def ev_state():
    """What events keep in the run's state: the next fight's words (an ambush, elites, creatures that join, what each
    seat starts it with), deals with a door more, the next trader's cut, and the seats owed a fourth card."""
    return dict(evnext=None, evdoors=0, evprice=0.0, evmore={})


def ev_next(state):
    if state["evnext"] is None:
        state["evnext"] = dict(ambush=0, elite=0, join=[], start=[])
    return state["evnext"]


def ev_fits(u, fits):
    """A member fits a check by its class, its style or its ally kind, never a stat; "any" fits everyone."""
    return "any" in fits or u.name in fits or (u.style is not None and u.style in fits)


def ev_roller(party, fits):
    """The simulated player's roller: a standing member who fits, else any standing member; the best crit face
    (crit_from, lowest), then the lower seat."""
    up = [s for s, u in enumerate(party) if u.hp > 0]
    pool = [s for s in up if ev_fits(party[s], fits)] or up
    return min(pool, key=lambda s: (crit_from(party[s]), s))


def ev_helper(party, roller):
    """The member who may help: the standing member other than the roller with the greatest share of health (the
    lower seat on a tie), as the one best able to share a failure's cost. None when nobody else stands."""
    up = [s for s, u in enumerate(party) if u.hp > 0 and s != roller]
    return max(up, key=lambda s: (party[s].hp / float(party[s].max_hp), -s)) if up else None


def check_degree(dice, small, need, frm, flip):
    """An event's check read as a blow is (degree(); never a spell): the die as it lies is the higher of the dice; small
    is the help die (0: none); need is the DC less BONUS. flip: the roller has a flip, and turns one die over (a face f
    becomes 21 - f) when that lifts a miss or a graze; of the dice, the one whose flip lifts it most, the first on a tie.
    (degree, the index of the die flipped or None)."""
    k = max(dice)
    deg = degree(k, k + small, need, False, frm)
    if not flip or deg > GRAZE:
        return deg, None
    best = None
    for i in range(len(dice)):
        alt = list(dice)
        alt[i] = 21 - alt[i]
        k2 = max(alt)
        d2 = degree(k2, k2 + small, need, False, frm)
        if d2 > deg and (best is None or d2 > best[0]):
            best = (d2, i)
    return best if best else (deg, None)


def check_chances(need, two, helped, frm=20, flip=False):
    """The odds of an event's check, counted face by face: a crit, a hit, a graze, a miss. two: the roller fits and
    keeps the higher of two d20; helped: a HELP_DIE is added; flip: as check_degree."""
    key = ("check", need, two, helped, frm, flip, D["HELP_DIE"])
    if key not in _CH:
        faces = range(1, 21)
        rolls = [(a, b) for a in faces for b in faces] if two else [(a,) for a in faces]
        smalls = range(1, int(D["HELP_DIE"]) + 1) if helped else (0,)
        n = [0, 0, 0, 0]
        for dice in rolls:
            for s in smalls:
                n[check_degree(dice, s, need, frm, flip)[0]] += 1
        tot = float(len(rolls) * len(smalls))
        _CH[key] = (n[CRIT] / tot, n[HIT] / tot, n[GRAZE] / tot, n[MISS] / tot)
    return _CH[key]


def opposed_chances(two, helped, frm=20, flip=False):
    """An opposed roll's odds: the other side's d20 sets the number (its d20 + BONUS against the roller's), so the
    roller needs the face it showed, each of the twenty alike."""
    cs = [check_chances(t, two, helped, frm, flip) for t in range(1, 21)]
    return tuple(sum(c[i] for c in cs) / 20.0 for i in range(4))


def ev_can(a, state):
    """An answer the party may take: what it pays and what it must hold, it holds (gold only with GOLD)."""
    for k in ("pay", "hold"):
        for x, v in a.get(k, {}).items():
            if x == "gold" and not (D["GOLD"] and purse(state) >= v):
                return False
            if x == "food" and state["food"] < v:
                return False
    return True


def ev_worth(words, party, state, seat=None, helper=None):
    """The simulated player's worth of a list of words, in door_worth's units. Gold: 0.05 a gold while the purses hold
    less than wants() costs, 0.01 when they hold enough (a fight's 12 is 0.6 or 0.1, as at the doors), nothing without
    GOLD; a loss the same, as far as the purses go. A food: 1.0 under P_FOOD_WANT, 0.3 under FOOD_MAX (a food lost:
    -1.0 or -0.3). A potion: 0.8 under P_POT_WANT, 0.2 under POTIONS_MAX. Health healed: 4 x what it mends of each
    member's missing share, over the party's size (the shrine's 4). Health hurt: the trap's price, (0.4 when the party
    is at 60% or more and nobody is down, else 1.5) for each 0.15 of a member's health, over the party's size. Mana at
    the next start: 0.5 x the share, over the party's size. A flip: 0.15 a hero. The Dungeon's die: -0.4 (one taken
    away: 0.4, as far as it holds). An ambush -0.5, an elite -0.6, a creature that joins -0.5. A door more: 0.15 a deal.
    Two dice on the first blow: 0.3 for each hero, 0.1 for the roller alone. A status at the start: -0.4 on everyone,
    -0.15 on one. A reroll 0.05 a hero and a fourth card 0.3 (with CARDS). A cut at the trader: the share x 1.0 (0.3
    when the purses hold enough). No breather: -0.3 while one is still to take. Pay or else: the gold if the purses
    hold it, else the rest. A roller's cost (hurt, mana lost, a status) counts again for the helper when helper is given."""
    v = 0.0
    sh, down = share(party), any(p.hp <= 0 for p in party)
    up = [p for p in party if p.hp > 0]
    n = float(len(party))
    rate = (0.05 if purse(state) < wants(state) else 0.01) if D["GOLD"] else 0.0
    food, pots = state["food"], state["potions"]
    for w in words:
        d = w["do"]
        if w.get("who") == "each":
            tgt = up
        elif seat is None:
            tgt = []
        else:
            tgt = [party[seat]] + ([party[helper]] if helper is not None and d in EV_COSTS and (
                d != "mana" or w["share"] < 0) else [])
            tgt = [u for u in tgt if u.hp > 0]
        if d == "gold":
            v += rate * (w["n"] if w["n"] > 0 else -min(-w["n"], purse(state)))
        elif d == "food":
            for _ in range(abs(w["n"])):
                if w["n"] > 0:
                    v += 1.0 if food < D["P_FOOD_WANT"] else 0.3 if food < D["FOOD_MAX"] else 0.0
                    food += 1
                elif food > 0:
                    food -= 1
                    v -= 1.0 if food < D["P_FOOD_WANT"] else 0.3
        elif d == "potion":
            for _ in range(w["n"]):
                v += 0.8 if pots < D["P_POT_WANT"] else 0.2 if pots < K["POTIONS_MAX"] else 0.0
                pots += 1
        elif d == "heal":
            v += 4.0 * sum(min(w["share"], 1.0 - u.hp / float(u.max_hp)) for u in tgt) / n
        elif d == "hurt":
            v -= (w["share"] / 0.15) * (0.4 if sh >= 0.6 and not down else 1.5) * len(tgt) / n
        elif d == "mana":
            v += 0.5 * w["share"] * len(tgt) / n
        elif d == "flip":
            v += 0.15 * w["n"] * sum(1 for u in tgt if u.hero)
        elif d == "dice":
            v += -0.4 * w["n"] if w["n"] > 0 else 0.4 * min(-w["n"], state["dice"])
        elif d == "ambush":
            v -= 0.5
        elif d == "elite":
            v -= 0.6
        elif d == "join":
            v -= 0.5
        elif d == "doors":
            v += 0.15 * w["n"]
        elif d == "edge":
            v += 0.3 if w["who"] == "each" else 0.1
        elif d == "status":
            v -= 0.4 if w["who"] == "each" else 0.15 * len(tgt)
        elif d == "reroll":
            v += 0.05 * sum(1 for u in tgt if u.hero) if D["CARDS"] else 0.0
        elif d == "fourth":
            v += 0.3 if D["CARDS"] else 0.0
        elif d == "price":
            v += w["share"] * (1.0 if purse(state) < wants(state) else 0.3) if D["GOLD"] else 0.0
        elif d == "no_breather":
            v -= 0.3 if D["BREATHER"] and not state["breathed"] else 0.0
        elif d == "pay_or":
            v += -rate * w["n"] if D["GOLD"] and purse(state) >= w["n"] else ev_worth(w["else"], party, state, seat, helper)
    return v


def ev_plan(a, party, state):
    """The simulated player's reading of an answer: (worth, roller, helper). With no roll, its words' worth. With a
    check: the roller (ev_roller), and the sum over the four degrees of each one's chance times its words' worth, with
    and without the helper's die (the helper sharing the roller's costs on a graze and a miss); it takes the help when
    that is worth more. What the answer pays counts as gold or food lost."""
    pay = ev_worth([{"do": x, "n": -v} for x, v in a.get("pay", {}).items()], party, state)
    if "check" not in a:
        return pay + ev_worth(a["do"], party, state), None, None
    c = a["check"]
    r = ev_roller(party, c.get("fits", []))
    h = ev_helper(party, r)
    two = ev_fits(party[r], c.get("fits", []))
    frm = crit_from(party[r])
    flip = party[r].hero and party[r].flips > 0
    best = None
    for helper in ((None, h) if h is not None else (None,)):
        ch = (opposed_chances(two, helper is not None, frm, flip) if c.get("opposed")
              else check_chances(c["dc"] - D["BONUS"], two, helper is not None, frm, flip))
        w = sum(p * ev_worth(a[g], party, state, r, helper if g in ("graze", "miss") else None)
                for p, g in zip(ch, ("crit", "hit", "graze", "miss")))
        if best is None or w > best[0]:
            best = (w, r, helper)
    return (pay + best[0],) + best[1:]


def ev_word(w, party, state, seat, helper, tally):
    """One word of an outcome, done. The next fight's words wait in state's evnext; the rest happen at once."""
    d = w["do"]
    up = [s for s, u in enumerate(party) if u.hp > 0]
    if w.get("who") == "each":
        seats = up
    else:
        seats = [s for s in [seat] + ([helper] if helper is not None and d in EV_COSTS and (
            d != "mana" or w["share"] < 0) else []) if s is not None and party[s].hp > 0]
    if d == "gold":
        if D["GOLD"]:
            if w["n"] > 0:
                give(state, w["n"])
            else:
                take(state, -w["n"])
    elif d == "food":
        if w["n"] > 0:
            got = min(D["FOOD_MAX"], state["food"] + w["n"]) - state["food"]
            state["food"] += got
            tally["food"] += got
        else:
            state["food"] = max(0, state["food"] + w["n"])
    elif d == "potion":
        state["potions"] = min(K["POTIONS_MAX"], state["potions"] + w["n"])
    elif d == "heal":
        for s in seats:
            u = party[s]
            u.hp = min(u.max_hp, u.hp + int(w["share"] * u.max_hp + 0.5))
    elif d == "hurt":
        for s in seats:
            u = party[s]
            u.hp = max(1, u.hp - int(w["share"] * u.max_hp + 0.5))
    elif d == "flip":
        for s in seats:
            if party[s].hero:
                party[s].flips += w["n"]
    elif d == "dice":
        state["dice"] = max(0, state["dice"] + w["n"])
    elif d in ("ambush", "elite"):
        ev_next(state)[d] += 1
    elif d == "join":
        ev_next(state)["join"].append(w["name"])
    elif d == "doors":
        state["evdoors"] += w["n"]
    elif d in ("mana", "edge", "status"):
        for s in seats:
            if d != "edge" or party[s].hero or w["who"] == "roller":
                ev_next(state)["start"].append((d, s, w["share"] if d == "mana" else w.get("s")))
    elif d == "reroll":
        for s in seats:
            if party[s].hero:
                state["rerolls"][s] = state["rerolls"].get(s, 0) + 1
    elif d == "fourth":
        for s in seats:
            if party[s].hero:
                state["evmore"][s] = 1
    elif d == "price":
        state["evprice"] = max(state["evprice"], w["share"])
    elif d == "no_breather":
        state["breathed"] = True
    elif d == "pay_or":
        if D["GOLD"] and purse(state) >= w["n"]:
            take(state, w["n"])
        else:
            for x in w["else"]:
                ev_word(x, party, state, seat, helper, tally)


def ev_says(words):
    """An outcome in plain words, for the log and the ribbon's line."""
    out = []
    for w in words:
        d, who = w["do"], " each" if w.get("who") == "each" else " (the roller)" if w.get("who") else ""
        out.append({"gold": lambda: "%+d gold" % w["n"], "food": lambda: "%+d food" % w["n"],
                    "potion": lambda: "%+d potion" % w["n"], "heal": lambda: "%d%% health%s" % (round(100 * w["share"]), who),
                    "hurt": lambda: "-%d%% health%s" % (round(100 * w["share"]), who),
                    "mana": lambda: "%+d%% mana next fight%s" % (round(100 * w["share"]), who),
                    "flip": lambda: "%+d flip%s" % (w["n"], who), "dice": lambda: "Dungeon %+d die" % w["n"],
                    "ambush": lambda: "an ambush next fight", "elite": lambda: "an elite next fight",
                    "join": lambda: "a %s joins the next fight" % w["name"], "doors": lambda: "a door more %d times" % w["n"],
                    "edge": lambda: "two dice on the first blow%s" % who,
                    "status": lambda: "%s next fight%s" % ("Chilled" if w["s"] == "chill" else "Staggered", who),
                    "reroll": lambda: "a reroll of the next offer%s" % who,
                    "fourth": lambda: "a fourth card at the next offer%s" % who,
                    "price": lambda: "the next trader %d%% off" % round(100 * w["share"]),
                    "no_breather": lambda: "no breather until camp",
                    "pay_or": lambda: "pay %d gold, or %s" % (w["n"], ev_says(w["else"]))}[d]())
    return ", ".join(out) or "nothing"


def ev_start(party, start, log=None):
    """The words an event left for the next fight's start, after every unit's reset: mana gained or lost (a share of
    its most), two dice on its first roll (as Anthem's: spent by the roll it sits on), a status (a Chill of
    EV_STATUS_TURNS turns, or a Stagger). A fallen member takes none."""
    for d, s, x in start:
        u = party[s]
        if u.hp <= 0:
            continue
        if d == "mana":
            u.mana = max(0.0, min(u.max_mana, u.mana + x * u.max_mana))
        elif d == "edge":
            u.anthem = True
        elif d == "shield":                 # (BASE) a meal's: it stands till it is used up
            u.shield, u.shield_t = max(u.shield, float(x)), 99
        elif x == "chill":
            u.chill = max(u.chill, int(D["EV_STATUS_TURNS"]))
        elif u.steady == 0:
            u.stag = True
        log and log("  %s starts with %s" % (u.name, "%+d%% mana" % round(100 * x) if d == "mana" else "a shield of %d" % x if d == "shield" else
                                             "two dice on its first roll" if d == "edge" else "a " + x))


def road(party, state, rng, tally, recent=None, stage=0):
    """The road (EVENTS=1): an event. Draws, in this order: the event, one weighted pick among those not yet met this
    run (each 1, or EV_RECENT if recent holds it); no draw for the answer, the roller or the helper (ev_plan); then
    ev_play's. The simulated player takes the answer of greatest worth among those it can take, the first on a tie."""
    met = tally.setdefault("events", [])
    left = [e for e in EVENT_DATA["events"] if e["id"] not in {m["id"] for m in met}]
    if not left:
        NOTE and NOTE("  the road: empty (every event met)")
        return None
    e = left[rng.pick([D["EV_RECENT"] if recent and e["id"] in recent else 1.0 for e in left])]
    offered = [a for a in e["answers"] if ev_can(a, state)]
    plans = [ev_plan(a, party, state) for a in offered]
    k = max(range(len(plans)), key=lambda i: (plans[i][0], -i))
    rec = ev_play(e, offered[k], plans[k][1], plans[k][2], party, state, rng, tally, stage)
    rec.update(worth=[round(p[0], 3) for p in plans], offered=[x["id"] for x in offered])
    met.append(rec)
    return rec


def ev_play(e, a, r, h, party, state, rng, tally, stage=0):
    """An answer taken: what it pays, then, with no roll, its words; with a check rolled by seat r and helped by seat h
    (None: nobody), the draws in this order: for an opposed roll, the other side's d20; the roller's d20; a second
    d20 if the roller fits; the helper's die (1 + int(unit x HELP_DIE)). A flip draws nothing. Then the degree's words,
    a roller's costs landing on the helper too on a graze or a miss; they draw nothing (an elite's affix is drawn at
    the fight). The record of what it did."""
    before = (purse(state) if "gold" in state else 0, state["food"], state["potions"], share(party), state["dice"])
    for x, v in a.get("pay", {}).items():
        if x == "gold":
            take(state, v)
        else:
            state["food"] -= v
    rec = dict(id=e["id"], ans=a["id"], deg=None, stage=stage, roller=None, helper=None, flipped=False)
    if "check" not in a:
        for x in a["do"]:
            ev_word(x, party, state, None, None, tally)
        NOTE and NOTE("  the road: %s; %s -> %s" % (e["name"], a["text"], ev_says(a["do"])))
    else:
        c = a["check"]
        two = ev_fits(party[r], c.get("fits", []))
        their = d20(rng) if c.get("opposed") else None
        dice = [d20(rng)] + ([d20(rng)] if two else [])
        small = 1 + int(rng.unit() * D["HELP_DIE"]) if h is not None else 0
        need = their if their is not None else c["dc"] - D["BONUS"]
        u = party[r]
        deg, fl = check_degree(dice, small, need, crit_from(u), u.hero and u.flips > 0)
        if fl is not None:
            u.flips -= 1
        for x in a[DEG[deg]]:
            ev_word(x, party, state, r, h if deg <= GRAZE else None, tally)
        rec.update(deg=DEG[deg], roller=u.name, helper=party[h].name if h is not None else None, flipped=fl is not None)
        NOTE and NOTE("  the road: %s; %s: %s rolls %s%s%s against %s: %s -> %s" % (
            e["name"], a["text"], u.name, "/".join(str(x) for x in dice), " +%d (%s helps)" % (small, party[h].name)
            if h is not None else "", ", flips a %d" % dice[fl] if fl is not None else "",
            "their %d" % their if their is not None else "DC %d" % c["dc"], DEG[deg], ev_says(a[DEG[deg]])))
    rec.update(gold=(purse(state) if "gold" in state else 0) - before[0], food=state["food"] - before[1],
               pots=state["potions"] - before[2], hp=(before[3], share(party)), dice=state["dice"] - before[4])
    return rec


def wear(party, state):
    """Each hero in the style the run holds for its seat (state's styles), or none."""
    styles = dict(state.get("styles", ()))
    ranks = state.get("ranks", {})
    ups = state.get("ups", {})
    for seat, p in enumerate(party):
        if p.hero:
            p.style = styles.get(seat)
            p.srank = ranks.get(seat, 1)
            if D["GROWTH"]:
                G.grow(p, state.get("grown", {}).get(seat))
            elif D["CARDS"]:                  # the cards: the price stays paid across a level-up (CARDS only)
                p.cards = dict(state.get("cards", {}).get(seat, {}))
                p.evos = list(state.get("evos", {}).get(seat, []))
                p.mods = list(p.price) + card_mods(p)
                restat(p)
                p.cp_max = int(param(p, "POWER_USES")) if p.cp else 0
                evolve_kit(p)
            elif D["UPGRADES"]:
                p.ups = dict(ups.get(seat, {}))
                # As the model has played it since Dec 13: a level-up under UPGRADES gives a subclass back the flips
                # and the class power's uses its price took (the Seer's flips; the Warden's and the Juggernaut's
                # uses, unused with no power). Kept so the proposal plays draw for draw; see the M1 report.
                p.mods = [m for m in p.price if m["key"] != "flips"] + up_mods(p)
                restat(p)
                p.cp_max = int(param(p, "POWER_USES")) if p.cp or p.base_cp else 0


def take_styles(party, state, deeds, tally, stage, log=None):
    """After a won fight from STYLE_FROM: a hero with no style yet whose class has a style whose deed was done in it
    changes into that style (the first of its class's two, if both); once a run."""
    styles = dict(state["styles"])
    for seat, p in enumerate(party):
        if not p.hero or seat in styles or p.name not in STYLE_OF:
            continue
        for st in STYLE_OF[p.name]:
            if st in deeds:
                state["styles"] = state["styles"] + ((seat, st),)
                p.style = st
                tally["styles"][st] += 1
                tally["style_at"].append(stage)
                log and log("%s becomes a %s at stage %d" % (p.name, STYLE_NAME[st], stage))
                break


def of_use(p, key, names):
    """Is a modifier on this key of any use to this hero, with these skills on its bar?"""
    if "@" in key:
        sel = key.split("@", 1)[1]
        if sel == "all":
            return True
        kind, _, val = sel.partition(":")
        if kind == "element":
            return any(SK[n]["element"] == val for n in names)
        if kind == "kind" and val:
            return any(SK[n]["kind"] == val for n in names)
        if kind == "kw" and val:
            return any(SK[n]["kw"] == val for n in names)
        if kind == "target" and val:
            return any(SK[n]["kind"] == "attack" and SK[n]["target"] == val for n in names)
        return sel in names
    what, val = OWNER.get(key, (None, None))
    if what == "shooter":
        return shoots(p)
    if what == "react":
        return p.react == val
    if what == "power":
        return p.cp is not None if val is None else p.cp == val
    if what == "kind":
        return any(SK[n]["kind"] == val for n in names)
    if what == "kinds":
        return any(SK[n]["kind"] in val for n in names)
    return True                         # mana, flips, less damage taken, a style's number


def fits(p, e, names):
    """Is an upgrade any use to this hero, with these skills on its bar? One of its modifiers is."""
    return any(of_use(p, m["key"], names) for m in e["mods"])


def pick_ups(party, state, frm, to, rng):
    """UPGRADES: at each even level past frm up to to, each hero is offered three of its class's upgrades (below their
    last rank, of use to it at that level), each twice as likely if its tag is one the hero holds or its subclass's,
    and takes the first of UP_PICK's order among them (the simulated player's pick). With CARDS: the cards' offer; with
    GROWTH: the second version's."""
    if D["GROWTH"]:
        for lv in range(frm + 1, to + 1):
            if lv % 2 == 0:
                for seat, p in enumerate(party):
                    if p.hero and p.grown is not None:
                        G.offer(p, seat, lv, state, rng)
        return
    if D["CARDS"]:
        for lv in range(frm + 1, to + 1):
            if lv % 2 == 0:
                for seat, p in enumerate(party):
                    if p.hero:
                        offer_cards(p, seat, lv, state, rng)
        return
    if not D["UPGRADES"]:
        return
    for lv in range(frm + 1, to + 1):
        if lv % 2:
            continue
        for seat, p in enumerate(party):
            if not p.hero or p.name not in UPS:
                continue
            got = state["ups"].setdefault(seat, {})
            names = carried(p.name, lv, p.style)
            pool = [(n, tag) for n, tag, e in UPS[p.name] if got.get(n, 0) < e.get("cap", 3) and fits(p, e, names)]
            held = {UP_TAG[n] for n, r in got.items() if r} | ({SUB_TAG[p.style]} if p.style in SUB_TAG else set())
            offer = []
            while pool and len(offer) < 3:
                i = rng.pick([2 if tag in held else 1 for n, tag in pool])
                offer.append(pool.pop(i)[0])
            take = next((n for n in UP_PICK[p.name] if n in offer), None)
            if take:
                got[take] = got.get(take, 0) + 1


# ---- the cards' offer and the simulated player's pick (docs/prompts.md "The offer, exactly")
NOTE = None                             # a callable for the run log's lines (tools/run_log_d20.py sets print)


def _burns(p, names):
    return any(SK[n]["kw"] == "burn" for n in names) or p.style == "fire"


def _status_use(p, st, names):
    if st == "burn":
        return _burns(p, names)
    if st == "chill":
        return any(SK[n]["kw"] == "chill" for n in names) or p.style == "ice"
    return any(SK[n]["kw"] == st for n in names)


def row_use(p, row, names):
    """Is a paint row of any use to this hero, with these skills on its bar?"""
    cond = row.get("if", {})
    attacks = [n for n in names if SK[n]["kind"] == "attack"]
    if "skill" in cond and not any(n in names for n in cond["skill"]):
        return False
    if "reach" in cond and not any({"melee": "blade"}.get(reach(p, SK[n]), reach(p, SK[n])) == cond["reach"] for n in attacks):
        return False
    if "element" in cond and not any(SK[n]["element"] == cond["element"] for n in attacks):
        return False
    if "target" in cond and not any(SK[n]["target"] == cond["target"] for n in attacks):
        return False
    for st in _listed(cond.get("tgt_status", [])) + _listed(cond.get("att_status", [])):
        if not _status_use(p, st, names):
            return False
    if (cond.get("afterglow") or any(d["verb"] == "afterglow" for d in row["do"])) and p.react != "Afterglow":
        return False
    if cond.get("covered") and p.react != "Step In":
        return False
    if cond.get("follow") and p.react != "Follow Shot":     # (C5) the Ranger's: her reaction, her Quarry, her die
        return False
    if cond.get("tgt_quarry") and not any(SK[n]["kind"] == "mark" for n in names):
        return False
    if any(d["verb"] == "edge" for d in row["do"]) and not shoots(p):
        return False
    if any(d["verb"] == "tick" for d in row["do"]) and not _burns(p, names):
        return False
    return True


def card_fits(p, card, names):
    """Is a card any use to this hero: one of its modifiers (of_use) or one of its rows (row_use). A card of flips
    alone is of no use to a hero whose price sets its flips to 0 (the Seer)."""
    if card["mods"] and all(m["key"] in FLIP_KEYS for m in card["mods"]) and any(
            m["key"] == "flips" and "set" in m for m in p.price):
        return False
    return any(of_use(p, m["key"], names) for m in card["mods"]) or any(row_use(p, r, names) for r in card["paints"])


def builds_on_nothing(slots, got, tags):
    """The simulated player's reading of an offer for a reroll (GOLD): the hero holds a card, and no slot is a rank
    more of one it holds, a knot, or of a tag it holds."""
    return bool(any(got.values())) and bool(slots) and not any(
        got.get(c["id"]) or c["kind"] == "knot" or c["tag"] in tags for c in slots)


def offer_cards(p, seat, lv, state, rng):
    """One hero's offer at an even level, and the simulated player's pick. Draws, in this order: (2) if it holds an
    up under its cap, one unit against UP_LEAN, and if under it one pick among those; (3) if a knot may be taken,
    one unit against KNOT_START + KNOT_STEP x the offers since that showed none, and if under it one pick among the
    knots; (4) one weighted pick for each open slot; (5) if every slot is a rank-up and a new up is left, one pick
    among the new; then the pick, one weighted draw. No slot: a potion, and no draw. With GOLD, a hero holding a
    reroll whose offer builds on nothing (builds_on_nothing) spends it: (2) to (5) are drawn again, the knot's wait put
    back as it stood, and the pick is made from the second offer."""
    got = state["cards"].setdefault(seat, {})
    names = carried(p.name, lv, p.style)
    mine = [c for c in CARD_DATA["cards"] if c["cls"] == p.name]
    ups = [c for c in mine if c["kind"] == "up" and got.get(c["id"], 0) < c["cap"] and card_fits(p, c, names)]
    knots = [c for c in mine if c["kind"] == "knot" and c["id"] not in got and all(got.get(n, 0) for n in c["needs"])
             and card_fits(p, c, names)]
    tags = {CARDS[i]["tag"] for i, r in got.items() if r} | ({SUB_TAG[p.style]} if p.style in SUB_TAG else set())
    wait0 = state["knotwait"].get(seat, 0)
    more = 1 if state.get("evmore", {}).get(seat) else 0     # (E2) an event's word: a fourth card in this offer

    def deal():
        slots, knot = [], None
        held = [c for c in ups if got.get(c["id"])]
        if held and rng.unit() < D["UP_LEAN"]:
            slots.append(held[rng.pick([1] * len(held))])
        if knots:
            wait = state["knotwait"].get(seat, 0)
            if rng.unit() < D["KNOT_START"] + D["KNOT_STEP"] * wait:
                knot = knots[rng.pick([1] * len(knots))]
            state["knotwait"][seat] = 0 if knot else wait + 1
        left = [c for c in ups if c not in slots]
        while left and len(slots) < int(D["UP_OFFER"]) + more - (1 if knot else 0):
            slots.append(left.pop(rng.pick([D["UP_TAG_W"] if c["tag"] in tags else 1 for c in left])))
        if D["UP_NEW_MIN"] and slots and knot is None and all(got.get(c["id"]) for c in slots):
            new = [c for c in ups if not got.get(c["id"]) and c not in slots]
            if new:
                slots[-1] = new[rng.pick([1] * len(new))]
        if knot is not None:
            slots.append(knot)
        return slots
    slots = deal()
    if (D["GOLD"] or D["EVENTS"]) and state.get("rerolls", {}).get(seat) and builds_on_nothing(slots, got, tags):
        # a reroll bought at the trader (GOLD): the offer is dealt again, its draws as the first's, the knot's wait as
        # it stood before the first deal; only the second offer is recorded and picked from
        state["rerolls"][seat] -= 1
        state["ledger"]["used"] += 1
        NOTE and NOTE("  %s at level %d: %s, rerolls" % (p.name, lv, " | ".join(c["id"] for c in slots)))
        state["knotwait"][seat] = wait0
        slots = deal()
    if more:
        state["evmore"][seat] = 0
    state.setdefault("offers", []).append((seat, p.name, lv, [c["id"] for c in slots],
                                           sum(1 for c in slots if not card_fits(p, c, names))))     # dead: 0
    if not slots:
        state["potions"] = min(K["POTIONS_MAX"], state["potions"] + 1)
        NOTE and NOTE("  %s at level %d: nothing to offer, takes a potion" % (p.name, lv))
        return None
    w = [(D["PICK_KNOT"] if c["kind"] == "knot" else 1) * (D["PICK_HELD"] if got.get(c["id"]) else 1) * c.get("w", 1)
         for c in slots]
    take = slots[rng.pick(w)]["id"]
    got[take] = got.get(take, 0) + 1
    NOTE and NOTE("  %s at level %d: %s, takes %s %s" % (p.name, lv, " | ".join(c["id"] for c in slots), take,
                                                         "I II III".split()[got[take] - 1]))
    return take


def evolve(party, state):
    """After a mini-boss or a boss is won: for each hero in seat order, each evolution of its class in the file's order
    that it may take (it carries the base skill, holds the cards in needs at those ranks, its deed count is reached),
    while it holds fewer than EVO_MAX. The simulated player takes every one offered. No draw. (GROWTH: G.evolve.)"""
    for seat, p in enumerate(party):
        if not p.hero:
            continue
        held = state["evos"].setdefault(seat, [])
        got, deeds = state["cards"].get(seat, {}), state["cdeeds"].get(seat, {})
        for e in CARD_DATA["evolutions"]:
            if (e["cls"] != p.name or e["id"] in held or len(held) >= D["EVO_MAX"]
                    or not any(k["name"] == e["base"] for k in p.kit)
                    or any(got.get(n, 0) < r for n, r in e["needs"].items())
                    or (e["deed"] and deeds.get(e["deed"]["count"], 0) < e["deed"]["at"])):
                continue
            held.append(e["id"])
            p.evos = list(held)
            evolve_kit(p)
            NOTE and NOTE("  %s: %s becomes %s" % (p.name, e["base"], e["id"]))


def evolve_kit(p):
    """Each evolution p holds takes its base skill's place on the bar, with the base's name and its own fields."""
    for e in p.evos:
        base = EVOS[e]["base"]
        for i, k in enumerate(p.kit):
            if k["name"] == base and not k.get("evo"):
                p.kit[i] = dict(k, evo=e, **EVOS[e]["fields"])


def cards_copy(state):
    """The run's card state, copied for a checkpoint."""
    out = dict(cards={k: dict(v) for k, v in state["cards"].items()}, knotwait=dict(state["knotwait"]),
               evos={k: list(v) for k, v in state["evos"].items()}, cdeeds={k: dict(v) for k, v in state["cdeeds"].items()})
    if "grown" in state:                # (GROWTH) each seat's forms by spell and cards by step
        out["grown"] = {k: {"forms": dict(v["forms"]), "cards": dict(v["cards"]), "trophy": v.get("trophy")}
                        for k, v in state["grown"].items()}
    return out


def climb(party, state, deeds, tally):
    """RANKS: each hero whose style's deed is done again climbs a rank, III at the most."""
    for seat, p in enumerate(party):
        if p.hero and p.style and p.style in deeds and state["ranks"].get(seat, 1) < 3:
            state["ranks"][seat] = state["ranks"].get(seat, 1) + 1
            p.srank = state["ranks"][seat]
            tally.setdefault("climbs", 0)
            tally["climbs"] += 1


def run(kind, rng, fails_allowed=2, seen=None, recent=None):
    """Plays one run. seen, if given, collects every fight as the run met it. recent (EVENTS): the events met in the
    run before, each weighing EV_RECENT in the road's draw; the run's own are in its tally's "events"."""
    if D["ROAD"] == 2:                  # the journey, in a module of its own
        import road_d20
        return road_d20.run(kind, rng, fails_allowed, seen, recent)
    stages = plan()
    level = 1
    party = make_party(kind, level)
    state = dict(potions=K["POTIONS_START"], food=int(D["GOLD_FOOD_START"] if D["GOLD"] else D["FOOD_START"]), dice=0,
                 breathed=False, bought=0,
                 styles=tuple((i, p.style) for i, p in enumerate(party) if p.hero and p.style), portent={}, camps2=0,
                 ranks={}, ups={}, cards={}, knotwait={}, evos={}, cdeeds={}, grown={})     # styles, the Seer's kept dice, ranks and upgrades: by seat (an index of the party)
    if D["GOLD"] or D["DOORS"] == 2:    # gold by seat, rerolls, the doors' pity, the ledger (econ_state)
        state.update(econ_state(party))
        if D["EVENTS"] and D["DOORS"] == 2:
            state.update(ev_state())
    tally = dict(camp=0, breather=0, on=0, food=0, dice=0, spent=0, behind=0, plain=0, elite=0, treasure=0, trap=0,
                 shrine=0, fight=0, trader=0, road=0, shown={k: 0 for k in DOORS2}, deals=0, notfirst=0,
                 ambush=0, affix=0, pw={"Grit": 0, "Onrush": 0, "Draw Deep": 0, "Daybreak": 0},
                 styles={st: 0 for st in STYLE_NAME}, style_at=[], deed_at={})

    def snap(i):
        return (i, level, [(p.hp / float(p.max_hp), p.sigc, p.flips, p.cp_uses, p.sides, p.vigils) for p in party],
                dict(state, portent={k: list(v) for k, v in state["portent"].items()}, ranks=dict(state["ranks"]),
                     ups={k: dict(v) for k, v in state["ups"].items()}, **cards_copy(state), **econ_copy(state)))
    saved = snap(0)
    rooms = []                          # (FOES) the rooms met, for the whole run: a loss does not give one back
    i, fails, mins, lost_at = 0, 0, 0.0, []
    while i < len(stages):
        st = stages[i]
        if not D["LEVEL_AT"] and level != st["level"]:
            pick_ups(party, state, level, st["level"], rng)
            level = st["level"]
            party = make_party(kind, level, party, state)
            mins += K["MIN_LEVELUP"]
        tally["behind"] += level < st["level"]
        door, pay = "plain", None
        if D["DOORS"] == 2 and st["kind"] == "normal":      # doors that promise: two or three, each with its pay
            shown = deal_doors(st, state, rng)
            k = pick_door2(shown, party, state, tally)
            door, pay = shown[k]
            tally["deals"] += 1
            tally["notfirst"] += k > 0
            for d in shown:
                tally["shown"][d[0]] += 1
            mins += D["MIN_DOOR"]
            NOTE and NOTE("stage %d doors: %s -> %s" % (st["stage"], " | ".join(
                d[0] + (" (%s)" % d[1] if d[1] else "") for d in shown), door))
        elif D["DOORS"] and st["kind"] == "normal":
            w = [D["DOOR_W"][d] for d in DOORS]
            door = pick_door(DOORS[rng.pick(w)], DOORS[rng.pick(w)], party, state)
            mins += D["MIN_DOOR"]
        tally[door] += 1
        if door in ROOMS and D["DOORS"] == 2:              # a room with no fight: the stage is passed by it
            mins += D["MIN_ROOM"]
            room(door, party, state, rng, tally, recent, st["stage"])
            fought = False
        else:
            fought = True
        if fought:
            foes = encounter(st, rng, party_scale(kind), rooms)
            nx = state.get("evnext")        # (E2) an event's words for the next fight
            if nx:
                for name in nx["join"]:
                    foes.append(foe(name, st, party_scale(kind)))
            if door == "elite":
                affix(foes, rng)
                tally["affix"] += 1
            elif door == "trap":            # a check on a d20: the trap catches one side or the other
                caught = party if d20(rng) + D["BONUS"] < D["TRAP_DC"] else foes
                for u in caught:
                    if u.hp > 0:
                        u.hp = max(1, u.hp - int(D["TRAP_HURT"] * u.max_hp + 0.5))
            elif door == "shrine":
                for p in party:
                    if p.hp > 0:
                        p.hp = min(p.max_hp, p.hp + int(D["SHRINE_HEAL"] * p.max_hp + 0.5))
            if nx:
                for _ in range(nx["elite"]):
                    tally["affix"] += affix(foes, rng) is not None
            ambush, got = dungeon(st, foes, state, rng)
            if nx:
                ambush = ambush or bool(nx["ambush"])
                state["evstart"] = nx["start"]
                state["evnext"] = None
            tally["spent"] += len(got)
            tally["ambush"] += ambush
            tally["affix"] += sum(1 for g in got if g in AFFIXES)
            before = (share(party), state["potions"])
            res = fight(party, foes, rng, state, ambush=ambush)
            mins += minutes(res)
            tally["sipped"] = tally.get("sipped", 0) + before[1] - state["potions"]
            for k, v in res["power"].items():
                tally["pw"][k] += v
            if seen is not None:
                seen.append((st, before, res, share(party), before[1] - state["potions"], door, len(got)))
            if not res["win"]:
                fails += 1
                lost_at.append(st["stage"])
                if fails >= fails_allowed:
                    return dict(cleared=i, mins=mins, lost_at=lost_at, bought=state["bought"], tally=tally, state=state)
                i, level, shares, st0 = saved
                party = make_party(kind, level, None, st0)
                for p, (frac, sig, flips, uses, sides, vigils) in zip(party, shares):
                    p.hp, p.sigc, p.flips, p.cp_uses = (max(1, int(p.max_hp * frac + 0.5)) if frac > 0 else 0), sig, flips, uses
                    p.sides, p.vigils = sides, vigils
                keep = state["bought"]
                state = dict(st0, portent={k: list(v) for k, v in st0["portent"].items()}, ranks=dict(st0["ranks"]),
                             ups={k: dict(v) for k, v in st0["ups"].items()}, **cards_copy(st0), **econ_copy(st0))
                state["bought"] = keep
                continue
            if D["CARDS"]:                  # the evolutions' deeds of a won fight, by seat; then, after a mini-boss or a boss
                for seat, got in res.get("cdeeds", {}).items():
                    mine = state["cdeeds"].setdefault(seat, {})
                    for k, v in got.items():
                        mine[k] = mine.get(k, 0) + v
                if st["kind"] != "normal" and D["EVOLVE"] and not D["GROWTH"]:
                    evolve(party, state)
            if D["GROWTH"]:
                G.after_fight(party, state)
                if st["kind"] != "normal":      # a form for each hero after a mini-boss and a boss
                    G.evolve(party, state, rng)
            if st["stage"] >= D["STYLE_FROM"]:
                for dd in res["deeds"]:
                    tally["deed_at"].setdefault(dd, st["stage"])
                if D["STYLES"] and not D["CARDS"]:     # CARDS: no style mid-run (the deeds still count, in deed_at)
                    if D["RANKS"]:          # a style worn before this fight climbs when its deed is done again
                        climb(party, state, res["deeds"], tally)
                    take_styles(party, state, res["deeds"], tally, st["stage"])
            # what the room leaves
            big = D["GOLD_FOOD_MINI"] if D["GOLD"] and st["kind"] == "mini" else D["FOOD_BIG"]
            found = big if st["kind"] != "normal" else (1 if rng.unit() < D["FOOD_DROP"] else 0)
            found += int(D["FOOD_ELITE"]) if door == "elite" else 0
            found += 1 if pay == "food" else 0
            got_food = min(D["FOOD_MAX"], state["food"] + found) - state["food"]
            state["food"] += got_food
            tally["food"] += got_food
            if door == "treasure" or pay == "potion":
                state["potions"] = min(K["POTIONS_MAX"], state["potions"] + 1)
            if D["GOLD"]:               # the room's pay (PAY_SPLIT: the party's, split): a fight door that pays food or a potion pays no gold
                each = {"normal": D["PAY_FIGHT"], "mini": D["PAY_MINI"], "boss": D["PAY_BOSS"]}[st["kind"]]
                each = D["PAY_ELITE"] if door == "elite" else 0 if pay in ("food", "potion") else each
                earn(state, int(each))
                NOTE and NOTE("  pays %d gold%s%s" % (each, "" if D["PAY_SPLIT"] else " each",
                                                     ", and %s" % pay if pay in ("food", "potion") else ""))
        i += 1
        if i == len(stages):
            break
        nxt = stages[i]
        choice = "camp" if st["kind"] == "boss" else rest(party, nxt, state, level)
        if choice == "camp":            # an act's boss leaves a feast: a camp that costs no food
            if st["kind"] == "boss":
                state["dice"] = int(D["ACT_DIE"])     # the Dungeon starts the next act with these (0: none)
            else:
                state["food"] -= 1
                tally["ate"] = tally.get("ate", 0) + 1
                state["dice"] += int(D["DICE_PER_CAMP"])
                tally["dice"] += int(D["DICE_PER_CAMP"])
            tally["camp"] += 1
            state["breathed"] = False
            if level != nxt["level"]:
                pick_ups(party, state, level, nxt["level"], rng)
                level = nxt["level"]
                party = make_party(kind, level, party, state)
                mins += K["MIN_LEVELUP"]
            if st["stage"] >= D["STYLE_FROM"]:
                state["camps2"] += 1
                if state["camps2"] >= 3:                        # the Seer's deed: a third camp in act 2 or later
                    tally["deed_at"].setdefault("seer", st["stage"])
                    if D["STYLES"] and not D["CARDS"]:
                        if D["RANKS"]:
                            climb(party, state, {"seer"}, tally)
                        take_styles(party, state, {"seer"}, tally, st["stage"])
            for seat, seer in enumerate(party):                 # each Seer's two kept dice, rolled at the camp
                if seer.style == "seer":
                    state["portent"][seat] = [d20(rng) for _ in range(2 + (seer.srank - 1 if D["RANKS"] else 0))]
            for p in party:
                p.hp, p.flips, p.cp_uses, p.sides, p.vigils = p.max_hp, p.flips_max, p.cp_max, p.sides_max, p.vigils_max
                p.gold = []
            new = min(K["POTIONS_MAX"], state["potions"] + int(D["GOLD_FREE_POTIONS"] if D["GOLD"] else K["POTION_BUY"]))
            state["bought"] += new - state["potions"]
            state["potions"] = new
            if D["GOLD"]:
                trader(party, state, "camp")
            mins += K["MIN_CAMP"]
        elif choice == "breather":
            tally["breather"] += 1
            state["breathed"] = True
            for p in party:
                if p.hp <= 0 and D["BREATHER_RAISES"]:
                    p.hp = int(K["GETUP"] * p.max_hp + 0.5)
                if p.hp > 0:
                    p.hp = min(p.max_hp, p.hp + int(D["BREATHER_HEAL"] * p.max_hp + 0.5))
            mins += K["MIN_BREATHER"]
        else:
            tally["on"] += 1
            for p in party:
                if p.hp <= 0 and D["ON_RAISES"]:
                    p.hp = int(K["GETUP"] * p.max_hp + 0.5)
        while state["potions"] > K["DRINK_KEEP"]:       # the living drink what they need before walking on
            up = [p for p in party if p.hp > 0]
            if not up:      # a fight won with nobody standing (the last enemy burned down after the last member fell)
                break
            p = min(up, key=lambda p: (p.hp / float(p.max_hp), p.slot))
            if p.hp >= K["DRINK_BELOW"] * p.max_hp:
                break
            state["potions"] -= 1
            tally["drank"] = tally.get("drank", 0) + 1
            p.hp = min(p.max_hp, p.hp + int(K["POTION"] * p.max_hp + 0.5))
        if st["kind"] != "normal":
            saved = snap(i)
    return dict(cleared=27, mins=mins, lost_at=lost_at, bought=state["bought"], tally=tally, state=state)


_ERR = card_errors(CARD_DATA)
if _ERR:
    raise ValueError("rules/content/cards.json names what the model does not know: " + "; ".join(_ERR))
_ERR = event_errors(EVENT_DATA)
if _ERR:
    raise ValueError("rules/content/events.json is not what the model can play: " + "; ".join(_ERR))


# ---- the commands

def written_party(name):
    """A party written out, registered as a kind: heroes joined by +, then / and the allies joined by +
    (Ranger/Bear+Wolf+Owl; Tank+Warrior+Ranger+Healer). The four named parties are never rewritten."""
    if name in PARTIES:
        return name
    heroes, _, allies = name.partition("/")
    hs, al = tuple(heroes.split("+")), tuple(a for a in allies.split("+") if a)
    for h in hs:
        class_t(h)                      # refuses the Ranger without RANGER=1, and a class that does not exist
    for a in al:
        ALLIES[a]
    PARTIES[name], HEROES_IN[name] = (hs, al), len(hs)
    return name



def cmd_fights(n, kinds=("coop", "solo")):
    stages = plan()
    picks = [1, 4, 5, 9, 13, 14, 18, 22, 23, 27]
    print("%-8s %-22s %5s %6s %6s %7s %6s" % ("party", "stage", "win%", "rounds", "min", "hp left", "downs"))
    for kind in kinds:
        for s in picks:
            st = stages[s - 1]
            rng = Rng(1000 + s)
            w = rounds = mins = left = downs = 0
            for _ in range(n):
                party = make_party(kind, st["level"])
                for p in party:
                    p.sigc = 50 if st["kind"] == "boss" else 0
                pots = {"normal": 3, "mini": 4, "boss": 5}[st["kind"]]
                res = fight(party, encounter(st, rng, party_scale(kind)), rng, {"potions": pots})
                w += res["win"]
                rounds += res["rounds"]
                mins += minutes(res)
                downs += res["downs"]
                if res["win"]:
                    left += share(party)
            label = "act %d %s, level %d" % (st["act"], st["kind"], st["level"])
            print("%-8s %-22s %5.1f %6.1f %6.1f %6.0f%% %6.2f" % (kind, label, 100.0 * w / n, rounds / n, mins / n,
                                                                 100.0 * left / max(1, w), downs / n))


def cmd_runs(n, allowed_list=(1, 2, 3), kinds=("coop", "solo")):
    stages = plan()
    for kind in kinds:
        for allowed in allowed_list:
            rng = Rng(77)
            acts = [0, 0, 0]
            mins_full = mins_all = 0.0
            lost = {"normal": 0, "mini": 0, "boss": 0}
            for _ in range(n):
                r = run(kind, rng, allowed)
                for a in range(3):
                    acts[a] += r["cleared"] >= 9 * (a + 1)
                mins_all += r["mins"]
                if r["cleared"] == 27:
                    mins_full += r["mins"]
                for s in r["lost_at"]:
                    lost[stages[s - 1]["kind"]] += 1
            tot = max(1, sum(lost.values()))
            print("%-7s fails allowed %d: act 1 %5.1f%%  act 2 %5.1f%%  full run %5.1f%%   a full run takes %5.1f min, "
                  "any run %5.1f   losses: normal %2.0f%% mini %2.0f%% boss %2.0f%%" % (
                      kind, allowed, 100.0 * acts[0] / n, 100.0 * acts[1] / n, 100.0 * acts[2] / n, mins_full / max(1, acts[2]),
                      mins_all / n, 100.0 * lost["normal"] / tot, 100.0 * lost["mini"] / tot, 100.0 * lost["boss"] / tot))


def cmd_met(n, kinds=("coop", "solo")):
    """Fights as a run meets them; then the dice, the ranks, the rests and the doors of those runs."""
    for kind in kinds:
        rng, seen, runs = Rng(77), [], []
        for _ in range(n):
            runs.append(run(kind, rng, 2, seen))
        full = [r for r in runs if r["cleared"] == 27]
        print("%s: %d runs with two fails allowed, %.1f%% cleared, %.1f%% of party actions repeat the last order" % (
            kind, n, 100.0 * len(full) / n, 100.0 * sum(f[2]["rep"] for f in seen) / sum(f[2]["pa"] for f in seen)))
        print("  stage   act  fights  won%  rounds   min  health in  health left  potions in  drunk  downs")
        for act in (1, 2, 3):
            for k in ("normal", "mini", "boss"):
                fs = [f for f in seen if f[0]["act"] == act and f[0]["kind"] == k]
                won = [f for f in fs if f[2]["win"]]
                m = len(fs)
                print("  %-6s %4d  %6d  %4.1f  %6.1f  %4.1f  %8.0f%%  %10.0f%%  %10.1f  %5.1f  %5.2f" % (
                    k, act, m, 100.0 * len(won) / m, sum(f[2]["rounds"] for f in fs) / m, sum(minutes(f[2]) for f in fs) / m,
                    100.0 * sum(f[1][0] for f in fs) / m, 100.0 * sum(f[3] for f in won) / max(1, len(won)),
                    sum(f[1][1] for f in fs) / m, sum(f[4] for f in fs) / m, sum(f[2]["downs"] for f in fs) / m))
        for side, who in ((0, "the party's"), (1, "the enemies'")):
            d = [sum(f[2]["deg"][side][i] for f in seen) for i in range(4)]
            t = float(max(1, sum(d)))
            print("  %s rolls: crit %.1f%%, hit %.1f%%, graze %.1f%%, miss %.1f%%  (%.1f a fight)" % (
                who, 100 * d[CRIT] / t, 100 * d[HIT] / t, 100 * d[GRAZE] / t, 100 * d[MISS] / t, t / len(seen)))
        at = [sum(f[2]["at"][i] for f in seen) for i in (0, 1)]
        hurt = [sum(f[2]["hurt"][i] for f in seen) for i in (0, 1)]
        print("  enemy attacks read against the front rank %.1f%%, the back rank %.1f%%; damage taken in front %.1f%%, behind %.1f%%" % (
            100.0 * at[0] / max(1, sum(at)), 100.0 * at[1] / max(1, sum(at)),
            100.0 * hurt[0] / max(1.0, sum(hurt)), 100.0 * hurt[1] / max(1.0, sum(hurt))))
        print("  flips used a fight %.2f; fights with an elite or an ambush from the Dungeon's dice %.1f%%" % (
            sum(f[2]["flips"] for f in seen) / float(len(seen)), 100.0 * sum(1 for f in seen if f[6]) / len(seen)))
        did = {k: sum(f[2]["did"][k] for f in seen) for k in ("strike", "skill", "guard", "sig", "power")}
        pa = float(sum(did.values()))
        fell = [sum(f[2]["fell"][i] for f in seen) for i in (0, 1)]
        ea = sum(f[2]["ea"] for f in seen)
        if D["STAGGER_SOFT"]:       # a weakened roll is one of the enemies' actions; a lost action is not
            stag = "rolls weakened by a Stagger: the enemies' %.1f%% of their turns, the party's %.1f%%" % (
                100.0 * sum(f[2]["lost"][1] for f in seen) / max(1, ea),
                100.0 * sum(f[2]["lost"][0] for f in seen) / max(1.0, pa))
        else:
            stag = "turns lost to a Stagger: the enemies' %.1f%%, the party's %.1f%%" % (
                100.0 * sum(f[2]["lost"][1] for f in seen) / max(1, sum(f[2]["ea"] + f[2]["lost"][1] for f in seen)),
                100.0 * sum(f[2]["lost"][0] for f in seen) / max(1, sum(f[2]["pa"] + f[2]["lost"][0] for f in seen)))
        print("  party turns: a skill %.1f%%, a Strike %.1f%%, Guard %.1f%%, the Signature %.1f%%; %s; "
              "of those who fell, %.0f%% stood in front" % (
                  100 * did["skill"] / pa, 100 * did["strike"] / pa, 100 * did["guard"] / pa, 100 * did["sig"] / pa,
                  stag, 100.0 * fell[0] / max(1, sum(fell))))
        if D["POWERS"] or D["TRICKS"]:
            nf = float(len(seen))
            pw = {k: sum(f[2]["power"][k] for f in seen) for k in ("Grit", "Onrush", "Draw Deep", "Daybreak")}
            tr = {k: sum(f[2]["tr"][k] for f in seen) for k in ("cowed", "held", "stood", "numb")}
            print("  class powers used a fight: Grit %.2f, Onrush %.2f, Draw Deep %.2f, Daybreak %.2f; undead a Daybreak "
                  "cowed %.2f a fight, enemy turns spent cowering %.1f%%" % (
                      pw["Grit"] / nf, pw["Onrush"] / nf, pw["Draw Deep"] / nf, pw["Daybreak"] / nf, tr["cowed"] / nf,
                      100.0 * tr["held"] / max(1, ea + tr["held"])))
            print("  tricks a fight: a Zombie stood back up %.2f times, a Rend numbed %.2f times" % (
                tr["stood"] / nf, tr["numb"] / nf))
        if D["REACTIONS"] or D["AGI_PER_SIDE"]:
            nf = float(len(seen))
            re = {k: sum(f[2]["re"][k] for f in seen) for k in ("side", "step", "payback", "afterglow", "vigil")}
            print("  a fight: sidesteps %.2f, Step In %.2f, Payback %.2f, Afterglow %.2f, Vigil %.2f" % (
                re["side"] / nf, re["step"] / nf, re["payback"] / nf, re["afterglow"] / nf, re["vigil"] / nf))
        if full:
            m = float(len(full))

            def avg(key):
                return sum(r["tally"][key] for r in full) / m
            print("  a full run: camps %.1f, breathers %.1f, went on %.1f; food found %.1f; potions bought %.1f; "
                  "fights a level behind %.1f; the Dungeon's dice gained %.1f, spent %.1f (ambushes %.1f)" % (
                      avg("camp"), avg("breather"), avg("on"), avg("food"), sum(r["bought"] for r in full) / m,
                      avg("behind"), avg("dice"), avg("spent"), avg("ambush")))
            if D["POWERS"]:
                pw = {k: 0 for k in ("Grit", "Onrush", "Draw Deep", "Daybreak")}
                for r in full:
                    for k in pw:
                        pw[k] += r["tally"]["pw"][k]
                print("  class powers used in a full run: " + ", ".join("%s %.1f" % (k, v / m) for k, v in pw.items()))
            print("  doors taken in a full run: " + ", ".join("%s %.1f" % (d, avg(d)) for d in (DOORS2 if D["DOORS"] == 2 else DOORS)))


def cmd_tiers(n, kinds=("coop", "coop-nh")):
    slip0, tier0 = K["SLIP"], K["TIER"]
    print("tier  enemy damage   " + "   ".join("%-24s" % k for k in kinds) + "   (never slips / 1 turn in 10 / 1 turn in 5)")
    for tier in (0, 1, 2, 3, 4):
        cells = []
        for kind in kinds:
            row = []
            for slip in (0.0, 0.1, 0.2):
                K["SLIP"], K["TIER"] = slip, tier
                rng = Rng(77)
                row.append(100.0 * sum(run(kind, rng, 2)["cleared"] == 27 for _ in range(n)) / n)
            cells.append("%5.1f%% / %5.1f%% / %5.1f%%" % tuple(row))
        print("%4d  x %.2f         %s" % (tier, 1.0 + K["TIER_STEP"] * tier, "   ".join(cells)))
    K["SLIP"], K["TIER"] = slip0, tier0


def cmd_trace(seed):
    st = plan()[8]
    rng = Rng(seed)
    party = make_party("coop", st["level"])
    foes = encounter(st, rng, party_scale("coop"))
    for u in party + foes:
        print("%-18s L%d %-5s hp %3d power %4.1f magic %4.1f speed %2d Armour %2d Ward %2d mana %3d flow %4.1f flips %d%s%s" % (
            u.name, u.level, u.rank, u.max_hp, u.power, u.magic, u.speedn if D["SPEED_FIXED"] else u.speed, u.armour,
            u.wardn, u.max_mana, u.flow, u.flips, (" %s %d" % (u.cp, u.cp_uses)) if u.cp else "",
            (" sidesteps %d %s" % (u.sides, u.react or "")).rstrip() if u.hero and (D["REACTIONS"] or D["AGI_PER_SIDE"]) else ""))
    res = fight(party, foes, rng, {"potions": 1}, log=print)
    print({k: v for k, v in res.items() if k in ("win", "rounds", "pa", "ea", "downs", "flips")})


def setting(key, val):
    """KEY=value or KIND.key=value: a number of D, or of rules_v0's K. SET=name: a named set of them (SETS)."""
    G.forget()
    if key == "FORCE":                  # a word, not a number
        D["FORCE"] = val
    elif key == "SET":
        for k, v in SETS[val].items():
            setting(k, v)
    elif key.startswith("SK."):
        SK[key.split(".")[1].replace("_", " ")][key.split(".")[2]] = float(val)
    elif key.startswith("FO."):                 # FO.Goblin_Mace.hp=1.3, FO.Goblin_Mace.n.own=0.3: a creature's number (FOES)
        at = F.T[key.split(".")[1].replace("_", " ")]
        at = at["n"] if key.split(".")[2] == "n" else at
        at[key.split(".")[-1]] = float(val)
    elif key.startswith("FM."):                 # FM.Great_Mace.mult=1.2: a field of one of their moves
        F.MOVES[key.split(".")[1].replace("_", " ")][key.split(".")[2]] = float(val)
    elif key.startswith("NUM."):                # NUM.Tank.0=15: a unit's Armour (0) or Ward (1)
        _, name, idx = key.split(".")
        n = list(NUM[name.replace("_", " ")])
        n[int(idx)] = int(float(val))
        NUM[name.replace("_", " ")] = tuple(n)
    elif "." in key:
        a, b = key.split(".")
        (D if a in D else K)[a][b] = float(val)
    else:
        (D if key in D else K)[key] = float(val)
    _CH.clear()


import growth as G                      # growth's second version (rules/growth.py); it reads this file as M
G.bind(sys.modules[__name__])
import foes as F                        # (FOES) the enemies of three lands (rules/foes.py); it reads this file as M too
F.bind(sys.modules[__name__])
import things as T                      # (THINGS) what a won fight leaves (rules/things.py); and this one too
T.bind(sys.modules[__name__])

if __name__ == "__main__":
    for a in sys.argv[1:]:
        if "=" in a:
            setting(*a.split("=", 1))
    for a in sys.argv[1:]:              # a party written out: Ranger/Bear+Wolf+Owl, Tank+Warrior+Ranger+Healer
        if "=" not in a and ("/" in a or "+" in a):
            written_party(a)
    args = [a for a in sys.argv[1:] if "=" not in a]
    kinds = [a for a in args if a in PARTIES] or ["coop", "solo"]
    args = [a for a in args if a not in PARTIES]
    cmd = args[0] if args else "fights"
    arg = int(args[1]) if len(args) > 1 else None
    if cmd == "tune":
        cmd_runs(arg or 200, (2,), kinds)
    elif cmd == "fights":
        cmd_fights(arg or 1000, kinds)
    elif cmd == "runs":
        cmd_runs(arg or 1000, kinds=kinds)
    elif cmd == "met":
        cmd_met(arg or 1000, kinds)
    elif cmd == "tiers":
        cmd_tiers(arg or 500, [a for a in sys.argv[1:] if a in PARTIES] or ["coop", "coop-nh"])
    else:
        cmd_trace(arg or 1)
