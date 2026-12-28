package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.stage.Crowd;
import dev.fragment.rpg.stage.Stage;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/**
 * Great fights are seen from as near as small ones (Dec 24; seen in his game: in the last boss's fight a hero was half as tall as in an ordinary one, and the last boss hardly
 * taller than he). Held for every pack a fight can lay (Packs): every room of the lands as it opens, before a band with two and with one in front, and every set of enemies that ever stands together
 * in simulated journeys, some fallen, some come in, a boss changed into another.
 */
class CrowdTest {
    private static final Look LOOK = Packs.LOOK;
    private static final Kit KIT = Kit.load();
    /** How many journeys, with each of two bands. */
    private static final int JOURNEYS = Integer.getInteger("crowd.journeys", 2);

    private static List<Packs.Seen> all;

    private static synchronized List<Packs.Seen> all() {
        if (all != null) return all;
        List<Packs.Seen> out = new ArrayList<>();
        for (Packs.Pack p : Packs.rooms()) out.add(Packs.see(p));
        for (Packs.Pack p : Packs.journeys(JOURNEYS, "coop", "Tank+Ranger+Mage+Healer")) if (!p.first().equals(p.now())) out.add(Packs.see(p));
        out.sort((x, y) -> Double.compare(x.least(), y.least()));
        System.out.println("CROWD " + Packs.HEAD);
        for (Packs.Seen s : out.subList(0, Math.min(8, out.size()))) System.out.println("CROWD " + Packs.row(s));
        Packs.summary(out, 0);
        return all = out;
    }

    /** The numbers the lens and the seats are held to: a hero no smaller than 130 of 1080 lines, 150 where three or fewer stand against him, and the lens no more than 1.15 times back. */
    @Test
    void nobodyIsAToyOnAnEmptyField() {
        List<String> wrong = new ArrayList<>();
        for (Packs.Seen s : all()) {
            if (s.back() > 1.15 + 1e-6) wrong.add("the lens goes " + s.back() + " times back: " + Packs.row(s));
            if (s.least() < (s.pack().now().size() <= 3 ? 150 : 130)) wrong.add("a hero is small: " + Packs.row(s));
        }
        assertEquals(List.of(), wrong);
    }

    /** A land's boss is the largest thing on the field, at least 1.7 times a hero, and nobody stands before him. */
    @Test
    void aLandsBossIsAGiant() {
        List<String> wrong = new ArrayList<>();
        int bosses = 0;
        for (Packs.Seen s : all()) {
            List<Stage.Seen> px = Stage.covered(s.seats(), s.shot(), LOOK.fov(), 1920, 1080, 24);
            for (int i = 0; i < s.pack().now().size(); i++) {
                String n = s.pack().now().get(i).name();
                boolean land = Packs.BOSSES.contains(n);
                if (!land && !Packs.MINIS.contains(n)) continue;
                bosses++;
                double hero = 0, tall = px.get(4 + i).tallPx();
                for (int k = 0; k < 4; k++) hero += px.get(k).tallPx() / 4;
                if (tall < (land ? 1.7 : 1.45) * hero) wrong.add(n + " is " + tall / hero + " times a hero: " + Packs.row(s));
                for (int k = 0; k < px.size(); k++) if (land && k != 4 + i && px.get(k).tallPx() >= tall) wrong.add("somebody is seen larger than " + n + ": " + Packs.row(s));
                double[] shown = Packs.shown(s.seats(), s.shot()).get(4 + i);
                if (shown[0] < 0.96) wrong.add("somebody stands before " + n + ", " + shown[0] + ": " + Packs.row(s));
            }
        }
        assertTrue(bosses > 50, bosses + " bosses");
        assertEquals(List.of(), wrong);
    }

