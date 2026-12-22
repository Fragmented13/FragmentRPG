package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Tricks;

import java.util.List;

/** The steps of a scene of the lands' creatures ({@code rules.FoesScene}) in a fight growth plays: what only this package can call. */
public final class FoesInGrowth {
    private FoesInGrowth() { }

    public static void round(Fight f, RulesData data) {
        Tricks.roundStarts(f.ring());
        f.field().rounds.theFallen();
        for (Unit e : f.foes) while (e.hp > 0 && e.intents.size() < e.acts()) e.intents.add(Intent.choose(f.k, data, e, f.party, f.foes, f.rng));
    }

    public static void upkeep(Fight f, Unit u) {
        f.field().rounds.upkeep(u);
    }

    public static void attack(Fight f, Unit u, List<Unit> at, Skill s) {
        Attack.attack(f.field(), u, at, Move.full(s), false, null);
    }

    public static void acts(Fight f, Unit e) {
        f.field().rounds.enemyAct(e);
    }

    public static void fallen(Fight f) {
        f.field().rounds.theFallen();
    }

    public static void put(Fight f, Unit by, Unit t, UnitDef.Rank rank, String src) {
        Bodies.put(by, t, rank, f.field(), src);
    }
}
