package dev.fragment.rpg.world;

import dev.fragment.rpg.foot.Fan;
import dev.fragment.rpg.foot.Folks;
import dev.fragment.rpg.foot.Guide;
import dev.fragment.rpg.foot.Leading;
import dev.fragment.rpg.foot.Next;
import dev.fragment.rpg.foot.Route;
import dev.fragment.rpg.foot.Trailing;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Trail;
import dev.fragment.rpg.world.Motif.Who;
import dev.fragment.rpg.world.Shot.Box;
import org.joml.Vector3d;

import javax.imageio.ImageIO;
import java.awt.AlphaComposite;
import java.awt.Color;
import java.awt.Font;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/**
 * The questions of a journey on paper: every stop that asks something and every station of every camp, laid into a land by the game's own
 * steps (Paper, Standing), he where his question opens (Guide), the band where it stands and where it goes then (Leading, Trailing), and
 * the picture chosen for it; looked through again by the land's own bodies, and drawn in colours of ours.
 */
final class ShotScenes {
    private ShotScenes() { }

    static final Folks BOOK = Folks.load();
    /** The lens and the tablet as the game has them (stage.json camera.fov, hud.json). */
    static final Look LOOK = Look.load();
    static final double FOV = LOOK.fov(), TABLET = Places.load().screen("RpgStnPlate")[0];
    static final Shot.Frame FRAME = Shot.Frame.beside(FOV, TABLET);
    /** Beside a page of large cards (look.json walk.picks "foot"): the strip right of them. */
    private static final int[] CARD = Places.load().screen("RpgC2");
    static final Shot.Frame ASIDE = Shot.Frame.aside(FOV, CARD[0] + CARD[2]);

    /** One question. kind: what it is by its sort ("event dicers", "camp talk"); where: the stop and the place he stands at. */
    record Asked(String kind, String where, Paper p, Shot.Scene scene, Vector3d him, double yaw, List<Who> folk, List<Who> band, Vector3d old, Shot.Frame frame) { }

    static Shot.Land land(Kept b) {
        return new Shot.Land() {
            @Override
            public int fill(int x, int y, int z) {
                int id = b.id(x, y, z);
                return Shot.Land.fill(id, b.kind(Math.max(0, id)), b.wet(x, y, z));
            }

            @Override
            public double high(int x, int y, int z) {
                double h = b.high(x, y, z);
                return h > 0 ? h : 1;
            }
        };
    }

    /** The ground under a place, looked for from a little above it, as Feet.floor does; else its own height. */
    private static double floor(Paper p, double x, double y, double z) {
        int bx = (int) Math.floor(x), bz = (int) Math.floor(z);
        for (int by = (int) Math.floor(y + 2); by >= (int) Math.floor(y - 3) - 1; by--) if (p.b.high(bx, by, bz) > 0.4 && p.b.high(bx, by + 1, bz) <= 0.4 && p.b.high(bx, by + 2, bz) <= 0.4) return by + 1;
        return y;
    }

    /** Whether there is a floor to stand on, as Learners asks the world for one: so far up, so far down. */
    private static boolean stands(Paper p, double x, double y, double z) {
        double f = floor(p, x, y, z);
        int bx = (int) Math.floor(x), by = (int) Math.floor(f - 0.01), bz = (int) Math.floor(z);
        return f <= y + 1.3 && f >= y - 2.6 && p.b.high(bx, by, bz) > 0.4;
    }

    // ================================================================================= laying them

    /** Every stop beside the camps whose question the bar asks, by kind and id. */
    static List<String[]> stops() {
        List<String[]> out = new ArrayList<>();
        for (Folks.Stop s : BOOK.stops()) {
            String[] k = s.key().split(" ");
            if (!k[0].equals("camp")) out.add(new String[]{k[0], k.length > 1 ? k[1] : null});
        }
        return out;
    }

    /** How much of a land is looked at. ONE: each question once. SOME: once each, and the stations of the first camp from round them too. ALL: every stop at three clearings, every station of every camp from round it. */
    enum Much { ONE, SOME, ALL }

