package dev.fragment.rpg.world;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommand;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Plays;
import dev.fragment.rpg.stage.Road;
import dev.fragment.rpg.stage.SaveScenes;
import dev.fragment.rpg.stage.Stage;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Moments of the game as the interface's own code draws them, written out as the commands a client would be sent (one JSON file a
 * moment), for tools/hud_proof.py to lay out, to check and to paint. The fights are the rules' own, played to that moment by the
 * simulated player, and the bodies stand where Stage seats them, so that what stands over a head stands where it would. A
 * proof of our arithmetic, not of the client. seats.json beside them says where every body stands, for a stand-in picture.
 *
 *   java -Djava.util.logging.manager=com.hypixel.hytale.logger.backend.HytaleLogManager -cp target/classes:target/test-classes:
 *        ~/.m2/repository/com/hypixel/hytale/Server/0.8.3/Server-0.8.3.jar dev.fragment.rpg.world.HudScenes <folder>
 */
public final class HudScenes {
    private final Kit kit = Kit.load();
    private final Look look = Look.load();
    private final RulesData data = RulesData.defaults();
    private final Path out;
    private final JsonObject seats = new JsonObject();

    private HudScenes(Path out) {
        this.out = out;
    }

    public static void main(String[] args) throws IOException {
        Path out = Path.of(args.length > 0 ? args[0] : "target/hud");
        Files.createDirectories(out);
        HudScenes s = new HudScenes(out);
        for (Named n : args.length > 1 && args[1].equals("film") ? s.film() : s.all()) s.write(n.name(), n.cmd());
        Files.writeString(out.resolve("seats.txt"), new GsonBuilder().create().toJson(s.seats), StandardCharsets.UTF_8);
    }

    /** Every so many ms of what comes in and breaks open, for a film of it (the name ends in when it is, ms). */
    private List<Named> film() {
        List<Named> l = new ArrayList<>();
        PageScenes p = new PageScenes();
        for (int t = 0; t <= PageView.FOUR_IN; t += FILM) l.add(new Named("band_" + String.format("%04d", t), p.first(t)));
        for (int t = 0; t <= 1800; t += FILM) l.add(new Named("evolves_" + String.format("%04d", t), p.evolves(t)));
        dev.fragment.rpg.world.Moment.Show won = dev.fragment.rpg.world.Moment.of(kit, "Victory", null);
        for (int t = 0; t < 2500; t += FILM) l.add(new Named("victory_" + String.format("%04d", t), great("victory", won, t, 2500, false)));
        for (int k = 0; k <= 9; k++) l.add(new Named("die_" + String.format("%04d", k * FILM), thrown("die", "Mini_Strike", "Strike", thrown(20, 0, 8, false, false), false, Math.min(1, k / 9.0), -1)));
        for (int k = 0; k <= Throws.LAST; k++) l.add(new Named("die_" + String.format("%04d", (10 + k) * FILM), thrown("die", "Mini_Strike", "Strike", thrown(20, 0, 8, false, false), false, 1, k)));
        return l;
    }

    private static final int FILM = 75;

    /** A scene by its name. */
    record Named(String name, UICommandBuilder cmd) { }

    static List<Named> forTest() {
        return new HudScenes(null).all();
    }

