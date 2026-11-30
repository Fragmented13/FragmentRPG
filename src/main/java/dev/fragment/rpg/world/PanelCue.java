package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Cue;

import java.util.List;

/**
 * PANEL cues: the turn strip, the corner panel, the banner across the top, the party panel's mana and Signature bars
 * and the skill bar. A bar fills, and the skill bar slides, in five steps 45 ms apart (the Motion tab's Interface:
 * a panel the server moves changes in steps).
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
            case "skill-name", "title" -> {
                String text = c.what.equals("title") ? c.text.toUpperCase(java.util.Locale.ROOT) : c.text;
                banner(b, text, now, Math.max(600, c.lasts - 300));
            }
            case "strip" -> {
                UICommandBuilder cmd = new UICommandBuilder();
                if (c.text != null && c.text.startsWith("round")) {
                    List<Unit> order = b.orders.getOrDefault((int) Math.round(c.to), b.fight.order());
                    b.roundOrder = order;
                    b.stripAt = -1;
                    for (int i = 0; i < BattleHud.STRIP_CELLS; i++) {
                        Unit x = i < order.size() ? order.get(i) : null;
                        BattleHud.stripCell(cmd, i, x == null ? null : x.name, x != null && x.side == Unit.ENEMIES, false);
                    }
                    BattleHud.turn(cmd, "Round " + Math.round(c.to));
                } else if (b.stripAt >= 0 && b.stripAt < BattleHud.STRIP_CELLS) {
                    cmd.set("#RpgS" + b.stripAt + "On.Visible", false);
                }
                b.hud.send(cmd);
            }
            case "corner" -> {
                if (u == null) return;
                UICommandBuilder cmd = new UICommandBuilder();
                int i = b.roundOrder.indexOf(u.unit);
                if (b.stripAt >= 0 && b.stripAt < BattleHud.STRIP_CELLS) cmd.set("#RpgS" + b.stripAt + "On.Visible", false);
                b.stripAt = i;
                if (i >= 0 && i < BattleHud.STRIP_CELLS) cmd.set("#RpgS" + i + "On.Visible", true);
                BattleHud.turn(cmd, u.player ? "Your turn: " + u.unit.name : u.unit.side == Unit.PARTY ? u.unit.name + "'s turn (yours to command)" : u.unit.name + "'s turn");
                for (int r = 0; r < b.party.size(); r++) BattleHud.partyOn(cmd, r, b.party.get(r) == u);
                b.hud.send(cmd);
            }
            case "mana" -> bar(b, u, "Mp", c.from, c.to, u == null ? 1 : u.unit.maxMana, 6, now, Math.max(1, c.lasts));
            case "signature" -> bar(b, u, "Sig", c.from, c.to, 100, 5, now, Math.max(1, c.lasts));
            case "potions" -> {
                UICommandBuilder cmd = new UICommandBuilder();
                BattleHud.potions(cmd, b.supplies.potions);
                b.hud.send(cmd);
            }
            case "result" -> banner(b, "won".equals(c.text) ? "Victory" : "Defeat", now, 2400);
            default -> Quiet.note("a panel cue with no panel: " + c.what);
        }
    }

    static void banner(Battle b, String text, long now, long ms) {
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.banner(cmd, text);
        b.hud.send(cmd);
        long until = now + ms;
        b.bannerUntil = until;
        b.runners.add(t -> {
            if (t < until) return true;
            if (b.bannerUntil == until) {
                UICommandBuilder off = new UICommandBuilder();
                BattleHud.banner(off, null);
                b.hud.send(off);
            }
            return false;
        });
    }

    /** A party member's bar from one value to another in five steps. */
    private static void bar(Battle b, BattleUnit u, String which, double from, double to, double max, int height, long now, int ms) {
        int row = u == null ? -1 : b.partyIndex(u);
        if (row < 0 || Double.isNaN(to)) return;
        double start = Double.isNaN(from) ? to : from;
        b.runners.add(new Runner() {
            int done;

            @Override
            public boolean run(long t) {
                int want = (int) Math.min(STEPS, 1 + (t - now) * STEPS / ms);
                if (want <= done) return true;
                done = want;
                UICommandBuilder cmd = new UICommandBuilder();
                BattleHud.fill(cmd, row, which, start + (to - start) * done / STEPS, max, height);
                b.hud.send(cmd);
                return done < STEPS;
            }
        });
    }

    /** The skill bar slides from one Bottom to another in five steps; shown before it comes, hidden once it has gone. */
    private static void slide(Battle b, long now, int ms, int from, int to, boolean in) {
        long id = ++b.barMove;
        if (in) {
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.barAt(cmd, from);
            BattleHud.barShown(cmd, true);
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
                if (!in && done == STEPS) BattleHud.barShown(cmd, false);
                b.hud.send(cmd);
                return done < STEPS;
            }
        });
    }
}
