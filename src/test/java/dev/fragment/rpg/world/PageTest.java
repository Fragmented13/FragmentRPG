package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.foot.Telling;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.rules.sim.Fixtures;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.stage.Asks;
import dev.fragment.rpg.stage.Page;
import dev.fragment.rpg.stage.Pages;
import dev.fragment.rpg.stage.Road;
import dev.fragment.rpg.stage.SaveScenes;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.function.IntFunction;
import org.junit.jupiter.api.Test;

/**
 * The pages between the fights: every pick growth can offer, every question and every die of whole journeys, a night, a run's end. No
 * text is cut and none rides on a frame, in three windows; the parts of a page are the question's choices, in their order, and a click
 * finds what is drawn; a number at a row's end is the one its text says.
 */
class PageTest {
    private static final PageScenes S = new PageScenes();
    private static final String[] HEROES = {"Tank", "Warrior", "Mage", "Healer", "Ranger"};

    private static final Set<String> IDS = ids();

    private static Set<String> ids() {
        List<String> all = new ArrayList<>(List.of(BattleHud.FILES));
        all.addAll(List.of(BattleHud.PAGES));
        try {
            return UiCommands.ids(all.toArray(new String[0]));
        } catch (IOException e) {
            throw new java.io.UncheckedIOException(e);
        }
    }

    /** What is sent is what the client takes, and every text of it is whole and off its frame in three windows. */
    private static void reads(String what, UICommandBuilder cmd, List<String> wrong) {
        UiCommands.check(S.kit, cmd, IDS, what);
        for (int[] w : UiScreen.WINDOWS) for (String f : new UiScreen(S.kit, cmd).faults(w[0], w[1])) wrong.add(what + " at " + w[0] + "x" + w[1] + ": " + f);
    }

    private static void reads(String what, Page p, int raised, IntFunction<PageView.Seat> seats, List<String> wrong) {
        for (String c : PageView.cut(S.kit, p)) wrong.add(what + ", cut: " + c);
        reads(what, S.page(p, raised, null, seats), wrong);
    }

    private static void none(List<String> wrong) {
        assertEquals("", String.join("\n", wrong.subList(0, Math.min(12, wrong.size()))), wrong.size() + " faults");
    }

    private static int words(String s) {
        return s == null || s.isBlank() ? 0 : s.trim().split("\\s+").length;
    }

    // ------------------------------------------------------------------------------------------------- the picks

    /** Every form of every spell, three on a page as a hero of the last level is asked it, and the Signature's; the names, words and facts are the form's own. */
    @Test
    void everyFormReads() {
        List<String> wrong = new ArrayList<>();
        Set<String> seen = new HashSet<>();
        for (String cls : HEROES) {
            IntFunction<PageView.Seat> who = i -> S.seat(cls);
            for (String spell : S.spells(cls)) {
                Page.Cards p = S.evolve(cls, 15, spell, Map.of(), Map.of());
                int t = p.tab();
                assertEquals(spell, p.tabs().get(t).name());
                assertEquals(S.growth.formsOf(spell).stream().map(f -> f.id).toList(), p.cards().stream().map(Page.Big::name).toList());
                for (Page.Big b : p.cards()) {
                    seen.add(b.name());
                    assertFalse(b.say().isBlank(), b.name() + " says nothing");
                    assertTrue(b.facts().size() >= 2, b.name() + ": what it costs and whom it reaches");
                    assertTrue(PageView.piece(S.kit, S.look, "Art_", b.picture()).startsWith("Art_"), b.name() + " has no picture of its own");
                }
                reads(cls + ", " + p.tabs().get(t).name(), p, p.tabs().size() + t % p.cards().size(), who, wrong);
            }
        }
        assertEquals(S.growth.forms().size(), seen.size(), "every form was asked once");
        none(wrong);
    }

