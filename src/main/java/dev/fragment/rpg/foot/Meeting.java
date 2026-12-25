package dev.fragment.rpg.foot;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Voice;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * The gate, as a run begins: the others of the band stand about the clearing, each on their own, and the player gathers them with his
 * feet. He comes near one, they turn to him and have a word, and from then on they walk with him. In a player's first run they are strangers;
 * when the four stand together the road's keeper speaks up for the first time, and what they ask him and what he answers comes a little at a
 * time along the road. In a later run whoever knows the player joins at once.
 *
 * <p>Nobody is held up. Whoever walks out past the stones is followed by all he left standing, and what was not said yet is said at a
 * quieter moment or not at all. Plain: it is told where he is and gives back what is to be done; the world moves the bodies (world/Voices).
 */
public final class Meeting {
    /** Where one of them waits: so many blocks on from the middle of the gate's clearing along the road, so many to its right. */
    public record Place(double on, double right) { }

    /** TURN: this one turns to him and stops what they did. JOIN: this one walks with him from now on. SAY: a line, with its time. CUT: what is still to be said is not. */
    public enum Do { TURN, JOIN, SAY, CUT }

    /** One thing to be done now; the seat it is about (-1: the keeper), the line (null: none). */
    public record Act(Do what, int seat, Voice.Said said) { }

    /** One of the others: the seat, who it is, where they wait. */
    private static final class Other {
        final int seat;
        final Unit unit;
        final Place at;
        final boolean known;
        boolean greeted, joined;
        long joins;

        Other(int seat, Unit unit, Place at, boolean known) {
            this.seat = seat;
            this.unit = unit;
            this.at = at;
            this.known = known;
        }
    }

    /**
     * An S along the way from where he arrives to the stones, so near its middle that nobody can be walked past by accident. The third stands right in the open gate of the
     * land (Between.GATE before him): at 3.6 to its left he stood behind its post (his game, Dec 24).
     */
    static final Place[] PLACES = {new Place(-1.5, -4), new Place(3.5, 4.2), new Place(9, -1.2), new Place(6.5, 5.5)};
    /** How near he must come for a word, and for one who knows him; how far on from the middle he has left the clearing. */
    static final double NEAR = 5.6, KNOWN = 8.5, OUT = 13.5;
    /** What the band asks the keeper, each after so many blocks on foot since the four stood together, and his answers. */
    private static final double[] ASKS = {0, 16, 40};
    private static final String[] ASKED = {"who", "what", "fall"}, ANSWER = {"tell_who", "tell_what", "tell_fall"};
    /** A breath between two who speak, before the keeper does, and before the next question, in ms. */
    private static final int BREATH = 250, HUSH = 900, PAUSE = 2500;

    private final Voice voice;
    private final List<Other> others = new ArrayList<>();
    private final Random dice;
    private final boolean first;
    private boolean greeted;
    private double walked, lastOn = Double.NaN, lastRight;
    private int part, again;
    /** The answer that is on its way: only once it begins has the question been had. */
    private Voice.Said answer;

    /** party: everyone in seat order; mine: the player's own seat. The voice knows who they are ({@link Voice#band}). */
    public Meeting(Voice voice, List<Unit> party, int mine, long seed) {
        this.voice = voice;
        dice = new Random(seed ^ 0x6A7E);
        first = voice.memory().runs == 0;
        for (int i = 0; i < party.size(); i++) {
            if (i == mine) continue;
            others.add(new Other(i, party.get(i), PLACES[Math.min(others.size(), PLACES.length - 1)], voice.knows(party.get(i))));
        }
        while (part < ASKED.length && (!first || voice.told(ANSWER[part]))) part++;
        greeted = first && voice.told("gate");
    }

    /** Where this seat waits, or null for one who does not (the player's own, one who has joined). */
    public Place place(int seat) {
        for (Other o : others) if (o.seat == seat && !o.joined) return o.at;
        return null;
    }

    /** Everyone walks with him. */
    public boolean together() {
        for (Other o : others) if (!o.joined) return false;
        return true;
    }

    /** Nothing more is to come of it. */
    public boolean over() {
        return together() && greeted && part >= ASKED.length;
    }

    /** What there is to do, in eight words at most; null once they are together. */
    public String goal() {
        int strangers = 0, left = 0;
        for (Other o : others) {
            if (o.joined || o.greeted) continue;
            left++;
            if (!o.known) strangers++;
        }
        if (left == 0) return null;
        if (left < others.size()) return left == 1 ? "One more to meet." : "Two more to meet.";
        String n = new String[]{"No", "One", "Two", "Three", "Four"}[Math.min(4, left)];
        return strangers == left ? n + (left == 1 ? " stranger" : " strangers") + " at the gate. Say hello." : "Your band is at the gate.";
    }

