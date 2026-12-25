package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.Gson;

import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.rules.growth.Scenes;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.EvolvedTest;
import dev.fragment.rpg.stage.Extras;
import dev.fragment.rpg.stage.Forms;
import dev.fragment.rpg.stage.Grounds;
import dev.fragment.rpg.stage.Motes;
import dev.fragment.rpg.stage.Rehearsal;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.Stage;
import dev.fragment.rpg.stage.Wear;

import java.io.PrintWriter;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;

import org.junit.jupiter.api.Test;

/**
 * The moments the forms' sheets are drawn from (design/render/forms_sheet.py): of each form its scene that shows most, and in it
 * five moments: on its way, the hit, right after, what is left, and what comes of it later. A moment is what stands, flies, lies and
 * is worn on the board just then, as data.
 *
 * <p>{@code mvn -o test -Dtest=FormSheetTest -Dsheet.out=/tmp/moments.jsonl [-Dsheet.of="Mage,Fire Hawk"]} writes them, a line a form; without
 * sheet.out three forms are gone through and nothing is written.
 */
class FormSheetTest {
    private static final Look LOOK = Look.load();
    private static final Set<String> COMMON = Set.of("dash", "home", "knockback", "sidestep", "arrive", "drops", "free");

    /** One step of a scene, and what plays in it. */
    private record Step(String name, Segment seg) { }

    /** Something of a form's own that is to be seen between two instants of a step, and how much it says. */
    private record Seen(long from, long to, double weight, String kind) { }

    @Test
    void theMomentsOfEachFormAreFound() throws Exception {
        String out = System.getProperty("sheet.out");
        List<String> of = out == null ? List.of("Meteor", "Giant", "Skewer") : Arrays.stream(System.getProperty("sheet.of", "").split(",")).map(String::trim).filter(w -> !w.isEmpty()).toList();
        List<Growth.Form> forms = Rehearsal.forms(RulesData.defaults()).stream().filter(f -> of.isEmpty() || of.contains(f.cls) || of.contains(f.id)).toList();
        assertTrue(!forms.isEmpty(), "no form or class of " + of);
        Map<String, List<Scenes.One>> scenes = new HashMap<>();
        for (Scenes.One o : Scenes.all()) if (o.forms().size() == 1 && o.cards().isEmpty()) scenes.computeIfAbsent(o.forms().iterator().next(), k -> new ArrayList<>()).add(o);
        List<String> lines = new ArrayList<>();
        for (Growth.Form f : forms) {
            Map<String, Object> row = row(f, scenes.getOrDefault(f.id, List.of()));
            assertTrue(row != null, f.id + " has no scene");
            int n = ((List<?>) row.get("frames")).size();
            assertTrue(n == 4 || n == 5, f.id + " has " + n + " moments");
            lines.add(new Gson().toJson(row));
        }
        assertEquals(forms.size(), lines.size());
        if (out == null) return;
        try (PrintWriter w = new PrintWriter(out, "UTF-8")) {
            lines.forEach(w::println);
        }
        System.out.println("FormSheetTest: " + lines.size() + " forms, their moments in " + out);
    }

    // ---- which scene, and which moments of it

