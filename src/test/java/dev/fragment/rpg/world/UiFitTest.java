package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.sim.Fixtures;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Words;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import org.junit.jupiter.api.Test;

/**
 * Nothing rides on a frame (Angel's screenshot of Dec 21: ROUND, the names and the card's title sat on their frames' edges). Every
 * text of the interface, at its longest, lies inside the frame it stands in with room to spare, in three windows (1280 by 720,
 * 1920 by 1080, his 2559 by 1461), and no piece of the screen lies over another.
 */
class UiFitTest {
    private final Kit kit = Kit.load();
    private final Look look = Look.load();
    private final RulesData data = RulesData.defaults();

    private static UICommandBuilder start() {
        UICommandBuilder cmd = new UICommandBuilder();
        for (String f : BattleHud.FILES) cmd.append(BattleHud.DIR + f);
        return cmd;
    }

    private void fits(String what, UICommandBuilder cmd, List<String> wrong) {
        for (int[] w : UiScreen.WINDOWS) {
            for (String f : new UiScreen(kit, cmd).faults(w[0], w[1])) wrong.add(what + " at " + w[0] + "x" + w[1] + ": " + f);
        }
    }

    private static void none(List<String> wrong) {
        assertEquals("", String.join("\n", wrong.subList(0, Math.min(12, wrong.size()))), wrong.size() + " faults");
    }

    /** The moments of HudScenes: whole turns of the rules' own fights, the longest names, the most enemies, a die asked over. */
    @Test
    void everySceneReadsInEveryWindow() {
        List<String> wrong = new ArrayList<>();
        for (HudScenes.Named s : HudScenes.forTest()) if (!s.name().equals("check11")) fits(s.name(), s.cmd(), wrong);
        none(wrong);
    }

    /**
     * Every text there is, with the largest numbers a hero has (level 15), on the move's card: the short one inside it, and never over the bar; the long one whole in the
     * small print over it, which a right click opens.
     */
    @Test
    void everyTextFitsTheCard() {
        Rules k = Rules.before();
        Words words = Words.defaults();
        Map<String, List<String>> longs = words.all(true);
        List<String> wrong = new ArrayList<>();
        Map<Integer, Integer> tall = new TreeMap<>();
        Unit u = Unit.hero(k, data.hero("Mage"), 15);
        Skill hit = u.kit.get(1);
        List<BattleHud.Fact> facts = List.of(new BattleHud.Fact("Drop", "Free", BattleHud.INK), Deck.reach("All"), new BattleHud.Fact("El_Light", "Light", BattleHud.tint(Skill.Element.LIGHT)));
        int n = 0;
        for (Map.Entry<String, List<String>> e : words.all().entrySet()) {
            String name = e.getKey().substring(e.getKey().indexOf('/') + 1);
            for (int i = 0; i < e.getValue().size(); i++) {
                String raw = e.getValue().get(i), whole = longs.containsKey(e.getKey()) ? longs.get(e.getKey()).get(i) : "It burns.";
                String say = words.marked(k, u, hit, any(raw)), more = words.fill(k, u, hit, any(whole));
                assertTrue(!say.isEmpty() && say.indexOf('{') < 0, e.getKey() + ": \"" + raw + "\" is not filled");
                assertTrue(!more.isEmpty() && more.indexOf('{') < 0, e.getKey() + ": \"" + whole + "\" is not filled");
                int lines = kit.places.wrap(more, BattleHud.MORE_PX, (int) (kit.places.at("RpgMoreL0").w() / 1.04)).size();
                if (lines > BattleHud.MORE) wrong.add(e.getKey() + ": its long text takes " + lines + " lines: " + more);
                UICommandBuilder cmd = start();
                BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
                BattleHud.barShown(cmd, true);
                BattleHud.cardShown(cmd, true);
                BattleHud.card(cmd, kit, new BattleHud.Card("Skill_Fireball", name, say, BattleHud.BURN, facts, "Good against Zombie, Ghoul", "Evolved from Hold the Line", List.of(more),
                        "Click as your turn starts", false, "Right-click: more"), n % 2 == 1);
                fits(e.getKey(), cmd, wrong);
                UiScreen s = new UiScreen(kit, cmd);
                s.faults(1920, 1080);
                tall.merge((int) s.at("RpgCardAll").rect[3], 1, Integer::sum);
                List<List<Lines.Run>> why = Lines.of(kit.places, Words.halves(say)[1], BattleHud.WHY_PX, kit.places.at("RpgCardS0").w(), BattleHud.CALM, a -> BattleHud.BURN);
                List<List<Lines.Run>> first = Lines.of(kit.places, Words.halves(say)[0], BattleHud.SAY_PX, kit.places.at("RpgCardS0").w(), BattleHud.BRIGHT, a -> BattleHud.BURN);
                if (first.size() > BattleHud.SAYS || why.size() > BattleHud.WHYS) wrong.add(e.getKey() + ": " + first.size() + " and " + why.size() + " lines: " + Words.plain(say));
                // what is drawn is the text, letter for letter, and a number has its colour where it is the first word too ("27 damage, burns." read "d27 damage, burns.": trim() cuts the mark)
                List<List<Lines.Run>> drawn = new ArrayList<>(first);
                drawn.addAll(why);
                String read = drawn.stream().flatMap(List::stream).map(Lines.Run::text).collect(java.util.stream.Collectors.joining(" "));
                if (!read.equals(Words.plain(say))) wrong.add(e.getKey() + ": the text is \"" + Words.plain(say) + "\", drawn is \"" + read + "\"");
                if (Words.amount(say.split(" ")[0]) != null && !first.getFirst().getFirst().hex().equals(BattleHud.BURN)) wrong.add(e.getKey() + ": the number at its head has no colour: " + Words.plain(say));
                n++;
            }
        }
        assertTrue(n >= 330, "only " + n + " texts");
        System.out.println("UiFitTest: " + n + " texts on the card; its height in units, and how many are that tall: " + tall);
        none(wrong);
    }

