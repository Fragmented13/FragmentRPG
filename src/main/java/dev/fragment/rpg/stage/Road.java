package dev.fragment.rpg.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.CardRun;
import dev.fragment.rpg.rules.Cards;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.rules.growth.Picks;
import dev.fragment.rpg.rules.points.Attribute;
import dev.fragment.rpg.rules.points.Points;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Locale;

/**
 * A run between its fights, as the party meets it on the screen (step 4 of the plan, Dec 12; the d20 tab, "The run:
 * doors, and rests with a price"): which question stands now (a door, a rest, the potions), the choices with the words a
 * cell and its card show, and what each does. It goes through the rules' own steps (Run: doors, enter, done, rest,
 * drink, walk), so a run played through it is the rules' run: RoadTest plays whole runs both ways, seed for seed. Every
 * number it shows is the rules' (Rules), never one of its own. No Hytale: the world draws it and passes the picks.
 *
 * <p>Steps: DOORS (two doors by their tells, or one way on where an act's mini-boss or boss stands), FIGHT (the world
 * plays the fight that {@link #enter} gives and hands it back to {@link #done}), REST after a win (a camp, a breather
 * or on), DRINKS (a potion for a member who is hurt, until the party walks on; passed by when there is no potion or
 * nobody is hurt), and OVER. An act's boss leaves a feast: its camp is taken at once. LEARN comes where a level does
 * (before the doors, or after a camp) when it brings a hero a skill past the bar's four: one cell a skill it may let
 * go, the new one last (Angel, Dec 12); then the doors, or the potions. STYLE comes where a style's deed was done
 * (after a won fight, before its rest or feast; after a camp, the Seer's): a cell for each style offered and "Not now"
 * last (Angel, Dec 13: the event asks, and "Not now" waits for the next deed).
 *
 * <p>With the cards (Rules.CARDS; the review of Dec 16, "Growth as data"): CARDS comes where a level does, before LEARN,
 * at each even level for each hero in seat order: its three cards as cells, the simulated player's pick raised by
 * nothing (the rules drew it; another cell takes that card instead). EVOLVE comes after a mini-boss or a boss, before
 * the rest: the evolution's card, then "Not now". Styles are not offered mid-run with the cards (Run.offer).
 *
 * <p>With growth's second version (Rules.GROWTH): CARDS is the hero's three cards and, while the band has one left, a look again;
 * EVOLVE is one question: the hero's spells, then the forms of the one picked; neither can be put off. The level comes once its last card is taken.
 *
 * <p>A journey (Rules.ROAD 2, {@link Journey}) asks its picks here too: {@link #picks}. LESSON is its own question: who
 * learns, then which of that hero's cards goes a step further.
 */
public final class Road implements Asks {
    public enum Step { DOORS, LEARN, STYLE, FIGHT, REST, DRINKS, OVER, CLASS, START, COMPANIONS, CARDS, EVOLVE, LESSON, POINT }

    /** The classes a hero played alone may be (CLASS), in the cells' order. */
    public static final List<String> CLASSES = List.of("Tank", "Warrior", "Mage", "Healer");
    /** (R3) The class behind its own key, offered last while the rules have it on (Rules.RANGER). */
    public static final String RANGER = "Ranger";

    /** (R6) The Skald, behind her own key, offered after the Ranger while the rules have it on (Rules.SKALD). */
    public static final String SKALD = "Skald";

    /**
     * The classes the CLASS question offers under these rules, in the cells' order: the four, the Ranger with RANGER on,
     * and (R6) the Skald with SKALD on (the sixth cell of the bar's nine when both are on).
     */
    public static List<String> classes(Rules k) {
        if (k.RANGER == 0 && k.SKALD == 0) return CLASSES;
        List<String> all = new ArrayList<>(CLASSES);
        if (k.RANGER != 0) all.add(RANGER);
        if (k.SKALD != 0) all.add(SKALD);
        return List.copyOf(all);
    }
    /** Who may walk with a hero played alone (COMPANIONS), in the cells' order. */
    public static final List<List<String>> COMPANIONS = List.of(List.of("Bear", "Wolf", "Owl"), List.of("Wolf", "Wolf", "Owl"),
            List.of("Bear", "Wolf", "Wolf"), List.of("Bear", "Bear", "Owl"));

    /** A choice's picture that is a skill's own, as the bar shows it: this, then the rules' name of the skill. */
    public static final String SKILL = "skill:";

    /**
     * One choice as a cell shows it (a picture by name, its name under it, a tag over its foot, open or veiled) and its
     * card (a title, a kind, up to four lines, what to do).
     */
    public record Choice(String picture, String name, String tag, boolean open, String title, String kind, List<Line> lines, String todo) { }

    /** A line of a card: a label and a value. */
    public record Line(String name, String value) { }

    /** The run; made again once the run's first question has its answers, if they change the party (Run's lists are its own). */
    private Run run;
    private final Rules k;
    /** The run's first question while it is asked (CLASS, START, COMPANIONS); null once it is answered, or never asked. */
    private Setup setup;
    /** The answers changed who is in the party (a class, the companions): the world lays the party out again. Read once. */
    private boolean recast;
    private Step step;
    /** The doors offered for the stage in hand (null: none, the way on to a mini-boss or a boss), and the one taken. */
    private Run.Door[] doors;
    private Run.Door taken = Run.Door.PLAIN;
    private final List<String> news = new ArrayList<>();
    /** The level the party had before the last step, to say a level-up once. */
    private int level;
    /** Where the road goes once every skill learned past the bar has had its answer: the potions (after a camp), or the doors. */
    private boolean drinksNext;
    /** Where the road goes once the styles offered have their answers: the potions (after a camp), or the rest (after a win). */
    private boolean styleAfterCamp;
    /** The journey whose picks this road asks ({@link #picks}); null for a run's own road. And the one hero it asks for them; -1: whoever's turn it is. */
    private Journey journey;
    private int only = -1;
    /** LESSON: the seat of the hero who will learn, once picked; -1 while that is asked. */
    private int learner = -1;
    /** (GROWTH) EVOLVE: the spell picked to take a form; null until one is: the first then ({@link #changing}). */
    private String spell;
    private Journey.Told told;

    public Road(Run run) {
        this.run = run;
        this.k = run.k;
        this.level = run.level();
        toDoors();
    }

    /**
     * The journey's PICK as the road asks it: a form, a lesson, a card or a skill to let go, each in this road's own cells and words
     * ({@link #choices}, {@link #pick}). When its last question is answered the journey has gone on (its step says where).
     */
    public static Road picks(Journey journey) {
        return picks(journey, -1);
    }

    /** ... of one hero alone, who was put first ({@link Journey#first}): this road is over when that hero has none left, though others still have. */
    public static Road picks(Journey journey, int seat) {
        if (journey.step() != Journey.Step.PICK) throw new IllegalStateException("the journey has nothing to pick at " + journey.step());
        Road r = new Road(journey.run(), Step.OVER);
        r.journey = journey;
        r.only = seat;
        r.level = r.run.level();
        r.asks();
        return r;
    }

    /** Of a journey's picks: what the last answer did, with the numbers it changed (its lines are in {@link #news} too); null before one. */
    public Journey.Told told() {
        return told;
    }

    /** Of a journey's picks: an answer is in, and the journey goes on, to its next question or past the last. */
    private void answered(Journey.Told t) {
        told = t;
        news.addAll(t.lines());
        asks();
    }

    /** Of a journey's picks: the question the journey stands at, said once; OVER when none is left (or none of the one hero's). */
    private void asks() {
        learner = -1;
        if (journey.step() != Journey.Step.PICK || only >= 0 && journey.asked() != only) {
            step = Step.OVER;
            return;
        }
        switch (journey.pick()) {
            case POINT -> toPlace();
            case EVOLUTION -> {
                CardRun.Evolved e = run.evolution();
                step = e != null || run.evolving() != null ? Step.EVOLVE : Step.STYLE;
                if (run.evolving() != null) mayEvolve();
                else if (e != null) news.add(canBecome(e));
                else news.add(run.offer().member().name + "'s deed is done: " + offered(run.offer()));
            }
            case LESSON -> {
                step = Step.LESSON;
                if (learners().size() == 1) learner = learners().get(0);
                news.add("A lesson: one hero takes a card a step further");
            }
            case CARD -> {
                step = Step.CARDS;
                news.add(run.growthOffer() != null ? reached(run.growthOffer().seat(), run.growthOffer().level()) : reached(run.cardOffer()));
            }
            case SKILL -> {
                step = Step.LEARN;
                news.add(tooMany(run.learning()));
            }
        }
    }

