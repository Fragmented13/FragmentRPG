# The band's story: The Last Mile (agent `story`, Dec 21, 2026; Claude's call, Angel's to overrule)

**Dec 22: the first design, kept for the bonds, duos, bets and questions. The people are younger now and only just met; what is built, and its numbers, is in `REPORT.md` and
`docs/design/voice.md` on `lane/e-voice`.**

The road is where lost things go. Its keeper plays against you and must play to win. Each hero lost something you
cannot buy. All text is in `story.json`; this file says how it is used.

## 1. The premise
1. Whatever is lost for good in Orbis turns up on the Last Mile: keys, boots, battles, a whole Tuesday.
2. It is on no map. It bends through green, sand, snow and ash, because things get lost in all of them.
3. It is called the Last Mile because everyone who walks it thinks there is only one left.
4. **Tally** keeps it. He plays against every band that comes, for buttons, with honest dice.
5. He has to play to win: the door at the end opens only to a band that won its way there fairly.
6. The band have each lost something you cannot buy: a temper, a voice, the way, the last word.
7. It is on a shelf at the far end. A band may carry out one thing a walk.
8. What nobody comes for is eaten by the dark past the last door. That is the last fight, and why nobody waits.
9. Fall, and the road puts you back at its gate, boots on the wrong feet. It never keeps people. Everybody gets one second try.
10. People never stop losing things, so the road is never done. Its keeper lost something too. Nobody has asked him what.

| The rule | How the story says it |
|---|---|
| A camp gives the Dungeon a die | You sleep, so it is Tally's turn. "The Dungeon" becomes "Tally" in the road's words |
| He spends dice on an elite or an ambush | "I bought that one a better shirt." |
| One loss sends you to the checkpoint | "Everybody gets one. That was yours." |
| Every run is different | "You know the road now. So I moved it a bit." |
| Loot, the trader | Lost property; he sells what others lost |
| A won run | One thing off the shelf: a scene for that hero (ten), then Tally's own name (the eleventh). From then on his plate reads "Ned" |

## 2. The ten heroes (looks, colours, how they talk: `heroes`)
| Hero | Class | Lost | In a line |
|---|---|---|---|
| Quince | Mage, he | the thread | Always in the middle of saying something |
| Yarrow | Mage, she | sleep | Seven years awake, very dry about it |
| Barnaby | Warrior, he | his temper | Says sorry to whoever he hits |
| Hester | Warrior, she | an argument | Wants the last word with her sister |
| Linnet | Healer, she | her voice | Writes on a slate; draw her lines as chalk |
| Cobb | Healer, he | his patience | Scolds whoever he mends |
| Otto | Tank, he | his place | Forty years at a gate; his shield is its door |
| Nell | Tank, she | her nerve | Terrified, and never moves an inch |
| Kit | Ranger, she | her way | Leads, and is wrong |
| Amos | Ranger, he | count | Of the days till his daughter comes home |

Eleven different first letters with Tally, so a name reads at a glance.

## 3. Who speaks, and how often (proposed numbers, not yet measured)
1. One voice at a time, one line. It never delays a cue and never covers a told blow.
2. A line stays 1 second plus 1 for every 15 characters.
3. After any line, two turns of quiet, except for a trigger of priority 8 or 9.
4. Tally: 2 lines in a normal fight, 3 with a mini-boss, 5 with a boss. Heroes: 4, 5 and 8.
5. Each trigger has a chance, a most per run and a rest of its own (`prio`, `chance`, `per_run`, `cool`).
6. The line whose conditions fit best wins (a line about Nell before a line about anyone); equals are drawn.
7. **No repeats**: a trigger's lines are a shuffled bag, kept between runs. None comes back until the bag is empty.
8. When a hero and Tally could both answer, whoever has been quiet longer speaks.
9. A setting: all, bosses only, off. His memory of a lost run picks words only and changes no enemy (the nemesis patent).

## 4. Bonds (kept between runs)
| Earned by | Points |
|---|---|
| A fight in which the two did something together: one felled what the other had hit that round, saved the other from under half health, or made a reaction with them | 1 a fight at most |
| Their talk at a camp | 2 |
| An answer marked `bond` | 1 more |

