package dev.fragment.rpg.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import dev.fragment.rpg.stage.Beat;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Crowd;
import dev.fragment.rpg.stage.Stage;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * The world's data files: {@code rpg/stage.json} (seats, camera spots), {@code rpg/clips.json} (which clip plays a
 * cue's role for each unit) and {@code rpg/look.json} (Hytale's own particle systems and sounds standing in for ours).
 * Read once from the jar; a name that is not in the game is skipped where it is used, and logged once.
 */
final class Look {
    /** A clip: a model's animation set ({@code set} null), or a clip of an item-animation set. */
    record Clip(String set, String name) {
        static Clip parse(String s) {
            if (s == null || s.isBlank()) return null;
            int c = s.indexOf(':');
            return c < 0 ? new Clip(null, s) : new Clip(s.substring(0, c), s.substring(c + 1));
        }

        @Override
        public String toString() {
            return set == null ? name : set + ":" + name;
        }
    }

    /**
     * One unit's look: its NPC role, its clips and its own sounds by cue role, how long its Death clip lasts, and its
     * box at scale 1 (clips.json "boxes"). model: the model it is dressed in, ours or one of the game's, null for its role's
     * own; scale: how large that is drawn, 0 for as the game draws it; lift: how far its origin stands over the floor, in
     * blocks, for a body that hangs below its own origin (the Void Eye); weight: beside a person's.
     */
    record UnitLook(String role, String model, Map<String, Clip> clips, Map<String, String> sounds, int downMs, Stage.Size box, double scale, double lift, double weight) {
        UnitLook(String role, String model, Map<String, Clip> clips, Map<String, String> sounds, int downMs, Stage.Size box) {
            this(role, model, clips, sounds, downMs, box, 0, 0, 1);
        }

        /** How far a blow moves this body, beside a person: one of four times the weight goes half as far. */
        double shove() {
            return Math.min(1, 1 / Math.sqrt(weight));
        }
    }

    /** How a check that names a role is to dress it: the first unit of clips.json with that role that wears a model, or null. */
    UnitLook dressed(String role) {
        for (UnitLook u : units.values()) if (u.role() != null && u.role().equals(role) && u.model() != null) return u;
        return null;
    }

    /** A unit with no box in clips.json is taken for the size of a person. */
    static final Stage.Size PERSON = new Stage.Size(0.23, 0.20, 0.39, 1.89);

    final JsonObject stage, clips, look;
    private final Map<String, UnitLook> units = new HashMap<>();
    final UnitLook player;
    final List<String> check1 = new ArrayList<>();
    /** Check 21's reels (clips.json check21): a name to lines of "Role clip clip ...", each a creature and the clips to try on it. */
    final Map<String, List<String>> check21 = new java.util.LinkedHashMap<>();

    /** The band's people: who stands in a hero's seat that no player fills (rpg/heroes.json). */
    final Heroes heroes;

    private Look(JsonObject stage, JsonObject clips, JsonObject look, JsonObject heroes) {
        this.heroes = new Heroes(heroes);
        this.stage = stage;
        this.clips = clips;
        this.look = look;
        for (Map.Entry<String, JsonElement> e : clips.getAsJsonObject("units").entrySet()) {
            units.put(e.getKey(), unit(e.getValue().getAsJsonObject()));
        }
        player = unit(clips.getAsJsonObject("player"));
        for (JsonElement e : clips.getAsJsonArray("check1")) check1.add(e.getAsString());
        if (clips.has("check21")) for (Map.Entry<String, JsonElement> e : clips.getAsJsonObject("check21").entrySet()) {
            if (!e.getValue().isJsonArray()) continue;      // its "about"
            List<String> lines = new ArrayList<>();
            for (JsonElement l : e.getValue().getAsJsonArray()) lines.add(l.getAsString());
            check21.put(e.getKey(), lines);
        }
    }

