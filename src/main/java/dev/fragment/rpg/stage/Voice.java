package dev.fragment.rpg.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.function.Predicate;

/**
 * Who speaks, and when: the road's keeper and the band's named people (rpg/story.json, {@link Story}). It listens to a fight
 * ({@link FightLog}) and to a run's road, and has a line said now and then over what the stage plays. It decides nothing, it
 * waits for nothing, and it makes nothing longer: a line comes with its time on the clock ({@link Said#at}), and {@link Saying}
 * holds which one shows. No Hytale in here.
 *
 * <p>The rules it keeps:
 * <ul>
 * <li>One voice at a time, and quiet after it ({@link Story.Pace#quiet()}). What must be said (priority 8 and 9) waits only
 * for the one speaking.
 * <li>Nobody speaks twice within ten seconds ({@link Story.Pace#speaker()}); only a talk and the meeting at the gate go to and fro.
 * <li>Never over a told blow or a scene of a boss: nothing is said while one is shown, winds up, lands or plays, and what is
 * being said is hushed.
 * <li>So many lines a fight for the keeper and for the band, so many a run for each thing, with a chance and a rest; fewer for
 * a player who has walked often.
 * <li>The line whose conditions fit best comes first; equals are drawn. A line is not heard again until every other line
 * for the same thing has been ({@link Memory}, kept between runs), and never twice in a run.
 * <li>When two could answer, the one who has been quiet longer does.
 * <li>A talk is only between two who are there, stand and are awake.
 * </ul>
 *
 * <p>Since Dec 25 nobody talks unasked (Angel, 11:43: "I dont really like the allies talking"): the setting is {@link Mode#OFF} for everybody until
 * they ask for the voices with /rpg voice on. Then only whoever is walked up to and asked has a word ({@link #asked}).
 *
 * <p>Use: {@link #band} whenever the party's units change, {@link #opens} before a fight, itself as a listener beside the
 * stage player, {@link #speak} on each segment as it begins to play; on a journey {@link #begins(Journey, boolean, long)}, {@link #step},
 * {@link #strolls}, {@link #fire} and {@link #talk}, on the older run's road {@link #begins(Run, boolean, long)}, {@link #road} and {@link #tell}.
 */
public final class Voice implements FightLog {
    /** What the player wants to hear. BOSSES: only a mini-boss, a boss, and how a run ends. OFF: nobody who was not asked. */
    public enum Mode {
        ALL, BOSSES, OFF;

        public final String word = name().toLowerCase(Locale.ROOT);

        /** By its word; "on" is ALL. */
        public static Mode of(String s) {
            for (Mode m : values()) if (m.word.equalsIgnoreCase(s)) return m;
            return "on".equalsIgnoreCase(s) ? ALL : null;
        }
    }

    /** KEEPER: a line of his. BARK: one of the band's. TALK: a line of a talk or of the meeting, the next one following. HUSH: nothing may be said for so long. */
    public enum Kind { KEEPER, BARK, TALK, HUSH }

    /**
     * A line said: by whom, the unit that says it (null for the keeper), the words, what stands beside the name (what somebody lost, while the
     * player gets to know them; else null), for how long, what it answers, and when (the clock given to the call).
     */
    public record Said(Kind kind, String by, Unit unit, String text, String tag, int ms, String trigger, long at) {
        public long end() {
            return at + ms;
        }
    }

    /** What a player has heard, and how their runs went: one a player, kept between runs. A field of a newer game is kept as it was. */
    public static final class Memory {
        /** 2: the voices are off until somebody asks for them; what an older file says of that does not count. */
        public static final int VERSION = 2;
        public Mode mode = Mode.OFF;
        /** Runs ended, how many of them won, questions asked of the keeper, notches won from him. */
        public int runs, wins, asked, notches;
        /** The keeper's name has been found. */
        public boolean ned;
        /** How the last run ended ("won", "lost", "" for none yet), and against whom the last fight was lost ("" for nobody). */
        public String last = "", lostTo = "";
        /** The lines heard since their bag was last full, by id; what is told once in a player's life ("first_win"). */
        final Set<String> said = new LinkedHashSet<>(), once = new LinkedHashSet<>();
        /** How often each hero's card was shown, and how many runs each has walked to their end with this player. */
        final Map<String, Integer> met = new TreeMap<>(), walks = new TreeMap<>();
        private final JsonObject unknown = new JsonObject();

        /** A new player who wants to hear everybody. */
        public static Memory speaking() {
            Memory m = new Memory();
            m.mode = Mode.ALL;
            return m;
        }

        public JsonObject toJson() {
            JsonObject o = unknown.deepCopy();
            o.addProperty("v", VERSION);
            o.addProperty("mode", mode.word);
            o.addProperty("runs", runs);
            o.addProperty("wins", wins);
            o.addProperty("asked", asked);
            o.addProperty("notches", notches);
            o.addProperty("ned", ned);
            o.addProperty("last", last);
            o.addProperty("lostTo", lostTo);
            o.add("said", array(said));
            o.add("once", array(once));
            o.add("met", object(met));
            o.add("walks", object(walks));
            return o;
        }

        private static JsonArray array(Set<String> all) {
            JsonArray a = new JsonArray();
            for (String s : all) a.add(s);
            return a;
        }

        private static JsonObject object(Map<String, Integer> all) {
            JsonObject m = new JsonObject();
            all.forEach(m::addProperty);
            return m;
        }

        private static final Set<String> KNOWN = Set.of("v", "mode", "runs", "wins", "asked", "notches", "ned", "last", "lostTo", "said", "once", "met", "walks");

        /** Reads what is there; what is missing or cannot be read is as for a new player. */
        public static Memory fromJson(JsonObject o) {
            Memory m = new Memory();
            boolean chosen = version(o) >= 2;           // (before that everybody heard all of them, asked or not)
            for (Map.Entry<String, JsonElement> e : o.entrySet()) {
                try {
                    JsonElement v = e.getValue();
                    switch (e.getKey()) {
                        case "mode" -> m.mode = chosen && Mode.of(v.getAsString()) != null ? Mode.of(v.getAsString()) : Mode.OFF;
                        case "runs" -> m.runs = v.getAsInt();
                        case "wins" -> m.wins = v.getAsInt();
                        case "asked" -> m.asked = v.getAsInt();
                        case "notches" -> m.notches = v.getAsInt();
                        case "ned" -> m.ned = v.getAsBoolean();
                        case "last" -> m.last = v.getAsString();
                        case "lostTo" -> m.lostTo = v.getAsString();
                        case "said" -> v.getAsJsonArray().forEach(s -> m.said.add(s.getAsString()));
                        case "once" -> v.getAsJsonArray().forEach(s -> m.once.add(s.getAsString()));
                        case "met" -> v.getAsJsonObject().entrySet().forEach(h -> m.met.put(h.getKey(), h.getValue().getAsInt()));
                        case "walks" -> v.getAsJsonObject().entrySet().forEach(h -> m.walks.put(h.getKey(), h.getValue().getAsInt()));
                        default -> {
                            if (!KNOWN.contains(e.getKey())) m.unknown.add(e.getKey(), v.deepCopy());
                        }
                    }
                } catch (RuntimeException unreadable) {
                    // one field of a file somebody has touched: the rest still counts
                }
            }
            return m;
        }

