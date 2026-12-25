package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Turns what a fight reports into what the stage plays: for every action a list of timed cues, with the timings of
 * {@code rpg/actions.json}. It listens to the fight ({@link FightLog}) and decides nothing: who acts, on whom and for
 * how much is already settled when a cue is written. No Hytale in here; the world side maps each cue to a camera
 * update, a clip, a particle system, a sound or a panel change.
 *
 * <p>Use: give it to the {@code Fight} as its listener, call {@link #watch} once, and after each {@code advance()}
 * that returns (a member waits, or the fight is over) call {@link #take()} for the segment to play.
 *
 * <p>It keeps its own picture of what is on screen (each unit's health, shield, keywords; the party's mana and
 * Signature), so a bar always moves from the number the player last saw to the new one.
 *
 * <p>The d20 rules (since 0.1.32): a move's roll lands in its wind-up as a PANEL roll (the dice on the ribbon), and
 * each target's reading lands with the hit as a word over it (Crit, Hit, Graze, Miss, Sidestep, with the die). A
 * roll that waits for a hero's flip keeps its action open across {@link #take()}: what came before it plays, and the
 * action is built once the roll is told. What answers by itself (Payback, Vigil, Afterglow, a Zombie standing back
 * up, a Ghoul's numbing, a vengeful elite) is played inside the action it answers, or right after it.
 */
public final class StagePlayer implements FightLog {
    /** How the player wants it played. */
    public static final class Options {
        /** 1, 1.5 or 2: shortens wind-ups and settles, never a hit. */
        public double speed = 1.0;
        /** Reduced motion: no camera jolt and no tint. The holds stay. */
        public boolean reduced;
        /** The bosses' moments this run has shown already ({@link Moments#key}): none is shown a second time. The world keeps it. */
        public Set<String> seen = Set.of();
        /** The enemies this player has met in any fight, by name: one of another kind is shown to him as the fight opens. Null: nobody is. The world keeps it. */
        public Set<String> met;
        /** How many fights this run has won before this one: no two running end with the same scene. The world counts. */
        public int won;
        /** He walks on from where the fight was: a won one is over with its last scene, and whoever still cheers then does so on the road (world/Band). */
        public boolean walks;
    }

    /** Who of the band felled the last enemy that fell, and that enemy: the scene of a won fight is about them. */
    private Unit felled, fell;
    /** When it fell, in the segment that is being told; -1: none has. */
    private int fellAt = -1;

    private static final double NONE = Double.NaN;

    /** (R4) What a card's free Strike is told by: its beat is "Free Strike: Warrior", as a Follow Shot's is "Follow Shot: Ranger". */
    public static final String FREE_STRIKE = "Free Strike";

    /** What the screen shows for one unit. */
    static final class Shown {
        int hp, mana, sig;
        double shield;
        boolean plate = true, down;
        /**
         * (R5) The words on its plate's tag, in the order they went on: the statuses (burn, chill, ..., cowers), the marks
         * (marked, quarry, goaded) and (B1) an enemy's Omen ("winds up 3", "broken"), its Bloat ("bloat 2/3"), bloodrage,
         * chanting. One set, so that a word is put on, taken off and compared with the rules the same way everywhere.
         */
        final Set<String> words = new LinkedHashSet<>();
        /** (R5) The move its plate shows ("Bite > Mage"), as the last PLATE intent cue wrote it. */
        String intent;
        /** How often it has played each clip role, for the roles with several clips: they are taken in turn. */
        final Map<String, Integer> turns = new HashMap<>();
    }

    /**
     * (R5) What the rules said of every plate at one moment of a blow: health, shield, the tag's words, an enemy's shown
     * moves. A blow keeps the latest one taken while it was the last blow told, and what changed in it by the time the blow
     * is built (a card's status, a mark laid or lifted, a goad, a mend, a Burn passed on, a cowering ended by the hurt) is
     * told at the blow's answer, with the card's word, not at the next sync.
     */
    static final class Snap {
        final Map<Unit, Integer> hp = new IdentityHashMap<>();
        final Map<Unit, Double> shield = new IdentityHashMap<>();
        final Map<Unit, Set<String>> words = new IdentityHashMap<>();
        final Map<Unit, List<String>> intents = new IdentityHashMap<>();
        /** (GROWTH) What stood then of all that was laid and put on ({@link Holds#want}). */
        Map<String, Holds.Hold> holds;
    }

    /**
     * (R5) A landing after the blow's own on the same target: the Mage's Afterglow, a Sunburst, a card's Burn tick
     * (Scorch, Magma Tide). Its number, the health and shield it left, its word over the target; a card's tick lands with
     * the card's word (paint: its place among the blow's card words), an Afterglow a card fired says the card's name.
     */
    /** (R5) A unit a card's row mended: the card's place among the blow's card words, the health and shield it left. */
    private record Mend(int paint, Unit unit, int hp, double shield) { }

    /**
     * (R6) The Skald's Refrain on a party roll, as the rules logged it before the roll was told: who sang, the second d20
     * (0 for S1's d4, which the game does not play), whether it stands for any target, the Verses she has left.
     */
    private record Refrain(Unit skald, int die, boolean stands, int left) { }

    private static final class Again {
        String word, element;
        int dmg, hp;
        double shield;
        int paint = -1;
        Unit by;
        String card;
    }

    static final class Hit {
        Unit target;
        boolean miss, crit, fell, applied;
        int damage, hpAfter;
        double soaked, shieldAfter;
        Skill.Keyword kw;
        /** The reading's degree (Dice.MISS to CRIT, a sidestep as GRAZE), the die it kept; its word over the target. */
        int degree = -1, kept;
        String word;
        /** A Daybreak's reading: it holds the undead (it cowers), or the undead stands. */
        boolean hold, held;
        /** What answered by itself: a Zombie at 1, a numbed member, the Healer's mend (healer, amount, health after). */
        boolean standsBack, numbed;
        Unit vigil;
        int mend, mendHp, vigilMana;
        /** (R5) What landed again on it after the blow: a Sunburst, a card's Burn tick, an Afterglow, in the order told. */
        final List<Again> again = new ArrayList<>();
        /** (R5) The rules as they stood the last time this was the last blow told (Snap). */
        Snap snap;
        /** (R5) What a card's row mended on this blow (a mend, Dawnward, an overheal's shield): told with that card's word. */
        final List<Mend> mends = new ArrayList<>();
        /** The cards that painted on this blow (Rules.CARDS): whose, and the card's name; said as a reaction's line is. */
        final List<Unit> paintBy = new ArrayList<>();
        final List<String> paintCard = new ArrayList<>();
        /** A reaction made on this blow (E3): its name, said over the one who struck, where a painted card's is. */
        Unit reactBy;
        String reacted;
        /** The Healer's light Strike left Dazzle on it (E4). */
        boolean dazzled;
        /** (R3) Words said over a unit after the blow's answer, as a card's line is: Kill Draw over the Ranger. */
        final List<Unit> sayBy = new ArrayList<>();
        final List<String> sayWord = new ArrayList<>();
        /** With the elements: "Weak" or "Resisted", said over the target where a reaction's name is said. */
        String elementWord;
        /** (B1) Said over the target where a reaction's name is: "Broken" when the blow broke its Omen, "Bloated" when it filled his Bloat. */
        String omenWord;
        /** A vengeful elite hit its killer as it fell: whom, how hard, the health it left. */
        Unit venged;
        int venge, vengeHp;
        /** (R5) That blow put the killer down. */
        boolean vengeFell;
        /** A splitting elite left two as it fell: they arrive where it fell (arrive). */
        List<Unit> split;
        /** (GROWTH) What growth told of this blow: as it was read, before it landed, and after ({@link Evolved}). */
        final List<Evolved.Note> before = new ArrayList<>(0), after = new ArrayList<>(0);
        /** (GROWTH) How long after it the next blow of the same move lands on the same body, ms: what comes after this one is told by then. */
        int next = Integer.MAX_VALUE;

        /** This hit itself put the unit down (not the Afterglow that lands after it). */
        boolean kills() {
            return fell && hpAfter <= 0;
        }
    }

    /** One action while the fight is still telling it. */
    static final class Act {
        Unit actor, target;
        Skill skill;            // null: a Guard, or a Daybreak until its roll is told
        UnitDef.Power power;    // a Daybreak: the class power that is the action
        Roll roll;
        /** The same dice as the screen shows them, read while everybody still stood as the roll found them. */
        Throw thrown;
        boolean payback;        // the Warrior's answer to a clumsy blow; (R3) or the Ranger's Follow Shot, played as it is
        /** (R3) The name its beat is told by when it is an answer (Payback, Follow Shot); Steady taken on this shot. */
        String answer;
        boolean steadied;
        /**
         * (R4) A card's free Strike: played after the move that queued it is whole, as Payback's is, but in the striker's
         * own turn, so it clears the screen as any move of the party does. The card whose row queued it is said over the
         * striker as the Strike gathers ("Warrior's Reaping Arc"), as a card's paint is said.
         */
        boolean free;
        String card;
        /** (R6) The Skald's Refrain on this move's roll: who sang, the second die (0 for S1's d4), whether it stood, Verses left. */
        Refrain refrain;
        final List<Hit> hits = new ArrayList<>();
        final List<Unit> stood = new ArrayList<>();
        final List<Unit> showsWho = new ArrayList<>();
        final List<String> showsWhat = new ArrayList<>();
        /** (R5) The rules as this move left them, taken when an answer to it was queued (it is built before the answer). */
        Snap done;
        /** (B1) The intents shown, beside showsWho (null for a move Bloat changed): an Omen's name is said as it is shown. */
        final List<Intent> showsIt = new ArrayList<>();

        /** (FOES) What tricks did while this move was open, in the order told. */
        final List<Trick> tricks = new ArrayList<>(0);

        /** (GROWTH) What growth told while this move was open, the rolls it was told more than one of among it ({@link Evolved}); null: a move as ever. */
        Evolved.Told grown;

        /** An attack or a Daybreak whose roll is not told yet: it waits for a flip. */
        boolean waits() {
            boolean rolls = power == UnitDef.Power.DAYBREAK || skill != null && (skill.kind == Skill.Kind.ATTACK || skill.kind == Skill.Kind.HOLD) || payback || free;
            return rolls && roll == null;
        }
    }

    final Rules k;
    final Actions actions;
    final Clips clips;
    private final Moments moments = Moments.defaults();
    /** The moments bosses have had in this fight, by key, and those that wait for the move in play to be over. */
    private final Set<String> had = new LinkedHashSet<>();
    private final List<Due> due = new ArrayList<>();
    /** When the stop of the blow being told ends, and until when nothing may begin (a boss's fall): both on the segment's clock. */
    private int stopEnds, hush;
    /** The fall that is told now wins the fight. */
    private boolean wins;
    /** Its scene, whose it is and when it began: what gives the picture back is still to be written, should the fight go on after all ({@link #goesOn}). */
    private Moments.Scene winning;
    private Unit whoFell;
    private int wonAt;
    /** Moments are shown one after another with nothing fought (reel): each has its own end. */
    private boolean reeling;
    final Options opt;
    /** What every body holds between its blows (a wound-up blow, a broken one, a guard), written as each segment is taken. */
    private final Bodies bodies;
    /** The fight has only just been stood up: nothing of its first segment is taken yet. */
    private boolean fresh;
    /** Whom each wound-up blow is shown to reach: the marks under them, by the one that winds it up. */
    private final Map<Unit, List<Unit>> threats = new IdentityHashMap<>();
    final List<Cue> cues = new ArrayList<>();
    final List<Beat> beats = new ArrayList<>();
    private final Map<Unit, Shown> shown = new IdentityHashMap<>();
    private final Set<Unit> signed = Collections.newSetFromMap(new IdentityHashMap<>());
    List<Unit> party = List.of(), foes = List.of();
    int cursor;
    private int settleAt = -1;
    Act act;
    /** Actions that answer the one in {@link #act} and play after it: a Payback. */
    final List<Act> queued = new ArrayList<>();
    private Unit turnUnit;          // a turn whose opening cues are not written yet
    private int turnAt, turnOpenedAt;
    private int roundAt = -1, roundShown;
    private Unit lastTick;          // the unit of the last Burn tick or lost action, for what follows it
    private int lastTickAt;
    /** (R6) A Refrain logged, waiting for the roll it answers to be told (the rules log it just before rolled()). */
    private Refrain sung;
    /** (GROWTH) What cards, forms and trophies do, played; null with Rules.GROWTH off: then nothing here is another than it was. */
    final Evolved evolved;
    /** (R6) Moves whose roll a Refrain answered, not built yet: the Verse is seen spent when the move tells it. */
    private final List<Act> singing = new ArrayList<>();

    public StagePlayer(Rules k, Actions actions, Options options) {
        this(k, actions, Clips.defaults(), options);
    }

    public StagePlayer(Rules k, Actions actions, Clips clips, Options options) {
        this.k = k;
        this.actions = actions;
        this.clips = clips;
        this.opt = options != null ? options : new Options();
        this.bodies = new Bodies(clips, actions.small("fresh", 1));
        this.evolved = k.GROWTH != 0 ? new Evolved(this, Forms.defaults()) : null;
        this.tricks = k.FOES != 0 ? Tricks.load() : null;
    }

    /** The units of the fight, once it is built, so that the first bars start from the right numbers. */
    public void watch(List<Unit> party, List<Unit> foes) {
        this.party = List.copyOf(party);
        this.foes = new ArrayList<>(foes);          // a splitting elite adds to it
        shown.clear();
        signed.clear();
        queued.clear();
        threats.clear();
        had.clear();
        due.clear();
        hush = 0;
        stood = -1;
        fresh = true;
        over = false;
        act = null;
        sung = null;
        singing.clear();
        tricked.clear();
        tosses = null;
        freed = null;
        onTurn = telling = null;
        if (evolved != null) evolved.begin();
        for (Unit u : this.party) see(u);
        for (Unit u : this.foes) see(u);
        bodies.begin(all());
        if (evolved != null) evolved.stands();          // what a card has laid before the first round
        // (R6) the Skald's Verses are on her plate from the fight's start (VERSE_START); with SKALD off nobody has any
        for (Unit u : this.party) {
            Set<String> sw = new LinkedHashSet<>();
            skaldWords(u, sw);
            if (!sw.isEmpty()) tag(u, 0, sw, false);
        }
    }

    /** These stand in loops of their own, so that no two of a band stand alike (Idles.apart); told before the first segment is taken. */
    public void stand(Map<Unit, String> stances) {
        stances.forEach(bodies::stand);
    }

    /** Does this one stand and do nothing, so many ms after the last segment was over? */
    public boolean rests(Unit u, long since) {
        return u.hp > 0 && !see(u).down && bodies.rests(u, since);
    }

    /** The loop this one stands in now by a stance of its own, or null (Bodies.stance). */
    public String stance(Unit u) {
        return u.hp > 0 && !see(u).down ? bodies.stance(u) : null;
    }

    /** The loop this one's own stance is to be taken up in now, or null (Bodies.takesUp). */
    public String takesUp(Unit u, long since) {
        return u.hp > 0 && !see(u).down ? bodies.takesUp(u, since) : null;
    }

    /** Every plate shows what the rules say now, and nothing of it is told: a test's own hand has changed them. */
    void seen() {
        for (Unit u : all()) {
            Shown sh = see(u);
            sh.hp = u.hp;
            sh.shield = u.shield;
            sh.mana = (int) Math.floor(u.mana);
            sh.sig = Math.max(0, u.sigc);
            sh.words.clear();
            sh.words.addAll(words(u));
            sh.intent = u.intents.isEmpty() ? null : text(u.intents.get(u.intents.size() - 1));
        }
    }

    /** (R5) How many plate syncs the safety net wrote at an ask: none, when every change was told as it happened. */
    private int nets;

    /** (R5) The plate syncs the safety net has written (PlateTruthTest holds it at zero). */
    public int nets() {
        return nets;
    }

    /**
     * (R5) The safety net: the fight waits for an order, so every plate must say what the rules say. Any unit whose told
     * state still differs (health, shield, a word of its tag, the move it shows, a member's mana and Signature; one the
     * rules have down still standing) is brought to the rules at the end of what plays, and counted. Every change is
     * meant to be told when it happens: in the played set's whole runs this writes nothing (PlateTruthTest), so a count
     * above zero is a gap to mend, and in the game the plates still end right. Not while a flip is asked: the move
     * that waits on it is told once it is answered.
     */
    private void net() {
        if (act != null || !queued.isEmpty() || evolved != null && evolved.midway()) return;
        int at = cursor;
        if (evolved != null) evolved.pays(at);         // (GROWTH) mana and Signatures count up as the fight waits, whatever filled them
        for (Unit u : all()) {
            Shown sh = see(u);
            int before = cues.size();
            if (u.hp <= 0) {
                if (!sh.down) down(u, at);
            } else if (sh.plate && !sh.down) {
                if (u.hp != sh.hp) {
                    if (u.hp > sh.hp) put(at, Cue.Kind.NUMBER, "heal", u, null, 0, NONE, u.hp - sh.hp, null);
                    put(at, Cue.Kind.PLATE, "hp", u, null, 0, sh.hp, u.hp, null);
                    sh.hp = u.hp;
                }
                if (Math.rint(u.shield) != Math.rint(sh.shield)) {
                    put(at, Cue.Kind.PLATE, "shield", u, null, 0, Math.rint(sh.shield), Math.rint(u.shield), null);
                }
                sh.shield = u.shield;
                tag(u, at, words(u), false);
                if (u.side == Unit.ENEMIES && !u.intents.isEmpty()) {
                    boolean still = false;
                    for (Intent i : u.intents) still |= text(i).equals(sh.intent);
                    if (!still) put(at, Cue.Kind.PLATE, "intent", u, null, 0, NONE, NONE, text(u.intents.get(u.intents.size() - 1)));
                }
                mana(u, at);
                charge(u, at);
            }
            if (cues.size() > before) {
                nets++;
                netted = cues.get(before).toString();
            }
        }
    }

    /** What the safety net put right last, for whoever has to mend the gap. */
    String netted;

    /** Everything to play since the last call, from time 0. Empty if nothing happened. */
    public Segment take() {
        if (evolved != null) evolved.asked();
        close();
        net();
        if (evolved != null) evolved.net(cursor);
        if (!over) goesOn();
        threaten();
        List<Cue> sorted = new ArrayList<>(cues);
        sorted.sort(Comparator.comparingInt(c -> c.at));        // stable: cues of one moment keep the order they were written in
        int length = Math.max(cursor, hush);                        // a boss's fall may be the last there is
        for (Cue c : sorted) length = Math.max(length, c.at);       // a plate that hides after a fall may come last
        int scene = length;
        sorted = bodies.pass(sorted, length);                       // the poses the bodies hold, told by their plates' words
        if (over && won && opt.walks) {
            sorted = new ArrayList<>(sorted);
            sorted.removeIf(c -> c.at > scene);                     // (a cheer that would be let go of later: the road does that)
        }
        for (Cue c : sorted) length = Math.max(length, c.at);
        Segment seg = new Segment(sorted, beats, length);
        cues.clear();
        beats.clear();
        fresh = false;
        stopEnds = 0;
        hush = 0;
        cursor = 0;
        settleAt = -1;
        fellAt = -1;
        if (evolved != null) evolved.taken();
        return seg;
    }

    // ---- (FOES) the tricks of the lands' creatures

    /** What their tricks show ({@code tricks.json}); null while today's enemies stand there. */
    private final Tricks tricks;
    /** One event of a trick as the rules told it: the health it left whom it is about (-1: it says nothing of it), and how many blows of its action were told before it. */
    record Trick(Tricks.Told told, int left, int blows) { }

    /** What the rules told of them since the last beat, with no action open: it has a beat of its own. */
    private final List<Trick> tricked = new ArrayList<>();
    /** The goblin he has picked up, for the blow that throws it; null: none. */
    private Tricks.Told tosses;
    /** The giant that was set free: it stands with the band and strikes once a round; and when its blow of this beat lands. */
    private Unit freed;

    /**
     * Something a trick did. What it looks like is told with the action it came in, a moment after the blow it answers ({@link #tricksOf}), or
     * with no action open in a beat of its own ({@link #tricksTold}). A creature that joins, hatches or is called back stands in the picture
     * with its health at once, unseen until it arrives.
     */
    @Override
    public void tricked(dev.fragment.rpg.rules.foes.Tricked e) {
        if (tricks == null) return;
        touch(null);
        Tricks.Told t = new Tricks.Told(e.what().key, e.on(), e.other(), e.n(), e.word(), e.over(k.foes()));
        Unit c = comes(t);
        if (c != null) {
            if (!foes.contains(c)) foes.add(c);
            Shown sh = see(c);
            sh.plate = false;
            sh.down = false;
            sh.hp = c.hp;               // one that is called back comes with what it has now
        }
        if (t.event().equals("tosses")) {
            tosses = t;
            return;
        }
        int left = switch (e.what()) {
            case OWN_HURT, HELPS, FED, SERVES -> e.left();
            default -> -1;
        };
        Unit by = t.event().equals("joins") && t.other() != null && t.other().hp > 0 ? t.other() : t.it();      // who brought it, where one of them did
        if (act == null && by == onTurn && DEEDS.contains(t.event())) {
            deed(by);
        }
        Act open = queued.isEmpty() || queued.get(queued.size() - 1).hits.isEmpty() ? act : queued.get(queued.size() - 1);
        if (open == null) tricked.add(new Trick(t, left, 0));
        else open.tricks.add(new Trick(t, left, open.hits.size()));
    }

    /** Whose turn it is; and whose trick has changed by the action that is only now begun. */
    private Unit onTurn, telling;

    /** What a creature did with its turn where it struck nobody: the rules tell of the outcome alone. */
    private static final Set<String> DEEDS = Set.of("kneels", "chants", "spores", "rings", "goes under", "finds nobody", "serves", "calls back", "nobody to call", "packs", "leaves", "rests", "hatches", "joins",
            "rises", "looks round", "sprout lost");

    /** Such a turn is an action like any other: its move is named, it gathers and lets go, and what came of it is seen as that lands. */
    private void deed(Unit e) {
        String shown = see(e).intent;
        if (shown == null) return;
        dev.fragment.rpg.rules.Skill s = k.foes().move(shown.contains(" > ") ? shown.substring(0, shown.indexOf(" > ")) : shown);
        if (s != null && s.kind == Skill.Kind.ATTACK) {         // one that shows two moves: the other is this one
            s = null;
            for (Intent i : e.intents) if (i.skill.kind != Skill.Kind.ATTACK) s = i.skill;
        }
        if (s != null) action(e, s, null);
    }

    /** Whom this event brings in: who joins, what a larva becomes, a fallen one that is called back; null for none. */
    private static Unit comes(Tricks.Told t) {
        return switch (t.event()) {
            case "joins" -> t.it();
            case "hatches", "calls back" -> t.other();
            default -> null;
        };
    }

    /**
     * What was told of tricks since the last beat, one after another. Then what stands of every creature's trick, and its word on its plate,
     * are brought to its state now.
     */
    private void tricksTold() {
        if (tricks == null) return;
        int from = begin(0), t = from, n = 0;
        Map<Unit, Integer> free = new IdentityHashMap<>();
        for (Trick x : tricked) {
            int at = Math.max(from + APART * n++, free.getOrDefault(x.told.it(), 0));
            int over = trick(x, at);
            free.put(x.told.it(), Math.max(at + actions.small("trick", opt.speed), x.told.event().equals("hatches") ? over : 0));
            t = Math.max(t, over);
        }
        swung = -1;
        if (freed != null) tag(freed, t, Set.of(), false);
        for (Unit e : foes) stands(e, from);
        if (tricked.isEmpty()) return;
        tricked.clear();
        end("tricks", null, null, from, t - from, -1);
    }

    /** How long one that strikes out of the ground takes to come up, ms. */
    static final int ERUPTS = 240;

    /** How long into its scene the freed giant sets out, ms. */
    static final int CROSSES = 1100;

    /** How far apart what is told of several bodies in one beat begins, ms: one is seen after the other, and nobody waits long. */
    static final int APART = 130;

    /** How long after its blow what a trick does with it begins, ms: the blow is seen first, and that one brings the other. */
    static final int ANSWERS = 100;

    /** What an action's blows did to tricks, each a moment after its blow; what is told of one body comes one after another. Returns when the last is over. */
    private int tricksOf(Act x, java.util.function.IntUnaryOperator blow) {
        Map<Unit, Integer> free = new IdentityHashMap<>();
        int end = 0;
        boolean waits = false;
        for (Trick t : x.tricks) {
            if (waits) {                            // it comes after the scene that this blow has brought on
                tricked.add(t);
                continue;
            }
            int at = Math.max(blow.applyAsInt(t.blows) + ANSWERS, free.getOrDefault(t.told.it(), 0));
            if (hush > at && (comes(t.told) != null || t.told.event().equals("rubble"))) at = hush;       // a boss is falling: who climbs out of it waits
            waits = t.told.event().equals("freed");
            end = Math.max(end, trick(t, at));
            free.put(t.told.it(), at + actions.small("trick", opt.speed));
        }
        x.tricks.clear();
        return end;
    }

    /**
     * One event of a trick, shown from a moment on: its marks, sounds, words and moves ({@link Tricks#moment}); whoever comes in arrives as what
     * a splitting elite leaves does; the health it left; and what stands of it. Returns when it is over.
     */
    private int trick(Trick x, int at) {
        Tricks.Told t = x.told;
        Unit c = comes(t);
        int end = at + actions.small("trick", opt.speed);
        if (c != null && c.hp > 0) {
            arrive(c == t.it() ? t.other() : t.it(), List.of(c), at - actions.small("arrive", 1), tricks.comes(c));
            end = Math.max(end, arrived());
        }
        if (t.event().equals("helps") && freed != null) at = helps(t, at);
        cues.addAll(tricks.moment(t, party, foes, at));
        switch (t.event()) {
            case "falls to his knees" -> moment(t.it(), Moments.KNEELS);
            case "rises" -> moment(t.it(), Moments.RISES);
            case "enough" -> moment(t.it(), Moments.ENOUGH);
            case "leaves" -> see(t.it()).down = true;               // it ran off: nothing more is asked of its body
            case "freed" -> {                                       // its plate goes, its body walks over and stays
                freed = t.it();
                Shown sh = see(freed);
                put(at, Cue.Kind.PLATE, "hp", freed, null, 0, sh.hp, 0, null);
                put(at + 60, Cue.Kind.PLATE, "hide", freed, null, 0, NONE, NONE, null);
                sh.hp = 0;
                sh.plate = false;
                sh.down = true;
                safe(freed, at);
                if (!moment(freed, Moments.FREED)) put(at + 500, Cue.Kind.MOVE, "crosses", freed, null, 2300, NONE, NONE, null);
            }
            default -> { }
        }
        if (x.left >= 0) left(t.event().equals("serves") ? t.other() : t.it(), x.left, t.event().equals("fed") || t.event().equals("serves") ? at + 520 : at);
        stands(t.it(), at);
        if (t.other() != null && t.other().side == Unit.ENEMIES) stands(t.other(), at);
        return end;
    }

    /** The health an event left somebody, on its plate; at nothing it falls. */
    private void left(Unit u, int hp, int at) {
        Shown sh = see(u);
        if (sh.down || sh.hp == hp) return;
        put(at, Cue.Kind.PLATE, "hp", u, null, 0, sh.hp, hp, null);
        put(at + 60, Cue.Kind.PLATE, "drain", u, null, actions.steps * actions.stepMs, NONE, NONE, null);
        sh.hp = hp;
        if (hp <= 0) down(u, at);
    }

    /** What stands of a creature's trick, and the trick's own word on its plate, as the rules have them now. */
    private void stands(Unit e, int at) {
        if (e == null || e.side != Unit.ENEMIES || e == telling) return;
        cues.addAll(tricks.holds(e, e.hp > 0 ? stateOf(e) : null, party, foes, at));
        Shown sh = see(e);
        if (sh.down || !sh.plate || e.hp <= 0) return;
        String now = dev.fragment.rpg.rules.foes.Tricks.word(e), was = null;
        for (String w : sh.words) if (Character.isUpperCase(w.charAt(0))) was = w;
        if (java.util.Objects.equals(now, was)) return;
        if (was != null) flag(e, at, was, false);
        if (now != null) flag(e, at, now, true);
    }

    /** The freed giant's blow, once a round, over everybody it is told of in one beat: it swings with the first, and all are struck as it lands. */
    private int helps(Tricks.Told t, int at) {
        if (cursor != swung) {
            Clips.Clip c = clips.of(freed, "attack", "Mountain Slam", 0);
            swung = cursor;
            swingAt = at + (c == null || c.contact() <= 0 ? 400 : c.contact());
            put(at, Cue.Kind.CLIP, "attack", freed, null, 0, NONE, NONE, c == null ? null : c.name());
        }
        return swingAt;
    }

    /** The beat its last blow belongs to (its cursor), and when that blow lands. */
    private int swung = -1, swingAt;

    /** Its trick as the rules have it now. */
    private static Tricks.State stateOf(Unit e) {
        if (e.trk == null || e.tk == null) return null;
        Intent it = e.intents.isEmpty() ? null : e.intents.get(0);
        return new Tricks.State(e.trk.id, e.tk.on, e.tk.n, e.tk.left, e.tk.what, e.tk.who, it == null ? null : it.skill.name, it == null ? null : it.target);
    }

    // ---- what the fight reports

    /** (GROWTH) What a card, a form or a trophy did ({@link Evolved}). */
    @Override
    public void grew(dev.fragment.rpg.rules.growth.Grew e) {
        if (evolved != null) evolved.told(e);
    }

    @Override
    public void round(int number) {
        if (evolved != null) evolved.whole();
        close();
        if (fresh && number == 1) open();
        if (evolved != null) evolved.round(number, cursor);
        roundAt = begin(0);
        roundShown = 0;
        put(roundAt, Cue.Kind.PANEL, "strip", null, null, 0, NONE, number, "round " + number);
        sound(roundAt, "round", 0, null);
        closeUp(roundAt);
    }

    /** How many enemies stood as the last round opened; -1 before the first. */
    private int stood = -1;

    /**
     * As a round opens and fewer of the enemies stand than when the last one did, those that are left close up, and the picture comes nearer to them (Dec 23:
     * ten of the fourteen rounds of Angel's first mini-boss were one small Brute at the edge of an empty meadow). Nobody else moves then.
     */
    private void closeUp(int at) {
        int stand = 0;
        for (Unit e : foes) if (e.hp > 0 && !see(e).down) stand++;
        boolean fewer = stand < stood && stand > 0;
        stood = stand;
        if (!fewer) return;
        put(at, Cue.Kind.MOVE, "closeUp", null, null, actions.small("regroup", 1), NONE, NONE, null);
        put(at + Actions.TICK, Cue.Kind.CAMERA, "overview", null, null, actions.cameraReturn, NONE, NONE, null);
    }

    @Override
    public void shows(Unit enemy, Intent intent) {
        String text = intent.skill.name + (intent.target == null ? "" : " > " + intent.target.name);
        touch(null);
        if (act != null) {                      // its next move after acting, or a move a Taunt has turned
            act.showsWho.add(enemy);
            act.showsWhat.add(text);
            act.showsIt.add(intent);
        } else if (roundAt >= 0) {              // the round opens: one after another
            int at = roundAt + roundShown++ * actions.small("intent", 1);
            put(at, Cue.Kind.PLATE, "intent", enemy, null, 0, NONE, NONE, text);
            omenShown(enemy, intent, at);
        } else {                                // after a lost action: it shows a new move
            int at = lastTick == enemy ? lastTickAt + 300 : cursor;
            put(at, Cue.Kind.PLATE, "intent", enemy, null, 0, NONE, NONE, text);
            omenShown(enemy, intent, at);
        }
    }

    /** (B1) An Omen begins: its name is said over its maker as it is shown, and its plate says it winds up. */
    private void omenShown(Unit enemy, Intent intent, int at) {
        if (!intent.told) return;
        say(at, enemy, intent.skill.name);
        tells(enemy, at);
        moment(enemy, Moments.TOLD);
    }

    /** (B1) The blow just told broke the target's Omen: "Broken" is said over it where a reaction's name is said. */
    @Override
    public void omenBroken(Unit enemy, Intent omen) {
        touch(null);
        Hit h = lastHit(enemy);
        if (h != null) {
            h.omenWord = BROKEN;
            return;
        }
        int at = begin(0);              // broken with no blow: it falls to its knees all the same
        clip(at, "break", enemy, null, 0);
        say(at, enemy, BROKEN, actions.small("broken", 1));
        safe(enemy, at);
    }

    /**
     * (B1, B4) Bloat filled: the move he shows stays, and Burst is his next showing. "Bloated" is said over him where a
     * reaction's name is said; his plate says "bloated" until Burst is shown (then the ordinary showing says its name).
     */
    @Override
    public void bloats(Unit brute) {
        touch(null);
        Hit h = lastHit(brute);
        if (h != null) h.omenWord = "Bloated";
        else say(begin(0), brute, "Bloated");
    }

    /** (B1) A broken Omen's turn: its maker does nothing, told as a lost action is ("Broken"). */
    @Override
    public void omenFizzles(Unit enemy, Intent omen) {
        lost(enemy, BROKEN, "breaks " + enemy.name);
    }

    /** (B1) An Omen still winding waits a turn more. */
    @Override
    public void windsUp(Unit enemy, Intent omen) {
        lost(enemy, WINDS_UP, "winds up " + enemy.name);
    }

    private static final String BROKEN = "Broken", WINDS_UP = "Winds up";
    /** How long the fight waits for one that gets up from its knees, ms at most: the rest of it plays on under what follows. */
    private static final int RISE = 1200;

    /** (B1) A Stagger cancelled the witch's Chant. */
    @Override
    public void chantCut(Unit witch, Skill chant) {
        lost(witch, "Chant cancelled", "chant cancelled " + witch.name);
    }

    /** (B1) The witch's Chant: her move's name, a cast, and "Chanting" on her plate until her next turn. */
    @Override
    public void chants(Unit witch, Skill chant) {
        closeTurn();
        closeActs();
        int at = begin(0);
        int length = actions.small("sip", opt.speed);
        put(at, Cue.Kind.PANEL, "skill-name", witch, null, length, NONE, NONE, chant.name);
        clip(at, "cast", witch, chant.name, 0);
        say(at, witch, chant.name);
        sound(at, "windup", 0, null);
        sync(witch, at + 300);
        tells(witch, at + 300);
        end(chant.name + ": " + witch.name, witch, null, at, length, -1);
    }

    /** A turn that does nothing, told as a lost action is: dazed, a word over it, the strip on. */
    private void lost(Unit unit, String word, String beat) {
        closeTurn();
        if (evolved != null) closeActs();
        int at = begin(0);
        int length = actions.small("stagger", opt.speed);
        // what it does with its turn: up from its knees when its blow was broken, wound up still while it winds up; else dazed
        Clips.Clip own = word.equals(BROKEN) ? pick(unit, "rise", null) : null;
        if (own != null) {
            put(at, Cue.Kind.CLIP, "rise", unit, null, 0, NONE, NONE, own.name());
            length = Math.max(length, Math.min(own.ms(), RISE));
        } else if (!word.equals(WINDS_UP) || bodies.pose(unit, words(unit)) == null) {
            clip(at, "dazed", unit, null, 0);
        }
        say(at, unit, word);
        sound(at, "stagger", 0, null);
        sync(unit, at);
        tells(unit, at);
        put(at + length / 2, Cue.Kind.PANEL, "strip", null, null, 0, NONE, NONE, "next");
        lastTick = unit;
        lastTickAt = at;
        end(beat, unit, null, at, length, -1);
    }

    @Override
    public void turn(Unit unit, boolean first) {
        if (evolved != null) evolved.whole();
        close();
        if (evolved != null) evolved.turn(unit, cursor);
        onTurn = unit;
        turnUnit = unit;
        turnAt = begin(actions.turnLead);
    }

    @Override
    public void regenerates(Unit unit) {
        boolean opening = turnUnit == unit;
        closeTurn();                    // the turn's opening shows the health it gained
        if (evolved != null) closeActs();
        int at = opening ? turnOpenedAt : cursor;
        say(at, unit, "Regenerates");
    }

    @Override
    public void burn(Unit unit, int damage) {
        Shown sh = see(unit);
        if (evolved != null) {
            closeActs();                        // (GROWTH) the ground it stands on bit it first
            evolved.burns(unit);
        }
        int from = sh.hp;
        closeTurn();
        sh.hp = unit.hp;
        int at = begin(0);
        put(at, Cue.Kind.NUMBER, "burn", unit, null, 0, NONE, damage, null);
        if (!opt.reduced) put(at, Cue.Kind.TINT, "fire", unit, null, actions.tint > 0 ? actions.tint : 100, NONE, NONE, null);
        if (unit.hp > 0) hurt(at, "hurt-burn", hurtRole(unit, "hurt-burn"), unit);
        sound(at, "burn", 0, null);
        put(at, Cue.Kind.PLATE, "hp", unit, null, 0, from, unit.hp, null);
        put(at, Cue.Kind.PLATE, "drain", unit, null, actions.steps * actions.stepMs, NONE, NONE, null);
        lastTick = unit;
        lastTickAt = at;
        end("burn " + unit.name, unit, null, at, actions.small("burn", opt.speed), -1);
        half(unit, unit.hp);
    }

    /**
     * A card painted (Rules.CARDS): its line ("Mage's Scorch") is said over its holder where a reaction's is, at the
     * blow's answer when a blow of the action in hand carries it, else at once.
     */
    @Override
    public void painted(Unit holder, String card, String what) {
        Act a = !queued.isEmpty() ? queued.get(queued.size() - 1) : act;
        if (a != null && !a.hits.isEmpty()) {
            Hit h = a.hits.get(a.hits.size() - 1);
            // (R5) what this row mended: the health or shield that rose since the blow's rules were last taken
            Snap was = recent != null ? recent.snap : h.snap;
            if (was != null) {
                for (Unit u : all()) {
                    Integer hp = was.hp.get(u);
                    Double sd = was.shield.get(u);
                    if (hp != null && (u.hp > hp || sd != null && u.shield > sd)) h.mends.add(new Mend(h.paintBy.size(), u, u.hp, u.shield));
                }
            }
            touch(null);
            h.paintBy.add(holder);
            h.paintCard.add(card);
            return;
        }
        touch(null);
        int at = begin(0);
        say(at, holder, holder.name + "'s " + card);
        // (R5) no blow to tell it with (Grudge's mark on the enemy that swings, Shield Wall's shield as the dice are cast):
        // what it changed shows with its word
        for (Unit u : all()) {
            Shown sh = see(u);
            if (sh.down || !sh.plate) continue;
            if (u.hp > sh.hp) mended(at, u, u.hp, sh.shield);
            if (u.shield > sh.shield) mended(at, u, sh.hp, u.shield);
        }
        told(snapAll(), at, a != null ? a.actor : null, true);
    }

    /** (R5) A card's mend shown: the heal with its number, a shield that rose. */
    private void mended(int at, Unit u, int hp, double shield) {
        Shown sh = see(u);
        if (sh.down || !sh.plate) return;
        if (hp > sh.hp) {
            put(at, Cue.Kind.NUMBER, "heal", u, null, 0, NONE, hp - sh.hp, null);
            put(at, Cue.Kind.PLATE, "hp", u, null, 0, sh.hp, hp, null);
            sh.hp = hp;
        }
        if (shield > sh.shield) {
            put(at, Cue.Kind.EFFECT, "shield", u, null, 0, NONE, NONE, null);
            put(at, Cue.Kind.PLATE, "shield", u, null, 0, Math.rint(sh.shield), Math.rint(shield), null);
            sh.shield = shield;
        }
    }

    @Override
    public void reaction(dev.fragment.rpg.rules.React rx, String laid, Unit striker, Unit target) {
        touch(null);
        Hit h = lastHit(target);
        if (h == null) {
            say(begin(0), striker, rx.label);
            return;
        }
        h.reactBy = striker;
        h.reacted = rx.label;
    }

    @Override
    public void element(Unit attacker, Unit target, int w) {
        touch(null);
        Hit h = lastHit(target);
        if (h != null) h.elementWord = w > 0 ? "Weak" : "Resisted";
    }

    /** Sunburst: the Burn left lands at once, told as a second landing. */
    @Override
    public void burst(Unit target, int damage) {
        touch(null);
        Hit h = lastHit(target);
        if (h == null) return;
        again(h, "Sunburst", damage, target, null);
    }

    @Override
    public void dazzled(Unit target) {
        touch(null);
        Hit h = lastHit(target);
        if (h != null) h.dazzled = true;
    }

    /** A card's skip: the unit loses its action, told as a cowering is. */
    @Override
    public void skips(Unit unit) {
        closeTurn();
        if (evolved != null) closeActs();
        int at = begin(0);
        clip(at, "dazed", unit, null, 0);
        say(at, unit, "Loses its action");
        sound(at, "stagger", 0, null);
        sync(unit, at);
        int length = actions.small("stagger", opt.speed);
        put(at + length / 2, Cue.Kind.PANEL, "strip", null, null, 0, NONE, NONE, "next");
        lastTick = unit;
        lastTickAt = at;
        end("loses its action " + unit.name, unit, null, at, length, -1);
    }

    /** A creature a Daybreak holds spends its turn cowering: its action is lost, as a Stagger's was under rules v0.3. */
    @Override
    public void cowers(Unit unit) {
        closeTurn();
        if (evolved != null) closeActs();
        int at = begin(0);
        clip(at, "dazed", unit, null, 0);
        say(at, unit, "Cowers");
        sound(at, "stagger", 0, null);
        sync(unit, at);
        int length = actions.small("stagger", opt.speed);
        put(at + length / 2, Cue.Kind.PANEL, "strip", null, null, 0, NONE, NONE, "next");
        lastTick = unit;
        lastTickAt = at;
        end("cowers " + unit.name, unit, null, at, length, -1);
    }

    @Override
    public void potion(Unit member) {
        closeTurn();
        closeActs();
        Shown sh = see(member);
        int at = begin(0);
        clip(at, "drink", member, null, 0);
        sound(at, "sip", 0, null);
        put(at + 300, Cue.Kind.NUMBER, "heal", member, null, 0, NONE, member.hp - sh.hp, null);
        put(at + 300, Cue.Kind.PLATE, "hp", member, null, 0, sh.hp, member.hp, null);
        put(at + 300, Cue.Kind.PANEL, "potions", null, null, 0, NONE, NONE, null);
        sh.hp = member.hp;
        end("sip " + member.name, member, null, at, actions.small("sip", opt.speed), -1);
    }

    /**
     * A class power. Grit and Draw Deep are quick (the member still acts) and have mended already; an Onrush opens a
     * second action this turn. A Daybreak is the action: a roll against each undead, built once the roll is told.
     */
    @Override
    public void power(Unit member, UnitDef.Power power) {
        closeTurn();
        closeActs();
        if (power == UnitDef.Power.DAYBREAK) {
            act = new Act();
            act.actor = member;
            act.power = power;
            return;
        }
        quick(member, power);
    }

    /** A quick class power's beat: Grit, Draw Deep, an Onrush declared; (R6) the Skald's Encore. */
    private void quick(Unit member, UnitDef.Power power) {
        int at = begin(0);
        int length = actions.small("sip", opt.speed);
        put(at, Cue.Kind.PANEL, "skill-name", member, null, length, NONE, NONE, power.label);
        clip(at, switch (power) {
            case GRIT -> "guard";
            case ONRUSH -> "windup";
            default -> "cast";
        }, member, power.label, length);
        say(at, member, power.label);
        sound(at, power == UnitDef.Power.GRIT ? "guard" : "windup", 0, null);
        sync(member, at + 300);         // Grit's health, Draw Deep's mana
        end(power.label + ": " + member.name, member, null, at, length, -1);
    }

    @Override
    public void guard(Unit member) {
        closeTurn();
        closeActs();
        act = new Act();
        act.actor = member;
    }

    @Override
    public void action(Unit actor, Skill skill, Unit target) {
        if (evolved != null && evolved.within(actor, skill, target)) return;       // (GROWTH) an enemy called out, inside his move
        telling = tricks != null ? actor : null;        // (FOES) what the action has changed of its trick is seen as it lands, not before
        closeTurn();
        List<Evolved.Note> foreword = evolved == null ? null : evolved.foreword(actor);
        closeActs();                    // an Onrush's first action, told before its second
        telling = null;
        act = new Act();
        act.actor = actor;
        act.skill = skill;
        act.target = target;
        if (evolved != null) evolved.opens(act, foreword);
    }

    @Override
    public void rolled(Roll roll) {
        Refrain rf = sung;
        sung = null;
        Act a = evolved != null ? evolved.forRoll(roll, forRoll(roll)) : forRoll(roll);
        if (a == null) return;
        a.roll = roll;
        a.thrown = Throw.of(k, roll);
        if (a.skill == null) a.skill = roll.skill;
        if (rf != null) {               // (R6) the Refrain logged just before: it answers this roll
            a.refrain = rf;
            singing.add(a);
        }
    }

    @Override
    public void miss(Roll roll, Roll.Reading reading) {
        Act a = ofRoll(roll);
        if (a == null) return;
        Hit h = new Hit();
        h.target = reading.target;
        h.miss = true;
        h.degree = Dice.MISS;
        h.kept = reading.kept;
        h.word = "Miss " + reading.kept;
        a.hits.add(h);
        told(h);
    }

    @Override
    public void hit(Roll roll, Roll.Reading reading, int damage, double soaked, boolean sidestepped) {
        Act a = ofRoll(roll);
        if (a == null) return;
        Unit target = reading.target;
        Hit h = new Hit();
        h.target = target;
        h.damage = damage;
        h.soaked = soaked;
        h.degree = sidestepped ? Dice.GRAZE : reading.degree;
        h.crit = h.degree == Dice.CRIT;
        h.kept = reading.kept;
        h.word = (sidestepped ? "Sidestep" : word(h.degree)) + " " + reading.kept;
        h.hpAfter = target.hp;
        h.shieldAfter = target.shield;
        a.hits.add(h);
        told(h);
    }

    /** A Crusader's smite: the hit's word says so (a quick pass: the art waits, Angel, Dec 12). */
    @Override
    public void hit(Roll roll, Roll.Reading reading, int damage, double soaked, boolean sidestepped, boolean smitten) {
        hit(roll, reading, damage, soaked, sidestepped);
        if (!smitten) return;
        Hit h = lastHit(reading.target);
        if (h != null) h.word = (h.crit ? "Crit smite " : "Smite ") + reading.kept;
    }

    /**
     * The whole blow as the rules read it: a painted crit or an Icebreak makes the hit a crit, and its word says so
     * ("Crit 15"), as the text log's does; a guard's free sidestep reads as a sidestep.
     */
    @Override
    public void hit(Roll roll, Roll.Reading reading, int damage, double soaked, boolean sidestepped, boolean smitten, boolean paintedCrit,
                    double more, boolean reactedCrit, boolean guarded) {
        hit(roll, reading, damage, soaked, sidestepped || guarded, smitten);
        if (!paintedCrit && !reactedCrit) return;
        Hit h = lastHit(reading.target);
        if (h == null || h.degree == Dice.CRIT) return;
        h.degree = Dice.CRIT;
        h.crit = true;
        h.word = (smitten ? "Crit smite " : word(Dice.CRIT) + " ") + reading.kept;
    }

    /**
     * A creature an Ice Mage chilled rolled low: frozen in its swing, its action is lost. It plays as a miss on its
     * target with that word, so the die and what it did read as any blow's do.
     */
    @Override
    public void frozen(Roll roll) {
        Act a = ofRoll(roll);
        if (a == null || roll.readings.isEmpty()) return;
        Roll.Reading r = roll.readings.get(0);
        Hit h = new Hit();
        h.target = r.target;
        h.miss = true;
        h.degree = Dice.MISS;
        h.kept = r.kept;
        h.word = "Frozen " + r.kept;
        a.hits.add(h);
        told(h);
    }

    /** (THINGS) A blow that landed and does nothing: it plays as a miss with that word, as a frozen one does. */
    @Override
    public void nothing(Roll roll, Roll.Reading r, boolean crit) {
        Act a = ofRoll(roll);
        if (a == null) return;
        Hit h = new Hit();
        h.target = r.target;
        h.miss = true;
        h.degree = Dice.MISS;
        h.kept = r.kept;
        h.word = "Nothing " + r.kept;
        a.hits.add(h);
        told(h);
    }

    /** The Seer placed a kept die on an enemy's next roll: a word over it as her turn opens. */
    @Override
    public void placed(Unit seer, int die, Unit enemy, Intent shown) {
        boolean opening = turnUnit == seer;
        closeTurn();
        if (evolved != null) closeActs();
        int at = opening ? turnOpenedAt : cursor;
        say(at, enemy, "Seer's " + die);
    }

    /** A style's set faces put a keyword on: it shows as the move's own keyword does. */
    @Override
    public void byFace(Unit caster, Unit target, Skill.Keyword keyword, int face) {
        touch(null);
        keyword(target, keyword, true);
    }

    @Override
    public void held(Roll roll, Roll.Reading reading, boolean cowers) {
        Act a = ofRoll(roll);
        if (a == null) return;
        Hit h = new Hit();
        h.target = reading.target;
        h.hold = true;
        h.held = cowers;
        h.degree = reading.degree;
        h.kept = reading.kept;
        h.word = (cowers ? "Cowers" : reading.degree < Dice.HIT ? "Resists" : roll.skill.grown() ? "Dazzled" : "Stands") + " " + reading.kept;
        a.hits.add(h);
        told(h);
    }

    @Override
    public void keyword(Unit target, Skill.Keyword keyword, boolean applied) {
        touch(null);
        Hit h = lastHit(target);
        if (h == null) return;
        h.kw = keyword;
        h.applied = applied;
    }

    @Override
    public void numbed(Unit member) {
        touch(null);
        Hit h = lastHit(member);
        if (h != null) h.numbed = true;
    }

    @Override
    public void standsBack(Unit unit) {
        touch(null);
        Hit h = lastHit(unit);
        if (h != null) h.standsBack = true;
    }

    @Override
    public void vigil(Unit healer, Unit member, int amount) {
        touch(null);
        Hit h = lastHit(member);
        if (h == null) return;
        h.vigil = healer;
        h.mend = amount;
        h.mendHp = member.hp;
        h.vigilMana = (int) Math.floor(healer.mana);
    }

    @Override
    public void afterglow(Unit mage, Unit target, int damage) {
        afterglow(mage, target, damage, null);
    }

    /** (R5) An Afterglow a card fired (Spark Tap): it lands as the Mage's does, and the card's name is said over its holder. */
    @Override
    public void afterglow(Unit mage, Unit target, int damage, String card) {
        touch(target);
        Hit h = lastHit(target);
        if (h == null) return;
        Again a = again(h, "Afterglow", damage, target, null);
        a.by = mage;
        a.card = card;
    }

    /**
     * (R5) A card's Burn tick (Scorch, Magma Tide): its number lands on the blow's target with the card's word, as an
     * Afterglow's second landing does, and a tick that takes the last of its health puts it down there.
     */
    @Override
    public void ticked(Unit holder, String card, Unit target, int damage) {
        touch(null);
        Hit h = lastHit(target);
        if (h == null) {                // no blow to tell it with: at once, as a Burn at a turn's start is
            Shown sh = see(target);
            int at = begin(0);
            say(at, holder, holder.name + "'s " + card);
            put(at, Cue.Kind.NUMBER, "burn", target, null, 0, NONE, damage, null);
            put(at, Cue.Kind.PLATE, "hp", target, null, 0, sh.hp, target.hp, null);
            sh.hp = target.hp;
            return;
        }
        Again a = again(h, "Burn", damage, target, "burn");
        for (int i = h.paintBy.size() - 1; i >= 0; i--) {       // the card's word it lands with (painted() came first)
            if (h.paintBy.get(i) == holder && h.paintCard.get(i).equals(card)) {
                a.paint = i;
                break;
            }
        }
    }

    /** (R5) A card lifted a mark (Grudge): its name is said as a painted card's is, and the word leaves the plate with it. */
    @Override
    public void unmarked(Unit holder, String card, Unit target) {
        touch(null);
        Hit h = lastHit(target);
        if (h == null) {
            int at = begin(0);
            say(at, holder, holder.name + "'s " + card);
            told(snapAll(), at, null, true);
            return;
        }
        h.paintBy.add(holder);
        h.paintCard.add(card);
    }

    /** (R5) The Fire Mage's kill passed its Burn on: it goes on the new plate with the blow that killed, as a Burn left behind. */
    @Override
    public void spreads(Unit from, Unit to) {
        touch(null);
    }

    private Again again(Hit h, String word, int dmg, Unit target, String element) {
        Again a = new Again();
        if (evolved != null) {          // (GROWTH) told in its place among what cards and forms did
            evolved.again(word, dmg, target, element);
            return a;
        }
        a.word = word;
        a.dmg = dmg;
        a.hp = target.hp;
        a.shield = target.shield;
        a.element = element;
        h.again.add(a);
        return a;
    }

    /** (R3) The Ranger's Follow Shot: her Strike plays after the move is whole, as an action of its own, as Payback's does. */
    @Override
    public void followShot(Unit ranger) {
        if (evolved != null) return;    // (GROWTH) it is a free blow there, told as one: a throw of the move it answers
        touch(null);
        answered();
        Act fs = new Act();
        fs.actor = ranger;
        fs.payback = true;
        fs.answer = "Follow Shot";
        queued.add(fs);
    }

    /**
     * (R4) A card's free Strike: the striker's Strike plays after the move is whole, as an action of its own, as Payback's
     * and the Follow Shot do, through the striker's own Strike plan; the card is said over the striker as it gathers.
     */
    @Override
    public void freeStrike(Unit striker, String card) {
        touch(null);
        answered();
        Act fs = new Act();
        fs.actor = striker;
        fs.free = true;
        fs.answer = FREE_STRIKE;
        fs.card = card;
        queued.add(fs);
    }

    /** (R3) Quarry: no blow, a mark thrown at the enemy; its word goes on that plate as the mark lands. */
    @Override
    public void quarry(Unit ranger, Skill skill, Unit target) {
        action(ranger, skill, target);
    }

    /** (R3) Steady on this shot: said over her as the shot gathers, as a class power's name is. */
    @Override
    public void steady(Unit ranger) {
        if (act != null && act.actor == ranger) act.steadied = true;
        else say(begin(0), ranger, UnitDef.Power.STEADY.label);
    }

    /** (R3) Kill Draw: a kill readied her next shot's second die; "Kill Draw" is said over her after the blow that killed. */
    @Override
    public void killDraw(Unit ranger, double back) {
        touch(null);
        Hit h = null;
        for (int i = queued.size() - 1; i >= -1 && h == null; i--) {
            Act a = i >= 0 ? queued.get(i) : act;
            if (a != null && a.actor == ranger && !a.hits.isEmpty()) h = a.hits.get(a.hits.size() - 1);
        }
        if (evolved != null) h = evolved.lastBy(ranger);
        if (h == null) {
            say(begin(0), ranger, "Kill Draw");
            return;
        }
        h.sayBy.add(ranger);
        h.sayWord.add("Kill Draw");
    }

    /**
     * (R6) The Skald's Refrain rolled a failed party roll again (REFRAIN 2). Logged before the roll is told: it is kept
     * until rolled() gives it its move, which tells it (build): the first die failing, "Refrain" over her, the second die,
     * and the blow read on the die that stands.
     */
    @Override
    public void refrainAgain(Unit skald, int die, boolean stands, int left) {
        sung = new Refrain(skald, die, stands, left);
    }

    /** (R6) S1's Refrain, a d4 on a roll 1 to 4 short (REFRAIN 1, which the game does not play): the same word, and no more. */
    @Override
    public void refrain(Unit skald, int d4, boolean hit, int left) {
        sung = new Refrain(skald, 0, hit, left);
    }

    /** (R6) Her hit fed the pool: the blow told last takes it, so her plate's Verses move at its answer. */
    @Override
    public void verseFed(Unit skald, int verses) {
        touch(null);
    }

    /**
     * (R6) War Chant or Anthem sung, Encore taken. The rules log no action for the two songs, only this: each is played
     * as the move it is (the party's, Anthem with its title), and her Verses move as it lands. Encore is a quick power,
     * told as Grit and Draw Deep are.
     */
    @Override
    public void verses(Unit skald, String what, int verses) {
        if (what.equals(UnitDef.Power.ENCORE.label)) {
            closeTurn();
            closeActs();
            quick(skald, UnitDef.Power.ENCORE);
            return;
        }
        Skill s = skald.sig != null && skald.sig.name.equals(what) ? skald.sig : null;
        for (Skill o : skald.kit) if (s == null && o.name.equals(what)) s = o;
        if (s == null) {                // not hers by that name: told by the next sync
            touch(null);
            return;
        }
        action(skald, s, null);
    }

    /** The Warrior answers a clumsy blow: his Strike plays after the blow, as an action of its own. */
    @Override
    public void payback(Unit warrior, Unit attacker) {
        if (evolved != null) return;    // (GROWTH) as a Follow Shot is
        touch(null);
        answered();
        Act pb = new Act();
        pb.actor = warrior;
        pb.target = attacker;
        pb.payback = true;
        queued.add(pb);
    }

    @Override
    public void fell(Unit unit) {
        touch(null);
        if (see(unit).down) return;     // (R5) told already: a vengeful elite's blow put it down
        if (evolved != null && evolved.fell(unit)) return;         // (GROWTH) what growth told last of it took it
        Hit h = lastHit(unit);
        if (h != null) {
            h.fell = true;
            return;
        }
        for (Hit v : openHits()) {      // (R5) a vengeful elite's blow as it fell took the last of its killer's health:
            if (v.venged == unit) {     // the killer falls after that blow, not as the move begins
                v.vengeFell = true;
                return;
            }
        }
        int at = lastTick == unit ? lastTickAt : cursor;        // the Burn took it
        down(unit, at);
    }

    @Override
    public void vengeance(Unit dying, Unit killer, int damage) {
        if (evolved != null) {          // (GROWTH) told in its place among what cards and forms did
            evolved.venges(dying, killer, damage);
            return;
        }
        touch(killer);
        Hit h = lastHit(dying);
        if (h == null) {                // (R5) its fall is told on its own (a Follow Shot's flip came first): so is its blow
            h = new Hit();
            h.venged = killer;
            h.venge = damage;
            h.vengeHp = killer.hp;
            h.vengeFell = killer.hp <= 0;
            int at = lastTick == dying ? lastTickAt : cursor;
            venge(h, at);
            end("vengeance " + dying.name, dying, null, at, 400 + (h.vengeFell ? 300 + actions.small("fall", 1) : 400), -1);
            return;
        }
        h.venged = killer;
        h.venge = damage;
        h.vengeHp = killer.hp;
        h.vengeFell = killer.hp <= 0;
    }

    /**
     * A splitting elite left two smaller ones. They join the picture with their health, unseen until they arrive where
     * it fell (arrive): after the blow that put it down, or at once if a Burn took it.
     */
    @Override
    public void split(Unit dying, List<Unit> left) {
        touch(null);
        for (Unit u : left) {
            if (!foes.contains(u)) foes.add(u);
            see(u).plate = false;
        }
        Evolved.Note by = evolved == null ? null : evolved.took(dying);
        if (by != null) {
            by.split = List.copyOf(left);
            return;
        }
        Hit h = lastHit(dying);
        if (h != null) {
            h.split = List.copyOf(left);
            return;
        }
        int at = lastTick == dying ? lastTickAt : cursor;        // as fell() put it down
        arrive(dying, List.copyOf(left), at);
        cursor = Math.max(cursor, splitEnd);                     // nothing else starts while they take their seats
        settleAt = Math.max(settleAt, splitEnd);
        splitEnd = -1;
    }

    @Override
    public void stoodUp(Unit member) {
        touch(null);
        if (act != null) act.stood.add(member);
    }

    @Override
    public void ended(boolean win) {
        if (evolved != null) evolved.whole();
        close();
        int at = begin(0);
        // what the fight has put on bodies, on the ground and beside the band goes as the last enemy falls: the scene of the victory begins with none of it (Dec 24)
        int bare = win && fellAt >= 0 ? Math.min(at, fellAt) : at;
        for (Unit u : List.copyOf(own.keySet())) for (String key : List.copyOf(own.get(u))) takesOff(bare, u, key);
        put(bare, Cue.Kind.WORN, "over", null, null, 0, NONE, NONE, null);
        if (evolved != null) evolved.over(at, bare);
        over = true;
        won = win;
        put(at, Cue.Kind.MARK, "clear", null, null, 0, NONE, NONE, null);
        if (wins && win) lasts(at);
        if (!wins || !win) put(at, Cue.Kind.CAMERA, "overview", null, null, actions.cameraReturn, NONE, NONE, null);       // (a won scene goes on from the last picture of its boss's fall)
        put(at, Cue.Kind.PANEL, "skillbar-away", null, null, 0, NONE, NONE, null);
        put(at, Cue.Kind.PANEL, "result", null, null, 0, NONE, NONE, win ? "won" : "lost");
        sound(at, win ? "won" : "lost", 0, null);
        Unit fallen = null;
        for (Unit m : party) if (m.hp <= 0 || see(m).down) fallen = m;
        end("end", null, null, at, actions.small("end", opt.speed), -1);
        cursor = at;                    // the scene plays under the banner, from the same moment
        play(win ? moments.won(Moments.starOf(foes), opt.won) : moments.scene("lost"), win ? null : fallen, null);
        cursor = Math.max(cursor, at + actions.small("end", opt.speed));
    }

    /**
     * The fall that seemed to win the fight did not: something came out of one that fell with the boss (a larva where a voidtaken one lay). So the scene gives the
     * picture back after all, as one whose company still stands does.
     */
    private void goesOn() {
        if (!wins) return;
        wins = false;
        write(winning, whoFell, Moments.FALLS, wonAt, false, true);
        lasts(wonAt + winning.length());
    }

    /** The fall that won the fight goes on until the won scene begins, should anything be told between the two: the clock (Held) gives nothing back before that. */
    private void lasts(int until) {
        for (int i = beats.size() - 1; i >= 0; i--) {
            Beat b = beats.get(i);
            if (b.once == null || !b.once.endsWith("/" + Moments.FALLS)) continue;
            if (b.end() < until) beats.set(i, new Beat(b.name, b.unit, b.move, b.start, until - b.start, b.settleAt, b.once));
            return;
        }
    }

    // ---- the moments round a fight (rpg/moments.json)

    /** What the name of a beat that is a scene begins with ({@link Beat#scene}). */
    public static final String SCENE = "scene ";

    /** A boss's moment that waits until the move that brought it on is over. */
    private record Due(Unit star, String moment) { }

    /** The fight opens: its boss comes in, or an ordinary fight's few seconds. */
    private void open() {
        Unit star = Moments.starOf(foes);
        Moments.Scene sc = moments.opening(star, opt.seen);
        if (sc == null) return;
        boolean own = !sc.name().equals("opens");
        if (own) had.add(Moments.key(star, Moments.ENTERS));
        int begins = cursor;
        play(sc, own ? star : null, own ? Moments.ENTERS : null);
        List<Unit> strangers = moments.strangers(foes, opt.met);
        elites(own || !strangers.isEmpty() ? cursor : begins + 250);        // (after a boss's coming in; and before he is shown whom he has never met)
        meets(strangers);
    }

    /** One after another they are shown to him from near, each with its name and what to do about it (Dec 23: he will meet 28 kinds he has never seen). */
    private void meets(List<Unit> strangers) {
        for (int i = 0; i < strangers.size(); i++) {
            Moments.Scene sc = moments.scene(Moments.MEETS);
            boolean more = i + 1 < strangers.size();
            int at = begin(0);
            write(sc, strangers.get(i), Moments.MEETS, at, more);
            cursor = Math.max(cursor, at + (more ? sc.on() : sc.length()));
            settleAt = -1;
        }
    }

    /** A boss has come to one of its moments: its scene is played when what brought it there is over, once a fight and once a run. */
    private boolean moment(Unit u, String moment) {
        if (moments.of(u, moment) == null || !had.add(Moments.key(u, moment))) return false;
        if (opt.seen.contains(Moments.key(u, moment))) {            // the run has shown it (a boss met a second time): what it puts on the body is put on all the same
            for (Moments.Beat b : moments.of(u, moment).beats()) if (b.does().equals("wears")) wears(Math.max(cursor, stopEnds), u, b.str("what"));
            return false;
        }
        due.add(new Due(u, moment));
        return true;
    }

    /**
     * Does this one act twice a turn from here on (at or under its enrage share, Unit.acts)? A boss whose rules name none has its moment at half its
     * health, a mini-boss has none. (FOES: a boss whose trick turns then, or never, has a moment of its own for it.)
     */
    private void half(Unit u, int hp) {
        if (tricks != null && (u.trk == dev.fragment.rpg.rules.foes.Trick.KNEEL || u.trk == dev.fragment.rpg.rules.foes.Trick.FEAST)) return;
        if (!Moments.star(u) || hp <= 0 || u.side != Unit.ENEMIES) return;
        if (u.enrage > 0 ? hp <= u.enrage * u.maxHp : Moments.role(u) == UnitDef.Role.BOSS && hp * 2 <= u.maxHp) moment(u, Moments.HALF);
    }

    /** The first of the moments that wait; one at a time, so that no two scenes stand between two moves. One on its knees gets up first. */
    private void moments() {
        if (roundAt >= 0) return;                   // the round's opening is told first
        boolean stands = false;
        for (Unit m : party) stands |= m.hp > 0;
        due.removeIf(d -> (d.star.hp <= 0 || see(d.star).down) && d.star != freed);
        if (!stands) due.clear();                   // the fight is lost: nothing of it matters any more
        for (Due d : due) {
            if (see(d.star).words.contains("broken")) continue;
            due.remove(d);
            int at = begin(0);
            play(moments.of(d.star, d.moment), d.star, d.moment);
            if (d.moment.equals(Moments.FREED)) takesOff(at + 300, d.star, HALF);         // (the blade is out: the light in its stone goes out)
            if (d.moment.equals(Moments.FREED)) put(at + CROSSES, Cue.Kind.MOVE, "crosses", d.star, null, 2300, NONE, NONE, null);       // (no cue of the scene's: it walks though the scene is cut short)
            return;
        }
    }

    /**
     * Moments of a fight one after another, each a segment, with nothing fought (/rpg check 25): enters or opens, told, half,
     * falls, won, lost. Whoever a moment is about does what it does in a fight, by the same cues; the rules know nothing of it.
     */
    public List<Segment> reel(List<String> which) {
        List<Segment> out = new ArrayList<>();
        reeling = true;
        Unit star = Moments.starOf(foes);
        for (String m : which) {
            switch (m) {
                case "opens" -> {
                    int begins = cursor;
                    play(moments.scene("opens"), null, null);
                    elites(begins + 250);
                }
                case Moments.ENTERS, Moments.TOLD, Moments.HALF, Moments.KNEELS, Moments.RISES, Moments.ENOUGH -> {
                    if (star == null || see(star).down || moments.of(star, m) == null) continue;
                    if (m.equals(Moments.KNEELS) || m.equals(Moments.RISES)) clip(begin(0), m.equals(Moments.KNEELS) ? "break" : "rise", star, null, 0);     // (in a fight the trick tells it)
                    play(moments.of(star, m), star, m);
                }
                case Moments.MEETS -> meets(moments.strangers(foes, Set.of()));
                case Moments.FALLS -> {
                    if (star == null || see(star).down) continue;
                    int at = begin(0) + 300;
                    put(at, Cue.Kind.HOLD, "hit", null, star, 100, NONE, actions.last.stop(), null);
                    put(at, Cue.Kind.CAMERA, "jolt", star, null, actions.last.shake(), NONE, actions.last.jolt(), null);
                    if (!opt.reduced) put(at, Cue.Kind.TINT, "plain", star, null, actions.tint, NONE, actions.flash + actions.last.stop(), null);
                    cues.add(new Cue(at, Cue.Kind.SOUND, "hit-kill", null, null, 0, NONE, NONE, null, null));
                    stopEnds = at + actions.stopAfter + actions.last.stop() + Actions.TICK;
                    down(star, at + 180);
                    end("falls", star, null, at, Math.max(hush - at, 600), -1);
                }
                case "won" -> ended(true);
                case "lost" -> {
                    int at = begin(0), i = 0;
                    for (Unit u : party) if (!see(u).down) down(u, at + 250 * i++);
                    end("the party falls", null, null, at, 250 * i + 400, -1);
                    ended(false);
                }
                default -> {
                    continue;
                }
            }
            out.add(take());
        }
        return out;
    }

    /** A scene as a beat of its own, after everything told so far. */
    private void play(Moments.Scene sc, Unit star, String moment) {
        int at = begin(0);
        write(sc, star, moment, at);
        cursor = Math.max(cursor, at + sc.length());
        settleAt = -1;
    }

    /** Whom of the band a scene picks for its enemy to come at: who stands in the front row and is looked at most; null if nobody stands. */
    private Unit him() {
        Unit best = null;
        for (Unit m : party) {
            if (m.hp <= 0 || see(m).down) continue;
            boolean front = m.rank == UnitDef.Rank.FRONT, was = best != null && best.rank == UnitDef.Rank.FRONT;
            if (best == null || front && !was || front == was && m.def.threat > best.def.threat) best = m;
        }
        return best;
    }

    /**
     * Writes a scene's cues and its beat, from at on. star: whom it is about, or null for the band alone; moment: which of its
     * moments this is, or null. With motion reduced nothing shakes, creeps, circles or slows and the sky stays as it is: all
     * that a scene tells, it tells just the same.
     */
    private void write(Moments.Scene sc, Unit star, String moment, int at) {
        write(sc, star, moment, at, false);
    }

    /** more: the same scene follows about another, so what would give the picture back is left to that one. */
    private void write(Moments.Scene sc, Unit star, String moment, int at, boolean more) {
        write(sc, star, moment, at, more, false);
    }

    /** rest: only what gives the picture back, for a scene that was written without it. */
    private void write(Moments.Scene sc, Unit star, String moment, int at, boolean more, boolean rest) {
        int from = cues.size();
        Unit him = him();
        boolean calm = opt.reduced;
        for (Moments.Beat b : sc.beats()) {
            if (more && b.flag("last") || rest && !b.flag("last")) continue;
            int t = at + b.at();
            String role = b.str("role");
            switch (b.does()) {
                case "comes" -> {
                    if (star == null) continue;
                    put(t, Cue.Kind.MOVE, "comes", star, null, b.ms(), b.num("from", 4), NONE, b.flag("hidden") ? "hidden" : null);
                    for (int i = 0; i < b.many("steps"); i++) {
                        int s = t + (int) b.nth("steps", i, 0);
                        put(s, Cue.Kind.SCENE, "step", star, null, 0, NONE, i, b.str("leaves"));
                        noise(s, star, "step", b.nth("loud", i, 1));
                        if (!calm) put(s, Cue.Kind.CAMERA, "jolt", star, null, 66, NONE, b.nth("jolt", i, 0.5), null);
                    }
                }
                case "clip" -> {
                    if (star == null || clips.of(star, role, null, 0) == null) continue;
                    int lead = b.flag("lands") ? clips.of(star, role, null, 0).contact() : 0, when = Math.max(at, t - lead + (calm ? late(sc, b.at()) : 0));
                    if (b.str("as") == null) clip(when, role, star, null, b.ms());
                    else put(when, Cue.Kind.CLIP, b.str("as"), star, null, b.ms(), NONE, NONE, pick(star, role, null).name());        // (the clip of a role, without what that role lights round a body)
                }
                case "company" -> {
                    int i = 0;
                    for (Unit e : foes) {
                        if (e == star || e.hp <= 0 || see(e).down || !see(e).plate || !clips.has(e, role, null)) continue;
                        clip(t + i++ * (int) b.num("gap", 0), role, e, null, b.ms());
                    }
                }
                case "band" -> {
                    int i = 0;
                    String who = b.str("who");
                    for (Unit m : party) {
                        Unit one = "hero".equals(who) || "friends".equals(who) ? hero() : him;
                        if (m.hp <= 0 || see(m).down || ("him".equals(who) || "hero".equals(who)) && m != one || ("others".equals(who) || "friends".equals(who)) && m == one || clips.of(m, role, null, 0) == null) continue;
                        clip(t + i++ * (int) b.num("gap", 0), role, m, null, b.ms());
                    }
                }
                case "sound" -> noise(t, star, b.str("as"), b.num("loud", 1));
                case "lay" -> {
                    if (star != null) cues.add(Cue.lay(t, (b.flag("keep") ? Moments.KEPT : Moments.OURS) + sc.name() + "/" + b.at(), b.str("look"), b.str("where"), star, him, 0));
                }
                case "title" -> {
                    // (from: a boss comes in, which is worth a crest; to: an ordinary enemy's card)
                    if (star != null) put(t, Cue.Kind.SCENE, "title", star, null, b.ms(), Moments.ENTERS.equals(moment) ? 1 : NONE, b.flag("small") ? 1 : NONE, line(star, moment));
                }
                case "piece" -> piece(b, calm ? t + late(sc, b.at()) : t, star);
                case "clean" -> put(t, Cue.Kind.SCENE, "clean", star, null, more ? sc.on() : sc.length(), NONE, more ? 1 : 0, null);
                case "gone" -> put(t, Cue.Kind.SCENE, "gone", star, null, 0, NONE, NONE, null);
                case "wears" -> { }                             // (below)
                case "lies" -> cues.add(new Cue(t, Cue.Kind.SCENE, "lies", star, null, b.ms(), b.num("fits", 0), b.num("size", 1), b.str("idle"), b.str("model")));
                case "arc" -> {
                    if (him != null) put(t, Cue.Kind.SCENE, "arc", him, null, 0, NONE, NONE, b.str("shot"));
                }
                case "shot" -> {
                    if (moments.shot(b.str("shot")).band()) {
                        if (him != null) put(t, Cue.Kind.SCENE, "shot", him, him, 0, NONE, b.num("speed", 0.12), b.str("shot"));
                    } else if (star != null) put(t, Cue.Kind.SCENE, "shot", star, him, 0, NONE, b.num("speed", 0.12), b.str("shot"));
                }
                case "panels" -> put(t, Cue.Kind.SCENE, "panels", null, null, 0, NONE, b.flag("show") ? 1 : 0, null);
                case "overview" -> put(t, Cue.Kind.SCENE, "overview", null, null, 0, NONE, b.num("speed", 0.12), b.str("as"));
                case "lift" -> put(t, Cue.Kind.SCENE, "lift", null, null, 0, NONE, NONE, null);
                case "shake" -> {
                    if (!calm) put(t, Cue.Kind.CAMERA, "jolt", star, null, b.ms(), NONE, b.num("jolt", 1), null);
                }
                case "light" -> {
                    if (!calm) put(t, Cue.Kind.SCENE, "light", null, null, b.ms(), NONE, b.num("hour", 18.5), null);
                }
                case "light-back" -> {
                    if (!calm) put(t, Cue.Kind.SCENE, "light-back", null, null, b.ms(), NONE, NONE, null);
                }
                case "creep" -> {
                    if (!calm) put(t, Cue.Kind.SCENE, "creep", star, null, 0, b.num("share", 0.25), b.num("speed", 0.01), null);
                }
                case "orbit" -> {
                    if (!calm) put(t, Cue.Kind.SCENE, "orbit", null, null, b.ms(), Json.has(b.says(), "radius") ? b.num("radius", 5) : NONE, b.num("turns", 0.5), null);
                }
                case "slow" -> {
                    if (!calm) put(t, Cue.Kind.SCENE, "slow", null, null, b.ms(), NONE, b.num("speed", 0.5), null);
                }
                default -> throw new IllegalArgumentException(Moments.FILE + ", " + sc.name() + ": nothing does \"" + b.does() + "\"");
            }
        }
        for (int i = from; i < cues.size(); i++) cues.set(i, cues.get(i).ofScene());
        if (rest) return;
        for (Moments.Beat b : sc.beats()) if (b.does().equals("wears") && star != null) wears(at + b.at(), star, b.str("what"));       // (no cue of the scene's: it is put on though the scene is cut short)
        beats.add(new Beat(SCENE + sc.name() + (star == null ? "" : " " + star.name), star, null, at, more ? sc.on() : sc.length(), -1, star == null || moment == null ? null : Moments.key(star, moment)));
    }

    /** The one thing of its own a boss wears from its half on (halves6.py), under one key: what comes next takes its place, and its fall takes it off. */
    private static final String HALF = "boss half", ELITE = "elite";

    private void wears(int at, Unit star, String what) {
        puts(at, star, HALF, what);
    }

    /** What the stage itself has put on somebody (a boss's thing, an elite's sign), by key: it is taken off as it was put on, by a cue. */
    private final Map<Unit, Set<String>> own = new java.util.IdentityHashMap<>();

    private void puts(int at, Unit u, String key, String what) {
        own.computeIfAbsent(u, x -> new java.util.LinkedHashSet<>()).add(key);
        cues.add(new Cue(at, Cue.Kind.WORN, "on", u, null, 0, NONE, 1, what, key));
    }

    private void takesOff(int at, Unit u, String key) {
        Set<String> keys = own.get(u);
        if (keys == null || !keys.remove(key)) return;
        cues.add(new Cue(at, Cue.Kind.WORN, "off", u, null, 0, NONE, NONE, key, key));
    }

    /**
     * An enemy with a word before its name is met: its look flares once, the word stands over it, and its sign stays on it for the fight. One after another.
     */
    private void elites(int at) {
        int i = 0;
        for (Unit e : foes) {
            if (e.affix == null || e.hp <= 0 || !elite.add(e)) continue;
            int t = at + ELITE_GAP * i++;
            puts(t, e, ELITE, "elite " + e.affix.word);
            say(t + 120, e, Character.toUpperCase(e.affix.word.charAt(0)) + e.affix.word.substring(1), 1100);
            noise(t, e, "elite " + e.affix.word, 0.7);
        }
    }

    private static final int ELITE_GAP = 260;
    /** Who of them has been shown to be more than the others. */
    private final Set<Unit> elite = java.util.Collections.newSetFromMap(new java.util.IdentityHashMap<>());

    /** Who of the band struck the last blow, if they still stand; else the one a scene would pick. */
    private Unit hero() {
        return felled != null && felled.hp > 0 && !see(felled).down && party.contains(felled) ? felled : him();
    }

    /** Which enemy fell last: where it lay is where what is won comes from. Null before one has. */
    public Unit fell() {
        return fell;
    }

    /**
     * A thing of a scene is stood (rpg/pieces.json), where the beat says: band, before (their front line), hero (whoever struck the last blow), each of them one after another,
     * down (everyone who lies there), star (the one the scene is about), foe (the enemy that fell last). {cls}: the class of whoever struck the last blow; {trophy}: what is taken of this boss.
     */
    private void piece(Moments.Beat b, int t, Unit star) {
        Unit h = hero(), boss = star != null ? star : Moments.starOf(foes);
        String word = b.str("piece"), where = b.str("where") == null ? "band" : b.str("where");
        if (word.contains("{trophy}")) word = boss == null || moments.about(boss).trophy() == null ? "Standard" : word.replace("{trophy}", moments.about(boss).trophy());
        word = word.replace("{cls}", h == null ? "Warrior" : h.def.name);
        if (Pieces.defaults().look(word) == null) word = b.str("else");
        if (word == null) return;
        Pieces.How how = new Pieces.How(b.num("size", 1), b.num("up", 0), b.flag("keep"), b.num("fits", 0));
        List<Unit> of = new ArrayList<>();
        switch (where) {
            case "band", "before", "picture", "end", "other end" -> of.add(him());
            case "hero" -> of.add(h);
            case "each" -> {
                for (Unit m : party) if (m.hp > 0 && !see(m).down) of.add(m);
            }
            case "down" -> {
                for (Unit m : party) if (m.hp <= 0 || see(m).down) of.add(m);
            }
            case "foe" -> of.add(fell);
            default -> of.add(star);
        }
        int i = 0;
        for (Unit u : of) if (u != null) cues.add(Cue.piece(t + i++ * (int) b.num("gap", 0), word, List.of("band", "before", "picture", "end", "other end").contains(where) ? where : "it", u, b.ms(), b.num("ahead", 0), b.num("side", 0), how));
    }

    /** One of a scene's sounds, so loud. */
    private void noise(int at, Unit star, String as, double loud) {
        String id = moments.sound(star, as);
        if (id != null) cues.add(new Cue(at, Cue.Kind.SOUND, as, star, null, 0, loud, NONE, null, id));
    }

    /** The line under a boss's name in one of its moments, its numbers the rules'; null for none. */
    private String line(Unit star, String moment) {
        String l = moment == null ? null : moment.equals(Moments.MEETS) ? moments.meets().get(star.def.name) : moments.about(star).lines().get(moment);
        if (l == null || l.contains("{bloat}") && k.BLOAT == 0) return null;         // the rule it speaks of is off
        Intent omen = Intent.omenOf(star);
        return l.replace("{bloat}", Integer.toString(k.BLOAT)).replace("{pips}", Integer.toString(omen == null ? 2 : Math.max(1, omen.pips)));
    }

    private static String word(int degree) {
        return switch (degree) {
            case Dice.CRIT -> "Crit";
            case Dice.HIT -> "Hit";
            case Dice.GRAZE -> "Graze";
            default -> "Miss";
        };
    }

    /** The action whose actor rolls and whose roll is not told yet: a Payback's answer first, then the action itself. */
    private Act forRoll(Roll roll) {
        for (int i = queued.size() - 1; i >= 0; i--) {
            Act q = queued.get(i);
            if (q.actor == roll.actor && q.roll == null) return q;
        }
        if (act != null && act.actor == roll.actor && act.roll == null) return act;
        return null;
    }

    /** The action a told roll belongs to. */
    private Act ofRoll(Roll roll) {
        if (evolved != null) return evolved.ofRoll(roll);
        if (act != null && act.roll == roll) return act;
        for (Act q : queued) if (q.roll == roll) return q;
        // (R5) a card turned the attack onto its holder (Watchman): the same dice, read against him, are the roll now
        if (act != null && act.roll != null && act.actor == roll.actor && act.roll.dice == roll.dice) {
            act.roll = roll;
            act.thrown = null;
            return act;
        }
        for (Act q : queued) {
            if (q.roll != null && q.actor == roll.actor && q.roll.dice == roll.dice) {
                q.roll = roll;
                q.thrown = null;
                return q;
            }
        }
        return null;
    }

    // ---- building

    private void close() {
        closeTurn();
        closeActs();
        if (roundAt >= 0) {
            end("round", null, null, roundAt, roundLength(), -1);
            roundAt = -1;
        }
    }

    /**
     * Builds the open action and what answers it, in order. An action whose roll is not told yet (it waits for a
     * flip) stays open, and so does whatever is queued behind it.
     */
    private void closeActs() {
        touch(null);
        while (act != null || !queued.isEmpty()) {
            if (act == null) act = queued.remove(0);
            if (evolved != null) evolved.uncalled(act);
            if (evolved != null ? evolved.waits(act) : act.waits()) return;
            Act x = act;
            act = null;
            if (x.grown != null && x.grown.loose) evolved.build(x);
            else if (x.skill == null) {
                if (wins) sync(x.actor, begin(0));          // the last of them has fallen already (/rpg win, whose turn ends in a Guard): nobody is seen to guard after that
                else if (!x.payback && !x.free && x.power == null) buildGuard(x);
            } else build(x);
            tricked.addAll(x.tricks);           // what no blow of it could tell has a beat of its own
            if (freed != null) tag(freed, cursor, Set.of(), false);        // what was on the giant, that last blow's too, goes with its fight
            if (recent != null && (x.hits.contains(recent) || x.grown != null && x.grown.has(recent))) recent = null;      // (R5) told
        }
        if (act == null) {
            if (freed != null && !due.isEmpty()) moments();        // the giant walks free first, then what sat in its chest climbs out
            tricksTold();
        }
        moments();
    }

    /**
     * How long a round's opening is: its banner and the moves shown, one after another. A fight's first is no shorter
     * than the time a creature needs before it shows a clip at all (small.fresh: none sent in its first second showed,
     * the film of Dec 21), so whoever acts first is seen to act.
     */
    private int roundLength() {
        int length = Math.max(actions.small("round", opt.speed), roundShown * actions.small("intent", 1) + 200);
        return fresh ? Math.max(length, actions.small("fresh", 1) - Math.max(0, roundAt)) : length;
    }

    /** The opening of a turn, written once its upkeep is done: the ring, the mana that flowed in, keywords that ran out. */
    void closeTurn() {
        if (turnUnit == null) return;
        Unit u = turnUnit;
        int at = turnAt;
        turnUnit = null;
        if (roundAt >= 0) {             // the round's banner and shown moves come first
            end("round", null, null, roundAt, roundLength(), -1);
            roundAt = -1;
            moments();                  // and a boss that shows its great blow as the round opens
            at = Math.max(at, cursor);
        }
        turnOpenedAt = at;
        put(at, Cue.Kind.MARK, "ring", u, null, 0, NONE, NONE, null);
        put(at, Cue.Kind.PANEL, "corner", u, null, 0, NONE, NONE, u.name);
        if (u.side == Unit.PARTY) {
            sound(at, "turn", 0, null);
            put(at, Cue.Kind.PANEL, "skillbar-up", u, null, actions.steps * actions.stepMs, NONE, NONE, null);
        }
        sync(u, at);
        end("turn " + u.name, u, null, at, actions.small("turn", opt.speed), -1);
    }

    private void buildGuard(Act x) {
        Unit u = x.actor;
        int at = begin(0);
        int length = actions.small("guard", opt.speed);
        put(at, Cue.Kind.PANEL, "skillbar-away", u, null, actions.steps * actions.stepMs, NONE, NONE, null);
        put(at, Cue.Kind.PANEL, "skill-name", u, null, length, NONE, NONE, "Guard");
        clip(at, "guard", u, null, length);
        put(at, Cue.Kind.EFFECT, "guard", u, null, 0, NONE, NONE, null);
        sound(at, "guard", 0, null);
        if (evolved != null) {          // (GROWTH) what a Guard calls: a mark, a wound that comes due, a blow of his own
            evolved.guards(x, at + length / 3, length / 2, at + length);
            for (int i = 0; i < x.showsWho.size(); i++) put(at + length / 3, Cue.Kind.PLATE, "intent", x.showsWho.get(i), null, 0, NONE, NONE, x.showsWhat.get(i));
        }
        sync(u, at + length / 3);
        if (evolved != null && x.grown.extra > 0) length += x.grown.extra;
        put(at + length / 2, Cue.Kind.PANEL, "strip", null, null, 0, NONE, NONE, "next");
        sound(at + length / 2, "settle", 0, null);
        end("Guard: " + u.name, u, "Guard", at, length, at + length / 2);
        if (evolved != null) {
            evolved.closing(x, at + length / 2);
            evolved.beats();
        }
    }

    private void build(Act x) {
        Unit u = x.actor;
        Skill s = x.skill;
        boolean party = u.side == Unit.PARTY;
        boolean signature = u.sig == s;
        boolean again = signature && !signed.add(u);
        Actions.Plan p = evolved == null ? actions.plan(k, u, s, again, opt.speed) : evolved.plan(x, s, again);
        boolean attack = s.kind == Skill.Kind.ATTACK;
        boolean holds = s.kind == Skill.Kind.HOLD;      // a Daybreak: a roll with no damage, read against each undead
        String name = x.payback ? (x.answer != null ? x.answer : "Payback") : x.free ? x.answer : x.power != null ? x.power.label : evolved != null ? s.called() : s.name;       // (THINGS) a Strike by its weapon's name
        boolean stays = !attack || evolved != null;        // an attack lingers only if it leaves something behind
        for (Hit h : x.hits) stays |= h.kw != null && h.applied || h.numbed || !h.again.isEmpty();
        // (R6) a Refrain on its roll: the first die, then "Refrain" and the second die, one short beat later; the move waits
        // that beat before it flies, and where that would take it past its budget the beat comes out of its settle
        Refrain rf = x.roll != null ? x.refrain : null;
        singing.remove(x);
        int beat = rf != null && rf.die() != 0 ? actions.small("refrain", opt.speed) : 0;
        // the body: the clip that strikes begins so that its contact falls on the hit (or on the moment a bolt leaves the
        // hand), however long it is; where the wind-up is too short for that it grows by what is missing, out of the settle
        boolean dash = attack && (p.reach.equals("dash") || evolved != null && Evolved.runs(p));
        boolean casts = s.magic || !attack || !dash;    // a Daybreak is cast too, a bow is drawn, a Burst breathes in where it stands
        String move = x.power != null ? x.power.label : s.name;         // the name its clips go by
        Clips.Motion body = clips.motion(u, move, casts, dash, p, beat, r -> see(u).turns.merge(r, 1, Integer::sum) - 1);
        int more = body.windup() - p.windup;
        if (evolved != null) p = evolved.fits(x, p, more);
        int settleMs = p.settle - (more == 0 || evolved != null ? 0 : Math.max(0, Math.min(more, p.length() + more - budget(p, s, party, attack, signature, again))));
        settleMs = Math.max(settleMs, Math.min(p.settle, MIN_SETTLE));
        int t = begin(0);
        int tWind = t + p.announce;
        int tTravel = tWind + p.windup + more;
        int tHit = tTravel + p.travel;
        int tRecoil = tHit + p.hits + (evolved == null ? 0 : x.grown.extra);
        int tStay = tRecoil + p.recoil;
        int tSettle = tStay + (stays ? p.linger : 0);
        int length = tSettle + settleMs - t;

        // who is part of it: the unit acting and whomever it reaches
        List<Unit> involved = new ArrayList<>();
        involved.add(u);
        if (attack || holds) {
            for (Hit h : x.hits) if (!involved.contains(h.target)) involved.add(h.target);
        } else if (s.target == Skill.Target.ALLY && x.target != null) {
            if (x.target != u) involved.add(x.target);
        } else if (s.target == Skill.Target.ALLIES) {
            for (Unit o : party ? this.party : foes) if (!involved.contains(o) && (o.hp > 0 || x.stood.contains(o))) involved.add(o);
        } else if (s.target == Skill.Target.ENEMY && x.target != null) {       // (R3) Quarry: the enemy it marks
            involved.add(x.target);
        }
        if (evolved != null) {
            evolved.involve(x, involved);
            evolved.release(t, tTravel);
            evolved.opening(x, t + length);
        }
        if (!attack) {                  // a Taunt: the enemies whose shown move it turns are part of it
            for (Unit e : x.showsWho) if (!involved.contains(e)) involved.add(e);
        }
        Unit only = null;               // the one unit it reaches, if there is exactly one
        if (attack && involved.size() == 2) only = involved.get(1);
        if (!attack && s.target == Skill.Target.ALLY && x.target != u) only = x.target;
        if (!attack && s.target == Skill.Target.ENEMY) only = x.target;
        // (R3) a line (Piercing Shot): one flight, at the first target; the one behind it is hit where the shot passes
        Unit flyTo = only != null ? only : attack && s.area == Skill.Area.LINE && involved.size() > 1 ? involved.get(1) : null;
        List<Unit> hidden = new ArrayList<>();

        put(t, Cue.Kind.PANEL, p.title ? "title" : "skill-name", u, null, length, NONE, NONE, name);
        if (x.roll != null) {           // the die lands in the wind-up, before the move reaches anyone
            int tDie = tWind + p.windup / 2;
            if (beat > 0) {             // (R6) the first die as it fell, then the Refrain's: the ribbon shows each in turn
                int tSing = tDie + beat;
                cues.add(Cue.roll(tDie, u, name, firstDice(x.roll), beat, Throw.first(k, x.roll)));
                cues.add(Cue.roll(tSing, u, name, againDice(x.roll), Math.max(300, t + length - tSing), Throw.again(k, x.roll)));
                sing(rf, tSing);
            } else {
                if (evolved != null) evolved.roll(x, tDie, Math.max(300, t + length - tDie));
                else cues.add(Cue.roll(tDie, u, name, dice(x.roll), Math.max(300, t + length - tDie), thrown(x)));
                if (rf != null) sing(rf, tDie + 200);       // (R6) S1's d4: the word and the Verse spent, no more
            }
        }
        if (party && !x.payback) {      // nothing over the unit acting or its targets while it plays
            put(t, Cue.Kind.PANEL, "skillbar-away", u, null, actions.steps * actions.stepMs, NONE, NONE, null);
            for (Unit o : all()) {
                if (involved.contains(o) || !see(o).plate) continue;
                if (rf != null && o == rf.skald()) continue;     // (R6) she sings in it: her plate and its Verses stay up
                put(t, Cue.Kind.PLATE, "hide", o, null, 0, NONE, NONE, null);
                hidden.add(o);
            }
        } else if (p.announce > 0) {    // the move shown a turn ago fires
            put(t, Cue.Kind.PLATE, "intent-fire", u, null, p.announce, NONE, NONE, s.name);
            if (attack) {
                for (int i = 1; i < involved.size(); i++) put(t, Cue.Kind.MARK, "target", involved.get(i), u, tHit - t, NONE, NONE, null);
                put(t, Cue.Kind.CAMERA, "follow", u, only, p.announce, NONE, NONE, only == null ? "all" : null);
            } else {
                put(t, Cue.Kind.CAMERA, "push", u, null, p.announce, NONE, NONE, null);
            }
            sound(t, "announce", 0, p);
        }

        // a move of the band at one body: a gem over it until it lands
        if (party && only != null && !x.payback) put(t, Cue.Kind.MARK, "target", only, u, tHit - t, NONE, NONE, null);

        // gather: a clip of its own until the strike's begins, unless that one takes the whole wind-up itself
        int tStrike = tWind + body.starts();
        goesOn();
        if (attack && !opt.reduced && fells(x)) {           // the last blow of a boss's fight is seen to come: time slows before it lands, and the strike sets out sooner by as much
            int sooner = casts ? SEEN_COMING : Math.min(SEEN_COMING, body.starts()), ms = (int) Math.round(sooner / (1 - SLOWS));
            if (!casts) tStrike -= sooner;          // (what is cast or shot has left the hand by then)
            if (sooner > 30) put(tHit - ms, Cue.Kind.HOLD, "slows", u, null, ms, NONE, SLOWS, null);
        }
        String strike = body.strike() == null ? null : body.strike().name();
        put(tWind, Cue.Kind.CLIP, casts ? "cast" : "windup", u, null, p.windup + more, NONE, NONE, body.whole() ? "" : body.gather() == null ? null : body.gather().name());
        if (x.steadied) say(tWind, u, UnitDef.Power.STEADY.label);      // (R3) Steady, told as a class power's name is
        if (x.free && x.card != null) say(tWind + (x.steadied ? 250 : 0), u, u.name + "'s " + x.card);    // (R4) "Warrior's Reaping Arc"
        effect(tWind, "gather", u, null, p.windup + more, p, null);
        if (evolved != null) {
            evolved.slot(x, "gather", x.target != null ? x.target : u, tWind);
            evolved.early(x, tWind, tWind + p.windup / 2, tHit);
        }
        if (p.announce == 0) put(tWind, Cue.Kind.CAMERA, p.title ? "pull" : "push", u, null, p.windup + more, NONE, NONE, null);
        sound(tWind, "windup", 0, p);
        Shown me = see(u);
        int mana = (int) Math.floor(u.mana);
        if (party && mana < me.mana) {  // the cost drains while it gathers; a gain counts up as it settles
            put(tWind, Cue.Kind.PANEL, "mana", u, null, p.windup, me.mana, mana, null);
            me.mana = mana;
        }
        if (party && signature && me.sig > 0) {     // the charge is spent as the Signature starts
            put(tWind, Cue.Kind.PANEL, "signature", u, null, p.windup, me.sig, 0, null);
            me.sig = 0;
        }

        // (FOES) he lifts the goblin beside him over his head as he gathers, and it is what flies
        Unit thrown = tosses != null && tosses.it() == u ? tosses.other() : null;
        if (thrown != null) {
            cues.addAll(tricks.moment(tosses, this.party, foes, tWind));
            tosses = null;
            if (involved.size() > 1) {
                put(tWind, Cue.Kind.MOVE, "aloft", thrown, u, Math.max(200, (p.windup + more) * 2 / 3), NONE, NONE, null);
                put(tTravel, Cue.Kind.MOVE, "tossed", thrown, involved.get(1), p.travel, NONE, NONE, null);
                put(tHit + 500, Cue.Kind.MOVE, "steps", thrown, null, 700, NONE, NONE, null);
            }
        }

        // travel
        boolean flown = evolved != null && evolved.flies(x, p, tTravel, tHit);
        if (dash && tricks != null && tricks.erupts(s.name)) {      // (FOES) it goes under the ground to him, and breaks out as it strikes
            put(Math.max(tTravel, tHit - ERUPTS), Cue.Kind.MOVE, "erupts", u, involved.size() > 1 ? involved.get(1) : null, ERUPTS, NONE, NONE, null);
            stands(u, Math.max(tTravel, tHit - ERUPTS / 2));
            put(tStrike, Cue.Kind.CLIP, "attack", u, null, 0, NONE, NONE, strike);
        } else if (dash) {
            put(tTravel, Cue.Kind.MOVE, p.reach, u, involved.size() > 1 ? involved.get(1) : null, p.travel, NONE, NONE, null);
            // its wind-up would hold its legs still while it runs: it lets go of it, unless the legs run under it
            if (body.run()) put(tTravel, Cue.Kind.CLIP, "run", u, null, 0, NONE, NONE, "");
            put(tStrike, Cue.Kind.CLIP, "attack", u, null, 0, NONE, NONE, strike);
        } else {
            put(tStrike, Cue.Kind.CLIP, "release", u, null, 0, NONE, NONE, strike);
            if (!p.reach.equals("none") && !flown) {
                if (p.reach.equals("ground") || p.reach.equals("drop")) wave(tTravel, p.windup + more, u, x, p);
                else if (attack || s.target != Skill.Target.ALLY || x.target != null && x.target != u) effect(tTravel, "travel", u, flyTo, p.travel, p, null);
                // (what one casts on oneself flies nowhere: with nobody to go to it ran through the enemies as a wave, seen Dec 24)
            }
        }
        if (p.announce == 0 && involved.size() > 1 && p.travel > 0) {
            put(tTravel, Cue.Kind.CAMERA, "follow", u, only, p.travel, NONE, NONE, only == null ? "all" : null);
        }
        if (p.travel > 0) sound(tTravel, "travel", 0, p);
        if (tricks != null && attack && !party) {           // (FOES) a tongue, a ray: a line to everybody it reaches
            Set<Unit> struck = new LinkedHashSet<>();
            for (Hit h : x.hits) if (!h.miss) struck.add(h.target);
            cues.addAll(tricks.shoots(s.name, u, List.copyOf(struck), Math.min(tTravel, tHit - 200), tHit));
            List<Unit> meant = new ArrayList<>();                   // and a great move is a scene: it gathers, and it leaves something
            for (Hit h : x.hits) meant.add(h.target);
            cues.addAll(tricks.great(s.name, u, meant, tWind, tHit));
        }

        // land
        if (attack) {
            int n = x.hits.size(), firstLanded = -1, lastLanded = -1;
            for (int i = 0; i < n; i++) {
                if (x.hits.get(i).miss) continue;
                if (firstLanded < 0) firstLanded = i;
                lastLanded = i;
            }
            for (int i = 0; i < n; ) {              // hits of one instant share one hold
                int at = tHit + p.spread(i);
                int j = i, hold = 0;
                for (; j < n && tHit + p.spread(j) == at; j++) {
                    if (j == firstLanded) hold = Math.max(hold, p.holdFirst());
                    else if (j == lastLanded) hold = Math.max(hold, p.holdLast());
                }
                int room = Integer.MAX_VALUE;       // what is left before the next hit lands
                for (int m = j; m < n; m++) {       // a hold ends before the next hit lands
                    if (x.hits.get(m).miss) continue;
                    room = tHit + p.spread(m) - at;
                    hold = Math.min(hold, room);
                    break;
                }
                int stop = 0;                       // time stops for the heaviest hit of the instant
                for (int m = i; m < j; m++) {
                    Hit h = x.hits.get(m);
                    if (!h.miss) stop = Math.max(stop, actions.stop(actions.weight(s.mult, h.crit, h.kills(), Moments.star(h.target)), room));
                }
                stopEnds = stop > 0 ? at + actions.stopAfter + stop + Actions.TICK : 0;
                if (hold > 0 || stop > 0) put(at, Cue.Kind.HOLD, "hit", u, j - i == 1 ? x.hits.get(i).target : null, hold, NONE, stop > 0 ? stop : NONE, null);
                for (int m = i; m < j; m++) {
                    Hit h = x.hits.get(m);
                    if (evolved != null) evolved.before(x, x, h, at, evolved.nextOn(x, h.target, p.spread(n - 1) - p.spread(m)));
                    land(h, p, s.mult, at, hold, room, stop, m, stays && evolved == null ? tStay : 0, u);
                    if (evolved != null) {
                        int answer = at + actions.answer(hold, actions.weight(s.mult, h.crit, h.kills()), room), leg = evolved.nextLeg(x);
                        evolved.after(x, x, h, at, answer, j < n ? tHit + p.spread(j) : leg == Integer.MAX_VALUE ? leg : at + leg, x.hits.subList(m + 1, j));
                    }
                }
                i = j;
            }
            if (evolved != null) {
                if (n == 0) for (Evolved.Note o : x.grown.read) evolved.moment(o, tHit, x);
                if (n == 0) evolved.lands(x, tHit, p.recoil + p.linger);
                evolved.whole(x, evolved.legs(x, n == 0 ? tHit : tHit + p.spread(n - 1)));
            }
            boolean among = false;      // (FOES) a leap that lands among the band: it stays there, at the back of whom it struck
            for (Trick o : x.tricks) among |= o.told.event().equals("lands among");
            if (among) put(tRecoil + p.rest, Cue.Kind.MOVE, "among", u, x.hits.isEmpty() ? null : x.hits.get(x.hits.size() - 1).target, 420, NONE, NONE, null);
            else if (dash) put(tRecoil + p.rest, Cue.Kind.MOVE, "home", u, null, Math.max(p.recoil - p.rest, actions.knockback), NONE, NONE, null);
            if (p.recoil > 0) sound(tRecoil + p.rest, "recoil", 0, p);
            for (Unit m : threats.getOrDefault(u, List.of())) put(Math.max(t, tHit - Marked.WHITE), Cue.Kind.MARK, "hot", m, u, 0, NONE, NONE, null);
            safe(u, tHit);              // a wound-up blow has landed: the ground under them is marked no more
        } else if (holds) {             // each undead reads the roll: it cowers, or it stands
            for (Hit h : x.hits) {
                effect(tHit, "land", h.target, null, 0, p, null);
                say(tHit, h.target, h.word);
                if (!h.held) continue;
                clip(tHit + 200, "dazed", h.target, null, 0);
                Shown sh = see(h.target);
                put(tHit + 200, Cue.Kind.PLATE, sh.words.contains("cowers") ? "keyword-again" : "keyword-on", h.target, null, 0, NONE, NONE, "cowers");
                sh.words.add("cowers");
            }
            if (evolved != null) {
                for (Hit h : x.hits) evolved.after(x, x, h, tHit, tHit + 200, Integer.MAX_VALUE, List.of());
                evolved.legs(x, tHit);
            }
            sound(tHit, "hit", 0, p);
            Hit last = x.hits.isEmpty() ? null : x.hits.get(x.hits.size() - 1);      // (R5) Dawnward's mend, told with it
            if (last != null) told(last.snap, Math.max(tHit + 200, names(last, tHit + 250)), u, true);
        } else {
            for (Unit m : x.stood) {
                clip(tHit, "up", m, null, 0);
                put(tHit, Cue.Kind.PLATE, "show", m, null, 0, NONE, NONE, null);
                Shown sh = see(m);
                sh.down = false;
                sh.plate = true;
            }
            boolean alone = true;
            for (Unit o : involved) {
                if (o == u || o.side != u.side) continue;
                effect(tHit, "land", o, null, 0, p, null);
                alone = false;
            }
            if (alone) effect(tHit, "land", u, null, 0, p, null);
            sound(tHit, "hit", 0, p);
            if (evolved != null) {
                evolved.lands(x, tHit, p.hits + p.recoil + p.linger);
                evolved.whole(x, evolved.legs(x, tHit));
            } else for (Unit o : all()) state(o, tHit);             // what it did shows as it lands: health, shields, cover
        }
        if (stays && p.linger > 0) sound(tStay, "linger", 0, p);
        if (!x.tricks.isEmpty()) {      // (FOES) what its blows did to tricks, and theirs to us
            Actions.Plan as = p;
            int over = tricksOf(x, i -> i <= 0 ? tHit : tHit + as.spread(Math.min(i, x.hits.size()) - 1));
            if (over > tSettle) {
                tSettle = over;
                length = tSettle + settleMs - t;
            }
        }
        if (hush > tSettle) {           // a boss fell: nothing moves on until its moment is over
            tSettle = hush;
            length = tSettle + (wins ? 0 : settleMs) - t;       // (the won scene begins on its last picture)
        }
        for (int i = 0; i < x.showsWho.size(); i++) {               // a Taunt turns the shown moves as it lands; a new move waits for the settle
            Unit e = x.showsWho.get(i);
            put(e == u ? tSettle : tHit, Cue.Kind.PLATE, "intent", e, null, 0, NONE, NONE, x.showsWhat.get(i));
            if (x.showsIt.get(i) != null) omenShown(e, x.showsIt.get(i), e == u ? tSettle : tHit);
        }

        if (u.side == Unit.ENEMIES && u.hp > 0 && !u.intents.isEmpty()) {     // (R5) the move it just made is no longer what it
            String shown = see(u).intent;                                       // shows: a second one it showed before does
            boolean still = false;
            for (Intent i : u.intents) still |= text(i).equals(shown);
            if (!still) put(tSettle, Cue.Kind.PLATE, "intent", u, null, 0, NONE, NONE, text(u.intents.get(0)));
        }

        // settle
        if (!wins || tSettle > hush) put(tSettle, Cue.Kind.CAMERA, "return", null, null, Math.min(settleMs, actions.cameraReturn), NONE, NONE, null);
        for (Unit o : hidden) if (see(o).plate) put(tSettle, Cue.Kind.PLATE, "show", o, null, 0, NONE, NONE, null);
        if (x.done == null) state(u, tSettle);
        else {                          // (R5) an answer is still to play (Payback, a Follow Shot, a free Strike): the plates as
            state(u, tSettle, x.done);  // this move left them, not with what the answer changed, which it tells itself
            for (Hit h : x.hits) state(h.target, tSettle, x.done);
        }
        // (R3) a Follow Shot whose flip was asked is built after the member whose move called it has finished its turn:
        // that member's charge shows with it (a Payback's comes in an enemy's turn and changes no member's)
        if (x.answer != null) for (Unit o : this.party) if (o != u) charge(o, tSettle);
        if (b1() && x.done == null) {   // (B1) the plates' words as the action left them: pips, Bloat, Bloodrage, a Chant
            tells(u, tSettle);
            for (Hit h : x.hits) tells(h.target, tSettle);
        }
        mana(u, tSettle);
        charge(u, tSettle);
        if (evolved != null) evolved.closing(x, tSettle);
        put(tSettle, Cue.Kind.PANEL, "strip", null, null, 0, NONE, NONE, "next");
        sound(tSettle, "settle", 0, p);
        int settle = tSettle;
        if (splitEnd >= 0) {            // a splitting elite fell: the hand-off waits until what it left stands
            settle = Math.max(settle, splitEnd);
            length = Math.max(length, settle + settleMs - t);
            splitEnd = -1;
        }
        end(name + ": " + u.name, u, s.name, t, length, settle);
        if (evolved != null) evolved.beats();
    }

    /** A roll's dice as the ribbon shows them: "17", "7 / 15", and what it needed when it is one target's. */
    /**
     * A roll as the ribbon shows it: "7 · needs 6", "8/13 keeps 13 · needs 11", "8/18 keeps 18 flipped · needs 6"; a
     * move on many targets has no need of its own. Kept short since 0.1.33: the first fights in the game cut its end off.
     */
    static String dice(Roll r) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < r.dice.length; i++) b.append(i == 0 ? "" : "/").append(r.dice[i]);
        Roll.Reading one = r.readings.size() == 1 ? r.readings.get(0) : null;
        if (one != null && r.dice.length > 1) b.append(" keeps ").append(one.kept);
        if (r.flipped != 0) b.append(" flipped");
        for (Roll.Reading o : r.readings) {     // (C3) Whirling Edge: a target that read the die's better side, as a flip is marked
            if (r.readsTurned(o)) {
                b.append(" reads ").append(o.kept);
                break;
            }
        }
        if (one != null) b.append(" \u00b7 needs ").append(one.need());
        return b.toString();
    }

    /**
     * (R6) The longest a move may play by the Motion tab's lengths (BarTest's budgets): a Signature 5.5 s, 3 s played again;
     * an attack on one enemy 2.4 s; any other 2.7 s; never less than its own plan (a move the tab times longer keeps it).
     */
    private static int budget(Actions.Plan p, Skill s, boolean party, boolean attack, boolean signature, boolean again) {
        int cap = !party ? 2500 : signature ? (again ? 3000 : 5500) : attack && s.target == Skill.Target.ONE ? 2400 : 2700;
        return Math.max(cap, p.length());
    }

    /** What a wind-up that grew leaves of the settle at least, ms: the camera's way back. */
    private static final int MIN_SETTLE = 200;

    /** A move's dice as the screen shows them. */
    Throw thrown(Act x) {
        if (x.thrown == null && x.roll != null) x.thrown = Throw.of(k, x.roll);
        return x.thrown;
    }

    /** (R6) The die a reading kept before the Refrain's: the one die, or the higher or the lower of two by its terms. */
    private static int firstKept(Roll r, Roll.Reading o) {
        if (r.dice.length < 2 || o.terms.mode() == 0) return r.dice[0];
        return o.terms.mode() > 0 ? Math.max(r.dice[0], r.dice[1]) : Math.min(r.dice[0], r.dice[1]);
    }

    /** (R6) The roll as it fell, before the Refrain: "7 · needs 11", "8/13 keeps 8 · needs 11". */
    private static String firstDice(Roll r) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < r.dice.length; i++) b.append(i == 0 ? "" : "/").append(r.dice[i]);
        Roll.Reading one = r.readings.size() == 1 ? r.readings.get(0) : null;
        if (one != null && r.dice.length > 1) b.append(" keeps ").append(firstKept(r, one));
        if (r.flipped != 0) b.append(" flipped");
        if (one != null) b.append(" \u00b7 needs ").append(one.need());
        return b.toString();
    }

    /** (R6) The Refrain's die on the ribbon: "Refrain 14 · needs 11" (the blow then reads the better of the two). */
    private static String againDice(Roll r) {
        Roll.Reading one = r.readings.size() == 1 ? r.readings.get(0) : null;
        return UnitDef.Reaction.REFRAIN.label + " " + r.again + (one != null ? " \u00b7 needs " + one.need() : "");
    }

    /** (R6) "Refrain" over the Skald, and her plate's Verses one fewer: what was spent is seen spent, whether the die stood or not. */
    private void sing(Refrain rf, int at) {
        Unit sk = rf.skald();
        say(at, sk, UnitDef.Reaction.REFRAIN.label);
        Shown sh = see(sk);
        if (sh.down) return;
        Set<String> want = new LinkedHashSet<>(sh.words);
        want.removeIf(w -> w.startsWith(VERSES));
        if (rf.left() > 0) want.add(VERSES + rf.left());
        tag(sk, at, want, false);
    }

    /**
     * One target of an attack: the hit in one instant, then what it leaves. The hold's own cue is the caller's.
     * A hit has a weight (light or heavy by the move's multiplier, a critical, a kill): the weight sets how hard and
     * how long the camera shakes, which sounds lie under the hit's own, how far the unit is shoved and how long it
     * takes to answer. stop: for how long time stops on this instant's heaviest hit (the hold's cue carries it).
     */
    void land(Hit h, Actions.Plan p, double mult, int at, int hold, int room, int stop, int nth, int tStay, Unit actor) {
        Unit tgt = h.target;
        Shown sh = see(tgt);
        if (h.miss) {
            cues.add(new Cue(at, Cue.Kind.NUMBER, "miss", tgt, null, 0, NONE, NONE, null, null, h.word));
            put(at, Cue.Kind.MOVE, "sidestep", tgt, null, actions.sidestep, NONE, NONE, null);
            effect(at, "miss", tgt, null, 0, p, null);
            sound(at, "miss", 0, p);
            // (R5) a card that painted on the miss is said as on a hit (a row "when miss"), and what it changed shows with it
            int answer = at + actions.answer(hold, actions.light, room);
            int said = names(h, answer);
            told(h.snap, Math.max(answer, said), actor, true);
            return;
        }
        // the hold, the tint, the knock-back, the number, the sound and the camera's jolt together
        Actions.Weight w = actions.weight(mult, h.crit, h.kills(), Moments.star(tgt));
        if (!opt.reduced) {
            // the server times the flash and the colour, and time stops on the player's machine: each lasts as much
            // longer as the stop, so the creature is white through it
            int tint = actions.tint > 0 ? actions.tint : Math.max(hold, 66);
            boolean white = actions.flash > 0 && (evolved == null || evolved.flash(at));
            put(at, Cue.Kind.TINT, p.element, tgt, null, tint + stop, NONE, white ? Math.min(actions.flash, tint) + stop : NONE, null);
            put(at, Cue.Kind.CAMERA, "jolt", tgt, null, w.shake(), NONE, w.jolt(), null);
        }
        effect(at, "land", tgt, null, 0, p, null);
        if (h.crit) effect(at, "crit", tgt, null, 0, p, null);
        String number = h.crit ? "crit" : h.degree == Dice.GRAZE ? "graze" : "damage";
        cues.add(new Cue(at, Cue.Kind.NUMBER, number, tgt, null, 0, NONE, h.damage, p.element, null, h.word));
        sound(at, "hit", nth, p);
        if (w != actions.light) sound(at, "hit-heavy", 0, p);       // the layers under a hit's own sound: a thud from heavy up,
        if (h.crit) sound(at, "hit-crit", 0, p);                   // a crack on a critical,
        if (h.kills()) sound(at, "hit-kill", 0, p);                   // a boom on a kill
        if (h.soaked > 0 || sh.shield != h.shieldAfter) {
            effect(at, "shield", tgt, null, 0, p, null);
            put(at, Cue.Kind.PLATE, "shield", tgt, null, 0, Math.rint(sh.shield), Math.rint(h.shieldAfter), null);
            sh.shield = h.shieldAfter;
        }
        put(at, Cue.Kind.PLATE, "hp", tgt, null, 0, sh.hp, h.hpAfter, null);
        sh.hp = h.hpAfter;
        half(tgt, h.hpAfter);
        if (evolved != null) evolved.moves(tgt, at);
        charge(tgt, at);                // a hit charges the Signature of whoever takes it
        int after = at + hold;
        put(after, Cue.Kind.PLATE, "drain", tgt, null, actions.steps * actions.stepMs, NONE, NONE, null);
        int answer = at + actions.answer(hold, w, room);            // a critical and a kill hang a moment longer
        int stay = Math.max(tStay, answer);
        int said = names(h, answer);
        if (h.kills()) {
            down(tgt, answer);
            venge(h, answer);
            arrive(tgt, h.split, answer);
            told(h.snap, Math.max(answer, said), actor, true);
            return;
        }
        // how its body takes it: down to its knees when this blow broke what it wound up; down altogether when it will stand
        // back up; hard for a critical and a Stagger; else one of its hurts, the next in turn
        boolean hard = h.crit || h.kw == Skill.Keyword.STAGGER && h.applied;
        Clips.Clip took = hurt(answer, "hurt", BROKEN.equals(h.omenWord) ? "break" : h.standsBack && clips.has(tgt, "fall", null) ? "fall"
                : hurtRole(tgt, hard ? "hurt-heavy" : "hurt"), tgt);
        if (BROKEN.equals(h.omenWord)) safe(tgt, answer);
        put(answer, Cue.Kind.MOVE, "knockback", tgt, null, Math.max(p.recoil, actions.knockback), NONE, w.shove(), null);
        // what lands again where it struck: a Sunburst, a card's Burn tick (with the card's word), the Mage's Afterglow
        int g = Math.max(stay, answer + 250), by = h.next == Integer.MAX_VALUE ? h.next : at + h.next;
        for (Again a : h.again) {
            int t = Math.min(by, a.paint >= 0 ? wordAt(h, answer, a.paint) : g);
            effect(t, "land", tgt, null, 0, p, null);
            if (!opt.reduced) put(t, Cue.Kind.TINT, a.element != null ? "fire" : p.element, tgt, null, actions.tint > 0 ? actions.tint : 100, NONE, NONE, null);
            cues.add(new Cue(t, Cue.Kind.NUMBER, "struck", tgt, null, 0, NONE, a.dmg, a.element != null ? a.element : p.element, null, a.word));
            if (a.shield != sh.shield) {
                put(t, Cue.Kind.PLATE, "shield", tgt, null, 0, Math.rint(sh.shield), Math.rint(a.shield), null);
                sh.shield = a.shield;
            }
            put(t, Cue.Kind.PLATE, "hp", tgt, null, 0, sh.hp, a.hp, null);
            sound(t, "hit", 0, p);
            sh.hp = a.hp;
            if (a.card != null && a.by != null) say(t, a.by, a.by.name + "'s " + a.card);     // (R5) a card's Afterglow says its name
            if (a.hp <= 0 && h.fell) {  // the second landing put it down
                int fall = t + actions.answer(0, w, Integer.MAX_VALUE);
                down(tgt, fall);
                venge(h, fall);
                arrive(tgt, h.split, fall);
                told(h.snap, Math.max(fall, said), actor, true);
                return;
            }
            if (a.hp <= 0) {            // (R5) it did not stay down: it stands back up at 1, as a Zombie the die left does
                cues.add(new Cue(t + 350, Cue.Kind.NUMBER, "word", tgt, null, 0, NONE, NONE, null, null, "Stands back up"));
                clip(t + 350, "stand", tgt, null, 0);
                put(t + 350, Cue.Kind.PLATE, "hp", tgt, null, 0, sh.hp, 1, null);
                sh.hp = 1;
            } else {
                hurt(t + 100, "hurt", hurtRole(tgt, "hurt"), tgt);
            }
            g = Math.max(g, t) + 250;
        }
        if (h.standsBack) {             // a Zombie the die did not put down: it stands back up at 1
            // it falls first, where it has a fall to play, and gets up from there
            int up = Math.min(by, answer + Math.max(350, clips.has(tgt, "fall", null) && took != null ? took.ms() - Actions.TICK : 0));
            clip(up, "stand", tgt, null, 0);
            cues.add(new Cue(up, Cue.Kind.NUMBER, "word", tgt, null, 0, NONE, NONE, null, null, "Stands back up"));
            put(up, Cue.Kind.PLATE, "hp", tgt, null, 0, sh.hp, 1, null);
            sh.hp = 1;
        }
        if (h.vigil != null) {          // the Healer's Vigil: a blow that left an ally low is answered with a mend
            int m = Math.min(by, answer + 200);
            say(m, h.vigil, "Vigil");
            Shown hs = see(h.vigil);
            if (h.vigilMana != hs.mana) {       // the mend's mana
                put(m, Cue.Kind.PANEL, "mana", h.vigil, null, actions.steps * actions.stepMs, hs.mana, h.vigilMana, null);
                hs.mana = h.vigilMana;
            }
            put(m, Cue.Kind.NUMBER, "heal", tgt, null, 0, NONE, h.mend, null);
            put(m, Cue.Kind.PLATE, "hp", tgt, null, 0, sh.hp, h.mendHp, null);
            sh.hp = h.mendHp;
        }
        if (h.dazzled) {                // the Healer's light Strike (E4): a word, and the plate's tag says it
            cues.add(new Cue(stay, Cue.Kind.NUMBER, "word", tgt, null, 0, NONE, NONE, null, null, "Dazzled"));
            put(stay, Cue.Kind.PLATE, sh.words.contains("dazzled") ? "keyword-again" : "keyword-on", tgt, null, 0, NONE, NONE, "dazzled");
            sh.words.add("dazzled");
        }
        if (h.numbed) {                 // a Ghoul's Rend: the member's next turn is a Strike or a Guard
            cues.add(new Cue(stay, Cue.Kind.NUMBER, "word", tgt, null, 0, NONE, NONE, null, null, "Numb"));
            put(stay, Cue.Kind.PLATE, sh.words.contains("numb") ? "keyword-again" : "keyword-on", tgt, null, 0, NONE, NONE, "numb");
            sh.words.add("numb");
        }
        if (h.kw != null && !h.applied) {       // a Stagger on a steady target
            put(stay, Cue.Kind.NUMBER, "steady", tgt, null, 0, NONE, NONE, null);
        } else if (h.kw != null) {
            // something left behind: on the unit and on the ground, not only on a plate
            boolean had = sh.words.contains(h.kw.word);
            effect(stay, "stay-unit", tgt, null, 0, p, h.kw.word);
            effect(stay, "stay-ground", tgt, null, 0, p, h.kw.word);
            put(stay, Cue.Kind.PLATE, had ? "keyword-again" : "keyword-on", tgt, null, 0, NONE, NONE, h.kw.word);     // applied again, it never stacks
            sound(stay, "keyword", 0, p, h.kw.word);
            sh.words.add(h.kw.word);
        }
        // (R5) what else changed in this blow, as the rules stood when it was told: a card's status, a mark laid or
        // lifted, a goad and the shown move it turned, a mend, a Burn passed on, a cowering ended by the hurt
        told(h.snap, Math.max(answer, said), actor, true);
    }

    /**
     * What answered the blow by name, said even when it kills: a reaction, a weakness or a resist, an Omen broken, the
     * cards that painted ("Mage's Scorch"), then Kill Draw. Returns when the last card word is said (the answer if none).
     */
    private int names(Hit h, int answer) {
        Unit tgt = h.target;
        int last = answer;
        if (h.reacted != null) say(answer + 100, h.reactBy, h.reacted);    // a reaction: "Icebreak" over the one who struck
        if (h.elementWord != null) say(answer + 100, tgt, h.elementWord);  // the elements: "Weak" or "Resisted" over the target
        if (h.omenWord != null) {                                           // (B1) "Broken" stays, "Bloated" is a word as any
            say(answer + (h.elementWord != null ? 350 : 100), tgt, h.omenWord, BROKEN.equals(h.omenWord) ? actions.small("broken", 1) : 0);
        }
        for (int i = 0; i < h.paintBy.size(); i++) {      // the cards that painted on it: "Mage's Scorch"
            last = wordAt(h, answer, i);
            say(last, h.paintBy.get(i), h.paintBy.get(i).name + "'s " + h.paintCard.get(i));
            for (Mend m : h.mends) if (m.paint() == i) mended(last, m.unit(), m.hp(), m.shield());     // (R5) what it mended
        }
        for (int i = 0; i < h.sayBy.size(); i++) {        // (R3) after them: "Kill Draw" over the Ranger
            say(answer + 150 + 250 * (i + h.paintBy.size() + (h.reacted != null ? 1 : 0)), h.sayBy.get(i), h.sayWord.get(i));
        }
        return last;
    }

    /** When the i-th card word of a blow is said. */
    private static int wordAt(Hit h, int answer, int i) {
        return answer + 150 + 250 * (i + (h.reacted != null ? 1 : 0));
    }

    /**
     * What a splitting elite left arrives where it fell (0.1.34): a moment after the fall each of the two comes in at
     * its place (MOVE arrive, from the elite), its plate up with its health, and the enemies' side stands again with
     * them in it, every enemy sliding to its new seat for the regroup's length (the world works the seats out with
     * Stage, as it laid the fight). The action's hand-off waits until they stand (build), so the next turn's ring and
     * camera never come in while they slide.
     */
    void arrive(Unit dying, List<Unit> left, int downAt) {
        arrive(dying, left, downAt, null);
    }

    /** ... how: seat, runs, or null: from the place of whoever brought them (tricks.json "comes"). */
    private void arrive(Unit dying, List<Unit> left, int downAt, String how) {
        if (left == null || left.isEmpty()) return;
        goesOn();
        int at = downAt + actions.small("arrive", 1);
        int ms = actions.small("regroup", 1);
        for (Unit c : left) {
            Shown sh = see(c);
            put(at, Cue.Kind.MOVE, "arrive", c, dying, ms, NONE, NONE, how);
            put(at, Cue.Kind.PLATE, "show", c, null, 0, NONE, NONE, null);
            put(at, Cue.Kind.PLATE, "hp", c, null, 0, NONE, sh.hp, null);
            sh.plate = true;
            sh.down = false;
        }
        // nothing is asked of them, nor of anyone, until they show clips (small.fresh): they rise out of where it fell
        splitEnd = Math.max(splitEnd, at + Math.max(ms, actions.small("fresh", 1)));
    }

    /** Where the last arrival's regroup ends in the action being built; -1 for none. */
    private int splitEnd = -1;

    /** (GROWTH) ... for what is no action: read once, then it is nobody's; -1 for none. */
    int arrived() {
        int end = splitEnd;
        splitEnd = -1;
        return end;
    }

    /** A vengeful elite, falling, hits whoever killed it. */
    private void venge(Hit h, int at) {
        if (h.venged == null) return;
        int v = at + 400;
        Shown sh = see(h.venged);
        cues.add(new Cue(v, Cue.Kind.NUMBER, "struck", h.venged, null, 0, NONE, h.venge, null, null, "Vengeance"));
        hurt(v, "hurt", hurtRole(h.venged, "hurt"), h.venged);
        put(v, Cue.Kind.PLATE, "hp", h.venged, null, 0, sh.hp, h.vengeHp, null);
        sh.hp = h.vengeHp;
        if (h.vengeFell) down(h.venged, v + 300);
    }

    /** (R5) An answer is queued: the move it answers (the last one open) keeps the rules as it left them. */
    private void answered() {
        Act a = !queued.isEmpty() ? queued.get(queued.size() - 1) : act;
        if (a != null && a.done == null) a.done = snapAll();
    }

    /** (R5) A unit's plate as a snapshot has it: a heal, its shield, its words. */
    void state(Unit u, int at, Snap s) {
        Shown sh = see(u);
        Integer hp = s.hp.get(u);
        if (hp == null || sh.down && hp <= 0) return;
        if (hp > sh.hp) {
            put(at, Cue.Kind.NUMBER, "heal", u, null, 0, NONE, hp - sh.hp, null);
            put(at, Cue.Kind.PLATE, "hp", u, null, 0, sh.hp, hp, null);
            sh.hp = hp;
        }
        double shield = s.shield.get(u);
        if (shield != sh.shield) {
            if (shield > sh.shield) put(at, Cue.Kind.EFFECT, "shield", u, null, 0, NONE, NONE, null);
            put(at, Cue.Kind.PLATE, "shield", u, null, 0, Math.rint(sh.shield), Math.rint(shield), null);
            sh.shield = shield;
        }
        if (!sh.down) tag(u, at, s.words.get(u), false);
    }

    /** (R5) Every blow of the open action and what answers it. */
    private List<Hit> openHits() {
        if (evolved != null) return evolved.openHits();
        List<Hit> out = new ArrayList<>();
        if (act != null) out.addAll(act.hits);
        for (Act q : queued) out.addAll(q.hits);
        return out;
    }

    void down(Unit unit, int at) {
        Shown sh = see(unit);
        Moments.Scene falls = fallOf(unit);
        int fall = Math.max(at, stopEnds);              // a boss's fall is a moment of its own, once the stop is over
        takesOff(falls == null ? at : fall, unit, HALF);
        takesOff(falls == null ? at : fall, unit, ELITE);
        clip(falls == null ? at : fall + falls.down(), "down", unit, null, 0);
        if (unit.side == Unit.ENEMIES) {
            fell = unit;
            fellAt = at;
            if (act != null && act.actor != null && act.actor.side == Unit.PARTY) felled = act.actor;
        }
        if (unit.side == Unit.ENEMIES) put(at, Cue.Kind.EFFECT, "kill", unit, null, 0, NONE, NONE, null);     // a member may stand up again
        safe(unit, at);
        if (falls != null) {
            goesOn();
            wins = wins(unit);          // and where it wins the fight, the won scene takes over from its last picture
            winning = falls;
            whoFell = unit;
            wonAt = fall;
            write(falls, unit, Moments.FALLS, fall, wins);
            hush = Math.max(hush, fall + (wins ? falls.on() : falls.length()));
        }
        for (Map.Entry<Unit, List<Unit>> t : threats.entrySet()) {       // and it is under no blow any more
            if (t.getValue().remove(unit)) put(at, Cue.Kind.MARK, "safe", unit, t.getKey(), 0, NONE, NONE, null);
        }
        if (falls == null) sound(at, "fall", 0, null);              // (a great one still stands there: its scene says when it comes down)
        put(at, Cue.Kind.MARK, "clear", unit, null, 0, NONE, NONE, null);
        put(at + actions.small("fall", 1), Cue.Kind.PLATE, "hide", unit, null, 0, NONE, NONE, null);
        sh.plate = false;
        sh.down = true;
        sh.hp = 0;
        // what was on it goes with it: a fallen member's row stays, and kept its NUMB until 0.1.37 (seen Dec 12);
        // (R5) every word, Dazzle, a mark and an Omen's words too
        tag(unit, at, Set.of(), false);
        sh.shield = unit.shield;
        for (Unit f : all()) {          // (R5) a goad toward it ends with it
            if (f.goadBy == unit && see(f).words.contains("goaded")) flag(f, at, "goaded", false);
        }
    }

    /**
     * With motion reduced time does not run slowly, and what has a clock of its own (a clip, a thing a scene stands) would be ahead of its sounds: it begins later by as
     * much as the slowed time would have taken from it.
     */
    private static int late(Moments.Scene sc, int at) {
        double late = 0;
        for (Moments.Beat b : sc.beats()) if (b.does().equals("slow") && at >= b.at() && at < b.at() + b.ms()) late += (b.at() + b.ms() - at) * (1 - b.num("speed", 0.5));
        return (int) Math.round(late);
    }

    /** The scene in which this one falls, if it has one and the run has not shown it yet; null: it falls as anybody does. */
    private Moments.Scene fallOf(Unit unit) {
        return opt.seen.contains(Moments.key(unit, Moments.FALLS)) ? null : moments.of(unit, Moments.FALLS);
    }

    /** Is the fight won as this one falls? Nobody else of theirs stands, and nothing comes out of it: neither the two of a splitting one nor what sat in the giant's chest. */
    private boolean wins(Unit unit) {
        if (reeling || unit.side != Unit.ENEMIES || unit.trk == dev.fragment.rpg.rules.foes.Trick.STONE || unit.affix == Unit.Affix.SPLITTING) return false;
        for (Unit f : foes) if (f != unit && f.hp > 0) return false;
        return true;
    }

    /** Time runs slower before the blow that fells a great one lands, so that he sees it coming: so slow; how much of the strike's own time goes by in it, ms. */
    private static final double SLOWS = 0.4;
    private static final int SEEN_COMING = 96;

    /** Is a blow of this move the one that fells a boss whose fall is a scene? */
    private boolean fells(Act x) {
        for (Hit h : x.hits) if (!h.miss && h.kills() && Moments.star(h.target) && fallOf(h.target) != null) return true;
        return false;
    }

    /** Brings the picture of one unit up to what the rules now say, with a cue for each thing that changed. */
    private void sync(Unit u, int at) {
        if (evolved != null) evolved.stand(evolved.want(), at);        // (GROWTH) a shield whose time is over, and the like
        state(u, at);
        mana(u, at);
        charge(u, at);
    }

    /** Health, shield and what is on the unit. */
    private void state(Unit u, int at) {
        Shown sh = see(u);
        if (sh.down && u.hp <= 0) return;
        if (u.hp > sh.hp) {             // a heal; damage always comes with its own cue (R5: never here, where it would be told
            put(at, Cue.Kind.NUMBER, "heal", u, null, 0, NONE, u.hp - sh.hp, null);      // late and with no number: an answer
            put(at, Cue.Kind.PLATE, "hp", u, null, 0, sh.hp, u.hp, null);               // not built yet tells it with its own)
            sh.hp = u.hp;
        }
        if (u.shield != sh.shield) {
            if (u.shield > sh.shield) put(at, Cue.Kind.EFFECT, "shield", u, null, 0, NONE, NONE, null);
            put(at, Cue.Kind.PLATE, "shield", u, null, 0, Math.rint(sh.shield), Math.rint(u.shield), null);
            sh.shield = u.shield;
        }
        tag(u, at, words(u), false);
    }

    /** (B1) Is any of the keys on whose words an enemy's plate may carry? With all of them off nothing here writes a cue. */
    private boolean b1() {
        return k.omens() || k.CHIEF_WILD == 2 || k.AURA == 2;
    }

    /**
     * (B1) An enemy plate's words as the rules stand now: its Omen ("winds up 3", "winds up" with no pips; "broken" while
     * a broken one is still shown), its Bloat ("bloat 2/3"), "bloodrage" while it holds, "chanting" while her Chant does;
     * and with Omens on, the Buffet a break leaves.
     */
    private void tells(Unit u, int at) {
        Shown sh = see(u);
        if (sh.down && u.hp <= 0) return;
        tag(u, at, words(u), false);
    }

    /**
     * (R5) The words the rules put on a unit's plate now: its statuses, a Guard, a cover, a Taunt, a Rally, Numb, Dazzle,
     * a mark (Grudge's "marked", the Ranger's "quarry"), a cowering, a card's goad while it holds; and with the bosses'
     * keys an enemy's Omen ("winds up 3", "winds up" with no pips; "broken" while a broken one is still shown), its Bloat
     * ("bloat 2/3", "bloated"), "bloodrage" while it holds, "chanting" while her Chant does.
     */
    private Set<String> words(Unit u) {
        Set<String> w = new LinkedHashSet<>();
        if (u.burnT > 0) w.add("burn");
        if (u.chill > 0) w.add("chill");
        if (u.buffet > 0) w.add("buffet");
        if (u.stag) w.add("stagger");
        if (u.guard) w.add("guard");
        if (u.coverT > 0) w.add("cover");
        if (u.taunt > 0) w.add("taunt");
        if (u.rally > 0) w.add("rally");
        if (u.numb > 0) w.add("numb");
        if (u.dazzle > 0) w.add("dazzled");
        if (!u.marks.isEmpty()) w.add("marked");        // (C3) Grudge's mark, a word on its plate
        if (u.quarry > 0) w.add("quarry");              // (R3) the Ranger's Quarry, while it holds
        if (u.cower > 0) w.add("cowers");
        if (u.goadN > 0 && u.goadBy != null && u.goadBy.hp > 0) w.add("goaded");      // (R5) a card's goad
        if (u.wound > 0) w.add(WOUND + u.wound);        // (WOUNDS) what cannot be mended before the fight is over
        if (tricks != null) {                           // (FOES) the word of a creature's trick, which starts with a capital
            String t = dev.fragment.rpg.rules.foes.Tricks.word(u);
            if (t != null) w.add(t);
        }
        skaldWords(u, w);
        if (evolved != null) evolved.words(u, w);
        if (u.side == Unit.ENEMIES && b1()) {
            String omen = null;
            for (Intent it : u.intents) {
                if (!it.told) continue;
                omen = it.broken ? "broken" : it.brace > 0 ? "winds up " + Math.max(0, it.pips) : "winds up";
                if (!it.broken) break;
            }
            if (omen != null) w.add(omen);
            if (k.BLOAT != 0 && u.burstDue) w.add("bloated");
            else if (k.BLOAT != 0 && u.bloat > 0) w.add("bloat " + u.bloat + "/" + k.BLOAT);
            if (Dice.bloodrage(k, u)) w.add("bloodrage");
            if (u.chantLeft > 0) w.add("chanting");
        }
        return w;
    }

    /** (WOUNDS) A deep wound's word on a member's plate, with how much it holds: "wound 12". */
    public static final String WOUND = "wound ";

    /** (R6) The Skald's pool's word on her plate: "verses 2" (none at 0); the plate's tag says "Verses 2". */
    static final String VERSES = "verses ";

    /**
     * (R6) The Skald's words: her pool ("verses 2", none at none), and on any member a Tempo ("tempo") or an Anthem
     * ("anthem") holds until the roll or the skill it frees spends it. With SKALD off nobody has any of them.
     */
    private static void skaldWords(Unit u, Set<String> w) {
        if (Dice.sings(u) && u.verses > 0) w.add(VERSES + u.verses);
        if (u.tempo) w.add("tempo");
        if (u.anthem) w.add("anthem");
    }

    /** The four statuses a blow leaves behind: on the unit and on the ground as they go on (BarTest's rule 3). */
    private static final Set<String> LEFT = Set.of("burn", "chill", "buffet", "stagger");

    /**
     * (R5) A plate's tag brought to these words: what is no longer so goes off, what is new goes on. left: what a blow or
     * a card laid, so a status goes on as a blow's keyword does, on the unit and on the ground with its sound.
     */
    private void tag(Unit u, int at, Set<String> want, boolean left) {
        Shown sh = see(u);
        int hurt = wound(sh.words), now = wound(want);
        if (now > hurt) say(at, u, "Deep wound");
        for (String w : new ArrayList<>(sh.words)) {
            if (want.contains(w)) continue;
            put(at, Cue.Kind.PLATE, "keyword-off", u, null, 0, NONE, NONE, w);
            sh.words.remove(w);
        }
        for (String w : want) {
            if (sh.words.contains(w)) continue;
            if (left && LEFT.contains(w)) {
                cues.add(new Cue(at, Cue.Kind.EFFECT, "stay-unit", u, null, 0, NONE, NONE, w, null));
                cues.add(new Cue(at, Cue.Kind.EFFECT, "stay-ground", u, null, 0, NONE, NONE, w, null));
                sound(at, "keyword", 0, null, w);
            }
            put(at, Cue.Kind.PLATE, "keyword-on", u, null, 0, NONE, NONE, w);
            sh.words.add(w);
        }
    }

    /** (WOUNDS) How much a plate's words say cannot be mended; 0 for none. */
    private static int wound(Set<String> words) {
        for (String w : words) if (w.startsWith(WOUND)) return Integer.parseInt(w.substring(WOUND.length()));
        return 0;
    }

    /** (R5) The rules now, for every unit of the fight (Snap). */
    Snap snapAll() {
        Snap n = new Snap();
        if (evolved != null) n.holds = evolved.want();
        for (Unit u : all()) {
            n.hp.put(u, u.hp);
            n.shield.put(u, u.shield);
            n.words.put(u, words(u));
            if (u.side != Unit.ENEMIES) continue;
            List<String> it = new ArrayList<>(u.intents.size());
            for (Intent i : u.intents) it.add(text(i));
            n.intents.put(u, it);
        }
        return n;
    }

    /** A shown move as its plate says it: "Bite > Mage". */
    private static String text(Intent intent) {
        return intent.skill.name + (intent.target == null ? "" : " > " + intent.target.name);
    }

    /** The blow told last, while its action is open: what the rules change before the next blow is told with it. */
    private Hit recent;

    /** (GROWTH) What the last blow changed is told with it as it was known; what changes from here on is somebody else's to tell. */
    void settled() {
        recent = null;
    }

    /** (GROWTH) The fight is over, and what stood went with it. */
    private boolean over, won;

    boolean over() {
        return over;
    }

    /** (GROWTH) A move without a roll has done its own part (a shield, a mend, a stance): cards and forms tell the rest. */
    @Override
    public void used(Unit unit, Skill skill) {
        if (evolved != null) evolved.landed();
    }

    @Override
    public void shield(Unit member, Skill skill, Unit target) {
        if (evolved != null) evolved.landed();
    }

    @Override
    public void heal(Unit member, Skill skill, int amount) {
        if (evolved != null) evolved.landed();
    }

    @Override
    public void enemyHeal(Unit enemy, Skill skill, Unit target) {
        if (evolved != null) evolved.landed();
    }

    /**
     * (R5) The rules moved on: the last blow told takes the rules as they stand now (all but one unit's: the target of a
     * blow being told, whose own hurt is that blow's to tell).
     */
    void touch(Unit except) {
        if (recent == null) return;
        Snap n = snapAll();
        if (except != null && recent.snap != null && recent.snap.hp.containsKey(except)) {
            n.hp.put(except, recent.snap.hp.get(except));
            n.shield.put(except, recent.snap.shield.get(except));
            n.words.put(except, recent.snap.words.get(except));
            n.intents.put(except, recent.snap.intents.get(except));
        }
        // (R6) a Verse spent on a move not built yet is that move's to tell (its Refrain): a blow before it keeps her words
        for (Act a : singing) {
            Unit sk = a.refrain.skald();
            if (!a.hits.contains(recent) && recent.snap != null && recent.snap.words.containsKey(sk)) n.words.put(sk, recent.snap.words.get(sk));
        }
        recent.snap = n;
    }

    /** (R5) A blow begins to be told: what came before it goes with the blow before; this one starts from the rules now. */
    private void told(Hit h) {
        touch(h.target);
        h.snap = snapAll();
        recent = h;
    }

    /**
     * (R5) Brings every standing plate's tag to what a snapshot of the rules says, at this moment (a status laid as a
     * blow leaves one), and an enemy's shown move a card turned (a goad) shown again with its new target. Not the actor's
     * own shown move, which its action shows. Health and shields are not taken from it: a blow told later may have
     * changed them since; a card's mend is told with its word (Mend).
     */
    void told(Snap s, int at, Unit actor, boolean left) {
        if (s == null) return;
        if (evolved != null) {
            at = evolved.later(at);
            if (s.holds != null) evolved.stand(s.holds, at);
        }
        for (Map.Entry<Unit, Integer> e : s.hp.entrySet()) {
            Unit u = e.getKey();
            Shown sh = see(u);
            if (sh.down || !sh.plate || u.hp <= 0) continue;       // one a later blow puts down loses its words as it falls
            tag(u, at, s.words.get(u), left);
            List<String> its = s.intents.get(u);
            if (u == actor || its == null || its.isEmpty() || sh.intent == null || its.contains(sh.intent)) continue;
            String move = sh.intent.contains(" > ") ? sh.intent.substring(0, sh.intent.indexOf(" > ")) : sh.intent;
            String now = its.get(its.size() - 1);
            for (String t : its) {
                if (t.equals(move) || t.startsWith(move + " > ")) {
                    now = t;
                    break;
                }
            }
            put(at, Cue.Kind.PLATE, "intent", u, null, 0, NONE, NONE, now);
        }
    }

    /** A party member's mana, counted in steps. */
    void mana(Unit u, int at) {
        if (u.side != Unit.PARTY) return;
        Shown sh = see(u);
        int mana = (int) Math.floor(u.mana);
        if (mana == sh.mana) return;
        put(at, Cue.Kind.PANEL, "mana", u, null, actions.steps * actions.stepMs, sh.mana, mana, null);
        sh.mana = mana;
    }

    /** A party member's Signature charge, counted in steps. */
    void charge(Unit u, int at) {
        if (u.side != Unit.PARTY) return;
        Shown sh = see(u);
        int sig = Math.max(0, u.sigc);
        if (sig == sh.sig) return;
        put(at, Cue.Kind.PANEL, "signature", u, null, actions.steps * actions.stepMs, sh.sig, sig, null);
        sh.sig = sig;
    }

    private boolean flag(Unit u, int at, String word, boolean now) {
        Shown sh = see(u);
        if (sh.words.contains(word) != now) {
            put(at, Cue.Kind.PLATE, now ? "keyword-on" : "keyword-off", u, null, 0, NONE, NONE, word);
            if (now) sh.words.add(word);
            else sh.words.remove(word);
        }
        return now;
    }

    Shown see(Unit u) {
        Shown sh = shown.get(u);
        if (sh == null) {
            sh = new Shown();
            sh.hp = u.hp;
            sh.shield = u.shield;
            sh.mana = (int) Math.floor(u.mana);
            sh.sig = Math.max(0, u.sigc);
            sh.down = u.hp <= 0;
            sh.plate = u.hp > 0;
            shown.put(u, sh);
        }
        return sh;
    }

    List<Unit> all() {
        List<Unit> out = new ArrayList<>(party);
        out.addAll(foes);
        return out;
    }

    /** The last hit on this unit in the open action or what answers it: a Payback's blow comes last. */
    private Hit lastHit(Unit target) {
        if (evolved != null) return evolved.lastHit(target);
        for (int j = queued.size() - 1; j >= 0; j--) {
            Act q = queued.get(j);
            for (int i = q.hits.size() - 1; i >= 0; i--) if (q.hits.get(i).target == target) return q.hits.get(i);
        }
        if (act == null) return null;
        for (int i = act.hits.size() - 1; i >= 0; i--) if (act.hits.get(i).target == target) return act.hits.get(i);
        return null;
    }

    /** Where the next beat starts. With a lead it may start inside the settle of the action before it. */
    int begin(int lead) {
        if (hush > cursor) {            // a Burn took a boss: its fall is waited for
            cursor = hush;
            settleAt = -1;
        }
        return lead > 0 && settleAt >= 0 ? Math.max(settleAt, cursor - lead) : cursor;
    }

    /** Closes a beat. move: the action's name in the rules, or null for a beat that is no action. */
    void end(String name, Unit unit, String move, int start, int length, int settle) {
        beats.add(new Beat(name, unit, move, start, length, settle));
        cursor = Math.max(cursor, start + length);
        settleAt = settle;
    }

    /** A word over a unit for a moment: Cowers, Regenerates, Onrush, ... */
    void say(int at, Unit unit, String word) {
        say(at, unit, word, 0);
    }

    /** A word that stays for ms (0: as long as any word does). */
    private void say(int at, Unit unit, String word, int ms) {
        cues.add(new Cue(at, Cue.Kind.NUMBER, "word", unit, null, ms, NONE, NONE, null, null, word));
    }

    // ---- the bodies

    /** The clip a unit plays for a role in this move, the next of its own in turn (clips.json); null if it has none. */
    Clips.Clip pick(Unit u, String role, String move) {
        return clips.of(u, role, move, see(u).turns.merge(role, 1, Integer::sum) - 1);
    }

    /** A clip cue with the unit's own clip for the role in its text; no text where it has none. */
    void clip(int at, String role, Unit u, String move, int lasts) {
        Clips.Clip c = pick(u, role, move);
        put(at, Cue.Kind.CLIP, role, u, null, lasts, NONE, NONE, c == null ? null : c.name());
    }

    /** What a unit's body answers a blow with (hurt), played as this role of its own; nothing where it takes blows without a stir. */
    Clips.Clip hurt(int at, String cue, String role, Unit u) {
        Clips.Clip c = pick(u, role, null);
        put(at, Cue.Kind.CLIP, cue, u, null, 0, NONE, NONE, c != null ? c.name() : role.equals("hurt-broken") ? "" : null);
        return c;
    }

    /** The hurt that fits what the body holds: on its knees it stays there, wound up or guarding it has one of its own. */
    String hurtRole(Unit u, String role) {
        String pose = bodies.pose(u, see(u).words);
        if (pose == null) return role;
        String own = "hurt-" + pose;
        return pose.equals("broken") || clips.has(u, own, null) ? own : role;
    }

    /**
     * The ground under everyone a wound-up blow will reach is marked as long as it winds up (MARK threat, under one member
     * and from one enemy), and let go when it lands, is broken or its maker falls (MARK safe). Whom it reaches is the
     * rules' (Dice.areas), read as each segment is taken: a member that steps into the front rank is marked as it does.
     */
    private void threaten() {
        for (Unit e : new ArrayList<>(foes)) {
            Intent omen = e.hp > 0 && !see(e).down ? Intent.omenOf(e) : null;
            if (omen == null) {
                safe(e, cursor);
                continue;
            }
            List<Unit> was = threats.computeIfAbsent(e, x -> new ArrayList<>());
            List<Unit> now = k.FOES != 0 ? reached(k, e, omen, party) : omen.target != null ? List.of(omen.target) : Dice.areas(k, e, omen.skill, party).get(0);
            int at = was.isEmpty() ? told(e) : cursor;
            for (Unit m : new ArrayList<>(was)) {
                if (now.contains(m)) continue;
                was.remove(m);
                put(cursor, Cue.Kind.MARK, "safe", m, e, 0, NONE, NONE, null);
            }
            for (Unit m : now) {
                if (m.hp <= 0 || was.contains(m)) continue;
                was.add(m);
                put(at, Cue.Kind.MARK, "threat", m, e, 0, NONE, NONE, null);
            }
        }
    }

    /**
     * (FOES) Everybody a shown blow reaches as they stand now: whom it is aimed at and, down a line, the one behind; a row or all of them;
     * and with a Great Mace those of its own side who stand in its row.
     */
    static List<Unit> reached(Rules k, Unit e, Intent it, List<Unit> party) {
        if (it.skill.kind != Skill.Kind.ATTACK) return List.of();           // she calls a fallen one back: it falls on nobody
        if (it.target != null) return along(it);
        List<Unit> out = new ArrayList<>(Dice.areas(k, e, it.skill, party).get(0));
        if (e.trk == dev.fragment.rpg.rules.foes.Trick.BOTH && it.told) for (Unit x : e.team) if (x != e && x.hp > 0 && x.stands() == e.stands()) out.add(x);
        return out;
    }

    /** (FOES) Whom a blow on one takes: him, and down a line the one behind, who is spared while the one in front guards. */
    public static List<Unit> along(Intent it) {
        if (it.skill.area != Skill.Area.LINE || it.target.guard) return List.of(it.target);
        List<Unit> out = new ArrayList<>(2);
        out.add(it.target);
        out.addAll(Dice.behind(it.target));
        return out;
    }

    /** When in this segment a unit's plate came to say that it winds up; its end if it said so before. */
    private int told(Unit e) {
        for (Cue c : cues) if (c.unit == e && c.kind == Cue.Kind.PLATE && c.what.equals("keyword-on") && c.text != null && c.text.startsWith("winds up")) return c.at;
        return cursor;
    }

    /** The marks of this unit's wound-up blow go, if there are any. */
    void safe(Unit e, int at) {
        List<Unit> was = threats.remove(e);
        if (was != null) for (Unit m : was) put(at, Cue.Kind.MARK, "safe", m, e, 0, NONE, NONE, null);
    }

    void put(int at, Cue.Kind kind, String what, Unit unit, Unit other, int lasts, double from, double to, String text) {
        if (kind == Cue.Kind.PLATE && what.equals("intent") && unit != null) see(unit).intent = text;      // (R5) the move it shows
        String own = null;                                  // (GROWTH) a form shows it by a look of its own, and the plain one stays away
        if (evolved != null && kind == Cue.Kind.PLATE && unit != null) {
            if (what.equals("shield") && to > 0 && evolved.own(unit, "shield") || (what.equals("keyword-on") || what.equals("keyword-again")) && evolved.own(unit, text)) own = Cue.OWN;
        }
        cues.add(new Cue(at, kind, what, unit, other, lasts, from, to, text, own));
    }

    /** So long a wave takes, at the least, from who sends it to the first it reaches: it is seen to run. */
    static final int WAVE_RUNS = 450;

    /**
     * What runs along the ground to a rank or a side ({@link Waves}): when it is at the first it reaches and at the last (from, to), and
     * whether it runs or drops there. Where the travel is too short to see it run it sets out in the wind-up, low between the feet of its
     * own side, and surges as the blow is let go; its hits land when the move's timings say.
     */
    private void wave(int at, int windup, Unit u, Act x, Actions.Plan p) {
        boolean drops = p.reach.equals("drop");
        int early = drops ? 0 : Math.max(0, Math.min(WAVE_RUNS - p.travel, windup - 60)), last = p.travel + (x.hits.isEmpty() ? p.hits : p.spread(x.hits.size() - 1));
        cues.add(new Cue(at - early, Cue.Kind.EFFECT, "travel", u, null, early + p.travel + p.hits, early + p.travel, early + last, p.element, p.effect("travel"), drops ? Waves.DROPS : Waves.RUNS));
    }

    void effect(int at, String role, Unit unit, Unit other, int lasts, Actions.Plan p, String keyword) {
        cues.add(new Cue(at, Cue.Kind.EFFECT, role, unit, other, lasts, NONE, NONE, keyword != null ? keyword : p.element, p.effect(role)));
    }

    /**
     * A sound for a beat of the action, with the action's element in its text so the world side can pick the sound
     * that fits (a fire hit, a plain blow). The step raises the pitch on a run of hits.
     */
    void sound(int at, String role, int step, Actions.Plan p) {
        sound(at, role, step, p, p == null ? null : p.element);
    }

    void sound(int at, String role, int step, Actions.Plan p, String text) {
        for (int i = cues.size() - 1; i >= 0 && i >= cues.size() - 40; i--) {      // one of a kind at one moment
            Cue c = cues.get(i);
            if (c.kind == Cue.Kind.SOUND && c.at == at && c.what.equals(role)) return;
        }
        cues.add(new Cue(at, Cue.Kind.SOUND, role, null, null, 0, NONE, step > 0 ? step : NONE, text, p == null ? null : p.sound(role)));
    }
}
