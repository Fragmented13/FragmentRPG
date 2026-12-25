package dev.fragment.rpg.rules;

import dev.fragment.rpg.rules.growth.Asks;
import dev.fragment.rpg.rules.growth.Choice;
import dev.fragment.rpg.rules.growth.Field;
import dev.fragment.rpg.rules.growth.Move;
import dev.fragment.rpg.rules.growth.Rounds;

import java.util.List;
import java.util.concurrent.Semaphore;

/**
 * (GROWTH) A fight that growth plays ({@link Rounds}), stepped as any other. The rules there are straight code that calls for
 * an answer in the middle of a move; so that a game can wait for its player, that code runs on a thread of its own, which
 * never runs beside the caller's: whoever steps the fight hands over and sleeps until the fight asks, a member's action is
 * over, or the fight is. The listener is called on that thread while the caller sleeps: it may read the fight, and must not
 * touch the world. A player who answers at once ({@link Fight#play}) needs no thread: the fight runs on the caller's own.
 *
 * <p>What the fight waits for is written into {@link Fight}'s own fields, so that it is asked as it always was.
 */
final class GrownFight implements Asks {
    /** Thrown on the fight's thread to end it, when the fight is closed before its end. */
    private static final class Closed extends RuntimeException {
        Closed() {
            super("the fight is closed", null, false, false);
        }
    }

    private final Fight fight;
    final Rounds rounds;
    /** Who answers at once; null: the fight is stepped. */
    private Player player;
    private final Semaphore ours = new Semaphore(0), theirs = new Semaphore(0);
    private Thread thread;
    private boolean started, closed;
    /** What went wrong on the fight's thread, thrown again to whoever steps the fight. */
    private Throwable broke;
    private Object answer;
    /** The choice the fight waits for (Fight.Ask.CHOICE). */
    Choice choice;

    GrownFight(Fight fight, List<Unit> foes, Rng rng, FightLog log) {
        this.fight = fight;
        rounds = new Rounds(fight, foes, rng, log, this);
    }

    Field field() {
        return rounds.field;
    }

    // ---- the two threads

    /** The fight goes on until it asks, a member's action is over, or it is over itself. */
    private void go() {
        if (broke != null) throw new IllegalStateException("this fight broke off", broke);
        if (closed) throw new IllegalStateException("this fight is closed");
        if (rounds.over()) return;
        if (!started) {
            started = true;
            thread = Thread.ofVirtual().name("a fight").unstarted(this::run);
            thread.start();
        } else {
            theirs.release();
        }
        ours.acquireUninterruptibly();
        if (rounds.over() || broke != null) thread = null;
        if (broke instanceof RuntimeException e) throw e;
        if (broke instanceof Error e) throw e;
        if (broke != null) throw new IllegalStateException(broke);
    }

    /** Fights whose thread is there. */
    static final java.util.concurrent.atomic.AtomicInteger ALIVE = new java.util.concurrent.atomic.AtomicInteger();

    private void run() {
        ALIVE.incrementAndGet();
        try {
            rounds.play();
        } catch (Closed e) {
            // nobody waits for it any more
        } catch (Throwable e) {
            broke = e;
        } finally {
            ALIVE.decrementAndGet();
            ours.release();
        }
    }

    /** On the fight's thread: hands over, and sleeps until it is stepped again. */
    private void hand() {
        if (Thread.currentThread() != thread) throw new IllegalStateException("only a fight that is stepped can wait for an answer");
        ours.release();
        theirs.acquireUninterruptibly();
        if (closed) throw new Closed();
    }

    /** Ends a fight that is left before its end: its thread is gone when this returns. It may be called twice. */
    void close() {
        if (closed) return;
        closed = true;
        fight.ask = Fight.Ask.NONE;
        fight.waiting = null;
        if (thread == null || rounds.over() || broke != null) return;
        theirs.release();
        ours.acquireUninterruptibly();
        thread = null;
    }

    /** Is the fight's thread alive? (For the checks.) */
    boolean runs() {
        Thread t = thread;
        return t != null && t.isAlive();
    }

    // ---- stepping

    Unit advance() {
        while (!rounds.over() && fight.ask == Fight.Ask.NONE) go();
        return fight.ask == Fight.Ask.NONE ? null : fight.waiting;
    }

    private void answer(Fight.Ask to, Object with) {
        if (fight.ask != to) throw new IllegalStateException("the fight waits for " + fight.ask + ", not for " + to);
        answer = with;
        fight.ask = Fight.Ask.NONE;
        go();
    }

    void act(Order o) {
        answer(Fight.Ask.ORDER, Asks.Act.order(o));
    }

