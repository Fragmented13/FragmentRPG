package dev.fragment.rpg.foot;

import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Asks;
import dev.fragment.rpg.stage.Page;
import dev.fragment.rpg.stage.Pages;
import dev.fragment.rpg.stage.Road;
import dev.fragment.rpg.stage.Words;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntFunction;

/**
 * What a journey asks on the bar, step by step: an event's answers, a cart's wares, a shrine, a tower's two ways, a night's
 * stations, the pack, the road out at dawn. Every number and reason is the rules' own ({@link Journey}'s records); a choice
 * makes the journey's call and hands what it told to the host. The picks (cards, forms, lessons) are Road.picks. Each question has
 * its choices twice: as the bar's cells, cut to their size, and as the rows of a page ({@link Page.Rows}) in whole sentences.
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
            Page.Row row = Page.Row.of(a.rolls() ? "foot-die" : "foot-yes", a.text(), a.does()).unless(a.open() ? null : a.why());
            if (a.rolls()) row = row.price(a.opposed() ? Page.Price.WORD : Page.Price.DIE, a.opposed() ? "Beat theirs" : a.dc() - j.run().k.BONUS + " or more").by(a.best());        // (on the die, as its own text says it)
            all.add(option(a.rolls() ? "foot-die" : "foot-yes", a.text(), a.rolls() && !a.opposed() ? String.valueOf(a.dc()) : null, a.open(), a.text(), s.speaker(), lines,
                    a.open() ? "Click anywhere to answer" : a.why(), row, () -> {
                        if (a.rolls() && !a.canHelp().isEmpty()) h.ask(helper(j, h, s, n, a));
                        else h.told(j.answer(n, a.best(), -1));
                    }));
        }
        return named(j, h, new Question(s.name(), s.speaker(), carried(j), all, s.speaker(), s.lines(), null, purse(j), "Click again to answer"));
    }

    private static Question helper(Journey j, Host h, Journey.Scene s, int n, Journey.Answer a) {
        List<Question.Option> all = new ArrayList<>();
        all.add(option("foot-no", "Alone", null, true, a.text(), h.name(a.best()) + " rolls", List.of(line("Roll", "one die" + (a.opposed() ? "" : ", needs " + a.dc()))),
                "Click anywhere to roll", Page.Row.of("foot-no", "Nobody", h.name(a.best()) + " rolls alone.").face(a.best()), () -> h.told(j.answer(n, a.best(), -1))));
        for (int seat : a.canHelp()) {
            all.add(option(face(j, seat), h.name(seat), "+d4", true, h.name(seat) + " helps", a.text(), List.of(line("Adds", "a four-sided die"), line("Shares", "what it may cost")),
                    "Click anywhere to roll", Page.Row.of(face(j, seat), h.name(seat), "Adds 1 to 4 to the roll, and shares what it may cost.").face(seat), () -> h.told(j.answer(n, a.best(), seat))));
        }
        return named(j, h, new Question(s.name(), "Who helps " + h.name(a.best()) + "?", carried(j), cap(all), a.text(), List.of(a.does()), "Who helps " + h.name(a.best()) + "?", purse(j), "Click again to roll"));
    }

    // ---- a cart, a shrine, a tower

    /** The things of a cart or a shrine, and the way on. */
    public static Question wares(Journey j, Host h) {
        Journey.Place p = j.place();
        boolean cart = p.id().equals("trader");
        List<Question.Option> all = new ArrayList<>();
        for (Journey.Thing t : p.things()) {
            all.add(option("foot-" + t.id(), t.name(), t.price() > 0 ? String.valueOf(t.price()) : null, t.may(), t.name(), p.name(), wrap("Does", t.touch(), 3),
                    t.may() ? cart ? "Click anywhere to buy" : "Click anywhere to do it" : t.why(),
                    Page.Row.of("foot-" + t.id(), t.name(), t.touch()).price(t.price() > 0 ? Page.Price.GOLD : Page.Price.NONE, String.valueOf(t.price())).unless(t.may() ? null : t.why()),
                    () -> h.told(j.touch(t.id(), front(j)))));
        }
        all.add(option("on", "Go on", null, true, "Go on", "The road", List.of(line("Leaves", cart ? "the cart" : "the shrine")), "Click anywhere to go on",
                Page.Row.of("foot-way", "Walk on", cart ? "You leave the cart behind." : "You leave the shrine behind."), () -> h.told(j.leave())));
        return new Question(p.name(), p.ask(), carried(j), all, null, List.of(p.line()), p.ask(), purse(j), cart ? "Click again to buy it" : "Click again to do it");
    }

    /** The Watch Ruin's two ways up. */
    public static Question wayUp(Journey j, Host h) {
        Journey.Place p = j.place();
        return new Question(p.name(), "Which way up?", carried(j), List.of(
                option("foot-short", "The short way", null, true, "The short way", p.name(), List.of(line("Goes", "over broken ledges"), line("Risks", "a fall, and a noise")),
                        "Click anywhere to climb", Page.Row.of("foot-short", "The short way", "Over broken ledges. You may fall, and you may be heard."), () -> h.told(j.wayUp(false))),
                option("foot-long", "The long way", null, true, "The long way", p.name(), List.of(line("Goes", "round by the old stair"), line("Costs", "you come late to your fire")),
                        "Click anywhere to climb", Page.Row.of("foot-long", "The long way", "Round by the old stair. You come late to your fire tonight."), () -> h.told(j.wayUp(true)))),
                null, List.of(p.line()), "Which way up?", purse(j), "Click again to climb");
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
                        "Click anywhere to sleep", asleep(j, h, s), () -> h.told(j.sleep(s.seat()))));
            }
        } else {
            Journey.Station st = night.stations().stream().filter(x -> x.task() == task).findFirst().orElse(null);
            if (st != null) {
                name = st.name();
                for (Journey.Seat s : st.seats()) {
                    all.add(option(face(j, s.seat()), h.name(s.seat()), null, s.may(), h.name(s.seat()), st.name(), wrap("Does", s.line(), 3),
                            s.may() ? "Click anywhere to send" : s.why(), Page.Row.of(face(j, s.seat()), h.name(s.seat()), stays(j, night, s)).face(s.seat()).unless(s.may() ? null : s.why()), () -> send(j, h, task, s)));
                }
            }
        }
        all.add(back(h));
        boolean sleep = task == Journey.Task.SLEEP;
        String does = night.stations().stream().filter(x -> x.task() == task).map(Journey.Station::line).findFirst().orElse("Whoever sleeps gets health back, and flips.");
        return named(j, h, new Question(sleep ? "The beds" : name, sleep ? "Who sleeps?" : "Who does this tonight?", carried(j), cap(all), "Tonight", List.of(does), sleep ? "Who sleeps until dawn?" : "Who does this tonight?",
                purse(j), "Click again to choose"));
    }

    /**
     * What tells one hero from another before a task: what they would do there of their own, and the sleep they would go without. What the task
     * itself does stands once, over them all (on Dec 23 each of them said it again, word for word).
     */
    static String stays(Journey j, Journey.Night night, Journey.Seat seat) {
        String own = seat.cards().size() == 1 ? "Trains " + seat.cards().getFirst() + ". " : seat.cards().size() > 1 ? "Has " + seat.cards().size() + " cards to train. " : "";
        for (Journey.Sleeper s : night.free()) {
            if (s.seat() != seat.seat()) continue;
            int health = s.mended() - s.health(), flips = s.flips() - j.party().get(s.seat()).flips;
            String sleep = (health > 0 ? health + " health" : "") + (health > 0 && flips > 0 ? " and " : "") + (flips > 0 ? flips + (flips == 1 ? " flip" : " flips") : "");
            return own + (sleep.isEmpty() ? "Is rested: sleep would give nothing back." : "Sleep would give back " + sleep + ".");
        }
        return own.isEmpty() ? seat.line() : own.strip();
    }

    private static Page.Row asleep(Journey j, Host h, Journey.Sleeper s) {
        int back = s.mended() - s.health();
        return Page.Row.of(face(j, s.seat()), h.name(s.seat()), s.line()).face(s.seat()).price(back > 0 ? Page.Price.HEAL : Page.Price.NONE, "+" + back);
    }

    /** A hero goes to a station, or first says which card, or with whom. */
    private static void send(Journey j, Host h, Journey.Task task, Journey.Seat s) {
        switch (task) {
            case TRAIN -> {
                if (s.cards().size() == 1) h.told(j.train(s.seat(), s.cards().getFirst()));
                else h.ask(card(j, h, s));
            }
            case TALK -> h.ask(friend(j, h, s.seat()));
            default -> h.told(j.send(s.seat(), task));
        }
    }

    /** The whole night of one hero: everything it could do until dawn, sleep first. */
    public static Question evening(Journey j, Host h, int seat) {
        Journey.Night night = j.night();
        List<Question.Option> all = new ArrayList<>();
        for (Journey.Sleeper s : night.free()) {
            if (s.seat() != seat) continue;
            Page.Row row = asleep(j, h, s);
            all.add(option("foot-sleep", "Sleep", null, true, "Sleep", h.name(seat), wrap("Does", s.line(), 3), "Click anywhere to sleep",
                    new Page.Row("foot-sleep", Page.NOBODY, "Sleep", s.line(), row.price(), row.word(), Page.NOBODY, true, null), () -> h.told(j.sleep(seat))));
        }
        for (Journey.Station st : night.stations()) {
            for (Journey.Seat s : st.seats()) {
                if (s.seat() != seat) continue;
                String picture = "foot-" + st.task().word;
                all.add(option(picture, st.name(), null, s.may(), st.name(), h.name(seat), wrap("Does", s.line(), 3), s.may() ? "Click anywhere to send" : s.why(),
                        Page.Row.of(picture, st.name(), s.line()).unless(s.may() ? null : s.why()), () -> send(j, h, st.task(), s)));
            }
        }
        all.add(back(h));
        return named(j, h, new Question(h.name(seat), "What tonight?", carried(j), cap(all), "Tonight", List.of("One thing before dawn: sleep, or one of these."), null, purse(j), "Click again to choose"));
    }

    private static Question card(Journey j, Host h, Journey.Seat s) {
        List<Question.Option> all = new ArrayList<>();
        for (String c : s.cards()) {
            all.add(option("foot-train", c, null, true, c, h.name(s.seat()) + " trains", List.of(line("Learns", "the next step of this card")), "Click anywhere to train",
                    training(j, s.seat(), c), () -> h.told(j.train(s.seat(), c))));
        }
        all.add(back(h));
        return named(j, h, new Question("The training post", "Which card?", carried(j), cap(all), h.name(s.seat()) + " trains", List.of(s.line()), "Which card?", purse(j), "Click again to train it"));
    }

    /** A card a hero could train tonight, with what its next step does. */
    private static Page.Row training(Journey j, int seat, String card) {
        var run = j.run();
        if (run.growth() == null) return Page.Row.of("foot-train", card, "Goes one step further.");
        int to = run.cards(seat).getOrDefault(card, 0) + 1;
        String does = new Pages(run.k, run.data.growth(), Words.defaults()).step(j.party().get(seat), card, to, run.cards(seat), run.growth().forms(seat));
        return Page.Row.of(Page.CARD + card, card, does).price(Page.Price.WORD, "Step " + to);
    }

    private static Question friend(Journey j, Host h, int seat) {
        List<Question.Option> all = new ArrayList<>();
        for (Journey.Sleeper o : j.night().free()) {
            if (o.seat() == seat) continue;
            all.add(option(face(j, o.seat()), h.name(o.seat()), null, true, h.name(seat) + " and " + h.name(o.seat()), "They talk until dawn",
                    List.of(line("Gives", "each may turn the other's die"), line("Nights", j.bond(seat, o.seat()) + " talked so far")), "Click anywhere to talk",
                    Page.Row.of(face(j, o.seat()), h.name(o.seat()), "They talk until dawn. All day each may turn the other's die.").face(o.seat()).price(j.bond(seat, o.seat()) > 0 ? Page.Price.WORD : Page.Price.NONE, nights(j.bond(seat, o.seat()))),
                    () -> h.told(j.talk(seat, o.seat()))));
        }
        all.add(back(h));
        return named(j, h, new Question("The fire", "Who sits with " + h.name(seat) + "?", carried(j), cap(all), "Tonight", List.of(), "Who sits with " + h.name(seat) + "?", purse(j), "Click again to talk"));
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
                    g.may() ? "Click anywhere to buy" : g.why(), Page.Row.of("foot-" + g.ware().word, what, g.line()).price(Page.Price.GOLD, String.valueOf(g.price())).unless(g.may() ? null : g.why()), () -> h.told(j.buy(g.ware()))));
        }
        all.add(back(h));
        return new Question("The trader", "What will you take?", carried(j), all, null, List.of("The cart is open until dawn."), "What will you take?", purse(j), "Click again to buy it");
    }

    /** The pack: a potion for one of the band. */
    public static Question pack(Journey j, Host h) {
        List<Question.Option> all = new ArrayList<>();
        for (int s = 0; s < j.party().size(); s++) {
            Unit u = j.party().get(s);
            int seat = s;
            String why = j.purse().potions() <= 0 ? "No potions left" : u.hp <= 0 ? "Fallen: the fire helps" : u.hp >= u.maxHp ? "In full health" : null;
            all.add(option(face(j, s), h.name(s), null, why == null, h.name(s), "The pack", List.of(line("Health", u.hp + " of " + u.maxHp), line("Drinks", "a potion")),
                    why == null ? "Click anywhere to drink" : why, Page.Row.of(face(j, s), h.name(s), "Has " + u.hp + " of " + u.maxHp + " health.").face(s).unless(why), () -> h.told(j.drink(seat))));
        }
        all.add(back(h));
        return named(j, h, new Question("The pack", "Who drinks a potion?", carried(j), cap(all), null, List.of(), "Who drinks a potion?", purse(j), "Click again to drink it"));
    }

    /** The road out, and the night's own page: who does what until dawn. Whoever is free can still be given something; else they sleep. */
    public static Question dawn(Journey j, Host h) {
        List<Question.Option> all = new ArrayList<>();
        Journey.Night night = j.night();
        List<String> left = new ArrayList<>();
        for (int s = 0; s < j.party().size(); s++) {
            int seat = s;
            String name = h.name(seat), picture = face(j, seat);
            boolean free = night.free().stream().anyMatch(x -> x.seat() == seat);
            String does = night.done().stream().filter(d -> d.seat() == seat || d.other() == seat).findFirst().map(d -> doing(d, d.seat() == seat ? d.other() : d.seat(), h::name)).orElse(null);
            if (free) {
                left.add(name);
                all.add(option(picture, name, null, true, name, "Still free tonight", List.of(line("Now", "sleeps, if nothing else")), "Click anywhere to choose",
                        Page.Row.of(picture, name, "Has nothing to do tonight yet.").face(seat), () -> h.ask(evening(j, h, seat))));
            } else if (does != null) {
                all.add(option(picture, name, null, false, name, "Tonight", List.of(line("Tonight", does)), "Has had their night", Page.Row.of(picture, name, does + ".").face(seat).shut(), () -> { }));
            }
        }
        List<Road.Line> lines = left.isEmpty() ? List.of(line("Ready", "everyone has had their night")) : wrap("Sleep", String.join(", ", left), 3);
        all.add(option("foot-dawn", "Dawn", null, true, "Until dawn", "The road out", lines, "Click anywhere for dawn",
                Page.Row.of("foot-dawn", "Until dawn", left.isEmpty() ? "The night is over, and the road goes on." : "Whoever is still free sleeps."), () -> h.told(j.dawn())));
        all.add(back(h));
        String free = left.isEmpty() ? "Everyone has had their night." : left.size() == 1 ? left.getFirst() + " is still free tonight." : left.size() == j.party().size() ? "All of you are still free tonight." : (left.size() == 2 ? "Two" : "Three") + " of you are still free tonight.";
        return named(j, h, new Question("Who does what tonight", "Break camp?", carried(j), cap(all), "The road out", List.of(free), null, purse(j), "Click again to choose"));
    }

    /** What one of the band does tonight, in a few words. with: whom they talk with, or -1. */
    public static String doing(Journey.Done d, int with, IntFunction<String> name) {
        return switch (d.task()) {
            case SLEEP -> "Sleeps until dawn";
            case TRAIN -> d.card() == null ? "Trains" : "Trains " + d.card();
            case TALK -> with < 0 ? "Talks by the fire" : "Talks with " + name.apply(with);
            case COOK -> "Cooks for everyone";
            case SCOUT -> "Looks out for tomorrow";
            case WATCH -> "Keeps watch";
            case SHARPEN -> "Sharpens the weapons";
        };
    }

    // ---- parts

    /**
     * A line of the journey's with the band's names in it: the rules know a hero by its class ("The Mage loses 6 health."), the screen by
     * name. A class two of the band have keeps its word, for it would not say which.
     */
    public static String named(Journey j, IntFunction<String> name, String line) {
        if (line == null) return null;
        String out = line;
        List<Unit> all = j.party();
        for (int i = 0; i < all.size(); i++) {
            String cls = all.get(i).name, who = name.apply(i);
            if (who == null || who.equals(cls) || all.stream().filter(u -> u.name.equals(cls)).count() > 1) continue;
            out = out.replaceAll("\\b[Tt]he " + java.util.regex.Pattern.quote(cls) + "\\b", java.util.regex.Matcher.quoteReplacement(who));
        }
        return out;
    }

    /** A question whose page calls the band by their names. */
    private static Question named(Journey j, Host h, Question q) {
        return q.said(s -> named(j, h::name, s));
    }

    private static Question.Option back(Host h) {
        return option("walk", "Not now", null, true, "Not now", "Back", List.of(line("Leaves", "it for later")), "Click anywhere to go back",
                Page.Row.of("foot-way", "Not now", "Leave it for later."), h::close);
    }

    private static Question.Option option(String picture, String name, String tag, boolean open, String title, String kind, List<Road.Line> lines, String todo, Page.Row row, Runnable take) {
        return new Question.Option(new Road.Choice(picture, cut(name, NAME), tag, open, title, kind, lines, cut(todo, TODO)), row, take);
    }

    private static String nights(int n) {
        return n == 1 ? "1 night" : n + " nights";
    }

    private static Page.Purse purse(Journey j) {
        Journey.Purse p = j.purse();
        return new Page.Purse(p.gold(), p.food(), p.potions());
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
        return s == null || s.length() <= n ? s : s.substring(0, n - 3).stripTrailing() + "...";      // (plain dots: letters the client is known to take)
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
