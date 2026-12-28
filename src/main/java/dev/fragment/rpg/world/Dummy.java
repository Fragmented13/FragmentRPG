package dev.fragment.rpg.world;

import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.List;

/**
 * The dummy in Nell's yard, for whoever wants to see what a move does: it stands in the ring as an enemy does, takes every blow, has nothing it is weak to, and never has a
 * turn. It is no creature of the rules: no journey meets it. Its look is clips.json's "Dummy", its body design/render/base7.py's.
 */
final class Dummy {
    static final String NAME = "Dummy";
    /** So many times the health of an enemy of its level, and so many turns it passes: more than anybody has the patience for. */
    private static final double STURDY = 40;
    private static final int PASSES = 1_000_000;

    private Dummy() { }

    static Unit unit(Rules k, RulesData data, Stage at, int heroes) {
        Skill none = data.enemy("Zombie").ai.getFirst().skill;                // a creature has to have a move; its turn never comes
        UnitDef d = UnitDef.creature(JsonParser.parseString("{\"name\": \"" + NAME + "\", \"w\": [4, 4, 1, 8, 1, 2], \"resolve\": 6, \"armour\": 9, \"ward\": 9, \"rank\": \"front\", \"speed\": 1, "
                + "\"ai\": [{\"move\": \"" + none.name + "\", \"weight\": 1}], \"role\": \"normal\"}").getAsJsonObject(), List.of(none));
        Unit u = Unit.enemy(k, d, at, k.NORMAL, false, heroes);
        u.sturdier(STURDY);
        u.skip = PASSES;
        return u;
    }
}