    static UnitLook unit(JsonObject o) {
        Map<String, Clip> c = new HashMap<>();
        Map<String, String> s = new HashMap<>();
        if (o.has("clips")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("clips").entrySet()) {
            JsonElement v = e.getValue();                   // a list is taken in turn by the stage (stage.Clips); here its first
            Clip first = Clip.parse(v.isJsonArray() ? v.getAsJsonArray().get(0).getAsString() : v.getAsString());
            if (first != null) c.put(e.getKey(), first);
        }
        if (o.has("sounds")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("sounds").entrySet()) s.put(e.getKey(), e.getValue().getAsString());
        Stage.Size box = PERSON;
        if (o.has("box")) {
            var b = o.getAsJsonArray("box");
            Stage.Trunk trunk = null;
            if (o.has("trunk")) {
                var t = o.getAsJsonArray("trunk");
                trunk = new Stage.Trunk(t.get(0).getAsDouble(), t.get(1).getAsDouble(), t.get(2).getAsDouble(), t.get(3).getAsDouble());
            }
            box = new Stage.Size(b.get(0).getAsDouble(), b.get(1).getAsDouble(), b.get(2).getAsDouble(), b.get(3).getAsDouble(), trunk);
        }
        // a model of ours (model), or one of the game's (wears: at a size of our choosing, or on another creature's role)
        String model = o.has("model") ? o.get("model").getAsString() : o.has("wears") ? o.get("wears").getAsString() : null;
        return new UnitLook(o.has("role") ? o.get("role").getAsString() : null, model, c, s, o.has("downMs") ? o.get("downMs").getAsInt() : 1000, box,
                o.has("scale") ? o.get("scale").getAsDouble() : 0, o.has("lift") ? o.get("lift").getAsDouble() : 0,
                o.has("weight") ? o.get("weight").getAsDouble() : 1);
    }

    static Look load() {
        return new Look(read("rpg/stage.json"), read("rpg/clips.json"), read("rpg/look.json"), read(Heroes.FILE));
    }

    /** What the fight sounds like (look.json sounds, rpg/sounds.json). */
    SoundBook book() {
        if (book == null) book = SoundBook.of(this);
        return book;
    }

    private SoundBook book;

    /** What runs along the ground, by its name (rpg/waves.json). */
    dev.fragment.rpg.stage.Waves waves() {
        if (waves == null) waves = dev.fragment.rpg.stage.Waves.load();
        return waves;
    }

    private dev.fragment.rpg.stage.Waves waves;

    /** Whether the sounds of ours are played (look.json, sounds.ours): false is one word that brings back what was heard until Dec 22, 2026. */
    boolean ours() {
        return ours == null ? ours = ourSounds().get("ours").getAsBoolean() : ours;
    }

    private Boolean ours;

    /** Whether journeys end at home and begin at its gate (look.json, home.on): Homes.on() asks the data folder first. */
    boolean home() {
        return look.has("home") && look.getAsJsonObject("home").get("on").getAsBoolean();
    }

    /** The server has not taken our events in: the game's own are played as before. */
    void before() {
        ours = false;
    }

    JsonObject ourSounds() {
        return look.getAsJsonObject("sounds");
    }

    /** The table of sounds that holds now: ours, or the one from before them. */
    private JsonObject sounds() {
        return ours() ? ourSounds() : look.getAsJsonObject("soundsBefore");
    }

    static JsonObject json(String file) {
        return read(file);
    }

    private static JsonObject read(String file) {
        try (InputStream in = Look.class.getClassLoader().getResourceAsStream(file)) {
            if (in == null) throw new IllegalStateException(file + " is not in the jar");
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read " + file, e);
        }
    }

    // ---- the stage (stage.json): the formation's numbers, the overview's lens, the light

    /** The formation's numbers (stage.json "seats"). */
    Stage.Numbers numbers() {
        JsonObject s = stage.getAsJsonObject("seats");
        return new Stage.Numbers(s.get("front").getAsDouble(), s.get("gap").getAsDouble(), s.get("deep").getAsDouble(), s.get("step").getAsDouble());
    }

    /** What an attacker leaves between its nose and its target's. */
    double clear() {
        JsonObject s = stage.getAsJsonObject("seats");
        return s.has("clear") ? s.get("clear").getAsDouble() : 0.3;
    }

    /** The overview's lens and line (stage.json "camera"). */
    Stage.Lens lens() {
        JsonObject c = camera(), o = c.getAsJsonObject("overview"), at = o.getAsJsonObject("at"), from = o.getAsJsonObject("from");
        return new Stage.Lens(fov(), at.get("f").getAsDouble(), at.get("r").getAsDouble(), at.get("u").getAsDouble(),
                from.get("f").getAsDouble(), from.get("r").getAsDouble(), from.get("u").getAsDouble(),
                o.get("left").getAsDouble(), o.get("right").getAsDouble(), Math.max(1, o.get("back").getAsDouble()));
    }

