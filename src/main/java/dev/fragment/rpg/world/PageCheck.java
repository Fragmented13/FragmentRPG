package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.foot.Telling;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.stage.Page;
import dev.fragment.rpg.stage.Pages;
import dev.fragment.rpg.stage.Words;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import java.util.function.IntFunction;

/**
 * /rpg check 30: every page that stands between the fights, one after the other, without a run: a pick of cards, one raised, one taken;
 * a spell's forms, pointed out one after the other, and one of them taken; an event's rows; a die that turns and lands; what was found;
 * the night beside the plates; a run's end. It is the interface itself (BattleHud with its pages), so a client that shows this has taken every file and every command
 * of them. To be run once in a world that may be lost, before a run is played with them.
 */
final class PageCheck {
    static final int N = 30;
    static final String ABOUT = "; 30 the pages between the fights, one after the other: picks, an event, a die, the night, a run's end";

    private PageCheck() { }

    /** A moment of the check: when, in ms from its start, what it is, and what is sent. */
    record Shown(long at, String what, Consumer<UICommandBuilder> draw) { }

    static String run(Checks.Run r, Store<EntityStore> store, Ref<EntityStore> ref) {
        Player p = store.getComponent(ref, Player.getComponentType());
        if (p == null) return "Could not find you as a player.";
        Look look = RpgPlugin.get().look();
        if (!look.pages()) return "look.json kit.pages is off: there are no pages to show.";
        BattleHud hud = new BattleHud(r.player, RpgPlugin.get().kit(), true);
        r.hud = Checks.CheckHud.battle(p, r.player, hud);
        List<Shown> all = shows(hud.kit, look);
        for (Shown s : all) {
            r.after(s.at(), () -> {
                UICommandBuilder cmd = new UICommandBuilder();
                s.draw().accept(cmd);
                hud.send(cmd);
                Checks.log(N, "%s", s.what());
            });
        }
        r.until = all.getLast().at() + 9000;
        return null;
    }