    /** No head is hidden, of nobody more than the legs, and no body lies under a plate: the turns, the enemies' plates, the band's, the moves, the card. */
    @Test
    void everybodyIsSeen() {
        List<String> wrong = new ArrayList<>();
        for (Packs.Seen s : all()) {
            if (s.head() < 0.99) wrong.add("a head is hidden: " + Packs.row(s));
            if (s.hidden() < 0.75) wrong.add("a body is hidden: " + Packs.row(s));
            if (!s.under().isEmpty()) wrong.add("under a plate: " + Packs.row(s));
            for (Stage.Seat x : s.seats()) {
                double[] on = Sight.body(x, s.shot(), LOOK.fov(), 0);
                if (on[0] < 42 || on[2] > 1878) wrong.add("beside the picture of a window 1.7 times as wide as high: " + Packs.row(s));
            }
        }
        assertEquals(List.of(), wrong);
    }

    /** The two ranks are what they were: whoever stands behind stands behind everybody of the front rank, on the ground and in the picture; nobody stands in anybody; the band stands where it stood in the last fight. */
    @Test
    void theRanksAreReadOffThePicture() {
        List<String> wrong = new ArrayList<>();
        Set<List<Stage.Seat>> bands = new HashSet<>();
        for (Packs.Seen s : all()) {
            bands.add(new ArrayList<>(s.seats().subList(0, 4)));
            for (int i = 0; i < s.seats().size(); i++) for (int k = 0; k < s.seats().size(); k++) {
                Stage.Seat a = s.seats().get(i).body(), b = s.seats().get(k).body();
                if (i == k || a.enemy() != b.enemy()) continue;
                if (i < k && a.f0() < b.f1() && b.f0() < a.f1() && a.r0() < b.r1() && b.r0() < a.r1()) wrong.add("two stand in each other: " + Packs.row(s));
                if (!back(s, i) || back(s, k)) continue;
                double[] x = Sight.body(a, s.shot(), LOOK.fov(), 0.9), y = Sight.body(b, s.shot(), LOOK.fov(), 0.9);
                if (a.inner() < b.outer()) wrong.add("the back rank stands in the front one: " + Packs.row(s));
                if ((x[0] + x[2] - y[0] - y[2]) * (a.enemy() ? 1 : -1) < 0) wrong.add("one behind is seen before one of the front: " + Packs.row(s));
            }
        }
        assertEquals(List.of(), wrong);
        assertEquals(2, bands.size(), "a band with two in front and one with one each have one way to stand");
    }

    private static boolean back(Packs.Seen s, int i) {
        return i < 4 ? i >= s.pack().fronts() : s.pack().now().get(i - 4).back();
    }

    /**
     * What hangs over the enemies' heads while he chooses finds its place: on no plate, on no other mark, before nobody's face, and near its own head. (A great one that stands right under the
     * enemies' plates may wear its own mark on its brow, in one formation of a hundred: there is no other place near it.)
     */
    @Test
    void everyMarkHasItsPlace() {
        List<String> wrong = new ArrayList<>();
        double most = 0;
        int brows = 0, near = 0, count = 0;
        for (Packs.Seen s : all()) {
            List<Marks.Mark> marks = new ArrayList<>();
            List<int[]> faces = new ArrayList<>();
            for (int i = 4; i < s.seats().size(); i++) {
                double[] on = Sight.body(s.seats().get(i), s.shot(), LOOK.fov(), 0);
                on = Sight.ours(on);
                marks.add(new Marks.Mark((on[0] + on[2]) / 2, on[1], i == 4 ? "Skull" : "Blade", i != 4, "24", i == 4 ? "Glass" : null, 2, 1, i == 4 ? 2 : 0, 0.7, 0.4, 0));
                int[] face = Sight.face(s.seats().get(i), s.shot(), LOOK.fov());
                double[] ours = Sight.ours(new double[]{face[0], face[1], face[2], face[3]});
                faces.add(new int[]{(int) ours[0], (int) ours[1], (int) ours[2], (int) ours[3]});
            }
            List<int[]> panels = Marks.panels(KIT, s.pack().star());
            int[][] at = Marks.settle(KIT, marks, panels, faces);
            for (int i = 0; i < at.length; i++) {
                int[] r = at[i];
                for (int[] h : faces) {
                    if (!cross(r, h)) continue;
                    if (h == faces.get(i) && r[1] <= h[1] && r[1] + r[3] < h[1] + 0.55 * h[3]) brows++;
                    else wrong.add("a mark over a face: " + Packs.row(s));
                }
                for (int[] p : panels) if (cross(r, p)) wrong.add("a mark under a plate: " + Packs.row(s));
                for (int k = 0; k < i; k++) if (cross(r, at[k])) wrong.add("a mark on a mark: " + Packs.row(s));
                double off = Math.hypot(at[i][0] + at[i][2] / 2.0 - marks.get(i).x(), at[i][1] + at[i][3] - marks.get(i).y()) * Zoom.ALL;
                most = Math.max(most, off);
                if (off < 200) near++;
                count++;
            }
        }
        System.out.printf(Locale.ROOT, "CROWD %d marks: %d nearer than 200 px to their heads, the farthest %.0f px; %d on a brow%n", count, near, most, brows);
        assertEquals(List.of(), wrong);
        assertTrue(near > 0.96 * count && most < 360, near + " of " + count + " marks hang near their heads, the farthest " + most + " px off");
        assertTrue(brows <= Math.round(all().size() / 100.0), brows + " marks hang on a brow");
    }

