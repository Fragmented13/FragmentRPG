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
            new BattleHud.Cell("Skill_Strike", true, "FREE", BattleHud.INK, "Strike", false, -1),
            new BattleHud.Cell("Skill_Fireball", true, "12", BattleHud.BLUE, "Fireball", false, -1),
            new BattleHud.Cell("Skill_FrostBolt", false, "10", BattleHud.BLUE, "Frost Bolt", true, -1),
            new BattleHud.Cell("Skill_Lock", false, null, null, "Lv 5", false, -1),
            new BattleHud.Cell("Skill_Lock", false, null, null, "Lv 7", false, -1),
            new BattleHud.Cell("Skill_Lock", false, null, null, "Lv 9", false, -1),
            new BattleHud.Cell("Skill_Guard", true, "+7", BattleHud.BLUE, "Guard", false, -1),
            new BattleHud.Cell("Skill_Inferno", false, "30%", BattleHud.SIG, "Inferno", true, 30),
            new BattleHud.Cell("Skill_Potion", true, "x2", BattleHud.INK, "Potion", false, -1)};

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
        BattleHud.rail(cmd, kit, 1, order, 0, "YOUR TURN", look.pics());
        for (int i = 0; i < BattleHud.PARTY_ROWS; i++) {
            if (i >= party) {
                BattleHud.partyRow(cmd, kit, i, party, false, false, null, null, 0, null, false, look.pics());
                continue;
            }
            boolean isHero = i == hero;
            BattleHud.partyRow(cmd, kit, i, party, true, isHero, names.get(i), classes.get(i) ? "Hero" : "Ally", 3, face(look, kit, names.get(i), classes.get(i)), isHero, look.pics());
            BattleHud.partyLoss(cmd, kit, i, 0, 60);
            BattleHud.partyHp(cmd, kit, i, 60 - 7 * i, 60);
            BattleHud.partyMana(cmd, kit, i, isHero ? 52 : 20, isHero ? 64 : 20);
            if (isHero) BattleHud.partyCharge(cmd, kit, i, 30);
            BattleHud.partyTag(cmd, kit, i, null);
        }
        List<BattleHud.Foe> foes = new ArrayList<>();
        String heroMark = look.classFace(names.get(hero));
        for (int i = party; i < names.size() && foes.size() < BattleHud.FOES; i++) {
            boolean first = i == party;
            foes.add(new BattleHud.Foe(names.get(i), 3, first ? 31 : 48, 48, 0, first, first ? "Skill_Strike" : null, first && kit.has(heroMark) ? heroMark : null, null, true));
        }
        BattleHud.foes(cmd, kit, foes);
        BattleHud.barAt(cmd, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, CELLS[i], i == 1);
        List<BattleHud.Line> lines = new ArrayList<>();
        lines.add(new BattleHud.Line("Damage", "1.6 x Magic", "#ff9646"));
        lines.add(new BattleHud.Line("Cost", "12 mana", BattleHud.BLUE));
        lines.add(new BattleHud.Line("Target", "One enemy", null));
        lines.add(new BattleHud.Line("Burn", "A stand-in line", "#ff9646"));
        BattleHud.card(cmd, kit, new BattleHud.Card("Skill_Fireball", "Fireball", "Skill  \u00b7  Fire", lines, "Click an enemy", "The stage: stand-in numbers"));
        BattleHud.cardShown(cmd, true);
        BattleHud.ribbon(cmd, kit, null);
    }
}
