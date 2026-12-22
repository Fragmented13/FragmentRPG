package dev.fragment.rpg.world;

/**
 * The cells of a land as its works and its dress see them: the game's own world (Cells), or a land kept in numbers for a
 * test or a picture. Ids are the reader's own; 0 is air. Plain: nothing of the game's in it, nor in Patch, Works, Dresser
 * and Lights, so that what they do can be held to its rules and drawn without the game.
 */
interface Blocks {
    /** What a block is to the works, as bits. SOIL: what one walks on (soil, rock, sand, ore, snow, ice). BODY: a foot meets it. WOOD: a living tree's own. CROWN: what hangs on one. LOW: growth that may stay on a floor. PLANT: any growth. */
    int SOIL = 1, BODY = 2, WOOD = 4, CROWN = 8, LOW = 16, PLANT = 32;

    /** The id of a cell: 0 for air, -1 where nothing is loaded. */
    int id(int x, int y, int z);

    /** Which way the block in a cell is turned, 0 for air. */
    int turn(int x, int y, int z);

    boolean wet(int x, int y, int z);

    /** A block's name by its id, "" for none. */
    String called(int id);

    /** A block's id by its name, -1 where this version of the game has none of that name. */
    int index(String name);

    /** What a block is (the bits above); asked for every cell, so it is kept by id. */
    int kind(int id);

    /** The same block with its light out, or -1 if it has no such state. */
    int dark(int id);

    /** The columns the body of a block covers when turned by quarters, {x, z} from its own cell: a sign or a bed is wider than that. */
    int[][] wide(int id, int quarters);

    /** The cells of a prefab that are made of what trees are made of, {x, y, z} from its ground block: posts of trunks and branches, a crown. */
    int[][] timber(String prefab, int quarters);

    /** The columns a prefab of the game's stands on when turned by quarters, {x, z} from its ground block: those with anything up to three blocks above it. */
    int[][] feet(String prefab, int quarters);

    /** All cells of a prefab that is nothing but growth without a body (a bush), {x, y, z, id, turn} from its ground block; none for any other. */
    int[][] growth(String prefab, int quarters);

    /** The lamps in a prefab turned by quarters: {x, y, z from its ground block, id, turn}, those alone that have a dark state. */
    int[][] lamps(String prefab, int quarters);

    /** The bits of a block, by its name and whether it is solid. */
    static int kindOf(String n, boolean body) {
        int k = body ? BODY : 0;
        if (body && (n.startsWith("Soil_") || n.startsWith("Rock_") || n.startsWith("Ore_") || n.startsWith("Sand"))) k |= SOIL;
        if (n.startsWith("Wood_") && (n.contains("_Trunk") || n.contains("_Branch") || n.contains("_Roots"))) k |= WOOD;      // not a house's
        if (n.startsWith("Plant_Leaves") || n.startsWith("Plant_Vine") || n.startsWith("Plant_Fruit") || n.startsWith("Plant_Moss")) k |= CROWN;
        if ((n.startsWith("Plant_Grass") || n.startsWith("Plant_Flower") || n.startsWith("Plant_Fern") || n.startsWith("Plant_Moss_Rug")) && !n.contains("Giant")) k |= LOW;
        if (n.startsWith("Plant_")) k |= PLANT;
        return k;
    }

    /** The columns a body from (x0, z0) to (x1, z1) covers, {x, z}, its own cell always among them. */
    static int[][] columns(double x0, double z0, double x1, double z1) {
        java.util.List<int[]> out = new java.util.ArrayList<>();
        for (int x = Math.min(0, (int) Math.floor(x0 + 0.05)); x <= Math.max(0, (int) Math.ceil(x1 - 0.05) - 1); x++)
            for (int z = Math.min(0, (int) Math.floor(z0 + 0.05)); z <= Math.max(0, (int) Math.ceil(z1 - 0.05) - 1); z++) out.add(new int[]{x, z});
        return out.toArray(new int[0][]);
    }
}
