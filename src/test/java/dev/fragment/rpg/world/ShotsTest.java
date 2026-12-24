package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Moments;
import dev.fragment.rpg.stage.Shots;
import dev.fragment.rpg.stage.Stage;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;

/**
 * Where the camera stands in the moments round a fight (stage.Shots, moments.json shots), looked through in the formations a
 * boss's fight has: the one a shot is about is seen, its head in the picture, the eye in nobody and over the grass, on the side
 * the fight is watched from.
 */
class ShotsTest {
    private static final Look LOOK = Look.load();
    private static final RulesData D = RulesData.defaults();
    private static final Moments M = Moments.defaults();

    /** A formation as Battle lays it: its seats, the party's first, how many those are, who of them a scene may pick, and the fight's own eye across the lane. */
    private record Stands(String name, List<Stage.Seat> seats, int party, List<Integer> before, double watch) { }

    private static final String[][] PARTIES = {{"Tank", "Warrior", "Mage", "Healer"}, {"Tank", "Warrior", "Ranger", "Healer"}, {"Warrior", "Mage"}, {"Tank", "Healer"}, {"Mage", "Bear", "Wolf", "Owl"}, {"Mage"}};
    private static final String[][] FOES = {{"Trork Chieftain", "Trork Warrior", "Trork Doctor Witch"}, {"Trork Chieftain", "Trork Warrior", "Ghoul"}, {"Trork Chieftain", "Wolf", "Wolf", "Skeleton Archer"},
            {"Trork Chieftain"}, {"Aberrant Brute", "Zombie", "Zombie"}, {"Aberrant Brute", "Zombie", "Skeleton Archer"}, {"Aberrant Brute", "Trork Warrior", "Trork Doctor Witch"}, {"Aberrant Brute"}};

    /** The scale the game gives a creature, least and most (its model asset, 0.7.7); a boss is drawn no smaller in 0.8.3. */
    private static final double[] SCALES = {1.0, 1.15, 1.35};

    private static List<Stands> formations() {
        List<Stands> out = new ArrayList<>();
        for (String[] p : PARTIES) {
            for (String[] f : FOES) {
                for (double scale : SCALES) {
                    List<Stage.Size> mine = new ArrayList<>(), theirs = new ArrayList<>();
                    List<Boolean> mineBack = new ArrayList<>(), theirsBack = new ArrayList<>();
                    for (String n : p) {
                        Look.UnitLook l = LOOK.unit(n);
                        mine.add(l == null || !java.util.Set.of("Bear", "Wolf", "Owl").contains(n) ? Look.PERSON : l.box());
                        mineBack.add(back(n));
                    }
                    for (String n : f) {
                        theirs.add(LOOK.unit(n).box().scaled(n.equals(f[0]) ? scale : 1));
                        theirsBack.add(back(n));
                    }
                    Stage.Columns c = Stage.columns(mine, mineBack, theirs, theirsBack, LOOK.numbers(), LOOK.rankNumbers(), LOOK.lens(Stage.Ranks.COLUMNS), Lineup.ASPECT);
                    List<Integer> before = new ArrayList<>();           // whom a scene picks stands in the front row, if anybody does (StagePlayer.him)
                    for (int i = 0; i < p.length; i++) if (!mineBack.get(i) || !mineBack.contains(false)) before.add(i);
                    out.add(new Stands(String.join("+", p) + " against " + String.join("+", f) + " at " + scale, c.seats(), p.length, before, c.shot().eye()[1]));
                }
            }
        }
        return out;
    }

    private static boolean back(String n) {
        for (UnitDef d : D.heroes()) if (d.name.equals(n)) return d.rank == UnitDef.Rank.BACK;
        for (UnitDef d : D.enemies()) if (d.name.equals(n)) return d.rank == UnitDef.Rank.BACK;
        return n.equals("Owl");
    }

    private static void sound(String where, Shots.View v, Stage.Seat star, List<Stage.Seat> all) {
        assertTrue(v.eye()[2] >= Shots.LOWEST, where + ": the eye is " + v.eye()[2] + " over the floor, in the grass");
        for (Stage.Seat o : all) {
            boolean in = v.eye()[0] > o.f0() - 0.3 && v.eye()[0] < o.f1() + 0.3 && v.eye()[1] > o.r0() - 0.3 && v.eye()[1] < o.r1() + 0.3 && v.eye()[2] < o.size().tall();
            assertTrue(!in, where + ": the eye is inside somebody at " + o);
        }
        double[] head = {star.f(), star.r(), 0.95 * star.size().tall()};
        double[] on = Stage.onScreen(new Stage.Seat(star.f(), star.r(), new Stage.Size(0.05, 0.05, 0.05, head[2]), star.enemy()), v.eye(), v.at(), LOOK.fov(), 1920, 1080);
        assertNotNull(on, where + ": it is behind the eye");
        assertTrue(on[1] >= 0 && on[0] >= 0 && on[2] <= 1920, where + ": its head is out of the picture at " + on[0] + ", " + on[1]);
    }

