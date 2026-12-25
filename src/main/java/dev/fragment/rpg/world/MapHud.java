package dev.fragment.rpg.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.hypixel.hytale.server.core.entity.entities.player.hud.CustomUIHud;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import dev.fragment.rpg.foot.Chart;

import java.util.ArrayList;
import java.util.List;

/**
 * The map of the journey: the land in hand as a small world of blocks under a torn sheet, its stops as pieces that stand on it, those behind sealed with what
 * became of them, clouds over the days nobody has told of. It comes up before his eyes by itself as a land begins and at every dawn: the day's clouds go, the
 * road is lit stone by stone to the next stop, and it sinks again; and it stands as long as he likes when he asks for it (key 2, /rpg map). What it shows is
 * {@link Chart}'s; where everything lies is way.json's "map" (design/render/map6.py). A HUD of its own over the walk's.
 */
final class MapHud extends CustomUIHud {
    static final String KEY = "FragmentRPG:Map", FILE = WayHud.DIR + "Map.ui";
    private static final String[] LANDS = {"wood", "reach", "cold"};
    static final int STOPS = Chart.END, OLD = 9, SIDES = 4, CLOUDS = 14, GOTS = 2;

    // ---- when what happens, ms from the moment it is taken out
    static final int RISE = 270, SINK = 200, WIND = 380, WISP = 95, AFTER = 70, ROAD = 520, STONE = 62, STANDS = 4100;
    /** How far above its place it comes, before it settles (a share of its way). */
    private static final double OVER = 1.25;

    /** One land's sheet, in units on its picture. fans: where the ways of each fork stand while he chooses, for two of them, three and four. */
    private record Land(double[][] nodes, double[][][] pips, double[][][] sides, List<double[][][]> fans, Cloud[] clouds) { }

    private record Cloud(String kind, double x, double y, int day) { }

    private static final Land[] SHEETS = new Land[LANDS.length];
    static final int PIPS;

    static {
        JsonObject all = WayHud.DATA.getAsJsonObject("map").getAsJsonObject("lands");
        int most = 0;
        for (int i = 0; i < LANDS.length; i++) {
            JsonObject l = all.getAsJsonObject(LANDS[i]);
            JsonArray c = l.getAsJsonArray("clouds");
            Cloud[] clouds = new Cloud[c.size()];
            for (int k = 0; k < clouds.length; k++) {
                JsonArray x = c.get(k).getAsJsonArray();
                clouds[k] = new Cloud(x.get(0).getAsString(), x.get(1).getAsDouble(), x.get(2).getAsDouble(), x.get(3).getAsInt());
            }
            List<double[][][]> fans = new ArrayList<>();
            for (JsonElement e : l.getAsJsonArray("fans")) fans.add(lists(e.getAsJsonArray()));
            SHEETS[i] = new Land(points(l.getAsJsonArray("nodes")), lists(l.getAsJsonArray("pips")), lists(l.getAsJsonArray("sides")), fans, clouds);
            int n = 0;
            for (double[][] leg : SHEETS[i].pips) n += leg.length;
            most = Math.max(most, n);
        }
        PIPS = most;
    }

    private static double[][] points(JsonArray a) {
        double[][] out = new double[a.size()][];
        for (int i = 0; i < out.length; i++) out[i] = new double[]{a.get(i).getAsJsonArray().get(0).getAsDouble(), a.get(i).getAsJsonArray().get(1).getAsDouble()};
        return out;
    }

    private static double[][][] lists(JsonArray a) {
        List<double[][]> out = new ArrayList<>();
        for (JsonElement e : a) out.add(points(e.getAsJsonArray()));
        return out.toArray(new double[0][][]);
    }

    private static double[] foot(String size) {
        JsonArray f = WayHud.DATA.getAsJsonObject("map").getAsJsonObject("foot").getAsJsonArray(size);
        return new double[]{f.get(0).getAsDouble(), f.get(1).getAsDouble()};
    }

    private static final double[] FOOT = foot("Stop"), FOOT_NOW = foot("Now"), FOOT_SIDE = foot("Side");

    /** Larger than the interface round it: it is what he came to look at. Its places are on a screen of its own units ({@link Zoom#MAP}). */
    private final Sent s = new Sent(Zoom.MAP);
    private final boolean sent;
    private boolean calm;

