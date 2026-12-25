package dev.fragment.rpg.rules;

import dev.fragment.rpg.rules.foes.Tricks;

import java.util.ArrayList;
import java.util.Collections;
import java.util.EnumSet;
import java.util.List;

/**
 * One fight, played in steps. {@link #advance()} runs the round (upkeep, the enemies' moves, whatever fires by itself)
 * until the party has to decide something or the fight is over, and {@link #asks()} says what:
 *
 * <ul>
 * <li>ORDER: the waiting member's action. Before it, at most one quick action: {@link #sip()} a potion or
 *     {@link #power()} a quick class power. Then {@link #act(Order)}.
 * <li>FLIP: a hero with a flip left has rolled ({@link #roll()}): {@link #flip(int)} turns one die over or leaves them.
 * <li>ONRUSH: the Warrior's turn starts, and he may declare his Onrush, a second action this turn: {@link #onrush(boolean)}.
 *     Then ORDER for his first action and, once it is done, ORDER again for the second (with no quick action of its own;
 *     lost if the first won the fight or he fell).
 * </ul>
 *
 * Nothing here waits or draws on a screen: a listener ({@link FightLog}) hears what happened, in order. One fight
 * belongs to one thread.
 *
 * <p>Random draws, in the reference model's order: the order roll of every unit as the fight is made; each enemy's
 * shown move and its target as a round starts; for a move its d20, a second d20 if a target makes it two dice, the
 * actor's Chill d4, then the Buffet d4 of each target; a new shown move after an enemy acts.
 */
public final class Fight {
    public enum Ask { NONE, ORDER, FLIP, ONRUSH,
        /** (GROWTH) Something else only the player decides ({@link #choice}, {@link #choose}). */
        CHOICE }

    /**
     * Whose die a FLIP asks about (C3): OWN, the waiting member's own roll; ALLY, Second Sight (the waiting holder's flip
     * on another member's roll, {@link #turnDie}); FOE, Thread Turner (the waiting holder's flip on an enemy's hit).
     */
    public enum Turning { OWN, ALLY, FOE }

    Turning turning = Turning.OWN;
    int turnDie = -1;

    /** Whose die the FLIP asked now is about. */
    public Turning turning() {
        return turning;
    }

    /** The die an ALLY or FOE ask offers to turn (the model's simulated player's pick); -1 for an OWN ask. */
    public int turnDie() {
        return turnDie;
    }

    /** Answers an asked FLIP with this player: its own flip, or for Second Sight and Thread Turner, yes or no. */
    public void answerFlip(Player p) {
        if (turning == Turning.OWN) flip(p.flip(this, pending));
        else flip(p.turn(this, pending, waiting, turnDie) ? turnDie : -1);
    }

    /** How a fight went. The action counts feed the simulator's minutes; the rest are its tallies. */
    public static final class Result {
        public boolean win;
        public int rounds;
        /** Actions the party took, and how many of them were allies' (creatures in a party seat). */
        public int partyActions, allyActions;
        public int enemyActions;
        /** Times a party member fell. */
        public int downs;
        /** Party actions that gave the same order on the same target as that member's last one. */
        public int repeats;
        public int flips;
        /** Rolls read, by side and by degree (Dice.MISS to CRIT). */
        public final int[][] degrees = new int[2][4];
        /** Enemy rolls read against a member in the front rank, and in the back; the damage that counted there. */
        public final int[] aimed = new int[2];
        public final double[] hurt = new double[2];
        /** Party actions by what they were. */
        public int strikes, skills, guards, signatures, powerActions;
        /** Rolls a Stagger weakened, by side; party members who fell in the front rank, and in the back. */
        public final int[] staggered = new int[2], fell = new int[2];
        /** Class powers used, in UnitDef.Power's order. */
        public final int[] powers = new int[UnitDef.Power.values().length];
        /** Undead a Daybreak cowed; enemy turns spent cowering; Zombies that stood back up; members a Rend numbed. */
        public int cowed, cowering, stoodBack, numbed;
        /** The evolutions' deed counters a won fight adds, by seat (Rules.CARDS): chill_kills, buffets, undead_smites. */
        public final java.util.Map<Integer, java.util.Map<String, Integer>> cdeeds = new java.util.TreeMap<>();
        public int sidesteps, stepIns, paybacks, afterglows, vigils;
        /**
         * The styles whose deeds were done in this fight (a run offers them from Rules.STYLE_FROM): a kill with a fire
         * spell (FIRE), a chilled creature killed (ICE), a win after the Warrior fell under half his health (BERSERKER),
         * an undead the Warrior killed (CRUSADER), one Daybreak that held two undead (DAWN), three Step Ins
         * (WARDEN), five hits on the Tank (JUGGERNAUT). The Seer's is a camp's ({@link Run}).
         */
        public final EnumSet<UnitDef.Style> deeds = EnumSet.noneOf(UnitDef.Style.class);
        /**
         * What styles did: enemy actions frozen, smites, Burns passed on, rolls that were a placed or kept die, dice the
         * Seer placed on enemies, burns and chills by a style's set faces, Smites on the Dawn Priest's two dice.
         */
        /** (S2) The Skald's: Verses spent, those that made a hit, War Chants, Tempos, Anthems, Encores. */
        public int verses, verseHits, warChants, tempos, anthems, encores;
        /** (S3) Verses her hits added; what each Verse turned, reading by reading: [the degree before][the degree after]. */
        public int versesFed;
        public final int[][] verseTurned = new int[4][4];
        public int steadies, killDraws, follows, weakMana, toppled, dazzles, frozen, smites, spreads, fates, placed, faceBurns, faceChills, dawnSmites;
        /**
         * (B1) Omens: shown (a Burst by Bloat too), broken by pips and by a Stagger, doing nothing on their maker's turn,
         * landing; the blows an Omen landed on a guarding member and on one that was not; the damage they did. Bloats:
         * Bursts Bloat made; chants: Chants that held, and those a Stagger cancelled.
         */
        public int omens, omenPips, omenStaggers, omenFizzles, omenLanded, omenGuarded, omenEaten, omenDmg, bloats, chants, chantsCut;
        /** (FOES) What the lands' creatures did, and what was done to their tricks: how often, by the event's name. */
        public final java.util.Map<String, Integer> tricks = new java.util.TreeMap<>();
        /** Reactions made (E3), by kind. */
        public final java.util.Map<React, Integer> reactions = new java.util.EnumMap<>(React.class);

        /** The model's estimate of how long the fight takes to play. It changes no fight. */
        public double minutes(Rules k) {
            double sec = partyActions * k.SEC_PARTY_ACTION + enemyActions * k.SEC_ENEMY_ACTION;
            if (k.REPEAT != 0) sec -= repeats * (k.SEC_PARTY_ACTION - k.SEC_REPEAT);
            return sec / 60.0;
        }
    }

    private record Turn(Unit unit, boolean first) { }

    /** What a member did, for a Repeat: the kind, the skill, the first target's slot (-1 for none). */
    private record Key(Order.Kind kind, Skill skill, int slot) { }

    public final Rules k;
    public final RulesData data;
    public final List<Unit> party;
    /** The enemies. It grows when a splitting elite falls. */
    public final List<Unit> foes;
    public final Rng rng;
    public final Supplies supplies;
    /** The enemies all act before the party in round 1 ({@link #met} CAUGHT). */
    public final boolean ambush;
    /** How the band met them: who opens round 1. */
    public final Met met;
    public final Result result = new Result();

    private final FightLog log;
    private final Key[] last;
    private final boolean[] stood;
    private List<Turn> turns = List.of();
    private int next;
    private int round;
    Ask ask = Ask.NONE;
    Unit waiting;
    /** quicked: the turn's quick action is used; declared: an Onrush this turn; again: this is its second action. */
    boolean quicked, again;
    private boolean declared;
    Roll pending;
    /** (GROWTH) With Rules.GROWTH on, growth's own loop plays the fight and nothing of the stepping below is used; null: this class does. */
    private GrownFight grown;
    private final dev.fragment.rpg.rules.foes.Ring ring;
    /** (FOES) The move of the enemy that acts now, and is it an attack; held: its action is lost to its own trick. */
    private Skill inHand;
    private boolean striking, held;
    private Key pendingKey;
    /** The enemy whose action a Payback's roll waits in; null when the pending roll is a member's own. */
    private Unit pendingEnemy;
    private boolean over;
    /** The cards' rows, read where the model reads them (null-free: a fight with no card held reads nothing). */
    private Paint paint;
    /** Free Strikes a paint queued, played when the move is whole (a Payback's first): the front plays first. */
    private final java.util.ArrayDeque<Paint.Free> strikes = new java.util.ArrayDeque<>();
    /** (R2) Follow Shots called and not yet played, each {the Ranger, the foe}: played before the cards' free Strikes. */
    private final java.util.ArrayDeque<Unit[]> follows = new java.util.ArrayDeque<>();
    /** (R2) The member whose move is being played, for a Follow Shot's flip to hand the turn back to. */
    private Unit acting;
    /** The rows are read from this pool in place of the jar's cards.json (a test's own card). */
    void pool(Cards c) {
        paint = new Paint(k, c, log);
        wire(paint);
    }

    /**
     * For the checks on loaded dice (the model's direct attack() calls): att's move on these targets, rolled and carried
     * out at once with no turn around it. An ask (Second Sight, Thread Turner) waits as in play; flip() then carries the
     * roll out and goes no further.
     */
    Roll attackNow(Unit att, List<Unit> targets, Skill s) {
        bare = true;
        Roll r = roll(att, targets, s);
        finish(r, null, null);
        return r;
    }

    /** For the checks: an enemy's action now, with no turn around it (the model's direct enemy_act() calls). */
    void enemyNow(Unit e) {
        bare = true;
        enemyAct(e);
        if (ask == Ask.NONE) enemyTail(e);
    }

    /** For the checks: a unit's upkeep, as its turn would start (the model's upkeep()). */
    void upkeepNow(Unit u) {
        upkeep(u);
    }

    /** (FOES) For the checks: what a round starts with (the freed giant's blow, what it felled, what every creature shows). */
    void roundNow() {
        Tricks.roundStarts(ring);
        theFallen();
        for (Unit e : foes) while (e.hp > 0 && e.intents.size() < e.acts()) show(e);
    }

    /** (FOES) For the checks: what is brought low changes, and what each fall does. */
    void fallenNow() {
        theFallen();
    }

    /** For the checks: u's action as if the fight waited for it (the model's act() with a chosen action). */
    void actAs(Unit u, Order o) {
        waiting = u;
        ask = Ask.ORDER;
        act(o);
    }

    /** attackNow's roll: a flip answered carries it out and stops there. */
    private boolean bare;

    /** Paint's picks: spread goes where a free Strike from the holder would (the chooser's pick, as drain's). */
    private void wire(Paint p) {
        p.strike = data.strike();
        p.picker = (u, pool) -> chooser != null ? chooser.freeStrike(this, u, pool) : Player.hardest(this, u, pool);
    }

    /** Who picks a free Strike's target: the player that plays the fight (the simulated player's attack value), or none. */
    public Player chooser;

    public Fight(Rules k, RulesData data, List<Unit> party, List<Unit> foes, Rng rng, Supplies supplies, FightLog log) {
        this(k, data, party, foes, rng, supplies, log, false);
    }

    /**
     * Gives every unit its slot (the party first) and starts each one fresh; health, Signature charge, flips, class power
     * uses and sidesteps are kept. Then the order: d20 + Speed for everyone, rolled once.
     */
    public Fight(Rules k, RulesData data, List<Unit> party, List<Unit> foes, Rng rng, Supplies supplies, FightLog log, boolean ambush) {
        this(k, data, party, foes, rng, supplies, log, Opening.of(ambush));
    }