    /** A spell the bar has no room for, whichever of a class comes and whichever four are carried, plain and in each form they can have: its own words, name and picture, and nothing cut. */
    @Test
    void everyNewSpellReads() {
        List<String> wrong = new ArrayList<>();
        int asked = 0;
        for (String cls : HEROES) {
            IntFunction<PageView.Seat> who = i -> S.seat(cls);
            List<String> all = S.data.hero(cls).kit.stream().map(l -> l.skill.name).filter(n -> !n.equals("Strike")).toList();
            for (String learned : all) {
                List<String> others = all.stream().filter(n -> !n.equals(learned)).toList();
                List<List<String>> fours = others.size() <= PageView.KNOWN ? List.of(others) : List.of(others.subList(0, 4), others.subList(others.size() - 4, others.size()));
                for (List<String> four : fours) for (int form = -1; form < 3; form++) {
                    Map<String, String> forms = new LinkedHashMap<>();
                    for (String n : four) if (form >= 0 && S.growth.formsOf(n).size() > form) forms.put(n, S.growth.formsOf(n).get(form).id);
                    Page.Learn p = S.learn(cls, 11, learned, four, forms, Map.of());
                    assertEquals("Learn " + learned, p.title());
                    assertFalse(p.learned().say().isBlank(), learned);
                    for (int i = 0; i < p.has().size(); i++) {
                        Page.Big b = p.has().get(i);
                        String f = forms.get(four.get(i));
                        assertEquals(f == null ? four.get(i) : f, b.name(), "by the name it has now");
                        assertEquals(f == null ? null : "It was " + four.get(i), b.from());
                        assertFalse(b.say().isBlank(), b.name() + " says nothing");
                        assertTrue(S.kit.has(PageView.piece(S.kit, S.look, "Skill_", b.picture())) && !PageView.piece(S.kit, S.look, "Skill_", b.picture()).equals("Skill_Strike"), b.name() + " has no picture");
                        assertEquals(learned + " takes " + b.name() + "'s place", Pages.comes(p, i));
                    }
                    assertEquals(learned + " is not learned", Pages.comes(p, p.has().size()));
                    List<int[]> rects = PageView.rects(S.kit, p);
                    assertEquals(p.has().size() + 1, rects.size());
                    for (int i = 0; i < rects.size(); i++) assertEquals(i, PageView.at(S.kit, p, rects.get(i)[0] + rects.get(i)[2] / 2.0, rects.get(i)[1] + rects.get(i)[3] / 2.0));
                    reads(cls + " learns " + learned + " beside " + p.has().stream().map(Page.Big::name).toList(), p, asked++ % 6 - 1, who, wrong);
                }
            }
        }
        assertTrue(asked > 60, asked + " pages");
        none(wrong);
    }

    /** Every card at each of its steps, and every pair, with the most a hero can hold under them. */
    @Test
    void everyCardReads() {
        List<String> wrong = new ArrayList<>();
        int asked = 0;
        for (String cls : HEROES) {
            IntFunction<PageView.Seat> who = i -> S.seat(cls);
            List<Growth.Card> cards = S.growth.cardsOf(cls);
            Map<String, Integer> full = new LinkedHashMap<>();
            for (Growth.Card c : cards) if (!c.knot() && full.size() < PageView.HELD - 3) full.put(c.id, 1 + full.size() % 3);
            for (int step = 1; step <= 3; step++) {
                for (int i = 0; i < cards.size(); i += 3) {
                    List<Growth.Card> three = cards.subList(i, Math.min(cards.size(), i + 3));
                    Map<String, Integer> held = new LinkedHashMap<>(full);
                    for (Growth.Card c : three) {
                        held.remove(c.id);
                        if (!c.knot() && step > 1) held.put(c.id, step - 1);
                    }
                    Page.Cards p = S.offer(cls, 14, three.stream().map(c -> c.id).toList(), held, Map.of());
                    for (int c = 0; c < three.size(); c++) {
                        Page.Big b = p.cards().get(c);
                        boolean knot = three.get(c).knot();
                        assertEquals(knot ? 0 : step, b.step(), b.name());
                        assertEquals(knot ? 0 : three.get(c).cap - 1, b.others().size(), b.name() + ": every other step stands under it");
                        for (Page.Step x : b.others()) assertEquals(x.number() < step, x.has(), b.name() + ", step " + x.number());
                        assertTrue(PageView.piece(S.kit, S.look, "Art_", b.picture()).startsWith("Art_"), b.name() + " has no picture of its own");
                    }
                    reads(cls + ", step " + step + " of " + three.stream().map(c -> c.id).toList(), p, i % 4 - 1, who, wrong);
                    asked += three.size();
                }
            }
        }
        assertTrue(asked > 190, asked + " cards");
        none(wrong);
    }

    /** What growth offers has a painting of its own at each size it is shown at, its name in gold leaf, and no two are the same picture. */
    @Test
    void everythingAHeroGrowsByHasItsOwnPicture() throws IOException {
        Path dir = Fixtures.root().resolve("assets/Common/UI/Custom/Hud/FragmentRPG/Kit");
        Map<Integer, String> paintings = new HashMap<>();
        Set<String> names = new TreeSet<>(), gone = new TreeSet<>();
        S.growth.forms().forEach(f -> names.add(f.id));
        S.growth.cards().forEach(c -> names.add(c.id));
        for (String n : names) {
            String k = Kit.key(n);
            for (String size : List.of("Art_", "Mini_", "Word_")) if (!S.kit.has(size + k)) gone.add(size + k);
            if (S.growth.forms().stream().anyMatch(f -> f.id.equals(n)) && !S.kit.has("Skill_" + k)) gone.add("Skill_" + k);
            if (!S.kit.has("Art_" + k)) continue;
            assertNotNull(S.kit.mat("Art_" + k), n + ": what lies at the painting's sides");
            assertTrue(S.kit.has(S.kit.mat("Art_" + k)), S.kit.mat("Art_" + k));
            String same = paintings.put(Arrays.hashCode(Files.readAllBytes(dir.resolve("Art_" + k + ".png"))), n);
            assertNull(same, n + " has the picture of " + same);
        }
        assertEquals(Set.of(), gone, "add a row to design/render/pictures.json and run kit3.py");
        assertTrue(names.size() > 150, names.size() + " names");
    }

    // ------------------------------------------------------------------------------------------------- the road of a run

