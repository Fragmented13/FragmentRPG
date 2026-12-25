package dev.fragment.rpg.stage;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Where a fight's units stand and how its camera sees them (P3.1): plain maths, no Hytale in it, so the seats, the shot
 * and "nobody covers anybody" can be worked out and tested without the game.
 *
 * <p>Lane coordinates, in blocks: f runs along the lane from the party to the enemies with the lane's middle at 0, r runs
 * toward the camera's side (the party's right hand), u is up from the floor. A party unit faces +f, an enemy -f.
 *
 * <p>The formation is an echelon: on each side the front unit stands deepest (farthest from the camera) with its nose
 * at {@link Numbers#front} from the middle, and each next unit stands a step nearer the camera and further out, at the
 * smallest distance at which the camera sees it clear of everyone placed before it. Seen from a low camera across the
 * lane, units that stand behind one another in depth cover one another; units that stand further out and nearer never
 * do. The shot then backs off until the whole formation is in the picture, so a bigger fight is seen from further away.
 */
public final class Stage {
    private Stage() { }

    /** What of a body its picture is made of, round its feet as its box is: without what stands out from it, tentacles, claws, a pole on its back. */
    public record Trunk(double nose, double tail, double halfWide, double tall) { }

    /**
     * A unit's box around its feet: how far it reaches ahead (nose) and behind (tail), to each side, and up; and the trunk of it, where the box is more than that (null: it is
     * not). Whatever happens to a body (a hit, a run, a hold) goes by its box; what hides whom in the picture goes by its trunk.
     */
    public record Size(double nose, double tail, double halfWide, double tall, Trunk trunk) {
        public Size(double nose, double tail, double halfWide, double tall) {
            this(nose, tail, halfWide, tall, null);
        }

        public Size scaled(double s) {
            return new Size(nose * s, tail * s, halfWide * s, tall * s, trunk == null ? null : new Trunk(trunk.nose * s, trunk.tail * s, trunk.halfWide * s, trunk.tall * s));
        }

        /** Its trunk alone, as a box. */
        public Size body() {
            return trunk == null ? this : new Size(trunk.nose, trunk.tail, trunk.halfWide, trunk.tall);
        }
    }

    /** A unit's place: its feet at (f, r), its size, its side. */
    public record Seat(double f, double r, Size size, boolean enemy) {
        public double f0() {
            return enemy ? f - size.nose() : f - size.tail();
        }

        public double f1() {
            return enemy ? f + size.tail() : f + size.nose();
        }

        public double r0() {
            return r - size.halfWide();
        }

        public double r1() {
            return r + size.halfWide();
        }

        /** Its edge nearest the lane's middle and its edge farthest from it, as distances from the middle. */
        public double inner() {
            return Math.abs(f) - size.nose();
        }

        public double outer() {
            return Math.abs(f) + size.tail();
        }

        public Seat at(double f, double r) {
            return new Seat(f, r, size, enemy);
        }

        /** The same place with its trunk alone. */
        public Seat body() {
            return size.trunk() == null ? this : new Seat(f, r, size.body(), enemy);
        }
    }

    /**
     * The formation's numbers (stage.json "seats"): the front unit's nose from the lane's middle, the clear gap between
     * two units as the camera sees them, the front unit's depth, and the step toward the camera for each next one.
     */
    public record Numbers(double front, double gap, double deep, double step) { }

    /**
     * The overview shot (stage.json "camera"): the lens (the vertical angle, in degrees: check 10); what it looks at
     * (atF is added to the formation's middle along the lane; atR and atU are where on the lane's floor line); where the
     * eye stands at its nearest (fromF along the lane from its middle, fromR and fromU from what it looks at); the
     * shares of the picture's width kept free at the left and right; and how many times as far the eye may back off.
     */
    public record Lens(double fov, double atF, double atR, double atU, double fromF, double fromR, double fromU,
                       double left, double right, double maxBack) { }

    /** A shot: where the eye is, what it looks at (each f, r, u), and how far back it stands (1 is nearest). */
    public record Shot(double[] eye, double[] at, double back) { }

    /** How a unit shows in a picture: the share of it nothing covers and the picture holds, its height, its rectangle. */
    public record Seen(double shown, double tallPx, double x0, double y0, double x1, double y1) { }

    // ---------------------------------------------------------------------------------------- seats

    /**
     * The seats of a fight: the party's (front unit first), then the enemies'. A unit is put at the smallest distance
     * from the middle at which the eye sees it clear of everyone placed before it on its side, from the nearest and
     * from the farthest the eye may stand.
     */
    public static List<Seat> formation(List<Size> party, List<Size> enemies, Numbers n, Lens lens) {
        double[][] eyes = {eye(lens, 1), eye(lens, lens.maxBack())};
        List<Seat> seats = new ArrayList<>(side(party, false, n, eyes));
        seats.addAll(side(enemies, true, n, eyes));
        return seats;
    }

    /**
     * Where the eye stands when it is back times as far as its nearest: {f, r, u}. It stays near the lane's middle
     * whatever the formation (it turns to look at a lopsided one), so it is never further out than any unit: seen from
     * it, a unit further out and no deeper never stands behind one further in. The seats and the stance rest on that.
     */
    public static double[] eye(Lens lens, double back) {
        return new double[]{lens.fromF() * back, lens.atR() + lens.fromR() * back, lens.atU() + lens.fromU() * back};
    }

    /** One side's seats, front unit first, for eyes at {f, r} on the camera's side of the lane. */
    static List<Seat> side(List<Size> units, boolean enemies, Numbers n, double[][] eyes) {
        List<Seat> out = new ArrayList<>();
        double sign = enemies ? 1 : -1;
        for (int i = 0; i < units.size(); i++) {
            Size s = units.get(i);
            double r = n.deep() + n.step() * i;
            double inner = n.front();
            Seat seat = null;
            for (int tries = 0; tries < 2000; tries++, inner += 0.02) {
                seat = new Seat(sign * (inner + s.nose()), r, s, enemies);
                boolean clear = true;
                for (Seat p : out) {
                    if (seat.f0() < p.f1() + n.gap() && seat.f1() > p.f0() - n.gap() && seat.r0() < p.r1() && seat.r1() > p.r0()) clear = false;
                    for (double[] eye : eyes) {
                        double[] a = bearings(seat, eye), b = bearings(p, eye);
                        // the gap, as an angle at the nearer of the two
                        double g = n.gap() / (eye[1] - Math.min(seat.r0(), p.r0()));
                        if (a[0] < b[1] + g && a[1] > b[0] - g) clear = false;
                    }
                    if (!clear) break;
                }
                if (clear) break;
            }
            out.add(seat);
        }
        return out;
    }

    /** The span a seat's footprint takes of the eye's view along the lane: the least and the greatest (f - eye f) / (eye r - r) of its corners. */
    private static double[] bearings(Seat s, double[] eye) {
        double lo = Double.MAX_VALUE, hi = -Double.MAX_VALUE;
        for (double f : new double[]{s.f0(), s.f1()}) {
            for (double r : new double[]{s.r0(), s.r1()}) {
                double b = (f - eye[0]) / (eye[1] - r);
                lo = Math.min(lo, b);
                hi = Math.max(hi, b);
            }
        }
        return new double[]{lo, hi};
    }

    /**
     * Where an attacker stands to strike a target: beside it, never in front of it. It stands further in along the lane
     * (at least clear from the target's nose) and no nearer the camera, by the least way that leaves the eye a gap
     * between the two: a wide attacker close in front of a wide target would cover its far shoulder, so it stands a
     * little deeper instead (the Motion tab's "on the target's far side from the camera"). Whoever of the target's
     * side stands there makes way ({@link #makeWay}).
     *
     * @param eye where the camera stands, {f, r}
     * @return {f, r}
     */
    public static double[] stance(Seat attacker, Seat target, double[] eye, double clear) {
        double sign = target.enemy() ? 1 : -1;
        double[] best = null;
        double least = Double.MAX_VALUE;
        for (double deeper = 0; deeper <= 2.45; deeper += 0.35) {
            for (double c = clear; c <= clear + 3; c += 0.05) {
                Seat at = attacker.at(sign * (target.inner() - c - attacker.size().nose()), target.r() - deeper);
                double[] a = bearings(at, eye), t = bearings(target, eye);
                double g = 0.1 / (eye[1] - target.r());
                if (a[0] < t[1] + g && a[1] > t[0] - g) continue;
                double way = Math.hypot(c - clear, deeper);
                if (way < least - 1e-9) {
                    least = way;
                    best = new double[]{at.f(), at.r()};
                }
                break;
            }
        }
        return best != null ? best : new double[]{sign * (target.inner() - clear - attacker.size().nose()), target.r() - 0.7};
    }

    /**
     * Who makes way for an attacker that stands at its stance, and to what depth. If anyone of the target's side would
     * stand in the attacker or between it and the eye, everyone of that side who stands further in than the target
     * steps back (deeper, away from the camera) by the same amount, so their line keeps its shape and the attacker
     * stands in front of it, in the camera's sight. NaN for a unit that stays where it is.
     *
     * @param eye where the camera stands, {f, r}
     */
    public static double[] makeWay(Seat attackerAtStance, Seat target, List<Seat> seats, double[] eye) {
        double[] out = new double[seats.size()];
        java.util.Arrays.fill(out, Double.NaN);
        double[] a = bearings(attackerAtStance, eye);
        double back = 0;
        for (Seat o : seats) {
            if (o == target || o == attackerAtStance || o.enemy() != target.enemy() || o.inner() >= target.inner()) continue;
            double[] b = bearings(o, eye);
            double g = 0.1 / (eye[1] - o.r());
            boolean inSight = a[0] < b[1] + g && a[1] > b[0] - g;
            boolean inPlace = attackerAtStance.f0() < o.f1() + 0.1 && attackerAtStance.f1() > o.f0() - 0.1;
            // it is in the way unless it already stands wholly deeper than the attacker
            if ((inSight || inPlace) && o.r1() > attackerAtStance.r0() - 0.1) back = Math.max(back, o.r1() - (attackerAtStance.r0() - 0.1));
        }
        if (back <= 0) return out;
        for (int i = 0; i < seats.size(); i++) {
            Seat o = seats.get(i);
            if (o == target || o == attackerAtStance || o.enemy() != target.enemy() || o.inner() >= target.inner()) continue;
            out[i] = o.r() - back;
        }
        return out;
    }

    /**
     * The room a unit takes when it has fallen. One that stands upright (taller than it is long) lies behind its feet,
     * as long as it stood tall: the game's own Death and Sleep clips lay a person down backward. A beast is longer
     * than it is tall and lies within its own length.
     */
    public static Seat lying(Seat s) {
        Size z = s.size();
        if (z.tall() <= z.nose() + z.tail()) return s;
        return new Seat(s.f(), s.r(), new Size(z.nose(), Math.max(z.tail(), z.tall()), z.halfWide(), z.tall()), s.enemy());
    }

    // ---------------------------------------------------------------------------------------- a bolt's way

    /**
     * A bolt's way from a hand to a chest: a straight line, or a curve of the second degree drawn toward a third point
     * (it passes half-way to it). Its points are plain triples, so the same class serves the lane's {f, r, u} and the
     * world's {x, y, z}. A bolt is moved along it by length, so it flies at one speed however the curve is drawn.
     */
    public static final class Path {
        private static final int PARTS = 48;
        public final double[] from, via, to;
        private final double[] sums = new double[PARTS + 1];

        public Path(double[] from, double[] via, double[] to) {
            this.from = from;
            this.via = via;
            this.to = to;
            double[] last = from;
            for (int i = 1; i <= PARTS; i++) {
                double[] p = raw(i / (double) PARTS);
                sums[i] = sums[i - 1] + Math.sqrt((p[0] - last[0]) * (p[0] - last[0]) + (p[1] - last[1]) * (p[1] - last[1]) + (p[2] - last[2]) * (p[2] - last[2]));
                last = p;
            }
        }

        public boolean straight() {
            return via == null;
        }

        public double length() {
            return sums[PARTS];
        }

        /** The point that has the share p of the way behind it, p from 0 to 1. */
        public double[] at(double p) {
            return raw(t(p));
        }

        /** The way a bolt points there (not of unit length). */
        public double[] heading(double p) {
            double t = t(p);
            double[] d = new double[3];
            for (int i = 0; i < 3; i++) {
                d[i] = via == null ? to[i] - from[i] : 2 * (1 - t) * (via[i] - from[i]) + 2 * t * (to[i] - via[i]);
            }
            return d;
        }

        /** How far the way leaves the straight line between its ends, at most. */
        public double swing() {
            if (via == null) return 0;
            double[] line = sub(to, from);
            double len = Math.sqrt(dot(line, line)), most = 0;
            if (len <= 0) return 0;
            for (int i = 1; i < PARTS; i++) {
                double[] d = sub(raw(i / (double) PARTS), from);
                double along = dot(d, line) / len;
                most = Math.max(most, Math.sqrt(Math.max(0, dot(d, d) - along * along)));
            }
            return most;
        }

        private double[] raw(double t) {
            double[] p = new double[3];
            for (int i = 0; i < 3; i++) {
                p[i] = via == null ? from[i] + (to[i] - from[i]) * t : (1 - t) * (1 - t) * from[i] + 2 * t * (1 - t) * via[i] + t * t * to[i];
            }
            return p;
        }

        /** The curve's own parameter where the share p of its length lies behind. */
        private double t(double p) {
            p = Math.max(0, Math.min(1, p));
            if (via == null || sums[PARTS] <= 0) return p;
            double want = p * sums[PARTS];
            int i = 1;
            while (i < PARTS && sums[i] < want) i++;
            double part = sums[i] - sums[i - 1];
            return (i - 1 + (part <= 0 ? 0 : (want - sums[i - 1]) / part)) / PARTS;
        }
    }

    /**
     * The way a bolt takes from a caster's hand to its target's chest past the units that stand between the two
     * (lane coordinates). A bolt from a back seat would otherwise fly through whoever stands in front of its caster:
     * the first Frost Bolt on the new stage came out of the bear's mouth. The ways are tried in this order and the
     * first that is clear is taken: the straight line; the straight line from a hand held out toward the camera by
     * reach; the same to the side of the target that faces the camera (a target that stands tucked behind a bigger
     * neighbour is reached there, and from the camera a bolt that lands on that side lands on the target); from the
     * hand held out, a curve that swings toward the camera, so the bolt is seen to pass in front of the units in its
     * way, rising a little, by as little as clears them; and a curve over their heads. If none is clear, the one that
     * passes through the least. Clear means margin from every box of other.
     *
     * @param from   where it would start, {f, r, u}
     * @param to     where it lands
     * @param other  everyone but the caster and the target
     * @param reach  how far to the side the caster can hold a bolt out (its half width and a little)
     * @param toSide how far toward the camera from to the target's side is (a little less than its half width)
     */
    public static Path path(double[] from, double[] to, List<Seat> other, double margin, double reach, double toSide) {
        Path best = new Path(from, null, to);
        int least = struck(best, other, margin, null);
        if (least == 0) return best;
        double[] out = {from[0], from[1] + reach, from[2]};
        double[] side = {to[0], to[1] + toSide, to[2]};
        for (double[] end : new double[][]{to, side}) {
            Path way = new Path(out, null, end);
            int n = struck(way, other, margin, null);
            if (n == 0) return way;
            if (n < least) {
                least = n;
                best = way;
            }
        }
        for (double[] end : new double[][]{to, side}) {
            // the swing is drawn out where the units in the way stand, not at the middle
            List<Seat> hit = new ArrayList<>();
            struck(new Path(out, null, end), other, margin, hit);
            double f0 = Double.MAX_VALUE, f1 = -Double.MAX_VALUE, near = -Double.MAX_VALUE;
            for (Seat s : hit) {
                f0 = Math.min(f0, s.f0());
                f1 = Math.max(f1, s.f1());
                near = Math.max(near, s.r1());
            }
            double span = end[0] - out[0];
            double share = span == 0 ? 0.5 : Math.max(0.15, Math.min(0.85, ((f0 + f1) / 2 - out[0]) / span));
            double f = out[0] + span * share, u = Math.max(out[2], end[2]) + 0.5;
            for (double push = 0.2; push <= 4.0001; push += 0.2) {
                Path way = new Path(out, new double[]{f, near + margin + push, u + 0.1 * push}, end);
                int n = struck(way, other, margin, null);
                if (n == 0) return way;
                if (n < least) {
                    least = n;
                    best = way;
                }
            }
        }
        double tall = 0;
        for (Seat s : other) tall = Math.max(tall, s.size().tall());
        for (double up = tall + 0.5; up <= tall + 5.0001; up += 0.5) {
            // a curve passes half-way to the point it is drawn toward
            Path way = new Path(from, new double[]{(from[0] + to[0]) / 2, (from[1] + to[1]) / 2, 2 * up - (from[2] + to[2]) / 2}, to);
            int n = struck(way, other, margin, null);
            if (n == 0) return way;
            if (n < least) {
                least = n;
                best = way;
            }
        }
        return best;
    }

    /**
     * How much of a way passes through a unit or nearer to one than margin: the number of its points that do, of one
     * every twentieth of a block or so (a box's corner is not stepped over). The units struck are added to hit, in the
     * order given, if it is not null. The way's first and last twentieth are not looked at: a bolt leaves a hand and
     * lands on a chest, and either may lie within margin of a neighbour.
     */
    public static int struck(Path way, List<Seat> other, double margin, List<Seat> hit) {
        int n = Math.max(80, (int) Math.ceil(way.length() / 0.05)), count = 0;
        boolean[] seen = new boolean[other.size()];
        Seat[] bodies = new Seat[other.size()];                 // (past the tip of a tentacle a bolt may fly)
        for (int j = 0; j < bodies.length; j++) bodies[j] = other.get(j).body();
        for (int i = n / 20; i <= n - n / 20; i++) {
            double[] p = way.at(i / (double) n);
            for (int j = 0; j < other.size(); j++) {
                Seat s = bodies[j];
                if (p[0] > s.f0() - margin && p[0] < s.f1() + margin && p[1] > s.r0() - margin && p[1] < s.r1() + margin
                        && p[2] < s.size().tall() + margin) {
                    count++;
                    seen[j] = true;
                    break;
                }
            }
        }
        if (hit != null) {
            for (int j = 0; j < other.size(); j++) {
                if (seen[j]) hit.add(other.get(j));
            }
        }
        return count;
    }

    // ---------------------------------------------------------------------------------------- the shot

    /**
     * The overview for a formation: it stands back along its line until every unit is inside the picture's free width
     * (or as far back as it may), and at each step it looks at the point of the lane that puts the units in the
     * picture's middle (centre).
     */
    public static Shot fit(List<Seat> seats, Lens lens, double aspect) {
        int w = 1920, h = (int) Math.round(w / aspect);
        double back = 1;
        while (true) {
            double[] eye = eye(lens, back);
            double[] at = lookAt(seats, lens);
            double[] span = centre(seats, eye, at, lens, w, h);
            boolean ok = span[0] >= w * lens.left() - 1 && span[1] <= w * (1 - lens.right()) + 1;
            if (ok || back + 0.02 > lens.maxBack()) return new Shot(eye, at, back);
            back += 0.02;
        }
    }

    /**
     * Slides what the eye looks at along the lane until the units stand as far from the picture's left margin as from
     * its right, and returns the columns they then span, {leftmost, rightmost} px. The eye looks at the lane at a
     * slant and the two sides differ in size, so the middle of the seats is not the middle of what is seen of them:
     * the first fights on this stage stood a twentieth of the picture left of its middle. A step is never more than a
     * block, so a formation far too wide for the eye where it stands cannot throw the aim away; one that reaches
     * behind the eye spans more than the picture.
     */
    private static double[] centre(List<Seat> seats, double[] eye, double[] at, Lens lens, int w, int h) {
        double want = (w * lens.left() + w * (1 - lens.right())) / 2;
        double[] span = {0, w};
        for (int pass = 0; pass < 12 && !seats.isEmpty(); pass++) {
            View v = new View(eye, at, lens.fov(), w, h);
            double lo = Double.MAX_VALUE, hi = -Double.MAX_VALUE;
            for (Seat s : seats) {
                for (double[] c : corners(s)) {
                    double[] p = v.project(c);
                    if (p[2] <= 0.5) return new double[]{-1, w + 1};
                    lo = Math.min(lo, p[0]);
                    hi = Math.max(hi, p[0]);
                }
            }
            span = new double[]{lo, hi};
            double off = (lo + hi) / 2 - want;
            if (Math.abs(off) < 0.5) break;
            // a pixel is this many blocks where the eye looks, near enough
            double step = off * Math.hypot(eye[1] - at[1], eye[2] - at[2]) / v.focal;
            at[0] += Math.max(-1, Math.min(1, step));
        }
        return span;
    }

    /** The shot of a formation from an eye back times as far as its nearest. */
    public static Shot shot(List<Seat> seats, Lens lens, double back) {
        return new Shot(eye(lens, back), lookAt(seats, lens), back);
    }

    private static double[] lookAt(List<Seat> seats, Lens lens) {
        double lo = Double.MAX_VALUE, hi = -Double.MAX_VALUE;
        for (Seat s : seats) {
            lo = Math.min(lo, s.f0());
            hi = Math.max(hi, s.f1());
        }
        if (seats.isEmpty()) lo = hi = 0;
        return new double[]{(lo + hi) / 2 + lens.atF(), lens.atR(), lens.atU()};
    }

    /**
     * How each unit shows in a picture w by h taken by a shot with a lens of fov degrees (vertical): rays are cast
     * through a grid of points step px apart; a point of a unit counts as shown when the picture holds it and no other
     * unit's box is in front of it. Units are their boxes, which is a little more than their bodies.
     */
    public static List<Seen> covered(List<Seat> seats, Shot shot, double fov, int w, int h, int step) {
        View v = new View(shot.eye(), shot.at(), fov, w, h);
        List<double[][]> boxes = new ArrayList<>();
        for (Seat s : seats) boxes.add(box(s));
        List<Seen> out = new ArrayList<>();
        for (int i = 0; i < seats.size(); i++) {
            Seat s = seats.get(i);
            double x0 = Double.MAX_VALUE, y0 = Double.MAX_VALUE, x1 = -Double.MAX_VALUE, y1 = -Double.MAX_VALUE;
            for (double[] c : corners(s)) {
                double[] p = v.project(c);
                x0 = Math.min(x0, p[0]);
                x1 = Math.max(x1, p[0]);
                y0 = Math.min(y0, p[1]);
                y1 = Math.max(y1, p[1]);
            }
            int own = 0, seen = 0;
            for (double x = x0 + step / 2.0; x < x1; x += step) {
                for (double y = y0 + step / 2.0; y < y1; y += step) {
                    double[] d = v.ray(x, y);
                    double t = hit(boxes.get(i), v.eye, d);
                    if (Double.isNaN(t)) continue;
                    own++;
                    if (x < 0 || x >= w || y < 0 || y >= h) continue;
                    boolean behind = false;
                    for (int j = 0; j < boxes.size() && !behind; j++) {
                        if (j == i) continue;
                        double tj = hit(boxes.get(j), v.eye, d);
                        if (!Double.isNaN(tj) && tj < t) behind = true;
                    }
                    if (!behind) seen++;
                }
            }
            double top = v.project(new double[]{s.f(), s.r(), s.size().tall()})[1], foot = v.project(new double[]{s.f(), s.r(), 0})[1];
            out.add(new Seen(own == 0 ? 1 : seen / (double) own, foot - top, x0, y0, x1, y1));
        }
        return out;
    }

    /** By how much a jolt or any other change of the view's angle is scaled so that it stays the same share of the picture as at the lens the Motion tab's numbers were set at. */
    public static double angleScale(double fov, double tabFov) {
        return Math.tan(Math.toRadians(fov) / 2) / Math.tan(Math.toRadians(tabFov) / 2);
    }

    // ---------------------------------------------------------------------------------------- the maths

    private static List<double[]> corners(Seat s) {
        List<double[]> c = new ArrayList<>(8);
        for (double f : new double[]{s.f0(), s.f1()}) {
            for (double r : new double[]{s.r0(), s.r1()}) {
                for (double u : new double[]{0, s.size().tall()}) c.add(new double[]{f, r, u});
            }
        }
        return c;
    }

    /** A seat's box as {low, high} in the right-handed frame the maths runs in. */
    private static double[][] box(Seat s) {
        return new double[][]{{s.f0(), -s.r1(), 0}, {s.f1(), -s.r0(), s.size().tall()}};
    }

    /** Where a ray from o along d enters a box, as a distance along the ray; NaN if it misses. */
    private static double hit(double[][] b, double[] o, double[] d) {
        double t0 = -Double.MAX_VALUE, t1 = Double.MAX_VALUE;
        for (int i = 0; i < 3; i++) {
            if (Math.abs(d[i]) < 1e-12) {
                if (o[i] < b[0][i] || o[i] > b[1][i]) return Double.NaN;
                continue;
            }
            double a = (b[0][i] - o[i]) / d[i], c = (b[1][i] - o[i]) / d[i];
            if (a > c) {
                double x = a;
                a = c;
                c = x;
            }
            t0 = Math.max(t0, a);
            t1 = Math.min(t1, c);
            if (t0 > t1) return Double.NaN;
        }
        return t1 > 0 ? t0 : Double.NaN;
    }

    /**
     * Where a seat's box stands in a picture w by h px seen from eye looking at at (both in the lane: f, r, u), fov the
     * picture's vertical angle: {left, top, right, bottom, nearest depth}, or null if any of it is behind the eye. What
     * a click on the screen is read against when the game names no creature under the pointer, or one of the side the
     * move is not for (Input.unitAt, 0.1.41).
     */
    public static double[] onScreen(Seat s, double[] eyeLane, double[] atLane, double fov, int w, int h) {
        View v = new View(eyeLane, atLane, fov, w, h);
        double x0 = Double.POSITIVE_INFINITY, y0 = Double.POSITIVE_INFINITY, x1 = Double.NEGATIVE_INFINITY, y1 = Double.NEGATIVE_INFINITY;
        double depth = Double.POSITIVE_INFINITY;
        for (double[] c : corners(s)) {
            double[] p = v.project(c);
            if (p[2] <= 0.05) return null;
            x0 = Math.min(x0, p[0]);
            y0 = Math.min(y0, p[1]);
            x1 = Math.max(x1, p[0]);
            y1 = Math.max(y1, p[1]);
            depth = Math.min(depth, p[2]);
        }
        return new double[]{x0, y0, x1, y1, depth};
    }

    /**
     * A camera. (f, r, u) is a left-handed frame (forward, right, up), so every point becomes (f, -r, u) for the
     * maths; without that the picture comes out mirrored, with the party on the right.
     */
    static final class View {
        final double[] eye, fw, rt, up;
        final double focal, back;
        final int w, h;

        View(double[] eyeLane, double[] atLane, double fov, int w, int h) {
            this(eyeLane, atLane, fov, w, h, 1);
        }

        /** How far back this one stands, of its nearest. */
        double back() {
            return back;
        }

        View(double[] eyeLane, double[] atLane, double fov, int w, int h, double back) {
            this.back = back;
            this.w = w;
            this.h = h;
            eye = rh(eyeLane);
            fw = unit(sub(rh(atLane), eye));
            rt = unit(cross(fw, new double[]{0, 0, 1}));
            up = cross(rt, fw);
            focal = 0.5 * h / Math.tan(Math.toRadians(fov) / 2);
        }

        /** A point of the lane as {x, y, depth} in the picture; depth is along the view. */
        double[] project(double[] lane) {
            double[] d = sub(rh(lane), eye);
            double z = dot(d, fw);
            double zz = Math.abs(z) < 1e-9 ? 1e-9 : z;
            return new double[]{w / 2.0 + focal * dot(d, rt) / zz, h / 2.0 - focal * dot(d, up) / zz, z};
        }

        double[] ray(double x, double y) {
            double a = x - w / 2.0, b = y - h / 2.0;
            return unit(new double[]{fw[0] * focal + rt[0] * a - up[0] * b, fw[1] * focal + rt[1] * a - up[1] * b, fw[2] * focal + rt[2] * a - up[2] * b});
        }
    }

    // ---------------------------------------------------------------------------------------- two ranks (a trial)

    /**
     * How a side's two ranks stand (the d20 rules' front and back rank). ECHELON: as built, one slanted line in which
     * a rank cannot be told. LINE: the same line with the back rank after the front one and a gap kept free before
     * it. COLUMNS: each rank a line across the lane, under an eye that looks down far enough to see one unit over
     * another (Angel's pick of Dec 11: "so the screen doesnt stretch 100 blocks out"). The two ranked ways are a
     * trial behind /rpg stage until he has seen them in his game: a fight still stands in the echelon.
     */
    public enum Ranks { ECHELON, LINE, COLUMNS }

    /**
     * Two ranks' numbers (stage.json "twoRanks"). lineGap: the blocks a line keeps free before its back rank's first
     * unit. spread: in columns, the most blocks between two units of a rank across the lane, and tight the fewest
     * (columns tries the spreads between them). columnGap: the blocks between the front rank's far edge and the back
     * rank's noses. apart: the px two units' outlines keep between them in a picture 1080 high. top and bottom: the
     * rows of that picture the units stand between under the columns' eye (the move's ribbon above them, the party's
     * plates and the card below). close: how two ranks have stood since Dec 24 (Crowd), which uses none of the others; null: as they stood until then.
     */
    public record RankNumbers(double lineGap, double spread, double tight, double columnGap, double apart, double top, double bottom, Crowd.Numbers close) {
        public RankNumbers(double lineGap, double spread, double tight, double columnGap, double apart, double top, double bottom) {
            this(lineGap, spread, tight, columnGap, apart, top, bottom, null);
        }
    }

    /** The step between two spreads that columns tries. */
    public static final double SPREAD_STEP = 0.4;

    /** Two columns as stood and seen: the seats (the party's, then the enemies'), the shot fitted to them, and each side's spread. */
    public record Columns(List<Seat> seats, Shot shot, double partySpread, double enemySpread) { }

    /**
     * Two columns with each side's rows as near each other as shows the units largest. Rows a unit's height apart are
     * true columns, and three of them fill the picture's height, which sends the eye back; rows nearer than that make
     * the eye see one unit over the next, so the units step out along the lane instead (a slanted column), which costs
     * width. So each side is stood at every spread from rn.spread() down to rn.tight(), every pair of them is fitted,
     * and the pair seen from nearest is kept; of pairs as near, the one with the wider rows.
     */
    public static Columns columns(List<Size> party, List<Boolean> partyBack, List<Size> enemies, List<Boolean> enemyBack,
                                  Numbers n, RankNumbers rn, Lens lens, double aspect) {
        return columns(party, partyBack, enemies, enemyBack, n, rn, lens, aspect, null, 1);
    }

    /** ... corner: where the enemies' plates lie on the screen (null: there are none); nearest: how near the eye may come. Both count since Dec 24 (Crowd). */
    public static Columns columns(List<Size> party, List<Boolean> partyBack, List<Size> enemies, List<Boolean> enemyBack,
                                  Numbers n, RankNumbers rn, Lens lens, double aspect, Corner corner, double nearest) {
        if (rn.close() != null) return Crowd.lay(Crowd.band(party, partyBack, lens, rn.close()), enemies, enemyBack, null, lens, rn.close(), corner, nearest);
        View[] views = views(lens);
        List<Double> spreads = spreads(rn);
        List<List<Seat>> ours = new ArrayList<>(), theirs = new ArrayList<>();
        for (double s : spreads) {
            ours.add(columns(party, partyBack, false, n, rn, s, views));
            theirs.add(columns(enemies, enemyBack, true, n, rn, s, views));
        }
        Columns best = null;
        for (int i = 0; i < spreads.size(); i++) {
            for (int j = 0; j < spreads.size(); j++) {
                List<Seat> seats = new ArrayList<>(ours.get(i));
                seats.addAll(theirs.get(j));
                Shot shot = fit(seats, lens, aspect, rn);
                // the spreads fall from the widest, so of pairs as near the first met has the wider rows
                if (best == null || shot.back() < best.shot().back() - 1e-9) best = new Columns(seats, shot, spreads.get(i), spreads.get(j));
            }
        }
        return best;
    }

    /**
     * The enemies' side stood again while the party's stands as it is (0.1.34: what a splitting elite leaves joins the
     * side, the elite gone): one side's columns as columns() stands them, at the spread whose shot of everyone stands
     * nearest. With the enemies of the first laying it gives the seats columns() gave them: the pair of spreads it
     * chose is the nearest of all, so its enemies' spread is the nearest with the party's. partySpread is kept as told.
     */
    public static Columns enemiesAgain(List<Seat> party, double partySpread, List<Size> enemies, List<Boolean> enemyBack,
                                       Numbers n, RankNumbers rn, Lens lens, double aspect) {
        return enemiesAgain(party, partySpread, enemies, enemyBack, null, n, rn, lens, aspect, null, 1);
    }

    /** ... was: where each of them stands now, null for one who comes in (all of it: nobody says); corner, nearest: as columns has them. */
    public static Columns enemiesAgain(List<Seat> party, double partySpread, List<Size> enemies, List<Boolean> enemyBack, List<Seat> was,
                                       Numbers n, RankNumbers rn, Lens lens, double aspect, Corner corner, double nearest) {
        if (rn.close() != null) return Crowd.lay(party, enemies, enemyBack, was, lens, rn.close(), corner, nearest);
        View[] views = views(lens);
        Columns best = null;
        for (double s : spreads(rn)) {
            List<Seat> seats = new ArrayList<>(party);
            seats.addAll(columns(enemies, enemyBack, true, n, rn, s, views));
            Shot shot = fit(seats, lens, aspect, rn);
            if (best == null || shot.back() < best.shot().back() - 1e-9) best = new Columns(seats, shot, partySpread, s);
        }
        return best;
    }

    /** The spreads columns() tries, from the widest to the tightest. */
    private static List<Double> spreads(RankNumbers rn) {
        List<Double> spreads = new ArrayList<>();
        for (int k = 0; rn.spread() - SPREAD_STEP * k > rn.tight() - 1e-9; k++) spreads.add(rn.spread() - SPREAD_STEP * k);
        if (spreads.isEmpty()) spreads.add(rn.spread());
        return spreads;
    }

    /** The two eyes the columns are seen from: the overview's nearest and its farthest. */
    private static View[] views(Lens lens) {
        double[] at = {lens.atF(), lens.atR(), lens.atU()};
        return new View[]{new View(eye(lens, 1), at, lens.fov(), 1920, 1080), new View(eye(lens, lens.maxBack()), at, lens.fov(), 1920, 1080)};
    }

    /**
     * The seats of a fight whose units have a rank: the party's, then the enemies', each in the order given; back
     * says of each unit whether it stands in the back rank. The lens is the layout's own (the columns have a higher
     * eye than the line). The columns here stand at the widest spread, rn.spread(): the plain rule, which the mock's
     * sketch has too; what the stage stands is columns(), which tries the nearer spreads as well.
     */
    public static List<Seat> formation(List<Size> party, List<Boolean> partyBack, List<Size> enemies, List<Boolean> enemyBack,
                                       Numbers n, RankNumbers rn, Lens lens, Ranks ranks) {
        if (ranks == Ranks.ECHELON) return formation(party, enemies, n, lens);
        List<Seat> seats = new ArrayList<>();
        if (ranks == Ranks.LINE) {
            double[][] eyes = {eye(lens, 1), eye(lens, lens.maxBack())};
            seats.addAll(line(party, partyBack, false, n, rn, eyes));
            seats.addAll(line(enemies, enemyBack, true, n, rn, eyes));
            return seats;
        }
        View[] views = views(lens);
        seats.addAll(columns(party, partyBack, false, n, rn, rn.spread(), views));
        seats.addAll(columns(enemies, enemyBack, true, n, rn, rn.spread(), views));
        return seats;
    }

    /**
     * One side as a line in two groups: the echelon's rule (side), with the front rank's units first and lineGap
     * blocks kept free between the front rank's far edge and the back rank's first unit.
     */
    static List<Seat> line(List<Size> units, List<Boolean> back, boolean enemies, Numbers n, RankNumbers rn, double[][] eyes) {
        List<Integer> order = new ArrayList<>();
        for (int i = 0; i < units.size(); i++) if (!back.get(i)) order.add(i);
        int fronts = order.size();
        for (int i = 0; i < units.size(); i++) if (back.get(i)) order.add(i);
        Seat[] out = new Seat[units.size()];
        List<Seat> placed = new ArrayList<>();
        double sign = enemies ? 1 : -1;
        for (int k = 0; k < order.size(); k++) {
            Size s = units.get(order.get(k));
            double r = n.deep() + n.step() * k;
            double inner = n.front();
            if (k >= fronts && fronts > 0) {
                double far = 0;
                for (int j = 0; j < fronts; j++) far = Math.max(far, placed.get(j).outer());
                inner = Math.max(inner, far + rn.lineGap());
            }
            Seat seat = null;
            for (int tries = 0; tries < 2000; tries++, inner += 0.02) {
                seat = new Seat(sign * (inner + s.nose()), r, s, enemies);
                boolean clear = true;
                for (Seat p : placed) {
                    if (seat.f0() < p.f1() + n.gap() && seat.f1() > p.f0() - n.gap() && seat.r0() < p.r1() && seat.r1() > p.r0()) clear = false;
                    for (double[] eye : eyes) {
                        double[] a = bearings(seat, eye), b = bearings(p, eye);
                        double g = n.gap() / (eye[1] - Math.min(seat.r0(), p.r0()));
                        if (a[0] < b[1] + g && a[1] > b[0] - g) clear = false;
                    }
                    if (!clear) break;
                }
                if (clear) break;
            }
            placed.add(seat);
            out[order.get(k)] = seat;
        }
        return List.of(out);
    }

    /**
     * One side as two columns: each rank a line across the lane, its units spread blocks apart and centred on the
     * lane, the tallest farthest from the eye, and every unit as near the lane's middle as the eye sees its box clear
     * of those seated before it, from the nearest it may stand and from the farthest (the boxes' outlines in the
     * picture keep apart px between them). The back rank starts columnGap behind the front rank's far edge, and a
     * back rank no larger than the front one stands in the front rank's rows (each unit in the free row that lets it
     * stand nearest the lane's middle), so that nobody stands between two rows, or far out behind a long beast.
     */
    static List<Seat> columns(List<Size> units, List<Boolean> back, boolean enemies, Numbers n, RankNumbers rn, double spread, View[] views) {
        Seat[] out = new Seat[units.size()];
        List<Seat> placed = new ArrayList<>();
        double start = n.front();
        for (int rank = 0; rank < 2; rank++) {
            List<Integer> group = new ArrayList<>();
            for (int i = 0; i < units.size(); i++) if (back.get(i) == (rank == 1)) group.add(i);
            if (group.isEmpty()) continue;
            group.sort((a, b) -> Double.compare(units.get(b).tall(), units.get(a).tall()));
            double total = spread * (group.size() - 1);
            for (int i : group) total += 2 * units.get(i).halfWide();
            double r = -total / 2, far = 0;
            List<Double> rows = new ArrayList<>();
            if (rank == 1 && group.size() <= placed.size()) for (Seat p : placed) rows.add(p.r());
            if (rows.isEmpty()) {
                for (int i : group) {
                    Size s = units.get(i);
                    Seat seat = stepOut(s, r + s.halfWide(), start, enemies, placed, n, rn, views);
                    placed.add(seat);
                    out[i] = seat;
                    far = Math.max(far, seat.outer());
                    r += 2 * s.halfWide() + spread;
                }
            } else {
                // the front rank's rows: every way of giving each back unit a row of its own is stood, and the one
                // that keeps the side shortest is kept; of ways as short, the first tried, which gives the taller
                // units the rows farther from the eye
                List<Size> sizes = new ArrayList<>();
                for (int i : group) sizes.add(units.get(i));
                Collections.sort(rows);
                List<Seat> best = rowsFor(sizes, rows, new ArrayList<>(), start, enemies, placed, n, rn, views);
                for (int k = 0; k < group.size(); k++) {
                    placed.add(best.get(k));
                    out[group.get(k)] = best.get(k);
                    far = Math.max(far, best.get(k).outer());
                }
            }
            start = far + rn.columnGap();
        }
        return List.of(out);
    }

    /**
     * The back units (tallest first) in rows of the front rank, each in a row of its own: the seats of the way that
     * ends nearest the lane's middle. taken holds the seats of the units already given a row on this way.
     */
    private static List<Seat> rowsFor(List<Size> sizes, List<Double> rows, List<Seat> taken, double start, boolean enemies, List<Seat> placed,
                                      Numbers n, RankNumbers rn, View[] views) {
        if (taken.size() == sizes.size()) return new ArrayList<>(taken);
        List<Seat> best = null;
        double bestFar = Double.MAX_VALUE;
        for (int k = 0; k < rows.size(); k++) {
            double row = rows.get(k);
            List<Seat> all = new ArrayList<>(placed);
            all.addAll(taken);
            Seat seat = stepOut(sizes.get(taken.size()), row, start, enemies, all, n, rn, views);
            List<Double> left = new ArrayList<>(rows);
            left.remove(k);
            taken.add(seat);
            List<Seat> way = rowsFor(sizes, left, taken, start, enemies, placed, n, rn, views);
            taken.remove(taken.size() - 1);
            double far = 0;
            for (Seat t : way) far = Math.max(far, t.outer());
            if (far < bestFar - 0.03) {
                best = way;
                bestFar = far;
            }
        }
        return best;
    }

    /**
     * A unit's seat in the row `across`, as near the lane's middle as `start` and the units already seated allow: it
     * steps out along the lane until its footprint is clear of theirs and the eye, from the nearest it may stand and
     * from the farthest, sees its outline apart px from each of theirs.
     */
    private static Seat stepOut(Size s, double across, double start, boolean enemies, List<Seat> placed, Numbers n, RankNumbers rn, View[] views) {
        double sign = enemies ? 1 : -1, inner = start;
        Seat seat = null;
        for (int tries = 0; tries < 2000; tries++, inner += 0.02) {
            seat = new Seat(sign * (inner + s.nose()), across, s, enemies);
            boolean clear = true;
            for (Seat p : placed) {
                if (seat.f0() < p.f1() + n.gap() && seat.f1() > p.f0() - n.gap() && seat.r0() < p.r1() + 0.05 && seat.r1() > p.r0() - 0.05) clear = false;
                for (View v : views) {
                    if (clear && meet(outline(v, seat), outline(v, p), rn.apart())) clear = false;
                }
                if (!clear) break;
            }
            if (clear) break;
        }
        return seat;
    }

    /** A seat's box in a view's picture as its outline: the convex hull of its eight corners, in order round it. */
    private static double[][] outline(View v, Seat s) {
        List<double[]> pts = new ArrayList<>();
        for (double[] c : corners(s)) pts.add(v.project(c));
        pts.sort((a, b) -> a[0] != b[0] ? Double.compare(a[0], b[0]) : Double.compare(a[1], b[1]));
        double[][] h = new double[2 * pts.size()][];
        int k = 0;
        for (double[] p : pts) {
            while (k >= 2 && turn(h[k - 2], h[k - 1], p) <= 0) k--;
            h[k++] = p;
        }
        for (int i = pts.size() - 2, least = k + 1; i >= 0; i--) {
            double[] p = pts.get(i);
            while (k >= least && turn(h[k - 2], h[k - 1], p) <= 0) k--;
            h[k++] = p;
        }
        return java.util.Arrays.copyOf(h, k - 1);
    }

    private static double turn(double[] o, double[] a, double[] b) {
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    }

    /**
     * Do two outlines come nearer than gap px? They do not when a line along one of their sides has them gap px apart
     * (the separating axis test over both outlines' sides: a little strict where two corners face each other).
     */
    private static boolean meet(double[][] a, double[][] b, double gap) {
        for (double[][] poly : new double[][][]{a, b}) {
            for (int i = 0; i < poly.length; i++) {
                double[] p = poly[i], q = poly[(i + 1) % poly.length];
                double nx = q[1] - p[1], ny = p[0] - q[0], len = Math.hypot(nx, ny);
                if (len < 1e-9) continue;
                nx /= len;
                ny /= len;
                double a0 = Double.MAX_VALUE, a1 = -Double.MAX_VALUE, b0 = Double.MAX_VALUE, b1 = -Double.MAX_VALUE;
                for (double[] c : a) {
                    double d = c[0] * nx + c[1] * ny;
                    a0 = Math.min(a0, d);
                    a1 = Math.max(a1, d);
                }
                for (double[] c : b) {
                    double d = c[0] * nx + c[1] * ny;
                    b0 = Math.min(b0, d);
                    b1 = Math.max(b1, d);
                }
                if (a1 + gap <= b0 || b1 + gap <= a0) return false;
            }
        }
        return true;
    }

    /**
     * The overview for columns: as fit, and the units must also stand between the rows top and bottom of a picture
     * 1080 high. At each step back the camera is slid across the lane, eye and aim together, until the units stand
     * in the middle of those rows; a formation deeper than the rows hold sends the eye further back.
     */
    public static Shot fit(List<Seat> seats, Lens lens, double aspect, RankNumbers rn) {
        return fit(seats, lens, aspect, rn, 1);
    }

    /** nearest: how near the eye may come along its line, 1 being where a whole formation has it at its nearest; under 1 for the few that are left of one. */
    public static Shot fit(List<Seat> seats, Lens lens, double aspect, RankNumbers rn, double nearest) {
        if (rn.close() != null) return Crowd.fit(seats, lens, rn.close(), null, nearest, Double.MAX_VALUE);
        int w = 1920, h = (int) Math.round(w / aspect);
        double back = nearest;
        while (true) {
            double[] eye = eye(lens, back);
            double[] at = lookAt(seats, lens);
            double[] rows = {rn.top(), rn.bottom()};
            for (int pass = 0; pass < 8 && !seats.isEmpty(); pass++) {
                centre(seats, eye, at, lens, w, h);
                rows = rows(seats, eye, at, lens);
                double off = (rows[0] + rows[1]) / 2 - (rn.top() + rn.bottom()) / 2;
                if (Math.abs(off) < 2) break;
                double far = Math.hypot(eye[1] - at[1], eye[2] - at[2]), down = (eye[2] - at[2]) / far;
                double focal = 0.5 * 1080 / Math.tan(Math.toRadians(lens.fov()) / 2);
                double slide = Math.max(-1, Math.min(1, 0.8 * off * far / focal / Math.max(0.1, down)));
                eye[1] += slide;
                at[1] += slide;
            }
            double[] span = centre(seats, eye, at, lens, w, h);
            rows = rows(seats, eye, at, lens);
            boolean ok = span[0] >= w * lens.left() - 1 && span[1] <= w * (1 - lens.right()) + 1 && rows[0] >= rn.top() && rows[1] <= rn.bottom();
            if (ok || back + 0.02 > lens.maxBack()) return new Shot(eye, at, back);
            back += 0.02;
        }
    }

    /** A corner of the picture (1920 by 1080) that is the interface's: all that is right of its left edge and over its bottom. */
    public record Corner(double left, double bottom) { }

    /** So much of a body has to be clear of the corner, from its top down: its head. */
    static final double HEAD = 0.34;

    /**
     * A shot in which the plates cover no enemy's head (Dec 24: a boss's block with the rows under it lay over the witch behind him for a whole fight). The same
     * shot where none is covered. Else what the eye looks at moves to the right and the camera across the lane, as little as clears them, within the margins the
     * others keep; and where that is not enough the eye goes a little farther back. No way: the shot as it was.
     */
    public static Shot clear(Shot shot, List<Seat> seats, Lens lens, RankNumbers rn, Corner c) {
        int w = 1920, h = 1080;                             // (the interface's own measure, whatever shape the fit allows for)
        if (c != null && rn.close() != null) return Crowd.fit(seats, lens, rn.close(), c, shot.back(), Double.MAX_VALUE);
        if (c == null || !covers(shot, seats, lens, w, h, c)) return shot;
        double focal = 0.5 * h / Math.tan(Math.toRadians(lens.fov()) / 2);
        for (double back = shot.back(); back <= lens.maxBack(); back += 0.02) {
            double k = back / shot.back();
            double[] eye = shot.eye().clone(), at = shot.at().clone();
            for (int i = 0; i < 3; i++) eye[i] = at[i] + (eye[i] - at[i]) * k;
            double far = Math.hypot(eye[1] - at[1], eye[2] - at[2]), down = (eye[2] - at[2]) / far;
            Shot best = null;
            double least = Double.MAX_VALUE;
            for (int right = 0; right <= 320; right += 16) for (int low = 0; low <= 320; low += 16) {
                double cost = right + low;
                if (cost >= least) continue;
                double f = right * far / focal, r = -low * far / focal / Math.max(0.1, down);
                Shot s = new Shot(new double[]{eye[0], eye[1] + r, eye[2]}, new double[]{at[0] + f, at[1] + r, at[2]}, back);
                double[] span = {Double.MAX_VALUE, -Double.MAX_VALUE}, rows = rows(seats, s.eye(), s.at(), lens);
                View v = new View(s.eye(), s.at(), lens.fov(), w, h);
                for (Seat x : seats) for (double[] p : corners(x)) {
                    double[] q = v.project(p);
                    span[0] = Math.min(span[0], q[0]);
                    span[1] = Math.max(span[1], q[0]);
                }
                if (span[0] < 0.4 * w * lens.left() || rows[1] > rn.bottom() + 1 || covers(s, seats, lens, w, h, c)) continue;
                least = cost;
                best = s;
            }
            if (best != null) return best;
        }
        return shot;
    }

    /** Whether the head of an enemy lies in the corner, or nearer to it than a few pixels. */
    public static boolean covers(Shot shot, List<Seat> seats, Lens lens, int w, int h, Corner c) {
        View v = new View(shot.eye(), shot.at(), lens.fov(), w, h);
        for (Seat s : seats) {
            if (!s.enemy()) continue;
            double right = -1e9, top = 1e9;
            for (double u : new double[]{(1 - HEAD) * s.size().tall(), s.size().tall()}) for (double f : new double[]{s.f0(), s.f1()}) for (double r : new double[]{s.r0(), s.r1()}) {
                double[] p = v.project(new double[]{f, r, u});
                right = Math.max(right, p[0]);
                top = Math.min(top, p[1]);
            }
            if (right > c.left - 8 && top < c.bottom + 6) return true;
        }
        return false;
    }

    /** The rows the units span in a picture 1080 high: {topmost, lowest}. */
    private static double[] rows(List<Seat> seats, double[] eye, double[] at, Lens lens) {
        View v = new View(eye, at, lens.fov(), 1920, 1080);
        double lo = Double.MAX_VALUE, hi = -Double.MAX_VALUE;
        for (Seat s : seats) {
            for (double[] c : corners(s)) {
                double y = v.project(c)[1];
                lo = Math.min(lo, y);
                hi = Math.max(hi, y);
            }
        }
        return new double[]{lo, hi};
    }

    // ---- a hit's picture, fitted to the unit it lands on

    /**
     * A hit's fit (stage.json "hit"). least: how small the picture gets on a unit shorter than the one it was drawn
     * for; most: how large on an ordinary unit (1 since Dec 5: Angel, "sizes can be normal"); special: how large on a
     * special enemy (a mini-boss, a boss); clear: what its drawing keeps clear of the unit's near side; chest and
     * flank: the share of an upright unit's height, and of a beast's, at which the picture's middle is wanted; slope: how
     * steeply the fight's eye looks down where no eye is known (its height over its distance along the ground).
     */
    public record HitNumbers(double least, double most, double special, double clear, double chest, double flank, double slope) { }

    /** How a hit's picture is stood for one unit seen side on: its scale, and how far toward the camera from the unit's feet. */
    public record Hit(double scale, double out) { }

    /**
     * What Stage.hit needs to know of a picture, in blocks at scale 1: the height of the unit it was drawn for (fits), how
     * far toward the eye its drawing hangs from its place (front), where the middle of its ink lies to one side (lean) and
     * how high its middle hangs above its own floor (chest).
     */
    public record Picture(double fits, double front, double lean, double chest) { }

    /**
     * How a hit's picture is stood for one unit and one eye: its scale; where it stands in the lane, {f, r}, and how
     * far its own floor is above the unit's feet (up); and the way its painted side faces, a unit vector {toF, toR}
     * toward the eye.
     */
    public record HitPlace(double scale, double f, double r, double up, double toF, double toR) { }

    /**
     * A hit's size on a unit. The picture was drawn for a unit {@code fits} tall, and every ordinary unit gets it at
     * that size (Angel, Dec 5: sizes normal, and only special enemies change it): the unit's height over fits, no
     * smaller than least and no larger than most, which is 1, so that only a unit shorter than the one it was drawn
     * for gets it smaller. A special enemy gets it up to the numbers' special (larger, its texels are coarser than
     * anything else on the screen).
     */
    public static double scale(Size unit, boolean special, double fits, HitNumbers n) {
        return Math.max(n.least(), Math.min(special ? n.special() : n.most(), unit.tall() / fits));
    }

    /** A unit that stands upright: its box is taller than it is long. A wolf and a bear are beasts; a person, a Trork, an owl are upright. */
    public static boolean upright(Size unit) {
        return unit.tall() > unit.nose() + unit.tail();
    }

    /** How high above its feet the middle of a hit's picture is wanted on a unit: its chest if it stands upright, its flank if it is a beast. */
    public static double want(Size unit, HitNumbers n) {
        return (upright(unit) ? n.chest() : n.flank()) * unit.tall();
    }

    /**
     * Fits a hit's picture to the unit it lands on, seen side on: its size (scale), and how far toward the camera. A
     * model is scaled about its feet, so what it throws still lands on the floor. A wide unit (a bear's flank, a
     * Trork's shoulder) would swallow a drawing that hangs only front from its middle, so the picture is stood nearer
     * the camera by what is missing, and clear more.
     */
    public static Hit hit(Size unit, boolean special, double fits, double front, HitNumbers n) {
        double scale = scale(unit, special, fits, n);
        return new Hit(scale, Math.max(0, unit.halfWide() + n.clear() - front * scale));
    }

    /**
     * How far a unit's box reaches from its feet in one direction along the ground: ahead is the direction's share
     * along the way the unit faces (1: straight ahead, -1: straight behind), aside its share across. A wolf seen side
     * on reaches half its width toward the eye; seen from 36 degrees ahead of that, its nose is nearer the eye than
     * its flank is.
     */
    public static double reach(Size unit, double ahead, double aside) {
        return (ahead >= 0 ? unit.nose() * ahead : unit.tail() * -ahead) + unit.halfWide() * Math.abs(aside);
    }

    /**
     * Fits a hit's picture to a unit as one eye sees it (0.1.18). The overview's eye stands near the middle of the
     * lane and sees the units at its ends from up to 36 degrees off: a drawing hung toward the lane's side is then
     * seen beside its unit, not on it (0.1.17 in the game: a bear's Maul lay a block behind a Trork Warrior). So the
     * picture faces the eye and hangs on the line from the eye to the point that is hit.
     *
     * <p>That point is over the middle of the unit's box, not over its feet (0.1.27, after the first fight with a fire
     * burst in it): a creature's feet are not under its middle. A Trork Warrior stands hunched, its box 0.84 ahead of
     * its feet and 0.21 behind, so its body is 0.32 ahead of them; seen from the far end of the lane a burst hung
     * over its feet began at its back. Its height is {@link #want}.
     *
     * <p>Since Dec 21 the line is the eye's own, down as well as across: the fight is seen from some 33 degrees above, and
     * a picture hung at the chest's height a block nearer the eye was seen half a block lower, on the legs. So the
     * picture goes up the line as it comes nearer, until it is clear of the box's near upper edge, and clear more
     * (the picture leans back to face the eye: its plane is square to the line). The model is lifted by what that asks
     * (up), so one model serves every height, and what stands in its place is the same picture on a wolf and on a brute.
     *
     * <p>lean: where the middle of the picture's ink lies from its place, to the eye's right, at scale 1 (a claw's
     * three marks lean to one side of their drawing); the picture is stood that much to the other side, so that the
     * ink's middle is on the unit. feet: {f, r} in the lane; eye: {f, r, how high above the unit's feet}, or null for one
     * square on to the unit, from the camera's side, that looks down by the numbers' slope; enemy: the unit faces the
     * party (-f); special: a mini-boss or a boss, whose hits may be larger (scale).
     */
    public static HitPlace hit(Size unit, boolean enemy, boolean special, double[] feet, double[] eye, Picture p, HitNumbers n) {
        // the box's middle along the way the unit faces (an enemy faces -f): the line to the eye starts there
        double middle = feet[0] + (enemy ? -1 : 1) * middle(unit), want = want(unit, n);
        // no eye: one square on to the unit, from the camera's side of the lane
        double df = eye == null ? 0 : eye[0] - middle, dr = eye == null ? 1 : eye[1] - feet[1];
        double far = Math.hypot(df, dr);
        double slope = n.slope();
        if (far < 1e-9) {                               // an eye over the unit: as from the camera's side of the lane
            df = 0;
            dr = 1;
        } else {
            if (eye != null && eye.length > 2) slope = Math.max(0, (eye[2] - want) / far);
            df /= far;
            dr /= far;
        }
        double scale = scale(unit, special, p.fits(), n);
        double out = out(reachFromMiddle(unit, enemy ? -df : df, dr), unit.tall() - want, slope, n.clear());
        double back = out - p.front() * scale;
        // the eye's right, when it looks at the unit: toward +f for an eye on the +r side
        double rightF = dr, rightR = -df;
        double side = -p.lean() * scale;
        return new HitPlace(scale, middle + df * back + rightF * side, feet[1] + dr * back + rightR * side, want + out * slope - p.chest() * scale, df, dr);
    }

    /**
     * How far along the ground from a body's middle a picture stands that hangs on a line of sight and is square to it, so
     * that its plane is clear of the body's near upper edge: reach is how far the body reaches that way, above how far
     * its top is over the point the line goes through, slope the line's rise over its run.
     */
    public static double out(double reach, double above, double slope, double clear) {
        return (reach + clear + above * slope) / (1 + slope * slope);
    }

    /** How far ahead of its feet the middle of a unit's box lies, along the way it faces (behind them: negative). */
    public static double middle(Size unit) {
        return (unit.nose() - unit.tail()) / 2;
    }

    /**
     * How a picture that stands round a body is stood (a mend, a gift; Dec 24): on the floor under the middle of its box, turned to
     * the eye, as large as the body is beside the one it was drawn for ({@code drawn} tall), from two thirds to half as large again.
     */
    public static HitPlace round(Size unit, boolean enemy, double[] feet, double[] eye, double drawn) {
        double middle = feet[0] + (enemy ? -1 : 1) * middle(unit);
        double df = eye == null ? 0 : eye[0] - middle, dr = eye == null ? 1 : eye[1] - feet[1], far = Math.hypot(df, dr);
        if (far < 1e-9) {
            df = 0;
            dr = far = 1;
        }
        return new HitPlace(Math.max(0.66, Math.min(1.5, unit.tall() / drawn)), middle, feet[1], 0, df / far, dr / far);
    }

    /** How far a unit's box reaches from its own middle in one direction along the ground (ahead, aside: as reach). */
    public static double reachFromMiddle(Size unit, double ahead, double aside) {
        return (unit.nose() + unit.tail()) / 2 * Math.abs(ahead) + unit.halfWide() * Math.abs(aside);
    }

    private static double[] rh(double[] lane) {
        return new double[]{lane[0], -lane[1], lane[2]};
    }

    private static double[] sub(double[] a, double[] b) {
        return new double[]{a[0] - b[0], a[1] - b[1], a[2] - b[2]};
    }

    private static double dot(double[] a, double[] b) {
        return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    }

    private static double[] cross(double[] a, double[] b) {
        return new double[]{a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]};
    }

    private static double[] unit(double[] a) {
        double n = Math.sqrt(dot(a, a));
        return new double[]{a[0] / n, a[1] / n, a[2] / n};
    }
}
