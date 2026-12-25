package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Foes;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Crowd;
import dev.fragment.rpg.stage.Moments;
import dev.fragment.rpg.stage.Plays;
import dev.fragment.rpg.stage.Stage;
import dev.fragment.rpg.stage.StagePlayer;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;

/**
 * Every pack a fight can lay, and what the player sees of it (Dec 24): how far back the lens goes, how tall the smallest and the largest hero is on a picture 1080 high,
 * how tall a boss is beside a hero, what stands before whom, and how much of the picture between the plates the bodies fill. The packs: every room of the lands, as it opens,
 * against a band with two and one in front; and, out of simulated journeys, every set of enemies that ever stands together afterwards (some fallen, one hatched, called, risen), stood as the fight stands
 * them then: the band where it stood. A test helper and a table (StageTable packs); game code never calls it.
 */
final class Packs {
    private Packs() { }

    static final Look LOOK = Look.load();
    private static final RulesData DATA = RulesData.defaults();
    private static final Kit KIT = Kit.load();
    /** The largest of a land, and those between. */
    static final List<String> BOSSES = List.of("Trork Chieftain", "Feastmaster", "Void Guardian", "Great Void Eye"), MINIS = List.of("Aberrant Brute", "Hedera", "Firesteel Golem", "Voidtaken Bear");

    /** One who stands there: its name in the rules and its row. */
    record One(String name, boolean back) {
        @Override
        public String toString() {
            return name + (back ? "/b" : "");
        }
    }

    /** A pack: where it was met, those who stood there as the fight began, and those who stand there now (the same, as it opens); how many of the band stand in front. */
    record Pack(String where, List<One> first, List<One> now, int fronts, boolean star) { }

    /** What is seen of a pack. boss: the largest of the bosses there beside the band's average hero, 0 with none; tallest: beside the tallest hero; hidden: the least of a body that shows; head: the least of a head; under: whose body lies under a plate. */
    record Seen(Pack pack, double back, double least, double most, double boss, double bossPx, double hidden, String whom, double head, String whose, double used, List<String> under, List<Stage.Seat> seats, Stage.Shot shot) { }

    // ---- the packs

    /** Every room as it opens. */
    static List<Pack> rooms() {
        Rules k = Rules.play();
        k.lay("foes");
        List<Pack> out = new ArrayList<>();
        for (Foes.Room r : k.foes().rooms()) {
            List<One> foes = new ArrayList<>();
            for (String n : r.foes()) {
                UnitDef d = k.foes().creature(n).def();
                foes.add(new One(n, (d == null ? DATA.enemy(n) : d).rank == UnitDef.Rank.BACK));
            }
            for (int fronts : new int[]{2, 1}) out.add(new Pack(r.id(), foes, foes, fronts, star(foes)));
        }
        return out;
    }

    private static boolean star(List<One> foes) {
        return foes.stream().anyMatch(o -> Moments.defaults().stars().containsKey(o.name));
    }

    /** What the fights of so many simulated journeys come to: every set that stands together after some have fallen or come in, once each. */
    static List<Pack> journeys(int seeds, String... bands) {
        Map<String, Pack> out = new LinkedHashMap<>();
        for (String band : bands) for (long seed = 1; seed <= seeds; seed++) {
            Rules k = Rules.play();
            k.lay("foes");
            Reel.travel(k, seed, band, (j, nth) -> {
                StagePlayer.Options opt = new StagePlayer.Options();
                opt.walks = true;
                opt.won = nth - 1;
                StagePlayer stage = new StagePlayer(k, Actions.defaults(), opt);
                Fight f = j.fight(stage);
                stage.watch(f.party, f.foes);
                SimPlayer sim = new SimPlayer(k, DATA);
                List<One> first = standing(f.foes);
                int fronts = (int) f.party.stream().filter(u -> u.rank == UnitDef.Rank.FRONT).count();
                String where = names(first);
                while (true) {
                    Unit u = f.advance();
                    stage.take();
                    List<One> now = standing(f.foes);
                    if (!now.isEmpty()) out.putIfAbsent(where + " > " + now + " " + fronts, new Pack(where, first, now, fronts, star(first)));
                    if (u == null) break;
                    Plays.answer(f, sim, u);
                }
                j.fought(f);
                return true;
            });
        }
        return new ArrayList<>(out.values());
    }

    private static List<One> standing(List<Unit> foes) {
        List<One> out = new ArrayList<>();
        for (Unit u : foes) if (u.hp > 0) out.add(new One(u.name, u.rank == UnitDef.Rank.BACK));
        return out;
    }

