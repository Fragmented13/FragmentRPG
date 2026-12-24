package dev.fragment.rpg.world;

import dev.fragment.rpg.world.Shot.Box;
import dev.fragment.rpg.world.Shot.Land;
import dev.fragment.rpg.world.Shot.Part;
import dev.fragment.rpg.world.Shot.Scene;
import org.joml.Vector3d;
import org.joml.Vector3i;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * What the picture of a question is of: whoever asks it, the statue and the bowl of a shrine, the station of a camp, the fire with
 * everyone who sits round it, the band itself. Read off the site and off where everybody stands, and handed to {@link Shot}, which
 * finds the eye for it. Plain, as Shot is.
 */
final class Motif {
    private Motif() { }

    /**
     * Somebody who stands there. who: their name in folk.json, or a hero's; goes: where they are on the way to (at, if nowhere); yaw:
     * which way they look; turns: whether they look at him while he is asked; asks: whether the question is about them; on: they
     * stand in or on a thing; body: nobody can be seen through them (a rope and a pair of dice are none).
     */
    record Who(String who, Vector3d at, Vector3d goes, double half, double tall, double yaw, boolean turns, boolean asks, boolean on, boolean body) {
        /** One of the band, where they are and where they are on the way to. */
        static Who hero(String name, Vector3d at, Vector3d goes) {
            return new Who(name, new Vector3d(at), new Vector3d(goes), Look.PERSON.halfWide(), Look.PERSON.tall(), 0, false, false, false, true);
        }

        Box box() {
            return Box.body(at, half, tall);
        }
    }

    /** The stations one looks out from, whatever post stands there. */
    private static final List<String> OUT = List.of("scout", "watch", "road");
    /** How tall one is who sits, and how wide with their knees; how high a small fire burns. */
    private static final double SITS = 1.35, KNEES = 0.5, FLAME = 1.1;
    /** As much of one hero to either side as must be seen beside their own page. */
    private static final double FACE = 0.3;
    /** Whoever sits or stands so near the fire belongs to it, blocks. */
    static final double ROUND = 6.5;

    /**
     * What a question at a stop is about. station: the camp's where he stands, or null at any other stop; him, his: his feet and the way
     * he looks; folk: who belongs to the stop; band: the others of the band.
     */
    static Scene of(Land land, Site site, String station, Vector3d him, double his, List<Who> folk, List<Who> band) {
        Box main = null, own = null;
        double face = Double.NaN;
        String what = station != null ? station : site == null ? "the road" : site.id() == null ? site.kind() : site.id();
        List<Part> also = new ArrayList<>();
        Who asks = null;
        Spot at = station == null || site == null ? null : site.stations().get(station);
        if (at == null && site != null && site.kind().equals("camp")) {
            what = "the camp";                              // (asked away from every station: what lies round him)
        } else if (at == null) {
            for (Who w : folk) if (asks == null && w.asks) asks = w;
            for (Who w : folk) if (w != asks) also.add(new Part(w.box(), w.body ? 1 : 0.3));
        } else if (station.equals("trader")) {
            Spot stands = site.stations().getOrDefault("trader:stands", site.things().get("trader:stands"));
            for (Who w : folk) if (stands != null && flat(w.at, stands.at()) < 1.6) asks = w;
        }
        if (asks != null) {
            what = asks.who;
            main = Box.body(asks.at, Math.max(0.45, asks.half), Math.max(0.95, asks.tall + 0.2));
            if (asks.tall < 1 && !asks.on) main = main.with(beside(land, asks.at));
            own = main.wider(asks.on ? 1.1 : 0.2);
            face = asks.turns ? yaw(asks.at, him) : asks.yaw;
            wares(site, at, also);
        } else if (at != null && station.equals("talk")) {
            Vector3d f = fire(site, at);
            main = Box.body(f, 0.55, FLAME);
            own = main.wider(0.7);
            for (Who w : List.copyOf(band)) if (flat(w.goes, f) < ROUND) also.add(new Part(seated(site, w), 2.5));
            for (Who w : folk) if (flat(w.at, f) < ROUND) also.add(new Part(w.on ? Box.body(w.at, KNEES, w.tall * 0.82) : w.box(), 2.5));
        } else if (at != null && station.equals("sleep")) {
            List<Spot> beds = new ArrayList<>();
            for (Map.Entry<String, Spot> e : site.things().entrySet()) if (e.getKey().startsWith("bed:") && flat(e.getValue().at(), at.at()) < 14) beds.add(e.getValue());
            beds.sort(java.util.Comparator.comparingDouble(b -> flat(b.at(), at.at())));
            for (int i = 0; i < beds.size(); i++) {             // the nearest one, and with it as many as can be seen
                Box b = Box.body(beds.get(i).at(), 0.8, 0.7);
                if (i == 0) main = b;
                else also.add(new Part(b, 0.5));
            }
        } else if (at != null && at.block() != null && !OUT.contains(station)) {
            main = thing(land, at.block());
        } else if (at == null && site != null && !site.kind().equals("camp")) {
            for (Spot s : site.things().values()) if (s.block() != null && flat(new Vector3d(s.block().x + 0.5, s.block().y, s.block().z + 0.5), him) < 16) main = thing(land, s.block()).with(main);
            Spot speaker = site.things().get("speaker");
            if (main == null && speaker != null) main = behind(land, speaker);
            if (main != null && !site.things().isEmpty()) face = yaw(new Vector3d((main.x0() + main.x1()) / 2, 0, (main.z0() + main.z1()) / 2), site.things().values().iterator().next().at());
        }
        boolean out = main == null;
        if (out) {                                          // a place to look out from, or nothing at all: what lies before him there
            double w = at != null ? at.yaw() : his;
            main = ahead(land, him, w);
            face = w + Math.PI;
        } else if (Double.isNaN(face) && at != null && !station.equals("talk")) {
            face = yaw(new Vector3d((main.x0() + main.x1()) / 2, 0, (main.z0() + main.z1()) / 2), at.at());
        }
        if (own == null) own = main.wider(0.6);
        List<Box> near = new ArrayList<>();
        boolean fire = "talk".equals(station);
        for (Who w : band) if (!fire || flat(w.goes, new Vector3d(main.mid()[0], 0, main.mid()[2])) >= ROUND) near.addAll(way(site, w));
        if (at != null && !fire) for (Who w : folk) if (w != asks) near.add(w.box());
        return new Scene(what, main, own, List.copyOf(also), List.copyOf(near), Box.body(him, 0.45, 1.9), face, new double[]{him.x, him.y + 1.6, him.z}, out);
    }

