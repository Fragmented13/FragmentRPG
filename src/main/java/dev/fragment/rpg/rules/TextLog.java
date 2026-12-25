package dev.fragment.rpg.rules;

import java.util.List;
import java.util.function.Consumer;

/**
 * A fight as lines of text, in the reference model's own wording, so a Java fight can be held against a model's log.
 * The model has no line for a turn's start, a shown move, a fall or the end, so those events print nothing.
 */
public final class TextLog implements FightLog {
    private final Consumer<String> out;

    public TextLog(Consumer<String> out) {
        this.out = out;
    }

    @Override
    public void starts(Unit member, Opening.Start with) {
        out.accept("  " + member.name + " starts with " + switch (with.what()) {
            case MANA -> String.format(java.util.Locale.ROOT, "%+d%% mana", Math.round(100 * with.share()));
            case EDGE -> "two dice on its first roll";
            default -> "a " + with.what().name().toLowerCase(java.util.Locale.ROOT);
        });
    }

    @Override
    public void begins(List<Unit> order, Met met) {
        StringBuilder b = new StringBuilder("order: ");
        for (int i = 0; i < order.size(); i++) b.append(i == 0 ? "" : ", ").append(order.get(i).name).append(' ').append(order.get(i).order);
        out.accept(b + (met == Met.CAUGHT ? " (an ambush)" : met == Met.AMBUSH ? " (you strike first)" : ""));
    }

    @Override
    public void round(int number) {
        out.accept("round " + number);
    }

    @Override
    public void regenerates(Unit unit) {
        out.accept("  " + unit.name + " regenerates (" + unit.hp + ")");
    }

    @Override
    public void burn(Unit unit, int damage) {
        out.accept("  " + unit.name + " burns (" + unit.hp + " left)");
    }

    @Override
    public void cowers(Unit unit) {
        out.accept("  " + unit.name + " cowers");
    }

    @Override
    public void potion(Unit member) {
        out.accept("  " + member.name + " drinks a potion (" + member.hp + ")");
    }

    @Override
    public void power(Unit member, UnitDef.Power power) {
        switch (power) {
            case GRIT -> out.accept("  " + member.name + ": Grit (" + member.hp + ")");
            case DRAW_DEEP -> out.accept("  " + member.name + ": Draw Deep (" + (long) member.mana + " mana)");
            case ONRUSH -> out.accept("  " + member.name + ": Onrush");
            case DAYBREAK -> { }
        }
    }

    @Override
    public void guard(Unit member) {
        out.accept("  " + member.name + " guards");
    }

    private static String rolls(Roll roll, Roll.Reading r) {
        return roll.diceText() + (r.face != r.kept ? String.format(" %+d", r.face - r.kept) : "") + (roll.readsTurned(r) ? ", reads a " + r.kept : "");
    }

    @Override
    public void miss(Roll roll, Roll.Reading r) {
        out.accept("  " + roll.actor.name + " " + roll.skill.called() + " " + r.target.name + ": rolls " + rolls(roll, r) + ", needs " + r.need() + ": a miss");
    }

    @Override
    public void hit(Roll roll, Roll.Reading r, int damage, double soaked, boolean sidestepped, boolean smitten) {
        hit(roll, r, damage, soaked, sidestepped, smitten, false, 0.0);
    }

    @Override
    public void hit(Roll roll, Roll.Reading r, int damage, double soaked, boolean sidestepped, boolean smitten, boolean paintedCrit, double more) {
        out.accept("  " + roll.actor.name + " " + roll.skill.called() + " " + r.target.name + ": rolls " + rolls(roll, r) + ", needs " + r.need() + ": "
                + (paintedCrit ? "crit (painted)" : Dice.WORD[r.degree]) + (sidestepped ? ", sidestepped: a graze" : "") + (smitten ? ", smitten" : "")
                + (more != 0 ? ", " + Math.round(100 * more) + "% more" : "") + " for " + damage + " (" + r.target.hp + " left)");
    }

    @Override
    public void painted(Unit holder, String card, String what) {
        out.accept("    " + holder.name + "'s " + card + ": " + what);
    }