        private static int version(JsonObject o) {
            try {
                return o.has("v") ? o.get("v").getAsInt() : 1;
            } catch (RuntimeException unreadable) {
                return 1;
            }
        }

        /** How many runs this hero has walked to their end with the player: 0, and they have only just met. */
        public int walks(String hero) {
            return walks.getOrDefault(hero, 0);
        }
    }

    /** One who could say something: the keeper (hero null), or one of the band; what it answers, and the lines looked in. */
    private record Cand(Unit unit, String hero, String rule, String lines, Story.Facts facts) { }

    /** Something that happened: where in the segment it plays, who could answer, and who could answer the answer. */
    private record Moment(Predicate<Cue> at, int after, List<Cand> any, List<Cand> then) { }

    /** Nothing is said here: from a cue on for so long, or while a beat plays. */
    private record Closed(Predicate<Cue> from, int ms, Unit unit, String move) { }

    private static final Predicate<Cue> START = c -> true;
    /** How much of a full health bar one blow must take for the kill to be a big one; how little is a close call. */
    private static final double BIG = 0.85, CLOSE = 0.1, LOW = 1 / 3.0;

    private final Story story;
    private final Memory memory;
    private final Rng rng;
    /** The units with a name of the story, and the band's names in seat order. */
    private final Map<Unit, String> names = new IdentityHashMap<>();
    private final List<Unit> party = new ArrayList<>();

    // ---- what this run has heard
    private final Set<String> heard = new HashSet<>();
    private final Map<String, Integer> count = new HashMap<>();
    private final Map<String, Long> last = new HashMap<>(), spoke = new HashMap<>();
    private final Set<String> used = new HashSet<>();
    private static final long LONG_AGO = Long.MIN_VALUE / 4;
    private long busy = LONG_AGO;

    // ---- the fight in hand
    private boolean inFight, big;
    /** What kind of fight it is: normal, mini, boss. */
    private String rank = "";
    private int stage, dice, keeperLeft, bandLeft;
    private final List<Moment> moments = new ArrayList<>();
    private final List<Closed> closed = new ArrayList<>();
    private final Map<Unit, Set<String>> told = new IdentityHashMap<>();
    private final Set<Object> once = new HashSet<>();
    private final Map<Unit, Integer> before = new IdentityHashMap<>();
    private Unit actor;
    private Skill skill;
    private int felled, rounds;
    private boolean hurt;
    private Unit bigBlow;
    private final List<Unit> lowAtAction = new ArrayList<>();

    // ---- the road, as it stood at the last look
    private int camps, breathers, wentOn, gained, fails, evolved, act, actSaid;
    /** The fight that has just ended was won. */
    private boolean won;

    // ---- a journey, as it stood at the last look
    private Journey.Step step;
    private int land, passed, losses, nights;
    /** His dice as the last night ended (at dawn they are spent on what waits), and whether somebody kept watch over them. */
    private int jar;
    private boolean watched;
    /** Whoever lies in wait at the stop ahead was bought by him. */
    private boolean hidden;
    /** What has happened since dawn ("fell:Hester", "one:Quince", "elite"), and in this run ("lost_once"): what a talk likes. */
    private final Set<String> today = new HashSet<>(), ever = new HashSet<>();

    public Voice(Story story, Memory memory, long seed) {
        this.story = story;
        this.memory = memory;
        this.rng = new Rng(seed ^ 0x7A11AL);
    }

    public Memory memory() {
        return memory;
    }

    /** Nobody speaks who was not asked: no word in a fight, on the road, at the gate, by the fire. */
    public boolean quiet() {
        return memory.mode == Mode.OFF;
    }

    /** The keeper's name, as his plate says it: his own once it is found. */
    public String keeper() {
        return memory.ned ? story.found : story.keeper;
    }

    /** Who of the party is who: the units in seat order, each with a name of the story or null. */
    public void band(List<Unit> units, List<String> who) {
        party.clear();
        party.addAll(units);
        names.clear();
        for (int i = 0; i < units.size(); i++) if (i < who.size() && story.hero(who.get(i)) != null) names.put(units.get(i), who.get(i));
    }

    private List<String> all() {
        List<String> out = new ArrayList<>();
        for (Unit u : party) if (names.containsKey(u)) out.add(names.get(u));
        return out;
    }

    /** What holds for any line: the player's runs, the heroes who walk, the stage, his dice. */
    private Story.Facts facts() {
        int heroes = 0;
        for (Unit u : party) if (u.def.seat == UnitDef.Seat.HERO) heroes++;
        return new Story.Facts().set("runs", memory.runs).set("wins", memory.wins).set("asked", memory.asked).set("ned", memory.ned ? 1 : 0)
                .set("band", heroes).set("stage", stage).set("dice", dice).set("nights", nights);
    }

    private Cand keeper(String trigger, Story.Facts f) {
        return new Cand(null, null, trigger, trigger, f);
    }

    private Cand keeper(String trigger, Unit about) {
        return keeper(trigger, facts().about(names.get(about)));
    }

    /** A bark: its rule, and the lines of this name (a move's own, or the rule's). Null for one with no name of the story. */
    private Cand bark(Unit u, String rule, String lines) {
        String n = names.get(u);
        if (n == null) return null;
        int walks = memory.walks(n);
        return new Cand(u, n, rule, lines, facts().set("walks", walks).set("new", walks == 0 && nights <= 2 ? 1 : 0).set("friends", walks > 0 || nights >= 4 ? 1 : 0));
    }

    private static List<Cand> list(Cand... all) {
        List<Cand> out = new ArrayList<>();
        for (Cand c : all) if (c != null) out.add(c);
        return out;
    }

    // ================================================================================= a fight

