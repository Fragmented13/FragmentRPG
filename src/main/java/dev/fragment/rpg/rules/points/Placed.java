package dev.fragment.rpg.rules.points;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.Map;

/** What one hero has put into its attributes, and where the last point went. */
public final class Placed {
    private final int[] n = new int[Attribute.values().length];
    /** The attribute it placed last; null: none yet. */
    public Attribute last;

    public int of(Attribute a) {
        return n[a.ordinal()];
    }

    public int total() {
        int sum = 0;
        for (int x : n) sum += x;
        return sum;
    }

    /** One point more in an attribute. */
    public Placed add(Attribute a) {
        n[a.ordinal()]++;
        last = a;
        return this;
    }

    /** So many points in an attribute, whatever there was. */
    public Placed set(Attribute a, int points) {
        n[a.ordinal()] = Math.max(0, points);
        return this;
    }

    public Placed copy() {
        Placed p = new Placed();
        System.arraycopy(n, 0, p.n, 0, n.length);
        p.last = last;
        return p;
    }

    /** By the attributes' words, those with none left out; "last" beside them. */
    public JsonObject toJson() {
        JsonObject o = new JsonObject();
        for (Attribute a : Attribute.values()) if (of(a) > 0) o.addProperty(a.word, of(a));
        if (last != null) o.addProperty("last", last.word);
        return o;
    }

    /** Takes back what {@link #toJson} wrote; a word this game does not know is passed over. */
    public static Placed read(JsonObject o) {
        Placed p = new Placed();
        for (Map.Entry<String, JsonElement> e : o.entrySet()) {
            Attribute a = Attribute.of(e.getKey());
            if (a != null) p.set(a, e.getValue().getAsInt());
            else if (e.getKey().equals("last")) p.last = Attribute.of(e.getValue().getAsString());
        }
        return p;
    }

    @Override
    public boolean equals(Object o) {
        return o instanceof Placed p && java.util.Arrays.equals(n, p.n);
    }

    @Override
    public int hashCode() {
        return java.util.Arrays.hashCode(n);
    }

    @Override
    public String toString() {
        return toJson().toString();
    }
}
