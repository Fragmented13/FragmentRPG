package dev.fragment.rpg.rules.foes;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Unit;

/** For a scene ({@code rules.FoesScene}): a creature joins another's side at once, as the checks have it happen. */
public final class JoinsNow {
    private JoinsNow() { }

    public static void join(Fight f, String name, Unit like) {
        Between.join(f.ring(), name, like, 1.0, false, true);
    }
}