    private static String names(List<One> of) {
        return String.join("+", of.stream().map(One::name).toList());
    }

    static Stage.Size box(String name) {
        return LOOK.unit(name).box().scaled(StageTable.scale(name));
    }

    // ---- as the fight stands them

    /** Where the plates of those who stand there lie. */
    static Stage.Corner corner(Pack p) {
        return BattleHud.corner(KIT, star(p.now), p.now.size());
    }

    /** The seats and the shot a fight gives a pack (Lineup.lay, Lineup.again): the band's four first, then the enemies. */
    static Seen see(Pack p) {
        List<Stage.Size> mine = new ArrayList<>(), first = new ArrayList<>(), now = new ArrayList<>();
        List<Boolean> mineBack = new ArrayList<>(), firstBack = new ArrayList<>(), nowBack = new ArrayList<>();
        for (int i = 0; i < 4; i++) {
            mine.add(Look.PERSON);
            mineBack.add(i >= p.fronts);
        }
        for (One o : p.first) {
            first.add(box(o.name));
            firstBack.add(o.back);
        }
        for (One o : p.now) {
            now.add(box(o.name));
            nowBack.add(o.back);
        }
        Stage.Lens lens = LOOK.lens(Stage.Ranks.COLUMNS);
        Stage.Corner corner = corner(p);
        Stage.Columns c = Stage.columns(mine, mineBack, first, firstBack, LOOK.numbers(), LOOK.rankNumbers(), lens, Lineup.ASPECT, corner, LOOK.nearest());
        if (!p.now.equals(p.first)) c = Stage.enemiesAgain(c.seats().subList(0, 4), c.partySpread(), now, nowBack, null, LOOK.numbers(), LOOK.rankNumbers(), lens, Lineup.ASPECT, corner, LOOK.nearest());
        Stage.Shot shot = Stage.clear(Stage.fit(c.seats(), lens, Lineup.ASPECT, LOOK.rankNumbers(), LOOK.nearest()), c.seats(), lens, LOOK.rankNumbers(), corner);
        return measure(p, c.seats(), shot, corner);
    }

    static Seen measure(Pack p, List<Stage.Seat> seats, Stage.Shot shot, Stage.Corner corner) {
        List<Stage.Seen> seen = Stage.covered(seats, shot, LOOK.fov(), 1920, 1080, 24);
        double[][] shapes = new double[seats.size()][];
        for (int i = 0; i < shapes.length; i++) shapes[i] = Crowd.outline(seats.get(i), shot, LOOK.fov(), 0);
        double least = 1e9, most = 0, mean = 0, boss = 0, hidden = 1, head = 1;
        String whom = "", whose = "";
        for (int i = 0; i < 4; i++) {
            least = Math.min(least, seen.get(i).tallPx());
            most = Math.max(most, seen.get(i).tallPx());
            mean += seen.get(i).tallPx() / 4;
        }
        for (int i = 0; i < p.now.size(); i++) if (BOSSES.contains(p.now.get(i).name) || MINIS.contains(p.now.get(i).name)) boss = Math.max(boss, seen.get(4 + i).tallPx());
        List<String> under = new ArrayList<>();
        List<int[]> plates = plates(corner);
        for (int i = 0; i < seats.size(); i++) {
            String name = i < 4 ? "hero " + (i < p.fronts ? "f" : "b") : p.now.get(i - 4).name;
            double all = free(seats, shapes, i, shapes[i], shot), h = free(seats, shapes, i, Crowd.outline(seats.get(i), shot, LOOK.fov(), 1 - Crowd.HEAD), shot);
            if (all < hidden) {
                hidden = all;
                whom = name;
            }
            if (h < head) {
                head = h;
                whose = name;
            }
            for (int[] r : plates) {
                if (!lies(seats.get(i), shot, r)) continue;
                under.add(name);
                break;
            }
        }
        return new Seen(p, shot.back(), least, most, boss / mean, boss, hidden, whom, head, whose, used(shapes, plates), under, seats, shot);
    }

