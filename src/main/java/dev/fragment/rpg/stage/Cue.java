package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Unit;

/**
 * One thing the stage does at one moment of a fight's playback: a camera move, a clip, an effect, a number, a panel
 * change. A cue names roles ("windup", "land", "hurt"), not Hytale's files: the world side knows which clip, particle
 * system or sound plays a role for a unit, and what is not in the game yet falls back to a plain default.
 *
 * <p>What each kind says in {@link #what}:
 * <ul>
 * <li>CAMERA: overview, push, pull, follow, return, jolt (how hard in {@link #to}, how long it swings in
 * {@link #lasts}: a hit's weight).
 * <li>CLIP: windup, attack, cast, release, hurt, hurt-burn, guard, drink, dazed, down, up, stand (a Zombie the die left);
 * what a body holds while its plate says so (told, broken, guard, chant), and how it leaves that (break, rise, ease: back
 * to its idle; run: it lets go of its wind-up to run). {@link #text} is the unit's own clip for it ({@link Clips}); empty:
 * none, it goes on as it was; null: clips.json has none for the role.
 * <li>MOVE: dash (to {@link #other}), home, knockback (its share of the full shove in {@link #to}), sidestep, arrive
 * (one of the two a splitting elite leaves comes in where {@link #other} fell, and the enemies stand again over
 * {@link #lasts}), comes (a boss walks to its seat from where it stands, in {@link #lasts}); for the lands' creatures: regroup
 * (the enemies stand again as their rows are now), under and up (it digs itself in, and comes out), leave (it runs off behind its
 * side and is gone).
 * <li>EFFECT: gather, travel, land, shield, stay-unit and stay-ground (the keyword in {@link #text}); crit and kill (laid
 * over a blow's own landing), miss and guard (in its place); scene (a piece of a great move, the prop in {@link #asset}, that lies at
 * {@link #unit}'s feet, or in the middle of its rank or of its side: it, rank, side in {@link #word}). A travel at nobody in particular
 * ({@link #other} null) goes to a rank or a side ({@link Waves}): it is at the first it reaches after {@link #from} ms and at the last
 * after {@link #to}, and {@link #word} says whether it runs there or drops.
 * <li>TINT: the element, on a hit, for {@link #lasts}; how much of its start is a white flash in {@link #to}.
 * SOUND: the beat it belongs to (pitch step in {@link #to}; the action's element, or the keyword for a keyword's
 * sound, in {@link #text}; how loud, 1 as it was made, in {@link #from}, for a scene's); under a hit's own sound lie
 * hit-heavy, hit-crit and hit-kill, by its weight; trick: the sound in {@link #asset} ({@link Tricks}).
 * <li>NUMBER: damage, graze, crit, burn, heal, miss, steady, struck (a blow that is no roll's own hit: the Mage's
 * Afterglow landing again, a vengeful elite's last blow); the amount in {@link #to}. A roll's reading has its word
 * and the die it kept in {@link #word} ("Hit 14", "Crit 20", "Graze 9", "Miss 3", "Sidestep 16"). word: a word alone
 * over the unit ({@link #word}: Payback, Vigil, Numb, Cowers 15, Stands back up, Onrush ...).
 * <li>HOLD: hit. The fight waits {@link #lasts} on the hit before the unit answers; for the ms in {@link #to} of that
 * wait, a tick after the hit, time stops for the player (the hit's weight: none on a light hit).
 * <li>MARK: ring (under the unit whose turn it is), target (over the one a move of {@link #other}'s is aimed at, for {@link #lasts}), clear;
 * threat and safe (under one a wound-up blow of {@link #other}'s will reach, until it lands, breaks or its maker falls), hot (it lands in half
 * a second). Who wears which of them is {@link Marked}.
 * <li>PLATE: show, hide, hp (from, to), drain, shield, intent-fire, intent, keyword-on, keyword-again, keyword-off.
 * <li>PANEL: skillbar-up, skillbar-away, skill-name, title, roll (the move's name in {@link #text} and its dice in
 * {@link #word}: the die lands, for {@link #lasts}), strip, corner, mana, signature, potions, power, result.
 * <li>GROUND: lay (a look of ground.json in {@link #text}, under the key in {@link #asset}, where {@link #word} says: spot, around,
 * rank, side or before, of {@link #unit}, front or back (that rank of its side, whoever stands there), or line, to
 * {@link #other}; so many rows in {@link #to}, a share of its full size in {@link #from}), rows (so many are left of it),
 * lift ({@link Grounds}).
 * <li>WORN: on (a look of worn.json in {@link #text}, so many of it in {@link #to}, under the key in {@link #asset}, else its
 * word), count, off, on {@link #unit} ({@link Wear}). A keyword and a shield need none: their PLATE cues put them on.
 * <li>MOTE: fly (a look of motes.json in {@link #text}, so many of it in {@link #to}, from {@link #unit} to {@link #other}, each in
 * {@link #lasts} ms, 0 for its own time) ({@link Motes}).
 * <li>SCENE: what the moments round a fight do besides (rpg/moments.json; {@link Moments}): light (the hour in {@link #to},
 * running there for {@link #lasts}), light-back, panels (1 shown, 0 away), shot (its name in {@link #text}, over the shoulder of
 * {@link #other}; the camera's speed in {@link #to}), overview, creep, orbit (turns; how far off in {@link #from}), title (the line under the name in
 * {@link #text}), step (what it leaves where it treads, in {@link #text}; the how manieth in {@link #to}), slow (time's speed),
 * lift (the ground the scene broke goes back), piece (a thing of rpg/pieces.json, in {@link #asset}, stands where {@link #text} says: band,
 * before, picture or it, of {@link #unit}; so far ahead in {@link #from} and to the side in {@link #to}, for {@link #lasts} if it stays; its size, its height and whether it
 * outlives the scene in {@link #word}: {@link Pieces}). A scene's own cues of any kind have {@link #scene} set.
 * </ul>
 *
 * <p>For what growth does (Dec 22, {@link Evolved}):
 * <ul>
 * <li>MOVE, beside the ones above: thrown and dragged (into the rank in {@link #text}), steps (a stride into it), walks (back to
 * its own), leap (onto {@link #other}), behind (over {@link #other} to the far side of its rank), lifted (so many blocks up in
 * {@link #to}, and there until it drops), drops, sinks (into the ground and out), slips, out and back (behind the enemies and home
 * again), flees, swallowed (into the ground where {@link #other} stands; both are gone after), held (before {@link #other}, until it is
 * free and walks back), spins ({@link Paths} has the way of each).
 * <li>MOVE, of the lands' creatures (FOES): among (a hop over their shoulders, and it stands behind the band's front line),
 * pulled (to the free place at the front line's middle), aloft (held up over {@link #other}), tossed (thrown at it), crosses
 * (over to the other side, for good), erupts (out of the ground before {@link #other}).
 * <li>SHOT: something flies whole from {@link #unit} to {@link #other}: the way it goes is its name (straight, arc, sky, curve,
 * low, through, over, up, back), what it is stands in {@link #text} ({@link Forms#shot}), its size in {@link #to}, its time in {@link #lasts}.
 * <li>BODY: how a body looks, under the key in {@link #asset}: grow (to so many times its size in {@link #to}, over
 * {@link #lasts}), tint (a colour in {@link #text}, that stays), off.
 * <li>GUEST: somebody beside the band, under the key in {@link #asset}: comes (who, in {@link #text}; where, in {@link #word};
 * how many or how large, in {@link #to}), count, strikes ({@link #other}), goes ({@link Forms#guest}).
 * <li>LINK: a line from {@link #unit} to {@link #other} that stays between them, under the key in {@link #asset}: on (its look in
 * {@link #text}), off.
 * <li>SKY: the hour the players see, hour (in {@link #to}, reached over {@link #lasts}), beat (dark, and back, in
 * {@link #lasts}), back (the world's own).
 * <li>PANEL dice: the dice of a throw, a turn, a contest ({@link DiceShow}, written in {@link #word}), with the move's or the
 * card's name in {@link #text}, over {@link #unit}, for {@link #lasts}.
 * </ul>
 */
