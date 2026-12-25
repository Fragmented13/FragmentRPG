package dev.fragment.rpg.world;

import com.google.gson.Gson;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.foes.Foes;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.rules.growth.Scenes;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Beat;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.EvolvedTest;
import dev.fragment.rpg.stage.Plays;
import dev.fragment.rpg.stage.Rehearsal;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.Stage;
import dev.fragment.rpg.stage.StagePlayer;
import dev.fragment.rpg.stage.Takes;

import java.io.PrintWriter;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * A move of a fight as data, tick by tick, for design/render/reel6.py to film: what every body does, wears and is struck by, what flies,
 * lies on the ground and stands there, by the stage's own cues on the board (world/Board). No game in it. A line of JSON a film.
 *
 *   java ... dev.fragment.rpg.world.Reel out.jsonl form "Fire Hawk" [n]        an evolution, in its scene that shows most (or in its nth)
 *                                        folder forms [Mage] ["Fire Hawk" ...]  every evolution, or a class's, or those named: a file each
 *                                            trick "Goblin Lobber"           a creature of the lands, its trick's take
 *                                            move Mage "Lava Wave" [land] [Name+Name+Name]    a hero's move, on enemies of a land (or on these)
 *                                            move "Trork Chieftain" Earthsplitter [land]      an enemy's, on the band
 *                                            fight 7 [land] [Name+Name]      a whole fight by lot
 *                                            road 7 5 [Tank+Ranger+Mage+Healer]    (q1) the fifth fight of a simulated journey, whole, with the forms and cards its band has by then; or "Feastmaster": the one against him
 *                                            roads 1 20 [Tank+Ranger+Mage+Healer]  (q1) no film: every fight of the journeys 1 to 20 in a line each, with how it ended and what the band had
 *                                            victory 7 [land] [Name+Name] [n]    the end of a fight by lot, the n-th won, and what it gives, in the player's own eyes
 *                                            stands "Void Guardian+Void Spectre" [...]    (r2) no film: how these packs stand as their fight opens, a picture each
 *                                            scene "Trork Chieftain" enters+falls+won [company+company] [n]    a boss's moments, one after another
 */
public final class Reel {
    private static final Look LOOK = Look.load();
    private static final RulesData DATA = RulesData.defaults();
    private static final String[][] THERE = {{"Trork Warrior", "Wolf", "Trork Sentry", "Root Spirit"}, {"Goblin Scrapper", "Goblin Miner", "Goblin Lobber"}, {"Void Crawler", "Voidtaken Goblin", "Void Eye"}};

    private final List<Map<String, Object>> frames = new ArrayList<>();
    /** What was struck, said and hurt a moment ago; and since when each body plays the clip it plays. */
    private final List<Object[]> numbers = new ArrayList<>();
    /** What is heard with it, as the fight's own sheet writes it (world/SoundSheet), by the clock the frames have in ms: reel6.py film --sound lays it under the pictures. */
    private final List<Map<String, Object>> sounds = new ArrayList<>();
    private SoundSheet sheet;
    private Board board;