    /**
     * A fight is about to begin: its kind and stage, the keeper's dice before this room, what he spent here (the affixes'
     * words, "ambush"), a word for the ground it stands on (forest, cave ...; null for none), and the enemies. now: the
     * clock; of what was laid for the road, a line whose time had not come counts as never said.
     */
    public void opens(Stage.Kind kind, int stage, int had, List<String> spent, String place, boolean elite, List<Unit> foes, long now) {
        takeBack(now);
        moments.clear();
        closed.clear();
        told.clear();
        once.clear();
        before.clear();
        inFight = true;
        big = kind != Stage.Kind.NORMAL;
        rank = kind.word;
        if (elite) today.add("elite");
        this.stage = stage;
        dice = had;
        felled = 0;
        rounds = 0;
        hurt = false;
        actor = null;
        bigBlow = null;
        int[] of = story.pace.fight().get(kind.word);
        keeperLeft = (int) Math.max(1, Math.round(of[0] * share()));
        bandLeft = (int) Math.max(1, Math.round(of[1] * share()));
        Unit boss = null;
        for (Unit f : foes) {
            before.put(f, f.hp);
            if (f.big && boss == null) boss = f;
        }
        Story.Facts f = facts().set("lost_here", boss != null && boss.name.equals(memory.lostTo) ? 1 : 0);
        List<Cand> any = new ArrayList<>();
        if (kind == Stage.Kind.BOSS) {
            any.add(had > 0 ? keeper("boss_dice", f) : keeper("boss_seen", f));
            if (had == 0) any.add(keeper("boss_dice", f));
        } else {
            if (kind == Stage.Kind.MINI) any.add(keeper("mini_seen", f));
            for (String s : spent) any.add(keeper("spend_" + s, f));
            if (!spent.isEmpty()) any.add(keeper("spend_die", f));
            if (elite) any.add(keeper("elite", f));
            if (place != null) any.add(keeper("place_" + place, f));
        }
        Unit one = somebody(null);
        moments.add(new Moment(START, 700, any, big && one != null ? list(bark(one, "boss", "boss")) : List.of()));
    }

    /** What each land of a journey is called where he speaks of the ground (place_...). */
    private static final String[] GROUND = {null, "forest", "steppe", "snow"};

    /** A fight of a journey is about to begin: what it is stands in the journey. */
    public void opens(Journey j, Fight f, long now) {
        Journey.Meeting m = j.meeting();
        Stage.Kind kind = m.kind() == Journey.Kind.BOSS ? Stage.Kind.BOSS : m.kind() == Journey.Kind.MINI ? Stage.Kind.MINI : Stage.Kind.NORMAL;
        List<String> spent = new ArrayList<>();
        if (m.kind() != Journey.Kind.ELITE) for (Unit u : f.foes) if (u.affix != null) spent.add(u.affix.name().toLowerCase(Locale.ROOT));
        if (hidden) spent.add("ambush");
        look(j);
        opens(kind, stage, kind == Stage.Kind.BOSS ? jar : dice, spent, land > 0 && land < GROUND.length ? GROUND[land] : null, m.kind() == Journey.Kind.ELITE, f.foes, now);
    }

    /** One of the band who stands and has a name, drawn; not this one. Null for nobody. */
    private Unit somebody(Unit not) {
        List<Unit> up = new ArrayList<>();
        for (Unit u : party) if (u != not && u.hp > 0 && names.containsKey(u)) up.add(u);
        return up.isEmpty() ? null : up.get(rng.pick(up.size()));
    }

    private void moment(Predicate<Cue> at, int after, List<Cand> any) {
        moment(at, after, any, List.of());
    }

    private void moment(Predicate<Cue> at, int after, List<Cand> any, List<Cand> then) {
        if (inFight && !any.isEmpty()) moments.add(new Moment(at, after, any, then));
    }

    private static Predicate<Cue> cue(Cue.Kind kind, Unit unit, String... whats) {
        return c -> {
            if (c.kind != kind || c.unit != unit) return false;
            for (String w : whats) if (c.what.equals(w)) return true;
            return whats.length == 0;
        };
    }

    private static Predicate<Cue> landed(Unit target) {
        return cue(Cue.Kind.NUMBER, target, "damage", "graze", "crit", "miss", "steady");
    }

    private static boolean ours(Unit u) {
        return u != null && u.side == Unit.PARTY;
    }

    @Override
    public void round(int number) {
        rounds = number;
    }

    @Override
    public void turn(Unit u, boolean first) {
        if (!first || !ours(u) || u.hp <= 0 || u.hp >= u.maxHp * LOW || once.contains("low" + names.get(u))) return;
        moment(cue(Cue.Kind.PANEL, u, "corner"), 0, list(bark(u, "low", "low")));
    }

    @Override
    public void action(Unit a, Skill s, Unit target) {
        actor = a;
        skill = s;
        felled = 0;
        bigBlow = null;
        lowAtAction.clear();
        for (Unit p : party) if (p.hp > 0 && p.hp < p.maxHp * LOW) lowAtAction.add(p);
        if (!ours(a)) {
            Set<String> t = told.get(a);
            if (t != null && t.remove(s.name)) closed.add(new Closed(null, 0, a, s.name));
            return;
        }
        moment(cue(Cue.Kind.PANEL, a, "skill-name", "title"), 150, list(bark(a, a.sig == s ? "sig" : "move", s.name)));
    }

    @Override
    public void rolled(Roll r) {
        if (r.readings.isEmpty() || r.holds()) return;
        Roll.Reading best = r.readings.get(0);
        for (Roll.Reading x : r.readings) if (x.degree > best.degree) best = x;
        Unit a = r.actor, t = best.target;
        boolean short1 = best.degree <= Dice.GRAZE && best.need() - best.face == 1;
        if (ours(a)) {
            if (best.kept == 20) today.add("twenty:" + names.get(a));
            if (best.kept == 1) today.add("one:" + names.get(a));
            if (r.flipped != 0) moment(cue(Cue.Kind.PANEL, a, "roll"), 250, list(keeper("flip", a)));
            if (best.kept == 20 && best.degree >= Dice.CRIT) moment(landed(t), 120, list(keeper("nat20", a), bark(a, "crit", "crit")));
            else if (best.degree >= Dice.CRIT) moment(landed(t), 120, list(bark(a, "crit", "crit")));
            else if (best.kept == 1) moment(landed(t), 120, list(keeper("nat1", a), bark(a, "one", "one")));
            else if (short1) moment(landed(t), 120, list(keeper("near_miss", a)));
        } else {
            if (best.kept == 20 && best.degree >= Dice.CRIT) moment(landed(t), 120, list(keeper("foe_nat20", t)));
            else if (best.kept == 1) moment(landed(t), 120, list(keeper("foe_nat1", t)));
            else if (short1 && best.degree == Dice.MISS) moment(landed(t), 120, list(keeper("near_hit", t)));
        }
    }

    @Override
    public void hit(Roll roll, Roll.Reading r, int damage, double soaked, boolean sidestepped, boolean smitten, boolean paintedCrit,
                    double more, boolean reactedCrit, boolean guarded) {
        Unit t = r.target;
        if (ours(t)) {
            hurt = true;
            if (t.hp > 0 && t.hp <= t.maxHp * CLOSE && once.add("close" + party.indexOf(t))) moment(landed(t), 300, list(keeper("close_call", t)));
            return;
        }
        int was = before.getOrDefault(t, t.maxHp);
        if (t.big && was * 2 > t.maxHp && t.hp * 2 <= t.maxHp && t.hp > 0 && once.add("half")) moment(landed(t), 500, list(keeper("boss_half", t)));
        if (t.hp <= 0 && !t.big && was >= t.maxHp * BIG && t.maxHp > 0) bigBlow = t;
        before.put(t, t.hp);
    }

    @Override
    public void burn(Unit u, int damage) {
        before.put(u, u.hp);
    }

