package dev.fragment.rpg.rules;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonNull;
import com.google.gson.JsonObject;
import com.google.gson.JsonPrimitive;

import dev.fragment.rpg.rules.foes.JoinsNow;
import dev.fragment.rpg.rules.foes.State;
import dev.fragment.rpg.rules.foes.Trick;
import dev.fragment.rpg.rules.foes.Tricks;
import dev.fragment.rpg.rules.growth.FoesInGrowth;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.TreeSet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * One scene of the model's own checks of the lands' creatures ({@code rules/tools/check_foes_d20.py}), written down by
 * {@code foes_scenes_d20.py} and played here step by step: heroes of 100 Power and creatures of 1000 health, the dice laid out. After
 * every step the log's lines, how every body stands with the state of its trick, what the fight has in common, and whom each member
 * reaches at what odds must be the model's.
 */
final class FoesScene {
    /** The dice as they are laid out: a d20's face, [sides, face], or ["pick", i]; one too many or too few fails. */
    private static final class Laid extends Rng {
        private final ArrayDeque<JsonElement> q = new ArrayDeque<>();
        /** While the fight is made its order is rolled, which counts for nothing. */
        boolean loose = true;

        Laid() {
            super(1);
        }

        @Override
        public double unit() {
            if (loose) return 0.5;
            JsonElement x = q.poll();
            if (x == null) throw new AssertionError("one die more is rolled than was laid out");
            if (!x.isJsonArray()) return (x.getAsDouble() - 0.5) / 20;
            JsonArray a = x.getAsJsonArray();
            if (!a.get(0).getAsJsonPrimitive().isNumber()) throw new AssertionError("a pick is laid out where a die is rolled");
            return (a.get(1).getAsDouble() - 0.5) / a.get(0).getAsDouble();
        }

        @Override
        public int pick(double[] weights, int n) {
            JsonElement x = q.poll();
            if (x == null || !x.isJsonArray() || x.getAsJsonArray().get(0).getAsJsonPrimitive().isNumber()) throw new AssertionError("a pick is drawn that was not laid out, of " + n);
            int i = x.getAsJsonArray().get(1).getAsInt();
            assertTrue(i < n, "a pick of " + i + " among " + n);
            return i;
        }

        @Override
        public int pick(int n) {
            return pick(new double[n], n);
        }
    }

    private static final String[] REACHES = {"Strike", "Cleave", "Explosion"};

    private final JsonObject doc;
    private final Rules k = rules();
    private final RulesData data = RulesData.defaults();
    private final Laid rng = new Laid();
    private final List<String> lines = new ArrayList<>();
    private final Fight f;
    private final boolean growth;
    /** How every body stands by the model, and what each member then reaches. */
    private final List<Map<String, JsonElement>> want = new ArrayList<>();
    private final Map<String, JsonElement> sees = new LinkedHashMap<>();
    /** Rules a check has changed, and what they were. */
    private final Map<String, Double> changed = new TreeMap<>();

    /** The set that plays, with nothing in it that a line worked by hand would have to count too. */
    static Rules rules() {
        Rules k = Rules.before();
        k.set("FOES", 2);
        k.set("ELEMENTS", 1);
        for (String off : List.of("CARDS", "REACT", "CHIEF_WILD", "BLOAT", "FRONT_STAND", "GUARD_SIDE", "GROWTH")) k.set(off, 0);
        return k;
    }

    static Stage stage(JsonArray a) {
        Stage.Kind kind = Stage.Kind.valueOf(a.get(3).getAsString().toUpperCase(java.util.Locale.ROOT));
        return new Stage(a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt(), kind, a.get(4).getAsInt());
    }

