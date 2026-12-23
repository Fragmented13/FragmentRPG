# REPORT: the voice (agent `voice`, Dec 22, 2026), branch `lane/e-voice`

**In one line:** a first run begins with three strangers at the gate whom the player gathers on foot, the road's keeper answers what they ask him, and from
then on the band and the keeper say a short line now and then, on a caption with a face and a name. For Angel: `story/board/board.png` (1080 wide).
Tested, not booted, not seen in the game.

## What is made
| Piece | Where |
|---|---|
| Who speaks when, on foot and in fights, held by tests | `stage/Voice`, `stage/Story`, `stage/Saying` (what shows at a moment) |
| The meeting at the gate | `foot/Meeting` (plain), played by `world/Voices` with the band's bodies |
| The one way to say anything: `Speech.of(player).say(who, line, ms)` | `world/Speech`, `world/SpeechHud` |
| The caption: a HUD of its own in a folder of its own | `Say/Say.ui`, `Say/Art/*`, `rpg/speech.json`, all by `tools/speech_ui.py`; the keeper's portrait by `design/render/tally5.py` |
| The listener for `OnFoot` | `world/JourneyEar`; hooks marked `// voice`: 10 lines in `Battle`, 7 in `OnFoot`, 4 small methods in `Band` |
| What a player has heard, kept between runs | `voices/<uuid>.json` in the plugin's data folder |
| `/rpg voice all / bosses / off / again` | `RpgCommand`, open to players |
| The texts: 321 lines of the keeper, 578 of the band, 112 talks and 11 at the shelf | `design/story/*`, `docs/design/voice.md` says how a line is written |

## The first two minutes (`MeetingTest` walks them; times from `VoiceRun`)
| When | Who stands where, what he does | What is said (never more than eight words) |
|---|---|---|
| 0:00 | He arrives at the back of the clearing and looks through the stones. Three people stand about on their own, a "?" over each: one 4 left of the way, one 4 right and further on, one by the left lantern. Each does what is theirs (Nell holds her shield up, Linnet and Cobb sit, Kit looks the wrong way, Amos kneels at a track) | The line on top: "Three strangers at the gate. Say hello." |
| 0:03 | He comes within six steps of the first. They turn to him, their name comes up | Nell: "You're going in there? On purpose?" (lost her nerve) |
| 0:07 | They fall in behind him | "Fine. I'll go first. Oh no." The line: "Two more to meet." |
| 0:10 | The second; whoever walks with him already greets them | Hester: "I was here first. We can discuss it." Nell: "Oh good. More people. Stay close." |
| 0:20 | The third | Cobb: "Are you bleeding? No? Then good morning." |
| 0:29 | The four stand together | Tally: "Four strangers. One morning. I didn't call you." One of them: "Who's that? Speak up. I'm busy." Tally: "I'm Tally. My road. You play against me." |
| on the road | 16 steps on, and 40 steps on or after the first fight | "What do we win?" "What you lost. It's at the far end." Then "And if we fall?" "You get up again. Once." |
| the first night | He comes to the fire; six seconds later two of those who sit there talk, or one of them to him. Whoever he walks up to has a word for him | the 40 first talks, 10 more to the player himself |
Nobody is held up: who runs straight through is followed by all three, who calls "Wait!", and hears the rest later. In a later run whoever knows him joins at once.

## How it was checked
- `VoiceTest` (21): whole runs, looked at every tick as the screen would be: one voice at a time, nobody twice in ten seconds, never over a told blow or a
  boss's scene (`lane/a5-bosses`' beats and cues are known by their names), no line twice in a run, a talk only for two who are there and awake, quieter with the runs.
  Tried in a scratch clone with `lane/a5-bosses` merged in (e8d53a8): 24 of its real scenes in one run, 150 lines, none of them over a scene.
- `MeetingTest` (10): who listens, who runs past, who stands still, who reads on with F (not kept waiting), who has been here before; under a minute; a fight in
  the middle of a question; voices off.
- `SpeechTest` (9): only constructs the fight's `.ui` files use, every command hits the markup, every one of 1,100 lines fits its plate and lies between the
  fight's panels, everybody has a face, a voice that fails breaks no fight, the files are what their generators make.
- A first run says 138 to 151 things in 70 to 80 minutes (five seeds), one every 31 s; the 26th run 71, one every 70 s.
- Every line was read aloud once. Changed or cut: whatever explained, and Barnaby, Otto and others where they talked like old men. Barnaby is still polite.
- The whole suite on the last commit (701ff7d, `main` at 2a6e66f merged in): 765 tests in 71 classes, none failing. That is without `rules.TablesTest`, which the shared
  Maven has left out since 09:13; its 23 passed in my run of 08:45, before `main`'s last ten commits came in. This lane changes nothing under `rules`.

## First boot (what only a boot or the client can show)
| What | How to see it | How to switch it off |
|---|---|---|
| A second HUD beside the fight's (key `FragmentRPG:Speech`) and its `.ui` file. The fishing plugin shows three at once in his client; ours never did | `/rpg voice again`, `/rpg journey new`: the first stranger speaks. The log says `says Nell: ...` for each line that showed | `/rpg voice off`: the HUD is only made when a line shows |
| The three at the gate stand where they should, in their poses, on level ground; none in a stone | the same | the same: they still wait, without a word, and join as he comes |
| The caption's place over the bar and over what F says on foot; the letters' width | a fight, and the camp | `TOP`, `TOP_FOOT`, `MARGIN` in `tools/speech_ui.py` |
| Reading pace (1.1 s and 62 ms a letter) and how often anybody speaks | his word on it | `design/story/people.json` "voice" |

## What the lead must do
1. Merge it whenever you like: into `main` as it is now it goes without a conflict, and so it does with `a3-hud`, `a5-bosses` and `c-land`. Together with `lane/c-foot` the
   only conflict is `OnFoot.java`: take c-foot's file and run `python3 /home/claude/swarm-2026-12-21/story/merge/hooks_on_foot.py <repo>/src/main/java/dev/fragment/rpg/world/OnFoot.java`.
   It puts the hooks in and stops loudly if a line it looks for has changed. Tried in a scratch clone against 230f08b: compiles, 73 tests of both lanes pass. With it the
   walk's top line says the meeting's goal while it lasts, the guide's 20 second call waits until the four are together, and a hero who calls is also on the caption.
2. When the interface lane's faces are in the kit (`Face_Nell` ...) the caption takes them by itself; until then it shows the class's mark.
3. Tell Angel in the chat that the keeper is called Tally and the road the Last Mile (Claude's call of Dec 21, his to overrule), with the board.
4. `docs/index.md`: "Who speaks, when, and how a line is written: `docs/design/voice.md`". `docs/tech-notes.md`: from `TECH.md`.

## Ideas, one line each
- The party's plates on foot could show only who has joined. A small sound a speaker as the caption comes up. The answers in 42 talks, once the rules know what they are worth.
  The shelf at the end of a won run, his name, the bets and the keeper's questions are written and not played.

**Text addressed to agents:** none in the files I read.
