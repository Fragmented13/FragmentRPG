package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommand;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.sim.Fixtures;
import dev.fragment.rpg.stage.Actions;

import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;
import javax.imageio.ImageIO;
import org.junit.jupiter.api.Test;

/**
 * The interface's markup and the code that drives it, checked the way the client will meet them: the server never
 * parses a .ui file, and the fishing plugin saw one bad file refuse a whole join and one command for an element that is
 * not there drop a panel. So: ASCII only, an element id is letters and digits only, braces and brackets balance; every
 * texture the markup or the code names is in the kit's manifest and on disk at both sizes; and every command the code
 * can send (the code is run here, against the game's own command builder) names an element the markup has.
 */
class UiMarkupTest {
    private static final Path UI = Fixtures.root().resolve(Path.of("assets", "Common", "UI", "Custom", "Hud", "FragmentRPG"));
    private static final Path KIT = UI.resolve("Kit");
    private static final Path JAVA = Fixtures.root().resolve(Path.of("src", "main", "java", "dev", "fragment", "rpg", "world"));
    /** What the code may set on an element: nothing else has been seen to work from the code. */
    private static final Set<String> PROPERTIES = Set.of("Anchor", "Visible", "Text", "Background", "Style.TextColor", "AssetPath",
            "MaskTexturePath");

    private final Kit kit = Kit.load();

    private static String strip(String s) {
        return s.replaceAll("//[^\n]*", "");
    }

    private static List<Path> files() throws IOException {
        try (Stream<Path> list = Files.list(UI)) {
            return list.filter(f -> f.toString().endsWith(".ui")).sorted().toList();
        }
    }

    /** Every element id in the files named (all of them if none is named). */
    private static Set<String> ids(String... only) throws IOException {
        Set<String> wanted = Set.of(only);
        Set<String> out = new HashSet<>();
        for (Path p : files()) {
            if (!wanted.isEmpty() && !wanted.contains(p.getFileName().toString())) continue;
            Matcher m = Pattern.compile("#([A-Za-z0-9_]+)\\s*\\{").matcher(strip(Files.readString(p, StandardCharsets.UTF_8)));
            while (m.find()) assertTrue(out.add(m.group(1)), p.getFileName() + ": the id " + m.group(1) + " is there twice");
        }
        return out;
    }

    @Test
    void theMarkupIsWhatTheClientReads() throws IOException {
        Set<String> names = new TreeSet<>();
        for (Path p : files()) {
            names.add(p.getFileName().toString());
            String raw = Files.readString(p, StandardCharsets.UTF_8);
            for (char c : raw.toCharArray()) assertTrue(c < 128, p.getFileName() + " has a character that is not ASCII");
            String s = strip(raw).replaceAll("\"[^\"]*\"", "\"\"");
            assertEquals(count(s, '{'), count(s, '}'), p.getFileName() + ": braces");
            assertEquals(count(s, '('), count(s, ')'), p.getFileName() + ": brackets");
            Matcher bad = Pattern.compile("#[A-Za-z][A-Za-z0-9]*_[A-Za-z0-9_]*").matcher(s);
            assertFalse(bad.find(), p.getFileName() + ": an element id with an underscore");
            // a mask is only ever set from the code (look.json kit.heads turns it on, and an empty table sends none):
            // no file carries one, so that turning heads off leaves nothing of it behind
            assertFalse(s.contains("MaskTexturePath"), p.getFileName() + ": a mask, which no file of ours carries");
        }
        assertEquals(new TreeSet<>(Set.of("Bar.ui", "Card.ui", "Check11.ui", "Foes.ui", "Party.ui", "Plates.ui", "Rail.ui", "Ribbon.ui")), names);
        for (String f : BattleHud.FILES) assertTrue(names.contains(f), "BattleHud appends " + f + ", which is missing");
        ids();                                                  // no id twice, across every file
    }

    @Test
    void everyTextureTheMarkupNamesIsInTheKit() throws IOException {
        int seen = 0;
        Pattern rel = Pattern.compile("\"Kit/([A-Za-z0-9_]+)\\.png\"");
        Pattern fallback = Pattern.compile("FallbackTexturePath:\\s*\"UI/Custom/Hud/FragmentRPG/Kit/([A-Za-z0-9_]+)\\.png\"");
        for (Path p : files()) {
            String s = strip(Files.readString(p, StandardCharsets.UTF_8));
            for (Pattern pat : List.of(rel, fallback)) {
                Matcher m = pat.matcher(s);
                while (m.find()) {
                    piece(m.group(1), p.getFileName().toString());
                    seen++;
                }
            }
            Matcher any = Pattern.compile("\"([^\"]*\\.png)\"").matcher(s);
            while (any.find()) {
                String path = any.group(1);
                assertTrue(path.startsWith("Kit/") || path.startsWith("UI/Custom/Hud/FragmentRPG/Kit/"), p.getFileName() + " names " + path
                        + ", which is not one of the kit's textures");
            }
            // a 9-slice names the border its piece has in the manifest, never a number typed twice
            Matcher nine = Pattern.compile("TexturePath:\\s*\"Kit/([A-Za-z0-9_]+)\\.png\",\\s*Border:\\s*(\\d+)").matcher(s);
            while (nine.find()) {
                assertEquals(kit.get(nine.group(1)).border(), Integer.parseInt(nine.group(2)), p.getFileName() + ": the border of " + nine.group(1));
                assertTrue(kit.get(nine.group(1)).border() > 0, nine.group(1) + " is drawn as a 9-slice and has no border");
            }
        }
        assertTrue(seen > 200, "only " + seen + " textures were named");
    }

    @Test
    void theManifestAndTheTexturesAgree() throws IOException {
        Set<String> onDisk = new TreeSet<>();
        try (Stream<Path> list = Files.list(KIT)) {
            for (Path p : (Iterable<Path>) list::iterator) {
                String n = p.getFileName().toString();
                assertTrue(n.endsWith(".png"), "the kit's folder holds " + n + ", which every client would be sent");
                if (!n.contains("@2x")) onDisk.add(n.substring(0, n.length() - 4));
            }
        }
        assertEquals(new TreeSet<>(kit.names()), onDisk, "rpg/kit.json and the kit's folder name different pieces (run design/render/kit3.py)");
        for (String name : kit.names()) {
            Kit.Piece piece = kit.get(name);
            BufferedImage one = ImageIO.read(KIT.resolve(name + ".png").toFile()), two = ImageIO.read(KIT.resolve(name + "@2x.png").toFile());
            assertNotNull(one, name + ".png");
            assertNotNull(two, name + "@2x.png");
            assertEquals(piece.w() + "x" + piece.h(), one.getWidth() + "x" + one.getHeight(), name + ".png");
            assertEquals(2 * piece.w() + "x" + 2 * piece.h(), two.getWidth() + "x" + two.getHeight(), name + "@2x.png");
            assertTrue(2 * piece.border() < Math.min(piece.w(), piece.h()) || piece.border() == 0, name + ": its border leaves no middle");
            assertTrue(name.matches("[A-Za-z0-9_]+"), name);
        }
    }

    // ---------------------------------------------------------------------------------- the code, run against the markup

    /** Checks every command in the builder against the ids given, and the textures it names against the kit. Returns how many. */
    private int check(UICommandBuilder cmd, Set<String> ids, String what) {
        int n = 0;
        for (CustomUICommand c : cmd.getCommands()) {
            n++;
            switch (c.type) {
                case Append -> assertTrue(Files.exists(UI.resolve(c.text.substring(BattleHud.DIR.length()))), what + ": appends " + c.text);
                case AppendInline -> assertTrue(ids.contains(c.selector.substring(1)), what + ": appends into " + c.selector);
                case Set -> {
                    assertTrue(c.selector.startsWith("#"), what + ": " + c.selector);
                    int dot = c.selector.indexOf('.');
                    String id = c.selector.substring(1, dot), property = c.selector.substring(dot + 1);
                    assertTrue(ids.contains(id), what + " sets " + c.selector + ", and the markup has no #" + id);
                    assertTrue(PROPERTIES.contains(property), what + " sets " + c.selector + ": a property never tried from the code");
                    JsonElement v = JsonParser.parseString(c.data).getAsJsonObject().get("0");
                    switch (property) {
                        case "Background", "MaskTexturePath" -> {
                            String path = v.getAsString();
                            assertTrue(path.startsWith(Kit.DIR) && path.endsWith(".png"), what + ": " + c.selector + " = " + path);
                            piece(path.substring(Kit.DIR.length(), path.length() - 4), what);
                        }
                        case "Anchor" -> {
                            JsonObject a = v.getAsJsonObject();
                            assertTrue(a.has("Width") && a.has("Height"), what + ": " + c.selector + " without a size: " + a);
                            assertTrue(a.get("Width").getAsInt() > 0 && a.get("Height").getAsInt() > 0, what + ": " + c.selector + " is " + a);
                        }
                        case "Style.TextColor" -> assertTrue(v.getAsString().matches("#[0-9a-f]{6}"), what + ": " + c.selector + " = " + v);
                        case "Visible" -> assertTrue(v.getAsJsonPrimitive().isBoolean(), what + ": " + c.selector);
                        case "Text" -> {
                            for (char ch : v.getAsString().toCharArray()) {
                                assertTrue(ch < 128 || ch == '·' || ch == '»', what + ": " + c.selector + " has the character " + (int) ch);
                            }
                        }
                        case "AssetPath" -> assertTrue(v.getAsString().matches("Icons/ModelsGenerated/[A-Za-z0-9_]+\\.png"), what + ": " + v);
                        default -> { }
                    }
                }
                default -> throw new AssertionError(what + ": a " + c.type + " command, which the interface never sends");
            }
        }
        return n;
    }