    private List<Named> all() {
        List<Named> l = new ArrayList<>();
        String[] band = {"Tank", "Warrior", "Mage", "Healer"}, four = {"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"};
        l.add(new Named("turn_mage", turn("turn_mage", band, four, 3, "Mage", 1, false)));
        l.add(new Named("turn_healer", turn("turn_healer", band, four, 3, "Healer", 0, false)));
        l.add(new Named("turn_mend", turn("turn_mend", band, four, 3, "Healer", 1, false)));
        l.add(new Named("turn_told", told()));
        l.add(new Named("turn_four", four(-1)));
        l.add(new Named("pointed_ghoul", four(1)));
        l.add(new Named("pointed_trork", four(2)));
        l.add(new Named("pointed_archer", four(3)));
        l.add(new Named("choice", choice()));
        l.add(new Named("card_plain", spell(null, true)));
        l.add(new Named("card_poor", spell(null, false)));
        for (String form : new String[]{"Meteor", "Avalanche", "Stormshaft"}) l.add(new Named("card_" + form.toLowerCase(java.util.Locale.ROOT), evolved(form)));
        l.add(new Named("small_print", turn("small_print", band, four, 9, "Mage", 3, true)));
        l.add(new Named("turn_high", turn("turn_high", band, new String[]{"Aberrant Brute", "Trork Chieftain", "Trork Doctor Witch", "Skeleton Archer", "Wolf"}, 13, "Warrior", 2, false)));
        l.add(new Named("refused", refused()));
        l.add(new Named("blow", blow()));
        l.add(new Named("two_words", twoWords()));
        l.addAll(dice());
        l.addAll(moments());
        l.add(new Named("boss_new", boss("boss_new", new String[]{"Trork Chieftain", "Trork Doctor Witch", "Wolf"}, 1.0, false, "", List.of())));
        l.add(new Named("boss_told", boss("boss_told", new String[]{"Trork Chieftain", "Trork Doctor Witch", "Wolf"}, 0.64, true, "", List.of(new BattleHud.Status("St_Burn", null), new BattleHud.Status("St_Chill", null)))));
        l.add(new Named("boss_rages", boss("boss_rages", new String[]{"Trork Chieftain", "Wolf"}, 0.31, false, "", List.of(new BattleHud.Status("St_Bloodrage", null), new BattleHud.Status("St_Burn", null)))));
        l.add(new Named("boss_mini", boss("boss_mini", new String[]{"Aberrant Brute", "Ghoul", "Wolf", "Wolf"}, 0.8, true, "", List.of())));
        l.add(new Named("boss_golem", boss("boss_golem", new String[]{"Firesteel Golem", "Goblin Miner"}, 0.45, false, "Heat 2 of 3", List.of(new BattleHud.Status("St_Stagger", null)))));
        l.add(new Named("nine", nine()));
        l.add(new Named("largest", largest()));
        l.add(new Named("flip", flip()));
        l.add(new Named("foe_card", foeCard()));
        l.add(new Named("victory", great("victory", dev.fragment.rpg.world.Moment.of(kit, "Victory", null), 1200, 2500, false)));
        for (String c : new String[]{"Tank", "Warrior", "Mage", "Healer", "Ranger"}) for (int cell : new int[]{1, 4, 5, 7}) l.add(new Named("card_" + c.toLowerCase(java.util.Locale.ROOT) + "_" + (cell + 1), bar(c, cell)));
        l.add(new Named("road_doors", road(r -> r.step() == Road.Step.DOORS, 0)));
        l.add(new Named("check11", check11()));
        l.addAll(new PageScenes().all());
        return l;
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

    private static UICommandBuilder start() {
        UICommandBuilder cmd = new UICommandBuilder();
        for (String f : BattleHud.FILES) cmd.append(BattleHud.DIR + f);
        return cmd;
    }

    // ------------------------------------------------------------------------------------------------- a fight's moment

    /** A fight of the rules, played until a member must choose, with the units as Battle keeps them and their places on the picture. */
    private final class Moment {
        final Rules k = Rules.before();
        final Deck deck = new Deck(k, Actions.defaults(), look, kit);
        final Fight fight;
        final List<BattleUnit> party = new ArrayList<>(), foes = new ArrayList<>();
        /** Its box on the picture; the outline of its body there, which its mark hangs over; its face. */
        final java.util.Map<BattleUnit, double[]> box = new java.util.HashMap<>(), body = new java.util.HashMap<>();
        final java.util.Map<BattleUnit, int[]> face = new java.util.HashMap<>();
        /** The enemy under the pointer. */
        BattleUnit pointed;
        final Unit acting;
        final int round;
        Skill raised;

        Moment(String scene, String[] band, String[] enemies, int level, String who, int seed) {
            this(scene, band, enemies, level, who, seed, 4);
        }

        /** after: how many turns are played before it. */
        Moment(String scene, String[] band, String[] enemies, int level, String who, int seed, int after) {
            List<Unit> mine = new ArrayList<>(), theirs = new ArrayList<>();
            for (String c : band) mine.add(Unit.hero(k, data.hero(c), level));
            dev.fragment.rpg.rules.Stage at = dev.fragment.rpg.rules.Run.plan(k).get(Math.min(26, Math.max(0, 2 * level - 5)));
            for (String e : enemies) theirs.add(Unit.enemy(k, data.enemy(e), at, k.NORMAL, false, 1));
            fight = new Fight(k, data, mine, theirs, new Rng(seed), new Supplies(2), new dev.fragment.rpg.rules.FightLog() { });
            SimPlayer sim = new SimPlayer(k, data);
            Unit u = fight.advance();
            int turns = 0;
            while (u != null && (!u.name.equals(who) || fight.asks() != Fight.Ask.ORDER || turns < after)) {
                turns++;
                Plays.answer(fight, sim, u);
                u = fight.advance();
            }
            if (u == null) throw new IllegalStateException(scene + ": the fight ended before " + who + " had to choose again");
            acting = u;
            round = after == 0 ? 1 : 2;
            StageTable.Stood st = StageTable.stand(look, band, enemies, look.ranks());
            List<Unit> mineLeft = new ArrayList<>(mine);
            JsonArray bodies = new JsonArray();
            List<Unit> all = new ArrayList<>();
            for (int i = 0; i < st.names().size(); i++) {
                String name = st.names().get(i);
                Unit x;
                if (i < st.party()) {
                    x = mineLeft.stream().filter(p -> p.name.equals(name)).findFirst().orElseThrow();
                    mineLeft.remove(x);
                } else x = theirs.get(i - st.party());
                all.add(x);
                BattleUnit b = new BattleUnit(x, x.name.equals("Mage"), look.unit(x.name), new org.joml.Vector3d(), 0f);
                if (i < st.party()) b.person = x.name.equals("Mage") ? null : look.heroes.pick(x.name, 7);
                b.shownShield = x.shield;
                marks(b);
                double[] r = Stage.onScreen(st.seats().get(i), st.shot().eye(), st.shot().at(), look.fov(), Sight.W, Sight.H);
                box.put(b, r);
                Stage.Shot shot = new Stage.Shot(st.shot().eye(), st.shot().at(), 1);
                body.put(b, Sight.ours(Sight.body(st.seats().get(i), shot, look.fov(), 0)));
                int[] f = Sight.face(st.seats().get(i), shot, look.fov());
                double[] fo = Sight.ours(new double[]{f[0], f[1], f[2], f[3]});
                face.put(b, new int[]{(int) fo[0], (int) fo[1], (int) fo[2], (int) fo[3]});
                (i < st.party() ? party : foes).add(b);
                JsonObject o = new JsonObject();
                o.addProperty("name", name);
                o.addProperty("foe", i >= st.party());
                o.addProperty("down", x.hp <= 0);
                JsonArray a = new JsonArray();
                for (double v : body.get(b)) a.add(Math.round(v * Zoom.ALL * 10) / 10.0);          // (in the picture's 1920 by 1080, as who paints the bodies counts; the outline a body is seen by, which the marks hang over: a box is taller than what stands in it)
                o.add("box", a);
                bodies.add(o);
            }
            seats.add(scene, bodies);
        }

        private void marks(BattleUnit b) {
            Unit u = b.unit;
            if (u.burnT > 0) b.marks.add("burn");
            if (u.chill > 0) b.marks.add("chill");
            if (u.buffet > 0) b.marks.add("buffet");
            if (u.stag) b.marks.add("stagger");
            if (u.guard) b.marks.add("guard");
            if (u.rally > 0) b.marks.add("rally");
            if (u.taunt > 0) b.marks.add("taunt");
            for (dev.fragment.rpg.rules.Intent it : u.intents) if (it.told) b.marks.add(it.broken ? "broken" : it.brace > 0 ? "winds up " + it.pips : "winds up");
        }

        BattleUnit of(Unit u) {
            for (BattleUnit b : party) if (b.unit == u) return b;
            for (BattleUnit b : foes) if (b.unit == u) return b;
            return null;
        }

        /** The rail, the plates of both sides: what stands on the screen whatever happens. */
        void panels(UICommandBuilder cmd, Unit aimed) {
            List<BattleHud.Pennant> order = new ArrayList<>();
            int at = -1;
            boolean before = true;
            for (Unit x : fight.order(false)) {
                BattleUnit b = of(x);
                if (x == acting) before = false;
                if (b == null || x.hp <= 0) continue;
                if (x == acting) at = order.size();
                order.add(new BattleHud.Pennant(Faces.of(look, kit, b), x.side == Unit.ENEMIES, before));
            }
            BattleHud.rail(cmd, kit, round, order, at, look.pics());
            for (int i = 0; i < party.size(); i++) member(cmd, party.get(i), i, party.size(), party.get(i).unit == acting);
            BattleUnit star = star();
            BattleHud.boss(cmd, kit, star == null ? null : Star.of(deck, star, star.unit == aimed));
        }

        BattleUnit star() {
            for (BattleUnit e : foes) if (e.unit.hp > 0 && Star.has(deck, e)) return e;
            return null;
        }

        /** What stands over each of them, and the one under the pointer open: Battle.drawMarks. */
        void over(UICommandBuilder cmd) {
            List<Marks.Mark> l = new ArrayList<>();
            List<BattleUnit> who = new ArrayList<>();
            Skill s = raised != null && raised.kind == Skill.Kind.ATTACK ? raised : null;
            for (BattleUnit e : foes) {
                if (e.unit.hp <= 0) continue;
                l.add(Marks.of(deck, party, e, body.get(e), acting, s).aimed(aims(e)));
                who.add(e);
            }
            over(cmd, l, who);
        }

        void over(UICommandBuilder cmd, List<Marks.Mark> l, List<BattleUnit> who) {
            List<int[]> faces = who.stream().map(face::get).toList(), panels = Marks.panels(kit, star() != null);
            int[][] at = Marks.settle(kit, l, panels, faces);
            int open = who.indexOf(pointed);
            Marks.Look look = null;
            int[] there = null;
            if (open >= 0) {
                Marks.Mark m = l.get(open);
                Skill s = raised != null && raised.kind == Skill.Kind.ATTACK ? raised : null;
                look = new Marks.Look(pointed.shown(), pointed.shownHp, pointed.shownHp / (double) pointed.unit.maxHp, m, s == null || m.aim() < 0 ? null : Marks.cast(k, acting, pointed, s), Statuses.ills(kit, pointed), pointed.trick());
                List<int[]> others = new ArrayList<>(faces);
                others.remove(face.get(pointed));
                for (int i = 0; i < at.length; i++) if (i != open) others.add(at[i]);
                there = Marks.beside(at[open], Marks.size(kit, look), panels, face.get(pointed), others);
            }
            Marks.draw(cmd, kit, l, at, open, look, there);
            int[] in = Marks.incoming(k, party, foes);
            for (int i = 0; i < in.length; i++) BattleHud.partyIncoming(cmd, kit, i, party.get(i).unit.hp > 0 ? in[i] : 0);
            int[] gains = Marks.gains(k, party, acting, raised);
            for (int i = 0; i < gains.length; i++) BattleHud.partyGain(cmd, kit, i, gains[i], raised != null && raised.kind != Skill.Kind.HEAL, party.get(i).unit.hp, party.get(i).unit.maxHp);
        }

        /** Whether the raised move can hit this enemy, as Battle says it. */
        private int aims(BattleUnit e) {
            if (raised == null || raised.kind != Skill.Kind.ATTACK) return 0;
            return (raised.target == Skill.Target.ONE ? dev.fragment.rpg.rules.Dice.cands(k, acting, raised, fight.foes) : fight.area(acting, raised, e.unit)).contains(e.unit) ? 1 : -1;
        }

        /** The bar of who must choose with a cell raised, and its card. */
        void choose(UICommandBuilder cmd, int cell, boolean small, String note) {
            raised = Deck.skillAt(acting, cell);
            BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
            BattleHud.barShown(cmd, true);
            BattleHud.cardShown(cmd, true);
            BattleHud.who(cmd, kit, Faces.medal(look, kit, of(acting)), acting.def.name, of(acting).shown());
            for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, deck.cell(acting, i, fight.supplies.potions), i == cell);
            BattleHud.Card c = deck.card(acting, cell, fight.supplies.potions, pointed == null ? null : pointed.unit);
            BattleHud.card(cmd, kit, note == null ? c : c.refused(note), small);
        }
    }

