package dev.fragment.rpg.foot;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Met;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Asks;
import dev.fragment.rpg.stage.Page;
import dev.fragment.rpg.stage.Road;
import org.junit.jupiter.api.Test;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;
import java.util.Random;
import java.util.Set;
import java.util.TreeSet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Whole journeys played through nothing but what the bar asks: every open cell does what it says, every text fits, no question is a dead end. */
class QuestionsTest {
    private static final Player GUARDS = new Player() {
        @Override
        public Quick quick(Fight f, Unit member) {
            return Quick.NONE;
        }

        @Override
        public Order order(Fight f, Unit member) {
            return Order.guard();
        }

        @Override
        public int flip(Fight f, dev.fragment.rpg.rules.Roll roll) {
            return -1;
        }

        @Override
        public boolean onrush(Fight f, Unit member) {
            return false;
        }
    };

    private static final class Walker implements Questions.Host {
        final Journey j;
        final Random r;
        Asks asks;
        int told, asked, closed;
        final Set<String> pictures = new TreeSet<>(), names = new TreeSet<>(), texts = new TreeSet<>();
        String longest = "";

        Walker(long seed) {
            RulesData data = RulesData.defaults();
            List<UnitDef> heroes = new ArrayList<>();
            for (String n : new String[]{"Tank", "Warrior", "Mage", "Healer"}) heroes.add(data.hero(n));
            j = new Journey(Rules.before(), data, heroes, List.of(), new Rng(seed), 2);
            r = new Random(seed);
        }

        @Override
        public void told(Journey.Told t) {
            told++;
            for (String l : t.lines()) texts.add("told | " + l);
            asks = null;
        }

        @Override
        public void ask(Asks q) {
            asked++;
            asks = q;
            fits(q);
        }

        @Override
        public void close() {
            closed++;
            asks = null;
        }

        @Override
        public String name(int seat) {
            return new String[]{"Barnaby", "Hester", "Mage", "Linnet"}[seat];
        }

        private void fits(Asks q) {
            assertTrue(q.choices().size() >= 1 && q.choices().size() <= 9, q.where() + " has " + q.choices().size() + " cells");
            assertTrue(q.where().length() <= 34 && q.ask().length() <= 34, q.where() + " | " + q.ask());
            for (Road.Choice c : q.choices()) {
                pictures.add(c.picture());
                assertTrue(c.name().length() <= 14, "the cell's name: " + c.name());
                assertTrue(c.tag() == null || c.tag().length() <= 4, "the cell's tag: " + c.tag());
                assertTrue(c.title().length() <= 26, "the card's title: " + c.title());
                assertTrue(c.todo() != null && c.todo().length() <= 30, "the card's last line: " + c.todo());
                assertTrue(c.lines().size() <= 4, c.title() + " has " + c.lines().size() + " lines");
                for (Road.Line l : c.lines()) assertTrue(l.name().length() <= 7 && l.value().length() <= 34, l.toString());
            }
            if (q.page() instanceof Page.Rows p) short_(p);
        }

        /** A page is read at a glance (Angel, Dec 25: "theres to much words"): one sentence at the head, a number and its word in a row. */
        private void short_(Page.Rows p) {
            texts.add("page | " + p.from() + " | " + p.title() + " | " + String.join(" ", p.say()) + " | " + p.ask());
            for (Page.Row r : p.rows()) texts.add("row | " + r.name() + " | " + r.say() + " | " + (r.word() == null ? "" : r.word()) + (r.why() == null ? "" : " | shut: " + r.why()));
            assertTrue(p.title().length() <= 28 && (p.ask() == null || p.ask().length() <= 28), p.title() + " | " + p.ask());
            int most = p.title().startsWith("Who helps") ? 120 : 70;                 // (there what the answer does stands over it)
            assertTrue(String.join(" ", p.say()).length() <= most, p.say().toString());
            for (Page.Row r : p.rows()) {
                assertTrue(r.name().length() <= 22, r.name());
                assertTrue(r.say().length() <= 120 && !r.say().contains("%") && !r.say().contains("null"), r.say());
                assertTrue(r.why() == null || r.why().length() <= 24, r.why());
                longest = r.say().length() > longest.length() ? r.say() : longest;
            }
        }

        /** Answers what is asked with open cells drawn by chance, until something was told or closed. */
        void answer(Asks first) {
            ask(first);
            for (int i = 0; asks != null; i++) {
                assertTrue(i < 40, "a question that never ends: " + asks.where());
                Asks q = asks;
                List<Integer> open = new ArrayList<>();
                for (int k = 0; k < q.choices().size(); k++) {
                    if (q.choices().get(k).open()) open.add(k);
                    else assertNotNull(q.pick(k), "a closed cell says why");
                }
                assertTrue(!open.isEmpty(), q.where() + " leaves no way on");
                assertNull(q.pick(open.get(r.nextInt(open.size()))));
            }
        }

