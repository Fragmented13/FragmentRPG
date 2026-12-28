package dev.fragment.rpg.world;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommand;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.foes.Foes;
import dev.fragment.rpg.rules.foes.Trick;
import dev.fragment.rpg.stage.Actions;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * What a player reads of the lands' creatures and of a deep wound, as the interface's own code draws it: five plates that say their
 * tricks beside a band with wounds, and the card of every creature. For tools/hud_proof.py, as HudScenes' are:
 *
 *   java ... dev.fragment.rpg.world.FoeScenes <folder>        then   python3 tools/hud_proof.py <folder>
 */
final class FoeScenes {
    final Rules k = Rules.play();
    final RulesData data = RulesData.defaults();
    final Kit kit = Kit.load();
    final Look look = Look.load();
    final Deck deck;

    FoeScenes() {
        k.lay("foes");
        deck = new Deck(k, Actions.defaults(), look, kit);
    }

    public static void main(String[] args) throws IOException {
        Path out = Path.of(args[0]);
        Files.createDirectories(out);
        for (Map.Entry<String, UICommandBuilder> e : new FoeScenes().all().entrySet()) {
            JsonArray a = new JsonArray();
            for (CustomUICommand c : e.getValue().getCommands()) {
                JsonObject o = new JsonObject();
                o.addProperty("type", c.type.name());
                if (c.selector != null) o.addProperty("selector", c.selector);
                if (c.data != null) o.addProperty("data", c.data);
                if (c.text != null) o.addProperty("text", c.text);
                a.add(o);
            }
            Files.writeString(out.resolve(e.getKey() + ".json"), new GsonBuilder().create().toJson(a), StandardCharsets.UTF_8);
        }
    }

    /** The band and five creatures as a fight has them after its first round is shown. */
    record Fought(Fight fight, List<BattleUnit> party, List<BattleUnit> foes) { }

    Stage stage(int land) {
        Stage st = null;
        for (Stage s : Run.plan(k)) if (s.act == land && s.pos == 4) st = s;
        return st;
    }

    Fought fought(int land, List<String> names) {
        List<Unit> mine = new ArrayList<>();
        for (String c : new String[]{"Tank", "Warrior", "Mage", "Healer"}) mine.add(Unit.hero(k, data.hero(c), stage(land).level));
        Fight f = new Fight(k, data, mine, Foes.stand(k, data, names, stage(land), 4), new Rng(5), new Supplies(2), new FightLog() { });
        f.advance();
        List<BattleUnit> party = new ArrayList<>(), foes = new ArrayList<>();
        for (Unit u : f.party) {
            BattleUnit b = new BattleUnit(u, u.name.equals("Mage"), look.unit(u.name), new org.joml.Vector3d(), 0f);
            b.person = b.player ? null : look.heroes.pick(u.name, 7);
            party.add(b);
        }
        for (Unit u : f.foes) foes.add(new BattleUnit(u, false, look.unit(u.name), new org.joml.Vector3d(), 0f));
        return new Fought(f, party, foes);
    }

    Map<String, UICommandBuilder> all() {
        Map<String, UICommandBuilder> out = new LinkedHashMap<>();
        out.put("tricks", tricks());
        out.put("mate", mate());
        for (Foes.Creature c : k.foes().creatures()) out.put("card_" + c.name().toLowerCase(java.util.Locale.ROOT).replace(' ', '_'), card(c.name()));
        return out;
    }

