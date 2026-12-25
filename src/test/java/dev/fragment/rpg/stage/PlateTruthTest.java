package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;

/**
 * (R5) The plates against the rules over whole runs. The game's promise is clarity: whenever the fight waits for the
 * player (an order, a flip), every plate must say what the rules say, and every loss of health must have been shown
 * with its number when it happened.
 *
 * <p>Whole runs of the set the game plays (Rules.before(): cards, elements, styles where the road offers them, the
 * bosses' keys), the four first classes together and each alone with three companions, and the Ranger's companies, by
 * the simulated player through the road and the stage player; and the same with the cards off. The test keeps its own
 * picture of every plate, built only from the cues the stage wrote, as the world's PlateCue and PanelCue apply them
 * (health, shield, each word of the tag, the shown move, the plate up or hidden, a member's mana and Signature). At
 * every ask it compares that picture with the rules, unit by unit, and counts what differs by kind:
 *
 * <ul>
 *   <li>{@code hp}, {@code shield}: the bar against the unit's health and shield (the shield as the plate rounds it);
 *   <li>{@code word:<w>}: each word of the tag (burn, chill, buffet, stagger, guard, cover, taunt, rally, numb,
 *       dazzled, marked, quarry, cowers, goaded; with the bosses' keys an Omen's words, the Bloat, bloodrage,
 *       chanting), on when the rules have it, off when they do not;
 *   <li>{@code intent}: an enemy's shown move and its target must be one of the moves the rules have it showing;
 *   <li>{@code plate-up}, {@code fallen-words}: a unit the rules have down still standing on screen, or still wearing
 *       its words; {@code plate-hidden}: a standing unit whose plate is away;
 *   <li>{@code mana}, {@code signature}: a member's, at an order ask (a flip is asked inside a move whose cost shows
 *       when it is built, as BarTest has it);
 *   <li>{@code hp-silent}: a bar that fell with no number on that unit at that moment (counted where it happens);
 *       {@code hp-past-number}: a bar that fell further than the numbers shown on it at that moment (a loss told late
 *       inside another blow's fall);
 *       {@code hp-jump}: a bar that moved from a number it was not showing.
 * </ul>
 *
 * The stage's safety net (StagePlayer.nets: a plate sync it writes at an ask for a unit whose told state still differs
 * from the rules) must write nothing in these runs: it is proof, not a crutch.
 */
class PlateTruthTest {
    static final RulesData D = RulesData.defaults();
    static final Actions A = Actions.defaults();
    static final List<String> PARTIES = List.of("coop", "solo", "Tank/Bear+Wolf+Owl", "Warrior/Bear+Wolf+Owl", "Mage/Bear+Wolf+Owl",
            "Healer/Bear+Wolf+Owl", "Tank+Warrior/Bear+Owl", "Warrior+Mage+Healer/Bear",
            "Ranger/Bear+Wolf+Owl", "Ranger/Wolf+Wolf+Owl", "Tank+Warrior+Ranger+Healer");
    static final int SEEDS = 6;

    /** What one plate shows, from the cues alone. */
    static final class Pic {
        int hp, mana, sig;
        double shield;
        final Set<String> words = new TreeSet<>();
        String intent;
        boolean plate;
    }

    /** What differed, by kind, with the first few cases of each for the reader. */
    static final class Tally {
        final Map<String, Integer> kinds = new TreeMap<>();
        final Map<String, List<String>> cases = new LinkedHashMap<>();
        int asks, flips, nets;

        Segment seg;

        void add(String kind, String where) {
            if (kind.equals(System.getProperty("plates.dump")) && !kinds.containsKey(kind) && seg != null) {
                System.out.println("DUMP " + kind + ": " + where);
                for (Beat b : seg.beats) System.out.println("  beat " + b);
                for (Cue c : seg.cues) System.out.println("  " + c + (c.word != null ? " '" + c.word + "'" : ""));
            }
            kinds.merge(kind, 1, Integer::sum);
            List<String> c = cases.computeIfAbsent(kind, x -> new ArrayList<>());
            if (c.size() < 3) c.add(where);
        }

        int total() {
            int n = 0;
            for (int v : kinds.values()) n += v;
            return n;
        }