    @Override
    public void fell(Unit u) {
        Predicate<Cue> down = cue(Cue.Kind.CLIP, u, "down");
        if (!ours(u)) {
            if (!ours(actor)) return;               // a Burn's tick, a friend's bad aim: nobody takes the credit
            felled++;
            if (felled == 2) moment(down, 250, list(keeper("double_kill", actor)));
            else if (felled == 1) moment(down, 250, list(keeper(bigBlow == u ? "big_kill" : "kill", actor), bark(actor, "kill", "kill")));
            return;
        }
        today.add("fell:" + names.get(u));
        int up = 0;
        Unit left = null;
        for (Unit p : party) {
            if (p.hp <= 0) continue;
            up++;
            left = p;
        }
        if (up == 0) return;                        // the fight is lost: that has words of its own
        if (up == 1 && party.size() > 1) {
            moment(down, 900, list(keeper("last_standing", left)));
            return;
        }
        Unit friend = somebody(u);
        moment(down, 350, list(keeper("hero_falls", u), friend == null ? null : bark(friend, "down", "down")));
    }

    @Override
    public void heal(Unit member, Skill s, int amount) {
        for (Unit p : lowAtAction) {
            if (p == member) continue;
            today.add("saved:" + names.get(p));
            moment(cue(Cue.Kind.NUMBER, p, "heal"), 150, list(bark(member, "saved", "saved"), bark(p, "thanks", "thanks")));
            return;
        }
    }

    @Override
    public void shield(Unit member, Skill s, Unit target) {
        if (target != member && lowAtAction.contains(target)) moment(cue(Cue.Kind.EFFECT, target, "shield"), 150, list(bark(member, "saved", "saved"), bark(target, "thanks", "thanks")));
    }

    @Override
    public void stoodUp(Unit member) {
        moment(cue(Cue.Kind.CLIP, member, "up"), 300, list(bark(member, "thanks", "thanks")));
    }

    @Override
    public void vigil(Unit healer, Unit member, int amount) {
        moment(c -> c.kind == Cue.Kind.NUMBER && "Vigil".equals(c.word), 100, list(bark(healer, "react", "Vigil"), bark(member, "thanks", "thanks")));
    }

    @Override
    public void payback(Unit warrior, Unit attacker) {
        moment(c -> c.kind == Cue.Kind.NUMBER && "Payback".equals(c.word), 0, list(bark(warrior, "react", "Payback")));
    }

    @Override
    public void afterglow(Unit mage, Unit target, int damage) {
        moment(cue(Cue.Kind.NUMBER, target, "struck"), 100, list(bark(mage, "react", "Afterglow")));
    }

    @Override
    public void followShot(Unit ranger) {
        moment(c -> c.kind == Cue.Kind.PANEL && c.unit == ranger && "Follow Shot".equals(c.text), 0, list(bark(ranger, "react", "Follow Shot")));
    }

    @Override
    public void power(Unit member, UnitDef.Power power) {
        moment(cue(Cue.Kind.PANEL, member, "skill-name", "title"), 100, list(bark(member, "power", power.label)));
    }

    @Override
    public void steady(Unit ranger) {
        moment(cue(Cue.Kind.PANEL, ranger, "skill-name", "title"), 100, list(bark(ranger, "power", "Steady")));
    }

    /** How long nothing is said once a told blow has been shown: its name is read, and the marks under those it will reach. */
    private static final int WARNING = 2400;

    @Override
    public void shows(Unit enemy, Intent intent) {
        if (!intent.told) return;
        told.computeIfAbsent(enemy, e -> new HashSet<>()).add(intent.skill.name);
        Predicate<Cue> name = c -> c.kind == Cue.Kind.NUMBER && c.unit == enemy && intent.skill.name.equals(c.word);
        closed.add(new Closed(name, WARNING, null, null));
        moment(name, WARNING + 200, list(keeper("omen", enemy)));
    }

    @Override
    public void windsUp(Unit enemy, Intent omen) {
        closed.add(new Closed(cue(Cue.Kind.PANEL, enemy, "corner"), 1500, null, null));
    }

    @Override
    public void omenBroken(Unit enemy, Intent omen) {
        moment(c -> c.kind == Cue.Kind.NUMBER && c.unit == enemy && "Broken".equals(c.word), 250, list(keeper("omen_broken", actor)));
    }

    @Override
    public void ended(boolean win) {
        won = win;
        if (!win) {
            memory.lostTo = bigFoe();
            return;
        }
        int up = 0;
        double low = 1;
        for (Unit p : party) {
            if (p.hp > 0) up++;
            low = Math.min(low, p.hp / (double) p.maxHp);
        }
        Predicate<Cue> end = cue(Cue.Kind.PANEL, null, "result");
        if (big) today.add(rank);
        if (big || firstEver("first_win")) return;  // a boss's fall and the first win have words of their own on the road
        if (!hurt || rounds <= 3 && low > 0.7) moment(end, 500, list(keeper("clean_win", facts())));
        else if (up == 1 && party.size() > 1 || up < party.size()) moment(end, 500, list(keeper("rough_win", facts())));
    }

    private String bigFoe() {
        for (Unit f : before.keySet()) if (f.big && f.hp > 0) return f.name;
        return "";
    }

    // ================================================================================= who says it

    /** How late a line that must be said may still come, in a fight and on the road: after that its moment is gone. */
    private static final int LATE = 6000, LATE_ROAD = 12000;
    /** Before a scene or a told blow nothing is on the screen for so long. */
    private static final int CLEAR = 150;

    /**
     * What is said over this segment, which begins to play now (the clock in ms; it must run on from call to call, the player's time to
     * choose included): the lines, and the times at which nothing may be said, each with its time on that clock. The segment knows nothing
     * of it and is as long as it was; a line may come after its end.
     */
    public List<Said> speak(Segment seg, long now) {
        List<Moment> due = List.copyOf(moments);
        List<Closed> shut = List.copyOf(closed);
        moments.clear();
        closed.clear();
        List<Said> out = new ArrayList<>();
        if (memory.mode == Mode.OFF) return out;
        List<int[]> scenes = scenes(seg), no = new ArrayList<>(scenes);
        for (Closed c : shut) {
            if (c.from != null) {
                int i = find(seg.cues, 0, c.from);
                if (i >= 0) no.add(new int[]{seg.cues.get(i).at - CLEAR, seg.cues.get(i).at + c.ms});
            } else {
                for (Beat b : seg.beats) if (b.unit == c.unit && c.move.equals(b.move)) no.add(new int[]{b.start - CLEAR, b.end()});
            }
        }
        no.sort(Comparator.comparingInt(w -> w[0]));
        for (int[] w : no) out.add(new Said(Kind.HUSH, null, null, "", null, w[1] - Math.max(0, w[0]), "hush", now + Math.max(0, w[0])));
        int from = 0;
        for (Moment m : due) {
            int i = find(seg.cues, from, m.at);
            if (i < 0) i = find(seg.cues, 0, m.at);
            else from = i;
            if (i < 0) continue;                    // it did not show: there is nothing to answer
            int at = seg.cues.get(i).at + m.after;
            for (int[] w : scenes) if (at >= w[0] && at < w[1]) at = w[1] + 300;      // a boss has the stage first
            Said s = decide(m.any, now + at, now, no);
            if (s == null) continue;
            out.add(s);
            if (m.then.isEmpty()) continue;
            Said answer = answer(m.then, s, now, no);
            if (answer != null) out.add(answer);
        }
        return out;
    }