public final class Cue {
    /** In the asset of a PLATE shield or keyword cue: a form shows it by a look of its own, so nothing plain is worn for it. */
    public static final String OWN = "own";

    public enum Kind { CAMERA, CLIP, MOVE, EFFECT, TINT, SOUND, NUMBER, HOLD, MARK, PLATE, PANEL, GROUND, WORN, MOTE, SCENE, SHOT, BODY, GUEST, LINK, SKY }

    /** Milliseconds from the start of the segment. */
    public final int at;
    public final Kind kind;
    public final String what;
    /** Whom it is about; null for the whole stage. */
    public final Unit unit;
    /** A second unit: where a dash or a projectile goes, what the camera follows to. */
    public final Unit other;
    /** How long it takes, in milliseconds; 0 for an instant. */
    public final int lasts;
    /** A value that changes (a bar, a count) goes from one to the other; a single amount is in {@code to}. NaN: none. */
    public final double from, to;
    /** A label to show, or the keyword an effect belongs to. */
    public final String text;
    /** The asset actions.json names for this cue; null for the world's default for the role. */
    public final String asset;
    /** What a roll read as, shown over the unit (NUMBER), or a roll's dice (PANEL roll); null for none. */
    public final String word;
    /** One of a scene's own (rpg/moments.json): it goes with the scene when that is cut short; what the fight did itself does not. */
    public final boolean scene;
    /** The dice of a PANEL roll or dice cue as the screen draws them; null: only its words tell of them. It is no part of the cue's line ({@link #toString}). */
    public final Throw thrown;

