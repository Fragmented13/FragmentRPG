package dev.fragment.rpg.foot;

import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Asks;
import dev.fragment.rpg.stage.Road;

import java.util.ArrayList;
import java.util.List;

/**
 * What a journey asks on the bar, step by step: an event's answers, a cart's wares, a shrine, a tower's two ways, a night's
 * stations, the pack, the road out at dawn. Every number and reason is the rules' own ({@link Journey}'s records); a choice
 * makes the journey's call and hands what it told to the host. The picks (cards, forms, lessons) are Road.picks.
 */
public final class Questions {
    private Questions() { }

    /** Who shows the questions: the world's OnFoot, or a test. */
    public interface Host {
        /** A call was made: show what it did, then look at the journey's step again. */
        void told(Journey.Told t);

        /** Another question takes this one's place. */
        void ask(Asks q);

        /** Nothing was done: back to walking. */
        void close();

        /** What a hero of the band is called. */
        String name(int seat);
    }

    /** The most letters a card's value holds, a cell's name, a card's last line. */
    static final int VALUE = 34, NAME = 14, TODO = 30;

    // ---- an event

    public static Question event(Journey j, Host h) {
        Journey.Scene s = j.event();
        List<Question.Option> all = new ArrayList<>();
        for (int i = 0; i < s.answers().size(); i++) {
            Journey.Answer a = s.answers().get(i);
            int n = i;
            List<Road.Line> lines = new ArrayList<>(wrap("Says", String.join(" ", s.lines()), a.rolls() ? 3 : 4));
            if (a.rolls()) lines.add(line("Roll", h.name(a.best()) + (a.fits().contains(a.best()) ? ", two dice" : "") + (a.opposed() ? ", against theirs" : ", needs " + a.dc())));
            all.add(option(a.rolls() ? "foot-die" : "foot-yes", a.text(), a.rolls() && !a.opposed() ? String.valueOf(a.dc()) : null, a.open(), a.text(), s.speaker(), lines,
                    a.open() ? "Click anywhere to answer" : a.why(), () -> {
                        if (a.rolls() && !a.canHelp().isEmpty()) h.ask(helper(j, h, s, n, a));
                        else h.told(j.answer(n, a.best(), -1));
                    }));
        }
        return new Question(s.name(), s.speaker(), carried(j), all);
    }

    private static Question helper(Journey j, Host h, Journey.Scene s, int n, Journey.Answer a) {
        List<Question.Option> all = new ArrayList<>();
        all.add(option("foot-no", "Alone", null, true, a.text(), h.name(a.best()) + " rolls", List.of(line("Roll", "one die" + (a.opposed() ? "" : ", needs " + a.dc()))),
                "Click anywhere to roll", () -> h.told(j.answer(n, a.best(), -1))));
        for (int seat : a.canHelp()) {
            all.add(option(face(j, seat), h.name(seat), "+d4", true, h.name(seat) + " helps", a.text(), List.of(line("Adds", "a four-sided die"), line("Shares", "what it may cost")),
                    "Click anywhere to roll", () -> h.told(j.answer(n, a.best(), seat))));
        }
        return new Question(s.name(), "Who helps " + h.name(a.best()) + "?", carried(j), cap(all));
    }

    // ---- a cart, a shrine, a tower

    /** The things of a cart or a shrine, and the way on. */
    public static Question wares(Journey j, Host h) {
        Journey.Place p = j.place();
        boolean cart = p.id().equals("trader");
        List<Question.Option> all = new ArrayList<>();
        for (Journey.Thing t : p.things()) {
            all.add(option("foot-" + t.id(), t.name(), t.price() > 0 ? String.valueOf(t.price()) : null, t.may(), t.name(), p.name(), wrap("Does", t.touch(), 3),
                    t.may() ? cart ? "Click anywhere to buy" : "Click anywhere to do it" : t.why(), () -> h.told(j.touch(t.id(), front(j)))));
        }
        all.add(option("on", "Go on", null, true, "Go on", "The road", List.of(line("Leaves", cart ? "the cart" : "the shrine")), "Click anywhere to go on", () -> h.told(j.leave())));
        return new Question(p.name(), p.ask(), carried(j), all);
    }

    /** The Watch Ruin's two ways up. */
    public static Question wayUp(Journey j, Host h) {
        Journey.Place p = j.place();
        return new Question(p.name(), "Which way up?", carried(j), List.of(
                option("foot-short", "The short way", null, true, "The short way", p.name(), List.of(line("Goes", "over broken ledges"), line("Risks", "a fall, and a noise")),
                        "Click anywhere to climb", () -> h.told(j.wayUp(false))),
                option("foot-long", "The long way", null, true, "The long way", p.name(), List.of(line("Goes", "round by the old stair"), line("Costs", "you come late to your fire")),
                        "Click anywhere to climb", () -> h.told(j.wayUp(true)))));
    }