    /** How far down the picture the top of its head stands, 0 to 1. */
    private static double headAt(Shots.View v, Stage.Seat star) {
        double tall = star.size().tall();
        return Stage.onScreen(new Stage.Seat(star.f(), star.r(), new Stage.Size(0.05, 0.05, 0.05, tall), star.enemy()), v.eye(), v.at(), LOOK.fov(), 1920, 1080)[1] / 1080;
    }

    /** Where the band of dark behind a great moment's crest ends, of the picture's height (Kit VeilGold_2, 470 of 1080): what is above it lies in the dark. */
    private static final double CREST = 0.435;

    /**
     * A victory's crest and its scene are one picture: under the crest and its band of dark every face of the band stands free, and their feet are in the picture, in each
     * shot a won fight has, as it begins and as near as the eye creeps while the crest hangs (moments.json creep, a tenth of the way at the most).
     */
    @Test
    void theBandStandsUnderItsCrest() {
        Map<String, Double> face = new TreeMap<>(), feet = new TreeMap<>();
        for (Moments.Scene sc : M.scenes().values()) {
            if (!sc.name().startsWith("won")) continue;
            for (Moments.Beat b : sc.beats()) if (b.does().equals("creep")) assertTrue(b.num("share", 1) <= 0.1 + 1e-9, sc.name() + " creeps too near");
            for (Moments.Beat b : sc.beats()) if (b.does().equals("orbit")) assertTrue(b.at() >= Moment.LONG, sc.name() + ": the eye goes round them while the crest hangs");
        }
        for (Stands s : formations()) {
            List<Stage.Seat> band = s.seats.subList(0, s.party);
            for (Moments.Scene sc : M.scenes().values()) {
                if (!sc.name().startsWith("won")) continue;
                for (Moments.Beat b : sc.beats()) {
                    if (!b.does().equals("shot")) continue;
                    String name = b.str("shot"), where = name + ", " + s.name;
                    Shots.View v = Shots.band(M.shot(name), band, s.watch, LOOK.fov(), Lineup.ASPECT);
                    assertNotNull(v, where + ": no place to see them from");
                    for (double k : new double[]{0, 0.1}) {
                        double[] e = new double[3];
                        for (int i = 0; i < 3; i++) e[i] = v.eye()[i] + (v.at()[i] - v.eye()[i]) * k;
                        for (Stage.Seat x : band) {
                            double tall = x.size().tall();
                            Stage.Seat mask = new Stage.Seat(x.f(), x.r(), new Stage.Size(0.05, 0.05, 0.05, 0.86 * tall), false);
                            double[] on = Stage.onScreen(mask, e, v.at(), LOOK.fov(), 1920, 1080);
                            assertNotNull(on, where);
                            assertTrue(on[0] > 0 && on[2] < 1920, where + ": somebody stands beside the picture");
                            face.merge(name, on[1] / 1080, Math::min);
                            feet.merge(name, on[3] / 1080, Math::max);
                        }
                    }
                }
            }
        }
        System.out.println("SHOTS under the crest, the highest face: " + face + ", the lowest foot: " + feet);
        for (Map.Entry<String, Double> e : face.entrySet()) assertTrue(e.getValue() >= CREST - 0.02, e.getKey() + ": a face stands in the crest's dark, " + e.getValue());
        for (Map.Entry<String, Double> e : feet.entrySet()) assertTrue(e.getValue() <= 1.0, e.getKey() + ": somebody's feet are out of the picture, " + e.getValue());
    }