    /** Whole runs with growth: a pick's page has the question's choices, in their order and by their names; a spell's key turns the page and takes nothing. */
    @Test
    void aPagesPartsAreTheQuestionsChoices() {
        Rules k = PageScenes.played();
        Map<String, Integer> asked = new HashMap<>();
        List<String> wrong = new ArrayList<>();
        for (long seed = 1; seed <= 6; seed++) {
            SimPlayer sim = new SimPlayer(k, S.data);
            Road road = SaveScenes.road(k, S.data, "coop", seed);
            boolean first = seed == 1;
            while (road.step() != Road.Step.OVER) {
                if (road.step() == Road.Step.FIGHT || road.page() == null) {
                    SaveScenes.step(road, sim);
                    continue;
                }
                if (road.page() instanceof Page.Learn l) {                      // a spell the bar has no room for: those the hero has, then to keep them all
                    List<String> has = new ArrayList<>(l.has().stream().map(b -> b.from() == null ? b.name() : b.from().substring("It was ".length())).toList());
                    has.add(l.learned().name());
                    assertEquals(road.choices().stream().map(Road.Choice::name).toList(), has, road.ask());
                    if (first) reads(l.title() + ", level " + l.level(), l, asked.size() % 6 - 1, S.band(), wrong);
                    asked.merge(Pages.LEARN, 1, Integer::sum);
                    SaveScenes.step(road, sim);
                    continue;
                }
                Page.Cards p = (Page.Cards) road.page();
                List<String> parts = new ArrayList<>(p.tabs().stream().map(Page.Tab::name).toList());
                p.cards().forEach(c -> parts.add(c.name()));
                if (p.side() != null) parts.add("Look again");
                assertEquals(road.choices().stream().map(Road.Choice::name).toList(), parts, road.ask());
                assertTrue(parts.size() <= BattleHud.KEYS, parts.size() + " parts");
                if (road.run().evolving() != null) {
                    List<String> spells = road.run().evolving().spells();
                    for (int t = spells.size() - 1; t >= 0; t--) {
                        assertTrue(Roadside.turns(p, t));
                        assertNull(road.pick(t));
                        Page.Cards next = (Page.Cards) road.page();
                        assertEquals(t, next.tab());
                        assertEquals(road.run().evolving().forms().get(spells.get(t)), next.cards().stream().map(Page.Big::name).toList());
                        String keys = spells.size() + 1 + " to " + (spells.size() + next.cards().size());
                        assertEquals((spells.size() == 1 ? "Pick" : "Now pick") + " what it becomes: " + keys, next.hint(), "a spell picked, the line says which keys answer");
                        assertEquals("What does " + spells.get(t) + " become?", road.ask());
                        assertTrue(words(next.hint()) <= 8 && words(road.ask()) <= 8, next.hint() + " | " + road.ask());
                    }
                    assertFalse(Roadside.turns(p, spells.size()), "a form is taken, not turned to");
                }
                int one = JourneyCheck.first(road);
                assertEquals(p.tabs().size(), one, "the boot's robot answers, and turns no page for ever");
                assertEquals(List.of(Roadside.Does.RAISE, Roadside.Does.TAKE), List.of(Roadside.does(p, one, -1, 450), Roadside.does(p, one, one, 450)), "its key, pressed twice, takes it");
                for (String s : List.of(p.hint(), p.side() == null ? "" : p.side(), road.ask())) assertTrue(words(s) <= 8, s);
                if (first) reads(road.ask() + ", level " + p.level(), p, asked.size() % 4 - 1, S.band(), wrong);
                asked.merge(p.title(), 1, Integer::sum);
                SaveScenes.step(road, sim);
            }
        }
        assertTrue(asked.getOrDefault(Pages.PICK, 0) > 40 && asked.getOrDefault(Pages.EVOLVE, 0) > 10 && asked.getOrDefault(Pages.LEARN, 0) > 4, asked.toString());
        none(wrong);
    }

    /** The cards of the first version, which a server that turns growth off still has, are shown as pages too, and evolve and lessons with them. */
    @Test
    void theFirstCardsHavePagesToo() {
        Rules k = Rules.before();
        Map<String, Integer> asked = new HashMap<>();
        List<String> wrong = new ArrayList<>();
        for (long seed = 1; seed <= 3; seed++) {
            SimPlayer sim = new SimPlayer(k, S.data);
            Road road = SaveScenes.road(k, S.data, "coop", seed);
            while (road.step() != Road.Step.OVER) {
                if (road.step() != Road.Step.FIGHT && road.page() instanceof Page.Cards p) {
                    assertEquals(road.choices().size(), p.cards().size() + (p.side() == null ? 0 : 1), road.ask());
                    if (asked.merge(p.title(), 1, Integer::sum) % 5 == 1) reads("the first cards, " + road.ask(), p, 0, S.band(), wrong);
                }
                SaveScenes.step(road, sim);
            }
        }
        assertTrue(asked.getOrDefault(Pages.PICK, 0) > 10, asked.toString());
        none(wrong);
    }

    // ------------------------------------------------------------------------------------------------- a journey

