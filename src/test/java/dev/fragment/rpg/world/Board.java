package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Casts;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Extras;
import dev.fragment.rpg.stage.Forms;
import dev.fragment.rpg.stage.Going;
import dev.fragment.rpg.stage.Grounds;
import dev.fragment.rpg.stage.Motes;
import dev.fragment.rpg.stage.Paths;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.Stage;
import dev.fragment.rpg.stage.Waves;
import dev.fragment.rpg.stage.Wear;

import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/**
 * A fight's cues played on a board with no game: where every body stands at a moment, what it wears, what lies on the ground, flies,
 * hangs or stands there, tick by tick as the server plays them. The states are the stage's own (Wear, Motes, Grounds, Extras, Going);
 * how a body is run, thrown and brought home is world/MoveCue's, said again here in lane coordinates. For tests and for pictures of a form
 * (the picture's own renderer reads what stands here); game code never calls it.
 */
public final class Board implements Extras.Where {
    /** A body on the board. */
    public static final class Body {
        public final Unit unit;
        public Stage.Seat laid, place;
        public double f, r, u, turns, faces, grown = 1, hp;
        public boolean down, gone, struckOut, asleep;
        /** Until when a fallen enemy lies there, and what it breaks up in then. */
        public long lies = Long.MAX_VALUE;
        private Waves.Cell ends;
        public UnitDef.Rank row;
        /** What burns on over it while it lies there. */
        Stood spark;
        public String clip;
        public long clipAt;
        double[] elsewhere;
        Going way, then;
        Unit other;
        double[] stand;
        double edge;
        double[] from, to;
        long start;
        int ms;
        boolean sliding, back, home;
        int homeMs;
        double spun, spins;
        long spinAt;
        int spinMs;

        Body(Unit unit) {
            this.unit = unit;
            this.hp = unit.hp;
        }

        boolean away() {
            return way != null && way.stays() && !way.way.equals("lifted");
        }

        void stands(double[] now, double size) {
            elsewhere = now;
            grown = size;
            place = new Stage.Seat(now == null ? laid.f() : now[0], now == null ? laid.r() : now[1], laid.size().scaled(size), laid.enemy());
        }

        UnitDef.Rank row() {
            return row != null ? row : unit.rank;
        }
    }

    /** Something that was struck a moment ago: which picture lands on whom. */
    public record Landed(String what, String look, String element, Unit on, long at, double[] where, double size) {
        Landed(String what, String look, String element, Unit on, long at) {
            this(what, look, element, on, at, null, 1);
        }
    }

    /** How long a step of it is, ms; a film of something quick asks for a finer one (-Dboard.tick=33). */
    public static final int TICK = Integer.getInteger("board.tick", 50);
    /** The lawn: flat, no plants. */
    private static final Grounds.Floor LAWN = new Grounds.Floor() {
        @Override
        public int top(int x, int z) {
            return -1;
        }

        @Override
        public boolean plant(int x, int z) {
            return false;
        }
    };
    /** f runs along x and r along z: the lane's middle is the corner of four cells, as good as any. */
    public static final Grounds.Lane LANE = new Grounds.Lane(0.0, 0.0, 1, 0, 0, 1);

    public final Look look;
    public final Map<Unit, Body> bodies = new IdentityHashMap<>();
    public final List<Unit> party, foes;
    /** The last move that helped a friend and whose giver has been seen. */
    private dev.fragment.rpg.stage.Beat gave;
    private final Map<Unit, Long> given = new java.util.IdentityHashMap<>();
    public final Wear wear;
    public final dev.fragment.rpg.stage.Glows glows = dev.fragment.rpg.stage.Glows.load();
    /** Whose turn it is, whom a move is aimed at, whom a told blow will reach. */
    public final dev.fragment.rpg.stage.Marked marks;
    public final Motes motes = Motes.load();
    public final Grounds grounds = Grounds.load();
    public final Extras extras;
    /** What is gathered in a hand and what flies from it (EffectCue's gather and travel). */
    public final Casts casts = new Casts();
    public final List<Landed> landed = new ArrayList<>();
    /** The plain spells' own bolts and waves (EFFECT travel), and when each set out. */
    public final List<Cue> flying = new ArrayList<>();
    /** The waves that run along the ground (EFFECT travel at nobody in particular): every cell that is due or stands. */
    public final Waves waves = Waves.load();
    public final List<Waves.Cell> cells = new ArrayList<>();
    public final Map<Cue, Long> flewAt = new IdentityHashMap<>();
    public Stage.Shot shot;
    public double[] eye;
    /** (y7) What a scene stands in the world, and where its camera is: null while the fight's own shot is on. */
    public record Stood(dev.fragment.rpg.stage.Pieces.Look look, double[] at, double size, int stays, long since, double yaw) { }

    public final List<Stood> pieces = new ArrayList<>();
    public double[] camEye, camAt;
    private double[] toEye, toAt;
    private double lens = 1, turns, a0, r0, h0;
    private long orbitAt = -1, joltAt = -1, skyAt = -1;
    private int orbitMs, joltMs, skyMs;
    private double[] orbits;
    private double jolt, skyFrom = 12, skyTo = 12;
    public long now;
    private final double partySpread;
    private final List<Cue> due = new ArrayList<>();
    /** The words and shields of the plates: they are worn until the fight is put away, as ever. */
    private final java.util.Set<String> statuses = new java.util.HashSet<>();
    private long began;
    private Segment playing;

