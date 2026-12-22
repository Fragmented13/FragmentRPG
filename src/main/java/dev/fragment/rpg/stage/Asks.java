package dev.fragment.rpg.stage;

import java.util.List;

/**
 * A question the bar asks (world.Roadside draws it): the road of a run of stages ({@link Road}), or one of a journey on
 * foot (foot.Question). One cell a choice, its card beside it, two lines on the ribbon; or, where it has one, a {@link Page}.
 */
public interface Asks {
    List<Road.Choice> choices();

    /** The ribbon's first line: where the band is. */
    String where();

    /** The ribbon's second line: what is asked. */
    String ask();

    /** The card's foot: what the band carries. */
    String carried();

    /** Takes choice i. Null, or why it cannot be taken. */
    String pick(int i);

    /** How it is shown where the screen has room for more than the bar's cells: its parts are the choices, in their order. Null: on the bar. */
    default Page page() {
        return null;
    }
}