    /** Lays the questions of a land, one after another, and hands each on while it lies there. */
    static void each(Paper p, Much much, Consumer<Asked> to) {
        List<Integer> free = new ArrayList<>();
        for (int i = 1; i < p.t.stops.size() - 1; i++) if (!Trail.CAMPS.contains(i) && !Trail.FORKS.contains(i)) free.add(i);
        int turn = 0;
        for (String[] s : stops()) {
            int n = turn++;
            for (int k = 0; k < (much == Much.ALL ? 3 : 1); k++) {
                int i = free.get((n + 3 * k) % free.size());
                laid(p, i, s[0], s[1], site -> to.accept(stop(p, i, s, site)));
            }
        }
        for (int i : much == Much.ALL ? free : free.subList(0, 2)) laid(p, i, "fight", null, site -> {
            to.accept(pick(p, i, site));
            for (int k = -1; k < 3; k++) to.accept(learns(p, i, site, k));
        });
        for (int i : Trail.CAMPS) laid(p, i, "camp", null, site -> {
            for (int k = -1; k < Math.min(3, site.seats().size()); k++) to.accept(learnsByTheFire(p, i, site, k));
        });
        for (int i : Trail.CAMPS) laid(p, i, "camp", null, site -> {
            for (String k : site.stations().keySet()) {
                if (k.equals("dummy") || k.equals("keeper") || k.equals("trader:stands")) continue;
                Spot s = site.stations().get(k);
                double r = Math.min(1.7, 0.75 * s.reach());
                for (double[] o : much == Much.ALL || much == Much.SOME && i == Trail.CAMPS.getFirst() ? new double[][]{{0, 0}, {r, 0}, {-r, 0}, {0, r}, {0, -r}} : new double[][]{{0, 0}}) {
                    double x = s.at().x + o[0], z = s.at().z + o[1];
                    if (!p.b.stands((int) Math.floor(x), (int) Math.floor(s.at().y + 0.01), (int) Math.floor(z))) continue;
                    to.accept(station(p, i, site, k, new Vector3d(x, s.at().y, z), s.yaw(), k + (o[0] == 0 && o[1] == 0 ? "" : " from " + Math.round(o[0]) + " " + Math.round(o[1]))));
                }
            }
        });
    }

    /** Lays one stop, hands its site on while it stands, and takes it away again. */
    static void laid(Paper p, int i, String kind, String id, Consumer<Site> to) {
        Object[] bare = p.b.now();
        Standing st = new Standing(p.b, p.b, p.t, p.def, p.seed, i, kind, id, null, true);
        while (st.step()) { }
        Site site = st.done(p.lights, List.of());
        if (st.top() != null) p.tops.put(i, st.top());
        p.b.lay(p.lights.now(p.b));
        to.accept(site);
        p.b.back(bare);
        st.after();
        for (long c : st.mine()) p.t.ours(c, false);
    }

    /** Who belongs to a stop, where Folk stands them. */
    static List<Who> folk(Paper p, int i, Site site) {
        LandMap.Spot m = p.t.stops.get(i);
        Vector3d middle = new Vector3d(m.x() + 0.5, m.y() + 1, m.z() + 0.5);
        Folks.Stop s = BOOK.stop(site.kind(), site.id());
        List<Who> out = new ArrayList<>();
        if (s == null) return out;
        for (Folks.Row r : s.rows()) {
            double[] q = Folk.place(r, site, middle);
            if (q == null) continue;
            Folks.Body b = BOOK.body(r.who());
            Vector3d at = new Vector3d(q[0], (r.on() ? q[1] : floor(p, q[0], q[1], q[2])) + r.up(), q[2]);
            out.add(new Who(r.who(), at, at, b.half(), b.tall(), q[3], !r.turns().equals("none"), r.of("ask") != null, r.on(), b.body()));
        }
        return out;
    }

