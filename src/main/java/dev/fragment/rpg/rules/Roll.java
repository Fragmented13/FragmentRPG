package dev.fragment.rpg.rules;

import java.util.ArrayList;
import java.util.List;

/**
 * One roll of a move: the dice as they lie, the small dice drawn with them, and how they read against each target.
 * A move on several targets rolls once, and each target reads that roll against its own number. A hero who has a
 * flip left may turn one of its dice over (a face f becomes 21 - f) before the roll is carried out: {@link #alt}
 * and {@link #read} show what each choice would do, and {@link Fight#flip} takes it.
 */
public final class Roll {
    /** How the dice read against one target. */
    public static final class Reading {
        /** (S2) A Verse lifted this reading to a hit (the Skald's Refrain). */
        boolean sung;
        public final Unit target;
        public final Dice.Terms terms;
        /** The die this target reads: the one die, or the higher or the lower of two. */
        public final int kept;
        /** The die with the small dice and a Stagger's loss. */
        public final int face;
        /** Dice.MISS, GRAZE, HIT or CRIT. For a roll that holds (Daybreak): HIT or more holds the target. */
        public final int degree;
        /** What the blow does if nothing steps in; 0 on a miss. */
        public final int damage;
        /** It brings the target to 0 and the target stays down. */
        public final boolean kills;
        /** (GROWTH) This body was not the target but beside it: it takes {@link #share} of the blow. The band's haven made it a graze. */
        public boolean splash, haven;
        public double share = 1.0;

        public Reading(Unit target, Dice.Terms terms, int kept, int face, int degree, int damage, boolean kills) {
            this.target = target;
            this.terms = terms;
            this.kept = kept;
            this.face = face;
            this.degree = degree;
            this.damage = damage;
            this.kills = kills;
        }

        /** (POINTS) The same blow, dodged whole (Clean Miss): it is told as a miss. */
        public Reading missed() {
            Reading r = new Reading(target, terms, kept, face, Dice.MISS, 0, false);
            r.splash = splash;
            r.share = share;
            return r;
        }

        /** The face the die had to show for a hit. */
        public int need() {
            return terms.need();
        }
    }

    public final Unit actor;
    public final Skill skill;
    public final List<Unit> targets;
    final Dice.Terms[] terms;
    /** One d20, or two when a target makes it two dice. */
    public int[] dice;
    /** The actor's Chill d4, taken off; 0 for none. */
    public final int chill;
    /** Each target's Buffet d4, added for that target; 0 for none. */
    public final int[] buffs;
    /** The face that was turned over; 0 if no die was. */
    public int flipped;
    /** (POINTS) The faces that turned themselves over as they fell, on nobody's flip (Wrong Side Up); null: none. */
    public int[] over;
    /** A d4 a card owed the roller, on its face (drawn with the roll); 0 for none. */
    public final int bless;
    /** A paint's free Strike: it fires no free Strike of its own. */
    public boolean free;
    /** (C3) Who turned a die of this roll with Second Sight (its line says so: ", Healer flips a 4"); null for nobody. */
    public Unit flippedBy;
    /** (C3) Whose Step Ins stand by this roll (Watchman's "covered"). */
    List<Unit> steps = List.of();
    /** (C3) Second Sight was looked for on this roll. */
    boolean sought;
    /** (R2) A Follow Shot: it calls no Follow Shot itself. */
    boolean follow;
    /** (C6) What the move cost its roller, read before Kill Draw's die was spent (nothing for a shot Chain of Kills made free). */
    double paid;
    /** (S2) The Skald's Refrain's d4 on this roll (its line says so: ", a Verse +3"); 0 for none. */
    public int verse;
    /**
     * (S3) The Skald's Refrain's second d20 on this roll (REFRAIN 2; its line says so: ", a Verse rolls a 14"); 0 for none.
     * Each target reads the better of the die that stands for it and this one.
     */
    public int again;
    /** The dice as they lie, read against each target. */
    public List<Reading> readings;
    /** (GROWTH) How growth reads these dice (shares, shut faces, halves, counts); null: as {@link #read} below. */
    private final java.util.function.Function<int[], List<Reading>> reader;

    /** (GROWTH) A roll of growth's: its dice are read as it says. */
    public Roll(Rules k, Unit actor, Skill skill, List<Unit> targets, Dice.Terms[] terms, int[] dice, int chill, int bless, int[] buffs,
                java.util.function.Function<int[], List<Reading>> reader) {
        this.actor = actor;
        this.skill = skill;
        this.targets = List.copyOf(targets);
        this.terms = terms;
        this.dice = dice;
        this.chill = chill;
        this.bless = bless;
        this.buffs = buffs;
        this.reader = reader;
        this.readings = read(k, dice);
    }