    private String canBecome(CardRun.Evolved e) {
        return run.party.get(e.seat()).name + "'s " + Cards.defaults().evo(e.evo()).base() + " can become " + e.evo();
    }

    /** (POINTS) A point is due: said, and asked. */
    private void toPlace() {
        int seat = run.placing(), left = run.growth().pointsLeft(seat);
        step = Step.POINT;
        news.add(run.party.get(seat).name + " has " + (left == 1 ? "a point" : left + " points") + " to place");
    }

    /** (GROWTH) A form is due: said, and asked from its first question on. */
    private void mayEvolve() {
        spell = null;
        news.add(run.party.get(run.evolving().seat()).name + " may change a spell for the rest of the run");
    }

    private String reached(CardRun.Offer o) {
        return reached(o.seat(), o.level());
    }

    private String reached(int seat, int lv) {
        return run.party.get(seat).name + " reached level " + lv + ": pick a card";
    }

    private String tooMany(Run.Learn l) {
        return l.member().name + " learns " + l.learned().name + ", and the bar holds " + k.CARRY + " skills: pick one to let go";
    }

    /** LESSON: the heroes who hold a card with a next step, in seat order; and one hero's cards. */
    private List<Integer> learners() {
        List<Integer> out = new ArrayList<>();
        for (Journey.Lesson l : journey.lessons()) if (!out.contains(l.seat())) out.add(l.seat());
        return out;
    }

    private List<Journey.Lesson> lessons(int seat) {
        return journey.lessons().stream().filter(l -> l.seat() == seat).toList();
    }

    /**
     * The run's first question, asked before its first door (Dec 16): for a hero played alone, its class (CLASS); for
     * each hero whose class has a style its player unlocked, as what it starts (START: the plain class, or an unlocked
     * style; one not unlocked yet shows its deed and cannot be taken); for a hero played alone, who walks with it
     * (COMPANIONS). The run given is made with the party the answers start from (one hero and three companions, or four
     * heroes); if the answers change who is in it, a new run is made with the same generator, which has drawn nothing
     * yet. A style taken starts as {@link Run#startIn}.
     */
    public static Road first(Run run, java.util.Set<UnitDef.Style> unlocked) {
        return first(run, unlocked, 2);
    }

    /**
     * The run's first question at a level (stage.json's firstQuestion, Dec 16): 0 never asked (the plain road); 1 only
     * START, for each hero with a style its player unlocked, so the party never changes; 2 all three (CLASS, START,
     * COMPANIONS) as {@link #first(Run, java.util.Set)}.
     */
    public static Road first(Run run, java.util.Set<UnitDef.Style> unlocked, int level) {
        if (level <= 0) return new Road(run);
        Road r = new Road(run, Step.CLASS);
        r.level = run.level();
        Setup s = new Setup();
        s.alone = run.heroes.size() == 1;
        for (UnitDef d : run.heroes) s.heroes.add(d.name);
        int pick = -1;
        if (s.alone) for (int i = 0; i < COMPANIONS.size(); i++) {
            List<String> names = new ArrayList<>();
            for (UnitDef d : run.allies) names.add(d.name);
            if (COMPANIONS.get(i).equals(names)) pick = i;
        }
        s.allies = Math.max(0, pick);
        s.styles = new UnitDef.Style[s.heroes.size()];
        if (unlocked != null) s.unlocked.addAll(unlocked);
        s.startOnly = level == 1;
        r.setup = s;
        if (s.alone && !s.startOnly) r.step = Step.CLASS;
        else r.startFrom(0);
        return r;
    }

    /** The answers to the run's first question so far. */
    private static final class Setup {
        boolean alone;
        final List<String> heroes = new ArrayList<>();
        int allies;
        UnitDef.Style[] styles;
        int seat;
        /** Only START is asked (firstQuestion 1): no class, no companions; the party stays as the run was made. */
        boolean startOnly;
        final java.util.Set<UnitDef.Style> unlocked = java.util.EnumSet.noneOf(UnitDef.Style.class);

        JsonObject toJson() {
            JsonObject o = new JsonObject();
            o.addProperty("alone", alone);
            JsonArray h = new JsonArray();
            for (String n : heroes) h.add(n);
            o.add("heroes", h);
            o.addProperty("allies", allies);
            JsonArray st = new JsonArray();
            for (UnitDef.Style x : styles) st.add(x == null ? "" : x.word);
            o.add("styles", st);
            o.addProperty("seat", seat);
            JsonArray u = new JsonArray();
            for (UnitDef.Style x : unlocked) u.add(x.word);
            o.add("unlocked", u);
            if (startOnly) o.addProperty("startOnly", true);
            return o;
        }

        static Setup fromJson(JsonObject o) {
            Setup s = new Setup();
            s.alone = o.get("alone").getAsBoolean();
            for (JsonElement e : o.getAsJsonArray("heroes")) s.heroes.add(e.getAsString());
            s.allies = o.get("allies").getAsInt();
            JsonArray st = o.getAsJsonArray("styles");
            s.styles = new UnitDef.Style[s.heroes.size()];
            for (int i = 0; i < st.size() && i < s.styles.length; i++) {
                String w = st.get(i).getAsString();
                s.styles[i] = w.isEmpty() ? null : UnitDef.Style.valueOf(w.toUpperCase(Locale.ROOT));
            }
            s.seat = o.get("seat").getAsInt();
            s.startOnly = o.has("startOnly") && o.get("startOnly").getAsBoolean();
            for (JsonElement e : o.getAsJsonArray("unlocked")) {
                for (UnitDef.Style x : UnitDef.Style.values()) if (x.word.equals(e.getAsString())) s.unlocked.add(x);
            }
            return s;
        }
    }

    /** True once, after the run's first question changed who is in the party: the world lays the party out again. */
    public boolean takeRecast() {
        boolean r = recast;
        recast = false;
        return r;
    }

    /** START for the first hero from this seat whose class has an unlocked style; else COMPANIONS, or the doors. */
    private void startFrom(int seat) {
        for (int i = seat; i < setup.heroes.size(); i++) {
            UnitDef d = run.data.hero(setup.heroes.get(i));
            for (UnitDef.Style st : d.styles) {
                if (setup.unlocked.contains(st)) {
                    setup.seat = i;
                    step = Step.START;
                    return;
                }
            }
        }
        if (setup.alone && !setup.startOnly && step != Step.COMPANIONS) {
            step = Step.COMPANIONS;
            return;
        }
        begin();
    }

    /** The answers are in: the run as they make it, each style taken started, then the first doors. */
    private void begin() {
        Setup s = setup;
        setup = null;
        List<UnitDef> heroes = new ArrayList<>(), allies = new ArrayList<>();
        for (String n : s.heroes) heroes.add(run.data.hero(n));
        if (s.alone && !s.startOnly) for (String n : COMPANIONS.get(s.allies)) allies.add(run.data.ally(n));
        else allies.addAll(run.allies);
        if (!heroes.equals(run.heroes) || !allies.equals(run.allies)) {
            run = new Run(k, run.data, heroes, allies, run.rng, run.failsAllowed);
            recast = true;
        }
        for (int i = 0; i < s.styles.length; i++) {
            if (s.styles[i] == null) continue;
            run.startIn(run.party.get(i), s.styles[i]);
            news.add(run.party.get(i).name + " starts the run as a " + s.styles[i].label);
        }
        level = run.level();
        toDoors();
    }

    /** A road read back from {@link #toJson()}: its run as saved, and the question it stood at. */
    private Road(Run run, Step step) {
        this.run = run;
        this.k = run.k;
        this.step = step;
    }

    /**
     * The road at a question (not in a fight), for a file: its run ({@link Run#toJson}) and the question. A road read
     * back with {@link #fromJson} asks the same question and goes on as this one would.
     */
    public JsonObject toJson() {
        if (journey != null) throw new IllegalStateException("a journey saves itself, its picks with it");
        if (step == Step.FIGHT) throw new IllegalStateException("a road is saved at a question, not in a fight");
        JsonObject o = new JsonObject();
        o.add("run", run.toJson());
        o.addProperty("step", step.name());
        if (doors != null) {
            JsonArray d = new JsonArray();
            for (Run.Door x : doors) d.add(x.name());
            o.add("doors", d);
        }
        o.addProperty("taken", taken.name());
        JsonArray n = new JsonArray();
        for (String line : news) n.add(line);
        o.add("news", n);
        o.addProperty("level", level);
        o.addProperty("drinksNext", drinksNext);
        o.addProperty("styleAfterCamp", styleAfterCamp);
        if (setup != null) o.add("setup", setup.toJson());
        return o;
    }

