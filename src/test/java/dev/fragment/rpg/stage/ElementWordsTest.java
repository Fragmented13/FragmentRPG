package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Loaded;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

/**
 * What the stage says of the elements (EU items 1c and 2): an Icebreak's hit is a crit and its word says so; a blow on a
 * weakness or into a resist says "Weak" or "Resisted" over the target, once a blow and target, beside a reaction's name.
 */
class ElementWordsTest {
    static final RulesData D = RulesData.defaults();

    /** The NUMBER cues' words of one blow: cls (seat 1, behind a Tank) strikes foe with skill, its die loaded to face. */
    static List<Cue> blow(Rules k, String cls, String skill, int face, String foe, Consumer<Unit> prep) {
        Unit t = Unit.hero(k, D.hero("Tank"), 9), a = Unit.hero(k, D.hero(cls), 9);
        boolean big = foe.equals("Trork Chieftain");
        Unit z = Unit.enemy(k, D.enemy(foe), Run.plan(k).get(0), big ? k.BOSS : k.NORMAL, big, 1);
        Unit z2 = Unit.enemy(k, D.enemy("Zombie"), Run.plan(k).get(0), k.NORMAL, false, 1);
        StagePlayer stage = new StagePlayer(k, Actions.defaults(), null);
        Fight f = new Fight(k, D, List.of(t, a), List.of(z, z2), new Loaded(1).d20(1, 20, 1, 1).d20(face), new Supplies(1), stage);
        stage.watch(f.party, f.foes);
        a.flips = 0;
        a.mana = 30.0;
        a.sides = 0;
        if (!a.kit.contains(D.skill(skill))) a.kit = List.of(D.strike(), D.skill(skill));
        if (prep != null) prep.accept(z);
        assertSame(a, f.advance());
        if (f.asks() == Fight.Ask.ONRUSH) f.onrush(false);
        stage.take();
        f.act(Order.skill(D.skill(skill), z));
        List<Cue> out = new ArrayList<>(stage.take().cues);
        return out;
    }

    static List<String> words(List<Cue> cues, String who) {
        List<String> out = new ArrayList<>();
        for (Cue c : cues) if (c.kind == Cue.Kind.NUMBER && c.word != null && c.unit != null && c.unit.name.equals(who)) out.add(c.word);
        return out;
    }

    static Rules rules(String... keys) {
        Rules k = Rules.defaults().copy();
        for (int i = 0; i < keys.length; i += 2) k.set(keys[i], Double.parseDouble(keys[i + 1]));
        return k;
    }

    @Test
    void anIcebreaksHitIsSaidAsACrit() {
        List<Cue> c = blow(rules("REACT", "1"), "Tank", "Shield Bash", 15, "Trork Chieftain", z -> {
            z.chill = 2;
            z.chillBy = 0;
        });
        assertTrue(words(c, "Trork Chieftain").contains("Crit 15"), "the hit's word: " + words(c, "Trork Chieftain"));
        assertTrue(words(c, "Tank").contains("Icebreak"), "the reaction over the one who struck: " + words(c, "Tank"));
        List<Cue> plain = blow(rules(), "Tank", "Shield Bash", 15, "Trork Chieftain", z -> {
            z.chill = 2;
            z.chillBy = 0;
        });
        assertTrue(words(plain, "Trork Chieftain").contains("Hit 15"), "without REACT a hit: " + words(plain, "Trork Chieftain"));
    }

    @Test
    void weakAndResistedAreSaidOverTheTarget() {
        Rules k = rules("ELEMENTS", "1");
        List<String> weak = words(blow(k, "Mage", "Frost Bolt", 15, "Trork Chieftain", null), "Trork Chieftain");
        assertEquals(1, weak.stream().filter("Weak"::equals).count(), "once: " + weak);
        List<String> resisted = words(blow(k, "Mage", "Fireball", 15, "Trork Chieftain", null), "Trork Chieftain");
        assertEquals(1, resisted.stream().filter("Resisted"::equals).count(), "once: " + resisted);
        List<String> off = words(blow(rules(), "Mage", "Frost Bolt", 15, "Trork Chieftain", null), "Trork Chieftain");
        assertFalse(off.contains("Weak"), "off: nothing said");
    }
}