    private void piece(String name, String where) {
        assertTrue(kit.has(name), where + " names the texture " + name + ", which rpg/kit.json does not have");
        assertTrue(Files.exists(KIT.resolve(name + ".png")) && Files.exists(KIT.resolve(name + "@2x.png")), name + " is not on disk at both sizes");
    }

    private static BattleHud.Pennant pennant(int i, BattleHud.Pics pics) {
        Look look = Look.load();
        BattleHud.Face f = i == 0 ? BattleHud.Face.piece("Face_Mage")
                : pics != BattleHud.Pics.NONE && i % 2 == 1 ? BattleHud.Face.asset("Icons/ModelsGenerated/Wolf_Black.png", look.head("Wolf_Black"))
                : pics != BattleHud.Pics.NONE && i % 4 == 2 ? BattleHud.Face.asset("Icons/ModelsGenerated/Owl_Snowy.png", null)       // no head named
                : BattleHud.Face.piece(i % 3 == 0 ? "Mark_Trork" : "Mark_Skull");
        return new BattleHud.Pennant(f, i >= 2, i % 4 == 3);
    }

    @Test
    void everyCommandTheInterfaceSendsHitsTheMarkup() throws IOException {
        Set<String> ids = ids(BattleHud.FILES);
        int n = 0;
        assertNotNull(Look.load().head("Wolf_Black"), "look.json names no head for the wolf");
        for (BattleHud.Pics pics : BattleHud.Pics.values()) {
            // the turn rail: from nobody to more units than it has places, every one of them acting in turn
            for (int units = 0; units <= BattleHud.PENNANTS + 2; units++) {
                List<BattleHud.Pennant> order = new ArrayList<>();
                for (int i = 0; i < units; i++) order.add(pennant(i, pics));
                for (int acting = -1; acting < units; acting++) {
                    for (int round : new int[]{1, 9, 10, 47, 120}) {
                        UICommandBuilder cmd = new UICommandBuilder();
                        BattleHud.rail(cmd, kit, round, order, acting, acting < 0 ? null : acting % 2 == 0 ? "YOUR TURN" : "ACTING", pics);
                        n += check(cmd, ids, "the rail with " + units + " units");
                        for (CustomUICommand c : cmd.getCommands()) {
                            if (c.selector == null) continue;
                            assertFalse(pics == BattleHud.Pics.NONE && c.selector.contains("Pic."), "a picture with portraits off");
                            assertFalse(pics != BattleHud.Pics.HEADS && c.selector.endsWith(".MaskTexturePath"), "a mask with heads off");
                        }
                    }
                }
            }
            // the party's plates
            for (int members = 1; members <= BattleHud.PARTY_ROWS + 1; members++) {
                for (int i = 0; i < members; i++) {
                    UICommandBuilder cmd = new UICommandBuilder();
                    BattleHud.partyRow(cmd, kit, i, members, true, i == 1, "Skeleton Archer", "Ally", 12, pennant(i, pics).face(), i % 2 == 0, pics);
                    BattleHud.partyRow(cmd, kit, i, members, false, false, null, null, 0, null, false, pics);
                    BattleHud.partyActing(cmd, i, members, true);
                    for (int hp : new int[]{0, 1, 10, 54}) {
                        BattleHud.partyHp(cmd, kit, i, hp, 54);
                        BattleHud.partyLoss(cmd, kit, i, hp + 0.4, 54);
                        BattleHud.partyMana(cmd, kit, i, hp, 64);
                        BattleHud.partyCharge(cmd, kit, i, hp * 2 - 10);
                    }
                    BattleHud.partyTag(cmd, kit, i, "TAUNT");
                    BattleHud.partyTag(cmd, kit, i, "SHIELD 12 +2");
                    BattleHud.partyTag(cmd, kit, i, null);
                    BattleHud.partyPop(cmd, i, "-12", BattleHud.RED);
                    BattleHud.partyPop(cmd, i, "", null);
                    n += check(cmd, ids, "the party's plate " + i);
                }
            }
        }
        // the skill bar: every kind of cell, chosen and not; and its slide
        BattleHud.Cell[] cells = {
                new BattleHud.Cell("Skill_Strike", true, "FREE", BattleHud.INK, "Strike", false, -1),
                new BattleHud.Cell("Skill_Fireball", false, "12", BattleHud.BLUE, "Fireball", true, -1),
                new BattleHud.Cell("Skill_Lock", false, null, null, "Lv 5", false, -1),
                new BattleHud.Cell("Skill_Lock", false, "", null, "", false, -1),
                new BattleHud.Cell("Skill_Inferno", false, "30%", BattleHud.SIG, "Inferno", true, 30),
                new BattleHud.Cell("Skill_Inferno", true, "100%", BattleHud.SIG, "Inferno", false, -1),
                new BattleHud.Cell("Skill_Potion", true, "x2", BattleHud.INK, "Potion", false, -1)};
        for (int i = 0; i <= BattleHud.KEYS; i++) {
            for (BattleHud.Cell c : cells) {
                UICommandBuilder cmd = new UICommandBuilder();
                BattleHud.cell(cmd, kit, i, c, false);
                BattleHud.cell(cmd, kit, i, c, true);
                BattleHud.cellCost(cmd, kit, i, "x0", BattleHud.INK);
                n += check(cmd, ids, "the skill bar's cell " + i);
            }
        }
        UICommandBuilder bar = new UICommandBuilder();
        for (int step = 0; step <= PanelCue.STEPS; step++) BattleHud.barAt(bar, BattleHud.BAR_OUT + (BattleHud.BAR_IN - BattleHud.BAR_OUT) * step / PanelCue.STEPS);
        BattleHud.barShown(bar, true);
        BattleHud.cardShown(bar, false);
        n += check(bar, ids, "the skill bar's slide");
        // the ribbon: a move the kit has baked, one it has not, the two results, and away
        for (String move : new String[]{"Fireball", "Frost Bolt", "Heavy Swing", "Lava Wave", "Victory", "Defeat", null}) {
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.ribbon(cmd, kit, move);
            n += check(cmd, ids, "the ribbon for " + move);
        }
        // a move and its die: on one line where both fit, else on two (0.1.33)
        String[][] dice = {{"Bite", "7 · needs 6"}, {"Heavy Blow", "12 · needs 9"}, {"Shield Bash", "8/18 keeps 18 flipped · needs 11"}};
        for (String[] d : dice) {
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.ribbon(cmd, kit, d[0], d[1]);
            n += check(cmd, ids, "the ribbon for " + d[0] + " " + d[1]);
        }
        assertTrue(("Bite  " + dice[0][1]).length() <= BattleHud.RIBBON_LINE, "a short die stays on the name's line");
        assertTrue(("Heavy Blow  " + dice[1][1]).length() > BattleHud.RIBBON_LINE, "the die the game cut goes to a line of its own");
        // the enemies' plates: more than there are places, long names, aimed, with and without what it will do, a status, fallen
        for (int count = 0; count <= BattleHud.FOES + 1; count++) {
            for (int aimed = -1; aimed < count; aimed++) {
                List<BattleHud.Foe> foes = new ArrayList<>();
                for (int j = 0; j < count; j++) {
                    foes.add(new BattleHud.Foe(j % 2 == 0 ? "Wolf" : "Trork Doctor Witch", 3 + j, j * 9, 40, j * 9 + 3.5, j == aimed, j % 3 == 0 ? null : "Skill_Bite",
                            j % 3 == 1 ? "Face_Mage" : null, j % 2 == 0 ? "Rally, Burn +1" : null, j != 4));
                }
                UICommandBuilder cmd = new UICommandBuilder();
                BattleHud.foes(cmd, kit, foes);
                n += check(cmd, ids, count + " enemies' plates");
            }
        }
        // check 11's panel, as it is built and as it changes
        Set<String> x = ids("Check11.ui");
        UICommandBuilder c11 = new UICommandBuilder();
        Checks.ConstructHud.commands(c11, "Icons/ModelsGenerated/Wolf_Black.png", null, new int[]{0, 34, 62});
        BattleHud.tex(c11, "#RpgXSwap", "Skill_Guard");
        BattleHud.text(c11, "#RpgXLine", "second 3");
        n += check(c11, x, "check 11");
        for (String risky : new String[]{"mask", "head"}) {
            UICommandBuilder r = new UICommandBuilder();
            Checks.ConstructHud.commands(r, "Icons/ModelsGenerated/Wolf_Black.png", risky, new int[]{0, 34, 62});
            Set<String> with = new HashSet<>(x);
            with.add("RpgXTry");                                // the element the code itself adds
            n += check(r, with, "check 11 " + risky);
        }
        assertTrue(n > 20000, "only " + n + " commands were run");
    }