    private static Map<String, Object> row(Growth.Form form, List<Scenes.One> scenes) {
        Scenes.One best = null;
        double most = -1;
        int cast = -1, later = -1, second = -1;
        for (Scenes.One o : scenes) {
            int[] bodies = {0};
            List<Step> all = new ArrayList<>();
            EvolvedTest.play(o, null, f -> bodies[0] = f.party.size() + f.foes.size(), (name, seg) -> all.add(new Step(name, seg)));
            int first = -1;
            for (int i = 0; i < all.size() && first < 0; i++) if (all.get(i).name.startsWith("cast ") && all.get(i).name.endsWith(" " + form.base)) first = i;
            if (first < 0) continue;
            Set<String> had = new HashSet<>();
            seen(all.get(first).seg).forEach(s -> had.add(s.kind));
            int next = newest(all, first, -1, had), other = -1;
            double high = next < 0 ? 0 : fresh(all.get(next).seg, had), less = 0;
            if (next >= 0) {
                seen(all.get(next).seg).forEach(s -> had.add(s.kind));
                other = newest(all, first, next, had);
                less = other < 0 ? 0 : fresh(all.get(other).seg, had);
                if (less < 2.5) other = -1;
            }
            double score = best(all.get(first).seg, 0, all.get(first).seg.length + 400)[1] + high + less * 0.5 + Math.min(8, bodies[0]);
            if (score <= most) continue;
            most = score;
            best = o;
            cast = first;
            later = next;
            second = other;
        }
        if (best == null) return null;
        List<Step> all = new ArrayList<>();
        EvolvedTest.play(best, null, f -> { }, (name, seg) -> all.add(new Step(name, seg)));
        Map<Integer, Map<Long, String>> at = new TreeMap<>();
        long[] m = moments(all.get(cast).seg);
        Map<Long, String> c = at.computeIfAbsent(cast, k -> new TreeMap<>());
        c.put(m[0], "on its way");
        c.put(m[1], "the hit");
        c.put(m[3], "what is left");
        for (int l : new int[]{later, second}) {
            if (l < 0) continue;
            String name = all.get(l).name.replaceFirst(" \\d+", "").replaceFirst("^cast ", "").replaceFirst("^foe ", "its ");
            at.computeIfAbsent(l, k -> new TreeMap<>()).put(telling(all.get(l).seg), "later: " + name);
        }
        if (second < 0) {                                           // the fifth: right after the hit, or, if little is seen then, what the later step comes to
            Segment s = all.get(cast).seg, t = later < 0 ? null : all.get(later).seg;
            double[] then = t == null ? new double[]{-1, 0} : best(t, telling(t) + 350, t.length + 400);
            if (then[1] >= 4 && best(s, m[1] + 150, s.length - 60)[1] < 4.5) at.get(later).put((long) then[0], "and then");
            else c.put(m[2], "right after");
        }
        Board[] board = {null};
        int[] i = {0};
        List<Map<String, Object>> frames = new ArrayList<>();
        EvolvedTest.play(best, null, f -> board[0] = new Board(LOOK, f.party, f.foes, false), (name, seg) -> {
            Board b = board[0];
            b.begin(seg);
            long until = seg.length;
            for (Map.Entry<Long, String> e : at.getOrDefault(i[0]++, Map.of()).entrySet()) {
                b.to(e.getKey(), null);
                frames.add(frame(b, e.getValue()));
                until = Math.max(until, e.getKey());
            }
            b.to(until, null);
        });
        Map<String, Object> row = new LinkedHashMap<>();
        row.put("cls", form.cls);
        row.put("form", form.id);
        row.put("of", form.base);
        row.put("tells", Forms.defaults().of(form.id).tells());
        row.put("scene", best.toString());
        row.put("frames", frames);
        return row;
    }

    /** The later step that shows most of what was not seen yet. */
    private static int newest(List<Step> all, int cast, int not, Set<String> had) {
        int out = -1;
        double high = 0;
        for (int i = cast + 1; i < all.size(); i++) {
            if (i == not || all.get(i).name.equals("end")) continue;
            double s = fresh(all.get(i).seg, had);
            if (s > high || s == high && s > 0 && not < 0) {
                high = s;
                out = i;
            }
        }
        return out;
    }

    private static boolean own(Cue c) {
        return switch (c.kind) {
            case SHOT, GUEST, LINK, MOTE, BODY, SKY -> !Set.of("goes", "off", "back").contains(c.what);
            case GROUND -> c.what.equals("lay");
            case WORN -> !c.what.equals("off");
            case MOVE -> !COMMON.contains(c.what);
            default -> false;
        };
    }

