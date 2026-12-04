package dev.fragment.rpg.stage;

import java.util.ArrayList;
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

    /** A unit's box around its feet: how far it reaches ahead (nose) and behind (tail), to each side, and up. */
    public record Size(double nose, double tail, double halfWide, double tall) {
        public Size scaled(double s) {
            return new Size(nose * s, tail * s, halfWide * s, tall * s);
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

    // ---------------------------------------------------------------------------------------- the shot

    /**
     * The overview for a formation: it looks at the formation's middle and stands back along its line until every unit
     * is inside the picture's free width (or as far back as it may).
     */
    public static Shot fit(List<Seat> seats, Lens lens, double aspect) {
        double[] at = lookAt(seats, lens);
        int w = 1920, h = (int) Math.round(w / aspect);
        double back = 1;
        while (true) {
            double[] eye = eye(lens, back);
            View v = new View(eye, at, lens.fov(), w, h);
            boolean ok = true;
            for (Seat s : seats) {
                for (double[] c : corners(s)) {
                    double[] p = v.project(c);
                    if (p[2] <= 0 || p[0] < w * lens.left() || p[0] > w * (1 - lens.right())) ok = false;
                }
            }
            if (ok || back + 0.02 > lens.maxBack()) return new Shot(eye, at, back);
            back += 0.02;
        }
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
     * A camera. (f, r, u) is a left-handed frame (forward, right, up), so every point becomes (f, -r, u) for the
     * maths; without that the picture comes out mirrored, with the party on the right.
     */
    private static final class View {
        final double[] eye, fw, rt, up;
        final double focal;
        final int w, h;

        View(double[] eyeLane, double[] atLane, double fov, int w, int h) {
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