    /** What the name of a scene's beat begins with (rpg/moments.json), and the scenes that are nobody's own: there a word may be said. */
    private static final String SCENE = "scene ";
    private static final Set<String> OPEN = Set.of("scene opens", "scene won", "scene lost");
    /** Two parts of a scene that lie no further apart are one. */
    private static final int TOGETHER = 1500;

    /** When a scene of a boss plays in this segment: its beats, and the cues of a scene that has no beat of its own (a boss's fall). In ms from its start. */
    static List<int[]> scenes(Segment seg) {
        List<int[]> out = new ArrayList<>(), open = new ArrayList<>();
        for (Beat b : seg.beats) if (b.name.startsWith(SCENE)) (OPEN.contains(b.name) ? open : out).add(new int[]{b.start - CLEAR, b.end()});
        cues:
        for (Cue c : seg.cues) {
            if (!c.kind.name().equals("SCENE")) continue;
            for (int[] w : open) if (c.at >= w[0] && c.at <= w[1]) continue cues;
            int end = c.at + Math.max(900, c.lasts);
            for (int[] w : out) {
                if (c.at < w[0] - TOGETHER || c.at > w[1] + TOGETHER) continue;
                w[0] = Math.min(w[0], c.at - CLEAR);
                w[1] = Math.max(w[1], end);
                continue cues;
            }
            out.add(new int[]{c.at - CLEAR, end});
        }
        return out;
    }

    private static int find(List<Cue> cues, int from, Predicate<Cue> what) {
        for (int i = from; i < cues.size(); i++) if (what.test(cues.get(i))) return i;
        return -1;
    }

    /** How long a line stays: it is read once, without haste. */
    private int reads(String text) {
        return story.pace.read() + story.pace.letter() * text.length();
    }

    private Story.Rule rule(Cand c) {
        if (c.hero != null) return story.bark(c.rule);
        Story.Lines l = story.told(c.rule);
        return l == null ? null : l.rule();
    }

    private List<Story.Line> lines(Cand c) {
        if (c.hero != null) return story.hero(c.hero).barks().get(c.lines);
        Story.Lines l = story.told(c.lines);
        return l == null ? null : l.lines();
    }

    private static String key(Cand c) {
        return c.hero != null ? "bark " + c.rule : c.rule;
    }

    /** From when on this one may speak again. */
    private long rested(Cand c) {
        return spoke.getOrDefault(who(c), LONG_AGO) + story.pace.speaker();
    }

    /** Somebody speaks who was not asked here (the band says where to go): they and everybody else keep the rules after it. */
    public void takes(String who, long now, int ms) {
        spoke.put(who, now);
        busy = Math.max(busy, now + ms);
    }

    /** The player has read on ({@link Saying#next}): whoever waits for the one speaking waits so much less. */
    public void sooner(long now, long ms) {
        if (busy > now) busy = Math.max(now, busy - ms);
    }

    /** From when on this one may speak again, null the keeper: for a scene somebody else directs. */
    public long rested(Unit by) {
        return spoke.getOrDefault(by == null ? story.keeper : names.get(by), LONG_AGO) + story.pace.speaker();
    }

    /** Whoever of these answers at this time, or null: each has its chance, then the more pressing, then the one quiet longer. */
    private Said decide(List<Cand> any, long at, long now, List<int[]> no) {
        List<Cand> willing = new ArrayList<>();
        for (Cand c : any) {
            Story.Rule r = rule(c);
            if (r == null || lines(c) == null || !hears(c, r)) continue;
            int chance = r.chance();
            // the first time a hero uses a move in a run it is likelier to be heard than any time after
            if (c.rule.equals("move") && !used.contains(c.hero + c.lines)) chance = 70;
            if (rng.unit() * 100 < chance * (r.prio() >= 8 ? 1 : share())) willing.add(c);
        }
        willing.sort(Comparator.comparingInt((Cand c) -> -rule(c).prio()).thenComparingLong(c -> spoke.getOrDefault(who(c), LONG_AGO)));
        for (Cand c : willing) {
            Story.Rule r = rule(c);
            boolean must = r.prio() >= 8;
            long t = at;
            if (must) t = Math.max(t, Math.max(rested(c), busy + story.pace.soon()));
            else if (t < rested(c) || t < busy + (long) (story.pace.quiet() / share()) || spent(c)) continue;
            if (count.getOrDefault(key(c), 0) >= r.run() || t - last.getOrDefault(key(c), LONG_AGO) < r.rest() * 1000L) continue;
            Said s = say(c, t, at, now, no, must);
            if (s != null) return s;
        }
        return null;
    }

    /** The keeper, or the band, has had its say in this fight. */
    private boolean spent(Cand c) {
        return inFight && (c.hero == null ? keeperLeft : bandLeft) <= 0;
    }

    /** How much of what may be said is said: all of it to a new player, and less and less to one who has walked often. */
    private double share() {
        return memory.runs < 3 ? 1 : memory.runs < 8 ? 0.8 : memory.runs < 20 ? 0.6 : 0.45;
    }

    private String who(Cand c) {
        return c.hero != null ? c.hero : story.keeper;
    }

    /** The player's setting: with "bosses" only what has to do with one, and how a run goes. */
    private boolean hears(Cand c, Story.Rule r) {
        return memory.mode == Mode.ALL || memory.mode == Mode.BOSSES && (inFight && big || !inFight && r.prio() >= 7);
    }

    /** The line itself: the first that is free, out of a told blow's and a scene's way. at: when it was wanted. */
    private Said say(Cand c, long t, long at, long now, List<int[]> no, boolean must) {
        Story.Line l = pick(lines(c), c.facts);
        if (l == null) return null;
        int ms = reads(l.text());
        for (int[] w : no) {
            if (now + w[1] <= t || now + w[0] >= t + ms) continue;
            if (!must) return null;
            t = now + w[1] + CLEAR;
        }
        if (t - at > (inFight ? LATE : LATE_ROAD)) return null;
        return said(c, l, t, ms, c.hero == null ? Kind.KEEPER : Kind.BARK, null);
    }

    private Said said(Cand c, Story.Line l, long t, int ms, Kind kind, String tag) {
        heard.add(l.id());
        memory.said.add(l.id());
        count.merge(key(c), 1, Integer::sum);
        last.put(key(c), t);
        spoke.put(who(c), t);
        busy = t + ms;
        if (c.rule.equals("move")) used.add(c.hero + c.lines);
        if (c.rule.equals("low")) once.add("low" + c.hero);
        if (inFight) {
            if (c.hero == null) keeperLeft--;
            else bandLeft--;
        }
        return new Said(kind, c.hero == null ? keeper() : c.hero, c.unit, l.text(), tag, ms, c.rule + (c.lines.equals(c.rule) ? "" : " " + c.lines), t);
    }

