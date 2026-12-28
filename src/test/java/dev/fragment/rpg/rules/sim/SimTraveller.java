package dev.fragment.rpg.rules.sim;

import dev.fragment.rpg.rules.CardRun;
import dev.fragment.rpg.rules.Cards;
import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Events;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.JourneyLog;
import dev.fragment.rpg.rules.Met;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.RoadBook;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.Word;
import dev.fragment.rpg.rules.growth.Treasure;
import dev.fragment.rpg.stage.Road;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import java.util.function.Supplier;
import java.util.function.UnaryOperator;

/**
 * The simulated player of a journey, a port of the model's (road_d20.py, "the simulated player"): what a thing is worth to it,
 * one being the band's whole health, and its hands and feet. It sees only what a player sees, through {@link Journey}'s
 * records; its fights are {@link SimPlayer}'s. A test helper, never game code. Sums run in the model's order, and the first of
 * equals wins, so that it chooses alike.
 */
public final class SimTraveller {
    private final Rules k;
    private final SimPlayer fights;
    private final RoadBook book = RoadBook.defaults();
    private final Events events = Events.defaults();
    private final Cards cards = Cards.defaults();
    /** The run's log (the model's lines), or null; every roll's listener, a new one a fight, or null. */
    public Consumer<String> log;
    public Supplier<FightLog> rolls;
    /** To measure: who sits in the player's place for the fight that is met, given the player; or null. */
    public java.util.function.BiFunction<Journey.Meeting, Player, Player> seat;
    /** Laid on the journey after every single call, for the tests: what it gives back is played on (a journey saved and read back, say). */
    public UnaryOperator<Journey> each;
    /** To measure what things are worth: stations it never uses itself, and what is laid on the journey every night for nothing ({@link #given}). */
    public final java.util.Set<Journey.Task> shut = java.util.EnumSet.noneOf(Journey.Task.class);
    public String gift;
    /** The picks go through the stage's road, as the player's do (Road.picks). */
    public boolean byRoad;
    /** (GROWTH) The band is on foot and is asked hero by hero (Journey.first), as the model's _hero_by_hero has it: whom it goes to next, and who was asked last. */
    public boolean foot;
    private boolean goes;
    private int asked;
    private Journey j;

    public SimTraveller(Rules k, RulesData data) {
        this.k = k;
        fights = new SimPlayer(k, data);
    }

    private double n(String key) {
        double v = k.RD.get(key, Double.NaN);
        if (Double.isNaN(v)) throw new IllegalStateException("no RD." + key);
        return v;
    }

    /** From where the journey stands to its end. */
    public Journey play(Journey journey) {
        j = journey;
        while (j.step() != Journey.Step.OVER) step(j);
        return j;
    }

    /** What the step the journey is at asks, all of it (a whole night, a whole stay in a place); the journey to go on with. */
    public Journey step(Journey journey) {
        j = journey;
        if (j.step() != Journey.Step.PICK) goes = false;
        if (j.step() != Journey.Step.PICK && j.step() != Journey.Step.FIGHT) while (j.chest() != null) pickThing();
        switch (j.step()) {
            case WALK -> {
                drinks();
                meet();
            }
            case FORK -> did(j.take(pickWay()));
            case FIGHT -> {
                Player p = seat == null ? fights : seat.apply(j.meeting(), fights);
                Fight f = j.fight(rolls == null ? null : rolls.get());
                f.play(p);
                did(j.fought(f));
            }
            case PLACE -> place();
            case EVENT -> answer();
            case PICK -> pick();
            case NIGHT -> night();
            default -> throw new IllegalStateException();
        }
        return j;
    }

    /** A call was made. */
    private void did(Journey.Told t) {
        if (told != null) told.accept(t);
        if (each != null) j = each.apply(j);
    }

    /** Every call's answer, for the tests; or null. */
    public Consumer<Journey.Told> told;

    // ---- worth

    private int at() {
        return j.where().passed();
    }

    private RoadBook.Stop stop(int at) {
        return book.stops.get(at % book.stops.size());
    }

    private int stops() {
        return book.lands.size() * book.stops.size();
    }

    private int leftToday() {
        int here = at() % book.stops.size(), c = 0;
        if (book.stops.get(here).stop().equals("boss")) return 0;
        while (here + c + 1 < book.stops.size() && book.stops.get(here + c + 1).day() == book.stops.get(here).day()) c++;
        return c;
    }

    private double dayWorth() {
        return n("DAY" + Math.min(2, leftToday()));
    }

    private double part(int seat) {
        int whole = 0;
        for (Unit p : j.party()) whole += p.maxHp;
        return j.party().get(seat).maxHp / (double) whole;
    }

    private static double lacks(Unit p) {
        return 1.0 - p.hp / (double) p.maxHp;
    }

    /** Potions up to S_POTIONS; (THINGS) as many as the belt has room for. */
    private int potionsWanted() {
        return Math.max(0, Math.min((int) n("S_POTIONS") - j.purse().potions(), k.things() ? j.room() : 99));
    }

    private double wants() {
        double g = 0.0;
        g += potionsWanted() * n("P_POTION");
        g += j.purse().food() < n("S_FOOD") ? n("P_FOOD") : 0.0;
        g += j.purse().redraws() < 1 ? n("P_REDRAW") : 0.0;
        return g;
    }

    private double gold(double amount) {
        int have = j.purse().gold();
        if (amount >= 0) {
            double used = Math.min(amount, Math.max(0.0, wants() - have));
            return n("W_GOLD") * used + n("W_IDLE") * (amount - used);
        }
        double lost = Math.min(-amount, have), idle = Math.min(lost, Math.max(0.0, have - wants()));
        return -(n("W_IDLE") * idle + n("W_GOLD") * (lost - idle));
    }

