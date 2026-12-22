package dev.fragment.rpg.world;

import org.joml.Vector3d;

/**
 * Which way lies open: the land's own part of leading a player (its lamps, the mist and the brambles in a shut mouth, what stands
 * tall over a clearing). The land's branch (lane/c-land) brings both with these very signatures in Sites; where the two
 * branches are joined the two bodies here become {@code Sites.next(r, i, way)} and {@code Sites.tall(r, i)}, and nothing else changes.
 * The tall golden light, the marks and the hand that turns him round are the walk's own (Beacon, WayHud, foot.Guide).
 */
final class Opens {
    private Opens() { }

    /** Clearing i is what waits next: its way opens and is lit, everything beyond is shut and dark. way: the mouth of the fork he has taken (0 the leftmost), or -1. i below 0: all dark. */
    static void next(Realm r, int i, int way) {
        // Sites.next(r, i, way)
    }

    /** Where the light over clearing i hangs, well above the trees, or null while it is not known. */
    static Vector3d tall(Realm r, int i) {
        return null;                                        // Sites.tall(r, i)
    }
}
