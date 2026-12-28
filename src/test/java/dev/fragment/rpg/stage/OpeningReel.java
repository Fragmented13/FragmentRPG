package dev.fragment.rpg.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;

import java.io.IOException;
import java.io.PrintWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * The moment after a won fight written down, sixty pictures a second, for a film of it (the swarm's film_chest.py): {@code OpeningReel out.jsonl wood|iron|gold [stars] [take: the seconds after the lid
 * at which he takes, comma by comma; "leave": he walks on] [night]}. He stands seven blocks before the chest, goes nearer, looks from one thing to the next, and takes. A test-side main; game code never calls it.
 */
public final class OpeningReel {
    private OpeningReel() { }

    /** An offer that only remembers what was taken. */
    static final class Laid implements Offer {
        final String box;
        final int stars;
        final Holds holds;
        final List<Prize> on;
        final List<Prize> taken = new ArrayList<>();
        int take, left;

        Laid(String box, int take, int stars, Holds holds, Prize... on) {
            this.box = box;
            this.take = take;
            this.stars = stars;
            this.holds = holds;
            this.on = new ArrayList<>(List.of(on));
        }

        @Override
        public String box() {
            return box;
        }

        @Override
        public int take() {
            return take;
        }

        @Override
        public int stars() {
            return stars;
        }

        @Override
        public Holds holds() {
            return holds;
        }

        @Override
        public List<Prize> on() {
            return List.copyOf(on);
        }

        @Override
        public String take(int i) {
            taken.add(on.remove(i));
            take--;
            return null;
        }

        @Override
        public int leave() {
            left++;
            return 10 * Math.min(take, on.size());
        }
    }

    static Laid laid(String box, int stars) {
        return switch (box) {
            case "gold" -> new Laid(box, 1, stars, new Offer.Holds(60, 3, 0, 0, false, "stone", 6),
                    new Offer.Prize("Golem's Heart", false, -1, null, false, "Their front row starts burning."), new Offer.Prize("Chief's Horn", false, -1, null, false, "Their front row starts staggered."),
                    new Offer.Prize("Void Eye", false, -1, null, false, "You see what they will roll."));
            case "iron" -> new Laid(box, 2, stars, new Offer.Holds(40, 1, 0, 1, false, "crystal", 3),
                    new Offer.Prize("Ember Ring", false, 1, null, false, "Your crits burn: 9 a turn."), new Offer.Prize("Twin Daggers", true, 0, "Twin Daggers", false, "Strike stabs three times, 14 each."),
                    new Offer.Prize("Grey Cloak", false, 2, "Lucky Coin", false, "Nobody aims at you until you attack."));
            default -> new Laid(box, 1, stars, new Offer.Holds(25, 1, 0, 0, false, "timber", 2),
                    new Offer.Prize("Red Bottle", false, -1, null, false, "Heals 60."), new Offer.Prize("Rice Bowl", false, 3, null, false, "12 more mana when you Guard."),
                    new Offer.Prize("Battleaxe", false, 0, null, false, "Strike also hits the one beside."));
        };
    }

    private static double ease(double a, double b, double t) {
        double k = Math.max(0, Math.min(1, (t - a) / (b - a)));
        return k * k * (3 - 2 * k);
    }

