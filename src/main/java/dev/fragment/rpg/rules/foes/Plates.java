package dev.fragment.rpg.rules.foes;

import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.Map;

/** What a player reads of a creature: its sentences, and the word on its plate. */
final class Plates {
    private Plates() { }

    static String many(int n, String what) {
        return n + " " + what + (n == 1 ? "" : "s");
    }

    /** The sentences for this creature as it stands (a boss's second half has its own), with its numbers filled in; more: the small print. Null: there is none. */
    static String says(Rules k, RulesData data, Unit u, boolean more) {
        Foes.Creature c = k.foes().creature(u.name);
        if (c == null) return null;
        boolean second = c.then() != null && (u.trk == Trick.KNEEL && u.tk.n == 2 || u.trk == Trick.FEAST && u.tk.on);
        String line = more ? c.more() : second ? c.then() : c.spread() != null && k.AIM_SPREAD != 0 ? c.spread() : c.text();
        if (line == null) return null;
        for (Map.Entry<String, double[]> e : c.n().entrySet()) if (e.getValue().length == 1) line = put(line, e.getKey(), e.getValue()[0], u);
        if (u.trk != Trick.DISH) return line;
        Unit m = null;                      // the dinner is the Feastmaster's: the one it brings it to, or outside a fight one of its stage
        if (u.team != null) for (Unit f : u.team) if (m == null && f.trk == Trick.FEAST) m = f;
        if (m == null) m = Unit.enemy(k, data.enemy("Feastmaster"), u.madeAt, k.BOSS, true, u.madeFor);
        return put(line, "dish", m.tk.kind.num("dish"), m);
    }

    /** Two of the numbers are shares of the creature's health, and are read as health. */
    private static String put(String line, String key, double v, Unit of) {
        boolean health = key.equals("feed") || key.equals("dish");
        return line.replace("{" + key + "}", health ? String.valueOf(Stats.round(v * of.maxHp)) : v == (int) v ? String.valueOf((int) v) : String.valueOf(v));
    }

    /** The trick's word on its creature's plate now, 22 letters at the most, or null. (A told blow's own words are not in here.) */
    static String word(Unit e) {
        State t = e.tk;
        if (e.trk == null || e.hp <= 0) return null;
        String at = t.who != null ? t.who.name : null;
        return switch (e.trk) {
            case SPEAR -> t.on ? "Unarmed" : null;
            case CHANT -> t.on ? "Chants" : null;
            case THREAD -> at != null ? "Holds: " + at : null;
            case AMONG -> e.at == UnitDef.Rank.AMONG ? "In your back row" : null;
            case LINE -> !e.intents.isEmpty() && e.intents.get(0).skill.name.equals("Stampede") ? "Paws the ground" : null;
            case SPORES -> t.left > 0 ? "Spores: " + many(t.left, "turn") : null;
            case KNEEL -> t.n == 1 ? "On his knees" : null;
            case NERVE -> e.cower > 0 ? "Scared" : null;
            case LOOT -> t.what == null ? null : t.left > 1 ? "Gone in " + many(t.left, "turn") : "Gone next turn";
            case STUCK -> t.on ? "Pick stuck" : null;
            case DOOR -> t.left > 0 ? "Door: " + many(t.left, "hit") : null;
            case PULLS -> at != null ? "Pulled: " + at : null;
            case IRON -> "Heat " + t.n + " of 3";
            case FEAST -> t.on ? "Throws goblins" : null;
            case DISH -> "Brings dinner";
            case HATCHES -> t.left > 0 ? "Hatches in " + many(t.left, "turn") : "Hatches now";
            case UNDER -> !t.on ? null : at != null ? "Under: " + at : "Under the ground";
            case INSIDE -> "Carries a Larva";
            case MIST -> t.on ? "Solid" : "Mist";
            case STARE, WITHIN -> at != null ? "Stares: " + at : null;
            case WAY -> "In the way";
            case LEARNS -> t.what != null ? "Knows: " + t.what : null;
            case STONE -> t.on ? "Sword: " + many(t.left, "hit") + " left" : "Stone";
            case FED, FUSE, FIRE, BOTH, CALLS, WEAKEST -> null;
        };
    }
}
