package dev.fragment.rpg.rules.sim;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Plays;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.StagePlayer;
import dev.fragment.rpg.stage.Story;
import dev.fragment.rpg.stage.Voice;

import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/**
 * A whole run of the rules as it would be heard: the simulated player plays it, the stage times it, and {@link Voice}
 * speaks over it, with six seconds of thinking an order. What tools/story_rpg.py run prints, and what VoiceTest measures.
 */
public final class VoiceRun {
    /** One line as it was said: the clock in ms, the stage, the round (0: on the road), the line; its place in the fight's segment. */
    public record Heard(long clock, int stage, int round, Voice.Kind kind, String by, String text, int ms, Segment over, int at) { }

    /** What a run was: its lines, its fights, how long it took on the clock. */
    public record Whole(List<Heard> lines, int fights, long clock, boolean won, int cleared) { }

    private static final int THINKS = 6000, ANSWERS = 2500, ROAD = 7000, LOOKS = 24000;

    private VoiceRun() { }

    /** Both listeners hear every event, in the same words. */
    static FightLog both(FightLog a, FightLog b) {
        return (FightLog) Proxy.newProxyInstance(VoiceRun.class.getClassLoader(), new Class<?>[]{FightLog.class}, (p, m, args) -> {
            m.invoke(a, args);
            m.invoke(b, args);
            return null;
        });
    }

    public static Whole play(String kind, List<String> who, Voice.Memory memory, long seed, Consumer<String> out) {
        Rules k = Rules.play();
        RulesData data = RulesData.defaults();
        List<UnitDef> heroes = Parties.heroes(data, kind), allies = Parties.allies(data, kind);
        Run run = new Run(k, data, heroes, allies, new Rng(seed), 2);
        SimPlayer player = new SimPlayer(k, data);
        Voice voice = new Voice(Story.defaults(), memory, seed);
        List<Heard> heard = new ArrayList<>();
        Actions actions = Actions.defaults();
        long clock = 0;
        int fights = 0;
        voice.band(run.party, who);
        LAID.clear();
        clock = says(heard, out, voice.begins(run, false, clock), 0, clock, LOOKS);
        while (!run.over()) {
            Run.Door[] two = run.doors();
            run.settle(player);
            Run.Door door = two == null ? Run.Door.PLAIN : player.door(run, two[0], two[1]);
            Stage st = run.stage();
            int had = run.dice();
            StagePlayer stage = new StagePlayer(k, actions, null);
            Fight f = run.enter(door, both(stage, voice));
            stage.watch(f.party, f.foes);
            voice.band(f.party, who);
            LAID.clear();
            voice.opens(st.kind, st.stage, had, spent(f, run, door), null, door == Run.Door.ELITE, f.foes, clock);
            if (out != null) out.accept(String.format("%n%s  stage %d%s: %s%s", time(clock), st.stage, st.kind == Stage.Kind.NORMAL ? "" : ", " + st.kind.word,
                    String.join(", ", f.foes.stream().map(u -> (u.affix != null ? u.affix.name().toLowerCase() + " " : "") + u.name).toList()), f.ambush ? " (an ambush)" : ""));
            clock += 1500;
            fights++;
            int round = 1;
            while (true) {
                Unit u = f.advance();
                Segment seg = voice.speak(stage.take(), clock);
                for (Cue c : seg.cues) {
                    if (c.kind == Cue.Kind.PANEL && c.what.equals("strip") && c.text.startsWith("round")) round = (int) c.to;
                    if (c.kind != Cue.Kind.SAY) continue;
                    if (c.what.equals("hush")) continue;
                    Heard h = new Heard(clock + c.at, st.stage, round, c.what.equals("keeper") ? Voice.Kind.KEEPER : Voice.Kind.BARK, c.word, c.text, c.lasts, seg, c.at);
                    heard.add(h);
                    print(out, h, "");
                }
                clock += seg.length;
                if (u == null) break;
                clock += f.asks() == Fight.Ask.ORDER ? THINKS : ANSWERS;
                Plays.answer(f, player, u);
            }
            clock += 2600;
            run.done(f);
            voice.band(run.party, who);
            clock = road(voice, run, heard, out, clock, st.stage);
            while (run.evolution() != null) {
                run.settle(player);
                clock = road(voice, run, heard, out, clock, st.stage);
            }
            run.settle(player);
            if (run.resting()) {
                Run.Rest r = run.feast() ? Run.Rest.CAMP : player.rest(run);
                run.rest(r);
                voice.band(run.party, who);
                if (out != null) out.accept(time(clock) + "  " + (r == Run.Rest.CAMP ? "a camp" : r == Run.Rest.BREATHER ? "a breather" : "straight on"));
                clock = road(voice, run, heard, out, clock, st.stage);
                run.settle(player);
                player.drinks(run);
                run.walk();
                clock = road(voice, run, heard, out, clock, st.stage);
            }
        }
        return new Whole(heard, fights, clock, run.won(), run.cleared());
    }