    /** How /rpg stage stands the two ranks (stage.json seats.ranks): 0 the echelon, 1 the line, 2 the columns. A trial. */
    Stage.Ranks ranks() {
        JsonObject s = stage.getAsJsonObject("seats");
        long k = s.has("ranks") ? Math.round(s.get("ranks").getAsDouble()) : 0;
        return k == 2 ? Stage.Ranks.COLUMNS : k == 1 ? Stage.Ranks.LINE : Stage.Ranks.ECHELON;
    }

    /** The two ranks' numbers (stage.json "twoRanks"). */
    Stage.RankNumbers rankNumbers() {
        JsonObject t = stage.getAsJsonObject("twoRanks");
        return new Stage.RankNumbers(t.get("lineGap").getAsDouble(), t.get("spread").getAsDouble(), t.get("tight").getAsDouble(), t.get("columnGap").getAsDouble(),
                t.get("apart").getAsDouble(), t.get("top").getAsDouble(), t.get("bottom").getAsDouble(), close());
    }

    /** How two ranks have stood since Dec 24 (stage.json "close"); null with its "on" at 0: as they stood until then. */
    private Crowd.Numbers close() {
        if (!stage.has("close") || stage.getAsJsonObject("close").get("on").getAsDouble() <= 0) return null;
        JsonObject c = stage.getAsJsonObject("close"), p = c.getAsJsonObject("picture");
        return new Crowd.Numbers(c.get("front").getAsDouble(), c.get("band").getAsDouble(), c.get("rows").getAsDouble(), c.get("least").getAsDouble(), c.get("half").getAsDouble(), c.get("apart").getAsDouble(), c.get("behind").getAsDouble(), c.get("step").getAsDouble(),
                c.get("legs").getAsDouble(), c.get("markWide").getAsDouble(), c.get("markHigh").getAsDouble(),
                new Crowd.Picture(p.get("top").getAsDouble(), p.get("bottom").getAsDouble(), p.get("side").getAsDouble(), p.get("platesRight").getAsDouble(), p.get("platesTop").getAsDouble(),
                        p.get("cardLeft").getAsDouble(), p.get("cardTop").getAsDouble()));
    }

    /** The overview's lens for a way of standing the ranks: the columns have an eye of their own (stage.json camera.columns). */
    Stage.Lens lens(Stage.Ranks ranks) {
        if (ranks != Stage.Ranks.COLUMNS) return lens();
        JsonObject c = camera(), o = c.getAsJsonObject("overview"), k = c.getAsJsonObject("columns"), at = k.getAsJsonObject("at"), from = k.getAsJsonObject("from");
        return new Stage.Lens(fov(), at.get("f").getAsDouble(), at.get("r").getAsDouble(), at.get("u").getAsDouble(),
                from.get("f").getAsDouble(), from.get("r").getAsDouble(), from.get("u").getAsDouble(),
                o.get("left").getAsDouble(), o.get("right").getAsDouble(), Math.max(1, o.get("back").getAsDouble()));
    }

    /** How near the overview may come where few stand (stage.json camera.columns.nearest): 1 is where a whole formation has it at its nearest. */
    double nearest() {
        JsonObject k = camera().getAsJsonObject("columns");
        return k.has("nearest") ? Math.min(1, Math.max(0.5, k.get("nearest").getAsDouble())) : 1;
    }

    /**
     * A part that is new to the client, and can be left out by look.json's "walk" should it ever be refused: "screen" (WayHud), "light" (Beacon),
     * "bag" (the game's lock on a player's inventory while his hotbar is ours: Hotbars.take). "shot": the picture of a question is chosen and cut to
     * (OnFoot.picture); without it the camera glides out over his shoulder and back, as it did until Dec 23.
     */
    boolean walk(String part) {
        if ("false".equals(System.getProperty("fragment.rpg.walk." + part))) return false;
        return !look.has("walk") || !look.getAsJsonObject("walk").has(part) || look.getAsJsonObject("walk").get(part).getAsBoolean();
    }

    /**
     * How the band's picks are asked: "foot", whoever has something to learn waits for the player and he walks up to them (Learners); "row", one page after another as
     * it was until Dec 23. look.json "walk" "picks"; -Dfragment.rpg.walk.picks=row (or false) for one start.
     */
    boolean onFoot() {
        String s = System.getProperty("fragment.rpg.walk.picks");
        if (s == null) s = look.has("walk") && look.getAsJsonObject("walk").has("picks") ? look.getAsJsonObject("walk").get("picks").getAsString() : "foot";
        return !s.equals("row") && !s.equals("false");
    }

