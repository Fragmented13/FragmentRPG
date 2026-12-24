package dev.fragment.rpg.stage;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Unit;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * What is gathered in a hand, and what flies from it (Dec 24): the models of design/render/casts6.py. A move's wind-up brings one of them
 * together before whoever makes it, for as long as the wind-up lasts; as it lets go, that same thing leaves for its mark, or, where
 * nothing flies, goes out from the hand. One body from its first spark to its hit: nothing is swapped, so nothing jumps.
 *
 * <p>Plain rules and a state, no game code: the world tells it of a gathering ({@link #gather}) and of a bolt ({@link #fly}) and asks at each
 * tick what is there ({@link #shown}); world/FormCue shows it as it shows what the forms bring. Which model a move takes is
 * look.json's; how each is made is {@code rpg/casts.json}, which casts6.py writes.
 */
public final class Casts {
    public static final String FILE = "rpg/casts.json";

    /**
     * One of them. model: its model asset. size: 1 as it was made. at: where it gathers: hand (before the chest), which for a
     * beast is before its mouth; blade (behind the near shoulder, over it), bow (at the shoulder, ahead of it), feet (round them, on the ground), over (above the head). grows: the wind-ups it has a clip for, ms (G300 ...; each goes on holding what is
     * whole). stays: it has other clips for a move of which nothing flies (S300 ...). flies: it has a clip Fly. goes: how long it goes out in
     * the hand (its clip Go), ms; 0: it is simply gone. falls, lies: it comes down on a mark in so many ms and lies there so long (its clip Fall).
     */
    public record Look(String model, double size, String at, int[] grows, boolean stays, boolean flies, int goes, int falls, int lies) {
        /** Half as wide as a person stands: what falls round a wider body falls wider. */
        static final double WIDE = 0.4;

        /** The clip for a wind-up of so many ms: the longest that is whole by then. */
        public String gathers(int ms, boolean flying) {
            int best = grows[0];
            for (int g : grows) if (g <= ms + 40) best = g;
            return (stays && !flying ? "S" : "G") + best;
        }
    }

    /** How long something that has arrived is still there, ms: the game shows a moving thing late (EffectCue.SHOWN_LATE). */
    static final int LATE = 180;
    /** So long a thing waits in the hand for the bolt it was told of, before it goes out there, ms. */
    static final int WAITS = 200;
    /** The share of its way in which a bolt is drawn over from the hand to where its way begins. */
    static final double DRAWN = 0.35;
    /** How high what is lobbed goes over the hand it left, about, blocks. */
    static final double LOB = 1.5;
    /** How near a bolt may pass a body that is not its mark, blocks. */
    static final double CLEAR = 0.2;
    /** The height of whoever the models were made for: a person. */
    static final double PERSON = 1.89;

    private static Map<String, Look> looks;

    /** The models by their names, read once. */
    public static synchronized Map<String, Look> looks() {
        if (looks == null) {
            Map<String, Look> out = new LinkedHashMap<>();
            try (InputStream in = Casts.class.getClassLoader().getResourceAsStream(FILE)) {
                if (in == null) throw new IllegalStateException(FILE + " is not in the jar");
                JsonObject all = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonObject("casts");
                for (Map.Entry<String, JsonElement> e : all.entrySet()) {
                    JsonObject o = e.getValue().getAsJsonObject();
                    int[] grows = new int[Json.has(o, "grows") ? o.getAsJsonArray("grows").size() : 0];
                    for (int i = 0; i < grows.length; i++) grows[i] = o.getAsJsonArray("grows").get(i).getAsInt();
                    out.put(e.getKey(), new Look(e.getKey(), Json.num(o, "size", 1), Json.str(o, "at", "hand"), grows, Json.flag(o, "stays", false), Json.flag(o, "flies", false), Json.whole(o, "goes", 0), Json.whole(o, "falls", 0), Json.whole(o, "lies", 0)));
                }
            } catch (IOException e) {
                throw new IllegalStateException("cannot read " + FILE, e);
            }
            looks = Collections.unmodifiableMap(out);
        }
        return looks;
    }

    /** One of ours by its model's name; null for a name that is not (one of the game's own systems, one of its projectiles). */
    public static Look look(String model) {
        return model == null ? null : looks().get(model);
    }

    /** The name of a look that gathers nothing (look.json casts): a rest, a flight, a thing that only stands there. */
    public static final String NONE = "none";
    /** The ways of a form's shot that do not leave the hand for their mark: what is held for them is let go of at the sky (up: it is that shot). */
    static final Set<String> SKYWARD = Set.of("sky", "up", "back");

    /** What a wind-up shows: the model, whom it is for (or null), and whether it is itself what will fly. */
    public record Held(String model, Unit to, boolean will) { }

    /**
     * What gathers for a wind-up. gathers, flies, lobs: what look.json names for its move (what flies at one mark, what is thrown at the middle
     * of several). What flies is what gathers: where a form sends off a body of ours (a SHOT cue: a burning arrow, a bomb), that is in the
     * hand before it, whatever the move's element is.
     */
    public static Held held(Segment seg, Cue gather, String gathers, String flies, String lobs, Forms forms) {
        Cue bolt = bolt(seg, gather, forms);
        if (bolt == null) return new Held(another(seg, gather, forms) && onBow(gathers) ? NONE : gathers, null, false);
        boolean there = bolt.other != null && bolt.other != bolt.unit && !(bolt.kind == Cue.Kind.SHOT && SKYWARD.contains(bolt.what));
        Unit to = there ? bolt.other : null;
        if (bolt.kind != Cue.Kind.SHOT) return new Held(gathers, to, gathers != null && gathers.equals(there ? flies : lobs));
        return new Held(forms.shot(bolt.text).model(), to, there || bolt.what.equals("up"));
    }

    /** Does an evolution send off something else than what lies in a hand (a harpoon)? Then no arrow is laid on the bow for it. */
    private static boolean another(Segment seg, Cue gather, Forms forms) {
        Beat act = seg == null ? null : seg.action(gather.at);
        if (act != null) for (Cue c : seg.cues) if (c.kind == Cue.Kind.SHOT && c.unit == gather.unit && c.at >= gather.at && c.at <= act.end() && forms != null && forms.shot(c.text) != null) return true;
        return false;
    }

    private static boolean onBow(String model) {
        Look look = model == null ? null : look(model);
        return look != null && "bow".equals(look.at);
    }

    /** What a gathering lets go of, as its cue says it: the first of the same body after it, within its action: a shot of a form's that is a body of ours, or the move's own bolt. */
    static Cue bolt(Segment seg, Cue gather, Forms forms) {
        if (seg == null) return null;
        Beat act = seg.action(gather.at);
        Cue plain = null;
        for (Cue c : seg.cues) {
            if (c.unit != gather.unit || c.at < gather.at || act != null && c.at > act.end()) continue;
            if (c.kind == Cue.Kind.SHOT && forms != null && forms.shot(c.text) != null) {
                Look look = look(forms.shot(c.text).model());
                if (look != null && look.grows.length > 0) return c;
            } else if (plain == null && c.kind == Cue.Kind.EFFECT && c.what.equals("travel")) {
                plain = c;
            }
        }
        return plain;
    }

    /** Whom a move that is let go of over a whole side (EFFECT travel, no mark) comes down on, and how long after that cue, ms. */
    public static Map<Unit, Integer> marks(Segment seg, Cue travel) {
        Map<Unit, Integer> out = new IdentityHashMap<>();
        if (seg == null) return out;
        Beat act = seg.action(travel.at);
        for (Cue c : seg.cues) {
            if (c.kind != Cue.Kind.EFFECT || c.unit == null || c.unit == travel.unit || c.at < travel.at || act != null && c.at > act.end()) continue;
            if (c.what.equals("land") || c.what.equals("miss") || c.what.equals("guard")) out.merge(c.unit, c.at - travel.at, Math::min);
        }
        return out;
    }

    private static final class Thing {
        final Look look;
        final Unit by;
        /** Whom it is for, or null. */
        Unit to;
        final long born;
        final int ms;
        final boolean will;
        /** It comes down on this body from above, and born is when it sets out. */
        boolean falls;
        /** When it was let go of in the hand, or when it left it; -1. */
        long out = -1, flew = -1;
        int flight;
        Stage.Path way;
        double size = 1;
        double[] at, toward;
        /** How far from the hand its way begins (Stage.path leads it out past whoever stands before it): it is drawn over to it, never seen to jump. */
        double[] aside;

        Thing(Look look, Unit by, Unit to, long born, int ms, boolean will) {
            this.look = look;
            this.by = by;
            this.to = to;
            this.born = born;
            this.ms = ms;
            this.will = will;
        }
    }

    private final Map<Unit, Thing> hands = new IdentityHashMap<>();
    private final List<Thing> away = new ArrayList<>();

    /** A wind-up begins. to: whom its bolt is for, or null; will: a bolt will leave. False: there is no such look, or it gathers nothing. */
    public boolean gather(Unit u, String model, Unit to, boolean will, int ms, long now) {
        Look look = look(model);
        if (look == null || look.grows.length == 0 || u == null) return false;
        out(u, now);
        hands.put(u, new Thing(look, u, to, now, Math.max(1, ms), will && look.flies));
        return true;
    }

    /** A bolt leaves for its mark, there in so many ms: the one in the hand, if that is what it is. False: there is no such look, or it does not fly. */
    public boolean fly(Unit u, Unit to, String model, int ms, long now, Extras.Where w) {
        Look look = look(model);
        if (look == null || !look.flies || u == null || to == null) return false;
        Thing t = hands.get(u);
        if (t != null && t.look == look && t.out < 0) {
            hands.remove(u);
        } else {
            out(u, now);
            t = new Thing(look, u, to, now, 1, true);
        }
        t.to = to;
        double[] from = hand(t, w), end = w.middle(to);
        if (from == null || end == null) return false;
        t.way = way(from, end, u, to, w);
        t.aside = new double[]{from[0] - t.way.from[0], from[1] - t.way.from[1], from[2] - t.way.from[2]};
        t.flew = now;
        t.flight = Math.max(1, ms);
        away.add(t);
        return true;
    }

    /** Whatever this one holds goes out in its hand now. */
    /**
     * A form sends something off: if it is what was held for it, that is what leaves, from where it is, the same body. Null: it is not, and
     * what was held goes out in the hand.
     */
    public Extras.Hand lets(Unit u, String model, long now, Extras.Where w) {
        Thing t = hands.get(u);
        if (t == null) return null;
        double[] at = t.will && t.look.model.equals(model) ? hand(t, w) : null;
        if (at == null) {
            out(u, now);
            return null;
        }
        hands.remove(u);
        return new Extras.Hand(t, at);
    }

    /** ... is thrown in an arc at the middle of those it is for, and is there in so many ms. False: there is no such look, or it does not fly, or nobody is there. */
    public boolean lobs(Unit u, java.util.Collection<Unit> marks, String model, int ms, long now, Extras.Where w) {
        Look look = look(model);
        if (look == null || !look.flies || u == null) return false;
        double f = 0, r = 0;
        int n = 0;
        for (Unit m : marks) {
            double[] feet = w.feet(m);
            if (feet == null) continue;
            f += feet[0];
            r += feet[1];
            n++;
        }
        if (n == 0) return false;
        Thing t = hands.get(u);
        if (t != null && t.look == look && t.out < 0) {
            hands.remove(u);
        } else {
            out(u, now);
            t = new Thing(look, u, null, now, 1, true);
        }
        double[] from = hand(t, w);
        if (from == null) return false;
        double[] end = {f / n, r / n, 0.35};
        t.way = new Stage.Path(from, new double[]{(from[0] + end[0]) / 2, (from[1] + end[1]) / 2, Math.max(from[2], end[2]) + 2 * LOB}, end);
        t.flew = now;
        t.flight = Math.max(1, ms);
        away.add(t);
        return true;
    }

    /** Something comes down on a mark from above, there as its blow lands (at the moment lands). False: there is no such look, or it does not fall. */
    public boolean falls(Unit on, String model, long lands, long now) {
        Look look = look(model);
        if (look == null || look.falls <= 0 || on == null) return false;
        Thing t = new Thing(look, on, null, Math.max(now, lands - look.falls), 1, false);
        t.falls = true;
        away.add(t);
        return true;
    }

    private void out(Unit u, long now) {
        Thing t = hands.remove(u);
        if (t == null || t.look.goes <= 0) return;
        t.out = now;
        away.add(t);
    }

    /** Everything that is to be drawn at a moment. */
    public List<Extras.Shown> shown(long now, Extras.Where w) {
        List<Extras.Shown> all = new ArrayList<>();
        for (Unit u : List.copyOf(hands.keySet())) {
            Thing t = hands.get(u);
            if (now >= t.born + t.ms + (t.will ? WAITS : 0)) {
                out(u, t.will ? now : t.born + t.ms);
                continue;
            }
            double[] at = hand(t, w);
            if (at == null) {
                hands.remove(u);
                continue;
            }
            t.at = at;
            all.add(new Extras.Shown(t, t.look.model, t.look.gathers(t.ms, t.will && t.to != null), t.born, at, t.toward, 0, t.size));
        }
        away.removeIf(t -> !shows(t, now, w, all));
        return all;
    }

    private boolean shows(Thing t, long now, Extras.Where w, List<Extras.Shown> all) {
        if (t.falls) {
            if (now >= t.born + t.look.falls + t.look.lies) return false;
            if (now < t.born) return true;
            if (t.at == null) {
                double[] feet = w.feet(t.by);
                if (feet == null) return false;
                Stage.Size box = w.box(t.by);
                double from = t.by.side == Unit.ENEMIES ? 1 : -1;                // the way it flew: from the other side
                t.at = new double[]{feet[0] - from * Stage.middle(box), feet[1], feet[2]};
                t.toward = new double[]{from, 0, 0};
                t.size = t.look.size * Math.max(0.8, Math.min(1.3, box.halfWide() / Look.WIDE));
            }
            all.add(new Extras.Shown(t, t.look.model, "Fall", t.born, t.at, t.toward, 0, t.size));
            return true;
        }
        if (t.way == null) {                                            // it goes out where it was
            if (now >= t.out + t.look.goes) return false;
            if (t.at == null) t.at = hand(t, w);
            if (t.at == null) return false;
            all.add(new Extras.Shown(t, t.look.model, "Go", t.out, t.at, t.toward, 0, t.size));
            return true;
        }
        if (now >= t.flew + t.flight + LATE) return false;
        double p = Math.max(0, Math.min(1, (now - t.flew) / (double) t.flight));
        double[] at = t.way.at(p).clone();
        double left = Math.max(0, 1 - p / DRAWN);
        if (t.aside != null) for (int i = 0; i < 3; i++) at[i] += t.aside[i] * left * left;
        all.add(new Extras.Shown(t, t.look.model, "Fly", t.flew, at, t.way.heading(p), 0, t.size));
        return true;
    }

    /** All of it goes, at once. */
    public void clear() {
        hands.clear();
        away.clear();
    }

    /**
     * Where a thing is held, {f, r, u} in the lane, and with it which way it looks and how large it is on this body: before the chest of
     * whoever stands upright, a little to the eye's side, so that neither its face nor the body hides it; before the mouth of a beast.
     */
    private static double[] hand(Thing t, Extras.Where w) {
        double[] feet = w.feet(t.by);
        if (feet == null) return null;
        Stage.Size box = w.box(t.by);
        double ahead = t.by.side == Unit.ENEMIES ? -1 : 1, k = Math.max(0.85, Math.min(1.45, box.tall() / PERSON));
        double[] mark = t.to == null ? null : w.middle(t.to);
        double df = mark == null ? ahead : mark[0] - feet[0], dr = mark == null ? 0 : mark[1] - feet[1], far = Math.max(1e-6, Math.hypot(df, dr));
        t.toward = new double[]{df / far, dr / far, 0};
        t.size = t.look.size * k;
        return switch (t.look.at) {
            case "feet" -> new double[]{feet[0] + ahead * Stage.middle(box), feet[1], feet[2] + 0.02};
            // where a weapon is that is swung back: behind the near shoulder, higher than the head
            case "blade" -> Stage.upright(box) ? new double[]{feet[0] - ahead * 0.30 * k, feet[1] + 0.20 * k, feet[2] + 1.02 * box.tall()}
                    : new double[]{feet[0] + ahead * (box.nose() + 0.1), feet[1] + 0.12, feet[2] + 0.6 * box.tall()};
            // an arrow on the string, a spear drawn back: at the shoulder, half of it ahead of the body
            case "bow" -> new double[]{feet[0] + ahead * 0.68 * k, feet[1] + 0.10 * k, feet[2] + 0.70 * box.tall()};
            case "over" -> new double[]{feet[0] + ahead * 0.1 * k, feet[1] + 0.1, feet[2] + box.tall() + 0.35 * k};
            default -> Stage.upright(box)
                    ? new double[]{feet[0] + ahead * Math.max(0.62 * k, 0.85 * box.nose()), feet[1] + 0.12 * k, feet[2] + 0.645 * box.tall()}
                    : new double[]{feet[0] + ahead * (box.nose() + 0.15), feet[1] + 0.12, feet[2] + 0.55 * box.tall()};
        };
    }

    /** The way of a bolt: straight where nobody stands in it, else round them toward the eye (Stage.path). */
    private static Stage.Path way(double[] from, double[] end, Unit u, Unit to, Extras.Where w) {
        List<Stage.Seat> other = new ArrayList<>();
        for (int side : new int[]{Unit.PARTY, Unit.ENEMIES}) {
            for (Unit o : w.side(side)) {
                double[] at = o == u || o == to ? null : w.feet(o);
                if (at != null) other.add(new Stage.Seat(at[0], at[1], w.box(o), side == Unit.ENEMIES));
            }
        }
        return Stage.path(from, end, other, CLEAR, w.box(u).halfWide() + 0.1, w.box(to).halfWide() * 0.9);
    }
}
