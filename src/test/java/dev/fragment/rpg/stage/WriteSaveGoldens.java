package dev.fragment.rpg.stage;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.function.Predicate;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;

/**
 * Writes the golden saved runs OldSavesTest reads: a coop run and a solo run, each saved at a door, a learn, a rest and
 * (from save version 2) a style offer, as the code of the day writes them. Run only by hand, once per save version:
 * {@code WRITE_SAVES=src/test/resources/saves mvn -o -q test -Dtest=WriteSaveGoldens}. A file once committed is never
 * written again: it stands for the saves players already have.
 */
@EnabledIfEnvironmentVariable(named = "WRITE_SAVES", matches = ".+")
class WriteSaveGoldens {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    @Test
    void write() throws IOException {
        Path dir = Path.of(System.getenv("WRITE_SAVES"));
        Files.createDirectories(dir);
        for (String kind : new String[]{"coop", "solo"}) {
            one(dir, kind, "door", r -> r.step() == Road.Step.DOORS && r.doors() != null && r.stageNumber() >= 8);
            one(dir, kind, "learn", r -> r.step() == Road.Step.LEARN);
            one(dir, kind, "rest", r -> r.step() == Road.Step.REST && r.stageNumber() >= 6);
            if (Run.SAVE_VERSION >= 2) one(dir, kind, "style", r -> r.step().name().equals("STYLE"));
            // from v3: a door with a Seer's kept dice in hand (read off the save itself, whatever its shape)
            if (Run.SAVE_VERSION >= 3 && kind.equals("coop")) one(dir, kind, "seer", r -> r.step() == Road.Step.DOORS && r.doors() != null && kept(r));
        }
        if (Run.SAVE_VERSION >= 5) {        // the run's first question (Dec 16), with a profile that unlocked four styles
            first = true;
            one(dir, "solo", "class", r -> r.step() == Road.Step.CLASS);
            one(dir, "solo", "start", r -> r.step() == Road.Step.START);
            one(dir, "solo", "companions", r -> r.step() == Road.Step.COMPANIONS);
            one(dir, "coop", "start", r -> r.step() == Road.Step.START && r.toJson().getAsJsonObject("setup").get("seat").getAsInt() > 0);
            one(dir, "coop", "started", r -> r.step() == Road.Step.DOORS && r.doors() != null && r.stageNumber() >= 3);
            first = false;
        }
        if (Run.SAVE_VERSION >= 6) {        // the cards (C2, Dec 16): written and read with Rules.CARDS on
            rules = OldSavesTest.cards();
            one(dir, "coop", "cards", r -> r.step() == Road.Step.CARDS && r.run().knotWait(0) + r.run().knotWait(1) + r.run().knotWait(2) > 0);
            one(dir, "solo", "cards", r -> r.step() == Road.Step.CARDS && r.stageNumber() >= 8);
            one(dir, "coop", "evolve", r -> r.step() == Road.Step.EVOLVE);
            one(dir, "coop", "evolved", r -> r.step() == Road.Step.DOORS && r.doors() != null && evolved(r));
            rules = K;
        }
        if (Run.SAVE_VERSION >= 7) {        // growth's second version (Dec 22): a card on the table, a form due, a band with both
            rules = OldSavesTest.growth();
            one(dir, "coop", "growth", r -> r.step() == Road.Step.CARDS && r.run().knotWait(r.run().growthOffer().seat()) > 0);
            one(dir, "solo", "growth", r -> r.step() == Road.Step.CARDS && r.stageNumber() >= 8);
            one(dir, "coop", "form", r -> r.step() == Road.Step.EVOLVE && r.stageNumber() >= 8);
            one(dir, "coop", "formed", r -> r.step() == Road.Step.DOORS && r.doors() != null && r.stageNumber() >= 15 && r.run().growth().looks() == 1);
            rules = K;
        }
    }

    private static Rules rules = K;

    private static boolean evolved(Road r) {
        for (int seat = 0; seat < r.run().heroes.size(); seat++) if (!r.run().evolutions(seat).isEmpty()) return true;
        return false;
    }

    private static boolean kept(Road r) {
        com.google.gson.JsonElement k = r.toJson().getAsJsonObject("run").getAsJsonObject("supplies").get("kept");
        return k != null && (k.isJsonArray() ? k.getAsJsonArray().size() > 0 : k.getAsJsonObject().size() > 0);
    }

    /** The styles the first question's goldens are written with as unlocked. */
    static final java.util.Set<dev.fragment.rpg.rules.UnitDef.Style> UNLOCKED = java.util.EnumSet.of(
            dev.fragment.rpg.rules.UnitDef.Style.FIRE, dev.fragment.rpg.rules.UnitDef.Style.CRUSADER,
            dev.fragment.rpg.rules.UnitDef.Style.SEER, dev.fragment.rpg.rules.UnitDef.Style.WARDEN);
    private static boolean first;

    private static void one(Path dir, String kind, String at, Predicate<Road> where) throws IOException {
        for (long seed = 1; seed <= 200; seed++) {
            Road start = first ? SaveScenes.first(K, D, kind, seed, UNLOCKED) : SaveScenes.road(rules, D, kind, seed);
            Road r = SaveScenes.until(start, new SimPlayer(rules, D), where);
            if (r == null) continue;
            JsonObject o = SaveScenes.file(r, seed, kind.equals("coop"));
            Path f = dir.resolve("v" + Run.SAVE_VERSION + "_" + kind + "_" + at + ".json");
            if (Files.exists(f)) throw new IllegalStateException(f + " exists: a golden save is never written again");
            Files.writeString(f, new GsonBuilder().setPrettyPrinting().create().toJson(o) + "\n", StandardCharsets.UTF_8);
            return;
        }
        throw new IllegalStateException("no seed of 200 brings a " + kind + " road to a " + at);
    }
}
