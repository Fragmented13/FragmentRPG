package dev.fragment.rpg.rules;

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
    public void round(int number) {
        out.accept("round " + number);
    }

    @Override
    public void miss(Unit attacker, Skill skill, Unit target) {
        out.accept("  " + attacker.name + " misses " + target.name);
    }

    @Override
    public void hit(Unit attacker, Skill skill, Unit target, int damage, double soaked, boolean crit) {
        out.accept("  " + attacker.name + " " + skill.name + " " + target.name + " for " + damage + (crit ? " crit" : "") + " (" + target.hp + " left)");
    }

    @Override
    public void keyword(Unit target, Skill.Keyword keyword, boolean applied) {
        out.accept("    " + target.name + ": " + keyword.word);
    }

    @Override
    public void potion(Unit member) {
        out.accept("  " + member.name + " drinks a potion (" + member.hp + ")");
    }

    @Override
    public void guard(Unit member) {
        out.accept("  " + member.name + " guards");
    }

    @Override
    public void heal(Unit member, Skill skill, int amount) {
        out.accept("  " + member.name + " " + skill.name + " (" + amount + " each)");
    }

    @Override
    public void shield(Unit member, Skill skill, Unit target) {
        out.accept("  " + member.name + " " + skill.name + " on " + target.name);
    }

    @Override
    public void used(Unit unit, Skill skill) {
        out.accept("  " + unit.name + " " + skill.name);
    }

    @Override
    public void enemyHeal(Unit enemy, Skill skill, Unit target) {
        out.accept("  " + enemy.name + " " + skill.name + " on " + target.name + " (" + target.hp + ")");
    }

    @Override
    public void burn(Unit unit, int damage) {
        out.accept("  " + unit.name + " burns (" + unit.hp + " left)");
    }

    @Override
    public void staggered(Unit unit) {
        out.accept("  " + unit.name + " is staggered and loses the action");
    }
}