    /** (Trials) That, while the server runs. */
    void picks(String how) {
        look.getAsJsonObject("walk").addProperty("picks", how);
    }

    /** (Trials) The same, left out or taken in while the server runs. */
    void walk(String part, boolean on) {
        look.getAsJsonObject("walk").addProperty(part, on);
    }

    /** The fight's lens: the picture's vertical angle in degrees (check 10). */
    double fov() {
        return camera().get("fov").getAsDouble();
    }

    /** By how much a jolt's angle is scaled to stay the same share of the picture as at the lens the Motion tab set it at. */
    double angleScale() {
        JsonObject c = camera();
        return Stage.angleScale(fov(), c.has("tabFov") ? c.get("tabFov").getAsDouble() : 96);
    }

    /** How a hit's picture is fitted to the unit it lands on (stage.json "hit"). */
    Stage.HitNumbers hit() {
        JsonObject h = stage.getAsJsonObject("hit");
        return new Stage.HitNumbers(h.get("least").getAsDouble(), h.get("most").getAsDouble(), h.get("special").getAsDouble(),
                h.get("clear").getAsDouble(), h.get("chest").getAsDouble(), h.get("flank").getAsDouble(), h.get("slope").getAsDouble());
    }

    /** The hour of the day a fight is lit by, held still for its player; 0 or less: the world's own. */
    double lightHour() {
        JsonObject l = stage.has("light") ? stage.getAsJsonObject("light") : null;
        return l != null && l.has("hour") ? l.get("hour").getAsDouble() : 0;
    }

    /**
     * Changes one number of stage.json until the server stops (/rpg stage set): a dotted path to a number that is
     * there, as "camera.fov" or "camera.overview.from.u". Why it could not, or null.
     */
    String set(String path, double value) {
        JsonObject o = stage;
        String[] keys = path.split("\\.");
        for (int i = 0; i < keys.length - 1; i++) {
            if (!o.has(keys[i]) || !o.get(keys[i]).isJsonObject()) return "stage.json has no " + String.join(".", java.util.Arrays.copyOf(keys, i + 1)) + ".";
            o = o.getAsJsonObject(keys[i]);
        }
        String last = keys[keys.length - 1];
        if (!o.has(last) || !o.get(last).isJsonPrimitive() || !o.getAsJsonPrimitive(last).isNumber()) return "stage.json has no number at " + path + ".";
        o.addProperty(last, value);
        return null;
    }

    /**
     * Changes one name of look.json until the server stops (/rpg look): a dotted path to a name that is there, as
     * "flight.ice" or "effects.land.ice", so a stand-in can be tried in a fight without a build. Why it could not, or null.
     */
    String name(String path, String value) {
        JsonObject o = look;
        String[] keys = path.split("\\.");
        for (int i = 0; i < keys.length - 1; i++) {
            if (!o.has(keys[i]) || !o.get(keys[i]).isJsonObject()) return "look.json has no " + String.join(".", java.util.Arrays.copyOf(keys, i + 1)) + ".";
            o = o.getAsJsonObject(keys[i]);
        }
        String last = keys[keys.length - 1];
        if (!o.has(last) || !o.get(last).isJsonPrimitive() || !o.getAsJsonPrimitive(last).isString()) return "look.json has no name at " + path + ".";
        o.addProperty(last, value);
        return null;
    }

    /** stage.json as it stands now, to paste into the file (/rpg stage save). */
    String stageJson() {
        return new com.google.gson.GsonBuilder().setPrettyPrinting().create().toJson(stage);
    }

    /** The NPC role that stands for another player's hero where a formation is only shown (/rpg stage). */
    String standIn() {
        return stage.has("standIn") ? stage.get("standIn").getAsString() : "Skeleton_Fighter";
    }

    /**
     * (R3) The stand-in for a hero of this class: stage.json's standInBy names one by class (the Ranger: the Skeleton
     * Archer's role, the one with a bow, an enemy of every build), else standIn.
     */
    String standIn(String heroClass) {
        if (heroClass != null && stage.has("standInBy") && stage.getAsJsonObject("standInBy").has(heroClass)) {
            return stage.getAsJsonObject("standInBy").get(heroClass).getAsString();
        }
        return standIn();
    }

    /** The engine checks' fixed seats and shot (stage.json "checks"). */
    JsonObject checks() {
        return stage.getAsJsonObject("checks");
    }

