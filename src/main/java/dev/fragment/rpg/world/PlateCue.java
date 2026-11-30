package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.stage.Cue;

/**
 * PLATE cues. Until check 4 decides between them, a unit's plate is its nameplate's one line of text (name, health, the
 * move it has shown, what is on it); a party member's is also its row of the party panel, where the lost part of the
 * health bar drains in five steps.
 */
final class PlateCue {
    private PlateCue() { }

    static void play(Battle b, Cue c, long now) {
        BattleUnit u = b.of(c.unit);
        if (u == null) return;
        switch (c.what) {
            case "show" -> u.plateShown = true;
            case "hide" -> u.plateShown = false;
            case "hp" -> u.shownHp = (int) Math.round(c.to);
            case "shield" -> u.shownShield = c.to;
            case "intent" -> u.intent = c.text;
            case "intent-fire" -> u.intent = "! " + c.text;
            case "keyword-on", "keyword-again" -> u.marks.add(c.text);
            case "keyword-off" -> u.marks.remove(c.text);
            case "drain" -> {
                drain(b, u, now, Math.max(1, c.lasts));
                return;
            }
            default -> { }
        }
        refresh(b, u);
    }

    static void refresh(Battle b, BattleUnit u) {
        int row = b.partyIndex(u);
        if (row >= 0 && b.hud != null) {
            UICommandBuilder cmd = new UICommandBuilder();
            String text = u.shownHp + "/" + u.unit.maxHp;
            if (!u.marks.isEmpty()) text += " " + String.join(" ", u.marks);
            BattleHud.partyText(cmd, row, text);
            BattleHud.fill(cmd, row, "Hp", u.shownHp, u.unit.maxHp, 10);
            b.hud.send(cmd);
        }
        if (u.player || !u.live()) return;
        try {
            Nameplate plate = b.store().ensureAndGetComponent(u.ref, Nameplate.getComponentType());
            plate.setText(u.plate());
        } catch (RuntimeException e) {
            Quiet.once("a nameplate", e);
        }
    }

    /** The white, lost part of a party member's health bar shrinks to what is left, in five steps. */
    private static void drain(Battle b, BattleUnit u, long now, int ms) {
        int row = b.partyIndex(u);
        if (row < 0 || b.hud == null) return;
        int steps = 5;
        double from = u.lossShown, to = u.shownHp;
        u.lossShown = to;
        b.runners.add(new Runner() {
            int done;

            @Override
            public boolean run(long t) {
                int want = (int) Math.min(steps, 1 + (t - now) * steps / ms);
                if (want <= done) return true;
                done = want;
                UICommandBuilder cmd = new UICommandBuilder();
                BattleHud.fill(cmd, row, "HpLoss", from + (to - from) * done / steps, u.unit.maxHp, 10);
                b.hud.send(cmd);
                return done < steps;
            }
        });
    }
}
