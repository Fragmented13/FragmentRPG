package dev.fragment.rpg.world;

import dev.fragment.rpg.foot.Guide;
import dev.fragment.rpg.foot.Next;
import dev.fragment.rpg.foot.Route;
import dev.fragment.rpg.foot.Trailing;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.TestLand;
import dev.fragment.rpg.land.Trail;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * A place and a camp are his to walk about in, all of their ground: nobody turns him round there, however the road he came by
 * bends round them, and he has not left one before he is out on the road. On Dec 23 Angel was turned round seven times between
 * the Singing Stones and their plates and could not finish their tune; and once in every camp, the moment he came to its fire.
 */
class GroundTest {
    private static final List<String> PLACES = List.of("camp", "seam", "ruin", "stones", "fox"), LANDS = List.of("woods", "steppe", "stones");

    private static Next step(Next.Kind k, int c) {
        return switch (k) {
            case CAMP -> new Next(k, c, "The fire", "The fire is", "fire", "Go back to the fire.", "Choose what each hero does tonight.", Next.CAMP, 0, true);
            case INSIDE -> new Next(k, c, "The Singing Stones", "The Singing Stones are", "place", "Go back, or walk on.", "Stand on the round plate: they will sing.", Next.PLACE, 0, true);
            default -> new Next(k, c, "The road on", "The road is", "road", "One more tune, or go?", "One more tune, or go?", 6, 1, true);
        };
    }

    /** Walks from spot to spot of a place in a straight line, a third of a block at a time. */
    private static int walk(Guide g, Trail t, int stop, PlacePlan p, String what) {
        LandMap.Spot m = t.stops.get(stop);
        double x = m.x() + 0.5, z = m.z() + 0.5;
        int n = 0;
        for (var e : p.spots.entrySet()) {
            double tx = m.x() + e.getValue().x(), tz = m.z() + e.getValue().z(), l = Math.hypot(tx - x, tz - z), sx = x, sz = z;
            for (double s = 0; s <= l; s += 1 / 3.0) {
                x = sx + (tx - sx) * s / l;
                z = sz + (tz - sz) * s / l;
                boolean road = t.open((int) Math.floor(x), (int) Math.floor(z)) && Math.hypot(x - m.x(), z - m.z()) > t.half(stop) + 1;
                Guide.Out o = g.tick(x, m.y() + 1, z, 0, 0, true, 0.05);
                String at = what + ", on his way to " + e.getKey() + " at " + Math.round(x - m.x()) + " " + Math.round(z - m.z());
                assertNull(o.turn(), at + ": turned round");
                assertFalse(o.carried(), at + ": lost");
                assertFalse(o.there() && !road, at + ": taken to have left");
                n++;
            }
        }
        return n;
    }

    @Test
    void allGroundOfAPlaceAndACampIsHis() {
        int laid = 0, steps = 0;
        for (long seed = 1; seed <= 6; seed++) {
            Trail t = TestLand.road(seed);
            if (t == null) continue;
            Route road = Route.of(t, t.stops.size());
            for (int i = 1; i < t.stops.size() - 1; i++) {
                List<PlacePlan> plans = new ArrayList<>();
                if (Trail.CAMPS.contains(i)) for (String land : LANDS) plans.add(PlacePlan.of(land, "camp", null));
                else for (String id : PLACES) plans.add(PlacePlan.of("woods", "place", id));
                for (PlacePlan p : plans) {
                    if (p == null || !p.fits(t, i)) continue;
                    laid++;
                    int stop = i;
                    for (Next.Kind k : p.key.startsWith("camp") ? List.of(Next.Kind.CAMP, Next.Kind.DAWN) : List.of(Next.Kind.INSIDE, Next.Kind.OUT)) {
                        Guide g = new Guide();
                        g.ground((c, x, z) -> c == stop && p.own(t, c, x, z));
                        g.road(road);
                        g.step(step(k, i), 0);
                        steps += walk(g, t, i, p, "land " + seed + ", " + p.key + " at stop " + i + ", " + k);
                    }
                }
            }
        }
        assertTrue(laid >= 60, "only " + laid + " places had room");
        System.out.println("GroundTest: " + laid + " places and camps laid, " + steps + " steps between their spots, never turned round");
    }

    /** He comes to the fire along the road, and from that moment on the camp is his: the step changes under his feet. */
    @Test
    void whoComesToTheFireIsNotTurnedRound() {
        int came = 0;
        for (long seed = 1; seed <= 6; seed++) {
            Trail t = TestLand.road(seed);
            if (t == null) continue;
            Route road = Route.of(t, t.stops.size());
            for (int i : Trail.CAMPS) for (String land : LANDS) {
                PlacePlan p = PlacePlan.of(land, "camp", null);
                if (p == null || !p.fits(t, i)) continue;
                LandMap.Spot m = t.stops.get(i);
                Guide g = new Guide();
                g.ground((c, x, z) -> c == i && p.own(t, c, x, z));
                g.road(road);
                g.step(new Next(Next.Kind.FIRE, i, "The fire", "The fire is", "fire", "Night falls. Go to the lantern.", "Night falls. Go to the fire.", 9, 0, false), 0);
                PlacePlan.Point fire = p.spots.get("fire");
                if (fire != null) g.aim(m.x() + fire.x(), m.y() + 1, m.z() + fire.z());
                boolean there = false;
                for (double s = road.steps(i) - 45; s < road.steps(i) + 3; s += 0.3) {
                    Route.Pose q = road.at(s, 0);
                    Guide.Out o = g.tick(q.x(), m.y() + 1, q.z(), 0, 0, true, 0.05);
                    String at = "land " + seed + ", " + p.key + " at stop " + i + ", " + Math.round(road.steps(i) - s) + " steps before it";
                    assertNull(o.turn(), at + ": turned round");
                    if (o.there() && !there) {
                        there = true;
                        came++;
                        g.step(step(Next.Kind.CAMP, i), 0);
                    }
                }
                assertTrue(there, "land " + seed + " at stop " + i + ": he never came to the fire");
            }
        }
        assertTrue(came >= 20, "only " + came + " camps");
        System.out.println("GroundTest: came to " + came + " fires");
    }
}