    /** Every class and every ally, level by level: its bar and its card are built from textures the kit has and fit their panel. */
    /**
     * The stage's picture (/rpg stage, 0.1.31): the hero's turn for whoever stands there, built from the interface's own
     * blocks. Every command of it, for every formation the stage names and for parties of classes, hits the markup and
     * the kit, and uses nothing the game has not been seen to take.
     */
    @Test
    void theStagesPictureHitsTheMarkup() throws IOException {
        Set<String> ids = ids(BattleHud.FILES);
        Look look = Look.load();
        dev.fragment.rpg.rules.RulesData data = dev.fragment.rpg.rules.RulesData.defaults();
        int n = 0, pictures = 0;
        List<String[][]> fights = new ArrayList<>();
        for (String[][] f : StageTable.FIGHTS) fights.add(new String[][]{f[1], f[2]});
        for (String[][] f : RanksTest.FIGHTS) fights.add(f);
        for (String[][] f : fights) {
            List<String> names = new ArrayList<>(List.of(f[0]));
            List<Boolean> classes = new ArrayList<>();
            int hero = -1;
            for (int i = 0; i < f[0].length; i++) {
                boolean cls = true;
                try {
                    data.hero(f[0][i]);
                } catch (IllegalArgumentException e) {
                    cls = false;
                }
                classes.add(cls);
                if (cls && hero < 0) hero = i;
            }
            assertTrue(hero >= 0, "a formation with no hero: " + String.join(", ", f[0]));
            names.addAll(List.of(f[1]));
            UICommandBuilder cmd = new UICommandBuilder();
            StagePicture.turn(cmd, kit, look, names, classes, hero);
            n += check(cmd, ids, "the stage's picture of " + String.join(", ", names));
            pictures++;
            // a class's mark and a creature's own picture, as a fight chooses them
            assertEquals(BattleHud.Face.piece("Face_Mage"), StagePicture.face(look, kit, "Mage", true));
            assertNotNull(StagePicture.face(look, kit, "Wolf", false).asset(), "a creature shows the game's own picture of it");
        }
        System.out.println("UiMarkupTest: the stage's picture, " + pictures + " formations, " + n + " commands");
        assertTrue(pictures >= 15 && n > 2000);
        // its cells are a Mage's turn: every picture in the kit, and the cell raised in the picture is one that can be used
        assertEquals(BattleHud.KEYS, StagePicture.CELLS.length);
        for (BattleHud.Cell c : StagePicture.CELLS) piece(c.piece(), "the stage's bar");
        assertTrue(StagePicture.CELLS[1].keyOn(), "the raised cell");
    }

    @Test
    void everyBarAndCardIsBuiltFromTheKit() throws IOException {
        Rules k = Rules.defaults();
        RulesData data = RulesData.defaults();
        Deck deck = new Deck(k, Actions.defaults(), Look.load(), kit);
        Set<String> ids = ids(BattleHud.FILES);
        List<Unit> units = new ArrayList<>();
        for (UnitDef d : data.heroes()) for (int level = 1; level <= 12; level++) units.add(Unit.hero(k, d, level));
        for (UnitDef d : data.allies()) for (int level = 1; level <= 12; level++) units.add(Unit.ally(k, d, level));
        assertTrue(units.size() >= 7 * 12, "only " + units.size() + " units");
        int cards = 0;
        Set<String> plain = new TreeSet<>();
        for (Unit u : units) {
            for (int state = 0; state < 3; state++) {           // no mana and no charge; some; everything
                u.mana = state == 0 ? 0 : state == 1 ? u.maxMana / 2 : u.maxMana;
                u.sigc = state == 0 ? 0 : state == 1 ? 55 : 100;
                int potions = state;
                UICommandBuilder cmd = new UICommandBuilder();
                for (int slot = -1; slot < BattleHud.KEYS; slot++) {
                    if (slot >= 0) {
                        BattleHud.Cell c = deck.cell(u, slot, potions);
                        assertTrue(kit.has(c.piece()), u + ": " + c.piece());
                        assertTrue(c.name().length() <= 14, u + ": the name " + c.name() + " is wider than its cell's place");
                        assertTrue(c.cost() == null || c.cost().length() <= 4, u + ": the cost " + c.cost() + " does not fit a tag");
                        BattleHud.cell(cmd, kit, slot, c, slot == 1);
                        Skill s = Deck.skillAt(u, slot);
                        if (s != null && c.piece().equals("Skill_Strike") && !s.strike) plain.add(s.name);
                    }
                    BattleHud.Card card = deck.card(u, true, slot, potions);
                    assertTrue(kit.has(card.piece()), u + ": " + card.piece());
                    assertTrue(card.lines().size() <= BattleHud.CARD_LINES, u + ": " + card.title() + " has " + card.lines().size() + " lines");
                    for (BattleHud.Line l : card.lines()) {
                        assertTrue(l.name().length() <= 7, card.title() + ": the label " + l.name() + " runs into its value");
                        assertTrue(l.value().length() <= 34, card.title() + ": the value \"" + l.value() + "\" runs off the card");
                    }
                    assertTrue(card.todo().length() <= 30 && card.note().length() <= 22, card.title() + ": " + card.todo() + " | " + card.note());
                    BattleHud.card(cmd, kit, card);
                    cards++;
                }
                check(cmd, ids, u + "'s bar and card");
            }
        }
        assertTrue(cards > 2000, "only " + cards + " cards");
        // the moves that show the Strike's picture for want of their own: known, so a new one is seen here
        System.out.println("UiMarkupTest: moves with no picture of their own yet (they show the Strike's): " + plain);
    }

    /**
     * The elements on the cards (the review of Dec 16, E2): every enemy's card with its Weak and Resists lines, and every
     * move's card naming its element, with Rules.ELEMENTS on; plain lines of the shipped card, checked as every card is.
     */
    @Test
    void theElementsCardsHitTheMarkup() throws IOException {
        Rules k = Rules.defaults().copy();
        k.set("ELEMENTS", 1);
        RulesData data = RulesData.defaults();
        Deck deck = new Deck(k, Actions.defaults(), Look.load(), kit);
        Set<String> ids = ids(BattleHud.FILES);
        dev.fragment.rpg.rules.Stage st = dev.fragment.rpg.rules.Run.plan(k).get(8);
        int cards = 0;
        for (UnitDef d : data.enemies()) {
            Unit e = Unit.enemy(k, d, st, k.NORMAL, false, 1);
            BattleHud.Card card = deck.foeCard(e);
            assertTrue(kit.has(card.piece()));
            assertTrue(card.lines().size() <= BattleHud.CARD_LINES);
            assertTrue(card.lines().stream().anyMatch(l -> l.name().equals("Weak")) && card.lines().stream().anyMatch(l -> l.name().equals("Resists")));
            for (BattleHud.Line l : card.lines()) {
                assertTrue(l.name().length() <= 7, l.name());
                assertTrue(l.value().length() <= 34, l.value());
            }
            assertTrue(card.todo().length() <= 30, card.todo());
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.card(cmd, kit, card);
            check(cmd, ids, d.name + "'s card");
            cards++;
        }
        assertEquals("Fire and light", Deck.words(java.util.EnumSet.of(Skill.Element.FIRE, Skill.Element.LIGHT)));
        Unit healer = Unit.hero(k, data.hero("Healer"), 9);
        boolean light = false;
        for (int slot = 0; slot < BattleHud.KEYS; slot++) {
            Skill s = Deck.skillAt(healer, slot);
            if (s == null) continue;
            BattleHud.Card card = deck.card(healer, true, slot, 1);
            light |= s.strike && card.kind().endsWith("Light");
        }
        assertTrue(light, "the Healer's Strike is named light with the elements");
        Unit mage = Unit.hero(k, data.hero("Mage"), 9);
        for (int slot = 0; slot < BattleHud.KEYS; slot++) {
            Skill s = Deck.skillAt(mage, slot);
            if (s != null && s.name.equals("Frost Bolt")) assertTrue(deck.card(mage, true, slot, 1).kind().endsWith("Ice"));
        }
        assertTrue(cards >= 8, cards + " enemy cards");
    }

    /**
     * Weak and resist where the player chooses (EU item 1): an attack's card with its Weak and Resists lines for every
     * hero's attack against every five enemies a fight can hold (the names at their longest become a count), and the
     * plates' tags with "Weak" or "Resists" beside the longest status word, by the layout's arithmetic.
     */
    @Test
    void weakAndResistWhereThePlayerChoosesHitTheMarkup() throws IOException {
        Rules k = Rules.defaults().copy();
        k.set("ELEMENTS", 1);
        RulesData data = RulesData.defaults();
        Deck deck = new Deck(k, Actions.defaults(), Look.load(), kit);
        Set<String> ids = ids(BattleHud.FILES);
        dev.fragment.rpg.rules.Stage st = dev.fragment.rpg.rules.Run.plan(k).get(8);
        List<UnitDef> kinds = new ArrayList<>(data.enemies());
        int cards = 0, counted = 0, both = 0;
        for (int start = 0; start < kinds.size(); start++) {
            List<Unit> five = new ArrayList<>();
            for (int i = 0; i < 5; i++) five.add(Unit.enemy(k, kinds.get((start + i) % kinds.size()), st, k.NORMAL, false, 1));
            for (UnitDef h : data.heroes()) {
                Unit u = Unit.hero(k, h, 12);
                u.mana = u.maxMana;
                for (int slot = 0; slot < BattleHud.KEYS; slot++) {
                    BattleHud.Card card = deck.card(u, true, slot, 1, five);
                    assertTrue(card.lines().size() <= BattleHud.CARD_LINES, card.title() + ": " + card.lines());
                    for (BattleHud.Line l : card.lines()) {
                        assertTrue(l.name().length() <= 7, l.name());
                        assertTrue(l.value().length() <= Deck.VALUE_MAX, card.title() + ": \"" + l.value() + "\" runs off the card");
                        if (l.value().endsWith("enemies")) counted++;
                        if (l.name().equals("Foes")) both++;
                    }
                    UICommandBuilder cmd = new UICommandBuilder();
                    BattleHud.card(cmd, kit, card);
                    check(cmd, ids, card.title() + " with the elements");
                    cards++;
                }
            }
        }
        assertEquals("Zombie, Wolf", Deck.names(List.of("Zombie", "Wolf", "Zombie")));
        assertEquals("5 enemies", Deck.names(List.of("Trork Doctor Witch", "Skeleton Archer", "Aberrant Brute", "Trork Chieftain", "Ghoul")));
        System.out.println("UiMarkupTest: " + cards + " cards with the elements, " + counted + " lines counted, " + both + " folded");
        // the plates: the longest tag of all, at the narrowest plate
        String longest = "Resists \u00b7 Dazzled";
        assertTrue(BattleHud.tagFits("Wolf", false, longest), "a plain plate holds " + longest);
        List<BattleHud.Foe> foes = new ArrayList<>();
        for (int i = 0; i < 5; i++) {
            Unit e = Unit.enemy(k, kinds.get(i % kinds.size()), st, k.NORMAL, false, 1);
            foes.add(new BattleHud.Foe(e.name, e.level, e.hp, e.maxHp, e.hp, i == 1, null, null, i % 2 == 0 ? longest : "Weak", true));
        }
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.foes(cmd, kit, foes);
        check(cmd, ids, "five plates with Weak and Resists");
        for (int[] r : BattleHud.foeRects(foes)) assertTrue(r[1] + r[3] < 1080, "the five plates stay on the screen");
    }