    /** ... and what it begins with: how the enemies were met, whom the first blow struck, what waits for each member. */
    public Fight(Rules k, RulesData data, List<Unit> party, List<Unit> foes, Rng rng, Supplies supplies, FightLog log, Opening opening) {
        this.k = k;
        this.data = data;
        this.party = List.copyOf(party);
        this.foes = new ArrayList<>(foes);
        this.rng = rng;
        this.supplies = supplies != null ? supplies : new Supplies();
        this.log = log != null ? log : FightLog.NONE;
        this.met = opening.met();
        this.ambush = met == Met.CAUGHT;
        this.paint = new Paint(k, Cards.defaults(), this.log);
        wire(this.paint);
        List<Unit> all = new ArrayList<>(this.party);
        all.addAll(this.foes);
        int i = 0;
        List<Unit> steppers = new ArrayList<>(), keepers = new ArrayList<>();     // each member's own reaction, in seat order
        for (Unit u : all) {
            u.slot = i++;
            u.reset(k);
            u.team = u.side == Unit.PARTY ? this.party : this.foes;
            u.opp = u.side == Unit.PARTY ? this.foes : this.party;
            u.kept = u.style == UnitDef.Style.SEER && u.side == Unit.PARTY ? this.supplies.kept(this.party.indexOf(u)) : null;
            if (u.side == Unit.PARTY && u.reaction == UnitDef.Reaction.STEP_IN) steppers.add(u);
            if (u.side == Unit.PARTY && u.reaction == UnitDef.Reaction.VIGIL) keepers.add(u);
        }
        List<Unit> st = List.copyOf(steppers), kp = List.copyOf(keepers);
        for (Unit p : this.party) {
            p.steppers = st;
            p.keepers = kp;
        }
        if (k.GROWTH != 0) grown = new GrownFight(this, this.foes, rng, this.log);       // (GROWTH)
        begin(opening);
        for (Unit u : all) u.order = rng.d20() + u.speed + (u.affix == Unit.Affix.SWIFT ? k.SWIFT : 0);
        ring = k.FOES != 0 ? Tricks.starts(this, this.foes, this.log) : null;       // (FOES)
        last = new Key[this.party.size()];
        stood = new boolean[this.party.size()];
        this.log.begins(order(false), met);
    }

    /** What waits at the fight's start, after every unit's reset and before the order is rolled; no draw (the model's ev_start). */
    private void begin(Opening o) {
        for (Opening.Start x : o.starts()) {
            Unit u = party.get(x.seat());
            if (u.hp <= 0) continue;
            switch (x.what()) {
                case MANA -> u.mana = Math.max(0.0, Math.min(u.maxMana, u.mana + x.share() * u.maxMana));
                case EDGE -> u.anthem = true;               // two dice, the higher, on its first roll: spent by the roll it sits on
                case CHILL -> u.chill = Math.max(u.chill, (int) k.RD.get("CHILL", 2));
                case STAGGER -> {
                    if (u.steady == 0) u.stag = true;
                }
            }
            log.starts(u, x);
        }
        if (o.met() == Met.AMBUSH && o.struck() >= 0) {
            foes.get(o.struck()).stag = true;
            foes.get(o.struck()).stagBy = o.seat();
        }
    }

    /** (FOES) What this fight has in common for the lands' creatures; null while Rules.FOES is off. */
    public dev.fragment.rpg.rules.foes.Ring ring() {
        return ring;
    }

    // ---- (GROWTH) what a fight answers and asks beside the rest while growth plays it

    /** What lies, stands and waits in this fight, and which faces do nothing; null while growth does not play it. */
    public dev.fragment.rpg.rules.growth.Field field() {
        return grown == null ? null : grown.field();
    }

    /** What is asked with {@link Ask#CHOICE}, or null. */
    public dev.fragment.rpg.rules.growth.Choice choice() {
        return grown == null ? null : grown.choice;
    }

    /** The answer to a CHOICE: 0 no, 1 yes; or which of its bodies, -1 for none. */
    public void choose(int answer) {
        if (grown == null) throw new IllegalStateException("the fight asks for no choice");
        grown.choose(answer);
    }

    /** Answers a CHOICE as the simulated player would: for a screen that does not know its kind. */
    public void settle() {
        if (ask == Ask.CHOICE) choose(grown.choice.wise());
    }

    /** (GROWTH) The name of the move that is a potion thrown, among {@link #quicks}. */
    public static final String THROWN = "Potion";

    /** What the waiting member may do as the turn's quick action beside a potion and a class power, each an order to be aimed; empty: nothing. */
    public List<Order> quicks() {
        return grown == null || !quickLeft() ? List.of() : grown.rounds.quicks(waiting);
    }

    /** One of {@link #quicks}, aimed: the reason it may not be done, or null. */
    public String quickProblem(Order o) {
        if (grown == null || !quickLeft()) return "no quick action is left this turn";
        return grown.rounds.quickProblem(waiting, o);
    }

    /** Does one of {@link #quicks}, aimed. Then see {@link #asks}: what it calls may ask for a flip before the order is asked again, or end the fight. */
    public void quick(Order o) {
        String problem = quickProblem(o);
        if (problem != null) throw new IllegalArgumentException(problem);
        grown.quick(dev.fragment.rpg.rules.growth.Asks.Act.quick(o));
    }

    /**
     * A fight that is left before its end must be closed: with growth it runs on a thread of its own, which ends here. It may
     * be called twice, and on any fight.
     */
    public void close() {
        if (grown != null) grown.close();
    }

    /** (GROWTH) How many fights of this server are begun, not over and not closed: each holds a thread that sleeps. */
    public static int alive() {
        return GrownFight.ALIVE.get();
    }

    public boolean over() {
        if (grown != null) return grown.rounds.over();         // (GROWTH)
        return over;
    }

    public int round() {
        if (grown != null) return grown.rounds.round();        // (GROWTH)
        return round;
    }

    /** What the fight waits for; NONE while it can go on by itself ({@link #advance()}) or is over. */
    public Ask asks() {
        return ask;
    }

    /** The party member whose answer the fight is waiting for, or null. */
    public Unit waiting() {
        return waiting;
    }

    /** The roll a flip is asked for, or null. */
    public Roll roll() {
        return pending;
    }

    /** The waiting member's turn still has its quick action: a potion or a quick class power. */
    public boolean quickLeft() {
        return ask == Ask.ORDER && !quicked && !again;
    }

    /**
     * Plays on until the party must decide something, and returns the member who decides; or returns null, with the
     * fight over. Calling it again while an answer is due returns the same member.
     */
    public Unit advance() {
        if (grown != null) return grown.advance();             // (GROWTH)
        while (!over && ask == Ask.NONE) step();
        return ask == Ask.NONE ? null : waiting;
    }

    private void step() {
        if (next >= turns.size()) {
            if (round >= k.MAX_ROUNDS) {
                over = true;                // out of rounds counts as lost
                log.ended(false);
                return;
            }
            startRound();
            return;
        }
        Turn t = turns.get(next++);
        Unit u = t.unit();
        if (u.hp <= 0) return;
        log.turn(u, t.first());
        if (t.first()) {
            if (ring != null) Tricks.turnStarts(u);         // (FOES) spores under a member, food for Hedera, a giant that straightens up
            upkeep(u);
            if (u.hp <= 0) {                // the Burn took it
                if (ring != null) Tricks.flowsAgain(u);
                if (u.side == Unit.PARTY) {
                    result.downs++;
                    log.fell(u);
                }
                theFallen();
                checkEnd();
                return;
            }
        }
        paint.turnMark++;
        if (u.skip > 0) {                   // a card's skip: no action, and a blow does not free it
            u.skip--;
            result.cowering++;
            log.skips(u);
            return;
        }
        if (u.cower > 0) {                  // it cowers: no action, and the move it showed waits
            u.cower--;
            result.cowering++;
            log.cowers(u);
            return;
        }
        for (int i = 0; i < stood.length; i++) stood[i] = party.get(i).hp > 0;
        if (u.side == Unit.PARTY) {
            if (u.style == UnitDef.Style.SEER) place(u);
            again = false;
            quicked = false;
            declared = false;
            result.partyActions++;
            if (u.sig == null) result.allyActions++;
            waiting = u;
            ask = canOnrush(u) ? Ask.ONRUSH : Ask.ORDER;       // an Onrush is declared before the turn's first action
            return;
        }
        result.enemyActions++;
        enemyAct(u);
        if (ask == Ask.NONE) enemyTail(u);          // otherwise a Payback's roll waits for its flip first
    }

    /**
     * The quick potion of the waiting member: before its action, and it does not use the action. False if there is
     * nothing to drink or the turn's quick action is gone.
     */
    public boolean sip() {
        Unit u = waiting;
        if (!quickLeft() || supplies.potions <= 0) return false;
        if (grown != null) {                                   // (GROWTH)
            grown.quick(dev.fragment.rpg.rules.growth.Asks.Act.SIP);
            return true;
        }
        quicked = true;
        supplies.potions--;
        u.hp = Math.min(u.top(), u.hp + Stats.round(k.POTION * u.maxHp));
        log.potion(u);
        return true;
    }

    // ---- (THINGS) the bottles of the belt

    /** The bottles the waiting member may open now, as the turn's quick action, each kind once, the red one (a potion) first; empty: none, or that is gone. */
    public List<dev.fragment.rpg.rules.growth.Treasure.Item> bottles() {
        return grown == null || !quickLeft() ? List.of() : grown.rounds.bottles(waiting);
    }

    /** Whom one may be aimed at: any enemy of the rank meant, or one of the fallen; empty for one that takes nobody. */
    public List<Unit> bottleAims(dev.fragment.rpg.rules.growth.Treasure.Item x) {
        return grown == null || waiting == null ? List.of() : grown.rounds.aims(waiting, x);
    }

    /** Why this bottle may not be opened so, or null. */
    public String bottleProblem(dev.fragment.rpg.rules.growth.Treasure.Item x, Unit at) {
        if (grown == null || !quickLeft()) return "no quick action is left this turn";
        return grown.rounds.bottleProblem(waiting, x, at);
    }

    /** Opens it, at the enemy or the fallen named (null for one that takes nobody). The order is asked for afterwards, as after a potion. */
    public void open(dev.fragment.rpg.rules.growth.Treasure.Item x, Unit at) {
        String problem = bottleProblem(x, at);
        if (problem != null) throw new IllegalArgumentException(problem);
        grown.quick(dev.fragment.rpg.rules.growth.Asks.Act.bottle(x, at));
    }

    /** May the waiting member use its quick class power now: Grit or Draw Deep, with a use left? */
    public boolean canPower() {
        Unit u = waiting;
        if (!quickLeft() || u.uses <= 0) return false;
        return (u.classPower == UnitDef.Power.GRIT && k.GRIT > 0) || (u.classPower == UnitDef.Power.DRAW_DEEP && k.DRAW > 0)     // the switches: plain Rules
                || u.classPower == UnitDef.Power.ENCORE;      // (S2) the Skald's Encore
    }

    /**
     * The quick class power of the waiting member: the Tank's Grit mends a share of his health, the Mage's Draw Deep
     * brings a share of her mana back. It takes the turn's quick action and one use. False if it may not ({@link #canPower}).
     */
    public boolean power() {
        if (!canPower()) return false;
        if (grown != null) {                                   // (GROWTH) what it calls may ask for a flip before the order is asked again
            grown.quick(dev.fragment.rpg.rules.growth.Asks.Act.POWER);
            return true;
        }
        Unit u = waiting;
        quicked = true;
        if (u.classPower == UnitDef.Power.ENCORE) {     // (S2) Encore: the pool fills, a use is spent
            u.uses--;
            u.verses = (int) Param.param(k, u, "VERSE_MAX");
            result.encores++;
            log.verses(u, "Encore", u.verses);
            return true;
        }
        if (u.classPower == UnitDef.Power.GRIT && Param.param(k, u, "GRIT_FREE") != 0 && !u.gritFree && u.hp < u.maxHp / 3.0) {
            u.gritFree = true;              // a card's knot: once a fight, Grit under a third costs no use
        } else {
            u.uses--;
        }
        if (u.classPower == UnitDef.Power.GRIT) u.hp = Math.min(u.top(), u.hp + Stats.round(Param.param(k, u, "GRIT") * u.maxHp));
        else u.mana = Math.min(u.maxMana, u.mana + Param.param(k, u, "DRAW") * u.maxMana);
        result.powers[u.classPower.ordinal()]++;
        log.power(u, u.classPower);
        return true;
    }

