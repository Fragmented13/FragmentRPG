package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.rules.growth.Move;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * What a hero grows by, as pages ({@link Page.Cards}): an offer of cards, and the forms a spell can take. Every text is words.json's with
 * the numbers this hero would do them with now. What is on the table, what the hero has taken and how often the band may look again
 * are the run's to say; here nothing is decided.
 */
public final class Pages {
    /** The two titles a page of cards has. */
    public static final String PICK = "Pick a card", EVOLVE = "Evolve a spell";
    /** How a card is picked: said on the first page a hero ever picks from, and never again (world.PageView); then what takes the raised one. */
    static final String CHOOSE = "Press 1, 2 or 3. Right click for more";
    public static final String AGAIN = "Press it again to take it";

    private final Rules k;
    private final Growth growth;
    private final Words words;

    public Pages(Rules k, Growth growth, Words words) {
        this.k = k;
        this.growth = growth;
        this.words = words;
    }

    /**
     * The cards on the table. ids: the cards; held: the steps the hero has of its cards; forms: spell to the form it has taken; again: what
     * the button that turns them over for others says ({@link #again}), or null where the band has no look left.
     */
    public Page.Cards offer(Unit u, int seat, int level, List<String> ids, Map<String, Integer> held, Map<String, String> forms, String again) {
        List<Page.Big> cards = new ArrayList<>();
        for (String id : ids) cards.add(card(u, id, held, forms));
        return new Page.Cards(seat, level, PICK, List.of(), -1, cards, again, held(held), CHOOSE);
    }

    /** The button that turns the cards over for others: the land's own look costs nothing, after it a torn page each; null for none left. */
    public static String again(int own, int left) {
        return left <= 0 ? null : own > 0 ? "Look again" : "Look again (" + left + " left)";
    }

    /** A card as it would be taken now: the step it gives, large; small, the steps the hero has of it and the ones still to come. */
    Page.Big card(Unit u, String id, Map<String, Integer> held, Map<String, String> forms) {
        Growth.Card c = growth.card(id);
        Skill s = changed(u, c, held, forms);
        if (c.knot()) {
            return new Page.Big(Page.CARD + id, id, String.join(" + ", c.needs), words.marked(k, u, s, words.knot(id).say()), element(u, s), List.of(), 0, 0, List.of(), "Pair", whole(u, s, words.knot(id).more()));
        }
        int step = Math.min(c.cap, held.getOrDefault(id, 0) + 1);
        List<Page.Step> others = new ArrayList<>();
        for (int i = 1; i <= c.cap; i++) if (i != step) others.add(new Page.Step(i, i < step, Words.plain(words.marked(k, u, s, words.step(id, i)))));
        return new Page.Big(Page.CARD + id, id, changes(u, c, forms), words.marked(k, u, s, words.step(id, step)), element(u, s), List.of(), step, c.cap, others, step == 1 ? "New" : "Step " + step,
                whole(u, s, List.of(words.stepMore(id, step))));
    }

    /** What a second look says: the long text with this hero's numbers, in one piece. */
    private String whole(Unit u, Skill s, List<String> more) {
        return String.join(" ", words.fill(k, u, s, more));
    }

    /**
     * What a card changes, as its small line says it: "Changes Fireball", with what the spell has become ("now Meteor"); of several spells each by
     * the name it goes by on the bar ("Changes Meteor and Ice Coffin": the line holds no more); null for a card about none.
     */
    private String changes(Unit u, Growth.Card c, Map<String, String> forms) {
        List<String> on = new ArrayList<>(), of = c.on.stream().filter(s -> has(u, s)).toList();
        for (String s : of) {
            String f = forms.get(s);
            on.add(f == null ? s : of.size() > 1 ? f : s + ", now " + f);
        }
        if (on.isEmpty()) on.addAll(c.on);
        if (on.isEmpty() && c.power != null) on.add(c.power);
        if (on.isEmpty() && c.react != null) on.add(c.react);
        return on.isEmpty() ? null : "Changes " + String.join(" and ", on);
    }

