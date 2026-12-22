package dev.fragment.rpg.rules.sim;

import dev.fragment.rpg.foot.Meeting;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Beat;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Plays;
import dev.fragment.rpg.stage.Saying;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.StagePlayer;
import dev.fragment.rpg.stage.Story;
import dev.fragment.rpg.stage.Voice;

import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Consumer;

/**
 * A whole run of the rules as it would be heard: the simulated player plays it, the stage times it, and {@link Voice} speaks over
 * it, with six seconds of thinking an order and its roads walked at a walking pace. What is written down is what the screen
 * shows ({@link Saying}, looked at every tick), so a line that is cut off is as short here as there. What tools/story_rpg.py run
 * prints, and what VoiceTest measures.
 */
public final class VoiceRun {
    /** One line as it showed: from when to when on the clock in ms, the stage, the round (0: on the road), and the line. */
    public record Heard(long from, long to, int stage, int round, Voice.Said said) { }

    /** What a run was: its lines, its fights, how long it took on the clock, and when a told blow was shown, wound up or landing. */
    public record Whole(List<Heard> lines, int fights, long clock, boolean won, List<long[]> told) { }

    private static final int THINKS = 6000, ANSWERS = 2500, ROAD = 7000, TICK = 50;

    private final Voice voice;
    private final List<String> who;
    private final Consumer<String> out;
    private final Saying saying = new Saying();
    private final List<Heard> heard = new ArrayList<>();
    private final List<long[]> told = new ArrayList<>();
    private final Rules k = Rules.play();
    private final RulesData data = RulesData.defaults();
    private final SimPlayer player = new SimPlayer(k, data);
    private final Actions actions = Actions.defaults();
    private long clock, since;
    private int stage, round, fights;
    private Voice.Said on;

    private VoiceRun(List<String> who, Voice.Memory memory, long seed, Consumer<String> out) {
        voice = new Voice(Story.defaults(), memory, seed);
        this.who = who;
        this.out = out;
    }

    /** Both listeners hear every event, in the same words. */
    static FightLog both(FightLog a, FightLog b) {
        return (FightLog) Proxy.newProxyInstance(VoiceRun.class.getClassLoader(), new Class<?>[]{FightLog.class}, (p, m, args) -> {
            m.invoke(a, args);
            m.invoke(b, args);
            return null;
        });
    }

    // ---- the clock and the screen

    private void pass(long ms) {
        for (long to = clock + ms; clock < to; ) {
            clock = Math.min(to, clock + TICK);
            Voice.Said s = saying.at(clock);
            if (s == on) continue;
            if (on != null) shown(clock);
            on = s;
            since = clock;
        }
    }

    private void shown(long to) {
        Heard h = new Heard(since, to, stage, round, on);
        heard.add(h);
        if (out == null) return;
        boolean cut = h.to - h.from < on.ms() - 2 * TICK;
        out.accept(String.format("%s  %-3s %-9s %s%s%s", time(h.from), h.round == 0 ? "" : "r" + h.round, on.by() + ":", on.text(), on.tag() == null ? "" : "   (" + on.tag() + ")", cut ? "  /" : ""));
    }

    private void say(List<Voice.Said> all) {
        saying.lay(all);
    }

    private void print(String s) {
        if (out != null) out.accept(s);
    }

    private static String time(long ms) {
        return String.format("%3d:%02d", ms / 60000, ms / 1000 % 60);
    }

    // ---- a fight

    /** The told blows of the enemies, as anybody who listens to the fight knows them. */
    private final class Blows implements FightLog {
        final Map<Unit, Set<String>> shown = new HashMap<>();
        final List<Object[]> lands = new ArrayList<>(), fresh = new ArrayList<>();

        @Override
        public void shows(Unit enemy, Intent intent) {
            if (!intent.told) return;
            shown.computeIfAbsent(enemy, e -> new HashSet<>()).add(intent.skill.name);
            fresh.add(new Object[]{enemy, intent.skill.name});
        }

        @Override
        public void action(Unit a, Skill s, Unit target) {
            if (shown.containsKey(a) && shown.get(a).remove(s.name)) lands.add(new Object[]{a, s.name});
        }
    }