    /** The undead a Daybreak would be read against now: those that stand and do not cower already. */
    public List<Unit> turnable() {
        if (grown != null) return Dice.living(foes);           // (GROWTH) it dazzles the living
        List<Unit> out = new ArrayList<>();
        for (Unit f : foes) if (f.hp > 0 && f.undead && f.cower == 0) out.add(f);
        return out;
    }

    /** The targets of an attack on several, for this order: the one set the skill covers, or the rank the order's target stands in. */
    public List<Unit> area(Unit u, Skill s, Unit pointed) {
        List<List<Unit>> all = Dice.areas(k, u, s, foes);
        if (pointed != null) for (List<Unit> a : all) if (a.contains(pointed)) return a;
        return all.isEmpty() ? List.of() : all.get(0);
    }

    /**
     * Null if the waiting member may carry this order out, or the reason it may not. While an Onrush is asked, the
     * order is judged as the turn's first action (the interface declines the Onrush before it gives such an order).
     */
    public String problem(Order o) {
        Unit u = waiting;
        if (u == null || ask != Ask.ORDER && ask != Ask.ONRUSH) return "nobody is waiting for an order";
        if (o == null) return "no order";
        if (grown != null) return grown.rounds.problem(u, o);  // (GROWTH)
        if (o.kind == Order.Kind.GUARD) return null;
        if (o.kind == Order.Kind.POWER) {
            if (u.numb > 0) return u.name + " is numb: a Strike or a Guard";
            if (u.classPower != UnitDef.Power.DAYBREAK || k.DAYBREAK <= 0 || data.daybreak() == null) return u.name + " has no power that is an action";
            if (u.uses <= 0) return "no use of " + u.classPower.label + " is left until the next camp";
            if (turnable().isEmpty()) return "no undead stands here to turn";
            return null;
        }
        Skill s = o.skill;
        if (u.numb > 0 && !s.strike) return u.name + " is numb: a Strike or a Guard";
        if (s == u.sig) {
            if (u.sigc < 100) return "the Signature is not charged";
        } else if (!u.kit.contains(s)) {
            return u.name + " does not know " + s.name;
        }
        if (Dice.costOf(k, u, s) > u.mana) return "not enough mana for " + s.name;     // (C6) a shot Chain of Kills makes free
        Unit t = o.target;
        if (s.kind == Skill.Kind.ATTACK && s.target == Skill.Target.ALL) {
            if (t != null && (t.hp <= 0 || !foes.contains(t))) return s.name + " needs an enemy that stands, or no target";
            if (t != null) {
                boolean covered = false;
                for (List<Unit> a : Dice.areas(k, u, s, foes)) covered |= a.contains(t);
                if (!covered) return s.name + " does not reach " + t.name;
            }
            return null;
        }
        switch (s.target) {
            case ONE -> {
                if (t == null || t.hp <= 0 || !foes.contains(t)) return s.name + " needs an enemy that stands";
                if (!Dice.cands(k, u, s, foes).contains(t)) return s.name + " does not reach " + t.name + " behind the front rank";
            }
            case ALLY -> {
                if (t == null || t.hp <= 0 || !party.contains(t)) return s.name + " needs a party member that stands";
            }
            case ENEMY -> {
                if (t == null || t.hp <= 0 || !foes.contains(t)) return s.name + " needs an enemy that stands";
            }
            default -> {
                if (t != null) return s.name + " takes no target";
            }
        }
        return null;
    }

    /** The waiting member's action. Then see {@link #asks()}, or call {@link #advance()} again. */
    public void act(Order o) {
        String problem = problem(o);
        if (problem != null) throw new IllegalArgumentException(problem);
        if (grown != null) {                                   // (GROWTH)
            grown.act(o);
            return;
        }
        Unit u = waiting;
        acting = u;
        ask = Ask.NONE;
        if (o.kind == Order.Kind.GUARD) {
            u.guard = true;
            u.guardSided = false;
            u.mana = Math.min(u.maxMana, u.mana + k.GUARD_FLOW * u.flow);
            log.guard(u);
            memberTail(u, new Key(Order.Kind.GUARD, null, -1));
            return;
        }
        if (o.kind == Order.Kind.POWER) {       // the Healer's Daybreak: one roll, read against the Ward of each undead
            List<Unit> und = turnable();
            u.uses--;
            u.dawned = true;
            result.powers[UnitDef.Power.DAYBREAK.ordinal()]++;
            log.power(u, UnitDef.Power.DAYBREAK);
            Roll r = roll(u, und, data.daybreak());
            Key key = new Key(Order.Kind.POWER, data.daybreak(), und.get(0).slot);
            if (u.flips > 0) {
                wait(r, key, null, u);
                return;
            }
            finishHold(r);
            memberTail(u, key);
            return;
        }
        Skill s = o.skill;
        Unit tgt = o.target;
        List<Unit> live = Dice.living(foes), allies = Dice.living(party);
        if (s == u.sig) u.sigc = -k.SIG_PER_ACTION;
        boolean tempoUsed = Dice.tempoFrees(k, u, s);     // (S2) a Tempo frees this skill: it is spent when the move is whole
        u.mana -= Dice.costOf(k, u, s);
        if (s.strike) u.mana = Math.min(u.maxMana, u.mana + k.STRIKE_FLOW * u.flow * Param.ustat(u, "flow", 1.0) * k.STRIKE_FLOW_BY.get(u.name, 1.0));
        int slot = tgt != null ? tgt.slot : -1;
        switch (s.kind) {
            case ATTACK -> {
                List<Unit> targets = s.target == Skill.Target.ALL ? area(u, s, tgt) : List.of(tgt);
                if (s.target != Skill.Target.ALL && s.area == Skill.Area.LINE) {     // (R2) the line: the one behind it too
                    List<Unit> line = new ArrayList<>(targets);
                    line.addAll(Dice.behind(tgt));
                    targets = line;
                }
                slot = targets.get(0).slot;
                log.action(u, s, s.target == Skill.Target.ALL ? null : tgt);
                if (o.steady && !quicked && u.classPower == UnitDef.Power.STEADY && u.uses > 0) {    // (R2) Steady: quick, this turn's shot
                    u.uses--;                                                                       // keeps the higher of two
                    u.steadied = true;
                    result.steadies++;
                    log.steady(u);
                }
                Roll r = roll(u, targets, s);
                if (tempoUsed) u.tempo = false;     // (S2) spent: its cost was read (paid) as the roll was made
                Key key = new Key(Order.Kind.SKILL, s, slot);
                if (u.hero && u.flips > 0) {
                    wait(r, key, null, u);
                    return;
                }
                finish(r, key, null);
                if (ask != Ask.NONE) return;        // Second Sight is asked
                if (!drain(key, null)) return;      // a free Strike waits for its flip
                memberTail(u, key);
                return;
            }
            case HEAL, REVIVE -> {
                log.action(u, s, tgt);
                double[] mult = Param.sparts(u, s, "mult");
                int amt = Stats.round(u.magic * mult[0] * mult[1] * mendMore(u));
                if (s.kind == Skill.Kind.REVIVE) {
                    for (Unit p : party) {
                        if (p.hp <= 0) {
                            p.stand(Stats.round(k.REVIVE_HP * p.maxHp));
                            log.stoodUp(p);
                        }
                    }
                    allies = Dice.living(party);
                }
                for (Unit p : s.target == Skill.Target.ALLIES ? allies : List.of(tgt)) {
                    paint.mend(u, p, amt, s.overheal);
                    for (String st : s.cleanse) {       // (C3) Green Mend ends these
                        if (st.equals("burn")) p.burnT = 0;
                        else if (st.equals("chill")) p.chill = 0;
                    }
                }
                if (u.style == UnitDef.Style.DAWN) u.dawn = true;       // a mend owes the Dawn Priest two dice on her next Smite
                log.heal(u, s, amt);
            }
            case SHIELD -> {
                log.action(u, s, tgt);
                double[] mult = Param.sparts(u, s, "mult");
                tgt.shield = Math.max(tgt.shield, u.magic * mult[0] * mult[1] * shieldMore(u));
                tgt.shieldT = (int) Param.sparam(u, s, "turns");
                log.shield(u, s, tgt);
            }
            case BULWARK -> {
                log.action(u, s, null);
                double[] mult = Param.sparts(u, s, "mult");
                u.shield = Math.max(u.shield, mult[0] * u.maxHp * mult[1] * shieldMore(u));
                u.shieldT = (int) Param.sparam(u, s, "turns");
                Unit nb = s.shareShield != 0 ? Dice.beside(u) : null;     // (C3) Keepwall: the weakest neighbour, at a share
                if (nb != null) {
                    nb.shield = Math.max(nb.shield, s.shareShield * mult[0] * u.maxHp * mult[1] * shieldMore(u));
                    nb.shieldT = Math.max(nb.shieldT, (int) Param.sparam(u, s, "turns"));
                }
                log.used(u, s);
            }
            case COVER, BASTION -> {
                log.action(u, s, null);
                for (Unit p : allies) {
                    p.cover = Param.sparam(u, s, "mult");
                    p.coverT = (int) Param.sparam(u, s, "turns");
                }
                log.used(u, s);
            }
            case RALLY -> {
                log.action(u, s, null);
                for (Unit p : allies) p.rally = (int) Param.sparam(u, s, "turns");
                log.used(u, s);
            }
            case TAUNT -> log.action(u, s, null);
            case VERSE -> {                     // (S2) War Chant: the pool grows by CHANT_VERSES, never past VERSE_MAX
                u.verses = Math.min((int) Param.param(k, u, "VERSE_MAX"), u.verses + (int) Param.param(k, u, "CHANT_VERSES"));
                result.warChants++;
                log.verses(u, s.name, u.verses);
            }
            case TEMPO -> {                     // (S2) Tempo: that ally's next skill of TEMPO_MAX or less costs nothing
                if (tgt != null) {
                    tgt.tempo = true;
                    result.tempos++;
                    log.quarry(u, s, tgt);      // the line "<Skald> Tempo on <ally>", as Quarry's
                }
            }
            case ANTHEM -> {                    // (S2) Anthem: each ally's next roll keeps the higher of two; the pool fills
                for (Unit p : allies) p.anthem = true;
                u.verses = (int) Param.param(k, u, "VERSE_MAX");
                result.anthems++;
                log.verses(u, s.name, u.verses);
            }
            case MARK -> {                      // (R2) Quarry: the party's crit is QUARRY_FACES lower against it
                tgt.quarry = Math.max(tgt.quarry, (int) Param.sparam(u, s, "turns"));
                tgt.quarryBy = u.slot;          // (C6) Marked Prey's "tgt_quarry"
                log.quarry(u, s, tgt);
            }
            case HOLD -> throw new IllegalArgumentException(s.name + " is a class power: order it as one");
        }
        if (s.kind == Skill.Kind.TAUNT || s.kind == Skill.Kind.BASTION) {
            u.taunt = Math.max(u.taunt, (int) (Param.sparam(u, s, "turns") + Param.ustat(u, "taunt", 0)));
            for (Unit f : live) {               // every shown single-target move turns onto the taunter
                for (Intent it : f.intents) {
                    if (it.skill.kind == Skill.Kind.ATTACK && it.skill.target == Skill.Target.ONE && it.target != u) {
                        it.target = u;
                        log.shows(f, it);
                    }
                }
            }
            if (s.kind == Skill.Kind.TAUNT) log.used(u, s);
        }
        if (tempoUsed) u.tempo = false;
        memberTail(u, new Key(Order.Kind.SKILL, s, slot));
    }