    private UICommandBuilder start(Fought f, int[] wounds, String[] tricks) {
        UICommandBuilder cmd = new UICommandBuilder();
        for (String s : BattleHud.FILES) cmd.append(BattleHud.DIR + s);
        for (int i = 0; i < f.party.size(); i++) {
            BattleUnit u = f.party.get(i);
            Unit r = u.unit;
            r.hp = Math.max(4, r.maxHp - wounds[i] - 9 * i);
            if (wounds[i] > 0) u.marks.add("wound " + wounds[i]);
            BattleHud.partyRow(cmd, kit, i, f.party.size(), true, i == 1, u.player, Faces.of(look, kit, u), r.sig != null, look.pics());
            BattleHud.partyLoss(cmd, kit, i, r.hp, r.maxHp);
            BattleHud.partyHp(cmd, kit, i, r.hp, r.maxHp);
            BattleHud.partyWound(cmd, kit, i, u.wound(), r.maxHp);
            BattleHud.partyMana(cmd, kit, i, r.mana, r.maxMana);
            BattleHud.partyCharge(cmd, i, 40);
            BattleHud.partyStatuses(cmd, i, Statuses.of(kit, u));
        }
        List<Marks.Mark> marks = new ArrayList<>();
        BattleUnit star = null;
        for (int i = 0; i < f.foes.size(); i++) {
            BattleUnit u = f.foes.get(i);
            if (i == 1) u.marks.add("burn");
            if (!tricks[i].isEmpty()) u.marks.add(tricks[i]);
            if (star == null && Star.has(deck, u)) star = u;
            marks.add(Marks.of(deck, f.party, u, new double[]{1500 + 190 * i, 620 + 90 * (i % 2), 1640 + 190 * i, 1000}));
        }
        BattleHud.boss(cmd, kit, star == null ? null : Star.of(deck, star, false));
        int[][] at = Marks.settle(kit, marks, Marks.panels(kit, star != null));
        BattleUnit first = f.foes.get(0);
        Marks.Look open = new Marks.Look(first.shown(), first.unit.hp, 1, marks.get(0), null, Statuses.ills(kit, first), tricks[0]);
        Marks.draw(cmd, kit, marks, at, 0, open, Marks.beside(at[0], Marks.size(kit, open), Marks.panels(kit, star != null), null, List.of()));
        BattleHud.cardShown(cmd, true);
        return cmd;
    }

    private UICommandBuilder tricks() {
        Fought f = fought(2, List.of("Goblin Guardian", "Magma Toad", "Firesteel Golem", "Goblin Thief", "Goblin Lobber"));
        UICommandBuilder cmd = start(f, new int[]{0, 22, 14, 3}, new String[]{"Door: 3 hits", "Pulled: you", "Heat 2 of 3", "Gone in 2 turns", ""});
        BattleHud.card(cmd, kit, deck.foeCard(f.foes.get(0).unit, "Nell"), true);
        return cmd;
    }

    private UICommandBuilder mate() {
        Fought f = fought(1, List.of("Spider", "Fen Stalker", "Root Spirit"));
        UICommandBuilder cmd = start(f, new int[]{0, 22, 14, 3}, new String[]{"Holds: Barnaby", "In your back row", "Spores: 2 turns"});
        BattleUnit u = f.party.get(1);
        u.marks.add("burn");
        u.unit.tied = f.foes.get(0).unit;
        f.foes.get(0).unit.tk.who = u.unit;
        BattleHud.card(cmd, kit, deck.mateCard(u, 0), true);
        return cmd;
    }

    private UICommandBuilder card(String name) {
        int land = 1;
        for (Foes.Room r : k.foes().rooms()) if (r.foes().contains(name)) land = r.land();
        List<String> names = new ArrayList<>(List.of(name));
        for (Foes.Room r : k.foes().rooms()) if (names.size() == 1 && r.foes().contains(name)) for (String x : r.foes()) if (names.size() < 5 && !x.equals(name)) names.add(x);
        Fought f = fought(land, names);
        String[] tricks = new String[f.foes.size()];
        for (int i = 0; i < tricks.length; i++) {
            String w = dev.fragment.rpg.rules.foes.Tricks.word(f.foes.get(i).unit);
            tricks[i] = w == null ? "" : w;
        }
        UICommandBuilder cmd = start(f, new int[]{0, 0, 0, 0}, tricks);
        BattleUnit e = f.foes.stream().filter(x -> x.unit.name.equals(name)).findFirst().orElseThrow();
        BattleHud.card(cmd, kit, deck.foeCard(e.unit, "Barnaby"), true);
        return cmd;
    }
}
