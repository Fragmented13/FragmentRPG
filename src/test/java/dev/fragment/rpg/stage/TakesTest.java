package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.rules.growth.Scenes;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

import org.junit.jupiter.api.Test;

/**
 * The forms' takes (rpg/takes.json, /rpg check 26): every form has one, it can be played, and it shows what the form shows now.
 * {@code mvn -o test -Dtest=TakesTest -Dtakes.write=true} writes the file anew from the model's scenes; do that whenever a row of
 * rpg/forms.json changes and this test says so.
 */
class TakesTest {
    private static final Path FILE = Path.of("src", "main", "resources", "rpg", "takes.json");
    /** Longer than this no scene is chosen, ms. */
    private static final int LONG = 16_000;

    /** One scene, told: whom it is for, and its steps to the last from which anything comes. */
    private static final class Told {
        final List<Unit> all = new ArrayList<>();
        final List<String> party = new ArrayList<>();
        final StringBuilder foes = new StringBuilder();
        final JsonArray hp = new JsonArray();
        final List<Segment> steps = new ArrayList<>();

        Told(Scenes.One o, String hero) {
            EvolvedTest.play(o, null, Clips.defaults().armed(hero), this::cast, (name, seg) -> {
                if (!name.equals("end")) steps.add(seg);
            });
            while (!steps.isEmpty() && steps.get(steps.size() - 1).cues.isEmpty()) steps.remove(steps.size() - 1);
        }

        private void cast(Fight f) {
            for (Unit u : f.party) party.add(u.name);
            for (Unit u : f.foes) foes.append(u.rank == UnitDef.Rank.BACK ? 'b' : 'f');
            all.addAll(f.party);
            all.addAll(f.foes);
            for (Unit u : all) {
                JsonArray h = new JsonArray();
                h.add(u.hp);
                h.add(u.maxHp);
                hp.add(h);
            }
        }

        int ms() {
            return steps.stream().mapToInt(s -> s.length).sum();
        }

        /** What of a form's own is to be seen, by kind and look. */
        Set<String> own() {
            return TakesTest.own(steps);
        }

        double worth() {
            Set<String> seen = new HashSet<>();
            for (Segment s : steps) {
                for (Cue c : s.cues) {
                    boolean mine = switch (c.kind) {
                        case SHOT, GUEST, LINK, MOTE, BODY, SKY -> !Set.of("goes", "off", "back").contains(c.what);
                        case GROUND -> c.what.equals("lay");
                        case WORN -> c.what.equals("on");
                        case MOVE -> !Set.of("dash", "home", "knockback", "sidestep", "arrive", "drops", "free").contains(c.what);
                        default -> false;
                    };
                    if (mine) seen.add(c.kind + " " + (c.kind == Cue.Kind.MOVE || c.kind == Cue.Kind.GUEST ? c.what : "") + " " + c.text);
                }
            }
            return 3 * seen.size() + 0.4 * all.size() - ms() / 3000.0;
        }

        JsonObject write(Growth.Form form, String tells, String scene) {
            JsonObject o = new JsonObject();
            o.addProperty("cls", form.cls);
            o.addProperty("of", form.base);
            o.addProperty("tells", tells);
            o.addProperty("scene", scene);
            JsonArray band = new JsonArray(), all_ = new JsonArray();
            party.forEach(band::add);
            o.add("party", band);
            o.addProperty("foes", foes.toString());
            o.add("hp", hp);
            for (Segment s : steps) {
                JsonObject x = new JsonObject();
                JsonArray beats = new JsonArray(), cues = new JsonArray();
                for (Beat b : s.beats) beats.add(Takes.write(b, all));
                for (Cue c : s.cues) cues.add(Takes.write(c, all));
                x.addProperty("ms", s.length);
                x.add("beats", beats);
                x.add("cues", cues);
                all_.add(x);
            }
            o.add("steps", all_);
            return o;
        }
    }

    static Set<String> own(List<Segment> steps) {
        Set<String> out = new TreeSet<>();
        for (Segment s : steps) {
            for (Cue c : s.cues) {
                switch (c.kind) {
                    case SHOT, GUEST, LINK, BODY, SKY -> out.add(c.kind + " " + c.what + " " + c.text + " " + c.word);
                    default -> { }
                }
            }
        }
        return out;
    }

    private static Map<String, List<Scenes.One>> scenes() {
        Map<String, List<Scenes.One>> by = new HashMap<>();
        for (Scenes.One o : Scenes.all()) if (o.forms().size() == 1 && o.cards().isEmpty()) by.computeIfAbsent(o.forms().iterator().next(), k -> new ArrayList<>()).add(o);
        return by;
    }

