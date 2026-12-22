package dev.fragment.rpg.world;

import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Trail;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

/** Gold light means "come here", and only what is next says it: the lamps and the mouths of a land by hand as the band goes on. */
class LightsTest {
    private static final Paper p = LandOnPaperTest.byHand(3, "stones").show();                 // whose lamp posts are our own drawings
    private static final Trail t = p.t;

    /** Whether a cell burns: a lamp that is lit, a fire, the beacon's gold. */
    private boolean burns(int id) {
        String n = p.b.called(id);
        return n.startsWith("Fragment_Rpg_") ? n.endsWith("ire") || n.endsWith("Smoke") : p.b.dark(id) >= 0 || n.equals("Rock_Crystal_Yellow_Block");
    }

    private List<int[]> burning() {
        List<int[]> out = new ArrayList<>();
        Map<Integer, Boolean> known = new HashMap<>();
        for (int x = p.b.x0; x < p.b.x0 + p.b.w; x++) for (int z = p.b.z0; z < p.b.z0 + p.b.d; z++) for (int y = p.b.y0; y < p.b.y0 + p.b.h; y++) {
            int id = p.b.id(x, y, z);
            if (id > 0 && known.computeIfAbsent(id, this::burns)) out.add(new int[]{x, y, z});
        }
        return out;
    }

    private double toWay(int[] c, int i, int road) {
        double least = 99;
        for (int[] q : t.way(i - 1, road).way()) least = Math.min(least, Math.hypot(q[0] - c[0], q[1] - c[2]));
        return least;
    }

    private boolean at(int[] c, int i) {
        LandMap.Spot s = t.stops.get(i);
        return Math.hypot(c[0] - s.x(), c[2] - s.z()) <= t.half(i) + 18;
    }

    /** Whether something that shuts a way stands across its k-th column. */
    private boolean shut(int i, int road, int k) {
        int[] q = t.way(i - 1, road).way().get(k);
        for (int dx = -1; dx <= 1; dx++) for (int dz = -1; dz <= 1; dz++) if (p.b.called(p.b.id(q[0] + dx, t.floor(q[0] + dx, q[1] + dz) + 1, q[1] + dz)).matches("Plant_(Bush_)?Bramble.*|Fragment_Rpg_Mist")) return true;
        return false;
    }

    @Test
    void onlyWhatIsNextBurns() {
        for (int next : new int[]{1, 3, 4, 7, 8, 13}) {
            p.next(next, -1);
            List<int[]> lit = burning();
            int stop = 0, way = 0;
            for (int[] c : lit) {
                boolean here = at(c, next), beside = false;
                for (int road = 0; t.way(next - 1, road) != null; road++) beside |= toWay(c, next, road) <= 14;
                assertTrue(here || beside, "with " + next + " next something burns at " + c[0] + " " + c[2] + ": " + p.b.called(p.b.id(c[0], c[1], c[2])));
                if (here) stop++;
                else way++;
            }
            assertTrue(stop > 0 && way >= 2, "with " + next + " next " + stop + " burn at it and " + way + " on the way to it");
            for (int i = 1; i < t.stops.size(); i++) assertEquals(i > next, shut(i, 0, t.half(i - 1) + 2), "with " + next + " next, the way to " + i);
            assertTrue(p.lights.next(p.b, next, -1).isEmpty(), "said twice, nothing changes");
        }
        p.next(-1, -1);
        assertEquals(0, burning().size(), "nothing is next");
    }

    /** At a fork every way it has is open and lit until one is taken; then the others go dark and shut. The first fork has two ways, and a trunk lies across the middle one. */
    @Test
    void aForkWayThatIsNotTakenGoesDark() {
        int i = Trail.FORKS.get(1), beyond = Trail.PARTING + 2;                                     // three ways: left, middle, right
        int[] k = {t.half(i - 1) + Trail.GATE + 2 * Trail.PARTING + 2, beyond, beyond};             // where each is shut: the middle one begins at the clearing before
        p.next(i, -1);
        for (int road = 0; road < 3; road++) assertFalse(shut(i, road, k[road]), "before the choice way " + road + " is open");
        for (int taken = 0; taken < 3; taken++) {
            p.next(i, taken);
            for (int road = 0; road < 3; road++) assertEquals(road != Lights.roads(3)[taken], shut(i, road, k[road]), "with way " + taken + " taken, road " + road);
            for (int[] c : burning()) for (int road = 1; road < 3; road++) if (road != Lights.roads(3)[taken] && !at(c, i) && toWay(c, i, road) < 7) {
                double other = 99;
                for (int o = 0; o < 3; o++) if (o != road) other = Math.min(other, toWay(c, i, o));
                assertTrue(other < 12, "with way " + taken + " taken a lamp burns on road " + road + " at " + c[0] + " " + c[2] + ": " + p.b.called(p.b.id(c[0], c[1], c[2])) + ", the parting at " + t.parting(i - 1)[0] + " " + t.parting(i - 1)[2]);
            }
        }
        int two = Trail.FORKS.getFirst();
        p.next(two, -1);
        assertTrue(shut(two, Lights.MIDDLE, t.half(two - 1) + Trail.GATE + 2 * Trail.PARTING + 2) , "two ways: the middle one is none of them");
    }
}
