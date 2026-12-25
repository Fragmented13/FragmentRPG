package dev.fragment.rpg.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.stage.Blow;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * What a moment of the fight sounds like, worked out from look.json's sounds and from the list the sounds' tool writes
 * (rpg/sounds.json: how loud each event is as played, and when it is loudest). It plays nothing and knows nothing of the
 * game: {@link SoundCue} does the playing, and the tests hold its sums.
 *
 * <p>A hit is several sounds at once, each with a share of one loudness that only the result sets: what it lands with (a
 * blade's cut, claws, a spell's own landing), the weight under it, what was hit (bone, plate, a shield), and over them a
 * critical's ring or a kill's boom. So the loudest sum is always the best result's, whoever strikes whom with what.
 */
final class SoundBook {
    /** One sound to play now: its event, how loud beside the event's own level (1: as it is), and its pitch (1: as it is). */
    record Part(String event, float volume, float pitch) {
        Part times(float softer) {
            return new Part(event, volume * softer, pitch);
        }
    }

    /** What a unit strikes with and is made of. */
    record Make(String weapon, String stuff, boolean large) { }

    /** What the tool's list says of an event. go: when what gathers is let go of, ms (0: it is no gathering). */
    record Known(double lufs, int top, int ms, int go, String group, String what) { }

    /** What gathers, and how long before it is let go of it begins, ms. */
    record Gather(Part part, int before) { }

    /** By how many semitones a gathering may be played higher or lower to fit a wind-up: what stands on D and A stays among the notes of the rest. */
    static final double[] STEPS = {-2, 0, 3, 5};
    /** So much longer than the wind-up a gathering may be, ms: it is faint as it begins. */
    static final int OVER = 25;

    static final String FILE = "rpg/sounds.json";

    private final JsonObject sounds, mix, share;
    private final Map<String, Known> known = new HashMap<>();
    private final List<String> order = new ArrayList<>();

    SoundBook(JsonObject sounds, JsonObject list) {
        this.sounds = sounds;
        this.mix = sounds.getAsJsonObject("mix");
        this.share = mix.getAsJsonObject("share");
        for (String key : new String[]{"events", "borrowed"}) {
            if (!list.has(key)) continue;
            for (Map.Entry<String, JsonElement> e : list.getAsJsonObject(key).entrySet()) {
                JsonObject o = e.getValue().getAsJsonObject();
                if (key.equals("events")) order.add(e.getKey());
                known.put(e.getKey(), new Known(o.get("lufs").getAsDouble(), o.get("top").getAsInt(), o.get("ms").getAsInt(), o.has("go") ? o.get("go").getAsInt() : 0,
                        o.has("group") ? o.get("group").getAsString() : "the game's", o.has("what") ? o.get("what").getAsString() : ""));
            }
        }
    }

    static SoundBook of(Look look) {
        return new SoundBook(look.ourSounds(), Look.json(FILE));
    }

    /** Whether a sound is left out where another begins with it that says the same (look.json sounds.mix.beside). */
    boolean beside(String event, String other) {
        if (!mix.has("beside")) return false;
        JsonElement e = mix.getAsJsonObject("beside").get(event);
        if (e == null || !e.isJsonArray()) return false;
        for (JsonElement x : e.getAsJsonArray()) if (x.getAsString().equals(other)) return true;
        return false;
    }

    /** The events of ours, in the list's order. */
    List<String> order() {
        return order;
    }

    /** The rows of one of look.json's tables of sounds (stuffs, elements), but for what it says about itself. */
    List<String> keys(String table) {
        List<String> out = new ArrayList<>();
        if (sounds.has(table)) for (String k : sounds.getAsJsonObject(table).keySet()) if (!k.equals("about")) out.add(k);
        return out;
    }

    Known known(String event) {
        return event == null ? null : known.get(event);
    }

    // ---- who strikes with what

