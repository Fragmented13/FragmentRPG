package dev.fragment.rpg.stage;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntFunction;

/**
 * The moment after a won fight, from the shut chest to the last coin (Dec 25, 2026): what stands where at every instant, what is heard, which thing he means and what has become of each. Plain, by the
 * clock it is given: world/Chest stands in the world what {@link #tick} says, a test walks through it, and a film of it is made without the game.
 *
 * <p>The chest has stood shut behind the enemies since the fight began ({@link #stands}); as he has his own eyes back ({@link #won}) its stars come, it jolts in the colour of the best thing in it, the lid
 * flies up, gold and stuff burst out and are drawn to him one after another, the two outer things rise, the best of them last and in the middle. He takes one by the key or by standing on its ring; it flies to
 * whom it is for. Then, or when he has gone on, what is left sinks back, the lid shuts and the chest is gone.
 */
public final class Opening {
    /** One thing that stands there now: a name of its own, its word among the pieces, the clip it plays and since when, the middle of its foot, the way its face looks (0 along -z), its size. */
    public record Body(String id, String word, String clip, long since, double x, double y, double z, double yaw, double size) { }

    /** Something to be heard now: its role, what of it, how much higher or lower than it is. */
    public record Sound(String role, String key, double pitch) { }

    /** Where he is and looks: his feet, his eyes, yaw (0 along -z) and pitch (up is more). */
    public record He(double[] feet, double[] eye, double yaw, double pitch) { }

    /** What has just become of a thing: taken and on its way to whom it is for (arrives: it is there), and which. */
    public record News(Offer.Prize prize, boolean arrives) { }

    private static final Coffer LOOKS = Coffer.defaults();

    /** One thing over the chest. */
    private static final class Hung {
        final Offer.Prize p;
        final Coffer.Thing look;
        final double[] foot;
        final double high, size;
        final int nth;
        final long from;
        double near;
        /** When it was taken, or sank back; 0: it hangs there. */
        long went;
        boolean taken, told, risen;
        double[] left;
        /** The way its face looks. */
        double face;

        Hung(Offer.Prize p, Coffer.Thing look, double[] foot, int nth, long from) {
            this.p = p;
            this.look = look;
            this.foot = foot;
            this.nth = nth;
            this.from = from;
            high = Coffer.high(look);
            size = Coffer.size(look);
        }
    }

    public final String box;
    private final Coffer.Box looks;
    /** How large the chest stands there: at seven blocks it is still something. */
    static final double BIG = 1.22;
    private final boolean night;
    /** The middle of the chest's foot, and the way from it to him, of length 1. */
    private final double[] foot;
    private double hx, hz;
    private long stood, start = -1, shuts = -1;
    private boolean falls;
    private Coffer.Rhythm r;
    private Offer offer;
    private int stars;
    private String dearest;
    private final List<Hung> hung = new ArrayList<>();
    private final List<Bit> bits = new ArrayList<>();
    private final List<Sound> due = new ArrayList<>();
    private final List<News> news = new ArrayList<>();
    private int means = -1;
    private long meansSince;
    private long last;
    /** What has been said once: the jolt, the lid, a star. */
    private final java.util.Set<String> once = new java.util.HashSet<>();
    private int gold, landed, coins, onHim = -1;
    private long onSince;
    private boolean wasNear;

    /** A chest of that name at a place, its front the way it is to look (yaw 0 along -z). */
    public Opening(String box, double[] foot, double yaw, boolean night) {
        this.box = box;
        this.looks = LOOKS.box(box);
        this.foot = foot.clone();
        this.night = night;
        hx = -Math.sin(yaw);
        hz = -Math.cos(yaw);
    }

    /** It is there from now on, shut. falls: it drops out of the light (a giant left it no room till now). */
    public void stands(long now, boolean falls) {
        stood = now;
        this.falls = falls;
        last = now;
        if (falls) say("chestFalls", box, 1);
    }

