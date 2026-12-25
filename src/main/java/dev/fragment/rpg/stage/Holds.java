package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.growth.Mark;
import dev.fragment.rpg.rules.growth.Notes;
import dev.fragment.rpg.rules.growth.Thing;

import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * What stands of growth at a moment of a fight (Dec 22): the fire under a rank, the ice round a body, the arrows in it, a wall
 * and how many rows of it are left, a wolf beside the band. It is read off the rules' own state ({@link #want}: what the heroes
 * have laid, what every body wears, what is counted on it) and set against what stands already ({@link #sync}); what is new
 * comes, what has changed changes, what is gone goes, each by a cue. So nothing can be left behind, whatever ended it: its time,
 * the fall of whoever laid it, the end of the fight; and whoever joins late is shown what is there ({@link #standing}).
 *
 * <p>A look laid by a moment and not by a state (a furrow, a scorched cross) has a time of its own ({@link #leave}).
 *
 * <p>What a state looks like is data: the {@code holds} of the row that laid it ({@link Forms}), else those for its kind.
 */
final class Holds {
    /**
     * One thing that stands. key: its own for as long as it does. on: whom it is on, or a body of the rank it lies under; other: the
     * far end of a line. count: how many or how high, 0 where nothing counts. size: how large beside its full size, for what grows.
     * place: the ground's pattern, or the rank ("front", "back") of on's side. name: whose shape a guest has, where the rules name one.
     */
    record Hold(String key, Forms.Line line, Unit on, Unit other, int count, double size, String place, String name) {
        /** The same, in the same place, but for how much of it there is. */
        boolean same(Hold o) {
            return line == o.line && on == o.on && other == o.other && java.util.Objects.equals(place, o.place);
        }
    }

    /** A look with a time of its own: until the round after this one, until a body's turn starts, or, with neither, until the fight is over. */
    private record Left(Hold hold, int round, Unit turn, int at) { }

    private final Forms forms;
    private final Map<Object, Integer> ids = new IdentityHashMap<>();
    /** How often a turn has begun since a cast was laid: a mark on the ground grows with it. */
    private final Map<Thing, Integer> age = new IdentityHashMap<>();
    private Map<String, Hold> stands = new LinkedHashMap<>();
    private final Map<String, Left> left = new LinkedHashMap<>();
    private int next;

    Holds(Forms forms) {
        this.forms = forms;
    }

    void clear() {
        ids.clear();
        age.clear();
        stands.clear();
        left.clear();
        lasts.clear();
        most.clear();
        next = 0;
    }

    private int id(Object o) {
        return ids.computeIfAbsent(o, x -> ++next);
    }

    // ---- what the rules say stands

    /** The lines for one state: those of the row of its source, else of its kind; a row that names none of the kind has nothing to show for it. */
    private List<Forms.Line> lines(String src, String kind) {
        Forms.Row r = forms.of(src);
        List<Forms.Line> out = new ArrayList<>(2);
        if (r != null) for (Forms.Line l : r.holds()) if (kind.equals(l.holds())) out.add(l);
        if (!out.isEmpty()) return out;
        for (Forms.Line l : forms.plain()) if (kind.equals(l.holds())) out.add(l);
        return out;
    }

    private static Unit first(List<Unit> side, UnitDef.Rank rank) {
        for (Unit u : side) if (u.hp > 0 && u.stands() == rank) return u;
        for (Unit u : side) if (u.rank == rank) return u;
        return side.isEmpty() ? null : side.get(0);
    }

    /** Everything that should stand now, by key. */
    Map<String, Hold> want(List<Unit> party, List<Unit> foes) {
        Map<String, Hold> out = new LinkedHashMap<>();
        for (Unit u : party) if (u.hp > 0) for (Thing th : u.things) thing(out, u, th, party, foes);
        for (List<Unit> side : List.of(party, foes)) for (Unit u : side) if (u.hp > 0) body(out, u);
        return out;
    }

    /** What stands for a thing now (the first of it), or null. */
    Hold of(Thing th) {
        return stands.get(th.kind.word + id(th));
    }

    /** Has this thing a look of its own while it stands? */
    boolean shows(Thing th) {
        return !lines(th.src, kind(th)).isEmpty();
    }

    /** The names of the states a thing is, for the lines that stand for it ({@code while}). */
    private static String kind(Thing th) {
        return switch (th.kind) {
            case GROUND -> th.ground.word;
            case STANCE -> th.stance.word;
            case SHUT -> th.band ? "wall of faces" : "shut to him";
            default -> th.kind.word;
        };
    }

    /** Every state a line may stand for ({@code while} in forms.json). */
    static java.util.Set<String> states() {
        java.util.Set<String> out = new java.util.TreeSet<>(java.util.Set.of("wall of faces", "shut to him", "arrows", "stones", "scars", "bared", "plates", "flames", "die held", "rings", "shield", "moved",
                "loot", "endless burn"));
        for (Thing.Kind k : Thing.Kind.values()) if (k != Thing.Kind.GROUND && k != Thing.Kind.STANCE && k != Thing.Kind.SHUT) out.add(k.word);
        for (dev.fragment.rpg.rules.growth.Words.Ground g : dev.fragment.rpg.rules.growth.Words.Ground.values()) out.add(g.word);
        for (dev.fragment.rpg.rules.growth.Words.Stance s : dev.fragment.rpg.rules.growth.Words.Stance.values()) out.add(s.word);
        for (dev.fragment.rpg.rules.growth.Words.Quarry q : dev.fragment.rpg.rules.growth.Words.Quarry.values()) out.add("quarry " + q.word);
        for (String m : new String[]{Mark.CLUMSY, Mark.FROZEN, Mark.FLOAT, Mark.HUSH, Mark.VOID, Mark.CRACKED, Mark.TURNCOAT, Mark.BARE, Mark.BARB, Mark.HEARTH, Mark.GOADED, Mark.PINNED, Mark.NAILED,
                Mark.BRACED, Mark.STANDS_IN, Mark.TOPPLED, Mark.LENT, Mark.WARY, Mark.JEER, Mark.UNSEEN, Mark.WILD, Mark.WAITS}) out.add("mark " + m);
        return out;
    }

    /** Is it the band's: laid before it, beside it, over it? Else it lies on theirs. */
    private static boolean ours(Thing th) {
        return switch (th.kind) {
            case GROUND -> th.side == Unit.PARTY;
            case WALL, POOL, SNARE, BANNER, DIE, BEAST, SHUT, STANCE, WATCH, COIL, FOG -> true;
            default -> false;
        };
    }

    private void thing(Map<String, Hold> out, Unit u, Thing th, List<Unit> party, List<Unit> foes) {
        UnitDef.Rank rank = th.rank != null ? th.rank : th.place != null ? th.place.rank() : null;
        List<Unit> side = ours(th) ? party : foes;
        int n = 0;
        for (Forms.Line l : lines(th.src, kind(th))) {
            String key = th.kind.word + id(th) + (n++ == 0 ? "" : "." + n);
            int count = switch (l.count() == null ? "" : l.count()) {
                case "n" -> th.kind == Thing.Kind.SHUT ? rows(th.n) : Math.max(1, th.n);
                case "left" -> th.amt > 0 ? (int) Math.max(1, Math.ceil(3 * th.amt / Math.max(1, full(th)))) : 1;
                case "face" -> Math.max(0, th.n);
                case "turns" -> Math.max(1, th.turns);
                case "aged" -> 1 + Math.max(0, laidFor(th) - th.turns);
                case "told" -> 1 + (int) Math.max(0, th.amt);
                default -> l.n() > 1 ? l.n() : 0;
            };
            double size = "waits".equals(l.count()) ? Math.min(1, 0.62 + 0.13 * age.getOrDefault(th, 0)) : l.size();
            String place = rank != null && "rank".equals(l.where()) ? rank.word : l.where();
            List<Unit> on = whom(l, u, th, side, rank, party, foes);
            for (Unit o : on) {
                String its = on.size() == 1 ? key : key + "/" + id(o);
                Unit other = l.does().equals("move") ? th.by : l.does().equals("link") && !"chain".equals(l.from()) ? th.other : next(on, o);
                if (l.does().equals("link") && other == null) continue;         // a line needs two
                out.put(its, new Hold(its, l, o, other, count, size, place, th.name));
            }
        }
    }

    /** For lines from each to the next: who comes after this one, round to the first; null for one alone. */
    private static Unit next(List<Unit> of, Unit u) {
        return of.size() < 2 ? null : of.get((of.indexOf(u) + 1) % of.size());
    }

    /** For how many turns a thing was laid: the most it was ever seen to have. */
    private int laidFor(Thing th) {
        return lasts.merge(th, th.turns, Math::max);
    }

    private final Map<Thing, Integer> lasts = new IdentityHashMap<>();

    /** How large the great shield was as it was laid: the most it was ever seen to have. */
    private final Map<Thing, Double> most = new IdentityHashMap<>();

    private double full(Thing th) {
        return most.merge(th, th.amt, Math::max);
    }

    /** A wall of faces as rows of stone: a face or two are one row, twelve are three. */
    private static int rows(int faces) {
        return faces >= 17 ? 4 : faces >= 11 ? 3 : faces >= 6 ? 2 : 1;
    }

    private static List<Unit> up(List<Unit> side) {
        List<Unit> out = new ArrayList<>();
        for (Unit u : side) if (u.hp > 0) out.add(u);
        return out;
    }

    private static List<Unit> one(Unit u) {
        return u == null ? List.of() : List.of(u);
    }

    /** Whom a line is on: who laid it (by), the body it is on (target), the other end, a body that stands for its side or rank (none, band, foes), or each of a side (all, allies, ranked). */
    private static List<Unit> whom(Forms.Line l, Unit u, Thing th, List<Unit> side, UnitDef.Rank rank, List<Unit> party, List<Unit> foes) {
        return switch (l.on() == null ? "" : l.on()) {
            case "by" -> one(u);
            case "target" -> one(th.body != null && th.body.hp > 0 ? th.body : null);
            case "other" -> one(th.other);
            case "band" -> one(first(party, UnitDef.Rank.FRONT));
            case "foes" -> one(first(foes, UnitDef.Rank.FRONT));
            case "all" -> up(side);
            case "allies" -> {
                List<Unit> out = up(side);
                out.remove(u);
                yield out;
            }
            case "ranked" -> {
                List<Unit> out = up(side);
                out.removeIf(x -> rank != null && x.stands() != rank);
                yield out;
            }
            default -> one(th.body != null ? th.body : rank != null ? first(side, rank) : side == party ? u : first(side, UnitDef.Rank.FRONT));
        };
    }

    /** A Burn with so many turns left never goes out (Endless Fire). */
    private static final int NEVER = 50;
    private static final String ENDLESS = "Endless Fire";

    /**
     * Does a form show this by a look of its own? key: "shield", or a plate's word. Then the plain look of the plate's cue is not put on
     * (a PLATE cue with "own" in its asset: {@link Wear#plate}).
     */
    boolean own(Unit u, String key) {
        boolean coin = key.equals("quarry") && u.notes != null && u.notes.mark == dev.fragment.rpg.rules.growth.Words.Quarry.BOUNTY;
        String src = key.equals("shield") ? u.aegis == null ? null : u.aegis.src : key.equals("burn") && u.burnT >= NEVER ? ENDLESS : coin ? u.notes.markSrc : null;
        Forms.Row row = src == null ? null : forms.of(src);
        String state = key.equals("shield") ? "shield" : coin ? "quarry bounty" : "endless burn";
        if (row != null) for (Forms.Line l : row.holds()) if (state.equals(l.holds())) return true;
        return false;
    }

    private void body(Map<String, Hold> out, Unit u) {
        for (Mark m : u.worn.values()) worn(out, u, m.src, "mark " + m.name, m.name, m.name.equals(Mark.BARB) ? m.n : m.wounds.isEmpty() ? 0 : m.wounds.size());
        Notes n = u.notes;
        if (n == null) return;
        if (n.arrows > 0) worn(out, u, null, "arrows", "arrows", n.arrows);
        if (n.stones > 0) worn(out, u, null, "stones", "stones", n.stones);
        if (!n.scars.isEmpty()) worn(out, u, null, "scars", "scars", n.scars.size());
        if (n.bared > 0 && u.side == Unit.ENEMIES) worn(out, u, "Crackplate", "bared", "bared", (n.bared + 2) / 3);      // a place for each blow, which takes three
        if (n.plates > 0 && u.side == Unit.PARTY) worn(out, u, "Crackplate", "plates", "plates", n.plates);
        if (n.flames > 1 && u.burnT > 0) worn(out, u, null, "flames", "flames", n.flames);
        if (u.fate > 0) worn(out, u, n.held, "die held", "fate", u.fate);
        if (n.ringed != null && n.ringed.hp > 0 && u.side == Unit.PARTY) worn(out, n.ringed, "Bullseye", "rings", "rings" + id(u), Math.max(1, 4 - n.rings));
        if (u.quarry > 0 && n.mark != null) worn(out, u, n.markSrc, "quarry " + n.mark.word, "quarry", 0);
        if (u.aegis != null && u.shield > 0) worn(out, u, u.aegis.src, "shield", "shield", u.aegis.grow != 0 ? 1 + (int) Math.min(3, 4 * u.shield / Math.max(1, u.maxHp * Math.max(0.01, u.aegis.growMax))) : 0);
        if (u.at != null && u.stands() != u.rank) worn(out, u, null, "moved", "moved", 0);
        if (n.loot != null) worn(out, u, "Stolen Thunder", "loot", "loot", 0);
        if (u.burnT >= NEVER) worn(out, u, ENDLESS, "endless burn", "endless", 0);
    }

    private void worn(Map<String, Hold> out, Unit u, String src, String kind, String word, int count) {
        int n = 0;
        for (Forms.Line l : lines(src, kind)) {
            String key = word.replace(' ', '_') + "/" + id(u) + (n++ == 0 ? "" : "." + n);
            int many = word.equals(Mark.WAITS) ? count + 1 : count;                // what keeps blows waiting stands there empty at first (Not Yet's glass)
            out.put(key, new Hold(key, l, u, null, l.count() != null ? many : l.n() > 1 ? l.n() : 0, l.size(), l.where(), null));
        }
    }

    /** A turn begins, anybody's: what waits comes nearer. */
    void turn(List<Unit> party) {
        for (Unit u : party) for (Thing th : u.things) if (th.kind == Thing.Kind.CAST) age.merge(th, 1, Integer::sum);
    }

    // ---- what stands, set against it

    /** Brings what stands to this; every change is written at a moment. How many came or went: a count may move by itself, as a die that lies open climbs. */
    int sync(Map<String, Hold> want, int at, List<Cue> cues) {
        int changes = 0;
        for (Hold h : List.copyOf(stands.values())) {
            Hold now = want.get(h.key);
            if (now != null && now.same(h)) continue;
            goes(h, at, cues);
            changes++;
        }
        for (Hold h : want.values()) {
            Hold was = stands.get(h.key);
            if (was != null && was.same(h)) {
                if (was.count != h.count || Math.abs(was.size - h.size) > 1e-9) counts(h, was, at, cues);
                continue;
            }
            comes(h, at, cues);
            changes++;
        }
        stands = new LinkedHashMap<>(want);
        return changes;
    }

    private static void comes(Hold h, int at, List<Cue> cues) {
        Forms.Line l = h.line;
        at += l.at();
        switch (l.does()) {
            case "ground" -> cues.add(Cue.lay(at, h.key, l.look(), h.place == null ? "spot" : h.place, h.on, h.other, h.count, h.size));
            case "worn" -> cues.add(Cue.worn(at, h.on, h.key, l.look(), Math.max(1, h.count)));
            case "guest" -> cues.add(Cue.guest(at, "comes", h.key, l.look() != null ? l.look() : "=" + h.name, h.place, h.on, null, h.count > 0 ? h.count : h.size));
            case "link" -> cues.add(Cue.link(at, h.key, l.look(), h.on, h.other));
            case "sky" -> cues.add(Cue.sky(at, "hour", l.size(), l.ms() > 0 ? l.ms() : 700));
            case "body" -> cues.add(Cue.body(at, l.where() == null ? "tint" : l.where(), h.on, h.key, l.look(), h.size, l.ms() > 0 ? l.ms() : 400));
            case "move" -> cues.add(new Cue(at, Cue.Kind.MOVE, l.where(), h.on, h.other, l.ms() > 0 ? l.ms() : 400, Double.NaN, l.size(), null, null));
            default -> throw new IllegalArgumentException("nothing stands that does " + l.does());
        }
    }

    private static void counts(Hold h, Hold was, int at, List<Cue> cues) {
        Forms.Line l = h.line;
        switch (l.does()) {
            case "ground" -> {
                if (h.count != was.count) cues.add(Cue.rows(at, h.key, h.count));
                else cues.add(Cue.lay(at, h.key, l.look(), h.place == null ? "spot" : h.place, h.on, h.other, h.count, h.size));       // it has grown
            }
            case "worn" -> cues.add(Cue.count(at, h.on, h.key, h.count));
            case "guest" -> cues.add(Cue.guest(at, "count", h.key, l.look(), h.place, h.on, null, h.count > 0 ? h.count : h.size));
            default -> { }                      // nothing else has a count that shows
        }
    }

    private static void goes(Hold h, int at, List<Cue> cues) {
        switch (h.line.does()) {
            case "ground" -> cues.add(Cue.rows(at, h.key, 0));
            case "worn" -> cues.add(Cue.count(at, h.on, h.key, 0));
            case "guest" -> cues.add(Cue.guest(at, "goes", h.key, h.line.look(), h.place, h.on, null, Double.NaN));
            case "link" -> cues.add(Cue.link(at, h.key, null, h.on, h.other));
            case "sky" -> cues.add(Cue.sky(at, "back", Double.NaN, 700));
            case "body" -> cues.add(Cue.body(at, "off", h.on, h.key, null, 1, 400));
            case "move" -> {                    // what was lifted comes down
                if ("lifted".equals(h.line.where())) cues.add(new Cue(at, Cue.Kind.MOVE, "drops", h.on, null, 260, Double.NaN, Double.NaN, null, null));
                if ("held".equals(h.line.where())) cues.add(new Cue(at, Cue.Kind.MOVE, "free", h.on, null, 500, Double.NaN, Double.NaN, null, null));
            }
            default -> { }
        }
    }

    // ---- what a moment leaves

    /** A look a moment laid or put on, that stays: "fight", "round" (until the next begins), "turn" (until this body's turn starts), or so many ms. */
    void leave(String key, Forms.Line l, Unit on, Unit other, int count, double size, int round, int at, List<Cue> cues) {
        Hold h = new Hold("left " + key, l, on, other, count, size, l.where(), null);
        Left was = left.get(h.key);
        if (was != null && !l.does().equals("ground")) goes(was.hold, at, cues);
        comes(h, at, cues);
        if (l.stays() != null && Character.isDigit(l.stays().charAt(0))) {      // a moment's own: it goes again within the move
            goes(h, at + Integer.parseInt(l.stays()), cues);
            left.remove(h.key);
            return;
        }
        left.put(h.key, new Left(h, "round".equals(l.stays()) ? round : 0, "turn".equals(l.stays()) ? on : null, at));
    }

    /** A round or a turn begins: whose time that was goes. */
    void passes(int round, Unit turn, int at, List<Cue> cues) {
        left.values().removeIf(x -> {
            boolean over = x.round > 0 && round > x.round || x.turn != null && (x.turn == turn || x.turn.hp <= 0);
            if (over) goes(x.hold, at, cues);
            return over;
        });
    }

    /** The fight is over: everything goes. bare: since when nothing of it should be there any more (the last enemy's fall), at: now; what was told later than that goes as it has been told. */
    void over(int at, int bare, List<Cue> cues) {
        for (Hold h : List.copyOf(stands.values())) goes(h, last(h, at, bare, cues), cues);
        stands = new LinkedHashMap<>();
        for (Left x : left.values()) goes(x.hold, last(x.hold, at, bare, cues), cues);
        left.clear();
    }

    /** When a thing may go: at bare, or after the last cue that speaks of it. The ground, how a body moves, its size and the hour wait for the scene. */
    private static int last(Hold h, int at, int bare, List<Cue> cues) {
        if (bare >= at || !java.util.Set.of("worn", "guest", "link").contains(h.line.does())) return at;
        int t = bare;
        for (Cue c : cues) if (h.key.equals(c.asset)) t = Math.max(t, c.at);
        return Math.min(at, t);
    }

    /** What stands now, in the order it came: for whoever has to draw it from nothing. */
    List<Hold> standing() {
        List<Hold> out = new ArrayList<>(stands.values());
        for (Left x : left.values()) out.add(x.hold);
        return out;
    }
}