    private static boolean has(Unit u, String spell) {
        return u.sig != null && u.sig.name.equals(spell) || u.kit.stream().anyMatch(s -> s.name.equals(spell));
    }

    /** What a step of a card does for this hero, as it is read. */
    public String step(Unit u, String id, int to, Map<String, Integer> held, Map<String, String> forms) {
        return Words.plain(words.marked(k, u, changed(u, growth.card(id), held, forms), words.step(id, to)));
    }

    /** The hero's own move a card's numbers are read from: the spell it is on, in the form it has now; null: the hero's own numbers. */
    private Skill changed(Unit u, Growth.Card c, Map<String, Integer> held, Map<String, String> forms) {
        for (String s : c.on) if (has(u, s)) return growth.move(s, forms, held, u.def.name);
        return null;
    }

    private Skill.Element element(Unit u, Skill s) {
        return s == null ? null : Dice.element(k, u, s);
    }

    /** What the hero holds, in the order it was taken. */
    private List<Page.Held> held(Map<String, Integer> held) {
        List<Page.Held> out = new ArrayList<>();
        for (Map.Entry<String, Integer> e : held.entrySet()) {
            if (e.getValue() <= 0) continue;
            Growth.Card c = growth.card(e.getKey());
            out.add(new Page.Held(Page.CARD + c.id, c.id, c.knot() ? 0 : e.getValue(), c.knot() ? 0 : c.cap));
        }
        return out;
    }

    /**
     * What a spell can become. can: the hero's spells that may take a form, each with its forms; spell: the one picked, whose forms are
     * shown (null: none is yet, and its first one's are); taken: the forms its other spells have. Once a spell is picked, or there is only
     * one, the line under it all names the keys that answer: the page does not move on by the spell's own key.
     */
    public Page.Cards evolve(Unit u, int seat, int level, Map<String, List<String>> can, String spell, Map<String, String> taken, Map<String, Integer> held) {
        List<String> spells = new ArrayList<>(can.keySet());
        int on = Math.max(0, spells.indexOf(spell));
        List<Page.Tab> tabs = new ArrayList<>();
        for (String s : spells) tabs.add(new Page.Tab(Road.SKILL + s, s));
        List<Page.Big> cards = new ArrayList<>();
        for (String f : can.get(spells.get(on))) cards.add(form(u, spells.get(on), f, taken, held));
        String keys = (spells.size() + 1) + (cards.size() > 1 ? " to " + (spells.size() + cards.size()) : "");
        String hint = spells.size() == 1 ? "Pick what it becomes: " + keys : spells.contains(spell) ? "Now pick what it becomes: " + keys : "Pick a spell, then what it becomes";
        return new Page.Cards(seat, level, EVOLVE, tabs, on, cards, null, held(held), hint);
    }

    /** A form as the hero would have it now: its words, its numbers, what it costs and whom it reaches. */
    Page.Big form(Unit u, String spell, String form, Map<String, String> taken, Map<String, Integer> held) {
        Map<String, String> with = new LinkedHashMap<>(taken);
        with.put(spell, form);
        Move m = growth.move(spell, with, held, u.def.name);
        boolean sig = u.def.sig != null && u.def.sig.name.equals(spell);
        return new Page.Big(Page.FORM + form, form, spell + " becomes", Words.with(words.marked(k, u, m, words.form(form).say()), Words.also(m)), element(u, m), facts(u, m, sig), 0, 0, List.of(), null,
                Words.with(whole(u, m, words.form(form).more()), Words.also(m)));
    }

    /** What the page of a new spell is called, before the spell's name. */
    public static final String LEARN = "Learn ";

