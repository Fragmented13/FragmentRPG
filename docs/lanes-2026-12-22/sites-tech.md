# Facts the sites lane read or found (Hytale 0.8.3, Dec 22)

Read from the lists the land lane and the lane's first agent took out of Assets.zip on Dec 21 and 22 (6,247 block names with their bodies and lights, 4,201 prefabs). None of it was seen on a client.

| Fact | Where |
|---|---|
| `Trees/Oak/Stage_7/Oak_Stage_7_001`: the great oak that stands on its roots. 41 by 32 columns, wood down to 11 under its ground block and up to 42 over it. Under it is a hollow about 7 by 11 whose door is 1 to 4 high, 7 south of its ground block | prefab |
| A turn is one number for all three axes: yaw + 4 pitch + 16 roll, in quarters. 4 and 5 lay a trunk, a beam or a rope along z and x; 8 hangs a spike upside down | block rotation |
| A stair of turn 0 has its low side to the south (one climbs north), 1 to the east, 2 to the north, 3 to the west | block models |
| `Cloth_Roof_*_Shallow` covers two columns and falls one: rows of it stand two columns apart, each one lower | hitbox `0 0 -1 .. 1 1 1` |
| `Soil_Mud` is lower than a block (its box ends under 0.9): no bed for water, which would run | block body |
| `Deco_Bone_Full` is a whole cube, `Deco_Bone_Spine`, `Deco_Bone_Ribs`, `Deco_Bone_Spike` are models; the game's own great bones (`Rock_Formations/Fossils`) are built of the cube alone | block assets |
| `Rock_Crystal_Cyan_Block` is a whole cube like the yellow one the beacons use | block assets |
| `Rock_Magma_Cooled` gives no light of its own: embers need our fire beside them | block lights |
| A natural Gumboab in the steppe has over 5,000 pieces of wood: `Works.fell` takes 5,000 at the most within 16 blocks, and the rest would hang. Trees of more than 1,800 are left standing now (`PlacePlan.fits`) | steppe-22 |