    /**
     * The answer to a flip: the index of the die to turn over (a face f becomes 21 - f, and the hero has one flip
     * less), or -1 to leave the dice as they lie. The roll is then carried out.
     */
    public void flip(int die) {
        if (grown != null) {                                   // (GROWTH)
            grown.flip(die);
            return;
        }
        if (ask != Ask.FLIP) throw new IllegalStateException("no roll is waiting for a flip");
        Roll r = pending;
        if (die >= r.dice.length) throw new IllegalArgumentException("the roll has " + r.dice.length + " dice");
        Turning mode = turning;
        int offered = turnDie;
        if (mode != Turning.OWN && die >= 0 && die != offered) throw new IllegalArgumentException("the die offered is " + offered);
        // (R2) a Follow Shot is rolled in another member's move: its flip ends that member's turn, not the Ranger's
        Unit holder = waiting, u = r.follow ? acting : mode == Turning.OWN ? waiting : r.actor, enemy = pendingEnemy;
        Key key = pendingKey;
        pending = null;
        pendingKey = null;
        pendingEnemy = null;
        turning = Turning.OWN;
        turnDie = -1;
        ask = Ask.NONE;
        if (mode == Turning.OWN) {
            if (die >= 0) {
                r.flipped = r.dice[die];
                r.dice = r.alt(die);
                r.readings = r.read(k, r.dice);
                r.actor.flips--;
                result.flips++;
            }
            if (r.holds()) finishHold(r);
            else finish(r, key, enemy);
        } else if (mode == Turning.ALLY) {
            if (die >= 0) turnAlly(r, holder, die);
            rolled(r, key, enemy);
        } else {
            if (die >= 0) turnFoe(r, holder, die);
            land(r);
        }
        if (ask != Ask.NONE || bare) return;    // another ask: a Payback's roll, or a turn on it
        if (!drain(key, enemy)) return;     // another free Strike waits for its flip
        if (enemy != null) {            // the enemy's action goes on
            waiting = null;
            enemyTail(enemy);
        } else {
            memberTail(u, key);
        }
    }

    /** (C3) Second Sight taken: the holder's flip turns the ally's die (its line: "Healer's Second Sight: Bear's 4 becomes a 17"). */
    private void turnAlly(Roll r, Unit h, int die) {
        int was = r.dice[die];
        h.flips--;
        h.allyFlipsUsed++;
        result.flips++;
        log.painted(h, "Second Sight", r.actor.name + "'s " + was + " becomes a " + (21 - was));
        r.flipped = was;
        r.flippedBy = h;
        r.dice = r.alt(die);
        r.readings = r.read(k, r.dice);
        if (Param.param(k, h, "ALLY_FLIP_D4") != 0) r.actor.d4Owed = true;
    }

    /** (C3) Thread Turner taken: the holder's flip turns the enemy's kept die. */
    private void turnFoe(Roll r, Unit h, int die) {
        int was = r.dice[die];
        h.flips--;
        h.foeFlipRound = round;
        result.flips++;
        log.painted(h, "Thread Turner", r.actor.name + "'s " + was + " becomes a " + (21 - was));
        r.dice = r.alt(die);
        r.readings = r.read(k, r.dice);
    }

    /** What the simulated player sees in a roll: the damage that counts, and a kill above all (the model's worth). */
    private static double worth(List<Roll.Reading> out) {
        double[] xs = new double[out.size()];
        for (int i = 0; i < xs.length; i++) {
            Roll.Reading o = out.get(i);
            xs[i] = Math.min(o.damage, o.target.hp + o.target.shield) + (o.kills ? 1000.0 : 0.0);
        }
        return Stats.sum(xs, xs.length);
    }

    /** May this member declare an Onrush as its turn starts? */
    private boolean canOnrush(Unit u) {
        return u.classPower == UnitDef.Power.ONRUSH && u.uses > 0 && Param.param(k, u, "ONRUSH") != 0 && u.numb == 0 && u.hp > 0 && anyAlive(foes);
    }

    /**
     * The answer to ONRUSH: true spends the Warrior's Onrush, and his turn has two actions (Angel, Dec 11: "onrush they
     * decide before"); false, one. Either way the fight then asks for his first action.
     */
    public void onrush(boolean yes) {
        if (grown != null) {                                   // (GROWTH)
            grown.onrush(yes);
            return;
        }
        if (ask != Ask.ONRUSH) throw new IllegalStateException("nobody may declare an Onrush now");
        Unit u = waiting;
        if (yes) {
            u.uses--;
            u.surged = true;
            declared = true;
            if (Param.param(k, u, "ONRUSH_SIDE") != 0) u.sides = Math.min(u.sidesMax, u.sides + 1);     // (C3) Unbroken
            result.powers[UnitDef.Power.ONRUSH.ordinal()]++;
            log.power(u, UnitDef.Power.ONRUSH);
        }
        ask = Ask.ORDER;
    }

    /** Plays the whole fight with a player who answers at once. */
    public Result play(Player player) {
        if (chooser == null) chooser = player;
        if (grown != null) {                                   // (GROWTH)
            grown.play(player);
            return result;
        }
        for (Unit u = advance(); u != null; u = advance()) {
            switch (ask) {
                case ORDER -> {
                    if (quickLeft()) {
                        Player.Quick q = player.quick(this, u);
                        if (q == Player.Quick.POTION) sip();
                        else if (q == Player.Quick.POWER) power();
                    }
                    act(player.order(this, u));
                }
                case FLIP -> answerFlip(player);
                case ONRUSH -> onrush(player.onrush(this, u));
                default -> throw new IllegalStateException();
            }
        }
        return result;
    }

    /** Who stands, first to last by the order roll; ties go to the party, then to the earlier seat. ambushed: the enemies first. */
    public List<Unit> order(boolean ambushed) {
        return order(ambushed ? Unit.ENEMIES : -1);
    }

    /** The order of a round as it is played: round 1 opens with the side that surprised the other, if one did. */
    public List<Unit> orderOf(int round) {
        return order(round != 1 ? -1 : met == Met.CAUGHT ? Unit.ENEMIES : met == Met.AMBUSH ? Unit.PARTY : -1, round);
    }

    private List<Unit> order(int opens) {
        return order(opens, 0);
    }

    private List<Unit> order(int opens, int round) {
        List<Unit> order = new ArrayList<>();
        for (Unit u : party) if (u.hp > 0) order.add(u);
        for (Unit u : foes) if (u.hp > 0) order.add(u);
        order.sort((a, b) -> {
            int ka = a.order + (a.side == opens ? 1000 : 0), kb = b.order + (b.side == opens ? 1000 : 0);
            if (k.things()) {                   // (THINGS) who goes first, whoever opens
                ka += dev.fragment.rpg.rules.growth.Hooks.ahead(a, round);
                kb += dev.fragment.rpg.rules.growth.Hooks.ahead(b, round);
            }
            if (ka != kb) return kb - ka;
            if (a.side != b.side) return a.side - b.side;
            return a.slot - b.slot;
        });
        return order;
    }

    private void startRound() {
        round++;
        result.rounds = round;
        paint.roundMark = round;
        log.round(round);
        for (Unit p : party) {
            p.stepped = false;
            p.stepsRound = 0;
            p.followed = false;
            p.paid = false;
            p.vigiled = false;
        }
        if (ring != null && Tricks.roundStarts(ring)) {     // (FOES) the giant that was freed stands with the band
            theFallen();
            if (!anyAlive(foes)) {
                result.win = over = true;
                log.ended(true);
                return;
            }
        }
        for (Unit e : foes) {
            while (e.hp > 0 && e.intents.size() < e.acts()) show(e);
        }
        List<Unit> order = orderOf(round);
        List<Turn> t = new ArrayList<>(order.size() + 1);
        for (Unit u : order) t.add(new Turn(u, true));
        for (Unit u : order) if (u.acts() > 1) t.add(new Turn(u, false));     // a second action, at the end, with no upkeep
        turns = t;
        next = 0;
    }

    private void upkeep(Unit u) {
        if (u.affix == Unit.Affix.REGENERATING && u.unhurt && u.hp > 0 && u.hp < u.maxHp) {
            u.hp = Math.min(u.maxHp, u.hp + Stats.round(k.REGEN * u.maxHp));
            log.regenerates(u);
        }
        u.unhurt = true;
        int was = u.hp;
        u.mana = Math.min(u.maxMana, u.mana + u.flow);
        u.guard = false;
        if (u.burnT > 0) {
            int dmg = Math.max(1, Stats.round(u.burnD));
            u.hp = Math.max(0, u.hp - dmg);
            u.burnT--;
            log.burn(u, dmg);
        }
        if (u.chill > 0) u.chill--;
        if (u.buffet > 0) u.buffet--;
        if (u.rally > 0) u.rally--;
        if (u.coverT > 0) u.coverT--;
        if (u.taunt > 0) u.taunt--;
        if (u.steady > 0) u.steady--;
        if (u.shieldT > 0) {
            u.shieldT--;
            if (u.shieldT == 0) u.shield = 0.0;
        }
        if (u.chantLeft > 0) u.chantLeft--;    // (B1) a Chant lasts until her next turn
        if (u.dazzle > 0) u.dazzle--;          // Dazzle wears off as a Chill does (E4)
        if (u.quarry > 0) u.quarry--;          // so does a Quarry (R2)
        if (u.hp < was) {
            u.unhurt = false;
            u.cower = 0;
        }
    }

    /** The skills whose keyword a style's set faces put on: the Fire Mage's Burn lasts as a Fireball's, the Ice Mage's Chill as a Frost Bolt's. */
    private static final String FIREBALL = "Fireball", FROST_BOLT = "Frost Bolt";

    /** A burning creature the Fire Mage killed passes its Burn to the first of its side in its rank that stands, or the first that stands. */
    private void spread(Unit dead) {
        Unit near = null;
        for (Unit f : dead.team) {
            if (f.hp > 0 && f.stands() == dead.stands()) {
                near = f;
                break;
            }
        }
        if (near == null) for (Unit f : dead.team) {
            if (f.hp > 0) {
                near = f;
                break;
            }
        }
        if (near == null) return;
        near.burnT = Math.max(near.burnT, dead.burnT);
        near.burnD = Math.max(near.burnD, dead.burnD);
        near.burnBy = dead.burnBy;          // the spread Burn is still hers
        result.spreads++;
        log.spreads(dead, near);
    }

    /** Takes the damage: a shield soaks it before health. Returns what the shield took. */
    private double deal(Unit tgt, int dmg, Unit att) {
        double soak = Math.min(tgt.shield, dmg);
        tgt.shield -= soak;
        int was = tgt.hp;
        tgt.hp = Math.max(0, tgt.hp - Stats.round(dmg - soak));
        tgt.lowest = Math.min(tgt.lowest, tgt.hp / (double) tgt.maxHp);
        tgt.unhurt = false;
        if (tgt.hp < was) tgt.cower = 0;            // a creature that cowers is freed when it is hurt
        if (was > 0 && tgt.hp == 0) tgt.killer = att;
        return soak;
    }