    public Board(Look look, List<Unit> party, List<Unit> foes, boolean calm) {
        this.look = look;
        this.party = party;
        this.foes = new ArrayList<>(foes);
        this.wear = Wear.load(calm);
        this.marks = new dev.fragment.rpg.stage.Marked(wear, u -> u, calm);
        this.extras = new Extras(Forms.defaults(), calm);
        List<Unit> order = new ArrayList<>(party);
        order.sort((a, b) -> Double.compare(b.def.threat, a.def.threat));
        List<Stage.Size> mine = new ArrayList<>(), theirs = new ArrayList<>();
        List<Boolean> mineBack = new ArrayList<>(), theirsBack = new ArrayList<>();
        for (Unit x : order) {
            mine.add(size(x));
            mineBack.add(x.rank == UnitDef.Rank.BACK);
        }
        for (Unit x : foes) {
            theirs.add(size(x));
            theirsBack.add(x.rank == UnitDef.Rank.BACK);
        }
        Stage.Columns c = Stage.columns(mine, mineBack, theirs, theirsBack, look.numbers(), look.rankNumbers(), look.lens(Stage.Ranks.COLUMNS), Lineup.ASPECT, corner(foes), look.nearest());
        partySpread = c.partySpread();
        order.addAll(foes);
        for (int i = 0; i < order.size(); i++) {
            Body b = new Body(order.get(i));
            b.laid = b.place = c.seats().get(i);
            b.f = b.place.f();
            b.r = b.place.r();
            bodies.put(b.unit, b);
        }
        see(foes);
    }

    private static final Kit KIT = Kit.load();

    /** Where the plates of these enemies lie (Battle.corner). */
    private static Stage.Corner corner(List<Unit> of) {
        return BattleHud.corner(KIT, dev.fragment.rpg.stage.Moments.starOf(of) != null, of.size());
    }

    /** The fight's own shot of everybody who stands there, clear of the plates of these (Battle.lay, Battle.regroup). */
    private void see(List<Unit> of) {
        List<Stage.Seat> all = new ArrayList<>();
        for (Body b : bodies.values()) if (!b.gone && !(b.down && b.unit.side == Unit.ENEMIES)) all.add(b.laid);
        shot = Lineup.overview(look, all, corner(of));
        eye = shot.eye();
    }

    private Stage.Size size(Unit x) {
        Look.UnitLook l = look.unit(x.name);
        String asked = System.getProperty("reel.scale." + x.name);          // (a film of a body at another size than it has: -Dreel.scale.<name>=1.0)
        if (l != null && l.box() != null && asked != null) return l.box().scaled(Double.parseDouble(asked));
        return l == null || l.box() == null ? look.player.box() : l.box().scaled(x.side != Unit.ENEMIES && x.hero ? 1 : l.scale() > 0 ? l.scale() : StageTable.scale(x.name));
    }

    // ---- where the bodies are

    @Override
    public double[] feet(Unit u) {
        Body b = bodies.get(u);
        return b == null || b.gone ? null : new double[]{b.f, b.r, b.u};
    }

    @Override
    public double[] stands(Unit u) {
        Body b = bodies.get(u);
        return b == null || b.gone ? null : b.place == null ? feet(u) : new double[]{b.place.f(), b.place.r(), 0};
    }

    @Override
    public double[] middle(Unit u) {
        double[] at = feet(u);
        if (at == null) return null;
        Stage.Size box = box(u);
        return new double[]{at[0] + (u.side == Unit.ENEMIES ? -1 : 1) * Stage.middle(box), at[1], at[2] + Stage.want(box, look.hit())};
    }

    @Override
    public double[] eye() {
        return eye;
    }

    /** ... for what flies in small pieces (Motes.Where). */
    public double[] middleOf(Object who) {
        return middle((Unit) who);
    }

    @Override
    public Stage.Size box(Unit u) {
        Body b = bodies.get(u);
        return b == null ? Look.PERSON : b.place.size();
    }

    @Override
    public List<Unit> side(int side) {
        List<Unit> out = new ArrayList<>();
        for (Unit u : side == Unit.ENEMIES ? foes : party) if (!bodies.get(u).down && !bodies.get(u).gone) out.add(u);
        return out;
    }

    @Override
    public boolean back(Unit u) {
        Body b = bodies.get(u);
        return (b == null ? u.rank : b.row()) == UnitDef.Rank.BACK;
    }

    // ---- played

    /** What burns on over a hero who lies there (Fallen). */
    private void spark(Body b) {
        String word = Fallen.word(b.unit.name);
        if (word == null || b.spark != null) return;
        double[] e = camEye != null ? toEye : eye;
        b.spark = new Stood(dev.fragment.rpg.stage.Pieces.defaults().look(word), new double[]{b.f, b.r, 0}, 1, 1_800_000, now + Fallen.AFTER, Math.toDegrees(Math.atan2(e[0] - b.f, e[1] - b.r)));
        pieces.add(b.spark);
    }

    /** A segment to be played from the moment the board stands at. */
    public void begin(Segment seg) {
        while (!due.isEmpty()) cue(due.remove(0));          // a segment of no length: its cues are played all the same
        due.addAll(seg.cues);
        for (Cue c : seg.cues) if (c.what.equals("comes") && "hidden".equals(c.text) && bodies.get(c.unit) != null) bodies.get(c.unit).gone = true;
        playing = seg;
        began = now;
    }

    /** Runs the board on to a moment after its segment's start, tick by tick. tick: told after each. */
    public void to(long ms, Consumer<Board> tick) {
        while (now < began + ms || !due.isEmpty() && due.get(0).at <= now - began) {
            now += TICK;
            while (!due.isEmpty() && due.get(0).at <= now - began) cue(due.remove(0));
            for (Body b : bodies.values()) move(b);
            slowed();
            films();
            glows.tick(grounds, wear, now);
            if (tick != null) tick.accept(this);
        }
    }

    /** What the fight has put there is not seen for a while (world/SceneCue.bare). */
    public boolean bare;
    /** When a boss's fall began clean; the numbers from before it are gone. */
    public long cleaned = -1;
    private double slowTo = 1, lost;
    private long slowUntil = -1;

    /** While time runs slowly for the player, the clips he sees do: a body's own and those of what a scene has stood. */
    private void slowed() {
        if (now > slowUntil) return;
        lost += TICK * (1 - slowTo);
        long whole = (long) lost;
        lost -= whole;
        pieces.replaceAll(p -> new Stood(p.look, p.at, p.size, p.stays, p.since + whole, p.yaw));
        for (Body b : bodies.values()) b.clipAt += whole;
    }

