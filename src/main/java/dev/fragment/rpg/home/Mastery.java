package dev.fragment.rpg.home;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.growth.Picks;
import dev.fragment.rpg.rules.points.Attribute;
import dev.fragment.rpg.rules.points.Placed;
import dev.fragment.rpg.rules.points.Points;

import java.util.ArrayList;
import java.util.Collection;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * What the heroes keep between journeys: each one who walked along gathers experience by how far the band came ({@link #comes}, once a homecoming), and
 * every level of it, ten at the most, is one attribute point that hero begins the next journey with ({@link #setsOff}). The points are placed at home,
 * and taken back and placed anew there as often as one likes, for nothing. Heroes are named by their class; the numbers are {@link Points#mastery()}.
 *
 * <p>Plain rules with no game in them, kept in the player's {@link dev.fragment.rpg.stage.Profile}. Whoever changes something here writes the profile.
 */
public final class Mastery {
    /** What one homecoming brought a hero: its experience before and after, the points it has now, and how many of those are new. */
    public record Gain(String hero, int was, int is, int points, int more) { }

    private static final class Hero {
        int experience;
        Placed placed = new Placed();
    }

    private final Map<String, Hero> heroes = new TreeMap<>();
    /** The last homecoming that was counted: a journey's number and its land. */
    private long run;
    private int land;

    // ================================================================================= what a hero has

    /** All the experience this hero has gathered. */
    public int experience(String hero) {
        Hero h = heroes.get(hero);
        return h == null ? 0 : h.experience;
    }

    /** The points it begins a journey with, placed or not: its level, 0 to ten. */
    public int points(String hero) {
        return level(experience(hero));
    }

    private static int level(int experience) {
        int n = 0;
        for (int x : Points.defaults().mastery().levels()) if (experience >= x) n++;
        return n;
    }

    /** How many of them wait to be placed: over whoever has one stands the gold arrow. */
    public int left(String hero) {
        return points(hero) - placed(hero).total();
    }

    /** Where the others are, to be read; {@link Placed#last} is where the last one went. */
    public Placed placed(String hero) {
        Hero h = heroes.get(hero);
        return h == null ? new Placed() : h.placed.copy();
    }

    /** The experience since its last level, and what lies between that and the next: two numbers for a bar. At ten points both are 0. */
    public int[] far(String hero) {
        List<Integer> levels = Points.defaults().mastery().levels();
        int n = points(hero), from = n == 0 ? 0 : levels.get(n - 1);
        return n == levels.size() ? new int[]{0, 0} : new int[]{experience(hero) - from, levels.get(n) - from};
    }

    // ================================================================================= what happens

    /**
     * The band is home: after a land's boss, or because the journey is over. Everybody who walked along gathers what the way was worth.
     *
     * @param run   the journey's own number; with the land it says which homecoming this is: a second call for the same does nothing
     * @param land  the land they come from, 1 to 3
     * @param stops how many stops of that land lie behind them
     * @param won   its boss is down
     * @param band  who walked along, by class
     * @return what each has gained, in the band's order; empty if this homecoming was counted before
     */
    public List<Gain> comes(long run, int land, int stops, boolean won, Collection<String> band) {
        if (run != 0 && run == this.run && land <= this.land) return List.of();
        this.run = run;
        this.land = land;
        Points.Mastered k = Points.defaults().mastery();
        int more = k.stop() * Math.max(0, stops) + (won ? k.land() : 0);
        List<Gain> out = new ArrayList<>();
        for (String hero : new LinkedHashSet<>(band)) {
            Hero h = heroes.computeIfAbsent(hero, x -> new Hero());
            int was = h.experience, had = level(was);
            h.experience += more;
            out.add(new Gain(hero, was, h.experience, level(h.experience), level(h.experience) - had));
        }
        return List.copyOf(out);
    }

    /** One of its waiting points goes into an attribute. */
    public void place(String hero, Attribute a) {
        if (left(hero) < 1) throw new IllegalStateException("the " + hero + " has no point to place");
        heroes.get(hero).placed.add(a);
    }

    /** All its points are taken back, to be placed anew: free, as often as one likes. */
    public void takeBack(String hero) {
        Hero h = heroes.get(hero);
        if (h == null) return;
        Attribute last = h.placed.last;
        h.placed = new Placed();
        h.placed.last = last;
    }

    /** A journey is about to begin: every hero of the band gets what it has placed here, and what still waits is asked for at the first pick of the road. */
    public void setsOff(Run run) {
        Picks g = run.growth();
        if (g == null) return;
        for (int seat = 0; seat < run.heroes.size(); seat++) {
            String hero = run.heroes.get(seat).name;
            g.begins(seat, placed(hero));
            g.more(seat, left(hero));
        }
    }

    // ================================================================================= kept

    public boolean isEmpty() {
        return heroes.isEmpty();
    }

    public JsonObject toJson() {
        JsonObject o = new JsonObject();
        o.addProperty("run", run);
        o.addProperty("land", land);
        JsonObject all = new JsonObject();
        heroes.forEach((name, h) -> {
            JsonObject x = new JsonObject();
            x.addProperty("experience", h.experience);
            x.add("placed", h.placed.toJson());
            all.add(name, x);
        });
        o.add("heroes", all);
        return o;
    }

    /** Takes back what {@link #toJson} wrote. A hero with more points placed than it has (the numbers of the levels are others now) places them anew. */
    public static Mastery read(JsonObject o) {
        Mastery m = new Mastery();
        m.run = Json.has(o, "run") ? o.get("run").getAsLong() : 0;
        m.land = Json.whole(o, "land", 0);
        if (Json.has(o, "heroes")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("heroes").entrySet()) {
            JsonObject x = e.getValue().getAsJsonObject();
            Hero h = new Hero();
            h.experience = Math.max(0, Json.whole(x, "experience", 0));
            if (Json.has(x, "placed")) h.placed = Placed.read(x.getAsJsonObject("placed"));
            m.heroes.put(e.getKey(), h);
            if (m.left(e.getKey()) < 0) m.takeBack(e.getKey());
        }
        return m;
    }
}
