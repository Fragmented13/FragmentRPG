package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Trick;
import dev.fragment.rpg.stage.Moments;

import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * What a boss or a mini boss shows on a plate of their own at the upper right ({@link BattleHud.Boss}): read off the unit and off the words its
 * plate has been told, so that it changes when the fight shows it and not when the rules have worked it out.
 */
final class Star {
    private Star() { }

    /** How many hits a sword in a stone breast needs (foes.json, the Void Guardian's notches), and how hot iron gets. */
    private static final Pattern BLOAT = Pattern.compile("^bloat (\\d+)/(\\d+)$"), HEAT = Pattern.compile("^Heat (\\d+) of (\\d+)$"), BLADE = Pattern.compile("^Sword: (\\d+) hits? left$");
    static final int BLADES = 5;

    /** Whether this enemy has a plate of its own: a boss or a mini boss whose head is painted. */
    static boolean has(Deck deck, BattleUnit u) {
        return Moments.star(u.unit) && deck.kit.has("Boss_" + Kit.key(u.unit.name));
    }

    /** Null for an ordinary enemy, and for one with no head painted. lit: he acts, or an order was aimed at him. */
    static BattleHud.Boss of(Deck deck, BattleUnit u, boolean lit) {
        Unit e = u.unit;
        String key = Kit.key(e.name);
        if (!has(deck, u)) return null;
        boolean great = Moments.role(e) == UnitDef.Role.BOSS;
        double half = e.enrage > 0 ? e.enrage : great && (e.trk == Trick.KNEEL || e.trk == Trick.FEAST) ? 0.5 : 0;
        String pip = null;
        int on = 0, of = 0;
        for (String m : u.marks) {
            Matcher bloat = BLOAT.matcher(m), heat = HEAT.matcher(m), blade = BLADE.matcher(m);
            if (bloat.find() || heat.find()) {
                Matcher x = m.startsWith("bloat") ? bloat : heat;
                pip = x == bloat ? "Bloat" : "Heat";
                on = Integer.parseInt(x.group(1));
                of = Integer.parseInt(x.group(2));
            } else if (blade.find()) {
                pip = "Blade";
                of = BLADES;
                on = BLADES - Math.min(BLADES, Integer.parseInt(blade.group(1)));
            } else if (m.equals("bloated")) {
                pip = "Bloat";
                on = of = Math.max(1, deck.k.BLOAT);
            }
        }
        if (pip == null && e.name.equals("Aberrant Brute") && deck.k.BLOAT > 0) {      // none yet: the empty pips say that something will build up
            pip = "Bloat";
            of = deck.k.BLOAT;
        }
        return new BattleHud.Boss(key, u.shown(), u.shownHp, e.maxHp, u.lossNow, lit, Statuses.plate(deck.kit, u), great, half, half > 0 && u.shownHp <= half * e.maxHp, pip, on, of);
    }
}
