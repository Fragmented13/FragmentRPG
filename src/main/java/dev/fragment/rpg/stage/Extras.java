package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * What the forms bring onto the stage beside what a fight has of old (Dec 22): what flies whole (SHOT cues), who stands beside the
 * band or over it (GUEST), the line that stays between two bodies (LINK), how a body looks (BODY) and which hour it is (SKY). Plain
 * rules and a state, no game code: the world hands every such cue in ({@link #play}) and asks at each tick what is there
 * ({@link #shown}), how each body looks ({@link #tint}, {@link #size}) and which hour it is ({@link #hour}); world/FormCue shows it.
 * What a word looks like is data ({@link Forms}).
 */
public final class Extras {
    /** Where the bodies are now, as whoever shows them knows it. Places are {f, r, u} in the lane. */
    public interface Where {
        /** Its feet; null if it is not there any more. */
        double[] feet(Unit u);

        /** Where it belongs on the stage, wherever it has run to now; null if it is not there any more. */
        default double[] stands(Unit u) {
            return feet(u);
        }

        /** Its middle, where a blow lands; null if it is not there any more. */
        double[] middle(Unit u);

        Stage.Size box(Unit u);

        /** The eye the fight is watched from; null where nobody knows it: then nothing is moved out of its way. */
        default double[] eye() {
            return null;
        }

        /** Those of a side that stand, and whether one stands in the back rank as the stage has it now. */
        List<Unit> side(int side);

        boolean back(Unit u);
    }

    /**
     * One thing to be drawn now. model: a model asset, or = and a creature's name for that creature's own; clip: what it plays, or null
     * for a model that plays by itself; began: since when (the same clip with another beginning is played again). at: where; to: which
     * way it looks along {f, r, u}, or null for what is turned to the eye; spin: how far it has turned about itself, whole turns.
     */
    public record Shown(Object key, String model, String clip, long began, double[] at, double[] to, double spin, double size) { }

    /** What was held for something that now leaves (Casts.lets): the key it was drawn under, so that it stays the same body, and where it is. */
    public record Hand(Object key, double[] at) { }

    /** How long something that has arrived is still there, ms: the game shows a moving thing late (EffectCue.SHOWN_LATE). */
    static final int LATE = 180;
    /** How long an arrow that went past stands in the ground, and one that fell stands where it fell. */
    static final int STUCK = 1200, FELL = 450;
    /** A guest that comes or goes, where its look has no length for it. */
    static final int COMES = 533, GOES = 333;

    private final Forms forms;
    private final boolean calm;

    /** calm: for a player with motion reduced: nothing swells or bursts, it is there. */
    public Extras(Forms forms, boolean calm) {
        this.forms = forms;
        this.calm = calm;
    }

    /**
     * A cue of these five kinds. lead: how many ms late the player sees a moving thing: what flies goes its way that much sooner. False
     * if there is no such look.
     */
    public boolean play(Cue c, long now, int lead) {
        return play(c, now, lead, null);
    }

    /** ... hand: what a shot was in the hand until now, or null. */
    public boolean play(Cue c, long now, int lead, Hand hand) {
        switch (c.kind) {
            case SHOT -> {
                Forms.Shot look = forms.shot(c.text);
                if (look == null || c.unit == null) return false;
                if (look.sits() != null) {                      // the one that sat on that body, or had just come to it, is the one that leaves
                    guests.values().removeIf(g -> g.where.equals("perch") && g.by == c.unit && g.look != null && g.look.model().equals(look.model()));
                    flights.removeIf(f -> f.sits(c.unit, look.model(), now));
                }
                int ms = Math.max(60, c.lasts);
                flights.add(new Flight(look, c.what, c.unit, c.other == null ? c.unit : c.other, Double.isNaN(c.from) ? 0 : (int) c.from, Double.isNaN(c.to) ? 1 : c.to, now,
                        Math.max(ms / 2, ms - Math.max(0, lead)), hand));
            }
            case GUEST -> {
                return guest(c, now);
            }
            case LINK -> {
                Forms.Rope look = forms.rope(c.text);
                if (c.what.equals("off")) {
                    ropes.remove(c.asset);
                } else {
                    if (look == null || c.unit == null || c.other == null) return false;
                    ropes.put(c.asset, new Rope(look, c.unit, c.other, now));
                }
            }
            case BODY -> bodies.computeIfAbsent(c.unit, u -> new Body()).cue(c, now);
            case SKY -> sky.cue(c, now);
            default -> {
                return false;
            }
        }
        return true;
    }

    /** Whether a scene's own eye looks at somebody. */
    private boolean scene;

    /** A scene's own eye looks (or not any more): what stands or hangs beside a side and the lines between bodies are not there meanwhile; a creature is. */
    public void scene(boolean on) {
        scene = on;
    }

    /** Everything that is to be drawn at a moment, but for the bodies' own looks and the sky. */
    public List<Shown> shown(long now, Where w) {
        List<Shown> out = new ArrayList<>(), beside = new ArrayList<>();
        flights.removeIf(f -> !f.show(now, w, out));
        guests.values().removeIf(g -> !g.show(now, w, scene && g.look != null && g.look.painted() ? beside : out));
        for (Map.Entry<String, Rope> e : ropes.entrySet()) e.getValue().show(e.getKey(), now, w, scene ? beside : out);
        return out;
    }

    /** All of it goes, at once. */
    public void clear() {
        flights.clear();
        guests.clear();
        ropes.clear();
        bodies.clear();
        sky.clear();
        scene = false;
    }

    // ---- what flies whole

    private final List<Flight> flights = new ArrayList<>();

    private final class Flight {
        final Forms.Shot look;
        final String way;
        final Unit from, to;
        final int nth;
        final double size;
        final long start;
        final int ms;
        final Hand hand;
        double[] a, b;

        Flight(Forms.Shot look, String way, Unit from, Unit to, int nth, double size, long start, int ms, Hand hand) {
            this.hand = hand;
            this.look = look;
            this.way = way;
            this.from = from;
            this.to = to;
            this.nth = nth;
            this.size = size;
            this.start = start;
            this.ms = ms;
        }

        /** What will sit pulls up over the last third of its way: it ends level and with its back to where it will look, as its coming begins (hawk5.py, comes). */
        private double[] level(double[] way, double k) {
            double far = Math.max(1e-6, Math.sqrt(way[0] * way[0] + way[1] * way[1] + way[2] * way[2]));
            return new double[]{(1 - k) * way[0] / far + k * (to.side == Unit.ENEMIES ? 1 : -1), (1 - k) * way[1] / far, (1 - k) * way[2] / far};
        }

        /** Whether this is a thing of that model that has come to a body to sit on it (a cue is played up to a tick or two late). */
        boolean sits(Unit u, String model, long now) {
            return look.sits() != null && to == u && look.model().equals(model) && now >= start + ms * Paths.flies(way) - 120;
        }

        /** How long it stays where it came to. */
        int stays() {
            return look.sits() != null ? LATE + 60 : way.equals("over") ? STUCK : way.equals("sky") && !look.painted() ? FELL : LATE;
        }

        /** Where on a body it leaves from, or comes to: its middle or, for what sits on bodies, the place it sat on, or a step before the one it will sit on. */
        double[] at(Unit u, boolean leaves, Where w) {
            double[] feet = look.sits() == null || u.side != Unit.ENEMIES ? null : w.feet(u);
            if (feet == null) return w.middle(u);
            double[] on = perch(u, feet, w);
            if (!leaves) on[0] -= look.sits()[0] * look.size();
            on[2] += look.sits()[leaves ? 2 : 1] * look.size();
            return on;
        }

        boolean show(long now, Where w, List<Shown> out) {
            double end = Paths.flies(way), p = (now - start) / (double) ms;
            if (p > end && now >= start + ms * end + stays()) return false;
            double[] live = at(to, false, w);
            if (a == null && hand != null) a = hand.at.clone();
            if (a == null) {
                a = at(from, true, w);
                if (a == null) a = live;
                if (a == null) return false;
                a = a.clone();
                if (live != null && from != to && (look.sits() == null || from.side != Unit.ENEMIES)) {      // from the hand, not from inside the body
                    double df = live[0] - a[0], dr = live[1] - a[1], far = Math.hypot(df, dr);
                    if (far > 1.2) {
                        a[0] += df / far * 0.5;
                        a[1] += dr / far * 0.5;
                    }
                }
            }
            if (live != null) b = live.clone();
            if (b == null) b = a.clone();
            double q = Math.max(0, Math.min(end, p));
            double[] at = Paths.shot(way, a, b, q, nth), to = null;
            if (!look.painted()) {                              // a thing with a head points where it goes
                double[] was = Paths.shot(way, a, b, Math.max(0, q - 0.02), nth), next = Paths.shot(way, a, b, Math.min(end, q + 0.02), nth);
                to = new double[]{next[0] - was[0], next[1] - was[1], next[2] - was[2]};
                if (look.sits() != null) to = level(to, Math.max(0, Math.min(1, (p / end - 0.65) / 0.3)));
            }
            out.add(new Shown(hand != null ? hand.key : this, look.model(), look.clip(), start, at, to, look.turns() * Math.min(1, q), look.size() * size));
            return true;
        }
    }

    // ---- who stands beside the band

    private final Map<String, Guest> guests = new LinkedHashMap<>();

    private final class Guest {
        final Object id = new Object();
        final Forms.Guest look;
        final String creature;
        final Unit by;
        final String where;
        final long came;
        double count, full;
        long strikes = -1, left = -1;
        int lead;
        Unit whom;
        double[] seat, target;
        /** Where it drifts from and to, and since when; no goal while it hangs still. */
        double[] from, goal;
        long drifts = -DRIFTS;

        Guest(Forms.Guest look, String creature, Unit by, String where, double count, long came) {
            this.look = look;
            this.creature = creature;
            this.by = by;
            this.where = where == null ? "beside" : where;
            this.count = this.full = count;
            this.came = came;
        }

        String clip(String name) {
            return look == null ? null : look.clips().get(name);
        }

        boolean show(long now, Where w, List<Shown> out) {
            int goes = look == null ? GOES : look.goes(), comes = calm ? 0 : look == null ? COMES : look.comes();
            if (left >= 0 && now >= left + goes) return false;
            double[] s = seat(this, w, now);
            if (s != null) seat = s;
            if (seat == null) return true;                      // nobody it could stand by, now
            double[] at = seat.clone(), to = null;
            int contact = look == null ? 300 : look.contact();
            long bite = strikes < 0 ? -1 : strikes + Math.max(0, lead - contact), back = bite < 0 ? -1 : bite + contact + 200;
            if (strikes >= 0 && now >= back + 380) strikes = -1;
            boolean painted = look != null && look.painted();
            if (strikes >= 0 && !painted) {                     // it runs at whom it bites, and home again
                double[] f = whom == null ? null : w.feet(whom);
                if (f != null) {
                    double dir = whom.side == Unit.ENEMIES ? -1 : 1;
                    target = new double[]{f[0] + dir * (w.box(whom).nose() + 0.8), f[1] - 0.35, seat[2]};
                }
                if (target != null) {
                    double p = now < bite + contact ? Math.min(1, (now - strikes) / Math.max(1.0, bite + contact * 0.75 - strikes)) : now < back ? 1 : 1 - Math.min(1, (now - back) / 380.0);
                    p = p * p * (3 - 2 * p);
                    for (int i = 0; i < 3; i++) at[i] = seat[i] + (target[i] - seat[i]) * p;
                }
            }
            String clip;
            long began;
            if (left >= 0) {
                clip = clip("goes");
                began = left;
            } else if (strikes >= 0 && now >= bite && clip("strikes") != null && now < back) {
                clip = clip("strikes");
                began = bite;
            } else if (strikes >= 0 && clip("runs") != null) {
                clip = clip("runs");
                began = now < bite ? strikes : back;
            } else if (now < came + comes && clip("comes") != null) {
                clip = clip("comes");
                began = came;
            } else {
                clip = clip("idle");
                began = came + comes;
                if (clip != null && look.steps() > 0) clip += Math.max(1, Math.min(look.steps(), (int) Math.round(count)));
            }
            if (clip == null && look != null) clip = clip("idle");
            if (!painted) to = new double[]{by.side == Unit.ENEMIES ? -1 : 1, 0, 0};
            if (look != null && look.bobs() && !calm) at[2] += 0.5 * Paths.bob(now - came);
            double size = look == null ? 1 : look.size() * look.share(count, full) * settled(now, came + comes);
            out.add(new Shown(id, look == null ? "=" + creature : look.model(), clip == null ? "Idle" : clip, began, at, to, 0, size));
            return true;
        }

        /** What hangs over a side for as long as something lasts is large as it comes, and smaller from a while after that, in a few steps. */
        private double settled(long now, long there) {
            if (!where.equals("over") || look == null || !look.painted()) return 1;
            double p = Math.max(0, Math.min(1, (now - there - LARGE) / 500.0));
            return 1 - (1 - SMALL) * Math.floor(p * 5) / 5;
        }
    }

    /** For so long what hangs over a side is at its full size, ms, and so large it is after that. */
    static final int LARGE = 1600;
    static final double SMALL = 0.72;

    private boolean guest(Cue c, long now) {
        double count = Double.isNaN(c.to) ? 1 : c.to;
        Guest g = guests.get(c.asset);
        switch (c.what) {
            case "comes" -> {
                String word = c.text == null ? "" : c.text;
                Forms.Guest look = forms.guest(word);
                if (look == null && !word.startsWith("=")) return false;
                if ("perch".equals(c.word) && look != null) {   // and the one that came flying is the one that sits
                    flights.removeIf(f -> f.sits(c.unit, look.model(), now));
                }
                guests.put(c.asset, new Guest(look, look == null ? word.substring(1) : null, c.unit, c.word, count, now));
            }
            case "count" -> {
                if (g != null) {
                    g.count = count;
                    g.full = Math.max(g.full, count);
                }
            }
            case "strikes" -> {
                if (g != null) {
                    g.strikes = now;
                    g.lead = c.lasts;
                    g.whom = c.other;
                }
            }
            case "goes" -> {
                if (g != null && g.left < 0) g.left = now;
            }
            default -> {
                return false;
            }
        }
        return true;
    }

    /** Where a guest stands: see {@link Forms.Guest}. */
    private double[] seat(Guest g, Where w, long now) {
        double up = g.look == null ? 0 : g.look.up();
        double[] by = g.by == null ? null : w.feet(g.by);
        if (g.where.equals("perch")) {
            double[] on = by == null ? null : perch(g.by, by, w);
            if (on != null) on[2] += up;
            return on;
        }
        if (g.by == null) return null;
        if (g.seat != null && (g.where.equals("over") || g.look != null && g.look.painted())) return drift(g, w, now);           // what is no creature stays where it came
        double[] at = asked(g, up, by, w);
        return at == null || g.look == null || !g.look.painted() ? at : clear(g, at, w);
    }

    /** How long what hangs over a side takes to another place there, ms. */
    private static final int DRIFTS = 700;

    /** What hangs over a side stays where it came. When those under it have taken other places and it hangs before a head now, it drifts on to where it hides nobody. */
    private double[] drift(Guest g, Where w, long now) {
        if (g.goal == null && now - g.drifts > 2 * DRIFTS && g.where.equals("over") && g.look != null && g.look.painted() && g.look.box() != null && before(g, w) != null) {
            double[] at = asked(g, g.look.up(), w.feet(g.by), w), to = at == null ? null : clear(g, at, w);
            g.drifts = now;
            if (to != null && Math.hypot(to[0] - g.seat[0], to[1] - g.seat[1]) + Math.abs(to[2] - g.seat[2]) > 0.1) {
                g.from = g.seat;
                g.goal = to;
            }
        }
        if (g.goal == null) return g.seat;
        double k = calm ? 1 : Math.max(0, Math.min(1, (now - g.drifts) / (double) DRIFTS));
        k = k * k * (3 - 2 * k);
        double[] at = {g.from[0] + (g.goal[0] - g.from[0]) * k, g.from[1] + (g.goal[1] - g.from[1]) * k, g.from[2] + (g.goal[2] - g.from[2]) * k};
        if (k >= 1) g.goal = null;
        return at;
    }

    /** Whose head a painted guest hides from the fight's eye where it stands; null for nobody's. */
    private Unit before(Guest g, Where w) {
        double[] eye = w.eye(), b = g.look.box();
        double k = g.look.size();
        if (eye == null) return null;
        for (int side : new int[]{Unit.PARTY, Unit.ENEMIES}) for (Unit u : w.side(side)) {
            double[] f = w.stands(u);
            if (f != null && Shots.crosses(eye, new double[]{f[0], f[1], 0.92 * w.box(u).tall()}, new double[]{g.seat[0] - b[0] * k, g.seat[1] - b[1] * k, g.seat[2] + b[2] * k},
                    new double[]{g.seat[0] + b[0] * k, g.seat[1] + b[1] * k, g.seat[2] + b[3] * k})) return u;
        }
        return null;
    }

    /** Where a guest hides nobody: of the places round the one it asks for the nearest from which it stands before no head, in nobody and in no other guest. */
    private double[] clear(Guest g, double[] at, Where w) {
        double[] eye = w.eye(), box = g.look.box();
        if (eye == null || box == null) return at;
        double size = g.look.size() * g.look.share(g.count, g.full), dir = g.by.side == Unit.ENEMIES ? -1 : 1, r0 = at[1];
        List<Stage.Seat> all = new ArrayList<>();
        for (int side : new int[]{Unit.PARTY, Unit.ENEMIES}) for (Unit u : w.side(side)) {
            double[] f = w.stands(u);
            if (f == null) continue;
            all.add(new Stage.Seat(f[0], f[1], w.box(u), side == Unit.ENEMIES));
            if (side == g.by.side) r0 = Math.min(r0, f[1] - w.box(u).halfWide());
        }
        double beyond = r0 - box[1] * size - 0.6 - at[1];               // past the farthest of its side
        double[] best = at;
        double least = Double.MAX_VALUE;
        for (double dr : new double[]{0, beyond, beyond - 0.9, -0.8}) for (double df : new double[]{0, 0.6, 1.2, 1.9, -0.7}) for (double du : g.where.equals("over") ? new double[]{0, 0.5} : new double[]{0}) {
            double[] to = {at[0] + dir * df, at[1] + dr, at[2] + du};
            double cost = 0.35 * (Math.abs(df) + Math.abs(du)) + 0.2 * Math.abs(dr) + hides(to, box, size, eye, all, g);
            if (cost < least - 1e-9) {
                least = cost;
                best = to;
            }
        }
        return best;
    }

    /** How much of the bodies such a box at a place hides from the eye (a head counts most), and whether it stands in one of them or in another guest. */
    private double hides(double[] at, double[] box, double size, double[] eye, List<Stage.Seat> all, Guest me) {
        double[] low = {at[0] - box[0] * size, at[1] - box[1] * size, at[2] + box[2] * size}, high = {at[0] + box[0] * size, at[1] + box[1] * size, at[2] + box[3] * size};
        double cost = 0;
        for (Stage.Seat s : all) {
            double tall = s.size().tall();
            for (int i = 0; i < 3; i++) if (Shots.crosses(eye, new double[]{s.f(), s.r(), new double[]{0.92, 0.62, 0.35}[i] * tall}, low, high)) cost += 3 - i;
            if (low[0] < s.f1() && high[0] > s.f0() && low[1] < s.r1() && high[1] > s.r0() && low[2] < tall) cost += 4;
        }
        for (Guest o : guests.values()) {
            if (o == me || o.seat == null || o.look == null || o.look.box() == null || o.left >= 0) continue;
            double[] b = o.look.box();
            double k = o.look.size();
            if (low[0] < o.seat[0] + b[0] * k && high[0] > o.seat[0] - b[0] * k && low[1] < o.seat[1] + b[1] * k && high[1] > o.seat[1] - b[1] * k && low[2] < o.seat[2] + b[3] * k && high[2] > o.seat[2] + b[2] * k) cost += 3;
        }
        return cost;
    }

    /** The place its word names. */
    private double[] asked(Guest g, double up, double[] by, Where w) {
        double dir = g.by.side == Unit.ENEMIES ? -1 : 1;
        if (g.where.equals("near")) return by == null ? null : new double[]{by[0] + 0.3 * dir, by[1] + w.box(g.by).halfWide() + 0.85, up};      // at that body's side, on the eye's
        List<Unit> side = new ArrayList<>(w.side(g.by.side)), rank = new ArrayList<>();
        if (g.where.equals("beside")) {
            List<Stage.Seat> seats = new ArrayList<>();
            for (Unit u : side) {
                double[] at = w.stands(u);
                if (at != null) seats.add(new Stage.Seat(at[0], at[1], w.box(u), u.side == Unit.ENEMIES));
            }
            if (seats.isEmpty()) return null;
            double[] at = beside(seats);
            return new double[]{at[0], at[1], up};
        }
        boolean back = g.where.equals("rank") && w.back(g.by);
        for (Unit u : side) if (w.back(u) == back) rank.add(u);
        if (rank.isEmpty()) rank = side;
        double nose = -1e9, r0 = 1e9, r1 = -1e9, f = 0;
        int n = 0;
        for (Unit u : g.where.equals("over") ? side : rank) {
            double[] at = w.stands(u);
            if (at == null) continue;
            nose = Math.max(nose, at[0] * dir + w.box(u).nose());
            r0 = Math.min(r0, at[1]);
            r1 = Math.max(r1, at[1]);
            f += at[0];
            n++;
        }
        if (n == 0) return null;
        double mid = (r0 + r1) / 2;
        return switch (g.where) {
            case "over" -> new double[]{f / n, mid, up};
            case "rank" -> new double[]{f / n, mid, up};
            case "before" -> new double[]{dir * (nose + 0.7), mid, up};
            case "middle" -> new double[]{dir * (nose + 1.3), mid, up};
            default -> new double[]{dir * (nose + 0.9), n > 1 ? mid : r1 + 1.3, up};         // front: a step before the front rank, between them
        };
    }

    /** The place on a body that something sits on: on its near shoulder or its back, never in it. feet: the body's. */
    private double[] perch(Unit u, double[] feet, Where w) {
        double[] on = forms.perch(u.name, w.box(u));
        return new double[]{feet[0] + (u.side == Unit.ENEMIES ? -1 : 1) * on[0], feet[1] + on[1], feet[2] + on[2]};
    }

    /** A place beside a side: between its ranks, a step beyond whoever stands farthest from the camera, so that it is seen over them and in the picture. {f, r} */
    public static double[] beside(List<Stage.Seat> side) {
        double f = 0, r = 1e9;
        for (Stage.Seat s : side) {
            f += s.f() / side.size();
            r = Math.min(r, s.r());
        }
        return new double[]{f, r - 1.25};
    }

    /** Which of those who stand and are no creatures hide a head from the fight's eye: their word and whose head (for a test). One that is on its way out of it is not counted. */
    public List<String> hiding(Where w) {
        List<String> out = new ArrayList<>();
        for (Guest g : guests.values()) {
            if (g.seat == null || g.left >= 0 || g.look == null || !g.look.painted() || g.look.box() == null || g.goal != null) continue;
            Unit u = before(g, w);
            if (u != null) out.add(g.look.word() + " before the " + u.name);
        }
        return out;
    }

    /** How many stand beside the band now (for a test). */
    public int guests() {
        return guests.size();
    }

    // ---- the line between two bodies

    private final Map<String, Rope> ropes = new LinkedHashMap<>();

    private static final class Rope {
        final Forms.Rope look;
        final Unit a, b;
        final long born;
        final List<Object> beads = new ArrayList<>();
        double[] was, goes;

        Rope(Forms.Rope look, Unit a, Unit b, long born) {
            this.look = look;
            this.a = a;
            this.b = b;
            this.born = born;
        }

        void show(String key, long now, Where w, List<Shown> out) {
            double[] x = w.middle(a), y = w.middle(b);
            if (x != null) was = x.clone();
            if (y != null) goes = y.clone();
            double[] from = was, to = goes;
            if (from == null || to == null) return;
            if (now - born > LIES && !(w.side(a.side).contains(a) && w.side(b.side).contains(b))) return;          // whoever has fallen holds no line any more: an Eye's stare hung in the air after it
            if (a.side == b.side) {                                          // between friends it is seen as it is made, and lies at their feet from then on: it ran through all of the band
                double down = Math.max(0, Math.min(1, (now - born - LIES) / 450.0));
                down = down * down * (3 - 2 * down);
                from = new double[]{from[0], from[1], from[2] + (FEET - from[2]) * down};
                to = new double[]{to[0], to[1], to[2] + (FEET - to[2]) * down};
            }
            double df = to[0] - from[0], dr = to[1] - from[1], du = to[2] - from[2], far = Math.sqrt(df * df + dr * dr + du * du);
            double past = far < 1e-6 ? 0 : look.past() / far;               // (what goes through both stands out behind each)
            from = new double[]{from[0] - df * past, from[1] - dr * past, from[2] - du * past};
            df *= 1 + 2 * past;
            dr *= 1 + 2 * past;
            du *= 1 + 2 * past;
            far *= 1 + 2 * past;
            int n = Math.max(look.fits() ? 1 : 2, Math.min(MOST, (int) Math.round(far / look.gap())));
            double size = look.size() * (look.fits() ? Math.max(0.4, Math.round(100 * far / n / look.gap()) / 100.0) : 1);   // (in steps: every other size is told to the game)
            double there = Math.min(1, (now - born) / 200.0 + 0.001);       // it runs from the one to the other as it is made
            while (beads.size() < n) beads.add(new Object());
            for (int i = 0; i < n; i++) {
                double p = (i + 0.5) / n;
                if (p > there) break;
                double sag = look.sag() * 4 * p * (1 - p);
                out.add(new Shown(beads.get(i), look.bead(i, n), look.clip(), born, new double[]{from[0] + df * p, from[1] + dr * p + look.near(), Math.max(0.05, from[2] + du * p - sag)},
                        look.painted() ? null : new double[]{df, dr, du - (look.fits() ? look.sag() * 4 * (1 - 2 * p) : 0)}, 0, size));
            }
        }
    }

    /** How long a line between two friends hangs from one to the other, ms, and how high it lies after that. */
    static final int LIES = 1500;
    static final double FEET = 0.12;

    /** The most beads a line has. */
    static final int MOST = 20;

    // ---- how a body looks

    private final Map<Unit, Body> bodies = new IdentityHashMap<>();

    private static final class Body {
        final Map<String, String> tints = new LinkedHashMap<>();
        final Map<String, Double> sizes = new LinkedHashMap<>();
        double from = 1, to = 1;
        long since;
        int ms = 1;

        void cue(Cue c, long now) {
            switch (c.what) {
                case "tint" -> {
                    tints.remove(c.asset);
                    tints.put(c.asset, c.text);
                }
                case "grow" -> {
                    sizes.put(c.asset, Double.isNaN(c.to) ? 1 : c.to);
                    goes(c, now);
                }
                case "off" -> {
                    tints.remove(c.asset);
                    if (sizes.remove(c.asset) != null) goes(c, now);
                }
                default -> { }
            }
        }

        private void goes(Cue c, long now) {
            from = size(now);
            to = 1;
            for (double s : sizes.values()) to = s;             // the last one told
            since = now;
            ms = Math.max(1, c.lasts);
        }

        double size(long now) {
            double p = Math.max(0, Math.min(1, (now - since) / (double) ms));
            return from + (to - from) * p * p * (3 - 2 * p);
        }
    }

    /** The bodies that have, or had, a look of their own. */
    public List<Unit> dressed() {
        return List.copyOf(bodies.keySet());
    }

    /** The colour a body has now, the last one put on it; null for its own. */
    public String tint(Unit u) {
        Body b = bodies.get(u);
        String last = null;
        if (b != null) for (String t : b.tints.values()) last = t;
        return last;
    }

    /** How many times its own size a body has now, on its way there in so many even steps (the game is told of each: a step a tick would be too many). */
    public double size(Unit u, long now, int steps) {
        Body b = bodies.get(u);
        if (b == null) return 1;
        if (steps <= 1 || calm) return b.to;
        double p = Math.max(0, Math.min(1, (now - b.since) / (double) b.ms));
        long at = b.since + Math.round(Math.floor(p * steps + 1e-9) / steps * b.ms);
        return b.size(at);
    }

    // ---- the hour

    private final Sky sky = new Sky();

    private static final class Sky {
        double hour = Double.NaN;
        long since, beat = -1;
        int ms, beatMs;
        double from = Double.NaN;

        void cue(Cue c, long now) {
            switch (c.what) {
                case "beat" -> {
                    beat = now;
                    beatMs = Math.max(200, c.lasts);
                }
                case "hour", "back" -> {
                    from = hour;
                    hour = c.what.equals("back") ? Double.NaN : c.to;
                    since = now;
                    ms = Math.max(1, c.lasts);
                }
                default -> { }
            }
        }

        void clear() {
            hour = from = Double.NaN;
            beat = -1;
        }
    }

    /** The darkest hour, for a beat of dark. */
    static final double MIDNIGHT = 0;

    /**
     * The hour the player should see now, between 0 and 24; NaN when nothing of a form holds it and it is the fight's own again. own: that
     * hour, which it comes from and goes back to.
     */
    public double hour(long now, double own) {
        double h = held(now, own);
        if (sky.beat >= 0) {
            long t = now - sky.beat;
            if (t < sky.beatMs) {
                int in = Math.min(120, sky.beatMs / 3), out = Math.min(220, sky.beatMs / 3);
                double dark = t < in ? t / (double) in : t > sky.beatMs - out ? (sky.beatMs - t) / (double) out : 1;
                return between(Double.isNaN(h) ? own : h, MIDNIGHT, dark);
            }
            sky.beat = -1;
        }
        return h;
    }

    private double held(long now, double own) {
        double p = Math.max(0, Math.min(1, (now - sky.since) / (double) Math.max(1, sky.ms)));
        if (Double.isNaN(sky.hour)) return Double.isNaN(sky.from) || p >= 1 ? Double.NaN : between(sky.from, own, p);
        return between(Double.isNaN(sky.from) ? own : sky.from, sky.hour, p);
    }

    /** From one hour toward another, the short way round the clock. */
    static double between(double from, double to, double p) {
        double d = (to - from) % 24;
        if (d > 12) d -= 24;
        else if (d < -12) d += 24;
        return ((from + d * p) % 24 + 24) % 24;
    }
}