    /** What his dice bought: the elites' words and an ambush, but the door's own elite. */
    private static List<String> spent(Fight f, Run run, Run.Door door) {
        List<String> out = new ArrayList<>();
        if (run.spent() == 0) return out;
        if (f.ambush) out.add("ambush");
        for (Unit u : f.foes) if (u.affix != null) out.add(u.affix.name().toLowerCase());
        return out;
    }

    private static long road(Voice voice, Run run, List<Heard> heard, Consumer<String> out, long clock, int stage) {
        return says(heard, out, voice.road(run, clock), stage, clock, ROAD);
    }

    /** What the road has laid and nobody has heard yet, as the game holds it: a line is heard when the clock reaches it, and a fight drops the rest. */
    private static final List<Voice.Said> LAID = new ArrayList<>();

    private static long says(List<Heard> heard, Consumer<String> out, List<Voice.Said> all, int stage, long clock, int chooses) {
        LAID.addAll(all);
        LAID.removeIf(s -> {
            if (s.at() > clock + chooses) return false;
            hear(heard, out, s, stage, 0);
            return true;
        });
        return clock + chooses;
    }

    private static void hear(List<Heard> heard, Consumer<String> out, Voice.Said s, int stage, int round) {
        Heard h = new Heard(s.at(), stage, round, s.kind(), s.by(), s.text(), s.ms(), null, 0);
        heard.add(h);
        print(out, h, s.trigger());
    }

    private static void print(Consumer<String> out, Heard h, String what) {
        if (out != null) out.accept(String.format("%s  %-3s %-9s %s", time(h.clock), h.round == 0 ? "" : "r" + h.round, h.by + ":", h.text));
    }

    private static String time(long ms) {
        return String.format("%3d:%02d", ms / 60000, ms / 1000 % 60);
    }

    /** seed=1 party=coop who=Nell,Hester,Quince,Linnet runs=1: runs by the same player, one after another; the last is printed. */
    public static void main(String[] argv) {
        long seed = 1;
        String party = "coop", mode = "all";
        List<String> who = null;
        int runs = 1;
        for (String a : argv) {
            if (a.startsWith("party=")) party = a.substring(6);
            else if (a.startsWith("who=")) who = List.of(a.substring(4).split(","));
            else if (a.startsWith("runs=")) runs = Integer.parseInt(a.substring(5));
            else if (a.startsWith("mode=")) mode = a.substring(5);
            else seed = Long.parseLong(a.startsWith("seed=") ? a.substring(5) : a);
        }
        if (who == null) who = people(party, seed);
        Voice.Memory m = new Voice.Memory();
        m.mode = Voice.Mode.of(mode);
        int lines = 0, keeper = 0, barks = 0, again = 0, fights = 0;
        long clock = 0;
        Map<String, Integer> times = new LinkedHashMap<>();
        for (int i = 0; i < runs; i++) {
            Whole w = play(party, who, m, seed + i, i == runs - 1 ? System.out::println : null);
            fights += w.fights;
            clock += w.clock;
            for (Heard h : w.lines) {
                lines++;
                if (h.kind == Voice.Kind.KEEPER) keeper++;
                else if (h.kind == Voice.Kind.BARK) barks++;
                if (times.merge(h.text, 1, Integer::sum) > 1 && h.kind != Voice.Kind.CARD) again++;
            }
        }
        System.out.printf("%n%d run%s, %d fights, %.0f minutes with six seconds a choice: %d lines (%d the keeper's, %d the band's), one every %.0f s; %d had been heard before%n",
                runs, runs == 1 ? "" : "s", fights, clock / 60000.0, lines, keeper, barks, clock / 1000.0 / Math.max(1, lines), again);
    }

    /** Whoever of the ten stands for each class of a party, by the seed. */
    static List<String> people(String party, long seed) {
        List<String> out = new ArrayList<>();
        for (UnitDef d : Parties.heroes(RulesData.defaults(), party)) {
            List<String> of = Story.defaults().heroes().stream().filter(h -> h.cls().equals(d.name)).map(Story.Hero::name).toList();
            out.add(of.isEmpty() ? null : of.get((int) (Math.abs(seed + out.size()) % of.size())));
        }
        return out;
    }
}
