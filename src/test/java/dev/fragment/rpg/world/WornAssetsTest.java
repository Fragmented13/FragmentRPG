package dev.fragment.rpg.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.stage.Wear;
import org.junit.jupiter.api.Test;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * What a body can wear, as the pack has it (design/render/worn3.py writes the models, their clips and rpg/worn.json): every file is
 * there, a clip is as long as the data says, a loop closes on itself and begins where the coming ended, a thing waits deep under
 * the floor and ends with nothing showing.
 */
class WornAssetsTest {
    private static List<String> models(Wear.Look l) {
        return l.beast() ? List.of(l.model(), l.model() + "_Beast") : List.of(l.model());
    }

    private static List<String> loops(Wear.Look l) {
        List<String> out = new ArrayList<>();
        if (l.steps() == 0) out.add("Loop");
        for (int i = 1; i <= l.steps(); i++) out.add("Loop" + i);
        return out;
    }

    private static JsonObject clip(JsonObject asset, String name) throws IOException {
        JsonObject entry = asset.getAsJsonObject("AnimationSets").getAsJsonObject(name).getAsJsonArray("Animations").get(0).getAsJsonObject();
        assertEquals(0, entry.get("BlendingDuration").getAsDouble(), "a thing's rest pose is under the floor: its clip starts where its first key says");
        assertEquals(name.startsWith("Loop") || name.equals("Fly"), entry.get("Looping").getAsBoolean(), name);
        return PropAssetsTest.read(PropAssetsTest.COMMON.resolve(entry.get("Animation").getAsString()));
    }

    /** A shield's other clips: a blow is answered in under half a second and leaves it as its loop has it; it falls and breaks in pieces, and nothing of it stays. */
    private static void shield(Wear.Look l, JsonObject asset, JsonObject model, String id) throws IOException {
        assertEquals(3, l.steps(), id + ": whole, cracked, one plate");
        assertTrue(l.hit() <= 500 && l.fall() <= 800 && l.bursts() <= 800, id + " is not waited for");
        for (String name : List.of("Hit1", "Hit2", "Hit3", "Fall1", "Break", "Break1", "Off1")) {
            JsonObject c = clip(asset, name);
            int end = c.get("duration").getAsInt(), ms = name.startsWith("Hit") ? l.hit() : name.equals("Fall1") ? l.fall() : name.startsWith("Break") ? l.bursts() : l.off();
            assertEquals(ms, Math.round(end * 1000 / 60.0), id + " " + name);
            assertFalse(PropAssetsTest.pose(model, c, end / 3).isEmpty(), id + " " + name + " shows nothing");
            if (name.startsWith("Break") || name.startsWith("Off")) assertTrue(PropAssetsTest.pose(model, c, end).isEmpty(), id + " " + name + ": something still shows when it has gone");
            else meets(PropAssetsTest.pose(model, c, end), PropAssetsTest.pose(model, clip(asset, "Loop" + name.charAt(name.length() - 1)), 0), id + " " + name);
        }
        // what is left is told by how many of its plates stand: one of them at the last
        int whole = PropAssetsTest.pose(model, clip(asset, "Loop3"), 0).size(), last = PropAssetsTest.pose(model, clip(asset, "Loop1"), 0).size();
        assertTrue(last * 1.9 <= whole, id + ": " + last + " of its " + whole + " boxes are left at the last");
    }

