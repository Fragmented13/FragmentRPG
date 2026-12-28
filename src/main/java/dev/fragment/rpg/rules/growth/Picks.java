package dev.fragment.rpg.rules.growth;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.function.Supplier;

/**
 * Growth in a run (Rules.GROWTH): what each hero has taken so far, and the two questions between the fights. The twin of section
 * 13 of the reference model's {@code rules/growth.py}, draw for draw.
 *
 * <p>A card: at every even level each hero, in seat order, is shown three cards of its class and takes one ({@link #offer},
 * {@link #take}); none is ever passed by. Once a land the band may look again: the three are turned over for three others
 * ({@link #lookAgain}). A form: when a mini-boss or a boss is down, each hero takes a form for one of its spells that has none,
 * its Signature too, for the whole run ({@link #evolving}, {@link #become}).
 *
 * <p>Any run can hold one. The run says what happens: a land begins ({@link #land}), a level is reached ({@link #levels}, before its
 * heroes are made anew, as the offers read them as they stand), a fight is won ({@link #won}), a big one is down ({@link #big});
 * it asks until neither question is open, and puts on each hero it makes what the seat has taken ({@link #dress}). The cards on
 * the table are drawn when their turn comes, after the answer before them.
 *
 * <p>Whoever asks may put a hero first at any time ({@link #first}; the band on foot, look.json walk.picks): the model's {@code Asked}.
 */
public final class Picks {
    /** A card is due: the hero's seat, the level it is for, and the cards on the table ({@link Growth#card}). */
    public record Offer(int seat, int level, List<String> cards) { }

    /** A form is due: the hero's seat, and the spells that may take one, in its bar's order, each with its forms ({@link Growth#form}). */
    public record Evolving(int seat, Map<String, List<String>> forms) {
        public List<String> spells() {
            return List.copyOf(forms.keySet());
        }
    }

    /** Whose turn it is to be offered a card, and for which level. */
    private record Due(int seat, int level) { }

    private final Rules k;
    private final Growth growth;
    private final Rng rng;
    private final Supplier<List<Unit>> party;

    private final Map<Integer, Grown.Taken> taken = new TreeMap<>();
    /** The offers since a knot could first be taken that showed none, by seat. */
    private final Map<Integer, Integer> knotWait = new TreeMap<>();
    /** How often the band may still look again in this land. */
    private int looks;
    /** The level a journey's band reaches at its first night's fire. */
    public static final int FIRST = 2;
    /** (RD.FIRST_FORM) A journey's: a spell of each evolves at that level, and the first mini-boss leaves the card it would have brought. */
    private boolean first;
    /** So many cards lie on the table on this journey (0: Rules.UP_OFFER). */
    private int offers;

    private final ArrayDeque<Due> cardsDue = new ArrayDeque<>();
    private final ArrayDeque<Integer> formsDue = new ArrayDeque<>();
    private Offer offer;
    private Evolving evolving;
    /** The hero put first ({@link #first}); -1: nobody is, all is asked in seat order, forms before cards. */
    private int whose = -1;
    /** Cards that lay before a hero and were put back untaken, another having been put first: they stay that hero's, by its seat and their level. */
    private final Map<Due, List<String>> dealt = new LinkedHashMap<>();
    private final List<String> notes = new ArrayList<>();

    /** @param party the run's members, heroes and allies, as they stand whenever it is asked */
    public Picks(Rules k, Growth growth, Rng rng, Supplier<List<Unit>> party) {
        this.k = k;
        this.growth = growth;
        this.rng = rng;
        this.party = party;
        looks = own(k);
    }

    /** How often a land lets the band look again. */
    private static int own(Rules k) {
        return (int) k.RD.get("LOOKS", 1);
    }

    /** This run's growth as it is now, its questions too: what a checkpoint keeps. */
    public Picks copy() {
        Picks c = new Picks(k, growth, rng, party);
        for (Map.Entry<Integer, Grown.Taken> e : taken.entrySet()) c.taken.put(e.getKey(), e.getValue().copy());
        c.knotWait.putAll(knotWait);
        c.looks = looks;
        c.first = first;
        c.offers = offers;
        c.cardsDue.addAll(cardsDue);
        c.formsDue.addAll(formsDue);
        c.offer = offer;
        c.evolving = evolving;
        c.whose = whose;
        c.dealt.putAll(dealt);
        return c;
    }

    // ================================================================================= what a hero holds

    private Grown.Taken of(int seat) {
        return taken.computeIfAbsent(seat, s -> new Grown.Taken());
    }