    /** Whether a part of a body lies under a plate of the interface. */
    static boolean lies(Stage.Seat s, Stage.Shot shot, int[] r) {
        double[] h = Crowd.outline(s, shot, LOOK.fov(), 0);
        for (int k = 0; k < h.length; k += 2) if (h[k] > r[0] + 1.5 && h[k] < r[0] + r[2] - 1.5 && h[k + 1] > r[1] + 1.5 && h[k + 1] < r[1] + r[3] - 1.5) return true;
        for (double[] c : new double[][]{{r[0], r[1]}, {r[0] + r[2], r[1]}, {r[0], r[1] + r[3]}, {r[0] + r[2], r[1] + r[3]}}) if (inside(h, c[0], c[1])) return true;
        return false;
    }

    /** Of each of those who stand there, how much of its body and how much of its head nobody hides: bodies as they are seen (Crowd.shape), not boxes. */
    static List<double[]> shown(List<Stage.Seat> seats, Stage.Shot shot) {
        double[][] shapes = new double[seats.size()][];
        for (int i = 0; i < shapes.length; i++) shapes[i] = Crowd.outline(seats.get(i), shot, LOOK.fov(), 0);
        List<double[]> out = new ArrayList<>();
        for (int i = 0; i < shapes.length; i++) out.add(new double[]{free(seats, shapes, i, shapes[i], shot), free(seats, shapes, i, Crowd.outline(seats.get(i), shot, LOOK.fov(), 1 - Crowd.HEAD), shot)});
        return out;
    }

    /** How much of one's head nobody hides. */
    static double head(List<Stage.Seat> seats, Stage.Shot shot, int i) {
        double[][] shapes = new double[seats.size()][];
        for (int k = 0; k < shapes.length; k++) shapes[k] = Crowd.outline(seats.get(k), shot, LOOK.fov(), 0);
        return free(seats, shapes, i, Crowd.outline(seats.get(i), shot, LOOK.fov(), 1 - Crowd.HEAD), shot);
    }

    /** How much of an outline of one of them is free of whoever stands nearer to the eye. */
    private static double free(List<Stage.Seat> seats, double[][] shapes, int i, double[] of, Stage.Shot shot) {
        double x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
        for (int k = 0; k < of.length; k += 2) {
            x0 = Math.min(x0, of[k]);
            x1 = Math.max(x1, of[k]);
            y0 = Math.min(y0, of[k + 1]);
            y1 = Math.max(y1, of[k + 1]);
        }
        int in = 0, all = 0;
        for (double x = x0 + 1.5; x < x1; x += 3) for (double y = y0 + 1.5; y < y1; y += 3) {
            if (!inside(of, x, y)) continue;
            all++;
            boolean hidden = false;
            for (int j = 0; j < shapes.length && !hidden; j++) hidden = j != i && away(seats.get(j), shot) < away(seats.get(i), shot) && inside(shapes[j], x, y);
            if (!hidden) in++;
        }
        return all == 0 ? 1 : in / (double) all;
    }

    private static double away(Stage.Seat s, Stage.Shot shot) {
        double[] e = shot.eye(), a = shot.at(), d = {a[0] - e[0], a[1] - e[1], a[2] - e[2]};
        return (s.f() - e[0]) * d[0] + (s.r() - e[1]) * d[1] - e[2] * d[2];
    }

    /** What of the screen is the interface's while a fight is on: {left, top, width, height}. */
    static List<int[]> plates(Stage.Corner corner) {
        List<int[]> out = new ArrayList<>();
        double z = Zoom.ALL;
        double[] rail = KIT.places.real("RpgRail"), band = KIT.places.real("RpgP0"), bar = KIT.places.real("RpgBarPanel"), card = KIT.places.real("RpgCardAll");
        out.add(new int[]{(int) rail[0], 0, (int) rail[2], (int) (158 * z)});                                  // the order of the turns, with the name under it
        out.add(new int[]{0, (int) band[1], (int) (322 * z), (int) (320 * z)});                                // the band's plates
        out.add(new int[]{(int) bar[0], (int) (bar[1] - 32 * z), (int) bar[2], (int) (bar[3] + 60 * z)});      // the moves and whose turn it is
        out.add(new int[]{(int) card[0], (int) card[1], (int) (1920 - card[0]), (int) (1080 - card[1])});      // the card
        if (corner != null) out.add(new int[]{(int) corner.left(), 0, 1920 - (int) corner.left(), (int) corner.bottom()});
        return out;
    }

    /** How much of the picture between the plates the bodies fill. */
    private static double used(double[][] shapes, List<int[]> plates) {
        int in = 0, of = 0;
        for (int x = 6; x < 1920; x += 12) for (int y = 164; y < 864; y += 12) {
            boolean plate = false;
            for (int[] r : plates) plate |= x >= r[0] && x < r[0] + r[2] && y >= r[1] && y < r[1] + r[3];
            if (plate) continue;
            of++;
            for (double[] h : shapes) if (inside(h, x, y)) {
                in++;
                break;
            }
        }
        return in / (double) of;
    }

