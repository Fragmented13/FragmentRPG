package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.IntUnaryOperator;

/**
 * How a band that waits looks alive (Dec 22): no two stand in the same pose, and while the player thinks one of them after
 * another does some small thing, never two at once and never what one near it did last. Data: the roles stand and stir of
 * clips.json and heroes.json. Which body rests is the stage's to say ({@link StagePlayer#rests}); this class only picks.
 */
public final class Idles {
    /** The idle of the game's that is the same clip under another weapon's name (read off the item sets, 0.8.3: their files). */
    private static final Map<String, String> SAME = Map.of("Spear:Idle", "Battleaxe:Idle", "Mace:Idle", "Battleaxe:Idle", "Wand:Idle", "Sword:Idle", "Axe:Idle", "Sword:Idle");

    /** The first of them after the player began to think, and from the end of one to the next, ms: at least, and so much more by chance. */
    static final int FIRST = 2500, REST = 3000, MORE = 2500;
    /** A loop is let go after this long, ms. */
    static final int LOOP = 2600;
    /** Who stands nearer than this is a neighbour, blocks. */
    static final double NEAR = 3.2;

    /** One that rests: who, where it stands in the lane, and what it has for it. */
    public record Body(Unit who, double f, double r, List<Clips.Clip> stirs) { }

    /** One of them does this, for so long. loops: it has to be let go then. */
    public record Stir(Unit who, Clips.Clip clip, int ms, boolean loops) { }

    /** Two idles that look alike are one: the clip both play. */
    public static String look(String idle) {
        return SAME.getOrDefault(idle, idle);
    }

    /**
     * Who of a band must stand otherwise than what it holds has it stand, and how: the first of its own stances that nobody
     * else has, else the first that nobody has with the same thing in the hand (a staff held as the longsword beside it is held is no
     * twin of it; a staff laid across the lap as an axe is carried looked like sitting: Dec 23). idles: everyone's own, by what is in the hand, in the party's order; own: whose is not to be changed (the player's
     * character, by whom the rest are set apart); stances: what one of them may take instead, first choice first.
     */
    public static Map<Unit, String> apart(Map<Unit, String> idles, Set<Unit> own, Map<Unit, List<String>> stances) {
        List<Unit> order = new ArrayList<>();
        for (Unit u : idles.keySet()) if (own.contains(u)) order.add(u);
        for (Unit u : idles.keySet()) if (!own.contains(u) && stances.getOrDefault(u, List.of()).isEmpty()) order.add(u);
        for (Unit u : idles.keySet()) if (!order.contains(u)) order.add(u);
        List<String> taken = new ArrayList<>(), held = new ArrayList<>();
        Map<Unit, String> out = new LinkedHashMap<>();
        for (Unit u : order) {
            String hand = look(idles.get(u)), as = hand;
            if (taken.contains(as) && !own.contains(u)) {
                List<String> may = stances.getOrDefault(u, List.of());
                String s = may.stream().filter(x -> !taken.contains(look(x))).findFirst()
                        .orElse(may.stream().filter(x -> !held.contains(look(x) + " " + hand)).findFirst().orElse(null));
                if (s != null) {
                    out.put(u, s);
                    as = look(s);
                }
            }
            taken.add(as);
            held.add(as + " " + hand);
        }
        return out;
    }

    private final IntUnaryOperator chance;
    private final Map<Unit, String> last = new IdentityHashMap<>();
    private Unit lately;
    private long next = -1, busy = -1;

    /** chance: a whole number from 0 up to the one it is given. */
    public Idles(IntUnaryOperator chance) {
        this.chance = chance;
    }

    /** The player begins to think: the first thing is a while away. */
    public void begins(long now) {
        next = now + FIRST + chance.applyAsInt(MORE);
        busy = -1;
    }

    /** Whoever does something now, or null: one of those that rest, not the one before again where there is another, nothing its neighbours did last. */
    public Stir next(long now, List<Body> resting) {
        if (next < 0 || now < next || now < busy) return null;
        List<Body> may = new ArrayList<>();
        for (Body b : resting) if (!open(b, resting).isEmpty()) may.add(b);
        if (may.size() > 1) may.removeIf(b -> b.who == lately);
        if (may.isEmpty()) {
            next = now + 500;
            return null;
        }
        Body b = may.get(chance.applyAsInt(may.size()));
        List<Clips.Clip> of = open(b, resting);
        Clips.Clip c = of.get(chance.applyAsInt(of.size()));
        lately = b.who;
        last.put(b.who, c.name());
        int ms = c.loops() ? LOOP : Math.max(300, c.longest() > 0 ? c.longest() : c.ms());
        busy = now + ms;
        next = busy + REST + chance.applyAsInt(MORE);
        return new Stir(b.who, c, ms, c.loops());
    }

    /** What one may do that none near it did last, nor it itself where it has something else. */
    private List<Clips.Clip> open(Body b, List<Body> resting) {
        List<Clips.Clip> out = new ArrayList<>();
        for (Clips.Clip c : b.stirs) {
            boolean near = false;
            for (Body o : resting) near |= o != b && Math.hypot(o.f - b.f, o.r - b.r) < NEAR && c.name().equals(last.get(o.who));
            if (!near) out.add(c);
        }
        if (out.size() > 1) out.removeIf(c -> c.name().equals(last.get(b.who)));
        return out;
    }
}