    /** The file as it would be written now. */
    private static String fresh() {
        Gson gson = new GsonBuilder().disableHtmlEscaping().serializeNulls().create();
        Forms forms = Forms.defaults();
        StringBuilder b = new StringBuilder("{\n \"about\": \"A short scene of each evolution, cue by cue, for /rpg check 26 (dev.fragment.rpg.stage.Takes has how a line reads). "
                + "Written by TakesTest (-Dtakes.write=true) from the scenes of the rules' own checks; never edited by hand.\",\n \"takes\": {\n");
        Map<String, List<Scenes.One>> by = scenes();
        int n = 0;
        for (Growth.Form form : Rehearsal.forms(RulesData.defaults())) {
            Told best = null;
            String scene = null;
            for (Scenes.One o : by.getOrDefault(form.id, List.of())) {
                Told t = new Told(o, form.cls);
                if (!t.party.get(0).equals(form.cls) || t.ms() > LONG || best != null && t.worth() <= best.worth()) continue;
                best = t;
                scene = o.toString();
            }
            assertTrue(best != null, form.id + " has no scene to be filmed in");
            JsonObject o = best.write(form, forms.of(form.id).tells(), scene);
            JsonArray steps = o.remove("steps").getAsJsonArray();
            String head = gson.toJson(o);
            b.append(n++ == 0 ? "" : ",\n").append("  ").append(gson.toJson(form.id)).append(": ").append(head, 0, head.length() - 1).append(", \"steps\": [");
            for (int i = 0; i < steps.size(); i++) b.append(i == 0 ? "\n   " : ",\n   ").append(gson.toJson(steps.get(i)));
            b.append("]}");
        }
        return b.append("\n }\n}\n").toString();
    }

    @Test
    void everyFormHasItsTakeAndItShowsWhatTheFormShowsNow() throws Exception {
        if (Boolean.getBoolean("takes.write")) Files.writeString(FILE, fresh(), StandardCharsets.UTF_8);
        Takes takes = Boolean.getBoolean("takes.write") ? Takes.parse(com.google.gson.JsonParser.parseString(Files.readString(FILE)).getAsJsonObject()) : Takes.load();
        Map<String, Scenes.One> byName = new HashMap<>();
        for (Scenes.One o : Scenes.all()) byName.put(o.toString(), o);
        List<String> old = new ArrayList<>();
        List<Growth.Form> forms = Rehearsal.forms(RulesData.defaults());
        assertEquals(forms.stream().map(f -> f.id).toList(), takes.all().stream().map(Takes.Take::form).toList());
        int longest = 0, all = 0;
        for (Takes.Take t : takes.all()) {
            assertEquals(t.cls(), t.party().get(0), t.form() + " is cast by the player's own hero");
            assertTrue(t.party().size() <= 4 && t.foes().length() <= 4, t.form());
            assertTrue(t.ms() >= 1000 && t.ms() <= LONG, t.form() + " takes " + t.ms() + " ms");
            Told now = new Told(byName.get(t.scene()), t.cls());
            List<Segment> played = t.segments(now.all.subList(0, now.party.size()), now.all.subList(now.party.size(), now.all.size()), false);
            if (!own(played).equals(now.own())) old.add(t.form());
            longest = Math.max(longest, t.ms());
            all += t.ms();
        }
        assertEquals(List.of(), old, "these show something else now: mvn -o test -Dtest=TakesTest -Dtakes.write=true writes them anew");
        System.out.println("TakesTest: " + takes.all().size() + " takes, " + all / 1000 + " s together, the longest " + longest + " ms, " + Files.size(FILE) / 1024 + " KB");
    }

    @Test
    void aCueComesBackAsItWas() {
        Takes.Take t = Takes.load().find("Meteor").get(0);
        Scenes.One scene = Scenes.all().stream().filter(o -> o.toString().equals(t.scene())).findFirst().orElseThrow();
        Told now = new Told(scene, t.cls());
        List<Segment> back = Takes.parse(root("Meteor", now.write(form("Meteor"), "", t.scene()))).all().get(0).segments(now.all.subList(0, now.party.size()), now.all.subList(now.party.size(), now.all.size()), false);
        assertEquals(now.steps.size() + 1, back.size());
        for (int i = 0; i < now.steps.size(); i++) {
            assertEquals(now.steps.get(i).lines(), back.get(i).lines());
            assertEquals(now.steps.get(i).length, back.get(i).length);
            assertEquals(now.steps.get(i).beats.toString(), back.get(i).beats.toString());
        }
    }

    @Test
    void aTakeIsFoundByItsFormItsSpellItsClassOrWithAll() {
        Takes t = Takes.load();
        assertEquals(List.of("Fire Hawk"), t.find(" fire hawk ").stream().map(Takes.Take::form).toList());
        assertEquals(3, t.find("Fireball").size());
        assertEquals(RulesData.defaults().growth().forms().stream().filter(f -> f.cls.equals("Mage")).count(), t.find("mage").size());
        assertEquals(t.all(), t.find("ALL"));
        assertTrue(t.find("").isEmpty() && t.find("Fireball 2").isEmpty());
    }

    private static Growth.Form form(String id) {
        return RulesData.defaults().growth().forms().stream().filter(f -> f.id.equals(id)).findFirst().orElseThrow();
    }

    private static JsonObject root(String form, JsonObject take) {
        JsonObject takes = new JsonObject(), root = new JsonObject();
        takes.add(form, take);
        root.add("takes", takes);
        return root;
    }
}
