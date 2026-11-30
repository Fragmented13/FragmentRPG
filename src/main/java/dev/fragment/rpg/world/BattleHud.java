package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.entity.entities.player.hud.CustomUIHud;
import com.hypixel.hytale.server.core.ui.Anchor;
import com.hypixel.hytale.server.core.ui.Value;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;

/**
 * The battle's panels (prompt P2, point 5): flat-colour boxes with no textures, from the markup tools/hud_ui.py writes
 * (Hud/FragmentRPG/*.ui). Every change is sent as it happens; a panel that moves or fills does it in steps the caller
 * sends 45 ms apart (the server's panels change in steps, not smoothly: Motion tab, Interface). The ids here must match
 * the markup's (UiMarkupTest).
 */
final class BattleHud extends CustomUIHud {
    static final String KEY = "FragmentRPG:Battle";
    static final String DIR = "Hud/FragmentRPG/";
    static final String[] FILES = {"Strip.ui", "Turn.ui", "Banner.ui", "Party.ui", "Bar.ui"};
    static final int STRIP_CELLS = 8, PARTY_ROWS = 4, KEYS = 9;
    /** A bar's full width in the markup (the party panel's 300 less 8 on each side). */
    static final int TRACK = 284;
    /** Where the skill bar rests (its Bottom), and where it waits off the screen. */
    static final int BAR_IN = 12, BAR_OUT = -160;
    static final int BAR_LEFT = 12 + 300 + 14, BAR_W = KEYS * 74, BAR_H = 66 + 6 + 70;

    BattleHud(PlayerRef player) {
        super(player, KEY);
    }

    @Override
    protected void build(UICommandBuilder cmd) {
        for (String f : FILES) cmd.append(DIR + f);
    }

    void send(UICommandBuilder cmd) {
        try {
            update(false, cmd);
        } catch (RuntimeException e) {
            Quiet.once("sending the battle panels", e);
        }
    }

    // ---- what each panel says (each returns the builder so a caller can send several changes as one)

    static UICommandBuilder stripCell(UICommandBuilder cmd, int i, String name, boolean foe, boolean on) {
        if (i >= STRIP_CELLS) return cmd;
        cmd.set("#RpgS" + i + ".Visible", name != null);
        if (name == null) return cmd;
        cmd.set("#RpgS" + i + "Name.Text", name);
        cmd.set("#RpgS" + i + "Foe.Visible", foe);
        cmd.set("#RpgS" + i + "On.Visible", on);
        return cmd;
    }

    static UICommandBuilder turn(UICommandBuilder cmd, String text) {
        cmd.set("#RpgTurnName.Text", text);
        return cmd;
    }

    static UICommandBuilder banner(UICommandBuilder cmd, String text) {
        cmd.set("#RpgBanner.Visible", text != null);
        if (text != null) cmd.set("#RpgBannerText.Text", text);
        return cmd;
    }

    static UICommandBuilder partyRow(UICommandBuilder cmd, int i, String name, boolean shown) {
        if (i >= PARTY_ROWS) return cmd;
        cmd.set("#RpgP" + i + ".Visible", shown);
        if (shown) cmd.set("#RpgP" + i + "Name.Text", name);
        return cmd;
    }

    static UICommandBuilder partyOn(UICommandBuilder cmd, int i, boolean on) {
        if (i < PARTY_ROWS) cmd.set("#RpgP" + i + "On.Visible", on);
        return cmd;
    }

    static UICommandBuilder partyText(UICommandBuilder cmd, int i, String text) {
        if (i < PARTY_ROWS) cmd.set("#RpgP" + i + "Text.Text", text);
        return cmd;
    }

    static UICommandBuilder partyPop(UICommandBuilder cmd, int i, String text) {
        if (i < PARTY_ROWS) cmd.set("#RpgP" + i + "Pop.Text", text == null ? "" : text);
        return cmd;
    }

    /** One of a member's bars (Hp, HpLoss, Mp, Sig) at value of max. */
    static UICommandBuilder fill(UICommandBuilder cmd, int i, String bar, double value, double max, int height) {
        if (i >= PARTY_ROWS) return cmd;
        int w = max <= 0 ? 0 : (int) Math.round(TRACK * Math.max(0, Math.min(1, value / max)));
        Anchor a = new Anchor();
        a.setLeft(Value.of(0));
        a.setTop(Value.of(0));
        a.setWidth(Value.of(w));
        a.setHeight(Value.of(height));
        cmd.setObject("#RpgP" + i + bar + ".Anchor", a);
        return cmd;
    }

    static UICommandBuilder barAt(UICommandBuilder cmd, int bottom) {
        Anchor a = new Anchor();
        a.setLeft(Value.of(BAR_LEFT));
        a.setBottom(Value.of(bottom));
        a.setWidth(Value.of(BAR_W));
        a.setHeight(Value.of(BAR_H));
        cmd.setObject("#RpgBar.Anchor", a);
        return cmd;
    }

    static UICommandBuilder barShown(UICommandBuilder cmd, boolean shown) {
        cmd.set("#RpgBar.Visible", shown);
        return cmd;
    }

    static UICommandBuilder key(UICommandBuilder cmd, int i, String name, String cost, boolean usable, boolean selected) {
        if (i >= KEYS) return cmd;
        cmd.set("#RpgK" + i + "Key.Text", Integer.toString(i + 1));
        cmd.set("#RpgK" + i + "Name.Text", name == null ? "" : name);
        cmd.set("#RpgK" + i + "Cost.Text", cost == null ? "" : cost);
        cmd.set("#RpgK" + i + "Off.Visible", name == null || !usable);
        cmd.set("#RpgK" + i + "Sel.Visible", selected);
        return cmd;
    }

    static UICommandBuilder card(UICommandBuilder cmd, String name, String text, String note) {
        cmd.set("#RpgCardName.Text", name == null ? "" : name);
        cmd.set("#RpgCardText.Text", text == null ? "" : text);
        cmd.set("#RpgCardNote.Text", note == null ? "" : note);
        return cmd;
    }

    static UICommandBuilder potions(UICommandBuilder cmd, int n) {
        cmd.set("#RpgPotions.Text", n == 1 ? "1 potion" : n + " potions");
        return cmd;
    }
}