    /** Every question on foot of whole journeys, in both versions of the cards: a row a choice, whole sentences, the band by their names, the die's number as its text has it. */
    @Test
    void theWalksQuestionsRead() {
        List<String> wrong = new ArrayList<>();
        Map<String, Integer> asked = new HashMap<>();
        Set<String> drawn = new HashSet<>();
        for (Rules k : List.of(Rules.before(), PageScenes.played())) {
            for (long seed = 1; seed <= 5; seed++) {
                PageScenes.walk(k, S.data, seed, (j, a) -> {
                    Page.Rows p = (Page.Rows) a.page();
                    String what = j.step() + ", " + p.title();
                    assertEquals(a.choices().stream().map(Road.Choice::open).toList(), p.rows().stream().map(Page.Row::open).toList(), what);
                    assertTrue(p.rows().size() <= BattleHud.KEYS && !p.rows().isEmpty(), what);
                    assertTrue(words(p.doing()) <= 8 && words(p.ask()) <= 8, what + ": " + p.ask() + ", " + p.doing());
                    for (int i = 0; i < p.rows().size(); i++) {
                        Page.Row r = p.rows().get(i);
                        for (String s : new String[]{r.say(), r.why()}) {
                            if (s == null) continue;
                            assertFalse(s.contains("\u2026"), what + ": cut short: " + s);
                            assertFalse(s.matches(".*\\b[Tt]he (Tank|Warrior|Mage|Healer)\\b.*"), what + " calls a hero by their class: " + s);
                        }
                        if (r.price() == Page.Price.DIE) assertTrue(r.say().contains("Roll " + r.word()), what + ": the pill says " + r.word() + ", the text " + r.say());
                        if (r.seat() < 0) assertTrue(!PageView.piece(S.kit, S.look, "Skill_", r.picture()).equals("Skill_Lock"), what + ": no picture for " + r.picture());
                    }
                    asked.merge(j.step().name(), 1, Integer::sum);
                    // each kind of question once with the same words but for its numbers: a journey asks the same things again and again
                    if (drawn.add(p.toString().replaceAll("[0-9]+", "#"))) reads(what, p, p.rows().size() / 2, S.band(), wrong);
                }, t -> { });
            }
        }
        assertTrue(asked.keySet().containsAll(Set.of("EVENT", "PLACE", "NIGHT")), asked.toString());
        assertTrue(drawn.size() > 60, drawn.size() + " questions drawn");
        none(wrong);
    }

    /** What the calls of whole journeys told: nothing cut, the sum's number is the one that was needed, a die that fell is never without a word; what is no find and no die stays off the tablet. */
    @Test
    void whatACallToldReads() {
        List<String> wrong = new ArrayList<>();
        Set<String> drawn = new HashSet<>();
        int[] n = new int[3];
        for (Rules k : List.of(Rules.before(), PageScenes.played())) {
            for (long seed = 1; seed <= 6; seed++) {
                PageScenes.walk(k, S.data, seed, (j, a) -> { }, t -> {
                    if (!t.big()) {
                        n[2]++;
                        return;
                    }
                    if (t.faces().isEmpty()) n[1]++;
                    else {
                        n[0]++;
                        assertNotNull(t.word(), t.toString());
                        assertTrue(t.kept() == t.faces().getFirst() && t.kept() >= 1 && t.kept() <= 20, t.toString());
                        if (t.sum() != null) assertTrue(t.sum().endsWith("needed " + t.needs()) && t.sum().contains(String.valueOf(t.kept())), t.toString());
                    }
                    for (String l : t.lines()) assertFalse(t.word() != null && l.startsWith(t.word()), "said twice: " + t);
                    for (String c : PageView.cut(S.kit, t)) wrong.add("cut: " + c);
                    if (!drawn.add(t.toString().replaceAll("[0-9]+", "#"))) return;
                    for (int step : t.faces().isEmpty() ? new int[]{0} : new int[]{-1, Throws.LAST}) {
                        UICommandBuilder cmd = S.start();
                        S.told(cmd, t, step);
                        reads("told: " + t.word(), cmd, wrong);
                    }
                });
            }
        }
        assertTrue(n[0] > 20 && n[1] > 20 && n[2] > 20, Arrays.toString(n));
        none(wrong);
    }

    /** The die on the tablet is a fight's: the one that counts in the dish, the other beside it, and each face says what it would have done, a helper's die in it. */
    @Test
    void aTellingsDieLiesInItsDish() {
        Telling t = new Telling(0, List.of(17, 4), Telling.Mood.PLAIN, "Nell rolls two dice", "It works.", 10, "Rolled 17, needed 10", List.of("You get 20 gold."), List.of(new Telling.Chip("gold", -1, 20)));
        assertTrue(Tablet.time(t) >= Tablet.ROLL + Tablet.LEAST && Tablet.time(t) <= Tablet.ROLL + Tablet.MOST);
        assertEquals(PageView.NEAR, dev.fragment.rpg.rules.Rules.play().GRAZE);
        dev.fragment.rpg.stage.Throw die = PageView.thrown(t);
        assertEquals("x....hhhhllllllllllg", new StringBuilder(die.ring()).toString().replaceFirst("^x\\.\\.\\.\\.", "x....").substring(0, 20));
        assertEquals(10, die.need());
        assertEquals(List.of(17, 4), die.stones().stream().map(dev.fragment.rpg.stage.Throw.Stone::face).toList());
        assertEquals(dev.fragment.rpg.stage.Throw.HIT, die.did());
        Telling helped = new Telling(0, List.of(3), Telling.Mood.WORST, "Hester rolls, with help", "It goes badly.", 15, "3 + 5 = 8, needed 15", List.of(), List.of());
        assertEquals(5, helped.help());
        assertEquals(10, PageView.thrown(helped).need());
        assertEquals(dev.fragment.rpg.stage.Throw.MISS, PageView.thrown(helped).did());
    }