    private Chart.Sheet sheet;
    private String line = "", face;
    private double at;
    /** Taken out at; put away at; -1: neither. draws: it shows how the day begins; asked: it stands until he folds it. */
    private long from = -1, away = -1;
    private boolean draws, asked;

    MapHud(PlayerRef player, boolean sent) {
        super(player, KEY);
        this.sent = sent;
        s.hidden("#RpgMap", "#RpgMapHalo", "#RpgMapHere");
        for (int i = 0; i < CLOUDS; i++) s.hidden("#RpgMapCloud" + i);
        for (int i = 0; i < PIPS; i++) s.hidden("#RpgMapPip" + i);
        for (int i = 0; i < SIDES; i++) for (String part : WAY) s.hidden("#RpgMapWay" + i + part);
        for (int i = 0; i < OLD; i++) s.hidden("#RpgMapOld" + i, "#RpgMapTwig" + 2 * i, "#RpgMapTwig" + (2 * i + 1));
        for (int i = 0; i < 3 * SIDES; i++) s.hidden("#RpgMapTwig" + (2 * OLD + i));
        for (int i = 0; i < STOPS; i++) s.hidden("#RpgMapStop" + i, "#RpgMapSeal" + i, "#RpgMapGot" + i);
    }

    void calm(boolean on) {
        calm = on;
    }

    @Override
    protected void build(UICommandBuilder b) {
        b.append(FILE);
    }

    /** It is before his eyes, or on its way there. */
    boolean up() {
        return from >= 0 && away < 0;
    }

    /** It stands because he asked for it. */
    boolean asked() {
        return up() && asked;
    }

    /**
     * It is taken out. at: where the band is, counted in places ({@link Chart}: 4.5 is halfway from the first fire to the stop after it). face: his own head.
     * draws: the day begins with it: its clouds go, the road is lit; asked: he wants to look at it himself.
     */
    void open(Chart.Sheet sheet, String line, String face, double at, boolean draws, boolean asked, long now) {
        this.sheet = sheet;
        this.line = line;
        this.face = face;
        this.at = at;
        this.draws = draws;
        this.asked = asked;
        from = now;
        away = -1;
    }

    void close(long now) {
        if (up()) away = calm ? now - SINK : now;
    }

    /** He walks with it in his hand. */
    void here(double at) {
        this.at = at;
    }

    /** How long it stands by itself, ms: until the last stone is lit, and long enough to be looked at. */
    private long stands() {
        return Math.max(STANDS, lit() + 1500);
    }

    /** When the last stone of the road to the next stop is lit. */
    private int lit() {
        return ROAD + STONE * SHEETS[land()].pips[Math.max(0, sheet.to() - 1)].length;
    }

    /** How many stones of the road are being lit, one every {@link #STONE} ms from {@link #ROAD} on; 0: they lie there lit. */
    int stones() {
        return !up() || !draws || calm ? 0 : SHEETS[land()].pips[Math.max(0, sheet.to() - 1)].length;
    }

    private int land() {
        return Math.max(0, Math.min(LANDS.length - 1, sheet.land() - 1));
    }

    /** One tick; then what has changed goes out. */
    void send(long now) {
        draw(now);
        UICommandBuilder b = taken();
        if (b == null || !sent) return;
        try {
            update(false, b);
        } catch (RuntimeException e) {
            Quiet.once("sending the map", e);
        }
    }

    UICommandBuilder taken() {
        return s.taken();
    }

    private static int n(String key) {
        return WayHud.n("sheet", key);
    }

    private static int side(String piece) {
        return WayHud.side(piece);
    }

    void draw(long now) {
        if (from < 0) return;
        long t = now - from;
        if (away < 0 && !asked && t > stands()) close(now);
        if (away >= 0 && now - away >= SINK) {
            s.show("#RpgMap", false);
            from = away = -1;
            return;
        }
        // it is lifted into sight, a little too high, and lies still; it sinks quicker than it came
        int top = n("top"), gone = n("gone");
        double k = away >= 0 ? 1 - Math.pow((now - away) / (double) SINK, 2) : calm ? 1 : Math.min(1, t / (double) RISE);
        if (away < 0 && !calm) k = 1 + (OVER + 1) * Math.pow(k - 1, 3) + OVER * Math.pow(k - 1, 2);
        s.place("#RpgMap", null, (int) Math.round(gone + (top - gone) * k), n("w"), n("h"));
        long day = draws && !calm ? t : 1_000_000;
        ground(day, now);
        road(day);
        stops(day);
        me(now);
        s.show("#RpgMap", true);
    }

