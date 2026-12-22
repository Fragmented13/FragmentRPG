package dev.fragment.rpg.stage;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * How each action plays, from {@code rpg/actions.json}: templates of timings (the Motion tab's strike, charge and wave,
 * and proposals for the other shapes), which template a skill of a given shape takes, and what single skills change.
 * All times are milliseconds.
 */
public final class Actions {
    public static final String FILE = "rpg/actions.json";

    /** The timings of one use of one skill, after the skill's own changes, a Signature's shorter replay and the speed. */
    public static final class Plan {
        public final String template;
        /** How it reaches its targets: dash, shot, ground, drop or none. */
        public final String reach;
        public final String element;
        /** A Signature: its name is shown as a title and the camera pulls back. */
        public final boolean title;
        /** An enemy's shown move lights up; 0 for the party. */
        public final int announce;
        public final int windup, travel;
        /** From the first hit to the end of the last hit's hold. */
        public final int hits;
        public final int recoil, linger, settle;
        /** How much of the recoil the attacker stays where it struck before it goes home: a heavy blow has to be got over. */
        public final int rest;
        private final int[] hold, spread;
        private final JsonObject effects, sounds;

        private Plan(String template, JsonObject o, String reach, String element, int minWindup, double speed) {
            this.template = template;
            this.reach = reach;
            this.element = element;
            title = Json.flag(o, "title", false);
            announce = scaled(Json.whole(o, "announce", 0), speed);
            int w = Json.whole(o, "windup", 0);
            windup = w >= minWindup ? Math.max(minWindup, scaled(w, speed)) : w;     // fast mode never hides what is coming
            travel = Json.whole(o, "travel", 0);
            hits = Json.whole(o, "hits", 0);
            recoil = Json.whole(o, "recoil", 0);
            rest = Math.min(recoil, Json.whole(o, "rest", 0));
            linger = scaled(Json.whole(o, "linger", 0), speed);
            settle = scaled(Json.whole(o, "settle", 0), speed);
            hold = Json.has(o, "hold") ? Json.wholes(o.get("hold"), "hold") : new int[]{0, 0};
            spread = Json.has(o, "spread") ? Json.wholes(o.get("spread"), "spread") : new int[]{0};
            effects = Json.has(o, "effects") ? o.getAsJsonObject("effects") : null;
            sounds = Json.has(o, "sounds") ? o.getAsJsonObject("sounds") : null;
        }

        public int length() {
            return announce + windup + travel + hits + recoil + linger + settle;
        }

        private Plan(Plan p, int windup, int recoil, int linger, int settle) {
            template = p.template;
            reach = p.reach;
            element = p.element;
            title = p.title;
            announce = p.announce;
            this.windup = windup;
            travel = p.travel;
            hits = p.hits;
            this.recoil = recoil;
            this.linger = linger;
            this.settle = settle;
            rest = Math.min(recoil, p.rest);
            hold = p.hold;
            spread = p.spread;
            effects = p.effects;
            sounds = p.sounds;
        }

        /** What is left of a recoil at least, ms: whoever ran in has to get home. */
        static final int MIN_RECOIL = 200;

        /**
         * (GROWTH) The same move with so many ms more in it (the throws a card or a form adds), short enough that the next turn may
         * begin cap ms after its start: what is too much comes out of the settle past the hand-off (lead), the linger, the recoil
         * and, last, a long wind-up, never out of the way or the hits. stays: whether its linger is played at all. The same
         * plan if it is short enough as it is.
         */
        public Plan fitted(int cap, int more, int lead, boolean stays, int minWindup) {
            int over = announce + windup + travel + hits + more + recoil + (stays ? linger : 0) + Math.max(0, settle - lead) - cap;
            if (over <= 0) return this;
            int se = settle, li = linger, re = recoil, wi = windup;
            int take = Math.min(over, Math.max(0, se - lead));
            se -= take;
            over -= take;
            if (stays) {
                take = Math.min(over, li);
                li -= take;
                over -= take;
            }
            take = Math.min(over, Math.max(0, re - MIN_RECOIL));
            re -= take;
            over -= take;
            take = Math.min(over, Math.max(0, wi - minWindup));
            wi -= take;
            return new Plan(this, wi, re, li, se);
        }