    private double stepWorth() {
        return n("W_STEP") * (1.0 - at() / (double) stops());
    }

    private double find(String id) {
        if (id != null) return worth(book.finds.get(id).does(), -1, -1);
        double v = 0.0, tot = 0.0;
        for (RoadBook.Find f : book.finds.values()) {
            v += f.w() * worth(f.does(), -1, -1);
            tot += f.w();
        }
        return v / tot;
    }

    private static Word word(String d, int n) {
        return new Word(d, n, 0.0, null, null, List.of());
    }

    private List<Integer> heroes() {
        List<Integer> out = new ArrayList<>();
        for (int s = 0; s < j.party().size(); s++) if (j.party().get(s).hero) out.add(s);
        return out;
    }

    private List<Integer> standing() {
        List<Integer> out = new ArrayList<>();
        for (int s = 0; s < j.party().size(); s++) if (j.party().get(s).hp > 0) out.add(s);
        return out;
    }

    private double worth(List<Word> words, int seat, int helper) {
        double v = 0.0;
        int food = j.purse().food(), pots = j.purse().potions();
        for (Word w : words) {
            List<Integer> to = new ArrayList<>();
            boolean cost = w.d().equals("hurt") || w.d().equals("status") || w.d().equals("mana") && w.share() < 0;
            if ("each".equals(w.who())) to = standing();
            else for (int s : new int[]{seat, cost ? helper : -1}) if (s >= 0 && j.party().get(s).hp > 0) to.add(s);
            switch (w.d()) {
                case "gold" -> v += gold(w.n());
                case "food" -> {
                    if (w.n() > 0) {
                        v += food < n("S_FOOD") ? n("W_FOOD") : food < k.FOOD_MAX ? n("W_SPARE") : 0.0;
                        food++;
                    } else if (food > 0) {
                        food--;
                        v -= food < n("S_FOOD") ? n("W_FOOD") : n("W_SPARE");
                    }
                }
                case "potion" -> {
                    for (int i = 0; i < w.n(); i++) {
                        if (k.things() && pots >= j.room() + j.purse().potions()) {          // (THINGS) a full belt: it comes as gold
                            v += gold(n("OLD"));
                            continue;
                        }
                        v += pots < n("S_POTIONS") ? n("W_POTION") : pots < k.POTIONS_MAX ? n("W_SPARE") : 0.0;
                        pots++;
                    }
                }
                case "find" -> v += find(w.name());
                case "view" -> v += n("W_UNSEEN") + n("W_SHOWN");
                case "heal" -> {
                    for (int s : to) v += dayWorth() * Math.min(w.share(), lacks(j.party().get(s))) * part(s);
                }
                case "hurt" -> {
                    for (int s : to) v -= dayWorth() * w.share() * part(s);
                }
                case "mana" -> {
                    for (int s : to) v += n("W_MANA") * (w.share() / 0.25) / j.party().size();
                }
                case "flip" -> {
                    for (int s : to) v += j.party().get(s).hero ? n("W_FLIP") * w.n() : 0.0;
                }
                case "dice" -> v -= n("W_DIE") * (w.n() > 0 ? w.n() : -Math.min(-w.n(), j.purse().dice()));
                case "ways" -> v += n("W_WAY") * w.n();
                case "caught" -> v -= n("W_CAUGHT");
                case "unseen" -> v += n("W_UNSEEN");
                case "elite" -> v -= n("W_ELITE");
                case "join" -> v -= n("W_JOIN");
                case "edge" -> {
                    for (int s : to) v += n("W_EDGE");
                }
                case "status" -> {
                    for (int s : to) v -= n("W_STATUS");
                }
                case "redraw" -> v += n("W_REDRAW") * w.n();
                case "lesson" -> v += j.lessons().isEmpty() ? n("W_POTION") : stepWorth();
                case "price" -> v += w.share() * n("W_GOLD") * Math.min(j.purse().gold(), wants());
                case "late" -> v -= late();
                case "pay_or" -> v += j.purse().gold() >= w.n() ? gold(-w.n()) : worth(w.orElse(), seat, helper);
                default -> throw new IllegalStateException(w.d());
            }
        }
        return v;
    }

    private double late() {
        double lack = 0.0;
        for (int s = 0; s < j.party().size(); s++) lack += lacks(j.party().get(s)) * part(s);
        return (n("DUSK") - n("LATE")) * Math.min(1.0, lack + 0.15 * leftToday());
    }

    // ---- what a fight costs

    private double fightCost(boolean elite, Met met) {
        double c = n(elite ? "C_ELITE" : "C_FIGHT");
        c *= met == Met.AMBUSH ? n("M_AMBUSH") : met == Met.CAUGHT ? n("M_CAUGHT") : 1.0;
        double risk = n("R_LOSS") * Math.max(0.0, n("R_FROM") - (Run.share(j.party()) - c));
        return c * dayWorth() + risk;
    }

    private double creepOdds(RoadBook.Doing doing) {
        if (doing != null) return doing.creep();
        double v = 0.0, tot = 0.0;
        for (RoadBook.Doing d : book.doings) {
            v += d.w() * d.creep();
            tot += d.w();
        }
        return v / tot;
    }

