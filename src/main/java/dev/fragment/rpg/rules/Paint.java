package dev.fragment.rpg.rules;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Paint: what a face does once rolled (cards and evolutions; docs/prompts.md "A paint row"), read where the model's
 * paint() reads it, verb for verb, with its stacking and draw rules and its log lines. One per fight: its clock (the
 * round and the turn) marks a row's "once".
 */
final class Paint {
    /** The verbs read before a blow's damage is dealt. */
    static final Set<String> PRE = Set.of("more", "crit");

    private final Rules k;
    private final Cards pool;
    private final FightLog log;
    int roundMark, turnMark;

    Paint(Rules k, Cards pool, FightLog log) {
        this.k = k;
        this.pool = pool;
        this.log = log;
    }

    /** A blow on one target, as the rows read it (the model's c). */
    static final class Blow {
        final Unit att, tgt;
        final Skill skl;
        int deg;
        final int kept;
        final Set<String> before;
        final List<Unit> hit;
        /** The free Strikes the move's rows queued, each with the card that queued it (one a holder). */
        final List<Free> strikes;
        final boolean free;
        int dmg;
        boolean kill, afterglow;
        /** (C6) This blow is a Follow Shot; what its move cost (null: read the skill's cost, as an Afterglow's blow does). */
        boolean follow;
        Double paid;
        final Set<String> fired = new HashSet<>();
        /** (C3) The Afterglows a paint fires, played when the move is whole (the move's list; an Afterglow's own: none). */
        List<Glow> glows = new ArrayList<>();

        Blow(Unit att, Unit tgt, Skill skl, int deg, int kept, List<Unit> hit, List<Free> strikes, boolean free, int dmg) {
            this.att = att;
            this.tgt = tgt;
            this.skl = skl;
            this.deg = deg;
            this.kept = kept;
            this.before = statuses(tgt);
            this.hit = hit;
            this.strikes = strikes;
            this.free = free;
            this.dmg = dmg;
        }
    }

    /** (R4) A free Strike a row queued: its holder, and the card (or evolution) whose row queued it, for the log. */
    record Free(Unit unit, String card) { }

    /** (C3) An Afterglow a paint queued: its target, and the blow's damage, degree and kept die; (R5) the card, for the log. */
    record Glow(Unit tgt, int dmg, int deg, int kept, String card) { }

    /** foe(): the enemy loses this action. */
    static final Object LOSE = new Object();

    /** (C3) Who a free Strike from u would go at among these (the fight's chooser): spread's pick. Set by Fight. */
    java.util.function.BiFunction<Unit, List<Unit>, Unit> picker;
    /** The Strike, for spread's candidates. Set by Fight. */
    Skill strike;

    /** Does this unit, with this skill, have rows to read: cards held, or an evolved skill? (the model's painter) */
    static boolean painter(Unit u, Skill s) {
        return !u.cards.isEmpty() || (s != null && s.evo != null);
    }

    static Set<String> statuses(Unit u) {
        Set<String> out = new HashSet<>();
        if (u.burnT > 0) out.add("burn");
        if (u.chill > 0) out.add("chill");
        if (u.buffet > 0) out.add("buffet");
        if (u.stag) out.add("stagger");
        return out;
    }

    /** One of a unit's rows: its card (or evolution), the rank, its index in the card's list, and the row. */
    record Held(String card, int rank, int index, Cards.Row row) { }

    /** u's rows on this side, its cards in the order taken (each card's rows in the file's order), then the skill's evolution's. */
    List<Held> rows(Unit u, Skill s, String on) {
        List<Held> out = new ArrayList<>();
        for (Map.Entry<String, Integer> e : u.cards.entrySet()) {
            List<Cards.Row> rs = pool.card(e.getKey()).paints();
            for (int i = 0; i < rs.size(); i++) {
                Cards.Row r = rs.get(i);
                if (r.on().equals(on) && e.getValue() >= r.from()) out.add(new Held(e.getKey(), e.getValue(), i, r));
            }
        }
        if (s != null && s.evo != null && on.equals("own")) {
            List<Cards.Row> rs = pool.evo(s.evo).paints();
            for (int i = 0; i < rs.size(); i++) out.add(new Held(s.evo, 1, i, rs.get(i)));
        }
        return out;
    }

    private boolean once(Unit u, Held h) {
        String once = h.row.once();
        if (once == null) return true;
        int mark = switch (once) {
            case "fight" -> 1;
            case "round" -> roundMark;
            default -> turnMark;
        };
        String key = h.card + "#" + h.index;
        Integer was = u.painted.get(key);
        if (was != null && was == mark) return false;
        u.painted.put(key, mark);
        return true;
    }

