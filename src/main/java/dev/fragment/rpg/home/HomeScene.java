package dev.fragment.rpg.home;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collection;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

/**
 * One of the silent scenes he sees on his way from the gate to the fire (rpg/home_scenes.json, written by tools/home_scenes.py): who is in it, where each of them is at any
 * moment of it, in what motion, and what flies and is heard. Plain: the world's side moves the bodies (world/HomeScenes).
 *
 * @param when  what it may come after: "won", "lost", "any", "first"
 * @param since from which stage of the home on everybody in it lives there
 */
public record HomeScene(String key, List<String> when, int since, int ms, Map<String, List<Key>> cast, List<Piece> pieces, List<Sound> sounds) {
    /** Whoever is looked at instead of a place: him. */
    public static final String HIM = "him";

    /** Somebody at a moment. look: x and z, or null with him for the player, or null for along their way; clip, holds: null for as before; up: over the ground, NaN as before; arc: how high they fly on the way here. */
    public record Key(int t, double x, double z, double[] look, boolean him, String clip, String holds, double up, double arc, String rides) { }

    /** Something of ours that is there for a while: a model with a clip, at a place or on somebody. */
    public record Piece(int t, String model, String clip, int ms, double x, double z, double up, String on) { }

    public record Sound(int t, String sound, double x, double z) { }

    /** Where somebody is at a moment: their feet over the plan's ground, what they look at, the clip that plays since when, what is in the hand, and how fast they go (blocks a second). */
    public record At(double x, double z, double up, double lookX, double lookZ, String clip, int since, String holds, double speed) { }

    public static final String FILE = "rpg/home_scenes.json";
    /** Where one sits on somebody's shoulders: so high over their feet, so far behind their middle. */
    private static final double SHOULDERS = 0.86, BEHIND = 0.16;
    /** Slower than this nobody walks. */
    private static final double STILL = 0.05;