    /** A road saved by {@link #toJson()}. */
    public static Road fromJson(Rules k, RulesData data, JsonObject o) {
        return fromJson(k, data, o, new java.util.ArrayList<>());
    }

    /**
     * A road saved by {@link #toJson()}, its run in this or any older shape ({@link Run#fromJson(Rules, RulesData,
     * JsonObject, List)}); what the game no longer knows is dropped and said in {@code notes}.
     */
    public static Road fromJson(Rules k, RulesData data, JsonObject o, List<String> notes) {
        Road r = new Road(Run.fromJson(k, data, o.getAsJsonObject("run"), notes), Step.valueOf(o.get("step").getAsString()));
        if (o.has("doors")) {
            JsonArray d = o.getAsJsonArray("doors");
            r.doors = new Run.Door[d.size()];
            for (int i = 0; i < d.size(); i++) r.doors[i] = Run.door(d.get(i).getAsString(), notes);
        }
        r.taken = Run.door(o.get("taken").getAsString(), notes);
        for (JsonElement e : o.getAsJsonArray("news")) r.news.add(e.getAsString());
        r.level = o.get("level").getAsInt();
        r.drinksNext = o.get("drinksNext").getAsBoolean();
        r.styleAfterCamp = o.has("styleAfterCamp") && o.get("styleAfterCamp").getAsBoolean();
        if (o.has("setup")) r.setup = Setup.fromJson(o.getAsJsonObject("setup"));
        if (r.setup == null && (r.step == Step.CLASS || r.step == Step.START || r.step == Step.COMPANIONS)) {
            throw new IllegalArgumentException("a road saved at the run's first question with no answers");
        }
        // (GROWTH) turned off between a level's cards: the doors that waited for the last of them are drawn
        if (r.step == Step.CARDS && r.run.growth() == null && r.doors == null && !r.drinksNext) r.doors = r.run.doors();
        // a road saved at a card or an evolution the run no longer holds (a card gone from the game, the cards off): on
        if (r.step == Step.CARDS && r.run.cardOffer() == null && r.run.growthOffer() == null) r.cardsOr(r.drinksNext);
        if (r.step == Step.EVOLVE && r.run.evolution() == null && r.run.evolving() == null) r.evolveOr();
        return r;
    }

    /** The stage the road stands at, for a saved run's line ("stage 16"); the last one once the run is over. */
    public int stageNumber() {
        if (journey != null) return Math.min(journey.where().passed() + 1, journey.where().stops());
        dev.fragment.rpg.rules.Stage st = run.over() ? null : run.resting() ? run.ahead() : run.stage();
        return st == null ? run.stages.size() : st.stage;
    }

    public Run run() {
        return run;
    }

    public Step step() {
        return step;
    }

    /** The doors offered for the stage in hand (a copy), or null where the way on has none. */
    public Run.Door[] doors() {
        return step == Step.DOORS && doors != null ? doors.clone() : null;
    }

    /** The door taken into the fight in hand. */
    public Run.Door door() {
        return taken;
    }

    /** What the last steps did that the player should be told once (a level, a feast, a checkpoint, the end); then gone. */
    public List<String> news() {
        List<String> out = new ArrayList<>(news);
        news.clear();
        return out;
    }

    /** The stage the party is on its way to (or in), its words for the ribbon: "Stage 4 of 27". Null once the run is over. */
    public String where() {
        if (journey != null) return journey.where().line();
        dev.fragment.rpg.rules.Stage st = run.over() ? null : run.resting() ? run.ahead() : run.stage();
        if (st == null) return null;
        String kind = switch (st.kind) {
            case MINI -> " · mini-boss";
            case BOSS -> st.act == k.ACTS ? " · the last boss" : " · act " + st.act + "'s boss";
            default -> "";
        };
        return "Stage " + st.stage + " of " + k.ACTS * k.ACT_STAGES + kind;
    }

    /** What the step asks, for the ribbon's second line. */
    public String ask() {
        return switch (step) {
            case DOORS -> doors == null ? "Onward" : "Pick a door";
            case LEARN -> "Let one skill go";
            case CLASS -> "Pick your class";
            case START -> "Start as?";
            case COMPANIONS -> "Who walks with you?";
            case STYLE -> "Take a style?";
            case CARDS -> "Pick a card";
            case POINT -> "Which attribute?";
            case EVOLVE -> run.evolving() == null ? "Evolve?" : spell == null ? "What does it become?" : "What does " + changing(run.evolving()) + " become?";
            case REST -> "Rest?";
            case DRINKS -> "Potions";
            case FIGHT -> "Fight";
            case LESSON -> learner < 0 ? "Who learns?" : "Which card?";
            case OVER -> journey != null ? "Onward" : run.won() ? "The run is won" : "The run is over";
        };
    }

    /** What the party carries, for the card's foot: food, potions, the Dungeon's dice. */
    public String carried() {
        if (journey != null) return "Gold " + journey.purse().gold() + " · Food " + run.supplies.food + " · Potions " + run.supplies.potions + " · Dice " + run.dice();
        return "Food " + run.supplies.food + " · Potions " + run.supplies.potions + " · Dice " + run.dice();
    }

    /** Losses the run can still take before the next one ends it. */
    public int lossesLeft() {
        if (journey != null) return journey.lossesLeft();
        return Math.max(0, run.failsAllowed - run.fails() - 1);
    }

    // ================================================================================= the choices

    /** The choices of the step, in the order of their cells. */
    public List<Choice> choices() {
        List<Choice> out = new ArrayList<>();
        switch (step) {
            case DOORS -> {
                if (doors == null) out.add(onward());
                else for (Run.Door d : doors) out.add(door(d));
            }
            case REST -> {
                out.add(camp());
                out.add(breather());
                out.add(goOn());
            }
            case DRINKS -> {
                for (Unit p : drinkers()) out.add(drink(p));
                out.add(walkOn());
            }
            case LEARN -> {
                Run.Learn l = run.learning();
                for (Skill s : l.options()) out.add(letGo(l, s));
            }
            case STYLE -> {
                Run.Offer o = run.offer();
                for (UnitDef.Style st : o.styles()) out.add(style(o.member().name, st));
                out.add(notNow(o));
            }
            case CLASS -> {
                for (String n : classes(k)) out.add(heroClass(run.data.hero(n)));
            }
            case POINT -> {
                for (Attribute a : Attribute.values()) out.add(point(run.placing(), a));
            }
            case CARDS -> {
                Picks.Offer g = run.growthOffer();
                if (g != null) {
                    for (String id : g.cards()) out.add(card(g.seat(), id, run.cards(g.seat()).getOrDefault(id, 0) + 1, false));
                    if (looks() > 0) out.add(lookAgain());
                    return out;
                }
                CardRun.Offer o = run.cardOffer();
                for (String id : o.slots()) out.add(card(o, id));
                if (journey != null && journey.purse().redraws() > 0) out.add(again());
            }
            case LESSON -> {
                if (learner < 0) for (int s : learners()) out.add(who(s));
                else {
                    for (Journey.Lesson l : lessons(learner)) out.add(lesson(l));
                    if (learners().size() > 1) out.add(back());
                }
            }
            case EVOLVE -> {
                Picks.Evolving g = run.evolving();
                if (g != null) {
                    for (String s : g.spells()) out.add(changes(g, s));             // its spells first, then what the one picked can become
                    for (String f : g.forms().get(changing(g))) out.add(form(g.seat(), f));
                    return out;
                }
                CardRun.Evolved e = run.evolution();
                out.add(evolution(e));
                out.add(notYet(e));
            }
            case START -> {
                UnitDef d = run.data.hero(setup.heroes.get(setup.seat));
                out.add(plain(d));
                for (UnitDef.Style st : d.styles) out.add(startAs(d, st, setup.unlocked.contains(st)));
            }
            case COMPANIONS -> {
                for (List<String> c : COMPANIONS) out.add(companions(c));
            }
            default -> { }
        }
        return out;
    }

