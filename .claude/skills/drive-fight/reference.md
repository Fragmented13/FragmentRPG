# Driving Angel's game by computer use: the standing text

Moved word for word out of CLAUDE.md on 2026-12-16, when that file was cut to what every session needs.
The text is as it stood then; a line that is changed later is changed here.

- Computer use: a grant is dropped after two hours without computer use on the PC (Dec 6; not after a day), and a
  new one waits for Angel (14 and 22 minutes on Dec 6); his Esc stops it and drops every grant. The
  game resolves as `hytaleclient.exe` (by its full path if the name is refused). A Game Bar widget in front refuses
  every click until it is granted too (tech notes, "The game's update of 2026-12-04"): ask for
  `Microsoft.Edge.GameAssist_8wekyb3d8bbwe!App` with the game and the Game Bar whenever its window exists (it
  resolves as "not installed" while it does not), since nothing else gets past it once it holds the foreground. It
  comes forward again after a recording is stopped and the screen given back: record everything a session needs
  before releasing the lock. A batch whose waits add up to more than 50 s is refused whole. **Never open the game with
  `computer_open_application`**: it starts a second copy of the client, which stops at an authentication error
  (Dec 4). In a fight a number key only counts when it changes the slot in hand:
  look at which cell is raised before a click, and send the key with `hold_key` for 0.15 s (a plain key press is
  often lost by the game; Dec 5). Win+Alt+R records with the Game Bar (clips: `~/mnt/Captures` in the VM); the tech
  notes' "Driving a fight" has the rest.
  Staging a file under a name already used once sends the old bytes again: a new name every time, and check the hash.
  The Claude app's own window can lie over the game and take clicks while computer use's screenshots leave it out
  (Dec 12: clicks on the right of the picture reached nothing until he minimized it; I blamed the game first and was
  wrong). Ask him to minimize it before driving a fight, and read a click that did nothing in the server log (check
  15 logs every click it is sent) before blaming the game.
  Opening and leaving his worlds needs no question (Dec 12, 19:35: "you can open exit the game aswell, no need to ask
  me everytime"): RPGTEST opens by a double click on its tile in Worlds, and Escape, then Quit to main menu (the
  pointer moved onto it first) leaves it. Installing a build needs no question either (Dec 12, 20:00). The Game Bar's
  key (Win+Alt+R) needs the system-keys grant, which can drop on its own: ask for it again with the game's entry.
- Dec 24: he set it up so that the game can be driven while he is away ("go ahead and run hytale your self to test", 16:31; "Do whatever maybe it wont", 17:42), and it worked for an hour: the tech notes' "Driving his game without his hand on the mouse"
  has the table of what reaches the game and what does not. If the game is not open, its launcher (Hytale Launcher, PLAY) opens it; `computer_open_application` on the game itself still starts a second client that fails. The save of his own journey is
  copied aside before a test and put back after it, with the world closed. At the end: the recording stopped, the world left at the main menu, full control and the lock given back.