    @Test
    void whomAShotIsAboutIsSeen() {
        Map<String, Double> least = new TreeMap<>(), under = new TreeMap<>();
        int asked = 0;
        for (Stands s : formations()) {
            Stage.Seat star = s.seats.get(s.party);
            for (String name : List.of("low", "belly", "near", "wide")) {
                Shots.View v = Shots.body(M.shot(name), star, s.seats, s.watch, LOOK.fov(), Lineup.ASPECT);
                String where = name + ", " + s.name;
                sound(where, v, star, s.seats);
                assertTrue(Shots.sees(v, star, s.seats, LOOK.fov(), Lineup.ASPECT), where + ": somebody stands before it");
                double shown = Shots.shown(v, star, s.seats, LOOK.fov(), Lineup.ASPECT);
                least.merge(name, shown, Math::min);
                if (name.equals("near") || name.equals("belly")) under.merge(name, headAt(v, star), Math::min);
                assertTrue((v.eye()[1] - star.r()) * (s.watch - star.r()) > 0, where + ": the picture crosses the lane");
                asked++;
            }
        }
        System.out.println("SHOTS least shown: " + least + " of " + asked);
        assertTrue(least.get("wide") > 0.7, "of one that falls most is seen: " + least);
        System.out.println("SHOTS the head's top, from the picture's: " + under);
        for (double u : under.values()) assertTrue(u > 0.22, "its name would lie over its face: " + under);         // where the storyboard draws the name; the game's own place for it is seen in the game
    }

    /** An enemy he meets for the first time (Moments.MEETS): in every room of the lands each kind that may be new is seen from near, whole under its name; one of the back row over those before it. */
    @Test
    void aStrangerIsSeenFromNear() {
        dev.fragment.rpg.rules.Rules k = dev.fragment.rpg.rules.Rules.play();
        k.lay("foes");
        Map<String, double[]> worst = new TreeMap<>();
        Map<String, Double> bosses = new TreeMap<>();
        for (dev.fragment.rpg.rules.foes.Foes.Room r : k.foes().rooms()) {
            List<Stage.Size> mine = new ArrayList<>(), theirs = new ArrayList<>();
            List<Boolean> mineBack = new ArrayList<>(), theirsBack = new ArrayList<>();
            for (String n : PARTIES[0]) {
                mine.add(Look.PERSON);
                mineBack.add(back(n));
            }
            for (String n : r.foes()) {
                Look.UnitLook l = LOOK.unit(n);
                theirs.add(l.box());
                UnitDef d = k.foes().creature(n).def();
                theirsBack.add(d == null ? back(n) : d.rank == UnitDef.Rank.BACK);
            }
            Stage.Columns c = Stage.columns(mine, mineBack, theirs, theirsBack, LOOK.numbers(), LOOK.rankNumbers(), LOOK.lens(Stage.Ranks.COLUMNS), Lineup.ASPECT);
            for (String n : new java.util.LinkedHashSet<>(r.foes())) {
                if (M.stars().containsKey(n)) for (String name : List.of("low", "belly", "near", "wide")) {        // a boss of the lands: the shots its scenes take
                    Stage.Seat star = c.seats().get(PARTIES[0].length + r.foes().indexOf(n));
                    Shots.View v = Shots.body(M.shot(name), star, c.seats(), c.shot().eye()[1], LOOK.fov(), Lineup.ASPECT);
                    sound(name + " of the " + n + " in " + r.id(), v, star, c.seats());
                    assertTrue(Shots.sees(v, star, c.seats(), LOOK.fov(), Lineup.ASPECT), name + " of the " + n + " in " + r.id() + ": somebody stands before it");
                    bosses.merge(name + " of the " + n, headAt(v, star), Math::min);
                }
                if (!M.meets().containsKey(n)) continue;
                Stage.Seat star = c.seats().get(PARTIES[0].length + r.foes().indexOf(n));
                Shots.View v = Shots.body(M.shot("whole"), star, c.seats(), c.shot().eye()[1], LOOK.fov(), Lineup.ASPECT);
                String where = n + " in " + r.id();
                sound(where, v, star, c.seats());
                double[] on = Stage.onScreen(star, v.eye(), v.at(), LOOK.fov(), 1920, 1080);
                double high = (on[3] - on[1]) / 1080, shown = Shots.shown(v, star, c.seats(), LOOK.fov(), Lineup.ASPECT), head = headAt(v, star), wide = (on[2] - on[0]) / 1920;
                worst.merge(n, new double[]{shown, head, high, wide}, (x, y) -> new double[]{Math.min(x[0], y[0]), Math.min(x[1], y[1]), Math.min(x[2], y[2]), Math.max(x[3], y[3])});
                assertTrue(Shots.sees(v, star, c.seats(), LOOK.fov(), Lineup.ASPECT), where + ": somebody stands before it");
            }
        }
        StringBuilder b = new StringBuilder("SHOTS of a stranger, the worst of each (shown, its head's top, how high, how wide):");
        worst.forEach((n, w) -> b.append(String.format(Locale.ROOT, "%n  %-20s %.2f  %.2f  %.2f  %.2f", n, w[0], w[1], w[2], w[3])));
        System.out.println(b);
        System.out.println("SHOTS of the lands' bosses, their heads' tops: " + bosses);
        worst.forEach((n, w) -> assertTrue(w[0] > 0.5 && w[1] > 0.25 && w[2] > 0.4 && w[3] < 0.8, n + ": " + java.util.Arrays.toString(w)));
    }