    FoesScene(JsonObject doc) {
        this.doc = doc;
        growth = doc.get("growth").getAsInt() != 0;
        if (growth) k.set("GROWTH", 2);
        List<Unit> party = new ArrayList<>(), foes = new ArrayList<>();
        for (JsonElement n : doc.getAsJsonArray("heroes")) {
            String name = n.getAsString();
            boolean hero = data.heroes().stream().anyMatch(d -> d.name.equals(name)) || name.equals("Ranger");
            Unit u = hero ? Unit.hero(k, data.hero(name), 15) : Unit.ally(k, data.ally(name), 15);
            boolean caster = name.equals("Mage") || name.equals("Healer");
            numbers(u, caster ? 10 : 100, 100, 200);
            u.baseHp = 200;
            u.maxMana = u.baseMana = 100;
            u.flow = 10;
            u.flips = u.flipsMax = u.sides = u.sidesMax = u.uses = 0;
            put(u, "reaction", null);
            put(u, "classPower", null);
            u.pack = false;
            party.add(u);
        }
        Stage st = stage(doc.getAsJsonArray("stage"));
        for (JsonElement n : doc.getAsJsonArray("foes")) {
            String name = n.getAsString();
            boolean big = name.endsWith("!");
            Unit u = Unit.enemy(k, data.enemy(big ? name.substring(0, name.length() - 1) : name), st, big ? k.BOSS : k.NORMAL, big, 1.0);
            numbers(u, 50, 50, 1000);
            u.power0 = 50;
            put(u, "weak", new java.util.HashSet<>());
            put(u, "resist", new java.util.HashSet<>());
            u.wild = u.pack = u.stands = u.brittle = u.numbs = false;
            foes.add(u);
        }
        f = new Fight(k, data, party, foes, rng, new Supplies(doc.get("potions").getAsInt()), new TextLog(lines::add), false);
        for (Unit u : all()) u.order = 50 - u.slot;
        for (Unit u : f.party) {
            u.mana = 100;
            u.steppers = u.keepers = List.of();
        }
        lines.clear();
        rng.loose = false;
        for (JsonElement e : doc.getAsJsonArray("start")) want.add(new LinkedHashMap<>(e.getAsJsonObject().asMap()));
    }

    private void numbers(Unit u, double power, double magic, int hp) {
        u.power = power;
        u.magic = magic;
        u.maxHp = u.hp = hp;
        u.armour = u.ward = 12;
        put(u, "out", 1.0);
        put(u, "inn", 1.0);
        put(u, "critPow", 1.5);
        u.attrs[Stats.LUCK] = 0;
    }

    /** Sets a field a game never changes. */
    private static void put(Unit u, String field, Object to) {
        try {
            java.lang.reflect.Field x = Unit.class.getField(field);
            x.setAccessible(true);
            x.set(u, to);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(e);
        }
    }

    private List<Unit> all() {
        List<Unit> out = new ArrayList<>(f.party);
        out.addAll(f.foes);
        return out;
    }

    private Unit at(int slot) {
        return all().get(slot);
    }

    // ---- the steps

    void play() {
        shared(doc.getAsJsonArray("ring"));
        same("as it begins");
        int i = 0;
        for (JsonElement e : doc.getAsJsonArray("steps")) {
            i++;
            JsonObject s = e.getAsJsonObject();
            String where = "step " + i + " (" + s.get("do").getAsString() + (s.has("who") ? " " + at(s.get("who").getAsInt()).name : "")
                    + (s.has("move") ? " " + s.get("move").getAsString() : "") + ")";
            try {
                step(s);
            } catch (AssertionError | RuntimeException x) {
                throw new AssertionError(where + ": " + x.getMessage() + "\n  its lines: " + String.join("\n    ", lines), x);
            }
        }
        Map<String, Integer> tally = new TreeMap<>();
        for (Map.Entry<String, JsonElement> x : doc.getAsJsonObject("tally").entrySet()) tally.put(x.getKey(), x.getValue().getAsInt());
        assertEquals(tally.toString(), f.result.tricks.toString(), "the events, counted");
    }