    // ---- a fork's way, as a card to read while one stands before it

    public static Road.Choice way(Journey.Way w) {
        List<Road.Line> lines = new ArrayList<>();
        for (String l : w.lines()) lines.addAll(wrap(lines.isEmpty() ? "There" : "", l, 4));
        return new Road.Choice("foot-" + w.kind().word, cut(w.sign(), NAME), null, true, w.sign(), w.mouth() == null ? "" : Character.toUpperCase(w.mouth().charAt(0)) + w.mouth().substring(1),
                List.copyOf(lines.subList(0, Math.min(4, lines.size()))), "Walk on to take this way");
    }

    // ---- the night

    /** A station of the camp: which hero does this tonight. */
    public static Question station(Journey j, Host h, Journey.Task task) {
        Journey.Night night = j.night();
        List<Question.Option> all = new ArrayList<>();
        String name = "Sleep";
        if (task == Journey.Task.SLEEP) {
            for (Journey.Sleeper s : night.free()) {
                Unit u = j.party().get(s.seat());
                all.add(option(face(j, s.seat()), h.name(s.seat()), s.mended() > s.health() ? "+" + Math.min(999, s.mended() - s.health()) : null, true, h.name(s.seat()), "Sleeps until dawn",
                        List.of(line("Health", s.health() + " becomes " + s.mended() + " of " + u.maxHp), line("Flips", u.flips + " becomes " + s.flips())),
                        "Click anywhere to sleep", () -> h.told(j.sleep(s.seat()))));
            }
        } else {
            Journey.Station st = night.stations().stream().filter(x -> x.task() == task).findFirst().orElse(null);
            if (st != null) {
                name = st.name();
                for (Journey.Seat s : st.seats()) {
                    all.add(option(face(j, s.seat()), h.name(s.seat()), null, s.may(), h.name(s.seat()), st.name(), wrap("Does", s.line(), 3),
                            s.may() ? "Click anywhere to send" : s.why(), () -> {
                                switch (task) {
                                    case TRAIN -> {
                                        if (s.cards().size() == 1) h.told(j.train(s.seat(), s.cards().getFirst()));
                                        else h.ask(card(j, h, s));
                                    }
                                    case TALK -> h.ask(friend(j, h, s.seat()));
                                    default -> h.told(j.send(s.seat(), task));
                                }
                            }));
                }
            }
        }
        all.add(back(h));
        return new Question(name, task == Journey.Task.SLEEP ? "Who sleeps?" : "Who does this tonight?", carried(j), cap(all));
    }

    private static Question card(Journey j, Host h, Journey.Seat s) {
        List<Question.Option> all = new ArrayList<>();
        for (String c : s.cards()) {
            all.add(option("foot-train", c, null, true, c, h.name(s.seat()) + " trains", List.of(line("Learns", "the next step of this card")), "Click anywhere to train", () -> h.told(j.train(s.seat(), c))));
        }
        all.add(back(h));
        return new Question("The training post", "Which card?", carried(j), cap(all));
    }

    private static Question friend(Journey j, Host h, int seat) {
        List<Question.Option> all = new ArrayList<>();
        for (Journey.Sleeper o : j.night().free()) {
            if (o.seat() == seat) continue;
            all.add(option(face(j, o.seat()), h.name(o.seat()), null, true, h.name(seat) + " and " + h.name(o.seat()), "They talk until dawn",
                    List.of(line("Gives", "each may turn the other's die"), line("Nights", j.bond(seat, o.seat()) + " talked so far")), "Click anywhere to talk", () -> h.told(j.talk(seat, o.seat()))));
        }
        all.add(back(h));
        return new Question("The fire", "Who sits with " + h.name(seat) + "?", carried(j), cap(all));
    }

    /** The night's trader. */
    public static Question goods(Journey j, Host h) {
        List<Question.Option> all = new ArrayList<>();
        for (Journey.Good g : j.night().goods()) {
            String what = switch (g.ware()) {
                case POTION -> "A potion";
                case FOOD -> "A food";
                case REDRAW -> "A new draw";
            };
            String does = switch (g.ware()) {
                case POTION -> "mends a hero, in a fight or out";
                case FOOD -> "for the pot, one night";
                case REDRAW -> "deals a card offer anew";
            };
            all.add(option("foot-" + g.ware().word, what, String.valueOf(g.price()), g.may(), what, "The trader", List.of(line("Costs", g.price() + " gold"), line("Does", does)),
                    g.may() ? "Click anywhere to buy" : g.why(), () -> h.told(j.buy(g.ware()))));
        }
        all.add(back(h));
        return new Question("The trader", "What will you take?", carried(j), all);
    }

