package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.foot.Questions;
import dev.fragment.rpg.foot.Telling;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.SimTraveller;
import dev.fragment.rpg.stage.Asks;
import dev.fragment.rpg.stage.Page;
import dev.fragment.rpg.stage.Pages;
import dev.fragment.rpg.stage.Words;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BiConsumer;
import java.util.function.Consumer;
import java.util.function.IntFunction;

/**
 * The pages between the fights as the code sends them, for the proof's pictures and for {@link PageTest}: a hero's picks out of
 * growth's own data, a journey's questions and what its calls told as whole journeys meet them, a night, the end of a run.
 */
final class PageScenes {
    /** The band of a coop run, seat by seat, by the people who play those classes here. */
    static final String[] BAND = {"Tank", "Warrior", "Mage", "Healer"};

    final Kit kit = Kit.load();
    final Look look = Look.load();
    final RulesData data = RulesData.defaults();
    final Rules k = played();
    final Growth growth = Growth.defaults(data);
    final Pages pages = new Pages(k, growth, Words.defaults());
    private final Heroes heroes = look.heroes;

    /** The played set with growth's second version on. */
    static Rules played() {
        Rules k = Rules.play().copy();
        k.set("GROWTH", 2);
        return k;
    }

    /** The first of the ten who is of a class. */
    PageView.Seat seat(String cls) {
        for (Heroes.Person p : heroes.all()) if (p.cls().equals(cls)) return new PageView.Seat(p.name(), cls, "Face_" + Kit.key(p.name()));
        throw new IllegalArgumentException("nobody is a " + cls);
    }

    IntFunction<PageView.Seat> band() {
        return i -> i >= 0 && i < BAND.length ? seat(BAND[i]) : null;
    }

    /** The whole HUD a page lies in, the band's four plates in it. */
    UICommandBuilder start() {
        UICommandBuilder cmd = new UICommandBuilder();
        for (String f : BattleHud.FILES) cmd.append(BattleHud.DIR + f);
        for (String f : BattleHud.PAGES) cmd.append(BattleHud.DIR + f);
        for (int i = 0; i < BAND.length; i++) {
            Unit u = Unit.hero(k, data.hero(BAND[i]), 4);
            PageView.Seat s = seat(BAND[i]);
            BattleHud.partyRow(cmd, kit, i, BAND.length, true, false, i == 0, BattleHud.Face.piece(s.piece()), true, look.pics());
            int hp = (int) (u.maxHp * new double[]{0.72, 0.41, 0.93, 1.0}[i]);
            BattleHud.partyLoss(cmd, kit, i, hp, u.maxHp);
            BattleHud.partyHp(cmd, kit, i, hp, u.maxHp);
            BattleHud.partyMana(cmd, kit, i, u.mana, u.maxMana);
            BattleHud.partyCharge(cmd, i, 20 * i);
            BattleHud.partyStatuses(cmd, i, List.of());
        }
        return cmd;
    }

    UICommandBuilder page(Page p, int raised, String note, IntFunction<PageView.Seat> seats) {
        return page(p, raised, -1, note, seats);
    }

    /** turned: the card a second look is taken at, or -1. */
    UICommandBuilder page(Page p, int raised, int turned, String note, IntFunction<PageView.Seat> seats) {
        UICommandBuilder cmd = start();
        PageView.draw(cmd, kit, look, p, raised, turned, note, seats);
        return cmd;
    }

    // ------------------------------------------------------------------------------------------------- the picks

    Unit hero(String cls, int level) {
        return Unit.hero(k, data.hero(cls), level);
    }

    /** A pick of cards as it could stand on the table: steps of the cards held, and what else the class has. */
    Page.Cards offer(String cls, int level, List<String> ids, Map<String, Integer> held, Map<String, String> forms) {
        return pages.offer(hero(cls, level), 0, level, ids, held, forms, Pages.again(1, 1));
    }

    /** Every spell of a class that has forms, its Signature among them. */
    List<String> spells(String cls) {
        var d = data.hero(cls);
        List<String> out = new ArrayList<>();
        for (var l : d.kit) out.add(l.skill.name);
        if (d.sig != null) out.add(d.sig.name);
        return out.stream().filter(s -> !growth.formsOf(s).isEmpty()).toList();
    }