    /** What a pick is about: he and whoever stands near him, their faces before the lens; whoever stands farther off as well, if there is room. */
    static Scene band(Vector3d him, double his, List<Who> band) {
        Box main = Box.body(him, 0.45, 1.9);
        List<Part> also = new ArrayList<>();
        for (Who w : band) {
            if (flat(w.goes, him) < 3.6 && Math.abs(w.goes.y - him.y) < 2) main = main.with(Box.body(w.goes, w.half, w.tall));
            else also.add(new Part(Box.body(w.goes, w.half, w.tall), 0.4));
        }
        return new Scene("the band", main, main.wider(0.3), also, List.of(), null, his, new double[]{him.x, him.y + 1.6, him.z}, false);
    }

    /**
     * What the page of one hero is about: that one alone, their face before the lens, whoever else stands there out of its way. at, yaw: where they are and look; sits:
     * they have a seat; him: his own feet, or null where the page is his own hero's; from: where he looks from.
     */
    static Scene one(String name, Vector3d at, double yaw, boolean sits, Vector3d him, double[] from, List<Who> others) {
        Box main = Box.body(at, FACE, sits ? SITS : Look.PERSON.tall());          // (the strip beside the cards is narrow: an elbow may be cut, the face never)
        List<Box> near = new ArrayList<>();
        for (Who w : others) near.add(Box.body(w.at, w.half, w.tall));
        return new Scene(name, main, main.wider(0.35), List.of(), List.copyOf(near), him == null ? null : Box.body(him, 0.45, 1.9), yaw, from, false);
    }

    // ---- parts

    /** Everywhere somebody is while they walk to where they are going. */
    private static List<Box> way(Site site, Who w) {
        List<Box> out = new ArrayList<>();
        int n = (int) Math.min(6, Math.ceil(flat(w.at, w.goes) / 1.1));
        if (n == 0) return List.of(seated(site, w));
        for (int i = 0; i <= n; i++) out.add(Box.body(new Vector3d(w.at).lerp(w.goes, i / (double) n), w.half, w.tall));
        return out;
    }

    /** One of the band by the fire: lower, if they have a seat there. */
    private static Box seated(Site site, Who w) {
        if (site != null) for (Spot s : site.seats()) if (flat(s.at(), w.goes) < 0.7) return Box.body(w.goes, KNEES, SITS);
        return Box.body(w.goes, w.half, w.tall);
    }