    /** The fight is won and he has his own eyes back: from now on the rhythm runs. What it pays has been paid; how it comes to him is only to be seen. */
    public void won(Offer o, He he, long now) {
        offer = o;
        stars = Math.max(0, Math.min(3, o.stars()));
        long from = falls ? Math.max(now, stood + FALLS) : now;
        start = from;
        r = Coffer.rhythm(box);
        double dx = he.feet()[0] - foot[0], dz = he.feet()[2] - foot[2], d = Math.hypot(dx, dz);
        if (d > 0.5) {
            hx = dx / d;
            hz = dz / d;
        }
        List<Offer.Prize> on = new ArrayList<>();
        for (Offer.Prize p : o.on()) if (LOOKS.thing(p.name()) != null) on.add(p);
        List<String> kinds = on.stream().map(p -> LOOKS.thing(p.name()).kind()).toList();
        dearest = Coffer.dearest(kinds);
        List<Integer> order = Coffer.order(kinds, on.stream().map(Offer.Prize::great).toList());
        for (int i = 0; i < order.size(); i++) {
            Offer.Prize p = on.get(order.get(i));
            boolean best = order.size() > 1 && i == order.size() / 2 || order.size() == 1;
            hung.add(new Hung(p, LOOKS.thing(p.name()), Coffer.place(i, order.size(), foot, hx, hz), i, from + (best ? r.best() : r.outer())));
        }
        Offer.Holds h = o.holds();
        gold = h.gold();
        bits.addAll(Bit.of(h, stars));
        coins = (int) bits.stream().filter(b -> b.piece().equals("Loot_Coin")).count();
    }

    /** So long a chest falls and settles, and its lid takes to fly up, ms (the lengths of its clips On and Opens). */
    static final int FALLS = 600, FLIES_UP = 733, SHUTS = 633;

    // ---- the gold and the stuff

    /**
     * One piece of what bursts out: it is thrown out of the chest, comes down beside it, springs once, lies a moment, and is drawn to him. start: after the lid flew up, ms.
     */
    public record Bit(String piece, int start, double angle, double out, double high, int nth) {
        static final int THROWN = 720, LIES = 110, DRAWN = 400, GONE = 230, GAP = 40;
        /** Coins at the least and at the most; so much gold is one of them. */
        static final int LEAST = 10, MOST = 30;

        public int lands() {
            return start + THROWN + LIES + DRAWN;
        }

        /** What a chest holds, piece by piece: coins, and between them, not after them, what is rarer: a loaf, a bottle, a die, the land's stuff; a star is a piece of that more. */
        static List<Bit> of(Offer.Holds h, int stars) {
            List<String> rest = new ArrayList<>();
            String stuff = h.stuff() == null ? null : LOOKS.stuff(h.stuff());
            for (int i = 0; stuff != null && i < Math.min(9, h.pieces() + stars); i++) rest.add(stuff);
            for (int i = 0; i < Math.min(3, h.food()); i++) rest.add("Loot_Bread");
            for (int i = 0; i < Math.min(3, h.potions()); i++) rest.add("Loot_Potion");
            for (int i = 0; i < Math.min(2, h.dice()); i++) rest.add("Loot_Die");
            if (h.find()) rest.add("Loot_Find");
            int coins = h.gold() <= 0 ? 0 : Math.max(LEAST, Math.min(MOST, (int) Math.round(h.gold() / 2.5)));
            List<String> all = new ArrayList<>();
            for (int i = 0; i < coins; i++) {
                all.add("Loot_Coin");
                if (i % 2 == 1 && !rest.isEmpty()) all.add(rest.removeFirst());
            }
            if (coins > 0) all.remove(all.lastIndexOf("Loot_Coin"));                  // the last piece is a coin: with it the number is whole
            all.addAll(rest);
            if (coins > 0) all.add("Loot_Coin");
            List<Bit> out = new ArrayList<>();
            for (int i = 0; i < all.size(); i++) {
                boolean coin = all.get(i).equals("Loot_Coin");
                out.add(new Bit(all.get(i), i * GAP, i * 2.39996, coin ? 0.95 + 0.75 * ((i * 7) % 5) / 4.0 : 1.25 + 0.35 * (i % 3) / 2.0, coin ? 1.5 + 0.8 * ((i * 3) % 4) / 3.0 : 2.2, i));
            }
            return out;
        }

