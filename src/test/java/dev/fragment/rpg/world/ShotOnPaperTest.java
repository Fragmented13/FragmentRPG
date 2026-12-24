package dev.fragment.rpg.world;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.MethodSource;

import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.*;

/**
 * The picture of every question of a journey, on paper (ShotScenes): every event, cart, shrine and page of cards on the clearings of a land,
 * every station of its three camps from the station itself and from round it; looked through ray by ray on the land's own bodies. How many
 * had to take a bad eye is printed, and held. All of it with -Dfragment.lands.all; -Dfragment.shots=&lt;folder&gt; draws them beside what
 * each was before (.kind: those alone whose name has this in it; .wide: so many px).
 */
class ShotOnPaperTest {
    /** What a choice takes of a core, however many others are at work beside it. */
    private static final java.lang.management.ThreadMXBean CLOCK = java.lang.management.ManagementFactory.getThreadMXBean();
    /** The stations of the drawn camps that have no good place for an eye, or none where he stands in the way himself: things that stand in a corner, or close by somebody's seat. */
    private static final List<String> TIGHT = List.of("camp pack", "camp sharpen", "camp cook", "camp sleep", "camp train");

    static Stream<String> lands() {
        List<String> out = new ArrayList<>(List.of("by hand 3"));
        for (String l : Paper.kept()) if (System.getProperty("fragment.lands.all") != null || List.of("woods-21", "steppe-22", "stones-21").contains(l)) out.add(l);
        return out.stream();
    }

    @ParameterizedTest
    @MethodSource("lands")
    void everyQuestionHasItsPicture(String land) throws IOException {
        Paper p = LandOnPaperTest.land(land);
        String to = System.getProperty("fragment.shots"), only = System.getProperty("fragment.shots.kind", "");
        int wide = Integer.getInteger("fragment.shots.wide", 420);
        Map<String, int[]> by = new TreeMap<>();
        Map<String, List<BufferedImage>> drawn = new TreeMap<>();
        List<String> bad = new ArrayList<>(), lied = new ArrayList<>(), wrong = new ArrayList<>();
        int[] n = new int[2];
        long[] ns = new long[2];
        ShotScenes.each(p, System.getProperty("fragment.lands.all") != null ? ShotScenes.Much.ALL : to != null ? ShotScenes.Much.ONE : ShotScenes.Much.SOME, a -> {
            if (!a.kind().contains(only)) return;
            long at = CLOCK.getCurrentThreadCpuTime();
            Shot.View v = ShotScenes.view(a);
            at = CLOCK.getCurrentThreadCpuTime() - at;
            ns[0] += at;
            ns[1] = Math.max(ns[1], at);
            List<String> f = ShotScenes.faults(a, v);
            String name = a.kind() + " at " + a.where();
            int[] k = by.computeIfAbsent(a.kind(), q -> new int[2]);
            k[0]++;
            n[0]++;
            if (!v.good()) {
                k[1]++;
                n[1]++;
                bad.add(name + ": " + v.wrong() + " | " + f);
                if (!TIGHT.contains(a.kind())) wrong.add(name + ": " + v.wrong());
            } else if (!f.isEmpty()) lied.add(name + ": " + f);
            if (to == null || a.where().contains("from")) return;
            List<BufferedImage> d = drawn.computeIfAbsent(a.kind().split(" ")[0], q -> new ArrayList<>());
            d.add(ShotScenes.draw(a, ShotScenes.old(a), wide, name + ", as it was"));
            d.add(ShotScenes.draw(a, v, wide, name + ": " + (v.good() ? "good" : String.join(", ", v.wrong())) + "  " + ShotScenes.round(v.cost()) + ", seen " + v.seen() + " of " + a.scene().also().size()));
        });
        StringBuilder b = new StringBuilder("ShotOnPaperTest, " + land + ": " + n[0] + " questions, " + n[1] + " had to take a bad eye (" + Math.round(100.0 * n[1] / n[0]) + " of 100); "
                + ns[0] / n[0] / 1000 + " us of a core a choice, the longest " + ns[1] / 1000 + "\n");
        for (Map.Entry<String, int[]> e : by.entrySet()) if (e.getValue()[1] > 0) b.append("  ").append(e.getKey()).append(": ").append(e.getValue()[1]).append(" of ").append(e.getValue()[0]).append('\n');
        if (System.getProperty("fragment.lands.all") != null || to != null) for (String s : bad) b.append("  bad: ").append(s).append('\n');
        System.out.print(b);
        if (to != null) for (Map.Entry<String, List<BufferedImage>> e : drawn.entrySet()) ShotScenes.sheet(e.getValue(), Math.max(2, 1680 / wide / 2 * 2), new File(to, land.replace(' ', '-') + "-" + e.getKey() + ".png"));
        assertTrue(n[0] > (only.isEmpty() ? 40 : 0), "questions " + n[0]);
        assertEquals(List.of(), lied, land + ": said to be good");
        assertEquals(List.of(), wrong, land + ": no good place where there is one");
        assertTrue(n[1] * 100 <= 16 * n[0], land + ": " + n[1] + " of " + n[0] + " had to take a bad eye");
    }
}
