package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Skill;

import java.util.List;

/**
 * How a question is shown where the screen has room for more than the bar's cells ({@link Asks#page}): as large cards in the middle of
 * the dimmed world ({@link Cards}: what a hero grows by), or as the rows of a panel at the right ({@link Rows}: an event, a station, a
 * trader), so that the place stays in sight. Plain data, which world.PageView draws; its parts stand in the order of the question's
 * choices, so that a key and a click mean the same as on the bar.
 *
 * <p>A picture is named as a road's choice names it ({@link Road#SKILL} and a skill, or a word of look.json's kit.road), or by
 * {@link #FORM} or {@link #CARD} and the name of a form or a card. A text may be marked ({@link Words#marked}): its numbers have a
 * colour of their own.
 */
public sealed interface Page {
    /** A picture that is an evolved spell's own, or a card's: this, then its name. */
    String FORM = "form:", CARD = "card:";

    /** The seat a page is about or a row is of; {@link #NOBODY} for none. */
    int NOBODY = -1;

    /** A thing to know at a glance: "cost", "reach" or "element", and its word ("10 mana", "Row", "fire"). */
    record Fact(String kind, String word) { }

    /**
     * A pick. seat: whose; level: theirs now; title: what is asked; tabs: what is chosen first (the spells that can evolve), tab: the one
     * whose cards are shown; cards: three at most; side: what a small button under them says (look again), or null; held: what the hero
     * has already; hint: what to do while no card is raised. The question's choices are the tabs, then the cards, then the button.
     */
    record Cards(int seat, int level, String title, List<Tab> tabs, int tab, List<Big> cards, String side, List<Held> held, String hint) implements Page { }

    /**
     * A spell comes that the bar has no room for (Dec 24). learned: it, as a large card; has: what the hero carries beside their Strike as it is now (an evolved one with its
     * new name and picture; from: what it was), each a small card with its first sentence; keep: what the last choice says; hint: what to do while nothing is raised. The
     * question's choices are those they have, in the bar's order, then to keep them all.
     */
    record Learn(int seat, int level, String title, Big learned, List<Big> has, String keep, String hint) implements Page { }

    record Tab(String picture, String name) { }

    /**
     * A large card. from: a word or two over its name (the spell it changes), or null; say: what it does at a glance (60 letters at most), marked;
     * tint: the element its numbers are of, or null; facts: what an evolved spell costs and reaches; step of steps: how far a card goes (0 of 0: no
     * such thing); others: its other steps, small: those the hero has already, and those still to come; tag: "New", or null; more: the whole of it
     * in sentences, for a second look (plain, "" for none).
     */
    record Big(String picture, String name, String from, String say, Skill.Element tint, List<Fact> facts, int step, int steps, List<Step> others, String tag, String more) {
        public Big(String picture, String name, String from, String say, Skill.Element tint, List<Fact> facts, int step, int steps, List<Step> others, String tag) {
            this(picture, name, from, say, tint, facts, step, steps, others, tag, "");
        }
    }

    /** A step of a card beside the one on offer: its number, whether the hero has it, what it does. */
    record Step(int number, boolean has, String say) { }

    /** What a hero holds: a card at a step of so many. */
    record Held(String picture, String name, int step, int steps) { }

    /**
     * Something to answer. from: small over the title (where the band is), or null; say: what is said, a sentence each; ask: what is asked,
     * or null; purse: what the band carries, or null; doing: what a click does while a row is raised.
     */
    record Rows(String from, String title, List<String> say, String ask, List<Row> rows, Purse purse, String doing) implements Page { }

    /** What the band carries. */
    record Purse(int gold, int food, int potions) { }

    /** What stands at a row's right end: gold it costs, the number a die must reach, health it gives back, or a word. */
    enum Price { NONE, GOLD, DIE, HEAL, WORD }

    /**
     * A thing to do. seat: the hero whose face it shows in place of a picture, or {@link #NOBODY}; say: what it does, in a sentence; price and
     * its word; by: who rolls for it, or {@link #NOBODY}; open: it can be done now, or why not; closed with no reason, it is there to be read.
     */
    record Row(String picture, int seat, String name, String say, Price price, String word, int by, boolean open, String why) {
        public static Row of(String picture, String name, String say) {
            return new Row(picture, NOBODY, name, say, Price.NONE, null, NOBODY, true, null);
        }

        /** The same row with a hero's face for its picture. */
        public Row face(int seat) {
            return new Row(picture, seat, name, say, price, word, by, open, why);
        }

        public Row price(Price price, String word) {
            return new Row(picture, seat, name, say, price, word, by, open, why);
        }

        /** Whose die it is. */
        public Row by(int seat) {
            return new Row(picture, this.seat, name, say, price, word, seat, open, why);
        }

        /** There to be read: nothing to do about it. */
        public Row shut() {
            return new Row(picture, seat, name, say, price, word, by, false, null);
        }

        /** Open where there is no reason against it. */
        public Row unless(String why) {
            return new Row(picture, seat, name, say, price, word, by, why == null, why);
        }
    }
}
