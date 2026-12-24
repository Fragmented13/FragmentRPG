package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Unit;

import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * Who is marked, and how (Dec 24): whose turn it is (a ring of gold goes round its feet), whom a move is aimed at (a cut gem over its head,
 * red gold where a blow is aimed, blue and white where a friend's help is), whom a told blow will reach (a rim of red gold on the ground about it, its
 * teeth turned inward), who winds that blow up (a crown of fangs about its feet), and whose blow was broken (dizzy). A rim tightens with every
 * turn that begins, and goes white in the last half second before the blow lands.
 *
 * <p>All of them are worn (rpg/worn.json, drawn in design/render/marks6.py), so they come and go as a status does, stand where a body stands,
 * and are taken away with everything else. This class only says when, told by the fight's MARK and CLIP cues; the plates' badges stay as they are.
 */
public final class Marked {
    /** What is worn, by its word in rpg/worn.json; each is worn under its own word. */
    public static final String TURN = "turn", AIMED = "aimed", FRIEND = "aimed friend", WARNED = "warned", WINDING = "winding", DIZZY = "dizzy";
    /** A rim's counts: as it is laid, tightest while it waits, white; and white for a player with motion reduced, who sees it stand still. */
    static final int LAID = 1, HOT = 4, HOT_STILL = 5;
    /** ... tightest while it waits. */
    public static final int TIGHT = 3;
    /** A crown's counts: it waits; it is its turn. */
    static final int WAITS = 1, NOW = 2;
    /** So long a gem hangs over one a cue says nothing of, and so long before a told blow lands its rims are white, ms. */
    public static final int AIM = 1200, WHITE = 500;

    private static final List<String> ALL = List.of(TURN, AIMED, WARNED, WINDING, DIZZY);

    private final Wear wear;
    private final Function<Unit, Object> body;
    private final boolean calm;
    private final Map<Unit, Integer> threats = new IdentityHashMap<>();
    private Unit turn;

    /** body: who wears it for a unit (a fight dresses its bodies). calm: for a player with motion reduced. */
    public Marked(Wear wear, Function<Unit, Object> body, boolean calm) {
        this.wear = wear;
        this.body = body;
        this.calm = calm;
    }

    private Object who(Unit u) {
        return body.apply(u);
    }

    /** A MARK cue. */
    public void mark(Cue c, long now) {
        Unit u = c.unit;
        switch (c.what) {
            case "ring" -> {
                if (u == null) return;
                if (turn != null && turn != u) wear.off(who(turn), TURN, now);
                if (turn != u || !wear.keys(who(u)).contains(TURN)) wear.on(who(u), TURN, TURN, 1, now);
                turn = u;
                for (Unit m : threats.keySet()) if (wear.count(who(m), WARNED) < TIGHT) wear.count(who(m), WARNED, wear.count(who(m), WARNED) + 1, now);
            }
            case "target" -> {
                boolean help = u != null && c.other != null && c.other.side == u.side;      // (a blow is red gold wherever it falls; what a friend sends is blue and white)
                if (u != null) wear.on(who(u), AIMED, help ? FRIEND : AIMED, 1, now, Math.max(400, c.lasts > 0 ? c.lasts : AIM));
            }
            case "threat" -> {
                if (u != null && threats.merge(u, 1, Integer::sum) == 1) wear.on(who(u), WARNED, WARNED, LAID, now);
            }
            case "hot" -> {
                if (u != null && threats.containsKey(u)) wear.count(who(u), WARNED, calm ? HOT_STILL : HOT, now);
            }
            case "safe" -> {
                if (u != null && threats.containsKey(u)) {
                    if (threats.merge(u, -1, Integer::sum) > 0) wear.count(who(u), WARNED, TIGHT, now);      // (another still comes)
                    else free(u, now);
                }
                if (c.other != null && wear.count(who(c.other), WINDING) == NOW) wear.off(who(c.other), WINDING, now);     // the blow has landed: its maker's crown goes with it
            }
            case "clear" -> {
                if (u != null) gone(u, now);
                else for (Object o : wear.wearers()) for (String key : ALL) wear.off(o, key, now);
                if (u == null) {
                    threats.clear();
                    turn = null;
                }
            }
            default -> { }
        }
    }

    /** A CLIP cue: a creature that winds a blow up, whose turn it is, or whose blow was broken. */
    public void clip(Unit u, String role, long now) {
        if (u == null) return;
        switch (role) {
            case "told" -> {
                wear.off(who(u), DIZZY, now);
                if (!wear.keys(who(u)).contains(WINDING)) wear.on(who(u), WINDING, WINDING, WAITS, now);
            }
            case "broken" -> {
                wear.off(who(u), WINDING, now);
                if (!wear.keys(who(u)).contains(DIZZY)) wear.on(who(u), DIZZY, DIZZY, 1, now);
            }
            case "windup", "cast" -> wear.count(who(u), WINDING, calm ? WAITS : NOW, now);     // its turn
            case "break" -> wear.off(who(u), WINDING, now);
            case "rise", "ease", "up" -> {
                wear.off(who(u), WINDING, now);
                wear.off(who(u), DIZZY, now);
            }
            case "down" -> gone(u, now);
            default -> { }                          // a hurt leaves it as it was
        }
    }

    private void free(Unit u, long now) {
        threats.remove(u);
        wear.off(who(u), WARNED, now);
    }

    private void gone(Unit u, long now) {
        free(u, now);
        for (String key : ALL) wear.off(who(u), key, now);
        if (turn == u) turn = null;
    }
}
