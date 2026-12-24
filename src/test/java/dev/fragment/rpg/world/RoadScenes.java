package dev.fragment.rpg.world;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommand;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.foot.Chart;
import dev.fragment.rpg.foot.Guide;
import dev.fragment.rpg.foot.Next;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.SimTraveller;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.Predicate;

/**
 * The walk's screen and the map of the journey as the commands a client would be sent, for tools/hud_proof.py to paint and for the tests to read: whole journeys
 * are walked by the simulated player and charted as they go, so that nothing on a sheet is made up.
 */
final class RoadScenes {
    /** A moment of the screen: its name, everything sent until then. */
    record Moment(String name, List<CustomUICommand> all) { }

    final Kit kit = Kit.load();
    final Look look = Look.load();
    final RulesData data = RulesData.defaults();
    private static final String[] NAMES = PageScenes.NAMES;

    /** Everything a screen is sent over some ticks, a tick a 30th of a second: its files first. */
    private static final class Sheet {
        final List<CustomUICommand> all = new ArrayList<>();
        long now = 1_000_000;

        void file(String... files) {
            UICommandBuilder b = new UICommandBuilder();
            for (String f : files) b.append(f);
            all.addAll(List.of(b.getCommands()));
        }

        void add(UICommandBuilder b) {
            if (b != null) all.addAll(List.of(b.getCommands()));
        }
    }

    /** A journey walked until something is so, its chart kept from the first step on; the first of forty seeds that comes there. */
    static Object[] until(Rules k, RulesData d, Predicate<Journey> there, long first) {
        for (long seed = first; seed < first + 40; seed++) {
            SimTraveller t = new SimTraveller(k, d);
            Journey[] now = {JourneySim.journey(k, d, "coop", new Rng(seed), null)};
            Chart c = new Chart();
            t.told = x -> c.told(now[0], x);
            while (now[0].step() != Journey.Step.OVER) {
                c.sees(now[0]);
                if (there.test(now[0])) return new Object[]{now[0], c};
                now[0] = t.step(now[0]);
            }
        }
        throw new IllegalStateException("no journey of forty comes there");
    }

    private String face(String cls) {
        String p = "FaceR_" + cls;
        return Kit.path(kit.has(p) ? p : "FaceR_Mage");
    }

    /** The map taken out for a journey that stands somewhere, so many ms later. */
    private Moment map(String name, Object[] walked, double at, boolean draws, boolean asked, long after) {
        Journey j = (Journey) walked[0];
        MapHud m = new MapHud(null, true);
        Sheet s = new Sheet();
        s.file(MapHud.FILE);
        m.open(((Chart) walked[1]).sheet(j), Chart.line(j), face("Mage"), at, draws, asked, s.now);
        for (long t = 0; t <= after; t += 33) {
            m.draw(s.now + t);
            s.add(m.taken());
        }
        m.draw(s.now + after);
        s.add(m.taken());
        return new Moment(name, s.all);
    }

    static WayHud.Member member(Kit kit, Look look, int i, int hp, int max, String eve) {
        String cls = PageScenes.BAND[i], name = cls.equals("Mage") ? "Mage" : NAMES[i];
        String p = "Face_" + (kit.has("Face_" + name) ? name : cls);
        return new WayHud.Member(Kit.path(BattleHud.small(kit, p)), cls, name, hp, max, eve);
    }

    private List<WayHud.Member> four(int[] hp, String... eve) {
        int[] max = {111, 73, 55, 67};
        List<WayHud.Member> out = new ArrayList<>();
        for (int i = 0; i < 4; i++) out.add(member(kit, look, i, hp[i], max[i], eve.length == 0 ? null : eve[i]));
        return out;
    }

    /** The walk's screen: what is so is said every tick for a while, as OnFoot does. */
    private Moment walk(String name, long after, List<WayHud.Member> four, boolean camp, int[] purse, java.util.function.BiConsumer<WayHud, Long> says) {
        WayHud w = new WayHud(null, true);
        Sheet s = new Sheet();
        for (String f : WayHud.FILES) s.file(WayHud.DIR + f);
        for (long t = 0; t <= after; t += 33) {
            says.accept(w, t);
            w.band(four, camp, s.now + t);
            w.purse(purse, s.now + t);
            w.tick(s.now + t);
            s.add(w.taken());
        }
        return new Moment(name, s.all);
    }