        /** When hit number i lands, counted from the first. Past the list's end a hit lands with the last one. */
        public int spread(int i) {
            return spread[Math.min(i, spread.length - 1)];
        }

        /** The hold of the first hit that lands, and of the last. The hits between them do not hold. */
        public int holdFirst() {
            return hold[0];
        }

        public int holdLast() {
            return hold[hold.length - 1];
        }

        /** The asset this skill names for an effect role (gather, travel, land, stay), or null. */
        public String effect(String role) {
            return effects == null ? null : Json.str(effects, role, null);
        }

        public String sound(String role) {
            return sounds == null ? null : Json.str(sounds, role, null);
        }
    }

    /** A value shown in steps changes this many times, this far apart: what a panel moved by the server can do. */
    public final int steps, stepMs;
    public final int minWindup, turnLead, cameraReturn, sidestep, knockback;
    /**
     * The least time a unit takes to run to its target (Angel's pick in check 3, Nov 29: 15 ticks for about 4 blocks;
     * 0.16 s read as a jump), and how long a hit's tint lasts (his pick in check 5: 8 ticks). 0 keeps a template's own.
     */
    public final int dash, tint;
    /** How much of a tint's start is a white flash, ms; the element's colour has the rest. 0: no flash. */
    public final int flash;

    /**
     * How one weight of hit feels: how hard the camera is thrown and for how long it swings (ms), the knock-back's
     * share of the full shove, how much longer than the hold the unit takes to answer (ms), and for how long time
     * stops on it for the player (ms; 0: not at all).
     */
    public record Weight(String name, double jolt, int shake, double shove, int late, int stop) { }

    /** The four weights of a hit (the Motion tab, A hit by weight). */
    public final Weight light, heavy, crit, kill;
    /** The blow that puts a mini-boss or a boss down: the longest stop there is. */
    public final Weight last;
    /** A move whose multiplier in the rules is at least this lands heavy. */
    public final double heavyFrom;
    /** A unit answers a hit (its hurt clip and shove, or its fall) no later than this after it, ms: the bar's one instant. */
    public static final int ANSWER_BY = 200;
    /** How long after a hit its stop begins, ms: a tick, so that the hit's picture, its flash and the camera's throw have begun. */
    public final int stopAfter;
    /** The server's tick, ms: a stop is whole ticks, and one shorter than two is not worth making. */
    public static final int TICK = 33;
    private final JsonObject small, templates, shapes, skills;

    private Actions(JsonObject o) {
        steps = Json.whole(o, "steps", 5);
        stepMs = Json.whole(o, "stepMs", 45);
        minWindup = Json.whole(o, "minWindup", 300);
        turnLead = Json.whole(o, "turnLead", 500);
        cameraReturn = Json.whole(o, "cameraReturn", 400);
        sidestep = Json.whole(o, "sidestep", 200);
        knockback = Json.whole(o, "knockback", 300);
        dash = Json.whole(o, "dash", 0);
        tint = Json.whole(o, "tint", 0);
        flash = Json.whole(o, "flash", 0);
        JsonObject w = need(o, "weights");
        heavyFrom = Json.num(w, "heavyFrom", 1.3);
        stopAfter = Json.whole(w, "stopAfter", TICK);
        light = weight(w, "light");
        heavy = weight(w, "heavy");
        crit = weight(w, "crit");
        kill = weight(w, "kill");
        last = Json.has(w, "last") ? weight(w, "last") : kill;
        small = need(o, "small");
        templates = need(o, "templates");
        shapes = need(o, "shapes");
        skills = Json.has(o, "skills") ? o.getAsJsonObject("skills") : new JsonObject();
        for (Map.Entry<String, JsonElement> e : shapes.entrySet()) template(e.getValue().getAsString());
        for (Map.Entry<String, JsonElement> e : skills.entrySet()) {
            JsonObject s = e.getValue().getAsJsonObject();
            if (Json.has(s, "template")) template(Json.str(s, "template", null));
        }
    }

    private static Weight weight(JsonObject weights, String name) {
        JsonObject o = need(weights, name);
        return new Weight(name, Json.num(o, "jolt", 1.0), Json.whole(o, "shake", 66), Json.num(o, "shove", 1.0), Json.whole(o, "late", 0), Json.whole(o, "stop", 0));
    }