    /** An event, a cart, a shrine: he walks up to it along the road, the band before him, until the guide says he has come to it; then it falls in behind him. */
    private static Asked stop(Paper p, int i, String[] s, Site site) {
        Route road = Route.of(p.t, p.t.stops.size());
        Guide g = new Guide();
        g.road(road);
        g.step(new Next(Next.Kind.MEET, i, "It", "It is", "voice", "Go on.", "Go closer.", 16, 5, false), 0);
        double[] top = p.tops.get(i);
        LandMap.Spot m = p.t.stops.get(i);
        Vector3d is = site.things().containsKey("speaker") ? site.things().get("speaker").at() : site.fightAt();
        boolean tall = top != null && Math.hypot(top[0] - m.x(), top[2] - m.z()) <= p.t.half(i) + 10;
        g.aim(tall ? top[0] : is.x, is.y, tall ? top[2] : is.z);
        Leading lead = new Leading();
        Trailing trail = new Trailing();
        Vector3d him = null;
        double yaw = 0;
        Vector3d[] band = new Vector3d[3];
        for (double q = road.steps(i) - 40; q < road.steps(i) + 14; q += 0.25) {
            Route.Pose o = road.at(q, 0);
            him = new Vector3d(o.x(), floor(p, o.x(), o.y(), o.z()), o.z());
            yaw = Math.atan2(-o.dx(), -o.dz());
            trail.lead(him.x, him.y, him.z);
            Guide.Out out = g.tick(him.x, him.y, him.z, yaw, 0, true, 0.06);
            for (int k = 0; k < 3; k++) {
                Route.Pose b = lead.place(g, k);
                band[k] = new Vector3d(b.x(), floor(p, b.x(), b.y(), b.z()), b.z());
            }
            if (out.there()) break;
        }
        List<Who> others = new ArrayList<>();
        for (int k = 0; k < 3; k++) {
            Trailing.Point t = trail.place(Band.PLACES[k][0], Band.PLACES[k][1]);
            others.add(new Who("band " + k, band[k], new Vector3d(t.x(), floor(p, t.x(), t.y(), t.z()), t.z()), 0.39, 1.89, yaw, true, false, false, true));
        }
        List<Who> folk = folk(p, i, site);
        Vector3d on = site.things().isEmpty() ? him : site.things().values().iterator().next().at();
        return new Asked(s[0] + (s[1] == null ? "" : " " + s[1]), p.name + " " + i, p, Motif.of(land(p.b), site, null, him, yaw, folk, others), him, yaw, folk, others, on, FRAME);
    }

    /** A station of a camp: he at it, or beside it, the band on its seats by the fire, the keeper in his chair. */
    static Asked station(Paper p, int i, Site site, String station, Vector3d him, double yaw, String where) {
        List<Who> folk = folk(p, i, site), others = new ArrayList<>();
        for (int k = 0; k < 3 && k < site.seats().size(); k++) {
            Spot s = site.seats().get(k);
            others.add(new Who("band " + k, s.at(), s.at(), 0.39, 1.89, s.yaw(), false, false, false, true));
        }
        return new Asked("camp " + station, p.name + " " + i + ", " + where, p, Motif.of(land(p.b), site, station, him, yaw, folk, others), him, yaw, folk, others, site.stations().get(station).at(), FRAME);
    }

    /** A page of cards after a fight: he where the band stood, the others round him (Band.gather). */
    private static Asked pick(Paper p, int i, Site site) {
        double yaw = site.fightYaw(), fx = -Math.sin(yaw), fz = -Math.cos(yaw);
        Vector3d him = new Vector3d(site.fightAt().x - 4 * fx, site.fightAt().y, site.fightAt().z - 4 * fz);
        him.y = floor(p, him.x, him.y, him.z);
        List<Who> others = new ArrayList<>();
        for (int k = 0; k < 3; k++) {
            double side = k % 2 == 0 ? -1.6 : 1.6, back = 1.2 + k * 0.8, x = him.x - fx * back - fz * side, z = him.z - fz * back + fx * side;
            Vector3d at = new Vector3d(x, floor(p, x, him.y, z), z);
            others.add(Who.hero("band " + k, at, at));
        }
        return new Asked("pick", p.name + " " + i, p, Motif.band(him, yaw, others), him, yaw, List.of(), others, him, Shot.Frame.open(FOV));
    }