Nothing ever lowers a bond, and no answer is wrong. A quarrel is a bond too.

| Step | Points | Gives |
|---|---|---|
| 1, Share a fire | 2 | Once a fight. **Warm** pair: when one misses, the other's next roll keeps the higher of two. **Spiky** pair: when one crits, the other's does |
| 2, Share a joke | 5 | Once between camps: when one falls, the other acts at once, out of turn |
| 3, Share a fight | 9 | Their class pair's duo move |

Measured with the model (`tools/bonds.py`, `SET=play`, four heroes, 80 runs): the first duo opens at stage 9 (median,
96% of runs), the second at 10, the third at 11, the sixth at 22 (61%). A pair that once reached step 3 starts later runs
with 3 points: its first duo then comes at stage 5. With other parties only the older steps 3/7/12 were measured.

## 5. The ten duo moves (exact rules: `duos`)
On either's turn, both standing and neither Numbed or Staggered: click the friend. It takes the caller's action only, costs
no mana, one duo a fight for the band, each pair's once between camps. Flips work on your own die. No card or reaction
fires from it.

| Duo | Pair | The line | What the two dice do |
|---|---|---|---|
| Struck Match | Mage, Warrior | The Mage throws the fire. The Warrior hits it at them. | Compared: who is higher sets the shape |
| Warm Welcome | Mage, Healer | Roll two dice. One burns them, one mends us. You pick. | You place them |
| Big Drop | Mage, Tank | The Mage lifts the Tank up high. Then lets go. | Added: how hard. Cannot miss |
| Back Door | Mage, Ranger | Our better die hits. The worse is its next roll. | One for us, one for the enemy |
| Fair Trade | Warrior, Healer | Fell one of theirs, and one of ours gets up. | Better strikes, worse mends |
| Heave-Ho | Warrior, Tank | The Tank throws the Warrior at their back rank. | One for each rank |
| Your Turn | Warrior, Ranger | Blade, arrow, blade, arrow, until one of them misses. | A new die each blow, until a miss |
| Beat This | Healer, Tank | Our best die sits on the shield. They must beat it. | A bar for their dice |
| Pass It Round | Healer, Ranger | Roll two. All round, the band may use the better one. | A floor for everyone's next roll |
| Leg Up | Tank, Ranger | One die says how many arrows, the other how well. | Count and aim |

**Every multiplier in them is a first guess: none has been measured.** Checked against `FRAMEWORK.md` by reading only;
the class designers' final lists did not exist yet.

## 6. Camp talks
- **One talk for each of the 40 pairs of different classes**, so any band of four has six waiting; six for three heroes;
  five where Tally comes to the fire. The model's runs have 8.6 camps on average (30 runs): about one talk a camp.
- 28 have a choice. Effects use the event words of the model (`edge`, `flip`, `mana`, `doors`, `dice`) and three new ones:
  `bond`; `learn` (the next doors name their enemies and tricks); `first` (that hero acts first in the next fight).
- `jar` is `dice` -1: Tally takes no die. `acts` must hold; each of `likes` that is true makes a talk more likely.