    /**
     * The weight a hit lands with: a kill's if its target falls, else a critical's if the roll was one, else by the
     * move, heavy from a multiplier of {@link #heavyFrom}. An area skill's hits are light each (0.6 to 0.9 a target).
     */
    public Weight weight(double mult, boolean critical, boolean fell) {
        return fell ? kill : critical ? crit : mult >= heavyFrom ? heavy : light;
    }

    /** The same, for a blow on one that may be a mini-boss or a boss (star): the one it falls to is the last. */
    public Weight weight(double mult, boolean critical, boolean fell, boolean star) {
        return fell && star ? last : weight(mult, critical, fell);
    }

    /** When a hit unit answers, counted from the hit: the hold and how late its weight answers, inside what is left before the next hit. */
    public int answer(int hold, Weight w, int room) {
        return Math.max(hold, Math.min(Math.min(hold + w.late(), room), ANSWER_BY));
    }

    /**
     * How long time stops for the player on a hit of this weight, ms: the weight's stop, unless the next hit of the
     * same move lands room ms after this one. Then it is cut to whole ticks that end a tick before that hit, and a
     * stop of under two ticks is none.
     */
    public int stop(Weight w, int room) {
        if (w.stop() <= 0) return 0;
        if (room == Integer.MAX_VALUE || w.stop() <= room - stopAfter - TICK) return w.stop();
        int most = (room - stopAfter - TICK) / TICK * TICK;
        return most < 2 * TICK ? 0 : most;
    }

    private static JsonObject need(JsonObject o, String key) {
        if (!Json.has(o, key) || !o.get(key).isJsonObject()) throw new IllegalArgumentException("actions.json has no \"" + key + "\"");
        return o.getAsJsonObject(key);
    }

    private JsonObject template(String name) {
        if (name == null || !Json.has(templates, name)) throw new IllegalArgumentException("actions.json has no template \"" + name + "\"");
        return templates.getAsJsonObject(name);
    }

    public static Actions defaults() {
        try (InputStream in = Actions.class.getClassLoader().getResourceAsStream(FILE)) {
            if (in == null) throw new IllegalStateException(FILE + " is not in the jar");
            return read(new InputStreamReader(in, StandardCharsets.UTF_8));
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read " + FILE, e);
        }
    }

    public static Actions read(Reader r) {
        JsonElement root = JsonParser.parseReader(r);
        if (root == null || !root.isJsonObject()) throw new IllegalArgumentException("actions.json must be one object");
        return new Actions(root.getAsJsonObject());
    }

    /** A short beat's length (round, turn, burn, stagger, sip, guard, fall, end, broken, fresh), or the gap between shown moves (intent). */
    public int small(String name, double speed) {
        int ms = Json.whole(small, name, 0);
        return name.equals("burn") || name.equals("fall") || name.equals("intent") ? ms : scaled(ms, speed);
    }

    /** The names of the skills that have an entry of their own. */
    public java.util.Set<String> named() {
        return skills.keySet();
    }

    /**
     * The timings for this unit using this skill. Again: a Signature already played in this fight, which plays shorter.
     * Speed 1, 1.5 or 2 shortens the announce, the wind-up, the linger and the settle, never the travel or the hits.
     */
    public Plan plan(Rules k, Unit actor, Skill s, boolean again, double speed) {
        return plan(k, actor, s, again, speed, null);
    }