    /** The look of a unit by its name in the rules (Wolf, Skeleton Archer ...); null if clips.json has none. */
    UnitLook unit(String rulesName) {
        return units.get(rulesName);
    }

    /**
     * What stands in a hero's seat where nobody of the band can (a class with no people of its own, or a person whose role
     * or model the game did not take): the stage's stand-in (stage.json standIn, a skeleton), with a skeleton's clips,
     * sounds and box. Until Dec 21 every hero but the player's was one (Angel, Dec 12: "basic models for now just done
     * quickly").
     */
    UnitLook standInLook() {
        return standInLook(null);
    }

    /** standInLook for a hero of this class: its role by stage.json standInBy, the skeleton's clips, sounds and box. */
    UnitLook standInLook(String heroClass) {
        UnitLook sk = units.get("Skeleton Archer");
        if (sk == null) return new UnitLook(standIn(heroClass), null, Map.of(), Map.of(), 0, PERSON);
        // a hero that falls lies until it is stood up; an enemy's look has no lying clip (the game takes its body away),
        // so the stand-in fell and stood again at 0 health (seen Dec 12). The Skeleton model, the stand-in's parent,
        // has Sleep (Server/Models/Undead/Skeleton.json, read in 0.8.1's Assets.zip): its Death clips run 50 to 70
        // frames at 60 fps, so it lies from the shortest one's end on
        Map<String, Clip> clips = new java.util.HashMap<>(sk.clips());
        clips.putIfAbsent("lie", Clip.parse("Sleep"));
        return new UnitLook(standIn(heroClass), null, Map.copyOf(clips), sk.sounds(), STAND_IN_DOWN_MS, sk.box());
    }

    /** How long the stand-in's fall plays before it lies: the shortest of the Skeleton's four Death clips, 50 frames. */
    static final int STAND_IN_DOWN_MS = 830;

    /** (Trials) A creature looks otherwise from now on (null: nobody has given it a look); how it looked before. */
    UnitLook looks(String rulesName, UnitLook now) {
        return now == null ? units.remove(rulesName) : units.put(rulesName, now);
    }

    /** The rules' names of the units clips.json has a look for. */
    java.util.Set<String> unitNames() {
        return java.util.Collections.unmodifiableSet(units.keySet());
    }

    /** A particle system for an effect role, by element or keyword (or the role's one system); null for none. */
    String effect(String role, String key) {
        JsonObject fx = look.getAsJsonObject("effects");
        if (!fx.has(role)) return null;
        JsonElement e = fx.get(role);
        if (e.isJsonPrimitive()) return e.getAsString();
        JsonObject by = e.getAsJsonObject();
        if (key != null && by.has(key)) return by.get(key).getAsString();
        return by.has("plain") ? by.get("plain").getAsString() : null;
    }

    /** The game's own projectile model that flies for an element (look.json flight); null: a particle trail instead. */
    String flight(String element) {
        JsonObject f = look.has("flight") ? look.getAsJsonObject("flight") : null;
        if (f == null || element == null || element.equals("about") || !f.has(element) || !f.get(element).isJsonPrimitive()) return null;
        return f.getAsJsonPrimitive(element).isString() ? f.get(element).getAsString() : null;
    }

    /**
     * What gathers in the hand for a move, and what flies of it at one mark (Dec 24): the asset actions.json names for the skill; else
     * look.json casts, by the unit and its move (Goblin Lobber/Stone Toss), by the move, or by the unit and the element (Warrior/plain);
     * else the element's (effects.gather, flight). A name of rpg/casts.json is a body of ours; any other is one of the game's.
     */
    String gathers(String asset, Beat act, String element) {
        String own = asset != null ? asset : cast(act, element, "gathers");
        return own != null ? own : effect("gather", element);
    }

    /** ... what flies; null: nothing of its own does. */
    String flies(Beat act, String element) {
        String own = cast(act, element, "flies");
        return own != null ? own : flight(element);
    }

    /** What comes down on each of those a move over a whole side hits (its look.json casts row, falls); null: nothing of ours. */
    String falls(Beat act, String element) {
        return cast(act, element, "falls");
    }

    /** What is thrown in an arc at the middle of those a move over a whole side hits (lobs); null: nothing of ours. */
    String lobs(Beat act, String element) {
        return cast(act, element, "lobs");
    }