    /** The forms of a hero's spells that have none yet. */
    Page.Cards evolve(String cls, int level, String spell, Map<String, String> taken, Map<String, Integer> held) {
        Unit u = hero(cls, level);
        Map<String, List<String>> can = new LinkedHashMap<>();
        List<String> spells = new ArrayList<>();
        for (var l : u.def.kit) if (l.level <= level) spells.add(l.skill.name);
        if (u.def.sig != null) spells.add(u.def.sig.name);
        for (String s : spells) {
            List<String> f = growth.formsOf(s).stream().map(x -> x.id).toList();
            if (!f.isEmpty() && !taken.containsKey(s)) can.put(s, f);
        }
        for (String s : List.copyOf(can.keySet())) if (can.size() > PageView.TABS && !s.equals(spell)) can.remove(s);          // (a hero carries five and the Signature)
        return pages.evolve(u, 0, level, can, spell, taken, held);
    }

    /** A spell comes past the bar: four of the others carried, those named in the forms they have. */
    Page.Learn learn(String cls, int level, String learned, List<String> carried, Map<String, String> forms, Map<String, Integer> held) {
        Unit u = hero(cls, level);
        dev.fragment.rpg.rules.Skill it = null;
        List<dev.fragment.rpg.rules.Skill> has = new ArrayList<>();
        for (var l : u.def.kit) if (l.skill.name.equals(learned)) it = l.skill;
        for (String n : carried) for (var l : u.def.kit) if (l.skill.name.equals(n)) has.add(l.skill);
        return pages.learn(u, 0, level, it, has, forms, held, true);
    }

    private static Map<String, Integer> held(Object... o) {
        Map<String, Integer> m = new LinkedHashMap<>();
        for (int i = 0; i < o.length; i += 2) m.put((String) o[i], (Integer) o[i + 1]);
        return m;
    }

    // ------------------------------------------------------------------------------------------------- a journey

    /** A host that shows nothing: the next question a choice leads to is kept. */
    static final class Silent implements Questions.Host {
        Asks next;
        Journey.Told told;

        @Override
        public void told(Journey.Told t) {
            told = t;
        }

        @Override
        public void ask(Asks q) {
            next = q;
        }

        @Override
        public void close() { }

        @Override
        public String name(int seat) {
            return seat >= 0 && seat < NAMES.length ? NAMES[seat] : "Someone";
        }
    }

    static final String[] NAMES = names();

    private static String[] names() {
        Heroes h = Look.load().heroes;
        String[] out = new String[BAND.length];
        for (int i = 0; i < out.length; i++) for (Heroes.Person p : h.all()) if (out[i] == null && p.cls().equals(BAND[i])) out[i] = p.name();
        return out;
    }

    /** Every question on foot a journey stands at, step by step, before it is answered; and what each call told. */
    static void walk(Rules k, RulesData d, long seed, BiConsumer<Journey, Asks> asked, Consumer<Telling> told) {
        SimTraveller t = new SimTraveller(k, d);
        Journey[] now = new Journey[1];
        t.told = x -> {
            Telling w = Telling.of(x, s -> NAMES[s], l -> Questions.named(now[0], s -> NAMES[s], l));
            if (w != null) told.accept(w);
        };
        Journey j = now[0] = JourneySim.journey(k, d, "coop", new Rng(seed), null);
        while (j.step() != Journey.Step.OVER) {
            for (Asks a : at(j)) asked.accept(j, a);
            j = now[0] = t.step(j);
        }
    }

    /** The questions there are to ask where a journey stands. */
    static List<Asks> at(Journey j) {
        Silent h = new Silent();
        List<Asks> out = new ArrayList<>();
        switch (j.step()) {
            case EVENT -> out.add(Questions.event(j, h));
            case PLACE -> {
                Journey.Place p = j.place();
                if (p.choosesWay()) out.add(Questions.wayUp(j, h));
                else if (p.id().equals("trader") || p.id().equals("shrine")) out.add(Questions.wares(j, h));
            }
            case NIGHT -> {
                for (Journey.Task t : Journey.Task.values()) out.add(Questions.station(j, h, t));
                out.add(Questions.goods(j, h));
                out.add(Questions.pack(j, h));
                out.add(Questions.dawn(j, h));
                for (Journey.Sleeper s : j.night().free()) out.add(Questions.evening(j, h, s.seat()));
            }
            default -> { }
        }
        return out;
    }

