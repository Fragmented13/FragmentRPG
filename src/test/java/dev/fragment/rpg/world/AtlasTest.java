package dev.fragment.rpg.world;

import org.junit.jupiter.api.Test;

import java.io.DataInputStream;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * The client packs every picture of every pack's interface into one atlas of 16384 by 8192 px, the game's own (17.5 M px) among them, the largest first, and draws a red
 * cross for each that finds no room: 0.9.0 (Dec 24, 2026) had 121 M px of ours, and nearly all of the interface was crosses. What each picture may have says tools/atlas.py.
 */
class AtlasTest {
    /** All of ours together, px: of a picture and its @2x the larger, for the client takes one of them. */
    static final long MOST = 60_000_000;
    /** The longest side of one of them, px: none is a screen of its own. */
    static final int SIDE = 2048;

    private static final Path CUSTOM = Path.of("assets", "Common", "UI", "Custom");

    @Test
    void theInterfaceFindsRoomInTheClientsOneAtlas() throws IOException {
        Path root = dev.fragment.rpg.rules.sim.Fixtures.root().resolve(CUSTOM);
        Map<String, Long> each = new HashMap<>(), group = new HashMap<>();
        Map<String, Integer> many = new HashMap<>();
        try (Stream<Path> all = Files.walk(root)) {
            for (Path p : (Iterable<Path>) all::iterator) {
                if (!p.toString().endsWith(".png")) continue;
                int[] px = size(p);
                assertTrue(px[0] <= SIDE && px[1] <= SIDE, root.relativize(p) + " is " + px[0] + " by " + px[1]);
                each.merge(root.relativize(p).toString().replace("@2x", ""), (long) px[0] * px[1], Math::max);
            }
        }
        long sum = 0;
        for (Map.Entry<String, Long> e : each.entrySet()) {
            Path p = Path.of(e.getKey());
            String g = p.getName(p.getNameCount() - 2) + "/" + p.getFileName().toString().replaceAll("\\.png$", "").split("[_\\d]")[0];
            group.merge(g, e.getValue(), Long::sum);
            many.merge(g, 1, Integer::sum);
            sum += e.getValue();
        }
        assertTrue(each.size() > 1000, "only " + each.size() + " pictures were found");
        List<String> first = new ArrayList<>(group.keySet());
        first.sort((a, b) -> Long.compare(group.get(b), group.get(a)));
        StringBuilder said = new StringBuilder();
        for (String g : first.subList(0, Math.min(12, first.size()))) said.append(String.format("%n%6.2f M px  %s (%d)", group.get(g) / 1e6, g, many.get(g)));
        assertTrue(sum <= MOST, String.format("the interface's pictures take %.1f M px of the client's atlas, %.0f at most (tools/atlas.py says what each may have). The largest:%s", sum / 1e6, MOST / 1e6, said));
    }

    /** A picture's width and height, read off its head. */
    private static int[] size(Path png) throws IOException {
        try (DataInputStream in = new DataInputStream(Files.newInputStream(png))) {
            assertEquals(0x89504e470d0a1a0aL, in.readLong(), png + " is no png");
            in.readInt();
            in.readInt();
            return new int[]{in.readInt(), in.readInt()};
        }
    }
}
