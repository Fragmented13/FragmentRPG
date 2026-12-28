package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.stage.Cue;

/**
 * PLATE cues. A party member's plate is its row at the bottom left; a boss's stands at the upper right. Every other enemy has none (Dec 25): when its health changes while the
 * moves play, a thin line shows over its head for a moment, draining (Battle.struck); while we choose, its mark has that line. The lost part of a health bar drains in five
 * steps. No name hangs over a body.
 */
final class PlateCue {
    private PlateCue() { }

    static void play(Battle b, Cue c, long now) {
        BattleUnit u = b.of(c.unit);
        if (u == null) return;
        switch (c.what) {
            case "show" -> u.plateShown = true;
            case "hide" -> {
                u.plateShown = false;
                if (u.shownHp <= 0) u.fallen = true;
            }
            case "hp" -> u.shownHp = (int) Math.round(c.to);
            case "shield" -> u.shownShield = c.to;
            case "intent" -> {                      // "Bite > Mage": the move, and whom it is aimed at if it has one target
                String t = c.text == null ? "" : c.text;
                int cut = t.indexOf(" > ");
                u.intent = cut < 0 ? t : t.substring(0, cut);          // the rules' name; what is shown is look.shown's
                u.intentAt = cut < 0 ? null : t.substring(cut + 3);
                if (u.intent.isEmpty()) u.intent = null;
                u.firing = false;
            }
            case "intent-fire" -> u.firing = true;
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
        if (b.hud != null) {
            UICommandBuilder cmd = new UICommandBuilder();
            int row = b.partyIndex(u);
            if (row >= 0) {
                BattleHud.partyHp(cmd, b.kit, row, u.shownHp, u.unit.maxHp);
                if (b.k.WOUNDS != 0) BattleHud.partyWound(cmd, b.kit, row, u.wound(), u.unit.maxHp);
                BattleHud.partyStatuses(cmd, row, Statuses.of(b.kit, u));
            } else {
                b.drawFoes(cmd);
            }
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

    /** The pale, lost part of a health bar shrinks to what is left, in five steps. */
    private static void drain(Battle b, BattleUnit u, long now, int ms) {
        if (b.hud == null) return;
        int row = b.partyIndex(u);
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
                u.lossNow = from + (to - from) * done / steps;
                UICommandBuilder cmd = new UICommandBuilder();
                if (row >= 0) BattleHud.partyLoss(cmd, b.kit, row, u.lossNow, u.unit.maxHp);
                else {
                    b.drawFoes(cmd);
                    b.struck(cmd, u, t);
                }
                b.hud.send(cmd);
                return done < steps;
            }
        });
    }
}