    private void fight(Fight f, StagePlayer sp, Blows blows) {
        clock += 1500 - 1500 % TICK;
        fights++;
        round = 1;
        while (true) {
            Unit u = f.advance();
            Segment seg = sp.take();
            say(voice.speak(seg, clock));
            for (Object[] b : blows.lands) for (Beat x : seg.beats) if (x.unit == b[0] && b[1].equals(x.move)) told.add(new long[]{clock + x.start, clock + x.end()});
            for (Object[] b : blows.fresh) for (Cue c : seg.cues) if (c.kind == Cue.Kind.NUMBER && c.unit == b[0] && b[1].equals(c.word)) told.add(new long[]{clock + c.at, clock + c.at + 2000});
            blows.lands.clear();
            blows.fresh.clear();
            round = f.round() == 0 ? 1 : f.round();
            pass(seg.length);
            if (u == null) break;
            pass(f.asks() == Fight.Ask.ORDER ? THINKS : ANSWERS);
            Plays.answer(f, player, u);
        }
        pass(2600);
        round = 0;
    }

    private void title(Stage.Kind kind, List<Unit> foes, boolean ambush) {
        print(String.format("%n%s  stage %d%s: %s%s", time(clock), stage, kind == Stage.Kind.NORMAL ? "" : ", " + kind.word,
                String.join(", ", foes.stream().map(u -> (u.affix != null ? u.affix.name().toLowerCase() + " " : "") + u.name).toList()), ambush ? " (an ambush)" : ""));
    }

    // ---- the older run (/rpg run)

    /** kind: a party of Parties; who: a name of the story for each hero, or null. */
    public static Whole play(String kind, List<String> who, Voice.Memory memory, long seed, Consumer<String> out) {
        return new VoiceRun(who, memory, seed, out).run(kind, seed);
    }

    private Whole run(String kind, long seed) {
        Run run = new Run(k, data, Parties.heroes(data, kind), Parties.allies(data, kind), new Rng(seed), 2);
        voice.band(run.party, who);
        say(voice.begins(run, false, clock));
        pass(24000);
        while (!run.over()) {
            Run.Door[] two = run.doors();
            run.settle(player);
            Run.Door door = two == null ? Run.Door.PLAIN : player.door(run, two[0], two[1]);
            Stage st = run.stage();
            stage = st.stage;
            int had = run.dice();
            StagePlayer sp = new StagePlayer(k, actions, null);
            Blows blows = new Blows();
            Fight f = run.enter(door, both(both(sp, voice), blows));
            sp.watch(f.party, f.foes);
            voice.band(f.party, who);
            voice.opens(st.kind, st.stage, had, spent(f, run), null, door == Run.Door.ELITE, f.foes, clock);
            saying.cut(clock);
            title(st.kind, f.foes, f.ambush);
            fight(f, sp, blows);
            run.done(f);
            voice.band(run.party, who);
            road(run);
            while (run.evolution() != null) {
                run.settle(player);
                road(run);
            }
            run.settle(player);
            if (run.resting()) {
                Run.Rest r = run.feast() ? Run.Rest.CAMP : player.rest(run);
                run.rest(r);
                voice.band(run.party, who);
                print(time(clock) + "  " + (r == Run.Rest.CAMP ? "a camp" : r == Run.Rest.BREATHER ? "a breather" : "straight on"));
                road(run);
                run.settle(player);
                player.drinks(run);
                run.walk();
                road(run);
            }
        }
        pass(8000);
        return new Whole(heard, fights, clock, run.won(), told);
    }

    private void road(Run run) {
        say(voice.road(run, clock));
        pass(ROAD);
    }

    /** What his dice bought: the elites' words and an ambush, but the door's own elite. */
    private static List<String> spent(Fight f, Run run) {
        List<String> out = new ArrayList<>();
        if (run.spent() == 0) return out;
        if (f.ambush) out.add("ambush");
        for (Unit u : f.foes) if (u.affix != null) out.add(u.affix.name().toLowerCase());
        return out;
    }

    // ---- a journey on foot (/rpg journey)

