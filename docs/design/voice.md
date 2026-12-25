# The voice: who speaks, when, and how a line is written (Dec 22, 2026; Claude's call, Angel's to overrule)

Angel, Dec 21, 21:41: the heroes are young and "just meeting each other for the first time ... the opportunity was right and fate led them together".
So a first run begins with three strangers at a gate, and the road has a keeper, Tally, who plays against the band and hopes to lose.

**Off since Dec 25.** Angel, Dec 25, 11:43: "I dont really like the allies talking". So nobody speaks who was not asked: no word in a fight, on the road, at a fork, after a
win, by the fire, on the island (`Voice.Mode.OFF`, everybody's setting; a file from before that day does not bring the voices back). At the gate they stand with their names
and what they are over them ("Nell, Tank"), he comes near, they turn to him and come along. Whoever he walks up to at the camp or on the island says one line when he presses F
(`Voice.asked`). `/rpg voice on` brings back all that is written below, for a tester. `boot_here.py trial silent` listens to a whole day of it.

## The pieces
| What | Where |
|---|---|
| The people (22 to 34, two a class), the pace, how each waits at the gate | `design/story/people.json` |
| The keeper's lines, the band's lines, the talks at the fire | `design/story/keeper.txt`, `barks.txt`, `scenes.txt` (each says its own format) |
| The file the game reads, and its checks | `src/main/resources/rpg/story.json`, written by `tools/story_rpg.py` (never by hand) |
| Who speaks when (plain) | `stage/Voice`; the lines in `stage/Story`; what shows at a moment in `stage/Saying` |
| The meeting at the gate (plain) | `foot/Meeting` |
| The caption: markup, textures, measures | `tools/speech_ui.py`; the keeper's portrait `design/render/tally5.py` |
| The one way to say anything on a screen | `world/Speech.say(who, line, ms)` |
| What listens to fights and journeys | `world/Voices`, called at the places marked `// voice` in `Battle` and `OnFoot` (`JourneyEar`) |

Hear a run without the game: `python3 tools/story_rpg.py run [seed=1] [who=Nell,Hester,-,Linnet] [runs=26]` prints it as the screen would show it
(needs `mvn test-compile`). In the game: `/rpg voice on | bosses | off`, and `/rpg voice again` to be new to the road.

## The rules it keeps (`VoiceTest`, over whole runs)
1. One voice at a time, seven seconds of quiet after it; nobody twice within ten seconds, but in a talk.
2. Never over a told blow or a boss's scene: what is being said is cut off.
3. Never the same line twice in a run; none comes back until every other line for the same thing has been heard, over all runs.
4. A talk is only between two who are there, stand and are awake. The player only listens: somebody may talk to him.
5. Fewer words for one who has walked often: about one line every 31 s in a first run, one every 70 s in the 26th.
6. A line is no cue: it has its own time on the clock and never makes a fight wait.

## How a line is written
- Read it aloud as a twenty-five year old would say it. No line explains the rules or the screen; nobody is clever for its own sake.
- At the gate and on the road eight words at most. In a fight 40 letters for the band, 48 for the keeper; a talk's line 60.
- Everybody has one want and one flaw, and both show: Nell is frightened out loud and never moves; Hester argues with the ground;
  Barnaby is polite to whoever he hits; Linnet writes on a slate or [draws]; Otto talks like a gate; Cobb scolds whoever he mends; Quince never
  gets to the end; Yarrow has not slept for seven years; Kit leads and is wrong; Amos counts.
- `[new]` holds in the first two nights of a hero's first run with the player, `[friends]` from the fourth, `[hero=Otto]` if he walks too.
- A line that is changed is a new line to every player.

## Not played yet
The answers to a talk (`?` in `scenes.txt`: the rules know no such effects), the shelf at the end of a won run (`end`), the bets and the keeper's
questions (`people.json`), the ten duo moves.