    /** The cards the hero in this seat holds, each with its step, in the order it took them. */
    public Map<String, Integer> cards(int seat) {
        return Collections.unmodifiableMap(of(seat).cards);
    }

    /** The form of each of its spells that has one. */
    public Map<String, String> forms(int seat) {
        return Collections.unmodifiableMap(of(seat).forms);
    }

    /** The creature whose trick it wears; null for none. */
    public String trophy(int seat) {
        return of(seat).trophy;
    }

    /** (THINGS) The weapon or the charm the hero in this seat has on, by name; null for none. */
    public String wears(int seat, Treasure.Kind kind) {
        return kind == Treasure.Kind.WEAPON ? of(seat).weapon : kind == Treasure.Kind.CHARM ? of(seat).charm : null;
    }

    /** (THINGS) Is that one the great one? */
    public boolean great(int seat, Treasure.Kind kind) {
        return kind == Treasure.Kind.WEAPON ? of(seat).greatWeapon : kind == Treasure.Kind.CHARM && of(seat).greatCharm;
    }

    /** (THINGS) The band's relics it has a part in, by name, as they were won. */
    List<String> relics(int seat) {
        return Collections.unmodifiableList(of(seat).relics);
    }

    /** (THINGS) It has this from now on: a weapon or a charm in the place of its last one, or the great one of what it has; a relic beside the others. ({@link #dress} puts it on.) */
    void puts(int seat, Treasure.Item x, boolean great) {
        Grown.Taken t = of(seat);
        switch (x.kind) {
            case WEAPON -> {
                t.greatWeapon = great;
                t.weapon = x.id;
            }
            case CHARM -> {
                t.greatCharm = great;
                t.charm = x.id;
            }
            default -> t.relics.add(x.id);
        }
    }

    /** (THINGS, from home) It lays its weapon down, or its part in this relic. */
    void lays(int seat, Treasure.Item x) {
        Grown.Taken t = of(seat);
        if (x.kind == Treasure.Kind.WEAPON) {
            t.weapon = null;
            t.greatWeapon = false;
        } else {
            t.relics.remove(x.id);
        }
    }

    /** The offers since a knot could first be taken that showed none. */
    public int knotWait(int seat) {
        return knotWait.getOrDefault(seat, 0);
    }

    /**
     * Puts on a hero what its seat has taken: its moves, its numbers and its rows are made again, and the first time its plain
     * growth is added. For a hero just made at its level, and for one whose growth has changed; its health stays within its most.
     */
    public void dress(Unit u, int seat) {
        boolean anew = u.grown == null;
        int hp = u.hp;
        Grown.put(k, growth, u, of(seat));
        if (!anew) u.hp = Math.min(hp, u.maxHp);
    }

    // ================================================================================= what a journey sets off with from home ({@code Carried})

    /** The spell this hero begins with in the place of its class's first, which comes when this one would have. It stands anew once it is dressed. */
    public void beginsWith(int seat, String spell) {
        of(seat).first = spell;
    }

    /** A spell of this hero is evolved from the start. */
    public void evolved(int seat, String spell, String form) {
        of(seat).forms.put(spell, form);
    }

    /** So many cards on the table at every level-up; 0: as the rules have it. */
    public void offers(int n) {
        offers = n;
    }

    /** What every hero has eaten, each as a trophy is written, in place of what it had. */
    public void band(List<JsonObject> dishes) {
        List<Growth.Trophy> all = dishes.stream().map(Growth.Trophy::new).toList();
        List<Unit> p = party.get();
        for (int seat = 0; seat < p.size(); seat++) if (p.get(seat).hero && (!all.isEmpty() || taken.containsKey(seat))) of(seat).band = all;
    }

    // ================================================================================= what the run says

    /** A land begins: the band may look again so many times in it (RD.LOOKS); what was not used of the last one's is gone. */
    public void land() {
        looks = own(k);
    }

    /** More looks than the land's own (a torn page). */
    public void moreLooks(int n) {
        looks += n;
    }

    /**
     * A level is reached: a card for each hero at each even level past {@code from}, up to {@code to}, in seat order. Said before the
     * heroes are made at the new level: an offer reads each as it stands.
     */
    public void levels(int from, int to) {
        cardsFor(from, to);
        if (offer == null) nextCard();
    }

    private void cardsFor(int from, int to) {
        for (int lv = from + 1; lv <= to; lv++) if (lv % 2 == 0 && !(first && lv == FIRST)) cardsOf(lv);
    }

    private void cardsOf(int lv) {
        if (k.GROW_CARDS == 0) return;
        List<Unit> p = party.get();
        for (int seat = 0; seat < p.size(); seat++) if (p.get(seat).hero) cardsDue.add(new Due(seat, lv));
    }