        /** What flies after him who has left the rest: so many coins, straight out of the chest. */
        static List<Bit> after(int gold) {
            List<Bit> out = new ArrayList<>();
            for (int i = 0; i < Math.min(MOST, gold); i++) out.add(new Bit("Loot_Coin", i * 55, i * 2.39996, 0.25, 1.1 + 0.2 * (i % 3), i));
            return out;
        }

        /** Where it is so long after the lid flew up; from: the chest's mouth; floor: how high the ground is; to: his chest, as he goes. Null before it comes and after it has been. */
        double[] at(long age, double[] from, double floor, double[] to) {
            long t = age - start;
            if (t < 0 || t >= THROWN + LIES + DRAWN + GONE) return null;
            double p = Math.min(1, t / (double) THROWN), fall = 0.66, x = from[0] + Math.cos(angle) * out * Math.min(1, p / 0.92), z = from[2] + Math.sin(angle) * out * Math.min(1, p / 0.92), rest = floor + 0.17, y;
            if (p < fall) {                                                          // up and over, down to the ground
                double q = p / fall, a = from[1], b = rest;
                y = a + (b - a) * q + 4 * high * q * (1 - q);
            } else y = rest + 0.42 * Math.max(0, 4 * ((p - fall) / (1 - fall)) * (1 - (p - fall) / (1 - fall)));      // it springs once
            if (t <= THROWN + LIES) return new double[]{x, y, z};
            double q = Math.min(1, (t - THROWN - LIES) / (double) DRAWN), k = q * q * (1.6 - 0.6 * q), up = 0.35 * Math.sin(Math.PI * k);
            return new double[]{x + (to[0] - x) * k, y + (to[1] - y) * k + up, z + (to[2] - z) * k};
        }
    }

    /** How much of the gold is still on its way: the number he reads is so much behind the rules', and whole with the last coin. */
    public int airborne() {
        return start < 0 || coins == 0 ? 0 : gold - (int) Math.round(gold * landed / (double) coins);
    }

    // ---- what he does

    /** Whether it has been opened: from here on it is his. */
    public boolean opened(long now) {
        return start >= 0 && now >= start + r.opens();
    }

    /** Whether he may take one now. */
    public boolean may(long now) {
        return start >= 0 && shuts < 0 && now >= start + r.may() && hung.stream().anyMatch(h -> h.went == 0);
    }

    /** The thing he looks at or stands before, once he may take it; null: none. */
    public Offer.Prize meant(long now) {
        return means < 0 || !may(now) ? null : hung.get(means).p;
    }

    /** ... and since when, ms: its card comes with it. */
    public long meantSince() {
        return meansSince;
    }

    /** What still lies there, as he sees it from left to right. */
    public List<Offer.Prize> lies() {
        return hung.stream().filter(h -> h.went == 0).map(h -> h.p).toList();
    }

    /** He takes the one he means; null, or why not (and nothing has happened). */
    public String take(long now) {
        Offer.Prize p = meant(now);
        return p == null ? "nothing is meant" : take(p, now);
    }

    /** He takes this one. */
    public String take(Offer.Prize p, long now) {
        if (!may(now)) return "not yet";
        for (Hung h : hung) {
            if (h.p != p || h.went != 0) continue;
            int i = offer.on().indexOf(p);
            String why = i < 0 ? "it is gone" : offer.take(i);
            if (why != null) return why;
            h.went = now;
            h.taken = true;
            h.left = middle(h);
            means = -1;
            say("chestTaken", h.look.kind(), 1);
            news.add(new News(p, false));
            if (offer.take() <= 0 || hung.stream().allMatch(x -> x.went != 0)) shut(now + 260);
            return null;
        }
        return "it is gone";
    }