    // ------------------------------------------------------------------------------------------------- a click

    /** A click in the middle of each part finds it, one beside them all finds nothing; and the parts lie where the client is told to draw them. */
    @Test
    void aClickFindsWhatIsDrawn() {
        Journey night = PageScenes.evening(Rules.play(), S.data);
        Map<Page, String[]> pages = new LinkedHashMap<>();
        pages.put(S.offer("Mage", 6, List.of("Twin Flame", "Overdraw", "Lucky Number"), Map.of("Twin Flame", 1), Map.of()), new String[]{"RpgC0", "RpgC1", "RpgC2", "RpgSide"});
        Page.Cards evo = S.evolve("Healer", 9, "Smite", Map.of("Mend", "Undo"), Map.of());
        String[] ids = new String[evo.tabs().size() + evo.cards().size()];
        for (int i = 0; i < ids.length; i++) ids[i] = i < evo.tabs().size() ? "RpgV" + i : "RpgC" + (i - evo.tabs().size());
        pages.put(evo, ids);
        for (Asks a : PageScenes.at(night)) {
            String[] rows = new String[a.choices().size()];
            for (int i = 0; i < rows.length; i++) rows[i] = "RpgT" + i;
            pages.put(a.page(), rows);
        }
        assertTrue(pages.size() > 8, pages.size() + " pages");
        for (Map.Entry<Page, String[]> e : pages.entrySet()) {
            List<int[]> r = PageView.rects(S.kit, e.getKey());
            assertEquals(e.getValue().length, r.size());
            UiScreen on = new UiScreen(S.kit, S.page(e.getKey(), -1, null, S.band()));
            for (int i = 0; i < r.size(); i++) {
                int[] b = r.get(i);
                assertEquals(i, PageView.at(S.kit, e.getKey(), b[0] + b[2] / 2.0, b[1] + b[3] / 2.0), e.getValue()[i]);
                double[] at = on.ours(e.getValue()[i], 1920, 1080);
                assertNotNull(at, e.getValue()[i] + " is not drawn");
                int up = e.getValue()[i].startsWith("RpgC") ? PageView.UP : 0;            // (a card can be clicked where it stands raised as well)
                assertArrayEquals(new double[]{b[0], b[1] + up, b[2], b[3] - up}, at, 1.6, e.getValue()[i]);          // (a unit of the client's is 1.43 of ours)
            }
            assertEquals(-1, PageView.at(S.kit, e.getKey(), 40, 540));
        }
    }

    // ------------------------------------------------------------------------------------------------- the motions

    /** A page ends its way in where it lies; a card taken ends in the middle, alone, and what follows happens once, after it has stood there. */
    @Test
    void aPageComesInAndACardIsTaken() {
        Page.Cards evo = S.evolve("Mage", 5, "Frost Bolt", Map.of(), Map.of());
        Page rows = PageScenes.at(PageScenes.evening(Rules.play(), S.data)).getFirst().page();
        List<String> wrong = new ArrayList<>();
        for (Page p : List.of(evo, rows)) {
            String id = p == evo ? "RpgC2" : "RpgStnAll";
            UICommandBuilder cmd = S.page(p, -1, null, S.band());
            double[] rests = new UiScreen(S.kit, cmd).rect(id, 1920, 1080);
            PageView.enter(cmd, S.kit, p, 0);
            double[] begins = new UiScreen(S.kit, cmd).rect(id, 1920, 1080);
            assertTrue(p == evo ? begins == null : Math.abs(begins[0] - rests[0] - PageView.BESIDE * Zoom.ALL) <= 1, "a card is not there yet, rows stand to the right");
            List<UICommandBuilder> sent = new ArrayList<>();
            Runner in = PageCue.enter(S.kit, p, 1000, sent::add, () -> true);
            for (long t = 1000; in.run(t); t += 33) assertTrue(t < 1000 + 2 * PageCue.IN, "it never ends");
            assertTrue(sent.size() >= 4 && sent.size() <= PageCue.STEPS, sent.size() + " steps");
            for (UICommandBuilder x : sent) UiCommands.check(S.kit, x, IDS, "the page's way in");
            PageView.enter(cmd, S.kit, p, 1);
            assertArrayEquals(rests, new UiScreen(S.kit, cmd).rect(id, 1920, 1080), 0.01, id);
        }
        int[] done = new int[1];
        UICommandBuilder[] last = new UICommandBuilder[1];
        Runner take = PageCue.take(S.kit, S.look, evo, 2, 0, false, x -> last[0] = x, () -> true, () -> done[0]++);
        long t = 0;
        while (take.run(t)) {
            assertEquals(0, done[0], "taken before it has stood");
            t += 33;
        }
        assertEquals(1, done[0]);
        long moves = PageView.moves(evo, false);
        assertTrue(moves > PageView.moves(evo, true) && t >= moves + PageCue.STAND && t < moves + PageCue.STAND + 100, t + " ms");
        UICommandBuilder cmd = S.page(evo, evo.tabs().size() + 2, null, S.band());
        PageView.taken(cmd, S.kit, S.look, evo, 2, moves, false);
        reads("a form taken", cmd, wrong);
        double[] at = new UiScreen(S.kit, cmd).rect("RpgC2", 1920, 1080);
        assertEquals(960, at[0] + at[2] / 2, 1, "in the middle");
        assertNull(new UiScreen(S.kit, cmd).rect("RpgC0", 1920, 1080));
        assertEquals("Frost Bolt is Splinterfrost now", PageView.now(evo, 2));
        // whoever leaves while it stands there has taken nothing
        Runner left = PageCue.take(S.kit, S.look, evo, 1, 0, false, x -> { }, () -> false, () -> done[0]++);
        assertFalse(left.run(5000));
        assertEquals(1, done[0]);
        for (Growth.Form f : S.growth.forms()) assertTrue(words(f.base + " is " + f.id + " now") <= 8, f.id);
        for (Growth.Card c : S.growth.cards()) assertTrue(words(c.id + " goes a step further") <= 8, c.id);
        none(wrong);
    }