    private static boolean hit(Cue c) {
        return c.kind == Cue.Kind.NUMBER && !c.what.equals("word") || c.kind == Cue.Kind.EFFECT && c.what.equals("land");
    }

    private static List<Seen> seen(Segment s) {
        List<Seen> out = new ArrayList<>();
        for (Cue c : s.cues) {
            if (c.kind == Cue.Kind.EFFECT && c.what.equals("land") && c.asset != null && !c.asset.equals(Look.NOTHING)) out.add(new Seen(c.at + 60, c.at + 210, 0.8, "LAND " + c.asset));
            if (!own(c)) continue;
            long l = c.lasts;
            double n = Double.isNaN(c.to) ? 0 : Math.min(6, Math.max(0, c.to));
            String kind = c.kind + " " + c.what + " " + c.text;
            switch (c.kind) {
                case SHOT -> {
                    boolean sky = c.what.equals("sky"), up = c.what.equals("up");           // above the picture until it is nearly there; soon out of it
                    out.add(new Seen(c.at + l * (sky ? 75 : up ? 10 : 30) / 100, c.at + l * (sky ? 100 : up ? 40 : 85) / 100 + (sky ? 40 : 0), 4, "SHOT " + c.text));
                }
                case MOTE -> {
                    long ms = l > 0 ? l : 420;
                    out.add(new Seen(c.at + ms * 55 / 100, c.at + ms * 90 / 100 + 60, 3, "MOTE " + c.text));
                }
                case LINK -> out.add(new Seen(c.at + 150, c.at + 1000, 3, "LINK " + c.text));
                case GUEST -> out.add(c.what.equals("strikes") ? new Seen(c.at + l - 40, c.at + l + 140, 5, kind) : new Seen(c.at + 250, c.at + 900, 3 + 0.3 * n, "GUEST " + c.text));
                case MOVE -> out.add(new Seen(c.at + l * 35 / 100, c.at + l * 85 / 100, 4, kind));
                case GROUND -> {
                    boolean wave = "hop".equals(c.text);            // over in a moment
                    out.add(new Seen(c.at + (wave ? 120 : 260), c.at + (wave ? 430 : 900), wave ? 4 : 2, "GROUND " + c.text));
                }
                case WORN -> out.add(new Seen(c.at + 200, c.at + 900, 2 + 0.4 * n, "WORN " + (c.text == null ? c.asset : c.text)));
                case BODY -> out.add(new Seen(c.at + 260, c.at + 900, 2, kind));
                case SKY -> {
                    if (c.what.equals("beat")) out.add(new Seen(c.at + l / 3, c.at + l * 2 / 3, 2, kind));
                }
                default -> { }
            }
        }
        return out;
    }

    /** How much of the form's own is to be seen at an instant: each kind once, a little more for more of it. */
    private static double worth(List<Seen> all, long t) {
        Map<String, Double> by = new HashMap<>();
        for (Seen x : all) if (t >= x.from && t <= x.to) by.merge(x.kind, x.weight, (a, b) -> Math.max(a, b) + 0.25);
        return by.values().stream().mapToDouble(Double::doubleValue).sum();
    }

    /** What a step shows at its best, a third for what was seen before. */
    private static double fresh(Segment s, Set<String> had) {
        List<Seen> of = new ArrayList<>();
        for (Seen x : seen(s)) of.add(new Seen(x.from, x.to, had.contains(x.kind) ? x.weight * 0.35 : x.weight, x.kind));
        double high = 0;
        for (long t = 20; t <= s.length + 400; t += 20) high = Math.max(high, worth(of, t));
        return high;
    }