    Roll(Rules k, Unit actor, Skill skill, List<Unit> targets, Dice.Terms[] terms, int[] dice, int chill, int bless, int[] buffs) {
        this.actor = actor;
        this.skill = skill;
        this.targets = List.copyOf(targets);
        this.terms = terms;
        this.dice = dice;
        this.chill = chill;
        this.bless = bless;
        this.buffs = buffs;
        this.reader = null;
        this.readings = read(k, dice);
    }

    Roll(Rules k, Unit actor, Skill skill, List<Unit> targets, Dice.Terms[] terms, int[] dice, int chill, int[] buffs) {
        this(k, actor, skill, targets, terms, dice, chill, 0, buffs);
    }

    /** A roll with no damage (the Healer's Daybreak). */
    public boolean holds() {
        return skill.kind == Skill.Kind.HOLD;
    }

    /** The dice with die i turned over. */
    public int[] alt(int i) {
        int[] a = dice.clone();
        a[i] = 21 - a[i];
        return a;
    }

    /** How these dice would read against each target, the units standing as they stand now. */
    public List<Reading> read(Rules k, int[] dice) {
        if (reader != null) return reader.apply(dice);
        List<Reading> out = new ArrayList<>(targets.size());
        for (int i = 0; i < targets.size(); i++) {
            Unit tgt = targets.get(i);
            Dice.Terms t = terms[i];
            int kept = t.mode() == 0 || dice.length < 2 ? dice[0] : t.mode() > 0 ? Math.max(dice[0], dice[1]) : Math.min(dice[0], dice[1]);
            if (i > 0 && skill.restBestSide) kept = Math.max(kept, 21 - kept);     // (C3) Whirling Edge: the better side after the first
            if (again != 0) kept = Math.max(kept, again);       // (S3) Refrain's second die: the better of the two stands
            int face = kept - chill + bless + buffs[i] - t.off();
            int deg = Dice.degree(k, kept, face, t.need(), t.spell(), holds() ? 20 : Dice.critFrom(k, actor, tgt, skill));
            if (holds()) {
                out.add(new Reading(tgt, t, kept, face, deg, 0, false));
                continue;
            }
            if (k.FOES != 0) deg = dev.fragment.rpg.rules.foes.Tricks.reading(k, actor, tgt, skill, deg);      // (FOES)
            double raw = Dice.damage(k, actor, tgt, skill)
                    * (deg == Dice.CRIT ? Dice.critMult(k, actor, kept) : deg == Dice.HIT ? 1.0 : deg == Dice.GRAZE ? k.GRAZE_DMG : 0.0);
            int dmg = deg > Dice.MISS ? Math.max(1, Stats.round(raw)) : 0;
            boolean kills = dmg >= tgt.hp + tgt.shield && Dice.staysDown(k, tgt, skill, deg, kept);
            out.add(new Reading(tgt, t, kept, face, deg, dmg, kills));
        }
        return out;
    }

    /** (C3, Watchman) The same dice read against the holder alone, no Buffet d4 drawn for him. */
    Roll turnedOn(Rules k, Unit p) {
        Roll t = new Roll(k, actor, skill, List.of(p), new Dice.Terms[]{Dice.rolled(k, actor, p, skill, false)}, dice, chill, bless, new int[]{0});
        t.flipped = flipped;
        t.flippedBy = flippedBy;
        t.free = free;
        t.steps = steps;
        t.sought = sought;
        t.follow = follow;
        t.paid = paid;
        t.verse = verse;
        t.again = again;
        return t;
    }

    /** Is the kept die of this reading a turned one (Whirling Edge), for the roll's line: ", reads a N". */
    public boolean readsTurned(Reading r) {
        if (!(skill.restBestSide || skill.readsBothSides()) || readings.isEmpty() || r.target == readings.get(0).target || r.kept == again) return false;
        for (int d : dice) if (d == r.kept) return false;
        return true;
    }

    /** The dice as the fight log writes them: "14/18", and ", flips a 3" after a flip. */
    public String diceText() {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < dice.length; i++) b.append(i == 0 ? "" : "/").append(dice[i]);
        if (over != null) for (int d : over) b.append(", a ").append(d).append(" turns itself over");
        if (flipped != 0) b.append(", ").append(flippedBy != null ? flippedBy.name + " flips a " : "flips a ").append(flipped);
        if (verse != 0) b.append(", a Verse +").append(verse);
        if (again != 0) b.append(", a Verse rolls a ").append(again);
        return b.toString();
    }
}
