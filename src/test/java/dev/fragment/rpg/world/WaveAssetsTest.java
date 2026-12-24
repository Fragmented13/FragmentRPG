package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.stage.Waves;
import org.junit.jupiter.api.Test;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/** The cells of the waves as the pack has them (design/render/marks6.py): there, as long as the data says, hidden before their clip and after it. */
class WaveAssetsTest {
    @Test
    void everyCellIsInThePackAndEndsWithNothingShowing() throws IOException {
        for (Waves.Look l : Waves.load().looks().values()) {
            for (String id : List.of(l.model(), l.model() + "_L")) {
                JsonObject asset = PropAssetsTest.read(PropAssetsTest.MODELS.resolve(id + ".json"));
                assertFalse(asset.has("Light"), id + " lights nothing");
                JsonObject model = PropAssetsTest.read(PropAssetsTest.COMMON.resolve(asset.get("Model").getAsString()));
                JsonObject entry = asset.getAsJsonObject("AnimationSets").getAsJsonObject(Waves.CLIP).getAsJsonArray("Animations").get(0).getAsJsonObject();
                assertEquals(0, entry.get("BlendingDuration").getAsDouble(), id);
                assertFalse(entry.get("Looping").getAsBoolean(), id);
                JsonObject clip = PropAssetsTest.read(PropAssetsTest.COMMON.resolve(entry.get("Animation").getAsString()));
                int end = clip.get("duration").getAsInt(), nodes = 0;
                assertEquals(l.ms(), Math.round(end * 1000 / 60.0), id);
                assertTrue(clip.get("holdLastKeyframe").getAsBoolean(), id);
                for (JsonElement n : model.getAsJsonArray("nodes")) nodes += PropAssetsTest.count(n.getAsJsonObject());
                assertEquals(l.nodes(), nodes, id + ": what waves.json says it costs");
                for (PropAssetsTest.Reach r : PropAssetsTest.pose(model, null, 0)) assertTrue(r.high() < -200, id + ": " + r.name() + " waits at " + r.high());
                assertTrue(PropAssetsTest.pose(model, clip, end).isEmpty(), id + ": something still shows when it has ended");
                assertFalse(PropAssetsTest.pose(model, clip, Math.round(l.lead() * 0.06f) + 6).isEmpty(), id + " is there when it strikes");
                BufferedImage tex = ImageIO.read(PropAssetsTest.COMMON.resolve(asset.get("Texture").getAsString()).toFile());
                assertTrue(tex.getWidth() % 32 == 0 && tex.getHeight() % 32 == 0 && tex.getWidth() <= 512 && tex.getHeight() <= 512, id);
                for (int y = 0; y < tex.getHeight(); y++) for (int x = 0; x < tex.getWidth(); x++) assertTrue(tex.getRGB(x, y) >>> 24 == 0 || tex.getRGB(x, y) >>> 24 == 255, id);
            }
        }
    }

    /** What stands for a wave is never saved, and goes with a fight that is stopped. */
    @Test
    void nothingOfItOutlivesTheFight() throws IOException {
        String source = Files.readString(Path.of("src/main/java/dev/fragment/rpg/world/WaveCue.java"));
        assertTrue(source.contains("WornCue.stand(") && source.contains("public void drop()") && source.contains("removeEntity"));
    }
}