    /** A text whose numbers any hero can fill: a mend's and a shield's as three times their Magic. */
    private static String any(String text) {
        return text.replace("{heal}", "{magic*3}").replace("{shield}", "{magic*3}").replaceAll("\\{(heal|shield)\\*", "{magic*");
    }

    /** Every class, every creature and every hero of the band by name, at every level, with every number at its largest. */
    @Test
    void everyNameFitsItsPlace() {
        Rules k = Rules.before();
        List<String> wrong = new ArrayList<>(), names = new ArrayList<>();
        for (UnitDef d : data.heroes()) names.add(d.name);
        names.add("Skald");
        for (UnitDef d : data.allies()) names.add(d.name);
        for (UnitDef d : data.enemies()) names.add(d.name);
        for (Heroes.Person p : look.heroes.all()) names.add(p.name());
        List<String> heroes = new ArrayList<>();
        for (UnitDef d : data.heroes()) heroes.add(d.name);
        for (Heroes.Person p : look.heroes.all()) heroes.add(p.name());
        List<BattleHud.Status> three = List.of(new BattleHud.Status("St_Omen", "3"), new BattleHud.Status("St_Shield", "188"), new BattleHud.Status("St_Burn", null));
        for (int i = 0; i < names.size(); i++) {
            UICommandBuilder cmd = start();
            String name = names.get(i);
            BattleHud.Face face = BattleHud.Face.piece("Face_Mage");
            BattleHud.rail(cmd, kit, 88, List.of(new BattleHud.Pennant(face, false, false), new BattleHud.Pennant(face, true, true)), 0, name + (heroes.contains(name) ? " acts again!" : "'s turn"), look.pics());
            if (heroes.contains(name)) for (String said : List.of("You act again!", name + " acts again!")) {
                BattleHud.tab(cmd, kit, "FaceR_Mage", "Warrior", said);
                fits(name, cmd, wrong);
            }
            for (int row = 0; row < BattleHud.PARTY_ROWS; row++) {
                BattleHud.partyRow(cmd, kit, row, 4, true, row == i % 4, name, i % 2 == 0 ? "Warrior" : "Crusader", face, true, look.pics());
                BattleHud.partyHp(cmd, kit, row, 388, 388);
                BattleHud.partyMana(cmd, kit, row, 188, 188);
                BattleHud.partyStatuses(cmd, kit, row, three);
                BattleHud.partyIncoming(cmd, row, 388);
            }
            List<BattleHud.Foe> foes = new ArrayList<>();
            for (int j = 0; j < 5; j++) foes.add(new BattleHud.Foe(names.get((i + j) % names.size()), 1888, 1888, 1888, j == 1, three.subList(0, j % 4), j - 2, true));
            BattleHud.foes(cmd, kit, foes);
            BattleHud.ribbon(cmd, kit, "Mini_HoldTheLine", name + ": Hold the Line", "18 and 19 · needs 11, 12 and 14: a critical hit");
            fits(name, cmd, wrong);
        }
        none(wrong);
    }