    /** What a unit is made of and strikes with, by its person's name, its own, a word of its name, else '*'. move: a move of its own (null: none in particular). */
    Make make(String person, String unit, String move) {
        JsonObject units = sounds.getAsJsonObject("units");
        JsonObject o = null, more = null;
        if (person != null && units.has(person)) o = units.getAsJsonObject(person);
        if (unit != null && units.has(unit) && !unit.equals("*")) {
            if (o == null) o = units.getAsJsonObject(unit);
            else more = units.getAsJsonObject(unit);
        }
        if (o == null && unit != null) {
            String best = null;                 // the word that comes last in the name says most: a Trork Wolf is a wolf
            int at = -1;
            JsonObject kinds = sounds.getAsJsonObject("kinds");
            for (String k : kinds.keySet()) {
                int i = unit.lastIndexOf(k);
                if (i > at || i == at && i >= 0 && best != null && k.length() > best.length()) {
                    best = k;
                    at = i;
                }
            }
            if (best != null) o = kinds.getAsJsonObject(best);
        }
        if (o == null) o = units.getAsJsonObject("*");
        String weapon = o.get("weapon").getAsString();
        for (JsonObject by : new JsonObject[]{o, more}) {
            if (by == null || !by.has("moves") || move == null) continue;
            JsonObject moves = by.getAsJsonObject("moves");
            if (moves.has(move)) {
                weapon = moves.get(move).getAsString();
                break;
            }
            if (moves.has("*")) weapon = moves.get("*").getAsString();
        }
        return new Make(weapon, o.get("stuff").getAsString(), o.has("large") && o.get("large").getAsBoolean());
    }

    /** What this blow is struck with: a weapon of look.json, or "spell" where it lands as its element. */
    String weapon(Blow b, Make by) {
        boolean spell = b.element != null && !b.element.equals("plain");
        if (b.dash) return by.weapon().equals("spell") || by.weapon().equals("arrow") ? "fist" : by.weapon();     // it ran there: struck by hand
        if (spell) return "spell";
        return by.weapon();
    }

    // ---- what is heard

    /** A blow as it lands, by what it is struck with alone. */
    List<Part> hit(Blow b, Make by, Make to, double pitch) {
        return hit(b, by, to, null, null, pitch);
    }

    /**
     * A blow as it lands; empty for a miss, whose sound comes before it ({@link #past}). landing: the picture it lands as (look.json lands,
     * effects.land), which says what is heard of it where the table landings has it; null, or not there: by what it is struck with.
     * shield: what the shield that took it is made of (the table shields), or null for one of light.
     */
    List<Part> hit(Blow b, Make by, Make to, String landing, String shield, double pitch) {
        List<Part> out = new ArrayList<>();
        if (b.result == Blow.Result.MISS) return out;
        boolean strong = b.result.ordinal() >= Blow.Result.HEAVY.ordinal() && b.heavy || b.result == Blow.Result.KILL || b.result == Blow.Result.CRIT;
        String weapon = weapon(b, by);
        String own = event("landings", landing, strong ? "heavy" : "light");
        String contact = own != null ? own : weapon.equals("spell") ? landing(b.element, strong) : event("weapons", weapon, strong ? "heavy" : "light");
        String weight = event("layers", strong ? "heavy" : "light", null);
        String stuff = b.soaked ? shield(shield, "hit") : event("stuffs", to.stuff(), null);
        String over = b.result == Blow.Result.KILL ? event("layers", "kill", null) : b.result == Blow.Result.CRIT ? event("layers", "crit", null) : null;
        double[] shares = {part("contact"), part("weight"), part("stuff"), over == null ? 0 : part(b.result == Blow.Result.KILL ? "kill" : "crit")};
        double all = 0;
        String[] events = {contact, weight, stuff, over};
        for (int i = 0; i < 4; i++) all += events[i] == null ? 0 : shares[i];
        double sum = level(name(b.result));
        for (int i = 0; i < 4; i++) {
            if (events[i] == null) continue;
            float bent = i == 3 ? 1f : (float) pitch;               // a ring and a boom keep their notes
            out.add(new Part(events[i], volume(events[i], sum + 10 * Math.log10(shares[i] / all)), bent));
        }
        return out;
    }

    /** The swing that comes before a blow is struck by hand; null where nothing swings (an arrow, a spell, teeth). */
    Part swing(Blow b, Make by) {
        if (!b.dash) return null;
        String s = event("weapons", weapon(b, by), "swing");
        return s == null ? null : new Part(s, volume(s, level(b.heavy ? "swingHeavy" : "swing")), 1f);
    }

    /** What is heard of a blow that hits nobody: it goes past. */
    Part past(Blow b) {
        String s = event("layers", "miss", null);
        return s == null ? null : new Part(s, volume(s, level("miss")), 1f);
    }