    /** Somebody answers a line, straight after it: a chance of its own, no quiet between. */
    private Said answer(List<Cand> any, Said to, long now, List<int[]> no) {
        long t = to.end() + 250;
        for (Cand c : any) {
            Story.Rule r = rule(c);
            if (r == null || lines(c) == null || t < rested(c) || r.prio() < 8 && spent(c) || count.getOrDefault(key(c), 0) >= r.run() || rng.unit() * 100 >= r.chance()) continue;
            return say(c, t, t, now, no, false);
        }
        return null;
    }

    /**
     * The line of these that fits best and has not been heard for longest: out of those that hold and this run has not
     * heard, the ones the player has not heard since the bag was last full; the most particular of them; one drawn.
     */
    private Story.Line pick(List<Story.Line> all, Story.Facts f) {
        List<Story.Line> ok = new ArrayList<>(), fresh = new ArrayList<>(), best = new ArrayList<>();
        for (Story.Line l : all) if (l.holds(f) && !heard.contains(l.id())) ok.add(l);
        if (ok.isEmpty()) return null;
        for (Story.Line l : ok) if (!memory.said.contains(l.id())) fresh.add(l);
        if (fresh.isEmpty()) {
            for (Story.Line l : ok) memory.said.remove(l.id());
            fresh = ok;
        }
        int most = 0;
        for (Story.Line l : fresh) most = Math.max(most, l.when().size());
        for (Story.Line l : fresh) if (l.when().size() == most) best.add(l);
        return best.get(rng.pick(best.size()));
    }

    // ================================================================================= the road, both kinds

    /** How often it stands beside a hero's name what they lost, over a player's runs: then he knows who it is. */
    static final int TAGS = 2;
    /** Between two lines that follow each other, in ms. */
    private static final int BETWEEN = 250;

    /** A line handed out for the road whose time may not have come, and what makes it never said. */
    private record Laid(long at, Runnable back) { }

    private final List<Laid> laid = new ArrayList<>();

    /** A fight begins, or a talk is broken off: of what was laid for the road, what has not been heard counts as never said. */
    private void takeBack(long now) {
        for (Laid l : laid) if (l.at > now) l.back.run();
        laid.clear();
        busy = Math.min(busy, now);
    }

    /** The one who listened has gone: what was still to be said counts as never said. */
    public void cut(long now) {
        takeBack(now);
    }

    /** Whether this is told now, for the only time in a player's life. */
    private boolean firstEver(String what) {
        return !memory.once.contains(what);
    }

    /** Whether this has been told, ever; and that it has been. */
    public boolean told(String what) {
        return memory.once.contains(what);
    }

    public void tells(String what) {
        memory.once.add(what);
    }

    /** Whether this player has met this hero in an earlier run, or is meeting them now for the first time. */
    public boolean knows(Unit u) {
        String n = names.get(u);
        return n != null && (memory.met.getOrDefault(n, 0) > 0 || memory.walks(n) > 0);
    }

    /** What this one is called in the story, or null. */
    public String name(Unit u) {
        return names.get(u);
    }

    /** When the one speaking now is done; long ago if nobody is. */
    public long busy() {
        return busy;
    }

    /**
     * This one says a line of this kind at this time whatever the chance and the quiet, for a scene somebody else directs (the meeting at the
     * gate, a seat by the fire); by null: the keeper. With tag, it stands beside the name what they lost, until the player knows them. Null if
     * nothing is said (no line left, the voices are not all on).
     */
    public Said says(Unit by, String kind, long at, boolean tag) {
        if (memory.mode != Mode.ALL) return null;
        inFight = false;
        Cand c = by == null ? keeper(kind, facts().about(all())) : bark(by, kind, kind);
        if (c == null || lines(c) == null) return null;
        Story.Line l = pick(lines(c), c.facts);
        if (l == null) return null;
        String lost = null;
        if (tag && by != null && memory.met.merge(c.hero, 1, Integer::sum) <= TAGS) lost = "lost " + story.hero(c.hero).lost();
        Said s = said(c, l, at, reads(l.text()), Kind.TALK, lost);
        laid.add(new Laid(at, () -> {
            memory.said.remove(l.id());
            heard.remove(l.id());
            if (tag && by != null) memory.met.merge(c.hero, -1, Integer::sum);
        }));
        return s;
    }

    /** The keeper answers something that is no fight's (camp, trader, elite, idle ...), if he may and will; about: who it concerns, or nobody. */
    public Said tell(String trigger, long now, String... about) {
        inFight = false;
        return decide(list(keeper(trigger, facts().about(about.length > 0 ? List.of(about) : all()))), now, now, List.of());
    }

    /** One of the band says a line of this kind (camp, find, evolve, learn), if they may and will. */
    public Said bark(Unit by, String kind, long now) {
        inFight = false;
        Cand c = bark(by, kind, kind);
        return c == null ? null : decide(List.of(c), now, now, List.of());
    }

    /**
     * One of the band whom he has walked up to and asked says a line of this kind, whatever the setting is and whoever has just spoken: he wants to hear it. None comes
     * again before all of theirs that hold have been heard. Null for one with no name of the story, or no line for it.
     */
    public Said asked(Unit by, String kind, long now) {
        inFight = false;
        Cand c = bark(by, kind, kind);
        List<Story.Line> all = c == null ? null : lines(c);
        if (all == null) return null;
        Story.Line l = pick(all, c.facts);
        if (l == null) {                                // all of them heard in this run: from the beginning
            for (Story.Line x : all) heard.remove(x.id());
            l = pick(all, c.facts);
        }
        return l == null ? null : said(c, l, now, reads(l.text()), Kind.BARK, null);
    }

    /** The player has not moved for this long: the keeper may say so. */
    public Said idle(long waited, long now) {
        if (waited < story.pace.idle() || memory.mode != Mode.ALL) return null;
        boolean was = inFight;
        Said s = decide(list(keeper("idle", facts())), now, now, List.of());
        inFight = was;
        return s;
    }

    /** The one word of greeting he has for somebody who has been here before. */
    private Said greets(long now) {
        String how = switch (memory.last) {
            case "won" -> "after_win";
            case "lost" -> "after_loss";
            default -> "run_start";
        };
        return tell(!names.isEmpty() && rng.unit() < 0.35 ? "greet" : how, now);
    }

    /** A run has come to its end: it counts, whatever the player wants to hear. */
    private void over(boolean win) {
        for (String n : all()) memory.walks.merge(n, 1, Integer::sum);
        memory.runs++;
        memory.last = win ? "won" : "lost";
        if (win) {
            memory.wins++;
            memory.lostTo = "";
        }
    }

    // ================================================================================= a journey on foot

