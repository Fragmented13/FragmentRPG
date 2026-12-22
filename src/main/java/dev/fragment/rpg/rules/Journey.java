package dev.fragment.rpg.rules;

import com.google.gson.JsonObject;

import java.util.List;
import java.util.Set;

/**
 * A run as a journey on foot (Rules.ROAD 2; the reference is rules/road_d20.py, whose class has the same steps and calls):
 * three lands of three days and a boss at dawn, forks, places, events, and nights spent hero by hero. It is always at one
 * {@link Step} and waits for one answer; each answer is one call and comes back as a {@link Told}. The rules decide every
 * number and draw; what feet and hands do (were they seen, did somebody slip) the world reports. How the world uses it, step
 * by step: the journey lane's WORLD.md.
 */
public final class Journey {
    /** What the journey waits for. */
    public enum Step { WALK, FORK, FIGHT, PLACE, EVENT, NIGHT, PICK, OVER }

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

    /** An answer: open, or why not; rolls: a check at dc (opposed: against their roll); fits: seats that roll two; canHelp; best: a good roller. */
    public record Answer(String text, boolean open, String why, boolean rolls, int dc, boolean opposed, List<Integer> fits,
                         List<Integer> canHelp, int best) { }

    /** The camp: heroes still free, the stations, what each did, the trader's goods; last: the boss is in sight. */
    public record Night(List<Sleeper> free, List<Station> stations, List<Done> done, List<Good> goods, int dice, boolean last) { }

    /** What sleeping would make of a hero. */
    public record Sleeper(int seat, int health, int mended, int flips) { }

    public record Station(Task task, String name, boolean open, String why, String line, List<Seat> seats) { }

    /** What a station would do for one hero; cards: those it could take a step of (TRAIN). */
    public record Seat(int seat, boolean may, String why, String line, List<String> cards) { }

    public record Done(int seat, Task task, int other, String card) { }

    public record Good(Ware ware, int price, boolean may, String why) { }

    /** A lesson's choice: this hero takes a card it holds to rank to. */
    public record Lesson(int seat, String card, int to) { }

    public record End(boolean won, int stops, int losses, List<Integer> lostAt, double minutes, List<String> lines) { }

    // ================================================================================= the journey

    public final Rules k;
    public final RulesData data;
    public final Rng rng;

    public Journey(Rules k, RulesData data, List<UnitDef> heroes, List<UnitDef> allies, Rng rng, int failsAllowed) {
        this(k, data, heroes, allies, rng, failsAllowed, Set.of());
    }

    /** recent: the ids of the events met in the run before, which are met more rarely. */
    public Journey(Rules k, RulesData data, List<UnitDef> heroes, List<UnitDef> allies, Rng rng, int failsAllowed, Set<String> recent) {
        this.k = k;
        this.data = data;
        this.rng = rng;
    }

    private static UnsupportedOperationException unfinished() {
        return new UnsupportedOperationException("the journey's rules are being written");
    }

    public Step step() {
        throw unfinished();
    }

    public Where where() {
        throw unfinished();
    }

    public Purse purse() {
        throw unfinished();
    }

    /** The band, heroes first. Any call may put new units here (a level, a lost fight): the world binds its bodies again. */
    public List<Unit> party() {
        throw unfinished();
    }

    /** The band's growth: its cards, forms and skills, as the road's questions read them. */
    public Run run() {
        throw unfinished();
    }

    public Ahead ahead() {
        throw unfinished();
    }

    public Fork fork() {
        throw unfinished();
    }

    public Meeting meeting() {
        throw unfinished();
    }

    public Place place() {
        throw unfinished();
    }

    public Scene event() {
        throw unfinished();
    }

    public Night night() {
        throw unfinished();
    }

    /** Which question a PICK is; null at any other step. The stage's Road.picks(journey) asks it in the road's own cells. */
    public Pick pick() {
        throw unfinished();
    }

    /** The choices of a LESSON. */
    public List<Lesson> lessons() {
        throw unfinished();
    }

    public End end() {
        throw unfinished();
    }

    /** WALK: the band reaches a stop with no enemies. */
    public Told arrive() {
        throw unfinished();
    }

    /** WALK: the band reaches enemies: how it was met, and for AMBUSH the enemy struck and the seat whose blow it was (else -1). */
    public Told arrive(Met met, int foe, int seat) {
        throw unfinished();
    }

    /** FORK: the band goes into a way; what stands behind it is then in sight (WALK). */
    public Told take(int way) {
        throw unfinished();
    }

    /** FIGHT: the fight, made with its enemies and how they were met; the world plays it. */
    public Fight fight(FightLog log) {
        throw unfinished();
    }

    /** FIGHT: the fight is over: its pay, or the way back to the last fire, or the end. */
    public Told fought(Fight f) {
        throw unfinished();
    }

    /** PLACE: a hero puts a hand on a thing. */
    public Told touch(String thing, int seat) {
        throw unfinished();
    }

    /** PLACE: a careless step in the camp, a fall in the ruin: it is heard. */
    public Told slip(int seat) {
        throw unfinished();
    }

    /** PLACE, the ruin: the short broken way up, or the long one. */
    public Told wayUp(boolean longWay) {
        throw unfinished();
    }

    /** PLACE: the band strikes its enemies first. */
    public Told strike(int foe, int seat) {
        throw unfinished();
    }

    /** PLACE: out, with what was taken. */
    public Told leave() {
        throw unfinished();
    }

    /** EVENT: an answer; for one that rolls, who rolls and who helps (-1: nobody). */
    public Told answer(int answer, int roller, int helper) {
        throw unfinished();
    }

    /** NIGHT: a hero sleeps till dawn. */
    public Told sleep(int seat) {
        throw unfinished();
    }

    /** NIGHT: a hero takes COOK, SHARPEN, SCOUT or WATCH (SLEEP too). */
    public Told send(int seat, Task task) {
        throw unfinished();
    }

    /** NIGHT: a hero takes the next step of a card it holds. */
    public Told train(int seat, String card) {
        throw unfinished();
    }

    /** NIGHT: two heroes talk by the fire. */
    public Told talk(int a, int b) {
        throw unfinished();
    }

    /** NIGHT: a ware of the trader's (at his cart: touch). */
    public Told buy(Ware ware) {
        throw unfinished();
    }

    /** NIGHT: dawn; heroes still free have slept. */
    public Told dawn() {
        throw unfinished();
    }

    /** Any time outside a fight: a member drinks a potion. */
    public Told drink(int seat) {
        throw unfinished();
    }

    /** PICK, a LESSON: this hero takes the next step of this card. */
    public Told learn(int seat, String card) {
        throw unfinished();
    }

    /** PICK, a CARD: the offer is dealt again, for a redraw. */
    public Told redraw() {
        throw unfinished();
    }

    /** PICK: a question of the band's growth was answered on {@link #run()} (Road.picks does it): on when none is left. */
    public Told picked() {
        throw unfinished();
    }

    /** The whole journey for a file, at any step; while a fight is played, the moment before its first roll. */
    public JsonObject toJson() {
        throw unfinished();
    }

    /** A journey saved by {@link #toJson()}, going on draw for draw; what the game no longer knows is dropped and said in notes. */
    public static Journey fromJson(Rules k, RulesData data, JsonObject o, List<String> notes) {
        throw unfinished();
    }

    /** A tester's tool, on a fresh journey: to a stop, the band grown to its level with its cards as drawn, everyone whole. */
    public Told jump(int land, int day, int stop) {
        throw unfinished();
    }

    /** ... to the camp after a day (3: the last fire). */
    public Told jumpNight(int land, int day) {
        throw unfinished();
    }
}