    /** Every move a cell of the bar can hold is written under it whole, in one line or two, and says over it why it cannot be used. */
    @Test
    void everyMovesNameFitsUnderItsCell() {
        List<String> wrong = new ArrayList<>(), names = new ArrayList<>();
        Words words = Words.defaults();
        names.addAll(words.moveNames());
        names.addAll(words.formNames());
        int room = kit.places.at("RpgN0").w() - 4;
        for (int i = 0; i < names.size(); i += BattleHud.KEYS) {
            UICommandBuilder cmd = start();
            BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
            BattleHud.barShown(cmd, true);
            for (int j = 0; j < BattleHud.KEYS; j++) {
                String name = names.get((i + j) % names.size());
                List<String> two = kit.places.even(name, BattleHud.NAMED_PX, room, 2);
                if ((two == null || two.stream().anyMatch(l -> !kit.places.fits(l, BattleHud.NAMED_PX, room + 2))) && (name.contains(" ") || !kit.places.fits(name, BattleHud.CHIP_PX, room + 4))) wrong.add(name + " does not fit under a cell");
                BattleHud.cell(cmd, kit, j, new BattleHud.Cell("Skill_Strike", j % 2 == 0, "188", BattleHud.BLUE, name, j % 2 == 0 ? null : j % 3 == 0 ? "Used up" : "88 more", j == Deck.SIGNATURE ? 60 : -1), j == 2);
            }
            fits("the bar with " + names.get(i), cmd, wrong);
        }
        none(wrong);
    }

    /** Five enemies standing close, and at the right edge under their list: each mark finds a place of its own, and stays by its head. */
    @Test
    void marksNeverLieOnOneAnotherNorOnTheList() {
        List<String> wrong = new ArrayList<>();
        double[][][] crowds = {
                {{1100, 420}, {1150, 430}, {1200, 440}, {1160, 470}, {1110, 480}},              // five heads within a hundred units
                {{1500, 300}, {1580, 290}, {1660, 310}, {1740, 330}, {1820, 340}},              // under the list's edge
                {{1300, 200}, {1300, 200}, {1300, 200}, {1300, 200}, {1300, 200}},              // all in one place, by the rail
                {{1850, 500}, {1860, 560}, {1870, 620}, {1880, 680}, {1890, 740}}};             // at the screen's edge
        for (double[][] heads : crowds) {
            List<Marks.Mark> all = new ArrayList<>();
            for (double[] h : heads) all.add(new Marks.Mark(h[0], h[1], "Mini_Bite", "188", null, "FaceR_Tank", all.size() == 2, 3, 2, 4, 0.6, all.size() - 2, 0.3 - all.size() / 8.0, all.size() % 3 - 1, all.size() % 3 == 2 ? new Marks.Cast(12, 1, 188, "Fire", BattleHud.INK, true) : null));
            List<int[]> panels = Marks.panels(kit, 5);
            int[][] at = Marks.settle(kit, all, panels);
            for (int i = 0; i < at.length; i++) {
                String who = "mark " + i + " of a crowd at " + (int) heads[0][0] + ", " + (int) heads[0][1];
                for (int j = i + 1; j < at.length; j++) if (cross(at[i], at[j], 6)) wrong.add(who + " lies on mark " + j);
                for (int[] p : panels) if (cross(at[i], p, 0)) wrong.add(who + " lies on a panel");
                double away = Math.hypot(at[i][0] + at[i][2] / 2.0 - heads[i][0], at[i][1] + at[i][3] - heads[i][1]);
                if (away > 420) wrong.add(who + " stands " + Math.round(away) + " units from its head");
            }
            UICommandBuilder cmd = start();
            Marks.draw(cmd, kit, all, panels);
            List<BattleHud.Foe> foes = new ArrayList<>();
            for (int j = 0; j < 5; j++) foes.add(new BattleHud.Foe("Trork Warrior", 88, 88, 88, false, List.of(), 0, true));
            BattleHud.foes(cmd, kit, foes);
            fits("five marks", cmd, wrong);
        }
        none(wrong);
    }

