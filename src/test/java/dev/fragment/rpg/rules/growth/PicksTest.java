package dev.fragment.rpg.rules.growth;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Fixtures;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** The questions between the fights asked hero by hero ({@link Picks#first}): in any order, as the model's growth.Asked asks them, draw for draw. */
class PicksTest {
    private static final Rules K = Rolling.rules();
    private static final RulesData D = RulesData.defaults();
    private static final long STEP = 0x9E3779B97F4A7C15L;

    /** A band that stands there, its questions, and how often the stream was drawn from. */
    private static final class Band {
        final List<Unit> party = new ArrayList<>();
        final long seed;
        final Rng rng;
        Picks p;

        Band(int level, long seed, List<String> classes) {
            this.seed = seed;
            rng = new Rng(seed);
            for (String c : classes) party.add(Unit.hero(K, D.hero(c), level));
            p = new Picks(K, D.growth(), rng, () -> party);
            for (int s = 0; s < party.size(); s++) p.dress(party.get(s), s);
        }

        long draws() {
            long n = 0;
            for (long s = seed; s != rng.state(); s += STEP) n++;
            return n;
        }

        /** Through a file and back. */
        void saved() {
            JsonObject o = JsonParser.parseString(p.toJson().toString()).getAsJsonObject();
            List<String> lost = new ArrayList<>();
            p = new Picks(K, D.growth(), rng, () -> party);
            p.read(o, lost);
            assertTrue(lost.isEmpty(), lost.toString());
            p.resume();
        }

        String at() {
            return p.asked() + (p.evolving() != null ? " form" : p.offer() != null ? " " + p.offer().level() : "") + ", " + draws() + " draws";
        }
    }

    /** The model's check by hand (check_growth_d20.py, one_after_another): who holds nothing is dealt with three draws, who holds a card with a step left with four. */
    @Test
    void oneAfterAnother() {
        for (boolean files : new boolean[]{false, true}) {
            Band b = new Band(3, 42, List.of("Tank", "Warrior", "Mage", "Healer"));
            Runnable saved = files ? b::saved : () -> { };
            b.p.firstCard(3);
            assertEquals("0 3, 3 draws", b.at());
            List<String> tank = b.p.offer().cards();
            assertTrue(b.p.first(2));
            saved.run();
            assertEquals("2 3, 6 draws", b.at(), "the Mage is put first: hers are dealt");
            b.p.levels(3, 4);
            assertEquals("2 3, 6 draws", b.at(), "another level is due: nothing is drawn for it yet");
            b.p.take(0, true);
            saved.run();
            assertEquals("2 4, 10 draws", b.at(), "all of hers in a row");
            assertEquals(List.of(true, true, true, true), List.of(b.p.waits(0), b.p.waits(1), b.p.waits(2), b.p.waits(3)));
            b.p.take(0, true);
            assertEquals("0 3, 10 draws", b.at(), "then by the seats, and nothing is drawn");
            assertEquals(tank, b.p.offer().cards(), "the cards that lay before him");
            assertFalse(b.p.waits(2));
            b.p.first(3);
            List<String> healer = b.p.offer().cards();
            saved.run();
            assertEquals("3 3, 13 draws", b.at());
            b.p.first(0);
            assertEquals("0 3, 13 draws", b.at());
            assertEquals(tank, b.p.offer().cards());
            b.p.take(1, true);
            saved.run();
            assertEquals("0 4, 17 draws", b.at());
            List<String> late = b.p.offer().cards();
            b.p.first(3);
            assertEquals(healer, b.p.offer().cards(), "hers have waited too");
            assertFalse(b.p.first(2), "she has nothing left");
            assertEquals("0 4, 17 draws", b.at());
            assertEquals(late, b.p.offer().cards());
            while (b.p.asks()) b.p.take(0, true);
            b.p.inOrder();
            assertEquals(-1, b.p.whose());
            assertFalse(b.p.toJson().has("first"), "nothing is left of it in the save");
        }
    }

    /** ... of its second half: a form comes before a card where a hero was put first; in seat order both kinds are open at once, as they always were. */
    @Test
    void aFormBeforeACard() {
        Band b = new Band(5, 43, List.of("Tank", "Warrior", "Mage", "Healer"));
        b.p.big();
        b.p.levels(5, 6);
        assertEquals("0 form, 3 draws", b.at());
        List<String> tank = b.p.offer().cards();
        b.p.first(1);
        assertEquals("1 form, 3 draws", b.at());
        assertNull(b.p.offer());
        takesForm(b);
        assertEquals("1 6, 6 draws", b.at());
        b.p.take(0);
        assertEquals("0 form, 6 draws", b.at());
        takesForm(b);
        assertEquals("0 6, 6 draws", b.at());
        assertEquals(tank, b.p.offer().cards());
    }

    private static void takesForm(Band b) {
        String spell = b.p.evolving().spells().getFirst();
        b.p.become(spell, b.p.evolving().forms().get(spell).getFirst());
    }

    /** Bands made by lot, put first in any order, to and fro (growth_asked.jsonl): every question is the model's, every second band's through a file and back after each. */
    @Test
    void anyOrderIsTheModels() {
        int questions = 0, bands = 0;
        for (String line : Fixtures.lines("rules", "results", "d20", "growth_asked.jsonl")) {
            JsonObject o = JsonParser.parseString(line).getAsJsonObject();
            int lv = o.get("lv").getAsInt();
            boolean worn = o.get("worn").getAsBoolean(), files = bands++ % 2 == 1;
            Band b = new Band(lv, o.get("seed").getAsLong(), Move.words(o.get("band")));
            JsonObject save = new JsonObject(), taken = new JsonObject();
            for (int s = 0; s < 4; s++) {
                JsonObject t = new JsonObject();
                t.add("forms", o.getAsJsonArray("forms").get(s));
                JsonArray cards = new JsonArray();
                for (JsonElement c : o.getAsJsonArray("cards").get(s).getAsJsonArray()) {
                    JsonObject x = new JsonObject();
                    x.add("id", c.getAsJsonArray().get(0));
                    x.add("step", c.getAsJsonArray().get(1));
                    cards.add(x);
                }
                t.add("cards", cards);
                taken.add(Integer.toString(s), t);
            }
            save.add("taken", taken);
            save.addProperty("looks", 1000);
            b.p.read(save, new ArrayList<>());
            for (int s = 0; s < 4; s++) b.p.dress(b.party.get(s), s);
            for (JsonElement e : o.getAsJsonArray("ops")) {
                JsonArray op = e.getAsJsonArray().get(0).getAsJsonArray();
                switch (op.get(0).getAsString()) {
                    case "big" -> b.p.big();
                    case "level" -> b.p.firstCard(op.get(1).getAsInt());
                    case "first" -> b.p.first(op.get(1).getAsInt());
                    case "become" -> b.p.become(op.get(1).getAsString(), op.get(2).getAsString());
                    case "again" -> b.p.lookAgain();
                    default -> b.p.take(op.get(1).getAsInt(), worn);
                }
                if (files) b.saved();
                JsonElement q = e.getAsJsonArray().get(1);
                if (q.isJsonNull()) {
                    assertFalse(b.p.asks(), line);
                    continue;
                }
                questions++;
                JsonArray want = q.getAsJsonArray();
                assertEquals(want.get(1).getAsInt(), b.p.asked(), op + " in " + line);
                assertTrue(b.p.waits(b.p.asked()));
                if (want.get(0).getAsString().equals("form")) assertEquals(Move.words(want.get(2)), b.p.evolving().spells(), op + " in " + line);
                else {
                    assertEquals(want.get(2).getAsInt(), b.p.offer().level(), op + " in " + line);
                    assertEquals(Move.words(want.get(3)), b.p.offer().cards(), op + " in " + line);
                }
            }
            assertEquals(o.get("draws").getAsLong(), b.draws(), line);
        }
        System.out.println("PicksTest: " + bands + " bands asked hero by hero as in the model, " + questions + " questions");
    }
}