    public static void main(String[] a) throws IOException {
        String box = a.length > 1 ? a[1] : "wood";
        int stars = a.length > 2 ? Integer.parseInt(a[2]) : 2;
        String takes = a.length > 3 ? a[3] : "3.0";
        boolean night = a.length > 4 && a[4].equals("night");
        Laid laid = laid(box, stars);
        double[] foot = {0, 0, 0};
        Opening o = new Opening(box, foot, Math.PI, night);                               // its front toward +z, where he stands
        List<Double> when = new ArrayList<>();
        if (!takes.equals("leave")) for (String s : takes.split(",")) when.add(Double.parseDouble(s));
        Coffer.Rhythm r = Coffer.rhythm(box);
        o.stands(0, false);
        long won = 600, lid = won + r.opens();
        double[][] heroes = {{-2.3, 1.1, 8.3}, {2.2, 1.1, 8.6}, {-3.6, 1.1, 9.8}, {0, 0, 0}};
        Offer.Prize shown = null;
        try (PrintWriter w = new PrintWriter(Files.newBufferedWriter(Path.of(a[0])))) {
            double yaw = 0;
            for (int f = 0; ; f++) {
                long t = Math.round(f * 1000 / 60.0);
                double s = (t - lid) / 1000.0;
                // he goes three blocks nearer once it is open, or walks on past it
                double z = takes.equals("leave") ? 6.4 - 1.6 * ease(0.3, 1.6, s) - 20 * Math.max(0, s - 2.6) * 0.27 : 6.4 - 2.1 * ease(0.35, 1.7, s), x = takes.equals("leave") ? 2.6 * ease(2.2, 3.4, s) : 0;
                double[] feet = {x, 0, z}, eye = {x, 1.6, z};
                // ... and looks at the left one, the right one, the best one
                double[] look = {-1.5, 0, 1.6}, right = {1.5, 0, 1.6}, mid = {0, 0, 1.4};
                double to = Math.atan2(-(mid[0] - eye[0]), -(mid[2] - eye[2]));
                double l = Math.atan2(-(look[0] - eye[0]), -(look[2] - eye[2])), rr = Math.atan2(-(right[0] - eye[0]), -(right[2] - eye[2]));
                if (takes.equals("leave")) yaw = 0;
                else yaw = to + (l - to) * (ease(0.9, 1.25, s) - ease(1.55, 1.95, s)) + (rr - to) * (ease(1.55, 1.95, s) - ease(2.4, 2.75, s));
                Opening.He he = new Opening.He(feet, eye, yaw, -0.06);
                if (f > 0 && t >= won && t - Math.round((f - 1) * 1000 / 60.0) > t - won) o.won(laid, he, won);
                heroes[3] = new double[]{x, 1.1, z};
                if (!when.isEmpty() && s >= when.getFirst()) {
                    when.removeFirst();
                    Offer.Prize p = o.meant(t) != null ? o.meant(t) : o.lies().isEmpty() ? null : o.lies().getFirst();
                    if (p != null) o.take(p, t);
                }
                List<Opening.Body> all = o.tick(t, he, seat -> seat < 0 ? heroes[3] : heroes[seat]);
                JsonObject row = new JsonObject();
                row.addProperty("t", t);
                row.add("eye", nums(eye));
                row.addProperty("yaw", yaw);
                row.addProperty("s", Math.round(s * 1000) / 1000.0);
                JsonArray b = new JsonArray();
                for (Opening.Body x2 : all) {
                    JsonObject y = new JsonObject();
                    y.addProperty("id", x2.id());
                    y.addProperty("model", Pieces.defaults().look(x2.word()).model());
                    y.addProperty("clip", x2.clip());
                    y.addProperty("ms", t - x2.since());
                    y.add("at", nums(new double[]{x2.x(), x2.y(), x2.z()}));
                    y.addProperty("yaw", Math.round(x2.yaw() * 1e4) / 1e4);
                    y.addProperty("size", Math.round(x2.size() * 1e3) / 1e3);
                    b.add(y);
                }
                row.add("bodies", b);
                JsonArray h = new JsonArray();
                for (Opening.Sound x2 : o.heard()) h.add(x2.role() + (x2.key() == null ? "" : ":" + x2.key()) + String.format(Locale.ROOT, "@%.2f", x2.pitch()));
                if (!h.isEmpty()) row.add("heard", h);
                Offer.Prize m = o.meant(t);
                if (m != null) {
                    row.addProperty("meant", m.called());
                    row.addProperty("say", m.say());
                    row.addProperty("seat", m.seat());
                    if (m.old() != null) row.addProperty("old", m.old());
                    row.addProperty("kit", Coffer.defaults().thing(m.name()).kit(m.great()));
                }
                row.addProperty("gold", 118 + (t < won ? 0 : laid.holds.gold() - o.airborne()) + 10 * laid.left);
                w.println(row);
                if (m != shown) shown = m;
                if (o.over(t) || t > 12000) break;
            }
        }
        System.out.println(a[0] + ": taken " + laid.taken.stream().map(Offer.Prize::called).toList() + ", left " + laid.left);
    }

    private static JsonArray nums(double[] v) {
        JsonArray a = new JsonArray();
        for (double x : v) a.add(Math.round(x * 1e4) / 1e4);
        return a;
    }
}