    /**
     * Draws a move's dice and reads them. The round's first attack on an ally the Tank stands by is read, and so used.
     * A die the Seer placed on the roller is the roll, and so is a kept die of hers of Rules.SEER_HIGH or more on her
     * own attack: nothing is drawn for it. A creature an Ice Mage has chilled draws no Chill d4 (it keeps the lower die).
     */
    private Roll roll(Unit att, List<Unit> targets, Skill s) {
        double paid = Dice.costOf(k, att, s);          // (C6) what the move cost, read before Kill Draw's die is spent
        List<Unit> steps = new ArrayList<>(1);         // whose Step Ins stand by this roll, each once
        for (Unit t : targets) {
            Unit by = Dice.stepsIn(k, att, t);
            if (by != null && !steps.contains(by)) {
                steps.add(by);
                if (by.stepsRound == 0 && Param.param(k, by, "STEP_SHIELD") != 0) {     // (C3) Shield Wall: his first cover this round
                    t.shield = Math.max(t.shield, Param.param(k, by, "STEP_SHIELD") * by.maxHp * shieldMore(by));
                    t.shieldT = Math.max(t.shieldT, 1);
                    log.painted(by, "Shield Wall", t.name + " is shielded");
                }
            }
        }
        Dice.Terms[] terms = new Dice.Terms[targets.size()];
        boolean two = false;
        for (int i = 0; i < terms.length; i++) {
            terms[i] = Dice.rolled(k, att, targets.get(i), s, false);
            two |= terms[i].mode() != 0;
        }
        if (att.killdraw && Dice.shoots(att) && Dice.reach(k, att, s) == Dice.Reach.ARROW) att.killdraw = att.killfree = false;     // (R2) spent by the shot it sits on
        att.anthem = false;             // (S2) Anthem's higher of two is spent by the roll it sits on
        int fate = att.fate;
        if (fate == 0 && s.kind != Skill.Kind.HOLD && att.style == UnitDef.Style.SEER && att.kept != null && !att.kept.isEmpty()
                && Collections.max(att.kept) >= Param.param(k, att, "SEER_HIGH")) {
            fate = Collections.max(att.kept);       // her kept die, high enough to be her own roll
            att.kept.remove(Integer.valueOf(fate));
        }
        int[] dice;
        if (fate != 0) {                // a die placed on this roll is the roll
            att.fate = 0;
            dice = new int[]{fate};
            result.fates++;
        } else {
            int first = rng.d20();
            dice = two ? new int[]{first, rng.d20()} : new int[]{first};
        }
        int chill = att.chill > 0 && !Dice.iced(att) ? rng.d4() : 0;
        int bless = att.side == Unit.ENEMIES && Dice.chanted(att) ? rng.d4() : 0;     // (B1) a witch's chant, after the Chill d4
        if (att.d4Owed && s.kind != Skill.Kind.HOLD) {         // a card's d4, drawn with the roll it sits on
            att.d4Owed = false;
            bless = rng.d4();
        }
        int[] buffs = new int[terms.length];
        for (int i = 0; i < buffs.length; i++) buffs[i] = targets.get(i).buffet > 0 ? rng.d4() : 0;
        if (att.style == UnitDef.Style.DAWN && att.dawn && s.smite) result.dawnSmites++;
        Roll r = new Roll(k, att, s, targets, terms, dice, chill, bless, buffs);
        r.steps = List.copyOf(steps);
        r.paid = paid;
        for (Unit step : steps) {       // the round's first attack on another party member: read, and so used
            step.stepped = true;
            step.stepsRound++;
            step.steps++;
            result.stepIns++;
            if (step.steps >= 3) result.deeds.add(UnitDef.Style.WARDEN);
        }
        return r;
    }

    /**
     * The Seer's turn starts with a kept die of Rules.SEER_LOW or less: she places it on the next roll of the enemy
     * whose shown attack would hurt most (as the reference model's player does).
     */
    private void place(Unit u) {
        if (u.kept == null || u.kept.isEmpty() || Collections.min(u.kept) > Param.param(k, u, "SEER_LOW")) return;
        Unit worst = null;
        Intent shown = null;
        double most = 0.0;
        for (Unit e : foes) {
            if (e.hp <= 0 || e.fate != 0 || e.intents.isEmpty()) continue;
            Intent it = e.intents.get(0);
            if (it.skill.kind != Skill.Kind.ATTACK || it.target == null || it.target.hp <= 0) continue;
            double x = Dice.expect(k, e, it.target, it.skill, false);
            if (worst == null || x > most || (x == most && e.slot < worst.slot)) {
                worst = e;
                shown = it;
                most = x;
            }
        }
        if (worst == null) return;
        int low = Collections.min(u.kept);
        u.kept.remove(Integer.valueOf(low));
        worst.fate = low;
        result.placed++;
        log.placed(u, low, worst, shown);
    }

    private void wait(Roll r, Key key, Unit enemy, Unit decides) {
        pending = r;
        pendingKey = key;
        pendingEnemy = enemy;
        waiting = decides;
        ask = Ask.FLIP;
        turning = Turning.OWN;
        turnDie = -1;
    }

    /** An ask on another's roll (Second Sight, Thread Turner): the holder decides about the die offered. */
    private void waitTurn(Roll r, Key key, Unit enemy, Unit holder, Turning mode, int die) {
        wait(r, key, enemy, holder);
        turning = mode;
        turnDie = die;
    }

    /** A Stagger is used up by the roll it weakened; the unit is steady for a while after. */
    private void spent(Unit att) {
        if (!att.stag) return;
        att.stag = false;
        att.steady = k.STEADY_TURNS;
        result.staggered[att.side]++;
    }

    /** Carries out a roll that holds: each undead the Daybreak's roll hits cowers. */
    private void finishHold(Roll r) {
        log.rolled(r);
        int holds = 0;
        for (Roll.Reading o : r.readings) if (o.degree >= Dice.HIT) holds++;
        if (holds >= 2) result.deeds.add(UnitDef.Style.DAWN);       // one Daybreak that holds two undead
        for (Roll.Reading o : r.readings) {
            boolean held = o.degree >= Dice.HIT;
            result.degrees[Unit.PARTY][held ? Dice.HIT : Dice.GRAZE]++;
            if (held) {
                o.target.cower = (int) Param.param(k, r.actor, "DAYBREAK");
                result.cowed++;
            }
            log.held(r, o, held);
        }
        Unit u = r.actor;
        if (Param.param(k, u, "DAWN_MEND") != 0) {             // a card's knot: Daybreak also mends each other ally by Vigil's amount
            for (Unit p : u.team) if (p.hp > 0 && p != u) paint.mend(u, p, paint.vigilAmount(u));
            log.painted(u, "Dawnward", "the party is mended");
        }
        spent(r.actor);
    }

    /**
     * Carries out an attack's roll, target by target: a sidestep, the damage, the Healer's Vigil, a Zombie standing back
     * up, a Ghoul's numbing, the keyword. Then the Mage's Afterglow, and the Warrior's Payback, whose own roll may wait
     * for a flip ({@link #asks()}).
     */
    private void finish(Roll r, Key key, Unit enemy) {
        Unit att = r.actor;
        if (k.CARDS != 0 && att.side == Unit.PARTY && r.flipped == 0 && !r.sought && !r.holds()) {     // (C3) Second Sight
            r.sought = true;
            double full = Dice.damage(k, att, r.targets.get(0), r.skill);
            for (Unit h : att.team) {
                if (h == att || h.hp <= 0 || h.flips <= 0 || h.allyFlipsUsed >= (int) Param.param(k, h, "ALLY_FLIPS")) continue;
                int best = -1;
                double base = worth(r.readings), bestGain = 0.0;
                for (int i = 0; i < r.dice.length; i++) {
                    double gain = worth(r.read(k, r.alt(i))) - base;
                    if ((gain >= 1000.0 || (gain >= k.FLIP_GAIN * full && (Param.sparam(att, r.skill, "cost") > 0 || r.skill == att.sig)))
                            && (best < 0 || gain > bestGain)) {
                        best = i;
                        bestGain = gain;
                    }
                }
                if (best >= 0) {
                    waitTurn(r, key, enemy, h, Turning.ALLY, best);
                    return;
                }
            }
        }
        rolled(r, key, enemy);
    }

    /** The roll is told; a frozen swing ends it; Thread Turner may be asked (C3); then it lands. */
    private void rolled(Roll r, Key key, Unit enemy) {
        Unit att = r.actor;
        if (att.side == Unit.PARTY && !r.holds() && !r.readings.isEmpty()) {
            if (k.REFRAIN == 2) refrainAgain(r);        // (S3) the Skald's Refrain: a failed roll rolled again
            else refrain(r);                            // (S2) the Skald's Refrain: a d4 on a roll 1 to 4 short
        }
        log.rolled(r);
        List<Roll.Reading> out = r.readings;
        if (Dice.iced(att) && !out.isEmpty() && out.get(0).kept <= Param.param(k, Dice.iceMage(att), "ICE_LOSE")) {      // frozen in its swing: the action is lost
            result.frozen++;
            log.frozen(r);
            spent(att);
            return;
        }
        if (att.side == Unit.ENEMIES && !out.isEmpty() && k.CARDS != 0) {     // Thread Turner: a holder's flip on an enemy's hit, once a round
            Roll.Reading o0 = out.get(0);
            for (Unit h : att.opp) {
                if (h.hp <= 0 || h.flips <= 0 || Param.param(k, h, "FOE_FLIP") == 0 || h.foeFlipRound == round
                        || o0.degree < Dice.HIT || o0.target.side != Unit.PARTY) continue;
                int die = 0;
                while (r.dice[die] != o0.kept) die++;
                List<Roll.Reading> o = r.read(k, r.alt(die));             // with the terms the roll was made with (TT, Dec 17)
                Unit tg = o0.target;
                if (o.get(0).degree == Dice.MISS && (o0.damage >= tg.hp + tg.shield || o0.damage >= 0.2 * tg.maxHp)) {
                    waitTurn(r, key, enemy, h, Turning.FOE, die);
                    return;
                }
            }
        }
        land(r);
    }

    /** How far a reading lies short of its number (0: it met it); a natural 1 that is no spell is a miss whatever the total. */
    private static int shortBy(Roll.Reading o) {
        if (o.degree >= Dice.HIT || (o.kept == 1 && !o.terms.spell())) return 0;
        return o.need() - o.face;
    }

    /**
     * (S2) The Skald's Refrain (the model's refrain): when a party member's attack roll lies 1 to 4 short of a target's
     * number, the first living Skald in seat order with a Verse spends one; a d4 is drawn and added for every target the
     * roll lies 1 to 4 short of. A total that meets the number is a hit, never a crit; the face (and so a rider) is the
     * die's as it was.
     */
    private void refrain(Roll r) {
        boolean any = false;
        for (Roll.Reading o : r.readings) any |= shortBy(o) >= 1 && shortBy(o) <= 4;
        if (!any) return;
        Unit sk = null;
        for (Unit p : r.actor.team) {
            if (Dice.sings(p) && p.hp > 0 && p.verses > 0) {
                sk = p;
                break;
            }
        }
        if (sk == null) return;
        sk.verses--;
        int v = rng.d4();
        result.verses++;
        List<Roll.Reading> out = new ArrayList<>(r.readings.size());
        int made = 0;
        for (Roll.Reading o : r.readings) {
            int sb = shortBy(o);
            if (sb >= 1 && sb <= 4 && o.face + v >= o.need()) {
                Unit tgt = o.target;
                int dmg = Math.max(1, Stats.round(Dice.damage(k, r.actor, tgt, r.skill)));
                Roll.Reading n = new Roll.Reading(tgt, o.terms, o.kept, o.face, Dice.HIT, dmg,
                        dmg >= tgt.hp + tgt.shield && Dice.staysDown(k, tgt, r.skill, Dice.HIT, o.kept));
                n.sung = true;
                out.add(n);
                made++;
            } else {
                out.add(o);
            }
        }
        if (made > 0) result.verseHits++;
        r.readings = out;
        r.verse = v;
        log.refrain(sk, v, made > 0, sk.verses);
    }