        String report(String what) {
            StringBuilder b = new StringBuilder("PlateTruthTest: " + what + ": " + asks + " asks (" + flips + " flips), "
                    + total() + " disagreements, " + nets + " net syncs\n");
            for (Map.Entry<String, Integer> e : kinds.entrySet()) {
                b.append("  ").append(e.getKey()).append(": ").append(e.getValue()).append('\n');
                for (String c : cases.get(e.getKey())) b.append("      e.g. ").append(c).append('\n');
            }
            return b.toString();
        }
    }

    static Tally runs(Rules k, List<String> parties, int seeds) {
        return runs(k, parties, seeds, null, null);
    }

    /** wrap: the listener the fight is given around the stage player (null: the stage player itself); segs: each segment taken. */
    static Tally runs(Rules k, List<String> parties, int seeds, java.util.function.Function<StagePlayer, FightLog> wrap, List<Segment> segs) {
        Tally t = new Tally();
        for (String kind : parties) {
            for (long seed = 1; seed <= seeds; seed++) {
                Road road = new Road(new Run(k, D, Parties.heroes(D, kind), Parties.allies(D, kind), new Rng(seed), 2));
                SimPlayer sim = new SimPlayer(k, D);
                int steps = 0, fight = 0;
                while (road.step() != Road.Step.OVER && ++steps < 4000) {
                    if (road.step() != Road.Step.FIGHT) {
                        SaveScenes.step(road, sim);
                        continue;
                    }
                    fight++;
                    StagePlayer stage = new StagePlayer(k, A, null);
                    Fight f = road.enter(wrap == null ? stage : wrap.apply(stage));
                    stage.watch(f.party, f.foes);
                    Map<Unit, Pic> pics = new IdentityHashMap<>();
                    for (Unit u : f.party) pics.put(u, start(u));
                    for (Unit u : f.foes) pics.put(u, start(u));
                    int ask = 0;
                    while (true) {
                        Unit u = f.advance();
                        Segment seg = stage.take();
                        String where = kind + ", seed " + seed + ", fight " + fight + ", ask " + (++ask);
                        t.seg = seg;
                        if (segs != null) segs.add(seg);
                        apply(seg, pics, t, where);
                        if (u == null) break;
                        compare(k, f, pics, t, where + (f.asks() == Fight.Ask.FLIP ? " (flip)" : ""));
                        Plays.answer(f, sim, u);
                    }
                    t.nets += stage.nets();
                    road.done(f);
                }
            }
        }
        return t;
    }

    static Pic start(Unit u) {
        Pic p = new Pic();
        p.hp = u.hp;
        p.shield = u.shield;
        p.mana = (int) Math.floor(u.mana);
        p.sig = Math.max(0, u.sigc);
        p.plate = u.hp > 0;
        return p;
    }

    /** The numbers a loss of health is told by, over the unit that lost it. */
    static final Set<String> LOSS = Set.of("damage", "crit", "graze", "burn", "struck");

    /** Plays a segment's cues onto the picture, as the world's PlateCue and PanelCue do. */
    static void apply(Segment seg, Map<Unit, Pic> pics, Tally t, String where) {
        Map<String, Integer> numbers = new java.util.HashMap<>();      // "unit@at": the loss numbers shown there, summed
        for (Cue c : seg.cues) {
            if (c.kind == Cue.Kind.NUMBER && c.unit != null && LOSS.contains(c.what)) numbers.merge(System.identityHashCode(c.unit) + "@" + c.at, (int) c.to, Integer::sum);
        }
        for (Cue c : seg.cues) {
            if (c.unit == null) continue;
            Pic p = pics.computeIfAbsent(c.unit, x -> {         // what a splitting elite left: it arrives with its bar
                Pic n = new Pic();
                n.hp = -1;
                return n;
            });
            if (c.kind == Cue.Kind.PLATE) {
                switch (c.what) {
                    case "hp" -> {
                        if (!Double.isNaN(c.from) && (int) c.from != p.hp) t.add("hp-jump", where + ": " + c.unit.name + " " + p.hp + " shown, " + c);
                        Integer said = numbers.get(System.identityHashCode(c.unit) + "@" + c.at);
                        if (!Double.isNaN(c.from) && c.to < c.from && said == null) {
                            t.add("hp-silent", where + ": " + c.unit.name + " " + c);
                        } else if (said != null && !Double.isNaN(c.from) && c.from - c.to > said) {        // a loss hidden in a later blow's fall
                            t.add("hp-past-number", where + ": " + c.unit.name + " " + c + ", the number " + said);
                        }
                        p.hp = (int) c.to;
                    }
                    case "shield" -> p.shield = c.to;
                    case "keyword-on", "keyword-again" -> p.words.add(c.text);
                    case "keyword-off" -> p.words.remove(c.text);
                    case "intent" -> p.intent = c.text;
                    case "show" -> p.plate = true;
                    case "hide" -> p.plate = false;
                    default -> { }
                }
            } else if (c.kind == Cue.Kind.PANEL && c.what.equals("mana")) {
                p.mana = (int) c.to;
            } else if (c.kind == Cue.Kind.PANEL && c.what.equals("signature")) {
                p.sig = (int) c.to;
            }
        }
    }