    public static void main(String[] a) throws Exception {
        List<String> args = Arrays.asList(a);
        if (args.get(1).equals("forms")) {                              // every evolution (or those named), a film each into the folder: one start of the machine for all of them
            List<String> of = args.subList(2, args.size());
            for (Growth.Form f : Rehearsal.forms(RulesData.defaults())) {
                if (of.isEmpty() || of.contains(f.id) || of.contains(f.cls)) main(new String[]{args.get(0) + "/" + f.id.replace(' ', '_') + ".jsonl", "form", f.id});
            }
            return;
        }
        Reel r = new Reel();
        String title = String.join(" ", args.subList(1, args.size()));
        switch (args.get(1)) {
            case "form" -> r.form(args.get(2), args.size() > 3 ? Integer.parseInt(args.get(3)) : 0);
            case "trick" -> r.trick(args.get(2));
            case "move" -> r.move(args.get(2), args.get(3), args.size() > 4 ? Integer.parseInt(args.get(4)) : 0, args.size() > 5 ? List.of(args.get(5).split("\\+")) : null);
            case "roads" -> {
                roads(args.get(0), Long.parseLong(args.get(2)), Long.parseLong(args.get(3)), args.size() > 4 ? args.get(4) : "coop");
                return;
            }
            case "road" -> r.road(Long.parseLong(args.get(2)), args.get(3), args.size() > 4 ? args.get(4) : "coop");
            case "fight" -> r.fight(Long.parseLong(args.get(2)), args.size() > 3 ? Integer.parseInt(args.get(3)) : 1, args.size() > 4 ? List.of(args.get(4).split("\\+")) : null);
            case "victory" -> r.victory(Long.parseLong(args.get(2)), args.size() > 3 ? Integer.parseInt(args.get(3)) : 1, args.size() > 4 && !args.get(4).equals("-") ? List.of(args.get(4).split("\\+")) : null, args.size() > 5 ? Integer.parseInt(args.get(5)) : 0);
            case "stands" -> r.stands(args.subList(2, args.size()));
            case "scene" -> r.scene(args.get(2), List.of(args.get(3).split("\\+")), args.size() > 4 && !args.get(4).equals("-") ? List.of(args.get(4).split("\\+")) : List.of(), args.size() > 5 ? Integer.parseInt(args.get(5)) : 0);
            default -> throw new IllegalArgumentException("form, trick, move, fight, victory or scene");
        }
        Map<String, Object> row = new LinkedHashMap<>();
        row.put("title", title);
        row.put("tick", Board.TICK * EVERY);
        row.put("sounds", r.sounds);
        row.put("frames", r.frames);
        try (PrintWriter w = new PrintWriter(args.get(0), "UTF-8")) {
            w.println(new Gson().toJson(row));
        }
        System.out.println(title + ": " + r.frames.size() + " frames, " + r.frames.size() * EVERY * Board.TICK / 1000.0 + " s");
    }

    // ---- (q1) the fights of a journey, with a band that has grown

    /** Of so many of the board's steps one is kept (-Dreel.every=4: a whole fight in five pictures a second). */
    private static final int EVERY = Integer.getInteger("reel.every", 1);

    /** Every fight of a journey, played by the simulator's player; told: each before it is played. False: enough. */
    interface Met {
        boolean fights(dev.fragment.rpg.rules.Journey j, int nth);
    }

    static void travel(Rules k, long seed, String band, Met met) {
        dev.fragment.rpg.rules.sim.SimTraveller t = new dev.fragment.rpg.rules.sim.SimTraveller(k, DATA);
        dev.fragment.rpg.rules.Journey j = dev.fragment.rpg.rules.sim.JourneySim.journey(k, DATA, band, new Rng(seed), null);
        int nth = 0;
        while (j.step() != dev.fragment.rpg.rules.Journey.Step.OVER) {
            if (j.step() == dev.fragment.rpg.rules.Journey.Step.FIGHT) {
                if (!met.fights(j, ++nth)) return;
                if (j.step() != dev.fragment.rpg.rules.Journey.Step.FIGHT) continue;          // it was played there
            }
            j = t.step(j);
        }
    }

    /** What a hero has grown: the forms of its spells and how many cards. */
    private static String grown(Unit u) {
        dev.fragment.rpg.rules.growth.Grown g = u.grown;
        return u.name + (g == null || g.taken == null ? "" : " " + g.taken.forms.values() + " " + g.taken.cards.size() + " cards");
    }

    private static List<String> names(List<Unit> of) {
        return of.stream().map(u -> u.name).toList();
    }

    private static void roads(String out, long from, long to, String band) throws java.io.IOException {
        try (PrintWriter w = new PrintWriter(out, "UTF-8")) {
            for (long s = from; s <= to; s++) {
                long seed = s;
                Rules k = Rules.play();
                k.lay("foes");
                travel(k, s, band, (j, nth) -> {
                    dev.fragment.rpg.rules.Journey.Meeting m = j.meeting();
                    String had = String.join("; ", j.party().stream().map(Reel::grown).toList()), foes = names(m.foes()).toString();
                    int land = j.where().land();
                    Fight f = j.fight(null);
                    f.play(new SimPlayer(k, DATA));
                    Fight.Result r = f.result;
                    j.fought(f);
                    w.println(seed + " " + nth + " land " + land + " " + m.kind() + " " + (r.win ? "won" : "LOST") + " in " + r.rounds + " rounds, " + r.downs + " downs; " + foes + " | " + had);
                    return true;
                });
            }
        }
    }