    private static boolean cross(int[] a, int[] b) {
        return a[0] < b[0] + b[2] && b[0] < a[0] + a[2] && a[1] < b[1] + b[3] && b[1] < a[1] + a[3];
    }

    /**
     * Whoever runs to strike stands free before its target: whoever of the target's side is in the way steps aside, no farther than three blocks and into nobody, and what the fight's eye sees of
     * the runner and of the one it strikes is more than their legs.
     */
    @Test
    void whoeverRunsToStrikeIsSeenToStrike() {
        List<String> wrong = new ArrayList<>();
        Crowd.Numbers n = LOOK.rankNumbers().close();
        int runs = 0, aside = 0, partly = 0;
        double far = 0;
        for (Packs.Seen s : all()) for (int i = 0; i < s.seats().size(); i++) for (int k = 0; k < s.seats().size(); k++) {
            Stage.Seat by = s.seats().get(i), at = s.seats().get(k);
            if (by.enemy() == at.enemy()) continue;
            List<Stage.Seat> rest = new ArrayList<>(s.seats());
            rest.remove(i);
            double[] st = Crowd.stance(by, at, rest, s.shot().eye(), LOOK.clear(), n);
            Stage.Seat stand = by.at(st[0], st[1]);
            double[] step = Crowd.makeWay(stand, at, rest, s.shot().eye(), n);
            runs++;
            List<Stage.Seat> now = new ArrayList<>();
            for (int j = 0; j < rest.size(); j++) {
                Stage.Seat o = rest.get(j);
                if (!Double.isNaN(step[j])) {
                    aside++;
                    far = Math.max(far, Math.abs(step[j] - o.r()));
                    o = o.at(o.f(), step[j]);
                }
                now.add(o);
                Stage.Seat a = o.body(), b = stand.body();
                if (o.enemy() == at.enemy() && !rest.get(j).equals(at) && a.f0() < b.f1() && b.f0() < a.f1() && a.r0() < b.r1() && b.r0() < a.r1()) wrong.add("one stands in the runner: " + Packs.row(s));
            }
            now.add(stand);
            double his = Packs.head(now, s.shot(), now.size() - 1), its = Packs.head(now, s.shot(), rest.indexOf(at));
            if (his < 0.85) partly++;
            if (his < 0.7) wrong.add("the runner's head is hidden, " + his + ": " + i + " at " + k + " " + Packs.row(s));
            if (its < 0.6) wrong.add("the head of the one it strikes is hidden, " + its + ": " + i + " at " + k + " " + Packs.row(s));
        }
        java.util.Map<String, Integer> kinds = new java.util.TreeMap<>();
        for (String w : wrong) kinds.merge(w.replaceAll("[,:].*", ""), 1, Integer::sum);
        System.out.printf(Locale.ROOT, "CROWD %d runs, %d steps aside, %.1f blocks at most; %d with less than 0.85 of the runner's head to be seen; wrong: %s%n", runs, aside, far, partly, kinds);
        assertEquals(List.of(), wrong.subList(0, Math.min(12, wrong.size())), wrong.size() + " of " + runs);
        assertTrue(far <= 3.01, "somebody steps " + far + " blocks aside");
        assertTrue(partly <= runs / 1000, partly + " runners stand behind somebody");
    }