    /** What leaves the hand as a move flies, where nobody knows what body it is: an arrow, else the element's own flight; null for none. */
    Part flies(Blow b, Make by) {
        if (b.dash) return null;
        if (weapon(b, by).equals("arrow")) return alone(event("weapons", "arrow", b.heavy ? "looseHeavy" : "loose"));
        return alone(event("elements", b.element, "fly"));
    }

    /** What is heard of a body that flies (rpg/casts.json; look.json sounds.casts): heavy, where a heavy one of it is another; null for one that is not in the table. */
    Part flies(String body, boolean heavy) {
        String s = heavy ? event("casts", body, "flyHeavy") : null;
        return alone(s != null ? s : event("casts", body, "fly"));
    }

    /**
     * What gathers for a wind-up of so many ms, so that it is whole as it is let go of: of the short one and the slow one, each played as it is or a
     * few semitones higher or lower, the one that takes longest and still begins with the wind-up. A longer wind-up is a deeper one. Null for a body that says nothing.
     */
    Gather gathers(String body, int ms) {
        Gather best = null, least = null;
        for (String role : new String[]{"gather", "long"}) {
            String e = event("casts", body, role);
            Known k = known(e);
            if (k == null || k.go() <= 0) continue;
            for (double step : STEPS) {
                double fast = Math.pow(2, step / 12);
                Gather g = new Gather(new Part(e, 1f, (float) fast), (int) Math.round(k.go() / fast));
                if (g.before() <= ms + OVER && (best == null || g.before() > best.before())) best = g;
                if (least == null || g.before() < least.before()) least = g;
            }
        }
        return best != null ? best : least;
    }

    /** What a shield does (up, hit, cracks, broken, off), by what it is made of; null or none of the table's: one of light. */
    String shield(String made, String does) {
        String own = event("shields", made, does);
        return own != null ? own : event("shields", "ward", does);
    }

    /** What a word on a unit's plate sounds like as it comes ("on") or goes ("off"); null for a word that says nothing. */
    Part word(String word, String when) {
        if (word == null) return null;
        String w = word.replaceAll("[ +0-9/]+$", "");          // "winds up 3", "bloat 2/3": the pips say nothing here
        return alone(event("words", w, when));
    }

    /** The feet of one that runs to its target. */
    Part runs(Make by) {
        String s = event("layers", by.large() ? "runLarge" : "run", null);
        return s == null ? null : new Part(s, volume(s, level("run")), 1f);
    }

    /** How long before the contact a swing (or a miss) is started, so that it is loudest just before it, ms. */
    int lead(String event) {
        Known k = known(event);
        return (k == null ? 0 : k.top()) + (int) level("early");
    }

    /** A role's sound by itself (look.json sounds.role, by element or keyword), at the level the ladder gives the role; null for none. */
    Part role(String event, String role, float pitch) {
        if (event == null) return null;
        JsonObject levels = mix.getAsJsonObject("roles");
        return new Part(event, role != null && levels.has(role) ? volume(event, levels.get(role).getAsDouble()) : 1f, pitch);
    }

    /**
     * A sound that a scene or a trick names itself (moments.json, tricks.json), at the level the ladder gives what it is there for
     * (voice, step, blow, ...). times: louder or quieter than that, as the scene says (1: as it is).
     */
    Part scene(String event, String as, double times, float pitch) {
        if (event == null) return null;
        JsonObject levels = mix.getAsJsonObject("scenes");
        double lufs = levels.get(levels.has(as) && !as.equals("about") ? as : "*").getAsDouble() + 20 * Math.log10(Math.max(0.05, times));
        return new Part(event, volume(event, lufs), pitch);
    }

    /** The same of a boss's scene: a word that the ladder does not have and that is an event of ours (how one of them falls) is as loud as that event was made. */
    Part moment(String event, String as, double times, float pitch) {
        if (event == null || mix.getAsJsonObject("scenes").has(as) || !order.contains(event)) return scene(event, as, times, pitch);
        return new Part(event, (float) Math.min(1, Math.max(0.05, times)), pitch);
    }

    /** A creature's own cry on a beat of its body, at the level the ladder gives that beat. */
    Part voice(String event, String beat) {
        if (event == null) return null;
        JsonObject levels = mix.getAsJsonObject("voices");
        return new Part(event, volume(event, levels.get(levels.has(beat) && !beat.equals("about") ? beat : "*").getAsDouble()), 1f);
    }

