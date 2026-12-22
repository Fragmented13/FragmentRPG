---
name: verify-before-done
description: Use before FragmentRPG work is called done, fixed, passing, booted, installed or seen, and before a number is stated. Gives what proves each kind of claim. Adapted from the verification skill of obra/superpowers (MIT) with this project's own checks.
---

# Proof before "done"

A claim is made only with its proof read in this session. No "should", no "probably": the command, its output,
then the claim, worded for exactly what was proven.

| Claim | What proves it | Not enough |
| --- | --- | --- |
| The tests pass | `mvn -q test` ended with no failure, read now | An earlier run; a part of the suite |
| The model's checks pass | `python3 tools/check_d20.py`: its count and "0 fail", read now | "It ran" |
| The odds are right | `python3 tools/odds_d20.py`: "0 differ", read now | The model's own count alone |
| The packages keep apart | `ArchTest` green (it reads the compiled classes, with a control) | A grep for imports |
| The port equals the model | The fixture tests green after the fixtures were made again from the model | Tests green on old fixtures |
| A clear rate is N% | The simulator's own line for that party at 1,000 runs | 500 runs; a number worked back from another |
| The build is good | Both boots in the PC's VM: the validation boot with no FAIL, the full boot with exit 0 and our lines in the log | A jar that packaged |
| It boots here | `tools/boot/boot_here.py`: `pack` 0 faults and exit 0; `journey` with 0 lines that speak of a fault. Said as "booted here, on stand-ins" | Tests green; and it is no proof that a name of the game's is right or that the client takes a file |
| The file arrived | The sha256 on the device equals the one here | A commit call that returned |
| It is installed | The jar is in `UserData/Mods/` with that hash, the old one in `old_versions`, the world was closed | Staged |
| It works in the game | Seen in his game in this session: a screenshot or a frame of a recording, or the server log's lines for it | Booted; tested; "0.1.30 flew the bolt in 60 ms and I had called it done" |
| It looks right | Angel said so, in his words | Claude's own eyes on a board |
| A Hytale name is right | `javap` on the jar we build against, or the entry in Assets.zip | A doc page; another mod's code; memory |
| A link or a source says X | The page opened in this session | A search snippet; an agent's report |
| An agent did the work | The diff, the tests run again here, the files it names | Its report |

Word the claim by its proof: "booted, not seen in the game"; "tested, not booted"; "measured on 500 runs". When
a proof is missing, say which, and leave the task open.
