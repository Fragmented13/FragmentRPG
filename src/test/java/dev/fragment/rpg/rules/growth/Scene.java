package dev.fragment.rpg.rules.growth;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonNull;
import com.google.gson.JsonObject;
import com.google.gson.JsonPrimitive;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.TextLog;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.TreeSet;

/**
 * One scene of the model's own checks ({@code rules/tools/check_growth_d20.py}), written down by {@code growth_scenes_d20.py} and
 * played here step by step: plain numbers, the dice laid out. After every step the log's lines, the dice left over and how
 * every body stands must be the model's.
 */
final class Scene {
    /** The dice as they are laid out: [sides, face] each; one too many or too few fails. */
    static final class Laid extends Rng {
        private final ArrayDeque<double[]> q = new ArrayDeque<>();
        /** While the fight is made its order is rolled, which counts for nothing. */
        boolean loose = true;

        Laid() {
            super(1);
        }

        void lay(JsonArray dice) {
            q.clear();
            for (JsonElement e : dice) {
                if (e.isJsonArray()) q.add(new double[]{e.getAsJsonArray().get(0).getAsDouble(), e.getAsJsonArray().get(1).getAsDouble()});
                else q.add(new double[]{20, e.getAsDouble()});
            }
        }

        @Override
        public double unit() {
            if (loose) return 0.5;
            double[] x = q.poll();
            if (x == null) throw new AssertionError("one die more is rolled than was laid out");
            return (x[1] - 0.5) / x[0];
        }

        @Override
        public int pick(double[] weights, int n) {
            throw new AssertionError("a pick is drawn");
        }

        @Override
        public int pick(int n) {
            throw new AssertionError("a pick is drawn");
        }
    }

    private static final Growth GROWTH = RulesData.defaults().growth();

    final JsonObject doc;
    final Rules k;
    final RulesData data = RulesData.defaults();
    final Laid rng = new Laid();
    final List<String> lines = new ArrayList<>();
    final List<Unit> party = new ArrayList<>(), foes = new ArrayList<>();
    final Fight fight;
    final Field f;
    /** How every body stands by the model, field by field. */
    private final List<Map<String, JsonElement>> want = new ArrayList<>();
    /** What the model's player did when a member acted by itself. */
    private final ArrayDeque<JsonObject> orders = new ArrayDeque<>();
    /** Rules a check has changed, and what they were. */
    private final Map<String, JsonElement> changed = new HashMap<>();

    Scene(JsonObject doc) {
        this(doc, null);
    }

    /** also: somebody who hears the fight beside the log (the stage player); null: nobody. */
    Scene(JsonObject doc, FightLog also) {
        this.doc = doc;
        k = Rules.before();
        k.set("GROWTH", 2);
        k.set("THINGS", doc.has("things") ? 1 : 0);
        int seat = 0;
        for (JsonElement n : doc.getAsJsonArray("heroes")) {
            String name = n.getAsString();
            JsonObject plain = doc.getAsJsonObject("plain").getAsJsonObject(String.valueOf(seat++));
            Unit u = plain != null ? Unit.hero(k, data.hero(name), 15) : Unit.ally(k, data.ally(name), 15);
            boolean caster = name.equals("Mage") || name.equals("Healer");
            numbers(u, caster ? 10 : 100, 100, 200);
            put(u, "flow", 10.0);
            u.maxMana = u.baseMana = 100;
            u.flips = u.flipsMax = u.sides = u.sidesMax = 0;
            for (String x : List.of("baseFlips", "baseSides")) put(u, x, 0);
            for (String x : List.of("baseArmour", "baseWard")) put(u, x, 12);
            u.baseHp = 200;
            if (plain != null) grow(u, plain, null);
            party.add(u);
        }
        for (String w : doc.get("foes").getAsString().split(" ")) {
            Unit u = Unit.enemy(k, data.enemy("Trork Warrior"), stage(), k.NORMAL, Character.isUpperCase(w.charAt(0)), 1);
            numbers(u, 50, 50, 1000);
            u.wild = u.pack = u.pounces = u.stands = u.brittle = u.numbs = u.aura = false;
            put(u, "weak", new java.util.HashSet<>());
            put(u, "resist", new java.util.HashSet<>());
            put(u, "undead", false);
            u.rank = w.equalsIgnoreCase("f") ? UnitDef.Rank.FRONT : UnitDef.Rank.BACK;
            foes.add(u);
        }
        TextLog text = new TextLog(lines::add);
        fight = new Fight(k, data, party, foes, rng, new Supplies(0), also == null ? text : Scenes.both(text, also), false);
        f = fight.field();
        f.asks = new Wise();
        List<Unit> all = all();
        for (int i = 0; i < all.size(); i++) all.get(i).order = 50 - i;
        for (Unit u : party) {
            u.mana = 100;
            if (!doc.get("vigil").getAsBoolean()) u.keepers = List.of();
        }
        lines.clear();
        rng.loose = false;
        for (JsonElement e : doc.getAsJsonArray("start")) want.add(new LinkedHashMap<>(e.getAsJsonObject().asMap()));
        for (Unit u : foes) u.mana = want.get(u.slot).get("mana").getAsDouble();         // (of no use to an enemy, and by its level)
    }

