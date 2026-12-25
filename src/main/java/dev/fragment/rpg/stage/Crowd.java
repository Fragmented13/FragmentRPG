package dev.fragment.rpg.stage;

import dev.fragment.rpg.stage.Stage.Corner;
import dev.fragment.rpg.stage.Stage.Lens;
import dev.fragment.rpg.stage.Stage.Seat;
import dev.fragment.rpg.stage.Stage.Shot;
import dev.fragment.rpg.stage.Stage.Size;
import dev.fragment.rpg.stage.Stage.View;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * How two ranks stand and from how near they are seen (Dec 24). Until then each rank was one line across the lane, its units a block and more apart: four in front of a last
 * boss took eight and a half blocks of depth, the lens went half as far back again, and everybody was a toy on a white field (seen in his game, Dec 24).
 *
 * <p>Now a rank is a zigzag of short lines: two abreast, one far from the eye and one near it, then one between them half a step behind, and so on. The largest of a side stands
 * in the first line with nobody before it. Two bodies are looked at as they are seen, not as boxes: a body is the outline of its head, shoulders, hips and feet, without what
 * stands out from it (Size.body: tentacles, claws, a pole on a back), and whoever stands nearer to the eye may come before the legs of the one behind and before nothing else
 * of it. The eye comes as near as the whole picture allows, not a box in the middle of it: over the ground between the plates, down to the moves' bar, and nobody under a plate.
 *
 * <p>Plain maths, no Hytale in it. Still two ranks a side under an eye 33 degrees down (Angel's pick of Dec 11).
 */
public final class Crowd {
    private Crowd() { }

    /**
     * stage.json "close". front: a first line's noses from the lane's middle, blocks. band: how far the two of the band's lines stand from each other across the lane, blocks. rows: the same for the enemies, blocks, at the most, and least at the least (the widest that does not cost
     * nearness is taken). half: how far behind a line the next of its rank begins at the least. apart: the ground between two bodies. behind: between the front rank's far edge and the back rank; step: the same for the band.
     * legs: how much of a body, from the ground up, whoever stands nearer to the eye may hide. markWide and markHigh: what hangs over an enemy's head while the player chooses,
     * half its width and its height, px: it may hang before nobody else's head.
     */
    public record Numbers(double front, double band, double rows, double least, double half, double apart, double behind, double step, double legs, double markWide, double markHigh, Picture picture) { }

    /**
     * What of a picture 1920 by 1080 the bodies may use (stage.json close.picture), px. top: under the order of the turns and the move's name; bottom: over the moves' bar;
     * side: kept free at the left and the right of a picture 1.7 times as wide as high (his window; what fits there fits 16 to 9); platesRight and platesTop: the band's plates, down in the left
     * corner; cardLeft and cardTop: the card, down in the right one. The enemies' plates in the upper right are told with each fight (Corner).
     */
    public record Picture(double top, double bottom, double side, double platesRight, double platesTop, double cardLeft, double cardTop) { }

    static final int W = 1920, H = 1080;
    /** By how much a window of 1.7 to 1 is narrower on each side than one of 16 to 9: what hangs on its edges stands so much further in. */
    static final double NARROW = (W - 1.7 * H) / 2;
    /** Whoever is so much taller than the next of a side, and at least so tall, is the great one there: it is hidden by nobody, not even its feet. */
    private static final double GREATER = 1.2, GREAT = 2.6;

    // ---------------------------------------------------------------------------------------- a body as it is seen

    /** A body's outline in the picture of a shot, 1920 by 1080, from a share of its height up: {x, y, x, y ...} in order round it. */
    public static double[] outline(Seat s, Shot shot, double fov, double low) {
        return shape(new View(shot.eye(), shot.at(), fov, W, H), s, low);
    }

    private static final double[][] UPRIGHT = {{0, 0.6}, {0.3, 1}, {0.75, 1}, {1, 0.45}}, BEAST = {{0, 0.85}, {0.35, 1}, {0.85, 1}, {1, 0.6}};

    /**
     * A body's outline in a view's picture, from a share of its height up: the hull of its feet, hips, shoulders and head, {x, y, x, y ...} in order round it. Held against
     * stills of his game (Dec 24): the bodies fill it nearly, where the hull of the box is half as large again.
     */
    static double[] shape(View v, Seat s, double low) {
        Size z = s.size().body();
        double[][] slabs = Stage.upright(z) ? UPRIGHT : BEAST;
        double[] x = new double[20], y = new double[20];
        int n = 0;
        double f0 = s.enemy() ? -z.nose() : -z.tail(), f1 = s.enemy() ? z.tail() : z.nose();
        for (int i = -1; i < slabs.length; i++) {
            double u, k;
            if (i < 0) {
                if (low <= 0) continue;
                u = low;
                k = at(slabs, low);
            } else {
                u = slabs[i][0];
                k = slabs[i][1];
                if (u <= low && low > 0) continue;
            }
            for (int a = 0; a < 4; a++) {
                double[] p = v.project(new double[]{s.f() + ((a & 1) == 0 ? f0 : f1) * k, s.r() + (a < 2 ? -1 : 1) * z.halfWide() * k, u * z.tall()});
                x[n] = p[0];
                y[n++] = p[1];
            }
        }
        return hull(x, y, n);
    }

    private static double at(double[][] slabs, double u) {
        for (int i = 1; i < slabs.length; i++) {
            if (u <= slabs[i][0]) return slabs[i - 1][1] + (slabs[i][1] - slabs[i - 1][1]) * (u - slabs[i - 1][0]) / (slabs[i][0] - slabs[i - 1][0]);
        }
        return slabs[slabs.length - 1][1];
    }

    private static double[] hull(double[] x, double[] y, int n) {
        for (int i = 1; i < n; i++) {                       // by x, then y
            double a = x[i], b = y[i];
            int j = i - 1;
            while (j >= 0 && (x[j] > a || x[j] == a && y[j] > b)) {
                x[j + 1] = x[j];
                y[j + 1] = y[j];
                j--;
            }
            x[j + 1] = a;
            y[j + 1] = b;
        }
        double[] h = new double[4 * n];
        int k = 0;
        for (int i = 0; i < n; i++) {
            while (k >= 2 && turn(h, k, x[i], y[i]) <= 0) k--;
            h[2 * k] = x[i];
            h[2 * k++ + 1] = y[i];
        }
        for (int i = n - 2, least = k + 1; i >= 0; i--) {
            while (k >= least && turn(h, k, x[i], y[i]) <= 0) k--;
            h[2 * k] = x[i];
            h[2 * k++ + 1] = y[i];
        }
        return Arrays.copyOf(h, 2 * (k - 1));
    }

    private static double turn(double[] h, int k, double x, double y) {
        double ox = h[2 * k - 4], oy = h[2 * k - 3], ax = h[2 * k - 2], ay = h[2 * k - 1];
        return (ax - ox) * (y - oy) - (ay - oy) * (x - ox);
    }

    /** Whether two outlines keep gap px between them (the separating axis test over both outlines' sides). */
    static boolean apart(double[] a, double[] b, double gap) {
        return splits(a, a, b, gap) || splits(b, a, b, gap);
    }

    private static boolean splits(double[] sides, double[] a, double[] b, double gap) {
        for (int i = 0; i < sides.length; i += 2) {
            int j = (i + 2) % sides.length;
            double nx = sides[j + 1] - sides[i + 1], ny = sides[i] - sides[j], len = Math.hypot(nx, ny);
            if (len < 1e-9) continue;
            double a0 = Double.MAX_VALUE, a1 = -Double.MAX_VALUE, b0 = Double.MAX_VALUE, b1 = -Double.MAX_VALUE;
            for (int k = 0; k < a.length; k += 2) {
                double d = (a[k] * nx + a[k + 1] * ny) / len;
                a0 = Math.min(a0, d);
                a1 = Math.max(a1, d);
            }
            for (int k = 0; k < b.length; k += 2) {
                double d = (b[k] * nx + b[k + 1] * ny) / len;
                b0 = Math.min(b0, d);
                b1 = Math.max(b1, d);
            }
            if (a1 + gap <= b0 || b1 + gap <= a0) return true;
        }
        return false;
    }

    /** How much of a body is its head, from its top down. */
    private static final double HEAD = 0.36;

    /** How much farther out in the picture one of the back rank is seen than any of the front, px. */
    private static final double BEHIND = 24;
    /** What is left between two bodies in the picture, px. */
    private static final double BETWEEN = 5;

    /** An outline with the box round it, by which most pairs are told apart at once. */
    private static final class Outline {
        final double[] of;
        final double x0, y0, x1, y1;

        Outline(double[] of) {
            this.of = of;
            double a = Double.MAX_VALUE, b = Double.MAX_VALUE, c = -Double.MAX_VALUE, d = -Double.MAX_VALUE;
            for (int k = 0; k < of.length; k += 2) {
                a = Math.min(a, of[k]);
                c = Math.max(c, of[k]);
                b = Math.min(b, of[k + 1]);
                d = Math.max(d, of[k + 1]);
            }
            x0 = a;
            y0 = b;
            x1 = c;
            y1 = d;
        }

        boolean apart(Outline o, double gap) {
            return x1 + gap <= o.x0 || o.x1 + gap <= x0 || y1 + gap <= o.y0 || o.y1 + gap <= y0 || Crowd.apart(of, o.of, gap);
        }
    }

    /** One who has a seat, as the eyes see it. */
    private static final class Placed {
        final Seat seat;
        final boolean great;
        private final View[] views;
        private final Numbers n;
        private final Outline[] whole, upper, head, mark;
        /** How far from each eye it is, and where across the picture its middle lies. */
        final double[] depth, x;

        Placed(Seat seat, boolean great, View[] views, Numbers n) {
            this.seat = seat;
            this.great = great;
            this.views = views;
            this.n = n;
            whole = new Outline[views.length];
            upper = new Outline[views.length];
            head = new Outline[views.length];
            mark = new Outline[views.length];
            depth = new double[views.length];
            x = new double[views.length];
            for (int i = 0; i < views.length; i++) {
                depth[i] = views[i].project(new double[]{seat.f(), seat.r(), 0})[2];
                x[i] = top(i)[0];
            }
        }

        private double[] top(int i) {
            Size z = seat.size().body();
            return views[i].project(new double[]{seat.f() + (seat.enemy() ? -1 : 1) * Stage.middle(z), seat.r(), z.tall()});
        }

        Outline whole(int i) {
            return whole[i] != null ? whole[i] : (whole[i] = new Outline(shape(views[i], seat, 0)));
        }

        /** What of it nobody may stand before: all but its legs, and of a great one all. */
        Outline upper(int i) {
            return upper[i] != null ? upper[i] : (upper[i] = new Outline(shape(views[i], seat, great ? 0.06 : n.legs())));
        }

        Outline head(int i) {
            return head[i] != null ? head[i] : (head[i] = new Outline(shape(views[i], seat, 1 - HEAD)));
        }

        /** What hangs over its head while the player chooses. */
        Outline mark(int i) {
            if (mark[i] != null) return mark[i];
            double[] t = top(i);
            double w = n.markWide() / views[i].back(), h = n.markHigh() / views[i].back();
            return mark[i] = new Outline(new double[]{t[0] - w, t[1] - 6 - h, t[0] + w, t[1] - 6 - h, t[0] + w, t[1] - 6, t[0] - w, t[1] - 6});
        }

        /** Whether it is seen farther out than one of the front rank, whatever their rows: who stands behind is to be read off the picture. */
        boolean behind(Placed front) {
            for (int i = 0; i < x.length; i++) if ((x[i] - front.x[i]) * (seat.enemy() ? 1 : -1) < BEHIND) return false;
            return true;
        }

        /** Whether these two stand clear of each other: on the ground, and as every one of the eyes sees them. loose: 0 as it should be; 1 what hangs over a head may hang before another's; 2 the ground alone counts. */
        boolean clearOf(Placed o, int loose) {
            Size a = seat.size().body(), b = o.seat.size().body();
            double s = seat.enemy() ? -1 : 1;
            double af = seat.f() + s * Stage.middle(a), bf = o.seat.f() + s * Stage.middle(b);
            if (Math.abs(af - bf) < (a.nose() + a.tail() + b.nose() + b.tail()) / 2 + n.apart() && Math.abs(seat.r() - o.seat.r()) < a.halfWide() + b.halfWide() + n.apart()) return false;
            for (int i = 0; i < views.length && loose < 2; i++) {
                Placed near = depth[i] <= o.depth[i] ? this : o, far = near == this ? o : this;
                if (!near.whole(i).apart(far.upper(i), n.apart() > 0 ? BETWEEN : 0)) return false;
                if (loose < 1 && seat.enemy() && !near.mark(i).apart(far.head(i), 0)) return false;
            }
            return true;
        }
    }

    // ---------------------------------------------------------------------------------------- the lines of a rank

    /** Ways to fill the lines of a rank of so many, from the lane's middle outward: where across the lane each stands, in halves of the distance between a line's two. */
    private static double[][][] ways(int n) {
        return switch (n) {
            case 0 -> new double[][][]{{}};
            case 1 -> new double[][][]{{{0}}, {{-0.8}}, {{0.8}}, {{0.4}}};
            case 2 -> new double[][][]{{{-1, 1}}, {{-0.5}, {0.7}}, {{0.5}, {-0.7}}, {{0}, {1}}, {{0}, {-0.4}}, {{-1}, {0.2}}};
            case 3 -> new double[][][]{{{-1, 1}, {0}}, {{0}, {-1, 1}}, {{-0.4}, {1}, {-0.7}}, {{0}, {-0.5, 1.5}}};
            case 4 -> new double[][][]{{{-1.1, 0.7}, {-0.7, 1.1}}, {{0}, {-1, 1}, {0}}, {{-1, 1}, {0}, {-1}}, {{-0.4}, {-1, 1}, {0.2}}};
            case 5 -> new double[][][]{{{-1, 1}, {0}, {-1, 1}}, {{-1.1, 0.7}, {-0.7, 1.1}, {-1.1}}, {{0}, {-1, 1}, {-0.4, 1.4}}};
            default -> {
                List<double[]> lines = new ArrayList<>();
                for (int left = n; left > 0; ) {
                    boolean two = lines.size() % 2 == 0 && left > 1;
                    lines.add(two ? new double[]{-1, 1} : new double[]{0});
                    left -= two ? 2 : 1;
                }
                yield new double[][][]{lines.toArray(new double[0][])};
            }
        };
    }

    /** The band's own ways: always the same few, even on both sides of the lane. */
    private static double[][][] bandWays(int n) {
        return switch (n) {
            case 1 -> new double[][][]{{{0}}};
            case 2 -> new double[][][]{{{-1, 1}}};
            case 3 -> new double[][][]{{{-1, 1}, {0}}};
            case 4 -> new double[][][]{{{-1, 1}, {-0.5, 1.5}}, {{0}, {-1, 1}, {0}}};
            default -> ways(n);
        };
    }

    /** How much more of a body may be hidden than was meant, once the eye has its place. */
    private static final double SLACK = 0.05;
    /** How many distances between the two of a line are tried, and by how much a line is moved out until it stands clear, blocks. */
    private static final int ROWS = 4;
    private static final double OUT = 0.08;

    /** One side that is to be stood, with what has been looked at for it: a body in a place looks the same whichever way its rank is filled. */
    private static final class Side {
        final List<Size> units;
        final List<Boolean> back;
        final boolean enemies;
        final View[] views;
        final Numbers n;
        final int great, fronts;
        private final Map<Size, Map<Long, Placed>> known = new HashMap<>();

        Side(List<Size> units, List<Boolean> back, boolean enemies, Lens lens, Numbers n) {
            this.units = units;
            this.back = back;
            this.enemies = enemies;
            this.n = n;
            // the enemies' side stands nearer to the eye than the band's more often than not (NEARER): it is looked at so
            views = new View[]{view(lens, 0.8, enemies ? -1.2 : 0), view(lens, 1.12, enemies ? -0.6 : 0)};
            great = great(units);
            int f = 0;
            for (boolean b : back) if (!b) f++;
            fronts = f;
        }

        private static View view(Lens lens, double back, double across) {
            double[] eye = Stage.eye(lens, back);
            eye[1] += across;
            return new View(eye, new double[]{lens.atF(), lens.atR() + across, lens.atU()}, lens.fov(), W, H, back);
        }

        /** Whether those who stand so are clear of each other as the eye of this shot sees them, wherever it came to stand. */
        boolean clear(List<Seat> all, int from, Shot shot, Lens lens, int loose) {
            View[] eye = {new View(shot.eye(), shot.at(), lens.fov(), W, H, shot.back())};
            // (they were stood for two eyes that this one stands between: a finger's breadth is let pass)
            Numbers near = new Numbers(n.front(), n.band(), n.rows(), n.least(), n.half(), 0, n.behind(), n.step(), n.legs() + SLACK, n.markWide() * 0.9, n.markHigh() * 0.9, n.picture());
            Placed[] p = new Placed[units.size()];
            for (int i = 0; i < p.length; i++) p[i] = new Placed(all.get(from + i), i == great, eye, near);
            for (int i = 0; i < p.length; i++) for (int j = 0; j < i; j++) if (!p[i].clearOf(p[j], loose)) return false;
            return true;
        }

        /** Of the distances tried between the two of a line the k-th, the widest first. */
        double rows(int k) {
            double most = enemies ? n.rows() : n.band();
            return most - (most - n.least()) * k / (ROWS - 1);
        }

        private Placed at(int unit, double r, int out) {
            Size z = units.get(unit);
            return known.computeIfAbsent(z, x -> new HashMap<>()).computeIfAbsent(Math.round(r * 1000) * 4096 + 2 * out + (unit == great ? 1 : 0),
                    x -> new Placed(new Seat((enemies ? 1 : -1) * (n.front() + out * OUT + z.body().nose()), r, z, enemies), unit == great, views, n));
        }

        /**
         * This side stood for one way of filling each rank's lines, the two of a line `rows` blocks apart; null where two of them cannot stand like that. The tallest of a rank stands in its
         * first line, the others the taller the farther from the eye. A line's noses are level, as near the lane's middle as the eyes see all of it clear of those who stand there already.
         */
        Seat[] stand(double[][] first, double[][] second, double rows, int loose) {
            Seat[] out = new Seat[units.size()];
            List<Placed> placed = new ArrayList<>();
            int from = 0;
            for (int rank = 0; rank < 2; rank++) {
                double[][] lines = rank == 0 ? first : second;
                List<Integer> group = new ArrayList<>();
                for (int i = 0; i < units.size(); i++) if (back.get(i) == (rank == 1)) group.add(i);
                if (group.isEmpty()) continue;
                group.sort((a, b) -> Double.compare(units.get(b).body().tall(), units.get(a).body().tall()));
                int[][] who = seated(group, lines);
                int before = rank == 0 ? 0 : placed.size(), nose = from;
                for (int l = 0; l < lines.length; l++) {
                    Placed[] line = null;
                    int step = nose;
                    for (boolean fine = false; step < nose + 100; step += fine ? 1 : 4) {       // by large steps until it is clear, and back to the first that is
                        Placed[] t = line(who[l], lines[l], rows, step, placed, before, loose);
                        if (t == NEVER) return null;
                        if (t == null) continue;
                        line = t;
                        if (fine || step == nose) break;
                        fine = true;
                        step -= 4;
                    }
                    if (line == null) return null;
                    for (int k = 0; k < line.length; k++) {
                        placed.add(line[k]);
                        out[who[l][k]] = line[k].seat;
                    }
                    nose = step + (int) Math.round(n.half() / OUT);
                }
                for (Placed p : placed) from = Math.max(from, (int) Math.ceil((Math.abs(p.seat.f()) + p.seat.size().body().tail() + (enemies ? n.behind() : n.step()) - n.front()) / OUT));
            }
            return out;
        }

        private static final Placed[] NEVER = {};

        /** A line with its noses so far out, if it is clear of everybody there; NEVER: its two are not clear of each other, however far out. */
        private Placed[] line(int[] who, double[] r, double rows, int out, List<Placed> placed, int before, int loose) {
            Placed[] line = new Placed[who.length];
            for (int k = 0; k < who.length; k++) {
                line[k] = at(who[k], r[k] * rows / 2, out);
                for (int o = 0; o < k; o++) if (!line[k].clearOf(line[o], loose)) return NEVER;
            }
            for (Placed p : line) for (int o = 0; o < placed.size(); o++) if (o < before && loose < 2 && !p.behind(placed.get(o)) || !p.clearOf(placed.get(o), loose)) return null;
            return line;
        }
    }

    /** Which of a rank (the tallest first) stands in which place of its lines. */
    private static int[][] seated(List<Integer> group, double[][] lines) {
        int[][] out = new int[lines.length][];
        List<int[]> places = new ArrayList<>();
        for (int l = 0; l < lines.length; l++) {
            out[l] = new int[lines[l].length];
            for (int k = 0; k < lines[l].length; k++) places.add(new int[]{l, k});
        }
        int[] best = places.remove(0);                      // the first line's place that is farthest from the eye is the tallest's
        out[best[0]][best[1]] = group.get(0);
        places.sort((a, b) -> Double.compare(lines[a[0]][a[1]], lines[b[0]][b[1]]));
        for (int i = 0; i < places.size(); i++) out[places.get(i)[0]][places.get(i)[1]] = group.get(i + 1);
        return out;
    }

    /** The one of a side that is nobody to stand before: by far the largest of them; -1 for none. */
    static int great(List<Size> units) {
        int best = -1;
        double next = 0;
        for (int i = 0; i < units.size(); i++) {
            double tall = units.get(i).body().tall();
            if (best < 0 || tall > units.get(best).body().tall()) {
                if (best >= 0) next = units.get(best).body().tall();
                best = i;
            } else {
                next = Math.max(next, tall);
            }
        }
        return best >= 0 && units.get(best).body().tall() >= GREAT && (units.size() == 1 || units.get(best).body().tall() >= GREATER * next) ? best : -1;
    }

    /** The band's own places: they are the same whoever it meets, so that a hero stands where he stood in the last fight. */
    static List<Seat> band(List<Size> party, List<Boolean> back, Lens lens, Numbers n) {
        Side side = new Side(party, back, false, lens, n);
        for (int loose = 0; loose < 3; loose++) for (int k = 0; k < ROWS; k++) {
            Seat[] best = null;
            double least = Double.MAX_VALUE;
            for (double[][] f : bandWays(side.fronts)) for (double[][] b : bandWays(party.size() - side.fronts)) {
                Seat[] s = side.stand(f, b, side.rows(k), loose);
                if (s == null) continue;
                double far = 0;
                for (Seat x : s) far = Math.max(far, x.outer());
                if (far >= least - 0.05) continue;
                least = far;
                best = s;
            }
            if (best != null) return new ArrayList<>(Arrays.asList(best));
        }
        throw new IllegalStateException("no place for a band of " + party);
    }

    /** How much nearer to the eye than the band's the enemies' side may stand, blocks: their plates lie over the upper right of the picture. */
    private static final double[] NEARER = {0, 0.5, 1, 1.5, 2, 2.5};

    /**
     * The two sides stood, the band in its places and the enemies by whichever way of filling their lines is seen from nearest (of ways as near the one with the fewer lines and the wider
     * rows), with the shot that holds everybody. was: where each of the enemies stands now (null: nobody does, or for one that has just come in); of ways nearly as near the one with the least walking.
     */
    static Stage.Columns lay(List<Seat> band, List<Size> enemies, List<Boolean> back, List<Seat> was, Lens lens, Numbers n, Corner corner, double nearest) {
        Side side = new Side(enemies, back, true, lens, n);
        for (int loose = 0; loose < 3; loose++) {
            Stage.Columns best = null, other = null;
            double least = Double.MAX_VALUE, next = Double.MAX_VALUE;
            for (int k = 0; k < ROWS; k++) for (double[][] f : ways(side.fronts)) for (double[][] b : ways(enemies.size() - side.fronts)) {
                Seat[] s = side.stand(f, b, side.rows(k), loose);
                if (s == null) continue;
                for (double nearer : NEARER) {
                    List<Seat> all = new ArrayList<>(band);
                    for (Seat x : s) all.add(x.at(x.f(), x.r() + nearer));
                    double cost = 0.012 * (f.length + b.length) + 0.008 * k + 0.01 * nearer + walked(was, all, band.size());
                    if (cost + nearest >= least) continue;
                    Shot shot = fit(all, lens, n, corner, nearest, least - cost - 1e-6);
                    if (shot == null) continue;
                    cost += shot.back();
                    if (!side.clear(all, band.size(), shot, lens, loose)) {
                        if (cost >= next) continue;
                        next = cost;
                        other = new Stage.Columns(all, shot, side.rows(k), side.rows(k));
                        continue;
                    }
                    least = cost;
                    best = new Stage.Columns(all, shot, side.rows(k), side.rows(k));
                }
            }
            if (best != null) return best;
            if (loose == 2 && other != null) return other;
        }
        throw new IllegalStateException("no place for " + enemies);
    }

    /** What it costs that those who stand already have to walk to these seats. */
    private static double walked(List<Seat> was, List<Seat> to, int from) {
        if (was == null) return 0;
        double way = 0;
        for (int i = 0; i < was.size(); i++) if (was.get(i) != null) way += Math.hypot(was.get(i).f() - to.get(from + i).f(), was.get(i).r() - to.get(from + i).r());
        return 0.02 * way / Math.max(1, was.size());
    }

    // ---------------------------------------------------------------------------------------- the shot

    /** The overview's steps back, of its nearest. */
    private static final double STEP = 0.02;
    /** What is left between the enemies' plates and a head under them, px. */
    private static final double PLATE = 10;

    /**
     * The overview: from as near as the picture holds everybody (nearest at the nearest), every body between the plates and none under one. The eye keeps its line, 33 degrees down; what it looks
     * at slides along the lane and the whole camera across it. most: no need to look from farther than that; null then.
     */
    static Shot fit(List<Seat> seats, Lens lens, Numbers n, Corner corner, double nearest, double most) {
        int lo = 0, hi = (int) Math.floor((Math.min(most, lens.maxBack()) - nearest) / STEP + 1e-6);
        if (hi < 0) return null;
        // whoever is seen whole from there is seen whole from farther back: halve the way until the nearest is found
        Shot best = frame(seats, lens, nearest + hi * STEP, n, corner, false);
        if (best == null) return most < lens.maxBack() ? null : frame(seats, lens, lens.maxBack(), n, corner, true);
        while (lo < hi) {
            int mid = (lo + hi) / 2;
            Shot s = frame(seats, lens, nearest + mid * STEP, n, corner, false);
            if (s == null) {
                lo = mid + 1;
            } else {
                hi = mid;
                best = s;
            }
        }
        return best;
    }

    static boolean probe(List<Seat> seats, Lens lens, double back, Numbers n, Corner corner) {
        return frame(seats, lens, back, n, corner, false) != null;
    }

    /** The shot from so far back, or null if it does not hold everybody (anyway: the best there is). */
    private static Shot frame(List<Seat> seats, Lens lens, double back, Numbers n, Corner corner, boolean anyway) {
        double[] eye = Stage.eye(lens, back);
        double lo = Double.MAX_VALUE, hi = -Double.MAX_VALUE;
        for (Seat s : seats) {
            lo = Math.min(lo, s.f0());
            hi = Math.max(hi, s.f1());
        }
        double[] at = {seats.isEmpty() ? 0 : (lo + hi) / 2 + lens.atF(), lens.atR(), lens.atU()};
        double far = Math.hypot(eye[1] - at[1], eye[2] - at[2]), down = (eye[2] - at[2]) / far, px = far * Math.tan(Math.toRadians(lens.fov()) / 2) / (H / 2.0);
        for (int pass = 0; pass < 10; pass++) {
            View v = new View(eye, at, lens.fov(), W, H, back);
            double[][] all = new double[seats.size()][];
            for (int i = 0; i < all.length; i++) {
                all[i] = shape(v, seats.get(i), 0);
                for (int k = 0; k < all[i].length; k++) if (Double.isNaN(all[i][k])) return null;
            }
            double[] move = settle(all, seats, n, corner, pass == 0);
            if (move == null) return anyway ? new Shot(eye, at, back) : null;
            if (pass > 0 && move[0] == 0 && move[1] == 0) return new Shot(eye, at, back);
            at[0] -= move[0] * px;
            double slide = -0.9 * move[1] * px / Math.max(0.1, down);
            eye[1] += slide;
            at[1] += slide;
        }
        return anyway ? new Shot(eye, at, back) : null;
    }

    /**
     * How far the picture has to move, right and down, for everybody to stand free of the plates and the edges: the least there is, {0, 0} where they do; first: to the middle of what is
     * free, whatever stands in the way there. Null: there is no way at all.
     */
    private static double[] settle(double[][] all, List<Seat> seats, Numbers n, Corner corner, boolean first) {
        Picture p = n.picture();
        double x0 = Double.MAX_VALUE, x1 = -Double.MAX_VALUE, y0 = Double.MAX_VALUE, y1 = -Double.MAX_VALUE;
        for (double[] h : all) for (int k = 0; k < h.length; k += 2) {
            x0 = Math.min(x0, h[k]);
            x1 = Math.max(x1, h[k]);
            y0 = Math.min(y0, h[k + 1]);
            y1 = Math.max(y1, h[k + 1]);
        }
        double left = NARROW + p.side() - x0, right = W - NARROW - p.side() - x1;
        if (left > right + 1) return null;
        if (first) return new double[]{(left + right) / 2, (p.top() + p.cardTop()) / 2 - (y0 + y1) / 2};
        double least = Double.MAX_VALUE;
        double[] best = null;
        for (int i = -1; i <= 32; i++) {
            double dx = i < 0 ? Math.max(left, Math.min(right, 0)) : left + (right - left) * i / 32, lo = p.top() - y0, hi = p.bottom() - y1;
            if (Math.abs(dx) >= least) continue;
            for (int j = 0; j < all.length; j++) {
                double[] h = all[j];
                for (int k = 0; k < h.length; k += 2) {
                    double x = h[k] + dx;
                    if (x < p.platesRight() + NARROW) hi = Math.min(hi, p.platesTop() - h[k + 1]);
                    if (x > p.cardLeft() - NARROW) hi = Math.min(hi, p.cardTop() - h[k + 1]);
                    if (corner != null && seats.get(j).enemy() && x > corner.left() - NARROW - 4) lo = Math.max(lo, corner.bottom() + PLATE - h[k + 1]);
                }
            }
            if (lo > hi + 1) continue;
            double dy = lo > hi ? (lo + hi) / 2 : Math.max(lo, Math.min(hi, 0)), cost = Math.abs(dx) + Math.abs(dy);
            if (cost < least) {
                least = cost;
                best = Math.abs(dx) < 1.5 && Math.abs(dy) < 1.5 ? new double[]{0, 0} : new double[]{dx, dy};
            }
        }
        return best;
    }
}