    /** The page of one hero (Learners): he walks up to the k-th of the others where they wait for him, or presses F from where he is (every other clearing); -1: his own hero's, before he goes. */
    private static Asked learns(Paper p, int i, Site site, int k) {
        double yaw = site.fightYaw(), fx = -Math.sin(yaw), fz = -Math.cos(yaw);
        Vector3d m = site.fightAt(), him = new Vector3d(m.x - 4 * fx, m.y, m.z - 4 * fz);
        List<Who> others = new ArrayList<>();
        List<double[]> rows = new ArrayList<>();
        for (double[] r : new double[][]{{-3.3, -1.3}, {-5.5, 1.3}, {-5.6, -1.3}}) rows.add(new double[]{m.x + fx * r[0] - fz * r[1], m.z + fz * r[0] + fx * r[1]});      // (as a fight's ranks leave them)
        him.y = floor(p, him.x, him.y, him.z);
        for (double[] r : Fan.places(him.x, him.z, yaw, rows, (x, z) -> stands(p, x, him.y, z))) {           // (and come round before him)
            Vector3d at = new Vector3d(r[0], floor(p, r[0], him.y, r[1]), r[1]);
            others.add(Who.hero("band " + others.size(), at, at));
        }
        return page(p, i, "learns", others, him, yaw, k, false, List.of());
    }

    /** ... at a camp: they sit round the fire, and he stands before one of them. */
    private static Asked learnsByTheFire(Paper p, int i, Site site, int k) {
        List<Who> others = new ArrayList<>();
        for (int n = 0; n < 3 && n < site.seats().size(); n++) others.add(new Who("band " + n, site.seats().get(n).at(), site.seats().get(n).at(), 0.39, 1.89, site.seats().get(n).yaw(), false, false, false, true));
        Vector3d f = site.fightAt(), him = new Vector3d(f.x - 3 * Math.sin(site.fightYaw() + Math.PI), f.y, f.z - 3 * Math.cos(site.fightYaw() + Math.PI));
        return page(p, i, "camp learns", others, him, site.fightYaw(), k, true, folk(p, i, site));
    }

    private static Asked page(Paper p, int i, String kind, List<Who> others, Vector3d him, double yaw, int k, boolean fire, List<Who> folk) {
        String where = p.name + " " + i + (k < 0 ? " his own" : " " + k);
        if (k < 0) {
            him.y = floor(p, him.x, him.y, him.z);
            return new Asked(kind, where, p, Motif.one("his own", him, yaw, false, null, new double[]{him.x, him.y + 1.6, him.z}, all(others, folk)), him, yaw, folk, others, him, ASIDE);
        }
        Who w = others.get(k);
        double dx = him.x - w.at().x, dz = him.z - w.at().z, d = Math.max(0.5, Math.hypot(dx, dz));
        if (fire) {                                                                // (he stands before who sits there, between them and the fire)
            dx = -Math.sin(w.yaw());
            dz = -Math.cos(w.yaw());
            d = 1;
        }
        double off = fire || i % 2 == 0 ? 2.2 : d;
        Vector3d by = new Vector3d(w.at().x + dx / d * off, w.at().y, w.at().z + dz / d * off);
        by.y = floor(p, by.x, by.y, by.z);
        double their = fire ? w.yaw() : Math.atan2(-(by.x - w.at().x), -(by.z - w.at().z)), his = Math.atan2(-(w.at().x - by.x), -(w.at().z - by.z));
        List<Who> rest = new ArrayList<>(others);
        rest.remove(k);
        return new Asked(kind, where, p, Motif.one(w.who(), w.at(), their, fire, by, new double[]{by.x, by.y + 1.6, by.z}, all(rest, folk)), by, his, folk, others, by, ASIDE);
    }

    private static List<Who> all(List<Who> a, List<Who> b) {
        List<Who> out = new ArrayList<>(a);
        out.addAll(b);
        return out;
    }

    static Shot.View view(Asked a) {
        return Shot.best(land(a.p.b), a.scene, a.frame);
    }

    // ================================================================================= looked through again

