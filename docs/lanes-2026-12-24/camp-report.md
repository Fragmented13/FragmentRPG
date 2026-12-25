# y9-camp: the places, the camp as the band's own, the ways in

Branch `lane/y9-camp`, worktree `/home/claude/wt/y9-camp`, on `join/090` (378d51ac). For Angel's phone, our own drawing on stand-in blocks: `before_after.png`, `fork_before_and_now.mp4`, `camp_three_nights.mp4`, `trophies_turning.mp4`. Facts for a programmer: `TECH.md`.

Nothing of this was seen in his game.

## The five emptiest places, worst first

I drew every kind of stop in the three lands by day and by night and looked for what says nothing.

| | What was wrong | What stands there now |
|---|---|---|
| 1. The fork | A bank of dirt. No way to be seen, and in three of the 21 forks I measured two ways met again within 24 blocks | A frame over all the ways, a painted sign over each, lamps hung low between them, lamp posts on the way to it. No two ways meet within 28 blocks |
| 2. The wolf den | A dark stone table, nothing to look at | A hill with a black mouth, skulls over it, three pairs of eyes inside, the shepherd's pen and lamp beside it |
| 3. The runaway | Dark bushes and a log | A hide on poles, and what he took: a chest of gold, a portrait, silver candles, a crown on its cushion, somebody's red chair |
| 4. The fallen climber | Rubble and a stump of rope | A sheer face, the torn rope hanging from its peg, his lamp and pack at its foot |
| 5. The rock spring | A slab and a strip of water | Water falling from a cleft into a basin, lit |

Then for **every event**: short turf where one looks (never tall grass), trodden ground before the thing itself, light by night. The cold forge has a chimney. The miner stands before the fall and no longer inside it.

## What else there is

| Part | What he sees |
|---|---|
| Signs on the road | A signpost at the way to every event, find, trader, shrine and camp, read from the clearing before. **Fights have none**: some of them are hidden |
| Steps | Every step of every road is a half block, so it is walked and not jumped; in the cold land of its own stone |
| Signs in camp | One over each station, with a candle or lamp on the way to it |
| The band's corners | Four beds, each in its class's cloth, each with its owner's things: hat and books, axe and block, basket and lantern, armour, quiver. One sleeps in one's own bed |
| Trophies | 22 of them. Every kind of creature beaten leaves one, and it hangs at the next camp; bosses have the first places |
| More every night | Second night of a land: flags, a fuller table. Third: banners and more |
| Home | The band's banners at the way in, the road's sign at the gate, a sign over the yard and one over the market, flags between the stalls. The rest of home needed nothing from me |

55 block models of our own (`design/render/camp6.py`), 2.1 MB in all.

## How it was checked

- **Looked at**: every part above in the three lands by day and by night with the offline renderer, two to four rounds each. The home at stages 1, 4 and 5.
- **Tests** of the classes I touched and of all that lays or walks a land: 277 green, 0 failed (`SitesTest`, `LandsTest`, `LandOnPaperTest`, `DrawnTest`, `LightsTest`, `ShotOnPaperTest`, `FolkTest`, `HomeTest`, `TrailTest`, `CorridorTest`, `JourneyTest`, `RunSavesTest`, `OldSavesTest`, `SwitchesTest`, `LookTest`, `PropAssetsTest`, `WornAssetsTest`); after the last change to the road's steps the seven of the land once more, 75 green. New: `CampTest`, 4 green (a sign for every kind of stop, a corner for each of the four in every camp, one trophy for every creature, the bosses' stay when there is no room). The whole suite was not run.
- `new_to_client.py 3d0eedd`: 0 things his client has never read from us.
- `boot_here.py pack`: 0 faults, exit 0.
- `boot_here.py journey --quick --until 2.1.2`: a robot walked a whole land and into the next on the real server, 0 lines that speak of a fault. In a second one through the first night the server read the camp back: `the camp is theirs: 12 of 12 things stand, 5 creatures beaten`.
- Drawn places still find room: over 7 lands the camp fits 18 of 18 times as before; of 63 stops each, the five places fit 52, 59, 52, 54 and 53 times (before 52, 61, 52, 56 and 52).

## What only his game can show

1. Whether the signs are bright enough by night. They glow a little always; the offline light is only like the game's.
2. How walking up the half steps feels, and whether the band's feet sit right on them.
3. Whether the den's mouth is dark enough for the eyes.
4. The word under each sign beside the sheets of `y10-road` at a fork: it may be said once too often. If so, take the word away and leave the sign.
5. The first look at a camp: 21 to 26 block models of ours are shown there that he has not seen before.

## What the lead must know to merge

- **Touched outside the look**: `Journey.java` keeps a list of the creatures beaten (a record, no rule; saved as `"beaten"`, an old save reads as none). `Trail.java` lays the ways of a fork elsewhere, so a film or a test that names a place on such a way by numbers is off. `Site` has one more field, `rooms`.
- `worn4.py export` calls `camp6.export()`.
- Off by hand: `-Dfragment.rpg.camp=false` (no signs on the road, no beds, no trophies).
- `folk.json` is unchanged; the people stand where they stood, only the miner a block further out (his place comes from the plan).

## What the docs should gain

- `docs/tech-notes.md`: from `TECH.md`, "The road" (half blocks, the server's solid test) and "Our blocks of the camp".
- `docs/index.md`: a row "The camp's things, the signs, the trophies: `design/render/camp6.py`, `world/Camp.java`".
- The skill `mock-tools`: `camp6.py`, and that `stand9.py` in my folder draws a scene with nothing of the game's in it. It is worth moving into `tools/`.

## If there is a second round

- The five drawn places (robbers' camp, ruin, seam, stones, fox) were looked at and left as they are.
- The den's words speak of wolves; one lies on the road. A second one in the mouth would be better (`folk.json`).
- In my pictures a tall lamp's pole stands in the middle of the first view at the way in of most stops. It lights the road, but it would be better two blocks to the side.