    /**
     * (S4; the model's answers_graze) Does the Skald sk's Refrain answer a roll that only grazes? REFRAIN_GRAZE 2: always
     * (S3); 1: while her pool is full (a Verse her next hit would otherwise waste); 0: never.
     */
    static boolean answersGraze(Rules k, Unit sk) {
        return k.REFRAIN_GRAZE >= 2 || (k.REFRAIN_GRAZE == 1 && sk.verses >= Param.param(k, sk, "VERSE_MAX"));
    }

    private boolean answersGraze(Unit sk) {
        return answersGraze(k, sk);
    }

    /**
     * (S3, REFRAIN 2; the model's refrain_again) The Skald's Refrain: when a party member's attack roll misses or grazes
     * a target (any target of a roll read by several), the first living Skald in seat order with a Verse spends one; one
     * more d20 is drawn, once a roll, and each target reads the better of the die that stands for it and the new one. The
     * small dice stay as drawn and the roll is read once more, so a crit, a rider and every row read the die that stands.
     * (S4) A roll that only grazes is answered as REFRAIN_GRAZE says (answersGraze).
     */
    private void refrainAgain(Roll r) {
        boolean any = false;
        for (Roll.Reading o : r.readings) any |= o.degree < Dice.HIT;
        if (!any) return;
        Unit sk = null;
        for (Unit p : r.actor.team) {
            if (Dice.sings(p) && p.hp > 0 && p.verses > 0) {
                sk = p;
                break;
            }
        }
        if (sk == null) return;
        boolean miss = false;
        for (Roll.Reading o : r.readings) miss |= o.degree == Dice.MISS;
        if (!miss && !answersGraze(sk)) return;     // (S4) REFRAIN_GRAZE
        sk.verses--;
        int n = rng.d20();
        result.verses++;
        List<Roll.Reading> was = r.readings;
        r.again = n;
        r.readings = r.read(k, r.dice);
        boolean made = false, stands = false;
        for (int i = 0; i < was.size(); i++) {
            Roll.Reading o = was.get(i), x = r.readings.get(i);
            if (o.degree < Dice.HIT && x.degree > o.degree) result.verseTurned[o.degree][x.degree]++;
            made |= o.degree < Dice.HIT && x.degree >= Dice.HIT;
            stands |= x.kept != o.kept;
        }
        if (made) result.verseHits++;
        log.refrainAgain(sk, n, stands, sk.verses);
    }