    /** {what a pack costs if it creeps up, if it walks up}. */
    private double[] metCost(boolean elite, RoadBook.Doing doing, Double scatter) {
        double p = creepOdds(doing), seen = fightCost(elite, Met.SEEN), caught = fightCost(elite, Met.CAUGHT);
        double unseen = scatter == null ? fightCost(elite, Met.AMBUSH) : -scatter;
        return new double[]{p * unseen + (1.0 - p) * (n("S_SPOT") * caught + (1.0 - n("S_SPOT")) * seen), seen};
    }

    // ---- potions, a pack in sight, a fork

    private void drinks() {
        while (j.purse().potions() > k.DRINK_KEEP) {
            int best = -1;
            for (int s : standing()) if (best < 0 || share(s) < share(best)) best = s;
            if (j.party().get(best).hp >= k.DRINK_BELOW * j.party().get(best).maxHp) break;
            did(j.drink(best));
        }
    }

    private double share(int s) {
        return j.party().get(s).hp / (double) j.party().get(s).maxHp;
    }

    private static int hardest(List<Unit> foes) {
        int best = 0;
        for (int i = 0; i < foes.size(); i++) {
            if (Math.max(foes.get(i).power, foes.get(i).magic) > Math.max(foes.get(best).power, foes.get(best).magic)) best = i;
        }
        return best;
    }

    private void meet() {
        Journey.Ahead a = j.ahead();
        if (!a.kind().pack()) {
            did(j.arrive());
            return;
        }
        if (a.may().equals(List.of(Met.CAUGHT))) did(j.arrive(Met.CAUGHT, -1, -1));
        else if (a.unseen()) did(j.arrive(Met.AMBUSH, hardest(a.foes()), standing().get(0)));
        else if (!a.may().contains(Met.AMBUSH)) did(j.arrive(Met.SEEN, -1, -1));
        else {
            RoadBook.Doing d = book.doing(a.doing());
            double[] c = metCost(a.kind() == Journey.Kind.ELITE, d, a.weak() ? gold(n("SCATTER_PAY") * n("PAY_FIGHT")) - gold(n("PAY_FIGHT")) : null);
            if (c[0] >= c[1]) did(j.arrive(Met.SEEN, -1, -1));
            else if (j.rng.unit() < d.creep()) did(j.arrive(Met.AMBUSH, hardest(a.foes()), standing().get(0)));
            else did(j.arrive(j.rng.unit() < n("S_SPOT") ? Met.CAUGHT : Met.SEEN, -1, -1));
        }
    }

    /** Which pay or find a way's words name ("35 gold", "2 potions", "a torn page (...)"): the id whose sign stands in them. */
    private static String idOf(String words, String... signs) {
        for (String s : signs) if (words != null && words.contains(s.substring(0, s.indexOf('=')))) return s.substring(s.indexOf('=') + 1);
        return null;
    }

    private double wayWorth(Journey.Way w, boolean shown) {
        switch (w.kind()) {
            case FIGHT, ELITE -> {
                boolean elite = w.kind() == Journey.Kind.ELITE;
                double v;
                if (elite) {
                    v = gold(n("PAY_ELITE")) + find(shown ? idOf(w.find(), "gold=purse", "food=food", "potion=potion", "page=page") : null);
                    if (n("E_LESSON") > 0) v += worth(List.of(word("lesson", (int) n("E_LESSON"))), -1, -1);
                } else {
                    String pay = idOf(w.pay(), "gold=gold", "food=food", "potion=potion", "lesson=lesson");
                    v = gold(n("PAY_FIGHT")) + worth(List.of(word(pay, (int) n("N_" + pay.toUpperCase(java.util.Locale.ROOT)))), -1, -1);
                }
                RoadBook.Doing d = null;
                if (shown) for (RoadBook.Doing x : book.doings) if (x.line().equals(w.doingLine())) d = x;
                double[] c = metCost(elite, d, null);
                return v - Math.min(c[0], c[1]);
            }
            case PLACE -> {
                return new Plan(w.id()).start();
            }
            case EVENT -> {
                if (shown) return eventWorth(w.id());
                double v = 0.0;
                List<String> left = j.eventsLeft();
                for (String e : left) v += eventWorth(e);
                return v / left.size();
            }
            case TRADER -> {
                return cart();
            }
            default -> {
                return Math.max(shrine("kneel"), shrine("bowl"));
            }
        }
    }

    private int pickWay() {
        Journey.Fork f = j.fork();
        int best = 0;
        double most = 0.0;
        StringBuilder b = new StringBuilder("    worth");
        for (int i = 0; i < f.ways().size(); i++) {
            double v = wayWorth(f.ways().get(i), f.shown());
            b.append(' ').append(Fmt.f(v, 0, 3));
            if (i == 0 || v > most) {
                best = i;
                most = v;
            }
        }
        if (log != null) log.accept(b.toString());
        return best;
    }

    // ---- in a place

    private double cart() {
        double cut = n("CART_CUT"), gold = j.purse().gold(), v = 0.0;
        // an event's cut on the next trader's prices cannot be seen before the cart stands there: its price() can
        cut = 1.0 - (1.0 - j.priceCut()) * (1.0 - cut);
        String[] keys = {"P_POTION", "P_FOOD", "P_REDRAW"};
        int[] many = {potionsWanted(), j.purse().food() < n("S_FOOD") ? 1 : 0, j.purse().redraws() < 1 ? 1 : 0};
        for (int i = 0; i < 3; i++) {
            for (int c = 0; c < many[i]; c++) {
                int cost = (int) (n(keys[i]) * (1.0 - cut) + 0.5);
                if (gold >= cost) {
                    gold -= cost;
                    v += (n(keys[i]) - cost) * n("W_GOLD");
                }
            }
        }
        return v;
    }