    public static List<HomeScene> load() {
        try (Reader r = new InputStreamReader(HomeScene.class.getClassLoader().getResourceAsStream(FILE), StandardCharsets.UTF_8)) {
            List<HomeScene> out = new ArrayList<>();
            for (JsonElement e : JsonParser.parseReader(r).getAsJsonObject().getAsJsonArray("scenes")) out.add(of(e.getAsJsonObject()));
            return List.copyOf(out);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static HomeScene of(JsonObject o) {
        List<String> when = new ArrayList<>();
        for (JsonElement e : o.getAsJsonArray("when")) when.add(e.getAsString());
        Map<String, List<Key>> cast = new LinkedHashMap<>();
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("cast").entrySet()) {
            List<Key> keys = new ArrayList<>();
            for (JsonElement k : e.getValue().getAsJsonArray()) keys.add(key(k.getAsJsonObject()));
            cast.put(e.getKey(), List.copyOf(keys));
        }
        List<Piece> pieces = new ArrayList<>();
        for (JsonElement e : o.getAsJsonArray("pieces")) {
            JsonObject p = e.getAsJsonObject();
            pieces.add(new Piece(p.get("t").getAsInt(), p.get("model").getAsString(), p.get("clip").getAsString(), p.get("ms").getAsInt(), p.get("x").getAsDouble(), p.get("z").getAsDouble(), p.get("y").getAsDouble(),
                    p.has("on") ? p.get("on").getAsString() : null));
        }
        List<Sound> sounds = new ArrayList<>();
        for (JsonElement e : o.getAsJsonArray("sounds")) {
            JsonObject s = e.getAsJsonObject();
            sounds.add(new Sound(s.get("t").getAsInt(), s.get("sound").getAsString(), s.get("x").getAsDouble(), s.get("z").getAsDouble()));
        }
        return new HomeScene(o.get("key").getAsString(), List.copyOf(when), o.get("since").getAsInt(), o.get("ms").getAsInt(), cast, List.copyOf(pieces), List.copyOf(sounds));
    }

    private static Key key(JsonObject k) {
        double[] look = null;
        boolean him = false;
        if (k.has("look")) {
            if (k.get("look").isJsonArray()) {
                JsonArray a = k.getAsJsonArray("look");
                look = new double[]{a.get(0).getAsDouble(), a.get(1).getAsDouble()};
            } else {
                him = true;
            }
        }
        return new Key(k.get("t").getAsInt(), k.get("x").getAsDouble(), k.get("z").getAsDouble(), look, him, k.has("clip") ? k.get("clip").getAsString() : null, k.has("holds") ? k.get("holds").getAsString() : null,
                k.has("y") ? k.get("y").getAsDouble() : Double.NaN, k.has("arc") ? k.get("arc").getAsDouble() : 0, k.has("rides") ? k.get("rides").getAsString() : null);
    }

    /** Whether it may come after something, at a stage of the home. */
    public boolean fits(String after, int stage) {
        return stage >= since && (when.contains(after) || when.contains("any") && !after.equals("first"));
    }

    /** The next one after something at a stage: one of those he has not seen; when he has seen all that can come, all but the last begin anew. seen: their keys in the order he saw them. */
    public static HomeScene next(List<HomeScene> all, String after, int stage, Collection<String> seen, Random dice) {
        List<HomeScene> fit = all.stream().filter(s -> s.fits(after, stage)).toList();
        List<HomeScene> fresh = fit.stream().filter(s -> !seen.contains(s.key)).toList();
        if (fresh.isEmpty()) {
            String last = seen.isEmpty() ? "" : List.copyOf(seen).getLast();
            fresh = fit.stream().filter(s -> !s.key.equals(last)).toList();
        }
        // what belongs to this day alone goes before what may come on any
        List<HomeScene> own = fresh.stream().filter(s -> !s.when.contains("any")).toList();
        if (!own.isEmpty() && dice.nextInt(3) > 0) fresh = own;
        return fresh.isEmpty() ? null : fresh.get(dice.nextInt(fresh.size()));
    }

    /** Where somebody of the cast is, t ms after it began; himX, himZ: where the player is then. */
    public At at(String who, int t, double himX, double himZ) {
        List<Key> ks = cast.get(who);
        int i = 0;
        while (i + 1 < ks.size() && ks.get(i + 1).t <= t) i++;
        Key a = ks.get(i), b = i + 1 < ks.size() ? ks.get(i + 1) : a;
        double u = a == b ? 0 : (double) (t - a.t) / (b.t - a.t), gone = Math.hypot(b.x - a.x, b.z - a.z);
        String clip = "", holds = "own", rides = null;
        int since = 0;
        double up = 0;
        for (int k = 0; k <= i; k++) {
            Key q = ks.get(k);
            if (q.clip != null) {
                clip = q.clip;
                since = q.t;
            }
            if (q.holds != null) holds = q.holds;
            if (!Double.isNaN(q.up)) up = q.up;
            rides = q.rides != null ? q.rides : !Double.isNaN(q.up) ? null : rides;       // (whoever is set down says how high)
        }
        if (rides != null) {
            At on = at(rides, t, himX, himZ);
            double dx = on.lookX - on.x, dz = on.lookZ - on.z, l = Math.max(1e-6, Math.hypot(dx, dz));
            return new At(on.x - dx / l * BEHIND, on.z - dz / l * BEHIND, on.up + SHOULDERS, on.lookX - dx / l * BEHIND, on.lookZ - dz / l * BEHIND, clip, since, holds, 0);
        }
        double x = a.x + (b.x - a.x) * u, z = a.z + (b.z - a.z) * u, to = Double.isNaN(b.up) ? up : b.up;
        double y = a == b ? up : up + (to - up) * u + b.arc * 4 * u * (1 - u);
        double lx, lz;
        if (a.him) {
            lx = himX;
            lz = himZ;
        } else if (a.look != null) {
            lx = a.look[0];
            lz = a.look[1];
        } else if (gone > STILL) {
            lx = x + (b.x - a.x) * 5;
            lz = z + (b.z - a.z) * 5;
        } else {                                                          // as they stood or went before
            lx = himX;
            lz = himZ;
            for (int k = i; k >= 0; k--) {
                Key q = ks.get(k);
                if (q.look != null) {
                    lx = q.look[0];
                    lz = q.look[1];
                    break;
                }
                if (q.him) break;
                if (k > 0 && Math.hypot(q.x - ks.get(k - 1).x, q.z - ks.get(k - 1).z) > STILL) {
                    lx = q.x + (q.x - ks.get(k - 1).x) * 5;
                    lz = q.z + (q.z - ks.get(k - 1).z) * 5;
                    break;
                }
            }
        }
        double speed = a == b || gone < STILL ? 0 : gone / ((b.t - a.t) / 1000.0);
        return new At(x, z, y, lx, lz, clip, since, holds, speed);
    }
}
