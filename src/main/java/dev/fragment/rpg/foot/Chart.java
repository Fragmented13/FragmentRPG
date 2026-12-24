package dev.fragment.rpg.foot;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Journey;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * The journey as a map has it, written down as it is walked: what stood at each stop of the three lands and what became of it, the ways of a
 * fork that were not taken, what is in sight. It holds what the player has been told and nothing more: a stop nobody has spoken of is
 * "unknown"; only the three fires and the land's end stand on every sheet, for every land has them. Plain, no Hytale in it; world.MapHud draws it.
 *
 * <p>A sheet has fourteen places, as a land has clearings ({@link Stops}): the gate (0), three stops and a fire three times over, the end (13).
 */
public final class Chart {
    /** What became of a stop: a fight won, a place that gave something, passed by with nothing; LOST: it went badly, or they fell there. */
    public enum Fate { WON, FOUND, PAST, LOST }

    /** So much of one thing the stop brought: gold, potions, redraws, food or health. */
    public record Got(String good, int n) { }

    /**
     * One place of a sheet. piece: what stands there, by the name of its picture ({@link Next#picture}); null for nothing. fate: null while it lies ahead (LOST there:
     * the band fell at it, and has to come by again). got: what it brought, two things at the most. others: what the ways of its fork led to that were not taken,
     * or, while the band stands before them, all of them.
     */
    public record Place(String piece, Fate fate, List<Got> got, List<String> others) { }

    /** A land's sheet: its places from 1 to 13 at their numbers less one; to: the place in hand, walked to or stood at; day: 1 to 4, at a fire the day behind it. split: the band stands before a fork's ways, and signs is what they are called, as others has their pictures. */
    public record Sheet(int land, List<Place> places, int to, int day, boolean split, List<String> signs) { }

    public static final int PLACES = Stops.WHOLE, END = PLACES - 1;
    public static final String UNKNOWN = "unknown", NIGHT = "night", BOSS = "boss";
    /** What a stop's gains are shown in, the dearest first. */
    private static final String[] GOODS = {"potions", "redraws", "gold", "food", "health"};

    private static final class Entry {
        String piece;
        Fate fate;
        final int[] got = new int[GOODS.length];
        final List<String> ways = new ArrayList<>();
        /** The band has gone into one of the ways. */
        boolean taken, badly;

        void clear() {
            piece = null;
            fate = null;
            java.util.Arrays.fill(got, 0);
            ways.clear();
            taken = badly = false;
        }
    }

    private final Entry[][] lands = new Entry[3][Stops.LAND];
    /** The stop in hand as it was last seen, counted through all lands, and where the band last fell (-1: nowhere since it was passed). */
    private int seen = -1, fell = -1;
    /** How many fights they could still lose when it was last seen (-1: not seen): one fewer now, and they have fallen since, though it were at the first stop after their fire. */
    private int left = -1;
    /** It was last seen at a fire. */
    private boolean dark;

    private static boolean night(Journey j) {
        return j.step() == Journey.Step.NIGHT || j.step() == Journey.Step.PICK && j.after() == Journey.Step.NIGHT;
    }

    public Chart() {
        for (Entry[] l : lands) for (int i = 0; i < l.length; i++) l[i] = new Entry();
    }

    private Entry at(int stop) {
        return lands[Math.min(lands.length - 1, stop / Stops.LAND)][stop % Stops.LAND];
    }

    /** The place of a land's stop i (0 to 9), and of its night n (0 to 2). */
    public static int place(int stop) {
        return Stops.stop(stop, PLACES);
    }

    public static int fire(int night) {
        return Stops.night((night + 1) * Stops.DAY, PLACES);
    }

