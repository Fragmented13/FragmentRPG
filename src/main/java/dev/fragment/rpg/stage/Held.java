package dev.fragment.rpg.stage;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/**
 * What a scene (rpg/moments.json) has taken of the player's own, and by when it must be back: the sky, the camera, time, the
 * fight's panels, the title on the screen, the ground it broke, the boss that waits behind its seat to walk in. A scene gives
 * everything back by its own last beats. This is for when it does not: a cue that failed, a runner that never came to its
 * end, a player who leaves in the middle, a plugin that stops. The world side tells it every cue it plays ({@link #cue}) and
 * the hour at which the scene in play is over ({@link #window}); each tick it is asked what is overdue ({@link #due}), and
 * whoever ends a fight asks for all of it ({@link #all}). Told and asked in ms of any one clock; it knows no game, so every
 * way a scene can go wrong is tried in a test.
 */
public final class Held {
    /**
     * SKY: the player's hour is a scene's. CAMERA: it stands where a scene put it. TIME: it runs slowly. TITLE: a boss's name is
     * on the screen, where the turn rail belongs. PANELS: the fight's panels are away. GROUND: what a scene laid lies there and
     * is to go with it. BODY: the boss stands behind its seat, for its scene to bring it.
     */
    public enum Thing { SKY, CAMERA, TIME, TITLE, PANELS, GROUND, BODY }

    /** Nothing is held for longer than this, whatever became of the scene that took it, ms: longer than any scene is. */
    public static final int LONGEST = 8000;
    /** How long after a scene's end its own last cues may still come, ms: two ticks. */
    public static final int GRACE = 66;
    /** How long the game's title takes to come and to go, ms (SceneCue shows it so). */
    public static final int TITLE_IN = 250, TITLE_OUT = 350;

    private static final long NEVER = Long.MAX_VALUE;

    /** Since when each is held, and by when it is due back. */
    private final Map<Thing, Long> since = new EnumMap<>(Thing.class), until = new EnumMap<>(Thing.class);
    private long ends = NEVER;

    /**
     * A scene plays, and by the clock it is over then: known from its beat, whatever becomes of its cues. What waits for a
     * scene to come (a boss behind its seat) is due with it; what the scene before left out stays due when that one ended.
     */
    public void window(long ends) {
        this.ends = ends;
        for (Thing t : since.keySet()) until.merge(t, ends, (was, now) -> was == NEVER ? now : was);
    }

    /** Taken at a moment, by the scene that plays or for one that is to come. */
    public void take(Thing t, long now) {
        take(t, now, NEVER);
    }

    /** Taken for so long: due by then even if the scene goes on. */
    private void take(Thing t, long now, long until) {
        since.put(t, now);
        this.until.put(t, Math.min(until, ends));
    }

    /** It is the player's again. */
    public void back(Thing t) {
        since.remove(t);
        until.remove(t);
    }

    public boolean has(Thing t) {
        return since.containsKey(t);
    }

    public boolean none() {
        return since.isEmpty();
    }

    /** What a cue takes or gives back, as it is played. */
    public void cue(Cue c, long now) {
        if (c.kind == Cue.Kind.CAMERA && !c.what.equals("jolt")) back(Thing.CAMERA);          // the fight has a shot of its own again
        if (!c.scene) return;
        switch (c.kind) {
            case SCENE -> {
                switch (c.what) {
                    case "light" -> take(Thing.SKY, now);
                    case "light-back" -> {          // on its way back: the runner says when it is there
                        if (has(Thing.SKY)) take(Thing.SKY, now, now + c.lasts);
                    }
                    case "shot", "creep", "orbit", "arc" -> take(Thing.CAMERA, now);          // (arc: the shot that is to come)
                    case "overview" -> back(Thing.CAMERA);
                    case "slow" -> take(Thing.TIME, now, now + c.lasts);
                    case "title" -> take(Thing.TITLE, now, now + c.lasts + TITLE_OUT);
                    case "panels" -> {
                        if (c.to > 0) back(Thing.PANELS);
                        else take(Thing.PANELS, now);
                    }
                    case "step" -> {
                        if (c.text != null) take(Thing.GROUND, now);
                    }
                    case "lift" -> back(Thing.GROUND);
                    default -> { }
                }
            }
            case GROUND -> {
                if (c.what.equals("lay") && !Moments.kept(c.asset)) take(Thing.GROUND, now);
            }
            case MOVE -> {
                if (c.what.equals("comes")) take(Thing.BODY, now, now + c.lasts);
            }
            default -> { }
        }
    }

    /** A cue that failed as it was played: what it would have taken may be out, what it would have given back is not. */
    public void failed(Cue c, long now) {
        List<Thing> had = new ArrayList<>(since.keySet());
        cue(c, now);
        for (Thing t : had) if (!has(t)) take(t, now);
    }

    /** What must be given back by now and was not. It counts as given back from this call on: the caller gives it. */
    public List<Thing> due(long now) {
        List<Thing> out = new ArrayList<>();
        for (Map.Entry<Thing, Long> e : since.entrySet()) {
            long by = Math.min(until.get(e.getKey()), e.getValue() + LONGEST);
            if (now - GRACE >= by) out.add(e.getKey());
        }
        out.forEach(this::back);
        if (now - GRACE >= ends) ends = NEVER;          // that scene is over
        return out;
    }

    /** Everything that is out, for a scene cut short or a player who goes: the same, it is the caller's to give. */
    public List<Thing> all() {
        List<Thing> out = new ArrayList<>(since.keySet());
        since.clear();
        until.clear();
        ends = NEVER;
        return out;
    }
}