    /** ... with some of its numbers another's (a form's own, {@link Forms.Row#plan}; "again" in it for a Signature played before); null: none. */
    public Plan plan(Rules k, Unit actor, Skill s, boolean again, double speed, JsonObject own) {
        JsonObject entry = Json.has(skills, s.name) ? skills.getAsJsonObject(s.name) : null;
        boolean anew = own != null && Json.has(own, "template");         // a form that is another kind of move than its spell
        String name = anew ? Json.str(own, "template", null) : entry != null && Json.has(entry, "template") ? Json.str(entry, "template", null) : shape(actor, s);
        Map<String, JsonElement> merged = new LinkedHashMap<>();
        for (Map.Entry<String, JsonElement> e : template(name).entrySet()) merged.put(e.getKey(), e.getValue());
        boolean ownReach = false;
        if (entry != null) {
            for (Map.Entry<String, JsonElement> e : entry.entrySet()) {
                if (e.getKey().equals("again") || e.getKey().equals("template") || anew && !e.getKey().equals("element") && !e.getKey().equals("title")) continue;
                merged.put(e.getKey(), e.getValue());
                ownReach |= e.getKey().equals("reach");
            }
            if (again && !anew && Json.has(entry, "again")) {
                for (Map.Entry<String, JsonElement> e : entry.getAsJsonObject("again").entrySet()) merged.put(e.getKey(), e.getValue());
            }
        }
        if (own != null) {
            for (Map.Entry<String, JsonElement> e : own.entrySet()) {
                if (e.getKey().equals("again") || e.getKey().equals("template")) continue;
                merged.put(e.getKey(), e.getValue());
                ownReach |= e.getKey().equals("reach");
            }
            if (again && Json.has(own, "again")) {
                for (Map.Entry<String, JsonElement> e : own.getAsJsonObject("again").entrySet()) merged.put(e.getKey(), e.getValue());
            }
        }
        JsonObject o = new JsonObject();
        for (Map.Entry<String, JsonElement> e : merged.entrySet()) o.add(e.getKey(), e.getValue());
        String reach = Json.str(o, "reach", "none");
        // a caster's Strike is a bolt; (R6) so is the Skald's (SKALD_SPELL): the rules' own test, Dice.bolt
        boolean bolt = s.magic || s.strike && dev.fragment.rpg.rules.Dice.bolt(k, actor);
        // a Strike the rules give an arrow's reach (the Ranger's, R2) is a shot too: read from the rules, never the class
        if (reach.equals("auto")) reach = bolt || dev.fragment.rpg.rules.Dice.reach(k, actor, s) == dev.fragment.rpg.rules.Dice.Reach.ARROW ? "shot" : "dash";
        else if (reach.equals("dash") && !ownReach && s.magic) reach = "shot";
        if (reach.equals("dash") && Json.whole(o, "travel", 0) < dash) o.addProperty("travel", dash);   // a run is never a blink
        // nor is a bolt: one that flies takes its flight, where the template has one (a caster's Strike: the Motion tab,
        // Dec 9. At the strike's travel of 120 ms the bolt was flown in 60, and nothing was seen of it but its hit)
        if (reach.equals("shot") && Json.has(o, "flight")) o.addProperty("travel", Json.whole(o, "flight", 0));
        String element = Json.str(o, "element", null);
        // fire and light take their look from the tag; the other tags (E1: ice, earth, storm, void) have no look of their
        // own yet and fall to the keyword's, as before them
        if (element == null && (s.element == Skill.Element.FIRE || s.element == Skill.Element.LIGHT)) element = s.element.word();
        if (element == null) {
            element = s.kw == null ? (bolt ? "arcane" : "plain") : switch (s.kw) {
                case BURN -> "fire";
                case CHILL -> "ice";
                case STAGGER -> "earth";
                case BUFFET -> "wind";
                case DAZZLE -> "light";         // (GROWTH) a borrowed light
            };
        }
        return new Plan(name, o, reach, element, minWindup, speed);
    }

    /** (GROWTH) A plan with nothing in it but an element, to hand an effect that is no move's. */
    Plan bare(String element) {
        return new Plan("self", new JsonObject(), "none", element, 0, 1);
    }

    private String shape(Unit actor, Skill s) {
        boolean party = actor.side == Unit.PARTY;
        String key;
        if (party && s.strike) {
            key = "party.strike";
        } else {
            String side = party ? "party" : "enemy";
            key = switch (s.target) {
                case ONE, ENEMY -> party ? side + ".one." + (s.magic ? "magic" : "power")      // ENEMY: Quarry (R2), until her art
                        : side + (s.mult >= heavyFrom && Json.has(shapes, side + ".one.heavy") ? ".one.heavy" : ".one");      // a heavy blow is wound up longer
                case ALL -> party ? side + ".all." + (s.magic ? "magic" : "power") : side + ".all";
                case ALLY -> side + ".ally";
                case ALLIES -> side + ".allies";
                case SELF -> party ? side + ".self" : side + ".allies";
            };
        }
        if (!Json.has(shapes, key)) throw new IllegalArgumentException("actions.json has no shape \"" + key + "\"");
        return Json.str(shapes, key, null);
    }

    private static int scaled(int ms, double speed) {
        return speed <= 1.0 ? ms : (int) Math.round(ms / speed);
    }
}
