---
name: drive-fight
description: Use when FragmentRPG is to be played, filmed or checked in Angel's Hytale client by computer use. Covers the grants, opening and leaving a world, the Claude window that lies over the game, keys and clicks, Game Bar recording, reading the server log, and putting back what a test changed.
---

# Drive a fight in his game

Only when Angel has said to take control, and never while he is away from the PC: the Claude app's window comes
up over the game whenever control is taken, takes clicks, and does not show in screenshots. Ask him to minimize it
first. `reference.md` beside this file has the standing text; the tech notes' "Driving a fight" has more.

1. **Grants.** The game resolves as `hytaleclient.exe`. Ask for the Game Bar and
   `Microsoft.Edge.GameAssist_8wekyb3d8bbwe!App` with it whenever that window exists, and for the system keys
   (Win+Alt+R). A grant drops after two hours without computer use; his Esc drops every grant.
   **Everything at once, at the very start**: the apps with the system keys first, then the whole screen
   (`computer_request_full_control`). A new request for keys or apps clears the leave for the whole screen, and each
   question waits until he looks at his phone (24 and 71 minutes on Dec 24). Never give the screen back between two films.
2. **Never open the game with `computer_open_application`**: it starts a second client that stops at an
   authentication error. The game is opened by him, or already open.
3. **The world.** RPGTEST opens by a double click on its tile in Worlds. Escape, then Quit to main menu (move the
   pointer onto it first) leaves it. Neither needs a question.
4. **Chat commands.** Return, type, Return; one command for each time the chat is opened. `/rpg fight`,
   `/rpg run [coop] [seed]`, `/rpg skip <stage>`, `/rpg win`, `/rpg stage`, `/rpg check <n> ...`, `/rpg stop`. On a journey: `/rpg journey new`,
   `/rpg journey here` (some twelve blocks before whatever waits next), `/rpg journey jump <land> <day> <stop> [seed]`, `/rpg journey night <land> <day>`. The last
   three write over his saved journey: copy `mods/Fragment_RPG/` of the world aside first and put it back with the world closed.
   `/rpg check 25 <a word of a boss's name>` shows its moments with its own company (about 17 s). A jump inside a land goes on in it; another land is reached
   through its gate or after `/rpg journey back`; a jump to a land's last day takes about 75 s to lay ("You are on no journey" until then), then `/rpg journey here`.
5. **Keys and clicks.** A number key counts only when it changes the slot in hand: look at which cell is raised
   first, and send the key with `hold_key` for 0.15 s. A cell can also be clicked. The Claude window lies unseen over the right of the picture: from about x 900
   of 1389 a click reaches nobody, so aim at what stands left of it. A batch whose waits add up to
   more than 50 s is refused whole.
   **On foot the pointer is locked**: a click fails ("The pointer is not where Claude moved it"). Walk with keys held, press F and the number keys, and use the chat; the pointer is free in a fight and on a page.
6. **Recording.** Win+Alt+R starts and stops the Game Bar; clips land in `~/mnt/Captures` in the VM. Record
   everything the session needs before the lock is released: the Game Bar's widget comes forward afterwards and
   refuses clicks.
7. **Reading what happened.** The newest `UserData/Saves/<world>/logs/*_server.log` has every line of ours. A click
   that did nothing is read there (check 15 logs each click) before the game is blamed.
   The client's own log, `UserData/Logs/<date>_client.log`, names every texture, particle system and clip it could not use:
   read its `WARN` lines after every play (tech notes, "What one play of 43 minutes showed").
8. **Studying a clip.** `tools/study/` in the VM: `fight_video.py` (timeline, contact sheets, sound levels),
   `camera_motion.py`, `still_frames.py`, `frame_strip.py`, `fight_flashes.py`, `hit_times.py`.
9. **Leaving.** Put back what the test changed, leave the world at the main menu if he is away, release the lock,
   and say what was seen and what was not.

Frames and clips of his game show Hytale's own art: they live on his PC or in a folder outside the repository.