    /**
     * (C4) Second Sight's and Thread Turner's asks, as Input.offerTurn draws them from the flip's pieces: their card and
     * the ribbon's two lines hit the markup, and the question fits the ribbon's second line for every creature's name.
     */
    @Test
    void theTurnAsksHitTheMarkup() throws IOException {
        Rules k = Rules.defaults();
        RulesData data = RulesData.defaults();
        Deck deck = new Deck(k, Actions.defaults(), Look.load(), kit);
        Set<String> ids = ids(BattleHud.FILES);
        for (dev.fragment.rpg.rules.Fight f : List.of(dev.fragment.rpg.rules.TurnAsks.secondSight(),
                dev.fragment.rpg.rules.TurnAsks.threadTurner("Trork Chieftain"), dev.fragment.rpg.rules.TurnAsks.threadTurner("Aberrant Brute"))) {
            assertEquals(dev.fragment.rpg.rules.Fight.Ask.FLIP, f.asks());
            boolean foe = f.turning() == dev.fragment.rpg.rules.Fight.Turning.FOE;
            BattleHud.Card card = Input.turnCard(k, deck, f.roll(), f.waiting(), f.turnDie(), foe);
            assertTrue(kit.has(card.piece()));
            for (BattleHud.Line l : card.lines()) {
                assertTrue(l.name().length() <= 7, l.name());
                assertTrue(l.value().length() <= 34, l.value());
            }
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.card(cmd, kit, card);
            BattleHud.ribbon(cmd, kit, foe ? "Thread Turner" : "Second Sight", Input.ask(f.roll().actor));
            check(cmd, ids, card.title());
        }
        dev.fragment.rpg.rules.Stage st = dev.fragment.rpg.rules.Run.plan(k).get(0);
        for (UnitDef d : data.enemies()) assertTrue(Input.ask(Unit.enemy(k, d, st, k.NORMAL, false, 1)).length() <= BattleHud.RIBBON_DIE, d.name);
        for (UnitDef d : data.allies()) assertTrue(Input.ask(Unit.ally(k, d, 1)).length() <= BattleHud.RIBBON_DIE, d.name);
        for (UnitDef d : data.heroes()) assertTrue(Input.ask(Unit.hero(k, d, 1)).length() <= BattleHud.RIBBON_DIE, d.name);
    }

    /** (GROWTH) What a card or a form asks in the middle of a move, as Input.offerChoice draws it from the same pieces. */
    @Test
    void theChoicesHitTheMarkup() throws IOException {
        Rules k = Rules.play();
        RulesData data = RulesData.defaults();
        Deck deck = new Deck(k, Actions.defaults(), Look.load(), kit);
        Set<String> ids = ids(BattleHud.FILES);
        dev.fragment.rpg.rules.Stage st = dev.fragment.rpg.rules.Run.plan(k).get(0);
        int longest = 0;
        for (String src : data.growth().cards().stream().map(c -> c.id).toList()) longest = Math.max(longest, src.length());
        for (var f : data.growth().forms()) longest = Math.max(longest, f.id.length());
        assertTrue(longest <= BattleHud.RIBBON_LINE, "a card's or a form's name of " + longest + " letters on the ribbon");
        for (var kind : dev.fragment.rpg.rules.growth.Choice.Kind.values()) {
            for (UnitDef d : data.enemies()) {
                Unit foe = Unit.enemy(k, d, st, k.NORMAL, false, 1);
                var c = new dev.fragment.rpg.rules.growth.Choice(kind, Unit.hero(k, data.hero("Healer"), 9), "Keep the Change", foe, 18, 3, List.of(foe), 0);
                BattleHud.Card card = Input.choiceCard(deck, c);
                assertTrue(kit.has(card.piece()));
                for (BattleHud.Line l : card.lines()) {
                    assertTrue(l.name().length() <= 7, l.name());
                    assertTrue(l.value().length() <= 34, l.value());
                }
                assertTrue(card.todo().length() <= 34, card.todo());
                assertTrue(Input.choiceAsk(c).length() <= BattleHud.RIBBON_DIE, Input.choiceAsk(c));
                UICommandBuilder cmd = new UICommandBuilder();
                BattleHud.card(cmd, kit, card);
                BattleHud.ribbon(cmd, kit, c.src(), Input.choiceAsk(c));
                check(cmd, ids, kind + " " + d.name);
            }
        }
    }

    /** A second net under the first: no "#Rpg..." written anywhere in the world's code is a name no markup starts an id with. */
    @Test
    void noSourceNamesAnElementTheMarkupLacks() throws IOException {
        Set<String> ids = ids();
        ids.add("RpgXTry");
        ids.add("RpgXTryIn");
        int seen = 0;
        try (Stream<Path> files = Files.list(JAVA)) {
            for (Path p : (Iterable<Path>) files.filter(f -> f.toString().endsWith(".java"))::iterator) {
                Matcher m = Pattern.compile("\"#(Rpg[A-Za-z0-9]*)[.\"]").matcher(Files.readString(p, StandardCharsets.UTF_8));
                while (m.find()) {
                    String name = m.group(1);
                    assertTrue(ids.contains(name) || ids.stream().anyMatch(id -> id.matches(Pattern.quote(name) + "\\d+.*")),
                            p.getFileName() + " names #" + name + ", which no markup has or numbers");
                    seen++;
                }
            }
        }
        assertTrue(seen > 25, "only " + seen + " names were read");
    }

    private static int count(String s, char c) {
        int n = 0;
        for (char x : s.toCharArray()) if (x == c) n++;
        return n;
    }

    /**
     * The run's first question (Dec 16): every cell of CLASS, START (open and locked styles) and COMPANIONS, nothing
     * raised and each raised, drawn by Roadside with the bar's own pieces and the seven properties alone.
     */
    @Test
    void theFirstQuestionsCommandsHitTheMarkup() throws IOException {
        Set<String> ids = ids();
        Look look = Look.load();
        Rules k = Rules.defaults();
        RulesData d = RulesData.defaults();
        int asked = 0;
        java.util.Set<dev.fragment.rpg.stage.Road.Step> seen = java.util.EnumSet.noneOf(dev.fragment.rpg.stage.Road.Step.class);
        for (String kind : List.of("solo", "coop")) {
            for (int pick = 0; pick < 4; pick++) {
                dev.fragment.rpg.rules.Run r = new dev.fragment.rpg.rules.Run(k, d, dev.fragment.rpg.rules.sim.Parties.heroes(d, kind),
                        dev.fragment.rpg.rules.sim.Parties.allies(d, kind), new dev.fragment.rpg.rules.Rng(1), 2);
                dev.fragment.rpg.stage.Road road = dev.fragment.rpg.stage.Road.first(r, java.util.EnumSet.of(
                        dev.fragment.rpg.rules.UnitDef.Style.FIRE, dev.fragment.rpg.rules.UnitDef.Style.CRUSADER,
                        dev.fragment.rpg.rules.UnitDef.Style.SEER, dev.fragment.rpg.rules.UnitDef.Style.WARDEN));
                while (road.step() == dev.fragment.rpg.stage.Road.Step.CLASS || road.step() == dev.fragment.rpg.stage.Road.Step.START
                        || road.step() == dev.fragment.rpg.stage.Road.Step.COMPANIONS) {
                    seen.add(road.step());
                    List<dev.fragment.rpg.stage.Road.Choice> all = road.choices();
                    assertTrue(all.size() >= 2 && all.size() <= BattleHud.KEYS, road.ask() + ": " + all.size() + " choices");
                    for (int raised = -1; raised < all.size(); raised++) {
                        UICommandBuilder cmd = new UICommandBuilder();
                        Roadside.draw(cmd, kit, look, road, raised, null);
                        check(cmd, ids, "the first question, " + road.ask() + ", " + raised + " raised");
                        asked++;
                    }
                    for (dev.fragment.rpg.stage.Road.Choice c : all) {
                        assertTrue(kit.has(Roadside.piece(kit, look, c)), c.picture() + ": no picture of the kit");
                        assertTrue(c.lines().size() <= BattleHud.CARD_LINES, c.title() + ": " + c.lines().size() + " lines");
                    }
                    int i = Math.min(pick, all.size() - 1);
                    while (!all.get(i).open()) i--;
                    assertNull(road.pick(i));
                }
            }
        }
        assertEquals(java.util.EnumSet.of(dev.fragment.rpg.stage.Road.Step.CLASS, dev.fragment.rpg.stage.Road.Step.START,
                dev.fragment.rpg.stage.Road.Step.COMPANIONS), seen);
        System.out.println("UiMarkupTest: the run's first question, " + asked + " pictures of its cells");
    }