    /**
     * He stands here now, in the gate's own measure (blocks on from the middle of its clearing along the road, and to the right of it).
     * calm: no question is open, no enemy has noticed him. Called every tick while he is on foot.
     */
    public List<Act> tick(long now, double on, double right, boolean calm) {
        List<Act> out = new ArrayList<>();
        if (!Double.isNaN(lastOn)) walked += Math.min(1.5, Math.hypot(on - lastOn, right - lastRight));
        lastOn = on;
        lastRight = right;
        for (Other o : others) if (o.greeted && !o.joined && now >= o.joins) join(out, o);
        if (!together()) {
            if (on > OUT || Math.abs(right) > 24) leaves(out, now, on, right);
            else if (now >= voice.busy()) meets(out, now, on, right);
            return out;
        }
        if (answer != null && now >= answer.at()) had();
        if (!calm || answer != null) return out;
        if (!greeted) {                         // somebody they cannot see has been watching
            if (now < voice.busy() + HUSH) return out;
            greeted = true;
            walked = 0;
            if (first) voice.tells("gate");
            say(out, -1, first ? voice.says(null, "gate", now, false) : voice.greeting(now));
        } else if (part < ASKED.length && walked >= ASKS[part] && now >= voice.busy() + (part == 0 ? BREATH : PAUSE) && (part == 0 || now >= voice.rested(null))) {
            asks(out, now);
            if (answer == null) had();          // nothing is said: the voices are off
        }
        return out;
    }

    /** He has come near one of them. */
    private void meets(List<Act> out, long now, double on, double right) {
        Other near = null;
        double best = Double.MAX_VALUE;
        for (Other o : others) {
            double d = Math.hypot(o.at.on - on, o.at.right - right);
            if (o.greeted || o.joined || d > (o.known ? KNOWN : NEAR) || d >= best) continue;
            best = d;
            near = o;
        }
        if (near == null) return;
        near.greeted = true;
        out.add(new Act(Do.TURN, near.seat, null));
        if (near.known) {                       // an old friend has one word, or none: the more there are, the fewer speak
            near.joins = now + 350;
            if (again++ == 0 || dice.nextInt(100) < 30) say(out, near.seat, voice.says(near.unit, "again", now, true));
            return;
        }
        Other before = null;                    // whoever walks with him already says hello, the last one first
        for (Other o : others) if (o != near && o.joined && (before == null || o.joins > before.joins)) before = o;
        Voice.Said word = voice.says(near.unit, "near", now, true);
        say(out, near.seat, word);
        near.joins = word == null ? now + 350 : word.end();
        Voice.Said falls = voice.says(near.unit, "join", near.joins + BREATH, false);
        say(out, near.seat, falls);
        if (before != null && falls != null) say(out, before.seat, voice.says(before.unit, "hello", falls.end() + BREATH, false));
    }

    /** He has walked out without them: they come after him, and the nearest calls. */
    private void leaves(List<Act> out, long now, double on, double right) {
        Other near = null;
        double best = Double.MAX_VALUE;
        for (Other o : others) {
            if (o.joined) continue;
            double d = Math.hypot(o.at.on - on, o.at.right - right);
            if (!o.greeted && d < best) {
                best = d;
                near = o;
            }
            o.greeted = true;
            o.joins = now;
            join(out, o);
        }
        if (near == null) return;
        voice.cut(now);
        out.add(new Act(Do.CUT, near.seat, null));
        say(out, near.seat, voice.says(near.unit, near.known ? "again" : "wait", now, true));
    }

    private void join(List<Act> out, Other o) {
        o.joined = true;
        out.add(new Act(Do.JOIN, o.seat, null));
    }

    /** One of the band asks the keeper something, and he answers. */
    private void asks(List<Act> out, long now) {
        List<Other> who = new ArrayList<>();
        for (Other o : others) if (o.unit.hp > 0 && voice.name(o.unit) != null && o.seat != asked && (part == 0 || now >= voice.rested(o.unit))) who.add(o);
        Voice.Said word = null;
        if (!who.isEmpty()) {
            Other one = who.get(dice.nextInt(who.size()));
            asked = one.seat;
            word = voice.says(one.unit, ASKED[part], now, false);
            say(out, one.seat, word);
        }
        answer = voice.says(null, ANSWER[part], word == null ? now : word.end() + BREATH, false);
        say(out, -1, answer);
    }

    private void had() {
        answer = null;
        voice.tells(ANSWER[part++]);
    }

    /** The player has read on: who was to fall in when their word was said does so much sooner. */
    public void sooner(long now, long ms) {
        for (Other o : others) if (o.greeted && !o.joined) o.joins = Math.max(now, o.joins - ms);
    }

    /** A fight begins: a question whose answer has not come is asked again at a quieter moment. */
    public void cut(long now) {
        if (answer != null && answer.at() <= now) had();
        answer = null;
    }

    /** Who asked last: somebody else does next. */
    private int asked = -1;

    private static void say(List<Act> out, int seat, Voice.Said s) {
        if (s != null) out.add(new Act(Do.SAY, seat, s));
    }

    /** The band's units were made new (a level, a night): each stays who they are. */
    public void band(List<Unit> party) {
        for (int i = 0; i < others.size(); i++) {
            Other o = others.get(i);
            if (o.seat >= party.size() || party.get(o.seat) == o.unit) continue;
            Other n = new Other(o.seat, party.get(o.seat), o.at, o.known);
            n.greeted = o.greeted;
            n.joined = o.joined;
            n.joins = o.joins;
            others.set(i, n);
        }
    }
}