    /** The seat the player walks as: he has no lines, and nobody of the story sits there. */
    public static Whole walk(String kind, List<String> who, Voice.Memory memory, long seed, Consumer<String> out) {
        return new VoiceRun(who, memory, seed, out).journey(kind, seed);
    }

    private static final Map<Integer, String> LANDS = Map.of(1, "forest", 2, "steppe", 3, "snow");

    private Whole journey(String kind, long seed) {
        Journey j = new Journey(k, data, Parties.heroes(data, kind), Parties.allies(data, kind), new Rng(seed), 2);
        SimTraveller hands = new SimTraveller(k, data);
        int mine = who.indexOf(null);
        voice.band(j.party(), who);
        voice.begins(j, false, clock);
        Meeting gate = new Meeting(voice, j.party(), mine, seed);
        print("the gate: " + gate.goal());
        gather(gate, j, mine);
        say(voice.step(j, clock));
        int nights = 0;
        while (j.step() != Journey.Step.OVER) {
            stage = j.where().passed() + 1;
            Journey.Step was = j.step();
            switch (was) {
                case WALK -> {
                    Journey.Ahead a = j.ahead();
                    print(time(clock) + "  ahead: " + a.name() + (a.foes().isEmpty() ? "" : ", " + a.look()));
                    for (int s = 0; s < 11; s++) {      // eleven seconds on foot, five blocks each
                        saw(gate.tick(clock, 14 + 5 * s, 0, true));
                        Voice.Said b = s % 3 == 2 && gate.over() ? voice.strolls(clock) : null;
                        if (b != null) saying.lay(b);
                        pass(1000);
                    }
                    hands.step(j);
                }
                case FIGHT -> battle(j, gate);
                case NIGHT -> {
                    if (nights != j.where().passed()) {
                        nights = j.where().passed();
                        print(time(clock) + "  the night");
                        pass(5000);
                        say(voice.fire(j.party(), clock));
                        pass(16000);
                    }
                    hands.told = t -> {
                        if (j.step() != Journey.Step.NIGHT) return;
                        for (Journey.Done d : j.night().done()) {
                            if (d.task() != Journey.Task.TALK || told2.contains(d)) continue;
                            told2.add(d);
                            print(time(clock) + "  " + who.get(d.seat()) + " and " + who.get(d.other()) + " talk");
                            say(voice.talk(j.party().get(d.seat()), j.party().get(d.other()), j.party(), clock));
                            pass(16000);
                        }
                        pass(2500);
                    };
                    hands.step(j);
                    hands.told = null;
                    told2.clear();
                }
                default -> {
                    pass(6000);
                    hands.step(j);
                }
            }
            voice.band(j.party(), who);
            gate.band(j.party());
            say(voice.step(j, clock));
        }
        pass(9000);
        return new Whole(heard, fights, clock, j.end().won(), told);
    }

    private final Set<Journey.Done> told2 = new HashSet<>();

    /** The player walks from one to the next at five blocks a second and listens to each, then out between the stones. */
    private void gather(Meeting gate, Journey j, int mine) {
        double on = -8, right = 0;
        for (int i = 0; i < j.party().size(); i++) {
            Meeting.Place p = gate.place(i);
            if (p == null) continue;
            while (Math.hypot(p.on() - on, p.right() - right) > 3) {
                double d = Math.hypot(p.on() - on, p.right() - right);
                on += (p.on() - on) / d * 0.25;
                right += (p.right() - right) / d * 0.25;
                saw(gate.tick(clock, on, right, true));
                pass(TICK);
            }
            for (int t = 0; t < 400 && gate.place(i) != null; t++) {
                saw(gate.tick(clock, on, right, true));
                pass(TICK);
            }
        }
        for (int t = 0; t < 260; t++) {
            if (t > 160) on += 0.25;
            saw(gate.tick(clock, on, right, true));
            pass(TICK);
        }
    }

    private void saw(List<Meeting.Act> all) {
        for (Meeting.Act a : all) {
            if (a.what() == Meeting.Do.CUT) saying.cut(clock);
            if (a.said() != null) saying.lay(a.said());
        }
    }

