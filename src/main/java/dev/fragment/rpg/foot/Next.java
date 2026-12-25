package dev.fragment.rpg.foot;

import dev.fragment.rpg.rules.Journey;

import java.util.List;
import java.util.Locale;

/**
 * What waits now, read off the journey's step: at which clearing, what it is called, and the one line that says what to do,
 * 28 letters at the most (Angel walked past his first camp because no line said that the day was over; Dec 25: "theres to much
 * words"). It says what to do and nothing that he sees. A step that asks its question on the bar, or is fought, has none: nobody walks then.
 *
 * @param clearing where it waits; for a fork the clearing its ways leave from
 * @param what     its name on the mark: "The fire"
 * @param picture  the mark's picture (WayHud)
 * @param far      what to do now, on the way there
 * @param near     what to do once he is within close steps of it
 * @param hold     how many steps before it the band stops when it goes ahead
 * @param patient  he may take his time: there are things to do where he is
 */
public record Next(Kind kind, int clearing, String what, String picture, String far, String near, double close, double hold, boolean patient) {
    public enum Kind {
        /** Enemies in sight; enemies that lie in wait; somebody or something to walk up to; a fork. */
        FOES, QUIET, MEET, FORK,
        /** A place he has just come into; the same once he has touched something, when the way on is offered too. */
        INSIDE, OUT,
        /** The fire at dusk; the camp at night; the road out at dawn. */
        FIRE, CAMP, DAWN,
        /** Some of the band have something to learn and wait where they are for him to come to them (the picks on foot); or he walks on. */
        LEARN;

        /** What is all of a piece of ground, not one spot. */
        public boolean ground() {
            return this == INSIDE || this == CAMP;
        }

        /** Left by walking out along the road. */
        public boolean out() {
            return this == OUT || this == DAWN;
        }
    }

    /** The most letters the line has. */
    public static final int LETTERS = 28;

    /** How far round its middle a place, and a camp, still is that place: to the last chest in the beast's jaws, to the beds under the oak (rpg/sites). */
    public static final double PLACE = 32, CAMP = 21;
    /** So far from those who wait for him on the road he has walked on. */
    public static final double WALKED = 16;

    /** A name inside a sentence: "The Old Seam" is "the Old Seam". */
    static String in(String name) {
        for (String a : new String[]{"The ", "A ", "An "}) if (name.startsWith(a)) return a.toLowerCase(Locale.ROOT) + name.substring(a.length());
        return name;
    }

    private static Next of(Kind k, int clearing, String what, String picture, String far, String near, double close, double hold) {
        return new Next(k, clearing, what, picture, far, near, close, hold, false);
    }

    /** The line where it fits; else a shorter one that always does. */
    private static String fits(String line, String shorter) {
        return line.length() <= LETTERS ? line : shorter;
    }

    /** The same where nothing is raised over the camp that has a name. */
    public static Next of(Journey j, int clearings, boolean atFire) {
        return of(j, clearings, atFire, "fire");
    }

    /**
     * What the journey waits for now, in a land of so many clearings; atFire: he has come to tonight's fire; mark: what is raised
     * over the camp to be seen from afar ("lantern", "tower"), and that is what he is sent to. Null where nobody walks.
     */
    public static Next of(Journey j, int clearings, boolean atFire, String mark) {
        int i = j.where().passed() % Stops.LAND;
        return switch (j.step()) {
            case WALK -> ahead(j.ahead(), Stops.stop(i, clearings));
            case FORK -> of(Kind.FORK, Stops.before(i, clearings), "The fork", "fork", SPLITS, PICK, 9, 2);
            case PLACE -> inside(j.place(), Stops.stop(i, clearings));
            case NIGHT -> night(j.night(), Stops.night(i, clearings), atFire, mark);
            default -> null;
        };
    }

    /** Every picture a place of the road has, on its mark, on the map and at a fork (design/render/map6.py builds them). */
    public static final List<String> PICTURES = List.of("fight", "elite", "mini", "boss", "quiet", "fork", "camp", "seam", "ruin", "stones", "fox", "place", "event", "trader", "shrine", "night", "road", "band", "gate", "unknown");

    /** The picture that stands for a stop: by its kind, and a place by which place it is. */
    public static String picture(Journey.Kind k, String id) {
        return k != Journey.Kind.PLACE ? k.word : id != null && PICTURES.contains(id) ? id : "place";
    }

    private static final String SPLITS = "Walk on: the road splits.", PICK = "Pick a way: walk into it.";