    private static boolean inside(double[] h, double x, double y) {
        for (int i = 0; i < h.length; i += 2) {
            int j = (i + 2) % h.length;
            if ((h[j] - h[i]) * (y - h[i + 1]) - (h[j + 1] - h[i + 1]) * (x - h[i]) < 0) return false;
        }
        return true;
    }

    // ---- the table

    /** A row of the table. */
    static String row(Seen s) {
        return String.format(Locale.ROOT, "%5.2f  %4.0f %4.0f  %5s %5s  %4.0f%% %-16s %4.0f%% %-16s %4.0f%%  %s %s%s", s.back, s.least, s.most, s.boss == 0 ? "" : String.format(Locale.ROOT, "%.2f", s.boss), s.boss == 0 ? "" : String.format(Locale.ROOT, "%.0f", s.bossPx),
                100 * s.hidden, s.hidden > 0.995 ? "" : s.whom, 100 * s.head, s.head > 0.995 ? "" : s.whose, 100 * s.used, s.pack.fronts + "/" + (4 - s.pack.fronts), (s.pack.first.equals(s.pack.now) ? "OPENS " : s.pack.star ? "* " : "") + String.join(", ", s.pack.now.stream().map(One::toString).toList()),
                s.under.isEmpty() ? "" : "  UNDER " + s.under);
    }

    static final String HEAD = " back  hero px      boss        body shown             head shown             used  band  who";

    /** StageTable packs [seeds]: every room as it opens and every set the journeys come to, the worst first. */
    public static void main(String[] a) {
        int seeds = a.length > 0 ? Integer.parseInt(a[0]) : 6;
        for (int i = 1; i < a.length; i++) if (a[i].contains("=")) LOOK.set(a[i].split("=")[0], Double.parseDouble(a[i].split("=")[1]));
        List<Seen> all = new ArrayList<>();
        long t0 = System.nanoTime();
        for (Pack p : rooms()) all.add(see(p));
        double ms = (System.nanoTime() - t0) / 1e6 / all.size();
        if (seeds > 0) for (Pack p : journeys(seeds, "coop", "Tank+Ranger+Mage+Healer")) if (!p.first.equals(p.now)) all.add(see(p));
        all.sort((x, y) -> Double.compare(x.least, y.least));
        System.out.println(HEAD);
        for (Seen s : all) System.out.println(row(s));
        summary(all, ms);
    }

    static void summary(List<Seen> all, double ms) {
        Map<String, List<Seen>> by = new TreeMap<>();
        for (Seen s : all) {
            String kind = s.pack.now.stream().anyMatch(o -> BOSSES.contains(o.name)) ? "4 a land's boss" : s.pack.now.stream().anyMatch(o -> MINIS.contains(o.name)) ? "3 mini boss" : s.pack.now.size() > 3 ? "2 four or five" : "1 three or fewer";
            by.computeIfAbsent(kind, x -> new ArrayList<>()).add(s);
        }
        by.forEach((k, l) -> {
            double back = 0, far = 0, least = 1e9, mean = 0, boss = 1e9, hid = 1, head = 1, used = 0;
            int under = 0, small = 0;
            for (Seen s : l) {
                back += s.back / l.size();
                far = Math.max(far, s.back);
                least = Math.min(least, s.least);
                mean += s.least / l.size();
                if (s.boss > 0) boss = Math.min(boss, s.boss);
                hid = Math.min(hid, s.hidden);
                head = Math.min(head, s.head);
                used += s.used / l.size();
                if (!s.under.isEmpty()) under++;
                if (s.least < (s.pack.now.size() <= 3 ? 150 : 130)) small++;
            }
            System.out.printf(Locale.ROOT, "SUM %-16s %3d packs: back %.2f, at most %.2f; smallest hero %.0f, least %.0f (%d too small); boss at least %s; body shown %.0f%%, head %.0f%%; used %.0f%%; %d under a plate%n",
                    k, l.size(), back, far, mean, least, small, boss > 1e8 ? "-" : String.format(Locale.ROOT, "%.2f", boss), 100 * hid, 100 * head, 100 * used, under);
        });
        System.out.printf(Locale.ROOT, "SUM a room is laid in %.0f ms%n", ms);
    }
}
