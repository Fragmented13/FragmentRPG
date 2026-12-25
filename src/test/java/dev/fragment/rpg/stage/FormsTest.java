package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.growth.Grew;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.rules.growth.Mark;
import dev.fragment.rpg.rules.growth.Thing;
import dev.fragment.rpg.rules.growth.Words;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;

/**
 * The rows of rpg/forms.json (Dec 22): one for each evolution, every look it names is there, every state of the rules has
 * something that stands for it, and no two evolutions of a spell look the same.
 */
class FormsTest {
    private static final Forms F = Forms.defaults();
    private static final Growth GROWTH = RulesData.defaults().growth();

    /** Model assets of the game's own that a row may name: each was read in Assets.zip (docs/tech-notes.md; creatures.json of Dec 21 has the creatures). */
    private static final Set<String> GAMES = Set.of("Arrow_Crude", "Fireball", "Ability_ChargedShot_Bolt", "Eye_Void_Blast", "Emberwulf");
    /** What a landing may be: a prop of ours that is no trial, or a particle system of the game's as look.json names them. */
    private static final Set<String> SYSTEMS = systems();
    /** Where a look may lie, beside a rank's own word. */
    private static final Set<String> PLACES = Set.of("spot", "around", "ahead", "rank", "side", "before", "line", "front", "back", "beside", "across");
    /** Where somebody beside the band may stand. */
    private static final Set<String> SEATS = Set.of("front", "beside", "middle", "before", "over", "perch", "rank", "near");

    private static Set<String> systems() {
        try {
            Set<String> out = new HashSet<>();
            collect(JsonParser.parseString(Files.readString(Path.of("src/main/resources/rpg/look.json"))).getAsJsonObject().get("effects"), out);
            for (String prop : JsonParser.parseString(Files.readString(Path.of("src/main/resources/rpg/props.json"))).getAsJsonObject().keySet()) if (prop.startsWith("Rpg_Prop_")) out.add(prop);
            return out;
        } catch (java.io.IOException e) {
            throw new IllegalStateException(e);
        }
    }

    private static void collect(JsonElement e, Set<String> out) {
        if (e.isJsonPrimitive()) out.add(e.getAsString());
        else if (e.isJsonObject()) for (Map.Entry<String, JsonElement> x : e.getAsJsonObject().entrySet()) if (!x.getKey().equals("about")) collect(x.getValue(), out);
    }

    /** Every line there is, with where it stands. */
    private static Map<String, List<Forms.Line>> lines() {
        Map<String, List<Forms.Line>> out = new java.util.LinkedHashMap<>();
        for (Forms.Row r : F.rows()) {
            r.slots().forEach((k, v) -> out.put(r.id() + "." + k, v));
            r.on().forEach((k, v) -> out.put(r.id() + ".on." + k, v));
            if (!r.holds().isEmpty()) out.put(r.id() + ".holds", r.holds());
        }
        F.kinds().forEach((k, v) -> out.put("kinds." + k, v));
        out.put("holds", F.plain());
        return out;
    }

    @Test
    void everyEvolutionHasARowThatSaysHowItIsKnown() {
        Set<String> forms = new TreeSet<>(), said = new HashSet<>();
        for (Growth.Form f : GROWTH.forms()) {
            forms.add(f.id);
            Forms.Row r = F.of(f.id);
            assertNotNull(r, "no row for " + f.id);
            assertEquals(f.base, r.of(), f.id + " is a form of");
            assertTrue(r.tells() != null && r.tells().length() > 40, f.id + ": by what is it told apart?");
            assertTrue(said.add(r.tells()), f.id + " is told apart by what another is");
        }
        assertEquals(92, forms.size());
        for (Forms.Row r : F.rows()) {
            if (r.of() != null) assertTrue(forms.contains(r.id()), r.id() + " is no evolution");
            else assertTrue(GROWTH.card(r.id()) != null || GROWTH.trophies().stream().anyMatch(t -> t.name.equals(r.id())), r.id() + " is no card and no trophy");
        }
    }

    /** Whether anybody of the band has a loop for this pose. */
    private static boolean band(String role) {
        dev.fragment.rpg.rules.Unit u = dev.fragment.rpg.rules.Unit.hero(dev.fragment.rpg.rules.Rules.play(), dev.fragment.rpg.rules.RulesData.defaults().hero("Warrior"), 5);
        Clips.Clip c = Clips.defaults().of(u, role, null, 0);
        return c != null && c.loops();
    }