    private static Next ahead(Journey.Ahead a, int c) {
        if (a.hidden()) return of(Kind.QUIET, c, "The road", "quiet", "Too quiet. Be ready.", "Too quiet. Be ready.", 20, 12);
        switch (a.kind()) {
            case BOSS -> {
                return new Next(Kind.FOES, c, a.name(), picture(a.kind(), null), "Go and fight the boss.", "Go and fight it.", 26, 15, false);
            }
            case MINI -> {
                return new Next(Kind.FOES, c, a.name(), picture(a.kind(), null), "Walk on: something big.", "Go and fight it.", 26, 15, false);
            }
            case FIGHT, ELITE -> {
                String how = a.unseen() ? "Walk up and strike first." : List.of("asleep", "eating", "sharpening").contains(a.doing() == null ? "" : a.doing()) ? "Creep up and strike first." : "Come at them from behind.";
                return new Next(Kind.FOES, c, a.name(), picture(a.kind(), null), "Walk on: enemies ahead.", how, 26, 17, false);
            }
            case PLACE -> {
                String look = switch (a.id() == null ? "" : a.id()) {
                    case "camp" -> "a sleeping camp.";
                    case "seam" -> "an old mine.";
                    case "ruin" -> "a broken tower.";
                    case "stones" -> "humming stones.";
                    case "fox" -> "a small light.";
                    default -> "something is there.";
                };
                return of(Kind.MEET, c, a.name(), picture(a.kind(), a.id()), "Walk on: " + look, "Go in.", 16, 5);
            }
            case EVENT -> {
                return of(Kind.MEET, c, a.name(), "event", fits("Walk on: " + in(a.look()) + ".", "Walk on: somebody waits."), "Go closer.", 16, 5);
            }
            case TRADER -> {
                return of(Kind.MEET, c, "The trader", "trader", "Walk on: a trader.", "Go and buy something.", 16, 5);
            }
            case SHRINE -> {
                return of(Kind.MEET, c, "The shrine", "shrine", "Walk on: a shrine.", "Go to the candles.", 16, 5);
            }
            default -> {
                return of(Kind.FORK, Math.max(0, c - 1), "The fork", "fork", SPLITS, PICK, 9, 2);
            }
        }
    }

    private static Next inside(Journey.Place p, int c) {
        boolean touched = p.meter() > 0, left = false;
        for (Journey.Thing t : p.things()) {
            touched |= t.open() || t.have() > 0;
            left |= t.may() && !t.open();
        }
        String now;
        if (p.choosesWay()) now = "Pick a way up.";
        else if (!left) now = "Done here. Walk on.";
        else if (touched) now = p.ask();
        else now = switch (p.id()) {
            case "camp" -> "Open chests, but creep.";
            case "seam" -> "Dig: you have " + p.swings() + " swings.";
            case "ruin" -> "Climb, and take what is up.";
            case "stones" -> "Step on the round plate.";
            case "fox" -> "Follow the light.";
            default -> "Look round.";
        };
        if (!touched && left || p.choosesWay()) return new Next(Kind.INSIDE, c, p.name(), picture(Journey.Kind.PLACE, p.id()), "Go back, or walk on.", now, PLACE, 0, true);
        return new Next(Kind.OUT, c, "The road on", "road", now, now, 6, 1, left);
    }

    private static Next night(Journey.Night n, int c, boolean atFire, String mark) {
        if (n.free().isEmpty()) return of(Kind.DAWN, c, "The road out", "road", "All set. Take the road out.", "All set. Take the road out.", 6, 1);
        if (!atFire) return dusk(c, mark);
        return new Next(Kind.CAMP, c, "The fire", "night", "Go back to the fire.", n.free().size() == 1 ? "One hero is still free." : "Give each hero a task.", CAMP, 0, true);
    }

    private static Next dusk(int c, String mark) {
        return of(Kind.FIRE, c, "The fire", "night", "Night. Go to the " + mark + ".", "Night. Go to the fire.", 9, 0);
    }

    /**
     * The picks of a band on foot (look.json walk.picks): whoever has something to learn waits for him, and he walks up to them. who: their names, his own hero not among
     * them (none: only he has); night: they wait at tonight's fire, and that is what he is sent to first.
     */
    public static Next learn(int clearing, List<String> who, boolean night, boolean atFire, String mark) {
        if (night && !atFire) return dusk(clearing, mark);
        String now = switch (who.size()) {
            case 0 -> "You learned something.";
            case 1 -> fits(who.getFirst() + " learned something.", "Talk to " + who.getFirst() + ".");
            case 2 -> fits("Talk to " + who.get(0) + " and " + who.get(1) + ".", "Talk to your band.");
            default -> "Talk to your band.";
        };
        return new Next(Kind.LEARN, clearing, "The band", "band", night ? "Go back to the fire." : "Go back, or walk on.", now, night ? CAMP : WALKED, 0, true);
    }

    /** What the band says when he has come no nearer for a while: where it is from where he looks. side: below 0 to his left, above 0 to his right; behind: at his back. */
    String call(int side, boolean behind) {
        if (kind == Kind.LEARN) return "One of us learned something.";
        if (kind == Kind.CAMP) return near.startsWith("One") ? "One of us is still free." : "So, who does what tonight?";      // somebody says it, no sign
        return patient ? near : behind ? "Turn round! It's behind you." : side == 0 ? "Come on! It's right ahead." : "It's to your " + (side < 0 ? "left." : "right.");
    }

    /** Why the road is shut beyond it, or behind it. */
    String shut(boolean beyond) {
        if (!beyond) return kind.ground() || kind.out() || kind == Kind.LEARN ? "Nothing there. Turn round." : "Wrong way. Turn round.";
        if (kind == Kind.FIRE) return "Too dark. Go to the fire.";
        if (kind == Kind.CAMP) return "Not yet: some are free.";
        return "Not yet. Turn round.";
    }
}
