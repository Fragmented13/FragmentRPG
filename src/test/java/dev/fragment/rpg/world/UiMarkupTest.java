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

    /** The kit's sheets, which a Sprite plays. */

    private final Kit kit = Kit.load();
    private final Look look = Look.load();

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
        Set<String> shown = new TreeSet<>(Set.of("Check11.ui", "Plates.ui"));          // the two a check shows, and all the interface appends: nothing lies in the pack unused
        shown.addAll(List.of(BattleHud.FILES));
        shown.addAll(List.of(BattleHud.PAGES));
        assertEquals(shown, names);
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
            BufferedImage one = ImageIO.read(KIT.resolve(name + ".png").toFile());
            assertNotNull(one, name + ".png");
            int[] file = kit.once(name);                                // (what is large, or soft, has one file alone, as large as tools/atlas.py lets it be)
            if (file != null) {
                assertEquals(file[0] + "x" + file[1], one.getWidth() + "x" + one.getHeight(), name + ".png");
                assertFalse(Files.exists(KIT.resolve(name + "@2x.png")), name + "@2x.png: it has one size");
                assertEquals(piece.w() / (double) piece.h(), file[0] / (double) file[1], 0.05 * piece.w() / piece.h() + 1.0 / file[1], name + " is drawn in another shape than it has");
                assertEquals(0, piece.border(), name + ": a 9-slice's border counts in the client's own units: it has both files");
                continue;
            }
            if (kit.sheet(name)) {                                // a sheet a Sprite plays: at one size, 2,048 px a side at most
                assertEquals(piece.w() + "x" + piece.h(), one.getWidth() + "x" + one.getHeight(), name + ".png");
                assertFalse(Files.exists(KIT.resolve(name + "@2x.png")), name + "@2x.png: a sheet has one size");
                assertTrue(piece.w() <= 2048 && piece.h() <= 2048, name + " is " + piece.w() + "x" + piece.h());
                continue;
            }
            // what is small has a px and two for each unit of the client's: it is as large as it is drawn (tools/zoom.py), so that the client has nothing to shrink
            int[] own = kit.file(name);
            BufferedImage two = ImageIO.read(KIT.resolve(name + "@2x.png").toFile());
            assertNotNull(two, name + "@2x.png");
            assertEquals(own[0] + "x" + own[1], one.getWidth() + "x" + one.getHeight(), name + ".png");
            assertEquals(2 * own[0] + "x" + 2 * own[1], two.getWidth() + "x" + two.getHeight(), name + "@2x.png");
            double z = name.matches("Num[A-Z].*") ? Zoom.POPS : Zoom.ALL;
            if (!name.equals("Probe")) for (int i = 0; i < 2; i++) assertEquals(Math.max(1, Zoom.out(i == 0 ? piece.w() : piece.h(), z)), own[i], 0.01, name + " is " + piece.w() + " by " + piece.h() + " of ours, and its file " + own[0] + " by " + own[1]);
            assertTrue(2 * piece.border() < Math.min(own[0], own[1]) || piece.border() == 0, name + ": its border leaves no middle");
            assertTrue(name.matches("[A-Za-z0-9_]+"), name);
        }
    }

    // ---------------------------------------------------------------------------------- the code, run against the markup

    /** Checks every command in the builder against the ids given, and the textures it names against the kit ({@link UiCommands}). Returns how many. */
    private int check(UICommandBuilder cmd, Set<String> ids, String what) {
        return UiCommands.check(kit, cmd, ids, what);
    }

    private void piece(String name, String where) {
        UiCommands.piece(kit, name, where);
    }

    private static BattleHud.Pennant pennant(int i, BattleHud.Pics pics) {
        Look look = Look.load();
        BattleHud.Face f = i == 0 ? BattleHud.Face.piece("Face_Mage")
                : pics != BattleHud.Pics.NONE && i % 2 == 1 ? BattleHud.Face.asset("Icons/ModelsGenerated/Wolf_Black.png", look.head("Wolf_Black"))
                : pics != BattleHud.Pics.NONE && i % 4 == 2 ? BattleHud.Face.asset("Icons/ModelsGenerated/Owl_Snowy.png", null)       // no head named
                : BattleHud.Face.piece(i % 3 == 0 ? "Mark_Trork" : i % 5 == 0 ? "Face_Quince" : "Mark_Skull");
        return new BattleHud.Pennant(f, i >= 2, i % 4 == 3);
    }

    @Test
    void everyCommandTheInterfaceSendsHitsTheMarkup() throws IOException {
        Set<String> ids = ids(BattleHud.FILES);
        int n = 0;
        assertNotNull(look.head("Wolf_Black"), "look.json names no head for the wolf");
        for (BattleHud.Pics pics : BattleHud.Pics.values()) {
            // the turn rail: from nobody to more units than it has places, every one of them acting in turn
            for (int units = 0; units <= BattleHud.PENNANTS + 2; units++) {
                List<BattleHud.Pennant> order = new ArrayList<>();
                for (int i = 0; i < units; i++) order.add(pennant(i, pics));
                for (int acting = -1; acting < units; acting++) {
                    for (int round : new int[]{1, 9, 10, 47, 120}) {
                        UICommandBuilder cmd = new UICommandBuilder();
                        BattleHud.rail(cmd, kit, round, order, acting, pics);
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
            List<BattleHud.Status> on = List.of(new BattleHud.Status("St_Burn", null), new BattleHud.Status("St_Shield", "12"));
            for (int members = 1; members <= BattleHud.PARTY_ROWS + 1; members++) {
                for (int i = 0; i < members; i++) {
                    UICommandBuilder cmd = new UICommandBuilder();
                    BattleHud.partyRow(cmd, kit, i, members, true, i == 1, i == 0, pennant(i, pics).face(), i % 2 == 0, pics);
                    BattleHud.partyRow(cmd, kit, i, members, false, false, false, null, false, pics);
                    BattleHud.partyActing(cmd, kit, i, members, true);
                    for (int hp : new int[]{0, 1, 10, 54}) {
                        BattleHud.partyHp(cmd, kit, i, hp, 54);
                        BattleHud.partyLoss(cmd, kit, i, hp + 0.4, 54);
                        BattleHud.partyMana(cmd, kit, i, hp, 64);
                        BattleHud.partyCharge(cmd, i, hp * 2 - 10);
                        BattleHud.partyIncoming(cmd, kit, i, hp * 20);
                    }
                    BattleHud.partyStatuses(cmd, i, on);
                    BattleHud.partyStatuses(cmd, i, List.of());
                    n += check(cmd, ids, "the party's plate " + i);
                }
            }
        }
        // the skill bar: every kind of cell, chosen and not; and its slide
        BattleHud.Cell[] cells = {
                new BattleHud.Cell("Skill_Strike", true, null, BattleHud.INK, "Strike", null, -1), new BattleHud.Cell("Skill_Fireball", false, "12", BattleHud.RED, "Fireball", "4 more", -1),
                new BattleHud.Cell("Skill_Lock", false, null, null, "", null, -1), new BattleHud.Cell("Skill_Explosion", false, "", null, "Explosion", "Lv 5", -1),
                new BattleHud.Cell("Skill_Inferno", false, null, null, "Inferno", null, 30), new BattleHud.Cell("Skill_HoldTheLine", true, null, null, "Hold the Line", null, 100),
                new BattleHud.Cell("Skill_Potion", true, "x2", BattleHud.INK, "Potion", null, -1)};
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
        for (int step = 0; step <= PanelCue.STEPS; step++) BattleHud.barAt(bar, kit, BattleHud.BAR_OUT + (BattleHud.BAR_IN - BattleHud.BAR_OUT) * step / PanelCue.STEPS);
        BattleHud.barShown(bar, true);
        BattleHud.cardShown(bar, false);
        n += check(bar, ids, "the skill bar's slide");
        // the ribbon: a move with its picture and its die, a question, the two results, and away
        String[][] said = {{"Mini_Fireball", "Fireball", "12 \u00b7 needs 9"}, {null, "Turn the 3 into an 18?", null}, {null, "Victory", null}, {null, "Defeat", null}, {null, null, null}, {null, null, "Pick a door"},
                {"Mini_HoldTheLine", "Hold the Line", "8/18 keeps 18 flipped \u00b7 needs 11, 12 and 14: a critical hit, and more than fits"}};
        for (String[] r : said) {
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.ribbon(cmd, kit, r[0], r[1], r[2]);
            n += check(cmd, ids, "the ribbon for " + r[1]);
        }
        // a boss's plate: with everything on it, half gone, raging, with each kind of thing that builds up; and away
        List<BattleHud.Status> five = List.of(new BattleHud.Status("St_Shield", "188"), new BattleHud.Status("St_Burn", null), new BattleHud.Status("St_Chill", null), new BattleHud.Status("St_Stagger", null), new BattleHud.Status("St_Rally", null));
        for (String key : List.of("TrorkChieftain", "AberrantBrute", "VoidGuardian")) for (int state = 0; state < 6; state++) {
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.boss(cmd, kit, new BattleHud.Boss(key, state % 2 == 0 ? "Trork Chieftain" : "Somebody Else", state * 9, 40, state * 9 + 3.5, state == 2, five.subList(0, state), state % 2 == 0, state % 3 == 0 ? 0 : 0.5, state > 3,
                    state == 0 ? null : List.of("Bloat", "Heat", "Blade").get(state % 3), state % 4, 5));
            BattleHud.boss(cmd, kit, null);
            n += check(cmd, ids, "a boss's plate");
        }
        // over the bodies: marks of every kind, the one under the pointer open, a line of health alone; and blows
        List<String> shapes = List.of("Blade", "Blades", "Shield", "Mend", "Rally", "Skull", "Broken"), sides = List.of("Glass", "Door", "Egg", "Puff", "Boot");
        for (int count = 0; count <= Marks.SLOTS + 1; count++) {
            List<Marks.Mark> all = new ArrayList<>();
            for (int j = 0; j < count; j++) all.add(new Marks.Mark(900 + 130 * j, 560, shapes.get(j % 7), j % 3 == 0, j % 4 == 3 ? null : "18", j % 2 == 0 ? null : sides.get(j / 2 % 5), j, j % 3, j % 3 == 2 ? 6 : 0, j % 5 == 4 ? -1 : j / 9.0, j / 9.0 - 0.3, 0).aimed(j % 3 - 1));
            for (int open = -1; open < Math.min(Marks.SLOTS, count); open++) {
                UICommandBuilder cmd = new UICommandBuilder();
                List<int[]> panels = Marks.panels(kit, count % 2 == 0);
                int[][] at = Marks.settle(kit, all, panels);
                Marks.Look l = open < 0 ? null : new Marks.Look("Trork Doctor Witch", 1288, open / 9.0, all.get(open), open % 3 == 2 ? null : new Marks.Cast(open % 2 == 0 ? 11 : 0, open % 3 - 1, 7 * open, open % 2 == 0 ? "Fire" : "Steel", BattleHud.INK, open % 2, open == 4),
                        List.of(new Marks.Ill("St_Burn", "Burning"), new Marks.Ill("St_Shield", "Shield 188"), new Marks.Ill("St_Regenerating", "Heals itself")).subList(0, open % 4), open % 2 == 0 ? "" : "Holds: Skeleton Archer");
                Marks.draw(cmd, kit, all, at, open, l, l == null ? null : Marks.beside(at[open], Marks.size(kit, l), panels, null, List.of()));
                Marks.struck(cmd, kit, List.of(new Marks.Struck(900, 500, 0.4, 0.7), new Marks.Struck(1200, 20, 0, 0.2)));
                Marks.struck(cmd, kit, List.of());
                Marks.hide(cmd);
                n += check(cmd, ids, count + " marks");
            }
        }
        for (Pops.Tone tone : Pops.Tone.values()) {
            for (String[] p : new String[][]{{"-138", null}, {"34!", "Critical hit"}, {null, "Miss"}, {"+22", "Mended"}, {"1234567", null}}) {
                for (int slot = 0; slot < Pops.SLOTS; slot++) {
                    UICommandBuilder cmd = new UICommandBuilder();
                    for (int s = 0; s < 4; s++) Pops.draw(cmd, kit, slot, 900, 500, tone, p[0], p[1], BattleHud.SIG, Pops.swell(s), s == 0);
                    n += check(cmd, ids, "a blow's number " + p[0]);
                }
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

    /**
     * The stage's picture (/rpg stage, 0.1.31): the hero's turn for whoever stands there, built from the interface's own
     * blocks. Every command of it, for every formation the stage names and for parties of classes, hits the markup and
     * the kit, and uses nothing the game has not been seen to take.
     */
    @Test
    void theStagesPictureHitsTheMarkup() throws IOException {
        Set<String> ids = ids(BattleHud.FILES);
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
            // a class's mark and a creature's head, as a fight chooses them
            assertEquals(BattleHud.Face.piece("Face_Mage"), StagePicture.face(look, kit, "Mage", true));
            assertEquals(BattleHud.Face.piece("Face_Wolf"), StagePicture.face(look, kit, "Wolf", false), "a creature shows our painting of its head");
        }
        System.out.println("UiMarkupTest: the stage's picture, " + pictures + " formations, " + n + " commands");
        assertTrue(pictures >= 15 && n > 2000);
        // its cells are a Mage's turn: every picture in the kit, and the cell raised in the picture is one that can be used
        assertEquals(BattleHud.KEYS, StagePicture.CELLS.length);
        for (BattleHud.Cell c : StagePicture.CELLS) piece(c.piece(), "the stage's bar");
        assertTrue(StagePicture.CELLS[1].open(), "the raised cell");
    }

    /** The moves of a hero's own that show the Strike's picture for want of one: none. */
    private void bar(Deck deck, Unit u, int potions, List<Unit> foes, Set<String> ids, Set<String> plain) {
        UICommandBuilder cmd = new UICommandBuilder();
        for (int slot = -1; slot < BattleHud.KEYS; slot++) {
            if (slot >= 0) {
                BattleHud.Cell c = deck.cell(u, slot, potions);
                assertTrue(kit.has(c.piece()), u + ": " + c.piece());
                BattleHud.cell(cmd, kit, slot, c, slot == 1);
                Skill s = Deck.skillAt(u, slot);
                if (c.piece().equals("Skill_Strike") && (s == null || !s.strike)) plain.add(c.name());
            }
            BattleHud.Card c = deck.card(u, slot, potions, foes == null || foes.isEmpty() ? null : foes.get(0));
            card(cmd, c, u.toString());
            if (c.why() != null) assertTrue(c.why().length() <= Input.CALL, u + ", " + c.title() + ": why it cannot be used is no short word: " + c.why());
        }
        check(cmd, ids, u + "'s bar and card");
    }

    /** A card is built from the kit and says something: its number or a few words, no brace, no percentage. */
    private void card(UICommandBuilder cmd, BattleHud.Card card, String whose) {
        assertTrue(kit.has(card.piece()), whose + ": " + card.piece());
        String say = dev.fragment.rpg.stage.Words.plain(card.say());
        assertTrue(say.matches("(?s)[A-Z0-9+\"].*[.?!]"), whose + ", " + card.title() + ": \"" + say + "\"");
        assertFalse(say.contains("%") || say.contains("{") || say.contains(" x "), card.title() + " says a formula: " + say);
        for (BattleHud.Fact f : card.facts()) assertTrue(kit.has(f.piece()), card.title() + ": " + f.piece());
        if (card.cost() != null) assertTrue(kit.has(card.cost().piece()) && card.cost().text().matches("\\d+"), card.title() + ": " + card.cost());
        whole(card, whose);
        BattleHud.card(cmd, kit, card, false);
        BattleHud.card(cmd, kit, card, true);
    }

    /** Nothing of a card is left out, and none of its lines is so wide in the client that it ends in dots ("the first hit on each of y...", his game, Dec 24). */
    private void whole(BattleHud.Card card, String whose) {
        Places p = kit.places;
        int w = p.at("RpgCardS0").w();
        List<List<Lines.Run>> say = Lines.of(p, card.why() != null ? card.why() : card.say(), BattleHud.SAY_PX, w, "", a -> "");
        assertTrue(say.size() <= BattleHud.SAYS, whose + ", " + card.title() + ": " + say.size() + " lines: " + dev.fragment.rpg.stage.Words.plain(card.say()));
        for (List<Lines.Run> l : say) assertTrue(Lines.drawn(p, l, BattleHud.SAY_PX) <= w, whose + ", " + card.title() + ": " + l);
        tall.merge(say.size(), 1, Integer::sum);
        if (card.answers().isEmpty()) return;
        assertEquals(2, card.answers().size(), whose + ", " + card.title() + ": a question has two answers");
        int wide = p.at("RpgCardAns0").left() + Zoom.units(24);
        for (String a : card.answers()) wide += p.at("RpgCardAns0Text").left() + BattleHud.roomy(kit, a, BattleHud.READ);
        assertTrue(wide <= p.at("RpgCardAll").w() - Zoom.units(9), whose + ", " + card.title() + ": its answers are " + wide + " wide: " + card.answers());
    }

    /** How many cards have so many lines of text. */
    private final java.util.Map<Integer, Integer> tall = new java.util.TreeMap<>();

    /** Every evolution of every hero's spells on its card in a fight, at the first level and the last, with mana and without, and what a click on it can answer. */
    @Test
    void noLineOfACardEndsInDots() throws IOException {
        Rules k = PageScenes.played();
        k.set("RANGER", 1);
        RulesData data = RulesData.defaults();
        dev.fragment.rpg.rules.growth.Growth growth = dev.fragment.rpg.rules.growth.Growth.defaults(data);
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        List<Unit> foes = new ArrayList<>();
        for (UnitDef d : data.enemies()) if (foes.size() < 5) foes.add(Unit.enemy(k, d, dev.fragment.rpg.rules.Run.plan(k).get(8), k.NORMAL, false, 1));
        for (Unit f : foes) f.team = foes;
        int cards = 0;
        UICommandBuilder cmd = new UICommandBuilder();
        for (String c : List.of("Tank", "Warrior", "Mage", "Healer", "Ranger")) for (int level : new int[]{1, 9, 15}) {
            Unit u = Unit.hero(k, data.hero(c), level);
            List<Skill> kit0 = new ArrayList<>(u.kit);
            Skill sig = u.sig;
            for (int slot = 0; slot < BattleHud.KEYS; slot++) {
                Skill s = slot == Deck.POWER || slot == Deck.GUARD || slot == Deck.POTION ? null : Deck.skillAt(u, slot);
                List<String> forms = new ArrayList<>(List.of(""));
                if (s != null) growth.formsOf(s.name).forEach(f -> forms.add(f.id));
                for (String form : forms) {
                    if (!form.isEmpty()) {
                        Skill m = growth.move(s.name, java.util.Map.of(s.name, form), java.util.Map.of(), c);
                        if (slot == Deck.SIGNATURE) u.sig = m;
                        else u.kit.set(kit0.indexOf(s), m);
                    }
                    for (double mana : new double[]{0, u.maxMana}) {
                        u.mana = mana;
                        u.sigc = mana > 0 ? 100 : 40;
                        card(cmd, deck.card(u, slot, mana > 0 ? 2 : 0, foes.get(cards % foes.size())), c + " " + level);
                        cards++;
                    }
                    u.kit = new ArrayList<>(kit0);
                    u.sig = sig;
                }
            }
        }
        assertTrue(cards > 400, cards + " cards");
        System.out.println("UiMarkupTest: " + cards + " cards of the heroes' moves, by how many lines they take: " + tall);
        assertTrue(tall.getOrDefault(1, 0) + tall.getOrDefault(2, 0) >= 0.97 * cards, "a move is said in two lines: " + tall);
    }

    /** The question about a die: every pair there is, at the most it can say of both sides, for the longest names. */
    @Test
    void theDiesQuestionIsWhole() throws IOException {
        RulesData data = RulesData.defaults();
        List<String> names = new ArrayList<>(List.of("Barnaby", "Healer"));
        for (UnitDef d : data.enemies()) names.add(d.name);
        names.sort((a, b) -> kit.places.width(b, BattleHud.SAY_PX) - kit.places.width(a, BattleHud.SAY_PX));
        Places p = kit.places;
        for (int a = 1; a <= 20; a++) for (int b = 0; b <= 20; b++) for (int degree : new int[]{dev.fragment.rpg.rules.Dice.MISS, dev.fragment.rpg.rules.Dice.GRAZE, dev.fragment.rpg.rules.Dice.HIT, dev.fragment.rpg.rules.Dice.CRIT}) {
            int[] lies = b == 0 ? new int[]{a} : new int[]{a, b}, turned = b == 0 ? new int[]{21 - a} : new int[]{21 - a, b};
            boolean hits = degree > dev.fragment.rpg.rules.Dice.MISS;
            String one = Flips.tells(lies, degree, hits ? 288 : 0, hits ? 3 : 0, hits ? 144 : 0), other = Flips.tells(turned, dev.fragment.rpg.rules.Dice.CRIT, 288, 3, 144);
            for (String who : List.of(names.get(0), names.get(1), "Mage")) whole(new BattleHud.Card("Skill_Strike", "Turn the die over?", Input.rolled(who, one, other), BattleHud.NUM, null, List.of(), List.of(), null, List.of("Keep it", "Turn it")), who);
        }
    }

    /**
     * Whom a move reaches, on its card's foot, and what its sentence says of it, once a card is owned that changes it (his game, Dec 24: "Hits one enemy for 24 damage" over
     * "Two enemies"): over every spell, plain and in each form, and every card at each step.
     */
    @Test
    void theFootAndTheWordsSayTheSame() throws IOException {
        Rules k = PageScenes.played();
        k.set("RANGER", 1);
        RulesData data = RulesData.defaults();
        dev.fragment.rpg.rules.growth.Growth growth = dev.fragment.rpg.rules.growth.Growth.defaults(data);
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        dev.fragment.rpg.stage.Pages pages = new dev.fragment.rpg.stage.Pages(k, growth, dev.fragment.rpg.stage.Words.defaults());
        Set<String> changed = new TreeSet<>();
        for (String c : List.of("Tank", "Warrior", "Mage", "Healer", "Ranger")) {
            Unit u = Unit.hero(k, data.hero(c), 15);
            List<Skill> all = new ArrayList<>(data.hero(c).kit.stream().map(l -> l.skill).toList());
            if (u.sig != null) all.add(u.sig);
            for (Skill s : all) {
                List<String> forms = new ArrayList<>(List.of(""));
                growth.formsOf(s.name).forEach(f -> forms.add(f.id));
                for (String form : forms) {
                    java.util.Map<String, String> as = form.isEmpty() ? java.util.Map.of() : java.util.Map.of(s.name, form);
                    Skill plain = growth.move(s.name, as, java.util.Map.of(), c);
                    for (dev.fragment.rpg.rules.growth.Growth.Card card : growth.cardsOf(c)) for (int step = 1; step <= Math.max(1, card.cap); step++) {
                        Skill m = growth.move(s.name, as, java.util.Map.of(card.id, step), c);
                        String what = c + "'s " + s.name + " " + form + " with " + card.id + " " + step, also = dev.fragment.rpg.stage.Words.also(m);
                        String foot = dev.fragment.rpg.stage.Pages.reach(m), was = dev.fragment.rpg.stage.Pages.reach(plain), says = dev.fragment.rpg.stage.Words.plain(deck.said(u, m));
                        if (!foot.equals(was)) assertFalse(also.isEmpty(), what + ": its foot says " + foot + ", its words nothing of it: " + says);
                        if (also.isEmpty()) continue;
                        changed.add(card.id + " on " + s.name);
                        assertTrue(says.contains(also), what + ": " + says);
                        if (!also.endsWith("one behind them.")) assertTrue(!foot.equals("One") && !foot.equals("Friend") && !foot.equals("Front") && !foot.equals("Back"), what + ": \"" + also + "\" over " + foot);
                        assertTrue(kit.has(Deck.reach(m).piece()), foot);
                        BattleHud.Card on = BattleHud.Card.plain("Skill_Strike", "x", deck.said(u, m));
                        whole(on, what);
                    }
                }
            }
        }
        assertTrue(changed.containsAll(Set.of("Blast on Fireball", "Blast on Frost Bolt", "Torn Ground on Cleave", "Twin Mend on Mend", "Cloudburst on Arrow Rain")), changed.toString());
    }

    /** Every class with the keys of the last two on, and every ally, level by level, with no mana, some and all of it. */
    @Test
    void everyBarAndCardIsBuiltFromTheKit() throws IOException {
        Rules k = skaldOn();
        k.set("RANGER", 1);
        RulesData data = RulesData.defaults();
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        Set<String> ids = ids(BattleHud.FILES), plain = new TreeSet<>();
        List<Unit> units = new ArrayList<>(), foes = new ArrayList<>();
        for (String c : List.of("Tank", "Warrior", "Mage", "Healer", "Ranger", "Skald")) for (int level = 1; level <= 15; level++) units.add(Unit.hero(k, data.hero(c), level));
        for (UnitDef d : data.allies()) for (int level = 1; level <= 12; level++) units.add(Unit.ally(k, d, level));
        for (UnitDef d : data.enemies()) if (foes.size() < 5) foes.add(Unit.enemy(k, d, dev.fragment.rpg.rules.Run.plan(k).get(8), k.NORMAL, false, 1));
        assertTrue(units.size() >= 6 * 15 + 3 * 12, "only " + units.size() + " units");
        for (Unit u : units) {
            for (int state = 0; state < 3; state++) {           // no mana and no charge; some; everything
                u.mana = state == 0 ? 0 : state == 1 ? u.maxMana / 2 : u.maxMana;
                u.sigc = state == 0 ? 0 : state == 1 ? 55 : 100;
                u.uses = state == 0 ? 0 : u.usesMax;
                bar(deck, u, state, state == 1 ? foes : null, ids, plain);
            }
        }
        assertEquals(Set.of(), plain, "moves that show the Strike's picture: each has its own (design/render/paint4.py, or a row of pictures.json)");
        // a skill her Tempo frees costs nothing on the bar, and its card says so
        Unit skald = Unit.hero(k, data.hero("Skald"), 9);
        skald.tempo = true;
        skald.mana = 0;
        for (int slot = 0; slot < Deck.SKILLS; slot++) {
            Skill s = Deck.skillAt(skald, slot);
            if (s == null || s.cost == 0 || s.cost > k.TEMPO_MAX) continue;
            assertNull(deck.cell(skald, slot, 1).cost(), s.name + " is free with a Tempo on her");
            assertNull(deck.card(skald, slot, 1, null).cost(), s.name);
        }
    }

    /**
     * Every evolution there is, on the hero who took it (growth 2): its cell and its card go by the form's own name and words, say which
     * spell it came from, and have the numbers of the form's own move; its picture is its own where the kit has one, else the spell's.
     */
    @Test
    void everyEvolutionSaysItself() throws IOException {
        Rules k = Rules.before().copy();
        k.set("GROWTH", 2);
        RulesData data = RulesData.defaults();
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        Set<String> ids = ids(BattleHud.FILES), unpainted = new TreeSet<>();
        dev.fragment.rpg.rules.growth.Growth growth = dev.fragment.rpg.rules.growth.Growth.defaults(data);
        int n = 0;
        for (dev.fragment.rpg.rules.growth.Growth.Form f : growth.forms()) {
            Unit u = Unit.hero(k, data.hero(f.cls), 15);
            dev.fragment.rpg.rules.growth.Grown.Taken taken = new dev.fragment.rpg.rules.growth.Grown.Taken();
            taken.forms.put(f.base, f.id);
            dev.fragment.rpg.rules.growth.Grown.put(k, growth, u, taken);
            u.mana = u.maxMana;
            int slot = u.sig.name.equals(f.base) ? Deck.SIGNATURE : -1;
            for (int i = 0; i < u.kit.size(); i++) if (u.kit.get(i).name.equals(f.base)) slot = i;
            assertTrue(slot >= 0, f.id + ": a " + f.cls + " of level 15 does not carry " + f.base);
            BattleHud.Cell cell = deck.cell(u, slot, 1);
            BattleHud.Card c = deck.card(u, slot, 1, null);
            assertEquals(f.id, cell.name());
            assertEquals(f.id, c.title());
            assertEquals(dev.fragment.rpg.stage.Words.defaults().fill(k, u, Deck.skillAt(u, slot), dev.fragment.rpg.stage.Words.defaults().form(f.id).say()), dev.fragment.rpg.stage.Words.plain(c.say()));
            if (!c.piece().equals("Skill_" + Kit.key(f.id))) unpainted.add(f.id);
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.cell(cmd, kit, slot, cell, true);
            card(cmd, c, f.id);
            check(cmd, ids, f.id);
            n++;
        }
        assertEquals(92, n, "evolutions");
        System.out.println("UiMarkupTest: evolutions that still show the spell they came from: " + unpainted.size() + " of " + n);
    }

    /** Every enemy's card: what it does next, what it is weak to; and whom a move is good against, by name while the names fit. */
    @Test
    void everyEnemysCardHitsTheMarkup() throws IOException {
        Rules k = Rules.before();
        RulesData data = RulesData.defaults();
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        Set<String> ids = ids(BattleHud.FILES);
        dev.fragment.rpg.rules.Stage st = dev.fragment.rpg.rules.Run.plan(k).get(8);
        List<Unit> all = new ArrayList<>();
        for (UnitDef d : data.enemies()) all.add(Unit.enemy(k, d, st, k.NORMAL, false, 1));
        int told = 0;
        for (Unit e : all) {
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.Card c = deck.foeCard(e, "Barnaby");
            card(cmd, c, e.name);
            if (k.ELEMENTS != 0 && !e.weak.isEmpty()) assertTrue(String.join(" ", c.more()).contains("Weak to "), e.name + ": " + c.more());
            for (UnitDef.Move m : e.def.ai) {
                Skill s = m.skill;
                e.intents.clear();
                e.intents.add(dev.fragment.rpg.rules.Intent.omen(s, null, 2));
                BattleHud.Card next = deck.foeCard(e, "Barnaby");
                assertTrue(next.say().startsWith("Next: "), e.name + ": " + next.say());
                card(cmd, next, e.name + " with " + s.name);
                told++;
            }
            check(cmd, ids, e.name + "'s cards");
        }
        assertTrue(told > 12, told + " moves of the enemies'");
        assertEquals("fire and light", Deck.words(java.util.EnumSet.of(Skill.Element.FIRE, Skill.Element.LIGHT)));
        // the number on a move's card is the true one against the enemy under the pointer: more against one that is weak to it, as the rules work it out
        int more = 0;
        for (UnitDef h : data.heroes()) {
            Unit u = Unit.hero(k, h, 12);
            for (Skill s : u.kit) for (Unit e : all) {
                double times = dev.fragment.rpg.stage.Words.against(k, u, s, e);
                if (s.kind != Skill.Kind.ATTACK) assertEquals(1, times, s.name);
                else if (dev.fragment.rpg.rules.Dice.weakTo(k, u, e, s) > 0 && times > 1.01) more++;
            }
        }
        assertTrue(more > 5, "only " + more + " moves do more to somebody weak to them");
    }

    /** A big one attacks twice a turn once a third of its health is gone (Dec 23): its card says from when on, and that it does now. */
    @Test
    void aBigOnesCardSaysWhenItAttacksTwice() throws IOException {
        Rules k = Rules.play();
        RulesData data = RulesData.defaults();
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        Set<String> ids = ids(BattleHud.FILES);
        dev.fragment.rpg.rules.Stage st = dev.fragment.rpg.rules.Run.plan(k).get(8);
        for (String name : List.of(Unit.BRUTE, Unit.CHIEFTAIN)) {
            Unit e = Unit.enemy(k, data.enemy(name), st, name.equals(Unit.BRUTE) ? k.MINIBOSS : k.BOSS, true, 1);
            e.intents.add(new dev.fragment.rpg.rules.Intent(e.def.ai.get(0).skill, null));
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.Card calm = deck.foeCard(e, "Barnaby");
            assertTrue((calm.say() + " " + String.join(" ", calm.more())).contains("Once a third of its health is gone"), name + ": " + calm);
            card(cmd, calm, name + ", hardly hurt");
            e.hp = (int) (e.enrage * e.maxHp);
            BattleHud.Card wild = deck.foeCard(e, "Barnaby");
            assertTrue(String.join(" ", wild.more()).contains(name.equals(Unit.BRUTE) ? "attacks twice a turn now" : "two attacks a turn"), name + ": " + wild.more());
            assertFalse((wild.say() + " " + String.join(" ", wild.more())).contains("Once a third"), name + ": " + wild);
            assertTrue(dev.fragment.rpg.stage.Words.plain(wild.say()).length() <= 60, wild.say());
            card(cmd, wild, name + ", raging");
            check(cmd, ids, name + "'s cards");
        }
    }

    /**
     * (C4) Second Sight's and Thread Turner's asks, as Input.offerTurn draws them from the flip's pieces: a card with two answers, and nothing said a second time elsewhere.
     */
    @Test
    void theTurnAsksHitTheMarkup() throws IOException {
        Rules k = Rules.defaults();
        RulesData data = RulesData.defaults();
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        Set<String> ids = ids(BattleHud.FILES);
        for (dev.fragment.rpg.rules.Fight f : List.of(dev.fragment.rpg.rules.TurnAsks.secondSight(),
                dev.fragment.rpg.rules.TurnAsks.threadTurner("Trork Chieftain"), dev.fragment.rpg.rules.TurnAsks.threadTurner("Aberrant Brute"))) {
            assertEquals(dev.fragment.rpg.rules.Fight.Ask.FLIP, f.asks());
            boolean foe = f.turning() == dev.fragment.rpg.rules.Fight.Turning.FOE;
            UICommandBuilder cmd = new UICommandBuilder();
            card(cmd, Input.turnCard(k, deck, f.roll(), f.waiting(), f.turnDie(), foe, "Barnaby"), "a die turned over");
            check(cmd, ids, "a die turned over");
        }
    }

    /** (GROWTH) What a card or a form asks in the middle of a move, as Input.offerChoice draws it: a card, and what each button of the mouse does in three words at most. */
    @Test
    void theChoicesHitTheMarkup() throws IOException {
        Rules k = grown();
        RulesData data = RulesData.defaults();
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        Set<String> ids = ids(BattleHud.FILES);
        dev.fragment.rpg.rules.Stage st = dev.fragment.rpg.rules.Run.plan(k).get(0);
        List<String> names = new ArrayList<>();
        for (var c : data.growth().cards()) names.add(c.id);
        for (var f : data.growth().forms()) names.add(f.id);
        for (var kind : dev.fragment.rpg.rules.growth.Choice.Kind.values()) {
            for (UnitDef d : data.enemies()) {
                Unit foe = Unit.enemy(k, d, st, k.NORMAL, false, 1), hero = Unit.hero(k, data.hero("Healer"), 9);
                for (int face : new int[]{1, 8, 18}) {
                    var c = new dev.fragment.rpg.rules.growth.Choice(kind, hero, names.get(face), foe, face, 21 - face, List.of(foe), 0);
                    BattleHud.Card card = Input.choiceCard(deck, c, "Barnaby", d.name);
                    for (String a : card.answers()) assertTrue(a.split(" ").length <= 3, a);
                    UICommandBuilder cmd = new UICommandBuilder();
                    card(cmd, card, kind + " " + d.name);
                    check(cmd, ids, kind + " " + d.name);
                }
            }
        }
        var die = new dev.fragment.rpg.rules.growth.Choice(dev.fragment.rpg.rules.growth.Choice.Kind.TAKE, Unit.hero(k, data.hero("Mage"), 9), "All In", null, 16, 5, List.of(), 1);
        assertEquals("A 16 lies on the table. Take it for this roll?", Input.choiceCard(deck, die, "Lin", null).say());
    }

    /** A second net under the first: no "#Rpg..." written anywhere in the world's code is a name no markup starts an id with. */
    @Test
    void noSourceNamesAnElementTheMarkupLacks() throws IOException {
        Set<String> ids = ids();
        ids.add("RpgXTry");
        ids.add("RpgXTryIn");
        int seen = 0;
        try (Stream<Path> files = Files.list(JAVA)) {
            for (Path p : (Iterable<Path>) files.filter(f -> f.toString().endsWith(".java") && !f.endsWith("WayHud.java") && !f.endsWith("MapHud.java"))::iterator) {       // the walk's own panels and its map: WayHudTest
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
                        assertFalse(Roadside.says(c).isEmpty(), c.title() + " says nothing");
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

    /** What a played run hands to a test: each question of the road, and each turn of a hero of a class. */
    private interface Seen {
        void question(dev.fragment.rpg.stage.Road road);

        void turn(dev.fragment.rpg.rules.Fight f, Unit u);
    }

    /** A run played to its end by the simulated player, through the road, question by question. */
    private static dev.fragment.rpg.rules.Run play(Rules k, String kind, long seed, Seen seen) {
        RulesData d = RulesData.defaults();
        dev.fragment.rpg.rules.Run r = new dev.fragment.rpg.rules.Run(k, d, dev.fragment.rpg.rules.sim.Parties.heroes(d, kind),
                dev.fragment.rpg.rules.sim.Parties.allies(d, kind), new dev.fragment.rpg.rules.Rng(seed), 2);
        dev.fragment.rpg.rules.sim.SimPlayer sim = new dev.fragment.rpg.rules.sim.SimPlayer(k, d);
        dev.fragment.rpg.stage.Road road = new dev.fragment.rpg.stage.Road(r);
        while (road.step() != dev.fragment.rpg.stage.Road.Step.OVER) {
            if (road.step() != dev.fragment.rpg.stage.Road.Step.FIGHT) seen.question(road);
            switch (road.step()) {
                case DOORS -> {
                    dev.fragment.rpg.rules.Run.Door[] two = road.doors();
                    road.pick(two == null || sim.door(r, two[0], two[1]) == two[0] ? 0 : 1);
                }
                case FIGHT -> {
                    dev.fragment.rpg.rules.Fight f = road.enter(null);
                    for (Unit u = f.advance(); u != null; u = f.advance()) {
                        if (f.asks() == dev.fragment.rpg.rules.Fight.Ask.ORDER) seen.turn(f, u);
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
                case CARDS -> road.pick(r.growthOffer() != null ? sim.card(r, r.growthOffer()) : sim.card(r, r.cardOffer()));
                case EVOLVE -> {        // (growth: a spell and its form are one question; the spell alone, picked again and again, would never end)
                    if (r.evolving() != null) assertNull(dev.fragment.rpg.stage.SaveScenes.form(road, sim));
                    else road.pick(sim.evolve(r, r.evolution()) ? 0 : 1);
                }
                default -> { }
            }
        }
        return r;
    }

    /**
     * The road between a run's fights (step 4): every question of whole runs, each with nothing raised, each choice
     * raised and a note, drawn by Roadside as the game would be sent it, and the bar given back to the fight after it.
     */
    @Test
    void theRoadsCommandsHitTheMarkup() throws IOException {
        Set<String> ids = ids();
        Rules k = Rules.defaults(), kc = k.copy(), kg = grown();
        kc.set("CARDS", 1);
        int[] commands = new int[1], questions = new int[1], skills = new int[1];
        Set<String> pictures = new TreeSet<>();
        java.util.Map<dev.fragment.rpg.stage.Road.Step, Integer> steps = new java.util.EnumMap<>(dev.fragment.rpg.stage.Road.Step.class);
        Seen seen = new Seen() {
            @Override
            public void question(dev.fragment.rpg.stage.Road road) {
                questions[0]++;
                steps.merge(road.step(), 1, Integer::sum);
                int n = road.choices().size();
                assertTrue(n >= 1 && n <= BattleHud.KEYS, road.ask() + ": " + n + " choices");
                for (int raised = -1; raised < n; raised++) {
                    UICommandBuilder cmd = new UICommandBuilder();
                    Roadside.draw(cmd, kit, look, road, raised, raised == 0 ? "No food left to camp" : null);
                    commands[0] += check(cmd, ids, "the road, " + road.ask() + ", " + raised + " raised");
                }
                for (dev.fragment.rpg.stage.Road.Choice c : road.choices()) {
                    pictures.add(c.picture());
                    assertTrue(kit.has(Roadside.piece(kit, look, c)), c.picture() + ": no picture of the kit for it");
                    if (c.picture().startsWith(dev.fragment.rpg.stage.Road.SKILL)) skills[0]++;
                    else assertTrue(kit.has(look.roadPiece(c.picture())), c.picture() + ": look.json kit.road names no piece of the kit for it");
                }
            }

            @Override
            public void turn(dev.fragment.rpg.rules.Fight f, Unit u) { }
        };
        for (Rules rk : List.of(k, kc, kg)) for (String kind : List.of("coop", "solo")) for (long seed : rk == k ? List.of(1L, 2L, 3L) : List.of(1L, 77L)) play(rk, kind, seed, seen);      // coop 77 evolves (run_log_cards.txt)
        UICommandBuilder back = new UICommandBuilder();
        Roadside.hide(back, kit);
        BattleHud.rail(back, kit, 0, List.of(), -1, look.pics());
        BattleHud.boss(back, kit, null);
        commands[0] += check(back, ids, "the bar given back to the fight");
        assertTrue(questions[0] > 100, "the runs asked " + questions[0] + " questions");
        assertTrue(steps.getOrDefault(dev.fragment.rpg.stage.Road.Step.CARDS, 0) > 10 && steps.getOrDefault(dev.fragment.rpg.stage.Road.Step.EVOLVE, 0) > 0, "questions: " + steps);
        assertTrue(pictures.containsAll(List.of("door-plain", "camp", "breather", "on", "boss", "mini")), "the runs showed " + pictures);
        assertTrue(skills[0] > 0, "no run reached a level that brought a fifth skill");
        assertTrue(commands[0] > 1000, commands[0] + " commands");
    }

    /** Whole runs with the Ranger, with the Skald, alone and in a party of four: every question, and each of her turns with her whole bar and every card. */
    @Test
    void theirRunsHitTheMarkup() throws IOException {
        Set<String> ids = ids(), plain = new TreeSet<>();
        for (String who : List.of("Ranger", "Skald")) {
            Rules k = who.equals("Ranger") ? rangerOn() : skaldOn();
            Deck deck = new Deck(k, Actions.defaults(), look, kit);
            int[] turns = new int[1], commands = new int[1];
            for (String kind : List.of(who + "/Bear+Wolf+Owl", who + "/Bear+Bear+Owl", "Tank+Warrior+" + who + "+Healer")) {
                play(k, kind, 3, new Seen() {
                    @Override
                    public void question(dev.fragment.rpg.stage.Road road) {
                        UICommandBuilder cmd = new UICommandBuilder();
                        Roadside.draw(cmd, kit, look, road, 0, null);
                        commands[0] += check(cmd, ids, kind + ": the road, " + road.ask());
                    }

                    @Override
                    public void turn(dev.fragment.rpg.rules.Fight f, Unit u) {
                        if (!u.name.equals(who)) return;
                        bar(deck, u, f.supplies.potions, f.foes, ids, plain);
                        turns[0]++;
                    }
                });
            }
            assertTrue(turns[0] > 60, turns[0] + " turns of the " + who + "'s");
        }
        assertEquals(Set.of(), plain, "moves that show the Strike's picture");
    }

    /**
     * What is on a unit, in icons (Statuses): the stage's every word for a status has a picture, its count beside it; a told blow and
     * a pool that is spent stand first.
     */
    @Test
    void everyStatusHasAPicture() {
        for (String word : List.of("burn", "chill", "buffet", "stagger", "guard", "rally", "taunt", "cover", "winds up", "broken", "verses", "tempo", "anthem", "quarry", "bloat", "numb", "dazzled")) {
            assertNotNull(kit.status(word), "no picture for \"" + word + "\" (design/render/pictures.json statuses)");
        }
        assertEquals(List.of("winds up", "3"), java.util.Arrays.asList(Statuses.parts("winds up 3")));
        assertEquals(List.of("bloat", "2"), java.util.Arrays.asList(Statuses.parts("bloat 2/3")));
        BattleUnit b = new BattleUnit(Unit.hero(skaldOn(), RulesData.defaults().hero("Skald"), 5), false, null, new org.joml.Vector3d(), 0f);
        b.marks.addAll(List.of("burn", "tempo", "verses 2"));
        b.shownShield = 12;
        assertEquals(List.of(new BattleHud.Status("St_Verses", "2"), new BattleHud.Status("St_Shield", "12"), new BattleHud.Status("St_Burn", null), new BattleHud.Status("St_Tempo", null)), Statuses.of(kit, b));
    }

    /** The journey's picks (a card and its new draw, an evolution, a lesson's hero and card) are drawn as the road's questions are. */
    @Test
    void theJourneysPicksAreDrawn() throws Exception {
        Set<String> asked = drawn(Rules.before());
        assertTrue(asked.containsAll(Set.of("Pick a card", "Evolve?", "Who learns?", "Which card?")), asked.toString());
    }

    /** ... and growth's: its cards with a look again, and what a spell becomes. */
    @Test
    void theJourneysPicksWithGrowthAreDrawn() throws Exception {
        Set<String> asked = drawn(grown());
        assertTrue(asked.containsAll(Set.of("Pick a card", "Pick a card Look again", "What does it become?", "Who learns?")), asked.toString());
    }

    /** The set the game plays, with growth's second version. */
    private static Rules grown() {
        Rules k = Rules.before();
        k.set("GROWTH", 2);
        return k;
    }

    private Set<String> drawn(Rules k) throws Exception {
        Set<String> ids = ids();
        RulesData d = RulesData.defaults();
        java.util.Set<String> asked = new java.util.TreeSet<>();
        for (long seed = 1; seed <= 8; seed++) {
            dev.fragment.rpg.rules.sim.SimTraveller t = new dev.fragment.rpg.rules.sim.SimTraveller(k, d);
            t.byRoad = true;
            t.questions = road -> {
                int n = road.choices().size();
                String last = road.choices().get(n - 1).name();
                asked.add(road.ask() + (Set.of("Draw again", "Look again").contains(last) ? " " + last : ""));
                assertTrue(n >= 1 && n <= BattleHud.KEYS, road.ask() + ": " + n + " choices");
                for (int raised = -1; raised < n; raised++) {
                    UICommandBuilder cmd = new UICommandBuilder();
                    Roadside.draw(cmd, kit, look, road, raised, null);
                    check(cmd, ids, "the journey's picks, " + road.ask() + ", " + raised + " raised");
                }
                for (dev.fragment.rpg.stage.Road.Choice c : road.choices()) {
                    assertFalse(Roadside.says(c).isEmpty(), c.title() + " says nothing");
                    assertTrue(kit.has(c.picture().startsWith(dev.fragment.rpg.stage.Road.SKILL) ? Roadside.piece(kit, look, c) : look.roadPiece(c.picture())), c.picture());
                }
            };
            t.play(dev.fragment.rpg.rules.sim.JourneySim.journey(k, d, "coop", new dev.fragment.rpg.rules.Rng(seed), null));
        }
        return asked;
    }

    /**
     * What is drawn is what a click lands on, in windows of 16 to 9, 16 to 10 and Angel's own (2480 by 1440, which is narrower): each cell of the bar, each member's plate and the boss's, by the
     * points of the window at their corners and in their middle, once the window's shape is known (Pointer). And with no shape known the middle of each cell is still its own.
     */
    @Test
    void aClickLandsWhereAThingIsDrawn() {
        UICommandBuilder cmd = new UICommandBuilder();
        for (String f : BattleHud.FILES) cmd.append(BattleHud.DIR + f);
        BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        Unit u = Unit.hero(Rules.before(), RulesData.defaults().hero("Mage"), 13);
        Deck deck = new Deck(Rules.before(), Actions.defaults(), look, kit);
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, deck.cell(u, i, 2), false);
        for (int i = 0; i < 4; i++) BattleHud.partyRow(cmd, kit, i, 4, true, false, i == 0, BattleHud.Face.piece("Face_Mage"), true, look.pics());
        BattleHud.boss(cmd, kit, new BattleHud.Boss("TrorkChieftain", "Trork Chieftain", 40, 60, 40, false, List.of(), true, 0.5, false, null, 0, 0));
        int seen = 0;
        for (int[] w : new int[][]{{1920, 1080}, {1680, 1050}, {2480, 1440}, {2559, 1461}, {3440, 1440}}) {
            UiScreen screen = new UiScreen(kit, cmd);
            screen.faults(w[0], w[1]);
            double shape = w[0] / (double) w[1];
            for (int i = 0; i < BattleHud.KEYS; i++) {
                for (float[] p : points(screen, "RpgK" + i, shape, w)) assertEquals(i, Input.cellAt(kit, p), "cell " + (i + 1) + " at " + w[0] + " by " + w[1]);
                float[] unknown = points(screen, "RpgK" + i, Pointer.USUAL, w).get(4);
                if (shape > 1.7 && shape < 1.9) assertEquals(i, Input.cellAt(kit, unknown), "the middle of cell " + (i + 1) + " at " + w[0] + " by " + w[1] + ", its shape unknown");
                seen++;
            }
            for (int i = 0; i < 4; i++) for (float[] p : points(screen, "RpgP" + i + "Plate", shape, w)) {
                double[] on = Pointer.on(p, Places.Side.LEFT);
                for (int k = 0; k < 4; k++) assertEquals(k == i, Input.in(BattleHud.partyRect(kit, k, 4), on[0], on[1]), "member " + i + "'s plate at " + w[0] + " by " + w[1]);
                seen++;
            }
            for (float[] p : points(screen, "RpgBossPlate", shape, w)) assertTrue(Pointer.over(kit, "RpgBoss", p), "the boss's plate at " + w[0] + " by " + w[1]);
        }
        assertEquals(5 * (9 + 4 * 5), seen);
    }

    /** The corners of an element, a little in, and its middle, as the game tells a point of the window; read for a window of this shape. */
    private static List<float[]> points(UiScreen screen, String id, double shape, int[] w) {
        double[] r = screen.at(id).rect;                                    // in the client's units: the window is 1080 of them high
        double wide = w[0] * 1080.0 / w[1];
        List<float[]> out = new ArrayList<>();
        for (double[] at : new double[][]{{0.06, 0.12}, {0.94, 0.12}, {0.06, 0.88}, {0.94, 0.88}, {0.5, 0.5}}) {
            double x = r[0] + at[0] * r[2], y = r[1] + at[1] * r[3];
            out.add(Pointer.read(2 * x / wide - 1, 2 * y / 1080 - 1, shape));
        }
        return out;
    }

    /**
     * A window's shape is found out from the blocks that lie under the pointer: a floor seen by a fight's eye through windows of five shapes. It is known after a few dozen moves of the
     * pointer, never wrongly before; a camera on its way does no lasting harm; and blocks that fit no window leave it as it was.
     */
    @Test
    void thePointerLearnsTheWindowsShape() {
        java.util.Random rng = new java.util.Random(7);
        double[] eye = {10.4, 75.3, 20.2, Math.toRadians(25), Math.toRadians(-33)};
        double lens = 42;
        for (int[] w : new int[][]{{1920, 1080}, {1680, 1050}, {2480, 1440}, {2559, 1461}, {3440, 1440}, {1280, 1024}}) {
            java.util.UUID me = java.util.UUID.randomUUID();
            double shape = w[0] / (double) w[1];
            assertEquals(Pointer.USUAL, Pointer.shape(me), "nothing is known yet");
            for (int i = 0; i < 160; i++) {
                double x = 2 * rng.nextDouble() - 1, y = 2 * rng.nextDouble() - 1;
                Pointer.sees(me, x, y, eye, lens, floor(eye, lens, x * shape, y, 64));
                if (i == 40) Pointer.sees(me, 0.7, 0.2, new double[]{eye[0] + 3, eye[1], eye[2], eye[3] + 0.3, eye[4]}, lens, floor(eye, lens, 0.7 * shape, 0.2, 64));       // one told while the camera was elsewhere
            }
            assertEquals(shape, Pointer.shape(me), 0.02, w[0] + " by " + w[1]);
        }
        java.util.UUID lost = java.util.UUID.randomUUID();
        for (int i = 0; i < 200; i++) Pointer.sees(lost, 2 * rng.nextDouble() - 1, 2 * rng.nextDouble() - 1, eye, lens, new int[]{rng.nextInt(40) - 20, 60 + rng.nextInt(10), rng.nextInt(40) - 20});
        assertEquals(Pointer.USUAL, Pointer.shape(lost), 0.12, "blocks that have nothing to do with the point teach nothing");
    }

    /** The block of a floor at this height that the line from the eye meets, x and y off the picture's middle in halves of its height; null: the sky. */
    private static int[] floor(double[] eye, double lens, double x, double y, int top) {
        double t = Math.tan(Math.toRadians(lens) / 2), sy = Math.sin(eye[3]), cy = Math.cos(eye[3]), sp = Math.sin(eye[4]), cp = Math.cos(eye[4]);
        double[] d = {-sy * cp + cy * x * t - sy * sp * y * t, sp - cp * y * t, -cy * cp - sy * x * t - cy * sp * y * t};
        if (d[1] >= -1e-6) return null;
        double far = (top - eye[1]) / d[1];
        return new int[]{(int) Math.floor(eye[0] + d[0] * far), top - 1, (int) Math.floor(eye[2] + d[2] * far)};
    }

    /** What is called out in the middle of a fight is read in passing: every reason the rules have for not taking an order, in 24 letters and in words a player knows. */
    @Test
    void aReasonIsShort() {
        for (String s : List.of("not enough mana for Hold the Line", "Fireball does not reach Skeleton Archer behind the front rank", "the Signature is not charged", "Barnaby is numb: a Strike or a Guard", "no use of Grit is left until the next camp",
                "One quick action a turn: a potion or a quick power.", "Mend needs a party member that stands", "Fireball needs an enemy that stands", "Steady: your shot this turn keeps the higher of two", "Steady put back", "An Onrush is declared as the turn starts.",
                "Encore: your Verses are full (5), and you still act", "it is too late to undo what felled Nell", "somebody must stay in sight", "the last Coiled Blow still waits to fall", "Nothing to repeat", "Pick a move first", "Wait for your turn.", "No potions left.",
                "a potion is thrown at another who stands", "Tied up by the Spider", "It is under the ground", "The Tentacle blocks you", "Break the door first", "Barnaby does not know Fireball", "something nobody has thought of, said at great length")) {
            String b = Input.brief(s);
            assertTrue(b.length() <= Input.CALL && !b.isEmpty(), s + ": " + b);
            for (String word : List.of("Signature", "rank", "action", "target")) assertFalse(b.contains(word), s + ": " + b);
        }
        assertEquals("Not charged yet", Input.brief("the Signature is not charged"));
        assertEquals("Front row only", Input.brief("Fireball does not reach Skeleton Archer behind the front rank"));
    }

    // ---- the Ranger (R3) and the Skald (R6), each with her key on in the test's own rules

    /** The rules with the Ranger on: the played set, a copy (the shipped play.json is not touched). */
    static Rules rangerOn() {
        Rules k = Rules.before().copy();
        k.set("RANGER", 1);
        return k;
    }

    /** The same with her key off (the played set has it on since 0.5.0): the game as 0.4.0 offered it. */
    static Rules rangerOff() {
        Rules k = Rules.before().copy();
        k.set("RANGER", 0);
        return k;
    }

    /** The class question offers five with RANGER on, the Ranger last; four with it off; and she can be picked. */
    @Test
    void theRangerIsOfferedAtTheClassQuestionWithHerKeyOn() throws IOException {
        Set<String> ids = ids();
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

    /** The played set with the Skald on, a copy (the shipped play.json is not touched). */
    static Rules skaldOn() {
        Rules k = Rules.before().copy();
        k.set("SKALD", 1);
        return k;
    }

    /** The class question offers six with SKALD on, the Skald sixth; five with it off (the played set); and she can be picked. */
    @Test
    void theSkaldIsOfferedSixthAtTheClassQuestionWithHerKeyOn() throws IOException {
        Set<String> ids = ids();
        RulesData d = RulesData.defaults();
        for (Rules k : List.of(Rules.before(), skaldOn())) {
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
}