    private double shrine(String id) {
        return id.equals("kneel") ? worth(List.of(new Word("heal", 0, n("SHRINE"), "each", null, List.of())), -1, -1)
                : worth(List.of(word("gold", (int) n("BOWL")), word("dice", (int) n("BOWL_DIE"))), -1, -1);
    }

    /** Who goes in front: of the classes good at it, the healthiest; else the healthiest. */
    private int hand(List<String> good) {
        int best = -1;
        for (int s : heroes()) {
            if (j.party().get(s).hp <= 0) continue;
            if (best < 0) {
                best = s;
                continue;
            }
            boolean a = good.contains(j.party().get(s).name), b = good.contains(j.party().get(best).name);
            if (a != b ? a : share(s) > share(best)) best = s;
        }
        return best;
    }

    /** What a place is worth from any point on: at each the best of going (0), striking first (1) and one thing more (2 on). */
    private final class Plan {
        final RoadBook.Place p;
        final double[] gains;
        final double first, seen, caught;
        final int hand;
        final String name;
        final Map<String, Double> memo = new HashMap<>();

        Plan(String id) {
            p = book.places.get(id);
            gains = new double[p.things().size()];
            for (int i = 0; i < gains.length; i++) gains[i] = worth(p.things().get(i).holds(), -1, -1);
            double base = gold(n("PAY_FIGHT")) + worth(p.box(), -1, -1);
            first = base - fightCost(false, Met.AMBUSH);
            seen = base - fightCost(false, Met.SEEN);
            caught = base - fightCost(false, Met.CAUGHT);
            hand = hand(id.equals("seam") ? p.strong() : p.light());
            name = j.party().get(hand).name;
        }

        double rest(int i) {
            double v = 0.0;
            for (int x = i; x < gains.length; x++) v += gains[x];
            return v;
        }

        double max(double[] w) {
            double m = w[0];
            for (double x : w) m = Math.max(m, x);
            return m;
        }

        double camp(int i, int m) {
            String key = i + "," + m;
            Double got = memo.get(key);
            if (got == null) memo.put(key, got = max(campWays(i, m)));
            return got;
        }

        double[] campWays(int i, int m) {
            double strike = first + rest(i);
            if (i >= gains.length) return new double[]{0.0, strike, -9.0};
            double lid = (n("QUIET") - 1.0) / 20.0;
            if (p.light().contains(name)) lid = lid * lid;
            double slip = p.things().get(i).slip();
            double slipped = m + 1 >= p.at() ? caught + rest(i) : opened(i, m + 1, lid);
            return new double[]{0.0, strike, slip * slipped + (1.0 - slip) * opened(i, m, lid)};
        }

        double opened(int i, int m, double lid) {
            double up = m + 1 >= p.at() ? caught + rest(i + 1) : camp(i + 1, m + 1);
            return gains[i] + lid * up + (1.0 - lid) * camp(i + 1, m);
        }

        double seam(int c, int m, int[] dug) {
            String key = c + "," + m + "," + java.util.Arrays.toString(dug);
            Double got = memo.get(key);
            if (got == null) memo.put(key, got = max(seamWays(c, m, dug)));
            return got;
        }

        double[] seamWays(int c, int m, int[] dug) {
            double[] out = new double[2 + dug.length];
            out[1] = first;
            int gives = p.strong().contains(name) ? 2 : 1;
            double roof = n("ROOF") / 20.0, rich = (21.0 - n("RICH")) / 20.0;
            for (int i = 0; i < dug.length; i++) {
                if (c <= 0 || dug[i] >= p.things().get(i).need()) {
                    out[2 + i] = -9.0;
                    continue;
                }
                double stones = n("STONES") * part(hand) * dayWorth();
                double bad = m + 1 >= p.at() ? caught : seam(c - 1, m + 1, dug) - stones;
                out[2 + i] = roof * bad + (1.0 - roof - rich) * struck(c, m, dug, i, gives) + rich * struck(c, m, dug, i, gives + 1);
            }
            return out;
        }

        double struck(int c, int m, int[] dug, int i, int more) {
            int need = p.things().get(i).need();
            int[] d = dug.clone();
            d[i] = Math.min(need, dug[i] + more);
            return (d[i] >= need ? gains[i] : 0.0) + seam(c - 1, m, d);
        }

        double ruin(int i, int m, double fall) {
            String key = i + "," + m + "," + fall;
            Double got = memo.get(key);
            if (got == null) memo.put(key, got = max(ruinWays(i, m, fall)));
            return got;
        }

        double[] ruinWays(int i, int m, double fall) {
            if (i >= gains.length) return new double[]{0.0, first, -9.0};
            double hurt = n("FALL") * part(hand) * dayWorth();
            double fell = m + 1 >= p.at() ? caught : ruin(i, m + 1, fall);
            return new double[]{0.0, -9.0, fall * (fell - hurt) + (1.0 - fall) * (gains[i] + ruin(i + 1, m, fall))};
        }

        /** The stones, the fox: i tunes sung back (legs run), m slips. */
        double on(int i, int m) {
            String key = i + "," + m;
            Double got = memo.get(key);
            if (got == null) memo.put(key, got = max(onWays(i, m)));
            return got;
        }