    /** The land itself, its name, and the clouds over what is not told yet. */
    private void ground(long day, long now) {
        String l = LANDS[land()], name = Character.toUpperCase(l.charAt(0)) + l.substring(1);
        int x0 = n("x"), y0 = n("y");
        s.tex("#RpgMapLandL", WayHud.path("Land" + name + "L"));
        s.tex("#RpgMapLandR", WayHud.path("Land" + name + "R"));
        s.tex("#RpgMapTitle", WayHud.path("Title" + name));
        JsonObject title = WayHud.DATA.getAsJsonObject("pieces").getAsJsonObject("Title" + name);
        s.place("#RpgMapTitle", null, 0, title.get("w").getAsInt(), title.get("h").getAsInt());
        s.text("#RpgMapDay", night() ? "Night " + sheet.day() : sheet.day() >= 4 ? "The last dawn" : "Day " + sheet.day());
        s.text("#RpgMapLine", WayHud.cut(line, n("line"), n("room"), Zoom.MAP));
        s.show("#RpgMapKey", asked);
        s.show("#RpgMapFold", asked);
        s.text("#RpgMapFold", "folds it away");
        Cloud[] all = SHEETS[land()].clouds;
        int going = 0;
        for (int i = 0; i < CLOUDS; i++) {
            String id = "#RpgMapCloud" + i;
            Cloud c = i < all.length ? all[i] : null;
            int thin = c == null || c.day < sheet.day() ? 4 : c.day > sheet.day() ? 0 : (int) Math.max(0, Math.min(4, (day - WIND - (long) AFTER * going++) / WISP + 1));
            s.show(id, thin < 4);
            if (thin >= 4) continue;
            String p = "Cloud" + c.kind + thin;
            JsonObject size = WayHud.DATA.getAsJsonObject("pieces").getAsJsonObject("Cloud" + c.kind + "0");
            int w = size.get("w").getAsInt(), h = size.get("h").getAsInt();
            double drift = calm ? 0 : 5 * Math.sin((now % 60_000) / 60_000.0 * 2 * Math.PI * 4 + i * 1.7) + 9 * thin;
            s.tex(id, WayHud.path(p));
            s.place(id, x0 + (int) Math.round(c.x - w / 2.0 + drift), y0 + (int) Math.round(c.y - h / 2.0), w, h);
        }
    }

    private boolean night() {
        return sheet.to() == Chart.fire(0) || sheet.to() == Chart.fire(1) || sheet.to() == Chart.fire(2);
    }

    /** The stones of the road: lit as far as the stop in hand. */
    private void road(long day) {
        double[][][] legs = SHEETS[land()].pips;
        int i = 0, x0 = n("x"), y0 = n("y"), r = side("PipOn");
        for (int leg = 0; leg < legs.length; leg++) {
            for (int k = 0; k < legs[leg].length && i < PIPS; k++, i++) {
                boolean on = leg < sheet.to() - 1 || leg == sheet.to() - 1 && day >= ROAD + (long) STONE * k;
                String id = "#RpgMapPip" + i;
                s.tex(id, WayHud.path(on ? "PipOn" : "PipOff"));
                s.place(id, x0 + (int) Math.round(legs[leg][k][0] - r / 2.0), y0 + (int) Math.round(legs[leg][k][1] - r / 2.0), r, r);
                s.show(id, true);
            }
        }
        for (; i < PIPS; i++) s.show("#RpgMapPip" + i, false);
    }

    private void piece(String id, String piece, double[] foot, double x, double y) {
        int w = side(piece);
        s.tex(id, WayHud.path(piece));
        s.place(id, n("x") + (int) Math.round(x - foot[0]), n("y") + (int) Math.round(y - foot[1] + 5), w, w);
        s.show(id, true);
    }

