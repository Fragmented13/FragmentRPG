package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Cue;

/**
 * PANEL cues: the turn rail (the round's order, who acts, who has acted), the ribbon across the top, the party plates'
 * mana and Signature bars and the skill bar with its card. A bar fills, and the skill bar slides, in five steps 45 ms
 * apart (the Motion tab's Interface: a panel the server moves changes in steps).
 */
final class PanelCue {
    private PanelCue() { }

    static final int STEPS = 5;

    static void play(Battle b, Cue c, long now) {
        if (b.hud == null) return;
        BattleUnit u = b.of(c.unit);
        switch (c.what) {
            case "skillbar-up" -> {
                if (u == null) return;
                Input.showBar(b, u);
                slide(b, now, Math.max(1, c.lasts), BattleHud.BAR_OUT, BattleHud.BAR_IN, true);
            }
            case "skillbar-away" -> slide(b, now, Math.max(1, c.lasts), BattleHud.BAR_IN, BattleHud.BAR_OUT, false);
            case "skill-name", "title" -> ribbon(b, b.look.shown(c.unit == null ? null : c.unit.name, c.text), now, Math.max(600, c.lasts - 300));
            // the die lands: the move's name and its dice on the ribbon (a basic look: the d20 board's die in the ribbon
            // waits for the art pass)
            case "roll" -> ribbon(b, b.look.shown(c.unit == null ? null : c.unit.name, c.text), c.word, now, Math.max(600, c.lasts - 300));
            case "strip" -> {
                UICommandBuilder cmd = new UICommandBuilder();
                if (c.text != null && c.text.startsWith("round")) {
                    int n = (int) Math.round(c.to);
                    b.roundOrder = b.orders.getOrDefault(n, b.fight.order(false));
                    b.roundNo = n;
                    b.done.clear();
                    b.acting = null;
                } else if (b.acting != null) {
                    // "next": the acting unit's action has settled. Its pennant stays large until the next unit's turn
                    // begins (a row with no large pennant for a moment would only flicker); it counts as done from now.
                    b.done.add(b.acting);
                }
                b.aimed = null;
                b.drawRail(cmd);
                b.drawActing(cmd);
                b.drawFoes(cmd);
                b.hud.send(cmd);
            }
            case "corner" -> {
                if (u == null) return;
                b.acting = u.unit;
                b.aimed = null;
                UICommandBuilder cmd = new UICommandBuilder();
                b.drawRail(cmd);
                b.drawActing(cmd);
                b.drawFoes(cmd);
                b.hud.send(cmd);
            }
            case "mana" -> bar(b, u, false, c.from, c.to, now, Math.max(1, c.lasts));
            case "signature" -> bar(b, u, true, c.from, c.to, now, Math.max(1, c.lasts));
            case "potions" -> {
                UICommandBuilder cmd = new UICommandBuilder();
                BattleHud.cellCost(cmd, b.kit, Input.POTION, "x" + b.supplies.potions, BattleHud.INK);
                b.hud.send(cmd);
            }
            case "result" -> {
                // the fight is over: no turn is named under Victory or Defeat (fault 5: "Your turn: Mage" stayed there)
                b.acting = null;
                b.aimed = null;
                UICommandBuilder cmd = new UICommandBuilder();
                b.drawRail(cmd);
                b.drawActing(cmd);
                b.drawFoes(cmd);
                b.hud.send(cmd);
                String[] lost = b.foot == null ? new String[]{"Defeat", null} : b.foot.lost();
                if ("won".equals(c.text)) ribbon(b, "Victory", now, 2400);
                else ribbon(b, lost[0], lost[1], now, 2400);
            }
            default -> Quiet.note("a panel cue with no panel: " + c.what);
        }
    }

    /** A move's name on the ribbon for ms, then away (unless a newer one took its place). */
    static void ribbon(Battle b, String text, long now, long ms) {
        ribbon(b, text, null, now, ms);
    }

    /** The ribbon with a move's name and its die (BattleHud.ribbon), for ms. */
    static void ribbon(Battle b, String text, String die, long now, long ms) {
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.ribbon(cmd, b.kit, text, die);
        b.hud.send(cmd);
        long until = now + ms;
        b.bannerUntil = until;
        b.runners.add(t -> {
            if (t < until) return true;
            if (b.bannerUntil == until) {
                UICommandBuilder off = new UICommandBuilder();
                BattleHud.ribbon(off, b.kit, null);
                b.hud.send(off);
            }
            return false;
        });
    }

    /** A party member's mana or Signature charge from one value to another in five steps. */
    private static void bar(Battle b, BattleUnit u, boolean charge, double from, double to, long now, int ms) {
        int row = u == null ? -1 : b.partyIndex(u);
        if (row < 0 || Double.isNaN(to)) return;
        if (charge && u.unit.sig == null) return;
        double start = Double.isNaN(from) ? to : from;
        double max = u.unit.maxMana;
        b.runners.add(new Runner() {
            int done;

            @Override
            public boolean run(long t) {
                int want = (int) Math.min(STEPS, 1 + (t - now) * STEPS / ms);
                if (want <= done) return true;
                done = want;
                UICommandBuilder cmd = new UICommandBuilder();
                double v = start + (to - start) * done / STEPS;
                if (charge) BattleHud.partyCharge(cmd, b.kit, row, v);
                else BattleHud.partyMana(cmd, b.kit, row, v, max);
                b.hud.send(cmd);
                return done < STEPS;
            }
        });
    }

    /** The bar comes up for a member that chooses again without a turn of its own starting (an Onrush's second action, a flip). */
    static void barUp(Battle b, BattleUnit m, long now) {
        Input.showBar(b, m);
        slide(b, now, b.actions.steps * b.actions.stepMs, BattleHud.BAR_OUT, BattleHud.BAR_IN, true);
    }

    /** The bar slides in (or out) with its card, as a turn's bar does: the road's question comes and goes so (step 4). */
    static void slideBar(Battle b, long now, boolean in) {
        slide(b, now, b.actions.steps * b.actions.stepMs, in ? BattleHud.BAR_OUT : BattleHud.BAR_IN, in ? BattleHud.BAR_IN : BattleHud.BAR_OUT, in);
    }

    /** The skill bar slides from one Bottom to another in five steps; shown before it comes, hidden once it has gone. Its card comes and goes with it. */
    private static void slide(Battle b, long now, int ms, int from, int to, boolean in) {
        long id = ++b.barMove;
        b.barUp = in;
        if (in) {
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.barAt(cmd, from);
            BattleHud.barShown(cmd, true);
            BattleHud.cardShown(cmd, true);
            b.hud.send(cmd);
        }
        b.runners.add(new Runner() {
            int done;

            @Override
            public boolean run(long t) {
                if (b.barMove != id) return false;          // a newer slide took over
                int want = (int) Math.min(STEPS, 1 + (t - now) * STEPS / ms);
                if (want <= done) return true;
                done = want;
                UICommandBuilder cmd = new UICommandBuilder();
                BattleHud.barAt(cmd, from + (to - from) * done / STEPS);
                if (!in && done == 1) BattleHud.cardShown(cmd, false);
                if (!in && done == STEPS) BattleHud.barShown(cmd, false);
                b.hud.send(cmd);
                return done < STEPS;
            }
        });
    }
}