    private void cue(Cue c) {
        Body b = c.unit == null ? null : bodies.get(c.unit);
        switch (c.kind) {
            case MOVE -> {
                if (c.what.equals("comes") && b != null) b.gone = false;
                if (c.what.equals("arrive")) arrive(c);
                else if (c.what.equals("closeUp")) regroup(Math.max(1, c.lasts), null, true);
                else if (b != null && !b.gone) goes(b, c);
            }
            case CLIP -> {
                if (b == null) return;
                if (c.what.equals("down")) {
                    b.down = true;
                    if (b.unit.side == Unit.ENEMIES) {
                        wear.offAll(b.unit, now);
                        b.lies = now + (dev.fragment.rpg.stage.Moments.star(b.unit) ? Battle.BODY_MS : Waves.LIES);
                        b.ends = waves.goes(b.unit.name, new Stage.Seat(b.f, b.r, b.place.size(), true), b.lies);
                        cells.add(b.ends);
                    }
                    else spark(b);
                } else if (c.what.equals("up")) {
                    b.down = false;
                    pieces.replaceAll(p -> p == b.spark ? new Stood(p.look, p.at, p.size, (int) Math.max(0, now - p.since), p.since, p.yaw) : p);
                    b.spark = null;
                }
                b.clip = c.what;
                b.clipAt = now;
                marks.clip(c.unit, c.what, now);
            }
            case MARK -> marks.mark(c, now);
            case EFFECT -> {
                if (b != null && (c.what.equals("land") || c.what.equals("crit") || c.what.equals("kill") || c.what.equals("miss") || c.what.equals("guard"))) {
                    dev.fragment.rpg.stage.Beat act = playing == null ? null : playing.action(c.at);
                    boolean aid = act != null && act.unit != null && act.unit.side == c.unit.side;
                    String look = c.what.equals("land") ? this.look.landing(c.asset, act, c.text, aid, c.unit.side != Unit.ENEMIES && "up".equals(b.clip) && now - b.clipAt < 120) : this.look.effect(c.what, null);
                    lands(c.what, look, c.text, c.unit);
                    if (c.what.equals("land") && aid && act != gave) {       // the one who gives is seen too
                        gave = act;
                        String gives = this.look.gives(act);
                        if (gives != null && bodies.get(act.unit) != null && !bodies.get(act.unit).down) lands("land", gives, c.text, act.unit);
                    }
                    String under = c.what.equals("land") && !aid && playing != null ? this.look.under(look, dev.fragment.rpg.stage.Blow.at(playing, c.at)) : null;
                    if (under != null) landed.add(new Landed("under", under, c.text, c.unit, now));
                }
                if (b != null && c.what.equals("scene")) {
                    Grounds.Place p = place(c);
                    if (Prop.def(c.asset) == null || p == null) throw new IllegalStateException("a piece of a great move that is not there: " + c);
                    landed.add(new Landed("scene", c.asset, null, c.unit, now, new double[]{p.f(), p.r(), 0}, EffectCue.gathers(c, c.unit)));
                }
                if (b != null && c.what.equals("shield")) wear.struck(c.unit, now);
                dev.fragment.rpg.stage.Beat of = playing == null ? null : playing.action(c.at);
                if (b != null && c.what.equals("gather")) {
                    Casts.Held held = Casts.held(playing, c, this.look.gathers(c.asset, of, c.text), this.look.flies(of, c.text), this.look.lobs(of, c.text), Forms.defaults());
                    casts.gather(c.unit, held.model(), held.to(), held.will(), Math.max(1, c.lasts), now);
                }
                String falls = c.what.equals("travel") && c.other == null ? this.look.falls(of, c.text) : null;
                if (falls != null) for (Map.Entry<Unit, Integer> e : Casts.marks(playing, c).entrySet()) casts.falls(e.getKey(), falls, now + e.getValue(), now);
                boolean lobbed = b != null && c.what.equals("travel") && c.other == null && this.look.lobs(of, c.text) != null
                        && casts.lobs(c.unit, Casts.marks(playing, c).keySet(), this.look.lobs(of, c.text), Math.max(1, c.lasts), now, this);
                boolean nothing = c.what.equals("travel") && c.other != null && Casts.NONE.equals(this.look.flies(of, c.text));
                if (b != null && c.what.equals("travel") && falls == null && !lobbed && !nothing
                        && !(c.other != null && c.asset == null && casts.fly(c.unit, c.other, this.look.flies(of, c.text), Math.max(1, c.lasts), now, this))
                        && !(c.other == null && wave(b, c))) {
                    flying.add(c);
                    flewAt.put(c, now);
                }
                if (b != null && c.what.equals("stay-unit") && wear.of(c.text) == null && waves.looks().get(this.look.effect("stay-unit", c.text)) != null) cells.add(Waves.one(waves.looks().get(this.look.effect("stay-unit", c.text)), c.unit.side != Unit.PARTY, b.f, b.r, now));
                if (b != null && c.what.equals("stay-ground") && grounds.left(c.text) != null) lay(c.text + "/" + System.identityHashCode(b), grounds.left(c.text), Grounds.Place.spot(Grounds.Foot.of(b.place).f(), b.place.r()), 0, 1);
            }
            case NUMBER -> {                            // a mend that nothing else shows has a small one of its own (NumberCue)
                String mend = b == null || b.down || !c.what.equals("heal") ? null : this.look.mends(playing, c);
                if (mend != null) lands("land", mend, c.text, c.unit);
            }
            case PLATE -> {
                if (b == null) return;
                if (c.what.equals("hp")) b.hp = c.to;
                if (c.what.startsWith("keyword-") || c.what.equals("shield")) {
                    statuses.add(c.what.equals("shield") ? "shield" : c.text);
                    dev.fragment.rpg.stage.Beat act = playing == null ? null : playing.action(c.at);
                    wear.plate(c.unit, c, act == null ? null : act.move, now);
                }
                if (c.what.equals("keyword-off")) grounds.lift(c.text + "/" + System.identityHashCode(b), now);
            }
            case WORN -> {
                if (!wear.cue(c.unit, c, now)) throw new IllegalStateException("a worn cue nobody knows: " + c);
                if (c.what.equals("over")) grounds.over(now);
            }
            case MOTE -> {
                if (!motes.send(c.text, c.unit, c.other, Math.max(1, (int) c.to), c.lasts, now, null)) throw new IllegalStateException("nothing flies named " + c.text);
            }
            case GROUND -> {
                switch (c.what) {
                    case "lay" -> {
                        Grounds.Place p = place(c);
                        if (p != null && !lay(c.asset, c.text, p, Double.isNaN(c.to) ? Grounds.rows(grounds.looks().get(c.text), bodies.get(c.unit).place.size()) : (int) c.to, Double.isNaN(c.from) ? 1 : c.from)) throw new IllegalStateException("no ground for " + c);
                    }
                    case "rows" -> grounds.rows(c.asset, (int) c.to, now);
                    default -> grounds.lift(c.asset, now);
                }
            }
            case SCENE -> scene(c);
            case HOLD -> {
                if (!c.what.equals("slows")) return;
                slowTo = c.to;
                slowUntil = now + c.lasts;
            }
            case CAMERA -> {
                if (c.what.equals("jolt")) {
                    joltAt = now;
                    joltMs = Math.max(66, c.lasts);
                    jolt = Double.isNaN(c.to) ? 1 : c.to;
                } else if (camEye != null) {
                    camEye = camAt = null;
                    bare = false;
                    orbitAt = -1;
                    looks(false);
                }
            }
            case SHOT, GUEST, LINK, BODY, SKY -> {
                Forms.Shot shot = c.kind == Cue.Kind.SHOT ? Forms.defaults().shot(c.text) : null;
                if (!extras.play(c, now, 0, shot == null || c.unit == null ? null : casts.lets(c.unit, shot.model(), now, this))) throw new IllegalStateException("a form's cue with nothing to show for it: " + c);
            }
            default -> { }
        }
    }