    private void step(JsonObject s) {
        if (s.has("set")) for (JsonElement e : s.getAsJsonArray("set")) {
            JsonArray a = e.getAsJsonArray();
            byHand(at(a.get(0).getAsInt()), a.get(1).getAsString(), a.get(2));
            want.get(a.get(0).getAsInt()).put(a.get(1).getAsString(), a.get(2));
        }
        if (s.has("potions")) f.supplies.potions = s.get("potions").getAsInt();
        rules(s.has("rules") ? s.getAsJsonObject("rules") : new JsonObject());
        same("before it");
        rng.q.clear();
        if (s.has("dice")) s.getAsJsonArray("dice").forEach(rng.q::add);
        lines.clear();
        carryOut(s);
        assertEquals(0, rng.q.size(), "dice left over");
        List<String> said = new ArrayList<>();
        for (JsonElement e : s.getAsJsonArray("log")) said.add(e.getAsString());
        assertEquals(String.join("\n", said), String.join("\n", lines), "the log");
        for (JsonElement e : s.getAsJsonArray("after")) {
            JsonArray a = e.getAsJsonArray();
            want.get(a.get(0).getAsInt()).put(a.get(1).getAsString(), a.get(2));
        }
        if (s.has("joined")) for (JsonElement e : s.getAsJsonArray("joined")) want.add(new LinkedHashMap<>(e.getAsJsonObject().asMap()));
        same("after it");
        shared(s.getAsJsonArray("ring"));
        for (Map.Entry<String, JsonElement> e : s.getAsJsonObject("sees").entrySet()) sees.put(e.getKey(), e.getValue());
        reaches();
    }

    private void rules(JsonObject now) {
        changed.forEach(k::set);
        changed.clear();
        for (Map.Entry<String, JsonElement> e : now.entrySet()) {
            try {
                changed.put(e.getKey(), ((Number) Rules.class.getField(e.getKey()).get(k)).doubleValue());
            } catch (ReflectiveOperationException x) {
                throw new IllegalStateException(x);
            }
            k.set(e.getKey(), e.getValue().getAsDouble());
        }
    }

    private void carryOut(JsonObject s) {
        Unit u = s.has("who") ? at(s.get("who").getAsInt()) : null;
        switch (s.get("do").getAsString()) {
            case "round" -> {
                if (growth) FoesInGrowth.round(f, data);
                else f.roundNow();
            }
            case "join" -> JoinsNow.join(f, s.get("move").getAsString(), u);
            case "turn_starts" -> Tricks.turnStarts(u);
            case "turn_ends" -> Tricks.turnEnds(u);
            case "put" -> FoesInGrowth.put(f, at(s.get("by").getAsInt()), u, UnitDef.Rank.valueOf(s.get("rank").getAsString().toUpperCase(java.util.Locale.ROOT)), s.get("src").getAsString());
            case "does" -> {
                if (s.get("starts").getAsInt() != 0) starts(u);
                String name = s.get("move").getAsString();
                if (name.equals("Guard")) {
                    u.guard = true;
                    u.mana = Math.min(u.maxMana, u.mana + k.GUARD_FLOW * u.flow);
                } else {
                    Skill x = data.skill(name);
                    List<Unit> on = new ArrayList<>();
                    if (s.get("at").isJsonNull()) on.addAll(x.target == Skill.Target.ALL ? Dice.areas(k, u, x, f.foes).get(0) : Dice.cands(k, u, x, f.foes));
                    else for (JsonElement e : s.getAsJsonArray("at")) on.add(at(e.getAsInt()));
                    if (x.strike) u.mana = Math.min(u.maxMana, u.mana + k.STRIKE_FLOW * u.flow);
                    if (growth) FoesInGrowth.attack(f, u, on, x);
                    else f.attackNow(u, on, x);
                }
                Tricks.moved(u, name.equals("Guard"));
                if (s.get("ends").getAsInt() != 0) Tricks.turnEnds(u);
                fallen();
            }
            case "acts" -> {
                starts(u);
                if (u.hp > 0 && u.skip > 0) {
                    u.skip--;
                    lines.add(u.name + " loses its action");
                } else if (u.hp > 0 && u.cower > 0) {
                    u.cower--;
                    lines.add(u.name + " cowers");
                } else if (u.hp > 0) {
                    if (growth) FoesInGrowth.acts(f, u);
                    else f.enemyNow(u);
                }
                fallen();
            }
            default -> throw new IllegalArgumentException("no step is called " + s.get("do"));
        }
    }

