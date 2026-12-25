# The words of the game (Dec 25, 2026)

Angel, Dec 25, 11:43: "there still feels like theres to much words, like for one; on a good roll stagger.... dont [think] it needs to say all of
that". So everything a player reads is short, and the game has few words, always the same ones. This page is the list, and how a text is written.
It is Claude's call of that day and stays his to overrule. `rules/tools/check_words.py` (WRONG) refuses the second words of the last column
in `rpg/words.json`; elsewhere this list is kept by hand.

## How a text is written

| | |
|---|---|
| Two texts for each thing | **Short**, read at a glance: 60 letters at most with its numbers in (66 for a big move). **Long**, behind a right click: one to three plain sentences, 28 words at most |
| Order | The number first, then the one thing that makes it special: "15 damage. Good roll: knocks it to the back row." |
| Not said | What a picture beside it says already (whom it reaches, its mana, its element); what the player sees happen anyway; what an ill does (its name is enough, the right click explains it) |
| Never | A formula, a percentage, a riddle, a hint how to use a key he has used before |
| Too long for 60 letters | Then the thing is too complicated: change the thing |

In `rpg/words.json`: `say` (a card: `steps`) is the short one, `more` the long one (a card: one for each step).

## The words

| Word | What it means | Not |
|---|---|---|
| **damage** | Health it takes. "13 to a whole row" is damage too: only the first number says "damage", or none | hits for, deals |
| **heals** | Health it gives back | restores, mends |
| **shield** | Takes the damage before your health does | barrier, soaks up (short texts) |
| **burns** | Loses that much health each turn, for so many turns | on fire, ignites |
| **chilled** | Its rolls are up to 4 lower | frozen (that is Ice Coffin: it can't act) |
| **exposed** | Rolls against it are up to 4 higher | easier to hit (short texts) |
| **staggered** | Its next attack is the worst of two dice, minus 5: it will probably miss | stunned, dizzy |
| **dazzled** | Easier to crit | blinded |
| **bad effect** | Any of the five above (burning, chilled, exposed, staggered, dazzled), and numb | ill, debuff, status |
| **crit** | A great hit: about half as much damage again. A 20 always is one | critical hit (short texts) |
| **graze** | A half hit: half the damage, and usually nothing more | half hit, glancing |
| **good roll** | The hit lands and the die itself shows a high number. How high, the enemy decides (its Ward): 10 on a Zombie, 12 to 14 on most, 16 on a witch | lucky roll |
| **best of two dice**, **worst of two dice** | Two dice are rolled, and only the better one counts, or only the worse one | keeps the higher, advantage |
| **up to +4**, **up to +6** | A small die is added to the roll | a d4, a bonus die |
| **flip** | Turns a die over: a 3 becomes an 18, a 1 becomes a 20 | reroll |
| **beat** | The die must be higher | exceed, top |
| **row**: **front**, **back** | Each side stands in two rows. Swords reach the front row, arrows and spells both | rank, line |
| **band** | You and your friends, all four | party, team, group |
| **friend** | One of the band but you | ally |
| **the fallen** | Friends who are down at 0 health. "Stand up": they are back | dead friends, knocked out |
| **turn** | When one of you acts | action (but "two actions", Onrush) |
| **round** | Until everyone has had a turn. **This round**: until your next turn comes | until your next turn (short texts) |
| **free** | Does not use up your turn | costs no turn |
| **big move** | The one that fills up as you fight (key 8) | Signature, ultimate |
| **combo** | Your move meets what a friend left on the enemy, and does more: earth on a chilled one, light or lightning on a burning one, lightning on a staggered one | reaction |
| **frozen**, **numb** | Frozen: it can't act. Numb: only Strike or Guard | |
| **almost dead** | Under a fifth of its health (a friend: under a third) | low, executed |

## On the road

A thing on the road is told as a number and the word its picture stands for: "+30 gold", "-6 health", "+1 flip each". For a die: what it brings, then "If not:"
what it costs; the number it has to show stands on the die beside it. What he sees happen is not told, nor any number that flies to him with its picture: a call
of the journey says only what he could not know by looking ("Next fight they strike first."). The chat window stays empty on a journey. `rules/Plain.java` builds
these from the rules' own words, `foot/Next.java` holds the line that says what to do.

| Word | What it means | Not |
|---|---|---|
| **strong enemy** | An enemy with something extra (armoured, swift, ...). "+1 strong enemy ahead" is one die more that the road holds | road die, elite, affix |
| **next fight** | What the next one begins with: "they strike first", "you can strike first", "+1 Wolf", "you start chilled" | the next enemies lie in wait |
| **a find** | A potion, food, gold or a torn page, by luck | something useful, loot |
| **torn page** | Shows other cards, once | redraw, new draw |
| **card step** | A card he holds goes one step up (each has three) | lesson, a step further, rank |
| **the fire** | Where the day ends. "Heals less": he comes late | rest |
| **evolve** | A spell takes another form for the rest of the run | becomes, changes |

| Length | Letters at most |
|---|---|
| The line that says what to do now | 28 |
| What an event or a place says | 70 |
| An answer; why something is not possible | 22; 24 |
| An enemy's card: what it does, what to do about it | 26, 24 |
| A boss's line; a call or a refusal in a fight | 34; 24 |

On the screen beside the texts: **health**, **mana**, **gold**, **food**, **torn page**, **camp**, **potion**.

## A good roll, exactly
A blow with an ill in it (Shield Bash, Shatter, Sunder, Slam, Pinning Shot and their evolutions) leaves it when the blow hits and the die alone, with
nothing added, shows the enemy's Ward or more (`RIDER` and `BONUS` are both 5 and cancel). A crit always does, and so does any hit an enemy is weak
to. The Wards of the 35 enemies: 10 or 11 for ten of them, 12 to 14 for twenty-three, 15 for the Trork Chieftain, 16 for the Trork Doctor Witch. A
spell's ill (burns, chilled) needs no good roll: it comes with every hit. Read from `rules_d20.py` (`kw_lands`, `NUM`) on Dec 25.