    /** (y7) As world/SceneCue plays it: the camera, the light and what stands there. */
    private void scene(Cue c) {
        Body u = c.unit == null ? null : bodies.get(c.unit), him = c.other == null ? null : bodies.get(c.other);
        List<Stage.Seat> band = new ArrayList<>(), all = new ArrayList<>();
        for (Body b : bodies.values()) {
            if (b.gone || b.down && b != u) continue;
            all.add(b.place);
            if (b.unit.side == Unit.PARTY && !b.down) band.add(b.place);
        }
        switch (c.what) {
            case "piece" -> {
                dev.fragment.rpg.stage.Pieces.How how = dev.fragment.rpg.stage.Pieces.How.read(c.word);
                double by = how.by(u.place.size().tall());
                double[] e = camEye != null ? toEye : eye, at = dev.fragment.rpg.stage.Pieces.place(c.text, new double[]{u.f, u.r}, c.unit.side == Unit.ENEMIES, band, c.from * by, c.to * by, e);
                pieces.add(new Stood(dev.fragment.rpg.stage.Pieces.defaults().look(c.asset), new double[]{at[0], at[1], how.up() * by}, how.size() * by, c.lasts, now, Math.toDegrees(Math.atan2(e[0] - at[0], e[1] - at[1]))));
            }
            case "shot" -> {
                dev.fragment.rpg.stage.Moments.Shot s = dev.fragment.rpg.stage.Moments.defaults().shot(c.text, u == null ? null : u.unit.def.name);
                dev.fragment.rpg.stage.Shots.View v = s.band() ? dev.fragment.rpg.stage.Shots.band(s, band, eye[1], look.fov(), Lineup.ASPECT) : s.over() ? dev.fragment.rpg.stage.Shots.shoulder(u.place, him.place, all, eye[1], look.fov(), Lineup.ASPECT)
                        : dev.fragment.rpg.stage.Shots.body(s, u.place, all, eye[1], look.fov(), Lineup.ASPECT);
                if (v != null) {
                    goesTo(v.eye(), v.at(), c.to);
                    looks(true);
                    about = s.band() ? null : c.unit;
                }
            }
            case "slow" -> {
                slowTo = c.to;
                slowUntil = now + c.lasts;
            }
            case "gone" -> {
                u.gone = true;
                cells.remove(u.ends);
            }
            case "lies" -> {
                u.asleep = true;
                u.lies = Long.MAX_VALUE;
                cells.remove(u.ends);
            }
            case "clean" -> {               // a boss falls: nothing of the fight is seen, for good where it is won, else until the camera is the fight's again
                landed.clear();
                cells.clear();
                cleaned = now;
                if (c.to > 0) {
                    wear.clear();
                    grounds.clear();
                    extras.clear();
                    casts.clear();
                } else bare = true;
                for (Body b : bodies.values()) {        // nobody is still before the one they struck
                    if (b.unit.side != Unit.PARTY || b.down || c.to <= 0 && (b.way != null || !b.sliding && !b.struckOut)) continue;
                    b.way = b.then = null;
                    b.sliding = b.struckOut = false;
                    b.f = b.laid.f();
                    b.r = b.laid.r();
                    b.u = 0;
                    b.place = b.laid;
                }
            }
            case "arc" -> {                 // the band's places for its picture, and nothing of the fight left on them
                wear.clear();
                grounds.clear();
                cells.clear();
                landed.clear();
                extras.clear();
                casts.clear();
                List<Body> who = new ArrayList<>();
                List<Stage.Seat> seats = new ArrayList<>();
                for (Body b : bodies.values()) if (b.unit.side == Unit.PARTY && !b.down && !b.gone) {
                    who.add(b);
                    seats.add(b.place);
                }
                int mine = 0;
                for (int i = 0; i < who.size(); i++) if (who.get(i).unit.name.equals("Mage")) mine = i;
                dev.fragment.rpg.stage.Moments.Shot s = dev.fragment.rpg.stage.Moments.defaults().shot(c.text);
                List<double[]> to = dev.fragment.rpg.stage.Shots.arc(s, seats, mine, eye[1]);
                double mf = 0, mr = 0;
                for (Stage.Seat x : seats) {
                    mf += x.f() / seats.size();
                    mr += x.r() / seats.size();
                }
                double ef = mf + s.ahead(), er = mr + (eye[1] >= mr ? 1 : -1) * s.side();
                for (int i = 0; i < who.size(); i++) {
                    Body b = who.get(i);
                    b.way = b.then = null;
                    b.sliding = b.struckOut = false;
                    b.f = to.get(i)[0];
                    b.r = to.get(i)[1];
                    b.laid = b.place = b.place.at(b.f, b.r);        // the fight is over: this is where it stands from now on
                    b.faces = (Math.toDegrees(Math.atan2(ef - b.f, er - b.r)) - 90) / 360;
                }
            }
            case "creep" -> {
                if (camEye == null) return;
                double[] e = new double[3];
                for (int i = 0; i < 3; i++) e[i] = toEye[i] + (toAt[i] - toEye[i]) * c.from;
                toEye = e;
                lens = c.to;
            }
            case "overview" -> {
                if ("last".equals(c.text)) return;          // (on the road the picture stands until his own eyes are back: SceneCue)
                bare = false;
                goesTo(shot.eye(), shot.at(), c.to);
                looks(false);
            }
            case "orbit" -> {
                double f = 0, r = 0;
                for (Stage.Seat x : band) {
                    f += x.f() / band.size();
                    r += x.r() / band.size();
                }
                double[] e = camEye != null ? camEye : eye;
                if (camEye == null) goesTo(shot.eye(), shot.at(), 1);
                orbits = new double[]{f, r, Double.isNaN(c.from) ? 5.0 : c.from};
                turns = c.to;
                a0 = Math.atan2(e[1] - r, e[0] - f);
                r0 = Math.hypot(e[0] - f, e[1] - r);
                h0 = e[2];
                orbitAt = now;
                orbitMs = c.lasts;
            }
            case "light" -> {
                skyFrom = hour();
                skyTo = c.to;
                skyAt = now;
                skyMs = Math.max(1, c.lasts);
            }
            case "light-back" -> {
                skyFrom = hour();
                skyTo = 12;
                skyAt = now;
                skyMs = Math.max(1, c.lasts);
            }
            default -> { }
        }
    }