    /**
     * A journey begins, or is gone on with: what it stands at. What is said at the gate is the meeting's (foot/Meeting); to somebody who has
     * walked before the keeper has one word of greeting, which is handed over here for the meeting to place.
     */
    public void begins(Journey j, boolean goneOnWith, long now) {
        inFight = false;
        look(j);
        step = null;
        if (goneOnWith) nights = Math.max(nights, 3 * (land - 1) + j.where().day() - 1);
    }

    /** What the keeper greets a player with who has walked before; null for a new one, or for no word. */
    public Said greeting(long now) {
        return memory.runs == 0 ? null : greets(now);
    }

    private void look(Journey j) {
        Journey.Where w = j.where();
        land = w.land();
        passed = w.passed();
        stage = 1 + 27 * w.passed() / Math.max(1, w.stops());       // the old count of a run, which his lines know
        dice = j.purse().dice();
        losses = j.step() == Journey.Step.OVER ? losses : j.lossesLeft();
    }

    /**
     * A journey has come to a step (told after every call it took, and again at the same step for nothing): what has changed since the last look
     * is answered. A night, a dawn, a loss, another land, what waits at a fork; each line with its time.
     */
    public List<Said> step(Journey j, long now) {
        inFight = false;
        List<Said> out = new ArrayList<>();
        Journey.Step was = step, is = j.step();
        int landWas = land, passedWas = passed, lossesWas = losses;
        step = is;
        look(j);
        hidden = is == Journey.Step.WALK && j.ahead().hidden() || is == Journey.Step.FIGHT && hidden;
        if (is == Journey.Step.NIGHT) {
            watched = false;
            for (Journey.Done d : j.night().done()) watched |= d.task() == Journey.Task.WATCH;
            jar = dice + (watched ? 0 : 1);
        }
        boolean fresh = is != was || passed != passedWas, first = was == null, justWon = won;
        won = false;
        List<Cand> any = new ArrayList<>(), then = new ArrayList<>();
        if (is == Journey.Step.OVER) {
            if (was == Journey.Step.OVER) return out;
            boolean win = j.end().won();
            any.add(keeper(win ? "run_won" : "loss_final", facts().about(all())));
            over(win);
        } else if (first) {
            return out;
        } else if (losses < lossesWas) {
            ever.add("lost_once");
            today.clear();
            any.add(keeper("loss_first", facts()));
        } else if (justWon && firstEver("first_win")) {
            any.add(keeper("first_win", facts()));
        } else if (!fresh) {
            return out;
        } else if (is == Journey.Step.NIGHT) {
            nights++;
            if (firstEver("first_camp")) any.add(keeper("first_camp", facts()));
            any.add(keeper("camp", facts()));
        } else if (was == Journey.Step.NIGHT) {
            today.clear();
            any.add(keeper(watched ? "watched" : "gain_die", facts().set("dice", jar)));
        } else if (land != landWas) {
            any.add(keeper("act" + land, facts()));
        } else if (is == Journey.Step.PICK && j.pick() == Journey.Pick.EVOLUTION) {
            for (Unit u : party) if (names.containsKey(u)) any.add(bark(u, "evolve", "evolve"));
        } else if (is == Journey.Step.EVENT) {
            any.add(keeper("event", facts()));
        } else if (is == Journey.Step.PLACE) {
            String id = j.place().id();
            if (id.equals("trader") || id.equals("shrine")) any.add(keeper(id, facts()));
            else any.add(keeper(story.told("at_" + id) != null ? "at_" + id : "place", facts()));
        } else if (is == Journey.Step.WALK && j.ahead().kind() == Journey.Kind.ELITE) {
            any.add(keeper("elite", facts()));
        }
        any.removeIf(c -> c == null);
        if (any.isEmpty()) return out;
        Said s = decide(any, now, now, List.of());
        if (s == null) return out;
        if (s.trigger.startsWith("first_")) memory.once.add(s.trigger);
        out.add(s);
        return out;
    }

    /** They walk and nothing happens: one of the band may say something, about the road or about a friend beside them. Null for quiet. */
    public Said strolls(long now) {
        inFight = false;
        Unit one = somebody(null);
        if (one == null) return null;
        Cand c = bark(one, "road", "road");
        if (c == null) return null;
        for (String n : all()) if (!n.equals(c.hero)) c.facts.about(n);
        return decide(List.of(c), now, now, List.of());
    }

    // ---- the talks at the fire

    /**
     * Two who sit at the fire talk, from now on, one line after the other: what these two have to say to each other; to the player, who only
     * listens, what one has to say to him. awake: who sits there, and a third of them could put a word in. Empty if either is not of this band,
     * is down or is not among those awake, or if they have nothing new in this run.
     */
    public List<Said> talk(Unit a, Unit b, Collection<Unit> awake, long now) {
        if (memory.mode != Mode.ALL || a == b || !sits(a, awake) || !sits(b, awake) || called(a).equals(called(b))) return List.of();
        Set<String> two = Set.of(called(a), called(b));
        Story.Talk best = null;
        for (Story.Talk t : story.talks()) {
            if (t.end() || t.who().size() != 2 || !two.equals(Set.copyOf(t.who())) || !may(t)) continue;
            if (best == null || rank(t) > rank(best)) best = t;
        }
        return best == null ? List.of() : speakOut(best, awake, now);
    }

    /**
     * Those who sit awake at the fire: two of them (or three, or the keeper to all of them) fall to talking of their own accord. What the day
     * brought makes a talk likelier. Empty for a quiet night.
     */
    public List<Said> fire(Collection<Unit> awake, long now) {
        if (memory.mode != Mode.ALL) return List.of();
        Set<String> here = new HashSet<>();
        for (Unit u : awake) if (sits(u, awake)) here.add(called(u));
        List<Story.Talk> best = new ArrayList<>();
        double most = 0;
        for (Story.Talk t : story.talks()) {
            if (t.end() || !may(t)) continue;
            boolean all = true;
            for (String n : t.who()) all &= n.equals(story.keeper) || here.contains(n);
            if (!all || here.isEmpty() || here.size() == 1 && here.contains(YOU)) continue;
            double r = rank(t);
            if (r > most) {
                most = r;
                best.clear();
            }
            if (r == most) best.add(t);
        }
        if (best.isEmpty()) return List.of();
        Story.Talk t = best.get(rng.pick(best.size()));
        if (told("talk " + t.id()) && rng.unit() > share()) return List.of();       // heard before: a night may as well be quiet
        return speakOut(t, awake, now);
    }

    /** The player's own hero in a talk: he has no name of the story and no lines. */
    private static final String YOU = "you";

    private String called(Unit u) {
        return names.getOrDefault(u, YOU);
    }

    /** Is this one there to talk: of the band, on their feet, and among those awake? */
    private boolean sits(Unit u, Collection<Unit> awake) {
        if (u == null || u.hp <= 0) return false;
        boolean ours = false, up = false;
        for (Unit x : party) ours |= x == u;
        for (Unit x : awake) up |= x == u;
        return ours && up;
    }

