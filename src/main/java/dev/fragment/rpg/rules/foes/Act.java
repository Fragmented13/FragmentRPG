package dev.fragment.rpg.rules.foes;

import com.google.gson.JsonObject;

import dev.fragment.rpg.rules.Skill;

import java.util.Locale;

/**
 * A move of the lands' creatures ({@code foes.json}, "moves"): an attack as any other, or something only its maker's trick knows ({@link #doing};
 * its kind is then {@link Skill.Kind#TRICK}).
 */
public final class Act extends Skill {
    /** What a move that is no attack does. */
    public enum Doing { ATTACK, KNEEL, CHANTS, REST, SPORES, SPROUT, RISE, PACK, FLEE, BELL, SERVE, HATCH, BURROW, DRIFT, CALL, REACH;

        final String id = name().toLowerCase(Locale.ROOT);
    }

    /** A move to be. */
    static final class Draft extends Skill.Draft {
        Doing doing = Doing.ATTACK;
        boolean firm, close;

        /** Every field as the model's S() and FIELDS have it when the file says nothing. */
        Draft(Skill any) {
            super(any);
            cost = wind = brace = 0;
            turns = 2;
            mult = 1.0;
            chance = grazeKw = riderOff = overheal = shareShield = 0.0;
            magic = aimWeak = arrow = thrown = leap = blunt = restBestSide = omen = false;
            kw = payoff = null;
            element = null;
            area = null;
            target = Target.ONE;
            kind = Kind.ATTACK;
            cleanse = java.util.List.of();
        }

        Draft(Act a) {
            super(a);
            doing = a.doing;
            firm = a.firm;
            close = a.close;
        }
    }

    public final Doing doing;
    /** A told blow that nothing breaks: it is told, and nothing is counted down. */
    public final boolean firm;
    /** A spell that is no shot: its maker casts it from the front rank as well. */
    public final boolean close;

    Act(Draft d) {
        super(d);
        doing = d.doing;
        firm = d.firm;
        close = d.close;
    }

    /** One entry of the file's moves; any: a skill to begin from (every field of it is set anew). */
    static Act read(JsonObject o, Skill any) {
        Draft d = new Draft(any);
        d.name = o.get("id").getAsString();
        for (Doing x : Doing.values()) if (o.has("kind") && x.id.equals(o.get("kind").getAsString())) d.doing = x;
        d.kind = d.doing == Doing.ATTACK ? Kind.ATTACK : Kind.TRICK;
        d.magic = o.has("stat") && o.get("stat").getAsString().equals("magic");
        if (o.has("mult")) d.mult = o.get("mult").getAsDouble();
        if (o.has("target")) d.target = Target.valueOf(o.get("target").getAsString().toUpperCase(Locale.ROOT));
        if (o.has("kw")) d.kw = Keyword.valueOf(o.get("kw").getAsString().toUpperCase(Locale.ROOT));
        if (o.has("turns")) d.turns = o.get("turns").getAsInt();
        if (o.has("element")) d.element = Element.valueOf(o.get("element").getAsString().toUpperCase(Locale.ROOT));
        if (o.has("area")) d.area = Area.valueOf(o.get("area").getAsString().toUpperCase(Locale.ROOT));
        String reach = o.has("reach") ? o.get("reach").getAsString() : "";
        d.arrow = reach.equals("arrow");
        d.thrown = reach.equals("thrown");
        d.leap = flag(o, "leap");
        d.omen = flag(o, "omen");
        if (o.has("wind")) d.wind = o.get("wind").getAsInt();
        if (o.has("brace")) d.brace = o.get("brace").getAsInt();
        d.firm = flag(o, "firm");
        d.close = flag(o, "close");
        return new Act(d);
    }

    private static boolean flag(JsonObject o, String key) {
        return o.has(key) && o.get(key).getAsBoolean();
    }

    /** This move with one of its numbers changed (Rules.set, "FM.Great_Mace.mult"): for whoever measures. */
    Act with(String field, double to) {
        Draft d = new Draft(this);
        switch (field) {
            case "mult" -> d.mult = to;
            case "turns" -> d.turns = (int) to;
            case "wind" -> d.wind = (int) to;
            case "brace" -> d.brace = (int) to;
            default -> throw new IllegalArgumentException("no number of a move is named " + field);
        }
        return new Act(d);
    }

    @Override
    public boolean firm() {
        return firm;
    }
}