    Cue(int at, Kind kind, String what, Unit unit, Unit other, int lasts, double from, double to, String text, String asset) {
        this(at, kind, what, unit, other, lasts, from, to, text, asset, null);
    }

    Cue(int at, Kind kind, String what, Unit unit, Unit other, int lasts, double from, double to, String text, String asset, String word) {
        this(at, kind, what, unit, other, lasts, from, to, text, asset, word, false);
    }

    private Cue(int at, Kind kind, String what, Unit unit, Unit other, int lasts, double from, double to, String text, String asset, String word, boolean scene) {
        this(at, kind, what, unit, other, lasts, from, to, text, asset, word, scene, null);
    }

    private Cue(int at, Kind kind, String what, Unit unit, Unit other, int lasts, double from, double to, String text, String asset, String word, boolean scene, Throw thrown) {
        this.at = at;
        this.kind = kind;
        this.what = what;
        this.unit = unit;
        this.other = other;
        this.lasts = lasts;
        this.from = from;
        this.to = to;
        this.text = text;
        this.asset = asset;
        this.word = word;
        this.scene = scene;
        this.thrown = thrown;
    }

    /** The same cue as one of a scene's own. */
    Cue ofScene() {
        return new Cue(at, kind, what, unit, other, lasts, from, to, text, asset, word, true, thrown);
    }

    /** A look laid on the ground: see GROUND. rows: 0 for the look's own, or for one with none. */
    public static Cue lay(int at, String key, String look, String where, Unit unit, Unit other, int rows) {
        return new Cue(at, Kind.GROUND, "lay", unit, other, 0, Double.NaN, rows > 0 ? rows : Double.NaN, look, key, where);
    }

    /** ... at so large a share of its full size (1: whole): what comes nearer grows. */
    public static Cue lay(int at, String key, String look, String where, Unit unit, Unit other, int rows, double size) {
        return new Cue(at, Kind.GROUND, "lay", unit, other, 0, size == 1 ? Double.NaN : size, rows > 0 ? rows : Double.NaN, look, key, where);
    }

    /** What stands of a look goes down to so many rows; 0 takes it away. */
    public static Cue rows(int at, String key, int rows) {
        return new Cue(at, Kind.GROUND, rows > 0 ? "rows" : "lift", null, null, 0, Double.NaN, rows > 0 ? rows : Double.NaN, null, key, null);
    }

    /** Something put on a body (count 1 or more), or, at 0, taken off: see WORN. */
    public static Cue worn(int at, Unit unit, String key, String look, int count) {
        return new Cue(at, Kind.WORN, count > 0 ? "on" : "off", unit, null, 0, Double.NaN, count > 0 ? count : Double.NaN, look, key, null);
    }

    /** How many of a worn thing there are now. */
    public static Cue count(int at, Unit unit, String key, int count) {
        return new Cue(at, Kind.WORN, count > 0 ? "count" : "off", unit, null, 0, Double.NaN, count > 0 ? count : Double.NaN, null, key, null);
    }

    /** So many small things that fly from one body to another: see MOTE. */
    public static Cue fly(int at, String look, Unit from, Unit to, int count, int ms) {
        return new Cue(at, Kind.MOTE, "fly", from, to, ms, Double.NaN, count, look, null, null);
    }