    /** The journey is at a step: what is in hand is written down, what lies behind is closed. */
    public void sees(Journey j) {
        int now = j.where().passed(), all = j.where().stops();
        boolean lost = seen >= 0 && (now < seen || left >= 0 && j.lossesLeft() < left);
        left = j.lossesLeft();
        if (seen >= 0 && now > seen) for (int i = seen; i < Math.min(now, all); i++) close(at(i));
        if (lost || seen < 0) {                                         // they fell and are back at their fire, or the sheet was begun in the middle of a journey
            if (seen >= 0) fell = seen;
            for (int i = now; i < all; i++) at(i).clear();
        }
        if (fell >= 0 && now > fell) fell = -1;
        seen = now;
        dark = night(j);
        if (now >= all) return;
        Entry e = at(now);
        switch (j.step()) {
            case WALK -> {
                Journey.Ahead a = j.ahead();
                e.piece = a.hidden() ? "quiet" : Next.picture(a.kind(), a.id());
                if (!e.ways.isEmpty()) e.taken = true;
            }
            case FORK -> {
                e.piece = Next.picture(Journey.Kind.FORK, null);
                e.ways.clear();
                for (Journey.Way w : j.fork().ways()) e.ways.add(Next.picture(w.kind(), w.id()));
            }
            case FIGHT -> {
                if (j.meeting().kind().pack()) e.piece = Next.picture(j.meeting().kind(), null);        // (whoever lay in wait has shown himself)
            }
            case PLACE -> {
                if (e.piece == null) e.piece = Next.picture(kind(j.place().id()), j.place().id());
            }
            default -> { }
        }
    }

    private static Journey.Kind kind(String place) {
        return place.equals("trader") ? Journey.Kind.TRADER : place.equals("shrine") ? Journey.Kind.SHRINE : Journey.Kind.PLACE;
    }

    /** What a call of the journey did is put down to the stop it was made at. */
    public void told(Journey j, Journey.Told t) {
        if (seen < 0 || seen >= j.where().stops()) return;
        Entry e = at(seen);
        boolean here = j.where().passed() == seen;
        if (here ? dark || night(j) : j.where().passed() < seen) return;        // (what a fire sells or costs is not the next stop's; what a lost fight took back is no loss of its own)
        for (Journey.Change c : t.changes()) {
            int by = c.to() - c.from();
            switch (c.what()) {
                case POTIONS -> e.got[0] += by;
                case REDRAWS -> e.got[1] += by;
                case GOLD -> e.got[2] += by;
                case FOOD -> e.got[3] += by;
                case HEALTH -> e.got[4] += here && by > 0 ? by : 0;     // (at dusk everyone mends: that is the fire's doing)
                default -> { }
            }
        }
        if (t.die() != null && ("miss".equals(t.die().degree()) || "heard".equals(t.die().degree()))) e.badly = true;
        else if (t.die() != null) e.badly = false;
    }

    private static void close(Entry e) {
        if (e.fate != null || e.piece == null) return;
        boolean any = false;
        for (int i = 0; i < e.got.length; i++) any |= e.got[i] > 0;
        e.fate = pack(e.piece) ? Fate.WON : any ? Fate.FOUND : e.badly ? Fate.LOST : Fate.PAST;
    }

    /** Whether this picture stands for enemies. */
    public static boolean pack(String piece) {
        return piece.equals("fight") || piece.equals("elite") || piece.equals("mini") || piece.equals(BOSS) || piece.equals("quiet");
    }

    /** The sheet of the land in hand, as far as it is known. */
    public Sheet sheet(Journey j) {
        int now = Math.min(j.where().passed(), j.where().stops() - 1), land = now / Stops.LAND, i = now % Stops.LAND;
        boolean night = night(j);
        List<Place> out = new ArrayList<>(Collections.nCopies(END, null));
        for (int s = 0; s < Stops.LAND; s++) {
            Entry e = lands[land][s];
            boolean behind = s < i || j.where().passed() >= j.where().stops();
            String piece = e.piece != null ? e.piece : behind ? null : s == Stops.LAND - 1 ? BOSS : UNKNOWN;
            List<String> others = new ArrayList<>(e.ways);
            if (e.taken || behind) others.remove(piece);
            Fate f = behind ? e.fate == null ? Fate.PAST : e.fate : fell == land * Stops.LAND + s ? Fate.LOST : null;
            out.set(place(s) - 1, new Place(piece, f, behind ? got(e) : List.of(), List.copyOf(others)));
        }
        for (int n = 0; n < 3; n++) out.set(fire(n) - 1, new Place(NIGHT, i >= (n + 1) * Stops.DAY && !(night && i == (n + 1) * Stops.DAY) ? Fate.WON : null, List.of(), List.of()));
        boolean split = j.step() == Journey.Step.FORK;
        return new Sheet(land + 1, List.copyOf(out), night ? place(i) - 1 : place(i), night ? j.where().day() - 1 : j.where().day(), split, split ? j.fork().ways().stream().map(Journey.Way::sign).toList() : List.of());
    }

