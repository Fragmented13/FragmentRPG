package dev.fragment.rpg.world;

import dev.fragment.rpg.land.Trail;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

import static org.junit.jupiter.api.Assertions.*;

/** The plans of the sites and the lands' dress: every name a plan uses is known in every land, and what a stop needs is there. */
class SitesTest {
    private static void names(Set<String> out, String what) {
        for (String s : what.split("\\|")) {
            int cut = s.lastIndexOf('@');
            out.add(cut > 0 ? s.substring(0, cut) : s);
        }
    }

    @Test
    void everyRoleIsKnownInEveryLand() {
        Set<String> used = new TreeSet<>(Set.of("@bed", "@tuft", "@roadlamp"));
        for (String k : SitePlans.keys()) for (SitePlans.Step s : SitePlans.get(k).steps()) {
            if (!s.of().isEmpty()) names(used, s.of());
            if (s.as() != null) names(used, s.as());
        }
        for (String b : SitePlans.builds()) for (String n : SitePlans.build(b).keys().values()) names(used, n.substring(n.indexOf('=') + 1));
        for (String land : Lands.keys()) {
            Map<String, List<String>> dress = Lands.get(land).dress();
            for (String u : used) {
                if (u.startsWith("#")) assertNotNull(SitePlans.build(u.substring(1)), "the build " + u);
                if (!u.startsWith("@")) continue;
                String role = u.substring(1).split("\\.")[0];
                assertTrue(dress.containsKey(role) && !dress.get(role).isEmpty(), land + " has no " + u);
                for (String d : dress.get(role)) if (d.startsWith("#")) assertNotNull(SitePlans.build(d.substring(1)), land + " " + u + " is " + d);
            }
        }
    }

    @Test
    void aBuildIsDrawnWhole() {
        for (String b : SitePlans.builds()) {
            SitePlans.Build d = SitePlans.build(b);
            for (List<String> layer : d.layers()) for (String row : layer) for (char c : row.toCharArray())
                assertTrue(c == ' ' || c == '.' || d.keys().containsKey(c), "the build " + b + " has no key " + c);
        }
    }

    /** What the rules side asks for: a place for every body, the night's stations by their task, each place's things, each fork's ways. */
    @Test
    void everyStopSaysWhereThingsAre() {
        for (String doing : List.of("waiting", "eating", "asleep", "sharpening", "watching")) {
            List<SitePlans.Place> foes = SitePlans.get("doing." + doing).places().get("foe");
            assertTrue(foes.size() >= 6, doing);
            for (int i = 0; i < foes.size(); i++) {
                SitePlans.Place p = foes.get(i);
                assertTrue(p.a() >= 0 && p.a() <= 9 && p.r() >= -8 && p.r() <= 4, doing + " " + i + " stands at " + p.r() + " " + p.a());
                for (int k = 0; k < i; k++) assertTrue(Math.hypot(p.r() - foes.get(k).r(), p.a() - foes.get(k).a()) >= 1.4, doing + ": bodies " + i + " and " + k + " stand in each other");
            }
        }
        assertTrue(SitePlans.all("fight.").size() >= 5);
        for (int n = 2; n <= 4; n++) assertEquals(n, SitePlans.get("fork." + n).places().get("way").size());
        for (String mouth : List.of("fight", "elite", "place", "event", "trader", "shrine")) assertNotNull(SitePlans.get("mouth." + mouth), mouth);
        ids("camp", "station:", "cook", "train", "sharpen", "scout", "watch", "talk", "sleep", "trader", "pack", "dummy", "road");
        assertEquals(4, SitePlans.get("camp").places().get("seat").size());
        ids("place.camp", "thing:", "near", "middle", "far");
        ids("place.seam", "thing:", "thin", "thick", "deep");
        ids("place.ruin", "thing:", "ledge", "loft", "top", "short", "long");
        ids("place.stones", "thing:", "round", "gift", "plate:1", "plate:2", "plate:3", "plate:4", "plate:5");
        ids("place.fox", "thing:", "den", "run:1:01", "run:2:01", "run:3:01", "run:4:01", "run:4:06");
        ids("trader", "thing:", "potion", "food", "redraw");
        ids("shrine", "thing:", "kneel", "bowl");
        for (String e : List.of("cart", "toll", "shrine", "dicers", "owl", "forge", "bones", "hermit", "tunnel", "den", "spring", "runaway", "pot", "keeper", "climber")) ids("event." + e, "thing:", "speaker");
        assertEquals(14, Trail.LAND.size());
    }

    private static void ids(String plan, String prefix, String... want) {
        Set<String> have = new TreeSet<>(SitePlans.get(plan).places().keySet());
        for (SitePlans.Step s : SitePlans.get(plan).steps()) if (s.id() != null) have.add(s.id());
        for (String w : want) assertTrue(have.contains(prefix + w), plan + " has no " + prefix + w + " but " + have);
    }

    /** Between a fight's seats and the camera, which stands to the south, only low things stand. */
    @Test
    void aFightIsSeenFromTheSouth() {
        for (SitePlans.Plan p : SitePlans.all("fight.")) {
            for (SitePlans.Step s : p.steps()) {
                if (!s.what().equals("put")) continue;
                assertTrue(s.r() < -5 || s.of().startsWith("@rocklet") || s.of().startsWith("@small") || s.of().startsWith("@log"), p.key() + ": " + s.of() + " at " + s.r() + " " + s.a());
            }
        }
    }
}
