package dev.fragment.rpg.rules.foes;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Tricked.What;

import java.util.ArrayList;
import java.util.List;

/** What a creature shows next, and at whom. A move of a fixed rhythm draws nothing; one by weight draws one pick; so does an aim that is not its own. */
final class Next {
    private Next() { }

    /** The move a creature with a trick shows next, and at whom; null: it chooses as today's do. */
    static Intent shows(Unit e, List<Unit> party, List<Unit> foes, Rng rng) {
        String name = e.trk == null ? null : move(e, e.tk, foes, rng);
        if (name == null) return null;
        Skill s = e.ring.foes.skill(name, e.ring.data);
        if ((name.equals("Burrow") || s.omen) && winding(e)) s = e.ring.foes.skill(e.ring.foes.creature(e.name).other(), e.ring.data);
        return new Intent(s, s.kind == Skill.Kind.ATTACK && s.target == Skill.Target.ONE ? aim(e, s, party, rng, false) : null);
    }

    /**
     * Does another of its side wind up a told blow now, or wait under the ground? Only one of them does at a time: each told blow can be
     * read, and answered, by itself.
     */
    private static boolean winding(Unit e) {
        for (Unit x : e.team) {
            if (x == e || x.hp <= 0) continue;
            if (x.at == UnitDef.Rank.UNDER) return true;
            for (Intent it : x.intents) if (it.skill.omen && !it.broken) return true;
        }
        return false;
    }

    private static String move(Unit e, State s, List<Unit> foes, Rng rng) {
        return switch (e.trk) {
            case SPEAR -> s.on ? "Boot" : "Spear Throw";
            case CHANT -> witch(e, s, foes, rng);
            case THREAD -> ++s.n % 2 == 1 && s.who == null ? "Silk Thread" : "Fangs";
            case AMONG -> e.at == UnitDef.Rank.AMONG ? "Rake" : turn(s, "Long Leap", "Claw");
            case LINE -> turn(s, "Horn Toss", "Stampede");
            case SPORES -> spirit(e, s);
            case FED -> hedera(e, s, foes, rng);
            case KNEEL -> chief(e, s);
            case NERVE, INSIDE -> "Club";
            case LOOT -> s.what == null ? "Light Fingers" : s.left >= 2 ? "Packs Up" : "Slips Away";
            case FUSE -> turn(s, "Lit Bomb", "Stone Toss");
            case STUCK -> turn(s, "Downstrike", "Pick Swing");
            case DOOR -> rng.pick(new double[]{2, 1}, 2) == 0 ? "Door Shove" : "Door Slam";
            case FIRE -> turn(s, "Fire Spray", "Fire Spray", "Cooling Off");
            case BOTH -> turn(s, "Great Mace", "Out of Breath");
            case PULLS -> turn(s, "Long Tongue", "Headbutt").equals("Long Tongue") && !Dice.back(e.opp).isEmpty() ? "Long Tongue" : "Headbutt";
            case IRON -> s.n >= 3 ? "Furnace Spin" : "Iron Fist";
            case FEAST -> feastmaster(e, s);
            case DISH -> "Serves";
            case HATCHES -> s.left > 0 ? "Nip" : "Hatches";
            case UNDER -> s.on ? "From Below" : somebodyAbove(e) ? "Burrow" : "Claw";
            case MIST -> turn(s, "Cold Hand", "Drift");
            case STARE -> turn(s, "Void Ray", "Void Ray", "Great Stare");
            case CALLS -> necromancer(e, s);
            case WAY -> "Lash";
            case WEAKEST -> turn(s, "Green Blade", "Headsman");
            case LEARNS -> turn(s, "Swipe", "Rift Roar", "Stomp");
            case STONE -> turn(s, "Stone Fist", "Mountain Slam");
            case WITHIN -> greatEye(e, s, foes);
        };
    }

    /** On his knees he waits; else every third move of his splits the earth, and between them he does as today. */
    private static String chief(Unit e, State s) {
        if (s.n == 1) return down(e);
        return ++s.left % 3 == 0 && e.ring.k.EARTHSPLIT != 0 ? "Earthsplitter" : null;
    }

    /** The moves of a fixed rhythm, in turn. */
    private static String turn(State s, String... names) {
        return names[s.n++ % names.length];
    }

    private static boolean somebodyAbove(Unit e) {
        for (Unit x : e.team) if (x != e && x.hp > 0 && x.at != UnitDef.Rank.UNDER) return true;
        return false;
    }

    private static String witch(Unit e, State s, List<Unit> foes, Rng rng) {
        if (s.on) return "Chants On";
        boolean hurt = false, others = false;
        for (Unit f : foes) {
            hurt |= f.hp > 0 && f.hp < e.ring.k.HURT_BELOW * f.maxHp;
            others |= f.hp > 0 && f != e;
        }
        boolean kneels = s.n > 0 && others;
        s.n++;
        double[] w = {2, hurt ? 3 : 2, 2};
        int i = rng.pick(w, 1 + (hurt ? 1 : 0) + (kneels ? 1 : 0));
        return i == 0 ? "Hex" : i == 1 && hurt ? "Dark Mend" : "Kneeling Chant";
    }

    /** The rank the spores will be laid on is shown with them: the back first, then the front, and so on. */
    private static String spirit(Unit e, State s) {
        String x = turn(s, "Spore Cloud", "Root Lash", "Root Lash");
        if (x.equals("Spore Cloud")) {
            boolean front = "back".equals(s.what), any = false;
            for (Unit p : e.opp) any |= p.hp > 0 && Dice.inFront(p) == front;
            s.what = front || !any ? "front" : "back";
        }
        return x;
    }

