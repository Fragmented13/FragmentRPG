package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;

import java.util.HashSet;
import java.util.Set;

/** One reading of a roll on one body, as the rows and the verbs read it; for a moment of the fight, what it is about. */
final class Blow {
    final Unit u, tgt;
    final Skill skl;
    int deg = Dice.HIT, kept = 20, dmg;
    final Cast cast;
    /** No splash; its share of the move. */
    boolean main = true;
    double share = 1.0;
    boolean kill;
    /** Rows that have fired on it. */
    final Set<String> fired = new HashSet<>(0);
    /** The member of the band it is about (who was struck, whose ill it used). */
    Unit ally;
    /** The ills the body wore before it ({@link Harm#ills}). */
    int before;
    /** What a shield took of it; the health it cost. */
    double took;
    int lost;
    /** The die alone met the body's Ward (a crit always; a weakness always). */
    boolean rider;
    /** The wall that shut its face; {@link Faces#SCAR}: a scar did. */
    Thing shut;
    /** The body was at full health. */
    boolean full;
    /** A fall's: who felled it. */
    Unit by;

    Blow(Unit u, Unit tgt, Skill skl, Cast cast) {
        this(u, tgt, skl, cast, tgt == null ? 0 : Harm.ills(tgt));
    }

    Blow(Unit u, Unit tgt, Skill skl, Cast cast, int before) {
        this.u = u;
        this.tgt = tgt;
        this.skl = skl;
        this.cast = cast;
        this.before = before;
    }

    /** A moment that is no roll. */
    static Blow of(Unit u, Unit tgt) {
        return new Blow(u, tgt, null, null);
    }

    Blow read(int deg, int kept, int dmg) {
        this.deg = deg;
        this.kept = kept;
        this.dmg = dmg;
        return this;
    }

    Blow ally(Unit p) {
        ally = p;
        return this;
    }

    /** The move as growth has it (a member's always is one). */
    Move move() {
        return (Move) skl;
    }
}