    /** What is wrong with a picture by the land's own bodies (Kept.meets), whatever Shot says of it. */
    static List<String> faults(Asked a, Shot.View v) {
        List<String> out = new ArrayList<>();
        Shot.Scene s = v.of();
        double[] eye = {v.eye().x, v.eye().y, v.eye().z}, way = {v.at().x - eye[0], v.at().y - eye[1], v.at().z - eye[2]};
        double l = Math.sqrt(way[0] * way[0] + way[1] * way[1] + way[2] * way[2]);
        for (int i = 0; i < 3; i++) way[i] /= l;
        double near = nearest(a.p.b, eye);
        if (near < Shot.ROOM - 0.01) out.add("something solid is " + round(near) + " from the lens");
        List<Box> heads = new ArrayList<>(s.near());
        if (s.him() != null) heads.add(s.him());
        for (Shot.Part p : s.also()) if (p.worth() >= 1) heads.add(p.box());
        for (Box b : heads) if (Shot.dist(eye, b.head()) < Shot.HEAD - 0.01) out.add("a head is " + round(Shot.dist(eye, b.head())) + " from the lens");
        double[] m = s.main().mid(), h = s.main().head();
        double dx = m[0] - eye[0], dz = m[2] - eye[2], far = Math.hypot(dx, dz), side = 0.8 * s.main().half();
        double[][] to = {m, h, {m[0] - dz / far * side, m[1], m[2] + dx / far * side}, {m[0] + dz / far * side, m[1], m[2] - dx / far * side}};
        String[] is = {"middle", "head", "one side", "other side"};
        for (int i = 0; i < 4; i++) {
            int[] c = a.p.b.meets(eye[0], eye[1], eye[2], to[i][0], to[i][1], to[i][2]);
            if (c != null && !s.own().holdsCell(c[0], c[1], c[2])) out.add("its " + is[i] + " is behind " + a.p.b.called(a.p.b.id(c[0], c[1], c[2])));
            else for (Box b : heads) if (b.crosses(eye, to[i])) {
                out.add("its " + is[i] + " is behind " + (b == s.him() ? "him" : "somebody"));
                break;
            }
        }
        double[][] basis = Shot.basis(way);
        double[] r = Shot.span(a.frame, eye, basis, s.main());
        double end = a.frame == FRAME ? (TABLET - 960) / 540 : a.frame == ASIDE ? 16 / 9.0 : 1.7;
        if (a.frame == ASIDE && r != null && r[0] < (CARD[0] + CARD[2] - 960) / 540.0) out.add("a card stands before it");
        if (r == null || r[0] < -1.7 || r[1] > end || r[2] < -1 || r[3] > 1) out.add("it is not whole beside the tablet");
        double w = wall(a, s, eye, way, 64, 36);
        if (w > Shot.WALL) out.add("a wall over " + Math.round(100 * w) + " of 100");
        double[] q = s.him() == null ? null : Shot.span(FRAME, eye, basis, s.him());
        if (q != null && r != null && q[0] < 16 / 9.0 && q[1] > -16 / 9.0 && q[2] < 1 && q[3] > -1 && !Shot.aside(a.frame == ASIDE ? ASIDE : FRAME, q, r)) out.add("he stands in it");
        return out;
    }

    /** The share of the picture that is a wall before what is asked about, ray by ray on the land's own bodies. */
    static double wall(Asked a, Shot.Scene s, double[] eye, double[] way, int w, int h) {
        double t = Math.tan(Math.toRadians(FOV) / 2), far = 0.75 * Shot.dist(eye, s.main().mid());
        double[][] b = Shot.basis(way);
        int hit = 0;
        for (int i = 0; i < w; i++) for (int k = 0; k < h; k++) {
            double u = 16 / 9.0 * (2 * (i + 0.5) / w - 1) * t, v = (1 - 2 * (k + 0.5) / h) * t, l = Math.sqrt(1 + u * u + v * v);
            double[] to = new double[3];
            for (int c = 0; c < 3; c++) to[c] = eye[c] + (b[0][c] + b[1][c] * u + b[2][c] * v) / l * far;
            int[] c = a.p.b.meets(eye[0], eye[1], eye[2], to[0], to[1], to[2]);
            if (c != null && !s.own().holdsCell(c[0], c[1], c[2]) && c[1] + land(a.p.b).high(c[0], c[1], c[2]) > s.main().y0() + Shot.TABLE) hit++;
        }
        return hit / (double) (w * h);
    }

