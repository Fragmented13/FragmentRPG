package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

/** The place a move is aimed at: a body, a rank, or everyone. */
public record Place(Kind kind, Unit body, UnitDef.Rank rank) {
    public enum Kind { BODY, RANK, ALL }

    static final Place ALL = new Place(Kind.ALL, null, null);

    static Place body(Unit u) {
        return new Place(Kind.BODY, u, null);
    }

    static Place rank(UnitDef.Rank r) {
        return new Place(Kind.RANK, null, r);
    }

    boolean isBody() {
        return kind == Kind.BODY;
    }
}