    @Test
    void everythingWornIsInThePackAndLivesAsTheDataSays() throws IOException {
        Wear w = Wear.load(false);
        assertTrue(w.looks().size() >= 15);
        for (Wear.Look l : w.looks().values()) {
            assertTrue(List.of("feet", "head", "body", "whole").contains(l.at()), l.word());
            boolean boss = l.at().equals("whole");                  // what a boss wears from its half on: one body has it, and it comes in a scene of its own (moments.json); an elite's sign comes as the fight opens, with its word over it
            for (String id : models(l)) {
                JsonObject asset = PropAssetsTest.read(PropAssetsTest.MODELS.resolve(id + ".json"));
                assertFalse(asset.has("Light"), id + ": what is worn lights nothing");
                JsonObject model = PropAssetsTest.read(PropAssetsTest.COMMON.resolve(asset.get("Model").getAsString()));
                int nodes = 0;
                for (JsonElement n : model.getAsJsonArray("nodes")) nodes += PropAssetsTest.count(n.getAsJsonObject());
                assertTrue(nodes <= (boss ? 120 : 60), id + " has " + nodes + " nodes: it is worn by many at once");
                BufferedImage tex = ImageIO.read(PropAssetsTest.COMMON.resolve(asset.get("Texture").getAsString()).toFile());
                assertTrue(tex.getWidth() <= 512 && tex.getHeight() <= 512, id);
                for (int y = 0; y < tex.getHeight(); y++) for (int x = 0; x < tex.getWidth(); x++) assertTrue(tex.getRGB(x, y) >>> 24 == 0 || tex.getRGB(x, y) >>> 24 == 255, id);
                // at rest it is so deep that even one worn at the head of the tallest shows nothing
                for (PropAssetsTest.Reach r : PropAssetsTest.pose(model, null, 0)) assertTrue(r.high() < -200, id + ": " + r.name() + " waits at " + r.high());
                JsonObject on = clip(asset, "On"), off = clip(asset, "Off");
                assertEquals(l.on(), Math.round(on.get("duration").getAsInt() * 1000 / 60.0), id);
                assertEquals(l.off(), Math.round(off.get("duration").getAsInt() * 1000 / 60.0), id);
                assertTrue(l.on() <= (boss ? 1700 : l.word().startsWith("elite ") ? 1000 : 600) && l.off() <= 400, id + " comes and goes without being waited for");
                assertTrue(PropAssetsTest.pose(model, off, off.get("duration").getAsInt()).isEmpty(), id + ": something still shows when it has gone");
                assertFalse(PropAssetsTest.pose(model, on, on.get("duration").getAsInt() / 2).isEmpty(), id + ": it comes");
                for (String name : loops(l)) {
                    JsonObject loop = clip(asset, name);
                    assertEquals(l.loop(), Math.round(loop.get("duration").getAsInt() * 1000 / 60.0), id);
                    closes(loop, id + " " + name);
                    assertFalse(PropAssetsTest.pose(model, loop, 0).isEmpty(), id + " " + name + " shows nothing");
                }
                if (l.shields()) shield(l, asset, model, id);
                if (l.steps() == 0) meets(PropAssetsTest.pose(model, on, on.get("duration").getAsInt()), PropAssetsTest.pose(model, clip(asset, "Loop"), 0), id);
            }
        }
    }

    @Test
    void everythingThatFliesIsInThePack() throws IOException {
        for (dev.fragment.rpg.stage.Motes.Look l : dev.fragment.rpg.stage.Motes.load().looks().values()) {
            JsonObject asset = PropAssetsTest.read(PropAssetsTest.MODELS.resolve(l.model() + ".json"));
            JsonObject model = PropAssetsTest.read(PropAssetsTest.COMMON.resolve(asset.get("Model").getAsString()));
            closes(clip(asset, "Loop"), l.model());
            JsonObject off = clip(asset, "Off");
            assertEquals(l.off(), Math.round(off.get("duration").getAsInt() * 1000 / 60.0), l.model());
            assertTrue(PropAssetsTest.pose(model, off, off.get("duration").getAsInt()).isEmpty(), l.model() + ": something still shows when it has gone");
            assertFalse(PropAssetsTest.pose(model, clip(asset, "Loop"), 0).isEmpty(), l.model());
            for (PropAssetsTest.Reach r : PropAssetsTest.pose(model, null, 0)) assertTrue(r.high() < -200, l.model());
        }
    }