    /** What lies behind the band on a sheet, in a line for the server's log. */
    public static String behind(Sheet s) {
        StringBuilder b = new StringBuilder();
        for (Place p : s.places()) {
            if (p.fate() == null || p.piece() == null || p.piece().equals(NIGHT)) continue;
            b.append(b.isEmpty() ? "" : ", ").append(p.piece()).append(' ').append(p.fate().name().toLowerCase(java.util.Locale.ROOT));
            for (Got g : p.got()) b.append(" +").append(g.n()).append(' ').append(g.good());
        }
        return b.isEmpty() ? "nothing yet" : b.toString();
    }

    private static List<Got> got(Entry e) {
        List<Got> out = new ArrayList<>();
        for (int i = 0; i < GOODS.length && out.size() < 2; i++) if (e.got[i] > 0) out.add(new Got(GOODS[i], e.got[i]));
        return List.copyOf(out);
    }

    /** One line under the sheet: what comes next, and how far it is to the fire. */
    public static String line(Journey j) {
        int i = j.where().passed() % Stops.LAND, left = Stops.DAY - 1 - i % Stops.DAY;
        return switch (j.step()) {
            case WALK -> {
                Journey.Ahead a = j.ahead();
                String next = a.kind() == Journey.Kind.BOSS ? "The end of this land: " + a.name() + "." : a.hidden() ? "Next: nobody knows. The road is too quiet."
                        : a.kind().pack() ? "Next: " + lower(a.kind() == Journey.Kind.MINI ? a.name() : a.look()) + "." : "Next: " + Next.in(a.name()) + ".";
                yield i == Stops.LAND - 1 ? next : next + " " + until(left);
            }
            case FORK -> "The road splits here. Walk into the way you choose.";
            case NIGHT, PICK -> j.where().day() >= 4 ? "At dawn you fight the boss." : "Your fire. At dawn the road goes on.";
            default -> i == Stops.LAND - 1 ? "The end of this land." : "Here. " + until(left);
        };
    }

    private static String until(int left) {
        return left <= 0 ? "Then your fire." : left == 1 ? "One more stop, then your fire." : "Two more stops, then your fire.";
    }

    private static String lower(String s) {
        return Next.in(s.startsWith("It has seen") ? "a strong enemy" : s);
    }

    // ------------------------------------------------------------------------------------------------- kept with the journey

    public JsonObject toJson() {
        JsonObject o = new JsonObject();
        o.addProperty("seen", seen);
        o.addProperty("fell", fell);
        o.addProperty("left", left);
        JsonArray all = new JsonArray();
        for (Entry[] l : lands) for (Entry e : l) {
            JsonObject x = new JsonObject();
            if (e.piece != null) {
                x.addProperty("piece", e.piece);
                if (e.fate != null) x.addProperty("fate", e.fate.name());
                JsonArray g = new JsonArray(), w = new JsonArray();
                for (int n : e.got) g.add(n);
                for (String s : e.ways) w.add(s);
                x.add("got", g);
                if (!w.isEmpty()) x.add("ways", w);
                if (e.taken) x.addProperty("taken", true);
                if (e.badly) x.addProperty("badly", true);
            }
            all.add(x);
        }
        o.add("stops", all);
        return o;
    }

    /** What was kept; an empty one where nothing was, or where it cannot be read: a map is no reason to lose a journey. */
    public static Chart of(JsonObject o) {
        Chart c = new Chart();
        if (o == null) return c;
        try {
            JsonArray all = o.getAsJsonArray("stops");
            for (int i = 0; i < all.size() && i < 3 * Stops.LAND; i++) {
                JsonObject x = all.get(i).getAsJsonObject();
                if (!x.has("piece")) continue;
                Entry e = c.at(i);
                e.piece = x.get("piece").getAsString();
                if (x.has("fate")) e.fate = Fate.valueOf(x.get("fate").getAsString());
                JsonArray g = x.getAsJsonArray("got");
                for (int k = 0; k < g.size() && k < e.got.length; k++) e.got[k] = g.get(k).getAsInt();
                if (x.has("ways")) for (JsonElement w : x.getAsJsonArray("ways")) e.ways.add(w.getAsString());
                e.taken = x.has("taken");
                e.badly = x.has("badly");
            }
            c.seen = o.get("seen").getAsInt();
            c.fell = o.get("fell").getAsInt();
            c.left = o.has("left") ? o.get("left").getAsInt() : -1;
            return c;
        } catch (RuntimeException e) {
            return new Chart();
        }
    }
}
