package dev.fragment.rpg.stage;

import java.util.List;

/**
 * What a chest has for the band, as the stage needs to know it (Dec 25, 2026): the rules' chest is handed over as one of these (world/Chest), and a check brings one of its own. Names are the
 * rules' names (rpg/things.json); how they look is {@link Coffer}'s.
 */
public interface Offer {
    /**
     * One of the things over it: its name, whether it is the great one, whose it would be (a hero's seat; -1: the band's), what it would take the place of (null: nothing) and whether that is a
     * great one, what it does at a glance.
     */
    record Prize(String name, boolean great, int seat, String old, boolean oldGreat, String say) {
        /** Its name as it lies there. */
        public String called() {
            return great ? "Great " + name : name;
        }
    }

    /** What the chest holds beside its things, paid already: gold, food, red bottles, dice, whether something else was found; and how many pieces of which material for the base (timber, stone, crystal; null: none). */
    record Holds(int gold, int food, int potions, int dice, boolean find, String stuff, int pieces) { }

    /** Which chest it is: wood, iron, gold. */
    String box();

    /** How many of its things the band may still take. */
    int take();

    /** The stars of the fight, 0 to 3. */
    int stars();

    Holds holds();

    /** What still lies there. */
    List<Prize> on();

    /** The i-th of what still lies there is taken; null, or why it is not. */
    String take(int i);

    /** He goes on without the rest: what that is worth in gold. */
    int leave();
}