## 7. Two additions to the brief
- **Bets** (12): at a camp, once an act, Tally bets a button on something you do ("I say nobody dares interrupt the big
  ones"). Win: a small boon and a button. Lose: he takes a die. "Not today" costs nothing. Several teach a tool nobody uses.
- **A button buys a question** (14): between runs, a short true answer. Together they are his whole story. The last ones
  open his name on the shelf. Buttons come from bets won (1), an act's boss (1) and a won run (2). No power is sold.

## 8. What the study showed (numbers counted from the pages saved in `raw/`)
| Game | What it does | Taken |
|---|---|---|
| Darkest Dungeon | Fan page lists 389 narrator quotes, median 60 characters; crits have 9, median 18 | Short lines where they come often |
| Darkest Dungeon II | 671 quotes; affinity 0 to 20 from fighting side by side | Bonds grow in fights too |
| Into the Breach | One pilot: 205 lines over 76 events, median 34 characters | Few lines, many triggers |
| Bastion | Over 3,000 lines, short phrases, long pauses | Quiet between lines |
| Left 4 Dead (Valve's talk) | The most specific rule wins, equals are drawn, a 30% gate; they wished a line could remove itself | Rules 5 to 7 above |
| Hades | Scenes picked by what just happened; "take the pain out of dying" | Loss lines are kind |
| Slay the Spire | The opening guide's offer depends on how far you got | Greets a loss and a win differently |
| Inscryption | Once you know the story, its dealer speaks less | The setting |
| Hand of Fate | The dealer is host and opponent | Ours must win, and hopes not to |
| Dicey Dungeons | The host greets each class in its own words | A greeting a hero |
| XCOM 2: War of the Chosen | Three bond levels at 10, 15, 20; the last is a shared shot | Three steps, the last a duo |
| Fire Emblem | Three support levels, one talk a map for a pair | One talk a camp |
| Persona 5 Royal | Pair attacks | Two people, one picture |
| Chrono Trigger, Sea of Stars | Pair moves need both standing; the second uses one turn only | Costs one turn |
| Expedition 33 | Seven levels, attacks at 3, 5, 7; no wrong answers | No wrong answers |
| Baldur's Gate 3 | Approval by 1, 5 or 10; companions leave at -50 | Not taken: nobody leaves |
| Dragon Age: Inquisition | One companion: 162 exchanges, median 6 lines | 3 to 6 lines |
| Octopath Traveler | 139 rows of banter by pair | A talk for every pair |
| Griftlands | Five stages; loved gives a boon, hated a bane | Quarrels give too |
| Tales series | Optional short scenes on the road | Skippable |

## 9. The format of `story.json`
| Key | Holds |
|---|---|
| `limits` | Longest line: keeper 48, bark 40, talk 60, choice 26, duo 60 |
| `triggers` | For Tally: `prio`, `chance` (percent), `per_run`, `cool` (turns), `lines` of `{t, if}` |
| `if` | One condition: `hero=Nell`, `wins>=3`, `dice>=2`, `stage>=24`, `ned`, `lost_here` |
| `barks` | Hero, then trigger: `low one crit saved thanks down kill boss evolve camp find duo_call duo_answer found`, and each move, power and reaction by name |
| `heroes`, `pairs`, `bonds`, `duos` | Sections 2, 4 and 5; `kind` is `warm` or `spiky` |
| `talks` | `who`, `acts`, `likes`, `lines`, `choice` (`text`, `reply`, `do`), `if_there` (a third hero's line); `end` and `thing` for the shelf |
| `questions`, `bets` | Section 7; `win` and `lose` in the model's event words |

`src/*.txt` and `build_story.py` make the file and check it.

## 10. Where I stopped, what is next
Stopped at Angel's word, Dec 21, 18:17 by the workspace clock. The writing is whole; the measuring and the listening are not.

**Done:** 373 keeper lines, 382 barks (38 or 39 a hero), 51 talks, 11 shelf scenes, 40 pairs, 10 duos, 12 bets, 14
questions. `build_story.py` finds no line too long, no repeat among keeper lines and barks, no pair without a talk.

**Next, in this order:**
1. `check_story.py`: the sample run printed in order. `tools/road.py` already turns a real model run into events; the
   speaker of section 3 has to be written. Then set the chances: aim for about 30 keeper lines and 45 barks a run.
2. Read that run aloud as a tired player and cut what grates. This pass has **not** been done.
3. Measure the duos (worth beside a plain action at levels 5, 9, 13) and set their numbers. The script was not saved.
4. Compare duo names and ideas with the finished `cards/*.json`, and the heroes' looks with the heroes lane's models.
5. Add the free Hytale clothing part names to each look (from `heroes/_hytale/cosmetics_parts.txt`).
6. Optional: the fifteen road events reworded for this road; tags for found items.

**For the lead to decide:** the name "Last Mile"; two people a class; bonds kept between runs; bets and buttons; the acts'
lands (some keeper lines name forest, swamp, cave, desert, ruin, snow, ash, water).
