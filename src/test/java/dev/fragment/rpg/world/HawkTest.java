package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.growth.Scenes;
import dev.fragment.rpg.stage.EvolvedTest;
import dev.fragment.rpg.stage.Extras;
import dev.fragment.rpg.stage.Forms;
import dev.fragment.rpg.stage.Stage;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;

/**
 * The bird of the Fire Hawk (design/render/hawk5.py; its film of Dec 23 showed the game's plain brown one). It is one bird: what flies to a
 * body is what sits on it, and what sat there is what leaps to the next, with no jump between; and it sits on a body, never in it.
 */
class HawkTest {
    private static final Forms FORMS = Forms.defaults();
    private static final Forms.Shot FLIES = FORMS.shot("hawk");
    private static final Forms.Guest SITS = FORMS.guest("hawk");
    private static final Look LOOK = Look.load();

    @Test
    void itIsABirdOfOurOwnAndTheSameOneAllTheWay() throws IOException {
        assertTrue(FLIES.model().startsWith("Rpg_") && FLIES.model().equals(SITS.model()) && FLIES.size() == SITS.size(), FLIES + " is not " + SITS);
        JsonObject asset = PropAssetsTest.read(PropAssetsTest.MODELS.resolve(FLIES.model() + ".json"));
        assertTrue(asset.has("Light"), "a bird of fire with no light of its own");
        JsonObject model = PropAssetsTest.read(PropAssetsTest.COMMON.resolve(asset.get("Model").getAsString()));
        for (JsonElement e : asset.getAsJsonArray("Particles")) {
            JsonObject p = e.getAsJsonObject();
            assertEquals(Set.of("SystemId", "TargetNodeName"), p.keySet(), "a key his client has never read");
            assertTrue(Files.exists(Path.of("assets/Server/Particles/FragmentRPG/Forms", p.get("SystemId").getAsString() + ".particlesystem")), p.toString());
            assertNotNull(node(model.getAsJsonArray("nodes"), p.get("TargetNodeName").getAsString()), "no " + p);
        }
        // its flight ends where its coming begins, and it sets out from the height it sits at: the numbers of forms.json are the model's
        double[] body = place(node(model.getAsJsonArray("nodes"), "Bird").getAsJsonObject("position"));
        JsonObject on = PropAssetsTest.read(PropAssetsTest.COMMON.resolve(asset.getAsJsonObject("AnimationSets").getAsJsonObject("On").getAsJsonArray("Animations").get(0).getAsJsonObject().get("Animation").getAsString()));
        double[] first = place(on.getAsJsonObject("nodeAnimations").getAsJsonObject("Bird").getAsJsonArray("position").get(0).getAsJsonObject().getAsJsonObject("delta"));
        assertEquals(FLIES.sits()[0], (body[2] + first[2]) / 64, 0.02, "how far before its place");
        assertEquals(FLIES.sits()[1], (body[1] + first[1]) / 64, 0.02, "how far over it");
        assertEquals(FLIES.sits()[2], body[1] / 64, 0.02, "how high its middle is as it sits");
    }

