package dev.fragment.rpg.rules.foes;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Tricked.What;

/** What a blow does to a trick: it cuts a thread, breaks a door, stops a chant, draws a blade. */
final class Blows {
    private Blows() { }

    /** One reading of a roll on one body, final (after a sidestep, a guard, a haven), its damage done. main: no splash. */
    static void landed(Unit att, Unit tgt, Skill s, int degree, boolean main) {
        if (att.side == Unit.ENEMIES) {
            att.tk.read.put(tgt.slot, degree);
            if (degree >= Dice.HIT && tgt.hp > 0 && s.name.equals("Fire Spray")) tgt.lit = true;
            return;
        }
        if (!main || degree == Dice.MISS || tgt.side != Unit.ENEMIES) return;
        Ring ring = att.ring;
        Skill.Element e = Dice.element(ring.k, att, s);
        if (e == Skill.Element.FIRE || e == Skill.Element.STORM) {          // whatever it lands on, it blows the spores off the band's ground
            for (Unit x : tgt.team) {
                if (x.trk != Trick.SPORES || x.tk.left <= 0) continue;
                x.tk.left = 0;
                ring.tell(What.CLEARED, x);
            }
        }
        if (tgt.trk == null) return;
        State t = tgt.tk;
        boolean hit = degree >= Dice.HIT, stands = tgt.hp > 0;
        switch (tgt.trk) {
            case CHANT -> {
                if (!t.on || !hit) return;
                t.on = tgt.aura = false;
                if (!stands) return;
                ring.tell(What.HUSHED, tgt);
                ring.shows(tgt, "Gets Up");
            }
            case THREAD -> {
                if (t.who != null && (hit || e == Skill.Element.FIRE)) cut(tgt);
            }
            case AMONG -> {
                if (tgt.at != UnitDef.Rank.AMONG || !hit || !stands) return;
                tgt.at = null;
                ring.tell(What.DRIVEN_OUT, tgt);
                ring.shows(tgt, "Claw");
            }
            case DOOR -> {
                if (t.left <= 0 || !hit) return;
                t.left = Math.max(0, t.left - (degree == Dice.CRIT || s.blunt || e == Skill.Element.EARTH ? 2 : 1));
                if (t.left > 0) {
                    ring.tell(What.DOOR, tgt, t.left);
                } else {
                    tgt.skip = Math.max(tgt.skip, 1);
                    ring.tell(What.DOOR_BREAKS, tgt);
                }
            }
            case IRON -> {
                if (hit && stands) forged(att, tgt, e);
            }
            case INSIDE -> {
                if (!stands) t.on = degree == Dice.CRIT || e == Skill.Element.LIGHT;
            }
            case STARE, WITHIN -> {
                if (t.who == att || !stands) return;
                t.who = att;
                ring.tell(What.STARES, tgt, att);
                for (Intent it : tgt.intents) {
                    if (!it.skill.name.equals("Void Ray")) continue;
                    it.target = att;
                    ring.shows(tgt, it);
                }
            }
            case LEARNS -> {
                String kind = Reach.kindOf(ring.k, att, s);
                if (kind.equals(t.what)) return;
                t.what = kind;
                ring.tell(What.LEARNS, tgt, kind);
            }
            case STONE -> {
                if (!t.on || !hit || t.left <= 0) return;
                t.left = Math.max(0, t.left - (degree == Dice.CRIT ? 2 : 1));
                t.who = att;
                ring.tell(What.NOTCH, tgt, t.left);
            }
            default -> { }
        }
    }

    /** Fire heats the Golem; ice on hot iron cracks it: cold, easier to hit, its next turn lost (a spin it was told to make breaks). */
    private static void forged(Unit att, Unit tgt, Skill.Element e) {
        State t = tgt.tk;
        if (e == Skill.Element.FIRE && t.n < 3) {
            t.n++;
            tgt.ring.tell(What.HEATS, tgt, t.n);
        } else if (e == Skill.Element.ICE && t.n >= 2) {
            t.n = 0;
            tgt.buffet = Math.max(tgt.buffet, 2);
            tgt.buffetBy = att.slot;
            Intent told = Intent.omenOf(tgt);
            if (told != null) told.broken = true;
            else tgt.skip = Math.max(tgt.skip, 1);
            tgt.ring.tell(What.CRACKS, tgt);
        }
    }

    /** The Spider's thread is gone. */
    static void cut(Unit spider) {
        Unit p = spider.tk.who;
        spider.tk.who = null;
        if (p.tied == spider) p.tied = null;
        spider.ring.tell(What.CUT, spider);
    }
}