    /** The instant between two at which most of the form's own is to be seen (the middle of it), and how much that is; -1: nothing is. */
    private static double[] best(Segment s, long from, long to) {
        List<Seen> all = seen(s);
        double high = 0;
        long at = -1, until = -1;
        for (long t = Math.max(20, from); t <= Math.min(to, s.length + 400); t += 20) {
            double w = worth(all, t);
            if (w > high + 1e-9) {
                high = w;
                at = until = t;
            } else if (at >= 0 && until == t - 20 && w > high - 1e-9) until = t;
        }
        return new double[]{at < 0 ? -1 : (at + until) / 2 / 20 * 20, high};
    }

    private static long struck(Segment s) {
        long out = Long.MAX_VALUE;
        for (Cue c : s.cues) if (hit(c)) out = Math.min(out, c.at);
        return out;
    }

    /** The moment of a later step: just after it hits, or when much more of the form's own is to be seen. */
    private static long telling(Segment s) {
        double[] t = best(s, 0, s.length + 400);
        long hit = struck(s);
        if (hit != Long.MAX_VALUE && worth(seen(s), hit + 200) + 2.5 > t[1]) return hit + 200;
        return t[0] < 0 ? s.length / 2 : (long) t[0];
    }

    /** The moments of a cast: on its way (or as it winds up), as it hits, as most of its own is seen after that, as it ends. */
    private static long[] moments(Segment s) {
        long go = Long.MAX_VALUE, hit = struck(s), mine = Long.MAX_VALUE;
        for (Cue c : s.cues) {
            if (c.kind == Cue.Kind.SHOT || c.kind == Cue.Kind.MOTE || c.kind == Cue.Kind.MOVE && (c.what.equals("dash") || c.what.equals("leap"))
                    || c.kind == Cue.Kind.EFFECT && c.what.equals("travel")) go = Math.min(go, c.at);
            if (own(c)) mine = Math.min(mine, c.at);
        }
        if (hit == Long.MAX_VALUE) hit = mine == Long.MAX_VALUE ? s.length / 2 : mine;
        double[] way = best(s, 100, hit - 20), on = best(s, hit + 280, s.length - 60);
        long before = way[1] >= 2 ? (long) way[0] : go < hit ? go + (hit - go) * 62 / 100 : Math.max(100, hit - 120);
        long after = on[1] >= 1 ? (long) on[0] : hit + 420;
        return new long[]{before, hit + 130, Math.min(s.length - 40, after), Math.max(hit + 280, s.length - 20)};
    }

    // ---- a moment as data: everything in the lane's own measure (along, across, up)