    /** What stands on it: every stop's piece, larger where they are bound; the seals; what each brought; the ways of a fork not taken. */
    private void stops(long day) {
        Land l = SHEETS[land()];
        boolean there = day >= lit();
        int old = 0;
        for (int i = 0; i < STOPS; i++) {
            Chart.Place p = sheet.places().get(i);
            double x = l.nodes[i + 1][0], y = l.nodes[i + 1][1];
            boolean split = sheet.split() && i + 1 == sheet.to(), now = i + 1 == sheet.to() && there && !split;
            String id = "#RpgMapStop" + i;
            if (p.piece() == null) s.show(id, false);
            else if (now) piece(id, WayHud.piece("Now", p.piece()), FOOT_NOW, x, y);
            else piece(id, WayHud.piece("Stop", p.piece()), FOOT, x, y);
            s.show("#RpgMapSeal" + i, p.fate() != null);
            if (p.fate() != null) {
                s.tex("#RpgMapSeal" + i, WayHud.path("Seal" + switch (p.fate()) {
                    case WON -> "Won";
                    case FOUND -> "Found";
                    case PAST -> "Past";
                    case LOST -> "Lost";
                }));
                s.place("#RpgMapSeal" + i, n("x") + (int) x + 14, n("y") + (int) y - 8, 30, 30);
            }
            got(i, p, x, y, sheet.split() && (i + 2 == sheet.to() || crowded(l, x, y)));
            if (split) choice(l, i, p.others());
            else for (int k = 0; k < p.others().size() && i > 0 && old < OLD; k++) {
                double[][] spots = l.sides[Math.min(i, l.sides.length - 1)];
                if (k >= spots.length) break;
                twig(l, old, i, spots[k]);
                piece("#RpgMapOld" + old++, WayHud.piece("Side", p.others().get(k)), FOOT_SIDE, spots[k][0], spots[k][1]);
            }
        }
        if (!sheet.split()) for (int k = 0; k < SIDES; k++) {
            for (String part : WAY) s.show("#RpgMapWay" + k + part, false);
            for (int t = 0; t < 3; t++) s.show("#RpgMapTwig" + (2 * OLD + 3 * k + t), false);
        }
        for (int k = old; k < OLD; k++) s.show("#RpgMapOld" + k, false);
        for (int k = 2 * old; k < 2 * OLD; k++) s.show("#RpgMapTwig" + k, false);
        int w = side("Halo"), h = WayHud.DATA.getAsJsonObject("pieces").getAsJsonObject("Halo").get("h").getAsInt();
        double[] to = l.nodes[Math.min(l.nodes.length - 1, sheet.to())];
        s.place("#RpgMapHalo", n("x") + (int) Math.round(to[0] - w / 2.0), n("y") + (int) Math.round(to[1] - h / 2.0 + 4), w, h);
        s.show("#RpgMapHalo", there);
    }

    /** The ways of a split, large, each with its name, and lit stones from the sign to every one of them. */
    private void choice(Land l, int stop, List<String> ways) {
        double[][] spots = l.fans.get(stop / 4)[Math.max(0, Math.min(ways.size(), SIDES) - 2)];
        double[] a = l.nodes[stop + 1];
        int px = n("name"), pad = WayHud.n("tag", "pad");
        for (int k = 0; k < SIDES; k++) {
            String id = "#RpgMapWay" + k;
            boolean on = k < ways.size() && k < spots.length;
            for (String part : WAY) s.show(id + part, on);
            double x = on ? spots[k][0] : 0, y = on ? spots[k][1] : 0;
            for (int t = 0; t < 3; t++) stone(2 * OLD + 3 * k + t, a[0] + (x - a[0]) * (0.36 + 0.13 * t), a[1] + (y - a[1]) * (0.36 + 0.13 * t), on, true);
            if (!on) continue;
            piece(id, WayHud.piece("Now", ways.get(k)), FOOT_NOW, x, y);
            String name = k < sheet.signs().size() ? sheet.signs().get(k) : "";
            int w = (int) Math.ceil(WayHud.width(name, px, Zoom.MAP)) + 26;
            s.text(id + "Name", name);
            s.place(id + "Name", n("x") + (int) Math.round(x - w / 2.0), n("y") + (int) y + 28, w, 28);
            s.place(id + "Tag", n("x") + (int) Math.round(x - w / 2.0) - pad, n("y") + (int) y + 28 - pad, w + 2 * pad, 30 + 2 * pad);
        }
    }

