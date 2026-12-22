package dev.fragment.rpg.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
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
 * ({@link FightLog}) and to a run's road, and lays a line now and then over what the stage plays. It decides nothing, it
 * waits for nothing, and it makes nothing longer. No Hytale in here.
 *
 * <p>The rules it keeps:
 * <ul>
 * <li>One voice at a time, and quiet after it ({@link Story.Pace#quiet()}). What must be said (priority 8 and 9) waits only
 * for the one speaking.
 * <li>Never over a told blow: nothing is said while one is shown, winds up or lands, and what is being said is hushed.
 * <li>So many lines a fight for the keeper and for the band, so many a run for each thing, with a chance and a rest.
 * <li>The line whose conditions fit best comes first; equals are drawn. A line is not heard again until every other line
 * for the same thing has been ({@link Memory}, kept between runs), and never twice in a run.
 * <li>When two could answer, the one who has been quiet longer does.
 * </ul>
 *
 * <p>Use: {@link #band} whenever the party's units change, {@link #opens} before a fight, itself as a listener beside the
 * stage player, {@link #speak} on each segment taken; {@link #begins}, {@link #road} and {@link #tell} on a run's road, whose
 * lines come with the time each is to be said at.
 */
public final class Voice implements FightLog {
    /** What the player wants to hear. BOSSES: only a mini-boss, a boss, and how a run ends. */
    public enum Mode {
        ALL, BOSSES, OFF;

        public final String word = name().toLowerCase(Locale.ROOT);

        public static Mode of(String s) {
            for (Mode m : values()) if (m.word.equalsIgnoreCase(s)) return m;
            return null;
        }
    }

    /** KEEPER: a caption with his name. BARK: a line by the one who speaks it. CARD: who somebody of the band is, in one line. */
    public enum Kind { KEEPER, BARK, CARD }

    /** A line said: by whom, the unit that says it (null for the keeper), for how long, what it answers, and when (the clock given to the call). */
    public record Said(Kind kind, String by, Unit unit, String text, int ms, String trigger, long at) { }

    /** What a player has heard, and how their runs went: one a player, kept between runs. A field of a newer game is kept as it was. */
    public static final class Memory {
        public static final int VERSION = 1;
        public Mode mode = Mode.ALL;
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
            for (Map.Entry<String, JsonElement> e : o.entrySet()) {
                try {
                    JsonElement v = e.getValue();
                    switch (e.getKey()) {
                        case "mode" -> m.mode = Mode.of(v.getAsString()) != null ? Mode.of(v.getAsString()) : Mode.ALL;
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

    public Voice(Story story, Memory memory, long seed) {
        this.story = story;
        this.memory = memory;
        this.rng = new Rng(seed ^ 0x7A11AL);
    }

    public Memory memory() {
        return memory;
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
                .set("band", heroes).set("stage", stage).set("dice", dice);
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
        return n == null ? null : new Cand(u, n, rule, lines, facts().set("walks", memory.walks(n)));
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
     * clock; of the first words and the cards, those whose time had not come are said at the next stop instead.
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
        this.stage = stage;
        dice = had;
        felled = 0;
        rounds = 0;
        hurt = false;
        actor = null;
        bigBlow = null;
        int[] of = story.pace.fight().get(kind.word);
        keeperLeft = of[0];
        bandLeft = of[1];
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
        if (big || firstEver("first_win")) return;  // a boss's fall and the first win have words of their own on the road
        if (!hurt || rounds <= 3 && low > 0.7) moment(end, 500, list(keeper("clean_win", facts())));
        else if (up == 1 && party.size() > 1 || up < party.size()) moment(end, 500, list(keeper("rough_win", facts())));
    }

    private String bigFoe() {
        for (Unit f : before.keySet()) if (f.big && f.hp > 0) return f.name;
        return "";
    }

    // ================================================================================= who says it

    /**
     * Lays the lines of what this segment plays over it, as SAY cues. now: the clock at the segment's start, in ms; it
     * must run on from call to call, the player's time to choose included. The segment is as long as it was.
     */
    public Segment speak(Segment seg, long now) {
        List<Moment> due = List.copyOf(moments);
        List<Closed> shut = List.copyOf(closed);
        moments.clear();
        closed.clear();
        if (memory.mode == Mode.OFF || due.isEmpty() && shut.isEmpty()) return seg;
        List<int[]> no = new ArrayList<>();
        for (Closed c : shut) {
            if (c.from != null) {
                int i = find(seg.cues, 0, c.from);
                if (i >= 0) no.add(new int[]{seg.cues.get(i).at - 150, seg.cues.get(i).at + c.ms});
            } else {
                for (Beat b : seg.beats) if (b.unit == c.unit && c.move.equals(b.move)) no.add(new int[]{b.start, b.end()});
            }
        }
        List<Cue> mine = new ArrayList<>();
        for (int[] w : no) if (busy > now + w[0] && spokenBefore(now + w[0])) mine.add(new Cue(Math.max(0, w[0]), Cue.Kind.SAY, "hush", null, null, 0, Double.NaN, Double.NaN, null, null));
        int from = 0;
        for (Moment m : due) {
            int i = find(seg.cues, from, m.at);
            if (i < 0) i = find(seg.cues, 0, m.at);
            else from = i;
            if (i < 0) continue;                    // it did not show: there is nothing to answer
            int at = seg.cues.get(i).at + m.after;
            Said s = decide(m.any, now + at, now, no);
            if (s == null) continue;
            mine.add(cue(s, now));
            if (m.then.isEmpty()) continue;
            Said answer = answer(m.then, s, now, no);
            if (answer != null) mine.add(cue(answer, now));
        }
        if (mine.isEmpty()) return seg;
        List<Cue> all = new ArrayList<>(seg.cues);
        all.addAll(mine);
        all.sort(Comparator.comparingInt(c -> c.at));
        return new Segment(all, seg.beats, seg.length);
    }

    private boolean spokenBefore(long t) {
        for (long at : spoke.values()) if (at < t && t < busy) return true;
        return false;
    }

    private static int find(List<Cue> cues, int from, Predicate<Cue> what) {
        for (int i = from; i < cues.size(); i++) if (what.test(cues.get(i))) return i;
        return -1;
    }

    private static Cue cue(Said s, long now) {
        return new Cue((int) (s.at - now), Cue.Kind.SAY, s.kind == Kind.KEEPER ? "keeper" : "bark", s.unit, null, s.ms, Double.NaN, Double.NaN, s.text, null, s.by);
    }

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

    /** Whoever of these answers at this time, or null: each has its chance, then the more pressing, then the one quiet longer. */
    private Said decide(List<Cand> any, long at, long now, List<int[]> no) {
        List<Cand> willing = new ArrayList<>();
        for (Cand c : any) {
            Story.Rule r = rule(c);
            if (r == null || lines(c) == null || !hears(c, r)) continue;
            int chance = r.chance();
            // the first time a hero uses a move in a run it is likelier to be heard than any time after
            if (c.rule.equals("move") && !used.contains(c.hero + c.lines)) chance = 70;
            if (rng.unit() * 100 < chance * (r.prio() >= 8 ? 1 : talks())) willing.add(c);
        }
        willing.sort(Comparator.comparingInt((Cand c) -> -rule(c).prio()).thenComparingLong(c -> spoke.getOrDefault(who(c), LONG_AGO)));
        for (Cand c : willing) {
            Story.Rule r = rule(c);
            boolean must = r.prio() >= 8;
            long t = at;
            if (must) t = Math.max(t, busy + story.pace.soon());
            else if (t < busy + story.pace.quiet()) continue;
            if (t - at > 5000 || !must && inFight && (c.hero == null ? keeperLeft : bandLeft) <= 0) continue;
            if (count.getOrDefault(key(c), 0) >= r.run() || t - last.getOrDefault(key(c), LONG_AGO) < r.rest() * 1000L) continue;
            Said s = say(c, t, now, no, must);
            if (s != null) return s;
        }
        return null;
    }

    /** How much of what may be said is said: all of it to a new player, less to one who has walked five runs, less again from fifteen. */
    private double talks() {
        return memory.runs < 5 ? 1 : memory.runs < 15 ? 0.8 : 0.65;
    }

    private String who(Cand c) {
        return c.hero != null ? c.hero : story.keeper;
    }

    /** The player's setting: with "bosses" only what has to do with one, and how a run goes. */
    private boolean hears(Cand c, Story.Rule r) {
        return memory.mode == Mode.ALL || memory.mode == Mode.BOSSES && (inFight && big || !inFight && r.prio() >= 7);
    }

    /** The line itself: the first that is free, out of a told blow's way. */
    private Said say(Cand c, long at, long now, List<int[]> no, boolean must) {
        Story.Line l = pick(lines(c), c.facts);
        if (l == null) return null;
        int ms = reads(l.text());
        long t = at;
        for (int[] w : no) {
            if (now + w[1] <= t || now + w[0] >= t + ms) continue;
            if (!must || now + w[1] + 150 - at > 5000) return null;
            t = now + w[1] + 150;
        }
        return said(c, l, t, ms);
    }

    private Said said(Cand c, Story.Line l, long t, int ms) {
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
        return new Said(c.hero == null ? Kind.KEEPER : Kind.BARK, c.hero == null ? keeper() : c.hero, c.unit, l.text(), ms, c.hero == null ? c.rule : c.rule + (c.lines.equals(c.rule) ? "" : " " + c.lines), t);
    }

    /** Somebody answers a line, straight after it: a chance of its own, no quiet between. */
    private Said answer(List<Cand> any, Said to, long now, List<int[]> no) {
        for (Cand c : any) {
            Story.Rule r = rule(c);
            if (r == null || lines(c) == null || count.getOrDefault(key(c), 0) >= r.run() || rng.unit() * 100 >= r.chance()) continue;
            return say(c, to.at + to.ms + 250, now, no, false);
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

    // ================================================================================= a run's road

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

    /** How often a hero's card is shown, over a player's runs: then they know who it is. */
    static final int CARDS = 2;

    /** Handed out for the road, and its time may not have come: a fight that begins takes it back. */
    private final List<Said> laid = new ArrayList<>();
    /** Whose card this run has shown. */
    private final Set<String> carded = new HashSet<>();

    /**
     * The first words of a run, one after another from now on. To somebody he has never met the keeper says what the road
     * is, then the four strangers come in, each with a line and their card; to anyone else he has one word of greeting, and
     * a card comes only for a hero the player does not know yet. What a fight cuts off is told at the next stop
     * ({@link #opens}, {@link #road}). run null: a fight that is no run's.
     */
    public List<Said> begins(Run run, boolean goneOnWith, long now) {
        inFight = false;
        if (run != null) look(run);
        if (goneOnWith) actSaid = act;
        List<Said> out = new ArrayList<>();
        if (memory.mode == Mode.OFF) return out;
        if (run != null && !goneOnWith && memory.runs > 0) {
            String how = switch (memory.last) {
                case "won" -> "after_win";
                case "lost" -> "after_loss";
                default -> "run_start";
            };
            if (!names.isEmpty() && rng.unit() < 0.35) how = "greet";
            Said s = tell(how, now);
            if (s != null) out.add(s);
        }
        introduce(out, run != null, now);
        return out;
    }

    /**
     * What this player has still to be told. In their first run it is a scene: the keeper says what the road is, and between
     * two lines of his one of the four comes in, with a line and a card; then they are off. Later it is the cards alone.
     */
    private void introduce(List<Said> out, boolean road, long now) {
        if (memory.mode != Mode.ALL) return;
        long t = Math.max(now, busy + story.pace.soon());
        List<Story.Line> words = new ArrayList<>();
        boolean first = road && memory.runs == 0;
        if (first) for (Story.Line l : story.told("first").lines()) if (l.holds(facts()) && !memory.said.contains(l.id())) words.add(l);
        for (Unit u : party) {
            Story.Hero h = story.hero(names.get(u));
            if (h == null || memory.met.getOrDefault(h.name(), 0) >= CARDS || carded.contains(h.name())) continue;
            if (!words.isEmpty()) t = lay(out, keeper("first", facts()), words.remove(0), t);
            t = card(out, u, h, t);
        }
        while (!words.isEmpty()) t = lay(out, keeper("first", facts()), words.remove(0), t);
        if (first && memory.once.add("first_walk")) {
            Cand c = keeper("first_walk", facts());
            Story.Line l = pick(lines(c), c.facts);
            if (l != null) t = lay(out, c, l, t);
        }
        busy = Math.max(busy, t - BETWEEN);
    }

    /** One of the band comes in: who they are in one line, and to somebody they have never met a word of their own over it. */
    private long card(List<Said> out, Unit u, Story.Hero h, long t) {
        carded.add(h.name());
        int ms = Math.max(story.pace.cardMs(), reads(h.line()));
        if (memory.met.merge(h.name(), 1, Integer::sum) == 1) {
            Cand c = bark(u, "meet", "meet");
            Story.Line l = pick(lines(c), c.facts);
            if (l != null) ms = Math.max(ms, (int) (lay(out, c, l, t) - t));
        }
        Said card = new Said(Kind.CARD, h.name(), u, h.line(), ms, "card", t);
        out.add(card);
        laid.add(card);
        return t + ms + BETWEEN;
    }

    /** Between two lines of an introduction, in ms. */
    private static final int BETWEEN = 250;

    /** This line at this time, whatever else is going on; when the next may come. */
    private long lay(List<Said> out, Cand c, Story.Line l, long t) {
        int ms = reads(l.text());
        Said s = said(c, l, t, ms);
        out.add(s);
        laid.add(s);
        return t + ms + BETWEEN;
    }

    /** A fight begins: of what was laid for the road, what has not been heard counts as never said. */
    private void takeBack(long now) {
        for (Said s : laid) {
            if (s.at <= now) continue;
            if (s.kind == Kind.CARD) {
                carded.remove(s.by);
                memory.met.merge(s.by, -1, Integer::sum);
                continue;
            }
            if (s.trigger.equals("first_walk")) memory.once.remove("first_walk");
            for (Story.Line l : s.kind == Kind.KEEPER ? story.told(s.trigger).lines() : story.hero(s.by).barks().get(s.trigger)) {
                if (!l.text().equals(s.text)) continue;
                memory.said.remove(l.id());
                heard.remove(l.id());
            }
        }
        laid.clear();
        busy = Math.min(busy, now);
    }

    /** Whether this is told now, for the only time in a player's life. */
    private boolean firstEver(String what) {
        return !memory.once.contains(what);
    }

    /** The keeper answers something that is no fight's (camp, trader, elite, idle ...), if he may and will; about: who it concerns, or nobody. */
    public Said tell(String trigger, long now, String... about) {
        inFight = false;
        return decide(list(keeper(trigger, facts().about(about.length > 0 ? List.of(about) : all()))), now, now, List.of());
    }

    /** One of the band says a line of this kind (camp, find, evolve), if they may and will. */
    public Said bark(Unit by, String kind, long now) {
        inFight = false;
        Cand c = bark(by, kind, kind);
        return c == null ? null : decide(List.of(c), now, now, List.of());
    }

    /**
     * The road has gone on: what changed in the run since the last call (a camp, a rest, going on hurt, a loss, an evolution,
     * the end) is answered. After every choice on the road and every fight the run took back.
     */
    public List<Said> road(Run run, long now) {
        boolean boss = big;
        inFight = false;
        List<Said> out = new ArrayList<>();
        int campsWere = camps, breathersWere = breathers, wentOnWere = wentOn, gainedWere = gained, failsWere = fails, evolvedWere = evolved;
        look(run);
        List<Cand> any = new ArrayList<>(), then = new ArrayList<>();
        if (run.over()) {
            for (String n : all()) memory.walks.merge(n, 1, Integer::sum);
            memory.runs++;
            memory.last = run.won() ? "won" : "lost";
            if (run.won()) {
                memory.wins++;
                memory.lostTo = "";
            }
            any.add(keeper(run.won() ? "run_won" : "loss_final", facts()));
        } else if (fails > failsWere) {
            any.add(keeper("loss_first", facts()));
        } else if (won && firstEver("first_win")) {
            any.add(keeper("first_win", facts()));
        } else if (camps > campsWere) {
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
        if (any.isEmpty()) {
            if (!run.over()) introduce(out, true, now);
            return out;
        }
        Said s = decide(any, now, now, List.of());
        if (s != null && s.trigger.startsWith("first_")) memory.once.add(s.trigger);
        if (s != null) out.add(s);
        else if (!then.isEmpty()) s = decide(then, now, now, List.of());
        if (s != null && !out.contains(s)) out.add(s);
        else if (s != null) {
            Said a = then.isEmpty() ? null : answer(then, s, now, List.of());
            if (a != null) out.add(a);
        }
        if (!run.over()) introduce(out, true, now);
        if (boss) big = false;
        return out;
    }

    private static boolean hurtNow(Run run) {
        for (Unit u : run.party) if (u.hp <= 0) return true;
        return Run.share(run.party) < 0.75;
    }

    /** The player has not moved for this long: the keeper may say so. */
    public Said idle(long waited, long now) {
        if (waited < story.pace.idle() || memory.mode != Mode.ALL) return null;
        boolean was = inFight;
        Said s = decide(list(keeper("idle", facts())), now, now, List.of());
        inFight = was;
        return s;
    }
}
