package dev.fragment.rpg.rules.growth;

import com.google.gson.JsonElement;
import dev.fragment.rpg.rules.Mod;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.points.Placed;
import dev.fragment.rpg.rules.points.Points;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** What growth has made of a hero: what it has taken, its own numbers, and its rows of the fight's moments ({@link Unit#grown}). */
public final class Grown {
    /** What a hero has taken in a run: the form of each spell that has one, its cards by step in the order taken, its trophy. */
    public static final class Taken {
        public final Map<String, String> forms = new LinkedHashMap<>();
        public final Map<String, Integer> cards = new LinkedHashMap<>();
        /** The creature whose trick he wears (Trophy); null for none. */
        public String trophy;
        /** The spells on the bar, the Strike first, as the player chose when one came past it; null: as the class lets go. */
        public List<String> bar;
        /** (POINTS) What it has put into its attributes; null: nobody says, so one a level by its class's plan (a hero met outside a run). */
        public Placed placed;

        public Taken copy() {
            Taken t = new Taken();
            t.forms.putAll(forms);
            t.cards.putAll(cards);
            t.trophy = trophy;
            t.bar = bar == null ? null : List.copyOf(bar);
            t.placed = placed == null ? null : placed.copy();
            return t;
        }
    }

    public final Taken taken;
    private final double[] own;
    /** Which card gave a number, by its name. */
    private final Map<String, String> by = new HashMap<>();
    private final Map<Words.When, List<Row>> moments = new EnumMap<>(Words.When.class);

    private Grown(Taken taken) {
        this.taken = taken;
        own = PLAIN.clone();
    }

    private static final double[] PLAIN = Arrays.stream(Own.values()).mapToDouble(o -> o.plain).toArray();

    /** One of a unit's numbers that only growth reads: what it is without a card for anyone growth gives nothing. */
    public static double own(Unit u, Own what) {
        return u.grown == null ? what.plain : u.grown.own[what.ordinal()];
    }

    /** Whether this member acts out of its turn now: a hit has brought it low, and its card gives it an extra turn at once (Own.LAST_STRAW). */
    public static boolean actsNow(Unit u) {
        return u.grown != null && u.notes != null && u.notes.strawNow;
    }

    /** ... one that is counted in whole steps. */
    static int step(Unit u, Own what) {
        return u.grown == null ? (int) what.plain : (int) u.grown.own[what.ordinal()];
    }

    /** Which card gave a hero one of its numbers: whose name the log's line and the stage's event carry. */
    static String cardOf(Unit u, String number) {
        return u.grown == null ? number : u.grown.by.getOrDefault(number, number);
    }

    static String cardOf(Unit u, Own what) {
        return cardOf(u, what.name());
    }

    /** The hero's rows of a moment of the fight: its cards' in the order taken, its trophy's, then those of the moves on its bar. */
    List<Row> rows(Words.When when) {
        return moments.getOrDefault(when, List.of());
    }

    /** Every moment it has a row of. */
    boolean quiet() {
        return moments.isEmpty();
    }

    /**
     * A hero's forms, cards and trophy put on it (null: none yet), and the cards Rules.FORCE gives from the start: its moves, its
     * numbers and its rows are made again. The first time, its plain growth too.
     */
    public static void put(Rules k, Growth g, Unit u, Taken taken) {
        boolean anew = u.grown == null;
        if (anew) plain(k, g, u);
        Taken t = taken != null ? taken.copy() : new Taken();
        if (k.points()) {                       // (POINTS) its own numbers with what it has placed
            if (t.placed == null) t.placed = Points.defaults().planned(k, u.name, u.level);
            Points.put(k, u, t.placed);
        } else {
            t.placed = null;
        }
        for (Map.Entry<String, Integer> e : g.forced(k.FORCE).cards().entrySet()) if (g.card(e.getKey()).cls.equals(u.name)) t.cards.putIfAbsent(e.getKey(), e.getValue());
        make(k, g, u, t);
        u.restat();
        if (anew && k.points()) {
            u.flips = u.flipsMax;
            u.sides = u.sidesMax;
        }
        int most = u.usesMax;
        u.usesMax = u.classPower != null ? (int) Param.param(k, u, "POWER_USES") : 0;
        u.uses = Math.min(u.usesMax, u.uses + Math.max(0, u.usesMax - most));
    }