    private void member(UICommandBuilder cmd, BattleUnit u, int i, int n, boolean acting) {
        Unit r = u.unit;
        BattleHud.partyRow(cmd, kit, i, n, true, acting, u.player, Faces.of(look, kit, u), r.sig != null, look.pics());
        BattleHud.partyLoss(cmd, kit, i, r.hp, r.maxHp);
        BattleHud.partyHp(cmd, kit, i, r.hp, r.maxHp);
        BattleHud.partyMana(cmd, kit, i, r.mana, r.maxMana);
        BattleHud.partyCharge(cmd, i, Math.max(0, r.sigc));
        BattleHud.partyStatuses(cmd, i, Statuses.of(kit, u));
    }

    private UICommandBuilder turn(String scene, String[] band, String[] enemies, int level, String who, int cell, boolean small) {
        Moment m = new Moment(scene, band, enemies, level, who, 11);
        UICommandBuilder cmd = start();
        m.raised = Deck.skillAt(m.acting, cell);
        m.panels(cmd, null);
        m.over(cmd);
        m.choose(cmd, cell, small, null);
        BattleHud.ribbon(cmd, kit, null, null, null);
        return cmd;
    }

    /** Two of them wind up a blow, one of which is half broken; whoever has the turn has two evolved spells and a Signature that is charged. */
    private UICommandBuilder told() {
        Moment m = new Moment("turn_four", new String[]{"Tank", "Warrior", "Mage", "Healer"}, new String[]{"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}, 9, "Mage", 4, 0);
        UICommandBuilder cmd = start();
        m.acting.mana = 21;
        m.raised = Deck.skillAt(m.acting, 0);
        m.foes.get(0).marks.addAll(List.of("winds up 2", "burn", "stagger"));
        m.foes.get(2).marks.addAll(List.of("winds up 1", "chill"));
        m.party.get(1).marks.addAll(List.of("bloodrage", "burn 3"));
        m.panels(cmd, null);
        List<Marks.Mark> l = new ArrayList<>();
        for (int i = 0; i < m.foes.size(); i++) {
            BattleUnit e = m.foes.get(i);
            Marks.Mark k = Marks.of(m.deck, m.party, e, m.body.get(e), m.acting, m.raised);
            if (i % 2 == 0) k = new Marks.Mark(k.x(), k.y(), "Skull", i > 0, "" + (44 + 12 * i), i == 0 ? "Glass" : null, 2, i == 0 ? 2 : 1, 3 - i / 2, k.hp(), k.after(), 0);
            l.add(k.aimed(m.aims(e)));
        }
        m.over(cmd, l, m.foes);
        m.choose(cmd, 0, false, null);
        for (int i : new int[]{1, 3}) BattleHud.cell(cmd, kit, i, new BattleHud.Cell(i == 1 ? "Skill_IceCoffin" : "Skill_LavaWolf", i == 1, i == 1 ? "12" : "26", i == 1 ? BattleHud.BLUE : BattleHud.RED, i == 1 ? "Ice Coffin" : "Lava Wolf", i == 1 ? null : "5 more", -1, true), false);
        BattleHud.cell(cmd, kit, 7, new BattleHud.Cell("Skill_Ablaze", true, null, null, "Ablaze", null, 100, true), false);
        BattleHud.ribbon(cmd, kit, null, null, null);
        return cmd;
    }

    /** The great moments, at the instants that matter: the dark opening, the crest falling, its light, and going. */
    private List<Named> moments() {
        List<Named> l = new ArrayList<>();
        dev.fragment.rpg.world.Moment.Show won = dev.fragment.rpg.world.Moment.of(kit, "Victory", null), lost = dev.fragment.rpg.world.Moment.of(kit, "Defeat", null), back = dev.fragment.rpg.world.Moment.of(kit, "Carried back", "To the fire");
        for (int t : new int[]{0, 45, 90, 135, 180, 225, 270, 315, 360, 450, 540, 2380, 2430}) l.add(new Named("victory_" + String.format("%04d", t), great("victory", won, t, 2500, false)));
        l.add(new Named("victory_calm", great("victory", won, 1200, 2500, true)));
        for (int t : new int[]{135, 180, 270, 360, 1200}) l.add(new Named("defeat_" + String.format("%04d", t), great("defeat", lost, t, 2500, false)));
        l.add(new Named("carried_back", great("defeat", back, 1200, 2500, false)));
        for (String[] land : new String[][]{{"The Waking Wood", "The road runs into the trees."}, {"The Golden Reach", "The trees end. Dry grass to the edge of the sky."}, {"The Standing Cold", "The road climbs into the snow."}})
            l.add(new Named("land_" + land[0].substring(4, 7).toLowerCase(java.util.Locale.ROOT), great("land", dev.fragment.rpg.world.Moment.of(kit, land[0], land[1]), 1200, 3600, false)));
        return l;
    }

    private UICommandBuilder great(String scene, dev.fragment.rpg.world.Moment.Show s, long since, long ms, boolean calm) {
        UICommandBuilder cmd = start();
        BattleHud.ribbon(cmd, kit, null, null, null);
        dev.fragment.rpg.world.Moment.draw(cmd, kit, s, since, ms, calm);
        return cmd;
    }

    /** The first round of a fight, everybody up: what each enemy has shown, one of them alight and one shielded; a spell raised that is good against some. at: which of them is under the pointer (-1: none). */
    private UICommandBuilder four(int at) {
        Moment m = new Moment("turn_four", new String[]{"Tank", "Warrior", "Mage", "Healer"}, new String[]{"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}, 5, "Mage", 4, 0);
        m.acting.mana = Math.max(m.acting.mana, 30);
        m.foes.get(1).marks.add("burn");
        m.foes.get(2).marks.add("stagger");
        m.foes.get(2).marks.add("chill");
        UICommandBuilder cmd = start();
        m.raised = Deck.skillAt(m.acting, 2);
        m.pointed = at < 0 ? null : m.foes.get(at);
        m.panels(cmd, null);
        m.over(cmd);
        m.choose(cmd, 2, false, null);
        BattleHud.ribbon(cmd, kit, null, null, null);
        return cmd;
    }

    /** A question in the middle of a move, with its two answers. */
    private UICommandBuilder choice() {
        Moment m = new Moment("turn_four", new String[]{"Tank", "Warrior", "Mage", "Healer"}, new String[]{"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}, 5, "Mage", 4, 0);
        UICommandBuilder cmd = start();
        m.panels(cmd, null);
        Marks.hide(cmd);
        m.choose(cmd, 1, false, null);
        BattleHud.card(cmd, kit, new BattleHud.Card("Skill_FrostBolt", "Turn the die over?", Input.rolled("Mage", "a 4, a miss", "a 17, a hit"), BattleHud.NUM, new BattleHud.Fact("Flip", "2", BattleHud.INK), List.of(), List.of(), null, List.of("Keep it", "Turn it")), false);
        BattleHud.ribbon(cmd, kit, null, null, null);
        return cmd;
    }

    /** A level 5 Mage's Fireball on the card alone, with the mana for it or without. */
    private UICommandBuilder spell(String form, boolean mana) {
        Rules k = Rules.before();
        Unit u = Unit.hero(k, data.hero("Mage"), 5);
        u.mana = mana ? 40 : 6;
        return raised(k, u, 1);
    }

    /** A spell evolved: its form's picture, name and words, with the numbers of the form's own move (growth 2, as Growth makes it). */
    private UICommandBuilder evolved(String form) {
        Rules k = Rules.before().copy();
        k.set("GROWTH", 2);
        dev.fragment.rpg.rules.growth.Growth growth = dev.fragment.rpg.rules.growth.Growth.defaults(data);
        dev.fragment.rpg.rules.growth.Growth.Form f = growth.form(form);
        Unit u = Unit.hero(k, data.hero(f.cls), 9);
        dev.fragment.rpg.rules.growth.Grown.Taken taken = new dev.fragment.rpg.rules.growth.Grown.Taken();
        taken.forms.put(f.base, f.id);
        dev.fragment.rpg.rules.growth.Grown.put(k, growth, u, taken);
        u.mana = u.maxMana;
        for (int i = 0; i < u.kit.size(); i++) if (u.kit.get(i).name.equals(f.base)) return raised(k, u, i);
        throw new IllegalStateException(f.cls + " has no " + f.base);
    }

    private UICommandBuilder raised(Rules k, Unit u, int cell) {
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        UICommandBuilder cmd = start();
        BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        BattleHud.cardShown(cmd, true);
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, deck.cell(u, i, 2), i == cell);
        BattleHud.card(cmd, kit, deck.card(u, cell, 2, null), false);
        return cmd;
    }

    /** A move there is no mana for: the card says how much is missing, before anybody clicks. */
    private UICommandBuilder refused() {
        Moment m = new Moment("refused", new String[]{"Tank", "Warrior", "Mage", "Healer"}, new String[]{"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}, 3, "Healer", 11);
        m.acting.mana = 2;
        UICommandBuilder cmd = start();
        m.panels(cmd, null);
        m.over(cmd);
        m.choose(cmd, 1, false, null);
        return cmd;
    }

    private void pop(UICommandBuilder cmd, int slot, double[] box, Pops.Tone tone, String number, String word, String hex) {
        Pops.draw(cmd, kit, slot, (int) Math.round((box[0] + box[2]) / 2), (int) Math.round(box[1] + 0.28 * (box[3] - box[1])), tone, number, word, hex, 1, true);
    }

    /** A move plays: its picture, name and die on the ribbon, the number and its word on the body it struck; the bar is away. */
    private UICommandBuilder blow() {
        Moment m = new Moment("blow", new String[]{"Tank", "Warrior", "Mage", "Healer"}, new String[]{"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}, 5, "Mage", 11);
        UICommandBuilder cmd = start();
        BattleUnit struck = m.foes.stream().filter(e -> e.unit.hp > 0).reduce((a, b) -> b).orElseThrow();
        m.panels(cmd, struck.unit);
        Marks.hide(cmd);
        BattleHud.barShown(cmd, false);
        BattleHud.cardShown(cmd, false);
        die(cmd, "Mini_Fireball", "Fireball", thrown(20, 0, 10, true, false), false, 1, 6);
        pop(cmd, 0, m.box.get(struck), Pops.Tone.CRIT, "34!", "Critical hit", BattleHud.SIG);
        return cmd;
    }

    /** A throw against a number, as a fight's: the die that counts, another beside it (0: none), what a hit needs; a spell never misses outright. */
    static dev.fragment.rpg.stage.Throw thrown(int face, int other, int need, boolean spell, boolean foe) {
        StringBuilder ring = new StringBuilder();
        for (int f = 1; f <= 20; f++) ring.append(f == 20 ? 'g' : f >= need ? 'l' : spell || f > 1 && need - f <= 4 ? 'h' : f == 1 ? 'x' : '.');
        List<dev.fragment.rpg.stage.Throw.Stone> l = new ArrayList<>();
        l.add(new dev.fragment.rpg.stage.Throw.Stone(face, face == 20 ? dev.fragment.rpg.stage.Throw.How.GOLD : face == 1 ? dev.fragment.rpg.stage.Throw.How.BROKEN : dev.fragment.rpg.stage.Throw.How.PLAIN, foe));
        if (other > 0) l.add(new dev.fragment.rpg.stage.Throw.Stone(other, dev.fragment.rpg.stage.Throw.How.LESS, foe));
        return new dev.fragment.rpg.stage.Throw(dev.fragment.rpg.stage.Throw.Way.ONE, l, ring.toString(), foe);
    }

    /** The screen while a die is up. step: below 0 it is still in the air, p of the way down; else so many steps after it landed. */
    private void die(UICommandBuilder cmd, String piece, String name, dev.fragment.rpg.stage.Throw t, boolean great, double p, int step) {
        BattleHud.ribbon(cmd, kit, piece, name, null, t, great);
        Throws.air(cmd, kit, Throws.RIBBON, t);
        Throws.fall(cmd, kit, Throws.RIBBON, t, p);
        if (step < 0) return;
        Throws.lie(cmd, kit, Throws.RIBBON, t);
        for (int i = 0; i <= step; i++) Throws.settle(cmd, kit, Throws.RIBBON, t, i, false);
    }

    /** A boss at a share of his health while a member chooses: his plate, and what stands over him and those beside him. Those the rules' older set does not know are drawn from their names. told: he winds up a great blow. */
    private UICommandBuilder boss(String scene, String[] foes, double share, boolean told, String trick, List<BattleHud.Status> on) {
        boolean known = java.util.Arrays.stream(foes).allMatch(f -> data.enemies().stream().anyMatch(e -> e.name.equals(f)));
        Moment m = new Moment(scene, new String[]{"Tank", "Warrior", "Mage", "Healer"}, known ? foes : new String[]{"Trork Warrior", "Zombie"}, 7, "Mage", 11, 0);
        UICommandBuilder cmd = start();
        m.raised = Deck.skillAt(m.acting, 1);
        m.panels(cmd, null);
        int max = 718, hp = (int) Math.round(max * share);
        boolean great = foes[0].equals("Trork Chieftain"), heat = trick.startsWith("Heat");
        BattleHud.boss(cmd, kit, new BattleHud.Boss(Kit.key(foes[0]), foes[0], hp, max, hp + 40, false, on, great, great ? 0.5 : 0, great && share <= 0.5, foes[0].equals("Aberrant Brute") ? "Bloat" : heat ? "Heat" : null, heat ? 2 : 1, heat ? 3 : 2));
        List<Marks.Mark> l = new ArrayList<>();
        List<BattleUnit> who = new ArrayList<>();
        for (BattleUnit e : m.foes) {
            if (e.unit.hp <= 0) continue;
            Marks.Mark k = Marks.of(m.deck, m.party, e, m.body.get(e), m.acting, m.raised);
            if (l.isEmpty()) k = told ? new Marks.Mark(k.x(), k.y(), "Skull", !great, "48", great ? "Glass" : null, 1, great ? 3 : 2, great ? 5 : 3, -1, 0.5, 0) : new Marks.Mark(k.x(), k.y(), k.shape(), k.now(), k.number(), k.side(), k.left(), k.wards(), k.brace(), -1, 0.5, 0);
            l.add(k.aimed(m.aims(e)));
            who.add(e);
        }
        m.over(cmd, l, who);
        m.choose(cmd, 1, false, null);
        return cmd;
    }

    private UICommandBuilder thrown(String scene, String piece, String name, dev.fragment.rpg.stage.Throw t, boolean great, double p, int step) {
        Moment m = new Moment(scene, new String[]{"Tank", "Warrior", "Mage", "Healer"}, new String[]{"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}, 5, "Mage", 4, 0);
        UICommandBuilder cmd = start();
        m.panels(cmd, null);
        Marks.hide(cmd);
        BattleHud.barShown(cmd, false);
        BattleHud.cardShown(cmd, false);
        die(cmd, piece, name, t, great, p, step);
        return cmd;
    }

    private List<Named> dice() {
        List<Named> l = new ArrayList<>();
        l.add(new Named("die_air", thrown("die_air", "Mini_FireHawk", "Fire Hawk", thrown(13, 8, 11, true, false), false, 0.55, -1)));
        l.add(new Named("die_lands", thrown("die_lands", "Mini_FireHawk", "Fire Hawk", thrown(13, 8, 11, true, false), false, 1, 1)));
        l.add(new Named("die_two", thrown("die_two", "Mini_FireHawk", "Fire Hawk", thrown(13, 8, 11, true, false), false, 1, Throws.LAST)));
        l.add(new Named("die_foe", thrown("die_foe", "Mini_Bite", "Bite", thrown(17, 0, 9, false, true), false, 1, Throws.LAST)));
        l.add(new Named("die_twenty_1", thrown("die_twenty_1", "Mini_Strike", "Strike", thrown(20, 0, 8, false, false), false, 1, 1)));
        l.add(new Named("die_twenty_4", thrown("die_twenty_4", "Mini_Strike", "Strike", thrown(20, 0, 8, false, false), false, 1, 4)));
        l.add(new Named("die_twenty", thrown("die_twenty", "Mini_Strike", "Strike", thrown(20, 0, 8, false, false), false, 1, Throws.LAST)));
        l.add(new Named("die_one", thrown("die_one", "Mini_HeavyBlow", "Heavy Blow", thrown(1, 0, 12, false, false), false, 1, 2)));
        l.add(new Named("die_broken", thrown("die_broken", "Mini_HeavyBlow", "Heavy Blow", thrown(1, 0, 12, false, false), false, 1, Throws.LAST)));
        l.add(new Named("die_foe_twenty", thrown("die_foe_twenty", "Mini_Earthsplitter", "Earthsplitter", thrown(20, 4, 11, false, true), false, 1, Throws.LAST)));
        l.add(new Named("die_great", thrown("die_great", "Mini_Inferno", "Inferno", thrown(15, 0, 9, true, false), true, 1, Throws.LAST)));
        l.add(new Named("die_row", thrown("die_row", "Mini_EmberSwarm", "Ember Swarm", dev.fragment.rpg.stage.Throw.of(dev.fragment.rpg.stage.DiceShow.thrown(10, 4, 10, 17, 6), false), false, 1, Throws.LAST)));
        l.add(new Named("die_against", thrown("die_against", "Mini_Onrush", "Onrush", dev.fragment.rpg.stage.Throw.of(dev.fragment.rpg.stage.DiceShow.read("contest 20:14:wins 20:9:fails"), false), false, 1, Throws.LAST)));
        return l;
    }

    /** The hard moment: two words at once on one body, a miss beside it, and a hero struck. */
    private UICommandBuilder twoWords() {
        Moment m = new Moment("two_words", new String[]{"Tank", "Warrior", "Mage", "Healer"}, new String[]{"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}, 9, "Mage", 11);
        UICommandBuilder cmd = start();
        List<BattleUnit> up = m.foes.stream().filter(e -> e.unit.hp > 0).toList();
        m.panels(cmd, up.get(0).unit);
        Marks.hide(cmd);
        BattleHud.barShown(cmd, false);
        BattleHud.cardShown(cmd, false);
        die(cmd, "Mini_LavaWave", "Lava Wave", thrown(14, 9, 12, true, false), false, 1, Throws.LAST);
        double[] a = m.box.get(up.get(0)).clone();
        pop(cmd, 0, a, Pops.Tone.HIT, "26", "Staggered", BattleHud.INK);
        a[1] -= 62;
        pop(cmd, 1, new double[]{a[0], a[1] - 62, a[2], a[3] - 62}, Pops.Tone.BURN, "7", "Burn", BattleHud.INK);
        if (up.size() > 1) pop(cmd, 2, m.box.get(up.get(1)), Pops.Tone.HIT, null, "Miss", BattleHud.INK);
        pop(cmd, 3, m.box.get(m.party.get(0)), Pops.Tone.HURT_CRIT, "138!", "Critical hit", BattleHud.SIG);
        pop(cmd, 4, m.box.get(m.party.get(2)), Pops.Tone.HEAL, "+22", null, null);
        return cmd;
    }

    /** Nine enemies, each with its move shown, at the seats of the widest formation twice over: every mark finds a place. */
    private UICommandBuilder nine() {
        Moment m = new Moment("nine", new String[]{"Tank", "Warrior", "Mage", "Healer"}, new String[]{"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer", "Trork Doctor Witch"}, 9, "Mage", 11);
        UICommandBuilder cmd = start();
        List<BattleHud.Pennant> order = new ArrayList<>();
        for (int i = 0; i < 13; i++) order.add(new BattleHud.Pennant(Faces.of(look, kit, i < 4 ? m.party.get(i) : m.foes.get((i - 4) % 5)), i >= 4, i < 3));
        m.panels(cmd, null);
        BattleHud.rail(cmd, kit, 12, order, 3, look.pics());
        List<Marks.Mark> marks = new ArrayList<>();
        for (int i = 0; i < 9; i++) {
            BattleUnit e = m.foes.get(i % 5);
            double[] b = m.box.get(e).clone();
            if (i >= 5) for (int j = 0; j < 4; j++) b[j] += j % 2 == 0 ? -130 : 46;
            marks.add(new Marks.Mark((b[0] + b[2]) / 2, b[1], i % 3 == 0 ? "Blade" : i == 4 ? "Shield" : i == 2 ? "Skull" : "Blades", i != 4 && i != 2, Integer.toString(9 + 13 * i), i == 2 ? "Glass" : i == 7 ? "Door" : null, 1, 2, i == 2 ? 3 : 0,
                    1 - i / 10.0, i % 4 == 0 ? 0 : 0.6 - i / 10.0, i % 3 == 0 ? 1 : i % 3 == 1 ? -1 : 0));
        }
        Marks.draw(cmd, kit, marks, Marks.settle(kit, marks, Marks.panels(kit, false)));
        for (int i = 0; i < 4; i++) BattleHud.partyIncoming(cmd, kit, i, 20 + 31 * i);
        m.choose(cmd, 2, false, null);
        return cmd;
    }

    /** The longest names, the largest numbers, every status a plate can carry, a round of two digits. */
    private UICommandBuilder largest() {
        Moment m = new Moment("largest", new String[]{"Tank", "Warrior", "Mage", "Healer"}, new String[]{"Trork Doctor Witch", "Skeleton Archer", "Aberrant Brute", "Trork Chieftain"}, 13, "Healer", 11);
        UICommandBuilder cmd = start();
        m.panels(cmd, null);
        String[] many = {"St_Shield", "St_Verses", "St_Burn", "St_Chill", "St_Guard"};
        for (int i = 0; i < 4; i++) {
            BattleHud.partyRow(cmd, kit, i, 4, true, i == 3, i == 1, Faces.of(look, kit, m.party.get(i)), true, look.pics());
            BattleHud.partyHp(cmd, kit, i, i == 1 ? 7 : 288, 288);
            BattleHud.partyMana(cmd, kit, i, 288, 288);
            BattleHud.partyCharge(cmd, i, 25 * (i + 1));
            List<BattleHud.Status> on = new ArrayList<>();
            for (String s : many) on.add(new BattleHud.Status(s, s.equals("St_Shield") ? "128" : s.equals("St_Verses") ? "3" : null));
            BattleHud.partyStatuses(cmd, i, on);
            BattleHud.partyIncoming(cmd, kit, i, 250);
        }
        BattleHud.boss(cmd, kit, new BattleHud.Boss("TrorkChieftain", "Trork Chieftain", 1288, 1288, 1288, true, List.of(new BattleHud.Status("St_Shield", "128"), new BattleHud.Status("St_Bloodrage", null), new BattleHud.Status("St_Burn", null),
                new BattleHud.Status("St_Exposed", null)), true, 0.5, true, null, 0, 0));
        BattleHud.rail(cmd, kit, 28, List.of(new BattleHud.Pennant(Faces.of(look, kit, m.foes.get(0)), true, false), new BattleHud.Pennant(Faces.of(look, kit, m.party.get(1)), false, true)), 0, look.pics());
        m.choose(cmd, Deck.SIGNATURE, true, null);
        BattleHud.ribbon(cmd, kit, "Mini_HoldTheLine", "Hold the Line", "18 and 19 \u00b7 needs 11, 12 and 14: a critical hit");
        return cmd;
    }

    /** A die may be turned over: the card says both faces, the ribbon asks. */
    private UICommandBuilder flip() {
        Fight f = dev.fragment.rpg.rules.TurnAsks.secondSight();
        Rules k = Rules.defaults();
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        UICommandBuilder cmd = start();
        BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        BattleHud.cardShown(cmd, true);
        Unit h = f.waiting();
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, deck.cell(h, i, 2), false);
        BattleHud.card(cmd, kit, Input.flipCard(k, deck, f.roll(), f.turnDie(), "Hester"), false);
        return cmd;
    }

    /** An enemy's card: what it is about to do, what it is weak to, its small print. */
    private UICommandBuilder foeCard() {
        Moment m = new Moment("foe_card", new String[]{"Tank", "Warrior", "Mage", "Healer"}, new String[]{"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}, 3, "Healer", 11);
        UICommandBuilder cmd = start();
        m.panels(cmd, null);
        m.over(cmd);
        m.choose(cmd, -1, false, null);
        BattleUnit e = m.foes.stream().filter(x -> x.unit.hp > 0).findFirst().orElseThrow();
        BattleHud.card(cmd, kit, m.deck.foeCard(e.unit, "Otto"), true);
        return cmd;
    }

    private UICommandBuilder banner(String word) {
        UICommandBuilder cmd = start();
        BattleHud.ribbon(cmd, kit, null, word, null);
        return cmd;
    }

    /** A class's bar at level 13, full mana and a full Signature, a cell raised and its card. */
    private UICommandBuilder bar(String cls, int raised) {
        Rules k = Rules.before();
        Deck deck = new Deck(k, Actions.defaults(), look, kit);
        Unit u = Unit.hero(k, data.hero(cls), 13);
        u.mana = u.maxMana;
        u.sigc = 100;
        UICommandBuilder cmd = start();
        BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        BattleHud.cardShown(cmd, true);
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, deck.cell(u, i, 2), i == raised);
        BattleHud.card(cmd, kit, deck.card(u, raised, 2, null), true);
        return cmd;
    }

    /** A question of the road as a coop run of the set the game plays first reaches it, seed by seed. */
    private UICommandBuilder road(java.util.function.Predicate<Road> at, int raised) {
        Rules play = Rules.before();
        for (long seed = 1; seed <= 200; seed++) {
            Road r = SaveScenes.until(SaveScenes.road(play, data, "coop", seed), new SimPlayer(play, data), at);
            if (r == null) continue;
            UICommandBuilder cmd = start();
            BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
            BattleHud.barShown(cmd, true);
            BattleHud.cardShown(cmd, true);
            Roadside.draw(cmd, kit, look, r, raised, null);
            return cmd;
        }
        throw new IllegalStateException("no coop run of 200 reaches that question");
    }

    private UICommandBuilder check11() {
        UICommandBuilder cmd = new UICommandBuilder();
        Checks.ConstructHud.commands(cmd, "Icons/ModelsGenerated/Wolf_Black.png", null, look.head("Wolf_Black"));
        return cmd;
    }
}
