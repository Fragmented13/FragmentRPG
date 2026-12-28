package dev.fragment.rpg.rules;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.growth.Hoard;
import dev.fragment.rpg.rules.growth.Picks;
import dev.fragment.rpg.rules.growth.Treasure;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Consumer;

/**
 * A run as a journey on foot (Rules.ROAD 2; the reference is rules/road_d20.py, whose class has the same steps and calls):
 * three lands of three days and a boss at dawn, forks, places, events, and nights spent hero by hero. It is always at one
 * {@link Step} and waits for one answer; each answer is one call and comes back as a {@link Told}. The rules decide every
 * number and draw; what feet and hands do (were they seen, did somebody slip) the world reports. How the world uses it, step
 * by step: the journey lane's WORLD.md.
 */
public final class Journey {
    /** What the journey waits for. HOME: between two lands the band is at home, till it sets out again (RD.HOME). */
    public enum Step { WALK, FORK, FIGHT, PLACE, EVENT, NIGHT, PICK, HOME, OVER }

    /** What stands at a stop, or behind a way. */
    public enum Kind {
        FIGHT, ELITE, MINI, BOSS, FORK, PLACE, EVENT, TRADER, SHRINE;

        public final String word = name().toLowerCase(java.util.Locale.ROOT);

        /** Enemies on the road. */
        public boolean pack() {
            return ordinal() <= BOSS.ordinal();
        }
    }

    /** What a hero may do with its night. */
    public enum Task {
        SLEEP, COOK, TRAIN, SHARPEN, SCOUT, WATCH, TALK;

        public final String word = name().toLowerCase(java.util.Locale.ROOT);
    }

    public enum Ware {
        POTION, FOOD, REDRAW;

        public final String word = name().toLowerCase(java.util.Locale.ROOT);
    }

    /** Which question a PICK is: a form after a mini-boss or a boss, a lesson, a card, a skill to let go. */
    public enum Pick { EVOLUTION, LESSON, CARD, SKILL }

    public enum What { HEALTH, FLIPS, SIDESTEPS, POWER, GOLD, FOOD, POTIONS, REDRAWS, DICE, LEVEL, METER, SWINGS }

    /**
     * Who keeps count of what a band does, for the deeds at home (home/Tally has the words): every fight is heard beside whoever plays it, and
     * what is done on the road is told the moment it has happened. It changes nothing and nothing of it is saved here.
     */
    public interface Witness {
        /** A fight begins: who listens to it. Asked anew for each. */
        FightLog fight();

        /** It is over; its pay is not given yet. */
        void fought(Kind kind, Fight f);

        /** Something was done on the road: what, and how often; "purse": the gold there is now. */
        void did(String what, int n);
    }

    private Witness witness;

    public void witness(Witness w) {
        witness = w;
    }

    private void did(String what, int n) {
        if (witness != null) witness.did(what, n);
    }

    // ================================================================================= what a call gives back

    /** What a call did: up to a few short lines for the screen, the die rolled in sight (null: none), every number that changed. */
    public record Told(List<String> lines, Die die, List<Change> changes) { }

    /**
     * A die in sight. faces: as they fell (two for a hero who fits); kept: the one that counts; help: a helper's d4 (0: none);
     * needs: the total to reach (0: the die is read by itself); degree: crit, hit, graze, miss; in a place quiet, heard, good,
     * rich, roof.
     */
    public record Die(int seat, List<Integer> faces, int kept, int bonus, int help, int needs, String degree) { }

    /** A number that changed: seat is the party's index, or -1 for the band's own. */
    public record Change(What what, int seat, int from, int to) { }

    // ================================================================================= what a step shows

    /** Where the band is: land 1 to 3 and its name, day 1 to 4 (4: the dawn of the boss), the stop of that day, stops passed of all. */
    public record Where(int land, String name, int day, int stop, int passed, int stops, int level, String line) { }

    /** What the band carries. */
    public record Purse(int gold, int food, int potions, int redraws, int dice) { }

    /**
     * The stop in sight. foes: the very units that will fight (none for a stop without enemies, and none shown while hidden:
     * they lie in wait); doing: asleep, eating, sharpening, watching, or null; unseen: they know nothing of the band; weak:
     * struck unseen they run; may: how they can be met.
     */
    public record Ahead(Kind kind, String id, String name, String look, List<Unit> foes, String doing, String doingLine,
                        boolean hidden, boolean unseen, boolean weak, List<Met> may) { }

    public record Fork(List<Way> ways, boolean shown) { }

    /** A way: foes, doingLine, find and an event's id are null until the fork is shown (a scout, a tower); pay: a fight's extra. */
    public record Way(Kind kind, String sign, String mouth, String pay, List<Unit> foes, String doingLine, String find, String id,
                      List<String> lines) { }

    /** The enemies met: struck, the one the first blow hit (-1: none), and seat, whose blow it was. */
    public record Meeting(Kind kind, List<Unit> foes, Met met, int struck, int seat) { }

    /** Inside a place, a trader's cart or a shrine. choosesWay: the ruin's way up is still to choose. */
    public record Place(String id, String name, String line, String ask, String meterWord, int meter, int meterMax, int swings,
                        List<Thing> things, List<Unit> foes, boolean mayStrike, boolean choosesWay) { }

    /** A thing to touch: open, it is spent; may, or why not; touch: what a hand on it will do; have of need: a seam; price: a ware. */
    public record Thing(String id, String name, String where, boolean open, boolean may, String why, String touch, int have, int need, int price) { }

    /** An event: who speaks, what is said, what may be answered. */
    public record Scene(String id, String name, String speaker, List<String> lines, List<Answer> answers) { }

    /**
     * An answer: open, or why not; does: what it does, in one or two plain sentences, with best rolling; more: the second look at a roll (the
     * best, a near miss, who rolls two, what help is); rolls: a check at dc (opposed: against their roll); fits: seats that roll two;
     * canHelp; best: a good roller. For another roller: {@link #does}, {@link #more}.
     */
    public record Answer(String text, boolean open, String why, String does, List<String> more, boolean rolls, int dc, boolean opposed,
                         List<Integer> fits, List<Integer> canHelp, int best) { }

    /**
     * The camp: heroes still free, the stations, what each did, the trader's goods; last: the boss is in sight; way: the line that sends the
     * band to the fire, until it stands there ({@link #todo} is the line at the fire).
     */
    public record Night(List<Sleeper> free, List<Station> stations, List<Done> done, List<Good> goods, int dice, boolean last, String way) { }

    /** What sleeping would make of a hero, and in words. */
    public record Sleeper(int seat, int health, int mended, int flips, String line) { }

    public record Station(Task task, String name, boolean open, String why, String line, List<Seat> seats) { }

    /** What a station would do for one hero; cards: those it could take a step of (TRAIN). */
    public record Seat(int seat, boolean may, String why, String line, List<String> cards) { }

    public record Done(int seat, Task task, int other, String card) { }

    /** A ware of the trader's: line says what it does. */
    public record Good(Ware ware, int price, boolean may, String why, String line) { }

    /** A lesson's choice: this hero takes a card it holds to rank to. */
    public record Lesson(int seat, String card, int to) { }

    public record End(boolean won, int stops, int losses, List<Integer> lostAt, double minutes, List<String> lines) { }

    /**
     * (THINGS) A thing somebody may have: whose it would be (a hero's seat; -1: the band's, a bottle for its belt or a relic); great: the great one of
     * what that hero wears; what it would take the place of (null: nothing); what it does for that hero at a glance and at a second look.
     */
    public record Prize(Treasure.Item thing, int seat, boolean great, Hoard.One old, String say, String more) {
        /** Its name as it lies there: "Great" before it for the great one. */
        public String called() {
            return Treasure.called(thing, great);
        }
    }

    /**
     * (THINGS) The chest a won fight left: its box (wood, iron, gold), the stop it stands at, how many of its things the band may still take, the stars of
     * the fight (0 to 3), what it holds beside its things (gold, food, what a fork promised: paid already, for whoever shows it), the things over it.
     */
    public record Chest(String box, int stop, int take, int stars, List<Word> holds, List<Prize> on) { }

    /** (THINGS) A thing the trader has beside his wares; may, or why not. */
    public record Sale(Prize prize, int price, boolean may, String why) { }

    // ================================================================================= the journey

    public final Rules k;
    public final RulesData data;
    public final Rng rng;
    final RoadBook book = RoadBook.defaults();
    private final Plain plain = new Plain(this);
    private final Events events = Events.defaults();
    private final Run run;
    private final double scale;
    private final int allowed;
    private final Set<String> recent;
    /** What it carries from home, and what it brings back. */
    private final Carried base;
    /** The run's log in the model's words (road_d20.py's), a line a step; null: nobody listens. */
    private Consumer<String> log;

    private int at, fails;
    private final List<Integer> lostAt = new ArrayList<>();
    private double minutes;
    private boolean won;
    private Step step = Step.WALK;
    /** Where the journey goes once every pick has its answer. */
    private Then then;
    private Step here;
    private Memory r = new Memory();
    private Sight sight;
    private List<WayIn> ways;
    private boolean shown;
    private Stay stay;
    private String event;
    private Camp camp;
    /** The enemies met, how, whom the first blow struck and whose it was; the fight in hand and the band's flips before it. */
    private Pack met;
    private Met how;
    private int struck = -1, striker = -1;
    private Fight fight;
    private int[] flipsBefore;
    /** While a fight is in hand: the journey as it was before its first roll. */
    private JsonObject before;
    /** Every kind of creature this journey has beaten, by name, in the order they first fell. A record: nothing is rolled or ruled by it (the camp shows it). */
    private final java.util.LinkedHashSet<String> beaten = new java.util.LinkedHashSet<>();
    /** (THINGS) The weapons and charms that may lie in this journey's chests; null: all of them. */
    private Set<String> stock;
    /** Lessons waiting for who takes them. */
    private int lessons;
    // the last fire (or the land's gate): Run keeps the band's part
    private int markAt;
    private boolean markNight;
    private Memory mark;

    private enum Then { PASSED, NIGHT, GATE, SIGHT, HOME, /** (GROWTH) where a journey read back stood: {@link #here} */ HERE }

    /** Enemies, in sight or met. */
    private static final class Pack {
        Kind kind;
        List<Unit> foes;
        String doing, pay, find;
        boolean unseen, caught, weak;
        List<Word> spoils = List.of();
        /** How much of its land's stuff its winner finds there beside the chest ({@link Carried}). */
        int stuff;
    }

    /** What stands at the stop the band walks to: enemies, or a stop by its kind and id. */
    private record Sight(Kind kind, String id, Pack pack) { }

    /** A way of a fork, everything behind it drawn. */
    private static final class WayIn {
        Kind kind;
        String pay, find, doing, id;
        List<Unit> foes;
    }

    private static final class Item {
        String id;
        boolean open;
        int dug;
        List<Word> holds;
    }

    /** A stay in a place. up: the ruin's way, once chosen (TRUE: the long one). */
    private static final class Stay {
        String id;
        int meter, swings;
        Boolean up;
        boolean over;
        final List<Item> items = new ArrayList<>();
        List<Word> box = List.of();
        List<Unit> foes;
    }

    private static final class Camp {
        final List<Integer> free = new ArrayList<>();
        final Set<Task> open = java.util.EnumSet.range(Task.COOK, Task.TALK);
        final List<Done> done = new ArrayList<>();
        boolean watched;
    }

    /** What the road keeps: gold and redraws, the deal's pity (-1: that kind was shown), places and events met, bonds, tomorrow's words. */
    private static final class Memory {
        int gold, redraws, ways, shown, elite;
        int[] pity = new int[6];
        final List<String> places = new ArrayList<>(), met = new ArrayList<>(), join = new ArrayList<>();
        final Map<String, Integer> bonds = new LinkedHashMap<>();
        final List<Opening.Start> start = new ArrayList<>();
        boolean fed, sharp, scouted, unseen, caught, late;
        int[] pair;
        double price;
        /** (THINGS) How often more the cooked meal feeds the band; the chest that is open, null for none; the names of what the last two kept; what the trader here has. */
        int again;
        Open chest;
        List<List<String>> left = List.of();
        List<Hoard.One> stall = new ArrayList<>();

        /** The i-th thing of the chest is taken; once the band has taken what it may, or nothing is left, it shuts. */
        void taken(int i) {
            List<Hoard.One> on = new ArrayList<>(chest.on);
            on.remove(i);
            chest = new Open(chest.box, chest.stop, chest.take - 1, chest.stars, chest.holds, List.copyOf(on));
            if (chest.take <= 0 || on.isEmpty()) shuts();
        }

        /** The chest shuts over what nobody took: nothing of it comes in the next two. */
        void shuts() {
            if (chest == null) return;
            List<List<String>> all = new ArrayList<>(left);
            all.add(chest.on.stream().map(x -> x.item().id).toList());
            left = List.copyOf(all.subList(Math.max(0, all.size() - 2), all.size()));
            chest = null;
        }

        Memory copy(Journey of) {
            return read(toJson(), of);
        }

        JsonObject toJson() {
            JsonObject o = new JsonObject();
            int[] xs = {gold, redraws, ways, shown, elite};
            o.add("numbers", wholes(xs));
            o.add("pity", wholes(pity));
            o.add("places", strings(places));
            o.add("events", strings(met));
            o.add("join", strings(join));
            JsonObject b = new JsonObject();
            for (Map.Entry<String, Integer> e : bonds.entrySet()) b.addProperty(e.getKey(), e.getValue());
            o.add("bonds", b);
            JsonArray st = new JsonArray();
            for (Opening.Start x : start) {
                JsonObject s = new JsonObject();
                s.addProperty("what", x.what().name());
                s.addProperty("seat", x.seat());
                s.addProperty("share", x.share());
                st.add(s);
            }
            o.add("start", st);
            o.addProperty("fed", fed);
            o.addProperty("sharp", sharp);
            o.addProperty("scouted", scouted);
            o.addProperty("unseen", unseen);
            o.addProperty("caught", caught);
            o.addProperty("late", late);
            if (pair != null) o.add("pair", wholes(pair));
            o.addProperty("price", price);
            if (again > 0) o.addProperty("again", again);
            if (chest != null) {
                JsonObject c = new JsonObject();
                c.addProperty("box", chest.box);
                c.addProperty("stop", chest.stop);
                c.addProperty("take", chest.take);
                c.addProperty("stars", chest.stars);
                c.add("holds", Word.json(chest.holds));
                c.add("on", Hoard.json(chest.on));
                o.add("chest", c);
            }
            if (!left.isEmpty()) {
                JsonArray l = new JsonArray();
                for (List<String> x : left) l.add(strings(x));
                o.add("left", l);
            }
            if (!stall.isEmpty()) o.add("stall", Hoard.json(stall));
            return o;
        }

