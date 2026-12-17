package dev.fragment.rpg.world;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommand;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Actions;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Moments of the P2 fight as the interface's own code draws them, written out as the commands a client would be sent
 * (one JSON file a moment), for tools/hud_proof.py to lay out and paint beside the mock. A proof of our arithmetic, not
 * of the client: it shows what the markup and the code say, and only the game shows what the client makes of it.
 *
 *   java -Djava.util.logging.manager=com.hypixel.hytale.logger.backend.HytaleLogManager -cp target/classes:target/test-classes:
 *        ~/.m2/repository/com/hypixel/hytale/Server/0.7.7/Server-0.7.7.jar dev.fragment.rpg.world.HudScenes <folder>
 */
public final class HudScenes {
    private static final String WOLF = "Icons/ModelsGenerated/Wolf_Black.png", BEAR = "Icons/ModelsGenerated/Bear_Grizzly.png",
            ARCHER = "Icons/ModelsGenerated/Skeleton_Archer.png", TRORK = "Icons/ModelsGenerated/Trork_Warrior.png";

    private final Kit kit = Kit.load();
    private final Rules k = Rules.defaults();
    private final RulesData data = RulesData.defaults();
    private final Deck deck = new Deck(k, Actions.defaults(), Look.load(), kit);
    private final Unit mage = Unit.hero(k, data.hero("Mage"), 3), bear = Unit.ally(k, data.ally("Bear"), 3);
    private final Path out;

    private HudScenes(Path out) {
        this.out = out;
    }

