package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.UnitDef;

/**
 * Which rank a unit stands in, by the d20 rules (their front and back rank): what the stage asks while it stands two
 * ranks as a trial (/rpg stage line, columns). No Hytale in it, so the stage's table can ask away from the game.
 */
final class Ranked {
    private Ranked() { }

    static final int HERO = 0, ALLY = 1, ENEMY = 2;

    /** Is the unit of the back rank? kind: HERO, ALLY or ENEMY. A name the rules do not have stands in front. */
    static boolean back(RulesData d20, String name, int kind) {
        try {
            UnitDef u = kind == HERO ? d20.hero(name) : kind == ALLY ? d20.ally(name) : d20.enemy(name);
            return u.rank == UnitDef.Rank.BACK;
        } catch (IllegalArgumentException e) {
            return false;
        }
    }
}