    /** Our own guests, shots and lines (rpg/forms.json; design/render/worn4.py): the same, and as long in coming and going as their rows say. */
    @Test
    void everythingAFormBringsIsInThePack() throws IOException {
        dev.fragment.rpg.stage.Forms forms = dev.fragment.rpg.stage.Forms.defaults();
        Map<String, List<String>> plays = new java.util.LinkedHashMap<>();
        java.util.Set<String> creatures = new java.util.HashSet<>();           // a body of ours that is not a painting: it rests as it sits, on its own floor
        for (dev.fragment.rpg.stage.Forms.Rope x : forms.ropes()) for (String bead : x.models()) plays.put(bead, List.of(x.clip()));
        for (dev.fragment.rpg.stage.Forms.Guest g : forms.guests()) {
            if (!g.model().startsWith("Rpg_")) continue;
            List<String> loops = new ArrayList<>();
            if (g.steps() == 0) loops.add(g.clips().get("idle"));
            for (int i = 1; i <= g.steps(); i++) loops.add(g.clips().get("idle") + i);
            plays.put(g.model(), loops);
            if (!g.painted()) creatures.add(g.model());
            JsonObject asset = PropAssetsTest.read(PropAssetsTest.MODELS.resolve(g.model() + ".json"));
            JsonObject model = PropAssetsTest.read(PropAssetsTest.COMMON.resolve(asset.get("Model").getAsString()));
            JsonObject on = clip(asset, g.clips().get("comes")), off = clip(asset, g.clips().get("goes"));
            assertEquals(g.comes(), Math.round(on.get("duration").getAsInt() * 1000 / 60.0), g.word());
            assertEquals(g.goes(), Math.round(off.get("duration").getAsInt() * 1000 / 60.0), g.word());
            assertTrue(PropAssetsTest.pose(model, off, off.get("duration").getAsInt()).isEmpty(), g.word() + ": something still shows when it has gone");
        }
        for (dev.fragment.rpg.stage.Forms.Shot x : forms.shots()) if (x.model().startsWith("Rpg_")) plays.computeIfAbsent(x.model(), k -> new ArrayList<>()).add(x.clip());
        assertTrue(plays.size() >= 14, "the forms bring only " + plays.keySet());
        for (Map.Entry<String, List<String>> e : plays.entrySet()) {
            String id = e.getKey();
            JsonObject asset = PropAssetsTest.read(PropAssetsTest.MODELS.resolve(id + ".json"));
            JsonObject model = PropAssetsTest.read(PropAssetsTest.COMMON.resolve(asset.get("Model").getAsString()));
            int nodes = 0;
            for (JsonElement n : model.getAsJsonArray("nodes")) nodes += PropAssetsTest.count(n.getAsJsonObject());
            assertTrue(nodes <= 64, id + " has " + nodes + " nodes");
            BufferedImage tex = ImageIO.read(PropAssetsTest.COMMON.resolve(asset.get("Texture").getAsString()).toFile());
            assertTrue(tex.getWidth() <= 512 && tex.getHeight() <= 512, id);
            for (int y = 0; y < tex.getHeight(); y++) for (int x = 0; x < tex.getWidth(); x++) assertTrue(tex.getRGB(x, y) >>> 24 == 0 || tex.getRGB(x, y) >>> 24 == 255, id);
            double low = 1e9;
            for (PropAssetsTest.Reach r : PropAssetsTest.pose(model, null, 0)) {
                assertTrue(creatures.contains(id) || r.high() < -200, id + ": " + r.name() + " waits at " + r.high());
                low = Math.min(low, r.low());
            }
            assertTrue(!creatures.contains(id) || low > -6 && low < 2, id + " rests with its lowest point at " + low);
            for (String name : e.getValue()) {
                JsonObject loop = clip(asset, name);
                closes(loop, id + " " + name);
                assertFalse(PropAssetsTest.pose(model, loop, 0).isEmpty(), id + " " + name + " shows nothing");
            }
        }
    }