    /** This band walks a journey whose first night evolves a spell (RD.FIRST_FORM), or it does not. */
    public void firstForm(boolean on) {
        first = on;
    }

    /** With {@link #firstForm}: the first mini-boss is down, and leaves the card the first night did not bring, dealt at the level the heroes have. They stand, so each is dressed as it takes one ({@link #worn}). */
    public void firstCard(int level) {
        cardsOf(level);
        if (offer == null) nextCard();
    }

    /** A card was taken by a hero who stays as it is (no level-up makes it anew): its numbers follow. */
    public void worn(int seat) {
        dress(party.get().get(seat), seat);
    }

    /**
     * A band that came this far without growth (the server turned it on under way): the cards of the levels behind it and a form for
     * each mini-boss and boss it beat are due, and this land's look. {@link #resume} asks for them.
     */
    public void owes(int level, int bigs) {
        int forms = !first ? bigs : bigs - (bigs > 0 ? 1 : 0) + (level >= FIRST ? 1 : 0);
        for (int i = 0; i < forms; i++) formsForAll();
        cardsFor(1, level);
        if (first && bigs > 0) cardsOf(level);
        land();
    }

    /** The bar a hero brings from before growth: its player chose it. */
    public void brings(int seat, List<Skill> kit) {
        of(seat).bar = kit.stream().map(s -> s.name).toList();
    }

    /** A fight is won: a trophy taken in it is worn from the next one on. */
    public void won() {
        List<Unit> p = party.get();
        for (int seat = 0; seat < p.size(); seat++) {
            Unit u = p.get(seat);
            String t = u.hero && u.grown != null ? u.grown.taken.trophy : null;
            if (t == null || t.equals(of(seat).trophy)) continue;
            of(seat).trophy = t;
            dress(u, seat);
            notes.add("  " + u.name + " wears " + growth.trophy(t).name);
        }
    }

    /** A mini-boss or a boss is down: each hero with a spell that may still take a form takes one, in seat order. */
    public void big() {
        formsForAll();
        if (evolving == null) nextForm();
    }

    private void formsForAll() {
        if (k.GROW_FORMS == 0) return;
        List<Unit> p = party.get();
        for (int seat = 0; seat < p.size(); seat++) if (p.get(seat).hero) formsDue.add(seat);
    }

    /**
     * A hero made anew a level or more up, at {@code u.level}, in the place of one of level {@code from}: the spells learned since go
     * onto its bar while there is room, and it is dressed. Those past the bar are returned: for each its player says what goes
     * ({@link #letsGo}).
     */
    public List<Skill> learns(Unit u, int seat, int from) {
        Grown.Taken t = of(seat);
        List<String> bar = t.bar != null ? new ArrayList<>(t.bar) : Growth.carried(u.def, from, t.forms, k.CARRY, t.first);
        List<Skill> past = new ArrayList<>();
        for (int lv = from + 1; lv <= u.level; lv++) {
            for (UnitDef.Learn l : u.def.kit) {
                String n = l.skill.name;
                if (Growth.at(u.def, l, t.first) != lv || bar.contains(n)) continue;
                if (bar.size() < 1 + k.CARRY) bar.add(n);
                else past.add(growth.move(n, t.forms, t.cards, u.name));
            }
        }
        t.bar = bar;
        dress(u, seat);
        return past;
    }

    /** A spell as the hero in this seat casts it, whether it carries it or not. */
    public Skill move(int seat, Unit u, String spell) {
        Grown.Taken t = of(seat);
        return growth.move(spell, t.forms, t.cards, u.name);
    }

    /** What the simulated player lets go of these when {@code learned} comes past the bar: as {@link Growth#letGo}. */
    public Skill wiseGone(Unit u, int seat, Skill learned) {
        List<String> five = new ArrayList<>();
        for (Skill s : u.kit) if (!s.strike) five.add(s.name);
        five.add(learned.name);
        String gone = Growth.letGo(u.name, five, learned.name, of(seat).forms);
        for (Skill s : u.kit) if (s.name.equals(gone)) return s;
        return learned;
    }

    /** One spell goes and the one just learned takes its place on the bar; the learned one itself: the bar stays as it was. */
    public void letsGo(Unit u, int seat, String learned, String gone) {
        Grown.Taken t = of(seat);
        List<String> bar = new ArrayList<>(t.bar != null ? t.bar : Growth.carried(u.def, u.level, t.forms, k.CARRY, t.first));
        int at = bar.indexOf(gone);
        if (!gone.equals(learned)) {
            if (at < 1) throw new IllegalArgumentException(u.name + " does not carry " + gone);
            bar.set(at, learned);
        }
        t.bar = bar;
        dress(u, seat);
    }