    /** One fight of a journey, whole. */
    private void road(long seed, String which, String band) {
        Rules k = Rules.play();
        k.lay("foes");
        boolean[] done = {false};
        travel(k, seed, band, (j, nth) -> {
            boolean it = Character.isDigit(which.charAt(0)) ? nth == Integer.parseInt(which) : names(j.meeting().foes()).contains(which);
            if (!it) return true;
            StagePlayer.Options opt = new StagePlayer.Options();
            opt.walks = true;
            opt.won = nth - 1;
            StagePlayer stage = new StagePlayer(k, Actions.defaults(), opt);
            Fight f = j.fight(stage);
            stage.watch(f.party, f.foes);
            board = new Board(LOOK, f.party, f.foes, false);
            SimPlayer sim = new SimPlayer(k, DATA);
            int[] n = {0};
            while (true) {
                Unit u = f.advance();
                Segment seg = stage.take();
                board.begin(seg);
                watch(seg);
                long t0 = board.now;
                board.to(seg.length, b -> {
                    if (n[0]++ % EVERY != 0) return;
                    Beat act = null;
                    for (Beat x : seg.beats) if (x.start <= b.now - t0 && x.unit != null && x.move != null) act = x;
                    Map<String, Object> o = frame("");
                    if (act != null) o.put("act", act.unit.name + ": " + act.move);
                    frames.add(o);
                });
                if (u == null) break;
                Plays.answer(f, sim, u);
            }
            done[0] = true;
            return false;
        });
        if (!done[0]) throw new IllegalArgumentException("journey " + seed + " has no fight " + which);
    }

    // ---- the four kinds

    private void form(String id, int nth) {
        Growth.Form form = Rehearsal.forms(RulesData.defaults()).stream().filter(f -> f.id.equals(id)).findFirst().orElseThrow(() -> new IllegalArgumentException("no form " + id));
        Scenes.One best = null;
        int most = -1;
        for (Scenes.One o : Scenes.all()) {
            if (o.forms().size() != 1 || !o.cards().isEmpty() || !o.forms().iterator().next().equals(id)) continue;
            if (nth > 0) {
                if (--nth > 0) continue;
                best = o;
                break;
            }
            int[] n = {0, 0};
            EvolvedTest.play(o, null, f -> n[1] = f.party.size() + f.foes.size(), (step, seg) -> {
                if (step.startsWith("cast ") && step.endsWith(" " + form.base)) n[0] += 100;
                for (Cue c : seg.cues) if (c.kind == Cue.Kind.SHOT || c.kind == Cue.Kind.GUEST || c.kind == Cue.Kind.WORN || c.kind == Cue.Kind.GROUND || c.kind == Cue.Kind.MOTE) n[0]++;
            });
            if (n[0] >= 100 && n[0] % 100 + 4 * n[1] > most) {
                most = n[0] % 100 + 4 * n[1];
                best = o;
            }
        }
        if (best == null) throw new IllegalArgumentException(id + " has no scene");
        EvolvedTest.play(best, null, f -> board = new Board(LOOK, f.party, f.foes, false), (step, seg) -> {
            board.begin(seg);
            watch(seg);
            board.to(seg.length + (step.equals("end") ? 800 : 0), b -> frames.add(frame(step)));
        });
    }

    private void trick(String name) {
        Rules k = Rules.play();
        k.lay("foes");
        for (Takes.Take t : Takes.load(Takes.FOES).all()) {
            if (!t.form().equals(name) && !t.of().equals(name)) continue;
            List<Unit> party = Battle.castOf(k, DATA, t, false), foes = Battle.castOf(k, DATA, t, true);
            board = new Board(LOOK, party, foes.subList(0, foes.size() - t.later()), false);
            for (Segment seg : t.segments(party, foes, false)) {
                board.begin(seg);
                watch(seg);
                board.to(seg.length, b -> frames.add(frame(t.form())));
            }
            return;
        }
        throw new IllegalArgumentException("no take of " + name);
    }

    private static dev.fragment.rpg.rules.Stage stage(Rules k, int land, dev.fragment.rpg.rules.Stage.Kind kind) {
        dev.fragment.rpg.rules.Stage out = null;
        for (dev.fragment.rpg.rules.Stage s : Run.plan(k)) if (s.act == land && (s.kind == kind || out == null)) out = s;
        return out;
    }