    /** The foe rows, then the blows (the rest of the model's attack()). */
    private void land(Roll r) {
        Unit att = r.actor;
        List<Roll.Reading> out = r.readings;
        if (att.side == Unit.ENEMIES && !out.isEmpty() && k.CARDS != 0) {
            Object fp = paint.foe(att, out, r.steps);
            if (fp == Paint.LOSE) {             // a card's lose_action
                spent(att);
                return;
            }
            if (fp instanceof Unit p) {         // Watchman: the attack turns on the holder, read off the same die
                r = r.turnedOn(k, p);
                out = r.readings;
            }
        }
        Skill s = r.skill;
        // her spell's die, as it lies after any flip
        boolean glow = att.reaction == UnitDef.Reaction.AFTERGLOW && Param.sparam(att, s, "cost") > 0 && !out.isEmpty() && out.get(0).terms.spell()
                && out.get(0).kept >= Param.param(k, att, "AFTERGLOW");
        Unit pay = null;
        boolean paints = Paint.painter(att, s);
        boolean weakHit = false;            // a blow of this move landed on a weakness (E2)
        List<Unit> hitList = new ArrayList<>();
        List<Paint.Free> queued = new ArrayList<>();
        List<Paint.Glow> pglow = new ArrayList<>();      // (C3) the Afterglows a paint fires, played when the move is whole
        List<Unit[]> called = new ArrayList<>();           // (R2) the Follow Shots this move calls
        for (Roll.Reading o : out) if (o.degree > Dice.MISS) hitList.add(o.target);
        boolean fed = false;                // (S3) an attack of the Skald's that hit or crit, as the roll reads after any Refrain
        if (Dice.sings(att)) for (Roll.Reading o : out) fed |= o.degree >= Dice.HIT;
        int[] dealt = new int[out.size()];
        for (int idx = 0; idx < out.size(); idx++) {
            Roll.Reading o = out.get(idx);
            Unit tgt = o.target;
            boolean wasStag = tgt.stag;         // (B1) a Stagger that lands in this blow breaks an Omen
            if (s.omen && o.degree > Dice.MISS) {       // (B1) an Omen landing: guarded or eaten
                if (tgt.guard) result.omenGuarded++;
                else result.omenEaten++;
            }
            Paint.Blow c = paints ? new Paint.Blow(att, tgt, s, o.degree, o.kept, hitList, queued, r.free, o.damage) : null;
            if (c != null) {
                c.glows = pglow;
                c.follow = r.follow;            // (C6) Marked Prey's "follow"; what the move cost, for "mana of cost"
                c.paid = r.paid;
            }
            result.degrees[att.side][o.degree]++;
            if (tgt.side == Unit.PARTY) result.aimed[Dice.inFront(tgt) ? 0 : 1]++;
            if (tgt.reaction == UnitDef.Reaction.PAYBACK && !tgt.paid && att.side == Unit.ENEMIES && o.kept <= Param.param(k, tgt, "PAYBACK")) {
                pay = tgt;                  // a clumsy blow at the Warrior: he answers it when it is done
            }
            if (o.degree == Dice.MISS) {
                log.miss(r, o);
                if (c != null) paint.paint(att, c, "post");
                if (ring != null) Tricks.landed(att, tgt, s, o.degree, true);       // (FOES)
                continue;
            }
            int deg = o.degree, dmg = o.damage;
            boolean paintedCrit = false;
            double more = 0.0;
            if (c != null) {                // the rows that make a hit a crit or add a share, read before damage
                double[] pre = paint.paint(att, c, "pre");
                more = pre[0];
                if (pre[1] != 0 && deg == Dice.HIT) {
                    deg = Dice.CRIT;
                    paintedCrit = true;
                    dmg = Math.max(1, Stats.round(Dice.damage(k, att, tgt, s) * Dice.critMult(k, att, o.kept)));
                }
            }
            React rx = deg >= Dice.HIT ? React.of(k, att, tgt, s, o.kept) : null;     // E3: decided on the blow as it is read
            String laid = null;
            boolean reCrit = false;
            if (rx != null) {
                laid = React.seatName(att.team, rx.by(tgt));
                result.reactions.merge(rx, 1, Integer::sum);
                if (rx == React.ICEBREAK) {         // the hit is read as a crit; the Chill is spent
                    if (deg == Dice.HIT) {
                        deg = Dice.CRIT;
                        dmg = Math.max(1, Stats.round(Dice.damage(k, att, tgt, s) * Dice.critMult(k, att, o.kept)));
                        reCrit = true;
                    }
                    tgt.chill = 0;
                }
            }
            boolean side = false, guarded = false;
            if (s.omen && k.OMEN_GUARD != 0 && deg >= Dice.HIT && tgt.side == Unit.PARTY && tgt.guard) {   // (B4) an Omen only
                deg = Dice.GRAZE;                                                                          // grazes a Guard
                dmg = Math.max(1, Stats.round(Dice.damage(k, att, tgt, s) * k.GRAZE_DMG));
                guarded = true;
            } else if (deg >= Dice.HIT && Dice.guardSteps(k, tgt, dmg)) {       // a guard's free sidestep (GUARD_SIDE)
                tgt.guardSided = true;
                result.sidesteps++;
                deg = Dice.GRAZE;
                dmg = Math.max(1, Stats.round(Dice.damage(k, att, tgt, s) * k.GRAZE_DMG));
                guarded = true;
            } else if (deg >= Dice.HIT && Dice.sidesteps(k, tgt, dmg)) {          // a heavy blow is stepped out of: it grazes
                tgt.sides--;
                result.sidesteps++;
                deg = Dice.GRAZE;
                dmg = Math.max(1, Stats.round(Dice.damage(k, att, tgt, s) * k.GRAZE_DMG));
                side = true;
            }
            boolean light = false;
            if (att.style == UnitDef.Style.CRUSADER && !att.smote && deg >= Dice.HIT) {
                int smote = Stats.round(dmg * (1.0 + Param.param(k, att, "SMITE")));
                double left = tgt.hp + tgt.shield;
                if (deg == Dice.CRIT || tgt.big || (dmg < left && left <= smote)) {     // he smites a crit, a big one, or a
                    att.smote = true;                                                   // blow the smite makes a kill
                    light = true;
                    dmg = smote;
                    result.smites++;
                }
            }
            if (more != 0) dmg = Math.max(1, Stats.round(dmg * (1.0 + more)));      // after every other factor; two keep the larger
            if (tgt.style == UnitDef.Style.JUGGERNAUT && deg >= Dice.HIT) tgt.jugh = Math.min((int) Param.param(k, tgt, "JUG_MAX"), tgt.jugh + 1);
            if (tgt.mayBe(UnitDef.Style.JUGGERNAUT) && deg >= Dice.HIT && ++tgt.blows >= 5) result.deeds.add(UnitDef.Style.JUGGERNAUT);
            boolean burning = tgt.burnT > 0, chilled = tgt.chill > 0;
            if (tgt.side == Unit.PARTY) result.hurt[Dice.inFront(tgt) ? 0 : 1] += Math.min(dmg, tgt.hp + tgt.shield);
            int wasHp = tgt.hp;
            if (s.omen) result.omenDmg += dmg;      // (B1) for the tables: what an Omen does, as dealt
            double soaked = deal(tgt, dmg, att);
            Dice.wound(k, s, att, tgt, wasHp);
            if (tgt.side == Unit.ENEMIES && tgt.hp > 0 && !r.follow) {     // (R2) Follow Shot: a foe left under FOLLOW_AT of its health
                for (Unit rr : tgt.opp) {
                    double fa = Param.param(k, rr, "FOLLOW_AT");
                    if (rr.reaction == UnitDef.Reaction.FOLLOW_SHOT && rr.hp > 0 && !rr.followed && fa > 0
                            && wasHp >= fa * tgt.maxHp && fa * tgt.maxHp > tgt.hp) {
                        rr.followed = true;
                        called.add(new Unit[]{rr, tgt});
                        break;
                    }
                }
            }
            tgt.sigc = Math.min(100, tgt.sigc + k.SIG_PER_HIT);
            dealt[idx] = dmg;
            log.hit(r, o, dmg, soaked, side, light, paintedCrit, more, reCrit, guarded);
            if (k.ELEMENTS != 0) {          // for the stage: the blow landed on a weakness or into a resist
                int w = Dice.weakTo(k, att, tgt, s);
                if (w != 0) log.element(att, tgt, w);
            }
            if (ring != null) Tricks.landed(att, tgt, s, deg, true);        // (FOES) what the blow does to a trick: cuts a thread, breaks a door, draws a blade
            if (rx != null) {
                log.reaction(rx, laid, att, tgt);
                if (rx == React.SUNBURST && tgt.hp > 0) {       // all the Burn that is left lands now; the Burn is spent
                    int n = tgt.burnT * Math.max(1, Stats.round(tgt.burnD));
                    tgt.hp = Math.max(0, tgt.hp - n);
                    tgt.burnT = 0;
                    if (tgt.hp == 0) tgt.killer = att;
                    log.burst(tgt, n);
                } else if (rx == React.TOPPLE) {                // the Stagger is spent; it loses its next action
                    tgt.stag = false;
                    if (tgt.big) {
                        tgt.topcut = k.TOPPLE_BOSS;
                    } else {
                        tgt.skip = Math.max(tgt.skip, 1);
                        result.toppled++;
                    }
                } else if (rx == React.WILDFIRE) {              // every other enemy in its rank gets the same Burn
                    for (Unit x : tgt.team) {
                        if (x != tgt && x.hp > 0 && x.stands() == tgt.stands()) {
                            x.burnT = Math.max(x.burnT, tgt.burnT);
                            x.burnD = Math.max(x.burnD, tgt.burnD);
                            x.burnBy = tgt.burnBy;
                        }
                    }
                }
            }
            // a Healer's Vigil: a blow that leaves an ally low is answered with a mend, by the first in seat order whose
            // Vigil is ready (each has her own, once a round)
            Unit h = null;
            for (Unit cand : tgt.keepers) {
                if (cand != tgt && Param.param(k, cand, "VIGIL") > 0 && !cand.vigiled && cand.hp > 0 && att.side == Unit.ENEMIES
                        && tgt.hp > 0 && tgt.hp < Param.param(k, cand, "VIGIL_AT") * tgt.maxHp && cand.mana >= Param.param(k, cand, "VIGIL_MANA")) {
                    h = cand;
                    break;
                }
            }
            if (h != null) {
                h.vigiled = true;
                h.mana -= Param.param(k, h, "VIGIL_MANA");
                int mend = paint.vigilAmount(h);      // the model's order: magic * VIGIL * mul
                paint.mend(h, tgt, mend);
                if (h.style == UnitDef.Style.DAWN) h.dawn = true;
                result.vigils++;
                log.vigil(h, tgt, mend);
            }
            if (tgt.hp == 0 && !light && !Dice.staysDown(k, tgt, s, deg, o.kept)) {
                tgt.hp = 1;
                tgt.killer = null;
                result.stoodBack++;
                log.standsBack(tgt);
            }
            if (tgt.hp == 0 && tgt.side == Unit.ENEMIES && tgt.chill > 0) result.deeds.add(UnitDef.Style.ICE);
            if (tgt.hp == 0 && att.hero) {
                if (att.mayBe(UnitDef.Style.FIRE) && s.element == Skill.Element.FIRE) result.deeds.add(UnitDef.Style.FIRE);
                if (att.mayBe(UnitDef.Style.CRUSADER) && tgt.undead) result.deeds.add(UnitDef.Style.CRUSADER);
                if (att.style == UnitDef.Style.FIRE && burning) spread(tgt);
                if (k.CARDS != 0) {             // the evolutions' deeds, counted per hero (seat) in the run
                    if (chilled && tgt.side == Unit.ENEMIES) cdeed(att, "chill_kills");
                    if (tgt.undead && s.smite) cdeed(att, "undead_smites");
                    cdeed(att, "kills:" + s.name);      // any skill's kills (an evolved skill keeps its base's name)
                }
            }
            if (c != null && tgt.hp == 0) {
                c.dmg = dmg;
                c.kill = true;
                paint.paint(att, c, "kill");
            }
            if (att.numbs && s.rend && tgt.hp > 0 && deg >= Dice.HIT && (k.NUMB_ANY != 0 || deg == Dice.CRIT || o.face >= o.terms.rneed())) {     // NUMB_ANY (B1): any hit
                tgt.numb = 1;
                result.numbed++;
                log.numbed(tgt);
            }
            if (deg > Dice.MISS && Dice.weakTo(k, att, tgt, s) > 0) weakHit = true;
            if (s.kw != null && tgt.hp > 0 && Dice.kwLands(k, att, tgt, s, o.terms.spell(), deg, o.face, o.terms.rneed())) {
                boolean applied = true;
                switch (s.kw) {         // applied again, a keyword takes the longer time and the stronger Burn
                    case BURN -> {
                        tgt.burnT = Math.max(tgt.burnT, (int) Param.sparam(att, s, "turns"));
                        tgt.burnD = Math.max(tgt.burnD, k.BURN_MULT * att.magic * att.out);
                        tgt.burnBy = att.slot;
                    }
                    case CHILL -> {
                        tgt.chill = Math.max(tgt.chill, (int) Param.sparam(att, s, "turns"));
                        tgt.chillBy = att.slot;
                    }
                    case BUFFET -> {
                        tgt.buffet = Math.max(tgt.buffet, (int) Param.sparam(att, s, "turns"));
                        tgt.buffetBy = att.slot;
                        if (k.CARDS != 0 && att.hero) cdeed(att, "buffets");
                    }
                    case STAGGER -> {
                        if (tgt.steady == 0) {
                            tgt.stag = true;
                            tgt.stagBy = att.slot;
                        } else {
                            applied = false;
                        }
                    }
                }
                log.keyword(tgt, s.kw, applied);
            }
            boolean spell = o.terms.spell();
            if (att.style == UnitDef.Style.FIRE && spell && tgt.hp > 0 && Param.param(k, att, "FIRE_FROM") <= o.kept && o.kept <= Param.param(k, att, "FIRE_TO")) {
                tgt.burnT = Math.max(tgt.burnT, data.skill(FIREBALL).turns);        // her die's set faces: this spell burns too
                tgt.burnD = Math.max(tgt.burnD, k.BURN_MULT * att.magic * att.out);
                tgt.burnBy = att.slot;
                result.faceBurns++;
                log.byFace(att, tgt, Skill.Keyword.BURN, o.kept);
            }
            if (att.style == UnitDef.Style.ICE && spell && tgt.hp > 0 && Param.param(k, att, "ICE_FROM") != 0 && Param.param(k, att, "ICE_FROM") <= o.kept && o.kept <= Param.param(k, att, "ICE_TO")) {
                tgt.chill = Math.max(tgt.chill, data.skill(FROST_BOLT).turns);     // her die's set faces: this spell chills too
                tgt.chillBy = att.slot;
                result.faceChills++;
                log.byFace(att, tgt, Skill.Keyword.CHILL, o.kept);
            }
            if (tgt.side == Unit.ENEMIES && tgt.hp > 0 && k.omens()) braces(att, tgt, deg, spell, wasStag);
            if (k.ELEMENTS != 0 && att.hero && att.name.equals("Healer") && s.strike && tgt.hp > 0 && deg >= Dice.GRAZE
                    && (Dice.weakTo(k, att, tgt, s) >= 0 || k.RESIST_RIDER == 0) && (Dice.weakTo(k, att, tgt, s) > 0
                    || (deg >= Dice.HIT && (deg == Dice.CRIT || o.face >= tgt.ward + k.RIDER - k.BONUS)))) {
                tgt.dazzle = Math.max(tgt.dazzle, k.DAZZLE_TURNS);          // E4: her light Strike's rider
                tgt.dazzleBy = att.slot;
                result.dazzles++;
                log.dazzled(tgt);
            }
            if (c != null) {                // every other row, after the damage and the model's own rider
                c.dmg = dmg;
                c.deg = deg;
                paint.paint(att, c, "post");
            }
        }
        if (fed && Param.param(k, att, "VERSE_ON_HIT") != 0 && att.verses < (int) Param.param(k, att, "VERSE_MAX")) {     // (S3) her blows feed the pool
            att.verses = Math.min((int) Param.param(k, att, "VERSE_MAX"), att.verses + (int) Param.param(k, att, "VERSE_ON_HIT"));
            result.versesFed++;
            log.verseFed(att, att.verses);
        }
        if (weakHit && Param.sparam(att, s, "cost") > 0) {      // a weakness gives back a share of the move's cost, once a move
            double back = k.WEAK_MANA * Param.sparam(att, s, "cost");
            att.mana = Math.min(att.maxMana, att.mana + back);
            result.weakMana++;
            log.weakness(att, back);
        }
        if (att.style == UnitDef.Style.DAWN && s.smite) att.dawn = false;
        spent(att);
        if (glow) {                     // the spell lands again on whom it struck, at a share of what it did
            result.afterglows++;
            if (k.ECHO > 0) {               // a switch (0: the first draft): plain Rules, as the model reads it
                for (int idx = 0; idx < out.size(); idx++) {
                    Roll.Reading o = out.get(idx);
                    Unit tgt = o.target;
                    if (o.degree == Dice.MISS || tgt.hp <= 0) continue;
                    int more = Math.max(1, Stats.round(o.damage * Param.param(k, att, "ECHO")));
                    deal(tgt, more, att);
                    log.afterglow(att, tgt, more);
                    if (tgt.hp == 0 && !Dice.staysDown(k, tgt, s, o.degree, o.kept)) {
                        tgt.hp = 1;
                        tgt.killer = null;
                        result.stoodBack++;
                    }
                    if (paints) echo(att, tgt, s, o.degree, o.kept, queued, r.free, more);
                }
            }
        }
        if (!pglow.isEmpty() && !glow) {    // (C3) a paint's Afterglow, as her reaction would land it; never a second
            result.afterglows++;
            for (Paint.Glow g : pglow) {
                Unit tgt = g.tgt();
                if (k.ECHO <= 0 || tgt.hp <= 0) continue;
                int more = Math.max(1, Stats.round(g.dmg() * Param.param(k, att, "ECHO")));
                deal(tgt, more, att);
                log.afterglow(att, tgt, more, g.card());
                if (tgt.hp == 0 && !Dice.staysDown(k, tgt, s, g.deg(), g.kept())) {
                    tgt.hp = 1;
                    tgt.killer = null;
                    result.stoodBack++;
                }
                echo(att, tgt, s, g.deg(), g.kept(), queued, r.free, more);
            }
        }
        for (int i = queued.size() - 1; i >= 0; i--) strikes.addFirst(queued.get(i));     // played when the move is whole, a Payback's first
        if (Dice.shoots(att) && Dice.reach(k, att, s) == Dice.Reach.ARROW) {     // (R2) Kill Draw: the shot's cost back, and her next
            boolean killed = false;                                                 // shot keeps the higher of two
            for (Unit t : r.targets) killed |= t.hp == 0 && t.killer == att;
            if (killed) {
                double back = k.KILL_DRAW * r.paid;           // (C6) what it cost: a free shot gives none
                att.mana = Math.min(att.maxMana, att.mana + back);
                att.killdraw = att.killfree = true;
                result.killDraws++;
                log.killDraw(att, back);
            }
        }
        for (int i = called.size() - 1; i >= 0; i--) follows.addFirst(called.get(i));    // played when the move is whole, after Payback
        if (pay != null && pay.hp > 0 && att.hp > 0 && Dice.cands(k, pay, data.strike(), att.team).contains(att)) {
            pay.paid = true;
            result.paybacks++;
            log.payback(pay, att);
            Roll back = roll(pay, List.of(att), Param.param(k, pay, "PAYBACK_HEAVY") != 0 ? data.skill("Heavy Blow") : data.strike());
            if (pay.hero && pay.flips > 0) {
                wait(back, null, att, pay);
                return;
            }
            finish(back, null, att);
        }
    }

    /** An Afterglow is a blow of its own: the rows that ask for one are read (C3), then its kill rows if it killed. */
    private void echo(Unit att, Unit tgt, Skill s, int deg, int kept, List<Paint.Free> queued, boolean free, int more) {
        Paint.Blow c = new Paint.Blow(att, tgt, s, deg, kept, List.of(tgt), queued, free, more);
        c.afterglow = true;
        paint.paint(att, c, "echo");
        if (tgt.hp == 0) {
            c.kill = true;
            paint.paint(att, c, "kill");
        }
    }

    /** One of the evolutions' deed counters of the hero in this seat, for this fight. */
    private void cdeed(Unit att, String what) {
        result.cdeeds.computeIfAbsent(att.slot, x -> new java.util.TreeMap<>()).merge(what, 1, Integer::sum);
    }

    /** A share more on the heals u makes (a card's "heal"): 1.0 with none. */
    private static double mendMore(Unit u) {
        double h = Param.ustat(u, "heal", 0);
        return h != 0 ? 1.0 + h : 1.0;
    }