    /** A hero's moves, Signature, numbers and event rows, made from its forms, its cards and its trophy. */
    static void make(Rules k, Growth g, Unit u, Taken t) {
        List<Move> kit = new ArrayList<>();
        for (String n : t.bar != null ? t.bar : Growth.carried(u.def, u.level, t.forms, k.CARRY)) kit.add(g.move(n, t.forms, t.cards, u.name));
        make(g, u, t, kit);
    }

    /** ... with these moves on its bar. */
    static void make(Growth g, Unit u, Taken t, List<Move> kit) {
        Grown x = new Grown(t);
        Move sig = g.move(u.sig.name, t.forms, t.cards, u.name);
        u.mods.clear();
        if (u.trades && u.style != null) u.mods.addAll(u.def.trade(u.style).mods());      // a subclass's price
        Map<Own, List<Growth.Change>> nums = new EnumMap<>(Own.class);
        Map<Growth.Change, Integer> steps = new java.util.IdentityHashMap<>();
        for (Map.Entry<String, Integer> e : t.cards.entrySet()) {
            Growth.Card c = g.card(e.getKey());
            x.take(u, c.id, e.getValue(), c.mods, c.rows, nums, steps);
        }
        Growth.Trophy tr = g.trophy(t.trophy);
        if (tr != null) x.take(u, tr.name, 1, tr.mods, tr.rows, nums, steps);
        if (t.placed != null) for (Points.Step s : Points.defaults().learned(t.placed)) {       // (POINTS) what its attributes have taught it
            x.take(u, s.id(), 1, Growth.changes(s.asCard(t.placed.of(s.of()))), List.of(), nums, steps);
        }
        nums.forEach((what, list) -> x.own[what.ordinal()] = folded(what.plain, list, steps));
        if (tr != null) for (int i = 0; i < kit.size(); i++) kit.set(i, g.worn(kit.get(i), tr, u.name));      // read by every move of his, made last
        u.kit = List.<Skill>copyOf(kit);
        u.sig = sig;
        for (Move s : kit) x.add(s.ev);
        x.add(sig.ev);
        u.grown = x;
    }

    private void take(Unit u, String src, int step, List<Growth.Change> mods, List<com.google.gson.JsonObject> rows,
                      Map<Own, List<Growth.Change>> nums, Map<Growth.Change, Integer> steps) {
        for (Growth.Change m : mods) {
            JsonElement v = m.at(step);
            if (m.selector != null || v == null) continue;
            by.put(m.key, src);
            Own what = Own.find(m.key);
            if (what != null) {
                nums.computeIfAbsent(what, w -> new ArrayList<>()).add(m);
                steps.put(m, step);
            } else {
                u.mods.add(new Mod(m.key, m.op, v.getAsDouble()));
            }
        }
        List<Row> ev = new ArrayList<>();
        for (Row r : Row.at(src, rows, step)) if (!r.when.ofMove()) ev.add(r);
        add(ev);
    }

    private void add(List<Row> rows) {
        for (Row r : rows) moments.computeIfAbsent(r.when, w -> new ArrayList<>()).add(r);
    }

    /** A number with its changes: the last set, else what it is and the adds, times each mul. */
    private static double folded(double plain, List<Growth.Change> list, Map<Growth.Change, Integer> steps) {
        double x = plain;
        Double set = null;
        for (Growth.Change m : list) if (m.op == Mod.Op.SET) set = m.at(steps.get(m)).getAsDouble();
        if (set != null) return set;
        for (Growth.Change m : list) if (m.op == Mod.Op.ADD) x += m.at(steps.get(m)).getAsDouble();
        for (Growth.Change m : list) if (m.op == Mod.Op.MUL) x *= m.at(steps.get(m)).getAsDouble();
        return x;
    }

    /** Plain growth: whole points of the hero's own numbers as it levels, unasked. */
    private static void plain(Rules k, Growth g, Unit u) {
        if (k.GROW_PLAIN == 0) return;
        u.maxHp += g.points(u.name, "health", u.level);
        u.baseHp = u.hp = u.maxHp;
        u.power += g.points(u.name, "power", u.level);
        u.magic += g.points(u.name, "magic", u.level);
        u.maxMana += g.points(u.name, "mana", u.level);
        u.baseMana = u.maxMana;
    }

    /** The hero's Strike, as its cards change it; anyone else's plain one. */
    static Move strikeOf(Field f, Unit u) {
        return u.hero && u.grown != null ? (Move) u.kit.get(0) : Move.full(f.data.strike());
    }
}