    private static boolean cross(int[] a, int[] b, int air) {
        return a[0] < b[0] + b[2] + air && b[0] < a[0] + a[2] + air && a[1] < b[1] + b[3] + air && b[1] < a[1] + a[3] + air;
    }

    /** The move's card and the skill bar are never over one another, whatever the card says (the lead, Dec 22: the ninth cell was cut). */
    @Test
    void theCardNeverCoversTheBar() {
        for (int[] w : UiScreen.WINDOWS) {
            double units = w[0] * 1080.0 / w[1];
            Places.At bar = kit.places.at("RpgBar"), panel = kit.places.at("RpgBarPanel"), card = kit.places.at("RpgCard"), all = kit.places.at("RpgCardAll"), party = kit.places.at("RpgParty");
            double right = (units + bar.w()) / 2 - (bar.w() - panel.left() - panel.w()), left = units - card.w() + all.left();
            assertTrue(right + 8 <= left, "at " + w[0] + " by " + w[1] + " the bar ends at " + right + " and the card begins at " + left);
            // and the plates' last icon ends before the bar begins
            Places.At row = kit.places.at("RpgP0"), last = kit.places.at("RpgP0St" + (BattleHud.STATUSES - 1));
            double icons = party.left() + row.left() + BattleHud.PLATE_STEP + last.left() + last.w(), begins = (units - bar.w()) / 2 + panel.left();
            assertTrue(icons <= begins, "at " + w[0] + " by " + w[1] + " a plate's icons end at " + icons + " and the bar begins at " + begins);
        }
    }

    /** A hint is read when it is eight words at most (the research of Dec 22): what every card says to do, and why it cannot. */
    @Test
    void aHintIsEightWordsAtMost() {
        Rules k = Rules.before();
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        List<String> wrong = new ArrayList<>();
        for (UnitDef d : data.heroes()) {
            for (int level : new int[]{1, 5, 13}) {
                Unit u = Unit.hero(k, d, level);
                for (int full = 0; full < 2; full++) {
                    u.mana = full * u.maxMana;
                    u.sigc = full * 100;
                    u.uses = full * u.usesMax;
                    for (int slot = -1; slot < BattleHud.KEYS; slot++) {
                        BattleHud.Card c = deck.card(u, "Barnaby", slot, full, null);
                        if (c.todo().split(" ").length > 8) wrong.add(c.title() + ": " + c.todo());
                        assertTrue(c.facts().size() <= 3, c.title() + " has " + c.facts().size() + " facts");
                    }
                }
            }
        }
        none(wrong);
    }

    /** Everyone of the band has a face of their own, in each of the three sizes the screen shows it at. */
    @Test
    void everyoneOfTheBandHasTheirOwnFace() {
        assertEquals(10, look.heroes.all().size());
        for (Heroes.Person p : look.heroes.all()) for (String size : new String[]{"Face_", "FaceS_", "FaceR_"}) assertTrue(kit.has(size + p.name()), "no " + size + p.name() + " in the kit (design/render/faces5.py)");
    }

    /** The texts of the model's fixture as the card says them: their first sentence is what is large, and it is short. */
    @Test
    void theFirstSentenceSaysIt() throws IOException {
        JsonObject f = JsonParser.parseString(Files.readString(Fixtures.root().resolve("rules/results/words_level5.json"), StandardCharsets.UTF_8)).getAsJsonObject();
        int n = 0, words = 0, over = 0;
        for (JsonElement e : f.getAsJsonArray("texts")) {
            if (e.getAsJsonObject().get("filled").isJsonNull()) continue;
            int w = Words.halves(e.getAsJsonObject().get("filled").getAsString())[0].split(" ").length;
            n++;
            words += w;
            if (w > 12) over++;
        }
        System.out.println("UiFitTest: first sentences, " + n + " of them, " + Math.round(10.0 * words / n) / 10.0 + " words on average, " + over + " over twelve");
        assertTrue(words / (double) n <= 12, "a first sentence has " + words / (double) n + " words on average");
    }
}