    /**
     * Takes choice i of the step. Null if it was taken, else why not. A door makes the step FIGHT ({@link #enter}); a
     * rest makes it DRINKS (or the next doors); a potion stays on DRINKS; walking on makes it the next doors.
     */
    public String pick(int i) {
        List<Choice> all = choices();
        if (i < 0 || i >= all.size()) return "Nothing to choose there";
        Choice c = all.get(i);
        if (!c.open()) return c.todo();
        switch (step) {
            case DOORS -> {
                taken = doors == null ? Run.Door.PLAIN : doors[i];
                step = Step.FIGHT;
            }
            case REST -> {
                Run.Rest r = i == 0 ? Run.Rest.CAMP : i == 1 ? Run.Rest.BREATHER : Run.Rest.ON;
                run.rest(r);
                if (r == Run.Rest.CAMP) news.add("The party camps: a food eaten, everyone whole again, flips and powers back"
                        + (run.dice() > 0 ? ". The Dungeon holds " + run.dice() + (run.dice() == 1 ? " die" : " dice") : ""));
                if (r == Run.Rest.BREATHER) news.add("A breather: some health back" + (k.BREATHER_RAISES != 0 ? ", the fallen up" : ""));
                rested();
            }
            case LEARN -> {
                Run.Learn l = run.learning();
                Skill gone = l.options().get(i);
                run.leave(gone);
                Unit u = l.member();
                news.add(gone == l.learned() ? u.name + " lets " + gone.name + " go: the bar stays as it was"
                        : u.name + " lets " + gone.name + " go: " + l.learned().name + " takes key " + (u.kit.indexOf(l.learned()) + 1));
                learnOr(drinksNext);
            }
            case STYLE -> {
                Run.Offer o = run.offer();
                UnitDef.Style st = i < o.styles().size() ? o.styles().get(i) : null;
                run.become(st);
                Unit u = o.member();
                List<Integer> kept = run.supplies.kept(run.party.indexOf(u));
                news.add(st != null ? u.name + " becomes a " + st.label + (st == UnitDef.Style.SEER && kept.size() >= 2
                        ? ": she rolls two dice and keeps them, " + kept.get(0) + " and " + kept.get(1) : "")
                        : u.name + ": not now. The next deed of either style asks again");
                styleOr();
            }
            case POINT -> {
                int seat = run.placing();
                Attribute a = Attribute.values()[i];
                run.growth().place(a);
                int n = run.growth().placed(seat).of(a);
                Points.Step s = Points.defaults().reached(a, n);
                news.add(run.party.get(seat).name + ": " + Points.defaults().name(a) + " " + n + (s == null ? "" : ". " + s.id() + "!"));
                if (journey != null) answered(journey.picked());
                else cardsOr(drinksNext);
            }
            case CARDS -> {
                Picks.Offer g = run.growthOffer();
                if (g != null) {
                    if (i == g.cards().size()) {
                        news.add("Three other cards for " + run.party.get(g.seat()).name);
                        if (journey != null) answered(journey.redraw());
                        else run.lookAgain();
                        return null;
                    }
                    run.takeCard(i);
                    String id = g.cards().get(i);
                    news.add(run.party.get(g.seat()).name + " takes " + id + (growth().card(id).knot() ? "" : " " + roman(run.cards(g.seat()).get(id))));
                    cardsOr(drinksNext);
                    return null;
                }
                CardRun.Offer o = run.cardOffer();
                if (i == o.slots().size()) {
                    answered(journey.redraw());
                    return null;
                }
                run.pickCard(i);
                String id = o.slots().get(i);
                news.add(run.party.get(o.seat()).name + " takes " + id + " " + roman(run.cards(o.seat()).get(id)));
                cardsOr(drinksNext);
            }
            case EVOLVE -> {
                Picks.Evolving g = run.evolving();
                if (g != null) {
                    int spells = g.spells().size();
                    if (i < spells) {
                        spell = g.spells().get(i);
                        return null;
                    }
                    String was = changing(g), form = g.forms().get(was).get(i - spells);
                    run.takeForm(was, form);
                    news.add(run.party.get(g.seat()).name + "'s " + was + " is " + form + " from now on");
                    evolveOr();
                    return null;
                }
                CardRun.Evolved e = run.evolution();
                Cards.Evo evo = Cards.defaults().evo(e.evo());
                run.evolve(i == 0);
                String who = run.party.get(e.seat()).name;
                news.add(i == 0 ? who + "'s " + evo.base() + " becomes " + evo.id()
                        : who + ": not now. " + evo.base() + " stays as it is, and asks again after the next mini-boss or boss");
                evolveOr();
            }
            case LESSON -> {
                if (learner < 0) {
                    learner = learners().get(i);
                    return null;
                }
                List<Journey.Lesson> steps = lessons(learner);
                if (i < steps.size()) answered(journey.learn(learner, steps.get(i).card()));
                else learner = -1;
            }
            case CLASS -> {
                setup.heroes.set(0, classes(k).get(i));
                news.add("You play the " + classes(k).get(i));
                startFrom(0);
            }
            case START -> {
                UnitDef d = run.data.hero(setup.heroes.get(setup.seat));
                setup.styles[setup.seat] = i == 0 ? null : d.styles.get(i - 1);
                startFrom(setup.seat + 1);
            }
            case COMPANIONS -> {
                setup.allies = i;
                news.add(String.join(", ", COMPANIONS.get(i)) + " walk with you");
                begin();
            }
            case DRINKS -> {
                List<Unit> d = drinkers();
                if (i < d.size()) {
                    run.drink(d.get(i));
                    if (run.supplies.potions <= 0 || drinkers().isEmpty()) walk();
                } else {
                    walk();
                }
            }
            default -> {
                return "Nothing to choose now";
            }
        }
        return null;
    }

    /**
     * Into the fight behind the door taken: the rules draw its enemies and make it; log is the world's listener. What
     * the door and the Dungeon did on the way in is said (a trap, a shrine, the dice spent here, an ambush).
     */
    public Fight enter(FightLog log) {
        if (step != Step.FIGHT) throw new IllegalStateException("no door has been taken");
        int[] was = new int[run.party.size()];
        for (int i = 0; i < was.length; i++) was[i] = run.party.get(i).hp;
        Fight f = run.enter(taken, log);
        boolean hurt = false;
        for (int i = 0; i < was.length; i++) hurt |= run.party.get(i).hp < was[i];
        if (taken == Run.Door.TRAP) {
            news.add(hurt ? "A trap: it caught the party, " + pct(k.TRAP_HURT) + " of each one's health gone"
                    : "A trap: the party saw it, and it caught the enemies instead");
        } else if (taken == Run.Door.SHRINE) {
            news.add("A shrine: +" + pct(k.SHRINE_HEAL) + " health to all who stand");
        }
        int spent = run.spent(), stronger = spent - (f.ambush ? 1 : 0);
        if (spent > 0) {
            String what = stronger <= 0 ? "" : stronger == 1 ? "an enemy grows stronger" : "enemies grow stronger";
            if (f.ambush) what += (what.isEmpty() ? "" : ", and ") + "an ambush: the enemies act first";
            news.add("The Dungeon spends " + (spent == 1 ? "a die" : spent + " dice") + " here: " + what);
        }
        return f;
    }

    /** The fight in hand is over: the rules take it back, and the road goes on (a rest, the checkpoint, or the end). */
    public void done(Fight f) {
        dev.fragment.rpg.rules.Stage st = run.stage();
        run.done(f);
        if (run.over()) {
            step = Step.OVER;
            news.add(run.won() ? "The run is won: the last boss is down" : "The run is lost at stage " + st.stage);
            return;
        }
        if (run.resting()) {
            evolveOr();
            return;
        }
        // lost with a loss left: back at the checkpoint, the party as it was there
        news.add("The fight is lost. Back to stage " + run.stage().stage + ", the last checkpoint");
        level = run.level();
        toDoors();
    }

    // ================================================================================= steps

