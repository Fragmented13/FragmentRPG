package dev.fragment.rpg.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.List;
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
 * go, the new one last (Angel, Dec 12); then the doors, or the potions.
 */
public final class Road {
    public enum Step { DOORS, LEARN, FIGHT, REST, DRINKS, OVER }

    /** A choice's picture that is a skill's own, as the bar shows it: this, then the rules' name of the skill. */
    public static final String SKILL = "skill:";

    /**
     * One choice as a cell shows it (a picture by name, its name under it, a tag over its foot, open or veiled) and its
     * card (a title, a kind, up to four lines, what to do).
     */
    public record Choice(String picture, String name, String tag, boolean open, String title, String kind, List<Line> lines, String todo) { }

    /** A line of a card: a label and a value. */
    public record Line(String name, String value) { }

    private final Run run;
    private final Rules k;
    private Step step;
    /** The doors offered for the stage in hand (null: none, the way on to a mini-boss or a boss), and the one taken. */
    private Run.Door[] doors;
    private Run.Door taken = Run.Door.PLAIN;
    private final List<String> news = new ArrayList<>();
    /** The level the party had before the last step, to say a level-up once. */
    private int level;
    /** Where the road goes once every skill learned past the bar has had its answer: the potions (after a camp), or the doors. */
    private boolean drinksNext;

    public Road(Run run) {
        this.run = run;
        this.k = run.k;
        this.level = run.level();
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
        return o;
    }

    /** A road saved by {@link #toJson()}. */
    public static Road fromJson(Rules k, RulesData data, JsonObject o) {
        Road r = new Road(Run.fromJson(k, data, o.getAsJsonObject("run")), Step.valueOf(o.get("step").getAsString()));
        if (o.has("doors")) {
            JsonArray d = o.getAsJsonArray("doors");
            r.doors = new Run.Door[d.size()];
            for (int i = 0; i < d.size(); i++) r.doors[i] = Run.Door.valueOf(d.get(i).getAsString());
        }
        r.taken = Run.Door.valueOf(o.get("taken").getAsString());
        for (JsonElement e : o.getAsJsonArray("news")) r.news.add(e.getAsString());
        r.level = o.get("level").getAsInt();
        r.drinksNext = o.get("drinksNext").getAsBoolean();
        return r;
    }

    /** The stage the road stands at, for a saved run's line ("stage 16"); the last one once the run is over. */
    public int stageNumber() {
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
            case REST -> "Rest?";
            case DRINKS -> "Potions";
            case FIGHT -> "Fight";
            case OVER -> run.won() ? "The run is won" : "The run is over";
        };
    }

    /** What the party carries, for the card's foot: food, potions, the Dungeon's dice. */
    public String carried() {
        return "Food " + run.supplies.food + " · Potions " + run.supplies.potions + " · Dice " + run.dice();
    }

    /** Losses the run can still take before the next one ends it. */
    public int lossesLeft() {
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
            if (run.feast()) {              // an act's boss leaves a feast: a camp that costs no food
                run.rest(Run.Rest.CAMP);
                news.add("A feast: the act's boss is down. Everyone is whole again, and the Dungeon's dice are gone");
                rested();
            } else {
                step = Step.REST;
            }
            return;
        }
        // lost with a loss left: back at the checkpoint, the party as it was there
        news.add("The fight is lost. Back to stage " + run.stage().stage + ", the last checkpoint");
        level = run.level();
        toDoors();
    }

    // ================================================================================= steps

    private void toDoors() {
        if (run.over()) {
            step = Step.OVER;
            return;
        }
        doors = run.doors();            // a party a level short of the stage grows here (Run.begin)
        levelled();
        learnOr(false);
    }

    /** After a rest: a level a camp brought, then any skill it brought past the bar, then the potions. */
    private void rested() {
        levelled();
        learnOr(true);
    }

    /** LEARN while a hero has a skill to let go; else the potions (after a rest) or the doors. */
    private void learnOr(boolean drinks) {
        Run.Learn l = run.learning();
        if (l != null) {
            if (step != Step.LEARN || drinksNext != drinks) news.add(l.member().name + " learns " + l.learned().name
                    + ", and the bar holds " + k.CARRY + " skills: pick one to let go");
            else news.add(l.member().name + " learns " + l.learned().name + ": pick one to let go");
            drinksNext = drinks;
            step = Step.LEARN;
            return;
        }
        if (drinks) toDrinks();
        else step = Step.DOORS;
    }

    private void toDrinks() {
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