    /** The pack: a potion for one of the band. */
    public static Question pack(Journey j, Host h) {
        List<Question.Option> all = new ArrayList<>();
        for (int s = 0; s < j.party().size(); s++) {
            Unit u = j.party().get(s);
            int seat = s;
            String why = j.purse().potions() <= 0 ? "No potions left" : u.hp <= 0 ? "Fallen: the fire helps" : u.hp >= u.maxHp ? "In full health" : null;
            all.add(option(face(j, s), h.name(s), null, why == null, h.name(s), "The pack", List.of(line("Health", u.hp + " of " + u.maxHp), line("Drinks", "a potion")),
                    why == null ? "Click anywhere to drink" : why, () -> h.told(j.drink(seat))));
        }
        all.add(back(h));
        return new Question("The pack", "Who drinks a potion?", carried(j), cap(all));
    }

    /** The road out: the night ends, and whoever has done nothing sleeps. */
    public static Question dawn(Journey j, Host h) {
        List<String> left = new ArrayList<>();
        for (Journey.Sleeper s : j.night().free()) left.add(h.name(s.seat()));
        List<Road.Line> lines = left.isEmpty() ? List.of(line("Ready", "everyone has had their night")) : wrap("Sleep", String.join(", ", left), 3);
        return new Question("The road out", "Break camp?", carried(j), List.of(option("foot-dawn", "Dawn", null, true, "Until dawn", "The road out", lines, "Click anywhere for dawn", () -> h.told(j.dawn())), back(h)));
    }

    // ---- parts

    private static Question.Option back(Host h) {
        return option("walk", "Not now", null, true, "Not now", "Back", List.of(line("Leaves", "it for later")), "Click anywhere to go back", h::close);
    }

    private static Question.Option option(String picture, String name, String tag, boolean open, String title, String kind, List<Road.Line> lines, String todo, Runnable take) {
        return new Question.Option(new Road.Choice(picture, cut(name, NAME), tag, open, title, kind, lines, cut(todo, TODO)), take);
    }

    /** The bar holds nine cells: the last one stays the way back. */
    private static List<Question.Option> cap(List<Question.Option> all) {
        if (all.size() <= 9) return all;
        List<Question.Option> out = new ArrayList<>(all.subList(0, 8));
        out.add(all.getLast());
        return out;
    }

    /** What is counted in the place he is in: how often he was heard, how many swings are left; null where nothing is. */
    public static String status(Journey j) {
        if (j.step() != Journey.Step.PLACE) return null;
        Journey.Place p = j.place();
        if (p.meterMax() <= 0) return null;
        if (p.id().equals("seam")) return "Swings left: " + p.swings() + ". The roof has shaken " + p.meter() + " of " + p.meterMax() + " times.";
        return "Heard " + p.meter() + " of " + p.meterMax() + " times.";
    }

    static String carried(Journey j) {
        Journey.Purse p = j.purse();
        return "Gold " + p.gold() + " · Food " + p.food() + " · Potions " + p.potions();
    }

    /** The first who stands: whose hand it is where it does not matter. */
    static int front(Journey j) {
        for (int s = 0; s < j.party().size(); s++) if (j.party().get(s).hp > 0) return s;
        return 0;
    }

    private static String face(Journey j, int seat) {
        return Road.CLASS + j.party().get(seat).def.name;
    }

    static Road.Line line(String label, String value) {
        return new Road.Line(label, cut(value, VALUE));
    }

    static String cut(String s, int n) {
        return s == null || s.length() <= n ? s : s.substring(0, n - 1).stripTrailing() + "\u2026";
    }

    /** A text over as many lines as it needs, the label on the first. */
    static List<Road.Line> wrap(String label, String text, int most) {
        List<Road.Line> out = new ArrayList<>();
        StringBuilder b = new StringBuilder();
        for (String w : (text == null ? "" : text).split(" ")) {
            if (!b.isEmpty() && b.length() + 1 + w.length() > VALUE) {
                out.add(new Road.Line(out.isEmpty() ? label : "", b.toString()));
                b.setLength(0);
                if (out.size() == most) return out;
            }
            b.append(b.isEmpty() ? "" : " ").append(w);
        }
        if (!b.isEmpty() && out.size() < most) out.add(new Road.Line(out.isEmpty() ? label : "", cut(b.toString(), VALUE)));
        return out;
    }
}