    /**
     * STYLE while a hero is offered a style; else where the road was going: after a win, its rest (an act's boss's feast
     * at once); after a camp, the potions.
     */
    private void styleOr() {
        if (journey != null) {
            answered(journey.picked());
            return;
        }
        Run.Offer o = run.offer();
        if (o != null) {
            if (step != Step.STYLE) news.add(o.member().name + "'s deed is done: " + offered(o));
            step = Step.STYLE;
            return;
        }
        if (styleAfterCamp) {
            toDrinksNow();
            return;
        }
        if (run.feast()) {              // an act's boss leaves a feast: a camp that costs no food
            run.rest(Run.Rest.CAMP);
            news.add("A feast: the act's boss is down. Everyone is whole again, and the Dungeon's dice are gone");
            rested();
        } else {
            step = Step.REST;
        }
    }

    /** EVOLVE while an evolution waits for its answer (after a mini-boss or a boss); else the styles, then the rest. */
    private void evolveOr() {
        if (journey != null) {
            answered(journey.picked());
            return;
        }
        CardRun.Evolved e = run.evolution();
        if (run.evolving() != null) {
            mayEvolve();
            step = Step.EVOLVE;
            return;
        }
        if (e != null) {
            news.add(canBecome(e));
            step = Step.EVOLVE;
            return;
        }
        styleAfterCamp = false;
        styleOr();
    }

    /** CARDS while a hero is offered cards (a level reached); else the skills to let go, then the potions or the doors. */
    private void cardsOr(boolean drinks) {
        if (journey != null) {
            answered(journey.picked());
            return;
        }
        CardRun.Offer o = run.cardOffer();
        drinksNext = drinks;
        if (run.placing() >= 0) {
            toPlace();
            return;
        }
        if (run.growthOffer() != null) {
            if (step != Step.CARDS || !drinks) news.add(reached(run.growthOffer().seat(), run.growthOffer().level()));
            step = Step.CARDS;
            return;
        }
        if (run.growth() != null) {             // the last card is taken: the level is there, and the doors are drawn
            if (!drinks) doors = run.doors();
            levelled();
        }
        if (o != null) {
            if (step != Step.CARDS) news.add(reached(o));
            step = Step.CARDS;
            return;
        }
        learnOr(drinks);
    }