        double[] onWays(int i, int m) {
            if (i >= gains.length || m >= p.at()) return new double[]{0.0, -9.0, -9.0};
            RoadBook.Thing t = p.things().get(i);
            double well = t.den() ? seen + gains[i] : gains[i] + on(i + 1, m);
            double badly = m + 1 < p.at() || p.gone() ? on(i, m + 1) : caught;
            return new double[]{0.0, -9.0, t.slip() * badly + (1.0 - t.slip()) * well};
        }

        double start() {
            if (p.id().equals("camp")) return camp(0, 0);
            if (p.id().equals("seam")) return seam(p.swings(), 0, new int[gains.length]);
            if (!p.id().equals("ruin")) return on(0, 0);
            return Math.max(ruin(0, 0, n("SHORT")), ruin(0, 0, n("LONG")) - late());
        }
    }

    private void place() {
        Journey.Place pl = j.place();
        if (pl.id().equals("trader")) {
            shop(true);
            did(j.leave());
            return;
        }
        if (pl.id().equals("shrine")) {
            did(j.touch(shrine("kneel") >= shrine("bowl") ? "kneel" : "bowl", 0));
            did(j.leave());
            return;
        }
        Plan plan = new Plan(pl.id());
        double fall = 0.0;
        if (pl.id().equals("ruin")) {
            double low = plan.ruin(0, 0, n("SHORT")), high = plan.ruin(0, 0, n("LONG")) - late();
            did(j.wayUp(high > low));
            fall = high > low ? n("LONG") : n("SHORT");
        }
        while (j.step() == Journey.Step.PLACE) {
            pl = j.place();
            int open = 0;
            for (Journey.Thing t : pl.things()) if (t.open()) open++;
            double[] ways;
            if (pl.id().equals("camp")) ways = plan.campWays(open, pl.meter());
            else if (pl.id().equals("ruin")) ways = plan.ruinWays(open, pl.meter(), fall);
            else if (!pl.id().equals("seam")) ways = plan.onWays(open, pl.meter());
            else ways = plan.seamWays(pl.swings(), pl.meter(), pl.things().stream().mapToInt(Journey.Thing::have).toArray());
            int c = 0;
            for (int i = 1; i < ways.length; i++) if (ways[i] > ways[c]) c = i;
            if (c == 0) did(j.leave());
            else if (c == 1) did(j.strike(hardest(pl.foes()), standing().get(0)));
            else if (pl.id().equals("camp")) {
                if (j.rng.unit() < book.places.get("camp").things().get(open).slip()) {
                    did(j.slip(plan.hand));
                    if (j.step() != Journey.Step.PLACE) return;
                }
                did(j.touch(pl.things().get(open).id(), plan.hand));
            } else if (pl.id().equals("seam")) did(j.touch(pl.things().get(c - 2).id(), plan.hand));
            else if (j.rng.unit() < (pl.id().equals("ruin") ? fall : book.places.get(pl.id()).things().get(open).slip())) did(j.slip(plan.hand));
            else did(j.touch(pl.things().get(open).id(), plan.hand));
        }
    }

    // ---- an event

    private record Answer(double v, int roller, int helper) { }

    private Answer plan(Events.Answer a) {
        double pay = 0.0;
        for (Map.Entry<String, Integer> x : a.pay().entrySet()) pay += worth(List.of(word(x.getKey(), -x.getValue())), -1, -1);
        if (a.check() == null) return new Answer(pay + worth(a.does(), -1, -1), -1, -1);
        int r = j.roller(a.check());
        boolean two = Events.fits(j.party().get(r), a.check().fits());
        int h = -1;
        if (!two) for (int s : standing()) if (s != r && (h < 0 || share(s) > share(h))) h = s;
        int frm = Dice.critFrom(k, j.party().get(r));
        Answer best = null;
        for (int helper : h < 0 ? new int[]{-1} : new int[]{-1, h}) {
            double[] ch = chances(a.check(), two, helper >= 0, frm);
            double v = 0.0;
            for (int deg = Dice.CRIT; deg >= Dice.MISS; deg--) v += ch[deg] * worth(a.outcomes().get(deg), r, deg <= Dice.GRAZE ? helper : -1);
            if (best == null || v > best.v()) best = new Answer(v, r, helper);
        }
        return new Answer(pay + best.v(), best.roller(), best.helper());
    }

    /** The odds of a check by degree, no flip; opposed: the mean over the other side's twenty faces. */
    private double[] chances(Events.Check c, boolean two, boolean helped, int frm) {
        if (!c.opposed()) return chances(c.dc() - k.BONUS, two, helped, frm);
        double[] out = new double[4];
        for (int t = 1; t <= 20; t++) {
            double[] ch = chances(t, two, helped, frm);
            for (int i = 0; i < 4; i++) out[i] += ch[i];
        }
        for (int i = 0; i < 4; i++) out[i] = out[i] / 20.0;
        return out;
    }

    private double[] chances(int need, boolean two, boolean helped, int frm) {
        int[] c = new int[4];
        int smalls = helped ? (int) n("HELP") : 1;
        for (int a = 1; a <= 20; a++) for (int b = 1; b <= (two ? 20 : 1); b++) for (int s = 1; s <= smalls; s++) {
            int kept = two ? Math.max(a, b) : a;
            c[Dice.degree(k, kept, kept + (helped ? s : 0), need, false, frm)]++;
        }
        double tot = (two ? 400 : 20) * smalls;
        return new double[]{c[0] / tot, c[1] / tot, c[2] / tot, c[3] / tot};
    }

    private boolean canPay(Events.Answer a) {
        for (Map<String, Integer> m : List.of(a.pay(), a.hold())) {
            for (Map.Entry<String, Integer> x : m.entrySet()) if ((x.getKey().equals("gold") ? j.purse().gold() : j.purse().food()) < x.getValue()) return false;
        }
        return true;
    }