    /** The words the rules put on a unit's plate now (StagePlayer.state and tells, read from the rules, not the stage). */
    static Set<String> words(Rules k, Unit u) {
        Set<String> w = new TreeSet<>();
        if (u.burnT > 0) w.add("burn");
        if (u.chill > 0) w.add("chill");
        if (u.buffet > 0) w.add("buffet");
        if (u.stag) w.add("stagger");
        if (u.guard) w.add("guard");
        if (u.coverT > 0) w.add("cover");
        if (u.taunt > 0) w.add("taunt");
        if (u.rally > 0) w.add("rally");
        if (u.numb > 0) w.add("numb");
        if (u.dazzle > 0) w.add("dazzled");
        if (!u.marks.isEmpty()) w.add("marked");
        if (u.quarry > 0) w.add("quarry");
        if (u.cower > 0) w.add("cowers");
        if (u.goadN > 0 && u.goadBy != null && u.goadBy.hp > 0) w.add("goaded");      // (R5) a card's goad, while it holds
        if (Dice.sings(u) && u.verses > 0) w.add("verses " + u.verses);              // (R6) the Skald's pool
        if (u.tempo) w.add("tempo");                                                    // (R6) a Tempo, until the skill it frees
        if (u.anthem) w.add("anthem");                                                  // (R6) an Anthem, until the roll it sits on
        if (u.side == Unit.ENEMIES && (k.omens() || k.CHIEF_WILD == 2 || k.AURA == 2)) {
            String omen = null;
            for (Intent it : u.intents) {
                if (!it.told) continue;
                omen = it.broken ? "broken" : it.brace > 0 ? "winds up " + Math.max(0, it.pips) : "winds up";
                if (!it.broken) break;
            }
            if (omen != null) w.add(omen);
            if (k.BLOAT != 0) {
                if (u.burstDue) w.add("bloated");
                else if (u.bloat > 0) w.add("bloat " + u.bloat + "/" + k.BLOAT);
            }
            if (Dice.bloodrage(k, u)) w.add("bloodrage");
            if (u.chantLeft > 0) w.add("chanting");
        }
        return w;
    }

    /** A word's kind for the tally: an Omen's pips and a Bloat's count are one kind each. */
    static String kindOf(String word) {
        if (word.startsWith("winds up")) return "word:omen";
        if (word.startsWith("verses ")) return "word:verses";
        if (word.startsWith("bloat ")) return "word:bloat";
        return "word:" + word;
    }

    static String text(Intent it) {
        return it.skill.name + (it.target == null ? "" : " > " + it.target.name);
    }