    private static String offered(Run.Offer o) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < o.styles().size(); i++) b.append(i == 0 ? "" : " or ").append("a ").append(o.styles().get(i).label);
        return b + " is open";
    }

    private void toDoors() {
        if (run.over()) {
            step = Step.OVER;
            return;
        }
        doors = run.doors();            // a party a level short of the stage grows here (Run.begin)
        levelled();
        cardsOr(false);
    }

    /** After a rest: a level a camp brought, then any skill it brought past the bar, then the potions. */
    private void rested() {
        levelled();
        cardsOr(true);
    }

    /** LEARN while a hero has a skill to let go; else the potions (after a rest) or the doors. */
    private void learnOr(boolean drinks) {
        if (journey != null) {
            answered(journey.picked());
            return;
        }
        Run.Learn l = run.learning();
        if (l != null) {
            if (step != Step.LEARN || drinksNext != drinks) news.add(tooMany(l));
            else news.add(l.member().name + " learns " + l.learned().name + ": pick one to let go");
            drinksNext = drinks;
            step = Step.LEARN;
            return;
        }
        if (drinks) toDrinks();
        else step = Step.DOORS;
    }

    /** After a camp: any style it opened first (the Seer's deed), then the potions. */
    private void toDrinks() {
        if (run.offer() != null) {
            styleAfterCamp = true;
            styleOr();
            return;
        }
        toDrinksNow();
    }

    private void toDrinksNow() {
        if (run.supplies.potions <= 0 || drinkers().isEmpty()) {
            walk();
            return;
        }
        step = Step.DRINKS;
    }

    private void walk() {
        dev.fragment.rpg.rules.Stage won = run.ahead() == null ? null : run.stages.get(run.ahead().stage - 2);
        run.walk();
        if (won != null && won.kind != dev.fragment.rpg.rules.Stage.Kind.NORMAL) news.add("A checkpoint: a lost fight brings the party back here");
        toDoors();
    }

    private void levelled() {
        if (run.level() > level) news.add("Level " + run.level() + ": the party grows");
        level = run.level();
    }

    /** The members a potion can help, in the party's order: standing and hurt. */
    private List<Unit> drinkers() {
        List<Unit> out = new ArrayList<>();
        for (Unit p : run.party) if (p.hp > 0 && p.hp < p.maxHp) out.add(p);
        return out;
    }

    // ================================================================================= the words

    private static String pct(double share) {
        return Math.round(share * 100) + "%";
    }

    private static String word(Enum<?> e) {
        String w = e.name().toLowerCase(Locale.ROOT);
        return Character.toUpperCase(w.charAt(0)) + w.substring(1);
    }

    private Choice door(Run.Door d) {
        List<Line> lines = new ArrayList<>();
        String title;
        switch (d) {
            case ELITE -> {
                title = "An elite";
                lines.add(new Line("Behind it", "a fight with an elite"));
                lines.add(new Line("Elite", "one enemy carries an affix"));
                lines.add(new Line("Won", "+" + k.FOOD_ELITE + " food"));
            }
            case TREASURE -> {
                title = "A treasure";
                lines.add(new Line("Behind it", "a fight, and a treasure"));
                lines.add(new Line("Won", "+1 potion (" + k.POTIONS_MAX + " at most)"));
            }
            case TRAP -> {
                title = "A trap";
                lines.add(new Line("Behind it", "a trap, then the fight"));
                lines.add(new Line("Trap", "d20 + " + k.BONUS + " against " + k.TRAP_DC));
                lines.add(new Line("Under it", "the party loses " + pct(k.TRAP_HURT) + " of its health"));
                lines.add(new Line("Else", "the enemies do"));
            }
            case SHRINE -> {
                title = "A shrine";
                lines.add(new Line("Behind it", "a shrine, then the fight"));
                lines.add(new Line("Shrine", "+" + pct(k.SHRINE_HEAL) + " health to all who stand"));
            }
            default -> {
                title = "A plain door";
                lines.add(new Line("Behind it", "a fight of this stage"));
            }
        }
        lines.add(new Line("Level", Integer.toString(run.level())));
        return new Choice("door-" + d.word, word(d), null, true, title, "Door", lines, "Click anywhere to go in");
    }

    /** A skill the hero may let go: one it carries (its key on the bar), or the one just learned. */
    private Choice letGo(Run.Learn l, Skill s) {
        Unit u = l.member();
        boolean learned = s == l.learned();
        int key = u.kit.indexOf(s) + 1;
        List<Line> lines = new ArrayList<>();
        if (learned) {
            lines.add(new Line("Let go", s.name + ", just learned"));
            lines.add(new Line("The bar", "stays as it is"));
        } else {
            lines.add(new Line("Let go", s.name + ", on key " + key));
            lines.add(new Line("Instead", l.learned().name + ", on key " + key));
        }
        lines.add(new Line("Mana", s.cost == 0 ? "free" : Integer.toString(s.cost)));
        lines.add(new Line("Gone", "for this run"));
        return new Choice(SKILL + s.name, s.name, learned ? "new" : null, true, "Let " + s.name + " go", u.name, lines,
                "Click anywhere to let it go");
    }

    /**
     * A style the hero may take: the class's other style is not given up (one a run), and the rule it brings, in the
     * rules' own numbers. Its picture, until the art pass, is a skill's of its class that reads as the style.
     */
    private Choice style(String who, UnitDef.Style st) {
        List<Line> lines = new ArrayList<>();
        String picture;
        switch (st) {
            case FIRE -> {
                picture = SKILL + "Fireball";
                lines.add(new Line("Her die", k.FIRE_FROM + " to " + k.FIRE_TO + " on a spell also burns"));
                lines.add(new Line("A kill", "a burning foe passes its burn on"));
            }
            case ICE -> {
                picture = SKILL + "Frost Bolt";
                lines.add(new Line("Her die", k.ICE_FROM + " to " + k.ICE_TO + " on a spell also chills"));
                lines.add(new Line("Chilled", "a foe keeps the lower of two dice"));
                lines.add(new Line("Frozen", "its die of " + k.ICE_LOSE + " or less loses its action"));
            }
            case BERSERKER -> {
                picture = SKILL + "Heavy Blow";
                lines.add(new Line("His rolls", "two dice, the higher"));
                lines.add(new Line("Under " + pct(k.BERSERK_AT), "his blows do " + pct(k.BERSERK - 1) + " more"));
                lines.add(new Line("And", "whoever strikes him rolls two dice too"));
            }
            case CRUSADER -> {
                picture = SKILL + "Smite";
                lines.add(new Line("Smite", "once a fight a hit does " + pct(k.SMITE) + " more, as light"));
                lines.add(new Line("Beside him", "allies in his rank: +" + k.CRUSADE_COVER + " Armour"));
            }
            case DAWN -> {
                picture = SKILL + "Mend";
                lines.add(new Line("A mend", "her next Smite rolls two dice, the higher"));
                lines.add(new Line("Vigil too", "its mend counts"));
            }
            case SEER -> {
                picture = SKILL + "Ward";
                lines.add(new Line("At a camp", "she rolls two d20 and keeps them"));
                lines.add(new Line(k.SEER_LOW + " or less", "goes on the worst blow a foe shows"));
                lines.add(new Line(k.SEER_HIGH + " or more", "is her own next roll"));
            }
            case WARDEN -> {
                picture = SKILL + "Taunt";
                lines.add(new Line("Step In", "covers an ally in either rank"));
            }
            default -> {
                picture = SKILL + "Bulwark";
                lines.add(new Line("Each hit", "on him: +" + k.JUG_ARMOUR + " Armour this fight"));
                lines.add(new Line("At most", (k.JUG_MAX * k.JUG_ARMOUR) + " Armour"));
            }
        }
        lines.add(new Line("Kept", "for the rest of the run"));
        return new Choice(picture, st.label, null, true, "Become a " + st.label, who, lines.subList(0, Math.min(4, lines.size())),
                "Click anywhere to take it");
    }

    // ---- the cards

    /** A card's rank in the cards' own numerals. */
    public static String roman(int rank) {
        return List.of("I", "II", "III", "IV", "V").get(Math.max(1, Math.min(5, rank)) - 1);
    }

    /** The widest a card line's value is cut to (the card's value label, 300 px of the game's 15 pt font). */
    public static final int CARD_TEXT = 40;

    /** A card's or an evolution's text as card lines: the first under a label, the rest under none, n at most. */
    public static List<Line> wrap(String label, String text, int n) {
        List<Line> out = new ArrayList<>();
        StringBuilder b = new StringBuilder();
        for (String w : text.split(" ")) {
            if (b.length() > 0 && b.length() + 1 + w.length() > CARD_TEXT) {
                out.add(new Line(out.isEmpty() ? label : "", b.toString()));
                b.setLength(0);
            }
            b.append(b.length() == 0 ? "" : " ").append(w);
        }
        if (b.length() > 0) out.add(new Line(out.isEmpty() ? label : "", b.toString()));
        if (out.size() > n) throw new IllegalArgumentException("a card's text takes more than " + n + " lines: " + text);
        return out;
    }

    /** A card's picture (Dec 16): a card that changes one skill alone shows that skill's; any other, its tag's. */
    private Choice card(CardRun.Offer o, String id) {
        Cards.Card c = Cards.defaults().card(id);
        int held = run.cards(o.seat()).getOrDefault(id, 0);
        int rank = id.equals(o.taken()) ? held : held + 1;
        List<Line> lines = new ArrayList<>();
        String kind;
        if (c.knot()) {
            kind = run.party.get(o.seat()).name + "'s knot";
            lines.add(new Line("Ties", String.join(" and ", c.needs())));
        } else {
            kind = run.party.get(o.seat()).name + "'s card";
            lines.add(new Line("Rank", roman(rank) + " of " + roman(c.cap()) + (rank == 1 ? ", new" : "")));
        }
        lines.addAll(wrap("Does", c.text().get(Math.min(rank, c.text().size()) - 1), 3));
        return new Choice(cardPicture(c), id, c.knot() ? "knot" : roman(rank), true, id + (c.knot() ? "" : " " + roman(rank)),
                kind, lines, "Click anywhere to take it");
    }

    // ---- growth's second version (Rules.GROWTH): plain cells of its data, until the picks have screens of their own

    private Growth growth() {
        return run.data.growth();
    }

    /** How often the band may still look again. */
    private int looks() {
        return journey != null ? journey.looks() : run.growth().looks();
    }

    /** A card at a step, offered or (lesson) taught. */
    private Choice card(int seat, String id, int to, boolean lesson) {
        Growth.Card c = growth().card(id);
        String who = run.party.get(seat).name;
        List<Line> lines = new ArrayList<>();
        if (c.knot()) lines.add(new Line("Ties", String.join(" and ", c.needs)));
        else lines.add(new Line("Step", (lesson ? roman(to - 1) + " becomes " : "") + roman(to) + " of " + roman(c.cap) + (to == 1 ? ", new" : "")));
        lines.addAll(wrap("Does", c.steps.get(to - 1), 3));
        return new Choice(picture(c), id, c.knot() ? "pair" : roman(to), true, id + (c.knot() ? "" : " " + roman(to)),
                who + (lesson ? "'s lesson" : c.knot() ? "'s pair" : "'s card"), lines, lesson ? "Click anywhere to learn it" : "Click anywhere to take it");
    }

    /** Tags of the new cards that have no mark in the kit yet, and the one that stands in. */
    private static String nearest(String tag) {
        return switch (tag) {
            case "bleed", "fury" -> "blade";
            case "die" -> "fate";
            case "earth", "stone", "watch" -> "guard";
            case "feet" -> "hunt";
            case "mana", "storm" -> "arcane";
            case "rain" -> "bow";
            case "ward" -> "light";
            default -> tag;
        };
    }

    /** A card's picture: the one spell it is on, else its tag's mark; a pair's is its first card's. */
    private String picture(Growth.Card c) {
        Growth.Card of = c.knot() ? growth().card(c.needs.get(0)) : c;
        return of.on.size() == 1 ? SKILL + of.on.get(0) : TAG + nearest(of.tag);
    }

    private Choice lookAgain() {
        int left = looks();
        boolean page = run.growth().looks() < 1;
        return new Choice("on", "Look again", "x" + left, true, "Look again", run.party.get(run.growthOffer().seat()).name, List.of(new Line("Shows", "three other cards"),
                new Line("Costs", page ? "a torn page (" + left + " left)" : "nothing, once in a land")), "Click anywhere to look again");
    }

    /** (GROWTH) The spell whose forms are on the table: the one picked, the hero's first until one is. */
    private String changing(Picks.Evolving g) {
        return spell != null && g.forms().containsKey(spell) ? spell : g.spells().get(0);
    }

    /** A spell that may take a form, with the names of its forms. */
    private Choice changes(Picks.Evolving e, String s) {
        List<String> forms = e.forms().get(s);
        List<Line> lines = new ArrayList<>(wrap("Becomes", String.join(", ", forms.subList(0, forms.size() - 1)) + " or " + forms.get(forms.size() - 1), 3));
        lines.add(new Line("Lasts", "the whole run"));
        return new Choice(SKILL + s, s, "x" + forms.size(), true, s, run.party.get(e.seat()).name + "'s spell", lines, "Click anywhere to see its forms");
    }

    private Choice form(int seat, String id) {
        Growth.Form f = growth().form(id);
        return new Choice(SKILL + f.base, id, null, true, id, run.party.get(seat).name + "'s " + f.base, wrap("Does", f.line, 3), "Click anywhere to take it, for the whole run");
    }

    private Choice evolution(CardRun.Evolved e) {
        Cards.Evo evo = Cards.defaults().evo(e.evo());
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Becomes", evo.base() + " becomes " + evo.id()));
        lines.addAll(wrap("Does", String.join(" ", evo.text()), 3));
        return new Choice(SKILL + evo.base(), "Evolve", null, true, evo.id(), run.party.get(e.seat()).name + "'s evolution", lines,
                "Click anywhere to evolve");
    }

    /** (POINTS) One of the six attributes, for a hero who has a point to place: how many it has, and what comes next of it. */
    private Choice point(int seat, Attribute a) {
        Points all = Points.defaults();
        int n = run.growth().placed(seat).of(a);
        Points.Step s = all.next(a, n);
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Points", n + " > " + (n + 1)));
        if (s != null) lines.add(new Line("At " + s.at(), s.id()));
        return new Choice("on", all.name(a), n + " > " + (n + 1), true, all.name(a), run.party.get(seat).name, lines, "Click to put the point here");
    }

    private Choice notYet(CardRun.Evolved e) {
        Cards.Evo evo = Cards.defaults().evo(e.evo());
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Skill", evo.base() + " stays as it is"));
        lines.add(new Line("Asks again", "after the next mini-boss or boss"));
        return new Choice("on", "Not now", null, true, "Not now", run.party.get(e.seat()).name, lines, "Click anywhere to wait");
    }

    /** The picks as large cards, a lesson's cards as rows; null for what stays on the bar's cells. */
    @Override
    public Page page() {
        return switch (step) {
            case CARDS -> cardsPage();
            case EVOLVE -> evolvePage();
            case LESSON -> lessonPage();
            case LEARN -> learnPage();
            default -> null;
        };
    }

    /** (GROWTH) What builds a hero's picks as pages, in this run's numbers. */
    private Pages pages() {
        return new Pages(k, growth(), Words.defaults());
    }

    private Page.Cards cardsPage() {
        Picks.Offer g = run.growthOffer();
        if (g != null) return pages().offer(run.party.get(g.seat()), g.seat(), g.level(), g.cards(), run.cards(g.seat()), run.growth().forms(g.seat()), Pages.again(run.growth().looks(), looks()));
        CardRun.Offer o = run.cardOffer();
        Map<String, Integer> held = run.cards(o.seat());
        List<Page.Big> cards = new ArrayList<>();
        for (String id : o.slots()) {
            Cards.Card c = Cards.defaults().card(id);
            int has = held.getOrDefault(id, 0), step = Math.max(1, Math.min(c.text().size(), id.equals(o.taken()) ? has : has + 1));
            List<Page.Step> others = new ArrayList<>();
            if (!c.knot()) for (int i = 1; i <= c.text().size(); i++) if (i != step) others.add(new Page.Step(i, i < step, sentence(c.text().get(i - 1))));
            cards.add(new Page.Big(cardPicture(c), id, c.knot() ? "From " + String.join(" and ", c.needs()) : null, sentence(c.text().get(step - 1)), null, List.of(),
                    c.knot() ? 0 : step, c.knot() ? 0 : c.cap(), others, c.knot() ? "Pair" : step == 1 ? "New" : "Step " + step));
        }
        int looks = journey == null ? 0 : journey.purse().redraws();
        return new Page.Cards(o.seat(), run.party.get(o.seat()).level, Pages.PICK, List.of(), -1, cards, looks > 0 ? "Draw again (" + looks + " left)" : null, held(o.seat()), Pages.CHOOSE);
    }

    private Page.Cards evolvePage() {
        Picks.Evolving g = run.evolving();
        if (g != null) {
            Unit u = run.party.get(g.seat());
            return pages().evolve(u, g.seat(), u.level, g.forms(), spell, run.growth().forms(g.seat()), run.cards(g.seat()));
        }
        CardRun.Evolved e = run.evolution();
        Cards.Evo evo = Cards.defaults().evo(e.evo());
        Page.Big one = new Page.Big(SKILL + evo.base(), evo.id(), evo.base() + " becomes", sentence(String.join(" ", evo.text())), null, List.of(), 0, 0, List.of(), null);
        return new Page.Cards(e.seat(), run.party.get(e.seat()).level, Pages.EVOLVE, List.of(), -1, List.of(one), "Not now", held(e.seat()), Pages.CHOOSE);
    }

    private Page.Learn learnPage() {
        Run.Learn l = run.learning();
        Unit u = l.member();
        int seat = run.party.indexOf(u);
        List<Skill> has = new ArrayList<>(l.options());
        has.remove(l.learned());
        boolean grown = k.GROWTH != 0 && run.growth() != null;
        return pages().learn(u, seat, u.level, l.learned(), has, grown ? run.growth().forms(seat) : Map.of(), grown ? run.cards(seat) : Map.of(), grown);
    }

    private Page.Rows lessonPage() {
        List<Page.Row> rows = new ArrayList<>();
        if (learner < 0) {
            for (int s : learners()) {
                int n = lessons(s).size();
                rows.add(Page.Row.of(classPicture(run.party.get(s).name), run.party.get(s).name, n == 1 ? "One card can go a step further." : n + " cards can go a step further.").face(s));
            }
        } else {
            for (Journey.Lesson l : lessons(learner)) {
                if (run.growth() != null) {
                    rows.add(Page.Row.of(Page.CARD + l.card(), l.card(), pages().step(run.party.get(learner), l.card(), l.to(), run.cards(learner), run.growth().forms(learner))).price(Page.Price.WORD, "Step " + l.to()));
                    continue;
                }
                Cards.Card c = Cards.defaults().card(l.card());
                rows.add(Page.Row.of(cardPicture(c), l.card(), sentence(c.text().get(Math.min(l.to(), c.text().size()) - 1))).price(Page.Price.WORD, "Step " + l.to()));
            }
            if (learners().size() > 1) rows.add(Page.Row.of("walk", "Someone else", "Another hero learns."));
        }
        return new Page.Rows("A lesson", learner < 0 ? "Who learns?" : "Which card?", List.of("One card goes a step further."), null, rows, null, "Click again to choose");
    }

    /** What a hero holds of the cards, with how far each has come. */
    private List<Page.Held> held(int seat) {
        List<Page.Held> out = new ArrayList<>();
        for (Map.Entry<String, Integer> e : run.cards(seat).entrySet()) {
            Cards.Card c = Cards.defaults().card(e.getKey());
            if (e.getValue() > 0) out.add(new Page.Held(cardPicture(c), c.id(), c.knot() ? 0 : e.getValue(), c.knot() ? 0 : c.cap()));
        }
        return out;
    }

    /** A line of the first cards' texts as a sentence: a full stop at its end. */
    private static String sentence(String s) {
        return s.isEmpty() || ".?!".indexOf(s.charAt(s.length() - 1)) >= 0 ? s : s + ".";
    }

    // ---- a journey's own

    private Choice again() {
        int left = journey.purse().redraws();
        return new Choice("on", "Draw again", "x" + left, true, "Draw again", run.party.get(run.cardOffer().seat()).name, List.of(new Line("Costs", "1 redraw (" + left + " left)"),
                new Line("Deals", "three cards anew")), "Click anywhere to draw again");
    }

    /** A hero who could learn: how many of its cards have a next step. */
    private Choice who(int seat) {
        Unit u = run.party.get(seat);
        List<Journey.Lesson> steps = lessons(seat);
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Learns", "one card, a step further"));
        lines.addAll(wrap("Holds", steps.size() == 1 ? steps.get(0).card() : steps.size() + " cards with a next step", 2));
        return new Choice(classPicture(u.name), u.name, "x" + steps.size(), true, u.name, "A lesson", lines, "Click anywhere to see its cards");
    }

    /** The next step of a card its hero holds, with the text it will have. */
    private Choice lesson(Journey.Lesson l) {
        if (run.growth() != null) return card(l.seat(), l.card(), l.to(), true);
        Cards.Card c = Cards.defaults().card(l.card());
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Rank", roman(l.to() - 1) + " becomes " + roman(l.to()) + " of " + roman(c.cap())));
        lines.addAll(wrap("Does", c.text().get(Math.min(l.to(), c.text().size()) - 1), 3));
        return new Choice(cardPicture(c), l.card(), roman(l.to()), true, l.card() + " " + roman(l.to()), run.party.get(l.seat()).name + "'s lesson", lines, "Click anywhere to learn it");
    }

    private Choice back() {
        return new Choice("walk", "Someone else", null, true, "Someone else", "A lesson", List.of(new Line("Learns", "another hero")), "Click anywhere to pick again");
    }

    // ---- the run's first question

    /** A choice's picture that is a class's own mark (look.json kit.road names its piece): this, then the class. */
    public static final String CLASS = "class-";
    /** A choice's picture that is a card tag's mark (look.json kit.road names its piece): this, then the tag. */
    public static final String TAG = "tag-";

    /** A class's picture on the run's first question: its own mark (Dec 16; until then a skill of its class). */
    private static String classPicture(String name) {
        return CLASS + name;
    }

    /**
     * The one skill a card changes, if it changes one alone, by its own data: a number on one skill (mult@Slam) or a
     * face that paints only when one skill rolls (if: skill). A Strike does not count: every class has one, and the
     * tag says more. Null for a card about more skills, or about none.
     */
    public static String cardSkill(Cards.Card c) {
        java.util.Set<String> skills = new java.util.TreeSet<>();
        for (Cards.CardMod m : c.mods()) {
            int at = m.key().indexOf('@');
            if (at >= 0 && m.key().indexOf(':', at) < 0) skills.add(m.key().substring(at + 1));
        }
        for (Cards.Row r : c.paints()) if (r.skill() != null) skills.addAll(r.skill());
        return skills.size() == 1 && !skills.contains("Strike") ? skills.iterator().next() : null;
    }

    /** A card's picture: the one skill it changes, else its tag's mark. */
    public static String cardPicture(Cards.Card c) {
        String one = cardSkill(c);
        return one != null ? SKILL + one : TAG + c.tag();
    }

    private Choice heroClass(UnitDef d) {
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Rank", d.rank == UnitDef.Rank.FRONT ? "the front" : "the back"));
        if (d.power != null) lines.add(new Line("Power", d.power.label));
        if (d.reaction != null) lines.add(new Line("Reaction", d.reaction.label));
        if (!d.styles.isEmpty()) lines.add(new Line("Styles", d.styles.get(0).label + " or " + d.styles.get(d.styles.size() - 1).label));
        return new Choice(classPicture(d.name), d.name, null, true, "Play the " + d.name, "Your class", lines, "Click anywhere to pick it");
    }

    private Choice plain(UnitDef d) {
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Style", "none at the start"));
        lines.add(new Line("Deeds", "can still offer one, from stage " + k.STYLE_FROM));
        return new Choice(classPicture(d.name), d.name, null, true, "Start as a " + d.name, d.name, lines, "Click anywhere to start so");
    }

    /** A style to start in: open once unlocked (its card the style's own rule, and under Rules.TRADES its price); else its deed. */
    private Choice startAs(UnitDef d, UnitDef.Style st, boolean open) {
        Choice c = style(d.name, st);
        List<Line> lines = new ArrayList<>();
        if (open) {
            lines.addAll(c.lines().subList(0, Math.min(k.TRADES != 0 ? 3 : 4, c.lines().size())));
            if (k.TRADES != 0) lines.add(new Line("Price", price(d, st)));
            return new Choice(c.picture(), st.label, null, true, "Start as a " + st.label, d.name, lines, "Click anywhere to start so");
        }
        lines.add(new Line("Locked", "its deed is not done yet"));
        lines.add(new Line("Deed", deed(st)));
        lines.add(new Line("From", "stage " + k.STYLE_FROM + ", in any run"));
        return new Choice(c.picture(), st.label, "locked", false, st.label, d.name, lines, "Locked: " + deed(st));
    }

    /** A style's deed in words (Fight's and Run's deeds). */
    public static String deed(UnitDef.Style st) {
        return switch (st) {
            case FIRE -> "a kill with a fire spell";
            case ICE -> "a chilled foe killed";
            case BERSERKER -> "a fight won after falling under half health";
            case CRUSADER -> "an undead killed by him";
            case DAWN -> "a Daybreak that holds two undead";
            case SEER -> "three camps";
            case WARDEN -> "three Step Ins in a fight";
            case JUGGERNAUT -> "five hits taken in a fight";
        };
    }

    /** What a subclass gives up (the data's trade), in words. */
    private static String price(UnitDef d, UnitDef.Style st) {
        UnitDef.Trade t = d.trade(st);
        List<String> parts = new ArrayList<>();
        if (t.lose() != null) parts.add("no " + t.lose().name);
        if (t.early() != null) parts.add(t.early().name + " at once");
        if (t.noReaction() && d.reaction != null) parts.add("no " + d.reaction.label);
        if (t.noPower() && d.power != null) parts.add("no " + d.power.label);
        for (dev.fragment.rpg.rules.Mod m : t.mods()) parts.add(m.key() + (m.op() == dev.fragment.rpg.rules.Mod.Op.SET ? " " : " "
                + (m.value() > 0 ? "+" : "")) + (m.value() == Math.rint(m.value()) ? Integer.toString((int) m.value()) : Double.toString(m.value())));
        return parts.isEmpty() ? "none" : String.join(", ", parts);
    }

    private Choice companions(List<String> names) {
        List<Line> lines = new ArrayList<>();
        for (String n : names) {
            UnitDef a = run.data.ally(n);
            lines.add(new Line(n, a.rank == UnitDef.Rank.FRONT ? "the front rank" : "the back rank"));
        }
        lines.add(new Line("Allies", "creatures: no class power or reaction"));
        // a short name under the cell (its 92 px hold about ten letters); the card's title names all three
        String cell = List.of("Mixed", "Wolves", "Pack", "Bears").get(COMPANIONS.indexOf(names));
        return new Choice(SKILL + (names.get(0).equals("Wolf") ? "Rend" : "Maul"), cell, null, true,
                String.join(", ", names), "Who walks with you", lines, "Click anywhere to take them");
    }

    private Choice notNow(Run.Offer o) {
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Style", "none for now"));
        lines.add(new Line("Asks again", "at the next deed of either style"));
        return new Choice("on", "Not now", null, true, "Not now", o.member().name, lines, "Click anywhere to wait");
    }

    private Choice onward() {
        dev.fragment.rpg.rules.Stage st = run.stage();
        boolean boss = st.kind == dev.fragment.rpg.rules.Stage.Kind.BOSS;
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Ahead", boss ? (st.act == k.ACTS ? "the last boss" : "act " + st.act + "'s boss") : "the act's mini-boss"));
        lines.add(new Line("No door", "this one stands in the way"));
        lines.add(new Line("Won", "+" + k.FOOD_BIG + " food, and a checkpoint" + (boss ? ", a feast" : "")));
        lines.add(new Line("Level", Integer.toString(run.level())));
        return new Choice(boss ? "boss" : "mini", "Onward", null, true, boss ? "The boss" : "A mini-boss", "The way on", lines,
                "Click anywhere to go on");
    }

    private Choice camp() {
        boolean open = run.may(Run.Rest.CAMP);
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Costs", "1 food (" + run.supplies.food + " left)"));
        lines.add(new Line("Mends", "health, flips, powers, the fallen"));
        lines.add(new Line("Potions", "+" + k.POTION_BUY + " from the trader (" + k.POTIONS_MAX + " at most)"));
        lines.add(new Line("Dungeon", "+" + k.DICE_PER_CAMP + (k.DICE_PER_CAMP == 1 ? " die" : " dice") + " (" + run.dice() + " now)"));
        String todo = open ? "Click anywhere to camp" : "No food left to camp";
        return new Choice("camp", "Camp", "x" + run.supplies.food, open, "Camp", "Rest", lines, todo);
    }

    private Choice breather() {
        boolean open = run.may(Run.Rest.BREATHER);
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Mends", pct(k.BREATHER_HEAL) + " of each one's health"));
        if (k.BREATHER_RAISES != 0) lines.add(new Line("Fallen", "up, at " + pct(k.GETUP)));
        lines.add(new Line("Not back", "flips, powers, sidesteps"));
        lines.add(new Line("Once", "between two camps"));
        String todo = open ? "Click anywhere to take it" : k.BREATHER == 0 ? "No breathers in this run" : "Taken since the last camp";
        return new Choice("breather", "Breather", null, open, "A breather", "Rest", lines, todo);
    }

    private Choice goOn() {
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Costs", "nothing"));
        lines.add(new Line("Mends", "nothing"));
        lines.add(new Line("Fallen", "stay down"));
        lines.add(new Line("Spent", "flips and powers stay spent"));
        return new Choice("on", "Go on", null, true, "Go on", "Rest", lines, "Click anywhere to go on");
    }

    private Choice drink(Unit p) {
        List<Line> lines = new ArrayList<>();
        lines.add(new Line("Health", p.hp + " / " + p.maxHp));
        lines.add(new Line("A potion", "+" + pct(k.POTION) + " of its health"));
        lines.add(new Line("Potions", run.supplies.potions + " left"));
        int share = (int) Math.round(100.0 * p.hp / p.maxHp);
        return new Choice("drink", p.name, share + "%", true, p.name, "A potion", lines, "Click anywhere to drink");
    }

    private Choice walkOn() {
        List<Line> lines = new ArrayList<>();
        dev.fragment.rpg.rules.Stage next = run.ahead();
        if (next != null) lines.add(new Line("Next", "stage " + next.stage + switch (next.kind) {
            case MINI -> ", a mini-boss";
            case BOSS -> ", the boss";
            default -> "";
        }));
        lines.add(new Line("Potions", run.supplies.potions + " kept"));
        return new Choice("walk", "Walk on", null, true, "Walk on", "The road", lines, "Click anywhere to walk on");
    }
}