    List<Moment> all() {
        Rules k = Rules.play();
        List<Moment> l = new ArrayList<>();
        Predicate<Journey> walks = j -> j.step() == Journey.Step.WALK;
        Object[] gate = until(k, data, walks, 1);
        for (long t : new long[]{100, 700, 2600}) l.add(map("map_gate_" + t, gate, 0, true, false, t));
        for (long t : new long[]{500, 700, 950, 3000}) l.add(map("map_dawn_" + t, until(k, data, j -> walks.test(j) && j.where().passed() == 3, 3), 4, true, false, t));
        l.add(map("map_asked", until(k, data, j -> walks.test(j) && j.where().passed() == 7, 5), 9.45, false, true, 1500));
        l.add(map("map_night", until(k, data, j -> j.step() == Journey.Step.NIGHT && j.where().passed() == 6, 7), 8, false, true, 1500));
        l.add(map("map_split", until(k, data, j -> j.step() == Journey.Step.FORK && j.where().passed() == 14 && j.fork().ways().size() == 3, 9), 5.0, false, true, 1500));
        l.add(map("map_reach", until(k, data, j -> walks.test(j) && j.where().passed() == 18, 11), 11.6, false, true, 1500));
        l.add(map("map_reach_dawn", until(k, data, j -> walks.test(j) && j.where().passed() == 10, 11), 0, true, false, 2600));
        l.add(map("map_cold", until(k, data, j -> walks.test(j) && j.where().passed() == 25, 13), 6.5, false, true, 1500));
        l.add(map("map_end", until(k, data, j -> walks.test(j) && j.where().passed() == 29, 15), 12, true, false, 2900));

        int[] well = {104, 70, 55, 66}, hurt = {104, 31, 55, 66}, purse = {48, 1, 0};
        Guide.Mark fork = new Guide.Mark(1010, 0, 4, 26, "The fork: 26 steps", "fork"), side = new Guide.Mark(1920 - Guide.EDGE, 1, 104, 28, "The road on: 28 steps", "road");
        for (long t : new long[]{66, 400, 6900}) l.add(walk("walk_line_" + t, t, four(well), false, purse, (w, now) -> {
            w.mark(fork);
            w.line("Walk on: the road splits ahead.", "fork", 1_000_000 + now);
        }));
        l.add(walk("walk_place", 900, four(well), false, purse, (w, now) -> {
            w.mark(side);
            w.line("Follow it on, or go?", "fox", 1_000_000 + now);
            w.status("Shown 1 of 4");
        }));
        for (long t : new long[]{90, 900}) l.add(walk("walk_found_" + t, t, four(well), false, new int[]{56, 1, 0}, (w, now) -> {
            w.mark(side);
            w.status("Shown 1 of 4");
            if (now == 0) {
                w.purse(new int[]{48, 1, 0}, 1_000_000);
                w.found("gold", "+8 gold", "You take 8 gold.", 1_000_000);
            }
        }));
        l.add(walk("walk_hurt", 900, four(hurt), false, purse, (w, now) -> {
            w.mark(new Guide.Mark(620, 0, -24, 9, "3 enemies: 9 steps", "elite"));
            w.line("They eat. Creep up and strike first.", "elite", 1_000_000 + now);
            w.hand("Strike first", "Hit it, or press F. Your band acts first.", true);
        }));
        l.add(walk("walk_camp", 900, four(hurt, "Still free", "Talks with Mage", "Talks with " + NAMES[1], "Sharpens the weapons"), true, purse, (w, now) -> {
            w.line("Choose what each hero does tonight.", "night", 1_000_000 + now);
            w.hand("The fire", "Two heroes sit together. In every fight tomorrow each has a flip more, to turn a bad die over.", true);
        }));
        for (int n : new int[]{2, 3, 4}) {
            Journey j = (Journey) until(k, data, x -> x.step() == Journey.Step.FORK && x.fork().ways().size() == Math.min(3, n), 21 + n)[0];
            List<Journey.Way> all = new ArrayList<>(j.fork().ways());
            if (n == 4) all.add(all.getFirst());            // (a fourth comes of a gift, which is rare: any will do for the look)
            List<WayHud.Way> ways = new ArrayList<>();
            List<Guide.Mark> marks = new ArrayList<>();
            for (Journey.Way w : all) {
                ways.add(new WayHud.Way(Next.picture(w.kind(), w.id()), w.sign(), String.join(" ", w.lines())));
                marks.add(new Guide.Mark(500 + marks.size() * (n == 2 ? 820 : n == 3 ? 430 : 310), 0, -30 + 40 * marks.size(), 12, w.sign(), Next.picture(w.kind(), w.id())));
            }
            l.add(walk("walk_fork_" + n, 900, four(well), false, purse, (w, now) -> {
                w.ways(marks);
                w.line("Walk into the way you choose.", "fork", 1_000_000 + now);
                w.fork(ways, 1);
            }));
        }
        return l;
    }

    /** The map at every fork of the three lands, with two ways and with three: that nothing on it lies over anything else has to be looked at. */
    List<Moment> splits() {
        Rules k = Rules.play();
        List<Moment> l = new ArrayList<>();
        for (int n = 2; n <= 3; n++) {
            int ways = n;
            for (int stop : new int[]{1, 4, 8, 11, 14, 18, 21, 24, 28}) {
                Object[] there;
                try {
                    there = until(k, data, j -> j.step() == Journey.Step.FORK && j.where().passed() == stop && j.fork().ways().size() == ways, 30 + stop);
                } catch (IllegalStateException e) {
                    continue;                               // (a fork that never has so many)
                }
                l.add(map("split_" + n + "_" + stop, there, Chart.place(stop % 10) - 0.35, false, true, 1500));
            }
        }
        return l;
    }