    static Map<String, Object> frame(Board b, String title) {
        Map<String, Object> f = new LinkedHashMap<>();
        f.put("title", title);
        f.put("eye", b.seen()[0]);
        f.put("at", b.seen()[1]);
        f.put("fov", LOOK.fov());
        double hour = b.extras.hour(b.now, b.hour());
        if (Double.isNaN(hour) && b.hour() != 12) hour = b.hour();
        if (!Double.isNaN(hour)) f.put("hour", hour);
        List<Object> bodies = new ArrayList<>(), things = new ArrayList<>(), ground = new ArrayList<>(), hits = new ArrayList<>();
        for (Board.Body x : b.bodies.values()) {
            boolean enemy = x.unit.side == Unit.ENEMIES;
            if (x.gone || enemy && x.down && b.now > x.lies) continue;
            Map<String, Object> o = new LinkedHashMap<>();
            Stage.Size s = x.place.size();
            o.put("name", x.unit.name);
            o.put("foe", enemy);
            o.put("at", new double[]{x.f, x.r, x.u});
            o.put("turns", x.turns + x.faces + (enemy && b.behindThem() ? 0.5 : 0));
            o.put("box", new double[]{s.nose(), s.tail(), s.halfWide(), s.tall()});
            o.put("down", x.down);
            if (b.extras.tint(x.unit) != null) o.put("tint", b.extras.tint(x.unit));
            bodies.add(o);
        }
        for (Wear.Worn w : b.bare ? List.<Wear.Worn>of() : b.wear.worn(b.now)) {
            if (w.who instanceof dev.fragment.rpg.stage.Glows.Spot s) {              // what lives over the ground
                double[] at = {s.f(), s.r(), s.up()};
                things.add(thing(w.look.model(s.box()), b.wear.clip(w, b.now), b.now - b.wear.began(w, b.now), at, b.wear.anchor(w.look, "", s.box()).scale(), toEye(b, at), null));
                continue;
            }
            Unit u = (Unit) w.who;
            Board.Body x = b.bodies.get(u);
            if (x == null || x.gone) continue;
            Stage.Size box = x.place.size();
            Wear.Anchor on = b.wear.anchor(w.look, u.name, box);
            double[] at = {x.f, x.r, x.u};
            double scale = 1, df, dr;
            if (on == null) {                                       // where a blow would land, toward the eye
                Stage.HitPlace p = place(b, x);
                at = new double[]{p.f(), p.r(), x.u + p.up()};
                df = p.toF();
                dr = p.toR();
                scale = Wear.side(box);
            } else {
                at[0] += (u.side == Unit.ENEMIES ? -1 : 1) * on.ahead();
                at[2] += on.up();
                scale = on.scale();
                boolean along = w.look.at().equals("feet") && w.look.beast() && !Stage.upright(box);
                df = along ? 0 : w.look.whole() ? (u.side == Unit.ENEMIES ? -1 : 1) : b.eye[0] - at[0];
                dr = along ? 1 : w.look.whole() ? 0 : b.eye[1] - at[1];
            }
            things.add(thing(w.look.model(box), b.wear.clip(w, b.now), b.now - b.wear.began(w, b.now), at, scale, Math.toDegrees(Math.atan2(df, dr)), null));
        }
        for (Motes.Spot s : b.motes.at(b.now, b::middleOf)) {
            things.add(thing(s.mote().look.model(), s.landed() ? "Off" : "Loop", b.now - (s.landed() ? s.mote().lands : s.mote().start), s.at(), s.size(), toEye(b, s.at()), null));
        }
        List<Extras.Shown> shown = new ArrayList<>(b.extras.shown(b.now, b));
        shown.addAll(b.casts.shown(b.now, b));
        if (b.bare) shown.clear();
        for (Extras.Shown s : shown) things.add(thing(s.model(), s.clip(), b.now - s.began(), s.at(), s.size(), toEye(b, s.at()) + 360 * s.spin(), s.to()));
        for (dev.fragment.rpg.stage.Waves.Cell c : b.cells) {                  // what runs along the ground: turned as the lane lies, not to the eye
            if (b.now >= c.at() && b.now < c.until()) things.add(thing(c.model(), dev.fragment.rpg.stage.Waves.CLIP, b.now - c.at(), new double[]{c.where(b.now)[0], c.where(b.now)[1], 0.02}, c.size(), 0, null));
        }
        for (Board.Stood p : b.pieces) {                                       // what a scene stands (stage/Pieces)
            if (b.now < p.since()) continue;
            String clip = p.look().clip(b.now - p.since(), p.stays());
            if (clip != null) things.add(thing(p.look().model(), clip, p.look().since(b.now - p.since(), p.stays()), p.at(), p.size(), p.yaw(), null));
        }
        if (!b.bare) for (Map.Entry<Grounds.Cell, String> e : b.grounds.at(b.now).entrySet()) ground.add(new Object[]{e.getKey().x(), e.getKey().y(), e.getKey().z(), e.getValue()});
        for (Board.Landed l : b.landed) {
            Board.Body x = b.bodies.get(l.on());
            if (x == null || b.now - l.at() > (l.where() != null ? 2600 : Prop.def(l.look()) != null && Prop.def(l.look()).round() > 0 ? 2300 : 700)) continue;
            Stage.HitPlace p = place(b, x);
            Prop.Def def = Prop.def(l.look());
            boolean lies = def != null && def.ground() && def.round() <= 0;                    // it lies at the feet, square to the lane
            Map<String, Object> o = new LinkedHashMap<>();
            o.put("look", def == null ? l.look() : def.from(x.unit.side != Unit.ENEMIES).id());
            o.put("ground", lies);
            o.put("ms", b.now - l.at());
            o.put("at", lies ? l.where() != null ? l.where() : new double[]{x.f, x.r, x.u} : new double[]{p.f(), p.r(), x.u + p.up()});
            o.put("yaw", lies ? 0.0 : Math.toDegrees(Math.atan2(p.toF(), p.toR())));
            o.put("scale", lies ? l.size() : Stage.scale(x.place.size(), false, 1.76, LOOK.hit()));
            round(o, l.look(), x.place.size(), x.unit.side == Unit.ENEMIES, new double[]{x.f, x.r, x.u}, b.eye);
            hits.add(o);
        }
        f.put("bolts", bolts(b));
        f.put("bodies", bodies);
        f.put("things", things);
        f.put("ground", ground);
        f.put("hits", hits);
        return f;
    }

