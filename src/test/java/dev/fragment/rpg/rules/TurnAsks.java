package dev.fragment.rpg.rules;

import java.util.List;

/**
 * The two asks of C3 standing in a fight, for the interface's pictures and checks (HudScenes, UiMarkupTest): Second
 * Sight (the Healer's flip on the Bear's miss) and Thread Turner (her flip on a Trork Chieftain's or an Aberrant
 * Brute's hit), as PoolsTest makes them on loaded dice.
 */
public final class TurnAsks {
    private TurnAsks() { }

    /** A fight waiting on an ask: its roll is fight.roll(), the holder fight.waiting(), the die fight.turnDie(). */
    public static Fight secondSight() {
        Unit hl = PoolsTest.hero("Healer"), br = Unit.ally(PoolsTest.K, PoolsTest.D.ally("Bear"), 9), zb = PoolsTest.foe("Trork Warrior");
        Fight f = PoolsTest.side(List.of(hl, br), List.of(zb), 2);
        hl.flips = 2;
        zb.hp = 1;
        hl.mods.add(new Mod("ALLY_FLIPS", Mod.Op.ADD, 1));
        f.attackNow(br, List.of(zb), PoolsTest.D.strike());
        return f;
    }

    public static Fight threadTurner(String foe) {
        Unit hl = PoolsTest.hero("Healer"), wr = PoolsTest.hero("Warrior"), zt = PoolsTest.foe(foe);
        Fight f = PoolsTest.side(List.of(hl, wr), List.of(zt), 17, 17);
        hl.flips = 1;
        hl.mods.add(new Mod("FOE_FLIP", Mod.Op.SET, 1));
        wr.hp = 30;
        f.attackNow(zt, List.of(wr), PoolsTest.D.skill(foe.equals("Trork Chieftain") ? "Crush" : "Bite"));
        return f;
    }
}