    /** What a film's pictures are sent, 15 a second: the first is everything until then. */
    private static JsonArray frames(Sheet s, long ms, Consumer<Long> at) {
        JsonArray film = new JsonArray();
        for (long t = 0; t <= ms; t += 33) {
            at.accept(t);
            if (t / 33 % 2 == 1 && t > 0) continue;
            film.add(json(s.all));
            s.all.clear();
        }
        return film;
    }

    private static JsonArray json(List<CustomUICommand> all) {
        JsonArray a = new JsonArray();
        for (CustomUICommand c : all) {
            JsonObject o = new JsonObject();
            o.addProperty("type", c.type.name());
            if (c.selector != null) o.addProperty("selector", c.selector);
            if (c.data != null) o.addProperty("data", c.data);
            if (c.text != null) o.addProperty("text", c.text);
            a.add(o);
        }
        return a;
    }

    /** The map taken out at a dawn, from the first moment until it is folded again. */
    private JsonArray dawn() {
        Object[] walked = until(Rules.play(), data, j -> j.step() == Journey.Step.WALK && j.where().passed() == 3, 3);
        MapHud m = new MapHud(null, true);
        Sheet s = new Sheet();
        s.file(MapHud.FILE);
        return frames(s, 4900, t -> {
            if (t == 330) m.open(((Chart) walked[1]).sheet((Journey) walked[0]), Chart.line((Journey) walked[0]), face("Mage"), 4, true, false, s.now + t);
            m.draw(s.now + t);
            s.add(m.taken());
        });
    }

    /** A stretch of road: what to do, somebody speaks, something is found, and the road splits. */
    private JsonArray stretch() {
        WayHud w = new WayHud(null, true);
        Sheet s = new Sheet();
        for (String f : WayHud.FILES) s.file(WayHud.DIR + f);
        s.add(SpeechScenes.shown(SpeechScenes.line(kit, look, "Barnaby", null, "Morning. I packed bread.", false), true));
        List<WayHud.Member> four = four(new int[]{104, 70, 55, 66});
        List<WayHud.Way> ways = List.of(new WayHud.Way("trader", "Peddler's Loop", "A trader with food, potions and a torn page."), new WayHud.Way("fight", "Wolf's Rest", "A fight. You win 45 gold."));
        return frames(s, 11_500, t -> {
            long now = s.now + t;
            boolean fork = t > 7200;
            double turn = Math.min(1, t / 1900.0), x = 1330 - 370 * (1 - (1 - turn) * (1 - turn));
            if (!fork) {
                w.mark(new Guide.Mark(x, 0, 34 * (1 - turn), (int) Math.max(3, 31 - t / 260), "The fork: " + (int) Math.max(3, 31 - t / 260) + " steps", "fork"));
                w.line("Walk on: the road splits ahead.", "fork", now);
            } else {
                w.mark(null);
                w.ways(List.of(new Guide.Mark(610, 0, -26, 9, "Peddler's Loop", "trader"), new Guide.Mark(1310, 0, 24, 9, "Wolf's Rest", "fight")));
                w.line("Walk into the way you choose.", "fork", now);
                w.fork(ways, t < 8600 ? -1 : t < 9900 ? 0 : 1);
            }
            int gold = t < 5000 ? 48 : 56;
            if (t / 33 == 5016 / 33) w.found("gold", "+8 gold", "You take 8 gold.", now);
            w.band(four, false, now);
            w.purse(new int[]{gold, 1, 0}, now);
            w.tick(now);
            s.add(w.taken());
            UICommandBuilder says = new UICommandBuilder();
            SpeechHud.shown(says, t > 1700 && t < 4300, true);
            s.add(says);
        });
    }

    /** {@code RoadScenes <folder> [splits | film]} */
    public static void main(String[] args) throws IOException {
        Path out = Path.of(args.length > 0 ? args[0] : "target/road");
        Files.createDirectories(out);
        if (args.length > 1 && args[1].equals("film")) {
            Files.writeString(out.resolve("dawn.json"), new RoadScenes().dawn().toString(), StandardCharsets.UTF_8);
            Files.writeString(out.resolve("stretch.json"), new RoadScenes().stretch().toString(), StandardCharsets.UTF_8);
            return;
        }
        for (Moment m : args.length > 1 ? new RoadScenes().splits() : new RoadScenes().all()) {
            JsonArray a = json(m.all());
            Files.writeString(out.resolve(m.name() + ".json"), new GsonBuilder().create().toJson(a), StandardCharsets.UTF_8);
            System.out.println(m.name() + ": " + a.size() + " commands");
        }
    }
}