    /** He goes on without the rest: it is worth a little gold, which flies after him; how much. */
    public int leaves(long now) {
        if (start < 0 || shuts >= 0) return 0;
        int more = offer == null || hung.stream().allMatch(h -> h.went != 0) ? 0 : offer.leave();
        shut(now);
        if (more > 0) {
            long at = now + 120 - (start + r.opens());
            for (Bit b : Bit.after(more)) bits.add(new Bit(b.piece, (int) (at + b.start), b.angle, b.out, b.high, bits.size()));
        }
        return more;
    }

    private void shut(long now) {
        shuts = now;
        for (Hung h : hung) if (h.went == 0) h.went = now;
        means = -1;
    }

    // ---- the clock

    /** Everything that is to be seen at this instant. he: where he is and looks; hero: the chest of the hero in a seat (what is taken flies there); -1: his own. */
    public List<Body> tick(long now, He he, IntFunction<double[]> hero) {
        double dt = Math.max(0, Math.min(0.2, (now - last) / 1000.0));
        last = now;
        List<Body> out = new ArrayList<>();
        double face = Math.atan2(-hx, -hz);
        if (start < 0 || now < start) {
            long age = now - stood;
            boolean falling = falls && age < FALLS;
            out.add(new Body("chest", looks.word(), falling ? "On" : "Loop", falling ? stood : stood + (falls ? FALLS : 0), foot[0], foot[1], foot[2], face, BIG));
            return out;
        }
        long age = now - start;
        chest(out, now, age, face);
        stars(out, now, age, face);
        things(out, now, age, dt, he, hero);
        spill(out, now, age - r.opens(), he);
        goes(now, he);
        return out;
    }

    private void chest(List<Body> out, long now, long age, double face) {
        String clip = "Loop";
        long since = stood;
        if (age >= r.jolts()) {
            clip = "Jolt_" + Character.toUpperCase(dearest.charAt(0)) + dearest.substring(1);
            since = start + r.jolts();
            once("jolts", "chestJolts", box, 1);
        }
        if (age >= r.opens()) {
            clip = "Opens";
            since = start + r.opens();
            once("opens", "chestOpens", box, 1);
        }
        if (age >= r.opens() + FLIES_UP) {
            clip = "Open";
            since = start + r.opens() + FLIES_UP;
        }
        if (shuts >= 0 && now >= shuts) {
            if (now >= shuts + SINKS_FIRST) {
                clip = "Off";
                since = shuts + SINKS_FIRST;
                once("shuts", "chestShuts", box, 1);
            }
            if (now >= shuts + SINKS_FIRST + SHUTS) return;
        }
        out.add(new Body("chest", looks.word(), clip, since, foot[0], foot[1], foot[2], face, BIG));
    }

    /** What is left sinks back before the lid comes down. */
    private static final int SINKS_FIRST = Coffer.SINKS;
    /** How far apart the stars come, ms, and how large they stand on the lid. */
    private static final int STARS = 130;
    private static final double STAR = 0.85;

    private void stars(List<Body> out, long now, long age, double face) {
        for (int i = 0; i < stars; i++) {
            long from = 60 + (long) i * STARS;
            if (age < from || age >= r.opens() + 200) continue;
            once("star" + i, "chestStar", null, 1 + 0.12 * i);
            double k = i - (stars - 1) / 2.0, side = 0.52 * k, up = looks.lid() * BIG + 0.30 - 0.05 * k * k;
            boolean goes = age >= r.opens();
            double y = goes ? 1.9 * Math.min(1, (age - r.opens()) / 200.0) : 0;               // the lid throws them up; what they are worth is among what bursts out
            out.add(new Body("star" + i, "Chest_Star", goes ? "Off" : age < from + 400 ? "On" : "Loop", goes ? start + r.opens() : age < from + 400 ? start + from : start + from + 400,
                    foot[0] + hz * side + hx * 0.12, foot[1] + up + y, foot[2] - hx * side + hz * 0.12, face, STAR));
        }
    }

