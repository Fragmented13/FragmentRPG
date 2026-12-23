# New facts from the lane `foes3` (Dec 22), for the tech notes

Seen on the real server of 0.8.3 here (stand-ins for the game's files); nothing of it was seen in the game yet, unless it says so.

**A pattern on a bar whose length is set by code.** A bar's fill is a 9-patch, whose middle is stretched, so a hatching in it would be
pulled apart with every width. The wound is laid the other way round: the hatch stands at full length in the markup (hidden until there is one) and a
second patch in the colour of the empty bar (`FillRoom`) covers it from the left, its width set as the health's is (`BattleHud.partyWound`:
`#RpgP#HpWound`, `#RpgP#HpRoom`). Only Anchor, Visible, Text, Style.TextColor and Background are set, as everywhere.

**A list of plates of two heights.** A plate with a trick's word is taller than one without. The markup holds the hidden label in every row; code gives
each row its Anchor from what stands above it (`BattleHud.foeRects`), and whoever asks where a plate is (the marks beside it, a click) asks there too.

**A body that is to be seen only in its seat.** The server gives a new entity to the clients in the tick it is made, and its seat is known a tick later (the
side is laid out again with it). So it is made eight blocks under the floor and put into its seat with the first `setPosition` after that. Whether the client draws a
slide between the two is for the first boot to say (a move of eight blocks in a tick).

**A robot does not fall.** With no client nobody works out gravity: a robot stands where the world's spawn point put it, one block above the grass in the boot's flat
world, and a fight refuses the spot ("no block under it"). `Wander.stand` (a Teleport) puts it down; `FilmCheck` does so first, and asks again until the ground about it is loaded.

**The lands' bosses are common creatures to the rules** (`Unit.role` NORMAL), so whatever goes by the role had nothing for them: scenes, the star beside a name, the voice's lines.
`moments.json` holds which they are (`as`: `boss`, `mini`; `Moments.role`).

**`boot_here.py film [1 | Spider]`** plays `/rpg check 21 foes` with nobody looking (`-Dfragment.rpg.film`), and says every name of the game's that had to be left out. `BOOT_PORT` lets two lanes boot
at once.

**What a body wears and the lines between two** came from lane `forms` as they were: 14 more models of `Rpg_Worn_*` / `Rpg_Line_*` and nine effects `FragmentRPG_Look_*` (a tint of two colours, 3 s, put on again every 2 s)
needed no new code.

**Two cue lists of one fight can differ in order.** The stage goes through a moment's units as an `IdentityHashMap` hands them out, and that follows the identity hashes of that start of the machine: what two bodies
do at the same millisecond may be written the other way round. Nothing on the screen depends on it, but a test that compares a written cue list with a fresh one must not count it (`FoeTakesTest.ordered`).

**Holding two builds against each other** (`foes3/work/Cmp.java`, `cmp.sh`): one source compiled against the classes of each tree plays whole journeys with the simulated player and writes every cue with every field;
`cmp` on the two files says whether a switch that is off is really off. 148 fights take about a minute a tree.
