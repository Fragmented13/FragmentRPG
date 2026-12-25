package dev.fragment.rpg.home;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Met;
import dev.fragment.rpg.rules.React;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.foes.Tricked;
import dev.fragment.rpg.rules.growth.Grew;

import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.function.BiConsumer;

/**
 * Counts what a band does on a journey, read off the fights' own log and the road's own words, for Amos's deeds. It decides nothing. Of each fight, once it
 * is over: how often a thing happened in it ("burn", "thrown", "crit" ...: {@link #WORDS} has them all), handed over with one call; of the road, each thing as
 * it happens. {@link BaseBook} says which of it any open deed asks for.
 */
public final class Tally implements Journey.Witness {
    /** Every word there is, and what it counts. A deed that asks for another word is a fault of base.json (BaseBookTest). */
    public static final Map<String, String> WORDS = words();

    private static Map<String, String> words() {
        Map<String, String> m = new TreeMap<>();
        String[] w = {
                "won", "fights won", "elite", "elites beaten", "mini", "mini-bosses beaten", "boss", "bosses beaten", "kill", "enemies felled", "one move", "enemies felled by one move, the most",
                "burn", "enemies set on fire", "chill", "enemies chilled", "stagger", "times an enemy was staggered", "thrown", "enemies thrown or dragged into their other row",
                "crit", "critical hits of the band's", "hardest", "the hardest hit", "twenty", "twenties rolled", "one", "ones rolled", "flip", "dice turned over", "miss", "misses of the band's",
                "sidestep", "sidesteps", "guard", "guards", "caught", "friends caught by a reaction (Step In, Vigil)", "combo", "reactions between two heroes", "broken", "told blows broken",
                "big move", "heroes who used their big move", "potion", "bottles used in a fight", "each", "won fights in which every hero felled somebody", "quick", "fights won in two rounds",
                "long", "fights won after round eight", "unhurt", "fights won in which nobody lost health", "alone", "fights won with one hero standing", "standing", "bosses beaten with nobody fallen",
                "strike only", "fights won with nothing but Strikes and guards", "surprise", "fights begun unseen",
                "own bomb", "bombs that went off at their thrower's feet", "thief", "thieves felled in time", "crash", "Mosshorns that ran into a guard", "dinner", "dinners stolen from the Feastmaster",
                "sword", "swords drawn out of the stone giant", "iron", "times hot iron was cracked with ice", "door", "goblin doors broken", "scared", "goblins that lost their nerve",
                "thing", "things opened or taken in places", "whole camp", "camps with every chest opened", "whole seam", "mines with every seam freed", "whole ruin", "towers climbed to the top",
                "whole stones", "tunes sung to the end", "whole fox", "foxes followed to their den", "answer crit", "events that could not have gone better", "answer hit", "events that went well",
                "answer graze", "events that only just worked", "answer miss", "events that went badly", "kneel", "shrines knelt at", "bowl", "bowls emptied",
                "night sleep", "nights a hero slept", "night cook", "meals cooked", "night train", "nights a hero trained", "night sharpen", "nights the blades were sharpened",
                "night scout", "nights somebody scouted", "night watch", "nights somebody watched", "night talk", "nights two heroes talked", "sleepless", "camps where nobody slept",
                "bought", "things bought", "drunk", "bottles drunk on the road", "purse", "gold in the purse, the most", "land", "lands won"};
        for (int i = 0; i < w.length; i += 2) m.put(w[i], w[i + 1]);
        return java.util.Collections.unmodifiableMap(m);
    }

    /** Of these a count is the most there was at one time, not how often. */
    public static final Set<String> MOST = Set.of("one move", "hardest", "purse", "big move");

    /** Hears a finished count, by its words: one fight's, or one thing of the road's. */
    public interface Counts {
        void counted(Map<String, Integer> what);
    }

    private final Counts out;
    private Ears ears;

    public Tally(Counts out) {
        this.out = out;
    }

    @Override
    public FightLog fight() {
        return ears = new Ears();
    }

    @Override
    public void fought(Journey.Kind kind, Fight f) {
        if (ears == null) return;
        Map<String, Integer> now = ears.over(kind, f);
        ears = null;
        out.counted(now);
    }

    @Override
    public void did(String what, int n) {
        if (WORDS.containsKey(what)) out.counted(Map.of(what, n));
    }

    /** One fight, as it is heard. */
    static final class Ears implements FightLog {
        private final Map<String, Integer> now = new TreeMap<>();
        private final Set<Unit> lit = new HashSet<>(), hands = new HashSet<>(), big = new HashSet<>();
        private int move;
        private boolean hurt, skill;

        private void add(String what) {
            now.merge(what, 1, Integer::sum);
        }

