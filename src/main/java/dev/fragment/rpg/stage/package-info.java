/**
 * From what a fight reports to what the stage plays: timed cues, with no Hytale in them. Nothing in this package may
 * import {@code com.hypixel}, so every cue list can be tested without the game.
 *
 * <p>{@link dev.fragment.rpg.stage.StagePlayer} listens to a {@code Fight} and writes a
 * {@link dev.fragment.rpg.stage.Segment} of {@link dev.fragment.rpg.stage.Cue}s for each stretch between two orders.
 * The timings are data ({@code rpg/actions.json}, {@link dev.fragment.rpg.stage.Actions}): the three the design doc's
 * Motion tab times beat by beat, and proposals for the other shapes inside the tab's lengths. The tab's bar for a skill
 * is a test here ({@code BarTest}): a new skill whose timings break it fails before anyone sees it in the game.
 *
 * <p>The world side (not written yet) maps a cue to a camera update, a clip, a particle system, a sound or a panel.
 */
package dev.fragment.rpg.stage;