    /** What stands round a body where it lands (a mend, a gift: props.json round): where, how it is turned and how large. */
    static void round(Map<String, Object> o, String look, Stage.Size box, boolean foe, double[] feet, double[] eye) {
        Prop.Def d = Prop.def(look);
        if (d == null || d.round() <= 0) return;
        Stage.HitPlace p = Stage.round(box, foe, feet, new double[]{eye[0], eye[1]}, d.round());
        Map<String, Object> r = new LinkedHashMap<>();
        r.put("at", new double[]{p.f(), p.r(), feet[2]});
        r.put("yaw", Math.toDegrees(Math.atan2(p.toF(), p.toR())));
        r.put("scale", p.scale());
        o.put("round", r);
    }

    /** The plain spell's own bolt or wave, which the game shows with its own systems. */
    private static List<Object> bolts(Board b) {
        List<Object> out = new ArrayList<>();
        for (Cue c : b.flying) {
            double p = (b.now - b.flewAt.get(c)) / (double) Math.max(1, c.lasts);
            if (p < 0 || p > 1) continue;
            List<Unit> to = c.other != null ? List.of(c.other) : b.side(c.unit.side == Unit.PARTY ? Unit.ENEMIES : Unit.PARTY);
            for (Unit x : to) {
                double[] from = b.middle(c.unit), at = b.middle(x);
                if (from == null || at == null) continue;
                Map<String, Object> o = new LinkedHashMap<>();
                o.put("element", c.text);
                o.put("at", new double[]{from[0] + (at[0] - from[0]) * p, from[1] + (at[1] - from[1]) * p, (from[2] + (at[2] - from[2]) * p) * (c.other == null ? 0.4 : 1)});
                o.put("yaw", toEye(b, at));
                o.put("to", new double[]{at[0] - from[0], at[1] - from[1], at[2] - from[2]});
                out.add(o);
            }
        }
        return out;
    }

    private static Stage.HitPlace place(Board b, Board.Body x) {
        Stage.Size box = x.place.size();
        return Stage.hit(box, x.unit.side == Unit.ENEMIES, false, new double[]{x.f, x.r}, new double[]{b.eye[0], b.eye[1], b.eye[2] - x.u}, new Stage.Picture(box.tall(), 0, 0, 0), LOOK.hit());
    }

    private static double toEye(Board b, double[] at) {
        return Math.toDegrees(Math.atan2(b.eye[0] - at[0], b.eye[1] - at[1]));
    }

    private static Map<String, Object> thing(String model, String clip, long ms, double[] at, double size, double yaw, double[] to) {
        Map<String, Object> o = new LinkedHashMap<>();
        o.put("model", model);
        o.put("clip", clip);
        o.put("ms", ms);
        o.put("at", at);
        o.put("size", size);
        o.put("yaw", yaw);
        if (to != null) o.put("to", to);
        return o;
    }
}
