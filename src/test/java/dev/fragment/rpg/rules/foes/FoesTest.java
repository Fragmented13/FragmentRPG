package dev.fragment.rpg.rules.foes;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.SimPlayer;

import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.StringReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.function.Consumer;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** The lands' own file ({@link Foes}): what is in it, what is refused, and what the rules make of it. The tricks themselves are held by the model's scenes (rules.FoesScenesTest). */
class FoesTest {
    private static final RulesData D = RulesData.defaults();

    private static JsonObject file() {
        try (InputStreamReader r = new InputStreamReader(Foes.class.getClassLoader().getResourceAsStream(Foes.FILE), StandardCharsets.UTF_8)) {
            return JsonParser.parseReader(r).getAsJsonObject();
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
    }

    private static Rules lands() {
        Rules k = Rules.before();
        k.set("FOES", 2);
        return k;
    }

    @Test
    void theFileHasEveryTrickEveryLandAndEveryLine() {
        Foes f = Foes.defaults();
        Set<Trick> tricks = EnumSet.noneOf(Trick.class);
        for (Foes.Creature c : f.creatures()) {
            if (c.trick() != null) assertTrue(tricks.add(c.trick()), c.name() + " has a trick of its own");
            assertNotNull(D.enemy(c.name()), c.name());
            if (c.moves() != null && !c.old()) assertEquals(c.moves(), c.def().ai.stream().map(m -> m.skill.name).toList(), c.name() + "'s moves");
        }
        assertEquals(EnumSet.allOf(Trick.class), tricks, "a creature for every trick");
        assertEquals(36, f.creatures().size());
        assertEquals(42, f.rooms().size());
        for (Tricked.What w : Tricked.What.values()) {
            assertNotNull(f.say(w), w + " has a line");
            assertTrue(f.over(w).length() <= 22, w + " is read at a glance");
        }
    }

    /** The file with one fault is refused, and the reason names it. */
    private static void refused(String because, Consumer<JsonObject> fault) {
        JsonObject o = file();
        fault.accept(o);
        String why = assertThrows(IllegalArgumentException.class, () -> Foes.of(new StringReader(o.toString()), D), because).getMessage();
        assertTrue(why.contains(because), "\"" + because + "\" is not said in: " + why);
    }

    private static JsonObject named(JsonArray in, String key, String name) {
        for (var e : in) if (e.getAsJsonObject().get(key).getAsString().equals(name)) return e.getAsJsonObject();
        throw new IllegalArgumentException(name);
    }

    @Test
    void aFileWithAFaultIsRefused() {
        refused("Spider: trick juggles", o -> named(o.getAsJsonArray("creatures"), "name", "Spider").addProperty("trick", "juggles"));
        refused("Spider: colour", o -> named(o.getAsJsonArray("creatures"), "name", "Spider").addProperty("colour", "red"));
        refused("Spider: numbers missing", o -> named(o.getAsJsonArray("creatures"), "name", "Spider").remove("ward"));
        refused("Spider: element sand", o -> named(o.getAsJsonArray("creatures"), "name", "Spider").getAsJsonArray("weak").add("sand"));
        refused("Spider: text has 151 letters", o -> named(o.getAsJsonArray("creatures"), "name", "Spider").addProperty("text", "x".repeat(151)));
        refused("Spider: text asks for legs", o -> named(o.getAsJsonArray("creatures"), "name", "Spider").addProperty("text", "It has {legs} legs."));
        refused("old is for today's creatures alone", o -> named(o.getAsJsonArray("creatures"), "name", "Spider").addProperty("old", true));
        refused("no move Tap Dance", o -> named(o.getAsJsonArray("creatures"), "name", "Spider").getAsJsonArray("moves").add("Tap Dance"));
        refused("nobody has the move Silk Thread", o -> named(o.getAsJsonArray("creatures"), "name", "Spider").getAsJsonArray("moves").remove(1));
        refused("move {\"id\":\"Fangs\"", o -> named(o.getAsJsonArray("moves"), "id", "Fangs").addProperty("kind", "sings"));
        refused("room 1-1-1: Dragon", o -> named(o.getAsJsonArray("rooms"), "id", "1-1-1").getAsJsonArray("foes").add("Dragon"));
        refused("room 1-1-1: 5 stand at most", o -> {
            for (int i = 0; i < 3; i++) named(o.getAsJsonArray("rooms"), "id", "1-1-1").getAsJsonArray("foes").add("Wolf");
        });
        refused("land 1 has no room for day boss", o -> {
            JsonArray left = new JsonArray();
            for (var e : o.getAsJsonArray("rooms")) if (e.getAsJsonObject().get("land").getAsInt() != 1 || !e.getAsJsonObject().get("day").getAsString().equals("boss")) left.add(e);
            o.add("rooms", left);
        });
        refused("say and over differ", o -> o.getAsJsonObject("over").remove("cut"));
        refused("say has no line for cut", o -> {
            o.getAsJsonObject("over").remove("cut");
            o.getAsJsonObject("say").remove("cut");
        });
        refused("say cut: spider", o -> o.getAsJsonObject("say").addProperty("cut", "{spider} is cut"));
    }

    @Test
    void aNumberSetForAMeasurementStaysWithItsRules() {
        Rules k = lands();
        assertSame(Foes.defaults(), k.foes());
        double hp = k.foes().creature("Goblin Mace").hp();
        Rules other = k.copy();
        other.set("FO.Goblin_Mace.hp", 3);
        other.set("FO.Goblin_Mace.n.own", 0.5);
        other.set("FM.Great_Mace.mult", 2);
        assertEquals(3, other.foes().creature("Goblin Mace").hp());
        assertEquals(0.5, other.copy().foes().creature("Goblin Mace").num("own"));
        assertEquals(2, other.foes().move("Great Mace").mult);
        assertTrue(other.foes().move("Great Mace").omen, "the rest of the move is as it was");
        assertEquals(hp, k.foes().creature("Goblin Mace").hp(), "nobody else's changed");
        Stage st = Run.plan(k).get(12);
        Unit plain = Unit.enemy(k, D.enemy("Goblin Mace"), st, k.NORMAL, false, 1), big = Unit.enemy(other, D.enemy("Goblin Mace"), st, other.NORMAL, false, 1);
        assertEquals(3 / hp, big.maxHp / (double) plain.maxHp, 0.02);
        for (String wrong : List.of("FO.Nobody.hp", "FO.Goblin_Mace.luck", "FM.Nothing.mult", "FM.Great_Mace.colour", "FO.hp")) {
            assertThrows(IllegalArgumentException.class, () -> k.copy().set(wrong, 1), wrong);
        }
    }

    /** What joins is made as who brought it was: at its stage, for its band, and with whatever the journey has put on its blows since. */
    @Test
    void whatJoinsIsAsStrongAsWhoBroughtIt() {
        Rules k = lands();
        Stage st = Run.plan(k).get(22);
        Unit plain = Unit.enemy(k, D.enemy("Void Crawler"), st, k.NORMAL, false, 4), larva = Unit.enemy(k, D.enemy("Void Larva"), st, k.NORMAL, false, 4);
        larva.power *= 1.5;
        larva.magic *= 1.5;
        List<Unit> side = List.of(larva, Unit.enemy(k, D.enemy("Wolf"), st, k.NORMAL, false, 4));
        Fight f = new Fight(k, D, List.of(Unit.hero(k, D.hero("Tank"), 12)), side, new Rng(5), null, null);
        Unit c = Between.join(f.ring(), "Void Crawler", larva, 1.0, false, true);
        assertEquals(1.5 * plain.power, c.power, 1e-9);
        assertEquals(1.5 * plain.magic, c.magic, 1e-9);
        assertEquals(plain.maxHp, c.hp);
        assertEquals(larva.order, c.order);
        assertEquals(3, c.slot, "the next free number");
        assertSame(f.foes, c.team);
        assertTrue(f.foes.contains(c) && c.intents.isEmpty(), "it stands there, and shows a move when the next round starts");
        larva.power = 0;                    // one whose blows are nothing brings one whose blows are nothing
        assertEquals(0, Between.join(f.ring(), "Void Crawler", larva, 0.5, false, true).power);
        assertEquals(1, f.result.tricks.size());
    }

    /** One that splits as it falls does so once: called back, it does not again. */
    @Test
    void whoIsCalledBackSplitsNoMore() {
        Rules k = lands();
        Stage st = Run.plan(k).get(22);
        Unit she = Unit.enemy(k, D.enemy("Void Necromancer"), st, k.NORMAL, false, 4), wolf = Unit.enemy(k, D.enemy("Wolf"), st, k.NORMAL, false, 4);
        wolf.affix = Unit.Affix.SPLITTING;
        Fight f = new Fight(k, D, List.of(Unit.hero(k, D.hero("Tank"), 12)), List.of(she, wolf), new Rng(5), null, null);
        wolf.hp = 0;
        wolf.gone = true;
        Tricks.fell(wolf);
        assertEquals(List.of(wolf), f.ring().fallen);
        assertNull(Tricks.begins(she, k.foes().move("Call Back"), null, f.rng), "that was all of her turn");
        assertEquals((wolf.maxHp + 1) / 2, wolf.hp);
        assertTrue(wolf.called && !wolf.gone && wolf.affix == null);
        assertEquals(1, wolf.slot - she.slot, "where it stood");
    }

    /** Spores are never laid where nobody stands; and one that cowers is up again whoever hurt it. */
    @Test
    void sporesGoWhereSomebodyStandsAndHurtWakes() {
        Rules k = lands();
        Stage st = Run.plan(k).get(2);
        Unit spirit = Unit.enemy(k, D.enemy("Root Spirit"), st, k.NORMAL, false, 4), scrapper = Unit.enemy(k, D.enemy("Goblin Scrapper"), st, k.NORMAL, false, 4);
        Fight f = new Fight(k, D, List.of(Unit.hero(k, D.hero("Tank"), 1)), List.of(spirit, scrapper), new Rng(5), null, null);
        for (int i = 0; i < 6; i++) {
            if (Tricks.shows(spirit, f.party, f.foes, f.rng).skill.name.equals("Spore Cloud")) assertEquals("front", spirit.tk.what, "nobody stands behind");
        }
        scrapper.cower = 1;
        Between.ownHarm(scrapper, 0.25, null);
        assertEquals(0, scrapper.cower);
        assertEquals(scrapper.maxHp - Math.round(0.25 * scrapper.maxHp), scrapper.hp, 1);
        assertNull(Tricks.word(scrapper), "it is not scared any more");
    }

    /** With FOES 0, the default everywhere, a creature is today's: no trick, no state, today's numbers. */
    @Test
    void withTheSwitchOffNothingIsGiven() {
        for (Rules k : List.of(Rules.defaults(), Rules.before())) {
            assertEquals(0, k.FOES, "off until the lead turns it on");
            Stage st = Run.plan(k).get(8);
            Unit chief = Unit.enemy(k, D.enemy("Trork Chieftain"), st, k.BOSS, true, 1);
            assertNull(chief.trk);
            assertNull(chief.tk);
            assertNull(chief.madeAt);
            Rules on = k.copy();
            on.set("FOES", 2);
            Unit his = Unit.enemy(on, D.enemy("Trork Chieftain"), st, on.BOSS, true, 1);
            assertEquals(Trick.KNEEL, his.trk);
            assertEquals(k.foes().creature("Trork Chieftain").hp(), his.maxHp / (double) chief.maxHp, 0.01);
        }
    }

    /** No room of a land and day comes twice in a run while another is left, and each stage has a room of its own day. */
    @Test
    void aRunMeetsARoomOnce() {
        Rules k = lands();
        for (int seed = 1; seed <= 20; seed++) {
            Rng rng = new Rng(seed);
            List<String> met = new ArrayList<>();
            for (Stage st : Run.plan(k)) {
                int before = met.size();
                List<Unit> foes = Run.encounter(k, D, st, rng, 4, met);
                assertEquals(before + 1, met.size());
                Foes.Room r = k.foes().rooms().stream().filter(x -> x.id().equals(met.get(before))).findFirst().orElseThrow();
                assertEquals(st.act, r.land());
                assertEquals(Foes.dayOf(st), r.day());
                assertEquals(r.foes(), foes.stream().map(u -> u.name).toList());
                assertEquals(st.kind != Stage.Kind.NORMAL, foes.get(0).big);
            }
            assertEquals(met.size(), new TreeSet<>(met).size(), "seed " + seed + ": " + met);
        }
    }

    /** A run saved between two fights goes on as it would have: the rooms it has met are saved with it. */
    @Test
    void aSavedRunKnowsWhichRoomsItHasMet() {
        Rules k = lands();
        for (int seed = 1; seed <= 6; seed++) {
            Run a = run(k, seed);
            SimPlayer player = new SimPlayer(k, D);
            for (int i = 0; i < 4 && !a.over(); i++) stage(a, player);
            JsonObject saved = a.toJson();
            assertTrue(saved.getAsJsonArray("rooms").size() >= 3, saved.toString());
            Run b = Run.fromJson(k, D, JsonParser.parseString(saved.toString()).getAsJsonObject());
            assertEquals(saved, b.toJson());
            while (!a.over()) stage(a, player);
            while (!b.over()) stage(b, player);
            assertEquals(a.toJson(), b.toJson(), "seed " + seed);
        }
        assertTrue(!run(Rules.before(), 1).toJson().has("rooms"), "a run with today's enemies saves nothing new");
    }

    /** One stage of a run, its fight and the rest after it (as {@link Run#play} goes round). */
    private static void stage(Run r, SimPlayer player) {
        Run.Door[] two = r.doors();
        r.settle(player);
        Fight f = r.enter(two == null ? Run.Door.PLAIN : player.door(r, two[0], two[1]), null);
        f.play(player);
        r.done(f);
        r.settle(player);
        if (!r.resting()) return;
        r.rest(r.feast() ? Run.Rest.CAMP : player.rest(r));
        r.settle(player);
        player.drinks(r);
        r.walk();
    }

    private static Run run(Rules k, long seed) {
        return new Run(k, D, List.of(D.hero("Tank"), D.hero("Warrior"), D.hero("Mage"), D.hero("Healer")), List.of(), new Rng(seed), 2);
    }

    /** The game plays growth with today's enemies at fair sizes; the lands' come by one word, with every number that belongs to them. */
    @Test
    void theirNumbersComeWithTheirWord() {
        Rules before = Rules.before(), play = Rules.play(), foes = Rules.play();
        foes.lay("foes");
        assertEquals("0 0 0 0.0", before.GROWTH + " " + before.FOES + " " + before.AIM_SPREAD + " " + before.WOUNDS);
        assertEquals("2 0 1 0.0", play.GROWTH + " " + play.FOES + " " + play.AIM_SPREAD + " " + play.WOUNDS);
        assertEquals("2 2 1 1.0", foes.GROWTH + " " + foes.FOES + " " + foes.AIM_SPREAD + " " + foes.WOUNDS);
        for (String key : List.of("FOE1", "FOE2", "FOE3")) assertTrue(rd(play, key) < rd(before, key) && rd(foes, key) > rd(play, key), key);
        for (String key : List.of("FOEHP1", "FOEHP2", "FOEHP3")) assertTrue(rd(play, key) > rd(before, key), key);
        assertTrue(rd(foes, "FOEHP1") > rd(play, "FOEHP1"), "sturdier in the first land");
        for (String key : List.of("FOEHP2", "FOEHP3")) assertTrue(rd(foes, key) < rd(play, key), key + ": less after it, since they stand there by five (Dec 23)");
        assertEquals("1.0 1.0 2.0", before.LAST + " " + play.LAST + " " + foes.LAST, "the last one standing counts double in the lands alone");
        assertTrue(rd(foes, "FOEHP_ally") < 0 && rd(before, "FOEHP_ally") == 0);
        assertThrows(IllegalArgumentException.class, () -> Rules.switched("fireworks", true));
    }

    private static double rd(Rules k, String key) {
        return k.RD.get(key, Double.NaN);
    }
}