    static void compare(Rules k, Fight f, Map<Unit, Pic> pics, Tally t, String where) {
        boolean flip = f.asks() == Fight.Ask.FLIP;
        t.asks++;
        if (flip) t.flips++;
        List<Unit> all = new ArrayList<>(f.party);
        all.addAll(f.foes);
        for (Unit u : all) {
            Pic p = pics.get(u);
            String at = where + ": " + u.name;
            if (p == null) {
                if (u.hp > 0) t.add("unseen", at);
                continue;
            }
            if (u.hp <= 0) {
                // (as BarTest) a flip asked first: the fall is told once the move is whole, after the answer
                if (flip) continue;
                if (p.plate) t.add("plate-up", at + " is down and its plate stands at " + p.hp);
                if (!p.words.isEmpty()) t.add("fallen-words", at + " lies down with " + p.words);
                continue;
            }
            if (!p.plate) t.add("plate-hidden", at);
            if (p.hp != u.hp) t.add("hp", at + " shows " + p.hp + ", the rules " + u.hp);
            if (Math.rint(p.shield) != Math.rint(u.shield)) t.add("shield", at + " shows " + p.shield + ", the rules " + u.shield);
            Set<String> want = words(k, u);
            // (R6) a flip is asked on a roll the move has not shown yet: a Tempo or an Anthem that roll spent is the move's
            // to tell, as its cost is (mana is not counted at a flip either)
            if (flip && f.roll() != null && f.roll().actor == u) {
                if (p.words.contains("anthem")) want.add("anthem");
                if (p.words.contains("tempo")) want.add("tempo");
            }
            for (String w : want) if (!p.words.contains(w)) t.add(kindOf(w), at + " lacks " + w + " (shows " + p.words + ")");
            for (String w : p.words) if (!want.contains(w)) t.add(kindOf(w), at + " still shows " + w + " (the rules " + want + ")");
            if (u.side == Unit.ENEMIES && !u.intents.isEmpty()) {
                boolean one = false;
                List<String> texts = new ArrayList<>();
                for (Intent it : u.intents) {
                    texts.add(text(it));
                    one |= text(it).equals(p.intent);
                }
                if (!one) t.add("intent", at + " shows \"" + p.intent + "\", the rules " + texts);
            }
            if (u.side == Unit.PARTY && !flip) {
                if (p.mana != (int) Math.floor(u.mana)) t.add("mana", at + " shows " + p.mana + ", the rules " + u.mana);
                if (p.sig != Math.max(0, u.sigc)) t.add("signature", at + " shows " + p.sig + ", the rules " + u.sigc);
            }
        }
    }

    static Rules cardsOff() {
        Rules k = Rules.before().copy();
        k.set("CARDS", 0);
        return k;
    }

    @Test
    void thePlatesSayWhatTheRulesSayWithTheCards() {
        Tally t = runs(Rules.before(), PARTIES, SEEDS);
        System.out.print(t.report("the played set, cards on"));
        assertTrue(t.asks > 10000, "only " + t.asks + " asks were compared");
        assertEquals(Map.of(), t.kinds, t.report("the played set, cards on"));
        assertEquals(0, t.nets, "the stage's net wrote syncs: something it should tell when it happens is told late");
    }

    @Test
    void andWithTheCardsOff() {
        Tally t = runs(cardsOff(), PARTIES, SEEDS);
        System.out.print(t.report("the played set, cards off"));
        assertTrue(t.asks > 10000, "only " + t.asks + " asks were compared");
        assertEquals(Map.of(), t.kinds, t.report("the played set, cards off"));
        assertEquals(0, t.nets, "the stage's net wrote syncs: something it should tell when it happens is told late");
    }

    /** (R6) The Skald's companies: alone with three companions, and in the Mage's seat of four heroes. */
    static final List<String> SKALDS = List.of("Skald/Bear+Wolf+Owl", "Tank+Warrior+Skald+Healer");

    /** (R6) The played set with SKALD on, a copy (play.json is untouched); cards on or off. */
    static Rules skaldOn(boolean cards) {
        Rules k = Rules.before().copy();
        k.set("SKALD", 1);
        if (!cards) k.set("CARDS", 0);
        return k;
    }

    /** (R6) Her pool, a Refrain's spent Verse, her fed Verses, Tempo and Anthem on every plate at every ask, as the rest. */
    @Test
    void andWithTheSkaldInTheParty() {
        Tally t = runs(skaldOn(true), SKALDS, SEEDS);
        System.out.print(t.report("the Skald's companies, the played set with SKALD on, cards on"));
        assertTrue(t.asks > 4000, "only " + t.asks + " asks were compared");
        assertEquals(Map.of(), t.kinds, t.report("the Skald's companies, cards on"));
        assertEquals(0, t.nets, "the stage's net wrote syncs: something it should tell when it happens is told late");
    }

