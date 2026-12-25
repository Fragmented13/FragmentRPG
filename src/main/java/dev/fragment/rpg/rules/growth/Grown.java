package dev.fragment.rpg.rules.growth;

import com.google.gson.JsonElement;
import dev.fragment.rpg.rules.Mod;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** What growth has made of a hero: what it has taken, its own numbers, and its rows of the fight's moments ({@link Unit#grown}). */
public final class Grown {
    /** What a hero has taken in a run: the form of each spell that has one, its cards by step in the order taken, its trophy; (THINGS) what it wears. */
    public static final class Taken {
        public final Map<String, String> forms = new LinkedHashMap<>();
        public final Map<String, Integer> cards = new LinkedHashMap<>();
        /** The creature whose trick he wears (Trophy); null for none. */
        public String trophy;
        /** The spells on the bar, the Strike first, as the player chose when one came past it; null: as the class lets go. */
        public List<String> bar;
        /** The spell its player had it begin with; null: its class's. */
        public String first;
        /** What the whole band has eaten that changes its heroes, each read as a trophy is. */
        public List<Growth.Trophy> band = List.of();
        /** (THINGS) Its weapon and its charm, by name; null for none. */
        public String weapon, charm;
        /** (THINGS) ... it is the great one: the same was found again. */
        public boolean greatWeapon, greatCharm;
        /** (THINGS) The band's relics it has a part in, by name, as they were won: one that is done once for the band lies with its first hero alone. */
        public final List<String> relics = new ArrayList<>(0);

        public Taken copy() {
            Taken t = new Taken();
            t.forms.putAll(forms);
            t.cards.putAll(cards);
            t.trophy = trophy;
            t.bar = bar == null ? null : List.copyOf(bar);
            t.first = first;
            t.band = band;
            t.weapon = weapon;
            t.charm = charm;
            t.greatWeapon = greatWeapon;
            t.greatCharm = greatCharm;
            t.relics.addAll(relics);
            return t;
        }

        /** (THINGS) What it has on and at which step, in the order its rows are read: its charm, the band's relics, its weapon last. */
        List<Treasure.Worn> things(Treasure all) {
            List<Treasure.Worn> out = new ArrayList<>();
            if (charm != null) out.add(new Treasure.Worn(all.item(charm), greatCharm));
            for (String r : relics) out.add(new Treasure.Worn(all.item(r), false));
            if (weapon != null) out.add(new Treasure.Worn(all.item(weapon), greatWeapon));
            return out;
        }
    }

    public final Taken taken;
    private final double[] own;
    /** Which card gave a number, by its name. */
    private final Map<String, String> by = new HashMap<>();
    private final Map<Words.When, List<Row>> moments = new EnumMap<>(Words.When.class);
    /** Its Strike as a card calls it ({@link #strikeOf(Field, Unit, boolean)}). */
    private Move bare;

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
        if (u.grown == null) plain(k, g, u);
        Taken t = taken != null ? taken.copy() : new Taken();
        for (Map.Entry<String, Integer> e : g.forced(k.FORCE).cards().entrySet()) if (g.card(e.getKey()).cls.equals(u.name)) t.cards.putIfAbsent(e.getKey(), e.getValue());
        make(k, g, u, t);
        u.restat();
        int most = u.usesMax;
        u.usesMax = u.classPower != null ? (int) Param.param(k, u, "POWER_USES") : 0;
        u.uses = Math.min(u.usesMax, u.uses + Math.max(0, u.usesMax - most));
    }

    /** A hero's moves, Signature, numbers and event rows, made from its forms, its cards and its trophy. */
    static void make(Rules k, Growth g, Unit u, Taken t) {
        List<Move> kit = new ArrayList<>();
        for (String n : t.bar != null ? t.bar : Growth.carried(u.def, u.level, t.forms, k.CARRY, t.first)) kit.add(g.move(n, t.forms, t.cards, u.name));
        make(k, g, u, t, kit);
    }

    /** ... with these moves on its bar. */
    static void make(Rules k, Growth g, Unit u, Taken t, List<Move> kit) {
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
        for (Growth.Trophy b : t.band) x.take(u, b.name, 1, b.mods, b.rows, nums, steps);
        List<Treasure.Worn> mine = k.things() ? t.things(g.treasure()) : List.of();
        for (Treasure.Worn i : mine) x.take(u, i.item().id, i.step(), i.item().mods, i.item().rows, nums, steps);
        nums.forEach((what, list) -> x.own[what.ordinal()] = folded(what.plain, list, steps));
        if (tr != null) for (int i = 0; i < kit.size(); i++) kit.set(i, g.worn(kit.get(i), tr, u.name));      // read by every move of his, made last
        for (Growth.Trophy b : t.band) for (int i = 0; i < kit.size(); i++) kit.set(i, g.worn(kit.get(i), b, u.name));
        x.bare = kit.get(0);
        for (Treasure.Worn i : mine) sig = x.lays(g, u, i, kit, sig);
        u.kit = List.<Skill>copyOf(kit);
        u.sig = sig;
        for (Move s : kit) x.add(s.ev);
        x.add(sig.ev);
        u.grown = x;
    }

    /** (THINGS) The rows of blows and the changes of moves a thing brings, laid on every move of the bar and on the Signature, which is returned. The Strike knows its weapon, the free one too. */
    private Move lays(Growth g, Unit u, Treasure.Worn i, List<Move> kit, Move sig) {
        Move was = kit.get(0);
        kit.replaceAll(s -> g.worn(s, i, u.name));
        if (i.item().kind == Treasure.Kind.WEAPON) kit.set(0, kit.get(0).with(d -> d.weapon = i.item().id));
        bare = i.item().plain ? was.with(d -> {
            d.weapon = i.item().id;
            d.bare = true;
        }) : kit.get(0);
        return g.worn(sig, i, u.name);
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
        return strikeOf(f, u, false);
    }

    /** ... free: as it is struck when a card calls it: (THINGS) a weapon that lands late, or must be loaded, does then what a plain one does. */
    static Move strikeOf(Field f, Unit u, boolean free) {
        return !u.hero || u.grown == null ? Move.full(f.data.strike()) : free ? u.grown.bare : (Move) u.kit.get(0);
    }
}