    /** Over a shoulder of the band: the boss whole, the hero before him in the picture, and that in every fight that has somebody to stand before. */
    @Test
    void overAShoulderTheBossIsSeenWhole() {
        int none = 0, all = 0;
        double least = 1;
        for (Stands s : formations()) {
            Stage.Seat star = s.seats.get(s.party);
            for (int i : s.before) {
                Stage.Seat him = s.seats.get(i);
                Shots.View v = Shots.shoulder(star, him, s.seats, s.watch, LOOK.fov(), Lineup.ASPECT);
                all++;
                if (v == null) {
                    none++;
                    continue;
                }
                String where = "over " + i + "'s shoulder, " + s.name;
                sound(where, v, star, s.seats);
                least = Math.min(least, Shots.shown(v, star, s.seats, LOOK.fov(), Lineup.ASPECT));
                assertTrue(v.eye()[0] < him.f(), where + ": the eye stands before him");
                double[] he = Stage.onScreen(him, v.eye(), v.at(), LOOK.fov(), 1920, 1080), boss = Stage.onScreen(star, v.eye(), v.at(), LOOK.fov(), 1920, 1080);
                assertNotNull(he, where + ": he is behind the eye");
                assertTrue(he[2] > 0 && he[0] < 1920 && he[1] < 1080, where + ": he is not in the picture");
                assertTrue(he[3] - he[1] > (boss[3] - boss[1]) * 0.6, where + ": he is not near");
            }
        }
        System.out.println("SHOTS over a shoulder: " + all + ", none for " + none + ", least of the boss shown " + least);
        assertTrue(none * 20 <= all, none + " of " + all + " formations have no place for it");
        assertTrue(least > 0.55, "the boss is hidden: " + least);
    }

    /** What the two bosses' scenes look like, as numbers, for the storyboard (swarm folder, clips/scenes.py): every seat and every shot of the band of four. */
    @Test
    void theStoryboardsNumbers() {
        for (String[] f : new String[][]{FOES[0], FOES[4]}) {
            for (Stands s : formations()) {
                if (!s.name.equals(String.join("+", PARTIES[0]) + " against " + String.join("+", f) + " at 1.15")) continue;
                StringBuilder b = new StringBuilder("STORY {\"fight\": \"" + f[0] + "\", \"seats\": [");
                String[] names = new String[s.seats.size()];
                for (int i = 0; i < names.length; i++) names[i] = i < s.party ? PARTIES[0][i] : f[i - s.party];
                for (int i = 0; i < names.length; i++) {
                    Stage.Seat x = s.seats.get(i);
                    b.append(String.format(Locale.ROOT, "%s[\"%s\", %.3f, %.3f, %.3f, %.3f, %.3f, %.3f]", i == 0 ? "" : ", ", names[i], x.f(), x.r(), x.size().nose(), x.size().tail(), x.size().halfWide(), x.size().tall()));
                }
                b.append("], \"shots\": {");
                Stage.Seat star = s.seats.get(s.party);
                String sep = "";
                for (String name : List.of("low", "belly", "near", "wide", "shoulder")) {
                    Shots.View v = name.equals("shoulder") ? Shots.shoulder(star, s.seats.get(0), s.seats, s.watch, LOOK.fov(), Lineup.ASPECT) : Shots.body(M.shot(name), star, s.seats, s.watch, LOOK.fov(), Lineup.ASPECT);
                    b.append(String.format(Locale.ROOT, "%s\"%s\": [%.3f, %.3f, %.3f, %.3f, %.3f, %.3f]", sep, name, v.eye()[0], v.eye()[1], v.eye()[2], v.at()[0], v.at()[1], v.at()[2]));
                    sep = ", ";
                }
                Stage.Shot o = Stage.fit(s.seats, LOOK.lens(Stage.Ranks.COLUMNS), Lineup.ASPECT, LOOK.rankNumbers());
                b.append(String.format(Locale.ROOT, ", \"overview\": [%.3f, %.3f, %.3f, %.3f, %.3f, %.3f]", o.eye()[0], o.eye()[1], o.eye()[2], o.at()[0], o.at()[1], o.at()[2]));
                b.append(String.format(Locale.ROOT, "}, \"fov\": %.1f}", LOOK.fov()));
                System.out.println(b);
            }
        }
        assertEquals(5, M.stars().get("Trork Chieftain") == null ? 0 : 5);
    }
}
