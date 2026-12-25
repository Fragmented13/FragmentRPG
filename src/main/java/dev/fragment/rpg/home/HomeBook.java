package dev.fragment.rpg.home;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.Collection;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/**
 * What a player's home is built from: every run that came home, won or lost, in order. The place itself is never saved; it
 * is put up again from this. A lost run brings the next stage one step nearer, a won one two.
 */
public final class HomeBook {
    public static final int LOST = 1, WON = 2;

    /**
     * One run as the path remembers it: won or not, walked with a burden or not, whose thing was brought home ("" for nobody's), who
     * walked, how many stops they came, and the run's own number, by which it is laid down once and no more.
     */
    public record Walked(boolean won, boolean burden, String brought, List<String> band, int stops, long run) {
        public Walked(boolean won, boolean burden, String brought) {
            this(won, burden, brought, List.of(), 0, 0);
        }

        public int steps() {
            return won ? WON : LOST;
        }
    }

    private final List<Walked> runs = new ArrayList<>();
    /** The runs whose homecoming was shown already: what came after is put up in front of the player. */
    private int seen;
    /** Whose homecoming at the shelf was listened to. */
    private final Set<String> heard = new LinkedHashSet<>();
    /** Who was asked along on the next journey. */
    private final Set<String> asked = new LinkedHashSet<>();
    /** What the base is worth: stores, places, deeds, the pack of last time. */
    private BaseBook base = new BaseBook();

    public BaseBook base() {
        return base;
    }

    /** What has come in on the water so far, told to the base: the ship and the lighthouse can be raised once they are there. */
    public HomeBook moors(HomePlan plan) {
        base.moored(plan.stages().stream().filter(s -> s.steps() <= steps()).map(HomePlan.Stage::key).toList());
        return this;
    }

    public List<Walked> runs() {
        return List.copyOf(runs);
    }

    /** Lays a run down. False if it lies there already. */
    public boolean add(Walked w) {
        if (w.run != 0) for (Walked o : runs) if (o.run == w.run) return false;
        runs.add(w);
        return true;
    }

    public int won() {
        int n = 0;
        for (Walked w : runs) if (w.won) n++;
        return n;
    }

    /** Who walked last, or nobody. */
    public List<String> band() {
        return runs.isEmpty() ? List.of() : runs.getLast().band;
    }

    /** Whose thing a won run brings: of those who walked the first whose place on the shelf is empty, else the first of all; "" when the shelf is full. */
    public String brings(List<String> band, List<String> all) {
        List<String> there = brought();
        for (String n : band) if (all.contains(n) && !there.contains(n)) return n;
        for (String n : all) if (!there.contains(n)) return n;
        return "";
    }

    public int steps() {
        return steps(runs.size());
    }

    /** The steps after the first so many runs. */
    public int steps(int first) {
        int n = 0;
        for (int i = 0; i < Math.min(first, runs.size()); i++) n += runs.get(i).steps();
        return n;
    }

    public int seen() {
        return Math.min(seen, runs.size());
    }

    public void seeAll() {
        seen = runs.size();
    }

    /** Whose thing came home last and was not talked about yet: null when there is nobody. */
    public String waits() {
        String who = null;
        for (String n : brought()) if (!heard.contains(n)) who = n;
        return who;
    }

    public void hears(String who) {
        heard.add(who);
    }

    public List<String> asked() {
        return List.copyOf(asked);
    }

    /** Somebody comes along on the next journey, in the place of whoever else was asked for the same seat; or not after all. */
    public void ask(String who, boolean comes, Collection<String> sameSeat) {
        asked.removeAll(sameSeat);
        asked.remove(who);
        if (comes) asked.add(who);
    }

    /** What stands on the shelf, in the order it came. */
    public List<String> brought() {
        List<String> out = new ArrayList<>();
        for (Walked w : runs) if (!w.brought.isEmpty() && !out.contains(w.brought)) out.add(w.brought);
        return out;
    }

    public JsonObject write() {
        JsonObject o = new JsonObject();
        o.addProperty("version", 1);
        o.addProperty("seen", seen());
        JsonArray a = new JsonArray();
        for (Walked w : runs) {
            JsonObject r = new JsonObject();
            r.addProperty("won", w.won);
            if (w.burden) r.addProperty("burden", true);
            if (!w.brought.isEmpty()) r.addProperty("brought", w.brought);
            if (!w.band.isEmpty()) r.addProperty("band", String.join(" ", w.band));
            if (w.stops > 0) r.addProperty("stops", w.stops);
            if (w.run != 0) r.addProperty("run", w.run);
            a.add(r);
        }
        o.add("runs", a);
        if (!heard.isEmpty()) o.addProperty("heard", String.join(" ", heard));
        if (!asked.isEmpty()) o.addProperty("asked", String.join(" ", asked));
        o.add("base", base.write());
        return o;
    }

    public static HomeBook read(JsonObject o) {
        HomeBook b = new HomeBook();
        if (o.has("runs")) for (JsonElement e : o.getAsJsonArray("runs")) {
            JsonObject r = e.getAsJsonObject();
            b.runs.add(new Walked(r.has("won") && r.get("won").getAsBoolean(), r.has("burden") && r.get("burden").getAsBoolean(), r.has("brought") ? r.get("brought").getAsString() : "",
                    r.has("band") ? List.of(r.get("band").getAsString().split(" ")) : List.of(), r.has("stops") ? r.get("stops").getAsInt() : 0, r.has("run") ? r.get("run").getAsLong() : 0));
        }
        b.seen = o.has("seen") ? o.get("seen").getAsInt() : 0;
        if (o.has("heard")) b.heard.addAll(List.of(o.get("heard").getAsString().split(" ")));
        if (o.has("asked")) b.asked.addAll(List.of(o.get("asked").getAsString().split(" ")));
        if (o.has("base")) b.base = BaseBook.read(o.getAsJsonObject("base"));
        return b;
    }
}