    private static Fight set(Rules k, StagePlayer stage, long seed, int land, List<String> foes, String ranger, int level) {
        dev.fragment.rpg.rules.Stage st = stage(k, land, foes.stream().anyMatch(n -> DATA.enemy(n).role == dev.fragment.rpg.rules.UnitDef.Role.BOSS) ? dev.fragment.rpg.rules.Stage.Kind.BOSS
                : foes.stream().anyMatch(n -> DATA.enemy(n).role == dev.fragment.rpg.rules.UnitDef.Role.MINI) ? dev.fragment.rpg.rules.Stage.Kind.MINI : dev.fragment.rpg.rules.Stage.Kind.NORMAL);
        List<Unit> mine = new ArrayList<>();
        for (String c : new String[]{"Tank", "Warrior", ranger, "Healer"}) {
            Unit u = Unit.hero(k, DATA.hero(c), level > 0 ? level : level < 0 ? st.level : Math.max(8, st.level));      // (below 0: as strong as the land finds them, so that whoever strikes lives to do it)
            u.mana = u.maxMana;
            u.sigc = 100;
            mine.add(u);
        }
        return new Fight(k, DATA, mine, Foes.stand(k, DATA, foes, st, 4), new Rng(seed), new Supplies(2), stage);
    }

    private void move(String unit, String move, int land, List<String> named) {
        Rules k = Rules.play();
        k.lay("foes");
        boolean hero = List.of("Tank", "Warrior", "Mage", "Healer", "Ranger", "Skald").contains(unit);
        List<String> foes = new ArrayList<>();
        if (hero) foes.addAll(named != null ? named : List.of(THERE[Math.max(1, land) - 1]));
        else {
            foes.add(unit);
            if (named != null) foes.addAll(named);
            else for (String n : THERE[Math.max(1, land) - 1]) if (!n.equals(unit) && foes.size() < 3) foes.add(n);
        }
        int level = hero ? 0 : -1;                      // the first at which he has it: a spell is let go for a later one
        for (int l = 1; hero && level == 0 && l <= 12; l++) {
            Unit u = Unit.hero(k, DATA.hero(unit), l);
            if (u.sig != null && u.sig.name.equals(move) || u.kit.stream().anyMatch(x -> x.name.equals(move))) level = l;
        }
        for (long seed = 1; seed < 400; seed++) {
            StagePlayer stage = new StagePlayer(k, Actions.defaults(), null);
            Fight f = set(k, stage, seed, Math.max(1, land), foes, unit.equals("Ranger") || unit.equals("Skald") ? unit : "Mage", level);
            stage.watch(f.party, f.foes);
            Board b = new Board(LOOK, f.party, f.foes, false);
            SimPlayer sim = new SimPlayer(k, DATA);
            Player p = asked(sim, unit, move);
            for (int turn = 0; turn < 60; turn++) {
                Unit u = f.advance();
                Segment seg = stage.take();
                Beat act = null;
                for (Beat x : seg.beats) if (act == null && x.action && x.unit != null && x.unit.name.equals(unit) && move.equals(x.move) && (hero || struck(seg, x))) act = x;
                if (act != null) {
                    board = b;
                    b.begin(seg);
                    watch(seg);
                    Beat on = act;
                    long t0 = b.now;
                    b.to(Math.min(seg.length, act.end() + 700), x -> {
                        long at = x.now - t0;
                        if (at >= on.start - 350 && at <= on.end() + 700) frames.add(frame(unit + ": " + move));
                    });
                    return;
                }
                b.begin(seg);
                b.to(seg.length, null);
                if (u == null) break;
                Plays.answer(f, p, u);
            }
        }
        throw new IllegalArgumentException(unit + " never did " + move + " in 400 fights");
    }

    private static boolean struck(Segment seg, Beat b) {
        for (Cue c : seg.cues) if (c.at >= b.start && c.at <= b.end() && c.kind == Cue.Kind.NUMBER && (c.what.equals("damage") || c.what.equals("crit"))) return true;
        return seg.cues.stream().noneMatch(c -> c.at >= b.start && c.at <= b.end() && c.kind == Cue.Kind.NUMBER && c.what.equals("miss"));
    }

    private void fight(long seed, int land, List<String> named) {
        Rules k = Rules.play();
        k.lay("foes");
        StagePlayer stage = new StagePlayer(k, Actions.defaults(), null);
        Fight f = set(k, stage, seed, land, named != null ? named : List.of(THERE[land - 1]).subList(0, 3), "Mage", 0);
        stage.watch(f.party, f.foes);
        board = new Board(LOOK, f.party, f.foes, false);
        SimPlayer sim = new SimPlayer(k, DATA);
        while (true) {
            Unit u = f.advance();
            Segment seg = stage.take();
            board.begin(seg);
            watch(seg);
            board.to(seg.length, b -> frames.add(frame("")));
            if (u == null) return;
            Plays.answer(f, sim, u);
        }
    }