    /** Something that flies whole from one body to another: see SHOT. */
    public static Cue shot(int at, String look, String way, Unit from, Unit to, double size, int ms, int nth) {
        return new Cue(at, Kind.SHOT, way, from, to, ms, nth > 0 ? nth : Double.NaN, size, look, null, null);
    }

    /** How a body looks from here on, under a key: see BODY. */
    public static Cue body(int at, String what, Unit unit, String key, String colour, double size, int ms) {
        return new Cue(at, Kind.BODY, what, unit, null, ms, Double.NaN, size, colour, key, null);
    }

    /** Somebody beside the band: see GUEST. */
    public static Cue guest(int at, String what, String key, String look, String where, Unit by, Unit other, double count) {
        return new Cue(at, Kind.GUEST, what, by, other, 0, Double.NaN, count, look, key, where);
    }

    /** Whoever stands beside the band under a key strikes one of the enemies: its blow meets it ms after this. */
    public static Cue strikes(int at, String key, String look, String where, Unit by, Unit whom, int ms) {
        return new Cue(at, Kind.GUEST, "strikes", by, whom, ms, Double.NaN, Double.NaN, look, key, where);
    }

    /** A line that stays between two bodies: see LINK. look null: it goes. */
    public static Cue link(int at, String key, String look, Unit from, Unit to) {
        return new Cue(at, Kind.LINK, look != null ? "on" : "off", from, to, 0, Double.NaN, Double.NaN, look, key, null);
    }

    /** A thing that stands in the world for a scene: see SCENE piece. */
    public static Cue piece(int at, String piece, String where, Unit unit, int stays, double ahead, double side, Pieces.How how) {
        return new Cue(at, Kind.SCENE, "piece", unit, null, stays, ahead, side, where, piece, how.write());
    }

    /** The hour the players see: see SKY. */
    public static Cue sky(int at, String what, double hour, int ms) {
        return new Cue(at, Kind.SKY, what, null, null, ms, Double.NaN, hour, null, null, null);
    }

    /** The dice of a throw: see PANEL dice. */
    public static Cue dice(int at, Unit over, String name, DiceShow show, int ms) {
        return new Cue(at, Kind.PANEL, "dice", over, null, ms, Double.NaN, Double.NaN, name, null, show.write(), false, Throw.of(show, over != null && over.side == Unit.ENEMIES));
    }

    /** A move's roll: see PANEL roll. said: its dice in words; thrown: as the screen draws them. */
    public static Cue roll(int at, Unit over, String name, String said, int ms, Throw thrown) {
        return new Cue(at, Kind.PANEL, "roll", over, null, ms, Double.NaN, Double.NaN, name, null, said, false, thrown);
    }

    /** A PANEL dice cue as a roll's: its dice in words ({@link DiceShow#plain}), for a ribbon that has no picture of them. */
    public Cue said() {
        DiceShow d = DiceShow.read(word);
        return new Cue(at, Kind.PANEL, "roll", unit, null, lasts, Double.NaN, Double.NaN, text, null, d == null ? null : d.plain(), scene, thrown);
    }

    /**
     * True for the two cues a player with motion reduced does not get: the tint and the camera's jolt. A fight plays
     * once for everyone in it, so the world side can leave these out for one player and keep them for the others.
     */
    public boolean motion() {
        return kind == Kind.TINT || kind == Kind.CAMERA && what.equals("jolt");
    }

    /** "  960 NUMBER damage Tank 24": the time, the kind, the role, then only what the cue has. */
    @Override
    public String toString() {
        StringBuilder b = new StringBuilder(String.format("%5d %s %s", at, kind, what));
        if (unit != null) b.append(' ').append(unit.name);
        if (other != null) b.append(" > ").append(other.name);
        if (!Double.isNaN(from)) b.append(' ').append(num(from)).append("..").append(num(to));
        else if (!Double.isNaN(to)) b.append(' ').append(num(to));
        if (lasts > 0) b.append(' ').append(lasts).append("ms");
        if (text != null) b.append(" \"").append(text).append('"');
        if (word != null) b.append(" [").append(word).append(']');
        return b.toString();
    }

    private static String num(double v) {
        return v == Math.rint(v) ? Long.toString((long) v) : Double.toString(v);
    }
}