    public static void main(String[] args) throws IOException {
        Path out = Path.of(args.length > 0 ? args[0] : "target/hud");
        Files.createDirectories(out);
        HudScenes s = new HudScenes(out);
        s.write("turn", s.turn(true));
        s.write("turn_marks", s.turn(false));
        s.write("hit", s.hit());
        s.write("aim", s.aim());
        s.write("full", s.full());
        s.write("stage_solo", s.stage(new String[]{"Mage", "Bear", "Wolf", "Owl"}, new String[]{"Wolf", "Ghoul", "Trork Warrior", "Skeleton Archer"}));
        s.write("stage_coop", s.stage(new String[]{"Tank", "Warrior", "Mage", "Healer"}, new String[]{"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}));
        s.write("stage_five", s.stage(new String[]{"Tank", "Warrior", "Mage", "Healer"}, new String[]{"Wolf", "Wolf", "Ghoul", "Skeleton Archer", "Trork Doctor Witch"}));
        s.write("first_class", s.first(0, 2));
        s.write("first_start", s.first(1, 1));
        s.write("first_start_locked", s.first(1, 2));
        s.write("first_companions", s.first(2, 1));
        s.write("cards", s.road(r -> r.step() == dev.fragment.rpg.stage.Road.Step.CARDS && r.stageNumber() >= 6 && !knot(r), 1));
        s.write("cards_knot", s.road(r -> r.step() == dev.fragment.rpg.stage.Road.Step.CARDS && knot(r), -2));
        s.write("evolve", s.road(r -> r.step() == dev.fragment.rpg.stage.Road.Step.EVOLVE, 0));
        s.write("evolve_not_now", s.road(r -> r.step() == dev.fragment.rpg.stage.Road.Step.EVOLVE, 1));
        s.write("elements_move", s.elements(false));
        s.write("elements_foe", s.elements(true));
        s.write("weak_plates", s.weak());
        s.write("foe_card_wired", s.elements(true));
        s.write("second_sight", s.turnAsk(dev.fragment.rpg.rules.TurnAsks.secondSight()));
        s.write("thread_turner", s.turnAsk(dev.fragment.rpg.rules.TurnAsks.threadTurner("Aberrant Brute")));
        for (String c : new String[]{"Tank", "Warrior", "Mage", "Healer"}) s.write("bar_" + c.toLowerCase(java.util.Locale.ROOT), s.bar(c, 1));
        s.write("bar_ranger", s.bar("Ranger", 1));         // (K2) her switch on in this scene's own copy of the rules only
        s.write("bar_skald", s.bar("Skald", 1));           // (K3) the same, for the Skald
        s.write("check11", s.check11(false));
        s.write("check11_head", s.check11(true));
    }

    private void write(String name, UICommandBuilder cmd) throws IOException {
        JsonArray a = new JsonArray();
        for (CustomUICommand c : cmd.getCommands()) {
            JsonObject o = new JsonObject();
            o.addProperty("type", c.type.name());
            if (c.selector != null) o.addProperty("selector", c.selector);
            if (c.data != null) o.addProperty("data", c.data);
            if (c.text != null) o.addProperty("text", c.text);
            a.add(o);
        }
        Files.writeString(out.resolve(name + ".json"), new GsonBuilder().create().toJson(a), StandardCharsets.UTF_8);
        System.out.println(name + ": " + a.size() + " commands");
    }

    /** The stage's picture (/rpg stage) for a named party and enemies: the first class named is the player. */
    private UICommandBuilder stage(String[] party, String[] enemies) {
        List<String> names = new ArrayList<>(List.of(party));
        List<Boolean> classes = new ArrayList<>();
        int hero = -1;
        for (int i = 0; i < party.length; i++) {
            boolean cls = true;
            try {
                data.hero(party[i]);
            } catch (IllegalArgumentException e) {
                cls = false;
            }
            classes.add(cls);
            if (cls && hero < 0) hero = i;
        }
        names.addAll(List.of(enemies));
        UICommandBuilder cmd = start();
        StagePicture.turn(cmd, kit, look, names, classes, hero);
        return cmd;
    }

    /**
     * The run's first question for a hero played alone whose player unlocked the Fire Mage and the Warden: at question
     * q (0 class, 1 as what it starts, 2 who walks with it), cell raised raised; the class is the Mage, started plain.
     */
    private UICommandBuilder first(int q, int raised) {
        dev.fragment.rpg.rules.Run run = new dev.fragment.rpg.rules.Run(k, data, List.of(data.hero("Mage")),
                List.of(data.ally("Bear"), data.ally("Wolf"), data.ally("Owl")), new dev.fragment.rpg.rules.Rng(1), 2);
        dev.fragment.rpg.stage.Road road = dev.fragment.rpg.stage.Road.first(run, java.util.EnumSet.of(
                dev.fragment.rpg.rules.UnitDef.Style.FIRE, dev.fragment.rpg.rules.UnitDef.Style.WARDEN));
        if (q >= 1) road.pick(2);
        if (q >= 2) road.pick(0);
        UICommandBuilder cmd = start();
        BattleHud.barAt(cmd, BattleHud.BAR_IN);           // the bar slid in, as PanelCue.slideBar leaves it
        BattleHud.barShown(cmd, true);
        BattleHud.cardShown(cmd, true);
        Roadside.draw(cmd, kit, look, road, raised, null);
        return cmd;
    }

    /**
     * (K1) A class's skill bar at level 11, full mana and a full Signature, cell raised raised and its card: every
     * picture its bar shows. The rules' own Unit.hero; drawn as Battle draws the player's bar.
     */
    private UICommandBuilder bar(String cls, int raised) {
        Rules kb = k;
        Deck deck = this.deck;
        if (data.heroes().stream().noneMatch(h -> h.name.equals(cls))) {   // (K2) a class behind a switch: the Ranger, the Skald
            kb = k.copy();
            kb.set(cls.toUpperCase(java.util.Locale.ROOT), 1);
            deck = new Deck(kb, Actions.defaults(), Look.load(), kit);
        }
        Unit u = Unit.hero(kb, data.hero(cls), 11);
        u.mana = u.maxMana;
        u.sigc = 100;
        UICommandBuilder cmd = start();
        BattleHud.barAt(cmd, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        BattleHud.cardShown(cmd, true);
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, deck.cell(u, i, 2), i == raised);
        BattleHud.card(cmd, kit, deck.card(u, true, raised, 2));
        StringBuilder b = new StringBuilder("  " + cls + ":");
        for (int i = 0; i < BattleHud.KEYS; i++) b.append(' ').append(deck.cell(u, i, 2).piece());
        System.out.println(b);
        return cmd;
    }

    /** A card offer that shows a knot. */
    private static boolean knot(dev.fragment.rpg.stage.Road r) {
        for (dev.fragment.rpg.stage.Road.Choice c : r.choices()) if ("knot".equals(c.tag())) return true;
        return false;
    }

    /**
     * The road's CARDS or EVOLVE question (C2, Dec 16) as a coop run of the set the game plays first reaches it, seed by
     * seed: the cell raised raised (-2: the knot's).
     */
    private UICommandBuilder road(java.util.function.Predicate<dev.fragment.rpg.stage.Road> at, int raised) {
        Rules play = Rules.play();
        for (long seed = 1; seed <= 200; seed++) {
            dev.fragment.rpg.stage.Road r = dev.fragment.rpg.stage.SaveScenes.until(dev.fragment.rpg.stage.SaveScenes.road(play, data, "coop", seed),
                    new dev.fragment.rpg.rules.sim.SimPlayer(play, data), at);
            if (r == null) continue;
            int up = raised;
            if (up == -2) for (int i = 0; i < r.choices().size(); i++) if ("knot".equals(r.choices().get(i).tag())) up = i;
            UICommandBuilder cmd = start();
            BattleHud.barAt(cmd, BattleHud.BAR_IN);
            BattleHud.barShown(cmd, true);
            BattleHud.cardShown(cmd, true);
            Roadside.draw(cmd, kit, look, r, up, null);
            System.out.println("  seed " + seed + ": " + r.ask() + ", " + r.choices().get(Math.max(0, up)).title());
            return cmd;
        }
        throw new IllegalStateException("no coop run of 200 reaches that question");
    }

    private UICommandBuilder start() {
        UICommandBuilder cmd = new UICommandBuilder();
        for (String f : BattleHud.FILES) cmd.append(BattleHud.DIR + f);
        return cmd;
    }

    private final Look look = Look.load();

    private BattleHud.Face face(String asset, String mark, boolean pics) {
        String role = asset.substring(asset.lastIndexOf('/') + 1, asset.length() - 4);
        return pics ? BattleHud.Face.asset(asset, look.head(role)) : BattleHud.Face.piece(mark);
    }

    private BattleHud.Pics how(boolean pics) {
        return pics ? look.pics() : BattleHud.Pics.NONE;
    }

    /** The party as Battle.setUp draws it: the Mage (the player) and the Bear. */
    private void party(UICommandBuilder cmd, boolean pics, int acting, int mageHp, double mageLoss, int bearHp) {
        mage.mana = 16;
        mage.sigc = 30;
        BattleHud.partyRow(cmd, kit, 0, 2, true, acting == 0, "Mage", "Hero", 3, BattleHud.Face.piece("Face_Mage"), true, how(pics));
        BattleHud.partyLoss(cmd, kit, 0, mageLoss, mage.maxHp);
        BattleHud.partyHp(cmd, kit, 0, mageHp, mage.maxHp);
        BattleHud.partyMana(cmd, kit, 0, mage.mana, mage.maxMana);
        BattleHud.partyCharge(cmd, kit, 0, mage.sigc);
        BattleHud.partyTag(cmd, kit, 0, null);
        BattleHud.partyRow(cmd, kit, 1, 2, true, acting == 1, "Bear", "Ally", 3, face(BEAR, "Mark_Bear", pics), false, how(pics));
        BattleHud.partyLoss(cmd, kit, 1, bearHp, bear.maxHp);
        BattleHud.partyHp(cmd, kit, 1, bearHp, bear.maxHp);
        BattleHud.partyMana(cmd, kit, 1, bear.mana, bear.maxMana);
        BattleHud.partyTag(cmd, kit, 1, acting == 1 ? "TAUNT" : null);
    }

    private List<BattleHud.Pennant> order(boolean pics, int doneUpTo) {
        List<BattleHud.Pennant> l = new ArrayList<>();
        l.add(new BattleHud.Pennant(face(WOLF, "Mark_Wolf", pics), true, doneUpTo > 0));
        l.add(new BattleHud.Pennant(BattleHud.Face.piece("Face_Mage"), false, doneUpTo > 1));
        l.add(new BattleHud.Pennant(face(ARCHER, "Mark_Skull", pics), true, doneUpTo > 2));
        l.add(new BattleHud.Pennant(face(BEAR, "Mark_Bear", pics), false, doneUpTo > 3));
        l.add(new BattleHud.Pennant(face(TRORK, "Mark_Trork", pics), true, doneUpTo > 4));
        return l;
    }

    private List<BattleHud.Foe> foes(int aimed, int wolfHp, double wolfLoss, String wolfStatus) {
        List<BattleHud.Foe> l = new ArrayList<>();
        l.add(new BattleHud.Foe("Wolf", 3, wolfHp, 31, wolfLoss, aimed == 0, "Skill_Bite", "Face_Mage", wolfStatus, true));
        l.add(new BattleHud.Foe("Skeleton Archer", 3, 27, 27, 27, aimed == 1, "Skill_Shot", "Mark_Bear", null, true));
        l.add(new BattleHud.Foe("Trork Warrior", 3, 40, 40, 40, aimed == 2, "Skill_HeavySwing", "Face_Mage", null, true));
        return l;
    }

    /**
     * The elements (EJ item 5), with Rules.ELEMENTS on: the Mage's turn with her Frost Bolt raised (the card names Ice),
     * or the Trork Chieftain's card with its Weak and Resists lines.
     */
    private UICommandBuilder elements(boolean foe) {
        Rules ke = k.copy();
        ke.set("ELEMENTS", 1);
        Deck de = new Deck(ke, Actions.defaults(), Look.load(), kit);
        Unit m = Unit.hero(ke, data.hero("Mage"), 9);
        UICommandBuilder cmd = start();
        BattleHud.barAt(cmd, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        BattleHud.cardShown(cmd, true);
        int frost = 0;
        for (int i = 0; i < BattleHud.KEYS; i++) {
            dev.fragment.rpg.rules.Skill sk = Deck.skillAt(m, i);
            if (sk != null && sk.name.equals("Frost Bolt")) frost = i;
        }
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, de.cell(m, i, 2), i == frost);
        if (foe) {
            Unit chief = Unit.enemy(ke, data.enemy("Trork Chieftain"), dev.fragment.rpg.rules.Run.plan(ke).get(8), ke.BOSS, true, 4);
            BattleHud.card(cmd, kit, de.foeCard(chief));
        } else {
            BattleHud.card(cmd, kit, de.card(m, true, frost, 2));
        }
        return cmd;
    }

    /**
     * Weak and resist where the player chooses (EU item 1), Rules.ELEMENTS on: the Mage's turn with her Fireball raised
     * against a Wolf (chilled), a Skeleton Archer and a Trork Warrior; each plate's tag says Weak or Resists beside its
     * status where it fits (Battle.tag's rule), and the card names them.
     */
    private UICommandBuilder weak() {
        Rules ke = k.copy();
        ke.set("ELEMENTS", 1);
        Deck de = new Deck(ke, Actions.defaults(), Look.load(), kit);
        Unit m = Unit.hero(ke, data.hero("Mage"), 9);
        m.mana = m.maxMana;
        dev.fragment.rpg.rules.Stage st = dev.fragment.rpg.rules.Run.plan(ke).get(2);
        List<Unit> foes = new ArrayList<>();
        for (String n : new String[]{"Wolf", "Skeleton Archer", "Trork Warrior"}) foes.add(Unit.enemy(ke, data.enemy(n), st, ke.NORMAL, false, 1));
        int fire = 0;
        for (int i = 0; i < BattleHud.KEYS; i++) {
            dev.fragment.rpg.rules.Skill sk = Deck.skillAt(m, i);
            if (sk != null && sk.name.equals("Lava Wave")) fire = i;
        }
        dev.fragment.rpg.rules.Skill fb = Deck.skillAt(m, fire);
        String[] status = {"Chill", null, null};
        String[] faces = {"Skill_Bite", "Skill_Shot", "Skill_HeavySwing"};
        List<BattleHud.Foe> plates = new ArrayList<>();
        for (int i = 0; i < 3; i++) {
            Unit e = foes.get(i);
            int w = dev.fragment.rpg.rules.Dice.weakTo(ke, m, e, fb);
            String tag = status[i];
            if (w != 0) {
                String word = w > 0 ? "Weak" : "Resists";
                String both = tag == null ? word : word + " \u00b7 " + tag;
                tag = tag == null || BattleHud.tagFits(e.name, false, both) ? both : word;
            }
            plates.add(new BattleHud.Foe(e.name, 3, e.maxHp, e.maxHp, e.maxHp, false, faces[i], "Face_Mage", tag, true));
        }
        UICommandBuilder cmd = start();
        party(cmd, false, 0, mage.maxHp, mage.maxHp, bear.maxHp);
        BattleHud.rail(cmd, kit, 1, order(false, 1), 1, "YOUR TURN", how(false));
        BattleHud.foes(cmd, kit, plates);
        BattleHud.ribbon(cmd, kit, null);
        BattleHud.barAt(cmd, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        BattleHud.cardShown(cmd, true);
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, de.cell(m, i, 2), i == fire);
        BattleHud.card(cmd, kit, de.card(m, true, fire, 2, foes));
        return cmd;
    }

    /** (C4) Second Sight's or Thread Turner's ask, as Input.offerTurn draws it: the bar slid in, the card, the ribbon. */
    private UICommandBuilder turnAsk(dev.fragment.rpg.rules.Fight f) {
        if (f.asks() != dev.fragment.rpg.rules.Fight.Ask.FLIP) throw new IllegalStateException("no ask stands");
        boolean foe = f.turning() == dev.fragment.rpg.rules.Fight.Turning.FOE;
        UICommandBuilder cmd = start();
        BattleHud.barAt(cmd, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        BattleHud.cardShown(cmd, true);
        Unit h = f.waiting();
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, deck.cell(h, i, 2), false);
        BattleHud.card(cmd, kit, Input.turnCard(k, deck, f.roll(), h, f.turnDie(), foe));
        BattleHud.ribbon(cmd, kit, foe ? "Thread Turner" : "Second Sight", Input.ask(f.roll().actor));
        System.out.println("  " + Input.ask(f.roll().actor));
        return cmd;
    }

    /** The Mage must choose: the Fireball's key is down. */
    private UICommandBuilder turn(boolean pics) {
        UICommandBuilder cmd = start();
        party(cmd, pics, 0, mage.maxHp, mage.maxHp, bear.maxHp);
        BattleHud.rail(cmd, kit, 1, order(pics, 1), 1, "YOUR TURN", how(pics));
        BattleHud.foes(cmd, kit, foes(-1, 31, 31, null));
        BattleHud.ribbon(cmd, kit, null);
        BattleHud.barAt(cmd, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        BattleHud.cardShown(cmd, true);
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, deck.cell(mage, i, 2), i == 1);
        BattleHud.card(cmd, kit, deck.card(mage, true, 1, 2));
        return cmd;
    }

    /** The Fireball lands on the Wolf: the ribbon, the aimed plate, a Burn, the bar away. */
    private UICommandBuilder aim() {
        UICommandBuilder cmd = start();
        party(cmd, true, 0, mage.maxHp, mage.maxHp, bear.maxHp);
        BattleHud.rail(cmd, kit, 1, order(true, 1), 1, "YOUR TURN", how(true));
        BattleHud.foes(cmd, kit, foes(0, 12, 31, "Burn"));
        BattleHud.ribbon(cmd, kit, "Fireball");
        BattleHud.barShown(cmd, false);
        BattleHud.cardShown(cmd, false);
        return cmd;
    }

    /** The Trork's Heavy Swing lands on the Mage: an enemy acting, the Mage hurt and low, a number over its plate. */
    private UICommandBuilder hit() {
        UICommandBuilder cmd = start();
        party(cmd, true, -1, 9, 24, bear.maxHp - 6);
        BattleHud.partyPop(cmd, 0, "-15", BattleHud.RED);
        BattleHud.rail(cmd, kit, 2, order(true, 4), 4, "ACTING", how(true));
        BattleHud.foes(cmd, kit, foes(2, 12, 12, "Rally, Burn"));
        BattleHud.ribbon(cmd, kit, "Heavy Swing");
        BattleHud.barShown(cmd, false);
        BattleHud.cardShown(cmd, false);
        return cmd;
    }

    /** Everything at its fullest: nine pennants, four party plates, five enemies' plates, a move with no baked words, the Signature's card. */
    private UICommandBuilder full() {
        UICommandBuilder cmd = start();
        String[] names = {"Mage", "Bear", "Wolf", "Owl"};
        for (int i = 0; i < 4; i++) {
            BattleHud.partyRow(cmd, kit, i, 4, true, i == 2, names[i], i == 0 ? "Hero" : "Ally", 9 + i, i == 0 ? BattleHud.Face.piece("Face_Mage")
                    : face(i == 1 ? BEAR : WOLF, "Mark_Wolf", true), i == 0, how(true));
            BattleHud.partyLoss(cmd, kit, i, 40, 54);
            BattleHud.partyHp(cmd, kit, i, 10 + 12 * i, 54);
            BattleHud.partyMana(cmd, kit, i, 64 - 20 * i, 64);
            if (i == 0) BattleHud.partyCharge(cmd, kit, i, 100);
            BattleHud.partyTag(cmd, kit, i, i % 2 == 0 ? "SHIELD 8 +1" : null);
        }
        List<BattleHud.Pennant> order = new ArrayList<>();
        String[] assets = {WOLF, null, ARCHER, BEAR, TRORK, WOLF, WOLF, ARCHER, TRORK};
        for (int i = 0; i < 9; i++) {
            order.add(new BattleHud.Pennant(assets[i] == null ? BattleHud.Face.piece("Face_Mage") : face(assets[i], "Mark_Skull", true), i != 1 && i != 3 && i != 5, i < 5));
        }
        BattleHud.rail(cmd, kit, 12, order, 5, "YOUR TURN", how(true));
        List<BattleHud.Foe> foes = new ArrayList<>();
        String[] foe = {"Wolf", "Skeleton Archer", "Trork Doctor Witch", "Aberrant Brute", "Trork Chieftain"};
        for (int j = 0; j < 5; j++) {
            foes.add(new BattleHud.Foe(foe[j], 9 + j, 60 - 11 * j, 60, 60 - 8 * j, j == 2, j == 3 ? null : "Skill_HeavySwing", j % 2 == 0 ? "Face_Mage" : "Mark_Bear",
                    j == 1 ? "Chill, Burn +1" : null, true));
        }
        BattleHud.foes(cmd, kit, foes);
        BattleHud.ribbon(cmd, kit, "Lava Wave");
        Unit high = Unit.hero(k, data.hero("Mage"), 9);
        high.mana = 20;
        high.sigc = 100;
        BattleHud.barAt(cmd, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        BattleHud.cardShown(cmd, true);
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, deck.cell(high, i, 0), i == Deck.SIGNATURE);
        BattleHud.card(cmd, kit, deck.card(high, true, Deck.SIGNATURE, 0));
        return cmd;
    }

    private UICommandBuilder check11(boolean head) {
        UICommandBuilder cmd = new UICommandBuilder();
        Checks.ConstructHud.commands(cmd, WOLF, head ? "head" : null, look.head("Wolf_Black"));
        return cmd;
    }
}