    private void battle(Journey j, Meeting gate) {
        Journey.Meeting m = j.meeting();
        Stage.Kind kind = m.kind() == Journey.Kind.MINI ? Stage.Kind.MINI : m.kind() == Journey.Kind.BOSS ? Stage.Kind.BOSS : Stage.Kind.NORMAL;
        StagePlayer sp = new StagePlayer(k, actions, null);
        Blows blows = new Blows();
        int had = j.purse().dice();
        Fight f = j.fight(both(both(sp, voice), blows));
        sp.watch(f.party, f.foes);
        voice.band(f.party, who);
        voice.opens(kind, stage, had, List.of(), LANDS.get(j.where().land()), m.kind() == Journey.Kind.ELITE, f.foes, clock);
        gate.cut(clock);
        saying.cut(clock);
        title(kind, f.foes, m.met().word.equals("caught"));
        fight(f, sp, blows);
        j.fought(f);
    }

    // ---- from the shell

    /** seed=1 party=coop who=Nell,Hester,-,Linnet runs=1 [run]: journeys by the same player, one after another; the last is printed. "run": the older run. */
    public static void main(String[] argv) {
        long seed = 1;
        String party = "coop", mode = "all";
        List<String> who = null;
        int runs = 1;
        boolean older = false;
        for (String a : argv) {
            if (a.startsWith("party=")) party = a.substring(6);
            else if (a.startsWith("who=")) who = named(a.substring(4).split(","));
            else if (a.startsWith("runs=")) runs = Integer.parseInt(a.substring(5));
            else if (a.startsWith("mode=")) mode = a.substring(5);
            else if (a.equals("run")) older = true;
            else seed = Long.parseLong(a.startsWith("seed=") ? a.substring(5) : a);
        }
        if (who == null) who = people(party, seed, !older);
        Voice.Memory m = new Voice.Memory();
        m.mode = Voice.Mode.of(mode);
        int lines = 0, keeper = 0, again = 0, fights = 0;
        long clock = 0;
        Map<String, Integer> times = new LinkedHashMap<>();
        for (int i = 0; i < runs; i++) {
            Consumer<String> out = i == runs - 1 ? System.out::println : null;
            Whole w = older ? play(party, who, m, seed + i, out) : walk(party, who, m, seed + i, out);
            fights += w.fights;
            clock += w.clock;
            if (runs > 1) System.out.printf("run %d: %s, %d fights, %d lines, %d of them his, one every %.0f s%n", i + 1, w.won ? "won" : "lost", w.fights, w.lines.size(),
                    w.lines.stream().filter(h -> h.said.unit() == null).count(), w.clock / 1000.0 / w.lines.size());
            for (Heard h : w.lines) {
                lines++;
                if (h.said.unit() == null) keeper++;
                if (times.merge(h.said.by() + h.said.text(), 1, Integer::sum) > 1) again++;
            }
        }
        System.out.printf("%n%d run%s, %d fights, %.0f minutes with six seconds a choice: %d lines (%d the keeper's, %d the band's), one every %.0f s; %d had been heard before%n",
                runs, runs == 1 ? "" : "s", fights, clock / 60000.0, lines, keeper, lines - keeper, clock / 1000.0 / Math.max(1, lines), again);
    }

    private static List<String> named(String[] all) {
        List<String> out = new ArrayList<>();
        for (String s : all) out.add(s.equals("-") ? null : s);
        return out;
    }

    /** Whoever of the ten stands for each class of a party, by the seed; on foot the player's own seat (the Mage's, else the first) has nobody. */
    static List<String> people(String party, long seed, boolean onFoot) {
        List<String> out = new ArrayList<>();
        int mine = 0;
        List<UnitDef> all = Parties.heroes(RulesData.defaults(), party);
        for (int i = 0; i < all.size(); i++) if (all.get(i).name.equals("Mage")) mine = i;
        for (UnitDef d : all) {
            List<String> of = Story.defaults().heroes().stream().filter(h -> h.cls().equals(d.name)).map(Story.Hero::name).toList();
            out.add(of.isEmpty() || onFoot && out.size() == mine ? null : of.get((int) (Math.abs(seed + out.size()) % of.size())));
        }
        return out;
    }
}