    /** A sound by itself, as loud as its event has it. */
    Part alone(String event) {
        return event == null ? null : new Part(event, 1f, 1f);
    }

    /** A sound of the die (look.json sounds.die). */
    Part die(String role) {
        return alone(event("die", role, null));
    }

    /** How many semitones each row of a wave stands over the first (look.json sounds.waves, steps); none for one without notes. */
    double[] steps(String wave) {
        JsonObject all = sounds.has("waves") ? sounds.getAsJsonObject("waves") : null;
        JsonObject w = all != null && all.has(wave) && all.get(wave).isJsonObject() ? all.getAsJsonObject(wave) : null;
        if (w == null || !w.has("steps")) return new double[0];
        var a = w.getAsJsonArray("steps");
        double[] out = new double[a.size()];
        for (int i = 0; i < out.length; i++) out[i] = a.get(i).getAsDouble();
        return out;
    }

    /** How far somebody's own voice is from the one he shares, in semitones, by his own name, else by his unit's (look.json sounds.tones); 0 for anybody else. */
    double tone(String person, String unit) {
        return step("tones", person, unit);
    }

    /** How high the small note is that stands before what somebody says, in semitones over D (look.json sounds.speaks). */
    double speaks(String who) {
        return step("speaks", who, "*");
    }

    private double step(String table, String... names) {
        for (String n : names) if (n != null && has(table, n) && !n.equals("about")) return sounds.getAsJsonObject(table).get(n).getAsDouble();
        return 0;
    }

    /** The same sound so many semitones higher or lower. */
    static Part tuned(Part p, double steps) {
        return p == null || steps == 0 ? p : new Part(p.event(), p.volume(), p.pitch() * (float) Math.pow(2, steps / 12));
    }

    /** The pitch of a turn's note for a seat of the party. */
    float seat(int i) {
        var steps = sounds.getAsJsonObject("seats").getAsJsonArray("steps");
        return i < 0 || steps.isEmpty() ? 1f : (float) Math.pow(2, steps.get(i % steps.size()).getAsDouble() / 12);
    }

    // ---- the sums

    /** What a loudness on our ladder asks of an event, 1 at most: how loud the event is by itself is in the tool's list. */
    float volume(String event, double lufs) {
        Known k = known(event);
        if (k == null) return 1f;
        return (float) Math.min(1, Math.pow(10, (lufs - k.lufs()) / 20));
    }

    /** How loud a sound is as it plays, LUFS; one that no list knows is taken for a loud one. */
    double heard(Part p) {
        Known k = known(p.event());
        return (k == null ? -20 : k.lufs()) + 20 * Math.log10(Math.max(1e-4, p.volume()));
    }

    /** How loud sounds are together, LUFS, as the list has them. */
    double sum(List<Part> parts) {
        double p = 0;
        for (Part x : parts) p += Math.pow(10, heard(x) / 10);
        return 10 * Math.log10(p);
    }

    double level(String of) {
        return mix.get(of).getAsDouble();
    }

    static String name(Blow.Result r) {
        return r.name().toLowerCase(java.util.Locale.ROOT);
    }

    private double part(String of) {
        return share.get(of).getAsDouble();
    }

    /** What a spell lands as: its element's, by weight where ours are made (elements), else the one the old table has. */
    private String landing(String element, boolean strong) {
        String own = event("elements", element, strong ? "heavy" : "light");
        if (own != null) return own;
        JsonObject hit = sounds.getAsJsonObject("hit");
        return hit.has(element) ? hit.get(element).getAsString() : hit.get("plain").getAsString();
    }

    private boolean has(String table, String key) {
        return sounds.has(table) && sounds.getAsJsonObject(table).has(key);
    }

    /** look.json sounds.table.key, or .key.role where the table's rows are tables; null for none. */
    String event(String table, String key, String role) {
        if (key == null || !has(table, key)) return null;
        JsonElement e = sounds.getAsJsonObject(table).get(key);
        if (role != null) {
            if (!e.isJsonObject() || !e.getAsJsonObject().has(role)) return null;
            e = e.getAsJsonObject().get(role);
        }
        return e == null || e.isJsonNull() || !e.isJsonPrimitive() ? null : e.getAsString();
    }
}