    /** May this talk come now? The first two strangers have comes once in a player's life, and before any other of theirs; none comes twice in a run. */
    private boolean may(Story.Talk t) {
        if (heard.contains(t.id())) return false;
        if (t.first()) return !told("talk " + t.id());
        if (!t.acts().isEmpty() && land > 0 && !t.acts().contains(land)) return false;
        if (t.who().contains(story.keeper)) return nights > 1 && holds(t.likes());
        for (String a : t.who()) for (String b : t.who()) {         // they have had their first
            if (a.compareTo(b) >= 0) continue;
            for (Story.Talk x : story.talks()) if (x.first() && x.who().contains(a) && x.who().contains(b) && !told("talk " + x.id())) return false;
        }
        return true;
    }

    /** How much this talk wants to be had tonight: what the day brought first, then strangers' first words, then what was never heard. */
    private double rank(Story.Talk t) {
        int likes = 0;
        for (String l : t.likes()) if (like(l)) likes++;
        return 1 + 2.0 * Math.min(2, likes) + (t.first() ? 1.5 : 0) + (told("talk " + t.id()) ? 0 : 1);
    }

    private boolean holds(List<String> likes) {
        for (String l : likes) if (!like(l)) return false;
        return true;
    }

    private boolean like(String what) {
        if (today.contains(what) || ever.contains(what)) return true;
        return switch (what) {
            case "first_camp" -> nights <= 1;
            case "first_run" -> memory.runs == 0;
            case "jar" -> dice > 0;
            case "before_last" -> land == 3 && passed % 10 == 9;
            default -> (what.contains(">=") || what.contains("<=")) && Story.Cond.of(what).holds(facts());
        };
    }

    private List<Said> speakOut(Story.Talk t, Collection<Unit> awake, long now) {
        Map<String, Unit> by = new HashMap<>();
        for (Unit u : awake) if (sits(u, awake)) by.put(called(u), u);
        List<Story.Speech> lines = new ArrayList<>(t.lines());
        for (Story.Speech p : t.ifThere()) if (by.containsKey(p.who())) {
            lines.add(p);
            break;
        }
        List<Said> out = new ArrayList<>();
        long at = Math.max(now, busy + story.pace.soon());
        for (Story.Speech p : lines) at = Math.max(at, spoke.getOrDefault(p.who(), LONG_AGO) + story.pace.speaker());      // whoever has just spoken gets their breath first
        boolean had = told("talk " + t.id());
        heard.add(t.id());
        tells("talk " + t.id());
        laid.add(new Laid(at, () -> {
            heard.remove(t.id());
            if (!had) memory.once.remove("talk " + t.id());
        }));
        for (Story.Speech p : lines) {
            boolean his = p.who().equals(story.keeper);
            int ms = reads(p.text());
            out.add(new Said(Kind.TALK, his ? keeper() : p.who(), by.get(p.who()), p.text(), null, ms, "talk " + t.id(), at));
            spoke.put(p.who(), at);
            at += ms + BETWEEN;
        }
        busy = at - BETWEEN;
        return out;
    }

    // ================================================================================= the older run's road (/rpg run)

    /** A run begins, or is gone on with: what the road's own count stands at. */
    private void look(Run run) {
        camps = run.tally.camps;
        breathers = run.tally.breathers;
        wentOn = run.tally.wentOn;
        gained = run.tally.diceGained;
        fails = run.fails();
        evolved = evolutions(run);
        dice = run.dice();
        stage = run.over() ? stage : run.stage().stage;
        act = run.over() ? act : run.stage().act;
    }

    private static int evolutions(Run run) {
        int n = 0;
        for (int i = 0; i < run.party.size(); i++) n += run.evolutions(i).size();
        return n;
    }

    /** The first words of a run of this kind, one after another from now on: his, then a line of everybody the player does not know yet. */
    public List<Said> begins(Run run, boolean goneOnWith, long now) {
        inFight = false;
        look(run);
        if (goneOnWith) actSaid = act;
        List<Said> out = new ArrayList<>();
        if (memory.mode == Mode.OFF || goneOnWith) return out;
        Said s = memory.runs > 0 ? greets(now) : says(null, "gate", now, false);
        if (s != null) out.add(s);
        for (Unit u : party) {
            if (!names.containsKey(u) || knows(u)) continue;
            Said x = says(u, "near", Math.max(now, busy + BETWEEN), true);
            if (x != null) out.add(x);
        }
        return out;
    }

    /**
     * The road has gone on: what changed in the run since the last call (a camp, a rest, going on hurt, a loss, an evolution,
     * the end) is answered. After every choice on the road and every fight the run took back.
     */
    public List<Said> road(Run run, long now) {
        inFight = false;
        List<Said> out = new ArrayList<>();
        int campsWere = camps, breathersWere = breathers, wentOnWere = wentOn, gainedWere = gained, failsWere = fails, evolvedWere = evolved;
        look(run);
        List<Cand> any = new ArrayList<>(), then = new ArrayList<>();
        if (run.over()) {
            any.add(keeper(run.won() ? "run_won" : "loss_final", facts()));
            over(run.won());
        } else if (fails > failsWere) {
            any.add(keeper("loss_first", facts()));
        } else if (won && firstEver("first_win")) {
            any.add(keeper("first_win", facts()));
        } else if (camps > campsWere) {
            nights++;
            if (gained > gainedWere) {
                if (firstEver("first_camp")) any.add(keeper("first_camp", facts()));
                any.add(keeper("gain_die", facts()));
                any.add(keeper("camp", facts()));
            } else {
                any.add(keeper("act_won", facts()));
            }
            Unit one = somebody(null);
            if (one != null) then.add(bark(one, "camp", "camp"));
        } else if (breathers > breathersWere) {
            any.add(keeper("breather", facts()));
        } else if (wentOn > wentOnWere && hurtNow(run)) {
            any.add(keeper("walk_past", facts()));
        } else if (evolved > evolvedWere) {
            for (int i = 0; i < run.party.size() && i < party.size(); i++) {
                Cand c = run.evolutions(i).isEmpty() ? null : bark(party.get(i), "evolve", "evolve");
                if (c != null) any.add(c);
            }
        } else if (act != actSaid) {
            actSaid = act;
            any.add(keeper("act" + act, facts()));
        }
        won = false;
        if (any.isEmpty()) return out;
        Said s = decide(any, now, now, List.of());
        if (s != null && s.trigger.startsWith("first_")) memory.once.add(s.trigger);
        if (s == null) {
            s = then.isEmpty() ? null : decide(then, now, now, List.of());
            if (s != null) out.add(s);
            return out;
        }
        out.add(s);
        Said a = then.isEmpty() ? null : answer(then, s, now, List.of());
        if (a != null) out.add(a);
        return out;
    }

    private static boolean hurtNow(Run run) {
        for (Unit u : run.party) if (u.hp <= 0) return true;
        return Run.share(run.party) < 0.75;
    }
}