    /** Does this row fire? (the model's row_fires) */
    private boolean fires(Unit u, Held h, Blow c) {
        Cards.Row row = h.row;
        if (c.kept < row.lo(h.rank) || c.kept > row.hi(h.rank)) return false;
        int deg = c.deg;
        boolean when = switch (row.when()) {
            case "any" -> true;
            case "lands" -> deg >= Dice.GRAZE;
            case "hit" -> deg >= Dice.HIT;
            case "crit" -> deg == Dice.CRIT;
            case "graze" -> deg == Dice.GRAZE;
            case "miss" -> deg == Dice.MISS;
            default -> c.kill;
        };
        if (!when) return false;
        if (row.skill() != null && !row.skill().contains(c.skl.name)) return false;
        if (row.reach() != null && !CardRun.reachWord(k, c.att, c.skl).equals(row.reach())) return false;
        if (row.element() != null && (c.skl.element == null || !c.skl.element.name().toLowerCase(java.util.Locale.ROOT).equals(row.element()))) return false;
        if (row.target() != null && !CardRun.targetWord(c.skl).equals(row.target())) return false;
        if (row.tgtStatus() != null && !c.before.containsAll(row.tgtStatus())) return false;
        if (row.attStatus() != null && !statuses(c.att).containsAll(row.attStatus())) return false;
        if ("undead".equals(row.tgtKind()) && !c.tgt.undead) return false;
        if (row.tgtMarked() && !c.tgt.marks.contains(c.att.slot)) return false;
        if (row.afterglow() != null && row.afterglow() != c.afterglow) return false;
        if ("back".equals(row.tgtAims()) && !Dice.aimsBack(k, c.tgt)) return false;       // (C6) the Ranger's conditions
        if (row.follow() && !c.follow) return false;
        if (row.tgtQuarry() && !(c.tgt.quarry > 0 && c.tgt.quarryBy == c.att.slot)) return false;
        return once(u, h);
    }

    private void say(Unit u, String card, String what) {
        log.painted(u, card, what);
    }

    /** The living member of the team with the smallest share of the health it can have now (the model's most_hurt). */
    static Unit mostHurt(List<Unit> team) {
        Unit best = null;
        for (Unit p : team) {
            if (p.hp <= 0) continue;
            if (best == null || p.hp / (double) p.top() < best.hp / (double) best.top()
                    || (p.hp / (double) p.top() == best.hp / (double) best.top() && p.slot < best.slot)) best = p;
        }
        return best;
    }

    /** Status st on tgt, laid by u (the model's lay). */
    void lay(Unit u, Unit tgt, String st, int turns) {
        switch (st) {
            case "burn" -> {
                tgt.burnT = Math.max(tgt.burnT, turns);
                tgt.burnD = Math.max(tgt.burnD, k.BURN_MULT * u.magic * u.out);
                tgt.burnBy = u.slot;
            }
            case "chill" -> {
                tgt.chill = Math.max(tgt.chill, turns);
                tgt.chillBy = u.slot;
            }
            case "buffet" -> {
                tgt.buffet = Math.max(tgt.buffet, turns);
                tgt.buffetBy = u.slot;
            }
            default -> {
                if (tgt.steady == 0) {
                    tgt.stag = true;
                    tgt.stagBy = u.slot;
                }
            }
        }
    }

    /** h mends p by amt; with h's OVERHEAL_SHIELD what heals past full is a shield, up to that share of p's health. */
    void mend(Unit h, Unit p, int amt) {
        mend(h, p, amt, 0);
    }

    /** mend with a skill's own overheal (C3, Green Mend): the larger of it and OVERHEAL_SHIELD holds. */
    void mend(Unit h, Unit p, int amt, double overheal) {
        int over = p.hp + amt - p.top();
        p.hp = Math.min(p.top(), p.hp + amt);
        double o = overheal != 0 ? Math.max(Param.param(k, h, "OVERHEAL_SHIELD"), overheal) : Param.param(k, h, "OVERHEAL_SHIELD");
        if (o != 0 && over > 0) {
            p.shield = Math.max(p.shield, Math.min((double) over, o * p.maxHp));
            p.shieldT = Math.max(p.shieldT, 2);
        }
    }

    /** The Vigil's mend: h's Magic times VIGIL times its muls, in that order. */
    int vigilAmount(Unit h) {
        double[] v = Param.pparts(k, h, "VIGIL");
        return Stats.round(h.magic * v[0] * v[1]);
    }

