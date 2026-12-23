package dev.fragment.rpg.rules;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.IntUnaryOperator;

/**
 * The journey's plain sentences: what a thing on the road does, told as to a friend (Angel, Dec 21, on the descriptions: "too little or too
 * much. not enough explain or over complicating"). What happens, in the order it happens, with this band's real numbers: no percentage, no
 * riddle, and a word the game made up is explained in the same breath. They are built from the rules' own words ({@link Word}), so that a
 * number that moves moves here too.
 */
final class Plain {
    private final Journey j;

    Plain(Journey j) {
        this.j = j;
    }

    private Unit unit(int seat) {
        return j.party().get(seat);
    }

    // ================================================================================= numbers

    /** The health a share gives these seats: what each lacks at the most. */
    private int mended(double share, List<Integer> seats) {
        int v = 0;
        for (int s : seats) v += Math.min(unit(s).maxHp - unit(s).hp, Stats.round(share * unit(s).maxHp));
        return v;
    }

    /** "You get 48 health back between you." */
    String mends(double share, List<Integer> seats) {
        int v = mended(share, seats);
        if (v == 0) return "Nobody is hurt, so it mends nothing.";
        return seats.size() == 1 ? "The " + unit(seats.get(0)).name + " gets " + v + " health back." : "You get " + v + " health back between you.";
    }

    /** "17 to 29": a share of each one's whole health, from the smallest to the greatest. */
    String range(double share) {
        int low = Integer.MAX_VALUE, high = 0;
        for (Unit u : j.party()) {
            low = Math.min(low, Stats.round(share * u.maxHp));
            high = Math.max(high, Stats.round(share * u.maxHp));
        }
        return low == high ? Integer.toString(low) : low + " to " + high;
    }

    // ================================================================================= words

    static String all(List<String> things) {
        if (things.size() < 2) return things.isEmpty() ? "" : things.get(0);
        return String.join(", ", things.subList(0, things.size() - 1)) + " and " + things.get(things.size() - 1);
    }

    private static String some(int n, String one, String many) {
        return n == 1 ? one : n + " " + many;
    }

    private String the(List<Integer> seats) {
        List<String> names = new ArrayList<>();
        for (int s : seats) names.add("the " + unit(s).name);
        return capital(all(names));
    }

    static String capital(String s) {
        return s.isEmpty() ? s : Character.toUpperCase(s.charAt(0)) + s.substring(1);
    }

    /** What the road's dice do, in the breath that names them. */
    static String dice(int n) {
        return n == 1 ? "The road gains a die: one enemy ahead grows stronger." : "The road gains " + n + " dice: " + n + " enemies ahead grow stronger.";
    }

    /**
     * What words do, a sentence each, what goes into the pack first. A cost falls on the roller and the helper; a find that is not drawn yet
     * is "something useful". done: they are said as they happen, so that what {@link Journey#word} says by itself (a find, a lesson nobody
     * can take, a price that was paid) is left to it.
     */
    List<String> does(List<Word> words, int roller, int helper, boolean done) {
        List<String> gets = new ArrayList<>(), loses = new ArrayList<>(), out = new ArrayList<>(), joins = new ArrayList<>();
        List<Integer> up = new ArrayList<>();
        for (int s = 0; s < j.party().size(); s++) if (unit(s).hp > 0) up.add(s);
        for (Word w : words) {
            boolean each = "each".equals(w.who());
            List<Integer> to = new ArrayList<>();
            if (each) to = up;
            else for (int s : new int[]{roller, w.cost() ? helper : -1}) if (s >= 0 && unit(s).hp > 0) to.add(s);
            switch (w.d()) {
                case "gold" -> (w.n() > 0 ? gets : loses).add(Math.abs(w.n()) + " gold");
                case "food" -> (w.n() > 0 ? gets : loses).add(Math.abs(w.n()) + " food");
                case "potion" -> gets.add(some(w.n(), "a potion", "potions"));
                case "redraw" -> gets.add(some(w.n(), "a torn page (it deals a card offer again)", "torn pages (each deals a card offer again)"));
                case "find" -> {
                    if (!done) gets.add(w.name() != null ? found(w.name()) : "something useful");
                }
                case "view" -> out.add("You see who waits at the next fork, and the next enemies will not see you.");
                case "heal" -> out.add(mends(w.share(), to));
                case "hurt" -> out.add(hurts(w.share(), to, each));
                case "mana" -> out.add(mana(w.share(), to, each));
                case "flip" -> out.add(w.n() == 1 ? "Every hero gets a flip more, to turn a bad die over." : "Every hero gets " + w.n() + " more flips, to turn bad dice over.");
                case "dice" -> out.add(w.n() > 0 ? dice(w.n()) : fewer(-w.n()));
                case "ways" -> out.add("At the next " + w.n() + " forks you have one way more to choose from.");
                case "caught" -> out.add("The next enemies lie in wait and strike first.");
                case "unseen" -> out.add("The next enemies will not see you, so you can strike first.");
                case "elite" -> out.add("One of your next enemies is stronger.");
                case "join" -> joins.add("a " + w.name());
                case "edge" -> out.add((each ? "Everyone's" : the(to) + "'s") + " first roll next fight is the better of two dice.");
                case "status" -> out.add(status("chill".equals(w.name()), to, each));
                case "lesson" -> {
                    if (!j.lessons().isEmpty()) out.add("One hero takes a card a step further.");
                    else if (!done) out.add("Nobody holds a card that can grow yet, so you get a potion instead.");
                }
                case "price" -> out.add("The next trader sells cheaper: a potion is " + Stats.round(j.n("P_POTION") * (1.0 - w.share())) + " gold, not " + (int) j.n("P_POTION") + ".");
                case "late" -> out.add("You reach tonight's fire late, so it mends you less.");
                case "pay_or" -> {
                    if (done) continue;
                    if (j.purse().gold() >= w.n()) loses.add(w.n() + " gold");
                    else out.addAll(does(w.orElse(), roller, helper, false));
                }
                default -> throw new IllegalStateException("no word is " + w.d());
            }
        }
        if (!joins.isEmpty()) out.add(capital(all(joins)) + (joins.size() == 1 ? " joins" : " join") + " your next enemies.");
        if (!loses.isEmpty()) out.add(0, "You lose " + all(loses) + ".");
        if (!gets.isEmpty()) out.add(0, "You get " + all(gets) + ".");
        return out;
    }