    private void starts(Unit u) {
        Tricks.turnStarts(u);
        if (growth) FoesInGrowth.upkeep(f, u);
        else f.upkeepNow(u);
    }

    private void fallen() {
        if (growth) FoesInGrowth.fallen(f);
        else f.fallenNow();
    }

    // ---- what the check set by hand

    private void byHand(Unit u, String key, JsonElement to) {
        State t = u.tk;
        switch (key) {
            case "hp" -> u.hp = to.getAsInt();
            case "max_hp" -> u.maxHp = to.getAsInt();
            case "mana" -> u.mana = to.getAsDouble();
            case "power" -> u.power = to.getAsDouble();
            case "magic" -> u.magic = to.getAsDouble();
            case "armour" -> u.armour = to.getAsInt();
            case "ward" -> u.ward = to.getAsInt();
            case "burn_t" -> u.burnT = to.getAsInt();
            case "burn_d" -> u.burnD = to.getAsDouble();
            case "burn_by" -> u.burnBy = to.isJsonNull() ? -1 : to.getAsInt();
            case "chill" -> u.chill = to.getAsInt();
            case "stag" -> u.stag = yes(to);
            case "steady" -> u.steady = to.getAsInt();
            case "skip" -> u.skip = to.getAsInt();
            case "cower" -> u.cower = to.getAsInt();
            case "taunt" -> u.taunt = to.getAsInt();
            case "guard" -> u.guard = yes(to);
            case "aura" -> u.aura = yes(to);
            case "sigc" -> u.sigc = to.getAsInt();
            case "gone" -> u.gone = yes(to);
            case "enrage" -> put(u, "enrage", to.getAsDouble());
            case "rank" -> u.rank = UnitDef.Rank.valueOf(to.getAsString().toUpperCase(java.util.Locale.ROOT));
            case "at" -> u.at = to.isJsonNull() ? null : UnitDef.Rank.valueOf(to.getAsString().toUpperCase(java.util.Locale.ROOT));
            case "n" -> t.n = to.getAsInt();
            case "on" -> t.on = yes(to);
            case "left" -> t.left = to.getAsInt();
            case "fed" -> t.fed = to.getAsInt();
            case "who" -> t.who = to.isJsonNull() ? null : at(to.getAsInt());
            case "what" -> t.what = to.isJsonNull() ? null : to.getAsString();
            case "lit" -> u.lit = yes(to);
            case "word" -> { }                  // what follows from the rest
            case "aimed" -> u.aimed = to.isJsonNull() ? null : at(to.getAsInt());
            case "hpx" -> u.hpx = to.getAsDouble() != 0 ? to.getAsDouble() : 1;
            case "weak", "resist" -> {
                java.util.Set<Skill.Element> of = new java.util.HashSet<>();
                for (JsonElement e : to.getAsJsonArray()) of.add(Skill.Element.valueOf(e.getAsString().toUpperCase(java.util.Locale.ROOT)));
                put(u, key, of);
            }
            case "intents" -> {
                u.intents.clear();
                for (JsonElement e : to.getAsJsonArray()) {
                    JsonArray a = e.getAsJsonArray();
                    String name = a.get(0).getAsString();
                    boolean own = k.foes().moves().stream().anyMatch(m -> m.name.equals(name));
                    Intent it = new Intent(own ? k.foes().move(name) : data.skill(name), a.get(1).isJsonNull() ? null : at(a.get(1).getAsInt()));
                    if (a.size() > 2) {
                        JsonArray st = a.get(2).getAsJsonArray();
                        it.pips = st.get(0).getAsInt();
                        it.brace = st.get(1).getAsInt();
                        it.wind = st.get(2).getAsInt();
                        it.broken = st.get(3).getAsInt() != 0;
                    }
                    u.intents.add(it);
                }
            }
            default -> throw new IllegalArgumentException("a check sets " + key + " by hand, and this scene does not know how");
        }
    }