    @Override
    public void skips(Unit unit) {
        out.accept("  " + unit.name + " loses its action");
    }

    @Override
    public void freeStrike(Unit striker) {
        out.accept("  " + striker.name + ": a free Strike");
    }

    @Override
    public void hit(Roll roll, Roll.Reading r, int damage, double soaked, boolean sidestepped, boolean smitten, boolean paintedCrit,
                    double more, boolean reactedCrit, boolean guarded) {
        out.accept("  " + roll.actor.name + " " + roll.skill.called() + " " + r.target.name + ": rolls " + rolls(roll, r) + ", needs " + r.need() + ": "
                + (paintedCrit ? "crit (painted)" : reactedCrit ? "crit" : Dice.WORD[r.degree]) + (r.haven ? ", in the haven: a graze" : guarded ? ", guarded: a graze" : "")
                + (sidestepped ? ", sidestepped: a graze" : "") + (smitten ? ", smitten" : "") + (r.splash ? ", a splash" : "")
                + (more != 0 ? ", " + Math.round(100 * more) + "% more" : "") + " for " + damage + " (" + r.target.hp + " left)");
    }

    @Override
    public void nothing(Roll roll, Roll.Reading r, boolean crit) {
        out.accept("  " + roll.actor.name + " " + roll.skill.called() + " " + r.target.name + ": rolls " + rolls(roll, r) + ", needs " + r.need() + ": "
                + (crit ? "crit" : Dice.WORD[r.degree]) + ", and nothing comes of it");
    }

    @Override
    public void reaction(React rx, String laid, Unit striker, Unit target) {
        out.accept("    " + rx.label + ": " + laid + " then " + striker.name);
    }

    @Override
    public void burst(Unit target, int damage) {
        out.accept("    " + target.name + " burns for " + damage + " at once (" + target.hp + " left)");
    }

    @Override
    public void dazzled(Unit target) {
        out.accept("    " + target.name + ": dazzled");
    }

    @Override
    public void steady(Unit ranger) {
        out.accept("  " + ranger.name + ": Steady");
    }

    @Override
    public void quarry(Unit ranger, Skill skill, Unit target) {
        out.accept("  " + ranger.name + " " + skill.name + " on " + target.name);
    }

    @Override
    public void killDraw(Unit ranger, double back) {
        out.accept("    " + ranger.name + "'s Kill Draw: " + (int) back + " mana back");
    }

    @Override
    public void refrain(Unit skald, int d4, boolean hit, int left) {
        out.accept("    " + skald.name + "'s Refrain: a d4 of " + d4 + ", " + (hit ? "a hit" : "still short") + " (" + left + " Verse"
                + (left == 1 ? "" : "s") + " left)");
    }

    @Override
    public void refrainAgain(Unit skald, int die, boolean stands, int left) {
        out.accept("    " + skald.name + "'s Refrain: a second die, " + die + ", " + (stands ? "it stands" : "the first stands") + " (" + left
                + " Verse" + (left == 1 ? "" : "s") + " left)");
    }

    @Override
    public void verseFed(Unit skald, int verses) {
        out.accept("    " + skald.name + ": a Verse for the hit (" + verses + " Verses)");
    }

    @Override
    public void verses(Unit skald, String what, int verses) {
        out.accept("  " + skald.name + (what.equals("Encore") ? ": " : " ") + what + " (" + verses + " Verses)");
    }

    @Override
    public void followShot(Unit ranger) {
        out.accept("  " + ranger.name + ": Follow Shot");
    }

    @Override
    public void weakness(Unit attacker, double back) {
        out.accept("    " + attacker.name + ": a weakness, " + (int) back + " mana back");
    }

    @Override
    public void frozen(Roll roll) {
        out.accept("  " + roll.actor.name + " " + roll.skill.label() + ": rolls " + roll.diceText() + ", chilled by the Ice Mage: frozen, the action is lost");
    }

    @Override
    public void placed(Unit seer, int die, Unit enemy, Intent shown) {
        out.accept("  " + seer.name + " places a " + die + " on " + enemy.name + "'s " + shown.skill.name);
    }

