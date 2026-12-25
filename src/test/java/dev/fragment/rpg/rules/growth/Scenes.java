package dev.fragment.rpg.rules.growth;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Fixtures;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Consumer;

/**
 * The model's own scenes of growth ({@link Scene}) and whole fights by lot ({@link Rolling}) for whoever listens to a fight and
 * is not of this package: the stage's tests. A test helper.
 */
public final class Scenes {
    private Scenes() { }

    /** One listener that tells two, each in full: what one of them does with a call is its own affair. */
    public static FightLog both(FightLog a, FightLog b) {
        return (FightLog) Proxy.newProxyInstance(FightLog.class.getClassLoader(), new Class<?>[]{FightLog.class}, (p, m, args) -> {
            try {
                if (m.getDeclaringClass() == Object.class) return m.invoke(a, args);
                m.invoke(a, args);
                return m.invoke(b, args);
            } catch (InvocationTargetException e) {
                throw e.getCause();
            }
        });
    }

    /** One scene of the model's checks: which check it is of, whose forms and cards are in it, its steps. */
    public static final class One {
        public final String check;
        /** Which of its check's scenes it is, from 1. */
        public final int nth;
        private final JsonObject doc;

        private One(String check, int nth, JsonObject doc) {
            this.check = check;
            this.nth = nth;
            this.doc = doc;
        }

        /** The names of the forms its heroes have. */
        public Set<String> forms() {
            Set<String> out = new LinkedHashSet<>();
            for (Map.Entry<String, JsonElement> h : doc.getAsJsonObject("plain").entrySet()) {
                for (Map.Entry<String, JsonElement> f : h.getValue().getAsJsonObject().getAsJsonObject("forms").entrySet()) out.add(f.getValue().getAsString());
            }
            return out;
        }

        /** The names of the cards its heroes have. */
        public Set<String> cards() {
            Set<String> out = new LinkedHashSet<>();
            for (Map.Entry<String, JsonElement> h : doc.getAsJsonObject("plain").entrySet()) out.addAll(h.getValue().getAsJsonObject().getAsJsonObject("cards").keySet());
            return out;
        }

        /** Plays it with a listener beside the log. made: told the fight before its first step; step: told what each step is before it ("cast 0 Fireball", "turn 2"), null after the last. */
        public void play(FightLog also, Consumer<Fight> made, Consumer<String> step) {
            play(also, made, step, () -> { });
        }

        /** ... set: told once what a check sets by hand for a step is set. */
        public void play(FightLog also, Consumer<Fight> made, Consumer<String> step, Runnable set) {
            Scene s = new Scene(doc, also);
            s.set = set;
            made.accept(s.fight);
            s.before = o -> step.accept(o == null ? null : o.get("do").getAsString() + (o.has("who") ? " " + o.get("who").getAsInt() : "") + (o.has("move") ? " " + o.get("move").getAsString() : ""));
            s.play();
        }

        @Override
        public String toString() {
            return check + " " + nth;
        }
    }

    /** Every scene, in the model's order. */
    public static List<One> all() {
        return of("growth_scenes.jsonl");
    }

    /** Every scene of what heroes wear and bottles do (Rules.THINGS). */
    public static List<One> things() {
        return of("things_scenes.jsonl");
    }

    private static List<One> of(String file) {
        List<One> out = new ArrayList<>();
        String last = null;
        int n = 0;
        for (String line : Fixtures.lines("rules", "results", "d20", file)) {
            JsonObject o = JsonParser.parseString(line).getAsJsonObject();
            String check = o.get("check").getAsString();
            n = check.equals(last) ? n + 1 : 1;
            last = check;
            out.add(new One(check, n, o));
        }
        return out;
    }

    /** A whole fight by lot: a band with forms and cards drawn at random, creatures drawn at random. */
    public static Fight rolled(long seed, FightLog log) {
        return Rolling.fight(seed, log);
    }

    /** Who plays such a fight: any order the rules allow, any answer they take. */
    public static Player roller(long seed) {
        return new Rolling(seed);
    }

    /** Plays such a fight to its end as a game does; told: called before each answer is given and at the end. How many answers it took. */
    public static int step(Fight f, long seed, Runnable told) {
        Rolling r = new Rolling(seed);
        int n = 0;
        while (!f.over()) {
            n += r.step(f, 1);
            told.run();
        }
        return n;
    }

    /** The rules those fights are played by. */
    public static Rules rules() {
        return Rolling.rules();
    }

    /** Everybody in a fight. */
    public static List<Unit> everybody(Fight f) {
        List<Unit> out = new ArrayList<>(f.party);
        out.addAll(f.foes);
        return out;
    }
}