    private static String hedera(Unit e, State s, List<Unit> foes, Rng rng) {
        s.n++;
        if (s.n > 1 && s.left > 0 && !"Sprout".equals(s.what) && standing(foes, Trick.SPORES) < s.kind.count("least") && Between.roomLeft(e.ring)) {
            s.what = "Sprout";
        } else {
            s.what = rng.pick(new double[]{2, 1}, "Shriek".equals(s.what) ? 1 : 2) == 0 ? "Thorn Rake" : "Shriek";
        }
        return s.what;
    }

    private static String feastmaster(Unit e, State s) {
        if (s.on) return turn(s, "Goblin Toss", "Belly Quake", "Big Fist", "Belly Quake");
        String x = turn(s, "Dinner Bell", "Big Fist", "Belly Quake");           // the bell first (Dec 23): he has had enough before a second move
        return x.equals("Dinner Bell") && !Between.roomLeft(e.ring) ? "Big Fist" : x;
    }

    private static String necromancer(Unit e, State s) {
        s.n = callable(e.ring).isEmpty() ? 0 : s.n + 1;
        return s.n % 2 == 1 ? "Call Back" : "Grave Bolt";
    }

    private static String greatEye(Unit e, State s, List<Unit> foes) {
        if (s.on) return turn(s, "Void Ray", "Great Stare");
        String x = turn(s, "Void Ray", "Great Stare", "Reaches Out", "Great Stare");
        return x.equals("Reaches Out") && (standing(foes, Trick.WAY) >= 2 || !Between.roomLeft(e.ring)) ? "Void Ray" : x;
    }

    /** The creatures that fell and can be called back, in the order they fell: no big one, none called before. */
    static List<Unit> callable(Ring ring) {
        List<Unit> out = new ArrayList<>();
        for (Unit f : ring.fallen) if (f.hp <= 0 && !f.big && !f.called) out.add(f);
        return out;
    }

    static int standing(List<Unit> foes, Trick trick) {
        int n = 0;
        for (Unit f : foes) if (f.hp > 0 && f.trk == trick) n++;
        return n;
    }

    /** What the Chieftain shows on his knees: he rises once nobody of the band who stands has not had a turn since. */
    static String down(Unit e) {
        for (Unit p : e.opp) if (p.hp > 0 && !e.tk.had.contains(p.slot)) return "Stays Down";
        return "Rises";
    }

    // ---- at whom

    /** Whom an enemy may aim at: who stands, but nobody growth has veiled, unseen or away while there is somebody else. */
    static List<Unit> seen(Unit e, List<Unit> party) {
        List<Unit> live = Dice.living(e.ring.k.GROWTH != 0 ? dev.fragment.rpg.rules.growth.Hooks.seen(party) : party), out = new ArrayList<>(live);
        out.removeIf(p -> p.at == UnitDef.Rank.AWAY);
        return out.isEmpty() ? live : out;
    }

    /** Who has the smallest share of health, the lower seat of two. */
    static Unit weakest(Unit e, List<Unit> party) {
        return Dice.weakest(seen(e, party));
    }

    static Unit taunter(List<Unit> party) {
        for (Unit p : party) if (p.hp > 0 && p.taunt > 0) return p;
        return null;
    }

    /**
     * At whom a move on one member goes. Taunt pulls every one; else some have an aim of their own, which draws nothing. acting: it is
     * aimed as it acts, not as it is shown ({@link Intent#spread}).
     */
    static Unit aim(Unit e, Skill s, List<Unit> party, Rng rng, boolean acting) {
        Unit taunter = taunter(party);
        if (taunter != null) return taunter;
        List<Unit> live = seen(e, party);
        if (live.isEmpty()) return null;
        switch (s.name) {
            case "Silk Thread" -> {             // the one who hits hardest
                Unit best = null;
                for (Unit p : live) if (best == null || Worths.strength(p) > Worths.strength(best)) best = p;
                return best;
            }
            case "Headsman" -> {
                return weakest(e, party);
            }
            case "From Below" -> {
                return e.tk.who != null && e.tk.who.hp > 0 ? e.tk.who : null;
            }
            case "Void Ray" -> {
                look(e, true);
                return e.tk.who;
            }
            case "Stampede", "Downstrike" -> {                // a told blow is read as a spell, but this one runs: at the front rank
                List<Unit> pool = Intent.spread(e.ring.k, e, Dice.front(party), acting);
                double[] w = new double[pool.size()];
                for (int i = 0; i < w.length; i++) w[i] = pool.get(i).threat * (pool.get(i).guard ? 2.0 : 1.0);
                return pool.get(rng.pick(w, w.length));
            }
            default -> {
                return Intent.pickTarget(e.ring.k, e, s, party, rng, acting);
            }
        }
    }

    /** An Eye that stares at nobody, or at one who fell, looks at whoever has most Threat. */
    static void look(Unit e, boolean told) {
        if (e.trk != Trick.STARE && e.trk != Trick.WITHIN || e.tk.who != null && e.tk.who.hp > 0) return;
        Unit most = null;
        for (Unit p : seen(e, e.ring.party)) if (most == null || p.threat > most.threat) most = p;
        e.tk.who = most;
        if (told && most != null) e.ring.tell(What.STARES, e, most);
    }

    static boolean inFrontRank(Unit u) {
        return u.stands() == UnitDef.Rank.FRONT;
    }
}
