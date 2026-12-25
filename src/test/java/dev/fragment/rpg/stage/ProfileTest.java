package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

/** The profile of what lasts between runs: its file, its version, what it keeps and what it sets aside. */
class ProfileTest {
    private static final String P = "00000000-0000-0000-0000-000000000001";

    @Test
    void aRoundTripKeepsEverything(@TempDir Path dir) throws IOException {
        Profile p = new Profile();
        assertTrue(p.deed("fire"));
        assertFalse(p.deed("fire"), "a second deed unlocks nothing new");
        p.deed("seer");
        p.write(dir, P);
        Profile.Read r = Profile.read(dir, P);
        assertNull(r.note());
        assertEquals(Set.of("fire", "seer"), r.profile().styles());
        assertEquals(2, r.profile().deeds("fire"));
        assertEquals(1, r.profile().deeds("seer"));
        assertEquals(0, r.profile().deeds("ice"));
        assertEquals(p.toJson(), r.profile().toJson());
        assertEquals(Profile.VERSION, r.profile().toJson().get("v").getAsInt());
    }

    @Test
    void anUnknownFutureFieldIsKept(@TempDir Path dir) throws IOException {
        Path f = Profile.file(dir, P);
        Files.createDirectories(f.getParent());
        Files.writeString(f, "{\"v\":7,\"styles\":[\"ice\"],\"deeds\":{\"ice\":3},\"tomorrow\":{\"Mage\":120},\"note\":\"x\"}", StandardCharsets.UTF_8);
        Profile.Read r = Profile.read(dir, P);
        assertNull(r.note());
        r.profile().deed("dawn");
        r.profile().write(dir, P);
        JsonObject back = JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject();
        assertEquals(120, back.getAsJsonObject("tomorrow").get("Mage").getAsInt(), "a field of a newer game is kept");
        assertEquals("x", back.get("note").getAsString());
        assertEquals(7, back.get("v").getAsInt(), "a newer shape is not written down as ours");
        assertEquals(Set.of("ice", "dawn"), Profile.read(dir, P).profile().styles());
    }

    @Test
    void aCorruptFileIsSetAsideAndAFreshProfileUsed(@TempDir Path dir) throws IOException {
        Path f = Profile.file(dir, P);
        Files.createDirectories(f.getParent());
        Files.writeString(f, "{\"v\":1,\"styles\":[", StandardCharsets.UTF_8);
        Profile.Read r = Profile.read(dir, P);
        assertNotNull(r.note());
        assertTrue(r.profile().styles().isEmpty());
        assertFalse(Files.exists(f));
        assertTrue(Files.exists(f.resolveSibling(f.getFileName() + ".bad")), "the bad file is kept beside, not deleted");
        assertTrue(Profile.read(dir, P).profile().styles().isEmpty(), "no file: a fresh profile");
    }

    /** The migration: what a run save of any shape shows was earned (a style worn or offered) goes into a new profile. */
    @Test
    void aNewProfileTakesWhatARunSaveShows() throws IOException {
        for (String name : List.of("v2_coop_style.json", "v3_coop_style.json")) {
            Path f = OldSavesTest.DIR.resolve(name);
            Profile p = new Profile();
            p.seedFrom(JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject());
            assertEquals(Set.of("juggernaut", "berserker", "crusader", "dawn"), p.styles(), name + ": the styles offered");
        }
        Profile none = new Profile();
        none.seedFrom(new JsonObject());
        assertTrue(none.styles().isEmpty());
    }

    /** The rules hand every deed to the world once: a run played to its end gives deeds, and taking them empties them. */
    @Test
    void aRunHandsItsDeedsOverOnce() {
        Rules k = Rules.defaults();
        RulesData d = RulesData.defaults();
        int deeds = 0;
        for (long seed = 1; seed <= 4; seed++) {
            Road road = SaveScenes.road(k, d, "coop", seed);
            Run run = road.run();
            while (road.step() != Road.Step.OVER) {
                SaveScenes.step(road, new SimPlayer(k, d));
                List<UnitDef.Style> got = run.takeDeeds();
                deeds += got.size();
                assertTrue(run.takeDeeds().isEmpty(), "taken once");
            }
        }
        assertTrue(deeds > 0, "deeds were done in four coop runs: " + deeds);
    }

    /** What a run has shown of its bosses outlasts the game's end, is that run's alone, and is forgotten when a run of the same name begins. */
    @Test
    void whatARunHasShownIsKept() throws Exception {
        Profile p = new Profile();
        assertTrue(p.show("journey 7", "Trork Chieftain/enters"));
        assertFalse(p.show("journey 7", "Trork Chieftain/enters"), "shown already");
        assertFalse(p.show(null, "Trork Chieftain/enters"), "a fight of no run keeps nothing");
        assertTrue(p.show("run 7", "Aberrant Brute/enters"), "a road's run is another");
        java.nio.file.Path dir = java.nio.file.Files.createTempDirectory("profile");
        p.meet("Trork Chieftain");
        p.write(dir, "x");
        Profile back = Profile.read(dir, "x").profile();
        assertEquals(java.util.Set.of("Trork Chieftain/enters"), back.shown("journey 7"));
        assertEquals(java.util.Set.of("Aberrant Brute/enters"), back.shown("run 7"));
        assertEquals(java.util.Set.of(), back.shown("journey 8"));
        assertEquals(java.util.Set.of(), back.shown(null));
        assertEquals(java.util.Set.of("Trork Chieftain"), back.met());
        assertTrue(back.begins("journey 7"));
        assertFalse(back.begins("journey 7"));
        assertEquals(java.util.Set.of(), back.shown("journey 7"), "the same seed, played again");
        for (int i = 0; i < 20; i++) back.show("run " + i, "Aberrant Brute/enters");
        assertEquals(java.util.Set.of(), back.shown("run 3"), "the oldest are forgotten");
        assertEquals(1, back.shown("run 19").size());
    }
}