    /** Whom a scene's own eye looks at; null: at the band. */
    public Unit about;
    /** Whether a scene's own eye looks (world/SceneCue.looks). */
    public boolean looks;

    private void looks(boolean on) {
        looks = on;
        if (on) grounds.low(now);
        else grounds.high(now);
        wear.scene(on);
        extras.scene(on);
    }

    private void goesTo(double[] e, double[] a, double speed) {
        if (camEye == null) {
            camEye = shot.eye().clone();
            camAt = shot.at().clone();
        }
        toEye = e.clone();
        toAt = a.clone();
        lens = speed;
        if (speed >= 1) {
            camEye = e.clone();
            camAt = a.clone();
        }
        orbitAt = -1;
    }

    /** The hour the scene has the sky at. */
    public double hour() {
        if (skyAt < 0) return 12;
        double p = Math.min(1, (now - skyAt) / (double) skyMs);
        return skyFrom + (skyTo - skyFrom) * p * p * (3 - 2 * p);
    }

    /** The eye and what it looks at just now, shaken if it is; the fight's own where no scene has it. */
    public double[][] seen() {
        double[] e = (camEye != null ? camEye : shot.eye()).clone(), a = (camEye != null ? camAt : shot.at()).clone();
        if (joltAt >= 0 && now - joltAt < joltMs * 2L) {
            double k = 0.05 * jolt * (1 - (now - joltAt) / (joltMs * 2.0));
            a[2] += ((now / TICK) % 2 == 0 ? 1 : -1) * k * 2;
            a[0] += ((now / TICK) % 3 - 1) * k;
        }
        return new double[][]{e, a};
    }

    private void films() {
        if (camEye == null) return;
        if (orbitAt >= 0) {
            double p = Math.max(0, Math.min(1, (now - orbitAt) / (double) orbitMs)), in = Math.min(1, p / 0.35), near = in * in * (3 - 2 * in), round = p * p * (3 - 2 * p);
            double a = a0 + turns * 2 * Math.PI * round, r = r0 + (orbits[2] - r0) * near, h = h0 + (1.9 - h0) * near;
            camEye = new double[]{orbits[0] + Math.cos(a) * r, orbits[1] + Math.sin(a) * r, h};
            camAt = new double[]{orbits[0], orbits[1], 1.15};
            return;
        }
        double k = 1 - Math.pow(1 - Math.min(1, lens), 3);
        for (int i = 0; i < 3; i++) {
            camEye[i] += (toEye[i] - camEye[i]) * k;
            camAt[i] += (toAt[i] - camAt[i]) * k;
        }
    }

    /** As world/WaveCue sends it. */
    private boolean wave(Body u, Cue c) {
        dev.fragment.rpg.stage.Beat act = playing == null ? null : playing.action(c.at);
        Waves.Look look = waves.of(c.asset, act == null ? null : act.move, c.text);
        if (System.getProperty("wave") != null) look = waves.looks().get(System.getProperty("wave"));          // (a film of another's: -Dwave=ice)
        if (look == null) return false;
        List<Stage.Seat> to = new ArrayList<>();
        int way = u.unit.side == Unit.PARTY ? 1 : -1;
        double clear = -1e9;
        List<Unit> reached = Waves.reached(playing, c);
        for (Body o : bodies.values()) {
            if (o.gone || o.down) continue;
            if (o.unit.side != u.unit.side) {
                if (reached.isEmpty() || reached.contains(o.unit)) to.add(o.place);
            } else clear = Math.max(clear, way > 0 ? o.place.f1() : -o.place.f0());
        }
        List<Waves.Cell> sent = waves.cells(look, c.word, new double[]{u.f, u.r}, way * clear, to, (int) c.from, (int) c.to, false, now);
        cells.addAll(sent);
        return !sent.isEmpty();
    }