    /**
     * What a number does: it raises a choice, takes the one that is raised, turns to another spell's forms, and on the spell whose forms
     * stand there already points them out, however often it is pressed. One press that is told twice (the key, then the hotbar's slot) counts once.
     */
    @Test
    void whatANumberDoesToAPage() {
        Page.Cards evo = S.evolve("Mage", 9, "Frost Bolt", Map.of(), Map.of());
        int on = evo.tab(), other = on == 0 ? 1 : 0, form = evo.tabs().size();
        assertEquals(Roadside.Does.TURN, Roadside.does(evo, other, -1, 0));
        for (int raised : new int[]{-1, form}) {
            assertEquals(Roadside.Does.POINT, Roadside.does(evo, on, raised, Roadside.AGAIN + 1));
            assertEquals(Roadside.Does.NOTHING, Roadside.does(evo, on, raised, 30));
        }
        assertEquals(Roadside.Does.RAISE, Roadside.does(evo, form, -1, 0));
        assertEquals(Roadside.Does.RAISE, Roadside.does(evo, form + 1, form, 0));
        assertEquals(Roadside.Does.NOTHING, Roadside.does(evo, form, form, 30));
        assertEquals(Roadside.Does.TAKE, Roadside.does(evo, form, form, Roadside.AGAIN + 1));
        Page rows = PageScenes.at(PageScenes.evening(Rules.play(), S.data)).getFirst().page();
        assertEquals(Roadside.Does.RAISE, Roadside.does(rows, 0, -1, 0));
        assertEquals(Roadside.Does.TAKE, Roadside.does(rows, 0, 0, Roadside.AGAIN + 1));
        assertEquals("Pick a spell, then what it becomes", S.evolve("Mage", 9, null, Map.of(), Map.of()).hint());
    }

    /** What is asked for shows itself: each card is lifted into its frame once, its number lit, one after the other; a row's number lights if it can be pressed. It ends as the page lay. */
    @Test
    void whatIsAskedForShowsItself() throws Exception {
        Page.Cards evo = S.evolve("Mage", 5, "Frost Bolt", Map.of(), Map.of());
        Page rows = PageScenes.at(PageScenes.evening(Rules.play(), S.data)).getFirst().page();
        Set<String> ids = UiCommands.ids(BattleHud.PAGES);
        List<String> wrong = new ArrayList<>();
        for (Page p : List.of(evo, rows)) {
            UiScreen lay = new UiScreen(S.kit, S.page(p, -1, null, S.band()));
            List<UICommandBuilder> sent = new ArrayList<>();
            Runner wave = PageCue.point(S.kit, p, 1000, sent::add, () -> true);
            long t = 1000;
            for (; wave.run(t); t += 33) assertTrue(t < 1000 + 2 * PageCue.POINT, "it never ends");
            assertTrue(t - 1000 >= PageCue.POINT * (PageCue.WAVE - 1) / PageCue.WAVE, t - 1000 + " ms");
            assertTrue(sent.size() >= 10 && sent.size() <= PageCue.WAVE, sent.size() + " steps");
            for (UICommandBuilder x : sent) UiCommands.check(S.kit, x, IDS, "what is asked for shows itself");
            List<String> lit = new ArrayList<>(), all = new ArrayList<>();
            if (p instanceof Page.Cards c) for (int i = 0; i < c.cards().size(); i++) all.add("RpgC" + i);
            else for (int i = 0; i < ((Page.Rows) p).rows().size(); i++) if (((Page.Rows) p).rows().get(i).open()) all.add("RpgT" + i);
            UICommandBuilder cmd = S.page(p, -1, null, S.band());
            for (int i = 1; i <= PageCue.WAVE; i++) {
                PageView.point(cmd, S.kit, p, i / (double) PageCue.WAVE);
                UiScreen now = new UiScreen(S.kit, cmd);
                for (String id : all) if (String.valueOf(now.at(id + "Key").props).contains("KeyOn_") && !lit.contains(id)) lit.add(id);
                if (i == PageCue.WAVE / 2) reads("what is asked for shows itself", cmd, wrong);
            }
            assertEquals(all, lit, "each in its turn");
            UiScreen end = new UiScreen(S.kit, cmd);
            for (String id : ids) assertEquals(lay.at(id).props, end.at(id).props, id + " lies as it lay");
        }
        none(wrong);
    }