    private String cast(Beat act, String element, String what) {
        JsonObject by = look.has("casts") ? look.getAsJsonObject("casts") : null;
        if (by == null || act == null || act.move == null || act.move.equals("about")) return null;
        String who = act.unit == null ? "" : act.unit.name;
        for (String key : new String[]{who + "/" + act.move, act.move, who + "/" + element}) {
            if (by.has(key) && by.getAsJsonObject(key).has(what)) return by.getAsJsonObject(key).get(what).getAsString();
        }
        return null;
    }

    /** How late the client shows a flying model, ms (look.json flight.lead): a bolt flies its way that much sooner. */
    int flightLead() {
        JsonObject f = look.has("flight") ? look.getAsJsonObject("flight") : null;
        return f != null && f.has("lead") ? f.get("lead").getAsInt() : 0;
    }

    /** How a unit comes into a fight (clips.json enter): climb, out of the ground; null: it runs in from behind its seat. */
    String enter(String unit) {
        JsonObject u = clips.getAsJsonObject("units").getAsJsonObject(unit);
        return u != null && u.has("enter") ? u.get("enter").getAsString() : null;
    }

    /** The entity effect that shows a hit's white flash (look.json flash.effect); null: a hit has its colour only. */
    String flash() {
        JsonObject f = look.has("flash") ? look.getAsJsonObject("flash") : null;
        return f != null && f.has("effect") ? f.get("effect").getAsString() : null;
    }

    /** True for an element with no colour of its own after the flash (look.json flash.bare: a plain blow). */
    boolean bare(String element) {
        JsonObject f = look.has("flash") ? look.getAsJsonObject("flash") : null;
        if (f == null || element == null || !f.has("bare")) return false;
        for (JsonElement e : f.getAsJsonArray("bare")) if (element.equals(e.getAsString())) return true;
        return false;
    }

    /** The name a unit's move is shown by (look.json names); the rules' own name where none is given. */
    String shown(String unit, String move) {
        JsonObject names = look.has("names") ? look.getAsJsonObject("names") : null;
        if (names == null || unit == null || move == null || !names.has(unit) || !names.get(unit).isJsonObject()) return move;
        JsonObject by = names.getAsJsonObject(unit);
        return by.has(move) ? by.get(move).getAsString() : move;
    }

    /**
     * What a unit's move lands as where that is not its element's (look.json lands): a wolf and a bear strike with
     * claws whatever the move is called. Null: as effects.land has it for the move's element.
     */
    String lands(String unit, String move) {
        JsonObject lands = look.has("lands") ? look.getAsJsonObject("lands") : null;
        if (lands == null || unit == null || move == null || unit.equals("about") || !lands.has(unit) || !lands.get(unit).isJsonObject()) return null;
        JsonObject by = lands.getAsJsonObject(unit);
        return by.has(move) ? by.get(move).getAsString() : null;
    }

    /**
     * What a blow does to the ground beneath whom it strikes, beside its landing (look.json under): a crack, a ring of dust or of
     * flames; for a heavy one alone, by its weight or by how it came out (a critical, the blow that ends a life). Null: nothing.
     */
    String under(String landing, dev.fragment.rpg.stage.Blow blow) {
        if (landing == null || blow == null || landing.equals("about")) return null;
        boolean heavy = blow.heavy || blow.result == dev.fragment.rpg.stage.Blow.Result.CRIT || blow.result == dev.fragment.rpg.stage.Blow.Result.KILL;
        JsonObject by = look.has("under") ? look.getAsJsonObject("under") : null;
        return heavy && by != null && by.has(landing) ? by.get(landing).getAsString() : null;
    }

    /** The landing of a move that has none: what comes of it shows by itself (a wall that rises, slabs that come round a body). */
    static final String NOTHING = "none";

    /**
     * What a hit lands as: the system or prop actions.json names for the skill (a cue's asset); else this file's for
     * the unit that strikes and its move, which the action the cue belongs to names; else the element's. aid: the move
     * lands on its own side, so it is no blow (look.json effects.aid).
     */
    String landing(String asset, Beat action, String element, boolean aid) {
        return landing(asset, action, element, aid, false);
    }

    /** The same, and whether the one it lands on has just stood up again: that is seen, whatever else it was given (aid.rises). */
    String landing(String asset, Beat action, String element, boolean aid, boolean rises) {
        if (aid && rises) return effect("aid", "rises");
        if (asset != null) return asset;
        if (aid) {                              // on its own side: by the move's name, else its element's
            JsonObject by = look.getAsJsonObject("effects").getAsJsonObject("aid");
            boolean named = action != null && action.move != null && !action.move.equals("about") && by.has(action.move);
            return named ? by.get(action.move).getAsString() : effect("aid", element);
        }
        String own = action == null || action.unit == null ? null : lands(action.unit.name, action.move);
        return own != null ? own : effect("land", element);
    }