    /** What a landing shows on a body: nothing, a hit, or what it is given, which stands round it, one at a time (EffectCue.land). */
    private void lands(String what, String look, String key, Unit u) {
        if (Look.NOTHING.equals(look)) return;
        Prop.Def d = Prop.def(look);
        if (d != null && d.round() > 0) {
            if (now - given.getOrDefault(u, -10_000L) < Look.APART) return;
            given.put(u, now);
        }
        landed.add(new Landed(what, look, key, u, now));
    }

    private boolean lay(String key, String word, Grounds.Place at, int rows, double size) {
        List<Grounds.Foot> feet = new ArrayList<>();
        for (Body b : bodies.values()) if (!b.gone && (!b.down || !b.place.enemy())) feet.add(Grounds.Foot.of(b.place));
        return grounds.lay(key, word, at, rows, size, now, LANE, LAWN, feet);
    }

    private Grounds.Place place(Cue c) {
        Body u = bodies.get(c.unit), to = c.other == null ? null : bodies.get(c.other);
        if (u == null) return null;
        UnitDef.Rank which = "front".equals(c.word) ? UnitDef.Rank.FRONT : "back".equals(c.word) ? UnitDef.Rank.BACK : u.row();
        List<Stage.Seat> rank = new ArrayList<>(), side = new ArrayList<>(), were = new ArrayList<>();
        for (Unit o : c.unit.side == Unit.ENEMIES ? foes : party) {
            Body b = bodies.get(o);
            if (b.row() == which) were.add(b.place);
            if (b.gone || b.down) continue;
            side.add(b.place);
            if (b.row() == which) rank.add(b.place);
        }
        if (rank.isEmpty()) rank = were;
        boolean named = "front".equals(c.word) || "back".equals(c.word);
        if (rank.isEmpty() && named) return null;
        if (side.isEmpty()) side.add(u.place);
        return GroundCue.place(named ? "rank" : c.word == null ? "spot" : c.word, u.place, to == null ? null : to.place, rank, side);
    }

    // ---- moved, as world/MoveCue moves them

    private void slide(Body b, double[] to, int ms, boolean outAndBack, boolean home) {
        b.from = outAndBack && !b.struckOut ? new double[]{b.laid.f(), b.laid.r()} : new double[]{b.f, b.r, b.u};
        b.to = to;
        b.start = now;
        b.ms = Math.max(1, ms);
        b.back = outAndBack;
        b.home = home;
        b.sliding = true;
    }

    private double[] stance(Body b, Body t) {
        if (t.away() && t.way.way.equals("among")) return Paths.atAmong(b.place, t.place, look.clear());
        List<Stage.Seat> rest = new ArrayList<>();
        for (Body o : bodies.values()) if (o != b && o != t && !o.gone && !o.down && !o.away()) rest.add(o.place);
        double[] st = look.rankNumbers().close() != null ? dev.fragment.rpg.stage.Crowd.stance(b.place, t.place, rest, eye, look.clear(), look.rankNumbers().close()) : Stage.stance(b.place, t.place, new double[]{eye[0], eye[1]}, look.clear());
        if (b.away() && !b.way.way.equals("pulled")) st[0] = t.place.f0() + t.place.f1() - st[0];
        return st;
    }