    /** Every scene of the evolution on the board: never two of it, it passes from its flight into its seat and back with no moment between, and takes no step a bird could not fly. */
    @Test
    void oneBirdFliesSitsAndLeapsOn() {
        int[] seen = {0, 0};
        List<String> wrong = new ArrayList<>();
        for (Scenes.One o : Scenes.all()) {
            if (!o.forms().contains("Fire Hawk") || o.forms().size() > 1 || !o.cards().isEmpty()) continue;       // (Twin Flame sends two)
            Board[] board = {null};
            double[][] was = {null};
            Extras.Shown[] last = {null};
            EvolvedTest.play(o, null, f -> board[0] = new Board(LOOK, f.party, f.foes, false), (step, seg) -> {
                board[0].begin(seg);
                board[0].to(seg.length + (step.equals("end") ? 3000 : 0), b -> {
                    List<Extras.Shown> birds = b.extras.shown(b.now, b).stream().filter(s -> s.model().equals(FLIES.model())).toList();
                    if (birds.size() > 1) wrong.add(o + ", " + step + " " + b.now + ": " + birds.size() + " birds");
                    if (birds.isEmpty()) {
                        was[0] = null;
                        last[0] = null;
                        return;
                    }
                    Extras.Shown s = birds.get(0);
                    boolean flies = s.clip().equals("Fly");
                    // where the middle of its body is: its flight is told by it, its seat by its feet, and as it comes it is on its way between the two
                    double k = flies ? 0 : s.clip().equals("On") ? Math.min(1, (b.now - s.began()) / 370.0) : 1, before = FLIES.sits()[0], over = FLIES.sits()[1], high = FLIES.sits()[2];
                    double[] now = {s.at()[0] - (flies ? 0 : before * (1 - k)), s.at()[1], s.at()[2] + (flies ? 0 : over + (high - over) * k)};
                    if (was[0] == null && !flies) wrong.add(o + ", " + step + " " + b.now + ": it sits there out of nothing");
                    if (was[0] != null) {
                        double far = Math.sqrt(Math.pow(now[0] - was[0][0], 2) + Math.pow(now[1] - was[0][1], 2) + Math.pow(now[2] - was[0][2], 2));
                        boolean changes = flies != last[0].clip().equals("Fly");
                        if (changes) seen[flies ? 1 : 0]++;
                        // it has pulled up by then: level, and with its back to where it will look
                        if (changes && !flies && (last[0].to()[0] < 0.99 || Math.abs(last[0].to()[2]) > 0.05 || s.to()[0] != -1)) wrong.add(o + ", " + step + " " + b.now + ": it lands from " + java.util.Arrays.toString(last[0].to()));
                        if (far > (changes && !flies ? 0.45 : 2.6)) wrong.add(o + ", " + step + " " + b.now + ": from " + last[0].clip() + " to " + s.clip() + " it jumps " + String.format("%.2f", far));
                    }
                    was[0] = now;
                    last[0] = s;
                });
            });
        }
        assertEquals(List.of(), wrong);
        assertTrue(seen[0] >= 3 && seen[1] >= 1, "it came to sit " + seen[0] + " times and leapt on " + seen[1] + " times");
    }

    /** Whoever can stand on the other side has a place for it: over its middle, on its body and not beside it, at the eye's side if at any. */
    @Test
    void everyBodyIsSatOnAndNotIn() throws IOException {
        Set<String> units = new TreeSet<>();
        JsonObject all = PropAssetsTest.read(Path.of("src/main/resources/rpg/clips.json")).getAsJsonObject("units");
        for (String name : all.keySet()) {
            JsonArray b = all.getAsJsonObject(name).getAsJsonArray("box");
            if (b == null) continue;
            units.add(name);
            Stage.Size box = new Stage.Size(b.get(0).getAsDouble(), b.get(1).getAsDouble(), b.get(2).getAsDouble(), b.get(3).getAsDouble());
            for (String who : List.of(name, "somebody new")) {
                double[] on = FORMS.perch(who, box);
                assertTrue(on[0] < box.nose() && on[0] > -box.tail(), name + " is sat on " + on[0] + " blocks ahead of its feet");
                assertTrue(on[1] >= 0 && on[1] <= box.halfWide(), name + " is sat on " + on[1] + " blocks to its side");
                assertTrue(on[2] >= 0.5 * box.tall() && on[2] <= 1.25 * box.tall(), name + " is sat on at " + on[2] + " of " + box.tall());
            }
        }
        assertEquals(units, new TreeSet<>(FORMS.perches()), "a body with no place of its own, or a place with no body (tools/forms_rpg.py, PERCHES)");
    }

    private static double[] place(JsonObject o) {
        return new double[]{o.get("x").getAsDouble(), o.get("y").getAsDouble(), o.get("z").getAsDouble()};
    }

    private static JsonObject node(JsonArray nodes, String name) {
        for (JsonElement e : nodes) {
            JsonObject o = e.getAsJsonObject();
            if (o.get("name").getAsString().equals(name)) return o;
            JsonObject in = o.has("children") ? node(o.getAsJsonArray("children"), name) : null;
            if (in != null) return in;
        }
        return null;
    }
}