    private double[] middle(Hung h) {
        double k = h.near * Coffer.NEARER;
        return new double[]{h.foot[0] + hx * k, h.foot[1] + h.high, h.foot[2] + hz * k};
    }

    private double[] mouth() {
        return new double[]{foot[0], foot[1] + looks.lid() * BIG * 0.75, foot[2]};
    }

    private void things(List<Body> out, long now, long age, double dt, He he, IntFunction<double[]> hero) {
        List<double[]> at = new ArrayList<>();
        for (Hung h : hung) at.add(h.went == 0 && now >= h.from + Coffer.RISES ? middle(h) : null);
        int is = may(now) ? Coffer.means(he.eye(), he.yaw(), he.pitch(), at, means) : -1;
        if (is != means) {
            means = is;
            meansSince = now;
            if (is >= 0) say("chestMeans", hung.get(is).look.kind(), 1);
        }
        for (int i = 0; i < hung.size(); i++) {
            Hung h = hung.get(i);
            if (now < h.from) continue;
            if (!h.risen) {
                h.risen = true;
                say("chestRises", h.look.kind(), 1);
            }
            h.near += ((i == means ? 1 : 0) - h.near) * Math.min(1, dt * 11);
            // it hangs a little higher or lower than its light's foot: the light stays where it is
            String light = LOOKS.light(h.look.kind(), night);
            if (h.went == 0 || now < h.went + 267) {
                long since = h.went != 0 && now >= h.went ? h.went : now < h.from + 400 ? h.from : h.from + 400;
                out.add(new Body("light" + h.nth, light, h.went != 0 && now >= h.went ? "Off" : now < h.from + 400 ? "On" : "Loop", since, h.foot[0], h.foot[1], h.foot[2], Math.atan2(-hx, -hz), 1));
            }
            double[] p = middle(h);
            double size = h.size * (1 + (Coffer.LARGER - 1) * h.near), rises = Math.min(1, (now - h.from) / (double) Coffer.RISES);
            String clip = now < h.from + 667 ? "On" : "Loop";
            long since = now < h.from + 667 ? h.from : h.from + 667;
            if (rises < 1) {
                p = Coffer.flight(mouth(), p, rises, 0.35);
                size *= 0.25 + 0.75 * rises;
            }
            if (h.went != 0 && now >= h.went) {
                if (h.taken) {
                    double q = (now - h.went) / (double) Coffer.GOES;
                    if (q >= 1) {
                        if (!h.told) {
                            h.told = true;
                            say("chestThere", h.look.kind(), 1);
                            news.add(new News(h.p, true));
                        }
                        continue;
                    }
                    double[] to = hero.apply(h.p.seat());
                    p = Coffer.flight(h.left, to, q * q * (3 - 2 * q), 0.8);
                    size = h.size * (Coffer.LARGER + (0.40 - Coffer.LARGER) * q);
                    clip = "Fires";
                    since = h.went;
                } else {
                    double q = (now - h.went) / (double) Coffer.SINKS;
                    if (q >= 1) continue;
                    p = Coffer.flight(middle(h), mouth(), q, 0.25);
                    size = h.size * (1 - 0.8 * q);
                    clip = "Off";
                    since = h.went;
                }
            }
            // its face is his, wherever he stands
            double dx = he.feet()[0] - p[0], dz = he.feet()[2] - p[2];
            if (h.went == 0 && Math.hypot(dx, dz) > 0.4) h.face = Math.atan2(-dx, -dz);
            out.add(new Body("thing" + h.nth, h.look.word(h.p.great()), clip, since, p[0], p[1], p[2], h.face, size));
        }
        // he stands on the ring of one: that is taking it, too
        int on = -1;
        for (int i = 0; i < hung.size() && may(now); i++) {
            Hung h = hung.get(i);
            if (h.went == 0 && Math.hypot(he.feet()[0] - h.foot[0], he.feet()[2] - h.foot[2]) < ON_RING) on = i;
        }
        if (on != onHim) {
            onHim = on;
            onSince = now;
        }
        if (on >= 0 && now - onSince >= STANDS) {
            onHim = -1;
            take(hung.get(on).p, now);
        }
    }