    /**
     * A new spell, and no room on the bar: it, large, with all it does; beside it what the hero carries, as it is now. has: those, in the bar's order; forms: spell to the
     * form it has taken; grown: the run is played with growth (its moves are read with their cards and forms).
     */
    public Page.Learn learn(Unit u, int seat, int level, Skill learned, List<Skill> has, Map<String, String> forms, Map<String, Integer> held, boolean grown) {
        List<Page.Big> now = new ArrayList<>();
        for (Skill s : has) now.add(known(u, s, forms, held, grown, null));
        String all = now.size() < NUMBERS.size() ? NUMBERS.get(now.size()) : Integer.toString(now.size());
        return new Page.Learn(seat, level, LEARN + learned.name, known(u, learned, Map.of(), held, grown, "New"), now, "Keep all " + all, "Pick the one it replaces");
    }

    private static final List<String> NUMBERS = List.of("none", "one", "two", "three", "four", "five", "six");

    /** A move as the hero has it: by the name, the picture and the words of what it has become. */
    private Page.Big known(Unit u, Skill s, Map<String, String> forms, Map<String, Integer> held, boolean grown, String tag) {
        String f = forms.get(s.name);
        Skill m = grown ? growth.move(s.name, forms, held, u.def.name) : s;
        if (f != null) return new Page.Big(Page.FORM + f, f, "It was " + s.name, Words.with(words.marked(k, u, m, words.form(f).say()), Words.also(m)), element(u, m), facts(u, m, false), 0, 0, List.of(), tag,
                Words.with(whole(u, m, words.form(f).more()), Words.also(m)));
        return new Page.Big(Road.SKILL + s.name, s.name, null, Words.with(words.marked(k, u, m, words.move(s.name, grown).say()), Words.also(m)), element(u, m), facts(u, m, false), 0, 0, List.of(), tag,
                Words.with(whole(u, m, words.move(s.name, grown).more()), Words.also(m)));
    }

    /** What comes of a choice of that page: "Black Hole takes Ice Coffin's place", "Black Hole is not learned". */
    public static String comes(Page.Learn p, int choice) {
        if (choice < 0) return p.hint();
        return choice < p.has().size() ? p.learned().name() + " takes " + p.has().get(choice).name() + "'s place" : p.learned().name() + " is not learned";
    }

    /** What a move costs, whom it reaches and its element. */
    List<Page.Fact> facts(Unit u, Skill s, boolean sig) {
        List<Page.Fact> out = new ArrayList<>();
        out.add(new Page.Fact("cost", sig ? "Full charge" : s.cost == 0 ? "Free" : s.cost + " mana"));
        out.add(new Page.Fact("reach", reach(s)));
        Skill.Element e = element(u, s);
        if (e != null) out.add(new Page.Fact("element", e.word()));
        return out;
    }

    /** Whom a move reaches, in the word its picture is named by; an evolved one that is aimed at one and reaches more says so. */
    public static String reach(Skill s) {
        if (s instanceof Move m && m.kind == Skill.Kind.ATTACK && m.target == Skill.Target.ONE && m.splash > 0 && m.splashTo != null) {
            switch (m.splashTo) {
                case RANK: return "Row";
                case BEHIND: return "Line";
                case BESIDE: return "Two";
                case OTHER, ALL: return "All";
                default: break;
            }
        }
        if (s instanceof Move m && m.splash > 0) {
            if (m.kind == Skill.Kind.ATTACK && m.splashTo != null && (m.splashTo.name().equals("OTHER") || m.splashTo.name().equals("ALL"))) return "All";     // (a row, and the rest)
            if (m.kind == Skill.Kind.HEAL && m.target == Skill.Target.ALLY) return m.splashN > 1 ? "ThreeFriends" : "TwoFriends";
        }
        return switch (s.target) {
            case ONE, ENEMY -> s.area == Skill.Area.LINE ? "Line" : "One";
            case ALL -> s.area == Skill.Area.FRONT ? "Front" : s.area == Skill.Area.BACK ? "Back" : s.area == Skill.Area.RANK ? "Row" : "All";
            case ALLY -> "Friend";
            case ALLIES -> "Friends";
            case SELF -> "Self";
        };
    }
}