    /** A journey at its first night with two of the band given something to do. */
    static Journey evening(Rules k, RulesData d) {
        for (long seed = 1; seed <= 40; seed++) {
            SimTraveller t = new SimTraveller(k, d);
            Journey j = JourneySim.journey(k, d, "coop", new Rng(seed), null);
            while (j.step() != Journey.Step.NIGHT && j.step() != Journey.Step.OVER) j = t.step(j);
            if (j.step() == Journey.Step.OVER) continue;
            for (Journey.Station st : j.night().stations()) {
                if (st.task() != Journey.Task.COOK && st.task() != Journey.Task.WATCH || !st.open()) continue;
                int want = st.task() == Journey.Task.COOK ? 1 : 3;
                if (j.night().free().stream().anyMatch(s -> s.seat() == want) && st.seats().stream().anyMatch(s -> s.seat() == want && s.may())) j.send(want, st.task());
            }
            if (j.night().done().size() == 2) return j;
        }
        throw new IllegalStateException("no night of forty with a pot and a watch");
    }

    // ------------------------------------------------------------------------------------------------- the scenes

    List<HudScenes.Named> all() {
        List<HudScenes.Named> l = new ArrayList<>();
        IntFunction<PageView.Seat> mage = i -> seat("Mage"), warrior = i -> seat("Warrior"), healer = i -> seat("Healer");
        l.add(new HudScenes.Named("pick_mage", page(offer("Mage", 6, List.of("Twin Flame", "Overdraw", "Lucky Number"), held("Twin Flame", 1, "Long Burn", 2), Map.of()), -1, null, mage)));
        l.add(new HudScenes.Named("pick_raised", page(offer("Warrior", 8, List.of("Painted Die", "Hot Blood", "Unbroken"), held("Last Straw", 3, "One-Two", 1, "Crowd Pleaser", 2), Map.of("Heavy Blow", "Avalanche")), 1, null, warrior)));
        l.add(new HudScenes.Named("pick_first", page(offer("Mage", 2, List.of("Twin Flame", "Long Burn", "Lucky Number"), Map.of(), Map.of()), -1, null, mage)));
        l.add(new HudScenes.Named("pick_turned", page(offer("Warrior", 8, List.of("Painted Die", "Hot Blood", "Unbroken"), held("Last Straw", 3, "One-Two", 1, "Crowd Pleaser", 2), Map.of("Heavy Blow", "Avalanche")), -1, 1, null, warrior)));
        l.add(new HudScenes.Named("evolve_mage", page(evolve("Mage", 5, null, Map.of(), held("Twin Flame", 1)), -1, null, mage)));
        Page.Cards again = evolve("Mage", 5, "Fireball", Map.of(), held("Twin Flame", 1));
        UICommandBuilder pointed = page(again, -1, null, mage);
        PageView.point(pointed, kit, again, 0.45);
        l.add(new HudScenes.Named("evolve_again", pointed));
        l.add(new HudScenes.Named("evolve_raised", page(evolve("Healer", 9, "Smite", Map.of("Mend", "Undo"), held("Radiance", 1, "Prism", 1)), 6, null, healer)));
        Page.Cards evo = evolve("Mage", 5, "Frost Bolt", Map.of(), held("Twin Flame", 1));
        UICommandBuilder now = page(evo, evo.tabs().size(), null, mage);
        PageView.taken(now, kit, look, evo, 0, 9000, false);
        l.add(new HudScenes.Named("evolve_taken", now));
        Page.Learn hole = learn("Mage", 11, "Black Hole", List.of("Fireball", "Frost Bolt", "Lava Wave", "Earth Armor"), Map.of("Frost Bolt", "Ice Coffin", "Fireball", "Fire Hawk"), Map.of()),
                sanctuary = learn("Healer", 9, "Sanctuary", List.of("Mend", "Smite", "Circle", "Ward"), Map.of("Mend", "Firefly"), Map.of());
        l.add(new HudScenes.Named("learn_mage", page(hole, -1, null, mage)));
        l.add(new HudScenes.Named("learn_raised", page(hole, 1, null, mage)));
        l.add(new HudScenes.Named("learn_asked", page(hole, -1, 2, null, mage)));
        l.add(new HudScenes.Named("learn_keep", page(sanctuary, 4, null, healer)));
        UICommandBuilder learned = page(hole, 1, null, mage);
        PageView.taken(learned, kit, look, hole, 1, 90, false);
        l.add(new HudScenes.Named("learn_taken", learned));
        for (int t : new int[]{0, 220, 330, 420, 540, 700, 790, 835, 880, 970, 1105, 1150}) l.add(new HudScenes.Named("evolves_" + String.format("%04d", t), evolves(t)));
        Asks[] found = new Asks[6];
        int[] raise = {1, -1, 0, 1, -1, 0};
        String[] names = {"event", "helper", "shrine", "station", "beds", "trader"};
        List<Telling> tells = new ArrayList<>();
        for (long seed = 1; seed <= 40 && (java.util.Arrays.asList(found).contains(null) || tells.size() < 6); seed++) {
            walk(Rules.play(), data, seed, (j, a) -> {
                switch (j.step()) {
                    case EVENT -> {
                        if (found[0] == null && j.event().answers().stream().filter(Journey.Answer::rolls).count() >= 2) found[0] = a;
                        if (found[1] == null) {
                            Silent h = new Silent();
                            var q = Questions.event(j, h);
                            for (int i = 0; i < j.event().answers().size() && h.next == null; i++) if (j.event().answers().get(i).rolls() && j.event().answers().get(i).open() && !j.event().answers().get(i).canHelp().isEmpty()) q.pick(i);
                            found[1] = h.next;
                        }
                    }
                    case PLACE -> {
                        if (found[2] == null && j.place().id().equals("shrine")) found[2] = a;
                    }
                    case NIGHT -> {
                        String title = ((Page.Rows) a.page()).title();
                        if (found[3] == null && title.equals("The training post") && a.choices().size() > 3) found[3] = a;
                        if (found[4] == null && title.equals("The beds")) {
                            found[4] = a;
                        }
                        if (found[5] == null && title.equals("The trader")) found[5] = a;
                    }
                    default -> { }
                }
            }, w -> {
                if (w.faces().size() > 0 && w.sum() != null && tells.stream().noneMatch(x -> x.mood() == w.mood() && x.faces().size() == w.faces().size()) && w.chips().size() > 0) tells.add(w);
            });
        }
        for (int i = 0; i < found.length; i++) {
            if (found[i] == null) continue;
            UICommandBuilder cmd = page(found[i].page(), raise[i], null, band());
            l.add(new HudScenes.Named("page_" + names[i], cmd));
        }
        for (int i = 0; i < Math.min(5, tells.size()); i++) {
            UICommandBuilder cmd = start();
            told(cmd, tells.get(i), Throws.LAST);
            l.add(new HudScenes.Named("tell_" + tells.get(i).mood().name().toLowerCase(java.util.Locale.ROOT) + "_" + tells.get(i).faces().size(), cmd));
        }
        Journey night = evening(Rules.play(), data);
        UICommandBuilder who = page(Questions.dawn(night, new Silent()).page(), 0, null, band());
        PageView.evenings(who, kit, PageView.evenings(kit, look, night.night(), BAND.length, s -> NAMES[s]));
        l.add(new HudScenes.Named("page_night", who));
        UICommandBuilder one = page(Questions.evening(night, new Silent(), night.night().free().getFirst().seat()).page(), 2, null, band());
        PageView.evenings(one, kit, PageView.evenings(kit, look, night.night(), BAND.length, s -> NAMES[s]));
        l.add(new HudScenes.Named("page_evening", one));
        UICommandBuilder rolls = start();
        told(rolls, tells.getFirst(), -1);
        l.add(new HudScenes.Named("tell_rolling", rolls));
        UICommandBuilder gold = start();
        told(gold, find(), 0);
        l.add(new HudScenes.Named("found", gold));
        for (int t : new int[]{225, 540, 585, 630, 1300}) {
            UICommandBuilder up = start();
            told(up, find(), 0);
            Moment.draw(up, kit, Moment.level(kit, 7), t, Moment.LEVEL, false);
            l.add(new HudScenes.Named("level_" + String.format("%04d", t), up));
        }
        l.add(new HudScenes.Named("end_won", end(true, 0)));
        l.add(new HudScenes.Named("end_lost", end(false, 10)));
        l.add(new HudScenes.Named("band", first(-1)));
        for (long t : new long[]{200, 340, 700, 1000, 1500, 1900}) l.add(new HudScenes.Named("band_" + String.format("%04d", t), first(t)));
        return l;
    }