    private static final String[] WAY = {"", "Tag", "Name"};

    /** Whether the tag under a stop would lie over a way he can choose: then it is put away until he has chosen. */
    private boolean crowded(Land l, double x, double y) {
        int stop = sheet.to() - 1;
        double[][][] fan = l.fans.get(stop / 4);
        for (double[] w : fan[Math.max(0, Math.min(sheet.places().get(stop).others().size(), SIDES) - 2)])
            if (Math.abs(x - w[0]) < 50 + 74 && y + 50 > w[1] - 100 && y + 18 < w[1] + 62) return true;
        return false;
    }

    /** One small stone off the road. */
    private void stone(int n, double x, double y, boolean on, boolean lit) {
        String id = "#RpgMapTwig" + n;
        s.show(id, on);
        if (!on) return;
        int w = lit ? 14 : 10;
        s.tex(id, WayHud.path(lit ? "PipOn" : "PipOff"));
        s.place(id, n("x") + (int) Math.round(x) - w / 2, n("y") + (int) Math.round(y) - w / 2, w, w);
    }

    /** Two dark stones from the road to a way that was not taken: here it left. */
    private void twig(Land l, int n, int stop, double[] to) {
        double[][] leg = l.pips[stop];
        double[] a = leg[Math.max(0, leg.length - 3)];
        for (int k = 0; k < 2; k++) {
            double f = 0.30 + 0.27 * k;
            stone(2 * n + k, a[0] + (to[0] - a[0]) * f, a[1] + (to[1] - a[1]) * f, true, false);
        }
    }

    /** What a stop brought, on a small tag under it. */
    private void got(int i, Chart.Place p, double x, double y, boolean away) {
        String id = "#RpgMapGot" + i;
        List<Chart.Got> g = p.got();
        s.show(id, !g.isEmpty() && !away);
        if (g.isEmpty() || away) return;
        int px = n("got"), pad = WayHud.n("tag", "pad"), left = pad + 5;
        for (int k = 0; k < GOTS; k++) {
            boolean on = k < g.size();
            s.show(id + "Pic" + k, on);
            s.show(id + "Num" + k, on);
            if (!on) continue;
            String good = g.get(k).good(), num = Integer.toString(g.get(k).n());
            int w = (int) Math.ceil(WayHud.width(num, px, Zoom.MAP)) + 2;
            s.tex(id + "Pic" + k, WayHud.path("Small" + Character.toUpperCase(good.charAt(0)) + good.substring(1)));
            s.place(id + "Pic" + k, left, pad - 1, 30, 30);
            s.text(id + "Num" + k, num);
            s.place(id + "Num" + k, left + 32, pad, w, 26);
            left += 32 + w + 6;
        }
        int w = left + 2 + pad;
        s.place(id, n("x") + (int) Math.round(x - w / 2.0), n("y") + (int) y + 21 - pad, w, 28 + 2 * pad);
    }

    /** Their own head on a gold pin, where they are on the road. */
    private void me(long now) {
        double[] p = spot(land(), at);
        int hop = calm || now % 900 < 450 ? 0 : 3;
        s.place("#RpgMapHere", n("x") + (int) Math.round(p[0]) - 26, n("y") + (int) Math.round(p[1]) - 62 - hop, 52, 66);
        s.show("#RpgMapHereFace", face != null);
        if (face != null) s.tex("#RpgMapHereFace", face);
        s.show("#RpgMapHere", true);
    }

    /** Where on a land's picture a place of the road is, counted in places: along its stones. */
    static double[] spot(int land, double at) {
        Land l = SHEETS[land];
        int leg = Math.max(0, Math.min(l.pips.length - 1, (int) Math.floor(at)));
        double f = Math.max(0, Math.min(1, at - leg));
        double[][] way = new double[l.pips[leg].length + 2][];
        way[0] = l.nodes[leg];
        System.arraycopy(l.pips[leg], 0, way, 1, l.pips[leg].length);
        way[way.length - 1] = l.nodes[leg + 1];
        double q = f * (way.length - 1);
        int i = Math.min(way.length - 2, (int) q);
        double r = q - i;
        return new double[]{way[i][0] + (way[i + 1][0] - way[i][0]) * r, way[i][1] + (way[i + 1][1] - way[i][1]) * r};
    }
}
