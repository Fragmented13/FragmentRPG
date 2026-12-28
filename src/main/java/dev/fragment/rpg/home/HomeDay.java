package dev.fragment.rpg.home;

import dev.fragment.rpg.home.BasePlan.Place;
import dev.fragment.rpg.home.BasePlan.Work;
import dev.fragment.rpg.home.HomePlan.Person;
import dev.fragment.rpg.home.HomePlan.Spot;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

/**
 * Who does what at home, and when they turn to something else. Whoever walked with the player last sits round the fire as he comes in, the others are at
 * work; then one after another gets up and goes: a keeper to their place, somebody to the long table, to a dummy, to the pond, back to the fire. No two are
 * at one spot, and nobody is sent anywhere twice in a row. Plain: the world's side walks them there (world/HomePeople).
 */
public final class HomeDay {
    /** So long somebody stays with what they do, ms, and up to so much longer; and so long after one has got up the next may. */
    public static final long STAYS = 55_000, MORE = 75_000, APART = 11_000;
    /** How near two spots may lie that are both taken. */
    private static final double ROOM = 0.9;
    /** Tally never leaves the gate's ground. */
    private static final List<String> STAY = List.of(HomePlan.KEEPER);

    private record Choice(Work at, int weight) { }

    private final HomePlan plan;
    private final Random dice;
    private final Map<String, Person> now = new LinkedHashMap<>();
    private final Map<String, Long> until = new HashMap<>();
    private int stage;
    private Base base;
    private long next;

    public HomeDay(HomePlan plan, long seed) {
        this.plan = plan;
        dice = new Random(seed);
    }

    /**
     * Everybody as they are at a stage with the places at their levels: sits, those who walked last (or were asked along), round the fire; just, whose thing has only now come
     * home, at the shelf with the keeper; everybody else at their own work. keep: whoever is at something that is still there goes on with it.
     */
    public List<Person> begin(int stage, Base base, List<String> sits, List<String> brought, String just, boolean keep, long time) {
        this.stage = stage;
        this.base = base;
        Map<String, Person> was = new HashMap<>(now);
        now.clear();
        for (Person p : plan.people(stage, sits, brought, just)) {
            boolean fixed = just != null && (p.who().equals(just) || p.who().equals(HomePlan.KEEPER)), fire = p.does().equals("sit");
            Person at = p;
            if (!fixed && !fire) {
                Place mine = plan.base().kept(p.who());
                Work w = mine == null || stage < mine.since() ? null : works(mine).stream().findFirst().orElse(null);
                if (w != null) at = p.at(w);
            }
            Person o = was.get(p.who());
            if (keep && !fixed && o != null && stands(p, o)) at = at.at(new Work(o.x(), o.y(), o.z(), o.lookX(), o.lookZ(), o.does()));
            now.put(p.who(), at);
            if (fixed) until.put(p.who(), Long.MAX_VALUE);
            else if (o == null || until.getOrDefault(p.who(), 0L) == Long.MAX_VALUE) until.put(p.who(), time + STAYS / 2 + (long) (dice.nextDouble() * MORE));
        }
        next = Math.max(next, time + APART);
        return people();
    }

    /** Where somebody works at their place's level now: none at a plot nobody has to keep yet. */
    private List<Work> works(Place p) {
        return p.at(base.level(p.key())).works().stream().filter(w -> !w.does().equals("guard") || base.level(p.key()) > 0).toList();
    }

    /** Whether what somebody is at can still be done there: it is one of today's spots. */
    private boolean stands(Person p, Person o) {
        return choices(p.who()).stream().anyMatch(c -> same(c.at, o));
    }

    private static boolean same(Work w, Person o) {
        return Math.hypot(w.x() - o.x(), w.z() - o.z()) < 0.05 && Math.abs(w.y() - o.y()) < 0.6 && w.does().equals(o.does());
    }

    /** What somebody may turn to, and how gladly. */
    private List<Choice> choices(String who) {
        List<Choice> out = new ArrayList<>();
        for (Spot s : plan.seats()) out.add(new Choice(new Work(s.x(), s.y(), s.z(), s.lookX(), s.lookZ(), "sit"), 1));
        for (Place p : plan.base().places(stage)) for (Work w : p.at(base.level(p.key())).used()) out.add(new Choice(w, 2));
        for (Work w : plan.base().about(stage)) out.add(new Choice(w, 1));
        int others = out.stream().mapToInt(Choice::weight).sum();
        Place mine = plan.base().kept(who);
        List<Work> own = new ArrayList<>();
        if (mine != null && stage >= mine.since()) own.addAll(works(mine));
        if (own.isEmpty()) for (Person p : plan.people(stage, List.of("nobody"), List.of(), null)) if (p.who().equals(who)) own.add(new Work(p.x(), p.y(), p.z(), p.lookX(), p.lookZ(), p.does()));
        if (STAY.contains(who)) out.clear();
        for (Work w : own) out.add(new Choice(w, Math.max(1, others / own.size())));       // home to their own work as often as to anything else
        return out;
    }

    private boolean free(Work w, String who) {
        for (Person p : now.values()) if (!p.who().equals(who) && Math.hypot(p.x() - w.x(), p.z() - w.z()) < ROOM && Math.abs(p.y() - w.y()) < 1.5) return false;
        return true;
    }

    /** One of them turns to something else, if it is time: who, or null. stay: who stays where they are now (one talks to them, they are in a scene). */
    public String turn(long time, Collection<String> stay) {
        if (time < next || base == null) return null;
        String who = null;
        long oldest = time;
        for (String n : now.keySet()) {
            long u = until.getOrDefault(n, 0L);
            if (u < oldest && !stay.contains(n)) {
                oldest = u;
                who = n;
            }
        }
        if (who == null) return null;
        next = time + APART;
        until.put(who, time + STAYS + (long) (dice.nextDouble() * MORE));
        Person p = now.get(who);
        List<Choice> all = new ArrayList<>();
        int sum = 0;
        for (Choice c : choices(who)) {
            if (same(c.at, p) || !free(c.at, who)) continue;
            all.add(c);
            sum += c.weight;
        }
        if (all.isEmpty()) return null;
        int k = dice.nextInt(sum);
        for (Choice c : all) {
            k -= c.weight;
            if (k < 0) {
                now.put(who, p.at(c.at));
                return who;
            }
        }
        return null;
    }

    /** Everybody's time is up at once: the next turn() is one of theirs (a tester's word, a check's). */
    public void due() {
        until.replaceAll((k, v) -> v == Long.MAX_VALUE ? v : 0L);
        next = 0;
    }

    /** A place's keeper comes to it, if they are not there already and are free to: true if they set off. */
    public boolean calls(Place place, long time) {
        Person p = now.get(place.keeper());
        if (p == null || until.getOrDefault(p.who(), 0L) == Long.MAX_VALUE) return false;
        List<Work> w = works(place);
        if (w.isEmpty() || w.stream().anyMatch(o -> same(o, p)) || !free(w.getFirst(), p.who())) return false;
        now.put(p.who(), p.at(w.getFirst()));
        until.put(p.who(), time + STAYS + (long) (dice.nextDouble() * MORE));
        return true;
    }

    /** Somebody is wherever they were sent (a scene's end): from there the day goes on. */
    public void sent(String who, Work at, long time) {
        Person p = now.get(who);
        if (p == null) return;
        now.put(who, p.at(at));
        until.put(who, time + STAYS / 2 + (long) (dice.nextDouble() * MORE));
    }

    public List<Person> people() {
        return List.copyOf(now.values());
    }

    public Person of(String who) {
        return now.get(who);
    }
}