    /** The wares of a cart, each on its crate. */
    private static void wares(Site site, Spot station, List<Part> also) {
        if (site == null) return;
        for (String k : List.of("potion", "food", "redraw")) {
            Spot s = site.things().get(k);
            if (s != null && s.block() != null) also.add(new Part(new Box(s.block().x + 0.2, s.block().y, s.block().z + 0.2, s.block().x + 0.8, s.block().y + 0.5, s.block().z + 0.8), 0.3));
        }
        if (station != null && station.block() != null) also.add(new Part(new Box(station.block().x + 0.2, station.block().y, station.block().z + 0.2, station.block().x + 0.8, station.block().y + 0.5, station.block().z + 0.8), 0.3));
    }

    /** Where the fire of a camp burns: between the keeper's chair and where one stands to talk. */
    static Vector3d fire(Site site, Spot talk) {
        Spot keeper = site.stations().getOrDefault("keeper", site.things().get("keeper"));
        if (keeper != null && flat(keeper.at(), talk.at()) < 9) return new Vector3d((keeper.at().x + talk.at().x) / 2, talk.at().y, (keeper.at().z + talk.at().z) / 2);
        return new Vector3d(talk.at().x - Math.sin(talk.yaw()) * 2.7, talk.at().y, talk.at().z - Math.cos(talk.yaw()) * 2.7);
    }

    /** A thing one uses: its block, and what stands on it as high as four. */
    private static Box thing(Land land, Vector3i b) {
        double top = 0;
        for (int k = 0; k < 4; k++) {
            int f = land.fill(b.x, b.y + k, b.z);
            if (f == Land.CLEAR || k > 0 && f == Land.THIN) break;
            top = k + land.high(b.x, b.y + k, b.z);
            if (land.high(b.x, b.y + k, b.z) < 0.95) break;
        }
        return new Box(b.x - 0.1, b.y, b.z - 0.1, b.x + 1.1, b.y + Math.max(0.7, top), b.z + 1.1);
    }

    /** The thing a small one sits by: the pot of a frog; null if nothing no higher than a table stands within two steps. */
    private static Box beside(Land land, Vector3d at) {
        Box best = null;
        double d = 2.05;
        int y = (int) Math.floor(at.y + 0.01);
        for (int x = (int) Math.floor(at.x) - 2; x <= at.x + 2; x++) for (int z = (int) Math.floor(at.z) - 2; z <= at.z + 2; z++) {
            double off = Math.hypot(x + 0.5 - at.x, z + 0.5 - at.z);
            if (off >= d || off < 0.7 || land.fill(x, y, z) != Land.SOLID || land.fill(x, y + 1, z) == Land.SOLID) continue;
            d = off;
            best = new Box(x, y, z, x + 1, y + land.high(x, y, z), z + 1);
        }
        return best;
    }

    /** What stands at the back of who would speak here if anybody did: a statue. Else as much room as one takes. */
    private static Box behind(Land land, Spot s) {
        for (double d = 1; d <= 3.6; d += 0.5) {
            int x = (int) Math.floor(s.at().x + Math.sin(s.yaw()) * d), y = (int) Math.floor(s.at().y + 0.01), z = (int) Math.floor(s.at().z + Math.cos(s.yaw()) * d);
            if (land.fill(x, y, z) != Land.SOLID || land.fill(x, y + 1, z) != Land.SOLID) continue;
            return thing(land, new Vector3i(x, y, z)).wider(0.35);
        }
        return Box.body(s.at(), 0.5, 1.9);
    }

    /** What lies before one who looks out from a place, as large as somebody who stood there. */
    private static Box ahead(Land land, Vector3d p, double yaw) {
        for (double d : new double[]{2.4, 1.6, 0.9}) {
            Vector3d q = new Vector3d(p.x - Math.sin(yaw) * d, p.y, p.z - Math.cos(yaw) * d);
            int x = (int) Math.floor(q.x), y = (int) Math.floor(q.y + 0.01), z = (int) Math.floor(q.z);
            if (land.fill(x, y, z) != Land.SOLID && land.fill(x, y + 1, z) != Land.SOLID) return Box.body(q, 0.5, 1.9);
        }
        return Box.body(p, 0.5, 1.9);
    }

    private static double flat(Vector3d a, Vector3d b) {
        return Math.hypot(a.x - b.x, a.z - b.z);
    }

    /** The yaw that looks from one place to another. */
    private static double yaw(Vector3d from, Vector3d to) {
        return Math.atan2(from.x - to.x, from.z - to.z);
    }
}
