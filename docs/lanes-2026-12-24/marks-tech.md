# Facts for docs/tech-notes.md (0.8.3)
- `Soil_Grass_Burnt` and `Soil_Grass_Cold` are tinted by the biome: in his film of Dec 23 they showed as bright green cells on brown ground. `Soil_Dirt_Burnt` and `Rock_Ice_Permafrost` stand in for them in `ground.json`; how those two look in his game is not seen yet.
- Two faces of one model in the same plane, one over the other, fight for the depth in our own renderer (a coin made of crossed boxes of one thickness). Boxes that cross are given thicknesses that differ by a texel. Whether the client does the same was not tried.