    /** So long after a picture that stands round a body no other is stood round it, ms: two at once cannot be read (a spell's own, and a card's with it). */
    static final int APART = 600;

    /** What is seen round the one who gives as a move lands on its friends (look.json effects.gives, by the move's name); null: nothing. */
    String gives(Beat action) {
        JsonObject by = look.getAsJsonObject("effects").getAsJsonObject("gives");
        return action == null || action.move == null || action.move.equals("about") || !by.has(action.move) ? null : by.get(action.move).getAsString();
    }

    /**
     * What a mend's number shows by itself (effects.heal): a small mend, where nothing else says that he is mended (a potion, Grit, a
     * card, what a blow is answered with). Null where a picture that stands round him comes with it: a move's own, an evolution's.
     */
    String mends(dev.fragment.rpg.stage.Segment seg, Cue c) {
        if (seg != null) {
            for (Cue o : seg.cues) {
                if (o.unit != c.unit || o.kind != Cue.Kind.EFFECT || !o.what.equals("land") || o.at < c.at - 900 || o.at > c.at + 700) continue;
                Beat act = seg.action(o.at);
                Prop.Def d = Prop.def(landing(o.asset, act, o.text, act != null && act.unit != null && act.unit.side == o.unit.side));
                if (d != null && d.round() > 0) return null;
            }
        }
        return effect("heal", null);
    }

    /** How long an effect role's system may play, in seconds; 0 for as authored. */
    float seconds(String role) {
        JsonObject s = look.getAsJsonObject("seconds");
        return s.has(role) ? s.get(role).getAsFloat() : 0f;
    }

    /** The sound of a hit that lands as this system or prop (look.json sounds.lands); null: its element's. */
    String landSound(String landing) {
        JsonObject snd = sounds();
        JsonObject by = snd.has("lands") ? snd.getAsJsonObject("lands") : null;
        return by != null && landing != null && !landing.equals("about") && by.has(landing) ? by.get(landing).getAsString() : null;
    }

    /** How loud a role's sound plays, 1 as authored (look.json sounds.volume). */
    float volume(String role) {
        JsonObject snd = sounds();
        JsonObject by = snd.has("volume") ? snd.getAsJsonObject("volume") : null;
        return by != null && role != null && !role.equals("about") && by.has(role) ? by.get(role).getAsFloat() : 1f;
    }

    /** A sound for a cue's role, by element or keyword; null for none. */
    String sound(String role, String key) {
        JsonObject snd = sounds();
        if (role.equals("lands") || role.equals("volume") || !snd.has(role)) return null;
        JsonElement e = snd.get(role);
        if (e.isJsonPrimitive()) return e.getAsString();
        JsonObject by = e.getAsJsonObject();
        if (key != null && by.has(key)) return by.get(key).getAsString();
        return by.has("plain") ? by.get("plain").getAsString() : null;
    }

    /** The damage cause whose number colour stands for an element. */
    String cause(String element) {
        JsonObject c = look.getAsJsonObject("causes");
        return element != null && c.has(element) ? c.get(element).getAsString() : "Physical";
    }

    // ---- the interface kit (look.json "kit"): what the fight's interface shows for a unit, a class and a move

    private JsonObject kit(String part) {
        JsonObject k = look.has("kit") ? look.getAsJsonObject("kit") : null;
        return k != null && k.has(part) && k.get(part).isJsonObject() ? k.getAsJsonObject(part) : new JsonObject();
    }

    /** True: a creature's face is the game's own picture of it. False: its plain mark. */
    boolean portraits() {
        JsonObject k = look.has("kit") ? look.getAsJsonObject("kit") : null;
        return k == null || !k.has("portraits") || k.get("portraits").getAsBoolean();
    }

    /**
     * A creature's head in the game's own 128 px picture of it, by its role: x, y and the side of a square. Null: its
     * whole picture is shown.
     */
    int[] head(String role) {
        JsonObject h = kit("heads");
        if (role == null || !h.has(role) || !h.get(role).isJsonArray()) return null;
        var a = h.getAsJsonArray(role);
        return new int[]{a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt()};
    }