    private static boolean yes(JsonElement e) {
        return !e.isJsonNull() && e.getAsDouble() != 0;
    }

    // ---- how every body stands

    private static JsonElement slot(Unit u) {
        return u == null ? JsonNull.INSTANCE : new JsonPrimitive(u.slot);
    }

    private static JsonElement seat(int by) {
        return by < 0 ? JsonNull.INSTANCE : new JsonPrimitive(by);
    }

    private static JsonElement word(String s) {
        return s == null ? JsonNull.INSTANCE : new JsonPrimitive(s);
    }

    private Map<String, JsonElement> body(Unit u) {
        Map<String, JsonElement> b = new LinkedHashMap<>();
        State t = u.tk;
        b.put("name", word(u.name));
        Object[] numbers = {"big", u.big, "hp", u.hp, "max_hp", u.maxHp, "mana", u.mana, "flow", u.flow, "power", u.power, "magic", u.magic, "armour", u.armour, "ward", u.ward,
                "burn_t", u.burnT, "burn_d", u.burnD, "chill", u.chill, "buffet", u.buffet, "stag", u.stag, "steady", u.steady, "skip", u.skip, "cower", u.cower, "taunt", u.taunt,
                "guard", u.guard, "aura", u.aura, "enrage", u.enrage, "sigc", u.sigc, "gone", u.gone, "order", u.order, "n", t != null ? t.n : 0, "on", t != null && t.on,
                "left", t != null ? t.left : 0, "fed", t != null ? t.fed : 0, "pulled", u.pulled, "lit", u.lit, "called", u.called, "left_us", u.leftUs};
        for (int i = 0; i < numbers.length; i += 2) {
            Object v = numbers[i + 1];
            b.put((String) numbers[i], new JsonPrimitive(v instanceof Boolean x ? (x ? 1 : 0) : (Number) v));
        }
        b.put("burn_by", seat(u.burnBy));
        b.put("buffet_by", seat(u.buffetBy));
        b.put("rank", word(u.rank.word));
        b.put("at", word(u.at != null ? u.at.word : null));
        b.put("trick", word(u.trk != null ? u.trk.id : null));
        b.put("who", slot(t != null ? t.who : null));
        b.put("what", word(t != null ? t.what : null));
        if (u.trk == Trick.KNEEL && t.n > 0) {
            JsonArray had = new JsonArray();
            new TreeSet<>(t.had).forEach(had::add);
            b.put("what", had);
        }
        b.put("tied", slot(u.side == Unit.PARTY ? Tricks.tied(u) : null));
        b.put("word", word(u.side == Unit.ENEMIES ? Tricks.word(u) : null));
        JsonArray worn = new JsonArray(), intents = new JsonArray();
        new TreeSet<>(u.worn.keySet()).forEach(worn::add);
        b.put("worn", worn);
        b.put("weak", elements(u.weak));
        b.put("resist", elements(u.resist));
        b.put("aimed", slot(u.aimed));
        b.put("hpx", new JsonPrimitive(u.hpx != 1 ? u.hpx : 0));
        for (Intent it : u.intents) {
            JsonArray a = new JsonArray();
            a.add(it.skill.name);
            a.add(slot(it.target));
            if (it.told) {
                JsonArray st = new JsonArray();
                for (int x : new int[]{it.pips, it.brace, it.wind, it.broken ? 1 : 0}) st.add(x);
                a.add(st);
            }
            intents.add(a);
        }
        b.put("intents", intents);
        return b;
    }

    private static JsonArray elements(java.util.Set<Skill.Element> of) {
        JsonArray out = new JsonArray();
        of.stream().map(Skill.Element::word).sorted().forEach(out::add);
        return out;
    }

