package dev.fragment.rpg.rules;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

/** Reading a field of a data file with a default, and saying which entry was wrong when one is. */
public final class Json {
    private Json() { }

    public static boolean has(JsonObject o, String key) {
        return o.has(key) && !o.get(key).isJsonNull();
    }

    public static String str(JsonObject o, String key, String def) {
        return has(o, key) ? o.get(key).getAsString() : def;
    }

    public static double num(JsonObject o, String key, double def) {
        return has(o, key) ? o.get(key).getAsDouble() : def;
    }

    public static int whole(JsonObject o, String key, int def) {
        return has(o, key) ? whole(o.get(key), key) : def;
    }

    public static int whole(JsonElement e, String what) {
        double d = e.getAsDouble();
        if (d != Math.rint(d) || Math.abs(d) > 1e9) throw new IllegalArgumentException(what + " must be a whole number, not " + e);
        return (int) d;
    }

    public static boolean flag(JsonObject o, String key, boolean def) {
        return has(o, key) ? o.get(key).getAsBoolean() : def;
    }

    public static int[] wholes(JsonElement e, String what) {
        if (!e.isJsonArray()) throw new IllegalArgumentException(what + " must be a list of whole numbers, not " + e);
        JsonArray a = e.getAsJsonArray();
        int[] out = new int[a.size()];
        for (int i = 0; i < out.length; i++) out[i] = whole(a.get(i), what);
        return out;
    }

    /** The constant named by a data file's word ("allies" is ALLIES), or an error that lists the words that exist. */
    public static <E extends Enum<E>> E word(Class<E> type, String s, String what) {
        for (E e : type.getEnumConstants()) if (e.name().equalsIgnoreCase(s)) return e;
        StringBuilder all = new StringBuilder();
        for (E e : type.getEnumConstants()) all.append(all.length() == 0 ? "" : ", ").append(e.name().toLowerCase(java.util.Locale.ROOT));
        throw new IllegalArgumentException(what + " is \"" + s + "\"; it can be: " + all);
    }
}