    /** The last blow of a fight, its victory, and what it gives. */
    private void victory(long seed, int land, List<String> named, int nth) {
        Rules k = Rules.play();
        k.lay("foes");
        StagePlayer.Options opt = new StagePlayer.Options();
        opt.won = nth;
        opt.walks = true;                                       // (as on the road: he is his own again as the scene ends)
        for (long s = seed; s < seed + 60; s++) {
            StagePlayer stage = new StagePlayer(k, Actions.defaults(), opt);
            Fight f = set(k, stage, s, land, named != null ? named : List.of(THERE[land - 1]).subList(0, 3), "Mage", 0);
            stage.watch(f.party, f.foes);
            board = new Board(LOOK, f.party, f.foes, false);
            SimPlayer sim = new SimPlayer(k, DATA);
            List<Map<String, Object>> last = new ArrayList<>();
            while (true) {
                Unit u = f.advance();
                Segment seg = stage.take();
                board.begin(seg);
                watch(seg);
                last.clear();
                if (u == null && System.getProperty("say") != null) {
                    System.out.println(seg.length + " " + seg.beats);
                    for (Cue c : seg.cues.subList(Math.max(0, seg.cues.size() - 14), seg.cues.size())) System.out.println(c);
                }
                board.to(seg.length, b -> last.add(frame("")));
                if (u == null) break;
                Plays.answer(f, sim, u);
            }
            if (!f.result.win || Dice.living(f.party).size() < 4) continue;
            int from = Math.max(0, last.size() - Integer.getInteger("reel.tail", 56));           // (JAVA_TOOL_OPTIONS=-Dreel.tail=220: a boss's fall with it)
            frames.addAll(last.subList(from, last.size()));
            spoils(stage, f, k);
            return;
        }
        throw new IllegalArgumentException("no such fight was won with all four standing");
    }

    /** He has his own eyes again and walks on: what they won bursts up where the last enemy lay, and flies to them. */
    private void spoils(StagePlayer stage, Fight f, Rules k) {
        Board b = board;
        Unit me = f.party.stream().filter(u -> u.name.equals("Tank")).findFirst().orElse(f.party.get(0));
        double[] at = stage.fell() == null ? new double[]{3.5, 0, 0} : new double[]{b.bodies.get(stage.fell()).f, b.bodies.get(stage.fell()).r, 0};
        List<dev.fragment.rpg.stage.Spoils.Bit> all = dev.fragment.rpg.stage.Spoils.of(9, 1, 1, 1, false, 4);
        long t0 = b.now;
        int ms = dev.fragment.rpg.stage.Spoils.length(all) + 300;
        b.to(b.now - 0, null);
        for (long t = 0; t < ms; t += Board.TICK) {
            b.now += Board.TICK;
            Map<String, Object> o = frame("");
            double walk = Math.max(0, t - 200) * 0.0016;                                     // he takes a few steps meanwhile
            double[] mine = b.feet(me);
            o.put("eye", new double[]{mine[0] + 0.1 + walk, mine[1], 1.66});
            o.put("at", new double[]{mine[0] + 6 + walk, mine[1] * 0.4 + at[1] * 0.6, 1.0});
            o.put("fov", 62.0);
            @SuppressWarnings("unchecked") List<Object> things = (List<Object>) o.get("things"), bodies = (List<Object>) o.get("bodies");
            bodies.removeIf(x -> ((Map<?, ?>) x).get("name").equals(me.name));
            int i = 0;
            for (dev.fragment.rpg.stage.Spoils.Bit bit : all) {
                Unit to = f.party.get(bit.to());
                double[] c = to == me ? new double[]{mine[0] + walk, mine[1]} : b.feet(to), p = bit.at(t, new double[]{at[0], 0.25, at[1]}, new double[]{c[0], 1.05, c[1]});
                i++;
                if (p == null || bit.over(t)) continue;
                Map<String, Object> x = new LinkedHashMap<>();
                x.put("model", "Rpg_Moment_" + bit.piece());
                x.put("clip", bit.landed(t) ? "Off" : "Loop");
                x.put("ms", bit.landed(t) ? t - bit.lands() : t);
                x.put("at", new double[]{p[0], p[2], p[1]});
                x.put("size", 1.0);
                x.put("yaw", i * 40.0);
                things.add(x);
            }
            frames.add(o);
        }
    }