    @Test
    void andWithTheSkaldInThePartyAndTheCardsOff() {
        Tally t = runs(skaldOn(false), SKALDS, SEEDS);
        System.out.print(t.report("the Skald's companies, the played set with SKALD on, cards off"));
        assertTrue(t.asks > 4000, "only " + t.asks + " asks were compared");
        assertEquals(Map.of(), t.kinds, t.report("the Skald's companies, cards off"));
        assertEquals(0, t.nets, "the stage's net wrote syncs: something it should tell when it happens is told late");
    }

    /** (R5) A card's tell the rules logged: which, by whom, on whom, how much, and in which segment it must play. */
    record Told(String what, Unit holder, String card, Unit target, int n, int seg) { }

    /**
     * (R5) The cards' changes told by name and number where they happen, over the same runs: a card's Burn tick (Scorch,
     * Magma Tide) lands its number on the target with the word "Burn" at the moment the card's word is said over its
     * holder; an Afterglow a card fired (Spark Tap) lands with "Afterglow" and the card's name said with it; a mark a card
     * lifted (Grudge) is said with the card's name and, when it was the last mark, leaves the plate with that word.
     */
    @Test
    void theCardsAreToldByNameAndNumberWhereTheyHappen() {
        List<Told> told = new ArrayList<>();
        List<Segment> segs = new ArrayList<>();
        runs(Rules.before(), PARTIES, SEEDS, stage -> (FightLog) Proxy.newProxyInstance(FightLog.class.getClassLoader(), new Class<?>[]{FightLog.class},
                (proxy, m, args) -> {
                    switch (m.getName()) {
                        case "ticked" -> told.add(new Told("tick", (Unit) args[0], (String) args[1], (Unit) args[2], (Integer) args[3], segs.size()));
                        case "unmarked" -> told.add(new Told(((Unit) args[2]).marks.isEmpty() ? "unmark-last" : "unmark", (Unit) args[0], (String) args[1], (Unit) args[2], 0, segs.size()));
                        case "afterglow" -> {
                            if (args.length == 4 && args[3] != null) told.add(new Told("glow", (Unit) args[0], (String) args[3], (Unit) args[1], (Integer) args[2], segs.size()));
                        }
                        default -> { }
                    }
                    try {
                        return m.invoke(stage, args);
                    } catch (InvocationTargetException e) {
                        throw e.getCause();
                    }
                }), segs);
        Map<String, Integer> n = new TreeMap<>();
        for (Told x : told) {
            n.merge(x.what(), 1, Integer::sum);
            Segment seg = segs.get(x.seg());
            String said = x.holder().name + "'s " + x.card();
            boolean ok = false;
            for (Cue w : seg.cues) {
                if (w.kind != Cue.Kind.NUMBER || !w.what.equals("word") || w.unit != x.holder() || !said.equals(w.word)) continue;
                for (Cue c : seg.cues) {
                    if (c.at != w.at || c.unit != x.target()) continue;
                    switch (x.what()) {
                        case "tick" -> ok |= c.kind == Cue.Kind.NUMBER && c.what.equals("struck") && (int) c.to == x.n() && "Burn".equals(c.word);
                        case "glow" -> ok |= c.kind == Cue.Kind.NUMBER && c.what.equals("struck") && (int) c.to == x.n() && "Afterglow".equals(c.word);
                        case "unmark-last" -> ok |= c.kind == Cue.Kind.PLATE && c.what.equals("keyword-off") && "marked".equals(c.text);
                        default -> ok = true;
                    }
                }
                for (Cue c : seg.cues) {        // a blow that kills takes every word off as it falls, before its card words
                    if (x.what().equals("unmark-last") && c.unit == x.target() && (c.kind == Cue.Kind.CLIP && c.what.equals("down") || c.kind == Cue.Kind.EFFECT && c.what.equals("kill")) && c.at <= w.at) ok = true;        // (a boss lies down later, in the scene of its fall)
                }
            }
            if (!ok && System.getProperty("plates.dump") != null) for (Cue c : seg.cues) if (c.unit == x.target() || c.unit == x.holder()) System.out.println("  " + c + " '" + c.word + "'");
            assertTrue(ok, x + ": not told with \"" + said + "\" in its segment");
        }
        System.out.println("PlateTruthTest: the cards told by name and number: " + n);
        assertTrue(n.getOrDefault("tick", 0) > 20 && n.getOrDefault("glow", 0) >= 3 && n.getOrDefault("unmark-last", 0) > 10, "too few to check: " + n);
    }
}