    /** {the largest share more, a crit}: what do_verbs returns. */
    private double[] verbs(Unit u, Held h, Blow c, boolean pre, boolean post) {
        double more = 0.0;
        boolean crit = false;
        Unit tgt = c.tgt;
        for (Cards.Verb d : h.row.verbs()) {
            boolean isPre = PRE.contains(d.verb());
            if (isPre ? !pre : !post) continue;
            double x = d.x(h.rank);
            switch (d.verb()) {
                case "more" -> more = Math.max(more, x);
                case "crit" -> crit = true;
                case "status" -> {
                    List<Unit> on = new ArrayList<>();
                    if (d.who() == null) on.add(tgt);
                    else if (d.who().equals("all_hit")) on.addAll(c.hit);
                    else for (Unit f : tgt.team) {
                        if (f.hp > 0 && f != tgt && f.rank == tgt.rank) {
                            on.add(f);
                            break;
                        }
                    }
                    for (Unit t : on) {
                        if (t.hp > 0) {
                            for (String st : d.s()) {
                                lay(u, t, st, d.turns());
                                say(u, h.card, t.name + ": " + st);
                            }
                        }
                    }
                }
                case "tick" -> {
                    if (tgt.hp > 0 && tgt.burnT > 0) {
                        int n = Math.max(1, Stats.round(tgt.burnD));
                        tgt.hp = Math.max(0, tgt.hp - n);
                        tgt.burnT--;
                        tgt.cower = 0;
                        if (tgt.hp == 0) tgt.killer = u;
                        say(u, h.card, tgt.name + " burns for " + n + " now (" + tgt.hp + " left)");
                        log.ticked(u, h.card, tgt, n);      // (R5) for the stage: the number it lands with
                    }
                }
                case "end" -> {
                    List<String> sts = d.s() != null ? d.s() : Cards.STATUSES;
                    for (String st : sts) {
                        switch (st) {
                            case "burn" -> tgt.burnT = 0;
                            case "chill" -> tgt.chill = 0;
                            case "buffet" -> tgt.buffet = 0;
                            default -> tgt.stag = false;
                        }
                    }
                    say(u, h.card, tgt.name + ": " + String.join(" and ", sts) + " end");
                }
                case "goad" -> {
                    List<Unit> on = "all_hit".equals(d.who()) ? c.hit : List.of(tgt);
                    for (Unit t : on) {
                        if (t.hp > 0 && t.side != u.side) {
                            t.goadBy = u;
                            t.goadN = Math.max(t.goadN, d.turns());
                            for (Intent it : t.intents) {
                                if (it.skill.kind == Skill.Kind.ATTACK && it.skill.target == Skill.Target.ONE) {
                                    it.target = u;          // its shown attack turns to him, so the player sees it
                                    break;
                                }
                            }
                            say(u, h.card, t.name + " is goaded");
                        }
                    }
                }
                case "skip" -> {
                    if (tgt.hp > 0) {
                        tgt.skip = Math.max(tgt.skip, d.turns());
                        say(u, h.card, tgt.name + " loses its next action");
                    }
                }
                case "mend" -> {
                    Unit p = mostHurt(u.team);
                    if (p != null) {
                        mend(u, p, Stats.round(c.dmg * x));
                        say(u, h.card, p.name + " mended (" + p.hp + ")");
                    }
                }
                case "d4" -> {
                    Unit p = mostHurt(u.team);
                    if (p != null) {
                        p.d4Owed = true;
                        say(u, h.card, p.name + " has a d4 on its next roll");
                    }
                }
                case "mana" -> {
                    double got = x * ("max".equals(d.of()) ? u.maxMana : c.paid != null ? c.paid : Param.sparam(u, c.skl, "cost"));
                    u.mana = Math.min(u.maxMana, u.mana + got);
                    say(u, h.card, (int) got + " mana back");
                }
                case "strike" -> {
                    boolean queued = false;
                    for (Free q : c.strikes) queued |= q.unit() == u;
                    if (!c.free && !queued) c.strikes.add(new Free(u, h.card));
                }
                case "afterglow" -> {
                    if (!c.afterglow) c.glows.add(new Glow(tgt, c.dmg, c.deg, c.kept, h.card));      // fired when the move is whole
                }
                case "spread" -> {
                    for (String st : d.s() != null ? d.s() : List.<String>of()) {
                        if (!statuses(tgt).contains(st)) continue;
                        List<Unit> pool = new ArrayList<>();
                        for (Unit f : Dice.cands(k, u, strike, u.opp)) if (f.hp > 0 && f != tgt && !statuses(f).contains(st)) pool.add(f);
                        if (pool.isEmpty()) continue;
                        Unit f = picker.apply(u, pool);
                        switch (st) {
                            case "burn" -> {
                                f.burnT = Math.max(f.burnT, tgt.burnT);
                                f.burnD = Math.max(f.burnD, tgt.burnD);
                                f.burnBy = tgt.burnBy;
                            }
                            case "chill" -> {
                                f.chill = Math.max(f.chill, tgt.chill);
                                f.chillBy = tgt.chillBy;
                            }
                            case "buffet" -> {
                                f.buffet = Math.max(f.buffet, tgt.buffet);
                                f.buffetBy = tgt.buffetBy;
                            }
                            default -> {
                                if (f.steady == 0) {
                                    f.stag = true;
                                    f.stagBy = tgt.stagBy;
                                }
                            }
                        }
                        say(u, h.card, tgt.name + "'s " + st + " passes to " + f.name);
                    }
                }
                case "unmark" -> {
                    if (tgt.marks.remove(u.slot)) log.unmarked(u, h.card, tgt);      // (R5) for the stage: the word leaves with it
                }
                case "edge" -> {                // (C6) her next shot keeps the higher of two: Kill Draw's own state
                    if (!u.killdraw) {
                        u.killdraw = true;
                        say(u, h.card, "the next shot keeps the higher of two");
                    }
                }
                default -> { }      // lose_action is read on the enemy's own roll (foe)
            }
        }
        return new double[]{more, crit ? 1 : 0};
    }

