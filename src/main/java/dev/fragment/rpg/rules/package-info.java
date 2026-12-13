/**
 * The d20 rules, with no Hytale in them: nothing in this package may import {@code com.hypixel}, and it leans on no
 * other package of the plugin. They are the game's rules since 2026-12-11 (the design doc's tab "The d20 draft"): one
 * d20 by whoever acts against Armour or Ward, a front and a back rank, an order rolled once, class powers, creature
 * tricks, sidesteps and reactions, and a run with doors, food, rests with a price and the Dungeon's dice.
 *
 * <p>The reference is {@code rules/rules_d20.py}. These classes play the same fight and the same run from the same
 * seed, draw for draw, and the tests hold them to the model's saved logs and tables. Where the two disagree the model
 * is right until the design doc says otherwise: change the model first, then {@code rules/tools/export_d20.py}, then
 * the fixtures. The model's switches for drafts that were measured and left out have no twin here.
 *
 * <p>A fight is played in steps ({@link dev.fragment.rpg.rules.Fight}): it runs until the party has something to decide
 * (an order, a flip, a second action) and a {@link dev.fragment.rpg.rules.FightLog} hears what happened. A run is
 * {@link dev.fragment.rpg.rules.Run}. The numbers are in {@code rpg/rules.json}
 * ({@link dev.fragment.rpg.rules.Rules}); skills, classes and creatures in {@code rpg/skills.json},
 * {@code classes.json} and {@code creatures.json} ({@link dev.fragment.rpg.rules.RulesData}).
 *
 * <p>Until the fight in the game moves over, the world and stage classes still play rules v0.3
 * ({@code dev.fragment.rpg.rules}). When they have moved, that package goes and this one takes its name.
 */
package dev.fragment.rpg.rules;