    // ================================================================================= the questions

    /** Is one of the two questions open? */
    public boolean asks() {
        return offer != null || evolving != null;
    }

    /** The cards on the table for the hero whose turn it is; null: no card is due. */
    public Offer offer() {
        return offer;
    }

    /** The card in this slot of {@link #offer} is taken: a new one at its first step, one the hero holds at its next. */
    public void take(int slot) {
        take(slot, false);
    }

    /** ... worn: the hero puts it on at once, before the next card is dealt, as no level-up makes it anew. */
    public void take(int slot, boolean worn) {
        Offer o = open();
        if (slot < 0 || slot >= o.cards.size()) throw new IllegalArgumentException("no card in slot " + slot);
        String id = o.cards.get(slot);
        int step = of(o.seat).cards.merge(id, 1, Integer::sum);
        notes.add(shown(o) + ", takes " + id + " " + step);
        if (worn) dress(party.get().get(o.seat), o.seat);
        nextCard();
    }

    /** How often the band may still look again. */
    public int looks() {
        return looks;
    }

    /** The cards on the table are turned over for others: one of them lies there again only when nothing else is left. Costs a look. */
    public void lookAgain() {
        Offer o = open();
        if (looks < 1) throw new IllegalStateException("the band has no look left in this land");
        looks--;
        notes.add(shown(o) + ", looks again");
        List<String> others = deal(party.get().get(o.seat), o.seat, o.level, o.cards);
        if (others.isEmpty()) nextCard();
        else offer = new Offer(o.seat, o.level, others);
    }

    private Offer open() {
        if (offer == null) throw new IllegalStateException("no card is offered");
        return offer;
    }

    private String shown(Offer o) {
        return "  " + party.get().get(o.seat).name + " at level " + o.level + ": " + String.join(" | ", o.cards);
    }

    private void nextCard() {
        offer = null;
        if (whose >= 0) {
            byHero();
            return;
        }
        while (offer == null && !cardsDue.isEmpty()) offer = table(cardsDue.poll());
    }

    /** The cards that lie before a hero at a level: those it was dealt before, or a new deal; null: there is none for it. */
    private Offer table(Due d) {
        List<String> on = dealt.remove(d);
        if (on == null) on = deal(party.get().get(d.seat), d.seat, d.level, List.of());
        return on.isEmpty() ? null : new Offer(d.seat, d.level, on);
    }

    /** The hero whose turn it is to take a form, with the spells that may; null: no form is due. */
    public Evolving evolving() {
        return evolving;
    }

    /** The hero of {@link #evolving} takes this form for this spell, for the whole run. */
    public void become(String spell, String form) {
        Evolving e = evolving;
        if (e == null) throw new IllegalStateException("no form is due");
        if (!e.forms.getOrDefault(spell, List.of()).contains(form)) throw new IllegalArgumentException(spell + " cannot become " + form + " here");
        become(e.seat, spell, form);
        nextForm();
    }

    private void become(int seat, String spell, String form) {
        Unit u = party.get().get(seat);
        of(seat).forms.put(spell, form);
        dress(u, seat);
        notes.add("  " + u.name + ": " + spell + " becomes " + form);
    }

    private void nextForm() {
        evolving = null;
        if (whose >= 0) {
            byHero();
            return;
        }
        while (evolving == null && !formsDue.isEmpty()) evolving = formOf(formsDue.poll());
    }

    /** The question which spell of this hero takes which form; null: none of its spells may, or FORCE has answered it. */
    private Evolving formOf(int seat) {
        Map<String, String> want = growth.forced(k.FORCE).forms();
        Map<String, List<String>> may = new LinkedHashMap<>();
        String sure = null;
        for (String s : plain(seat)) {
            String w = want.get(s);                 // FORCE, for measuring: that form without a question, or never one
            if (w == null) may.put(s, growth.formsOf(s).stream().map(x -> x.id).toList());
            else if (sure == null && !w.equals("plain")) sure = s;
        }
        if (sure != null) become(seat, sure, want.get(sure));
        return sure != null || may.isEmpty() ? null : new Evolving(seat, Collections.unmodifiableMap(may));
    }

    /** The spells of this hero that have no form yet and could take one: those on its bar in their order, then its Signature. */
    private List<String> plain(int seat) {
        Unit u = party.get().get(seat);
        List<Skill> all = new ArrayList<>(u.kit.subList(1, u.kit.size()));
        all.add(u.sig);
        List<String> out = new ArrayList<>();
        for (Skill s : all) if (!of(seat).forms.containsKey(s.name) && !growth.formsOf(s.name).isEmpty()) out.add(s.name);
        return out;
    }