    /** Everything it shows, in order. */
    static List<Shown> shows(Kit kit, Look look) {
        RulesData data = RulesData.defaults();
        Rules k = Rules.play().copy();
        k.set("GROWTH", 2);
        Growth growth = data.growth();
        Pages pages = new Pages(k, growth, Words.defaults());
        String[] band = {"Tank", "Warrior", "Mage", "Healer"};
        IntFunction<PageView.Seat> seats = i -> seat(look, kit, band[Math.floorMod(i, band.length)]);
        List<Shown> out = new ArrayList<>();
        long[] at = {0};
        out.add(new Shown(0, "the band's plates", cmd -> {
            for (int i = 0; i < band.length; i++) {
                Unit u = Unit.hero(k, data.hero(band[i]), 6);
                PageView.Seat s = seats.apply(i);
                BattleHud.partyRow(cmd, kit, i, band.length, true, false, s.name(), s.kind(), BattleHud.Face.piece(s.piece()), true, look.pics());
                BattleHud.partyHp(cmd, kit, i, u.hp * (i + 6) / 10, u.maxHp);
                BattleHud.partyLoss(cmd, kit, i, u.hp * (i + 6) / 10.0, u.maxHp);
                BattleHud.partyMana(cmd, kit, i, u.mana, u.maxMana);
            }
        }));
        Unit mage = Unit.hero(k, data.hero("Mage"), 6);
        Map<String, Integer> held = new LinkedHashMap<>(Map.of("Twin Flame", 1));
        Page.Cards cards = pages.offer(mage, 2, 6, List.of("Twin Flame", "Overdraw", "Lucky Number"), held, Map.of(), Pages.again(1, 1));
        Map<String, List<String>> can = new LinkedHashMap<>();
        for (String s : List.of("Fireball", "Frost Bolt", "Inferno")) can.put(s, growth.formsOf(s).stream().map(f -> f.id).toList());
        Page.Cards forms = pages.evolve(mage, 2, 6, can, "Fireball", Map.of(), held), ice = pages.evolve(mage, 2, 6, can, "Frost Bolt", Map.of(), held);
        page(out, at, 1500, "a pick of cards", kit, look, cards, -1, seats);
        page(out, at, 5000, "the second card raised", kit, look, cards, 1, seats);
        taken(out, at, 3500, kit, look, cards, 1);
        page(out, at, 2500, "the forms of Fireball", kit, look, forms, -1, seats);
        page(out, at, 4000, "the forms of Frost Bolt", kit, look, ice, -1, seats);
        at[0] += 2500;
        for (int i = 1; i <= PageCue.WAVE; i++) {
            double t = i / (double) PageCue.WAVE;
            out.add(new Shown(at[0] + i * PageCue.POINT / PageCue.WAVE, "its number pressed again: they are pointed out, " + i, cmd -> PageView.point(cmd, kit, ice, t)));
        }
        page(out, at, 4000, "its first form raised", kit, look, ice, 3, seats);
        taken(out, at, 3000, kit, look, ice, 0);
        Page.Rows rows = new Page.Rows("Check 30", "A page of rows", List.of("This is how an event, a station of the night and a trader look."), "What do you do?", List.of(
                Page.Row.of("foot-yes", "Do it", "A thing that needs no die. It costs gold.").price(Page.Price.GOLD, "15"),
                Page.Row.of("foot-die", "Roll for it", "Roll 10 or more: it works. Lower: it goes badly, and here is a second line to see it break.").price(Page.Price.DIE, "10 or more").by(0),
                Page.Row.of("class-Healer", seats.apply(3).name(), "One of the band, with what sleep gives back.").face(3).price(Page.Price.HEAL, "+27"),
                Page.Row.of("foot-cook", "The pot", "Cooks for everyone.").unless("No food is left")), new Page.Purse(78, 3, 1), "Click again to choose");
        page(out, at, 2500, "a page of rows", kit, look, rows, 1, seats);
        at[0] += 6000;
        long rolls = at[0];
        Telling die = new Telling(0, List.of(17, 4), Telling.Mood.PLAIN, seats.apply(0).name() + " rolls two dice", "It works.", 10, "Rolled 17, needed 10", List.of("You get 20 gold and a potion."),
                List.of(new Telling.Chip("gold", -1, 20), new Telling.Chip("potions", -1, 1), new Telling.Chip("health", 0, -6)));
        dev.fragment.rpg.stage.Throw thrown = PageView.thrown(die);
        out.add(new Shown(rolls, "a die is thrown", cmd -> {
            PageView.hide(cmd);
            PageView.tell(cmd, kit, die, true, seats);
            Throws.air(cmd, kit, Throws.TABLET, thrown);
            Throws.fall(cmd, kit, Throws.TABLET, thrown, 0);
        }));
        for (int i = 1; i <= 8; i++) {
            double p = i / 8.0;
            out.add(new Shown(rolls + Tablet.ROLL - Throws.AIR + Math.round(p * Throws.AIR) - 20, "it comes down, " + i, cmd -> Throws.fall(cmd, kit, Throws.TABLET, thrown, p)));
        }
        for (int i = 0; i <= Throws.LAST; i++) {
            int step = i;
            out.add(new Shown(rolls + Tablet.ROLL + 45L * i, i == 0 ? "it lands" : "it lies, " + i, cmd -> {
                if (step == 0) {
                    PageView.tell(cmd, kit, die, false, seats);
                    Throws.lie(cmd, kit, Throws.TABLET, thrown);
                }
                Throws.settle(cmd, kit, Throws.TABLET, thrown, step, false);
            }));
        }
        at[0] += 5500;
        Telling found = new Telling(-1, List.of(), Telling.Mood.PLAIN, null, "You win 25 gold and 1 food.", 0, null, List.of("You reach level 7."), List.of(new Telling.Chip("gold", -1, 25), new Telling.Chip("food", -1, 1), new Telling.Chip("level", -1, 7)));
        out.add(new Shown(at[0], "what was found", cmd -> PageView.tell(cmd, kit, found, false, seats)));
        at[0] += 4500;
        out.add(new Shown(at[0], "the night beside the plates", cmd -> {
            PageView.untell(cmd);
            PageView.evenings(cmd, kit, List.of(new PageView.Evening(null, "Still free", true), new PageView.Evening("Thing_Cook", "Cooks for everyone", false), new PageView.Evening("Thing_Sleep", "Sleeps until dawn", false), new PageView.Evening("Thing_Watch", "Keeps watch", false)));
        }));
        at[0] += 5000;
        out.add(new Shown(at[0], "a run's end", cmd -> {
            List<PageView.Walker> four = new ArrayList<>();
            String[][] became = {{"Slam", "Upheaval"}, {"Heavy Blow", "Avalanche"}, {"Fireball", "Meteor"}, {"Mend", "Undo"}};
            for (int i = 0; i < band.length; i++) four.add(new PageView.Walker(seats.apply(i), 15, 7, List.of(new PageView.Became(Page.FORM + became[i][1], became[i][1], became[i][0]))));
            PageView.end(cmd, kit, look, new PageView.Ending(true, "This is how a run ends.", four, List.of(new String[]{"27", "stops behind you"}, new String[]{"1", "fight lost"}, new String[]{"94", "minutes on the road"}), "The check is over in a moment"));
        }));
        return out;
    }

    private static void page(List<Shown> out, long[] at, long after, String what, Kit kit, Look look, Page p, int raised, IntFunction<PageView.Seat> seats) {
        at[0] += after;
        long from = at[0];
        out.add(new Shown(from, what, cmd -> {
            PageView.draw(cmd, kit, look, p, raised, null, seats);
            if (raised < 0) PageView.enter(cmd, kit, p, 0);
        }));
        if (raised >= 0) return;
        for (int i = 1; i <= PageCue.STEPS; i++) {
            double t = i / (double) PageCue.STEPS;
            out.add(new Shown(from + i * PageCue.IN / PageCue.STEPS, what + ", " + i, cmd -> PageView.enter(cmd, kit, p, t)));
        }
    }

    private static void taken(List<Shown> out, long[] at, long after, Kit kit, Look look, Page.Cards p, int card) {
        at[0] += after;
        for (long ms = 0; ms <= PageView.moves(p, false) + PageCue.TICK; ms += PageCue.TICK) {
            long t = Math.min(ms, PageView.moves(p, false));
            out.add(new Shown(at[0] + ms, PageView.now(p, card), cmd -> PageView.taken(cmd, kit, look, p, card, t, false)));
        }
    }

    /** The first of the band's people who is of a class. */
    private static PageView.Seat seat(Look look, Kit kit, String cls) {
        List<Heroes.Person> of = look.heroes.of(cls);
        String own = of.isEmpty() ? null : "Face_" + Kit.key(of.getFirst().name());
        return new PageView.Seat(of.isEmpty() ? cls : of.getFirst().name(), cls, own != null && kit.has(own) ? own : Faces.cls(look, kit, cls));
    }
}