    /** look.json kit.pages false: every question is on the bar again, and nothing at all is sent to an element of the pages, which are not there then. */
    @Test
    void switchedOffNothingIsSentToAPage() throws Exception {
        Look off = Look.load();
        java.lang.reflect.Field f = Look.class.getDeclaredField("look");
        f.setAccessible(true);
        ((com.google.gson.JsonObject) f.get(off)).getAsJsonObject("kit").addProperty("pages", false);
        assertFalse(off.pages());
        assertTrue(S.look.pages(), "they are on in the file");
        Set<String> without = UiCommands.ids(BattleHud.FILES);
        int[] n = new int[1];
        java.util.function.Consumer<Asks> bar = a -> {
            assertNull(Roadside.page(off, a));
            for (int raised = -1; raised < Math.min(BattleHud.KEYS, a.choices().size()); raised++) {
                UICommandBuilder cmd = new UICommandBuilder();
                Roadside.ask(cmd, S.kit, off, a, raised, raised == 0 ? "Not now" : null, S.band());
                UiCommands.check(S.kit, cmd, without, a.ask() + ", pages off");
                n[0]++;
            }
            for (float x : new float[]{-0.5f, 0, 0.3f}) assertEquals(Roadside.cellAt(S.kit, new float[]{x, 0.85f}, Math.min(BattleHud.KEYS, a.choices().size())), Roadside.at(S.kit, off, a, new float[]{x, 0.85f}));
        };
        PageScenes.walk(PageScenes.played(), S.data, 3, (j, a) -> bar.accept(a), t -> { });
        SimPlayer sim = new SimPlayer(PageScenes.played(), S.data);
        Road road = SaveScenes.road(PageScenes.played(), S.data, "coop", 3);
        while (road.step() != Road.Step.OVER) {
            if (road.step() != Road.Step.FIGHT) bar.accept(road);
            SaveScenes.step(road, sim);
        }
        assertTrue(n[0] > 300, n[0] + " questions on the bar");
        // and the pages' own elements are in no file the bar's HUD appends
        Set<String> pages = UiCommands.ids(BattleHud.PAGES);
        pages.retainAll(without);
        assertEquals(Set.of(), pages);
    }

    /** /rpg check 30 shows every page there is, in order, and nothing the client is not known to take. */
    @Test
    void theCheckShowsEveryPage() {
        List<String> wrong = new ArrayList<>();
        List<PageCheck.Shown> all = PageCheck.shows(S.kit, S.look);
        long before = 0;
        UICommandBuilder cmd = S.start();
        Set<String> roots = new HashSet<>();
        for (PageCheck.Shown s : all) {
            assertTrue(s.at() >= before, s.what() + " comes before what stands before it");
            before = s.at();
            UICommandBuilder one = new UICommandBuilder();
            s.draw().accept(one);
            UiCommands.check(S.kit, one, IDS, s.what());
            s.draw().accept(cmd);                       // one after the other on the same screen, as the client has them
            if (!s.what().matches(".*, \\d")) reads(s.what(), cmd, wrong);
            for (String r : List.of("RpgPickAll", "RpgStnAll", "RpgTellAll", "RpgEndPage", "RpgP1Eve")) if (new UiScreen(S.kit, cmd).rect(r, 1920, 1080) != null) roots.add(r);
        }
        assertEquals(5, roots.size(), roots.toString());
        assertTrue(before > 40_000 && before < 90_000, before + " ms");
        assertTrue(Checks.list().contains("30 the pages"), "/rpg check lists it");
        none(wrong);
    }

    // ------------------------------------------------------------------------------------------------- the night and the end