        void step() {
            switch (j.step()) {
                case WALK -> {
                    Journey.Ahead a = j.ahead();
                    if (!a.kind().pack()) told(j.arrive());
                    else {
                        Met m = a.may().get(r.nextInt(a.may().size()));
                        told(j.arrive(m, m == Met.AMBUSH ? 0 : -1, m == Met.AMBUSH ? 2 : -1));
                    }
                }
                case FORK -> {
                    for (Journey.Way w : j.fork().ways()) {
                        texts.add("way | " + w.what() + " | " + String.join(" ", w.lines()));
                        Road.Choice c = Questions.way(w);
                        assertTrue(!c.lines().isEmpty() && c.lines().size() <= 4 && c.name().length() <= 14, c.toString());
                        for (Road.Line l : c.lines()) assertTrue(l.value().length() <= 34, l.toString());
                        pictures.add(c.picture());
                    }
                    told(j.take(r.nextInt(j.fork().ways().size())));
                }
                case FIGHT -> {
                    Fight f = j.fight(new FightLog() { });
                    for (Unit e : f.foes) {
                        e.affix = null;
                        e.hp = 0;
                    }
                    f.play(GUARDS);
                    told(j.fought(f));
                }
                case PLACE -> {
                    Journey.Place p = j.place();
                    if (p.id().equals("trader") || p.id().equals("shrine")) answer(Questions.wares(j, this));
                    else if (p.choosesWay()) answer(Questions.wayUp(j, this));
                    else {
                        for (Journey.Thing x : p.things()) texts.add("thing | " + p.name() + " | " + x.name() + " | " + x.touch() + (x.why() == null ? "" : " | shut: " + x.why()));
                        Journey.Thing t = p.things().stream().filter(Journey.Thing::may).findFirst().orElse(null);
                        told(t == null || r.nextInt(3) == 0 ? j.leave() : j.touch(t.id(), 2));
                    }
                }
                case EVENT -> answer(Questions.event(j, this));
                case PICK -> {
                    Road road = Road.picks(j);
                    for (int i = 0; road.step() != Road.Step.OVER; i++) {
                        assertTrue(i < 60, "picks that never end");
                        assertNull(road.pick(0));
                    }
                }
                case NIGHT -> night();
                default -> { }
            }
        }

        private void night() {
            for (Journey.Task t : Journey.Task.values()) answer(Questions.station(j, this, t));
            answer(Questions.goods(j, this));
            answer(Questions.pack(j, this));
            // the night's own page: a row for each hero, open while they are free, then dawn
            Asks d = Questions.dawn(j, this);
            ask(d);
            List<Road.Choice> all = d.choices();
            for (int s = 0; s < j.party().size(); s++) {
                int seat = s;
                boolean free = j.night().free().stream().anyMatch(x -> x.seat() == seat);
                Road.Choice c = all.stream().filter(x -> x.title().equals(name(seat))).findFirst().orElse(null);
                assertTrue(c != null || !free, name(seat) + " is free and has no row");
                if (c != null) assertEquals(free, c.open(), name(seat));
                if (free) ask(Questions.evening(j, this, seat));
            }
            assertNull(d.pick(all.stream().map(Road.Choice::name).toList().indexOf("Dawn")), "dawn comes whenever it is asked for");
        }
    }

    @Test
    void wholeJourneysArePlayedThroughTheBarAndEveryTextFits() throws java.io.IOException {
        Set<String> pictures = new TreeSet<>();
        Set<Journey.Step> steps = EnumSet.noneOf(Journey.Step.class);
        int asked = 0, won = 0;
        String longest = "";
        Set<String> texts = new TreeSet<>();
        for (long seed = 1; seed <= 40; seed++) {
            Walker w = new Walker(seed);
            for (int i = 0; w.j.step() != Journey.Step.OVER; i++) {
                assertTrue(i < 2000, "seed " + seed + " never ends");
                steps.add(w.j.step());
                w.step();
            }
            won += w.j.end().won() ? 1 : 0;
            asked += w.asked;
            pictures.addAll(w.pictures);
            if (w.longest.length() > longest.length()) longest = w.longest;
            texts.addAll(w.texts);
        }
        String file = System.getProperty("road.words");          // every text once, for whoever reads them over
        if (file != null) Files.write(Path.of(file), texts);
        assertEquals(40, won, "every fight was won by hand");
        assertEquals(EnumSet.complementOf(EnumSet.of(Journey.Step.OVER)), steps, "every step was met");
        System.out.println("QuestionsTest: " + asked + " questions in 40 journeys, the longest row " + longest.length() + " letters: " + longest + "; pictures asked for: " + pictures);
    }

    @Test
    void aLongTextIsWrappedAndNothingIsLostBeforeTheLastLine() {
        String s = "My cart's sunk to the axles. Heave it out and the load is half yours.";
        List<Road.Line> l = Questions.wrap("Says", s, 4);
        assertEquals("Says", l.getFirst().name());
        assertEquals("", l.get(1).name());
        assertEquals(s, String.join(" ", l.stream().map(Road.Line::value).toList()));
    }
}
