package dev.fragment.rpg.rules;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The skills, classes and creatures the rules play with. Each comes from a data file that is a list of entries with a
 * name: the copy in this jar first, then any pack's copy laid over it, where an entry with a known name replaces that
 * entry and a new name adds one ({@link Source}). The world side finds the packs; this class only reads what it is handed.
 */
public final class RulesData {
    public static final String SKILLS = "rpg/skills.json", CLASSES = "rpg/classes.json", CREATURES = "rpg/creatures.json";

    /** The data files as read so far. Lay more over them, then {@link #build()}. */
    public static final class Source {
        private final Map<String, JsonObject> skills = new LinkedHashMap<>(), classes = new LinkedHashMap<>(), creatures = new LinkedHashMap<>();

        public Source skills(Reader r) {
            return lay(skills, r, "skills.json");
        }

        public Source classes(Reader r) {
            return lay(classes, r, "classes.json");
        }

        public Source creatures(Reader r) {
            return lay(creatures, r, "creatures.json");
        }

        private Source lay(Map<String, JsonObject> into, Reader r, String file) {
            JsonElement root = JsonParser.parseReader(r);
            if (root == null || !root.isJsonArray()) throw new IllegalArgumentException(file + " must be a list of entries");
            for (JsonElement e : root.getAsJsonArray()) {
                if (e == null || !e.isJsonObject()) continue;
                JsonObject o = e.getAsJsonObject();
                String name = Json.str(o, "name", null);
                if (name == null) throw new IllegalArgumentException(file + ": an entry has no name: " + o);
                into.put(name, o);          // a known name keeps its place in the list, so the order of the pool holds
            }
            return this;
        }

        /** Checks every entry and ties skills to the units that name them. Fails on the first entry that is wrong. */
        public RulesData build() {
            return new RulesData(this);
        }
    }

    /** This jar's three data files, ready to have packs laid over them. */
    public static Source source() {
        Source s = new Source();
        try (Reader a = open(SKILLS); Reader b = open(CLASSES); Reader c = open(CREATURES)) {
            s.skills(a).classes(b).creatures(c);
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read the rules' data files", e);
        }
        return s;
    }

    public static RulesData defaults() {
        return source().build();
    }

    private static Reader open(String file) {
        InputStream in = RulesData.class.getClassLoader().getResourceAsStream(file);
        if (in == null) throw new IllegalStateException(file + " is not in the jar");
        return new InputStreamReader(in, StandardCharsets.UTF_8);
    }

    private final Map<String, Skill> skills = new LinkedHashMap<>();
    private final Map<String, UnitDef> heroes = new LinkedHashMap<>(), allies = new LinkedHashMap<>(), enemies = new LinkedHashMap<>();
    private final Skill strike, daybreak;

    private RulesData(Source src) {
        for (JsonObject o : src.skills.values()) {
            Skill s = new Skill(o);
            skills.put(s.name, s);
        }
        strike = skill(Skill.STRIKE);
        Skill hold = null;
        for (Skill s : skills.values()) if (s.kind == Skill.Kind.HOLD && hold == null) hold = s;
        daybreak = hold;
        for (JsonObject o : src.classes.values()) {
            String seat = Json.str(o, "seat", "hero");
            if (seat.equals("hero")) put(heroes, new UnitDef(o, UnitDef.Seat.HERO, this::skill));
            else if (seat.equals("ally")) put(allies, new UnitDef(o, UnitDef.Seat.ALLY, this::skill));
            else throw new IllegalArgumentException(Json.str(o, "name", "?") + ": seat is \"" + seat + "\"; it can be: hero, ally");
        }
        for (JsonObject o : src.creatures.values()) put(enemies, new UnitDef(o, UnitDef.Seat.ENEMY, this::skill));
    }

    private static void put(Map<String, UnitDef> into, UnitDef d) {
        into.put(d.name, d);
    }

    /** There is a skill of this name. */
    public boolean has(String name) {
        return name != null && skills.containsKey(name);
    }

    public Skill skill(String name) {
        Skill s = name == null ? null : skills.get(name);
        if (s == null) throw new IllegalArgumentException("no skill is named \"" + name + "\"");
        return s;
    }

    /** The free action every unit has. */
    public Skill strike() {
        return strike;
    }

    private volatile dev.fragment.rpg.rules.growth.Growth growth;

    /** (GROWTH) The forms, cards, knots and trophies: read, and checked, the first time they are asked for. */
    public dev.fragment.rpg.rules.growth.Growth growth() {
        dev.fragment.rpg.rules.growth.Growth g = growth;
        if (g == null) growth = g = dev.fragment.rpg.rules.growth.Growth.defaults(this);
        return g;
    }

    private volatile dev.fragment.rpg.rules.growth.Treasure treasure;

    /** (THINGS) What a won fight leaves: read, and checked, the first time it is asked for. */
    public dev.fragment.rpg.rules.growth.Treasure treasure() {
        dev.fragment.rpg.rules.growth.Treasure t = treasure;
        if (t == null) treasure = t = dev.fragment.rpg.rules.growth.Treasure.defaults(this);
        return t;
    }

    /** The roll of the Healer's class power: the first skill of the kind "hold"; null if the data has none. */
    public Skill daybreak() {
        return daybreak;
    }

    public UnitDef hero(String name) {
        return find(heroes, name, "class");
    }

    /** A creature in a party seat. */
    public UnitDef ally(String name) {
        return find(allies, name, "ally");
    }

    /** One of today's creatures, or one of the lands' own (FOES). */
    public UnitDef enemy(String name) {
        if (!enemies.containsKey(name)) {
            dev.fragment.rpg.rules.foes.Foes.Creature c = dev.fragment.rpg.rules.foes.Foes.defaults().creature(name);
            if (c != null) return c.def();
        }
        return find(enemies, name, "creature");
    }

    private static UnitDef find(Map<String, UnitDef> in, String name, String what) {
        UnitDef d = in.get(name);
        if (d == null) throw new IllegalArgumentException("no " + what + " is named \"" + name + "\"");
        return d;
    }

    public Collection<Skill> skills() {
        return Collections.unmodifiableCollection(skills.values());
    }

    /** The classes every run may play: the Ranger (needs RANGER) is not among them; hero("Ranger") reads her. */
    public Collection<UnitDef> heroes() {
        List<UnitDef> out = new ArrayList<>();
        for (UnitDef d : heroes.values()) if (d.needs == null) out.add(d);
        return Collections.unmodifiableList(out);
    }

    public Collection<UnitDef> allies() {
        return Collections.unmodifiableCollection(allies.values());
    }

    public Collection<UnitDef> enemies() {
        return Collections.unmodifiableCollection(enemies.values());
    }

    /** The normal enemies a stage can draw from, in the order of creatures.json. */
    public List<UnitDef> pool(int stage) {
        List<UnitDef> out = new ArrayList<>();
        for (UnitDef d : enemies.values()) if (d.role == UnitDef.Role.NORMAL && d.fromStage <= stage) out.add(d);
        return out;
    }

    /** The first creature with this role: the mini-boss or the boss of every act, for now. */
    public UnitDef lead(UnitDef.Role role) {
        for (UnitDef d : enemies.values()) if (d.role == role) return d;
        throw new IllegalStateException("creatures.json has no creature with the role " + role.name().toLowerCase(java.util.Locale.ROOT));
    }
}