    /** The colours a body wears for as long as a state holds: written as the tints are, and out by themselves in a few seconds. */
    @Test
    void theColoursOfABodyRunOutByThemselves() throws IOException {
        for (String c : List.of("Fire", "Light", "Earth", "Plain", "Wind", "Heat1", "Heat2", "Heat3", "Cold", "Ice", "Storm", "Steel", "Arrow", "Spell")) {
            java.nio.file.Path at = java.nio.file.Path.of("assets/Server/Entity/Effects/FragmentRPG");
            JsonObject look = PropAssetsTest.read(at.resolve("FragmentRPG_Look_" + c + ".json")), tint = PropAssetsTest.read(at.resolve("FragmentRPG_Tint_" + (List.of("Fire", "Light", "Earth", "Plain", "Wind").contains(c) ? c : "Fire") + ".json"));
            assertEquals(tint.keySet(), look.keySet(), c + " has a key no tint of ours has");
            assertEquals(tint.getAsJsonObject("ApplicationEffects").keySet(), look.getAsJsonObject("ApplicationEffects").keySet(), c);
            assertEquals(tint.get("OverlapBehavior"), look.get("OverlapBehavior"), c);
        }
    }

    /** A loop's last key is its first: a place, a size, and a turn (which may come back as its own opposite, the same turn). */
    private static void closes(JsonObject clip, String id) {
        for (Map.Entry<String, JsonElement> node : clip.getAsJsonObject("nodeAnimations").entrySet()) {
            for (String track : List.of("position", "orientation", "shapeStretch")) {
                JsonArray keys = node.getValue().getAsJsonObject().getAsJsonArray(track);
                if (keys.isEmpty()) continue;
                JsonObject first = keys.get(0).getAsJsonObject(), last = keys.get(keys.size() - 1).getAsJsonObject();
                assertEquals(0, first.get("time").getAsInt(), id);
                assertEquals(clip.get("duration").getAsInt(), last.get("time").getAsInt(), id + ": " + node.getKey());
                JsonObject a = first.getAsJsonObject("delta"), b = last.getAsJsonObject("delta");
                double same = 0, turned = 0;
                for (String k : a.keySet()) {
                    same = Math.max(same, Math.abs(a.get(k).getAsDouble() - b.get(k).getAsDouble()));
                    turned = Math.max(turned, Math.abs(a.get(k).getAsDouble() + b.get(k).getAsDouble()));
                }
                double most = track.equals("position") ? 0.05 : 0.02;
                assertTrue(same <= most || track.equals("orientation") && turned <= most, id + ": the " + track + " of " + node.getKey() + " jumps by " + same + " where the loop closes");
            }
        }
    }

    /** What is there as the coming ends is where the loop begins with it. */
    private static void meets(List<PropAssetsTest.Reach> on, List<PropAssetsTest.Reach> loop, String id) {
        Map<String, PropAssetsTest.Reach> at = new HashMap<>();
        for (PropAssetsTest.Reach r : on) at.put(r.name(), r);
        for (PropAssetsTest.Reach r : loop) {
            PropAssetsTest.Reach o = at.get(r.name());
            if (o != null) assertTrue(Math.abs(o.low() - r.low()) < 6 && Math.abs(o.high() - r.high()) < 6, id + ": " + r.name() + " jumps from " + o + " to " + r);
        }
    }

    @Test
    void everyClipTheStateNamesIsThere() throws IOException {
        Wear w = Wear.load(false);
        Object who = new Object();
        for (Wear.Look l : w.looks().values()) {
            JsonObject sets = PropAssetsTest.read(PropAssetsTest.MODELS.resolve(l.model() + ".json")).getAsJsonObject("AnimationSets");
            for (int count = 1; count <= Math.max(1, l.steps()); count++) {
                w.on(who, l.word(), l.word(), count, 0);
                Wear.Worn it = w.worn(0).get(w.worn(0).size() - 1);
                assertTrue(sets.has(w.clip(it, 0)) && sets.has(w.clip(it, 99999)), l.word() + " plays " + w.clip(it, 99999));
            }
        }
        for (String id : w.looks().keySet()) assertTrue(Files.exists(PropAssetsTest.MODELS.resolve(w.looks().get(id).model() + ".json")));
    }

    @Test
    void nothingIsWrittenThatOutlivesTheFight() throws IOException {
        String source = Files.readString(java.nio.file.Path.of("src/main/java/dev/fragment/rpg/world/WornCue.java"));
        assertTrue(source.contains("getNonSerializedComponentType") && source.contains("DespawnComponent.despawnInSeconds"), "a worn thing is never saved, and has a clock of its own");
        assertTrue(source.contains("public void drop()"));
    }
}