    /**
     * The road between a run's fights (step 4): every question of whole runs, each with nothing raised, each choice
     * raised and a note, drawn by Roadside as the game would be sent it, and the bar given back to the fight after it.
     */
    @Test
    void theRoadsCommandsHitTheMarkup() throws IOException {
        Set<String> ids = ids();
        Look look = Look.load();
        Rules k = Rules.defaults();
        RulesData d = RulesData.defaults();
        int commands = 0, questions = 0, skills = 0;
        java.util.Set<String> pictures = new java.util.TreeSet<>();
        Rules kc = k.copy();
        kc.set("CARDS", 1);
        Rules kg = Rules.play();
        kg.set("GROWTH", 2);
        java.util.Map<dev.fragment.rpg.stage.Road.Step, Integer> cardSteps = new java.util.EnumMap<>(dev.fragment.rpg.stage.Road.Step.class);
        for (Rules rk : List.of(k, kc, kg))
        for (String kind : List.of("coop", "solo")) {
            for (long seed : rk == k ? List.of(1L, 2L, 3L) : List.of(1L, 77L)) {     // coop 77 evolves (run_log_cards.txt)
                dev.fragment.rpg.rules.Run r = new dev.fragment.rpg.rules.Run(rk, d, dev.fragment.rpg.rules.sim.Parties.heroes(d, kind),
                        dev.fragment.rpg.rules.sim.Parties.allies(d, kind), new dev.fragment.rpg.rules.Rng(seed), 2);
                dev.fragment.rpg.rules.sim.SimPlayer sim = new dev.fragment.rpg.rules.sim.SimPlayer(rk, d);
                dev.fragment.rpg.stage.Road road = new dev.fragment.rpg.stage.Road(r);
                while (road.step() != dev.fragment.rpg.stage.Road.Step.OVER) {
                    if (road.step() != dev.fragment.rpg.stage.Road.Step.FIGHT) {
                        questions++;
                        int n = road.choices().size();
                        assertTrue(n >= 1 && n <= BattleHud.KEYS, kind + " " + seed + ": " + n + " choices");
                        for (int raised = -1; raised < n; raised++) {
                            UICommandBuilder cmd = new UICommandBuilder();
                            Roadside.draw(cmd, kit, look, road, raised, raised == 0 ? "No food left to camp" : null);
                            commands += check(cmd, ids, "the road, " + road.ask() + ", " + raised + " raised");
                        }
                        if (road.step() == dev.fragment.rpg.stage.Road.Step.CARDS || road.step() == dev.fragment.rpg.stage.Road.Step.EVOLVE) {
                            cardSteps.merge(road.step(), 1, Integer::sum);
                            for (dev.fragment.rpg.stage.Road.Choice c : road.choices()) {
                                assertTrue(c.lines().size() <= BattleHud.CARD_LINES, c.title() + ": " + c.lines().size() + " lines");
                            }
                        }
                        for (dev.fragment.rpg.stage.Road.Choice c : road.choices()) {
                            pictures.add(c.picture());
                            if (c.picture().startsWith(dev.fragment.rpg.stage.Road.SKILL)) {
                                assertTrue(kit.has(Roadside.piece(kit, look, c)), c.picture() + ": no picture of the kit for the skill");
                                skills++;
                            } else {
                                assertTrue(kit.has(look.roadPiece(c.picture())), c.picture() + ": look.json kit.road names no piece of the kit for it");
                            }
                        }
                    }
                    switch (road.step()) {
                        case DOORS -> {
                            dev.fragment.rpg.rules.Run.Door[] two = road.doors();
                            road.pick(two == null || sim.door(r, two[0], two[1]) == two[0] ? 0 : 1);
                        }
                        case FIGHT -> {
                            dev.fragment.rpg.rules.Fight f = road.enter(null);
                            for (Unit u = f.advance(); u != null; u = f.advance()) dev.fragment.rpg.stage.Plays.answer(f, sim, u);
                            road.done(f);
                        }
                        case REST -> {
                            dev.fragment.rpg.rules.Run.Rest rest = sim.rest(r);
                            road.pick(rest == dev.fragment.rpg.rules.Run.Rest.CAMP ? 0 : rest == dev.fragment.rpg.rules.Run.Rest.BREATHER ? 1 : 2);
                        }
                        case DRINKS -> {
                            sim.drinks(r);
                            road.pick(road.choices().size() - 1);
                        }
                        case STYLE -> {
                            dev.fragment.rpg.rules.Run.Offer o = r.offer();
                            road.pick(o.styles().indexOf(sim.style(r, o)));
                        }
                        case LEARN -> {
                            dev.fragment.rpg.rules.Run.Learn l = r.learning();
                            road.pick(l.options().indexOf(sim.leave(r, l)));
                        }
                        case CARDS -> road.pick(r.growthOffer() != null ? sim.card(r, r.growthOffer()) : sim.card(r, r.cardOffer()));
                        case EVOLVE -> road.pick(r.evolving() != null ? 0 : sim.evolve(r, r.evolution()) ? 0 : 1);      // (growth: a spell, then its form)
                        default -> { }
                    }
                }
            }
        }
        UICommandBuilder back = new UICommandBuilder();
        Roadside.hide(back);
        BattleHud.rail(back, kit, 0, List.of(), -1, null, look.pics());
        BattleHud.foes(back, kit, List.of());
        commands += check(back, ids, "the bar given back to the fight");
        assertTrue(questions > 100, "the runs asked " + questions + " questions");
        assertTrue(cardSteps.getOrDefault(dev.fragment.rpg.stage.Road.Step.CARDS, 0) > 10, "card questions: " + cardSteps);
        assertTrue(cardSteps.getOrDefault(dev.fragment.rpg.stage.Road.Step.EVOLVE, 0) > 0, "evolve questions: " + cardSteps);
        assertTrue(pictures.containsAll(List.of("door-plain", "camp", "breather", "on", "boss", "mini")), "the runs showed " + pictures);
        assertTrue(skills > 0, "no run reached a level that brought a fifth skill");
        assertTrue(commands > 1000, commands + " commands");
    }

    /** The journey's picks (a card and its new draw, an evolution, a lesson's hero and card) are drawn as the road's questions are. */
    @Test
    void theJourneysPicksAreDrawn() throws Exception {
        Set<String> asked = drawn(Rules.play());
        assertTrue(asked.containsAll(Set.of("Pick a card", "Evolve?", "Who learns?", "Which card?")), asked.toString());
    }

    /** ... and growth's: its cards with a look again, which spell, which form. */
    @Test
    void theJourneysPicksWithGrowthAreDrawn() throws Exception {
        Rules k = Rules.play();
        k.set("GROWTH", 2);
        Set<String> asked = drawn(k);
        assertTrue(asked.containsAll(Set.of("Pick a card", "Pick a card Look again", "Which spell changes?", "What does it become? Another spell", "Who learns?")), asked.toString());
    }

    private Set<String> drawn(Rules k) throws Exception {
        Kit kit = Kit.load();
        Set<String> ids = ids();
        Look look = Look.load();
        RulesData d = RulesData.defaults();
        java.util.Set<String> asked = new java.util.TreeSet<>();
        for (long seed = 1; seed <= 8; seed++) {
            dev.fragment.rpg.rules.sim.SimTraveller t = new dev.fragment.rpg.rules.sim.SimTraveller(k, d);
            t.byRoad = true;
            t.questions = road -> {
                int n = road.choices().size();
                String last = road.choices().get(n - 1).name();
                asked.add(road.ask() + (Set.of("Draw again", "Look again", "Another spell").contains(last) ? " " + last : ""));
                assertTrue(n >= 1 && n <= BattleHud.KEYS, road.ask() + ": " + n + " choices");
                for (int raised = -1; raised < n; raised++) {
                    UICommandBuilder cmd = new UICommandBuilder();
                    Roadside.draw(cmd, kit, look, road, raised, null);
                    check(cmd, ids, "the journey's picks, " + road.ask() + ", " + raised + " raised");
                }
                for (dev.fragment.rpg.stage.Road.Choice c : road.choices()) {
                    assertTrue(c.lines().size() <= BattleHud.CARD_LINES, c.title() + ": " + c.lines().size() + " lines");
                    assertTrue(kit.has(c.picture().startsWith(dev.fragment.rpg.stage.Road.SKILL) ? Roadside.piece(kit, look, c) : look.roadPiece(c.picture())), c.picture());
                }
            };
            t.play(dev.fragment.rpg.rules.sim.JourneySim.journey(k, d, "coop", new dev.fragment.rpg.rules.Rng(seed), null));
        }
        return asked;
    }