    /** So near its middle he stands on a thing's ring, blocks, and so long he stays there to take it, ms: whoever runs through between two of them takes nothing. */
    private static final double ON_RING = 0.62;
    private static final int STANDS = 420;

    /** What comes to him goes to his belt, a little before him: so near his eyes a loaf would hide the chest. How large it is as it is there. */
    private static final double AHEAD = 0.5, BELT = 0.8, SMALL = 0.3, STUFF = 0.8;

    private void spill(List<Body> out, long now, long age, He he) {
        double[] to = {he.feet()[0] - Math.sin(he.yaw()) * AHEAD, he.feet()[1] + BELT, he.feet()[2] - Math.cos(he.yaw()) * AHEAD};
        int coin = 0;
        for (Bit b : bits) {
            boolean is = b.piece.equals("Loot_Coin");
            if (is) coin++;
            if (age >= b.lands() && once.add("bit" + b.nth)) {
                if (is) {
                    landed++;
                    // each a little higher than the one before, the last an octave above the first as the number stands
                    double p = coin >= coins && coin > 1 ? 2 : 1 + 0.5 * (coin - 1) / Math.max(1.0, coins - 1);
                    due.add(new Sound("chestCoin", null, p));
                } else due.add(new Sound("spoils", b.piece, 1));
            }
            double[] p = b.at(age, mouth(), foot[1], to);
            if (p == null) continue;
            boolean there = age >= b.lands();
            double size = (is ? 1 : STUFF) * (1 - (1 - SMALL) * Math.max(0, Math.min(1, (age - b.start - Bit.THROWN - Bit.LIES) / (double) Bit.DRAWN)));
            out.add(new Body("bit" + b.nth, b.piece, there ? "Off" : "Loop", there ? start + r.opens() + b.lands() : start + r.opens() + b.start, p[0], p[1], p[2], b.nth * 0.7, size));
        }
    }

    /** He has gone on: farther from the chest than {@link Coffer#LEFT} after he was near it, or that much farther than he was when it opened. */
    private void goes(long now, He he) {
        if (shuts >= 0 || !opened(now)) return;
        double d = Math.hypot(he.feet()[0] - foot[0], he.feet()[2] - foot[2]);
        wasNear |= d < 8;
        if (d > (wasNear ? Coffer.LEFT : Coffer.LEFT + 6)) leaves(now);
    }

    /** All of it is over: nothing of it stands any more. */
    public boolean over(long now) {
        if (start < 0 || shuts < 0 || now < shuts + SINKS_FIRST + SHUTS) return false;
        for (Hung h : hung) if (h.taken && !h.told) return false;
        long age = now - start - r.opens();
        return bits.stream().allMatch(b -> age >= b.lands() + Bit.GONE);
    }

    private void once(String what, String role, String key, double pitch) {
        if (once.add(what)) say(role, key, pitch);
    }

    private void say(String role, String key, double pitch) {
        due.add(new Sound(role, key, pitch));
    }

    /** What is to be heard since the last call. */
    public List<Sound> heard() {
        List<Sound> out = List.copyOf(due);
        due.clear();
        return out;
    }

    /** What has become of the things since the last call. */
    public List<News> news() {
        List<News> out = List.copyOf(news);
        news.clear();
        return out;
    }
}