    // ================================================================================= hero by hero

    /**
     * This hero's questions come before the others' from now on: its forms, then its cards, one after another; then the others', each hero's together, by
     * their seats, and at any time another may be put first. Cards that lie before a hero and are not taken stay that hero's: who goes on to somebody else and
     * comes back finds the same. Where nobody is ever put first, nothing is asked in another order than the seats', and nothing else is drawn. False: this
     * hero has nothing to be asked here.
     */
    public boolean first(int seat) {
        if (offer != null) {
            Due d = new Due(offer.seat, offer.level);
            cardsDue.addFirst(d);
            dealt.put(d, offer.cards);
        }
        if (evolving != null) formsDue.addFirst(evolving.seat);
        offer = null;
        evolving = null;
        whose = seat;
        byHero();
        return asked() == seat;
    }

    /** Nobody is first any more: what comes next is asked in seat order again. */
    public void inOrder() {
        if (!asks()) whose = -1;
    }

    /** The hero put first, whether or not it has a question left; -1: nobody is. */
    public int whose() {
        return whose;
    }

    /** The seat of the hero whose question is open; -1: none is. */
    public int asked() {
        return evolving != null ? evolving.seat : offer != null ? offer.seat : -1;
    }

    /** Is a card still due, the one on the table among them? */
    public boolean cardsWait() {
        return offer != null || !cardsDue.isEmpty();
    }

    /** Has this hero something to be asked, now or when its turn comes? */
    public boolean waits(int seat) {
        if (evolving != null && evolving.seat == seat || offer != null && offer.seat == seat) return true;
        if (formsDue.contains(seat)) {
            Map<String, String> want = growth.forced(k.FORCE).forms();
            for (String s : plain(seat)) if (!want.containsKey(s)) return true;
        }
        for (Due d : cardsDue) if (d.seat == seat && (dealt.containsKey(d) || any(seat, d.level))) return true;
        return false;
    }

    /** How many forms this hero is still to be asked for, the open question among them, and how many cards. */
    public int formsLeft(int seat) {
        Map<String, String> want = growth.forced(k.FORCE).forms();
        int n = (int) formsDue.stream().filter(s -> s == seat).count() + (evolving != null && evolving.seat == seat ? 1 : 0);
        return Math.min(n, (int) plain(seat).stream().filter(s -> !want.containsKey(s)).count());
    }

    public int cardsLeft(int seat) {
        return (int) cardsDue.stream().filter(d -> d.seat == seat).count() + (offer != null && offer.seat == seat ? 1 : 0);
    }

    /** Would a deal at this level lay a card before this hero? (A knot alone may or may not come: none, then.) */
    private boolean any(int seat, int level) {
        Unit u = party.get().get(seat);
        List<String> names = carriedAt(u, seat, level);
        Map<String, Integer> given = growth.forced(k.FORCE).cards(), got = of(seat).cards;
        for (Growth.Card c : growth.cardsOf(u.name)) if (!c.knot() && !given.containsKey(c.id) && got.getOrDefault(c.id, 0) < c.cap && ofUse(u, c, names)) return true;
        return false;
    }

    /** One question is open at a time: a form or a card of the hero put first, or, when it has none left, of the first by the seats who has. */
    private void byHero() {
        while (evolving == null && offer == null) {
            int seat = due(whose) ? whose : -1;
            for (int s = 0; seat < 0 && s < party.get().size(); s++) if (due(s)) seat = s;
            if (seat < 0) return;
            int its = seat;
            if (formsDue.removeFirstOccurrence(seat)) evolving = formOf(seat);
            else {
                Due d = cardsDue.stream().filter(x -> x.seat == its).findFirst().orElseThrow();
                cardsDue.removeFirstOccurrence(d);
                offer = table(d);
            }
        }
    }

    private boolean due(int seat) {
        return formsDue.contains(seat) || cardsDue.stream().anyMatch(d -> d.seat == seat);
    }

    /** What the picks did since the last call, as a run's log says it; then gone. */
    public List<String> notes() {
        List<String> out = List.copyOf(notes);
        notes.clear();
        return out;
    }

    // ================================================================================= a card's next step, given (training, a lesson)