    private void same(String when) {
        List<Unit> all = all();
        List<String> wrong = new ArrayList<>();
        assertEquals(want.size(), all.size(), "bodies, " + when);
        for (int i = 0; i < all.size(); i++) {
            Map<String, JsonElement> is = body(all.get(i)), should = want.get(i);
            for (String key : should.keySet()) assertTrue(is.containsKey(key), "this scene does not know " + key);
            for (Map.Entry<String, JsonElement> e : is.entrySet()) {
                JsonElement w = should.get(e.getKey());
                if (!alike(w, e.getValue())) wrong.add(all.get(i).name + " (" + i + ") " + e.getKey() + " is " + e.getValue() + ", not " + w);
            }
        }
        if (!wrong.isEmpty()) throw new AssertionError(when + ": " + String.join("; ", wrong));
    }

    /** The same, a number to eight places; what the file leaves out is 0, null or empty. */
    private static boolean alike(JsonElement w, JsonElement x) {
        if (w == null || w.isJsonNull()) {
            return x.isJsonNull() || x.isJsonArray() && x.getAsJsonArray().isEmpty() || x.isJsonPrimitive() && x.getAsJsonPrimitive().isNumber() && x.getAsDouble() == 0;
        }
        if (w.isJsonArray()) {
            if (!x.isJsonArray()) return w.getAsJsonArray().isEmpty() && x.isJsonNull();
            if (w.getAsJsonArray().size() != x.getAsJsonArray().size()) return false;
            for (int i = 0; i < w.getAsJsonArray().size(); i++) if (!alike(w.getAsJsonArray().get(i), x.getAsJsonArray().get(i))) return false;
            return true;
        }
        if (!x.isJsonPrimitive()) return w.getAsJsonPrimitive().isNumber() && w.getAsDouble() == 0 && x.isJsonNull();
        if (w.getAsJsonPrimitive().isNumber() != x.getAsJsonPrimitive().isNumber()) return false;
        return w.getAsJsonPrimitive().isNumber() ? Math.abs(w.getAsDouble() - x.getAsDouble()) < 1e-8 : w.getAsString().equals(x.getAsString());
    }

    private void shared(JsonArray ring) {
        JsonArray is = new JsonArray(), fallen = new JsonArray();
        for (Unit x : f.ring().fallen) fallen.add(x.slot);
        is.add(fallen);
        is.add(slot(f.ring().mover));
        is.add(slot(f.ring().giant));
        is.add(f.supplies.potions);
        assertTrue(alike(ring, is), "what the fight has in common is " + is + ", not " + ring);
    }

    /** Whom each member can reach with three moves, at what odds (crit, hit, graze, miss) and for how much. */
    private void reaches() {
        boolean live = false;
        for (Unit e : f.foes) live |= e.hp > 0;
        if (!live) return;
        for (Unit u : f.party) {
            if (u.hp <= 0) continue;
            for (String name : REACHES) {
                Skill s = data.skill(name);
                List<List<Unit>> sets = s.target == Skill.Target.ALL ? Dice.areas(k, u, s, f.foes) : List.of(Dice.cands(k, u, s, f.foes));
                JsonArray groups = new JsonArray();
                for (List<Unit> g : sets) {
                    JsonArray a = new JsonArray();
                    for (Unit x : g) {
                        a.add(x.slot);
                        double[] c = Dice.odds(k, u, x, s, false);
                        JsonArray o = new JsonArray();
                        for (int i = 0; i < 4; i++) o.add(c[i]);
                        o.add(Dice.damage(k, u, x, s));
                        seen(u.slot + " " + name + " " + x.slot, o);
                    }
                    groups.add(a);
                }
                seen(u.slot + " " + name, groups);
            }
        }
    }

    private void seen(String key, JsonElement is) {
        assertTrue(alike(sees.get(key), is), at(Integer.parseInt(key.substring(0, 1))).name + "'s reach, " + key + ", is " + is + ", not " + sees.get(key));
    }
}