    /** What is taken, added up in one sentence, each find by what it was: "You win 48 gold, 2 food and a potion." */
    String takes(String verb, List<Word> words) {
        List<Word> sum = new ArrayList<>();
        for (String d : List.of("gold", "food", "potion", "redraw")) {
            int n = 0;
            for (Word w : words) for (Word x : w.d().equals("find") ? j.book.finds.get(w.name()).does() : List.of(w)) if (x.d().equals(d)) n += x.n();
            if (n > 0) sum.add(Word.of(d, n));
        }
        return sum.isEmpty() ? null : String.join(" ", does(sum, -1, -1, true)).replaceFirst("^You get", "You " + verb);
    }

    /** What a find is: "18 gold", "a torn page (it deals a card offer again)". */
    String found(String id) {
        return String.join(" ", does(j.book.finds.get(id).does(), -1, -1, false)).replaceFirst("^You get (.*)\\.$", "$1");
    }

    /** Whatever a find may be, for the second look: "Something useful is a potion, 1 food, 18 gold or a torn page (...)." */
    private String finds() {
        List<String> all = new ArrayList<>();
        for (String id : j.book.finds.keySet()) all.add(found(id));
        return "Something useful is " + all(all).replace(" and ", " or ") + ".";
    }

    /** What a fork's fight pays besides its gold: "35 gold", "2 food", "2 potions", "a lesson". */
    String pay(String id) {
        int n = (int) j.n("N_" + id.toUpperCase(java.util.Locale.ROOT));
        return "lesson".equals(id) ? some(n, "a lesson", "lessons") : "potion".equals(id) ? some(n, "a potion", "potions") : n + " " + id;
    }

    private String hurts(double share, List<Integer> to, boolean each) {
        List<Integer> v = new ArrayList<>();
        int sum = 0;
        for (int s : to) {
            v.add(Math.min(unit(s).hp - 1, Stats.round(share * unit(s).maxHp)));
            sum += v.get(v.size() - 1);
        }
        if (each) return "Everyone loses some health, " + sum + " in all.";
        return the(to) + (to.size() == 1 ? " loses " + sum : " lose " + v.get(0) + " and " + v.get(1)) + " health.";
    }

    private String mana(double share, List<Integer> to, boolean each) {
        String who = each ? "Everyone starts" : the(to) + (to.size() == 1 ? " starts" : " start");
        double left = j.k.START_MANA + share;
        return who + " the next fight " + (left <= 0 ? "with no mana." : share < 0 ? "with less mana." : "with more mana.");
    }

    private String status(boolean chill, List<Integer> to, boolean each) {
        if (!chill) return (each ? "Everyone's" : the(to) + "'s") + " first roll next fight is the worse of two dice, minus " + j.k.STAGGER_OFF + ".";
        return (each ? "Everyone is" : the(to) + (to.size() == 1 ? " is" : " are")) + " cold in the next fight: 1 to 4 less on every roll for " + (int) j.n("CHILL") + " turns.";
    }

    private String fewer(int n) {
        int held = Math.min(n, j.purse().dice());
        if (held == 0) return "The road holds no dice now, so nothing changes.";
        return held == 1 ? "The road loses a die, so one fewer enemy grows stronger." : "The road loses " + held + " dice, so " + held + " fewer enemies grow stronger.";
    }