    private void goes(Body b, Cue c) {
        int ms = Math.max(1, c.lasts);
        Body t = c.other == null ? null : bodies.get(c.other);
        switch (c.what) {
            case "regroup" -> {
                regroup(ms, null);
                return;
            }
            case "under", "up" -> {
                b.u = c.what.equals("under") ? -b.place.size().tall() - 0.2 : 0;
                return;
            }
            case "erupts" -> {
                if (t == null) return;
                double[] st = stance(b, t);
                b.f = st[0];
                b.r = st[1];
                b.u = 0;
                b.struckOut = true;
                return;
            }
            case "leave" -> {
                b.gone = true;
                return;
            }
            case "comes" -> {               // a boss walks into its scene, and stands in its seat at the end
                double back = Double.isNaN(c.from) ? 4 : c.from;
                b.f = b.laid.f() + back;
                b.r = b.laid.r();
                slide(b, new double[]{b.laid.f(), b.laid.r()}, ms, false, true);
                return;
            }
            case "dash" -> {
                if (t == null) return;
                if (b.way != null && !b.way.stays()) b.way = b.then;
                b.struckOut = true;
                slide(b, stance(b, t), ms, false, false);
                return;
            }
            case "spins" -> {
                b.spun = spun(b);
                b.spins++;
                b.spinAt = now;
                b.spinMs = ms;
                return;
            }
            case "home" -> {
                if (b.way != null && Paths.returns(b.way.way)) {
                    b.homeMs = ms;
                    return;
                }
                if (b.way != null && b.way.way.equals("mounts")) b.way = null;
                slide(b, b.away() ? b.elsewhere != null ? b.elsewhere : new double[]{b.f, b.r} : new double[]{b.laid.f(), b.laid.r()}, ms, false, true);
                return;
            }
            case "knockback", "sidestep" -> {
                boolean shove = c.what.equals("knockback");
                double d = shove ? look.num("knockback", 0.55) * (Double.isNaN(c.to) ? 1 : c.to) * (b.unit.side == Unit.PARTY ? -1 : 1) : look.num("sidestep", 0.6);
                if (b.way != null) {
                    if (shove) b.way.shove(d, now, ms);
                    return;
                }
                if (b.sliding && b.home) return;
                double f = b.struckOut ? b.f : b.laid.f(), r = b.struckOut ? b.r : b.laid.r();
                slide(b, shove ? new double[]{f + d, r} : new double[]{f, r + d}, ms, true, false);
                return;
            }
            default -> { }
        }
        if (!Paths.WAYS.contains(c.what)) throw new IllegalStateException("a move cue with no move: " + c);
        if (Paths.leaps(c.what) && b.away()) {
            b.struckOut = true;
            slide(b, stance(b, t), ms, false, false);
            return;
        }
        if ("front".equals(c.text) || "back".equals(c.text)) {
            b.row = c.text.equals("front") ? UnitDef.Rank.FRONT : UnitDef.Rank.BACK;
            for (Cue o : due) {
                if (o.at > c.at + 700) break;
                if (o.kind == Cue.Kind.MOVE && o.unit != c.unit && ("front".equals(o.text) || "back".equals(o.text)) && bodies.containsKey(o.unit)) bodies.get(o.unit).row = o.text.equals("front") ? UnitDef.Rank.FRONT : UnitDef.Rank.BACK;
            }
            regroup(Math.max(400, ms), b);
        }
        b.stand = null;
        if (Paths.leaps(c.what)) {
            if (t == null) return;
            b.stand = stance(b, t);
            b.struckOut = true;
        } else {
            if (c.what.equals("swallowed") && t == null) {
                double f = 0, r = 0;
                List<Unit> all = side(Unit.ENEMIES);
                for (Unit o : all) {
                    f += bodies.get(o).place.f() / all.size();
                    r += bodies.get(o).place.r() / all.size();
                }
                if (!all.isEmpty()) b.stand = new double[]{f, r};
            }
            if (c.what.equals("charges") || c.what.equals("pit")) {
                double nose = -1e9, r0 = 1e9, r1 = -1e9;
                for (Unit o : side(Unit.PARTY)) {
                    Body x = bodies.get(o);
                    if (x.away()) continue;
                    nose = Math.max(nose, x.place.f1());
                    r0 = Math.min(r0, x.place.r());
                    r1 = Math.max(r1, x.place.r());
                }
                b.stand = r0 > r1 ? null : Paths.before(nose, r0, r1, b.place.r(), c.what.equals("pit") ? 0 : 0.6 + b.place.size().nose());
            }
            if (c.what.equals("tossed")) {
                if (t == null) return;
                b.stand = stance(b, t);
            }
            if (java.util.Set.of("among", "pulled", "crosses").contains(c.what)) b.stand = spot(b, t, c.what);
            if (!Paths.returns(c.what)) b.struckOut = false;
        }
        Going was = b.way;
        Going way = new Going(c.what, new double[]{b.f, b.r, b.u}, c.what.equals("mounts") && t != null ? Forms.defaults().perch(t.unit.name, t.place.size())[2] : c.what.equals("aloft") && t != null ? t.place.size().tall() + 0.05 : c.to, b.unit.side == Unit.ENEMIES, now, ms);
        b.then = was != null && was.stays() && Paths.returns(c.what) ? was : null;
        if (b.away() && b.then == null && !(way.stays() && !c.what.equals("lifted"))) b.stands(null, b.grown);
        b.way = way;
        b.other = c.other;
        b.edge = 0;
        for (Body o : bodies.values()) if (o.unit.side != b.unit.side && !o.gone) b.edge = Math.max(b.edge, o.place.outer());
        b.sliding = false;
    }

    /** Where a trick of the lands' creatures leaves a body standing (world/MoveCue.spot). */
    private double[] spot(Body b, Body t, String way) {
        double edge = 0;
        List<double[]> near = new ArrayList<>(), taken = new ArrayList<>();
        for (Unit o : party) {
            Body x = bodies.get(o);
            if (x == b || x.away()) continue;
            edge = Math.max(edge, x.laid.outer());
            if (!x.down && x.row() == UnitDef.Rank.FRONT) near.add(new double[]{x.laid.f(), x.laid.r()});
        }
        for (Unit o : foes) {
            Body x = bodies.get(o);
            if (x != b && x.way != null && x.way.way.equals("among")) taken.add(new double[]{x.place.f(), x.place.r()});
        }
        return way.equals("among") ? Paths.among(t == null ? 0 : t.place.r(), edge, b.place.size().nose(), taken)
                : way.equals("pulled") ? Paths.pulled(b.place.f(), b.place.r(), near) : Paths.crosses(edge, b.place.size().nose());
    }

    private void arrive(Cue c) {
        Body from = bodies.get(c.other), b = new Body(c.unit), lay = bodies.get(c.unit);
        if (lay != null) {
            if (!lay.down) return;
            from = lay;
            foes.remove(c.unit);
        }
        b.laid = b.place = new Stage.Seat(from == null ? 0 : from.place.f(), from == null ? 0 : from.place.r(), size(c.unit), true);
        b.f = from == null ? 0 : from.f;
        b.r = from == null ? 0 : from.r;
        bodies.put(c.unit, b);
        foes.add(c.unit);
        regroup(Math.max(1, c.lasts), null);
        if (c.text != null) {                           // it is there in its seat, or runs in from behind its side
            b.sliding = false;
            b.f = b.laid.f() + (c.text.equals("runs") ? 5 : 0);
            b.r = b.laid.r();
            if (c.text.equals("runs")) slide(b, new double[]{b.laid.f(), b.laid.r()}, Math.max(1, c.lasts), false, true);
        }
    }

    private void regroup(int ms, Body own) {
        regroup(ms, own, false);
    }