    @Test
    void everyLookThatIsNamedIsThere() {
        Set<String> grounds = Grounds.load().looks().keySet(), worn = Wear.load(false).looks().keySet(), motes = Motes.load().looks().keySet();
        List<String> wrong = new ArrayList<>();
        lines().forEach((where, all) -> {
            for (Forms.Line l : all) {
                boolean ok = switch (l.does()) {
                    case "ground" -> grounds.contains(l.look()) && (l.where() == null || PLACES.contains(l.where()));
                    case "worn" -> worn.contains(l.look());
                    case "mote" -> motes.contains(l.look());
                    case "link" -> F.rope(l.look()) != null;
                    case "shot" -> F.shot(l.look()) != null && Paths.SHOTS.contains(l.where() == null ? "straight" : l.where());
                    case "guest" -> (l.look() == null || F.guest(l.look()) != null) && SEATS.contains(l.where());
                    case "move" -> Paths.WAYS.contains(l.where());
                    case "body" -> l.where().equals("grow") ? l.size() > 0 : l.where().equals("pose") ? band(l.look()) : l.where().equals("tint")
                            && Files.exists(Path.of("assets/Server/Entity/Effects/FragmentRPG/FragmentRPG_Look_" + Character.toUpperCase(l.look().charAt(0)) + l.look().substring(1) + ".json"));
                    case "hit" -> SYSTEMS.contains(l.look());
                    case "sky" -> l.look().equals("beat") || l.look().equals("hour") && l.size() >= 0 && l.size() <= 24;
                    default -> true;
                };
                if (!ok) wrong.add(where + ": " + l.does() + " " + l.look() + " " + l.where());
            }
        });
        assertTrue(wrong.isEmpty(), "named and not there: " + wrong);
        for (Forms.Shot s : F.shots()) assertTrue(model(s.model()), "no model " + s.model() + " for the shot " + s.word());
        for (Forms.Guest g : F.guests()) assertTrue(model(g.model()), "no model " + g.model() + " for " + g.word());
        for (Forms.Rope r : F.ropes()) for (String bead : r.models()) assertTrue(model(bead), "no model " + bead + " for the line " + r.word());
        // a painting of ours plays a clip its model has; a game's creature one that was read (creatures.json of Dec 21)
        for (Forms.Shot s : F.shots()) assertTrue(s.clip() == null ? !s.painted() : clips(s.model()).contains(s.clip()), s.word() + " has no clip " + s.clip());
        for (Forms.Rope r : F.ropes()) for (String bead : r.models()) assertTrue(r.clip() == null ? !r.painted() : clips(bead).contains(r.clip()), r.word() + " has no clip " + r.clip());
        for (Forms.Guest g : F.guests()) {
            assertTrue(g.clips().containsKey("idle"), g.word() + " stands without a clip");
            g.clips().forEach((when, clip) -> {
                for (int i = 1; i <= Math.max(1, when.equals("idle") ? g.steps() : 1); i++) {
                    String name = when.equals("idle") && g.steps() > 0 ? clip + i : clip;
                    assertTrue(name.contains(":") || clips(g.model()).contains(name), g.word() + " has no clip " + name);
                }
            });
        }
    }

    /** The animation sets of a model asset: of ours, as its file has them; of the game's creature, as it was read. */
    private static Set<String> clips(String id) {
        if (id.equals("Emberwulf")) return Set.of("Idle", "Run", "Walk", "Spawn", "Laydown", "Death", "Hurt", "Howl", "Alerted");
        try {
            return JsonParser.parseString(Files.readString(Path.of("assets/Server/Models/" + id + ".json"))).getAsJsonObject().getAsJsonObject("AnimationSets").keySet();
        } catch (java.io.IOException e) {
            return Set.of();
        }
    }

    private static boolean model(String id) {
        return id != null && (GAMES.contains(id) || Files.exists(Path.of("assets/Server/Models/" + id + ".json")));
    }

    @Test
    void everyWordOfARowIsTheRules() {
        Set<String> events = new HashSet<>(), states = Holds.states();
        for (Grew.What w : Grew.What.values()) events.add(w.name());
        lines().forEach((where, all) -> {
            if (where.contains(".on.")) assertTrue(events.contains(where.substring(where.indexOf(".on.") + 4)), where + ": growth tells no such thing");
            if (where.startsWith("kinds.")) assertTrue(events.contains(where.substring(6)), where + ": growth tells no such thing");
            for (Forms.Line l : all) {
                if (where.endsWith("holds")) assertTrue(states.contains(l.holds()), where + ": nothing is called " + l.holds());
                if (where.endsWith("holds")) assertTrue(Set.of("ground", "worn", "guest", "link", "sky", "body", "move").contains(l.does()), where + ": " + l.does() + " does not stand");
                if (l.stays() != null) assertTrue(Set.of("fight", "round", "turn").contains(l.stays()) || l.stays().matches("[0-9]+"), where + ": stays " + l.stays());
                if (!where.endsWith("holds") && Set.of("ground", "worn", "guest", "link").contains(l.does())) assertNotNull(l.stays(), where + ": how long does the " + l.look() + " stay?");
            }
        });
    }

