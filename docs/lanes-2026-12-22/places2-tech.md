# Facts the places2 lane read or found (Hytale 0.8.3, Dec 22)

Read from the lists the land and creature lanes took out of Assets.zip on Dec 21 and 22, or run on the real server here with stand-ins. None of it was seen on a client.

| Fact | Where |
|---|---|
| Whole cubes that give light of their own colour: `Rock_Crystal_<Red, Green, Cyan, Blue, Pink, Purple, White, Yellow>_Block` (#fa8, #ad9, #0bd, #8ae, #d9c, #c8f, #ddd, #eb7). Purple is dark to look at; Blue and Cyan are easily taken for each other | block assets, drawn |
| Their silent likeness, whole cubes with no light: `Soil_Clay_<Red, Green, Pink, White ...>`, `Rock_Runic_Blue_Brick` for the blue (the blue clay is navy and is lost on dark stone) | drawn side by side |
| `Rock_Shale_*` is a family of blue-grey stone (Cobble, Brick, Brick_Smooth, Brick_Ornate, Brick_Decorative with a carved diamond) that reads on grass, sand and snow alike; `Rock_Slate_Brick_Smooth` is the dark one beside it | drawn |
| Leaves (`Plant_Leaves_*`) have no body: one walks through them. A thicket hides what is in it and traps nobody | blocks.txt |
| `Wood_<kind>_Trunk_Stairs` is a stair of bark; `Wood_<kind>_Roots`, `Plant_Vine_Hanging` have no body; `Plant_Crop_Mushroom_Glowing_<Blue, Green, Orange ...>` give light and have no body | block assets |
| A log laid with turn 4 runs along z, with turn 5 along x (the bark's grain shows it) | drawn |
| The game has a fox: role and model `Fox`, 2.2 long, 1.3 high, clips Idle, Walk, Run, Sleep, Dig (0.4 s, goes round), TiltHead, Threaten, Howl, Alerted (each with `SFX_Fox_Alerted` but TiltHead and Dig) | creatures.json |
| Blocks of a site changed while it is played (`BlockSelection.place` with what was there before kept in order) are undone whole: marks of five stones switched seven times each, a plinth and a chest | SITESCHECK, on the server |
| Where a stop has room: over the 54 stops of the six kept lands a column is lost to a road or the land's end at none of them between 11 west and 11 east and down to 22 north; at 12 to 14 west 4 to 15 of them lose it, beyond 25 north 6, beyond 16 east 2 to 7 | `Room` in my tools |
| Light added to snow is snow: a ring on the ground for the snow land must be `BlendLinear`, not `BlendAdd` | our own arithmetic |

## For whoever tests here

- `/tmp/slim/t.sh` shows `ArchTest` red though nothing is wrong: ArchUnit leaves out test classes by their folder (`target/test-classes`), and `quickc.sh` puts them elsewhere. With `ArchTest` and the plugin's own classes alone on the path it is green (6 ok).
- `SoundTest` holds every sound of the group `way` to the time after which it is played again; a sound that is heard once needs another group (`places` is new, 2,400 ms at most).
- A switch for the server under `boot_here.py`: `JAVA_TOOL_OPTIONS=-Dfragment.rpg.plainsites=true` in the shell; the server says "Picked up".
- `boot_here.py trial meet <word>` takes one word that the stop's name must hold (`place`, `stones`, `fox`); a place with a game of its own is played well, badly, and left (answers 1, 2, 3).