    void quick(Asks.Act a) {
        answer(Fight.Ask.ORDER, a);
    }

    void flip(int die) {
        Roll r = fight.pending;
        if (fight.ask != Fight.Ask.FLIP) throw new IllegalStateException("no roll is waiting for a flip");
        if (die >= r.dice.length) throw new IllegalArgumentException("the roll has " + r.dice.length + " dice");
        if (fight.turning != Fight.Turning.OWN && die >= 0 && die != fight.turnDie) throw new IllegalArgumentException("the die offered is " + fight.turnDie);
        answer(Fight.Ask.FLIP, die);
    }

    void onrush(boolean yes) {
        if (fight.ask != Fight.Ask.ONRUSH) throw new IllegalStateException("nobody may declare an Onrush now");
        answer(Fight.Ask.ONRUSH, yes);
    }

    void choose(int with) {
        if (fight.ask != Fight.Ask.CHOICE) throw new IllegalStateException("the fight asks for no choice");
        if (with < -1 || with >= Math.max(2, choice.bodies().size())) throw new IllegalArgumentException("no answer to " + choice.kind() + ": " + with);
        answer(Fight.Ask.CHOICE, with);
    }

    /** Plays the whole fight with a player who answers at once. */
    void play(Player p) {
        if (started) throw new IllegalStateException("this fight is stepped already");
        started = true;
        player = p;
        try {
            rounds.play();
        } finally {
            fight.ask = Fight.Ask.NONE;
            fight.waiting = null;
        }
    }

    // ---- what the fight asks

    /** Waits for the answer to this, from this member. */
    private Object ask(Fight.Ask what, Unit who) {
        Unit was = fight.waiting;
        fight.waiting = who;
        fight.ask = what;
        hand();
        fight.waiting = was;
        Object got = answer;
        answer = null;
        return got;
    }

    @Override
    public Act act(Unit u, boolean quick) {
        fight.waiting = u;
        fight.quicked = !quick;
        fight.again = false;
        if (player == null) {
            fight.ask = Fight.Ask.ORDER;
            hand();
            fight.waiting = null;
            return (Act) answer;
        }
        fight.ask = Fight.Ask.ORDER;            // asked as a game would be: the player reads the fight
        Act a = null;
        if (quick) {
            Player.Quick q = player.quick(fight, u);
            Player.Pour b = q == Player.Quick.BOTTLE ? player.bottle(fight, u) : null;
            if (q == Player.Quick.POTION && fight.supplies.potions > 0) a = Act.SIP;
            else if (b != null && fight.bottleProblem(b.bottle(), b.at()) == null) a = Act.bottle(b.bottle(), b.at());
            else if (q == Player.Quick.POWER && fight.canPower()) a = Act.POWER;
            else {
                Order o = player.quickMove(fight, u);
                if (o != null) a = Act.quick(o);
            }
        }
        if (a == null) a = Act.order(player.order(fight, u));
        fight.ask = Fight.Ask.NONE;
        return a;
    }

    @Override
    public boolean onrush(Unit u) {
        fight.quicked = fight.again = false;
        if (player != null) {
            fight.waiting = u;
            return player.onrush(fight, u);
        }
        return (Boolean) ask(Fight.Ask.ONRUSH, u);
    }

    @Override
    public int flip(Roll r) {
        if (player != null) return player.flip(fight, r);
        return flip(r, r.actor, Fight.Turning.OWN, -1);
    }

    @Override
    public boolean turn(Roll r, Unit holder, int die, Fight.Turning whose) {
        if (player != null) return player.turn(fight, r, holder, die);
        return flip(r, holder, whose, die) >= 0;
    }

    private int flip(Roll r, Unit who, Fight.Turning whose, int die) {
        fight.pending = r;
        fight.turning = whose;
        fight.turnDie = die;
        int got = (Integer) ask(Fight.Ask.FLIP, who);
        fight.pending = null;
        fight.turning = Fight.Turning.OWN;
        fight.turnDie = -1;
        return got;
    }

    @Override
    public int choose(Choice c) {
        if (player != null) return player.choose(fight, c);
        choice = c;
        int got = (Integer) ask(Fight.Ask.CHOICE, c.who());
        choice = null;
        return got;
    }

    @Override
    public Unit freeBlow(Unit p, Move s, List<Unit> pool) {
        Player who = player != null ? player : fight.chooser;
        return who != null ? who.freeBlow(fight, p, s, pool) : Rounds.best(fight.k, p, s, pool);
    }

    @Override
    public void pause() {
        if (player == null) hand();
    }
}