    /**
     * A click on an enemy's plate aims at it (0.1.43): the plates' places on the screen that Input reads a click against
     * (BattleHud.foeRects) are the places foes() gives them, for plates aimed and not, with and without a word under
     * them, long names, one fallen.
     */
    @Test
    void aPlatesClickPlaceIsWhereThePlateIs() {
        List<BattleHud.Foe> all = List.of(
                new BattleHud.Foe("Wolf", 3, 30, 40, 30, false, null, null, null, true),
                new BattleHud.Foe("Trork Warrior", 3, 50, 80, 50, true, null, null, "Splitting, Burn", true),
                new BattleHud.Foe("Zombie", 3, 0, 60, 0, false, null, null, null, false),
                new BattleHud.Foe("Skeleton Archer", 4, 20, 50, 25, false, null, null, "Rally", true),
                new BattleHud.Foe("Ghoul", 4, 60, 60, 60, false, null, null, null, true));
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.foes(cmd, kit, all);
        int[][] rects = BattleHud.foeRects(all);
        int shown = 0;
        for (int i = 0; i < all.size(); i++) {
            if (!all.get(i).shown()) {
                assertTrue(rects[i] == null, "a fallen enemy has no plate to click");
                continue;
            }
            String id = "#RpgF" + shown++ + ".Anchor";
            JsonObject a = null;
            for (CustomUICommand c : cmd.getCommands()) {
                if (c.type == com.hypixel.hytale.protocol.packets.interface_.CustomUICommandType.Set && id.equals(c.selector)) {
                    a = JsonParser.parseString(c.data).getAsJsonObject().get("0").getAsJsonObject();
                }
            }
            assertNotNull(a, id);
            int[] r = rects[i];
            assertEquals(1920 - BattleHud.FOES_W + a.get("Left").getAsInt(), r[0], all.get(i).name() + ": left");
            assertEquals(BattleHud.FOES_TOP + a.get("Top").getAsInt(), r[1], all.get(i).name() + ": top");
            assertEquals(a.get("Width").getAsInt(), r[2], all.get(i).name() + ": width");
            assertEquals(a.get("Height").getAsInt(), r[3], all.get(i).name() + ": height");
        }
    }

    // ---- the Ranger (R3): her question, her bar and cards, whole runs of hers, with RANGER on in the test's own rules

    /** The rules with the Ranger on: the played set, a copy (the shipped play.json is not touched). */
    static Rules rangerOn() {
        Rules k = Rules.play().copy();
        k.set("RANGER", 1);
        return k;
    }

    /** The same with her key off (the played set has it on since 0.5.0): the game as 0.4.0 offered it. */
    static Rules rangerOff() {
        Rules k = Rules.play().copy();
        k.set("RANGER", 0);
        return k;
    }

    /** The class question offers five with RANGER on, the Ranger last; four with it off; and she can be picked. */
    @Test
    void theRangerIsOfferedAtTheClassQuestionWithHerKeyOn() throws IOException {
        Set<String> ids = ids();
        Look look = Look.load();
        RulesData d = RulesData.defaults();
        for (Rules k : List.of(rangerOff(), rangerOn())) {
            dev.fragment.rpg.rules.Run r = new dev.fragment.rpg.rules.Run(k, d, dev.fragment.rpg.rules.sim.Parties.heroes(d, "solo"),
                    dev.fragment.rpg.rules.sim.Parties.allies(d, "solo"), new dev.fragment.rpg.rules.Rng(1), 2);
            dev.fragment.rpg.stage.Road road = dev.fragment.rpg.stage.Road.first(r, java.util.EnumSet.noneOf(UnitDef.Style.class));
            assertEquals(dev.fragment.rpg.stage.Road.Step.CLASS, road.step());
            List<dev.fragment.rpg.stage.Road.Choice> all = road.choices();
            assertEquals(k.RANGER != 0 ? 5 : 4, all.size(), "the class question");
            for (int raised = -1; raised < all.size(); raised++) {
                UICommandBuilder cmd = new UICommandBuilder();
                Roadside.draw(cmd, kit, look, road, raised, null);
                check(cmd, ids, "the class question, " + raised + " raised");
            }
            if (k.RANGER == 0) continue;
            dev.fragment.rpg.stage.Road.Choice her = all.get(4);
            assertEquals(List.of("Ranger", "Class_Ranger"), List.of(her.name(), look.roadPiece(her.picture())));
            assertEquals(List.of("Rank", "Power", "Reaction"), her.lines().stream().map(dev.fragment.rpg.stage.Road.Line::name).toList());
            assertEquals(List.of("the back", "Steady", "Follow Shot"), her.lines().stream().map(dev.fragment.rpg.stage.Road.Line::value).toList());
            assertNull(road.pick(4));
            while (road.step() != dev.fragment.rpg.stage.Road.Step.DOORS && road.step() != dev.fragment.rpg.stage.Road.Step.FIGHT) {
                assertNull(road.pick(0), road.ask());
            }
            assertEquals("Ranger", road.run().party.get(0).name, "a run of hers");
        }
    }

    /** Her bar and every card of it, level by level, from the kit and inside the card (as everyBarAndCardIsBuiltFromTheKit). */
    @Test
    void herBarAndCardsAreBuiltFromTheKit() throws IOException {
        Rules k = rangerOn();
        RulesData data = RulesData.defaults();
        Deck deck = new Deck(k, Actions.defaults(), Look.load(), kit);
        Set<String> ids = ids(BattleHud.FILES);
        int cards = 0;
        Set<String> said = new TreeSet<>();
        for (int level = 1; level <= 15; level++) {
            Unit u = Unit.hero(k, data.hero("Ranger"), level);
            for (int state = 0; state < 3; state++) {
                u.mana = state == 0 ? 0 : state == 1 ? u.maxMana / 2 : u.maxMana;
                u.sigc = state == 0 ? 0 : state == 1 ? 55 : 100;
                u.uses = state == 0 ? 0 : u.usesMax;
                UICommandBuilder cmd = new UICommandBuilder();
                for (int slot = -1; slot < BattleHud.KEYS; slot++) {
                    if (slot >= 0) {
                        BattleHud.Cell c = deck.cell(u, slot, state);
                        assertTrue(kit.has(c.piece()), u + ": " + c.piece());
                        assertTrue(c.name().length() <= 14, u + ": the name " + c.name());
                        BattleHud.cell(cmd, kit, slot, c, slot == 1);
                    }
                    BattleHud.Card card = deck.card(u, true, slot, state);
                    assertTrue(kit.has(card.piece()), u + ": " + card.piece());
                    assertTrue(card.lines().size() <= BattleHud.CARD_LINES, card.title() + " has " + card.lines().size() + " lines");
                    for (BattleHud.Line l : card.lines()) {
                        assertTrue(l.name().length() <= 7, card.title() + ": the label " + l.name());
                        assertTrue(l.value().length() <= Deck.VALUE_MAX, card.title() + ": the value \"" + l.value() + "\" runs off the card");
                        said.add(card.title() + ": " + l.name() + " " + l.value());
                    }
                    assertTrue(card.todo().length() <= 30 && card.note().length() <= 22, card.title() + ": " + card.todo() + " | " + card.note());
                    assertFalse(card.kind().contains("Plain") || card.kind().contains("Earth"), card.title() + " names an element the rules do not give: " + card.kind());
                    BattleHud.card(cmd, kit, card);
                    cards++;
                }
                check(cmd, ids, u + "'s bar and card");
            }
        }
        assertTrue(cards > 400, cards + " cards");
        for (String want : List.of("Quarry: Quarry Party crits 2 faces lower, 3 turns", "Piercing Shot: Target One enemy and the one behind",
                "Arrow Rain: Target The back rank", "Steady: Shot Keeps the higher of two dice")) {
            assertTrue(said.contains(want), want + " is not on her cards: " + said);
        }
    }

