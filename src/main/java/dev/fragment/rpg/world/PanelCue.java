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
            case "skill-name", "title" -> move(b, c, null, now);
            // the die lands: the move's name and its dice on the ribbon
            case "roll" -> move(b, c, c.word, now);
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
                String[] end = "won".equals(c.text) ? new String[]{"Victory", null} : b.foot == null ? new String[]{"Defeat", null} : b.foot.lost();
                great(b, end[0], end[1], now);
            }
            default -> Quiet.note("a panel cue with no panel: " + c.what);
        }
    }

    /** The move a cue names, on the ribbon with its picture, and its die: an evolved spell by its form's name and picture. */
    private static void move(Battle b, Cue c, String die, long now) {
        String said = b.look.shown(c.unit == null ? null : c.unit.name, c.text), piece = null;
        dev.fragment.rpg.rules.Skill s = c.unit == null ? null : named(c.unit, c.text);
        if (s != null) {
            piece = b.deck.now("Mini_", c.unit, s);
            said = b.deck.title(c.unit, s);
        } else if (c.text != null && b.look.moveKey(c.unit == null ? null : c.unit.def.name, said) != null) {
            piece = b.deck.miniPiece(c.unit, said);
        }
        long ms = Math.max(600, c.lasts - 300);
        dev.fragment.rpg.stage.Throw t = !b.look.dice() ? null : c.thrown != null ? c.thrown : b.dice.soon(c);
        if (t == null) {
            b.dice.away();
            ribbon(b, piece, said, die, now, ms);
            return;
        }
        if (b.dice.up(t)) {                         // it is in the air already, and comes down now: the belt stands as long as the move does
            stands(b, now, ms);
            return;
        }
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.ribbon(cmd, b.kit, piece, said, null, t, s != null && c.unit.sig == s);
        Throws.air(cmd, b.kit, Throws.RIBBON, t);
        Throws.fall(cmd, b.kit, Throws.RIBBON, t, 0);
        b.hud.send(cmd);
        b.dice.fly(t, now, c.thrown != null ? 0 : b.dice.until(c, t));
        stands(b, now, ms);
    }

    /** How a fight ended, as a great moment ({@link Moment}); on the ribbon where the kit has no crest for it. */
    private static void great(Battle b, String said, String line, long now) {
        Moment.Show s = Moment.of(b.kit, said, line == null ? null : Character.toUpperCase(line.charAt(0)) + line.substring(1));
        if (s == null) {
            ribbon(b, null, said, line, now, 2400);
            return;
        }
        UICommandBuilder cmd = new UICommandBuilder();
        b.dice.away();
        BattleHud.ribbon(cmd, b.kit, null, null, null);
        b.hud.send(cmd);
        long until = now + Moment.LONG;
        b.bannerUntil = until;
        b.crest = s;
        b.crestAt = now;
        b.runners.add(Moment.play(b.kit, s, now, Moment.LONG, b.options.reduced, b.hud::send, () -> b.bannerUntil == until));
    }

    /** What the ribbon shows now stands for ms, then goes (unless a newer one took its place). */
    private static void stands(Battle b, long now, long ms) {
        long until = now + ms;
        b.bannerUntil = until;
        b.runners.add(t -> {
            if (t < until) return true;
            if (b.bannerUntil == until) {
                UICommandBuilder off = new UICommandBuilder();
                b.dice.away();
                BattleHud.ribbon(off, b.kit, null, null, null);
                b.hud.send(off);
            }
            return false;
        });
    }

    /** A unit's own move by the name a cue has for it; null for what is none of its moves (a power, a reaction, a title). */
    static dev.fragment.rpg.rules.Skill named(Unit u, String name) {
        for (dev.fragment.rpg.rules.Skill s : u.kit) if (s.name.equals(name)) return s;
        return u.sig != null && u.sig.name.equals(name) ? u.sig : null;
    }

    /** The ribbon with a picture (or null), a name and a second line (or null: BattleHud.ribbon), for ms, then away (unless a newer one took its place). */
    static void ribbon(Battle b, String piece, String said, String die, long now, long ms) {
        UICommandBuilder cmd = new UICommandBuilder();
        b.dice.away();
        BattleHud.ribbon(cmd, b.kit, piece, said, die);
        b.hud.send(cmd);
        stands(b, now, ms);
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
                if (charge) BattleHud.partyCharge(cmd, row, v);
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
            BattleHud.barAt(cmd, b.kit, from);
            boolean page = b.state == Battle.State.ROAD && Roadside.page(b.look, b.road) != null;       // the road's question is a page: the bar stays away
            BattleHud.barShown(cmd, !page);
            BattleHud.cardShown(cmd, !page);
            b.hud.send(cmd);
        }
        b.runners.add(new Runner() {
            int done;

            @Override
            public boolean run(long t) {
                if (b.barMove != id) return false;          // a newer slide took over
                int want = (int) Math.min(STEPS, 1 + (t - now) * STEPS / ms);
                if (want <= done) return true;
                boolean first = done == 0;                  // not "step 1": a late tick begins at the second, and the card stayed (his game, Dec 24)
                done = want;
                UICommandBuilder cmd = new UICommandBuilder();
                BattleHud.barAt(cmd, b.kit, from + (to - from) * done / STEPS);
                if (!in && first) {
                    BattleHud.cardShown(cmd, false);
                    if (b.hud.pages) PageView.hide(cmd);
                    if (b.held.has(dev.fragment.rpg.stage.Held.Thing.PANELS)) BattleHud.show(cmd, "#RpgParty", false);        // (a page that goes brings the band's plates back: they stood in the whole picture of a victory won in the middle of a turn, his game, Dec 24)
                }
                if (!in && done == STEPS) BattleHud.barShown(cmd, false);
                b.hud.send(cmd);
                return done < STEPS;
            }
        });
    }
}
