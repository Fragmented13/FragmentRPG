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

    /** The scale the game gives a creature, least and most (its model asset, 0.7.7); a boss is drawn no smaller in 0.8.3, and since Dec 24 a land's boss half as large again (clips.json scale). */
    private static final double[] SCALES = {1.0, 1.25, 1.5};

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
                        theirs.add(LOOK.unit(n).box().scaled(n.equals(f[0]) ? scale : StageTable.scale(n)));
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
            for (Moments.Scene sc : M.scenes().values()) {
                if (!sc.name().startsWith("won")) continue;
                for (Moments.Beat b : sc.beats()) {
                    if (!b.does().equals("shot")) continue;
                    String name = b.str("shot"), where = name + ", " + s.name;
                    List<Stage.Seat> band = inArc(M.shot(name), s.seats.subList(0, s.party), 0, s.watch);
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

    /** A band in the places it takes for a picture (Shots.arc). */
    private static List<Stage.Seat> inArc(Moments.Shot shot, List<Stage.Seat> band, int mine, double watch) {
        List<Stage.Seat> out = new ArrayList<>();
        List<double[]> to = Shots.arc(shot, band, mine, watch);
        for (int i = 0; i < band.size(); i++) out.add(band.get(i).at(to.get(i)[0], to.get(i)[1]));
        return out;
    }

    /** Whether the line from one point to another goes through the box of a body or of a thing that stands there. */
    private static boolean hides(double[] a, double[] b, double f, double r, double half, double tall) {
        double[] low = {f - half, r - half, 0}, high = {f + half, r + half, tall};
        double t0 = 0, t1 = 1;
        for (int i = 0; i < 3; i++) {
            double d = b[i] - a[i];
            if (Math.abs(d) < 1e-9) {
                if (a[i] < low[i] || a[i] > high[i]) return false;
                continue;
            }
            double x = (low[i] - a[i]) / d, y = (high[i] - a[i]) / d;
            t0 = Math.max(t0, Math.min(x, y));
            t1 = Math.min(t1, Math.max(x, y));
            if (t0 > t1) return false;
        }
        return true;
    }

    /** Where a boss falls something of its own rolls out of it: the ground before its feet, a block and a half toward the lens and as much to each side, is in the picture with nobody before it. */
    private static void before(String where, Shots.View v, Stage.Seat star, List<Stage.Seat> all) {
        for (double k : new double[]{0, 0.08}) {
            double[] e = new double[3];
            for (int i = 0; i < 3; i++) e[i] = v.eye()[i] + (v.at()[i] - v.eye()[i]) * k;
            double df = e[0] - star.f(), dr = e[1] - star.r(), d = Math.hypot(df, dr);
            for (double to : new double[]{0, 0.8, 1.6}) for (double side : new double[]{-1.2, 0, 1.2}) {
                double[] p = {star.f() + df / d * to + dr / d * side, star.r() + dr / d * to - df / d * side, 0.05};
                double[] on = Stage.onScreen(new Stage.Seat(p[0], p[1], new Stage.Size(0.05, 0.05, 0.05, 0.4), false), e, v.at(), LOOK.fov(), 1920, 1080);
                assertTrue(on != null && on[3] < 1080 && on[0] > 0 && on[2] < 1920, where + ": the ground before it is out of the picture, " + to + " and " + side + ": " + java.util.Arrays.toString(on));
                for (Stage.Seat o : all) if (!o.enemy() && Math.hypot(o.f() - e[0], o.r() - e[1]) < d) {
                    double[] back = Stage.onScreen(new Stage.Seat(o.f(), o.r(), new Stage.Size(0.05, 0.05, 0.3, o.size().tall()), false), e, v.at(), LOOK.fov(), 1920, 1080);
                    assertTrue(back == null || back[1] >= 1080 || back[2] <= 0 || back[0] >= 1920, where + ": one of the band stands in the picture before it, " + java.util.Arrays.toString(back));
                }
                for (Stage.Seat o : all) if (!o.enemy()) assertTrue(!hides(e, p, (o.f0() + o.f1()) / 2, o.r(), Math.max(o.size().halfWide(), (o.f1() - o.f0()) / 2), o.size().tall()), where + ": one of the band stands before the ground at its feet, " + to + " and " + side);
            }
        }
    }

    /** Whether a thing that stands there, its broad side to the eye (f, r, half as wide, how tall), comes between an eye and a point: a weapon or a banner is thin, a trophy no deeper than half a block. */
    private static boolean before(double[] e, double[] p, double[] t) {
        double df = t[0] - e[0], dr = t[1] - e[1], d = Math.hypot(df, dr);
        df /= d;
        dr /= d;
        double to = (p[0] - e[0]) * df + (p[1] - e[1]) * dr, at = d - Math.min(0.45, t[2]);
        if (to <= at) return false;                                                 // it stands behind them
        double k = at / to, side = (p[0] - e[0]) * k * dr - (p[1] - e[1]) * k * df, up = e[2] + (p[2] - e[2]) * k;
        return Math.abs(side) < t[2] && up < t[3];
    }

    /**
     * Two of the four were hidden in every won scene he saw (Dec 24). Now: for every mix of one to four of the five heroes, each of them the player's in turn, in the things
     * of each of the three lands, in every scene a fight is won with and beside everything that is taken of a boss: each one's head is in the picture, seen from its eye as the
     * scene begins and as near as it creeps, with no other hero, no standard and no trophy before any part of it; the player's own hero stands in the middle; and what
     * stands there with them is in the picture too.
     */
    @Test
    void everyFaceOfTheBandIsSeen() {
        dev.fragment.rpg.stage.Pieces P = dev.fragment.rpg.stage.Pieces.defaults();
        List<String> heroes = List.of("Tank", "Warrior", "Mage", "Healer", "Ranger");
        int faces = 0;
        double nearest = 9;
        for (int mix = 1; mix < 32; mix++) {
            List<String> who = new ArrayList<>();
            for (int i = 0; i < 5; i++) if ((mix >> i & 1) == 1) who.add(heroes.get(i));
            if (who.size() > 4) continue;
            List<Stage.Size> mine = new ArrayList<>(), theirs = List.of(LOOK.unit("Trork Chieftain").box(), LOOK.unit("Trork Warrior").box());
            List<Boolean> back = new ArrayList<>();
            for (String n : who) {
                mine.add(Look.PERSON);
                back.add(back(n));
            }
            Stage.Columns c = Stage.columns(mine, back, theirs, List.of(false, false), LOOK.numbers(), LOOK.rankNumbers(), LOOK.lens(Stage.Ranks.COLUMNS), Lineup.ASPECT);
            double watch = c.shot().eye()[1];
            for (int set = 1; set <= 3; set++) for (int me = 0; me < who.size(); me++) for (Moments.Scene sc : M.scenes().values()) {
                if (!sc.name().startsWith("won")) continue;
                Moments.Beat shot = sc.beats().stream().filter(b -> b.does().equals("shot")).findFirst().orElseThrow();
                Moments.Beat arc = sc.beats().stream().filter(b -> b.does().equals("arc")).findFirst().orElseThrow(() -> new AssertionError(sc.name() + ": they stay in the seats of the fight"));
                assertTrue(arc.str("shot").equals(shot.str("shot")) && arc.at() < shot.at() && arc.at() == 0, sc.name() + ": they take their places for another picture, or after it has begun");
                List<Stage.Seat> band = inArc(M.shot(shot.str("shot")), c.seats().subList(0, who.size()), me, watch);
                Shots.View v = Shots.band(M.shot(shot.str("shot")), band, watch, LOOK.fov(), Lineup.ASPECT);
                for (Map.Entry<String, Moments.Star> star : M.stars().entrySet()) {
                    boolean boss = star.getValue().as() == UnitDef.Role.BOSS || star.getKey().equals("Trork Chieftain");      // (a land's boss's is stood in its own scene, a mini-boss's in the other)
                    if (sc.name().equals("won-boss") && !boss || sc.name().equals("won-mini") && boss) continue;
                    String trophy = star.getValue().trophy();
                    List<double[]> things = new ArrayList<>();                      // {f, r, half as wide, how tall}
                    for (Moments.Beat b : sc.beats()) {
                        if (!b.does().equals("piece")) continue;
                        String word = b.str("piece").replace("{trophy}", trophy).replace("{cls}", who.get(me));
                        dev.fragment.rpg.stage.Pieces.Look l = P.look(word);
                        if (!l.stays()) continue;                                   // (light, dust and cracks)
                        double[] at = dev.fragment.rpg.stage.Pieces.place(b.str("where"), new double[]{0, 0}, false, band, b.num("ahead", 0), b.num("side", 0), v.eye());
                        things.add(new double[]{at[0], at[1], l.wide() / 2 * b.num("size", 1) * 0.8, l.tall() * b.num("size", 1)});
                    }
                    for (double k : new double[]{0, 0.1}) {
                        double[] e = new double[3];
                        for (int i = 0; i < 3; i++) e[i] = v.eye()[i] + (v.at()[i] - v.eye()[i]) * k;
                        for (int i = 0; i < band.size(); i++) {
                            Stage.Seat x = band.get(i);
                            String where = sc.name() + ", " + who + " of land " + set + ", " + who.get(i) + " beside " + who.get(me) + " with " + trophy;
                            double df = e[0] - x.f(), dr = e[1] - x.r(), d = Math.hypot(df, dr);
                            for (double side : new double[]{-0.27, 0, 0.27}) for (double up : new double[]{0.74, 0.86, 0.98}) {
                                double[] p = {x.f() + df / d * 0.24 + dr / d * side, x.r() + dr / d * 0.24 - df / d * side, up * x.size().tall()};
                                for (int o = 0; o < band.size(); o++) if (o != i) assertTrue(!hides(e, p, band.get(o).f(), band.get(o).r(), 0.39, 1.95), where + ": " + who.get(o) + " stands before the face");
                                for (double[] t : things) assertTrue(!before(e, p, t), where + ": something stands before the face");
                                faces++;
                            }
                        }
                        for (double[] t : things) {
                            double[] on = Stage.onScreen(new Stage.Seat(t[0], t[1], new Stage.Size(Math.min(0.45, t[2]), Math.min(0.45, t[2]), t[2], t[3]), false), e, v.at(), LOOK.fov(), 1920, 1080);
                            assertTrue(on != null && on[0] > -40 && on[2] < 1960 && on[3] < 1080, sc.name() + " with " + who + " and " + trophy + ": what stands beside them is out of the picture, " + java.util.Arrays.toString(on));
                        }
                    }
                }
                // his own stands in the middle: nobody but one of a pair is nearer to it
                double mf = 0, mr = 0;
                for (Stage.Seat x : band) {
                    mf += x.f() / band.size();
                    mr += x.r() / band.size();
                }
                double off = Math.hypot(band.get(me).f() - mf, band.get(me).r() - mr);
                int nearer = 0;
                for (Stage.Seat x : band) if (Math.hypot(x.f() - mf, x.r() - mr) < off - 0.02) nearer++;
                assertTrue(nearer <= 1, sc.name() + ", " + who + ": " + who.get(me) + " is his, and stands at the end");
                for (int i = 0; i < band.size(); i++) for (int o = 0; o < i; o++) nearest = Math.min(nearest, Math.hypot(band.get(i).f() - band.get(o).f(), band.get(i).r() - band.get(o).r()));
            }
        }
        System.out.println("SHOTS " + faces + " points of faces, none hidden; two of them never stand nearer than " + nearest);
        assertTrue(nearest > 1.1, "two of them stand " + nearest + " apart");
    }

    @Test
    void whomAShotIsAboutIsSeen() {
        Map<String, Double> least = new TreeMap<>(), under = new TreeMap<>();
        int asked = 0;
        for (Stands s : formations()) {
            Stage.Seat star = s.seats.get(s.party);
            for (String name : List.of("low", "belly", "near", "wide", "fall", "half", "half near", "half back")) {
                Shots.View v = Shots.body(M.shot(name), star, s.seats, s.watch, LOOK.fov(), Lineup.ASPECT);
                String where = name + ", " + s.name;
                sound(where, v, star, s.seats);
                assertTrue(Shots.sees(v, star, s.seats, LOOK.fov(), Lineup.ASPECT), where + ": somebody stands before it");
                double shown = Shots.shown(v, star, s.seats, LOOK.fov(), Lineup.ASPECT);
                least.merge(name, shown, Math::min);
                if (name.equals("near") || name.equals("belly") || name.startsWith("half")) under.merge(name, headAt(v, star), Math::min);
                assertTrue((v.eye()[1] - star.r()) * (s.watch - star.r()) > 0, where + ": the picture crosses the lane");
                asked++;
            }
        }
        System.out.println("SHOTS least shown: " + least + " of " + asked);
        assertTrue(least.get("wide") > 0.7, "of one that falls most is seen: " + least);
        System.out.println("SHOTS the head's top, from the picture's: " + under);
        for (double u : under.values()) assertTrue(u > 0.05, "its head is cut off by the picture's edge: " + under);
    }

    /** How far down the picture a point of its upright middle stands, 0 to 1: its head at 1, its chin at about 0.78, its feet at 0. */
    private static double down(Shots.View v, Stage.Seat star, double share) {
        double[] on = Stage.onScreen(new Stage.Seat(star.f(), star.r(), new Stage.Size(0.05, 0.05, 0.05, share * star.size().tall()), star.enemy()), v.eye(), v.at(), LOOK.fov(), 1920, 1080);
        return on == null ? Double.NaN : on[1] / 1080;
    }

    /** The eye has crept toward what it looks at, by a share of the way. */
    private static Shots.View crept(Shots.View v, double share) {
        double[] e = new double[3];
        for (int i = 0; i < 3; i++) e[i] = v.eye()[i] + (v.at()[i] - v.eye()[i]) * share;
        return new Shots.View(e, v.at());
    }

    /**
     * What a scene tells of an enemy stands at the picture's foot (Title, Moment.boss), and whom it is about is seen over it: in every room of the lands, in every scene with such
     * a title, by every eye that scene has while the title stands: a boss's face over its crest, however far the eye has crept in; an ordinary enemy whole over its card.
     */
    @Test
    void itsTitleNeverLiesOnItsFace() {
        dev.fragment.rpg.rules.Rules k = dev.fragment.rpg.rules.Rules.play();
        k.lay("foes");
        Kit kit = Kit.load();
        double crest = Moment.boss(kit, "Void Guardian", null).top() * Zoom.MOMENT / 1080, card = (kit.places.real("RpgTitleLeft")[1] + 8 * Zoom.TITLE) / 1080;
        Map<String, double[]> worst = new TreeMap<>();
        int asked = 0;
        for (dev.fragment.rpg.rules.foes.Foes.Room r : k.foes().rooms()) {
            List<Stage.Size> mine = new ArrayList<>(), theirs = new ArrayList<>();
            List<Boolean> mineBack = new ArrayList<>(), theirsBack = new ArrayList<>();
            for (String n : PARTIES[0]) {
                mine.add(Look.PERSON);
                mineBack.add(back(n));
            }
            for (String n : r.foes()) {
                theirs.add(LOOK.unit(n).box());
                UnitDef d = k.foes().creature(n).def();
                theirsBack.add(d == null ? back(n) : d.rank == UnitDef.Rank.BACK);
            }
            Stage.Columns c = Stage.columns(mine, mineBack, theirs, theirsBack, LOOK.numbers(), LOOK.rankNumbers(), LOOK.lens(Stage.Ranks.COLUMNS), Lineup.ASPECT);
            for (String n : new java.util.LinkedHashSet<>(r.foes())) {
                Stage.Seat star = c.seats().get(PARTIES[0].length + r.foes().indexOf(n));
                Moments.Star about = M.stars().get(n);
                List<String> moments = about == null ? List.of(Moments.MEETS) : List.copyOf(about.lines().keySet());
                for (String moment : moments) {
                    Moments.Scene sc = M.scene(about == null ? Moments.MEETS : about.scenes().get(moment));
                    if (sc == null) continue;
                    for (Moments.Beat t : sc.beats()) {
                        if (!t.does().equals("title")) continue;
                        Moments.Beat eye = null;
                        double creeps = 0;
                        List<Moments.Beat> eyes = new ArrayList<>();
                        for (Moments.Beat b : sc.beats()) {                 // what the picture is as the title comes, and what it becomes while it stands
                            if (b.at() > t.at() + t.ms()) break;
                            if (b.does().equals("creep")) creeps = b.num("share", 0.25);
                            if (!b.does().equals("shot") && !b.does().equals("overview")) continue;
                            if (b.at() <= t.at()) eye = b;
                            else eyes.add(b);
                        }
                        if (eye != null) eyes.addFirst(eye);
                        for (Moments.Beat e : eyes) {
                            if (e.does().equals("overview")) continue;      // (the fight's own: the boss stands far off, and what he is told by then has been read)
                            Moments.Shot shot = M.shot(e.str("shot"), n);           // (one of them may have an eye of its own)
                            Shots.View v = shot.over() ? Shots.shoulder(star, c.seats().get(0), c.seats(), c.shot().eye()[1], LOOK.fov(), Lineup.ASPECT) : Shots.body(shot, star, c.seats(), c.shot().eye()[1], LOOK.fov(), Lineup.ASPECT);
                            if (v == null) continue;
                            boolean great = moment.equals(Moments.ENTERS);
                            for (Shots.View w : List.of(v, crept(v, shot.over() ? 0 : creeps))) {
                                String where = n + " " + moment + ", " + e.str("shot") + " in " + r.id();
                                double head = down(w, star, 0.98), chin = down(w, star, 0.80), feet = down(w, star, 0.02);
                                worst.merge((about == null ? "an ordinary one, " : n + " " + moment + ", ") + e.str("shot"), new double[]{head, chin, feet}, (x, y) -> new double[]{Math.min(x[0], y[0]), Math.max(x[1], y[1]), Math.max(x[2], y[2])});
                                assertTrue(head > 0.005, where + ": its head is cut off, at " + head);
                                assertTrue(chin < (great ? crest : card), where + ": its face ends at " + chin + ", under what is told of it");
                                if (about == null) assertTrue(feet < card + 0.03, where + ": it stands behind its card, its feet at " + feet);
                                asked++;
                            }
                        }
                    }
                }
            }
        }
        StringBuilder b = new StringBuilder(String.format(Locale.ROOT, "SHOTS over a title (a crest's top %.2f, a card's %.2f): the highest head, the lowest chin and feet", crest, card));
        worst.forEach((n, w) -> b.append(String.format(Locale.ROOT, "%n  %-40s %.2f  %.2f  %.2f", n, w[0], w[1], w[2])));
        System.out.println(b);
        assertTrue(asked > 150, "only " + asked);
    }

    /** An enemy he meets for the first time (Moments.MEETS): in every room of the lands each kind that may be new is seen from near, whole over its card; one of the back row over those before it. */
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
                theirs.add(LOOK.unit(n).box().scaled(StageTable.scale(n)));
                UnitDef d = k.foes().creature(n).def();
                theirsBack.add(d == null ? back(n) : d.rank == UnitDef.Rank.BACK);
            }
            Stage.Columns c = Stage.columns(mine, mineBack, theirs, theirsBack, LOOK.numbers(), LOOK.rankNumbers(), LOOK.lens(Stage.Ranks.COLUMNS), Lineup.ASPECT);
            for (String n : new java.util.LinkedHashSet<>(r.foes())) {
                if (M.stars().containsKey(n)) for (String name : List.of("low", "belly", "near", "wide", "fall", "half", "half near", "half back")) {        // a boss of the lands: the shots its scenes take
                    Stage.Seat star = c.seats().get(PARTIES[0].length + r.foes().indexOf(n));
                    Shots.View v = Shots.body(M.shot(name), star, c.seats(), c.shot().eye()[1], LOOK.fov(), Lineup.ASPECT);
                    sound(name + " of the " + n + " in " + r.id(), v, star, c.seats());
                    assertTrue(Shots.sees(v, star, c.seats(), LOOK.fov(), Lineup.ASPECT), name + " of the " + n + " in " + r.id() + ": somebody stands before it");
                    bosses.merge(name + " of the " + n, headAt(v, star), Math::min);
                    if (name.equals("fall")) before(n + " in " + r.id(), v, star, c.seats());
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
        // (the Void Crawler, long and low, fills 0.37 of the picture's height and 0.59 of its width)
        worst.forEach((n, w) -> assertTrue(w[0] > 0.5 && w[1] > 0.05 && w[2] > 0.36 && w[3] < 0.82, n + ": " + java.util.Arrays.toString(w)));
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
                if (!s.name.equals(String.join("+", PARTIES[0]) + " against " + String.join("+", f) + " at 1.5")) continue;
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

    /** A block of a ruin stands right before the lens (his game, Dec 24: the Void Guardian without legs): the eye rises until it sees them to the feet, and no farther; with nothing there it stays. */
    @Test
    void theEyeRisesOverABlockBeforeTheLens() {
        double[] eye = {0, 1.5, 0}, at = {0, 2.4, 7};
        List<double[]> feet = List.of(new double[]{-0.7, 0.4, 7}, new double[]{0, 0.4, 7}, new double[]{0.7, 0.4, 7});
        for (double tall : new double[]{0, 1, 1.5}) for (double far : new double[]{0.8, 1.5, 3}) {
            double[] low = {-1, 0, far}, high = {1, tall, far + 1};
            Shots.Clear c = (a, b) -> tall == 0 || !Shots.crosses(a, b, low, high);
            double up = Shots.rise(eye, at, feet, c);
            for (double[] f : feet) assertTrue(c.between(f, new double[]{0, 1.5 + up, 0}), "a block " + tall + " high " + far + " before the lens hides the feet");
            if (tall == 0) assertEquals(0, up);
            if (up > 0) assertTrue(feet.stream().anyMatch(f -> !c.between(f, new double[]{0, 1.5 + up - 0.35, 0})), "it rises farther than it has to");
        }
        Shots.Clear roof = (a, b) -> Math.max(a[1], b[1]) < 1.6;                // nothing is seen from higher up: it stays where it was put
        assertEquals(0, Shots.rise(eye, new double[]{0, 1, 7}, List.of(new double[]{0, 1.7, 7}), roof));
    }
}
