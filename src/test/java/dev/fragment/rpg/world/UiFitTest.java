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
        List<BattleHud.Fact> facts = List.of(Deck.reach("All"), new BattleHud.Fact("El_Light", "", BattleHud.INK));
        int n = 0, two = 0;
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
                BattleHud.card(cmd, kit, new BattleHud.Card("Skill_Fireball", name, say, BattleHud.BURN, new BattleHud.Fact("Drop", "88", BattleHud.BLUE), facts, List.of(more), null, List.of()), n % 2 == 1);
                fits(e.getKey(), cmd, wrong);
                UiScreen s = new UiScreen(kit, cmd);
                s.faults(1920, 1080);
                tall.merge((int) s.at("RpgCardAll").rect[3], 1, Integer::sum);
                List<List<Lines.Run>> lines2 = Lines.of(kit.places, say, BattleHud.SAY_PX, kit.places.at("RpgCardS0").w(), BattleHud.BRIGHT, a -> BattleHud.BURN);
                if (lines2.size() > 3) wrong.add(e.getKey() + ": " + lines2.size() + " lines: " + Words.plain(say));
                two += lines2.size() <= 2 ? 1 : 0;
                n++;
            }
        }
        assertTrue(n >= 330, "only " + n + " texts");
        System.out.println("UiFitTest: " + n + " texts on the card; its height in units, and how many are that tall: " + tall + "; " + two + " in two lines or one");
        assertTrue(two >= 0.98 * n, two + " of " + n + " texts take two lines at the most");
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
            BattleHud.rail(cmd, kit, 88, List.of(new BattleHud.Pennant(face, false, false), new BattleHud.Pennant(face, true, true)), 0, look.pics());
            BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
            BattleHud.barShown(cmd, true);
            BattleHud.who(cmd, kit, "FaceM_Mage", "Warrior", name);                              // (whoever has the turn may be a friend with a creature's name: cut to what the cloth holds)
            if (heroes.contains(name)) {
                assertTrue((name + " acts again!").length() <= Input.CALL, name + " acts again!");
                UICommandBuilder again = start();
                BattleHud.ribbon(again, kit, null, name + " acts again!", null);
                fits(name + " acts again", again, wrong);
            }
            for (int row = 0; row < BattleHud.PARTY_ROWS; row++) {
                BattleHud.partyRow(cmd, kit, row, 4, true, row == i % 4, row == 0, face, true, look.pics());
                BattleHud.partyHp(cmd, kit, row, 388, 388);
                BattleHud.partyMana(cmd, kit, row, 188, 188);
                BattleHud.partyStatuses(cmd, row, three);
                BattleHud.partyIncoming(cmd, kit, row, 388);
            }
            BattleHud.boss(cmd, kit, new BattleHud.Boss("TrorkChieftain", i % 2 == 0 ? "Trork Chieftain" : "Voidtaken Bear", 1888, 1888, 1888, i % 3 == 0, three, true, 0.5, i % 2 == 0, "Bloat", 2, 5));
            // the enemy under the pointer, by every name there is, with everything that can stand beside it
            Marks.Mark mark = new Marks.Mark(1700, 700, "Skull", true, "188", "Glass", 3, 4, 6, 0.6, 0.2, 1);
            Marks.Look open = new Marks.Look(name, 1288, 0.6, mark, new Marks.Cast(12, 1, 188, "Fire", BattleHud.INK, 1, true), List.of(new Marks.Ill("St_Burn", "Burning"), new Marks.Ill("St_Shield", "Shield 188"), new Marks.Ill("St_Regenerating", "Heals itself"), new Marks.Ill("St_Stagger", "Staggered")), "Holds: Skeleton Archer");
            int[][] at = Marks.settle(kit, List.of(mark), Marks.panels(kit, true));
            Marks.draw(cmd, kit, List.of(mark), at, 0, open, Marks.beside(at[0], Marks.size(kit, open), Marks.panels(kit, true), null, List.of()));
            BattleHud.ribbon(cmd, kit, "Mini_HoldTheLine", name + ": Hold the Line", "18 and 19 · needs 11, 12 and 14: a critical hit");
            fits(name, cmd, wrong);
        }
        none(wrong);
    }

    /** Every move's name fits its card whole, cut in gold or live; and every number a cell can show fits the cell. */
    @Test
    void everyMovesNameFitsItsCard() {
        List<String> wrong = new ArrayList<>(), names = new ArrayList<>();
        Words words = Words.defaults();
        names.addAll(words.moveNames());
        names.addAll(words.formNames());
        names.addAll(List.of("Turn the die over?", "Second Sight", "Thread Turner"));
        int room = kit.places.at("RpgCardTitle").w();
        for (String name : names) if (!kit.has("Word_" + Kit.key(name)) && !kit.places.fits(name, BattleHud.NUMB, (int) (room / Lines.CLIENT))) wrong.add(name + " does not fit its card");
        for (int i = 0; i < 12; i++) {
            UICommandBuilder cmd = start();
            BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
            BattleHud.barShown(cmd, true);
            for (int j = 0; j < BattleHud.KEYS; j++) BattleHud.cell(cmd, kit, j, new BattleHud.Cell("Skill_Strike", j % 2 == 0, "188", BattleHud.BLUE, "Strike", j % 2 == 0 ? null : (i + j) % 3 == 0 ? "Lv 15" : "88 more", j == Deck.SIGNATURE ? 60 : -1), j == i % 9);
            fits("the bar", cmd, wrong);
        }
        none(wrong);
    }

    /** Five enemies standing close, at the right edge, by the turn order, under a boss's plate: each mark finds a place of its own, on no panel, and stays by its head; and so does the one that opens. */
    @Test
    void marksNeverLieOnOneAnotherNorOnAPanel() {
        List<String> wrong = new ArrayList<>();
        double[][][] crowds = {
                {{1100, 420}, {1150, 430}, {1200, 440}, {1160, 470}, {1110, 480}},              // five heads within a hundred units
                {{1500, 300}, {1580, 290}, {1660, 310}, {1740, 330}, {1820, 340}},              // under the list's edge
                {{1300, 200}, {1300, 200}, {1300, 200}, {1300, 200}, {1300, 200}},              // all in one place, by the rail
                {{1850, 500}, {1860, 560}, {1870, 620}, {1880, 680}, {1890, 740}}};             // at the screen's edge
        for (double[][] heads : crowds) {
            List<Marks.Mark> all = new ArrayList<>();
            for (double[] h : heads) all.add(new Marks.Mark(h[0] / Zoom.ALL, h[1] / Zoom.ALL, all.size() == 2 ? "Skull" : "Blade", true, "188", all.size() == 2 ? "Glass" : null, 3, 2, all.size() == 2 ? 4 : 0, 0.6, 0.3 - all.size() / 8.0, 0));
            List<int[]> panels = Marks.panels(kit, true);
            int[][] at = Marks.settle(kit, all, panels);
            for (int i = 0; i < at.length; i++) {
                String who = "mark " + i + " of a crowd at " + (int) heads[0][0] + ", " + (int) heads[0][1];
                for (int j = i + 1; j < at.length; j++) if (cross(at[i], at[j], Marks.AIR - 1)) wrong.add(who + " lies on mark " + j);
                for (int[] p : panels) if (cross(at[i], p, 0)) wrong.add(who + " lies on a panel");
                double away = Math.hypot(at[i][0] + at[i][2] / 2.0 - heads[i][0] / Zoom.ALL, at[i][1] + at[i][3] - heads[i][1] / Zoom.ALL) * Zoom.ALL;
                if (away > 200) wrong.add(who + " stands " + Math.round(away) + " of the client's units from its head");
                Marks.Look l = new Marks.Look("Trork Doctor Witch", 288, 0.6, all.get(i), new Marks.Cast(12, 0, 24, "Ice", BattleHud.INK, 0, false), List.of(new Marks.Ill("St_Burn", "Burning")), "Door: 3 hits");
                int[] open = Marks.beside(at[i], Marks.size(kit, l), panels, null, List.of());
                for (int[] p : panels) if (cross(open, p, 0)) wrong.add(who + " opens over a panel");
                UICommandBuilder cmd = start();
                Marks.draw(cmd, kit, all, at, i, l, open);
                BattleHud.boss(cmd, kit, new BattleHud.Boss("TrorkChieftain", "Trork Chieftain", 40, 60, 40, false, List.of(), true, 0.5, false, null, 0, 0));
                fits("five marks", cmd, wrong);
            }
        }
        none(wrong);
    }

    private static boolean cross(int[] a, int[] b, int air) {
        return a[0] < b[0] + b[2] + air && b[0] < a[0] + a[2] + air && a[1] < b[1] + b[3] + air && b[1] < a[1] + a[3] + air;
    }

    /**
     * The groups of a fight keep their air (the measure of 43 games, Dec 25): 24 of the client's units to the window's edge and 12 between the card and its bar; and in no window does the card, the
     * bar, a member's plate with all that stands beside it, the turn order or a boss's plate come nearer to another than that. The raised cell stands up inside its bar.
     */
    @Test
    void theGroupsKeepTheirAir() {
        double z = Zoom.ALL;
        for (int[] w : new int[][]{{1280, 720}, {1920, 1080}, {2559, 1461}, {2480, 1440}, {1680, 1050}}) {
            double units = w[0] * 1080.0 / w[1];
            Places p = kit.places;
            int[] panel = p.screen("RpgBarPanel"), card = p.screen("RpgCardAll"), pic = p.screen("RpgCardPic"), who = p.screen("RpgWho"), cell = p.screen("RpgK0"), rail = p.screen("RpgRail"), boss = p.screen("RpgBossPlate"), party = BattleHud.partyRect(kit, 0, 4);
            int pad = (int) Math.round(kit.get("Slab").pad()), far = (int) Math.round(kit.get("BossPlate_Great").pad());                    // (a frame is laid its shadow's room larger)
            panel = new int[]{panel[0] + pad, panel[1] + pad, panel[2] - 2 * pad, panel[3] - 2 * pad};
            boss = new int[]{boss[0] + far, boss[1] + far, boss[2] - 2 * far, boss[3] - 2 * far};
            double middle = (units - 1920) / 2, right = units - 1920;
            assertEquals(24, 1080 - (panel[1] + panel[3]) * z, 1, "the bar's foot");
            assertEquals(12, (panel[1] - card[1] - card[3]) * z, 1, "between the card and the bar");
            assertTrue(cell[1] - BattleHud.CELL_UP >= panel[1] - 1, "the raised cell stands out of its bar");
            assertEquals(24, party[0] * z, 1, "the plates' left edge");
            assertTrue(1920 - (boss[0] + boss[2]) * z >= 22, "the boss's right edge");
            double plates = party[0] * z + (party[2]) * z, begins = middle + Math.min(who[0], pic[0]) * z;
            assertTrue(begins - plates >= 24, "at " + w[0] + " by " + w[1] + " a plate with all beside it ends at " + plates + ", the bar's group begins at " + begins);
            double row = 57 + 7 * 49 + 36, over = middle + 960 + row / 2 + 9, plate = right + boss[0] * z;                              // (eight pennants and the round's stone)
            assertTrue(plate - over >= 24, "at " + w[0] + " by " + w[1] + " the turn order ends at " + over + ", the boss's plate begins at " + plate);
            assertTrue(rail[1] == 0);
        }
    }

    /** What a fight says at rest while he chooses (at most 20 words: we had 73): the move's name and its line, whose turn it is, the boss's name. Counted on the turns of HudScenes. */
    @Test
    void aFightAtRestSaysAFewWords() {
        java.util.Set<String> turns = java.util.Set.of("turn_mage", "turn_healer", "turn_mend", "turn_told", "turn_four", "turn_high", "boss_new", "boss_told", "boss_rages", "boss_mini", "boss_golem", "refused");
        int seen = 0, most = 0;
        for (HudScenes.Named s : HudScenes.forTest()) {
            if (!turns.contains(s.name())) continue;
            UiScreen screen = new UiScreen(kit, s.cmd());
            screen.faults(1920, 1080);
            List<String> said = screen.texts().stream().flatMap(t -> java.util.Arrays.stream(t.split("\\s+"))).filter(t -> t.matches(".*[A-Za-z]{2,}.*")).toList();
            int baked = screen.baked().stream().mapToInt(b -> b.replaceAll("([a-z])([A-Z])", "$1 $2").split(" ").length).sum();
            int words = said.size() + baked;
            most = Math.max(most, words);
            assertTrue(words <= 20, s.name() + " says " + words + " words: " + said + " and " + screen.baked());
            seen++;
        }
        assertEquals(turns.size(), seen);
        System.out.println("UiFitTest: a fight at rest says " + most + " words at the most");
    }

    /** Everyone of the band has a face of their own, in each of the four sizes the screen shows it at. */
    @Test
    void everyoneOfTheBandHasTheirOwnFace() {
        assertEquals(10, look.heroes.all().size());
        for (Heroes.Person p : look.heroes.all()) for (String size : new String[]{"Face_", "FaceS_", "FaceR_", "FaceM_"}) assertTrue(kit.has(size + p.name()), "no " + size + p.name() + " in the kit (design/render/faces5.py)");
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