    private double eventWorth(String id) {
        double best = Double.NEGATIVE_INFINITY;
        for (Events.Answer a : events.event(id).answers()) if (canPay(a)) best = Math.max(best, plan(a).v());
        return best;
    }

    private void answer() {
        List<Events.Answer> all = events.event(j.event().id()).answers();
        int pick = -1;
        Answer best = null;
        for (int i = 0; i < all.size(); i++) {
            if (!canPay(all.get(i))) continue;
            Answer a = plan(all.get(i));
            if (best == null || a.v() > best.v()) {
                best = a;
                pick = i;
            }
        }
        did(j.answer(pick, best.roller(), best.helper()));
    }

    // ---- the picks

    /** The card this hero would take a step of: the greatest weight in its pick, the first of equals. */
    private String nextCard(int seat) {
        String best = null;
        for (Journey.Lesson l : j.lessons()) if (l.seat() == seat && (best == null || weight(l.card()) > weight(best))) best = l.card();
        return best;
    }

    /** How much the simulated player wants a card. */
    private double weight(String card) {
        return k.grows() ? j.run().data.growth().card(card).weight : cards.card(card).w();
    }

    private void pick() {
        if (foot && j.pick() != Journey.Pick.LESSON && (!goes || !j.waiting().contains(asked))) {
            int n = j.party().size(), from = asked;
            asked = java.util.stream.IntStream.rangeClosed(1, n).map(i -> Math.floorMod(from - i, n)).filter(s -> j.waiting().contains(s)).findFirst().orElseThrow();
            goes = true;
            did(j.first(asked));
            return;
        }
        if (byRoad) {
            pickByRoad();
            return;
        }
        Run run = j.run();
        switch (j.pick()) {
            case EVOLUTION -> {
                if (run.evolving() != null) {
                    var f = fights.form(run, run.evolving());
                    run.takeForm(f.spell(), f.form());
                } else if (run.evolution() != null) run.evolve(true);
                else run.become(run.offer().styles().get(0));
                did(j.picked());
            }
            case LESSON -> {
                int seat = learner();
                did(j.learn(seat, nextCard(seat)));
            }
            case CARD -> {
                if (run.growthOffer() != null) {
                    if (looksAgain(run)) {
                        did(j.redraw());
                        return;
                    }
                    run.takeCard(fights.card(run, run.growthOffer()));
                    did(j.picked());
                    return;
                }
                var o = run.cardOffer();
                if (drawsAgain(run, o)) {
                    did(j.redraw());
                    return;
                }
                run.pickCard(o.slots().indexOf(o.taken()));
                did(j.picked());
            }
            case SKILL -> {
                run.leave(fights.leave(run, run.learning()));
                did(j.picked());
            }
        }
    }

    /** (GROWTH) It turns an offer over when that builds on nothing: the hero holds a card, and none of these is a step more of one it holds, a knot, or of a tag it holds. */
    private boolean looksAgain(Run run) {
        var o = run.growthOffer();
        var pool = run.data.growth();
        Map<String, Integer> got = run.cards(o.seat());
        if (j.looks() < 1 || got.isEmpty()) return false;
        List<String> tags = new ArrayList<>();
        for (String c : got.keySet()) tags.add(pool.card(c).tag);
        for (String c : o.cards()) if (got.containsKey(c) || pool.card(c).knot() || tags.contains(pool.card(c).tag)) return false;
        return true;
    }

    private boolean drawn;

    /** The model draws an offer again once, then takes what it gets. */
    private boolean drawsAgain(Run run, CardRun.Offer o) {
        drawn = j.purse().redraws() > 0 && !drawn && buildsOnNothing(run, o);
        return drawn;
    }

    private int learner() {
        int seat = -1;
        for (int s : heroes()) if (nextCard(s) != null && (seat < 0 || weight(nextCard(s)) > weight(nextCard(seat)))) seat = s;
        return seat;
    }

    /** The same answers, given as the player gives them: cells of the road's questions. */
    private void pickByRoad() {
        Run run = j.run();
        Road road = foot && j.pick() != Journey.Pick.LESSON ? Road.picks(j, asked) : Road.picks(j);
        if (questions != null) questions.accept(road);
        int cell = switch (j.pick()) {
            case EVOLUTION -> {
                if (run.evolving() == null) yield 0;
                var e = run.evolving();
                var f = fights.form(run, e);
                if (road.pick(e.spells().indexOf(f.spell())) != null) throw new IllegalStateException("which spell");
                if (questions != null) questions.accept(road);
                yield e.spells().size() + e.forms().get(f.spell()).indexOf(f.form());         // (one question: the spells first, then the forms of the one picked)
            }
            case LESSON -> {
                int seat = learner();
                List<Integer> who = new ArrayList<>();
                List<String> its = new ArrayList<>();
                for (Journey.Lesson l : j.lessons()) {
                    if (!who.contains(l.seat())) who.add(l.seat());
                    if (l.seat() == seat) its.add(l.card());
                }
                if (who.size() > 1) {
                    if (road.pick(who.indexOf(seat)) != null || j.pick() != Journey.Pick.LESSON) throw new IllegalStateException("who learns");
                    if (questions != null) questions.accept(road);
                }
                yield its.indexOf(nextCard(seat));
            }
            case CARD -> run.growthOffer() != null ? looksAgain(run) ? run.growthOffer().cards().size() : fights.card(run, run.growthOffer()) : drawsAgain(run, run.cardOffer()) ? run.cardOffer().slots().size() : run.cardOffer().slots().indexOf(run.cardOffer().taken());
            case SKILL -> run.learning().options().indexOf(fights.leave(run, run.learning()));
        };
        String no = road.pick(cell);
        if (no != null) throw new IllegalStateException(no);
        did(road.told());
    }