    /** (r2) How packs stand as their fight opens, seen as the fight sees them: a picture each. */
    private void stands(List<String> packs) {
        for (String p : packs) {
            Rules k = Rules.play();
            k.lay("foes");
            Fight f = set(k, new StagePlayer(k, Actions.defaults(), null), 1, 1, List.of(p.split("\\+")), "Mage", 0);
            board = new Board(LOOK, f.party, f.foes, false);
            Map<String, Object> o = frame(p);
            o.put("back", board.shot.back());
            frames.add(o);
        }
    }

    /** A boss's moments, each as the stage tells it, before the whole band. */
    private void scene(String boss, List<String> which, List<String> company, int nth) {
        Rules k = Rules.play();
        k.lay("foes");
        List<String> names = new ArrayList<>(List.of(boss));
        names.addAll(company);
        dev.fragment.rpg.rules.Stage st = stage(k, 1, dev.fragment.rpg.rules.Stage.Kind.BOSS);
        List<Unit> mine = new ArrayList<>();
        for (String c : List.of("Tank", "Warrior", "Mage", "Healer")) mine.add(Unit.hero(k, DATA.hero(c), 9));
        Map<Integer, Unit.Affix> words = new java.util.HashMap<>();             // ("Swift Trork Warrior": an elite)
        for (int i = 0; i < names.size(); i++) for (Unit.Affix a : Unit.Affix.values()) {
            if (!names.get(i).toLowerCase(java.util.Locale.ROOT).startsWith(a.word + " ")) continue;
            words.put(i, a);
            names.set(i, names.get(i).substring(a.word.length() + 1));
        }
        List<Unit> foes = Foes.stand(k, DATA, names, st, 4);
        words.forEach((i, a) -> foes.get(i).affix = a);
        StagePlayer.Options opt = new StagePlayer.Options();
        opt.won = nth;
        StagePlayer stage = new StagePlayer(k, Actions.defaults(), opt);
        stage.watch(mine, foes);
        board = new Board(LOOK, mine, foes, false);
        for (Segment seg : stage.reel(which)) {
            board.begin(seg);
            watch(seg);
            board.to(seg.length, b -> frames.add(frame("")));
        }
    }

    /** The simulator's player, but whoever is asked for a move does it whenever he can. */
    private static Player asked(SimPlayer sim, String unit, String move) {
        return (Player) Proxy.newProxyInstance(Player.class.getClassLoader(), new Class<?>[]{Player.class}, (p, m, args) -> {
            boolean quick = m.getName().equals("quickMove");                   // (a Rally does not use up his turn: it is asked for before the order)
            if ((m.getName().equals("order") || quick) && ((Unit) args[1]).name.equals(unit)) {
                Unit u = (Unit) args[1];
                Fight f = (Fight) args[0];
                if (move.equals("Guard") && !quick) return Order.guard();
                List<Skill> all = new ArrayList<>(u.kit);
                if (u.sig != null) all.add(u.sig);
                for (Skill s : all) {
                    if (!s.name.equals(move) || s != u.sig && s.cost > u.mana) continue;
                    if (s == u.sig) u.sigc = 100;
                    if (s.kind == Skill.Kind.REVIVE && Dice.living(f.party).size() == f.party.size()) break;
                    boolean friend = s.kind != Skill.Kind.ATTACK;
                    List<Unit> pool = Dice.living(friend ? f.party : f.foes);
                    if (!friend && !s.arrow && !s.magic) pool = pool.stream().filter(x -> x.rank == dev.fragment.rpg.rules.UnitDef.Rank.FRONT).toList();
                    if (pool.isEmpty()) pool = Dice.living(f.foes);
                    boolean one = s.target == Skill.Target.ONE || s.target == Skill.Target.ALLY || s.target == Skill.Target.ENEMY;       // any other takes no target
                    Order o = Order.skill(s, one ? pool.get(friend ? 0 : pool.size() / 2) : null);
                    if (quick == f.quicks().stream().anyMatch(q -> q.skill == s)) return o;
                }
            }
            try {
                return m.invoke(sim, args);
            } catch (InvocationTargetException e) {
                throw e.getCause();
            }
        });
    }