    /**
     * Whole runs of hers through the road (each of the four companies alone, and a party of four with her in it): every
     * question drawn, and at each of her turns her whole bar and every card, as the game would be sent them.
     */
    @Test
    void herRunsHitTheMarkup() throws IOException {
        Rules k = rangerOn();
        RulesData d = RulesData.defaults();
        Look look = Look.load();
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        Set<String> ids = ids();
        int commands = 0, turns = 0;
        for (String kind : List.of("Ranger/Bear+Wolf+Owl", "Ranger/Wolf+Wolf+Owl", "Ranger/Bear+Wolf+Wolf", "Ranger/Bear+Bear+Owl",
                "Tank+Warrior+Ranger+Healer")) {
            dev.fragment.rpg.rules.Run r = new dev.fragment.rpg.rules.Run(k, d, dev.fragment.rpg.rules.sim.Parties.heroes(d, kind),
                    dev.fragment.rpg.rules.sim.Parties.allies(d, kind), new dev.fragment.rpg.rules.Rng(3), 2);
            dev.fragment.rpg.rules.sim.SimPlayer sim = new dev.fragment.rpg.rules.sim.SimPlayer(k, d);
            dev.fragment.rpg.stage.Road road = new dev.fragment.rpg.stage.Road(r);
            while (road.step() != dev.fragment.rpg.stage.Road.Step.OVER) {
                if (road.step() != dev.fragment.rpg.stage.Road.Step.FIGHT) {
                    UICommandBuilder cmd = new UICommandBuilder();
                    Roadside.draw(cmd, kit, look, road, 0, null);
                    commands += check(cmd, ids, kind + ": the road, " + road.ask());
                }
                switch (road.step()) {
                    case DOORS -> {
                        dev.fragment.rpg.rules.Run.Door[] two = road.doors();
                        road.pick(two == null || sim.door(r, two[0], two[1]) == two[0] ? 0 : 1);
                    }
                    case FIGHT -> {
                        dev.fragment.rpg.rules.Fight f = road.enter(null);
                        for (Unit u = f.advance(); u != null; u = f.advance()) {
                            if (u.name.equals("Ranger") && f.asks() == dev.fragment.rpg.rules.Fight.Ask.ORDER) {
                                UICommandBuilder cmd = new UICommandBuilder();
                                for (int slot = 0; slot < BattleHud.KEYS; slot++) {
                                    BattleHud.cell(cmd, kit, slot, deck.cell(u, slot, f.supplies.potions), false);
                                    BattleHud.Card c = deck.card(u, true, slot, f.supplies.potions, f.foes);
                                    assertTrue(c.lines().size() <= BattleHud.CARD_LINES, c.title());
                                    for (BattleHud.Line l : c.lines()) assertTrue(l.value().length() <= Deck.VALUE_MAX, c.title() + ": " + l.value());
                                    BattleHud.card(cmd, kit, c);
                                }
                                commands += check(cmd, ids, kind + ": her bar");
                                turns++;
                            }
                            dev.fragment.rpg.stage.Plays.answer(f, sim, u);
                        }
                        road.done(f);
                    }
                    case REST -> {
                        dev.fragment.rpg.rules.Run.Rest rest = sim.rest(r);
                        road.pick(rest == dev.fragment.rpg.rules.Run.Rest.CAMP ? 0 : rest == dev.fragment.rpg.rules.Run.Rest.BREATHER ? 1 : 2);
                    }
                    case DRINKS -> {
                        sim.drinks(r);
                        road.pick(road.choices().size() - 1);
                    }
                    case STYLE -> {
                        dev.fragment.rpg.rules.Run.Offer o = r.offer();
                        road.pick(o.styles().indexOf(sim.style(r, o)));
                    }
                    case LEARN -> {
                        dev.fragment.rpg.rules.Run.Learn l = r.learning();
                        road.pick(l.options().indexOf(sim.leave(r, l)));
                    }
                    case CARDS -> road.pick(sim.card(r, r.cardOffer()));
                    case EVOLVE -> road.pick(sim.evolve(r, r.evolution()) ? 0 : 1);
                    default -> { }
                }
            }
        }
        assertTrue(turns > 100, turns + " of her turns");
        System.out.println("UiMarkupTest: the Ranger's runs, " + turns + " of her turns, " + commands + " commands");
    }

    /** Her Quarry's word fits under every enemy's plate beside an Omen's words (BattleHud.tagFits), or Battle.tag leaves it out. */
    @Test
    void quarrysWordFitsBesideAnOmensWords() {
        RulesData d = RulesData.defaults();
        int fit = 0;
        for (UnitDef e : d.enemies()) {
            for (boolean aim : new boolean[]{false, true}) {
                assertTrue(BattleHud.tagFits(e.name, aim, "Quarry"), e.name);
                if (BattleHud.tagFits(e.name, aim, "Winds up 3, Quarry +1")) fit++;
            }
        }
        System.out.println("UiMarkupTest: \"Winds up 3, Quarry +1\" fits under " + fit + " of " + 2 * d.enemies().size() + " plates");
    }

    // ---- the Skald (R6): her question, her bar and cards, whole runs of hers, her tag, with SKALD on in the test's own rules

    /** The played set with the Skald on, a copy (the shipped play.json is not touched). */
    static Rules skaldOn() {
        Rules k = Rules.play().copy();
        k.set("SKALD", 1);
        return k;
    }

    /** The class question offers six with SKALD on, the Skald sixth; five with it off (the played set); and she can be picked. */
    @Test
    void theSkaldIsOfferedSixthAtTheClassQuestionWithHerKeyOn() throws IOException {
        Set<String> ids = ids();
        Look look = Look.load();
        RulesData d = RulesData.defaults();
        for (Rules k : List.of(Rules.play(), skaldOn())) {
            dev.fragment.rpg.rules.Run r = new dev.fragment.rpg.rules.Run(k, d, dev.fragment.rpg.rules.sim.Parties.heroes(d, "solo"),
                    dev.fragment.rpg.rules.sim.Parties.allies(d, "solo"), new dev.fragment.rpg.rules.Rng(1), 2);
            dev.fragment.rpg.stage.Road road = dev.fragment.rpg.stage.Road.first(r, java.util.EnumSet.noneOf(UnitDef.Style.class));
            assertEquals(dev.fragment.rpg.stage.Road.Step.CLASS, road.step());
            List<dev.fragment.rpg.stage.Road.Choice> all = road.choices();
            assertEquals(k.SKALD != 0 ? 6 : 5, all.size(), "the class question");
            assertTrue(all.size() <= BattleHud.KEYS, "the bar has nine cells");
            for (int raised = -1; raised < all.size(); raised++) {
                UICommandBuilder cmd = new UICommandBuilder();
                Roadside.draw(cmd, kit, look, road, raised, null);
                check(cmd, ids, "the class question, " + raised + " raised");
            }
            if (k.SKALD == 0) {
                for (dev.fragment.rpg.stage.Road.Choice c : all) assertNotEquals("Skald", c.name(), "she is not offered with her key off");
                continue;
            }
            dev.fragment.rpg.stage.Road.Choice her = all.get(5);
            assertEquals(List.of("Skald", "Class_Skald"), List.of(her.name(), look.roadPiece(her.picture())));
            assertTrue(kit.has("Class_Skald"), "her class picture is in the kit");
            assertEquals(List.of("Rank", "Power", "Reaction"), her.lines().stream().map(dev.fragment.rpg.stage.Road.Line::name).toList());
            assertEquals(List.of("the back", "Encore", "Refrain"), her.lines().stream().map(dev.fragment.rpg.stage.Road.Line::value).toList());
            assertNull(road.pick(5));
            while (road.step() != dev.fragment.rpg.stage.Road.Step.DOORS && road.step() != dev.fragment.rpg.stage.Road.Step.FIGHT) {
                assertNull(road.pick(0), road.ask());
            }
            assertEquals("Skald", road.run().party.get(0).name, "a run of hers");
        }
    }

    /**
     * Her bar and every card of it, level by level, from the kit and inside the card (as everyBarAndCardIsBuiltFromTheKit),
     * with and without a Tempo on her; her moves show their own pictures (K3), never the Strike's in their place.
     */
    @Test
    void theSkaldsBarAndCardsAreBuiltFromTheKit() throws IOException {
        Rules k = skaldOn();
        RulesData data = RulesData.defaults();
        Look look = Look.load();
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        Set<String> ids = ids(BattleHud.FILES);
        int cards = 0;
        Set<String> said = new TreeSet<>(), cost = new TreeSet<>();
        for (int level = 1; level <= 15; level++) {
            Unit u = Unit.hero(k, data.hero("Skald"), level);
            for (int state = 0; state < 4; state++) {
                u.mana = state == 0 ? 0 : state == 1 ? u.maxMana / 2 : u.maxMana;
                u.sigc = state == 0 ? 0 : state == 1 ? 55 : 100;
                u.uses = state == 0 ? 0 : u.usesMax;
                u.tempo = state == 3 || state == 0;     // a Tempo on her (she may be her own ally): with no mana, and with some
                if (state == 3) u.mana = 0;
                UICommandBuilder cmd = new UICommandBuilder();
                for (int slot = -1; slot < BattleHud.KEYS; slot++) {
                    if (slot >= 0) {
                        BattleHud.Cell c = deck.cell(u, slot, state);
                        assertTrue(kit.has(c.piece()), u + ": " + c.piece());
                        assertTrue(c.name().length() <= 14, u + ": the name " + c.name());
                        BattleHud.cell(cmd, kit, slot, c, slot == 1);
                        Skill s = Deck.skillAt(u, slot);
                        if (s != null && !s.strike) {
                            assertNotEquals("Skill_Strike", c.piece(), s.name + " shows the Strike's picture: its own is in the kit");
                            if (u.tempo && s.cost > 0 && s.cost <= k.TEMPO_MAX) cost.add(s.name + " " + c.cost());
                        }
                    }
                    BattleHud.Card card = deck.card(u, true, slot, state);
                    assertTrue(kit.has(card.piece()), u + ": " + card.piece());
                    assertTrue(card.lines().size() <= BattleHud.CARD_LINES, card.title() + " has " + card.lines().size() + " lines");
                    for (BattleHud.Line l : card.lines()) {
                        assertTrue(l.name().length() <= 7, card.title() + ": the label " + l.name());
                        assertTrue(l.value().length() <= Deck.VALUE_MAX, card.title() + ": the value \"" + l.value() + "\" runs off the card");
                        said.add(card.title() + ": " + l.name() + " " + l.value());
                    }
                    assertTrue(card.todo().length() <= 30 && card.note().length() <= 22, card.title() + ": " + card.todo() + " | " + card.note());
                    BattleHud.card(cmd, kit, card);
                    cards++;
                }
                check(cmd, ids, u + "'s bar and card");
            }
        }
        assertTrue(cards > 500, cards + " cards");
        assertEquals("Skill_Encore", deck.powerPiece(UnitDef.Power.ENCORE), "Encore's picture");
        for (String want : List.of("War Chant: Verses +3, up to 3", "Tempo: Tempo Its next skill to 20 mana is free",
                "Anthem: Anthem Each ally's next roll: best of two", "Anthem: Verses Your pool fills to 3",
                "Encore: Verses Your pool fills to 3", "Jeer: Cost Free: Tempo (6 mana)", "Strike: Damage 0.6 x Magic")) {
            assertTrue(said.contains(want), want + " is not on her cards: " + said);
        }
        for (String c : cost) assertTrue(c.endsWith(" FREE"), "a skill her Tempo frees shows FREE on the bar: " + cost);
        assertFalse(cost.isEmpty(), "no Tempo was shown");
        System.out.println("UiMarkupTest: the Skald's bar, " + cards + " cards; freed by a Tempo: " + cost);
    }