    /** nearer: only if everybody is seen from nearer by it (Battle.closeUp). */
    private void regroup(int ms, Body own, boolean nearer) {
        List<Body> standing = new ArrayList<>();
        List<Stage.Size> sizes = new ArrayList<>();
        List<Boolean> back = new ArrayList<>();
        List<Stage.Seat> was = new ArrayList<>();
        List<Unit> left = new ArrayList<>();
        for (Unit x : foes) {
            Body b = bodies.get(x);
            if (b.down || b.gone) continue;
            standing.add(b);
            sizes.add(size(x));
            back.add(b.row() == UnitDef.Rank.BACK);
            was.add(b.laid);
            left.add(x);
        }
        List<Stage.Seat> mine = new ArrayList<>();
        for (Unit x : party) mine.add(bodies.get(x).laid);
        Stage.Columns c = Stage.enemiesAgain(mine, partySpread, sizes, back, was, look.numbers(), look.rankNumbers(), look.lens(Stage.Ranks.COLUMNS), Lineup.ASPECT, corner(left), look.nearest());
        if (standing.isEmpty() || nearer && Lineup.overview(look, c.seats(), corner(left)).back() > shot.back() - Battle.WORTH) return;
        for (int i = 0; i < standing.size(); i++) {
            Body b = standing.get(i);
            b.laid = c.seats().get(mine.size() + i);
            b.stands(b.elsewhere, b.grown);
            if (b == own || b.way != null || Math.hypot(b.f - b.laid.f(), b.r - b.laid.r()) < 0.01) continue;
            slide(b, new double[]{b.laid.f(), b.laid.r()}, ms, false, true);
        }
        see(left);
    }

    private void move(Body b) {
        if (b.gone) return;
        double size = extras.size(b.unit, now, (int) look.form("grow"));
        if (Math.abs(size - b.grown) > 0.004) b.stands(b.elsewhere, size);
        if (b.sliding) {
            double p = Math.max(0, Math.min(1, (now - b.start) / (double) b.ms)), w = b.back ? Math.sin(Math.PI * p) : 1 - (1 - p) * (1 - p);
            b.f = b.from[0] + (b.to[0] - b.from[0]) * w;
            b.r = b.from[1] + (b.to[1] - b.from[1]) * w;
            if (!b.back && b.from.length > 2 && b.from[2] > 0 && !b.away()) b.u = b.from[2] * (1 - w);       // down from whoever it sat on
            if (p >= 1) {
                b.sliding = false;
                if (b.home) b.struckOut = false;
            }
            return;
        }
        b.turns = spun(b);
        if (b.way == null || b.struckOut && b.way.stays()) return;
        if (b.down && b.way.way.equals("lifted")) {
            b.u = Math.max(0, b.u - 0.4);
            if (b.u == 0) b.way = null;
            return;
        }
        if (b.way.way.equals("mounts") && b.other != null && bodies.get(b.other) != null) {        // it goes where the one under it goes
            Body under = bodies.get(b.other);
            double[] perch = Forms.defaults().perch(b.other.name, under.place.size());
            b.stand = new double[]{under.f + (b.other.side == Unit.ENEMIES ? -1 : 1) * perch[0], under.r + perch[1]};
        }
        double[] seat = Paths.returns(b.way.way) && (b.struckOut || b.then != null) ? null : new double[]{b.laid.f(), b.laid.r()}, to = b.stand;
        if (to == null && b.other != null && bodies.containsKey(b.other) && !bodies.get(b.other).gone) to = new double[]{bodies.get(b.other).f, bodies.get(b.other).r};
        double[] p = b.way.at(now, seat, to, b.edge);
        b.f = p[0];
        b.r = p[1];
        b.u = p[2];
        b.turns += Paths.turned(b.way.way) && b.way.over(now) ? 0.5 : p[3];
        if (!b.way.over(now)) return;
        if (b.away() && b.elsewhere == null) b.stands(new double[]{p[0], p[1]}, b.grown);
        if (b.way.stays() || b.way.way.equals("mounts") && b.struckOut && !b.sliding) return;
        if (Paths.leaves(b.way.way)) b.gone = true;
        b.turns = 0;
        b.way = b.then;
        b.then = null;
        if (b.homeMs > 0) slide(b, b.away() ? b.elsewhere : new double[]{b.laid.f(), b.laid.r()}, b.homeMs, false, true);
        b.homeMs = 0;
    }

    private double spun(Body b) {
        return b.spins == 0 || now >= b.spinAt + b.spinMs ? b.spins : b.spun + (b.spins - b.spun) * (now - b.spinAt) / b.spinMs;
    }

    /** Whether one of the band stands behind the enemies now, who have turned to him. */
    public boolean behindThem() {
        for (Unit u : party) {
            Body b = bodies.get(u);
            if (b.way != null && b.way.way.equals("behind") && b.way.over(now)) return true;
        }
        return false;
    }

    /** What is still there that a fight that is over should not leave: for a test. */
    public List<String> left() {
        List<String> out = new ArrayList<>();
        for (Extras.Shown s : extras.shown(now, this)) out.add("shown " + s.model());
        for (Wear.Worn w : wear.worn(now)) if (!w.leaving() && !(w.who instanceof dev.fragment.rpg.stage.Glows.Spot) && !statuses.contains(w.key)) out.add("worn " + w.look.word());
        if (motes.any()) out.add("something flies");
        for (Grounds.Standing l : grounds.standing(now)) if (!l.leaving() && l.key().indexOf('/') < 0 || l.key().startsWith("left ") && !l.leaving()) out.add("ground " + l.key());
        for (Body b : bodies.values()) {
            if (b.gone || b.down) continue;
            if (Math.hypot(b.f - b.laid.f(), b.r - b.laid.r()) > 0.02 || Math.abs(b.u) > 0.01) out.add(b.unit.name + " is not in its seat but at " + String.format("%.2f %.2f %.2f, seat %.2f %.2f", b.f, b.r, b.u, b.laid.f(), b.laid.r()));
            if (b.grown != 1) out.add(b.unit.name + " is " + b.grown + " times its size");
            if (extras.tint(b.unit) != null) out.add(b.unit.name + " is " + extras.tint(b.unit));
            if (b.struckOut) out.add(b.unit.name + " has not come home");
        }
        if (!Double.isNaN(extras.hour(now, 12))) out.add("the sky");
        return out;
    }
}