    /** The cards of the hero in this seat that have a next step, in the order it took them; not one whose spell it has let go. */
    public List<String> learnable(int seat) {
        Unit u = party.get().get(seat);
        List<String> names = new ArrayList<>(), out = new ArrayList<>();
        for (Skill s : u.kit) names.add(s.name);
        for (Map.Entry<String, Integer> e : of(seat).cards.entrySet()) {
            Growth.Card c = growth.card(e.getKey());
            if (!c.knot() && e.getValue() < c.cap && ofUse(u, c, names)) out.add(c.id);
        }
        return out;
    }

    /** The next step of a card the hero in this seat holds. */
    public void step(int seat, String card) {
        if (!learnable(seat).contains(card)) throw new IllegalArgumentException("seat " + seat + " has no next step of " + card);
        of(seat).cards.merge(card, 1, Integer::sum);
        dress(party.get().get(seat), seat);
    }

    // ================================================================================= the deal

    /** Is a card of any use to this hero with these spells on its bar? */
    private static boolean ofUse(Unit u, Growth.Card c, Collection<String> names) {
        if (!c.on.isEmpty()) {
            boolean any = false;
            for (String n : c.on) any |= names.contains(n) || n.equals(u.sig.name);
            if (!any) return false;
        }
        if (c.react != null && (u.reaction == null || !u.reaction.label.equals(c.react))) return false;
        if (c.power != null && (u.classPower == null || !u.classPower.label.equals(c.power))) return false;
        if (c.lays == null) return true;
        boolean lays = lays(u.sig, c.lays);
        for (Skill s : u.kit) lays |= lays(s, c.lays);
        return lays;
    }

    private static boolean lays(Skill s, String word) {
        return s.kw != null && s.kw.word.equals(word);
    }

    /** The bar this hero will have at a level it is on the way to: what it carries, and what it learns by then in its class's way. */
    private List<String> carriedAt(Unit u, int seat, int level) {
        Grown.Taken t = of(seat);
        return t.bar == null ? Growth.carried(u.def, level, t.forms, k.CARRY, t.first)
                : Growth.learn(u.def, new ArrayList<>(t.bar), u.level, level, t.forms, k.CARRY, t.first);
    }

    /**
     * The cards offered to one hero at an even level. Draws, in this order: if it holds a card with a step left, one unit against
     * UP_LEAN, and under it one pick among those; if a knot may be taken (it holds both its cards), one unit against KNOT_START +
     * KNOT_STEP x the offers since that showed none, and under it one pick among the knots; one weighted pick for each open slot
     * (UP_TAG_W for a tag held); if every slot is a step more and a new card is left, one pick among the new.
     *
     * @param but the cards that were on the table and are turned over for these: a slot takes one of them again only when nothing else
     *            is left, a knot never, and the wait for a knot, which counts offers, does not grow
     */
    private List<String> deal(Unit u, int seat, int level, List<String> but) {
        Map<String, Integer> got = of(seat).cards;
        Map<String, Integer> given = growth.forced(k.FORCE).cards();
        List<String> names = carriedAt(u, seat, level);
        List<Growth.Card> cards = new ArrayList<>(), others = new ArrayList<>(), knots = new ArrayList<>(), held = new ArrayList<>();
        for (Growth.Card c : growth.cardsOf(u.name)) {
            if (given.containsKey(c.id)) continue;
            if (c.knot()) {
                if (!got.containsKey(c.id) && got.keySet().containsAll(c.needs) && !but.contains(c.id)) knots.add(c);
            } else if (got.getOrDefault(c.id, 0) < c.cap && ofUse(u, c, names)) {
                cards.add(c);
                if (but.contains(c.id)) continue;
                others.add(c);
                if (got.containsKey(c.id)) held.add(c);
            }
        }
        Set<String> tags = new HashSet<>();
        for (String id : got.keySet()) tags.add(growth.card(id).tag);
        List<Growth.Card> slots = new ArrayList<>();
        if (!held.isEmpty() && rng.unit() < k.UP_LEAN) slots.add(held.get(rng.pick(held.size())));
        Growth.Card knot = null;
        if (!knots.isEmpty()) {
            int wait = knotWait(seat);
            if (rng.unit() < k.KNOT_START + k.KNOT_STEP * wait) knot = knots.get(rng.pick(knots.size()));
            knotWait.put(seat, knot != null ? 0 : but.isEmpty() ? wait + 1 : wait);
        }
        List<Growth.Card> left = new ArrayList<>(others);
        left.removeAll(slots);
        while (slots.size() < (offers > 0 ? offers : k.UP_OFFER) - (knot != null ? 1 : 0)) {
            if (left.isEmpty()) {
                left.addAll(cards);
                left.removeAll(slots);
            }
            if (left.isEmpty()) break;
            double[] w = new double[left.size()];
            for (int i = 0; i < w.length; i++) w[i] = tags.contains(left.get(i).tag) ? k.UP_TAG_W : 1;
            slots.add(left.remove(rng.pick(w, w.length)));
        }
        if (k.UP_NEW_MIN != 0 && knot == null && !slots.isEmpty() && slots.stream().allMatch(c -> got.containsKey(c.id))) {
            List<Growth.Card> fresh = fresh(others, slots, got);
            if (fresh.isEmpty()) fresh = fresh(cards, slots, got);
            if (!fresh.isEmpty()) slots.set(slots.size() - 1, fresh.get(rng.pick(fresh.size())));
        }
        if (knot != null) slots.add(knot);
        return slots.stream().map(c -> c.id).toList();
    }