    @Test
    void theNightStandsBesideThePlates() {
        Journey j = PageScenes.evening(Rules.play(), S.data);
        List<PageView.Evening> all = PageView.evenings(S.kit, S.look, j.night(), PageScenes.BAND.length, s -> PageScenes.NAMES[s]);
        assertEquals(List.of("Still free", "Cooks for everyone", "Still free", "Keeps watch"), all.stream().map(PageView.Evening::text).toList());
        assertEquals(List.of(true, false, true, false), all.stream().map(PageView.Evening::free).toList());
        List<String> wrong = new ArrayList<>();
        UICommandBuilder cmd = S.start();
        PageView.evenings(cmd, S.kit, all);
        reads("the night", cmd, wrong);
        // the longest there is to say, and none
        cmd = S.start();
        PageView.evenings(cmd, S.kit, List.of(new PageView.Evening("Thing_Train", "Trains Spreading Fire", false), new PageView.Evening("Thing_Lookout", "Looks out for tomorrow", false),
                new PageView.Evening("Thing_Talk", "Talks with Barnaby", false), new PageView.Evening(null, "Still free", true)));
        reads("the longest night", cmd, wrong);
        PageView.evenings(cmd, S.kit, null);
        assertNull(new UiScreen(S.kit, cmd).rect("RpgP0Eve", 1920, 1080), "the night's pills go with the night");
        none(wrong);
    }

    /** A journey's first page: everyone the story knows, in its words, with a picture of their own for each thing they can do; and it comes in step by step to what it is. */
    @Test
    void theFirstPageReads() {
        List<String> wrong = new ArrayList<>();
        reads("the first page", S.first(-1), wrong);
        PageView.Four page = S.band(2);
        wrong.addAll(PageView.cut(S.kit, page));
        assertEquals("You play the Mage. Three walk with you.", page.line());
        assertTrue(S.kit.has(page.crest()), page.crest());
        for (dev.fragment.rpg.stage.Story.Hero h : dev.fragment.rpg.stage.Story.defaults().heroes()) {
            PageView.Walker w = page.walkers().getFirst();
            wrong.addAll(PageView.cut(S.kit, new PageView.Four(page.crest(), false, page.line(), List.of(new PageView.Walker(w.seat(), 1, -1, w.became(), h.line())), page.numbers(), page.doing())));
        }
        for (PageView.Walker w : page.walkers()) {
            assertEquals(3, w.became().size(), w.seat().name());
            java.util.Set<String> pictures = new java.util.HashSet<>();
            for (PageView.Became b : w.became()) {
                String p = b.picture().startsWith("Mini_") ? b.picture() : PageView.piece(S.kit, S.look, "Mini_", b.picture());
                assertTrue(S.kit.has(p) && !p.endsWith("_Strike"), w.seat().name() + ": " + b);
                pictures.add(p);
            }
            assertEquals(3, pictures.size(), "one picture twice: " + w.became());
        }
        // it comes in to the same page it is without coming in, whatever steps it is drawn in
        for (int tick : new int[]{45, 90, 400}) {
            UICommandBuilder all = S.start();
            PageView.four(all, S.kit, S.look, page);
            PageView.fourth(all, S.kit, page, -1, 0);
            long was = 0;
            for (long ms = tick; was < PageView.FOUR_IN; ms += tick) {
                long t = Math.min(ms, PageView.FOUR_IN);
                PageView.fourth(all, S.kit, page, was, t);
                was = t;
            }
            UiScreen done = new UiScreen(S.kit, all), still = new UiScreen(S.kit, S.first(-1));
            for (String id : List.of("RpgEndPage", "RpgEndCrest", "RpgE0", "RpgE1", "RpgE2", "RpgE3", "RpgE0F2", "RpgE3F2", "RpgEn0", "RpgEn2", "RpgEn2No"))
                assertArrayEquals(still.rect(id, 1920, 1080), done.rect(id, 1920, 1080), id + " in steps of " + tick);
        }
        none(wrong);
    }

    @Test
    void theEndOfARunReads() {
        List<String> wrong = new ArrayList<>();
        reads("won", S.end(true, 0), wrong);
        reads("lost early", S.end(false, 0), wrong);
        reads("lost late", S.end(false, 10), wrong);
        // nothing a hero has become is left out: played through, a run gives each as many forms as the page has room for at most
        int most = 0;
        for (long seed = 1; seed <= 12; seed++) for (PageView.Walker w : S.walkers(S.played(true, seed))) most = Math.max(most, w.became().size());
        assertTrue(most >= 4 && most <= PageView.BECAME, most + " forms on one hero, room for " + PageView.BECAME);
        // the most there can be: as many forms each as there is room for, the longest of them, and every number at three digits
        String[] longest = S.growth.forms().stream().map(f -> f.id).sorted((a, b) -> S.kit.places.width(b, 18) - S.kit.places.width(a, 18)).limit(PageView.BECAME).toArray(String[]::new);
        List<PageView.Walker> four = new ArrayList<>();
        for (String cls : PageScenes.BAND) four.add(new PageView.Walker(S.seat(cls), 15, 14, Arrays.stream(longest).map(f -> new PageView.Became(Page.FORM + f, f, "Pinning Shot")).toList()));
        UICommandBuilder cmd = S.start();
        PageView.end(cmd, S.kit, S.look, new PageView.Ending(true, "Every road there is lies behind you, and the four of you are still standing.", four,
                List.of(new String[]{"100", "stops behind you"}, new String[]{"100", "fights lost"}, new String[]{"100", "minutes on the road"}, new String[]{"100", "stages cleared"}), "You go home in a moment"));
        reads("the fullest end", cmd, wrong);
        none(wrong);
    }
}