    // ---- a picture's data

    private void watch(Segment seg) {
        long t0 = board.now;
        for (Cue c : seg.cues) if (c.kind == Cue.Kind.NUMBER) numbers.add(new Object[]{t0 + c.at, c});
        if (sheet == null) sheet = new SoundSheet(LOOK.book(), SoundTest.ask(board.bodies.keySet().stream().filter(u -> u.side != Unit.ENEMIES).toList()));
        for (SoundSheet.Note n : sheet.write(seg)) {
            Map<String, Object> o = new LinkedHashMap<>();
            o.put("at", t0 + n.at());
            o.put("event", n.part().event());
            o.put("volume", n.part().volume());
            o.put("pitch", n.part().pitch());
            o.put("why", n.why());
            sounds.add(o);
        }
    }

    private Map<String, Object> frame(String step) {
        Board b = board;
        Map<String, Object> f = FormSheetTest.frame(b, step);
        f.put("ms", b.now);
        List<Map<String, Object>> bodies = new ArrayList<>();
        @SuppressWarnings("unchecked") List<Object> had = (List<Object>) f.get("bodies");
        int i = 0;
        for (Board.Body x : b.bodies.values()) {
            boolean enemy = x.unit.side == Unit.ENEMIES;
            if (x.gone || enemy && x.down && b.now > x.lies) continue;
            @SuppressWarnings("unchecked") Map<String, Object> o = (Map<String, Object>) had.get(i++);
            o.put("clip", x.clip);
            o.put("since", b.now - x.clipAt);
            o.put("size", x.grown);
            if (x.asleep) o.put("asleep", true);
            bodies.add(o);
        }
        f.put("bodies", bodies);
        List<Object> hits = new ArrayList<>();
        for (Board.Landed l : b.landed) {
            Board.Body x = b.bodies.get(l.on());
            if (x == null || b.now - l.at() > 2600) continue;
            Prop.Def def = Prop.def(l.look());
            boolean ground = def != null && def.ground() && def.round() <= 0;
            Stage.Size box = x.place.size();
            Stage.HitPlace p = Stage.hit(box, x.unit.side == Unit.ENEMIES, false, new double[]{x.f, x.r}, new double[]{b.eye[0], b.eye[1], b.eye[2] - x.u}, new Stage.Picture(box.tall(), 0, 0, 0), LOOK.hit());
            Map<String, Object> o = new LinkedHashMap<>();
            o.put("look", def == null ? l.look() : def.from(x.unit.side != Unit.ENEMIES).id());
            o.put("ground", ground);
            o.put("what", l.what());
            o.put("element", l.element());
            o.put("ms", b.now - l.at());
            o.put("at", ground ? l.where() != null ? l.where() : new double[]{x.f, x.r, x.u} : new double[]{p.f(), p.r(), x.u + p.up()});
            o.put("feet", new double[]{x.f, x.r, x.u});
            o.put("box", new double[]{box.nose(), box.tail(), box.halfWide(), box.tall()});
            o.put("foe", x.unit.side == Unit.ENEMIES);
            o.put("yaw", ground ? 0.0 : Math.toDegrees(Math.atan2(p.toF(), p.toR())));
            o.put("scale", ground ? l.size() : Stage.scale(box, false, 1.76, LOOK.hit()));
            FormSheetTest.round(o, l.look(), box, x.unit.side == Unit.ENEMIES, new double[]{x.f, x.r, x.u}, b.eye);
            hits.add(o);
        }
        f.put("hits", hits);
        List<Object> said = new ArrayList<>();
        for (Object[] n : numbers) {
            long since = b.now - (long) n[0];
            Cue c = (Cue) n[1];
            if (since < 0 || since > 1000 || (long) n[0] <= b.cleaned || c.unit == null || b.feet(c.unit) == null) continue;
            Map<String, Object> o = new LinkedHashMap<>();
            double[] at = b.feet(c.unit);
            o.put("what", c.what);
            o.put("to", Double.isNaN(c.to) ? null : c.to);
            o.put("text", c.text);
            o.put("since", since);
            o.put("at", new double[]{at[0], at[1], at[2] + b.box(c.unit).tall()});
            o.put("foe", c.unit.side == Unit.ENEMIES);
            said.add(o);
        }
        f.put("numbers", said);
        if (b.looks) f.put("about", b.about == null ? "the band" : b.about.name);
        return f;
    }
}