    private static List<Growth.Card> fresh(List<Growth.Card> of, List<Growth.Card> slots, Map<String, Integer> got) {
        List<Growth.Card> out = new ArrayList<>();
        for (Growth.Card c : of) if (!got.containsKey(c.id) && !slots.contains(c)) out.add(c);
        return out;
    }

    // ================================================================================= a saved run

    /** Everything above but the notes: by the names of cards, forms, spells and creatures. {@link #read} takes it back. */
    public JsonObject toJson() {
        JsonObject o = new JsonObject();
        JsonObject all = new JsonObject();
        for (Map.Entry<Integer, Grown.Taken> e : taken.entrySet()) {
            Grown.Taken t = e.getValue();
            JsonObject x = new JsonObject();
            JsonObject f = new JsonObject();
            t.forms.forEach(f::addProperty);
            x.add("forms", f);
            JsonArray c = new JsonArray();             // a list, so the order taken holds
            for (Map.Entry<String, Integer> s : t.cards.entrySet()) {
                JsonObject one = new JsonObject();
                one.addProperty("id", s.getKey());
                one.addProperty("step", s.getValue());
                c.add(one);
            }
            x.add("cards", c);
            if (t.trophy != null) x.addProperty("trophy", t.trophy);
            if (t.bar != null) x.add("bar", words(t.bar));
            if (t.first != null) x.addProperty("first", t.first);
            if (!t.band.isEmpty()) {
                JsonArray b = new JsonArray();
                t.band.forEach(d -> b.add(d.said));
                x.add("band", b);
            }
            if (t.weapon != null) x.addProperty("weapon", t.weapon);
            if (t.charm != null) x.addProperty("charm", t.charm);
            if (t.greatWeapon) x.addProperty("greatWeapon", true);
            if (t.greatCharm) x.addProperty("greatCharm", true);
            if (!t.relics.isEmpty()) x.add("relics", words(t.relics));
            all.add(Integer.toString(e.getKey()), x);
        }
        o.add("taken", all);
        JsonObject w = new JsonObject();
        for (Map.Entry<Integer, Integer> e : knotWait.entrySet()) w.addProperty(Integer.toString(e.getKey()), e.getValue());
        o.add("knotWait", w);
        o.addProperty("looks", looks);
        if (offers > 0) o.addProperty("offers", offers);
        if (offer != null) {
            JsonObject x = due(offer.seat, offer.level);
            x.add("cards", words(offer.cards));
            o.add("offer", x);
        }
        JsonArray later = new JsonArray();
        Set<Due> lies = new HashSet<>(dealt.keySet());
        for (Due d : cardsDue) {
            JsonObject x = due(d.seat, d.level);
            if (lies.remove(d)) x.add("cards", words(dealt.get(d)));       // they lay before this hero already
            later.add(x);
        }
        o.add("cardsDue", later);
        if (whose >= 0) {
            o.addProperty("first", whose);
            if (evolving != null) o.addProperty("asked", evolving.seat);        // (it may be another's than the one put first, who has a card due since)
        }
        JsonArray f = new JsonArray();
        if (evolving != null) f.add(evolving.seat);     // the question itself is read off the hero again
        for (int s : formsDue) f.add(s);
        o.add("formsDue", f);
        return o;
    }

    private static JsonObject due(int seat, int level) {
        JsonObject x = new JsonObject();
        x.addProperty("seat", seat);
        x.addProperty("level", level);
        return x;
    }

    private static JsonArray words(Collection<String> list) {
        JsonArray a = new JsonArray();
        for (String s : list) a.add(s);
        return a;
    }