    private static double shieldMore(Unit u) {
        double h = Param.ustat(u, "shield", 0);
        return h != 0 ? 1.0 + h : 1.0;
    }

    /**
     * Plays the free Strikes a paint queued, each at the living enemy its holder's player would strike (the simulated
     * player's attack value; with none, the one it would hurt most). False when one waits for its flip: the action's
     * key or the enemy whose turn it is goes with it, and flip() drains on.
     */
    private boolean drain(Key key, Unit enemy) {
        while (!strikes.isEmpty() || !follows.isEmpty()) {
            if (!follows.isEmpty()) {           // (R2) a Follow Shot: a Strike of the Ranger's at the foe, on its own d20
                Unit[] ff = follows.poll();
                Unit rr = ff[0], f = ff[1];
                if (rr.hp <= 0 || f.hp <= 0 || !Dice.cands(k, rr, data.strike(), rr.opp).contains(f)) continue;
                result.follows++;
                log.followShot(rr);
                Roll fr = roll(rr, List.of(f), data.strike());
                fr.follow = true;
                if (rr.hero && rr.flips > 0) {
                    wait(fr, key, enemy, rr);
                    return false;
                }
                finish(fr, key, enemy);
                if (ask != Ask.NONE) return false;
                continue;
            }
            Paint.Free q = strikes.poll();
            Unit u = q.unit();
            if (u.hp <= 0) continue;
            List<Unit> pool = new ArrayList<>();
            for (Unit f : Dice.cands(k, u, data.strike(), u.opp)) if (f.hp > 0) pool.add(f);
            if (pool.isEmpty()) continue;
            Unit f = chooser != null ? chooser.freeStrike(this, u, pool) : Player.hardest(this, u, pool);
            log.freeStrike(u, q.card());
            Roll r = roll(u, List.of(f), data.strike());
            r.free = true;
            if (u.hero && u.flips > 0) {
                wait(r, key, enemy, u);
                return false;
            }
            finish(r, key, enemy);
            if (ask != Ask.NONE) return false;      // Second Sight is asked on it
        }
        return true;
    }

    /** After a member's action: Signature charge, the tallies, what the fallen leave, and an Onrush's second action. */
    private void memberTail(Unit u, Key key) {
        u.steadied = false;                 // (R2) Steady lasts this turn's shot (its Follow Shot and free Strikes too)
        u.sigc = Math.min(100, u.sigc + k.SIG_PER_ACTION);
        if (ring != null) Tricks.moved(u, key.kind == Order.Kind.GUARD);        // (FOES) whoever is under the ground felt that, unless it was a guard
        if (key.kind == Order.Kind.GUARD) result.guards++;
        else if (key.kind == Order.Kind.POWER) result.powerActions++;
        else if (key.skill.strike) result.strikes++;
        else if (u.sig != null && key.skill == u.sig) result.signatures++;
        else result.skills++;
        if (key.equals(last[u.slot])) result.repeats++;
        last[u.slot] = key;
        theFallen();
        waiting = u;
        if (declared && !again && u.hp > 0 && anyAlive(foes)) {      // the Onrush's second action
            again = true;
            result.partyActions++;
            if (u.sig == null) result.allyActions++;
            ask = Ask.ORDER;
            return;
        }
        endTurn(u);
    }

    private void endTurn(Unit u) {
        if (u.numb > 0) u.numb--;
        if (ring != null) Tricks.turnEnds(u);       // (FOES) mana flows again, one pulled forward steps back, a fire jumps
        waiting = null;
        ask = Ask.NONE;
        afterTurn();
    }

    /**
     * (B1) A blow on an enemy, after its rider: a hit takes a pip from its winding Omen, a crit two, and all pips gone (when
     * it has any) or a Stagger that landed in this blow breaks it, and it is Buffeted for its next turn. Then Bloat: a
     * blade's hit on the Aberrant Brute adds a pip, a crit two, while no Burst is shown; at Rules.BLOAT his next shown move
     * becomes Burst and the pips clear.
     */
    private void braces(Unit att, Unit tgt, int deg, boolean spell, boolean wasStag) {
        Intent it = Intent.omenOf(tgt);
        if (it != null) {
            it.pips -= deg == Dice.CRIT ? 2 : deg == Dice.HIT ? 1 : 0;
            boolean stag = tgt.stag && !wasStag;
            if ((it.brace > 0 && it.pips <= 0) || stag) {
                it.broken = true;
                tgt.buffet = Math.max(tgt.buffet, 2);
                tgt.buffetBy = att.slot;
                if (stag) result.omenStaggers++;
                else result.omenPips++;
                log.omenBroken(tgt, it);
            }
        }
        if (k.BLOAT != 0 && tgt.name.equals(Unit.BRUTE) && !spell && deg >= Dice.HIT && !tgt.burstDue) {
            boolean shown = false;
            for (Intent i : tgt.intents) shown |= i.skill.name.equals(Intent.BURST);
            if (shown) return;
            tgt.bloat += deg == Dice.CRIT ? 2 : 1;
            if (tgt.bloat >= k.BLOAT) {     // (B4) the move he shows stays; Burst is his next showing
                tgt.bloat = 0;
                tgt.burstDue = true;
                result.bloats++;
                log.bloats(tgt);
            }
        }
    }

    private void enemyAct(Unit e) {
        striking = false;
        held = ring != null && Tricks.held(e);
        if (held) return;                   // (FOES) its pick is stuck: the action is lost, the shown move waits
        Intent it = e.intents.remove(0);
        Skill s = it.skill;
        Unit aimed = it.target;
        inHand = s;
        if (it.told) {                      // (B1) an Omen: broken, it does nothing; still winding, it waits a turn more
            if (it.broken) {
                result.omenFizzles++;
                log.omenFizzles(e, it);
                return;
            }
            if (it.wind > 1) {
                it.wind--;
                e.intents.add(0, it);
                log.windsUp(e, it);
                return;
            }
            result.omenLanded++;
        }
        if (ring != null) {                 // (FOES) what its trick makes of the move; null: done, or come to nothing
            Tricks.Turn t = Tricks.begins(e, s, aimed, rng);
            if (t == null) return;
            inHand = s = t.skill();
            aimed = t.at();
            striking = s.kind == Skill.Kind.ATTACK;
        }
        switch (s.kind) {
            case ATTACK -> {
                if (s.target == Skill.Target.ALL) {
                    List<Unit> tg = Dice.areas(k, e, s, party).get(0);
                    if (!tg.isEmpty()) {
                        log.action(e, s, null);
                        finish(roll(e, tg, s), null, e);
                        if (ask == Ask.NONE) drain(null, e);
                    }
                } else {
                    Unit tgt = aimed;
                    Unit taunter = null;
                    for (Unit p : party) {
                        if (p.hp > 0 && p.taunt > 0) {
                            taunter = p;
                            break;
                        }
                    }
                    if (taunter != null) tgt = taunter;
                    else if (e.goadN > 0 && e.goadBy != null && e.goadBy.hp > 0 && Dice.cands(k, e, s, party).contains(e.goadBy)) {
                        tgt = e.goadBy;                 // a card's goad: its next attack goes at him
                        e.goadN--;
                    } else if (tgt == null || tgt.hp <= 0 || !Dice.cands(k, e, s, party).contains(tgt)) tgt = Intent.pickTarget(k, e, s, party, rng, true);     // chosen again
                    if (tgt != null) {
                        e.aimed = tgt;
                        List<Unit> tg = ring != null ? Tricks.along(e, s, tgt) : List.of(tgt);        // (FOES) down a line, the one behind too
                        log.action(e, s, tgt);
                        finish(roll(e, tg, s), null, e);
                        if (ask == Ask.NONE) drain(null, e);
                    }
                }
            }
            case HEAL -> {
                Unit f = Dice.weakest(Dice.living(foes));
                log.action(e, s, f);
                f.hp = Math.min(f.maxHp, f.hp + Stats.round(e.magic * Param.sparam(e, s, "mult")));
                log.enemyHeal(e, s, f);
            }
            case RALLY -> {
                log.action(e, s, null);
                for (Unit f : foes) if (f.hp > 0) f.rally = (int) Param.sparam(e, s, "turns");
                log.used(e, s);
            }
            case CHANT -> {                 // (B1) her side adds a d4 until her next turn; a Stagger cancels it
                if (e.stag) {
                    e.stag = false;
                    e.steady = k.STEADY_TURNS;
                    result.chantsCut++;
                    log.chantCut(e, s);
                } else {
                    e.chantLeft = 1;
                    result.chants++;
                    log.chants(e, s);
                }
            }
            default -> { }
        }
    }

    /** After an enemy's action: its next shown move, then what the turn left behind. */
    private void enemyTail(Unit e) {
        if (held) {                         // (FOES)
            held = false;
            afterTurn();
            return;
        }
        if (striking) Tricks.ends(e, inHand);       // (FOES) what its trick does with how the blow was read
        striking = false;
        e.topcut = -1;                      // a Topple's cut lasts one move
        if (ring != null) Tricks.acted(e, inHand);
        if (!e.leftUs && e.intents.size() < e.acts()) show(e);      // (FOES) gone, not fallen: it shows nothing more
        afterTurn();
    }

    /** The enemy chooses its next move and shows it. */
    private void show(Unit e) {
        Intent it = Intent.choose(k, data, e, party, foes, rng);
        if (it.told) result.omens++;        // (B1) an Omen begins
        e.intents.add(it);
        log.shows(e, it);
    }

    /** What an elite leaves as it falls: a vengeful one hits whoever killed it, a splitting one leaves two. */
    private void theFallen() {
        if (ring != null) Tricks.settle(ring);      // (FOES) who is brought low changes first; then what each fall does
        for (Unit f : new ArrayList<>(foes)) {
            if (f.hp > 0 || f.gone) continue;
            f.gone = true;
            log.fell(f);
            if (ring != null) Tricks.fell(f);
            if (f.affix == Unit.Affix.VENGEFUL && f.killer != null && f.killer.hp > 0) {
                int dmg = Math.max(1, Stats.round(k.VENGE * f.power));
                deal(f.killer, dmg, null);
                log.vengeance(f, f.killer, dmg);
            } else if (f.affix == Unit.Affix.SPLITTING) {
                List<Unit> left = new ArrayList<>(2);
                for (int i = 0; i < 2 && (ring == null || Tricks.roomLeft(ring)); i++) {
                    Unit c = Unit.split(k, f);
                    c.team = foes;
                    c.opp = party;
                    c.slot = party.size() + foes.size();
                    foes.add(c);
                    left.add(c);
                }
                log.split(f, left);
            }
        }
    }

    private void afterTurn() {
        theFallen();
        for (int i = 0; i < stood.length; i++) {
            Unit p = party.get(i);
            if (stood[i] && p.hp <= 0) {
                result.downs++;
                result.fell[p.stands() == UnitDef.Rank.FRONT ? 0 : 1]++;
                log.fell(p);
            }
        }
        checkEnd();
    }

    /** The fight ends the moment one side has nobody standing. */
    private void checkEnd() {
        if (!anyAlive(foes)) {
            result.win = true;
            over = true;
            for (Unit p : party) {          // the Berserker's deed: a fight won after he fell under half his health
                if (p.mayBe(UnitDef.Style.BERSERKER) && p.lowest < BERSERK_DEED) result.deeds.add(UnitDef.Style.BERSERKER);
            }
        } else if (!anyAlive(party)) {
            over = true;
        }
        if (over) log.ended(result.win);
    }

    /** The Berserker's deed: the share of health he fell under in a fight that was won (the model's own number). */
    private static final double BERSERK_DEED = 0.5;

    private static boolean anyAlive(List<Unit> units) {
        for (Unit u : units) if (u.hp > 0) return true;
        return false;
    }
}