    /** A telling on its tablet, its die in the air (step below 0) or so many steps after it came down. */
    void told(UICommandBuilder cmd, dev.fragment.rpg.foot.Telling t, int step) {
        PageView.tell(cmd, kit, t, step < 0, band());
        dev.fragment.rpg.stage.Throw die = PageView.thrown(t);
        if (die == null) return;
        Throws.air(cmd, kit, Throws.TABLET, die);
        Throws.fall(cmd, kit, Throws.TABLET, die, step < 0 ? 0.6 : 1);
        if (step < 0) return;
        Throws.lie(cmd, kit, Throws.TABLET, die);
        for (int i = 0; i <= step; i++) Throws.settle(cmd, kit, Throws.TABLET, die, i, false);
    }

    /** What a journey really found at a stop where no die fell: three things at least. */
    Telling find() {
        Telling[] out = new Telling[1];
        for (long seed = 1; seed <= 20 && out[0] == null; seed++) {
            walk(k, data, seed, (j, a) -> { }, t -> {
                if (out[0] == null && t.big() && t.faces().isEmpty() && t.word() != null && t.chips().size() >= 3) out[0] = t;
            });
        }
        return out[0];
    }

    List<PageView.Walker> walkers(Journey j) {
        List<PageView.Walker> four = new ArrayList<>();
        for (int i = 0; i < BAND.length; i++) four.add(PageView.walker(seat(BAND[i]), j.party().get(i), j.run().cards(i).size()));
        return four;
    }

