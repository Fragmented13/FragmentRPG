/**
 * The turn rules, with no Hytale in them: nothing in this package may import {@code com.hypixel}. The world classes build
 * a {@link dev.fragment.rpg.rules.Fight}, hand it the players' orders and play out what it reports through a
 * {@link dev.fragment.rpg.rules.FightLog}; a new skill is a line in a data file and cannot break the camera.
 *
 * <p>The reference is {@code rules/rules_v0.py}. These classes play the same fight from the same seed, draw for draw,
 * and the tests hold them to the model's saved logs and tables. Where the two disagree the model is right until the
 * design doc says otherwise: change the model first, then {@code rules/tools/export_data.py}, then the fixtures.
 *
 * <p>The numbers are in {@code rpg/rules.json} ({@link dev.fragment.rpg.rules.Rules}); skills, classes and creatures in
 * {@code rpg/skills.json}, {@code classes.json} and {@code creatures.json} ({@link dev.fragment.rpg.rules.RulesData}).
 */
package dev.fragment.rpg.rules;
