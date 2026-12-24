package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Trick;
import dev.fragment.rpg.stage.Moments;

import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * What a boss or a mini boss shows in the block of their own at the head of the enemies' list ({@link BattleHud.Boss}): read off the unit and off the words its
 * plate has been told, so that it changes when the fight shows it and not when the rules have worked it out.
 */
final class Star {
    private Star() { }

    /** How many hits a sword in a stone breast needs (foes.json, the Void Guardian's notches), and how hot iron gets. */
    private static final Pattern BLOAT = Pattern.compile("^bloat (\\d+)/(\\d+)$"), HEAT = Pattern.compile("^Heat (\\d+) of (\\d+)$"), BLADE = Pattern.compile("^Sword: (\\d+) hits? left$");
    static final int BLADES = 5;

    /** Null for an ordinary enemy, and for one with no head painted. */
    static BattleHud.Boss of(Deck deck, BattleUnit u) {
        Unit e = u.unit;
        String key = Kit.key(e.name);
        if (!Moments.star(e) || !deck.kit.has("Boss_" + key)) return null;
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
        BattleHud.Omen omen = null;
        for (Intent it : e.intents) {
            if (!it.told || it.broken || omen != null) continue;
            String name = deck.shown(e, it.skill);
            omen = new BattleHud.Omen(name, deck.miniPiece(e, name), it.wind, it.pips, it.brace);
        }
        return new BattleHud.Boss(key, great, half, half > 0 && u.shownHp <= half * e.maxHp, pip, on, of, omen);
    }
}
