package dev.fragment.rpg.rules;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * What a thing on the road does, at a glance (Angel, Dec 25: "theres to much words"): a number and the word its picture stands for, "+30 gold",
 * "-6 health"; and what the next fight begins with, "next fight they strike first". No sentence where a number does, no percentage, and always this
 * band's real numbers. They are built from the rules' own words ({@link Word}), so that a number that moves moves here too. What has happened
 * already is not told: its numbers go by themselves, with their pictures, and only what cannot be seen is said (done).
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

    /** "+48 health", all of theirs together. */
    String mends(double share, List<Integer> seats) {
        int v = mended(share, seats);
        return v == 0 ? "nobody is hurt" : "+" + v + " health";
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

    /** "+30 gold", "-1 food", "+2 potions". */
    private static String some(int n, String one, String many) {
        return (n < 0 ? "-" : "+") + Math.abs(n) + " " + (Math.abs(n) == 1 ? one : many);
    }

    static String capital(String s) {
        return s.isEmpty() ? s : Character.toUpperCase(s.charAt(0)) + s.substring(1);
    }

    /** One line of it: "+30 gold, +1 potion." Null for nothing to say. */
    static String line(String said) {
        return said.isEmpty() ? null : capital(said) + ".";
    }

    /** What a die of the road is to him: one enemy ahead that is stronger. */
    static String strong(int n) {
        return some(n, "strong enemy", "strong enemies") + " ahead";
    }

    /**
     * What words do: what comes and goes at once, then what the next fight begins with, "+20 gold, next fight +1 Wolf, they strike first"; empty for
     * nothing. A cost falls on the roller and the helper; a find that is not drawn yet is "a find". done: they are said as they happen, and what
     * changes with a number of its own is not said again, nor what {@link Journey#word} says by itself (no card for a lesson, a price that was not paid).
     */
    String does(List<Word> words, int roller, int helper, boolean done) {
        List<String> now = new ArrayList<>(), next = new ArrayList<>();
        does(words, roller, helper, done, now, next);
        if (!next.isEmpty()) now.add("next fight " + String.join(", ", next));
        return String.join(", ", now);
    }

    private void does(List<Word> words, int roller, int helper, boolean done, List<String> now, List<String> next) {
        List<Integer> up = new ArrayList<>();
        for (int s = 0; s < j.party().size(); s++) if (unit(s).hp > 0) up.add(s);
        for (Word w : words) {
            boolean each = "each".equals(w.who());
            List<Integer> to = new ArrayList<>();
            if (each) to = up;
            else for (int s : new int[]{roller, w.cost() ? helper : -1}) if (s >= 0 && unit(s).hp > 0) to.add(s);
            switch (w.d()) {
                case "ways" -> now.add(w.n() == 1 ? "+1 way at the next fork" : "+1 way at the next " + w.n() + " forks");
                case "view" -> {
                    now.add("the next fork hides nothing");
                    next.add("you can strike first");
                }
                case "price" -> now.add("next trader: a potion is " + Stats.round(j.n("P_POTION") * (1.0 - w.share())) + " gold, not " + (int) j.n("P_POTION"));
                case "late" -> now.add("tonight's fire heals less");
                case "caught" -> next.add("they strike first");
                case "unseen" -> next.add("you can strike first");
                case "elite" -> next.add("+1 strong enemy");
                case "join" -> next.add("+1 " + w.name());
                case "edge" -> next.add(who(to, each, "your first rolls take", "takes", "take") + " the best of two dice" + (each ? "" : " first"));
                case "mana" -> {
                    double left = j.k.START_MANA + w.share();
                    next.add(who(to, each, "you start", "starts", "start") + (left <= 0 ? " with no mana" : w.share() < 0 ? " with less mana" : " with more mana"));
                }
                case "status" -> next.add(who(to, each, "you start", "starts", "start") + ("chill".equals(w.name()) ? " chilled" : " staggered"));
                case "lesson" -> {
                    if (!done) now.add(j.lessons().isEmpty() ? "+1 potion" : "1 card goes a step up");          // (done: the cards themselves come)
                }
                case "pay_or" -> {
                    if (done) continue;
                    if (j.purse().gold() >= w.n()) now.add("-" + w.n() + " gold");
                    else does(w.orElse(), roller, helper, false, now, next);
                }
                case "gold", "food", "potion", "redraw", "find", "heal", "hurt", "flip", "dice" -> {
                    if (!done) now.add(number(w, to));
                }
                default -> throw new IllegalStateException("no word is " + w.d());
            }
        }
    }

    /** What changes with a number of its own, which goes by with its picture as it happens. */
    private String number(Word w, List<Integer> to) {
        return switch (w.d()) {
            case "gold" -> some(w.n(), "gold", "gold");
            case "food" -> some(w.n(), "food", "food");
            case "potion" -> some(w.n(), "potion", "potions");
            case "redraw" -> some(w.n(), "torn page", "torn pages");
            case "find" -> w.name() == null ? "a find" : found(w.name());
            case "heal" -> mends(w.share(), to);
            case "hurt" -> {
                int sum = 0;
                for (int s : to) sum += Math.min(unit(s).hp - 1, Stats.round(w.share() * unit(s).maxHp));
                yield "-" + sum + " health";
            }
            case "flip" -> some(w.n(), "flip", "flips") + " each";
            default -> {
                int n = Math.max(w.n(), -j.purse().dice());         // (no more than the road holds)
                yield n == 0 ? "no strong enemy is ahead" : strong(n);
            }
        };
    }

    /** "you start" of the whole band; "the Mage starts", "the Mage and the Tank start". */
    private String who(List<Integer> to, boolean each, String you, String one, String many) {
        if (each) return you;
        List<String> names = new ArrayList<>();
        for (int s : to) names.add("the " + unit(s).name);
        return all(names) + " " + (names.size() == 1 ? one : many);
    }

    /** What a find is: "+18 gold", "+1 torn page". */
    String found(String id) {
        return does(j.book.finds.get(id).does(), -1, -1, false);
    }

    /** Whatever a find may be, for the second look: "A find: +1 potion, +1 food, +18 gold or +1 torn page." */
    private String finds() {
        List<String> all = new ArrayList<>();
        for (String id : j.book.finds.keySet()) all.add(found(id));
        return "A find: " + all(all).replace(" and ", " or ") + ".";
    }

    /** What a fork's fight pays besides its gold: "35 gold", "2 food", "2 potions", "a card step". */
    String pay(String id) {
        int n = (int) j.n("N_" + id.toUpperCase(java.util.Locale.ROOT));
        return switch (id) {
            case "lesson" -> some(n, "card step", "card steps");
            case "potion" -> some(n, "potion", "potions");
            default -> "+" + n + " " + id;
        };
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

    private static String or(String said) {
        return said.isEmpty() ? "nothing lost" : said;
    }

    /** What an answer does, before it is taken: a sure one whole; for a roll what it brings, and what it costs if the die falls short of the number it shows. */
    String answer(Events.Answer a, int roller) {
        List<Word> all = costs(a);
        if (a.check() == null) {
            all.addAll(a.does());
            String said = line(does(all, -1, -1, false));
            return said == null ? "Nothing happens." : said;
        }
        all.addAll(a.outcomes().get(Dice.HIT));
        return capital(or(does(all, roller, -1, false))) + ". If not: " + or(does(a.outcomes().get(Dice.MISS), roller, -1, false)) + ".";
    }

    /** The second look at an answer that rolls: the best, a near miss, and who rolls two dice. */
    List<String> more(Events.Answer a, int roller) {
        if (a.check() == null) return List.of();
        List<String> out = new ArrayList<>();
        boolean both = a.check().opposed();
        int need = both ? 0 : need(a.check()), top = Dice.critFrom(j.k, unit(roller));
        out.add((top < 20 ? top + " to 20: " : "20: ") + or(does(a.outcomes().get(Dice.CRIT), roller, -1, false)) + ".");
        out.add((both ? "Up to " + j.k.GRAZE + " under: " : need - j.k.GRAZE + " to " + (need - 1) + ": ") + or(does(a.outcomes().get(Dice.GRAZE), roller, -1, false)) + ".");
        List<String> good = new ArrayList<>();
        for (Unit u : j.party()) if (u.hp > 0 && Events.fits(u, a.check().fits())) good.add("the " + u.name);
        if (!good.isEmpty()) out.add("Best of two dice: " + all(good) + ".");
        if (a.outcomes().stream().flatMap(List::stream).anyMatch(w -> w.d().equals("find") && w.name() == null)) out.add(finds());
        if (!Events.fits(unit(roller), a.check().fits())) out.add("A helper adds 1 to " + (int) j.n("HELP") + ", and pays too.");
        return List.copyOf(out);
    }

    // ================================================================================= ways, places, the night

    /** What a won fight behind a way gives. */
    private String prize(String pay, String find, boolean elite) {
        List<String> gets = new ArrayList<>();
        int gold = (int) j.n(elite ? "PAY_ELITE" : "PAY_FIGHT");
        if ("gold".equals(pay)) gold += (int) j.n("N_GOLD");
        String found = find == null ? null : found(find);
        if (found != null && found.endsWith(" gold")) {
            gold += Integer.parseInt(found.substring(1, found.indexOf(' ')));
            found = "";
        }
        gets.add("+" + gold + " gold");
        if (pay != null && !"gold".equals(pay)) gets.add(pay(pay));
        if (elite && !"".equals(found)) gets.add(found == null ? "a find" : found);
        if (elite && j.n("E_LESSON") > 0) gets.add(some((int) j.n("E_LESSON"), "card step", "card steps"));
        return String.join(", ", gets) + ".";
    }

    /** "Wolf x2, Spider. ": who waits, where the way shows it. */
    private static String waits(List<Unit> foes) {
        if (foes == null) return "";
        java.util.Map<String, Integer> n = new java.util.LinkedHashMap<>();
        for (Unit u : foes) n.merge(u.name, 1, Integer::sum);
        List<String> all = new ArrayList<>();
        for (Map.Entry<String, Integer> e : n.entrySet()) all.add(e.getValue() == 1 ? e.getKey() : e.getKey() + " x" + e.getValue());
        return String.join(", ", all) + ". ";
    }

    String fight(String pay, List<Unit> foes) {
        return waits(foes) + prize(pay, null, false);
    }

    String elite(String find, List<Unit> foes) {
        return (foes == null ? "1 strong enemy. " : waits(foes)) + prize(null, find, true);
    }

    String cart() {
        return "Cheap: a potion is " + Stats.round(j.n("P_POTION") * (1.0 - j.priceCut()) * (1.0 - j.n("CART_CUT"))) + " gold, not "
                + Stats.round(j.n("P_POTION") * (1.0 - j.priceCut())) + ".";
    }

    String kneel() {
        return line(mends(j.n("SHRINE"), j.standing()));
    }

    String bowl() {
        return "+" + (int) j.n("BOWL") + " gold, " + strong((int) j.n("BOWL_DIE")) + ".";
    }

    String shrine() {
        String gold = "+" + (int) j.n("BOWL") + " gold";
        return mended(j.n("SHRINE"), j.standing()) == 0 ? gold + ". Nobody is hurt now." : mends(j.n("SHRINE"), j.standing()) + ", or " + gold + ".";
    }

    /** A chest of the camp, a seam, a ledge: what it holds, and what the hand may set off. */
    String thing(String place, List<Word> holds, int need) {
        String what = line(does(holds, -1, -1, false));
        return switch (place) {
            case "camp" -> what + " Under " + (int) j.n("QUIET") + " they hear you.";
            case "seam" -> what + " Takes " + need + (need == 1 ? " good swing." : " good swings.");
            default -> what;
        };
    }

    /** What lies where somebody lives who is awake. */
    String den(List<Word> holds) {
        return "Wolves live here. " + line(does(holds, -1, -1, false));
    }

    String task(Journey.Task t) {
        return switch (t) {
            case COOK -> "-1 food. After tomorrow's first win: +" + range(j.n("COOK")) + " health each.";
            case TRAIN -> "1 card goes a step up.";
            case SHARPEN -> "Tomorrow: first rolls take the best of two dice.";
            case SCOUT -> "Tomorrow: forks hide nothing, and you can strike first.";
            case WATCH -> "No new strong enemy tomorrow.";
            case TALK -> "Two talk: " + some((int) j.n("TALK"), "flip", "flips") + " each in tomorrow's fights.";
            default -> "All health back, " + some((int) j.n("SLEEP_FLIP"), "flip", "flips") + ".";
        };
    }

    /** What a task does if this hero takes it. */
    String task(Journey.Task t, int seat) {
        if (t == Journey.Task.SLEEP) {
            Unit u = unit(seat);
            int v = Stats.round(j.n("SLEEP") * (u.maxHp - u.hp));
            return (v == 0 ? "" : "+" + v + " health, ") + some((int) j.n("SLEEP_FLIP"), "flip", "flips") + ".";
        }
        if (t != Journey.Task.TRAIN) return task(t);
        List<String> steps = new ArrayList<>();
        for (String c : j.run().learnable(seat)) steps.add(c);
        if (steps.isEmpty()) return "No card can grow yet.";
        int more = steps.size() - 2;
        return more <= 0 ? capital(all(steps).replace(" and ", " or ")) + "." : steps.get(0) + ", " + steps.get(1) + " or " + more + " more.";
    }

    String ware(Journey.Ware w) {
        return switch (w) {
            case POTION -> "+" + range(j.k.POTION) + " health for one hero.";
            case FOOD -> "For a meal at the fire.";
            case REDRAW -> "Shows you other cards, once.";
        };
    }
}