    /**
     * Whole runs of hers through the road (each of the four companies alone, and Tank+Warrior+Skald+Healer): every question
     * drawn, and at each of her turns her whole bar and every card, and every member's tag, as the game would be sent them.
     */
    @Test
    void theSkaldsRunsHitTheMarkup() throws IOException {
        Rules k = skaldOn();
        RulesData d = RulesData.defaults();
        Look look = Look.load();
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        Set<String> ids = ids();
        int commands = 0, turns = 0, tags = 0;
        for (String kind : List.of("Skald/Bear+Wolf+Owl", "Skald/Wolf+Wolf+Owl", "Skald/Bear+Wolf+Wolf", "Skald/Bear+Bear+Owl",
                "Tank+Warrior+Skald+Healer")) {
            dev.fragment.rpg.rules.Run r = new dev.fragment.rpg.rules.Run(k, d, dev.fragment.rpg.rules.sim.Parties.heroes(d, kind),
                    dev.fragment.rpg.rules.sim.Parties.allies(d, kind), new dev.fragment.rpg.rules.Rng(3), 2);
            dev.fragment.rpg.rules.sim.SimPlayer sim = new dev.fragment.rpg.rules.sim.SimPlayer(k, d);
            dev.fragment.rpg.stage.Road road = new dev.fragment.rpg.stage.Road(r);
            while (road.step() != dev.fragment.rpg.stage.Road.Step.OVER) {
                if (road.step() != dev.fragment.rpg.stage.Road.Step.FIGHT) {
                    UICommandBuilder cmd = new UICommandBuilder();
                    Roadside.draw(cmd, kit, look, road, 0, null);
                    commands += check(cmd, ids, kind + ": the road, " + road.ask());
                }
                switch (road.step()) {
                    case DOORS -> {
                        dev.fragment.rpg.rules.Run.Door[] two = road.doors();
                        road.pick(two == null || sim.door(r, two[0], two[1]) == two[0] ? 0 : 1);
                    }
                    case FIGHT -> {
                        dev.fragment.rpg.stage.StagePlayer stage = new dev.fragment.rpg.stage.StagePlayer(k, Actions.defaults(), null);
                        dev.fragment.rpg.rules.Fight f = road.enter(stage);
                        stage.watch(f.party, f.foes);
                        List<BattleUnit> rows = new java.util.ArrayList<>();
                        for (Unit u : f.party) rows.add(new BattleUnit(u, false, null, new org.joml.Vector3d(), 0f));
                        for (Unit u = f.advance(); ; u = f.advance()) {
                            for (dev.fragment.rpg.stage.Cue c : stage.take().cues) {        // the tags' words, as PlateCue keeps them
                                if (c.kind != dev.fragment.rpg.stage.Cue.Kind.PLATE || c.text == null) continue;
                                for (BattleUnit b : rows) {
                                    if (b.unit != c.unit) continue;
                                    if (c.what.equals("keyword-on") || c.what.equals("keyword-again")) b.marks.add(c.text);
                                    if (c.what.equals("keyword-off")) b.marks.remove(c.text);
                                }
                            }
                            if (u == null) break;
                            UICommandBuilder tagCmd = new UICommandBuilder();
                            for (int i = 0; i < rows.size(); i++) {
                                BattleUnit b = rows.get(i);
                                b.shownShield = b.unit.shield;
                                String tag = Battle.partyTag(b);
                                if (tag == null) continue;
                                assertTrue(BattleHud.partyTagFits(tag), kind + ": " + b.unit.name + "'s tag \"" + tag + "\" runs past its row");
                                if (b.unit.name.equals("Skald") && b.unit.verses > 0) {
                                    assertTrue(tag.startsWith("VERSES " + b.unit.verses), kind + ": her pool leads her tag: " + tag);
                                }
                                BattleHud.partyTag(tagCmd, kit, i, tag);
                                tags++;
                            }
                            commands += check(tagCmd, ids, kind + ": the party's tags");
                            if (u.name.equals("Skald") && f.asks() == dev.fragment.rpg.rules.Fight.Ask.ORDER) {
                                UICommandBuilder cmd = new UICommandBuilder();
                                for (int slot = 0; slot < BattleHud.KEYS; slot++) {
                                    BattleHud.cell(cmd, kit, slot, deck.cell(u, slot, f.supplies.potions), false);
                                    BattleHud.Card c = deck.card(u, true, slot, f.supplies.potions, f.foes);
                                    assertTrue(c.lines().size() <= BattleHud.CARD_LINES, c.title());
                                    for (BattleHud.Line l : c.lines()) assertTrue(l.value().length() <= Deck.VALUE_MAX, c.title() + ": " + l.value());
                                    BattleHud.card(cmd, kit, c);
                                }
                                commands += check(cmd, ids, kind + ": her bar");
                                turns++;
                            }
                            dev.fragment.rpg.stage.Plays.answer(f, sim, u);
                        }
                        road.done(f);
                    }
                    case REST -> {
                        dev.fragment.rpg.rules.Run.Rest rest = sim.rest(r);
                        road.pick(rest == dev.fragment.rpg.rules.Run.Rest.CAMP ? 0 : rest == dev.fragment.rpg.rules.Run.Rest.BREATHER ? 1 : 2);
                    }
                    case DRINKS -> {
                        sim.drinks(r);
                        road.pick(road.choices().size() - 1);
                    }
                    case STYLE -> {
                        dev.fragment.rpg.rules.Run.Offer o = r.offer();
                        road.pick(o.styles().indexOf(sim.style(r, o)));
                    }
                    case LEARN -> {
                        dev.fragment.rpg.rules.Run.Learn l = r.learning();
                        road.pick(l.options().indexOf(sim.leave(r, l)));
                    }
                    case CARDS -> road.pick(sim.card(r, r.cardOffer()));
                    case EVOLVE -> road.pick(sim.evolve(r, r.evolution()) ? 0 : 1);
                    default -> { }
                }
            }
        }
        assertTrue(turns > 100, turns + " of her turns");
        System.out.println("UiMarkupTest: the Skald's runs, " + turns + " of her turns, " + tags + " party tags, " + commands + " commands");
    }

    /**
     * Her pool's word on her plate's tag: "Verses 3, Tempo +1" (the status as an enemy's plate would write it) and every
     * form a member's row writes (one word, and "+N" for the rest) fit the row's tag (BattleHud.partyTagFits); the
     * longest, "VERSES 3 +1", closes up to "VERSES 3+1". With no pool word nothing is closed up: no other tag is that long.
     */
    @Test
    void herPoolsWordFitsHerTag() {
        RulesData d = RulesData.defaults();
        Rules k = skaldOn();
        Unit sk = Unit.hero(k, d.hero("Skald"), 5);
        BattleUnit b = new BattleUnit(sk, false, null, new org.joml.Vector3d(), 0f);
        int longest = 0;
        String widest = null;
        for (int v = 1; v <= 3; v++) {
            for (List<String> more : List.of(List.<String>of(), List.of("tempo"), List.of("tempo", "anthem"), List.of("burn", "chill", "guard", "rally", "anthem", "tempo",
                    "buffet", "stagger", "cover"))) {
                b.marks.clear();
                b.marks.addAll(more);
                b.marks.add("verses " + v);
                String tag = Battle.partyTag(b);
                assertTrue(tag.startsWith("VERSES " + v), tag);
                assertTrue(BattleHud.partyTagFits(tag), "\"" + tag + "\" runs past her row's tag");
                if (tag.length() > longest) {
                    longest = tag.length();
                    widest = tag;
                }
                if (more.size() == 2) assertEquals("Verses " + v + ", Tempo +1", b.status(2), "as an enemy's plate would write it");
            }
        }
        assertEquals("VERSES 3+1", Battle.partyTag(withMarks(b, "verses 3", "tempo")));
        assertEquals("VERSES 2", Battle.partyTag(withMarks(b, "verses 2")));
        assertEquals("BURN +1", Battle.partyTag(withMarks(b, "burn", "guard")), "a tag with no pool, as before");
        assertEquals("STAGGER +1", Battle.partyTag(withMarks(b, "stagger", "dazzled")), "the longest of the others, as before");
        assertTrue(BattleHud.partyTagFits("STAGGER +1") && !BattleHud.partyTagFits("VERSES 3 +1"));
        System.out.println("UiMarkupTest: her tag's longest is \"" + widest + "\" (" + longest + " letters, " + (20 + 8 * longest) + " of 104 px)");
    }

    private static BattleUnit withMarks(BattleUnit b, String... marks) {
        b.marks.clear();
        b.marks.addAll(List.of(marks));
        return b;
    }
}