    private static String after(List<String> sentences) {
        if (sentences.isEmpty()) return "you lose nothing.";
        String s = String.join(" ", sentences);
        return Character.toLowerCase(s.charAt(0)) + s.substring(1);
    }

    // ================================================================================= an event's answer

    private static List<Word> costs(Events.Answer a) {
        List<Word> out = new ArrayList<>();
        for (Map.Entry<String, Integer> x : a.pay().entrySet()) out.add(Word.of(x.getKey(), -x.getValue()));
        return out;
    }

    private int need(Events.Check c) {
        return c.dc() - j.k.BONUS;
    }

    /** What an answer does, before it is taken: a sure one whole; for a roll what it needs, and what a success and a failure bring. */
    String answer(Events.Answer a, int roller) {
        String cost = a.pay().isEmpty() ? "" : String.join(" ", does(costs(a), -1, -1, false)).replaceFirst("^You lose", "It costs you") + " ";
        if (a.check() == null) return cost + (a.does().isEmpty() ? "Nothing happens." : String.join(" ", does(a.does(), -1, -1, false)));
        String well = after(does(a.outcomes().get(Dice.HIT), roller, -1, false)), badly = after(does(a.outcomes().get(Dice.MISS), roller, -1, false));
        return cost + (a.check().opposed() ? "You both roll a die. Yours is as high or higher: " : "Roll " + need(a.check()) + " or more: ") + well + " Lower: " + badly;
    }

    /** The second look at an answer that rolls: the best, a near miss, and who rolls two dice. */
    List<String> more(Events.Answer a, int roller) {
        if (a.check() == null) return List.of();
        List<String> out = new ArrayList<>();
        boolean both = a.check().opposed();
        int need = both ? 0 : need(a.check()), top = Dice.critFrom(j.k, unit(roller));
        out.add((top < 20 ? top + " to 20: " : "20: ") + after(does(a.outcomes().get(Dice.CRIT), roller, -1, false)));
        out.add((both ? "Lower by " + j.k.GRAZE + " or less: " : need - j.k.GRAZE + " to " + (need - 1) + ": ") + after(does(a.outcomes().get(Dice.GRAZE), roller, -1, false)));
        List<String> good = new ArrayList<>();
        for (Unit u : j.party()) if (u.hp > 0 && Events.fits(u, a.check().fits())) good.add("the " + u.name);
        if (!good.isEmpty()) out.add(capital(all(good)) + (good.size() == 1 ? " rolls" : " roll") + " two dice and keep" + (good.size() == 1 ? "s" : "") + " the better.");
        if (a.outcomes().stream().flatMap(List::stream).anyMatch(w -> w.d().equals("find") && w.name() == null)) out.add(finds());
        if (!Events.fits(unit(roller), a.check().fits())) {
            boolean shares = java.util.stream.Stream.of(Dice.GRAZE, Dice.MISS).flatMap(d -> a.outcomes().get(d).stream()).anyMatch(Word::cost);
            out.add("Somebody else may help: 1 to " + (int) j.n("HELP") + " more on the die" + (shares ? ", but the helper pays too if it goes wrong." : "."));
        }
        return List.copyOf(out);
    }

    // ================================================================================= ways, places, the night

    /** What a won fight behind a way gives. */
    private String prize(String pay, String find, boolean elite) {
        List<String> gets = new ArrayList<>();
        int gold = (int) j.n(elite ? "PAY_ELITE" : "PAY_FIGHT"), n = pay == null ? 0 : (int) j.n("N_" + pay.toUpperCase(java.util.Locale.ROOT));
        if ("gold".equals(pay)) gold += n;
        String found = find == null ? null : found(find);
        if (found != null && found.endsWith(" gold")) {
            gold += Integer.parseInt(found.substring(0, found.indexOf(' ')));
            found = "";
        }
        gets.add(gold + " gold");
        if ("food".equals(pay)) gets.add(n + " food");
        if ("potion".equals(pay)) gets.add(some(n, "a potion", "potions"));
        if (elite && !"".equals(found)) gets.add(found == null ? "something useful" : found);
        boolean lesson = "lesson".equals(pay) || elite && j.n("E_LESSON") > 0;
        if (lesson) gets.add("a lesson");
        return "You win " + all(gets) + (lesson ? ": one card goes a step further." : ".");
    }

    String fight(String pay) {
        return "A fight. " + prize(pay, null, false);
    }

    String elite(String find) {
        return "A hard fight: one enemy is stronger. " + prize(null, find, true);
    }

    String cart() {
        return "Everything costs less at this cart: a potion is " + Stats.round(j.n("P_POTION") * (1.0 - j.priceCut()) * (1.0 - j.n("CART_CUT"))) + " gold, not "
                + Stats.round(j.n("P_POTION") * (1.0 - j.priceCut())) + ".";
    }

