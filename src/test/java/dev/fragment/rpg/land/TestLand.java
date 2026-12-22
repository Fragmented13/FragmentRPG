package dev.fragment.rpg.land;

/** A whole land's road for the tests of who walks it (package foot), or null where the land has none. */
public final class TestLand {
    private TestLand() { }

    public static Trail road(long seed) {
        return Trail.find(Lands.rolling(704, 160, seed), Trail.LAND, seed);
    }
}