    /**
     * Reads u's own rows for one target of a blow (the model's paint). "pre": rows with more or crit fire (their other
     * verbs wait for "post"); "post": every other row, and the waiting verbs; "kill": rows with when kill. One blow fires a
     * row once a target. Returns {the largest share more, 1 for a crit}.
     */
    double[] paint(Unit u, Blow c, String phase) {
        double more = 0.0;
        boolean crit = false;
        for (Held h : rows(u, c.skl, "own")) {
            String key = h.card + "#" + h.index;
            if (phase.equals("kill")) {
                if (h.row.when().equals("kill") && !c.fired.contains(key) && fires(u, h, c)) {
                    c.fired.add(key);
                    verbs(u, h, c, true, true);
                }
                continue;
            }
            if (h.row.when().equals("kill")) continue;
            if (phase.equals("echo")) {                 // (C3) an Afterglow reads only the rows that ask for one
                if (Boolean.TRUE.equals(h.row.afterglow()) && !c.fired.contains(key) && fires(u, h, c)) {
                    c.fired.add(key);
                    verbs(u, h, c, true, true);
                }
                continue;
            }
            boolean pre = h.row.pre();
            if (phase.equals("pre") && pre && !c.fired.contains(key) && fires(u, h, c)) {
                c.fired.add(key);
                double[] r = verbs(u, h, c, true, false);
                more = Math.max(more, r[0]);
                crit |= r[1] != 0;
            } else if (phase.equals("post")) {
                if (pre && c.fired.contains(key)) {
                    verbs(u, h, c, false, true);
                } else if (!pre && !c.fired.contains(key) && fires(u, h, c)) {
                    c.fired.add(key);
                    verbs(u, h, c, true, true);
                }
            }
        }
        return new double[]{more, crit ? 1 : 0};
    }

    /**
     * An enemy's own roll: every living party member's foe_any rows, in seat order, on the kept die (the model's
     * foe_paint). A row with a "when" other than any is read against each target's degree ("at self": the target is the
     * holder). Returns LOSE (it loses this action), a unit (Watchman: the attack turns on him) or null. A mark is laid on
     * the way.
     */
    Object foe(Unit att, List<Roll.Reading> out, List<Unit> steps) {
        int kept = out.get(0).kept;
        for (Unit p : att.opp) {
            if (p.hp <= 0 || p.cards.isEmpty()) continue;
            for (Held h : rows(p, null, "foe_any")) {
                Cards.Row row = h.row;
                boolean any = false;
                for (Roll.Reading o : out) {
                    boolean when = switch (row.when()) {
                        case "any" -> true;
                        case "hit" -> o.degree >= Dice.HIT;
                        case "lands" -> o.degree >= Dice.GRAZE;
                        case "crit" -> o.degree == Dice.CRIT;
                        case "miss" -> o.degree == Dice.MISS;
                        default -> false;
                    };
                    if (when && (!"self".equals(row.at()) || o.target == p)) any = true;
                }
                if (!any) continue;
                if (kept < row.lo(h.rank) || kept > row.hi(h.rank)) continue;
                if (row.attStatus() != null && !statuses(att).containsAll(row.attStatus())) continue;
                if (row.covered() && !steps.contains(p)) continue;
                if (!once(p, h)) continue;
                if (row.has("mark")) {
                    att.marks.add(p.slot);
                    log.painted(p, h.card, att.name + " is marked");
                }
                if (row.has("lose_action")) {
                    log.painted(p, h.card, att.name + " loses its action");
                    return LOSE;
                }
                if (row.has("turn_on_holder") && out.size() == 1 && out.get(0).target != p) {
                    log.painted(p, h.card, att.name + "'s attack turns on " + p.name);
                    return p;
                }
            }
        }
        return null;
    }

}
