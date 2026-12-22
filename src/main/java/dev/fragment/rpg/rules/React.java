package dev.fragment.rpg.rules;

import java.util.List;

/**
 * Reactions between seats (the review of Dec 16, E3; the model's reaction(), with Rules.REACT): a hit or a crit (never
 * a graze) by a party seat on an enemy that carries the primer laid by another seat, with the pairing element. One a
 * blow a target, the first that applies in this order. A reaction draws no die.
 */
public enum React {
    ICEBREAK("Icebreak", Skill.Element.EARTH),
    SUNBURST("Sunburst", Skill.Element.LIGHT),
    TOPPLE("Topple", Skill.Element.STORM),
    WILDFIRE("Wildfire", Skill.Element.STORM);

    public final String label;
    /** The element that answers its primer. */
    public final Skill.Element element;

    React(String label, Skill.Element element) {
        this.label = label;
        this.element = element;
    }

    /** The primer is on the unit. */
    boolean primed(Unit u) {
        return switch (this) {
            case ICEBREAK -> u.chill > 0;
            case SUNBURST, WILDFIRE -> u.burnT > 0;
            case TOPPLE -> u.stag;
        };
    }

    /** The slot that laid its primer on the unit (-1 for nobody). */
    public int by(Unit u) {
        return switch (this) {
            case ICEBREAK -> u.chillBy;
            case SUNBURST, WILDFIRE -> u.burnBy;
            case TOPPLE -> u.stagBy;
        };
    }

    /**
     * The reaction att's move makes on tgt, or null. kept: the die as it lies (Topple needs it to meet the target's Ward,
     * as a rider does); null: the simulated player's question, the die not yet known.
     */
    public static React of(Rules k, Unit att, Unit tgt, Skill s, Integer kept) {
        if (k.REACT == 0 || att.side != Unit.PARTY || tgt.side != Unit.ENEMIES) return null;
        if (s.strike && k.REACT_STRIKE == 0 && !(k.GROWTH != 0 && dev.fragment.rpg.rules.growth.Hooks.strikeReacts(att))) return null;      // a plain Strike reacts with nothing
        Skill.Element e = Dice.element(k, att, s);
        for (React r : values()) {
            int by = r.by(tgt);
            if ((e != r.element && !(k.GROWTH != 0 && dev.fragment.rpg.rules.growth.Hooks.answers(att, e, r))) || !r.primed(tgt) || by < 0 || by == att.slot) continue;
            if (r == TOPPLE && kept != null && kept < tgt.ward + k.RIDER - k.BONUS) continue;
            if (r == TOPPLE && tgt.worn.containsKey(dev.fragment.rpg.rules.growth.Mark.TOPPLED)) continue;      // (GROWTH) its Stagger was kept: once until it has acted
            return r;
        }
        return null;
    }

    /** The name of the seat that laid it, among the team (the model's seat_name). */
    public static String seatName(List<Unit> team, int seat) {
        for (Unit p : team) if (p.slot == seat) return p.name;
        return "seat " + seat;
    }
}