    String kneel() {
        return mends(j.n("SHRINE"), j.standing());
    }

    String bowl() {
        return "You get " + (int) j.n("BOWL") + " gold. " + dice((int) j.n("BOWL_DIE"));
    }

    String shrine() {
        int v = mended(j.n("SHRINE"), j.standing());
        return (v == 0 ? "Kneel to mend (nobody is hurt now)" : "Kneel and get " + v + " health back between you") + ", or take " + (int) j.n("BOWL") + " gold from the bowl.";
    }

    /** A chest of the camp, a seam, a ledge: what it holds, and what the hand may set off. */
    String thing(String place, List<Word> holds, int need) {
        String what = String.join(" ", does(holds, -1, -1, false));
        String holding = what.startsWith("You get ") ? "Holds " + what.substring(8) : what;
        return switch (place) {
            case "camp" -> holding + " Roll under " + (int) j.n("QUIET") + " and they hear you" + good(j.book.places.get(place).light(), "", " rolls two dice", " roll two dice") + ".";
            case "seam" -> holding + " It takes " + some(need, "one more good swing", "more good swings") + good(j.book.places.get(place).strong(), "'s", " counts twice", " count twice") + ".";
            case "stones" -> what.startsWith("You get ") ? "Sing it back and you get " + what.substring(8) : what;
            case "fox" -> what.startsWith("You get ") ? "Keep up with the fox and you get " + what.substring(8) : what;
            default -> what.startsWith("You get ") ? "Climb here and you get " + what.substring(8) : what;
        };
    }

    /** What lies where somebody lives who is awake. */
    String den(List<Word> holds) {
        String what = String.join(" ", does(holds, -1, -1, false));
        return "Wolves live in here, and they are awake." + (what.startsWith("You get ") ? " Beat them and you get " + what.substring(8) : " " + what);
    }

    /** "; the Tank's and the Warrior's count twice": those of the band whose class a place names, if any is here. */
    private String good(List<String> classes, String of, String one, String many) {
        List<String> names = new ArrayList<>();
        for (Unit u : j.party()) if (classes.contains(u.name)) names.add("the " + u.name + of);
        return names.isEmpty() ? "" : "; " + all(names) + (names.size() == 1 ? one : many);
    }

    String task(Journey.Task t) {
        return switch (t) {
            case COOK -> "It costs 1 food. After tomorrow's first won fight each of you gets " + range(j.n("COOK")) + " health back.";
            case TRAIN -> "One hero takes a card it holds a step further.";
            case SHARPEN -> "In every fight tomorrow each hero's first roll takes the better of two dice.";
            case SCOUT -> "Tomorrow's signposts show who waits down each way. The next enemies will not see you, so you can strike first.";
            case WATCH -> "The road gains no die tonight, so one fewer enemy grows stronger.";
            case TALK -> "Two heroes sit together. In every fight tomorrow each has " + some((int) j.n("TALK"), "a flip more, to turn a bad die over.", "more flips, to turn bad dice over.");
            default -> "Sleep mends all the hero lacks, and gives " + some((int) j.n("SLEEP_FLIP"), "a flip", "flips") + " more for tomorrow.";
        };
    }

    /** What a task does if this hero takes it. */
    String task(Journey.Task t, int seat) {
        if (t == Journey.Task.SLEEP) {
            Unit u = unit(seat);
            int v = Stats.round(j.n("SLEEP") * (u.maxHp - u.hp));
            String flip = some((int) j.n("SLEEP_FLIP"), "a flip", "flips") + " more for tomorrow, to turn a bad die over.";
            return v == 0 ? "The " + u.name + " is not hurt. Sleep still gives " + flip : "The " + u.name + " gets " + v + " health back, and " + flip;
        }
        if (t != Journey.Task.TRAIN) return task(t);
        List<String> steps = new ArrayList<>();
        for (String c : j.run().learnable(seat)) steps.add(c + " " + "I II III".split(" ")[j.run().cards(seat).get(c)]);
        if (steps.isEmpty()) return "The " + unit(seat).name + " holds no card that can grow.";
        String more = steps.size() > 3 ? " (and " + (steps.size() - 3) + " more)" : "";
        return "The " + unit(seat).name + " can learn " + all(steps.subList(0, Math.min(3, steps.size()))).replace(" and ", " or ") + more + ".";
    }

    String ware(Journey.Ware w) {
        return switch (w) {
            case POTION -> "Drink it when you like: one hero gets " + range(j.k.POTION) + " health back.";
            case FOOD -> "For the pot by the fire: a meal mends the whole band after a fight.";
            case REDRAW -> "It deals a card offer again, once, when you like none of the cards.";
        };
    }
}