    /** Every question of the picks as the road asks it, for the tests; or null. */
    public Consumer<Road> questions;

    private boolean buildsOnNothing(Run run, CardRun.Offer o) {
        Map<String, Integer> got = new HashMap<>(run.cards(o.seat()));
        got.merge(o.taken(), -1, Integer::sum);
        got.values().removeIf(x -> x <= 0);
        if (got.isEmpty()) return false;
        List<String> tags = new ArrayList<>();
        for (String c : got.keySet()) tags.add(cards.card(c).tag());
        UnitDef.Style st = j.party().get(o.seat()).style;
        if (st != null) tags.add(TAG.get(st));
        for (String c : o.slots()) if (got.containsKey(c) || cards.card(c).knot() || tags.contains(cards.card(c).tag())) return false;
        return true;
    }

    /** The model's SUB_TAG. */
    private static final Map<UnitDef.Style, String> TAG = Map.of(UnitDef.Style.FIRE, "fire", UnitDef.Style.ICE, "ice", UnitDef.Style.BERSERKER, "fury",
            UnitDef.Style.CRUSADER, "blade", UnitDef.Style.DAWN, "light", UnitDef.Style.SEER, "fate", UnitDef.Style.WARDEN, "guard", UnitDef.Style.JUGGERNAUT, "guard");

    // ---- the night

    private void buy(Journey.Ware w, boolean cart) {
        if (cart) did(j.touch(w.word, 0));
        else did(j.buy(w));
    }

    private void shop(boolean cart) {
        if (j.purse().food() < 1 && j.sells(Journey.Ware.FOOD) == null) buy(Journey.Ware.FOOD, cart);
        while (j.purse().potions() < n("S_POTIONS") && j.sells(Journey.Ware.POTION) == null) buy(Journey.Ware.POTION, cart);
        if (j.purse().food() < n("S_FOOD") && j.sells(Journey.Ware.FOOD) == null) buy(Journey.Ware.FOOD, cart);
        if (j.purse().redraws() < 1 && at() < stops() - book.stops.size() / 2 && j.sells(Journey.Ware.REDRAW) == null) buy(Journey.Ware.REDRAW, cart);
        while (k.things()) {                    // (THINGS) and of what else he has the one that is worth most beside what it costs, while one is worth its price
            int best = -1;
            double v = 0.0;
            List<Journey.Sale> on = j.stall();
            for (int i = 0; i < on.size(); i++) {
                if (!on.get(i).may()) continue;
                double x = offerWorth(on.get(i).prize()) - on.get(i).price() * n("W_GOLD");
                if (x > v) {
                    best = i;
                    v = x;
                }
            }
            if (best < 0) break;
            did(j.buyThing(best));
        }
    }

    // ---- (THINGS) what lies over a chest

    /** What a thing is worth to it from here on, for whoever has it: measured from a journey's start, as much of it as the journey is still long; a bottle's, that of one use. */
    private double thingWorth(Treasure.Item x, int seat, boolean great) {
        double w = x.worth(seat < 0 ? "" : j.party().get(seat).name, great);
        return x.kind == Treasure.Kind.BOTTLE ? w : w * (1.0 - at() / (double) stops());
    }

    /** ... beside what it takes the place of, which leaves a little gold; of a great one, beside the plain one its hero has. */
    private double offerWorth(Journey.Prize p) {
        double v = thingWorth(p.thing(), p.seat(), p.great());
        if (p.great()) return v - thingWorth(p.thing(), p.seat(), false);
        if (p.old() == null) return v;
        return v - thingWorth(p.old().item(), p.seat(), p.old().great()) + gold(n("OLD"));
    }

    /** A chest is open: it takes the one worth most to it, the first of equals, or the gold for leaving it. */
    private void pickThing() {
        int best = -1;
        double v = gold(n("UNTOUCHED"));
        List<Journey.Prize> on = j.chest().on();
        for (int i = 0; i < on.size(); i++) {
            double x = offerWorth(on.get(i));
            if (x <= v) continue;
            best = i;
            v = x;
        }
        did(best < 0 ? j.goWithout() : j.takeThing(best));
    }

    private double[] tomorrow() {
        double fights = 0.0, forks = 0.0;
        for (int at = at(); at < stops(); ) {
            RoadBook.Stop s = stop(at);
            fights += switch (s.stop()) {
                case "fork" -> n("S_FORK");
                case "place" -> n("S_PLACE");
                case "scene" -> n("S_PLACE") / 2;
                default -> 1.0;
            };
            if (s.stop().equals("fork")) forks++;
            at++;
            if (at < stops() && !s.stop().equals("boss") && stop(at).day() != s.day()) break;
        }
        return new double[]{fights, forks};
    }