        private void most(String what, int n) {
            now.merge(what, n, Math::max);
        }

        Map<String, Integer> over(Journey.Kind kind, Fight f) {
            Fight.Result r = f.result;
            List<Unit> party = f.party;
            if (r.stepIns > 0) now.merge("caught", r.stepIns, Integer::sum);
            if (!r.win) return now;
            add("won");
            boolean boss = kind == Journey.Kind.BOSS;
            if (kind == Journey.Kind.ELITE) add("elite");
            if (kind == Journey.Kind.MINI) add("mini");
            if (boss) add("boss");
            long heroes = party.stream().filter(u -> u.hero).count(), up = party.stream().filter(u -> u.hp > 0).count();
            if (heroes > 1 && hands.size() == heroes) add("each");
            if (r.rounds <= 2) add("quick");
            if (r.rounds > 8) add("long");
            if (!hurt) add("unhurt");
            if (party.size() > 1 && up == 1) add("alone");
            if (boss && r.downs == 0) add("standing");
            if (!skill) add("strike only");
            return now;
        }

        @Override
        public void action(Unit actor, Skill s, Unit target) {
            move = 0;
            if (actor.side != Unit.PARTY) return;
            if (!s.strike) skill = true;
            if (actor.sig != null && s.name.equals(actor.sig.name) && big.add(actor)) now.put("big move", big.size());
        }

        @Override
        public void fell(Unit u) {
            if (u.side == Unit.PARTY) return;
            add("kill");
            most("one move", ++move);
            if (u.killer != null && u.killer.hero) hands.add(u.killer);
        }

        @Override
        public void rolled(Roll r) {
            if (r.actor.side != Unit.PARTY) return;
            boolean one = false, twenty = false;
            for (int d : r.dice) {
                one |= d == 1;
                twenty |= d == 20;
            }
            if (twenty) add("twenty");
            if (one) add("one");
            if (r.flipped > 0) add("flip");
        }

        @Override
        public void miss(Roll r, Roll.Reading x) {
            if (r.actor.side == Unit.PARTY) add("miss");
        }

        @Override
        public void hit(Roll r, Roll.Reading x, int damage, double soaked, boolean sidestepped, boolean smitten, boolean painted, double more, boolean reacted, boolean guarded) {
            if (r.actor.side == Unit.PARTY) {
                if (x.degree == Dice.CRIT || painted || reacted) add("crit");
                most("hardest", damage);
                return;
            }
            if (damage - soaked >= 1) hurt = true;
            if (sidestepped) add("sidestep");
        }

        @Override
        public void burn(Unit u, int damage) {
            if (u.side == Unit.PARTY) hurt = true;
        }

        @Override
        public void keyword(Unit t, Skill.Keyword k, boolean applied) {
            if (t.side != Unit.PARTY && applied) status(t, k.word);
        }

        private void status(Unit t, String word) {
            switch (word) {
                case "burn" -> {
                    if (lit.add(t)) add("burn");
                }
                case "chill", "stagger" -> add(word);
                default -> { }
            }
        }

        @Override
        public void grew(Grew e) {
            switch (e.what()) {
                case MOVED -> {
                    if (e.on().side != Unit.PARTY) add("thrown");
                }
                case STATUS, BURN_JUMPS -> {
                    if (e.on().side != Unit.PARTY) status(e.on(), e.what() == Grew.What.STATUS ? e.word() : "burn");
                }
                case FLIPPED -> add("flip");
                case HARM -> {
                    if (e.on().side == Unit.PARTY) hurt = true;
                }
                default -> { }
            }
        }

        @Override
        public void tricked(Tricked e) {
            switch (e.what()) {
                case DROPS_IT -> add("own bomb");
                case LOOT_BACK -> add("thief");
                case CRASHES -> add("crash");
                case THE_BAND_EATS -> add("dinner");
                case FREED -> add("sword");
                case CRACKS -> add("iron");
                case DOOR_BREAKS -> add("door");
                case SCARED -> add("scared");
                default -> { }
            }
        }

        @Override
        public void vigil(Unit healer, Unit member, int amount) {
            add("caught");
        }

        @Override
        public void reaction(React r, String laid, Unit striker, Unit target) {
            add("combo");
        }

        @Override
        public void omenBroken(Unit enemy, Intent omen) {
            add("broken");
        }

        @Override
        public void guard(Unit member) {
            if (member.side == Unit.PARTY) add("guard");
        }

        @Override
        public void potion(Unit member) {
            add("potion");
        }

        @Override
        public void vengeance(Unit dying, Unit killer, int damage) {
            hurt = true;
        }

        @Override
        public void begins(List<Unit> order, Met met) { }
    }
}