    /** Who draws a blow's number: the interface, over the body (kit.numbers "hud"), or the game itself ("game"). */
    boolean ownNumbers() {
        JsonObject kit = look.has("kit") ? look.getAsJsonObject("kit") : null;
        return kit != null && kit.has("numbers") && "hud".equals(kit.get("numbers").getAsString());
    }

    /** Where an enemy's next move is shown while the player chooses: over its head (kit.intents "heads"), or first on its row of the list ("list"). */
    boolean intentsOverHeads() {
        JsonObject kit = look.has("kit") ? look.getAsJsonObject("kit") : null;
        return kit == null || !kit.has("intents") || !"list".equals(kit.get("intents").getAsString());
    }

    /** Whether a move's die is shown as a stone in its dish (kit.dice), or in words on the ribbon as it was until 0.8.3. */
    boolean dice() {
        JsonObject kit = look.has("kit") ? look.getAsJsonObject("kit") : null;
        return kit == null || !kit.has("dice") || kit.get("dice").getAsBoolean();
    }

    /** Whether a scene tells of an enemy on a card and a crest of our own (kit.titles), or in the game's event title as it did until 0.9.0. */
    boolean titles() {
        JsonObject kit = look.has("kit") ? look.getAsJsonObject("kit") : null;
        return kit == null || !kit.has("titles") || kit.get("titles").getAsBoolean();
    }

    /** Whether a pick, an event and a night's station are shown as pages (kit.pages), or on the bar's cells as they were until 0.7. */
    boolean pages() {
        JsonObject kit = look.has("kit") ? look.getAsJsonObject("kit") : null;
        return kit == null || !kit.has("pages") || kit.get("pages").getAsBoolean();
    }

    /** How the game's own pictures are shown: not at all, whole, or cut to the head where look.json names one. */
    BattleHud.Pics pics() {
        if (!portraits()) return BattleHud.Pics.NONE;
        for (String key : kit("heads").keySet()) if (!key.equals("about")) return BattleHud.Pics.HEADS;
        return BattleHud.Pics.WHOLE;
    }

    /** The plain mark for a kind of creature, by the rules' name: one of the kit's Mark_ textures. */
    String mark(String rulesName) {
        JsonObject m = kit("marks");
        return "Mark_" + (rulesName != null && m.has(rulesName) ? m.get(rulesName).getAsString() : "Skull");
    }

    /**
     * The kit's picture for a choice of the road (look.json kit.road: a door by its tell, a rest, a potion, the way on),
     * by the road's own name for it (Road.Choice.picture). The kit's stand-ins until the art pass paints the road's own.
     */
    String roadPiece(String picture) {
        JsonObject r = kit("road");
        return picture != null && r.has(picture) ? r.get(picture).getAsString() : "Skill_Lock";
    }

    /** A class's mark (Face_Mage), or null if look.json names none. */
    String classFace(String className) {
        JsonObject f = kit("faces");
        return className != null && f.has(className) ? f.get(className).getAsString() : null;
    }

    /** A move's key in the kit (Frost Bolt is FrostBolt), or null for a move with no picture yet. */
    String moveKey(String move) {
        JsonObject m = kit("moves");
        return move != null && m.has(move) ? m.get(move).getAsString() : null;
    }

    /**
     * A move's key in the kit for one kind of unit, by its rules' name (a class or a creature): look.json kit.unitMoves
     * where it names one (a Warrior's Strike is a blade, the Mage's keeps her staff), else the move's own.
     */
    String moveKey(String unit, String move) {
        JsonObject u = kit("unitMoves");
        if (unit != null && move != null && u.has(unit) && u.get(unit).isJsonObject()) {
            JsonObject m = u.getAsJsonObject(unit);
            if (m.has(move)) return m.get(move).getAsString();
        }
        return moveKey(move);
    }

    double num(String key, double def) {
        return stage.has(key) ? stage.get(key).getAsDouble() : def;
    }

    /** One of the switches of what the evolutions bring (stage.json forms). */
    double form(String key) {
        return stage.has("forms") && stage.getAsJsonObject("forms").has(key) ? stage.getAsJsonObject("forms").get(key).getAsDouble() : 0;
    }

    JsonObject camera() {
        return stage.getAsJsonObject("camera");
    }

    static double[] pair(JsonElement e) {
        var a = e.getAsJsonArray();
        return new double[]{a.get(0).getAsDouble(), a.get(1).getAsDouble()};
    }
}