    /**
     * Takes back what {@link #toJson} wrote. A card, a form, a spell or a trophy the game no longer has is dropped with a note; what
     * is not in the save is none. The questions stand again once the party does: {@link #resume}.
     */
    public void read(JsonObject o, List<String> lost) {
        taken.clear();
        knotWait.clear();
        cardsDue.clear();
        formsDue.clear();
        dealt.clear();
        offer = null;
        evolving = null;
        whose = Json.whole(o, "first", -1);
        form = Json.whole(o, "asked", -1);
        if (Json.has(o, "taken")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("taken").entrySet()) {
            JsonObject x = e.getValue().getAsJsonObject();
            Grown.Taken t = of(Integer.parseInt(e.getKey()));
            if (Json.has(x, "forms")) for (Map.Entry<String, JsonElement> f : x.getAsJsonObject("forms").entrySet()) {
                Growth.Form form = growth.form(f.getValue().getAsString());
                if (form == null || !form.base.equals(f.getKey())) lost.add("the form \"" + f.getValue().getAsString() + "\" of " + f.getKey() + " is no longer in the game: the spell is plain again");
                else t.forms.put(f.getKey(), form.id);
            }
            if (Json.has(x, "cards")) for (JsonElement c : x.getAsJsonArray("cards")) {
                String id = Json.str(c.getAsJsonObject(), "id", null);
                Growth.Card card = growth.card(id);
                if (card == null) lost.add("the card \"" + id + "\" is no longer in the game: dropped");
                else t.cards.put(id, Math.max(1, Math.min(card.cap, Json.whole(c.getAsJsonObject(), "step", 1))));
            }
            t.trophy = Json.str(x, "trophy", null);
            if (t.trophy != null && growth.trophy(t.trophy) == null) {
                lost.add("the trophy of a " + t.trophy + " is no longer in the game: dropped");
                t.trophy = null;
            }
            if (Json.has(x, "bar")) t.bar = Move.words(x.get("bar"));
            t.first = Json.str(x, "first", null);
            if (Json.has(x, "band")) t.band = x.getAsJsonArray("band").asList().stream().map(b -> new Growth.Trophy(b.getAsJsonObject())).toList();
            t.weapon = thing(Json.str(x, "weapon", null), lost);
            t.charm = thing(Json.str(x, "charm", null), lost);
            t.greatWeapon = t.weapon != null && Json.flag(x, "greatWeapon", false);
            t.greatCharm = t.charm != null && Json.flag(x, "greatCharm", false);
            if (Json.has(x, "relics")) for (String r : Move.words(x.get("relics"))) if (thing(r, lost) != null) t.relics.add(r);
        }
        if (Json.has(o, "knotWait")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("knotWait").entrySet()) knotWait.put(Integer.parseInt(e.getKey()), e.getValue().getAsInt());
        looks = Json.whole(o, "looks", 0);
        offers = Json.whole(o, "offers", 0);
        if (Json.has(o, "offer")) {
            JsonObject x = o.getAsJsonObject("offer");
            List<String> on = known(x);
            Due d = new Due(Json.whole(x, "seat", 0), Json.whole(x, "level", 2));
            if (on.isEmpty()) cardsDue.add(d);          // dealt again
            else offer = new Offer(d.seat, d.level, List.copyOf(on));
        }
        if (Json.has(o, "cardsDue")) for (JsonElement e : o.getAsJsonArray("cardsDue")) {
            JsonObject x = e.getAsJsonObject();
            Due d = new Due(Json.whole(x, "seat", 0), Json.whole(x, "level", 2));
            cardsDue.add(d);
            if (Json.has(x, "cards") && !known(x).isEmpty()) dealt.put(d, List.copyOf(known(x)));
        }
        if (Json.has(o, "formsDue")) for (JsonElement e : o.getAsJsonArray("formsDue")) formsDue.add(e.getAsInt());
    }

    /** (THINGS) A thing in a save: its name, or null for one the game no longer has. */
    private String thing(String id, List<String> lost) {
        if (id == null || growth.treasure().item(id) != null) return id;
        lost.add("the thing \"" + id + "\" is no longer in the game: dropped");
        return null;
    }

    /** The cards of an offer in a save that the game still has. */
    private List<String> known(JsonObject x) {
        List<String> on = new ArrayList<>();
        for (String id : Move.words(x.get("cards"))) if (growth.card(id) != null) on.add(id);
        return on;
    }

    /** Whose form was asked for as it was saved, where a hero was put first; -1: nobody's. */
    private int form = -1;

    /** The party stands again after {@link #read}: the open question too. */
    public void resume() {
        if (whose >= 0) {
            if (offer == null && evolving == null && form >= 0 && formsDue.removeFirstOccurrence(form)) evolving = formOf(form);
            byHero();
            return;
        }
        if (evolving == null) nextForm();
        if (offer == null) nextCard();
    }
}