    private static double nearest(Kept b, double[] p) {
        double best = 9;
        for (int x = (int) p[0] - 3; x <= p[0] + 3; x++) for (int y = (int) p[1] - 3; y <= p[1] + 3; y++) for (int z = (int) p[2] - 3; z <= p[2] + 3; z++) {
            int id = b.id(x, y, z), k = b.kind(Math.max(0, id));
            double[] q = (k & Blocks.CROWN) != 0 && (k & Blocks.LOW) == 0 ? new double[]{0, 0, 0, 1, 1, 1} : b.body(x, y, z);
            if (q != null) best = Math.min(best, new Box(x + q[0], y + q[1], z + q[2], x + q[3], y + q[4], z + q[5]).off(p));
        }
        return best;
    }

    static String round(double d) {
        return String.valueOf(Math.round(d * 10) / 10.0);
    }

    // ================================================================================= the way it was

    /** The eye a question had until Dec 23 (OnFoot.frame): over his shoulder at the spot, eight blocks off and three up, nearer where something stands on the line. */
    static Shot.View old(Asked a) {
        double dx = a.old.x - a.him.x, dz = a.old.z - a.him.z, d = Math.hypot(dx, dz);
        if (d < 0.5) {
            dx = -Math.sin(a.yaw);
            dz = -Math.cos(a.yaw);
            d = 1;
        }
        dx /= d;
        dz /= d;
        Vector3d at = new Vector3d(a.old.x, a.old.y + 1, a.old.z), eye = new Vector3d(a.old.x - dx * 7.5 - dz * 3.2, a.old.y + 3.4, a.old.z - dz * 7.5 + dx * 3.2);
        int n = (int) Math.ceil(at.distance(eye) / 0.4);
        double free = 1;
        for (int i = 1; i <= n && free == 1; i++) {
            Vector3d q = new Vector3d(at).lerp(eye, i / (double) n);
            if (a.p.b.high((int) Math.floor(q.x), (int) Math.floor(q.y), (int) Math.floor(q.z)) > 0) free = Math.max(0, (i - 2.0) / n);
        }
        eye = new Vector3d(at).lerp(eye, Math.max(0.35, free));
        return new Shot.View(eye, at, eye, 0, List.of(), 0, a.scene);
    }

    // ================================================================================= drawn

    private static final Object[][] COLOURS = {{"Grass", 0x6a9642}, {"Leaves", 0x4e8034}, {"Vine", 0x46782f}, {"Mud", 0x68543e}, {"Snow", 0xecf2f8}, {"Ice", 0xaad2ee}, {"Sand", 0xd8c08a}, {"Soil", 0x80603f}, {"Pathway", 0xa8885c}, {"Basalt", 0x5c5e68},
            {"Slate", 0x646a74}, {"Moss", 0x5c8440}, {"Rock", 0x88867f}, {"Stone", 0x88867f}, {"Rubble", 0x96928a}, {"Quartz", 0xb8b0a8}, {"Lantern", 0xffd682}, {"Candle", 0xffe8a8}, {"Torch", 0xffbe5a}, {"Lamp", 0xffd682}, {"Fire", 0xff8c32}, {"Campfire", 0xff8c32},
            {"Glow", 0xffe296}, {"Cloth", 0xbe5a46}, {"Hide", 0xb08254}, {"Wood", 0x7a5636}, {"Bench", 0x8a6038}, {"Furniture", 0x9a6c40}, {"Deco", 0xa87c50}, {"Food", 0xdcb45a}, {"Bone", 0xe0d8c4}, {"Flower", 0xd878b8}, {"Mushroom", 0xc05848}, {"Plant", 0x70a046}};

    private static int colour(String n) {
        for (Object[] c : COLOURS) if (n.contains((String) c[0])) return (Integer) c[1];
        return 0xa08870;
    }

