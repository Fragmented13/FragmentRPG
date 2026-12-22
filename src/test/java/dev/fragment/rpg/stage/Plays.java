package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Unit;

/**
 * What the stage's tests share to play a d20 fight as the world does: answer whatever the fight asks (an order with
 * its quick action first, a flip, an Onrush), the way Battle answers the player's input. A test helper.
 */
public final class Plays {
    private Plays() { }

    /** Answers what the fight asks of the member it returned from advance(). */
    public static void answer(Fight f, Player p, Unit u) {
        if (f.chooser == null) f.chooser = p;          // a card's free Strike goes where this player would strike
        switch (f.asks()) {
            case ORDER -> {
                if (f.quickLeft()) {
                    Player.Quick q = p.quick(f, u);
                    if (q == Player.Quick.POTION) f.sip();
                    else if (q == Player.Quick.POWER) f.power();
                    if (f.k.grows()) {          // (GROWTH) or a quick move; what it set off may ask something before the order does
                        dev.fragment.rpg.rules.Order m = q == Player.Quick.NONE ? p.quickMove(f, u) : null;
                        if (m != null) f.quick(m);
                        if (m != null || q != Player.Quick.NONE) return;
                    }
                }
                dev.fragment.rpg.rules.Order o = p.order(f, u);
                // (GROWTH) the model's player answers an Omen with a second Coiled Blow while the first waits (omen_answer does not look), and the
                // model lays both; no hand can order that, so here it guards
                if (o.skill instanceof dev.fragment.rpg.rules.growth.Move m && m.coil != 0 && f.problem(o) != null) o = dev.fragment.rpg.rules.Order.guard();
                f.act(o);
            }
            case CHOICE -> f.choose(p.choose(f, f.choice()));
            case FLIP -> f.answerFlip(p);
            case ONRUSH -> f.onrush(p.onrush(f, u));
            default -> throw new IllegalStateException("the fight asks nothing");
        }
    }

    /** The first normal stage of a run at this level, as Battle.stageAt finds it. */
    public static Stage stageAt(Rules k, int level) {
        for (Stage st : Run.plan(k)) if (st.level == level && st.kind == Stage.Kind.NORMAL) return st;
        for (Stage st : Run.plan(k)) if (st.level >= level) return st;
        return Run.plan(k).get(Run.plan(k).size() - 1);
    }
}