    /** The end of a journey the rules played through, won or lost, so many stops along at least, with growth: its own words and numbers, its heroes as they were. */
    UICommandBuilder end(boolean won, int stops) {
        for (long seed = 1; seed <= 200; seed++) {
            Journey j = played(won, seed);
            if (j.end().won() != won || j.end().stops() < stops) continue;
            List<PageView.Walker> four = walkers(j);
            UICommandBuilder cmd = start();
            PageView.end(cmd, kit, look, new PageView.Ending(won, PageView.line(j.end()), four, PageView.numbers(j.end()), "You go home in a moment"));
            return cmd;
        }
        throw new IllegalStateException("no journey of 200 was " + (won ? "won" : "lost") + " after " + stops + " stops");
    }

    /** The first page of a journey of the band that plays here, its player a Mage as in the game (his own face and no name of the story's); ms: while it comes in, -1: as it stands. */
    PageView.Four band(int mine) {
        List<PageView.Walker> four = new ArrayList<>();
        Journey j = JourneySim.journey(k, data, "coop", new Rng(7), null);
        for (int i = 0; i < BAND.length; i++) {
            PageView.Seat s = i == mine ? new PageView.Seat(BAND[i], BAND[i], "Face_" + BAND[i]) : seat(BAND[i]);
            four.add(PageView.starts(s, j.party().get(i), i == mine ? PageView.YOURS : dev.fragment.rpg.stage.Story.defaults().hero(s.name()).line()));
        }
        return PageView.begins(four, BAND[mine], dev.fragment.rpg.rules.RoadBook.defaults().lands.size(), j.where().stops(), j.lossesLeft());
    }

    /** A spell breaks open and its new form stands there, so many ms after it was taken. */
    UICommandBuilder evolves(int ms) {
        Page.Cards evo = evolve("Mage", 5, "Frost Bolt", Map.of(), held("Twin Flame", 1));
        UICommandBuilder cmd = page(evo, evo.tabs().size(), null, i -> seat("Mage"));
        PageView.taken(cmd, kit, look, evo, 0, ms, false);
        return cmd;
    }

    UICommandBuilder first(long ms) {
        UICommandBuilder cmd = start();
        PageView.Four page = band(2);
        PageView.four(cmd, kit, look, page);
        if (ms >= 0) PageView.fourth(cmd, kit, page, -1, ms);
        return cmd;
    }

    /** ... won: as the game plays it, where four heroes lose one of hundreds; else against blows that end one. */
    Journey played(boolean won, long seed) {
        Rules by = k.copy();
        if (!won) by.set("RD.FOE", 2.5);
        SimTraveller t = new SimTraveller(by, data);
        return t.play(JourneySim.journey(by, data, "coop", new Rng(seed), null));
    }
}