    /** A bolt from anyone at anyone of the other side has a way that passes everybody else. */
    @Test
    void aBoltPassesEverybodyElse() {
        int ways = 0, plain = 0, through = 0;
        double widest = 0;
        List<String> wrong = new ArrayList<>();
        for (Packs.Seen s : all()) for (Stage.Seat c : s.seats()) for (Stage.Seat t : s.seats()) {
            if (c.enemy() == t.enemy()) continue;
            List<Stage.Seat> other = new ArrayList<>();
            for (Stage.Seat o : s.seats()) if (o != c && o != t) other.add(o);
            double d = Math.hypot(t.f() - c.f(), t.r() - c.r());
            double[] from = {c.f() + 0.5 * (t.f() - c.f()) / d, c.r() + 0.5 * (t.r() - c.r()) / d, 1.0}, to = {t.f(), t.r(), 0.5 * t.size().tall()};
            Stage.Path way = Stage.path(from, to, other, EffectCue.BOLT_CLEAR, c.size().halfWide() + 0.1, t.size().halfWide() * 0.9);
            ways++;
            if (way.straight()) plain++;
            widest = Math.max(widest, way.swing());
            if (Stage.struck(way, other, 0, null) > 0) {
                through++;
                wrong.add("a bolt flies through somebody: " + Packs.row(s));
            }
        }
        System.out.printf(Locale.ROOT, "CROWD %d bolts, %d straight, the widest swing %.1f blocks, %d through somebody%n", ways, plain, widest, through);
        assertEquals(List.of(), wrong.subList(0, Math.min(8, wrong.size())), through + " of " + ways);
    }

    /** Those who are left stand again without a jump: the band stays, the enemies walk no farther than they must, and the eye glides to a place it had not to jump to. */
    @Test
    void whoIsLeftWalksNoFartherThanHeMust() {
        double most = 0, all = 0;
        int n = 0;
        for (Packs.Pack p : Packs.rooms()) {
            Packs.Seen s = Packs.see(p);
            for (int gone = 0; gone < p.now().size() && p.now().size() > 1; gone++) {
                List<Stage.Size> sizes = new ArrayList<>();
                List<Boolean> back = new ArrayList<>();
                List<Stage.Seat> was = new ArrayList<>();
                for (int i = 0; i < p.now().size(); i++) {
                    if (i == gone) continue;
                    sizes.add(Packs.box(p.now().get(i).name()));
                    back.add(p.now().get(i).back());
                    was.add(s.seats().get(4 + i));
                }
                Stage.Columns c = Stage.enemiesAgain(s.seats().subList(0, 4), 0, sizes, back, was, LOOK.numbers(), LOOK.rankNumbers(), LOOK.lens(Stage.Ranks.COLUMNS), Lineup.ASPECT, BattleHud.corner(p.star(), sizes.size()), LOOK.nearest());
                assertEquals(s.seats().subList(0, 4), c.seats().subList(0, 4), p.where() + ": the band walks");
                for (int i = 0; i < was.size(); i++) {
                    double way = Math.hypot(was.get(i).f() - c.seats().get(4 + i).f(), was.get(i).r() - c.seats().get(4 + i).r());
                    most = Math.max(most, way);
                    all += way;
                    n++;
                }
            }
        }
        System.out.printf(Locale.ROOT, "CROWD when one has fallen those who are left walk %.1f blocks on the average, %.1f at most%n", all / n, most);
        assertTrue(all / n < 2.2, "they walk " + all / n + " blocks on the average");
        assertTrue(most < 7, "somebody walks " + most + " blocks");
    }
}