    @Test
    void whateverStandsInTheRulesCanBeSeen() {
        Set<String> shown = new HashSet<>();
        for (Forms.Line l : F.plain()) shown.add(l.holds());
        for (Thing.Kind k : Thing.Kind.values()) {
            if (k != Thing.Kind.GROUND && k != Thing.Kind.STANCE && k != Thing.Kind.SHUT) assertTrue(shown.contains(k.word), "nothing stands for a " + k.word);
        }
        for (Words.Ground g : Words.Ground.values()) assertTrue(shown.contains(g.word), "nothing lies there for " + g.word);
        for (Words.Stance s : Words.Stance.values()) assertTrue(shown.contains(s.word), "nothing stands for " + s.word);
        for (java.lang.reflect.Field f : Mark.class.getFields()) {
            if (f.getType() != String.class || !java.lang.reflect.Modifier.isStatic(f.getModifiers())) continue;
            try {
                assertTrue(F.signs().containsKey((String) f.get(null)), "how is the mark " + f.get(null) + " told?");
            } catch (IllegalAccessException e) {
                throw new AssertionError(e);
            }
        }
    }

    /** What is seen of a form with the sound off: its large pieces, not its numbers. */
    private static Set<String> seen(Forms.Row r) {
        Set<String> out = new TreeSet<>();
        List<Forms.Line> all = new ArrayList<>(r.holds());
        r.slots().values().forEach(all::addAll);
        r.on().values().forEach(all::addAll);
        for (Forms.Line l : all) {
            switch (l.does()) {
                case "ground", "worn", "guest", "link", "shot", "mote" -> out.add(l.does() + " " + l.look() + (l.where() == null ? "" : " " + l.where()));
                case "move", "body" -> out.add(l.does() + " " + l.where() + (l.look() == null ? "" : " " + l.look()));
                case "sky" -> out.add("sky " + l.look());
                default -> { }
            }
        }
        if (r.die() != null) out.add("die " + r.die());
        if (r.gap() > 0) out.add("throws");
        if (r.plan() != null && r.plan().has("reach")) out.add("reach " + r.plan().get("reach").getAsString());
        return out;
    }

    @Test
    void twoFormsOfASpellNeverLookTheSame() {
        for (Growth.Form a : GROWTH.forms()) {
            assertFalse(seen(F.of(a.id)).isEmpty(), a.id + " looks like the plain " + a.base);
            for (Growth.Form b : GROWTH.formsOf(a.base)) {
                if (a == b) continue;
                Set<String> only = new TreeSet<>(seen(F.of(a.id))), other = new TreeSet<>(seen(F.of(b.id)));
                only.removeAll(seen(F.of(b.id)));
                other.removeAll(seen(F.of(a.id)));
                assertFalse(only.isEmpty() && other.isEmpty(), a.id + " and " + b.id + " are seen as the same: " + seen(F.of(a.id)));
            }
        }
    }

    @Test
    void diceAreWrittenAndReadBack() {
        for (DiceShow d : List.of(DiceShow.thrown(10, 10, 3, 7, 12), DiceShow.of(DiceShow.What.TURNED, new DiceShow.Die(20, 5, DiceShow.How.PLAIN, 16)),
                DiceShow.of(DiceShow.What.CONTEST, DiceShow.Die.of(12, DiceShow.How.WINS), DiceShow.Die.of(-1, DiceShow.How.FAILS)))) {
            assertEquals(d, DiceShow.read(d.write()), d.write());
        }
        assertEquals("10 and 10 \u00b7 3 \u00b7 7 \u00b7 12", DiceShow.thrown(10, 10, 3, 7, 12).plain());
        assertEquals("16 turned to 5", DiceShow.read("turned 20:5:plain:16").plain());
        assertEquals("12 against no die", DiceShow.of(DiceShow.What.CONTEST, DiceShow.Die.of(12, DiceShow.How.WINS), DiceShow.Die.of(-1, DiceShow.How.FAILS)).plain());
        assertEquals(null, DiceShow.read("7 \u00b7 needs 6"));
        assertEquals(DiceShow.What.values().length, List.of(DiceShow.What.values()).stream().map(w -> w.name().toLowerCase(Locale.ROOT)).distinct().count());
    }
}