    private Map<Journey.Task, Map<Integer, Double>> tasks() {
        double[] t = tomorrow();
        boolean big = stop(at()).stop().equals("boss");
        Map<Journey.Task, Map<Integer, Double>> out = new HashMap<>();
        for (Journey.Task x : Journey.Task.values()) out.put(x, new HashMap<>());
        List<Integer> heroes = heroes();
        for (int s : heroes) {
            Unit p = j.party().get(s);
            double mend = n("SLEEP") * lacks(p) * part(s);
            out.get(Journey.Task.SLEEP).put(s, mend * (1.0 + n("W_LOW") * lacks(p)) + n("W_FLIP") * n("SLEEP_FLIP"));
            out.get(Journey.Task.COOK).put(s, n("W_MEAL") - (j.purse().food() <= n("S_FOOD") ? n("W_FOOD") : n("W_SPARE")));
            String c = nextCard(s);
            out.get(Journey.Task.TRAIN).put(s, c != null ? stepWorth() * weight(c) : -9.0);
            out.get(Journey.Task.SHARPEN).put(s, n("W_EDGE") * t[0] * heroes.size());
            out.get(Journey.Task.SCOUT).put(s, n("W_UNSEEN") + n("W_SHOWN") * t[1]);
            out.get(Journey.Task.WATCH).put(s, n("W_DIE") * (big ? n("S_BOSS") : 1.0));
            out.get(Journey.Task.TALK).put(s, n("W_FLIP") * n("TALK") * t[0] + n("W_BOND"));
        }
        return out;
    }

    private record Act(int seat, Journey.Task task, int other) { }

    /** One thing for each hero so that the worths add up to the most: every way is tried in the model's order, the first of equals stands. */
    private List<Act> plan() {
        List<Integer> seats = heroes();
        Map<Journey.Task, Map<Integer, Double>> w = tasks();
        Map<Journey.Task, List<Integer>> may = new HashMap<>();
        for (Journey.Station st : j.night().stations()) {
            may.put(st.task(), new ArrayList<>());
            for (Journey.Seat s : st.seats()) if (s.may()) may.get(st.task()).add(s.seat());
        }
        List<Act> best = new ArrayList<>();
        double[] most = {Double.NEGATIVE_INFINITY};
        go(seats, w, may, 0, 0, 0.0, new ArrayList<>(), best, most);
        return best;
    }

    private void go(List<Integer> seats, Map<Journey.Task, Map<Integer, Double>> w, Map<Journey.Task, List<Integer>> may, int i, int used, double total,
                    List<Act> did, List<Act> best, double[] most) {
        while (i < seats.size()) {
            boolean spoken = false;
            for (Act a : did) spoken |= a.task() == Journey.Task.TALK && a.other() == seats.get(i);
            if (!spoken) break;
            i++;
        }
        if (i == seats.size()) {
            if (total > most[0] + 1e-12) {
                most[0] = total;
                best.clear();
                best.addAll(did);
            }
            return;
        }
        int s = seats.get(i);
        did.add(new Act(s, Journey.Task.SLEEP, -1));
        go(seats, w, may, i + 1, used, total + w.get(Journey.Task.SLEEP).get(s), did, best, most);
        did.remove(did.size() - 1);
        for (Journey.Task t : Journey.Task.values()) {
            if (t == Journey.Task.SLEEP || (used & 1 << t.ordinal()) != 0 || shut.contains(t)) continue;
            if (t == Journey.Task.TALK) {
                for (int x = i + 1; x < seats.size(); x++) {
                    int o = seats.get(x);
                    did.add(new Act(s, t, o));
                    go(seats, w, may, i + 1, used | 1 << t.ordinal(), total + w.get(t).get(s) + w.get(t).get(o), did, best, most);
                    did.remove(did.size() - 1);
                }
            } else if (may.get(t).contains(s)) {
                did.add(new Act(s, t, -1));
                go(seats, w, may, i + 1, used | 1 << t.ordinal(), total + w.get(t).get(s), did, best, most);
                did.remove(did.size() - 1);
            }
        }
    }

    /** The gift of the night: a task's name (what it does, for nobody's night), or "word:n" (a word at dawn, for each who stands). */
    private void given(boolean dawn) {
        if (gift == null || gift.contains(":") != dawn) return;
        if (dawn) {
            String d = gift.substring(0, gift.indexOf(':'));
            double x = Double.parseDouble(gift.substring(gift.indexOf(':') + 1));
            boolean share = List.of("heal", "hurt", "mana").contains(d), each = share || d.equals("flip") || d.equals("edge");
            JourneyLog.word(j, new Word(d, share ? 0 : (int) x, share ? x : 0.0, each ? "each" : null, null, List.of()), -1);
            return;
        }
        Journey.Task t = Journey.Task.valueOf(gift.toUpperCase(java.util.Locale.ROOT));
        int best = -1;
        for (int s : heroes()) {
            if (t == Journey.Task.TRAIN && nextCard(s) == null) continue;
            if (best < 0 || switch (t) {
                case SLEEP -> lacks(j.party().get(s)) * part(s) > lacks(j.party().get(best)) * part(best);
                case TRAIN -> weight(nextCard(s)) > weight(nextCard(best));
                case SHARPEN -> Math.max(j.party().get(s).power, j.party().get(s).magic) * j.party().get(s).out > Math.max(j.party().get(best).power, j.party().get(best).magic) * j.party().get(best).out;
                default -> false;
            }) best = s;
        }
        if (best >= 0) JourneyLog.gift(j, best, t, t == Journey.Task.TALK ? best + 1 : -1, t == Journey.Task.TRAIN ? nextCard(best) : null);
    }

    private void night() {
        given(false);
        shop(false);
        for (Act a : plan()) {
            switch (a.task()) {
                case TRAIN -> did(j.train(a.seat(), nextCard(a.seat())));
                case TALK -> did(j.talk(a.seat(), a.other()));
                default -> did(j.send(a.seat(), a.task()));
            }
        }
        did(j.dawn());
        given(true);
    }
}
