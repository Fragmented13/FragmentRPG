package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.sim.Fixtures;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.stage.Road;
import dev.fragment.rpg.stage.SaveScenes;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * A saved run still loads when the game has grown since it was written (the review of Dec 16, SPEC item 2 and test 3):
 * a power, a door or a style added; a skill, a style or a door taken away; only a class taken away sets it aside.
 * Java cannot add an enum constant at run time, so growth is shown three ways: the tally's reader given today's ids
 * plus one more, an old save written when a list was one shorter, and a v3 save that lacks an id's entry.
 */
class SaveGrowthTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    private static JsonObject golden(String name) throws IOException {
        Path f = Fixtures.root().resolve(Path.of("src", "test", "resources", "saves", name));
        return JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonObject("road");
    }

    /** Loads a saved road, checks it plays to its end, and returns the notes its reading made. */
    private static List<String> loadsAndPlays(JsonObject road) {
        List<String> notes = new ArrayList<>();
        Road r = Road.fromJson(K, D, road, notes);
        SaveScenes.playOut(r, new SimPlayer(K, D));
        assertTrue(r.run().over(), "the run ends");
        return notes;
    }

    /** The tally's reader with one id more than the save knew, as if a class power had been added since. */
    @Test
    void aPowerAddedSinceCountsZero() {
        JsonObject saved = new JsonObject();
        for (UnitDef.Power p : UnitDef.Power.values()) saved.addProperty(p.label, p.ordinal() + 1);
        String[] ids = new String[UnitDef.Power.values().length + 1];
        for (UnitDef.Power p : UnitDef.Power.values()) ids[p.ordinal()] = p.label;
        ids[ids.length - 1] = "Tidecall";                         // the power added since
        int[] into = new int[ids.length];
        List<String> notes = new ArrayList<>();
        Run.counts(saved, ids, into, "power", notes);
        for (UnitDef.Power p : UnitDef.Power.values()) assertEquals(p.ordinal() + 1, into[p.ordinal()], p.label);
        assertEquals(0, into[ids.length - 1], "the new power counts 0");
        assertTrue(notes.isEmpty(), notes.toString());
        // and one the game no longer has: dropped with a note
        saved.addProperty("Old Power", 3);
        Run.counts(saved, ids, new int[ids.length], "power", notes);
        assertEquals(1, notes.size(), notes.toString());
    }

    /** A v2 save written when the doors, the powers and the styles were each one fewer: today's reader takes it. */
    @Test
    void aV2SaveFromShorterEnumsLoads() throws IOException {
        JsonObject road = golden("v2_coop_style.json");
        JsonObject t = road.getAsJsonObject("run").getAsJsonObject("tally");
        for (String list : new String[]{"doors", "powers", "styles"}) {
            JsonArray a = t.getAsJsonArray(list), shorter = new JsonArray();
            for (int i = 0; i < a.size() - 1; i++) shorter.add(a.get(i));
            t.add(list, shorter);
        }
        List<String> notes = new ArrayList<>();
        Run r = Road.fromJson(K, D, road.deepCopy(), notes).run();
        assertEquals(0, r.tally.doors[Run.Door.SHRINE.ordinal()], "the door the save did not know counts 0");
        assertEquals(0, r.tally.powers[UnitDef.Power.DAYBREAK.ordinal()], "the power the save did not know counts 0");
        assertTrue(r.tally.powers[UnitDef.Power.GRIT.ordinal()] > 0, "the powers it knew are kept");
        assertTrue(notes.isEmpty(), notes.toString());
        loadsAndPlays(road);
    }

    /** A v3 save that has no entry for a door, a power or a style (saved before it existed) loads, with 0 there. */
    @Test
    void aV3SaveWithoutAnIdLoads() throws IOException {
        JsonObject road = golden("v3_solo_style.json");
        JsonObject t = road.getAsJsonObject("run").getAsJsonObject("tally");
        t.getAsJsonObject("doors").remove("shrine");
        t.getAsJsonObject("powers").remove("Draw Deep");
        t.getAsJsonObject("styles").remove("juggernaut");
        t.getAsJsonObject("counts").remove("affixes");
        Run r = Road.fromJson(K, D, road.deepCopy()).run();
        assertEquals(0, r.tally.doors[Run.Door.SHRINE.ordinal()]);
        assertEquals(0, r.tally.powers[UnitDef.Power.DRAW_DEEP.ordinal()]);
        assertEquals(0, r.tally.affixes);
        assertTrue(loadsAndPlays(road).isEmpty());
    }

    /** What the game no longer has (a skill, a style, a door, a tallied power) is dropped with a note; the run goes on. */
    @Test
    void whatTheGameNoLongerHasIsDroppedWithANote() throws IOException {
        JsonObject road = golden("v3_coop_door.json");
        JsonObject run = road.getAsJsonObject("run");
        JsonObject tank = run.getAsJsonArray("party").get(0).getAsJsonObject();
        tank.getAsJsonArray("kit").add("Old Skill");
        tank.addProperty("style", "stormcaller");
        run.getAsJsonObject("tally").getAsJsonObject("powers").addProperty("Old Power", 2);
        JsonArray doors = road.getAsJsonArray("doors");
        String gone = doors.get(0).getAsString();
        doors.set(0, new com.google.gson.JsonPrimitive("VAULT"));
        JsonArray offered = run.getAsJsonArray("offered");
        for (int i = 0; i < offered.size(); i++) if (offered.get(i).getAsString().equalsIgnoreCase(gone)) offered.set(i, new com.google.gson.JsonPrimitive("vault"));
        List<String> notes = new ArrayList<>();
        Run r = Road.fromJson(K, D, road.deepCopy(), notes).run();
        assertNull(r.party.get(0).style, "the unknown style is lost");
        assertTrue(r.party.get(0).kit.stream().noneMatch(s -> s.name.equals("Old Skill")), "the unknown skill is lost");
        assertTrue(notes.size() >= 4, notes.toString());
        loadsAndPlays(road);
    }

    /** Only a class the game no longer has sets a save aside; so does a shape newer than this game's. */
    @Test
    void aMissingClassOrANewerShapeIsRefused() throws IOException {
        JsonObject road = golden("v3_coop_rest.json");
        JsonObject gone = road.deepCopy();
        gone.getAsJsonObject("run").getAsJsonArray("heroes").set(1, new com.google.gson.JsonPrimitive("Bard"));
        assertThrows(IllegalArgumentException.class, () -> Road.fromJson(K, D, gone));
        JsonObject newer = road.deepCopy();
        newer.getAsJsonObject("run").addProperty("v", Run.SAVE_VERSION + 1);
        assertThrows(IllegalArgumentException.class, () -> Road.fromJson(K, D, newer));
    }

    /**
     * The migrations lose nothing: the v2, v3 and v4 goldens written at the same seed and question (by the code of each
     * version, under the same rules) read back to the same run, which writes the newest golden. The coop Seer's save
     * (v3 and v4, from 0.1.51 and the code after it) carries her kept dice from one list to her seat.
     */
    @Test
    void everyVersionOfASaveReadsAsTheNewestOfTheSameRun() throws IOException {
        String now = "v" + Run.SAVE_VERSION + "_";
        for (String at : new String[]{"coop_door", "coop_learn", "coop_rest", "coop_style", "solo_door", "solo_learn", "solo_rest", "solo_style"}) {
            JsonObject newest = golden(now + at + ".json");
            for (int v = 2; v <= Run.SAVE_VERSION; v++) {
                assertEquals(newest, Road.fromJson(K, D, golden("v" + v + "_" + at + ".json")).toJson(), "v" + v + " " + at);
            }
        }
        JsonObject newest = golden(now + "coop_seer.json");
        for (int v = 3; v <= Run.SAVE_VERSION; v++) {
            assertEquals(newest, Road.fromJson(K, D, golden("v" + v + "_coop_seer.json")).toJson(), "v" + v + ": the Seer's kept dice");
        }
        Run r = Road.fromJson(K, D, golden("v3_coop_seer.json")).run();
        assertEquals(2, r.supplies.kept(3).size(), "the Healer, a Seer in seat 3, keeps the two dice");
        assertTrue(r.supplies.kept(0).isEmpty());
    }

    /** The migration steps one at a time: v1 gains the fields of styles, v2 its tallies by id. */
    @Test
    void theStepsOfTheChain() throws IOException {
        JsonObject v1 = golden("v1_solo_rest.json").getAsJsonObject("run");
        JsonObject two = SaveMigrations.v1to2(v1.deepCopy());
        assertEquals(2, two.get("v").getAsInt());
        assertEquals(0, two.getAsJsonObject("tally").getAsJsonArray("styles").size());
        JsonObject three = SaveMigrations.toCurrent(v1);
        assertEquals(Run.SAVE_VERSION, three.get("v").getAsInt());
        assertTrue(three.getAsJsonObject("tally").get("doors").isJsonObject());
        assertEquals("Mage", three.getAsJsonArray("party").get(0).getAsJsonObject().get("class").getAsString());
        assertEquals(1, v1.get("v").getAsInt(), "the save read is not changed");
    }
}
