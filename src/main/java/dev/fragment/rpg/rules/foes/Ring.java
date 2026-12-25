package dev.fragment.rpg.rules.foes;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.List;

/** What a fight has in common for the tricks: both sides, who fell in order, who moved last, the giant that was freed. */
public final class Ring {
    final Rules k;
    final RulesData data;
    final Foes foes;
    /** The band, and the creatures' side as it is now: it grows. */
    final List<Unit> party, side;
    final Supplies supplies;
    private final FightLog log;
    final Fight.Result result;
    /** The creatures that fell, in the order they fell. */
    public final List<Unit> fallen = new ArrayList<>(4);
    /** The last member who did anything but guard: whoever is under the ground feels that step. */
    public Unit mover;
    /** The member who drew the sword out of the giant's chest: it stands with the band from then on. */
    public Unit giant;
    /** (LAST) The only one of the band still standing, once the others have fallen; else null. */
    public Unit last;
    /** How many creatures there were at the start. */
    final int began;

    Ring(Rules k, RulesData data, List<Unit> party, List<Unit> side, Supplies supplies, FightLog log, Fight.Result result) {
        this.k = k;
        this.data = data;
        foes = k.foes();
        this.party = party;
        this.side = side;
        this.supplies = supplies;
        this.log = log;
        this.result = result;
        began = side.size();
    }

    /** One of the lands' own moves. */
    Act move(String name) {
        return foes.move(name);
    }

    /** One event: counted, and told. */
    void tell(Tricked.What what, Unit on, Unit other, int n, int left, String word) {
        result.tricks.merge(what.key, 1, Integer::sum);
        if (log == FightLog.NONE) return;
        String line = foes.say(what).replace("{u}", on != null ? on.name : "").replace("{v}", other != null ? other.name : "").replace("{n}", String.valueOf(n))
                .replace("{k}", String.valueOf(left)).replace("{m}", String.valueOf(word));
        log.tricked(new Tricked(what, on, other, n, left, word, line));
    }

    void tell(Tricked.What what, Unit on, Unit other) {
        tell(what, on, other, 0, 0, null);
    }

    void tell(Tricked.What what, Unit on) {
        tell(what, on, null, 0, 0, null);
    }

    void tell(Tricked.What what, Unit on, int n) {
        tell(what, on, null, n, 0, null);
    }

    void tell(Tricked.What what, Unit on, String word) {
        tell(what, on, null, 0, 0, word);
    }

    /** What a creature shows is another move now, or at another member. */
    void shows(Unit e, Intent it) {
        log.shows(e, it);
    }

    /** It shows this move and nothing else. */
    void shows(Unit e, String move) {
        e.intents.clear();
        e.intents.add(new Intent(move(move), null));
        shows(e, e.intents.get(0));
    }
}
