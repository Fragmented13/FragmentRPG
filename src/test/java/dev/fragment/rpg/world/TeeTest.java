package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.stage.StagePlayer;

import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * (R4) The game listens to a fight through Battle's Tee, which hands each event to the stage player. Every test of the
 * stage listens with the stage player itself, so an event the Tee does not forward is told in the tests and silent in
 * the game: until R4 the Ranger's Follow Shot, Quarry, Steady and Kill Draw and the Omens' words were. This holds the
 * Tee to the stage player: every FightLog event the stage player answers, the Tee forwards. The control: the stage
 * player answers more than a handful, so the comparison is not empty.
 */
class TeeTest {
    @Test
    void theTeeForwardsEveryEventTheStagePlayerTells() throws Exception {
        Class<?> tee = Class.forName("dev.fragment.rpg.world.Battle$Tee", false, TeeTest.class.getClassLoader());
        List<String> told = new ArrayList<>(), missing = new ArrayList<>();
        for (Method m : StagePlayer.class.getDeclaredMethods()) {
            if (!Modifier.isPublic(m.getModifiers()) || Modifier.isStatic(m.getModifiers())) continue;
            try {
                FightLog.class.getMethod(m.getName(), m.getParameterTypes());
            } catch (NoSuchMethodException e) {
                continue;                   // not an event: watch, take
            }
            String sig = m.getName() + Arrays.toString(m.getParameterTypes());
            told.add(sig);
            try {
                tee.getDeclaredMethod(m.getName(), m.getParameterTypes());
            } catch (NoSuchMethodException e) {
                missing.add(sig);
            }
        }
        assertTrue(told.size() > 40, "the stage player tells only " + told.size() + " events: " + told);
        assertTrue(missing.isEmpty(), "the Tee does not forward to the stage: " + missing);
    }
}