    private static Stage stage() {
        try {
            var c = Stage.class.getDeclaredConstructors()[0];
            c.setAccessible(true);
            return (Stage) c.newInstance(1, 1, 1, Stage.Kind.NORMAL, 10);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(e);
        }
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

    /** Puts these forms and cards on a hero. bar: its moves; null: every spell of its class, as a scene has them in hand. */
    private void grow(Unit u, JsonObject plain, List<String> bar) {
        Grown.Taken t = new Grown.Taken();
        for (Map.Entry<String, JsonElement> e : plain.getAsJsonObject("forms").entrySet()) t.forms.put(e.getKey(), e.getValue().getAsString());
        for (Map.Entry<String, JsonElement> e : plain.getAsJsonObject("cards").entrySet()) t.cards.put(e.getKey(), e.getValue().getAsInt());
        t.trophy = plain.get("trophy").isJsonNull() ? null : plain.get("trophy").getAsString();
        t.weapon = plain.has("weapon") ? plain.get("weapon").getAsString() : null;
        t.charm = plain.has("charm") ? plain.get("charm").getAsString() : null;
        if (plain.has("relics")) for (JsonElement e : plain.getAsJsonArray("relics")) t.relics.add(e.getAsString());
        if (plain.has("great")) for (JsonElement e : plain.getAsJsonArray("great")) {
            t.greatWeapon |= e.getAsString().equals("weapon");
            t.greatCharm |= e.getAsString().equals("charm");
        }
        List<String> names = bar;
        if (names == null) {
            names = new ArrayList<>(List.of(Skill.STRIKE));
            names.addAll(Growth.spellsOf(u.def));
            names.remove(u.sig.name);
        }
        List<Move> kit = new ArrayList<>();
        for (String n : names) kit.add(GROWTH.move(n, t.forms, t.cards, u.name));
        Grown.make(k, GROWTH, u, t, kit);
        u.restat();
    }

    private List<Unit> all() {
        List<Unit> out = new ArrayList<>(party);
        out.addAll(foes);
        return out;
    }

    private Unit at(int slot) {
        return slot < party.size() ? party.get(slot) : foes.get(slot - party.size());
    }

    private Unit at(JsonElement e) {
        return e == null || e.isJsonNull() ? null : at(e.getAsInt());
    }

    // ---- the steps

    /** Told before each step what it is, and after the last (null): for whoever listens beside the log. */
    java.util.function.Consumer<JsonObject> before = s -> { };
    /** Told once what a check sets by hand for a step is set. */
    Runnable set = () -> { };

    void play() {
        same("as it begins");
        int i = 0;
        for (JsonElement e : doc.getAsJsonArray("steps")) {
            i++;
            JsonObject s = e.getAsJsonObject();
            before.accept(s);
            String where = "step " + i + " (" + s.get("do").getAsString() + (s.has("who") ? " " + at(s.get("who").getAsInt()).name : "")
                    + (s.has("move") ? " " + s.get("move").getAsString() : "") + ")";
            try {
                step(s, where);
            } catch (AssertionError | RuntimeException x) {
                throw new AssertionError(where + ": " + x.getMessage() + "\n  its lines so far: " + String.join("\n    ", lines), x);
            }
        }
        before.accept(null);
        Map<String, Integer> tally = new TreeMap<>();
        for (Map.Entry<String, JsonElement> x : doc.getAsJsonObject("tally").entrySet()) if (x.getValue().getAsInt() != 0) tally.put(x.getKey(), x.getValue().getAsInt());
        Map<String, Integer> mine = new TreeMap<>(f.tally);
        mine.values().removeIf(n -> n == 0);
        assertEquals(tally.toString(), mine.toString(), "the tallies");
        JsonObject r = doc.getAsJsonObject("result");
        assertEquals("flips %s side %s step %s payback %s afterglow %s vigil %s".formatted(r.get("flips"), r.get("side"), r.get("step"), r.get("payback"), r.get("afterglow"), r.get("vigil")),
                "flips %s side %s step %s payback %s afterglow %s vigil %s".formatted(fight.result.flips, fight.result.sidesteps, fight.result.stepIns, fight.result.paybacks,
                        fight.result.afterglows, fight.result.vigils), "the fight's counts");
    }

    private void step(JsonObject s, String where) {
        if (s.has("set")) for (JsonElement e : s.getAsJsonArray("set")) {
            JsonArray a = e.getAsJsonArray();
            byHand(at(a.get(0).getAsInt()), a.get(1).getAsString(), a.get(2));
            want.get(a.get(0).getAsInt()).put(a.get(1).getAsString(), a.get(2));
        }
        set.run();
        rules(s.has("rules") ? s.getAsJsonObject("rules") : new JsonObject());
        same("before it");
        orders.clear();
        if (s.has("orders")) for (JsonElement e : s.getAsJsonArray("orders")) orders.add(e.getAsJsonObject());
        rng.lay(s.getAsJsonArray("dice"));
        lines.clear();
        int got = carryOut(s);
        List<String> said = new ArrayList<>();
        for (JsonElement e : s.getAsJsonArray("log")) said.add(e.getAsString());
        assertEquals(String.join("\n", said), String.join("\n", lines), "the log");
        assertEquals(s.get("left").getAsInt(), rng.q.size(), "dice left over");
        if (s.has("got")) assertEquals(s.get("got").getAsInt(), got, "what it answers");
        assertEquals(0, orders.size(), "actions not taken");
        for (JsonElement e : s.getAsJsonArray("after")) {
            JsonArray a = e.getAsJsonArray();
            want.get(a.get(0).getAsInt()).put(a.get(1).getAsString(), a.get(2));
        }
        same("after it");
    }

    private void rules(JsonObject now) {
        changed.forEach((key, was) -> k.set(key, was.getAsDouble()));
        changed.clear();
        for (Map.Entry<String, JsonElement> e : now.entrySet()) {
            try {
                changed.put(e.getKey(), new JsonPrimitive(((Number) Rules.class.getField(e.getKey()).get(k)).doubleValue()));
            } catch (ReflectiveOperationException x) {
                throw new IllegalStateException(x);
            }
            k.set(e.getKey(), e.getValue().getAsDouble());
        }
    }

    private int carryOut(JsonObject s) {
        String what = s.get("do").getAsString();
        Unit u = s.has("who") ? at(s.get("who").getAsInt()) : null;
        switch (what) {
            case "cast" -> {
                f.turn++;
                Move m = move(u, s.get("move").getAsString());
                List<Unit> group = group(s.get("at"));
                Unit one = group == null ? at(s.get("at")) : null, first = group != null ? group.get(0) : one;
                boolean steady = !s.get("used").getAsBoolean() && u.classPower == UnitDef.Power.STEADY && u.uses > 0 && m.kind == Skill.Kind.ATTACK && m.later == 0
                        && Dice.steadyPays(k, u, m, first);
                Band.play(u, m, group, one, steady, f);
            }
            case "foe" -> {
                f.turn++;
                Skill m = data.skill(s.get("move").getAsString());
                if (s.has("changed")) {
                    JsonObject c = s.getAsJsonObject("changed");
                    m = Move.full(m).with(d -> c.entrySet().forEach(e -> d.set(e.getKey(), e.getValue())));
                }
                u.intents.clear();
                u.intents.add(new Intent(m, m.target == Skill.Target.ONE ? party.get(s.get("at").getAsInt()) : null));
                u.intents.add(new Intent(data.skill("Howl"), null));
                f.rounds.enemyAct(u);
                f.whole();
            }
            case "turn" -> {
                f.turn++;
                double mana = u.mana;
                f.rounds.upkeep(u);
                u.mana = mana;
                Turns.turnStarts(u, f);
            }
            case "ends" -> Turns.turnEnds(u, f);
            case "round" -> {
                f.round++;
                Turns.roundStarts(f);
                for (Unit p : party) {
                    p.stepped = p.paid = p.vigiled = p.followed = false;
                    p.stepsRound = 0;
                }
            }
            case "fight_starts" -> Turns.fightStarts(f);
            case "opens" -> Turns.opens(f);
            case "daybreak" -> Band.daybreak(u, group(s.get("at")), f);
            case "powered" -> Band.powered(u, f);
            case "event" -> Rows.event(u, Words.find(Words.When.class, s.get("when").getAsString()), new Blow(u, null, null, null), f);
            case "fallen" -> Harm.fallen(u, null, f, null);
            case "late" -> {
                return Turns.late(u, f) ? 1 : 0;
            }
            case "more_actions" -> {
                return Turns.moreActions(u, s.get("felled").getAsInt(), f);
            }
            case "starts" -> Gear.starts(f);
            case "rounds" -> Gear.rounds(f);
            case "rushes" -> {
                return Gear.rushes(u, s.get("round").getAsInt(), f);
            }
            case "rests" -> {
                return Gear.rests(u, s.get("round").getAsInt(), f) ? 1 : 0;
            }
            case "sip" -> Gear.sip(u, f);
            case "use" -> {
                JsonArray belt = s.getAsJsonArray("belt");
                fight.supplies.belt.clear();
                for (JsonElement e : belt.get(0).getAsJsonArray()) fight.supplies.belt.add(e.getAsString());
                Gear.open(u, data.treasure().item(s.get("bottle").getAsString()), s.has("rank") ? UnitDef.Rank.valueOf(s.get("rank").getAsString().toUpperCase(java.util.Locale.ROOT)) : null, at(s.get("at")), f);
                assertEquals(plain(belt.get(1)), plain(list(fight.supplies.belt.toArray())), "what is left on the belt");
            }
            case "free_blow" -> Throws.freeBlow(f, u, s.get("src").getAsString(), s.get("share").getAsDouble(), at(s.get("at")));
            case "regrow" -> grow(u, s.getAsJsonObject("grown"), Growth.carried(u.def, u.level, Map.of(), k.CARRY));
            case "quick" -> {
                fight.supplies.potions = s.getAsJsonArray("potions").get(0).getAsInt();
                boolean some = !s.get("quick").isJsonNull();
                if (some) f.rounds.quick(u, quick(u, s.getAsJsonObject("quick")));
                assertEquals(s.getAsJsonArray("potions").get(1).getAsInt(), fight.supplies.potions, "potions left");
                return some || s.get("used").getAsBoolean() ? 1 : 0;
            }
            default -> throw new IllegalArgumentException("no step is called " + what);
        }
        return 0;
    }

    private List<Unit> group(JsonElement at) {
        if (at == null || !at.isJsonArray()) return null;
        List<Unit> out = new ArrayList<>();
        for (JsonElement e : at.getAsJsonArray()) out.add(at(e.getAsInt()));
        return out;
    }

    private Unit first(JsonElement at) {
        List<Unit> g = group(at);
        return g != null ? g.get(0) : at(at);
    }

    private static Move move(Unit u, String name) {
        if (u.sig != null && u.sig.name.equals(name)) return (Move) u.sig;
        for (Skill s : u.kit) if (s.name.equals(name)) return Move.full(s);
        throw new IllegalArgumentException(u.name + " has no " + name);
    }

    private Order quick(Unit u, JsonObject q) {
        String what = q.get("what").getAsString();
        return switch (what) {
            case "Daybreak" -> Order.power();
            case "loot" -> Order.skill(u.notes.loot, first(q.get("at")));
            case "Potion" -> Order.skill(Band.potion(u, f), first(q.get("at")));
            default -> Order.skill(move(u, what), first(q.get("at")));
        };
    }

    /** The model's simulated player: its orders as they were written down, its other answers as the rules call them wise. */
    private final class Wise implements Asks {
        @Override
        public Act act(Unit u, boolean quick) {
            JsonObject o = orders.poll();
            if (o == null) throw new AssertionError(u.name + " acts once more than in the model");
            if (o.has("quick")) return Act.quick(quick(u, o.getAsJsonObject("quick")));
            rng.unit();                         // would it slip? (it does not)
            return Act.order(switch (o.get("kind").getAsString()) {
                case "guard" -> Order.guard();
                case "power" -> Order.power();
                default -> Order.skill(move(u, o.get("move").getAsString()), first(o.get("at")));
            });
        }

        @Override
        public boolean onrush(Unit u) {
            return false;
        }

        @Override
        public int flip(Roll r) {
            return r.holds() ? Band.wiseDawn(k, r) : Attack.wiseFlip(k, r);
        }

        @Override
        public boolean turn(Roll r, Unit holder, int die, Fight.Turning whose) {
            return true;
        }

        @Override
        public int choose(Choice c) {
            return c.wise();
        }

        @Override
        public Unit freeBlow(Unit p, Move s, List<Unit> pool) {
            return Worth.best(k, p, s, pool);
        }
    }

    // ---- how a body stands, in the words both sides use

    private static JsonElement js(double x) {
        return new JsonPrimitive(x);
    }

    private static JsonElement js(boolean x) {
        return new JsonPrimitive(x ? 1 : 0);
    }

    private static JsonElement js(String x) {
        return x == null ? JsonNull.INSTANCE : new JsonPrimitive(x);
    }

    private static JsonElement slot(int x) {
        return x < 0 ? JsonNull.INSTANCE : new JsonPrimitive(x);
    }

    private static JsonElement slot(Unit u) {
        return u == null ? JsonNull.INSTANCE : new JsonPrimitive(u.slot);
    }

    private static JsonArray list(Object... xs) {
        JsonArray out = new JsonArray();
        for (Object x : xs) {
            out.add(x instanceof JsonElement e ? e : x instanceof Number n ? new JsonPrimitive(n) : js((String) x));
        }
        return out;
    }

    private static JsonArray faces(Collection<Integer> xs) {
        JsonArray out = new JsonArray();
        for (int x : xs) out.add(x);
        return out;
    }

    Map<String, JsonElement> body(Unit u) {
        Map<String, JsonElement> b = new LinkedHashMap<>();
        Notes n = u.notes;
        b.put("hp", js(u.hp));
        b.put("max_hp", js(u.maxHp));
        b.put("mana", js(u.mana));
        b.put("power", js(u.power));
        b.put("magic", js(u.magic));
        b.put("armour", js(u.armour));
        b.put("ward", js(u.ward));
        b.put("shield", js(u.shield));
        b.put("shield_t", js(u.shieldT));
        b.put("burn_t", js(u.burnT));
        b.put("burn_d", js(u.burnD));
        b.put("burn_by", slot(u.burnBy));
        b.put("chill", js(u.chill));
        b.put("chill_by", slot(u.chillBy));
        b.put("buffet", js(u.buffet));
        b.put("buffet_by", slot(u.buffetBy));
        b.put("stag", js(u.stag));
        b.put("stag_by", slot(u.stagBy));
        b.put("dazzle", js(u.dazzle));
        b.put("steady", js(u.steady));
        b.put("skip", js(u.skip));
        b.put("cower", js(u.cower));
        b.put("topcut", u.topcut < 0 ? JsonNull.INSTANCE : js(u.topcut));
        b.put("taunt", js(u.taunt));
        b.put("guard", js(u.guard));
        b.put("flips", js(u.flips));
        b.put("flips_max", js(u.flipsMax));
        b.put("sides", js(u.sides));
        b.put("fate", u.fate == 0 ? JsonNull.INSTANCE : js(u.fate));
        b.put("sigc", js(u.sigc));
        b.put("at", js(u.at == null ? null : u.at.word));
        b.put("goad_by", slot(u.goadBy));
        b.put("goad_n", js(u.goadN));
        b.put("quarry", js(u.quarry));
        b.put("quarry_by", slot(u.quarryBy));
        b.put("d4_owed", js(u.d4Owed));
        b.put("anthem", js(u.anthem));
        b.put("killdraw", js(u.killdraw));
        b.put("uses", js(u.uses));
        b.put("uses_max", js(u.usesMax));
        b.put("order", js(u.order));
        b.put("numb", js(u.numb));
        b.put("undead", js(u.undead));
        b.put("gold", faces(u.gold));
        b.put("plates", js(n.plates));
        b.put("bared", js(n.bared));
        b.put("stones", js(n.stones));
        b.put("arrows", js(n.arrows));
        b.put("flames", js(n.flames));
        b.put("number", js(n.number));
        b.put("scars", faces(new TreeSet<>(n.scars)));
        b.put("mark", js(n.mark == null ? null : n.mark.word));
        b.put("free", js(n.nextFree));
        b.put("rings", js(n.rings));
        b.put("ringed", slot(n.ringed));
        b.put("owed", faces(n.owed));
        b.put("beat", js(n.beat));
        b.put("struck", js(n.struck));
        b.put("felled", js(n.felled));
        b.put("clung", js(n.clung));
        b.put("loot", js(n.loot == null ? null : n.loot.name));
        JsonObject worn = new JsonObject();
        for (Mark m : u.worn.values()) {
            double x = m.name.equals(Mark.HEARTH) || m.name.equals(Mark.GOADED) ? 0 : m.x;
            worn.add(m.name, list(m.turns, x, m.n, m.src));
        }
        b.put("worn", worn);
        b.put("aegis", u.aegis == null ? JsonNull.INSTANCE : list(u.aegis.src, u.aegis.took, u.aegis.full));
        JsonArray things = new JsonArray();
        for (Thing t : u.things) {
            things.add(list(t.kind.word, t.turns, t.n, t.x, t.amt, t.src, slot(t.body), slot(t.other), js(t.rank == null ? null : t.rank.word)));
        }
        b.put("things", things);
        JsonArray shown = new JsonArray();
        for (Intent it : u.intents) {
            JsonArray a = list(it.skill.name, slot(it.target));
            if (it.told) a.add(list(it.pips, it.brace, it.wind, it.broken ? 1 : 0));
            shown.add(a);
        }
        b.put("intents", shown);
        b.put("trophy", js(u.grown == null ? null : u.grown.taken.trophy));
        if (k.things()) {
            b.put("sparks", js(n.sparks));
            b.put("empty", js(n.empty));
            b.put("candle", js(n.candle == Notes.Candle.WHOLE ? null : n.candle.name().toLowerCase(java.util.Locale.ROOT)));
            b.put("first", js(n.first));
            b.put("bell", list(n.bell.toArray()));
            b.put("bell_n", js(n.bellN));
            b.put("max_mana", js(u.side == Unit.PARTY ? u.maxMana : 0));
        }
        return b;
    }

    /** Numbers by their value, whatever the type they were written in; nothing, nobody and 0 are the same. */
    private static String plain(JsonElement e) {
        if (e == null || e.isJsonNull()) return "0";
        if (e.isJsonArray()) {
            StringBuilder b = new StringBuilder("[");
            for (JsonElement x : e.getAsJsonArray()) b.append(b.length() > 1 ? ", " : "").append(plain(x));
            return b.length() == 1 ? "0" : b.append("]").toString();
        }
        if (e.isJsonObject()) {
            TreeMap<String, String> out = new TreeMap<>();
            for (Map.Entry<String, JsonElement> x : e.getAsJsonObject().entrySet()) out.put(x.getKey(), plain(x.getValue()));
            return out.isEmpty() ? "0" : out.toString();
        }
        JsonPrimitive p = e.getAsJsonPrimitive();
        if (p.isBoolean()) return p.getAsBoolean() ? "1" : "0";
        if (!p.isNumber()) return p.getAsString();
        double x = p.getAsDouble();
        return x == Math.rint(x) ? String.valueOf((long) x) : String.valueOf(x);
    }

    private void same(String when) {
        List<Unit> all = all();
        StringBuilder odd = new StringBuilder();
        for (int i = 0; i < all.size(); i++) {
            Map<String, JsonElement> mine = body(all.get(i)), his = want.get(i);
            for (String key : mine.keySet()) {
                String a = plain(his.get(key)), b = plain(mine.get(key));
                if (!a.equals(b)) odd.append("\n  ").append(i).append(' ').append(all.get(i).name).append(' ').append(key).append(": the model has ").append(a).append(", Java ").append(b);
            }
        }
        if (!odd.isEmpty()) throw new AssertionError("how they stand " + when + ":" + odd);
    }

    /** What a check sets by hand. */
    private void byHand(Unit u, String field, JsonElement v) {
        int n = v.isJsonPrimitive() && v.getAsJsonPrimitive().isNumber() ? (int) v.getAsDouble() : v.isJsonNull() ? -1 : 0;
        switch (field) {
            case "hp" -> u.hp = n;
            case "max_hp" -> u.maxHp = n;
            case "mana" -> u.mana = v.getAsDouble();
            case "power" -> u.power = v.getAsDouble();
            case "magic" -> u.magic = v.getAsDouble();
            case "armour" -> u.armour = n;
            case "ward" -> u.ward = n;
            case "shield" -> u.shield = v.getAsDouble();
            case "shield_t" -> u.shieldT = n;
            case "aegis" -> {
                if (!v.isJsonNull()) throw new IllegalArgumentException("a shield's traits set by hand");
                u.aegis = null;
            }
            case "burn_t" -> u.burnT = n;
            case "burn_d" -> u.burnD = v.getAsDouble();
            case "burn_by" -> u.burnBy = n;
            case "chill" -> u.chill = n;
            case "chill_by" -> u.chillBy = n;
            case "buffet" -> u.buffet = n;
            case "buffet_by" -> u.buffetBy = n;
            case "stag" -> u.stag = n != 0;
            case "stag_by" -> u.stagBy = n;
            case "dazzle" -> u.dazzle = n;
            case "skip" -> u.skip = n;
            case "cower" -> u.cower = n;
            case "guard" -> u.guard = n != 0;
            case "flips" -> u.flips = n;
            case "flips_max" -> u.flipsMax = n;
            case "sides" -> u.sides = n;
            case "uses" -> u.uses = n;
            case "uses_max" -> u.usesMax = n;
            case "numb" -> u.numb = n;
            case "undead" -> put(u, "undead", n != 0);
            case "killdraw" -> u.killdraw = n != 0;
            case "order" -> u.order = n;
            case "quarry" -> u.quarry = n;
            case "empty" -> u.notes.empty = n != 0;
            case "max_mana" -> u.maxMana = v.getAsDouble();
            case "stones" -> u.notes.stones = n;
            case "gold" -> {
                u.gold.clear();
                for (JsonElement e : v.getAsJsonArray()) u.gold.add(e.getAsInt());
            }
            case "loot" -> u.notes.loot = Band.loot(f, data.skill(v.getAsString()));
            case "intents" -> {
                u.intents.clear();
                for (JsonElement e : v.getAsJsonArray()) {
                    JsonArray a = e.getAsJsonArray();
                    Intent it = new Intent(data.skill(a.get(0).getAsString()), at(a.get(1)));
                    if (a.size() > 2) {
                        JsonArray t = a.get(2).getAsJsonArray();
                        it.pips = t.get(0).getAsInt();
                        it.brace = t.get(1).getAsInt();
                        it.wind = t.get(2).getAsInt();
                        it.broken = t.get(3).getAsInt() != 0;
                    } else {
                        it.told = false;
                    }
                    u.intents.add(it);
                }
            }
            default -> throw new IllegalArgumentException("a check sets " + field + " by hand, which the twin's scene does not know");
        }
    }
}