        static Memory read(JsonObject o, Journey of) {
            Memory m = new Memory();
            int[] xs = Json.wholes(o.get("numbers"), "numbers");
            m.gold = xs[0];
            m.redraws = xs[1];
            m.ways = xs[2];
            m.shown = xs[3];
            m.elite = xs[4];
            m.pity = Json.wholes(o.get("pity"), "pity");
            m.places.addAll(RoadBook.strings(o, "places"));
            m.met.addAll(RoadBook.strings(o, "events"));
            m.join.addAll(RoadBook.strings(o, "join"));
            for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("bonds").entrySet()) m.bonds.put(e.getKey(), e.getValue().getAsInt());
            for (JsonObject s : RoadBook.objects(o, "start")) {
                m.start.add(new Opening.Start(Opening.What.valueOf(Json.str(s, "what", "MANA")), Json.whole(s, "seat", 0), Json.num(s, "share", 0)));
            }
            m.fed = Json.flag(o, "fed", false);
            m.sharp = Json.flag(o, "sharp", false);
            m.scouted = Json.flag(o, "scouted", false);
            m.unseen = Json.flag(o, "unseen", false);
            m.caught = Json.flag(o, "caught", false);
            m.late = Json.flag(o, "late", false);
            if (Json.has(o, "pair")) m.pair = Json.wholes(o.get("pair"), "pair");
            m.price = Json.num(o, "price", 0);
            if (!of.k.things()) return m;
            m.again = Json.whole(o, "again", 0);
            Treasure all = of.data.treasure();
            int heroes = of.run.heroes.size();
            if (Json.has(o, "chest")) {
                JsonObject c = o.getAsJsonObject("chest");
                List<Hoard.One> on = Hoard.read(all, heroes, c.getAsJsonArray("on"));
                if (!on.isEmpty()) {
                    m.chest = new Open(Json.str(c, "box", "wood"), Json.whole(c, "stop", 0), Json.whole(c, "take", 1), Json.whole(c, "stars", 0),
                            Word.list(c.getAsJsonArray("holds")), List.copyOf(on));
                }
            }
            if (Json.has(o, "left")) {
                List<List<String>> l = new ArrayList<>();
                for (JsonElement e : o.getAsJsonArray("left")) {
                    List<String> x = new ArrayList<>();
                    for (JsonElement id : e.getAsJsonArray()) x.add(id.getAsString());
                    l.add(List.copyOf(x));
                }
                m.left = List.copyOf(l);
            }
            if (Json.has(o, "stall")) m.stall.addAll(Hoard.read(all, heroes, o.getAsJsonArray("stall")));
            return m;
        }
    }

    /** (THINGS) A chest that is open: what lies over it, each for its hero or the band. */
    private record Open(String box, int stop, int take, int stars, List<Word> holds, List<Hoard.One> on) { }

    public Journey(Rules k, RulesData data, List<UnitDef> heroes, List<UnitDef> allies, Rng rng, int failsAllowed) {
        this(k, data, heroes, allies, rng, failsAllowed, Set.of());
    }

    /** recent: the ids of the events met in the run before, which are met more rarely. */
    public Journey(Rules k, RulesData data, List<UnitDef> heroes, List<UnitDef> allies, Rng rng, int failsAllowed, Set<String> recent) {
        this(k, data, heroes, allies, rng, failsAllowed, recent, null, null);
    }

    /** ... that sets off from home with a pack (null: with nothing). It may begin with something to pick: the level a training yard gives. */
    public Journey(Rules k, RulesData data, List<UnitDef> heroes, List<UnitDef> allies, Rng rng, int failsAllowed, Set<String> recent, HomePack pack) {
        this(k, data, heroes, allies, rng, failsAllowed, recent, null, pack);
    }

    /**
     * For a run whose first question was asked (Road.first: the class, the styles the heroes start in, who walks with a hero alone): the run as
     * its answers made it, before any stage.
     */
    public Journey(Run run, Set<String> recent) {
        this(run.k, run.data, fresh(run), recent, null, null);
        begins();
    }

    private static Run fresh(Run run) {
        if (run.over() || run.fails() > 0 || run.resting() || run.stage() != run.stages.get(0)) throw new IllegalArgumentException("a journey begins with a run that has not");
        return run;
    }

    /** As the first, its log heard from its first line (the simulator's). */
    Journey(Rules k, RulesData data, List<UnitDef> heroes, List<UnitDef> allies, Rng rng, int failsAllowed, Set<String> recent, Consumer<String> log, HomePack pack) {
        this(k, data, new Run(k, data, heroes, allies, rng, failsAllowed), recent, log, pack);
        begins();
    }

    /** The first gate: what the band carries, the level it begins at and what that asks, then its first stop. */
    private void begins() {
        run.supplies.food = (int) n("FOOD_START");
        base.begins();
        mark(false);                    // (a save may be made while the first level is still being picked)
        grow();
        picks(Then.GATE);
    }

    private Journey(Rules k, RulesData data, Run run, Set<String> recent, Consumer<String> log, HomePack pack) {
        this.k = k;
        this.data = data;
        this.run = run;
        this.rng = run.rng;
        this.allowed = run.failsAllowed;
        this.recent = Set.copyOf(recent);
        this.log = log;
        scale = Run.scale(k, run.heroes, run.allies);
        run.firstForm(firstForm());
        base = new Carried(this, pack);
    }

    /** One of the journey's numbers; a name rules.json does not have is a fault, never a 0. */
    double n(String key) {
        double v = k.RD.get(key, Double.NaN);
        if (Double.isNaN(v)) throw new IllegalStateException("rules.json has no RD." + key);
        return v;
    }

    private void say(String line) {
        if (log != null) log.accept(line);
    }

    /** What the band's growth noted (offers, evolutions), into the log. */
    private void notes() {
        for (String x : run.notes()) say(x);
    }

    // ================================================================================= what is read

    public Step step() {
        return step;
    }

    private RoadBook.Stop stop() {
        return book.stops.get(at % book.stops.size());
    }

    int land() {
        return at / book.stops.size() + 1;
    }

    private int stops() {
        return book.lands.size() * book.stops.size();
    }

    /** The stop as the fights know a stage: its number on the old scale of 27, its act, kind and level. */
    Stage stage() {
        RoadBook.Stop s = stop();
        Stage.Kind kind = s.stop().equals("mini") ? Stage.Kind.MINI : s.stop().equals("boss") ? Stage.Kind.BOSS : Stage.Kind.NORMAL;
        return new Stage(9 * (land() - 1) + s.stage(), land(), s.stage(), kind, 5 * (land() - 1) + s.level()).on(s.day());       // (FOES) its rooms are its day's
    }

    private int stopOfDay() {
        int c = 1;
        for (int i = 0; i < at % book.stops.size(); i++) if (book.stops.get(i).day() == stop().day()) c++;
        return c;
    }

    private String place(int land, int day, int stop) {
        return "land " + land + " day " + day + " stop " + stop;
    }

    public Where where() {
        int i = Math.min(at, stops() - 1), was = at;
        at = i;
        try {
            RoadBook.Stop s = stop();
            String name = book.lands.get(land() - 1).name();
            return new Where(land(), name, s.day(), stopOfDay(), was, stops(), run.level(), name + (s.stop().equals("boss") ? " · the last dawn" : " · day " + s.day()));
        } finally {
            at = was;
        }
    }

    public Purse purse() {
        return new Purse(r.gold, run.supplies.food, run.supplies.potions, r.redraws, run.dice());
    }

    /** The band, heroes first. Any call may put new units here (a level, a lost fight): the world binds its bodies again. */
    public List<Unit> party() {
        return run.party;
    }

    /** The band's growth: its cards, forms and skills, as the road's questions read them. */
    public Run run() {
        return run;
    }

    /** What this journey has beaten so far, each kind once, the first first. */
    public List<String> beaten() {
        return List.copyOf(beaten);
    }

    /** What this journey set out with from home; null: with nothing. */
    public HomePack pack() {
        return base.pack();
    }

    /** The stuff it has picked up so far (timber, stone, crystal). Nothing takes any of it back. */
    public int[] stuff() {
        return base.stuff();
    }

    /** ... and what it has brought once it is over: a little of the first land's at the least. */
    public int[] broughtHome() {
        return base.home();
    }

    /** What the band has eaten and still has something of, by id. */
    public List<String> eaten() {
        return base.eaten();
    }

    /** How a pack is met in truth, when it is met so: with a burden from home whoever sees the band acts first. */
    public Met meets(Met how) {
        return base.met(how);
    }

    /** How many things a chest holds on this journey. */
    public int chestHolds() {
        return base.chest() > 0 ? base.chest() : Carried.CHEST;
    }

    /** Lost fights the run can still take before the next one ends it. */
    public int lossesLeft() {
        return Math.max(0, allowed - fails - 1);
    }

    public double minutes() {
        return minutes;
    }

    /** The bond of two heroes: how many nights they have talked. */
    public int bond(int a, int b) {
        return r.bonds.getOrDefault(Math.min(a, b) + "-" + Math.max(a, b), 0);
    }

    private void at(Step s) {
        if (step != s) throw new IllegalStateException("the journey is at " + step + ", not at " + s);
        if (fight != null) throw new IllegalStateException("a fight is in hand");
    }

    public Ahead ahead() {
        at(Step.WALK);
        Pack p = sight.pack();
        if (p == null) {
            String name, look;
            switch (sight.kind()) {
                case PLACE -> {
                    name = book.places.get(sight.id()).name();
                    look = book.places.get(sight.id()).look();
                }
                case EVENT -> {
                    name = events.event(sight.id()).name();
                    look = events.event(sight.id()).speaker();
                }
                case FORK -> {
                    name = "A fork in the road";
                    look = "a signpost";
                }
                default -> {
                    name = sight.kind() == Kind.TRADER ? "A trader's cart" : "A shrine";
                    look = book.ways.get(sight.kind().word).mouth();
                }
            }
            return new Ahead(sight.kind(), sight.id(), name, look, List.of(), null, null, false, false, false, List.of(Met.SEEN));
        }
        boolean big = p.kind == Kind.MINI || p.kind == Kind.BOSS;
        RoadBook.Doing d = book.doing(p.doing);
        String many = p.foes.size() == 1 ? "1 enemy" : p.foes.size() + " enemies";
        String look = p.caught ? "The road is too quiet: somebody lies in wait." : big ? "It has seen you." : many + ", " + d.line();
        return new Ahead(p.kind, null, p.caught ? "The road" : p.foes.get(0).big ? p.foes.get(0).name : many, look,
                p.caught ? List.of() : List.copyOf(p.foes), p.caught ? null : p.doing, p.caught || d == null ? null : d.line(), p.caught, p.unseen, p.weak, may());
    }

    /** The line that begins a night. */
    static final String FIRE = "Night falls. The fire is lit up ahead: go to it.";

    /** What the player does now, in one plain line: from the moment a step begins until the next one does. */
    public String todo() {
        return switch (step) {
            case WALK -> toward();
            case FORK -> "Read the signs, then walk into the way you choose.";
            case FIGHT -> "Beat them all.";
            case PLACE -> here();
            case EVENT -> "Pick an answer.";
            case PICK -> switch (pick()) {
                case EVOLUTION -> run.evolving() != null ? "Pick a spell, then what it becomes." : run.evolution() != null ? "Pick the skill's new form, or keep it as it is." : "Pick a style, or stay as you are.";
                case LESSON -> "Pick who learns, and which card.";
                case CARD -> k.grows() && looks() > 0 ? "Pick a card, or look again." : "Pick a card.";
                case SKILL -> "Pick a skill to let go.";
            };
            case HOME -> "You are home. Walk out through the gate when you are ready.";
            case NIGHT -> camp.free.isEmpty() ? "Everyone has a task. Take the road out: it is dawn." : "Each hero does one thing before dawn: sleep, or one of these.";
            case OVER -> won ? "The run is over: you won." : "The run is over.";
        };
    }

    /** WALK: what stands ahead, and how to go to it. */
    private String toward() {
        Pack p = sight.pack();
        if (p != null) {
            if (p.caught) return "The road is too quiet. Walk on, ready for a fight.";
            if (p.kind == Kind.BOSS) return "The boss of this land waits ahead. Go and fight it.";
            if (p.kind == Kind.MINI) return "A strong enemy waits ahead. Go and fight it.";
            return p.unseen ? "Enemies ahead, and they do not see you. Strike first." : "Enemies ahead. Walk in, or creep up and strike first.";
        }
        return switch (sight.kind()) {
            case FORK -> "The road forks ahead. Walk up to the signpost.";
            case TRADER -> "A trader's cart is ahead. Go and see what it sells.";
            case SHRINE -> "A shrine is ahead. Go up to it.";
            case PLACE -> {
                String n = book.places.get(sight.id()).name();
                yield n + (n.endsWith("s") ? " are ahead." : " is ahead.") + (sight.id().equals("fox") ? " Follow it, if you can keep up." : " Go in and look around.");
            }
            default -> events.event(sight.id()).name() + " is ahead. Go and see.";
        };
    }

    /** PLACE: what is left to do here. */
    private String here() {
        if (stay.id.equals("trader")) return "Buy what you need, then walk on.";
        if (stay.id.equals("shrine")) return stay.over ? "The shrine is silent now. Walk on." : "Kneel, or take the gold. Then walk on.";
        if (stay.id.equals("ruin") && stay.up == null) return "Choose a way up, or walk on.";
        for (int i = 0; i < stay.items.size(); i++) if (touchable(i) == null) return book.places.get(stay.id).ask();
        return "Nothing is left for you here. Walk on.";
    }

    /** How the pack in sight may be met. */
    private List<Met> may() {
        Pack p = sight.pack();
        if (p.caught) return List.of(Met.CAUGHT);
        if (p.unseen) return List.of(Met.SEEN, Met.AMBUSH);
        return p.kind == Kind.MINI || p.kind == Kind.BOSS ? List.of(Met.SEEN) : List.of(Met.SEEN, Met.AMBUSH, Met.CAUGHT);
    }

    public Fork fork() {
        at(Step.FORK);
        List<Way> out = new ArrayList<>();
        for (int i = 0; i < ways.size(); i++) out.add(way(ways.get(i), i));
        return new Fork(List.copyOf(out), shown);
    }

    private Way way(WayIn w, int i) {
        RoadBook.Mouth m = book.ways.get(w.kind.word);
        String sign = w.kind == Kind.PLACE ? book.places.get(w.id).name() : m.signs().get((at + i) % m.signs().size());
        String pay = w.pay == null ? null : plain.pay(w.pay), find = shown && w.find != null ? plain.found(w.find) : null;
        String doing = shown && w.doing != null ? book.doing(w.doing).line() : null;
        String text = switch (w.kind) {
            case FIGHT -> plain.fight(w.pay);
            case ELITE -> plain.elite(shown ? w.find : null);
            case PLACE -> book.places.get(w.id).line();
            case EVENT -> shown ? events.event(w.id).name() + ". " + String.join(" ", events.event(w.id).text()) : "Somebody waits there and wants something of you.";
            case TRADER -> plain.cart();
            default -> plain.shrine();
        };
        return new Way(w.kind, sign, m.mouth(), pay, shown && w.foes != null ? List.copyOf(w.foes) : null, doing, find,
                w.kind == Kind.PLACE || shown ? w.id : null, broken(text, TEXT));
    }

    /** The longest line of a way's, a place's or an event's own words (the model's LINE). */
    static final int TEXT = 48;

    /** A text in lines of this many letters at most, broken between its words, the lines about as long as each other. */
    private static List<String> broken(String text, int most) {
        List<String> out = filled(text, most);
        for (int less = most - 1; out.size() > 1 && less > 20; less--) {
            List<String> closer = filled(text, less);
            if (closer.size() > out.size()) break;
            out = closer;
        }
        return out;
    }

    private static List<String> filled(String text, int most) {
        List<String> out = new ArrayList<>();
        StringBuilder b = new StringBuilder();
        for (String w : text.split(" ")) {
            if (b.length() > 0 && b.length() + 1 + w.length() > most) {
                out.add(b.toString());
                b.setLength(0);
            }
            b.append(b.length() == 0 ? "" : " ").append(w);
        }
        out.add(b.toString());
        return List.copyOf(out);
    }


    public Meeting meeting() {
        if (step != Step.FIGHT) throw new IllegalStateException("no enemies are met");
        return new Meeting(met.kind, List.copyOf(met.foes), how, struck, striker);
    }

    public Place place() {
        at(Step.PLACE);
        List<Thing> things = new ArrayList<>();
        if (stay.id.equals("trader")) {
            for (Ware w : Ware.values()) {
                String why = sells(w);
                things.add(new Thing(w.word, wareName(w), "", false, why == null, why, plain.ware(w), 0, 0, price(w)));
            }
            return new Place(stay.id, "A trader's cart", plain.cart(), "What will you take?", "", 0, 0, 0, List.copyOf(things), List.of(), false, false);
        }
        if (stay.id.equals("shrine")) {
            String why = stay.over ? "The shrine is silent" : null;
            things.add(new Thing("kneel", "The stone", "", stay.over, !stay.over, why, plain.kneel(), 0, 0, 0));
            things.add(new Thing("bowl", "The bowl", "", stay.over, !stay.over, why, plain.bowl(), 0, 0, 0));
            return new Place(stay.id, "A shrine", "Kneel to get health back, or take the gold in the bowl. You can do one of the two.", "Kneel, or take the gold?", "", 0, 0, 0, List.copyOf(things), List.of(), false, false);
        }
        RoadBook.Place p = book.places.get(stay.id);
        for (int i = 0; i < stay.items.size(); i++) {
            Item it = stay.items.get(i);
            RoadBook.Thing t = p.things().get(i);
            String why = touchable(i);
            String touch = t.den() ? plain.den(t.holds()) : plain.thing(stay.id, t.holds(), Math.max(1, t.need() - it.dug));
            things.add(new Thing(it.id, t.name(), t.where(), it.open, why == null, why, touch, Math.min(it.dug, t.need()), stay.id.equals("seam") ? t.need() : 0, 0));
        }
        return new Place(p.id(), p.name(), p.line(), p.ask(), p.meter(), stay.meter, p.at(), stay.swings, List.copyOf(things), List.copyOf(stay.foes),
                mayStrike(), stay.id.equals("ruin") && stay.up == null);
    }

    /** May this thing be touched now? Null, or why not. */
    private String touchable(int i) {
        Item it = stay.items.get(i);
        if (it.open) return "It is empty";
        if (stay.id.equals("seam") && stay.swings <= 0) return "No swing is left";
        if (stay.id.equals("camp") || stay.id.equals("seam")) return null;
        boolean ruin = stay.id.equals("ruin");                          // in all others one thing comes after the other
        if (ruin && stay.up == null) return "Choose a way up first";
        if (stay.meter >= book.places.get(stay.id).at()) return "It is gone";
        for (int j = 0; j < i; j++) if (!stay.items.get(j).open) return ruin ? "Climb what is below it first" : "One after the other";
        return null;
    }

    private boolean mayStrike() {
        return stay.foes != null && book.places.get(stay.id).strike() && (!stay.id.equals("ruin") || stay.items.get(stay.items.size() - 1).open);
    }

    public Scene event() {
        at(Step.EVENT);
        Events.Event e = events.event(event);
        List<Answer> out = new ArrayList<>();
        for (Events.Answer a : e.answers()) {
            String why = answerable(a);
            if (a.check() == null) {
                out.add(new Answer(a.text(), why == null, why, plain.answer(a, -1), List.of(), false, 0, false, List.of(), List.of(), -1));
                continue;
            }
            List<Integer> fits = new ArrayList<>(), up = standing();
            for (int s : up) if (Events.fits(party().get(s), a.check().fits())) fits.add(s);
            int best = roller(a.check());
            List<Integer> help = new ArrayList<>(up);
            help.remove((Integer) best);
            out.add(new Answer(a.text(), why == null, why, plain.answer(a, best), plain.more(a, best), true, a.check().dc(), a.check().opposed(), List.copyOf(fits), fits.contains(best) ? List.of() : List.copyOf(help), best));
        }
        return new Scene(e.id(), e.name(), e.speaker(), e.text(), List.copyOf(out));
    }

    /** EVENT: what an answer does if this hero rolls for it, and the second look at it. */
    public String does(int answer, int roller) {
        at(Step.EVENT);
        return plain.answer(events.event(event).answers().get(answer), roller);
    }

    public List<String> more(int answer, int roller) {
        at(Step.EVENT);
        return plain.more(events.event(event).answers().get(answer), roller);
    }

    /** A good roller: who fits, with the lowest crit face, the first of equals (the model's ev_roller). */
    public int roller(Events.Check c) {
        int best = -1;
        for (boolean fit : new boolean[]{true, false}) {
            for (int s : standing()) {
                if (fit && !Events.fits(party().get(s), c.fits())) continue;
                if (best < 0 || Dice.critFrom(k, party().get(s)) < Dice.critFrom(k, party().get(best))) best = s;
            }
            if (best >= 0) return best;
        }
        return best;
    }

    private String answerable(Events.Answer a) {
        for (Map<String, Integer> m : List.of(a.pay(), a.hold())) {
            for (Map.Entry<String, Integer> c : m.entrySet()) {
                if ((c.getKey().equals("gold") ? r.gold : run.supplies.food) < c.getValue()) return "It takes " + c.getValue() + " " + c.getKey();
            }
        }
        return null;
    }

    List<Integer> standing() {
        List<Integer> out = new ArrayList<>();
        for (int s = 0; s < party().size(); s++) if (party().get(s).hp > 0) out.add(s);
        return out;
    }

    public Night night() {
        at(Step.NIGHT);
        List<Sleeper> free = new ArrayList<>();
        for (int s : camp.free) {
            Unit u = party().get(s);
            free.add(new Sleeper(s, u.hp, Math.min(u.maxHp, u.hp + Stats.round(n("SLEEP") * (u.maxHp - u.hp))), u.flips + (int) n("SLEEP_FLIP"), plain.task(Task.SLEEP, s)));
        }
        List<Station> stations = new ArrayList<>();
        for (Map.Entry<String, String> e : book.stations.entrySet()) {
            Task t = Task.valueOf(e.getKey().toUpperCase(java.util.Locale.ROOT));
            List<Seat> seats = new ArrayList<>();
            String why = null;
            boolean any = false;
            for (int s : camp.free) {
                String not = can(s, t);
                any |= not == null;
                if (not != null) why = not;
                seats.add(new Seat(s, not == null, not, plain.task(t, s), t == Task.TRAIN ? List.copyOf(run.learnable(s)) : List.of()));
            }
            if (camp.free.isEmpty()) why = "Everyone has a task tonight";
            else if (t == Task.WATCH && base.watches()) why = LIGHT;
            else if (!camp.open.contains(t)) why = TAKEN;
            else if (t == Task.TRAIN) why = "Nobody holds a card that can grow yet";
            stations.add(new Station(t, e.getValue(), any, any ? null : why, plain.task(t), List.copyOf(seats)));
        }
        List<Good> goods = new ArrayList<>();
        for (Ware w : Ware.values()) goods.add(new Good(w, price(w), sells(w) == null, sells(w), plain.ware(w)));
        return new Night(List.copyOf(free), List.copyOf(stations), List.copyOf(camp.done), List.copyOf(goods), run.dice(), stop().stop().equals("boss"), FIRE);
    }

    private static final String TAKEN = "Another hero does this tonight", LIGHT = "The lighthouse keeps watch";

    /** May this hero take this task now? Null, or why not. */
    private String can(int seat, Task t) {
        if (!camp.free.contains(seat)) return "This hero is busy tonight";
        if (t == Task.SLEEP) return null;
        if (t == Task.WATCH && base.watches()) return LIGHT;
        if (!camp.open.contains(t)) return TAKEN;
        if (t == Task.COOK && run.supplies.food < 1) return "You have no food to cook";
        if (t == Task.TRAIN && run.learnable(seat).isEmpty()) return the(seat) + " holds no card that can grow yet";
        if (t == Task.TALK && camp.free.size() < 2) return "Nobody else is free to talk";
        return null;
    }

    /** Which question a PICK is; null at any other step. The stage's Road.picks(journey) asks it in the road's own cells. */
    public Pick pick() {
        if (step != Step.PICK) return null;
        if (lessons == 0 && run.lettingGo()) return Pick.SKILL;             // (hero by hero: first)
        if (run.evolving() != null || run.evolution() != null || run.offer() != null) return Pick.EVOLUTION;       // (evolving, growthOffer: GROWTH's)
        return lessons > 0 ? Pick.LESSON : run.growthOffer() != null || run.cardOffer() != null ? Pick.CARD : Pick.SKILL;
    }

    /** PICK: the seat of the hero whose question is open; -1: the band's own, a lesson. */
    public int asked() {
        at(Step.PICK);
        return switch (pick()) {
            case EVOLUTION -> run.evolving() != null ? run.evolving().seat() : run.evolution() != null ? run.evolution().seat() : party().indexOf(run.offer().member());
            case LESSON -> -1;
            case CARD -> run.growthOffer() != null ? run.growthOffer().seat() : run.cardOffer().seat();
            case SKILL -> party().indexOf(run.learning().member());
        };
    }

    /** (GROWTH) PICK: somebody was put first already ({@link #first}): the band is asked hero by hero. */
    public boolean byHero() {
        return step == Step.PICK && run.growth() != null && run.growth().whose() >= 0;
    }

    /** (GROWTH) What one hero still has to pick: so many forms, cards, and skills to let go. */
    public record Due(int forms, int cards, int skills) { }

    public Due due(int seat) {
        return step == Step.PICK ? run.due(seat) : new Due(0, 0, 0);
    }

    /** (GROWTH) PICK: the heroes who still have something to be asked, by their seats. */
    public List<Integer> waiting() {
        List<Integer> out = new ArrayList<>();
        if (step == Step.PICK) for (int s = 0; s < run.heroes.size(); s++) if (run.waits(s)) out.add(s);
        return out;
    }

    /**
     * PICK: the step the journey is at once everything is picked: NIGHT, a camp waits ahead; WALK, the road goes on; or where a journey read back stood
     * ({@link #owed}). Null while the stop just left still has to be put behind the band ({@link #first} does it before the first answer).
     */
    public Step after() {
        at(Step.PICK);
        return switch (then) {
            case PASSED -> null;
            case NIGHT -> Step.NIGHT;
            case HOME -> Step.HOME;
            case HERE -> here;
            case GATE, SIGHT -> Step.WALK;
        };
    }

    /** The choices of a LESSON. */
    public List<Lesson> lessons() {
        List<Lesson> out = new ArrayList<>();
        for (int s = 0; s < run.heroes.size(); s++) for (String c : run.learnable(s)) out.add(new Lesson(s, c, run.cards(s).get(c) + 1));
        return out;
    }

    public End end() {
        if (step != Step.OVER) throw new IllegalStateException("the journey is not over");
        List<String> lines = List.of(won ? "The last boss is down. The road is yours." : "The band has fallen for the last time.",
                at + " of " + stops() + " stops, " + (won ? "level " : "in " + book.lands.get(land() - 1).name() + ", level ") + run.level());
        return new End(won, at, fails, List.copyOf(lostAt), minutes, lines);
    }

    // ================================================================================= what a call tells

    private final List<String> lines = new ArrayList<>();
    private Die die;
    /** While a sentence that adds up what is taken stands for its finds too. */
    private boolean hush;

    /** The numbers a player sees, before and after a call. */
    private int[] visible() {
        List<Unit> p = party();
        int[] v = new int[8 + 4 * p.size()];
        int[] own = {r.gold, run.supplies.food, run.supplies.potions, r.redraws, run.dice(), run.level(), stay == null ? 0 : stay.meter, stay == null ? 0 : stay.swings};
        System.arraycopy(own, 0, v, 0, 8);
        for (int i = 0; i < p.size(); i++) {
            v[8 + 4 * i] = p.get(i).hp;
            v[9 + 4 * i] = p.get(i).flips;
            v[10 + 4 * i] = p.get(i).sides;
            v[11 + 4 * i] = p.get(i).uses;
        }
        return v;
    }

    private static final What[] OWN = {What.GOLD, What.FOOD, What.POTIONS, What.REDRAWS, What.DICE, What.LEVEL, What.METER, What.SWINGS};
    private static final What[] EACH = {What.HEALTH, What.FLIPS, What.SIDESTEPS, What.POWER};

    /** One call: what it does, then what it told. */
    private Told tell(Runnable call) {
        lines.clear();
        die = null;
        int[] was = visible();
        Stay here = stay;
        call.run();
        notes();
        did("purse", r.gold);
        int[] now = visible();
        List<Change> changes = new ArrayList<>();
        for (int i = 0; i < now.length; i++) {
            if (was[i] == now[i] || (i == 6 || i == 7) && (here == null || stay != here)) continue;    // a place's meter and swings: within one stay
            changes.add(i < 8 ? new Change(OWN[i], -1, was[i], now[i]) : new Change(EACH[(i - 8) % 4], (i - 8) / 4, was[i], now[i]));
        }
        return new Told(fit(lines), die, List.copyOf(changes));
    }

    /** The longest line a call gives back, in letters, and the most of them. */
    static final int LINE = 60, LINES = 7;

    /** As few lines as the words need: two neighbours that fit on one line become one, the shortest together first. */
    private static List<String> fit(List<String> all) {
        List<String> out = new ArrayList<>();
        for (String s : all) out.addAll(broken(s, LINE));
        while (out.size() > 1) {
            int at = 0;
            for (int i = 1; i + 1 < out.size(); i++) {
                if (out.get(i).length() + out.get(i + 1).length() < out.get(at).length() + out.get(at + 1).length()) at = i;
            }
            if (out.get(at).length() + 1 + out.get(at + 1).length() > LINE) break;
            out.set(at, out.get(at) + " " + out.remove(at + 1));
        }
        return List.copyOf(out);
    }

    /** How many noises were heard with this one, while there is one to spare. */
    private String noise() {
        int most = book.places.get(stay.id).at();
        return stay.meter + 1 < most ? " " + (stay.meter + 1) + " of " + most + " noises." : "";
    }

    /** On the end of the last line, where it still fits; else a line of its own. */
    private void tail(String s) {
        int last = lines.size() - 1;
        if (last >= 0 && lines.get(last).length() + 1 + s.length() <= LINE) lines.set(last, lines.get(last) + " " + s);
        else line(s);
    }

    private void line(String s) {
        lines.add(s);
    }

    private String the(int seat) {
        return "The " + party().get(seat).name;
    }

    // ================================================================================= what comes into sight

    /** The stop the band walks to comes into sight. */
    void sight() {
        String s = base.stop(at, stop().stop());                // (the lighthouse turns one fight of a land into something else)
        if (s.equals("scene")) {                // day 3's first: a place, or an event while one is left
            boolean place = rng.unit() < n("SCENE_PLACE");
            s = place || eventsLeft().isEmpty() ? "place" : "event";
        }
        sight = switch (s) {
            case "fight" -> sighted(pack(Kind.FIGHT, null, null, null, null));
            case "mini" -> sighted(pack(Kind.MINI, null, null, null, null));
            case "boss" -> sighted(pack(Kind.BOSS, null, null, null, null));
            case "place" -> new Sight(Kind.PLACE, whichPlace(), null);
            case "event" -> new Sight(Kind.EVENT, whichEvent(), null);
            case "trader", "shrine" -> new Sight(s.equals("trader") ? Kind.TRADER : Kind.SHRINE, null, null);
            case "elite" -> {                   // met on the road as behind a way
                WayIn w = wayIn(Kind.ELITE);
                yield sighted(pack(w.kind, w.foes, w.doing, w.pay, w.find));
            }
            default -> new Sight(Kind.FORK, null, null);
        };
        step = Step.WALK;
        if (log != null) {
            say(place(land(), stop().day(), stopOfDay()) + ", level " + run.level() + ": " + told(sight) + " | " + health() + " | " + pursed());
        }
    }

    private static Sight sighted(Pack p) {
        return new Sight(p.kind, null, p);
    }

    private String told(Sight s) {
        Pack p = s.pack();
        if (p == null) return s.kind().word + (s.id() == null ? "" : " " + s.id());
        StringBuilder b = new StringBuilder(p.kind.word).append(": ");
        for (int i = 0; i < p.foes.size(); i++) {
            Unit f = p.foes.get(i);
            b.append(i == 0 ? "" : ", ").append(f.name).append(f.affix == null ? "" : " (" + f.affix.word + ")").append(' ').append(f.maxHp);
        }
        return b.append(p.doing == null ? "" : ", " + p.doing).append(p.caught ? ", hidden" : "").append(p.unseen ? ", unseen" : "")
                .append(p.weak ? ", weak" : "").append(", weight ").append(two(weight(p.foes, party()))).toString();
    }

    /** A number with two decimals as the model prints it. */
    static String two(double x) {
        return new java.math.BigDecimal(x).setScale(2, java.math.RoundingMode.HALF_EVEN).toPlainString();
    }

    private String health() {
        StringBuilder b = new StringBuilder();
        for (Unit p : party()) b.append(b.length() == 0 ? "" : " ").append(p.name).append(' ').append(p.hp).append('/').append(p.maxHp);
        return b.toString();
    }

    private String pursed() {
        return "gold " + r.gold + " food " + run.supplies.food + " potions " + run.supplies.potions + " dice " + run.dice() + " redraws " + r.redraws
                + (k.grows() ? " looks " + run.growth().looks() : "");
    }

    /** (GROWTH) How often the band may still turn an offer of cards over ({@link #redraw}): this land's own look, then its torn pages. */
    public int looks() {
        return k.grows() ? run.growth().looks() + r.redraws : r.redraws;
    }

    /** How heavy a pack is for a band: the pack's health times its blows over the band's full health times its own. */
    public static double weight(List<Unit> foes, List<Unit> party) {
        double a = 0.0, b = 0.0, c = 0.0, d = 0.0;
        for (Unit f : foes) {
            a += f.maxHp;
            b += Math.max(f.power, f.magic);
        }
        for (Unit p : party) {
            c += p.maxHp;
            d += Math.max(p.power, p.magic) * p.out;
        }
        return (a * b) / (c * d);
    }

    private String doing() {
        double[] w = new double[book.doings.size()];
        for (int i = 0; i < w.length; i++) w[i] = book.doings.get(i).w();
        return book.doings.get(rng.pick(w, w.length)).id();
    }

    /** A pack on the road: its enemies, and what the words that waited and the road's dice do to it. */
    private Pack pack(Kind kind, List<Unit> foes, String doing, String pay, String find) {
        Stage st = stage();
        Pack p = new Pack();
        p.kind = kind;
        p.pay = pay;
        p.find = find;
        p.foes = foes != null ? foes : harder(Run.encounter(k, data, st, rng, scale, run.rooms));
        for (String name : r.join) p.foes.add(harder(Unit.enemy(k, data.enemy(name), st, k.NORMAL, false, scale)));
        for (int i = 0; i < r.elite; i++) Run.affix(k, p.foes, rng, 0);
        base.packMade(p.foes);
        boolean die = run.dungeon(st, p.foes);
        p.doing = doing == null && (kind == Kind.FIGHT || kind == Kind.ELITE) ? doing() : doing;
        // both words wait for the road's next pack: a mini-boss and a boss always stand in sight and see the band come
        boolean big = kind == Kind.MINI || kind == Kind.BOSS;
        p.unseen = r.unseen && !big;
        p.caught = (r.caught || die) && !p.unseen && !big;
        r.join.clear();
        r.elite = 0;
        if (!big) r.unseen = r.caught = false;
        boolean plain = kind == Kind.FIGHT;
        for (Unit f : p.foes) plain &= f.affix == null;
        p.weak = plain && weight(p.foes, party()) < n("SCATTER");
        return p;
    }

    /** One pick among the places met least often in this run, of those PLACES deals. */
    private String whichPlace() {
        int low = Integer.MAX_VALUE;
        List<String> dealt = new ArrayList<>(), pool = new ArrayList<>();
        for (RoadBook.Place p : book.places.values()) if (p.set() <= n("PLACES")) dealt.add(p.id());
        for (String p : dealt) low = Math.min(low, java.util.Collections.frequency(r.places, p));
        for (String p : dealt) if (java.util.Collections.frequency(r.places, p) == low) pool.add(p);
        return pool.get(rng.pick(pool.size()));
    }

    /** The events not yet met in this run, in the file's order. */
    public List<String> eventsLeft() {
        List<String> out = new ArrayList<>(events.all.keySet());
        out.removeAll(r.met);
        return out;
    }

    private String whichEvent() {
        List<String> left = eventsLeft();
        double[] w = new double[left.size()];
        for (int i = 0; i < w.length; i++) w[i] = recent.contains(left.get(i)) ? n("RECENT") : 1.0;
        return left.get(rng.pick(w, w.length));
    }

    private String find() {
        List<RoadBook.Find> all = List.copyOf(book.finds.values());
        double[] w = new double[all.size()];
        for (int i = 0; i < w.length; i++) w[i] = all.get(i).w();
        return all.get(rng.pick(w, w.length)).id();
    }

    // ================================================================================= arriving

    /** WALK: the band reaches a stop with no enemies. */
    public Told arrive() {
        at(Step.WALK);
        if (sight.pack() != null) throw new IllegalArgumentException("enemies stand there: how were they met?");
        return tell(() -> {
            minutes += n("T_WALK");
            if (r.chest != null) without();
            switch (sight.kind()) {
                case FORK -> deal();
                case PLACE -> enter(sight.id());
                case EVENT -> {
                    event = sight.id();
                    r.met.add(event);
                    minutes += n("T_EVENT");
                    step = Step.EVENT;
                }
                default -> {                    // a cart, a shrine: things to touch and no danger
                    stay = new Stay();
                    stay.id = sight.kind().word;
                    minutes += sight.kind() == Kind.TRADER ? n("T_CART") : n("T_SHRINE");
                    if (sight.kind() == Kind.TRADER) stocks();
                    step = Step.PLACE;
                }
            }
        });
    }

    /** WALK: the band reaches enemies: how it was met, and for AMBUSH the enemy struck and the seat whose blow it was (else -1). */
    public Told arrive(Met how, int foe, int seat) {
        at(Step.WALK);
        Pack p = sight.pack();
        if (p == null) throw new IllegalArgumentException("no enemies stand there");
        if (!may().contains(how)) throw new IllegalArgumentException("these cannot be met " + how);
        if (how == Met.AMBUSH && foe >= p.foes.size()) throw new IllegalArgumentException("no enemy " + foe);
        return tell(() -> {
            minutes += n("T_WALK");
            if (r.chest != null) without();
            if (how == Met.AMBUSH && p.weak) {
                int pay = Stats.round(n("SCATTER_PAY") * n("PAY_FIGHT"));
                r.gold += pay;
                say("  they scatter: gold +" + pay);
                line("They run, and leave " + pay + " gold.");
                payMore(p);
                picks(Then.PASSED);
                return;
            }
            meet(p, base.met(how), foe, seat);
        });
    }

    private void meet(Pack p, Met how, int foe, int seat) {
        met = p;
        this.how = how;
        struck = how == Met.AMBUSH ? foe : -1;
        striker = how == Met.AMBUSH ? seat : -1;
        step = Step.FIGHT;
        if (how == Met.AMBUSH) did("surprise", 1);
        if (how == Met.AMBUSH) line("You strike first." + (foe >= 0 ? " The " + p.foes.get(foe).name + " reels: its next roll is weak." : ""));
        else if (how == Met.SEEN) line("They see you. Everyone rolls for who goes first.");
        else if (p.kind == Kind.PLACE) line(stay.id.equals("ruin") ? "The patrol heard you, and strikes first." : stay.id.equals("stones") ? "The dead under the ring wake, and strike first." : "They are awake, and strike first.");
        else line(p.caught ? "They were lying in wait. They strike first." : "They saw you come, and strike first.");
    }

    // ================================================================================= a fight

    /** FIGHT: the fight, made with its enemies and how they were met; the world plays it. */
    public Fight fight(FightLog log) {
        at(Step.FIGHT);
        if (fight != null) throw new IllegalStateException("this fight is being played: hand it back with fought()");
        before = toJson();
        List<Opening.Start> start = new ArrayList<>(r.start);
        r.start.clear();
        List<Unit> p = party();
        if (r.sharp) for (int s : standing()) if (p.get(s).hero) start.add(new Opening.Start(Opening.What.EDGE, s, 0));
        flipsBefore = new int[p.size()];
        for (int s = 0; s < flipsBefore.length; s++) flipsBefore[s] = p.get(s).flips;
        if (r.pair != null) for (int s : r.pair) {      // the friend turns one of its dice: a flip that lasts this fight
            if (p.get(s).hp > 0) p.get(s).flips += (int) n("TALK");
            else flipsBefore[s] = -1;
        }
        start.addAll(base.starts());
        if (witness != null) log = FightLog.both(log, witness.fight());
        fight = new Fight(k, data, p, met.foes, rng, run.supplies, log, new Opening(how, struck, striker, List.copyOf(start)));
        return fight;
    }

    /** FIGHT: the fight is over: its pay, or the way back to the last fire, or the end. */
    public Told fought(Fight f) {
        if (f != fight || f == null || !f.over()) throw new IllegalStateException("not this journey's fight, or the fight is not over");
        return tell(() -> {
            fight = null;
            before = null;
            if (r.pair != null) for (int s : r.pair) if (flipsBefore[s] >= 0) party().get(s).flips = Math.min(party().get(s).flips, flipsBefore[s]);
            Fight.Result res = f.result;
            minutes += res.minutes(k);
            if (log != null) {
                say("  " + how.word + " -> " + (res.win ? "won" : "lost") + " in " + res.rounds + " rounds, turns " + res.partyActions + " and " + res.enemyActions
                        + ", repeats " + res.repeats + ", flips " + res.flips + ", downs " + res.downs + " | " + health());
            }
            if (witness != null) witness.fought(met.kind, f);
            Pack p = met;
            met = null;
            if (!res.win) {
                lost();
                return;
            }
            for (Unit u : p.foes) beaten.add(u.name);
            List<String> up = new ArrayList<>();
            for (Unit u : party()) {                // the fallen are helped up, and that is all
                if (u.hp > 0) continue;
                u.hp = base.getsUp(u);
                up.add("the " + u.name);
            }
            boolean big = p.kind == Kind.MINI || p.kind == Kind.BOSS;
            String meal = null;
            if (r.fed && p.kind != Kind.BOSS) {         // a boss leaves a feast: the meal keeps for the day after
                r.fed = r.again > 0;                    // (THINGS) a bell calls to the table once more
                if (r.fed) r.again--;
                meal = plain.mends(n("COOK"), standing());
                for (Unit u : party()) u.hp = Math.min(u.maxHp, u.hp + Stats.round(n("COOK") * u.maxHp));
                if (log != null) say("  the meal: " + health());
            }
            if (k.things() && at < stops() - 1) leavesChest(p, f);        // (the last boss leaves none: the run is won)
            boolean forms = big && (k.grows() ? at < stops() - 1 : k.CARDS != 0 && k.EVOLVE != 0);      // (GROWTH) none after the last boss: the run is won
            boolean card = firstForm() && p.kind == Kind.MINI && at < book.stops.size();      // its evolution came at the first night's fire: here is that level's card
            if (card) forms = false;
            run.teach(f, k.grows() ? forms : big);
            if (card) run.growth().firstCard(run.level());
            notes();
            if (forms) minutes += n("T_EVOLVE");
            int pay = (int) n(p.kind == Kind.ELITE ? "PAY_ELITE" : p.kind == Kind.MINI ? "PAY_MINI" : p.kind == Kind.BOSS ? "PAY_BOSS" : "PAY_FIGHT");
            r.gold += pay;
            say("  gold +" + pay);
            base.brings(p.kind, p.stuff + (r.chest != null && r.chest.stop == at ? r.chest.stars : 0));      // each star of a well fought fight is one piece more
            List<Word> gains = new ArrayList<>(List.of(Word.of("gold", pay)));
            if (p.pay != null) gains.add(Word.of(p.pay, (int) n("N_" + p.pay.toUpperCase(java.util.Locale.ROOT))));
            if (p.find != null) gains.add(Word.of("find", 0).drawn(p.find));
            if (big) gains.add(Word.of("food", (int) n(p.kind == Kind.MINI ? "FOOD_MINI" : "FOOD_BOSS")));
            gains.addAll(p.spoils);
            line(plain.takes("win", gains));
            if (!up.isEmpty()) line(Plain.capital(Plain.all(up)) + (up.size() == 1 ? " gets" : " get") + " up again.");
            if (meal != null) line("The meal: " + Character.toLowerCase(meal.charAt(0)) + meal.substring(1));
            hush = true;                    // its finds are in that sentence
            payMore(p);
            if (big) word(Word.of("food", (int) n(p.kind == Kind.MINI ? "FOOD_MINI" : "FOOD_BOSS")), -1, -1);
            for (Word w : p.spoils) word(w, -1, -1);
            hush = false;
            picks(Then.PASSED);
        });
    }

    // ================================================================================= (THINGS) the chest

    /**
     * What a won fight's chest holds beside its things, for whoever shows it: its gold, what a fork promised, a big one's food, its land's stuff for home
     * ({@link Carried}: a word timber, stone or crystal, last). (They are paid where they always were, {@link #fought}.)
     */
    private List<Word> pays(Pack p, int stars) {
        List<Word> out = new ArrayList<>(List.of(Word.of("gold", (int) n(p.kind == Kind.ELITE ? "PAY_ELITE" : p.kind == Kind.MINI ? "PAY_MINI" : p.kind == Kind.BOSS ? "PAY_BOSS" : "PAY_FIGHT"))));
        if (p.pay != null && !p.pay.equals("lesson")) out.add(Word.of(p.pay, (int) n("N_" + p.pay.toUpperCase(java.util.Locale.ROOT))));
        if (p.kind == Kind.MINI || p.kind == Kind.BOSS) out.add(Word.of("food", (int) n(p.kind == Kind.MINI ? "FOOD_MINI" : "FOOD_BOSS")));
        Word stuff = base.pays(p.kind, p.stuff + stars);
        if (stuff != null) out.add(stuff);
        return List.copyOf(out);
    }

    /** What chest these enemies guard, by the word the treasure's file has for it. */
    private static String chestOf(Pack p) {
        return p.kind == Kind.ELITE || p.kind == Kind.MINI || p.kind == Kind.BOSS ? p.kind.word : "fight";
    }

    /** (THINGS) The box that stands shut behind the enemies in sight, or in the fight in hand: wood, iron, gold; null: none does. */
    public String box() {
        Pack p = met != null ? met : sight == null ? null : sight.pack();
        return !k.things() || p == null || at >= stops() - 1 ? null : run.hoard().box(chestOf(p));
    }

    /** How well a fight was fought, 0 to 3: nobody fell; it was done in STAR_ROUNDS rounds (against a mini-boss or a boss STAR_BIG); one great hit. */
    private int stars(Pack p, Fight f) {
        double quick = n(p.kind == Kind.MINI || p.kind == Kind.BOSS ? "STAR_BIG" : "STAR_ROUNDS");
        boolean great = f.field() != null && f.field().tally.containsKey("great hit");      // a crit that killed, or two felled with one move
        return (f.result.downs == 0 ? 1 : 0) + (f.result.rounds <= quick ? 1 : 0) + (great ? 1 : 0);
    }

    /** A chest where the last enemy fell: three things over it ({@link Hoard#chest}), open until the band walks on or has taken what it may. */
    private void leavesChest(Pack p, Fight f) {
        String kind = chestOf(p);
        List<String> foes = new ArrayList<>(), left = new ArrayList<>();
        for (Unit u : p.foes) foes.add(u.name);
        r.left.forEach(left::addAll);
        Hoard h = run.hoard();
        List<Hoard.One> on = h.chest(kind, land(), foes, left, n("GREAT"), stock, base.chest(), rng);
        int stars = stars(p, f);
        r.chest = new Open(h.box(kind), at, h.take(kind), stars, pays(p, stars), on);
        if (log != null) say("  a chest (" + r.chest.box + ", stars " + r.chest.stars + "): " + told(on));
    }

    private String told(List<Hoard.One> on) {
        return on.stream().map(this::told).collect(java.util.stream.Collectors.joining(" | "));
    }

    private String told(Hoard.One x) {
        return (x.seat() < 0 ? "" : party().get(x.seat()).name + ": ") + x.called();
    }

    private Prize prize(Hoard.One x) {
        Unit u = party().get(Math.max(0, x.seat()));
        return new Prize(x.item(), x.seat(), x.great(), run.hoard().instead(x), data.treasure().say(k, x.item(), x.great(), u), data.treasure().more(k, x.item(), x.great(), u));
    }

    /** The chest that stands open where the last fight was won, and the things over it; null: none does. At any step until the band reaches the next stop. */
    public Chest chest() {
        return r.chest == null ? null : new Chest(r.chest.box, r.chest.stop, r.chest.take, r.chest.stars, r.chest.holds, r.chest.on.stream().map(this::prize).toList());
    }

    /**
     * One of {@link #chest}'s things is the band's; what it takes the place of becomes a little gold. Before, after or between the picks. Once the band has
     * taken what it may (one; of an elite's, two) the chest shuts over the others.
     */
    public Told takeThing(int i) {
        if (r.chest == null || i < 0 || i >= r.chest.on.size()) throw new IllegalArgumentException("no such thing here");
        if (fight != null) throw new IllegalStateException("a fight is in hand");
        return tell(() -> {
            Hoard.One x = r.chest.on.get(i);
            if (mark.chest != null) {               // the night's copy too, while it lies open there: a lost fight brings back what was taken
                run.alsoMarked(h -> {
                    if (h.put(x) != null) mark.gold += (int) n("OLD");
                });
                mark.taken(i);
            }
            Hoard.One old = run.hoard().put(x);
            if (old != null) r.gold += (int) n("OLD");
            r.taken(i);
            run.dressed();
            say("  takes " + told(x) + (old == null ? "" : " for " + old.item().id + ", gold +" + (int) n("OLD")));
            line(has(x) + sold(old));
        });
    }

    private String has(Hoard.One x) {
        return x.seat() >= 0 ? the(x.seat()) + " has the " + x.called() + "." : x.item().kind == Treasure.Kind.BOTTLE ? "The " + x.called() + " hangs on your belt." : "The band has the " + x.called() + ".";
    }

    private String sold(Hoard.One old) {
        return old == null ? "" : " " + (int) n("OLD") + " gold for the " + old.called() + ".";
    }

    /** The band leaves the rest, for a little gold for each thing it could still have taken. (Whoever walks on without a word has done so: {@link #arrive}.) */
    public Told goWithout() {
        if (r.chest == null) throw new IllegalStateException("no chest here");
        if (fight != null) throw new IllegalStateException("a fight is in hand");
        return tell(this::without);
    }

    private void without() {
        int gold = (int) n("UNTOUCHED") * Math.min(r.chest.take, r.chest.on.size());
        if (mark.chest != null) {
            mark.shuts();
            mark.gold += gold;
        }
        r.shuts();
        r.gold += gold;
        say("  leaves the chest: gold +" + gold);
        line("You leave the chest, and have " + gold + " gold for it.");
    }

    /** (THINGS) The weapons and charms, by name, that are in this journey's chests and at its traders' ({@link Treasure#stock}); null: every one of the game. Saved with it. */
    public void stock(java.util.Collection<String> in) {
        stock = in == null ? null : java.util.Collections.unmodifiableSet(new java.util.LinkedHashSet<>(in));
    }

    public Set<String> stock() {
        return stock;
    }

    /** The bottles on the belt, the red ones (potions) first. */
    public List<Treasure.Item> belt() {
        return k.things() ? run.hoard().belt() : List.of();
    }

    /** What the band has won in the lands' halls. */
    public List<Treasure.Item> relics() {
        return k.things() ? run.hoard().relics() : List.of();
    }

    /** What a hero wears: a weapon or a charm; null: nothing of the kind. */
    public Hoard.One wears(int seat, Treasure.Kind kind) {
        return k.things() ? run.hoard().worn(seat, kind) : null;
    }

    /** What a trader has here beside his wares: two that are worn, two bottles. */
    private void stocks() {
        if (!k.things()) return;
        r.stall = run.hoard().stall(stock, rng);
        if (log != null) say("  the trader has " + told(r.stall));
    }

    /** NIGHT, or at a cart: what the trader has beside his wares ({@link #buyThing}). */
    public List<Sale> stall() {
        List<Sale> out = new ArrayList<>();
        for (int i = 0; i < r.stall.size(); i++) out.add(new Sale(prize(r.stall.get(i)), costs(i), sellsThing(i) == null, sellsThing(i)));
        return List.copyOf(out);
    }

    private int costs(int i) {
        return cut(n(r.stall.get(i).item().kind == Treasure.Kind.BOTTLE ? "P_BOTTLE" : "P_THING"));
    }

    /** Can the band buy this thing of the stall's now? Null, or why not. */
    private String sellsThing(int i) {
        if (step != Step.NIGHT && !(step == Step.PLACE && stay.id.equals("trader")) || i < 0 || i >= r.stall.size()) return "No trader here";
        return r.gold < costs(i) ? "Not enough gold" : null;
    }

    /** NIGHT, or at a cart: a thing of the stall's; what it takes the place of goes for a little gold. */
    public Told buyThing(int i) {
        String why = sellsThing(i);
        if (why != null) throw new IllegalArgumentException(why);
        return tell(() -> {
            int cost = costs(i);
            Hoard.One x = r.stall.remove(i);
            r.gold -= cost;
            Hoard.One old = run.hoard().put(x);
            if (old != null) r.gold += (int) n("OLD");
            run.dressed();
            say("  buys " + told(x) + " for " + cost + (old == null ? "" : ", " + old.item().id + " goes for " + (int) n("OLD")));
            line(has(x) + sold(old));
        });
    }

    /** What was shown at the mouth: a fork's fight's one thing more, an elite's find and its lesson. */
    private void payMore(Pack p) {
        if (p.pay != null) {
            word(Word.of(p.pay, (int) n("N_" + p.pay.toUpperCase(java.util.Locale.ROOT))), -1, -1);
        }
        if (p.find != null) word(Word.of("find", 0).drawn(p.find), -1, -1);
        if (p.kind == Kind.ELITE && n("E_LESSON") > 0) word(Word.of("lesson", (int) n("E_LESSON")), -1, -1);
    }

    private void lost() {
        fails++;
        lostAt.add(stage().stage);
        if (fails >= allowed) {
            step = Step.OVER;
            line("The band falls. The run is over.");
            return;
        }
        // back at the last fire, its night to spend again; or at the land's gate, if none was lit since
        at = markAt;
        mark.shuts();                   // (THINGS) what lay open that evening is gone, for this waking and the next
        r = mark.copy(this);
        run.back();
        sight = null;
        stay = null;
        event = null;
        ways = null;
        lessons = 0;
        if (markNight) {
            say("  they wake at their last fire: " + place(land(), stop().day(), stopOfDay()));
            line("The band falls. You wake at your last fire.");
            again();
            camp();
        } else {
            say("  they wake where the land begins");
            line("The band falls. You wake where the land begins.");
            again();
            sight();
        }
    }

    /** After a loss: is the next one the last? */
    private void again() {
        if (lossesLeft() == 0) line("Lose once more, and the run is over.");
    }

    // ================================================================================= after a stop

    /** On, once every pick has its answer. */
    private void picks(Then t) {
        then = t;
        go();
    }

    private void go() {
        notes();                        // (GROWTH) what the last pick said, before what comes of it
        while (lessons > 0 && lessons().isEmpty()) {    // nobody holds a card with a next step any more
            lessons--;
            word(Word.of("potion", 1), -1, -1);
        }
        if (lessons > 0 || run.picking()) {
            step = Step.PICK;
            return;
        }
        run.inOrder();
        Then t = then;
        then = null;
        switch (t) {
            case PASSED -> passed();
            case NIGHT -> {
                mark(true);
                camp();
            }
            case GATE -> {
                mark(false);
                sight();
            }
            case HOME -> {
                step = Step.HOME;
                minutes += n("T_HOME");
                if (log != null) say("home before " + place(land(), stop().day(), stopOfDay()) + ", level " + run.level() + " | " + health() + " | " + pursed());
            }
            case SIGHT -> sight();
            case HERE -> {
                if (bigs(at) == bigs(markAt)) run.settled();
                step = here;
                here = null;
            }
        }
    }

    /**
     * (GROWTH) A journey begun without growth and read back with it (the server's switch): before it goes on where it stood, its heroes
     * choose the cards and the forms the road behind them would have given.
     */
    private void owed(List<String> notes) {
        // (a pick right after a stop: the stop is behind them, though the band has not left it; after the last boss nobody takes a form)
        run.owed(bigs(step == Step.PICK && then == Then.PASSED ? Math.min(at + 1, stops() - 1) : at), bigs(markAt));
        if (!run.picking() || step == Step.OVER) return;
        notes.add("they are asked for those of the road behind them first");
        if (step == Step.PICK) return;          // (what that pick led to comes after these)
        here = step;
        then = Then.HERE;
        step = Step.PICK;
    }

    /** (GROWTH) The step the band stands at: the one in hand, or the one it was read back at while {@link #owed} asks. */
    public Step stands() {
        return step == Step.PICK && then == Then.HERE ? here : step;
    }

    /** How many mini-bosses and bosses stand before this stop of the run. */
    private int bigs(int stop) {
        int n = 0;
        for (int i = 0; i < stop; i++) {
            String s = book.stops.get(i % book.stops.size()).stop();
            if (s.equals("mini") || s.equals("boss")) n++;
        }
        return n;
    }

    /** What a lost fight comes back to: this moment, the band with it. */
    private void mark(boolean night) {
        markAt = at;
        markNight = night;
        mark = r.copy(this);
        run.mark();
    }

    /** The stop is behind the band: the next one, a dusk, a feast and the next land, or the end. */
    private void passed() {
        RoadBook.Stop was = stop();
        if (was.stop().equals("boss")) did("land", 1);
        at++;
        sight = null;
        stay = null;
        event = null;
        ways = null;
        if (at >= stops()) {
            step = Step.OVER;
            won = true;
            line("The last boss is down. The run is won.");
        } else if (was.stop().equals("boss")) {     // its hall is the band's: a rest that costs nothing, then the next land's gate, or home
            base.land(n("HOME") > 0);
            back(n("FEAST"));
            run.dice(0);
            if (k.grows()) run.growth().land();
            if (log != null) say("  a feast: " + health());
            line("A feast: everyone is whole again, flips and all.");
            line(book.lands.get(land() - 1).gate());
            grow();
            picks(n("HOME") > 0 ? Then.HOME : Then.GATE);
        } else if (was.day() != stop().day() && !base.campGone(was.day())) {     // dusk
            double share = n(r.late ? "LATE" : "DUSK");
            int mend = 0;
            for (Unit u : party()) mend += Stats.round(share * (u.maxHp - u.hp));
            back(share);
            base.refills();
            line(FIRE);
            if (mend > 0) line((r.late ? "You are late, so it gives only " : "It gives ") + mend + " health back between you.");
            if (stop().stop().equals("boss")) line("At dawn you fight the boss.");
            r.late = r.fed = r.sharp = r.scouted = false;
            r.again = 0;
            r.pair = null;
            grow();
            picks(Then.NIGHT);
        } else {
            grow();
            picks(Then.SIGHT);
        }
    }

    /** Everyone mends this share of what it lacks; flips, sidesteps and powers are back; a Seer rolls the two dice she keeps. */
    private void back(double share) {
        for (Unit p : party()) {
            p.hp = Math.min(p.maxHp, p.hp + Stats.round(share * (p.maxHp - p.hp)));
            if (!base.keepsFlips()) p.flips = p.flipsMax;
            p.uses = p.usesMax;
            p.sides = p.sidesMax;
            p.gold.clear();             // (GROWTH) gold faces last from fire to fire at the most
        }
        for (int s = 0; s < party().size(); s++) if (party().get(s).style == UnitDef.Style.SEER) run.rollKept(s);
    }

    /** The level of the stop ahead; the flips a member holds, those over its most too, stay with it. */
    private void grow() {
        int level = base.level(stage().level);
        if (level == run.level()) return;
        int[] flips = new int[party().size()];
        for (int s = 0; s < flips.length; s++) flips[s] = party().get(s).flips;
        run.levelTo(level);
        for (int s = 0; s < flips.length; s++) party().get(s).flips = flips[s];
        minutes += k.MIN_LEVELUP;
        if (firstForm() && level == Picks.FIRST) {         // the first night's fire: a spell of each evolves
            run.growth().big();
            minutes += n("T_EVOLVE");
        }
        notes();
        tail("You reach level " + level + ".");
    }

    /** (GROWTH) Does the first night evolve a spell of each, and the first mini-boss leave the card of that level (RD.FIRST_FORM)? */
    private boolean firstForm() {
        return k.grows() && n("FIRST_FORM") > 0;
    }

    /** HOME: the band walks out again into the next land, with what it carried filled anew (null), or with another pack. */
    public Told setsOut(HomePack other) {
        at(Step.HOME);
        return tell(() -> {
            base.again(other);
            mark(false);
            sight();
        });
    }

    // ================================================================================= the picks

    /** PICK, a LESSON: this hero takes the next step of this card. */
    public Told learn(int seat, String card) {
        at(Step.PICK);
        if (pick() != Pick.LESSON || !run.learnable(seat).contains(card)) throw new IllegalArgumentException("no lesson in " + card + " for seat " + seat);
        return tell(() -> {
            lessons--;
            learned(seat, card);
            go();
        });
    }

    private void learned(int seat, String card) {
        run.step(seat, card);
        String rank = List.of("I", "II", "III").get(run.cards(seat).get(card) - 1);
        say("  " + party().get(seat).name + " learns " + card + " " + rank);
        line(the(seat) + " learns " + card + " " + rank + ".");
    }

    /** PICK, a CARD: the offer is dealt again, for a redraw. (GROWTH) The cards are turned over for others: the land's own look, then a torn page. */
    public Told redraw() {
        at(Step.PICK);
        if (k.grows()) {
            if (run.growthOffer() == null || looks() < 1) throw new IllegalStateException("no look again is left");
            return tell(() -> {
                if (run.growth().looks() < 1) {
                    r.redraws--;
                    run.growth().moreLooks(1);
                }
                run.lookAgain();
                go();
            });
        }
        if (run.cardOffer() == null || r.redraws < 1) throw new IllegalStateException("nothing to draw again");
        return tell(() -> {
            r.redraws--;
            say("  " + party().get(run.cardOffer().seat()).name + " draws again");
            run.redraw();
            notes();
            go();
        });
    }

    /** PICK: a question of the band's growth was answered on {@link #run()} (Road.picks does it): on when none is left. */
    public Told picked() {
        at(Step.PICK);
        return tell(this::go);
    }

    /**
     * (GROWTH) PICK, for a band that is asked hero by hero (on foot, look.json walk.picks): this hero's questions come before the others', all of them in a row,
     * and at any time another may be put first; cards dealt and not taken stay their hero's. So that they are all of them, the stop is behind the band before the
     * first answer: dusk falls, or the feast is eaten, and what the level ahead brings is due along with what the stop left (after the first mini-boss that card
     * and the next level's; after a boss a form and a card). A lesson, which is nobody's yet, comes before all this. Never said, everything is asked in seat order,
     * the stop's before the level's.
     */
    public Told first(int seat) {
        at(Step.PICK);
        if (!k.grows()) throw new IllegalStateException("hero by hero is growth's");
        return tell(() -> {
            if (lessons > 0) return;
            run.first(seat);
            if (then != Then.PASSED || at + 1 >= stops()) return;
            passed();
            if (step == Step.PICK) run.first(seat);             // (what the level brings is due now as well, and a form is asked of the hero as it stands now)
        });
    }

    // ================================================================================= the night

    private void camp() {
        step = Step.NIGHT;
        camp = new Camp();
        for (int s = 0; s < run.heroes.size(); s++) camp.free.add(s);
        minutes += n("T_NIGHT");
        if (log != null) say("night before " + place(land(), stop().day(), stopOfDay()) + ", level " + run.level() + " | " + health() + " | " + pursed());
        stocks();
    }

    /** NIGHT: a hero sleeps till dawn. */
    public Told sleep(int seat) {
        return send(seat, Task.SLEEP);
    }

    /** NIGHT: a hero takes COOK, SHARPEN, SCOUT or WATCH (SLEEP too). */
    public Told send(int seat, Task task) {
        if (task == Task.TRAIN || task == Task.TALK) throw new IllegalArgumentException("train(seat, card), talk(a, b)");
        return send(seat, task, -1, null);
    }

    /** NIGHT: a hero takes the next step of a card it holds. */
    public Told train(int seat, String card) {
        at(Step.NIGHT);
        if (!run.learnable(seat).contains(card)) throw new IllegalArgumentException(party().get(seat).name + " has no next step of " + card);
        return send(seat, Task.TRAIN, -1, card);
    }

    /** NIGHT: two heroes talk by the fire. */
    public Told talk(int a, int b) {
        at(Step.NIGHT);
        if (a == b || !camp.free.contains(b)) throw new IllegalArgumentException("nobody to talk with");
        return send(a, Task.TALK, b, null);
    }

    private Told send(int seat, Task task, int other, String card) {
        at(Step.NIGHT);
        String why = can(seat, task);
        if (why != null) throw new IllegalArgumentException(why);
        return tell(() -> sent(seat, task, other, card));
    }

    /** For the simulator's measurements: what a task does, for nobody's night and nobody's food. */
    void gift(int seat, Task task, int other, String card) {
        List<Integer> free = List.copyOf(camp.free);
        Set<Task> open = java.util.EnumSet.copyOf(camp.open);
        int food = run.supplies.food;
        sent(seat, task, other, card);
        camp.done.remove(camp.done.size() - 1);
        camp.free.clear();
        camp.free.addAll(free);
        camp.open.clear();
        camp.open.addAll(open);
        run.supplies.food = food;
    }

    private void sent(int seat, Task task, int other, String card) {
        Unit p = party().get(seat);
        camp.free.remove((Integer) seat);
        camp.open.remove(task);
        String more = "", what = null;
        if (task != Task.SLEEP && base.works()) {           // (Night Tea) whoever works sleeps as well
            for (int s : task == Task.TALK ? new int[]{seat, other} : new int[]{seat}) {
                Unit q = party().get(s);
                q.hp = Math.min(q.maxHp, q.hp + Stats.round(n("SLEEP") * (q.maxHp - q.hp)));
                q.flips += (int) n("SLEEP_FLIP");
            }
        }
        switch (task) {
            case SLEEP -> {
                int was = p.hp;
                p.hp = Math.min(p.maxHp, p.hp + Stats.round(n("SLEEP") * (p.maxHp - p.hp)));
                p.flips += (int) n("SLEEP_FLIP");
                what = p.hp > was ? " sleeps and gets " + (p.hp - was) + " health back." : " sleeps.";
                more = " (" + p.hp + "/" + p.maxHp + ", flips " + p.flips + ")";
            }
            case COOK -> {
                run.supplies.food--;
                r.fed = true;
                if (k.things()) r.again = run.hoard().meals();
                what = " cooks a meal for tomorrow's road.";
            }
            case TRAIN -> learned(seat, card);
            case SHARPEN -> {
                r.sharp = true;
                what = " sharpens every blade.";
            }
            case SCOUT -> {
                r.scouted = r.unseen = true;
                what = " goes ahead to look at tomorrow's road.";
            }
            case WATCH -> {
                camp.watched = true;
                what = " keeps watch, so the road gains no die.";
            }
            case TALK -> {
                camp.free.remove((Integer) other);
                r.pair = new int[]{Math.min(seat, other), Math.max(seat, other)};
                int bond = r.bonds.merge(r.pair[0] + "-" + r.pair[1], 1, Integer::sum);
                more = " with " + party().get(other).name + " (bond " + bond + ")";
                what = " and the " + party().get(other).name + " talk till late.";
            }
        }
        if (what != null) line(the(seat) + what);
        did("night " + task.word, 1);
        camp.done.add(new Done(seat, task, other, card));
        say("  " + p.name + ": " + task.word + more);
    }

    /** NIGHT: dawn; heroes still free have slept. */
    public Told dawn() {
        at(Step.NIGHT);
        return tell(() -> {
            for (int s : List.copyOf(camp.free)) sent(s, Task.SLEEP, -1, null);
            if (camp.done.stream().noneMatch(d -> d.task() == Task.SLEEP)) did("sleepless", 1);
            for (Unit p : party()) if (!p.hero) p.hp = Math.min(p.maxHp, p.hp + Stats.round(n("SLEEP") * (p.maxHp - p.hp)));
            boolean watched = camp.watched || base.watches();
            if (!watched) run.dice(run.dice() + (int) n("DIE"));
            line(watched ? "Dawn. Thanks to the watch the road gains no die." : "Dawn. " + Plain.dice((int) n("DIE")));
            camp = null;
            r.stall.clear();
            sight();
        });
    }

    // ================================================================================= the trader, the potions

    private static String wareName(Ware w) {
        return w == Ware.POTION ? "A potion" : w == Ware.FOOD ? "Food" : "A torn page";
    }

    /** What a ware costs here and now: the cart's are CART_CUT cheaper, and an event's word cuts one visit's prices. */
    public int price(Ware w) {
        return cut(n(w == Ware.POTION ? "P_POTION" : w == Ware.FOOD ? "P_FOOD" : "P_REDRAW"));
    }

    private int cut(double cost) {
        double cut = r.price;
        if (step == Step.PLACE) cut = 1.0 - (1.0 - cut) * (1.0 - n("CART_CUT"));
        return Stats.round(cost * (1.0 - cut));
    }

    /** How many potions more the band can carry: (THINGS) as many red bottles as the belt has room for. */
    public int room() {
        return k.things() ? run.hoard().room() : Math.max(0, k.POTIONS_MAX - run.supplies.potions);
    }

    /** The share an event's word takes off the next trader's prices; 0: none waits. */
    public double priceCut() {
        return r.price;
    }

    /** Can the band buy this now? Null, or why not. */
    public String sells(Ware w) {
        if (step != Step.NIGHT && !(step == Step.PLACE && stay.id.equals("trader"))) return "No trader here";
        if (r.gold < price(w)) return "Not enough gold";
        if (w == Ware.POTION && room() <= 0) return k.things() ? "Your belt is full" : "The pack is full";
        if (w == Ware.FOOD && run.supplies.food >= k.FOOD_MAX) return "The pack is full";
        return null;
    }

    /** NIGHT: a ware of the trader's (at his cart: touch). */
    public Told buy(Ware ware) {
        String why = sells(ware);
        if (why != null) throw new IllegalArgumentException(why);
        return tell(() -> bought(ware));
    }

    private void bought(Ware w) {
        int cost = price(w);
        r.gold -= cost;
        switch (w) {
            case POTION -> run.supplies.potions++;
            case FOOD -> run.supplies.food++;
            case REDRAW -> r.redraws++;
        }
        say("  buys a " + w.word + " for " + cost);
        did("bought", 1);
        line(wareName(w) + " for " + cost + " gold.");
    }

    /** Any time outside a fight: a member drinks a potion. */
    public Told drink(int seat) {
        Unit p = party().get(seat);
        if (fight != null || step == Step.OVER) throw new IllegalStateException("not now");
        if (run.supplies.potions <= 0 || p.hp <= 0) throw new IllegalArgumentException("nothing to drink");
        return tell(() -> {
            run.supplies.potions--;
            did("drunk", 1);
            int was = p.hp;
            p.hp = Math.min(p.maxHp, p.hp + Stats.round(k.POTION * p.maxHp));
            say("  " + p.name + " drinks (" + p.hp + "/" + p.maxHp + ")");
            line(the(seat) + " drinks a potion and gets " + (p.hp - was) + " health back.");
        });
    }

    // ================================================================================= a fork

    private static final Kind[] KINDS = {Kind.FIGHT, Kind.ELITE, Kind.PLACE, Kind.EVENT, Kind.TRADER, Kind.SHRINE};

    /** The ways of a fork: two or three (one more for a word), never two of a kind; everything behind each is drawn now. */
    private void deal() {
        int count = (int) n("WAYS" + land());
        if (r.ways > 0) {
            r.ways--;
            count++;
        }
        boolean noEvents = eventsLeft().isEmpty();
        ways = new ArrayList<>();
        List<Integer> left = new ArrayList<>();
        for (int i = 0; i < KINDS.length; i++) if (KINDS[i] != Kind.EVENT || !noEvents) left.add(i);
        boolean[] on = new boolean[KINDS.length];
        for (int c = Math.min(count, left.size()); c > 0; c--) {
            double[] w = new double[left.size()];
            for (int i = 0; i < w.length; i++) w[i] = n("D_" + KINDS[left.get(i)].name()) + n("PITY") * Math.max(0, r.pity[left.get(i)]);
            int kind = left.remove(rng.pick(w, w.length));
            on[kind] = true;
            ways.add(wayIn(KINDS[kind]));
        }
        for (int i = 0; i < on.length; i++) {
            if (on[i]) r.pity[i] = -1;
            else if (r.pity[i] >= 0) r.pity[i]++;
        }
        shown = r.scouted || r.shown > 0 || base.shown();       // a scout's or a tower's word: all that stands behind them
        if (r.shown > 0) r.shown--;
        minutes += n("T_FORK");
        step = Step.FORK;
        if (log != null) {
            StringBuilder b = new StringBuilder("  fork").append(shown ? " (all shown)" : "").append(": ");
            for (int i = 0; i < ways.size(); i++) b.append(i == 0 ? "" : " | ").append(told(ways.get(i)));
            say(b.toString());
        }
    }

    private WayIn wayIn(Kind kind) {
        WayIn w = new WayIn();
        w.kind = kind;
        switch (kind) {
            case FIGHT, ELITE -> {
                if (kind == Kind.FIGHT) {
                    List<String> pays = new ArrayList<>(book.pays.keySet());
                    if (lessons().isEmpty()) pays.remove("lesson");
                    double[] x = new double[pays.size()];
                    for (int i = 0; i < x.length; i++) x[i] = n("X_" + pays.get(i).toUpperCase(java.util.Locale.ROOT));
                    w.pay = pays.get(rng.pick(x, x.length));
                }
                w.foes = harder(Run.encounter(k, data, stage(), rng, scale, run.rooms));
                if (kind == Kind.ELITE) {
                    Run.affix(k, w.foes, rng, 0);
                    w.find = find();
                }
                base.packMade(w.foes);
                w.doing = doing();
            }
            case PLACE -> w.id = whichPlace();
            case EVENT -> w.id = whichEvent();
            default -> { }
        }
        return w;
    }

    private static String told(WayIn w) {
        if (w.foes == null) return w.kind.word + (w.id == null ? "" : " " + w.id);
        StringBuilder b = new StringBuilder(w.kind.word).append(" (").append(w.pay != null ? w.pay : w.find).append("): ");
        for (int i = 0; i < w.foes.size(); i++) {
            Unit f = w.foes.get(i);
            b.append(i == 0 ? "" : ", ").append(f.name).append(f.affix == null ? "" : " (" + f.affix.word + ")");
        }
        return b.append(", ").append(w.doing).toString();
    }

    /** FORK: the band goes into a way; what stands behind it is then in sight (WALK). */
    public Told take(int way) {
        at(Step.FORK);
        if (way < 0 || way >= ways.size()) throw new IllegalArgumentException("no way " + way);
        return tell(() -> {
            WayIn w = ways.get(way);
            sight = w.foes != null ? sighted(pack(w.kind, w.foes, w.doing, w.pay, w.find)) : new Sight(w.kind, w.id, null);
            ways = null;
            step = Step.WALK;
            if (log != null) say("  takes way " + (way + 1) + ": " + told(sight));
        });
    }

    // ================================================================================= a place

    /** A thing's words, each find drawn. */
    private List<Word> filled(List<Word> words) {
        List<Word> out = new ArrayList<>();
        for (Word w : words) out.add(w.d().equals("find") ? w.drawn(find()) : w);
        return List.copyOf(out);
    }

    private void enter(String id) {
        RoadBook.Place p = book.places.get(id);
        r.places.add(id);
        stay = new Stay();
        stay.id = id;
        stay.swings = p.swings();
        for (RoadBook.Thing t : p.things()) {
            Item it = new Item();
            it.id = t.id();
            it.holds = filled(t.holds());
            stay.items.add(it);
        }
        stay.box = filled(p.box());
        Stage st = stage();
        stay.foes = new ArrayList<>();
        int count = k.NORMAL_COUNT[Math.min(st.act, k.NORMAL_COUNT.length) - 1];
        for (int i = 0; i < count; i++) stay.foes.add(harder(Unit.enemy(k, data.enemy(p.foes().get(rng.pick(p.foes().size()))), st, k.NORMAL, false, scale)));
        base.packMade(stay.foes);
        minutes += n("T_PLACE");
        step = Step.PLACE;
        line(p.line());
        if (log != null) {
            StringBuilder b = new StringBuilder("  ").append(id).append(": ");
            for (int i = 0; i < stay.items.size(); i++) b.append(i == 0 ? "" : ", ").append(stay.items.get(i).id).append(' ').append(Word.told(stay.items.get(i).holds));
            b.append(" | ");
            for (int i = 0; i < stay.foes.size(); i++) b.append(i == 0 ? "" : ", ").append(stay.foes.get(i).name).append(' ').append(stay.foes.get(i).maxHp);
            say(b.toString());
        }
    }

    /** One noise more (the roof's answer, in the mine; a wrong note). True when it was the last one: they are up, and act first; or what was followed is gone, and the band may only go. */
    private boolean heard(String why) {
        RoadBook.Place p = book.places.get(stay.id);
        stay.meter++;
        say("    " + why + ": " + p.meter() + " " + stay.meter + " of " + p.at());
        if (stay.meter < p.at()) return false;
        if (!p.gone()) placeFight(Met.CAUGHT, -1, -1, List.of(), 0);
        return true;
    }

    /** PLACE, the ruin: the short broken way up, or the long one. */
    public Told wayUp(boolean longWay) {
        at(Step.PLACE);
        if (!stay.id.equals("ruin") || stay.up != null) throw new IllegalStateException("no way up to choose");
        return tell(() -> {
            stay.up = longWay;
            if (longWay) r.late = true;
            say("    the " + (longWay ? "long" : "short") + " way up");
            line(longWay ? "The long way is safe, but you reach tonight's fire late." : "The short way is quick. A fall costs " + plain.range(n("FALL")) + " health, and is heard.");
        });
    }

    /** PLACE: a careless step in the camp, a fall in the ruin: it is heard. A wrong note, the fox lost: the same word. */
    public Told slip(int seat) {
        at(Step.PLACE);
        if (stay.foes == null || stay.id.equals("seam")) throw new IllegalStateException("nobody listens here");
        return tell(() -> {
            boolean ruin = stay.id.equals("ruin");
            RoadBook.Place b = book.places.get(stay.id);
            if (stay.meter >= b.at()) throw new IllegalStateException("it is gone already");
            Unit p = party().get(seat);
            int was = p.hp;
            if (ruin) {
                p.hp = Math.max(1, p.hp - Stats.round(n("FALL") * p.maxHp));
                say("    " + p.name + " falls (" + p.hp + "/" + p.maxHp + ")");
            }
            line(switch (stay.id) {
                case "stones" -> stay.meter + 1 < b.at() ? "That was the wrong stone. One more wakes the dead." : "That was the wrong stone again.";
                case "fox" -> "The fox is out of sight, and its light is gone.";
                default -> the(seat) + (ruin ? " falls and loses " + (was - p.hp) + " health." : " steps on a branch.") + noise();
            });
            heard(b.slips());
        });
    }

    /** PLACE: a hero puts a hand on a thing. */
    public Told touch(String thing, int seat) {
        at(Step.PLACE);
        if (stay.id.equals("trader")) return buy(Ware.valueOf(thing.toUpperCase(java.util.Locale.ROOT)));
        if (stay.id.equals("shrine")) {
            if (stay.over || !List.of("kneel", "bowl").contains(thing)) throw new IllegalArgumentException("The shrine is silent");
            return tell(() -> shrine(thing));
        }
        int i = 0;
        while (i < stay.items.size() && !stay.items.get(i).id.equals(thing)) i++;
        if (i == stay.items.size()) throw new IllegalArgumentException("nothing here is called " + thing);
        String why = touchable(i);
        if (why != null) throw new IllegalArgumentException(why);
        int at = i;
        return tell(() -> touched(stay.items.get(at), book.places.get(stay.id), at, seat));
    }

    private void touched(Item it, RoadBook.Place p, int i, int seat) {
        Unit u = party().get(seat);
        switch (stay.id) {
            case "camp" -> {
                List<Integer> faces = new ArrayList<>(List.of(rng.d20()));
                if (p.light().contains(u.name)) faces.add(rng.d20());
                int kept = java.util.Collections.max(faces);
                say("    " + u.name + " opens " + it.id + ": rolls " + faces.stream().map(String::valueOf).collect(java.util.stream.Collectors.joining("/")));
                die = new Die(seat, List.copyOf(faces), kept, 0, 0, 0, kept < n("QUIET") ? "heard" : "quiet");
                opened(it);
                if (kept < n("QUIET")) {
                    line("The lid creaks." + noise());
                    heard("the lid");
                }
            }
            case "seam" -> {
                stay.swings--;
                int d = rng.d20();
                if (d <= n("ROOF")) {
                    say("    " + u.name + " strikes " + it.id + ": rolls " + d);
                    die = new Die(seat, List.of(d), d, 0, 0, 0, "roof");
                    if (!heard("the roof")) {
                        int was = u.hp;
                        u.hp = Math.max(1, u.hp - Stats.round(n("STONES") * u.maxHp));
                        line("Stones fall, and " + the(seat).replace("The ", "the ") + " loses " + (was - u.hp) + " health." + (stay.meter + 1 < p.at() ? "" : " Next time the dead wake."));
                        say("    stones on " + u.name + " (" + u.hp + "/" + u.maxHp + ")");
                    }
                    return;
                }
                it.dug += (p.strong().contains(u.name) ? 2 : 1) + (d >= n("RICH") ? 1 : 0);
                int need = p.things().get(i).need();
                say("    " + u.name + " strikes " + it.id + ": rolls " + d + ", " + Math.min(it.dug, need) + " of " + need);
                die = new Die(seat, List.of(d), d, 0, 0, 0, d >= n("RICH") ? "rich" : "good");
                if (it.dug >= need) opened(it);
                else line("The rock gives. " + stay.swings + (stay.swings == 1 ? " swing" : " swings") + " left.");
            }
            default -> {
                if (p.things().get(i).den()) {                          // somebody lives there, and is awake
                    say("    " + u.name + " goes into " + it.id);
                    placeFight(Met.SEEN, -1, -1, it.holds, base.find(stay.id, i));
                } else opened(it);
            }
        }
    }

    private void opened(Item it) {
        it.open = true;
        say("    " + it.id + ": " + Word.told(it.holds));
        base.finds(stay.id, stay.items.indexOf(it));
        did("thing", 1);
        if (stay.items.stream().allMatch(x -> x.open)) did("whole " + stay.id, 1);
        String takes = plain.takes("take", it.holds);
        if (takes != null) line(takes);
        hush = true;
        for (Word w : it.holds) {
            word(w, -1, -1);
            if (w.d().equals("view")) plain.does(List.of(w), -1, -1, true).forEach(this::line);
        }
        hush = false;
    }

    private void shrine(String thing) {
        stay.over = true;
        did(thing, 1);
        if (thing.equals("kneel")) {
            line(plain.kneel());
            word(new Word("heal", 0, n("SHRINE"), "each", null, List.of()), -1, -1);
        } else {
            word(Word.of("gold", (int) n("BOWL")), -1, -1);
            word(Word.of("dice", (int) n("BOWL_DIE")), -1, -1);
            line(plain.bowl());
        }
        if (log != null) say("  shrine: " + thing + " | " + health());
    }

    /** PLACE: out, with what was taken. */
    public Told leave() {
        at(Step.PLACE);
        return tell(() -> {
            if (stay.id.equals("trader")) {
                r.price = 0.0;
                r.stall.clear();
            }
            say("  leaves");
            picks(Then.PASSED);
        });
    }

    /** PLACE: the band strikes its enemies first. */
    public Told strike(int foe, int seat) {
        at(Step.PLACE);
        if (!mayStrike() || foe >= stay.foes.size()) throw new IllegalStateException("nobody to strike here");
        return tell(() -> placeFight(Met.AMBUSH, foe, seat, List.of(), 0));
    }

    /** A place's enemies, up or struck: a fight that pays as any, and opens what is left: the camp's chests, the box, what lies in a den. */
    private void placeFight(Met how, int foe, int seat, List<Word> den, int stuff) {
        Pack p = new Pack();
        p.kind = Kind.PLACE;
        p.foes = stay.foes;
        List<Word> spoils = new ArrayList<>();
        p.stuff = stuff;
        if (stay.id.equals("camp")) for (int i = 0; i < stay.items.size(); i++) if (!stay.items.get(i).open) {
            spoils.addAll(stay.items.get(i).holds);
            p.stuff += base.find(stay.id, i);
        }
        spoils.addAll(den);
        spoils.addAll(stay.box);
        p.spoils = List.copyOf(spoils);
        meet(p, base.met(how), foe, seat);
    }

    // ================================================================================= an event

    /** An answer as it was given: its event, its own id, and how its die went (null: it rolled none). For whoever stands there and hears it (foot/Folks). */
    public record Answered(String event, String answer, String degree) { }

    private Answered answered;

    /** The last answer of this sitting; null before the first. Not saved: it changes nothing. */
    public Answered answered() {
        return answered;
    }

    /** EVENT: an answer; for one that rolls, who rolls and who helps (-1: nobody). */
    public Told answer(int answer, int roller, int helper) {
        at(Step.EVENT);
        Events.Event e = events.event(event);
        if (answer < 0 || answer >= e.answers().size()) throw new IllegalArgumentException("no answer " + answer);
        Events.Answer a = e.answers().get(answer);
        String why = answerable(a);
        if (why != null) throw new IllegalArgumentException(why);
        Events.Check c = a.check();
        boolean two = c != null && Events.fits(party().get(roller), c.fits());
        if (c != null && helper >= 0 && (two || helper == roller || party().get(helper).hp <= 0)) throw new IllegalArgumentException("no help here");
        return tell(() -> {
            for (Map.Entry<String, Integer> x : a.pay().entrySet()) word(Word.of(x.getKey(), -x.getValue()), -1, -1);
            answered = new Answered(e.id(), a.id(), null);
            if (c == null) {
                say("  " + e.id() + ": " + a.id() + " -> " + Word.told(a.does()));
                plain.does(a.does(), -1, -1, true).forEach(this::line);
                for (Word w : a.does()) word(w, -1, -1);
                picks(Then.PASSED);
                return;
            }
            int their = c.opposed() ? rng.d20() : 0;
            List<Integer> faces = new ArrayList<>(List.of(rng.d20()));
            if (two) faces.add(rng.d20());
            int small = helper >= 0 ? rng.die((int) n("HELP")) : 0, need = c.opposed() ? their : c.dc() - k.BONUS, kept = java.util.Collections.max(faces);
            int deg = Dice.degree(k, kept, kept + small, need, false, Dice.critFrom(k, party().get(roller)));
            List<Word> words = a.outcomes().get(deg);
            answered = new Answered(e.id(), a.id(), Events.DEGREES.get(deg));
            did("answer " + Events.DEGREES.get(deg), 1);
            say("  " + e.id() + ": " + a.id() + ", " + party().get(roller).name + " rolls " + faces.stream().map(String::valueOf).collect(java.util.stream.Collectors.joining("/"))
                    + (helper >= 0 ? " +" + small + " (" + party().get(helper).name + ")" : "") + ", needs " + need + ": " + Events.DEGREES.get(deg) + " -> " + Word.told(words));
            die = new Die(roller, List.copyOf(faces), kept, k.BONUS, small, need + k.BONUS, Events.DEGREES.get(deg));
            line(List.of("It goes badly.", "It only just works.", "It works.", "It could not go better.").get(deg));
            plain.does(words, roller, deg <= Dice.GRAZE ? helper : -1, true).forEach(this::line);
            for (Word w : words) word(w, roller, deg <= Dice.GRAZE ? helper : -1);
            picks(Then.PASSED);
        });
    }

    // ================================================================================= the words

    /** One word, done. who: each (every standing member), or roller (and the helper, for a cost). */
    void word(Word w, int seat, int helper) {
        List<Integer> seats = new ArrayList<>();
        if ("each".equals(w.who())) seats = standing();
        else for (int s : new int[]{seat, w.cost() ? helper : -1}) if (s >= 0 && party().get(s).hp > 0) seats.add(s);
        Supplies sup = run.supplies;
        switch (w.d()) {
            case "gold" -> r.gold = Math.max(0, r.gold + w.n());
            case "food" -> sup.food = Math.max(0, Math.min(k.FOOD_MAX, sup.food + w.n()));
            case "potion" -> {
                int room = room(), more = w.n() - room;
                sup.potions += Math.min(room, w.n());
                if (k.things() && more > 0) {           // a belt that is full: the bottle is worth what any old thing is
                    int gold = (int) n("OLD") * more;
                    r.gold += gold;
                    say("    the belt is full: gold +" + gold);
                    line("Your belt is full: " + gold + " gold instead.");
                }
            }
            case "find" -> {
                RoadBook.Find f = book.finds.get(w.name() != null ? w.name() : find());
                say("    a find: " + f.id());
                if (!hush) line("You find " + plain.found(f.id()) + ".");
                for (Word x : f.does()) word(x, -1, -1);
            }
            case "view" -> {
                r.unseen = true;
                r.shown++;
            }
            case "heal" -> {
                for (int s : seats) {
                    Unit p = party().get(s);
                    p.hp = Math.min(p.maxHp, p.hp + Stats.round(w.share() * p.maxHp));
                }
            }
            case "hurt" -> {
                for (int s : seats) {
                    Unit p = party().get(s);
                    p.hp = Math.max(1, p.hp - Stats.round(w.share() * p.maxHp));
                }
            }
            case "flip" -> {
                for (int s : seats) if (party().get(s).hero) party().get(s).flips += w.n();
            }
            case "dice" -> run.dice(Math.max(0, run.dice() + w.n()));
            case "ways" -> r.ways += w.n();
            case "elite" -> r.elite++;
            case "caught" -> r.caught = true;
            case "unseen" -> r.unseen = true;
            case "late" -> r.late = true;
            case "join" -> r.join.add(w.name());
            case "mana", "edge", "status" -> {
                Opening.What what = w.d().equals("mana") ? Opening.What.MANA : w.d().equals("edge") ? Opening.What.EDGE
                        : "chill".equals(w.name()) ? Opening.What.CHILL : Opening.What.STAGGER;
                for (int s : seats) r.start.add(new Opening.Start(what, s, w.share()));
            }
            case "redraw" -> r.redraws += w.n();
            case "lesson" -> {
                if (lessons().isEmpty()) {          // nobody holds a card with a next step: a potion instead
                    word(Word.of("potion", 1), -1, -1);
                    line("Nobody holds a card that can grow yet: a potion instead.");
                } else {
                    lessons += w.n();
                }
            }
            case "price" -> r.price = Math.max(r.price, w.share());
            case "pay_or" -> {
                if (r.gold >= w.n()) {
                    r.gold -= w.n();
                    line("You lose " + w.n() + " gold.");
                } else {
                    line("You cannot pay.");
                    plain.does(w.orElse(), seat, helper, true).forEach(this::line);
                    for (Word x : w.orElse()) word(x, seat, helper);
                }
            }
            default -> throw new IllegalStateException("no word is " + w.d());
        }
    }

    // ================================================================================= a saved journey

    /** The shape of {@link #toJson()}. */
    public static final int SAVE_VERSION = 1;

    private static JsonArray wholes(int[] xs) {
        JsonArray a = new JsonArray();
        for (int x : xs) a.add(x);
        return a;
    }

    private static JsonArray strings(List<String> xs) {
        JsonArray a = new JsonArray();
        for (String x : xs) a.add(x);
        return a;
    }

    private static JsonArray foesJson(List<Unit> foes) {
        JsonArray a = new JsonArray();
        for (Unit f : foes) {
            JsonObject o = new JsonObject();
            o.addProperty("name", f.name);
            if (f.big) o.addProperty("big", true);
            if (f.affix != null) o.addProperty("affix", f.affix.word);
            a.add(o);
        }
        return a;
    }

    /** The journey's own factors on an enemy, as it is made: on its blows (FOE) and on its health (FOEHP); in a plain stop's fight the day's own on its health besides (FOEHP1D1 to FOEHP3D3). */
    private Unit harder(Unit u) {
        double f = factor("FOE"), h = factor("FOEHP");
        Stage st = stage();
        if (st.kind == Stage.Kind.NORMAL) h *= n("FOEHP" + st.act + "D" + stop().day());
        u.power *= f;
        u.magic *= f;
        if (h != 1.0) u.sturdier(h);
        base.angers(u);
        return u;
    }

    /** One for all enemies, their land's own beside it (FOE1, FOE2, FOE3), and what each of the band adds: a hero by its class (FOE_Tank ...), an ally of any kind the same. */
    private double factor(String key) {
        double more = 0.0;
        for (UnitDef h : run.heroes) more += n(key + "_" + h.name);
        return n(key) * n(key + stage().act) * (1.0 + more + run.allies.size() * n(key + "_ally"));
    }

    private List<Unit> harder(List<Unit> foes) {
        foes.forEach(this::harder);
        return foes;
    }

    /** Enemies made again as they were drawn at this stop: their kind's numbers, and an affix's health. */
    private List<Unit> foes(JsonObject o, List<String> notes) {
        List<Unit> out = new ArrayList<>();
        Stage st = stage();
        for (JsonObject x : RoadBook.objects(o, "foes")) {
            boolean big = Json.flag(x, "big", false);
            Unit f;
            try {
                f = harder(Unit.enemy(k, data.enemy(Json.str(x, "name", "")), st, !big ? k.NORMAL : st.kind == Stage.Kind.BOSS ? k.BOSS : k.MINIBOSS, big, scale));
            } catch (IllegalArgumentException e) {
                notes.add("the enemy \"" + Json.str(x, "name", "") + "\" is no longer in the game: it is gone from the road");
                continue;
            }
            String affix = Json.str(x, "affix", null);
            for (Unit.Affix a : Unit.Affix.values()) if (a.word.equals(affix)) f.affix = a;
            if (f.affix == Unit.Affix.ARMOURED) f.maxHp = f.hp = Stats.round(f.maxHp * k.ARMOURED);
            out.add(f);
        }
        return out;
    }

    private static JsonObject packJson(Pack p) {
        JsonObject o = new JsonObject();
        o.addProperty("kind", p.kind.name());
        o.add("foes", foesJson(p.foes));
        if (p.doing != null) o.addProperty("doing", p.doing);
        if (p.pay != null) o.addProperty("pay", p.pay);
        if (p.find != null) o.addProperty("find", p.find);
        o.addProperty("unseen", p.unseen);
        o.addProperty("caught", p.caught);
        o.addProperty("weak", p.weak);
        o.add("spoils", Word.json(p.spoils));
        if (p.stuff > 0) o.addProperty("stuff", p.stuff);
        return o;
    }

    private Pack pack(JsonObject o, List<String> notes) {
        Pack p = new Pack();
        p.kind = Kind.valueOf(Json.str(o, "kind", "FIGHT"));
        p.foes = foes(o, notes);
        p.doing = Json.str(o, "doing", null);
        p.pay = Json.str(o, "pay", null);
        p.find = Json.str(o, "find", null);
        p.unseen = Json.flag(o, "unseen", false);
        p.caught = Json.flag(o, "caught", false);
        p.weak = Json.flag(o, "weak", false);
        p.spoils = Word.list(o.getAsJsonArray("spoils"));
        p.stuff = Json.whole(o, "stuff", 0);
        return p;
    }

    /** The whole journey for a file, at any step; while a fight is played, the moment before its first roll. */
    public JsonObject toJson() {
        if (fight != null) return before.deepCopy();
        JsonObject o = new JsonObject();
        o.addProperty("v", SAVE_VERSION);
        o.add("run", run.toJson());
        o.add("recent", strings(new ArrayList<>(new java.util.TreeSet<>(recent))));
        o.addProperty("step", step.name());
        if (then != null) o.addProperty("then", then.name());
        if (here != null) o.addProperty("here", here.name());
        o.addProperty("at", at);
        o.addProperty("fails", fails);
        o.add("lostAt", wholes(lostAt.stream().mapToInt(Integer::intValue).toArray()));
        if (!beaten.isEmpty()) o.add("beaten", strings(new ArrayList<>(beaten)));
        if (stock != null) o.add("stock", strings(new ArrayList<>(stock)));
        o.addProperty("minutes", minutes);
        o.addProperty("won", won);
        o.addProperty("lessons", lessons);
        if (base.pack() != null) o.add("home", base.toJson());
        o.add("road", r.toJson());
        JsonObject m = new JsonObject();
        m.addProperty("at", markAt);
        m.addProperty("night", markNight);
        m.add("road", mark.toJson());
        o.add("mark", m);
        if (sight != null) {
            JsonObject s = new JsonObject();
            s.addProperty("kind", sight.kind().name());
            if (sight.id() != null) s.addProperty("id", sight.id());
            if (sight.pack() != null) s.add("pack", packJson(sight.pack()));
            o.add("sight", s);
        }
        if (ways != null) {
            JsonArray a = new JsonArray();
            for (WayIn w : ways) {
                JsonObject x = new JsonObject();
                x.addProperty("kind", w.kind.name());
                if (w.id != null) x.addProperty("id", w.id);
                if (w.pay != null) x.addProperty("pay", w.pay);
                if (w.find != null) x.addProperty("find", w.find);
                if (w.doing != null) x.addProperty("doing", w.doing);
                if (w.foes != null) x.add("foes", foesJson(w.foes));
                a.add(x);
            }
            o.add("ways", a);
            o.addProperty("shown", shown);
        }
        if (stay != null) {
            JsonObject s = new JsonObject();
            s.addProperty("id", stay.id);
            s.addProperty("meter", stay.meter);
            s.addProperty("swings", stay.swings);
            if (stay.up != null) s.addProperty("up", stay.up);
            s.addProperty("over", stay.over);
            JsonArray items = new JsonArray();
            for (Item it : stay.items) {
                JsonObject x = new JsonObject();
                x.addProperty("id", it.id);
                x.addProperty("open", it.open);
                x.addProperty("dug", it.dug);
                x.add("holds", Word.json(it.holds));
                items.add(x);
            }
            s.add("items", items);
            s.add("box", Word.json(stay.box));
            if (stay.foes != null) s.add("foes", foesJson(stay.foes));
            o.add("stay", s);
        }
        if (event != null) o.addProperty("event", event);
        if (camp != null) {
            JsonObject c = new JsonObject();
            c.add("free", wholes(camp.free.stream().mapToInt(Integer::intValue).toArray()));
            c.addProperty("watched", camp.watched);
            JsonArray done = new JsonArray();
            for (Done d : camp.done) {
                JsonObject x = new JsonObject();
                x.addProperty("seat", d.seat());
                x.addProperty("task", d.task().name());
                x.addProperty("other", d.other());
                if (d.card() != null) x.addProperty("card", d.card());
                done.add(x);
            }
            c.add("done", done);
            o.add("camp", c);
        }
        if (stands() == Step.FIGHT) {
            JsonObject f = packJson(met);
            f.addProperty("met", how.name());
            f.addProperty("struck", struck);
            f.addProperty("striker", striker);
            o.add("meeting", f);
        }
        return o;
    }

    /** A journey saved by {@link #toJson()}, going on draw for draw; what the game no longer knows is dropped and said in notes. */
    public static Journey fromJson(Rules k, RulesData data, JsonObject o, List<String> notes) {
        if (Json.whole(o, "v", 0) != SAVE_VERSION) throw new IllegalArgumentException("a journey saved in shape " + o.get("v") + ", not " + SAVE_VERSION);
        Journey j = new Journey(k, data, Run.fromJson(k, data, o.getAsJsonObject("run"), notes), new java.util.HashSet<>(RoadBook.strings(o, "recent")), null, null);
        if (Json.has(o, "home")) j.base.read(o.getAsJsonObject("home"));
        j.step = Step.valueOf(Json.str(o, "step", "WALK"));
        j.then = Json.has(o, "then") ? Then.valueOf(Json.str(o, "then", null)) : null;
        j.here = Json.has(o, "here") ? Step.valueOf(Json.str(o, "here", null)) : null;
        j.at = Json.whole(o, "at", 0);
        j.fails = Json.whole(o, "fails", 0);
        for (int s : Json.wholes(o.get("lostAt"), "lostAt")) j.lostAt.add(s);
        if (Json.has(o, "beaten")) j.beaten.addAll(RoadBook.strings(o, "beaten"));
        if (Json.has(o, "stock")) j.stock(RoadBook.strings(o, "stock"));
        j.minutes = Json.num(o, "minutes", 0);
        j.won = Json.flag(o, "won", false);
        j.lessons = Json.whole(o, "lessons", 0);
        j.r = Memory.read(o.getAsJsonObject("road"), j);
        JsonObject m = o.getAsJsonObject("mark");
        j.markAt = Json.whole(m, "at", 0);
        j.markNight = Json.flag(m, "night", false);
        j.mark = Memory.read(m.getAsJsonObject("road"), j);
        if (Json.has(o, "sight")) {
            JsonObject s = o.getAsJsonObject("sight");
            j.sight = new Sight(Kind.valueOf(Json.str(s, "kind", null)), Json.str(s, "id", null), Json.has(s, "pack") ? j.pack(s.getAsJsonObject("pack"), notes) : null);
        }
        if (Json.has(o, "ways")) {
            j.ways = new ArrayList<>();
            for (JsonObject x : RoadBook.objects(o, "ways")) {
                WayIn w = new WayIn();
                w.kind = Kind.valueOf(Json.str(x, "kind", null));
                w.id = Json.str(x, "id", null);
                w.pay = Json.str(x, "pay", null);
                w.find = Json.str(x, "find", null);
                w.doing = Json.str(x, "doing", null);
                if (Json.has(x, "foes")) w.foes = j.foes(x, notes);
                j.ways.add(w);
            }
            j.shown = Json.flag(o, "shown", false);
        }
        if (Json.has(o, "stay")) {
            JsonObject s = o.getAsJsonObject("stay");
            Stay st = j.stay = new Stay();
            st.id = Json.str(s, "id", null);
            st.meter = Json.whole(s, "meter", 0);
            st.swings = Json.whole(s, "swings", 0);
            st.up = Json.has(s, "up") ? (Boolean) Json.flag(s, "up", false) : null;
            st.over = Json.flag(s, "over", false);
            for (JsonObject x : RoadBook.objects(s, "items")) {
                Item it = new Item();
                it.id = Json.str(x, "id", null);
                it.open = Json.flag(x, "open", false);
                it.dug = Json.whole(x, "dug", 0);
                it.holds = Word.list(x.getAsJsonArray("holds"));
                st.items.add(it);
            }
            st.box = Word.list(s.getAsJsonArray("box"));
            if (Json.has(s, "foes")) st.foes = j.foes(s, notes);
        }
        j.event = Json.str(o, "event", null);
        if (Json.has(o, "camp")) {
            JsonObject c = o.getAsJsonObject("camp");
            j.camp = new Camp();
            for (int s : Json.wholes(c.get("free"), "free")) j.camp.free.add(s);
            j.camp.watched = Json.flag(c, "watched", false);
            for (JsonObject x : RoadBook.objects(c, "done")) {
                Done d = new Done(Json.whole(x, "seat", 0), Task.valueOf(Json.str(x, "task", null)), Json.whole(x, "other", -1), Json.str(x, "card", null));
                j.camp.done.add(d);
                j.camp.open.remove(d.task());
            }
        }
        if (Json.has(o, "meeting")) {
            JsonObject f = o.getAsJsonObject("meeting");
            j.met = j.pack(f, notes);
            j.how = Met.valueOf(Json.str(f, "met", "SEEN"));
            j.struck = Json.whole(f, "struck", -1);
            j.striker = Json.whole(f, "striker", -1);
        }
        // read back under other rules than it was saved under (GROWTH turned on or off): what is owed is asked, a question that is gone is not
        if (k.grows() && !Json.has(o.getAsJsonObject("run"), "growth")) j.owed(notes);
        if (j.step == Step.PICK && !j.run.picking()) j.go();
        return j;
    }

    // ================================================================================= a tester's tools

    /** A tester's tool, on a fresh journey: to a stop, the band grown to its level with its cards as drawn, everyone whole. */
    public Told jump(int land, int day, int stop) {
        return tell(() -> {
            jumped(land, day, stop);
            mark(false);
            sight();
        });
    }

    /** ... to the camp after a day (3: the last fire). */
    public Told jumpNight(int land, int day) {
        return tell(() -> {
            jumped(land, day + 1, 1);
            mark(true);
            camp();
        });
    }

    private void jumped(int land, int day, int stop) {
        if (at != 0 || step != Step.WALK || fight != null) throw new IllegalStateException("a jump is for a fresh journey");
        int to = -1, c = 0;
        for (int i = 0; i < book.stops.size() && to < 0; i++) if (book.stops.get(i).day() == day && ++c == stop) to = i;
        if (to < 0 || land < 1 || land > book.lands.size()) throw new IllegalArgumentException("no land " + land + " day " + day + " stop " + stop);
        int goal = (land - 1) * book.stops.size() + to;
        if (k.grows()) for (; at < goal; at++) {        // (GROWTH) the levels on the way, and the forms of the big ones passed, by lot
            run.levelTo(stage().level);
            byLot();
            if (stop().stop().equals("mini") || stop().stop().equals("boss")) run.growth().big();
            byLot();
            if (stop().stop().equals("boss")) run.growth().land();
        }
        at = goal;
        for (int lv = run.level() + 1; lv <= stage().level; lv++) {
            run.levelTo(lv);
            byLot();
            while (run.cardOffer() != null) run.pickCard(run.cardOffer().slots().indexOf(run.cardOffer().taken()));
            for (Run.Learn l = run.learning(); l != null; l = run.learning()) run.leave(l.member().def.letGo(l.member().kit, l.learned()));
        }
        for (Unit u : party()) u.rest();
        if (k.FOES != 0) for (dev.fragment.rpg.rules.foes.Foes.Room q : k.foes().rooms())      // as if all that may be met on the way had been
            if (q.land() < land || q.land() == land && (q.day().equals("boss") ? 4 : q.day().equals("mini") ? 2 : Integer.parseInt(q.day())) < day) beaten.addAll(q.foes());
        notes();
    }

    /** (GROWTH) A jump answers for the heroes: any form, any card; what their class lets go. */
    private void byLot() {
        while (run.evolving() != null) {
            var e = run.evolving();
            String spell = e.spells().get(run.rng.pick(e.spells().size()));
            run.takeForm(spell, e.forms().get(spell).get(run.rng.pick(e.forms().get(spell).size())));
        }
        while (run.growthOffer() != null) run.takeCard(run.rng.pick(run.growthOffer().cards().size()));
        if (k.grows()) for (Run.Learn l = run.learning(); l != null; l = run.learning()) run.leave(run.growth().wiseGone(l.member(), party().indexOf(l.member()), l.learned()));
    }
}