    /** Draws what an eye sees of a question, with the tablet and the plates laid over it and a line under it. */
    static BufferedImage draw(Asked a, Shot.View v, int w, String under) {
        int h = w * 9 / 16, line = under == null ? 0 : 22;
        BufferedImage out = new BufferedImage(w, h + line, BufferedImage.TYPE_INT_RGB);
        double t = Math.tan(Math.toRadians(FOV) / 2);
        double[] eye = {v.eye().x, v.eye().y, v.eye().z}, way = {v.at().x - eye[0], v.at().y - eye[1], v.at().z - eye[2]};
        double l = Math.sqrt(way[0] * way[0] + way[1] * way[1] + way[2] * way[2]);
        for (int i = 0; i < 3; i++) way[i] /= l;
        double[][] b = Shot.basis(way);
        List<Box> who = new ArrayList<>();
        List<Integer> dye = new ArrayList<>();
        for (Who f : a.folk) {
            who.add(f.on() && a.kind.startsWith("camp") ? Box.body(f.at(), 0.4, f.tall() * 0.82) : f.box());
            dye.add(0xf08a28);
        }
        for (Who f : a.band) {
            boolean sits = a.kind.startsWith("camp");
            who.add(Box.body(f.goes(), 0.3, sits ? 1.3 : 1.85));
            dye.add(0x3c78dc);
        }
        who.add(Box.body(a.him, 0.3, 1.85));
        dye.add(0xe040c0);
        for (int px = 0; px < w; px++) for (int py = 0; py < h; py++) {
            double u = 16 / 9.0 * (2 * (px + 0.5) / w - 1) * t, k = (1 - 2 * (py + 0.5) / h) * t;
            double[] d = new double[3];
            for (int c = 0; c < 3; c++) d[c] = b[0][c] + b[1][c] * u + b[2][c] * k;
            double dl = Math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]), far = 60;
            for (int c = 0; c < 3; c++) d[c] /= dl;
            int rgb = 0x9cc4e8;
            double depth = far;
            double[] hit = ray(a.p.b, eye, d, far);
            if (hit != null) {
                int id = a.p.b.id((int) hit[1], (int) hit[2], (int) hit[3]);
                rgb = shade(colour(a.p.b.called(Math.max(0, id))), hit[4] * (0.94 + 0.06 * (((int) hit[1] * 7 + (int) hit[2] * 13 + (int) hit[3] * 5) & 3) / 3.0));
                depth = hit[0];
            }
            for (int i = 0; i < who.size(); i++) {
                Box o = who.get(i);
                double[] in = into(o, eye, d);
                if (in == null || in[0] >= depth) continue;
                depth = in[0];
                double up = (eye[1] + d[1] * in[0] - o.y0()) / o.tall();
                rgb = shade(up > 0.76 ? 0xe8c09a : dye.get(i), in[1] == 0 ? 0.85 : in[1] == 1 ? 1 : 0.7);
            }
            double fog = Math.min(1, depth / far);
            fog = fog * fog;
            out.setRGB(px, py, mix(rgb, 0x9cc4e8, fog));
        }
        Graphics2D g = out.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        double unit = h / 1080.0;
        g.setComposite(AlphaComposite.getInstance(AlphaComposite.SRC_OVER, 0.62f));
        g.setColor(new Color(0x16203a));
        if (a.frame == FRAME) g.fillRect((int) (TABLET * unit), (int) (220 * unit), (int) (632 * unit), (int) (560 * unit));
        if (a.frame == ASIDE) for (String c : new String[]{"RpgC0", "RpgC1", "RpgC2"}) {
            int[] k = Places.load().screen(c);
            g.fillRect((int) (k[0] * unit), (int) (k[1] * unit), (int) (k[2] * unit), (int) (k[3] * unit));
        }
        g.fillRect((int) (14 * unit), (int) (775 * unit), (int) (312 * unit), (int) (296 * unit));
        g.setComposite(AlphaComposite.SrcOver);
        double[] r = Shot.span(FRAME, eye, b, v.of().main());
        if (r != null) {
            g.setColor(v.good() ? new Color(0xffffff) : new Color(0xff4040));
            g.drawRect((int) (w / 2.0 + r[0] * h / 2), (int) (h / 2.0 - r[3] * h / 2), (int) ((r[1] - r[0]) * h / 2), (int) ((r[3] - r[2]) * h / 2));
        }
        if (under != null) {
            g.setColor(new Color(0x202428));
            g.fillRect(0, h, w, line);
            g.setColor(v.good() ? new Color(0xf0f0f0) : new Color(0xffb0a0));
            g.setFont(new Font("SansSerif", Font.PLAIN, 12));
            g.drawString(under, 6, h + 15);
        }
        g.dispose();
        return out;
    }

    /** {how far, x, y, z, how light} of the first thing a ray meets: bodies as they are, leaves whole, growth as a low tuft. */
    private static double[] ray(Kept b, double[] o, double[] d, double far) {
        double[] end = {o[0] + d[0] * far, o[1] + d[1] * far, o[2] + d[2] * far};
        for (int[] c : Works.line(o[0], o[1], o[2], end[0], end[1], end[2])) {
            int id = b.id(c[0], c[1], c[2]);
            if (b.wet(c[0], c[1], c[2])) {
                double[] in = into(new Box(c[0], c[1], c[2], c[0] + 1, c[1] + 0.9, c[2] + 1), o, d);
                if (in != null) return new double[]{in[0], c[0], c[1], c[2], 0.8};
            }
            if (id <= 0) continue;
            int k = b.kind(id);
            double[] q = b.body(c[0], c[1], c[2]);
            if (q == null) q = (k & Blocks.CROWN) != 0 && (k & Blocks.LOW) == 0 ? new double[]{0, 0, 0, 1, 1, 1} : new double[]{0.32, 0, 0.32, 0.68, 0.45, 0.68};
            double[] in = into(new Box(c[0] + q[0], c[1] + q[1], c[2] + q[2], c[0] + q[3], c[1] + q[4], c[2] + q[5]), o, d);
            if (in == null || in[0] > far) continue;
            return new double[]{in[0], c[0], c[1], c[2], in[1] == 1 ? 1 : in[1] == 0 ? 0.8 : 0.66};
        }
        return null;
    }

    /** {how far, by which side} a ray goes into a box; null if it does not. */
    private static double[] into(Box o, double[] p, double[] d) {
        double[] lo = {o.x0(), o.y0(), o.z0()}, hi = {o.x1(), o.y1(), o.z1()};
        double in = -1e9, out = 1e9;
        int side = 0;
        for (int i = 0; i < 3; i++) {
            if (Math.abs(d[i]) < 1e-12) {
                if (p[i] < lo[i] || p[i] > hi[i]) return null;
                continue;
            }
            double a = (lo[i] - p[i]) / d[i], b = (hi[i] - p[i]) / d[i];
            if (Math.min(a, b) > in) {
                in = Math.min(a, b);
                side = i;
            }
            out = Math.min(out, Math.max(a, b));
        }
        return in > out || out < 0 ? null : new double[]{Math.max(0, in), side};
    }

    private static int shade(int rgb, double k) {
        return (int) ((rgb >> 16 & 255) * k) << 16 | (int) ((rgb >> 8 & 255) * k) << 8 | (int) ((rgb & 255) * k);
    }

    private static int mix(int a, int b, double t) {
        int r = 0;
        for (int s = 0; s <= 16; s += 8) r |= (int) ((a >> s & 255) * (1 - t) + (b >> s & 255) * t) << s;
        return r;
    }

    /** Many pictures on one sheet. */
    static void sheet(List<BufferedImage> all, int across, File to) throws IOException {
        if (all.isEmpty()) return;
        int w = all.getFirst().getWidth(), h = all.getFirst().getHeight(), rows = (all.size() + across - 1) / across;
        BufferedImage out = new BufferedImage(across * (w + 6), rows * (h + 6), BufferedImage.TYPE_INT_RGB);
        Graphics2D g = out.createGraphics();
        for (int i = 0; i < all.size(); i++) g.drawImage(all.get(i), i % across * (w + 6), i / across * (h + 6), null);
        g.dispose();
        ImageIO.write(out, "png", to);
    }
}
