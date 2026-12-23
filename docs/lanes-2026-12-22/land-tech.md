# Engine facts the land lane read (Hytale 0.8.3, Dec 22)

Read from the server jar, its sources jar and the asset files; none of it was seen on a boot yet unless it says so.

| Fact | Where |
|---|---|
| Every lantern, lamp and torch has a state `Off`: `BlockType.getBlockForState("Off")`, a block of its own named `*<Name>_State_Definitions_Off`. `Furniture_Frozen_Castle_Lamp` has none, only colours | block assets |
| `Rock_Crystal_Yellow_Block` is a whole cube that gives light (`#eb7`): it is seen from any distance, a flame is not | block assets |
| A particle system is drawn up to `CullDistance`, 40 blocks unless it says otherwise: smoke and flames of a far stop do not show, glowing cubes do | particle assets |
| `BlockSelection.place(null, world, pos, null)` gives an undo that keeps only the selection's own position, not `pos`: add `pos` to it (`before.setPosition(before.getX() + x, ...)`) before it is placed again | `BlockSelection` |
| A prefab whose lowest layer is its anchor's layer (most bushes, young birches: 27 of 32 looked at) is set by the game one block above the ground block; set with its anchor on the ground block it stands in the ground, so such a one is lifted by one | prefab files |
| `addFluidAtWorldPos(x, y, z, Fluid.EMPTY_ID, 0)` takes water away; a block that is fully solid takes it away by itself (`FluidTicker.isFullySolid`) | `BlockSelection`, `FluidTicker` |
| The body of a block, turned: `BlockBoundingBoxes.getAssetMap().getAsset(type.getHitboxTypeIndex()).get(rotation).getBoundingBox()`; a lumberjack's sign is two cells wide | `BlockBoundingBoxes` |
| All prefabs (195) and blocks (161, counted again this afternoon) named in `rpg/lands.json` and `rpg/sites.json` exist in 0.8.3's assets | read by script |
| A fight's camera backs off at most 1.46 times over 2,199 formations (four of the band against one to five enemies); the enemies' last rank reaches 10.8 ahead of the fight's middle, the band 5.6 behind it: so a fight's middle lies 2.5 west of its clearing's | `Stage.columns` |
