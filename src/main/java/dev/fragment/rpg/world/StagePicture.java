package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;

import java.util.ArrayList;
import java.util.List;

/**
 * The stage's interface (/rpg stage): the hero's turn as a fight would show it for the units that stand there, so that
 * a formation is seen among the fight's panels: the order, the party's plates, the enemies' plates with the first one
 * aimed at, the bar with its second cell raised, and its card. Its numbers are stand-ins: no rules run behind the
 * stage. Only the interface's own blocks are used (BattleHud), each seen to work in the game; UiMarkupTest holds every
 * command it sends to the markup and the kit.
 */
final class StagePicture {
    private StagePicture() { }

    /** Nine cells as a Mage's turn at level 3 would show them (check 8's bar and check 19's). */
    static final BattleHud.Cell[] CELLS = {
            new BattleHud.Cell("Skill_Strike", true, null, null, "Strike", null, -1),
            new BattleHud.Cell("Skill_Fireball", true, "10", BattleHud.BLUE, "Fireball", null, -1),
            new BattleHud.Cell("Skill_FrostBolt", false, "10", BattleHud.BLUE, "Frost Bolt", "4 more", -1),
            new BattleHud.Cell("Skill_Explosion", false, null, null, "Explosion", "Lv 5", -1),
            new BattleHud.Cell("Skill_LavaWave", false, null, null, "Lava Wave", "Lv 7", -1),
            new BattleHud.Cell("Skill_DrawDeep", true, "x2", BattleHud.SIG, "Draw Deep", null, -1),
            new BattleHud.Cell("Skill_Guard", true, "+7", BattleHud.BLUE, "Guard", null, -1),
            new BattleHud.Cell("Skill_Inferno", false, null, null, "Inferno", null, 45),
            new BattleHud.Cell("Skill_Potion", true, "x2", BattleHud.INK, "Potion", null, -1)};

    /** A unit's picture as a fight chooses it (Battle.face): a class's mark, a creature's own picture where the look has it, or its plain mark. */
    static BattleHud.Face face(Look look, Kit kit, String name, boolean isClass) {
        if (isClass) {
            String f = look.classFace(name);
            return BattleHud.Face.piece(kit.has(f) ? f : "Face_Mage");
        }
        Look.UnitLook l = look.unit(name);
        if (look.portraits() && l != null && l.role() != null) return BattleHud.Face.asset("Icons/ModelsGenerated/" + l.role() + ".png", look.head(l.role()));
        String m = look.mark(name);
        return BattleHud.Face.piece(kit.has(m) ? m : "Mark_Skull");
    }

    /**
     * The commands of the picture. names: the party in the order it was named, then the enemies; classes: for each
     * party member, whether it is a class (a hero) and not a creature; hero: which party member the player stands as.
     */
    static void turn(UICommandBuilder cmd, Kit kit, Look look, List<String> names, List<Boolean> classes, int hero) {
        int party = classes.size();
        // the order: the hero, then one of theirs and one of ours in turn, as a rolled order might fall
        List<BattleHud.Pennant> order = new ArrayList<>();
        order.add(new BattleHud.Pennant(face(look, kit, names.get(hero), true), false, false));
        List<Integer> ours = new ArrayList<>(), theirs = new ArrayList<>();
        for (int i = 0; i < party; i++) if (i != hero) ours.add(i);
        for (int i = party; i < names.size(); i++) theirs.add(i);
        for (int k = 0; k < Math.max(ours.size(), theirs.size()); k++) {
            if (k < theirs.size()) order.add(new BattleHud.Pennant(face(look, kit, names.get(theirs.get(k)), false), true, false));
            if (k < ours.size()) order.add(new BattleHud.Pennant(face(look, kit, names.get(ours.get(k)), classes.get(ours.get(k))), false, false));
        }
        if (order.size() > BattleHud.PENNANTS) order = new ArrayList<>(order.subList(0, BattleHud.PENNANTS));
        BattleHud.rail(cmd, kit, 1, order, 0, names.get(hero) + "'s turn", look.pics());
        for (int i = 0; i < BattleHud.PARTY_ROWS; i++) {
            if (i >= party) {
                BattleHud.partyRow(cmd, kit, i, party, false, false, null, null, null, false, look.pics());
                continue;
            }
            boolean isHero = i == hero;
            BattleHud.partyRow(cmd, kit, i, party, true, isHero, names.get(i), classes.get(i) ? "Hero" : "Ally", face(look, kit, names.get(i), classes.get(i)), classes.get(i), look.pics());
            BattleHud.partyLoss(cmd, kit, i, 0, 60);
            BattleHud.partyHp(cmd, kit, i, 60 - 7 * i, 60);
            BattleHud.partyMana(cmd, kit, i, isHero ? 52 : 20, isHero ? 64 : 20);
            BattleHud.partyCharge(cmd, i, 20 + 20 * i);
            BattleHud.partyStatuses(cmd, i, List.of());
        }
        List<BattleHud.Foe> foes = new ArrayList<>();
        for (int i = party; i < names.size() && foes.size() < BattleHud.FOES; i++) {
            boolean first = i == party;
            foes.add(new BattleHud.Foe(names.get(i), first ? 31 : 48, 48, 0, first, List.of(), first ? 1 : 0, true));
        }
        BattleHud.foes(cmd, kit, foes);
        BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, CELLS[i], i == 1);
        BattleHud.card(cmd, kit, new BattleHud.Card("Skill_Fireball", "Fireball", "Throws a ball of fire at one enemy for 21 damage. It burns for 6 more each turn, for 2 turns.",
                BattleHud.BURN, List.of(new BattleHud.Fact("Drop", "10 mana", BattleHud.BLUE), Deck.reach("One"), new BattleHud.Fact("El_Fire", "Fire", BattleHud.BURN)), "Good against " + names.get(party), null, List.of(),
                "Click an enemy", false, "Stand-in numbers"), false);
        BattleHud.cardShown(cmd, true);
        BattleHud.ribbon(cmd, kit, null, null, null);
    }
}