    @Override
    public void spreads(Unit from, Unit to) {
        out.accept("    the fire spreads to " + to.name);
    }

    @Override
    public void byFace(Unit caster, Unit target, Skill.Keyword keyword, int face) {
        out.accept("    " + target.name + ": " + keyword.word + " (the " + caster.style.label + "'s " + face + ")");
    }

    @Override
    public void held(Roll roll, Roll.Reading r, boolean cowers) {
        String dice = roll.skill.grown() ? roll.diceText().replace("flips a " + roll.flipped, "flipped") : roll.diceText();       // (GROWTH) the model's own words
        out.accept("  " + roll.actor.name + " " + roll.skill.label() + " " + r.target.name + ": rolls " + dice + ", needs " + r.need() + ": "
                + (cowers ? "it cowers" : roll.skill.grown() && r.degree >= Dice.HIT ? "dazzled" : "it stands"));
    }

    @Override
    public void keyword(Unit target, Skill.Keyword keyword, boolean applied) {
        out.accept("    " + target.name + ": " + keyword.word);
    }

    @Override
    public void numbed(Unit member) {
        out.accept("    " + member.name + ": numb");
    }

    @Override
    public void standsBack(Unit unit) {
        out.accept("    " + unit.name + " stands back up at 1");
    }

    @Override
    public void vigil(Unit healer, Unit member, int amount) {
        out.accept("    " + healer.name + ": Vigil, " + member.name + " mended (" + member.hp + ")");
    }

    @Override
    public void afterglow(Unit mage, Unit target, int damage) {
        out.accept("    " + mage.name + ": Afterglow, " + damage + " more on " + target.name + " (" + target.hp + " left)");
    }

    @Override
    public void payback(Unit warrior, Unit attacker) {
        out.accept("  " + warrior.name + ": Payback");
    }

    @Override
    public void vengeance(Unit dying, Unit killer, int damage) {
        out.accept("  " + dying.name + ", dying, hits " + killer.name + " for " + damage + " (" + killer.hp + " left)");
    }

    @Override
    public void split(Unit dying, List<Unit> left) {
        out.accept("  " + dying.name + " splits in two");
    }

    @Override
    public void heal(Unit member, Skill skill, int amount) {
        out.accept("  " + member.name + " " + skill.name + " (" + amount + " each)");
    }

    @Override
    public void shield(Unit member, Skill skill, Unit target) {
        out.accept("  " + member.name + " " + skill.label() + " on " + target.name);
    }

    @Override
    public void used(Unit unit, Skill skill) {
        out.accept("  " + unit.name + " " + skill.label());
    }

    @Override
    public void enemyHeal(Unit enemy, Skill skill, Unit target) {
        out.accept("  " + enemy.name + " " + skill.name + " on " + target.name + " (" + target.hp + ")");
    }

    @Override
    public void omenBroken(Unit enemy, Intent omen) {
        out.accept("    " + enemy.name + "'s " + omen.skill.name + " is broken");
    }

    @Override
    public void omenFizzles(Unit enemy, Intent omen) {
        out.accept("  " + enemy.name + "'s " + omen.skill.name + " breaks: nothing");
    }

    @Override
    public void windsUp(Unit enemy, Intent omen) {
        out.accept("  " + enemy.name + " winds up " + omen.skill.name);
    }

    @Override
    public void bloats(Unit brute) {
        out.accept("    " + brute.name + " bloats: Burst is coming");
    }

    @Override
    public void chants(Unit witch, Skill chant) {
        out.accept("  " + witch.name + " chants");
    }

    @Override
    public void chantCut(Unit witch, Skill chant) {
        out.accept("  " + witch.name + "'s Chant is cancelled");
    }

    @Override
    public void grew(dev.fragment.rpg.rules.growth.Grew e) {
        if (e.line() != null) out.accept(e.line());
    }

    @Override
    public void tricked(dev.fragment.rpg.rules.foes.Tricked e) {
        out.accept(e.line());
    }
}
