package dev.fragment.rpg.foot;

import dev.fragment.rpg.rules.Journey;

import java.util.List;
import java.util.Locale;

/**
 * What waits now, read off the journey's step: at which clearing, what it is called, and the one line that says what to do,
 * eight words at the most (Angel walked past his first camp because no line said that the day was over). A step that asks its
 * question on the bar, or is fought, has none: nobody walks then.
 *
 * @param clearing where it waits; for a fork the clearing its ways leave from
 * @param what     its name on the mark: "The fire"
 * @param is       its name at the head of a sentence: "The fire is"
 * @param picture  the mark's picture (WayHud)
 * @param far      what to do now, on the way there
 * @param near     what to do once he is within close steps of it
 * @param hold     how many steps before it the band stops when it goes ahead
 * @param patient  he may take his time: there are things to do where he is
 */
public record Next(Kind kind, int clearing, String what, String is, String picture, String far, String near, double close, double hold, boolean patient) {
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

    /** The most words the line has: a line longer than this is not read. And the most letters (Angel, Dec 25: "theres to much words"). */
    public static final int WORDS = 8, LETTERS = 28;

    /** How far round its middle a place, and a camp, still is that place: to the last chest in the beast's jaws, to the beds under the oak (rpg/sites). */
    public static final double PLACE = 32, CAMP = 21;
    /** So far from those who wait for him on the road he has walked on. */
    public static final double WALKED = 16;

    static int words(String s) {
        return s == null || s.isBlank() ? 0 : s.trim().split("\\s+").length;
    }

    /** A name inside a sentence: "The Old Seam" is "the Old Seam". */
    static String in(String name) {
        for (String a : new String[]{"The ", "A ", "An "}) if (name.startsWith(a)) return a.toLowerCase(Locale.ROOT) + name.substring(a.length());
        return name;
    }

    private static Next of(Kind k, int clearing, String what, String picture, String far, String near, double close, double hold) {
        // a long name at the head of a sentence would push it over eight words: then it is "it"
        return new Next(k, clearing, what, words(what) > 3 ? "It is" : is(what), picture, far, near, close, hold, false);
    }

    /** A name at the head of a sentence: "The fire is", "The Singing Stones are". */
    static String is(String name) {
        return name + (name.endsWith("s") ? " are" : " is");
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
            case FORK -> of(Kind.FORK, Stops.before(i, clearings), "The fork", "fork", "Walk on: the road splits ahead.", "Walk into the way you choose.", 9, 2);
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

    private static Next ahead(Journey.Ahead a, int c) {
        if (a.hidden()) return of(Kind.QUIET, c, "The road", "quiet", "Walk on. The road is too quiet.", "Walk on. The road is too quiet.", 20, 12);
        switch (a.kind()) {
            case BOSS -> {
                return new Next(Kind.FOES, c, a.name(), "They are", picture(a.kind(), null), "The last dawn. Go and fight it.", "It has seen you. Go and fight.", 26, 15, false);
            }
            case MINI -> {
                return new Next(Kind.FOES, c, a.name(), "They are", picture(a.kind(), null), "Walk on: something big waits ahead.", "It has seen you. Go and fight.", 26, 15, false);
            }
            case FIGHT, ELITE -> {
                String how = a.unseen() ? "They know nothing. Walk up and strike." : switch (a.doing() == null ? "" : a.doing()) {
                    case "asleep" -> "They sleep. Creep up and strike first.";
                    case "eating" -> "They eat. Creep up and strike first.";
                    case "sharpening" -> "They sharpen blades. Creep up, strike first.";
                    default -> "One is on watch. Come from behind.";
                };
                return new Next(Kind.FOES, c, a.name(), "They are", picture(a.kind(), null), "Walk on: something moves ahead.", how, 26, 17, false);
            }
            case PLACE -> {
                String look = switch (a.id() == null ? "" : a.id()) {
                    case "camp" -> "somebody snores ahead.";
                    case "seam" -> "an old mine lies ahead.";
                    case "ruin" -> "a broken tower stands ahead.";
                    case "stones" -> "five tall stones hum ahead.";
                    case "fox" -> "a small light looks back ahead.";
                    default -> "something stands ahead.";
                };
                return of(Kind.MEET, c, a.name(), picture(a.kind(), a.id()), "Walk on: " + look, "Go in and look round.", 16, 5);
            }
            case EVENT -> {
                String far = "Walk on: " + in(a.look()) + " ahead.";
                return of(Kind.MEET, c, a.name(), "event", words(far) <= WORDS ? far : "Walk on: somebody waits ahead.", "Go closer.", 16, 5);
            }
            case TRADER -> {
                return of(Kind.MEET, c, "The trader", "trader", "Walk on: a trader's cart stands ahead.", "Go and see what they sell.", 16, 5);
            }
            case SHRINE -> {
                return of(Kind.MEET, c, "The shrine", "shrine", "Walk on: candles burn ahead.", "Go to the candles.", 16, 5);
            }
            default -> {
                return of(Kind.FORK, Math.max(0, c - 1), "The fork", "fork", "Walk on: the road splits ahead.", "Walk into the way you choose.", 9, 2);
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
        if (p.choosesWay()) now = "Two ways up: short, or long and safe.";
        else if (!left) now = "Nothing is left here. Walk on.";
        else if (touched) {
            String ask = p.ask().contains(" or ") ? p.ask() : p.ask() + " Or walk on.";
            now = words(ask) <= WORDS ? ask : "Take more, or walk on.";
        }
        else now = switch (p.id()) {
            case "camp" -> "Three chests among sleepers. Creep, never run.";
            case "seam" -> "Three seams, five swings. Choose where to dig.";
            case "ruin" -> "Climb, and take what lies up there.";
            case "stones" -> "Stand on the round plate: they will sing.";
            case "fox" -> "Follow the light, wherever it runs.";
            default -> "Look round. Then walk on.";
        };
        if (!touched && left || p.choosesWay()) return new Next(Kind.INSIDE, c, p.name(), is(p.name()), picture(Journey.Kind.PLACE, p.id()), "Go back, or walk on.", now, PLACE, 0, true);
        return new Next(Kind.OUT, c, "The road on", "The road is", "road", now, now, 6, 1, left);
    }

    private static Next night(Journey.Night n, int c, boolean atFire, String mark) {
        if (n.free().isEmpty()) return of(Kind.DAWN, c, "The road out", "road", "All have chosen. Take the road out.", "All have chosen. Take the road out.", 6, 1);
        if (!atFire) return dusk(c, mark);
        return new Next(Kind.CAMP, c, "The fire", "The fire is", "night", "Go back to the fire.", n.free().size() == 1 ? "One hero is still free tonight." : "Choose what each hero does tonight.", CAMP, 0, true);
    }

    private static Next dusk(int c, String mark) {
        return of(Kind.FIRE, c, "The fire", "night", "Night falls. Go to the " + mark + ".", "Night falls. Go to the fire.", 9, 0);
    }

    /**
     * The picks of a band on foot (look.json walk.picks): whoever has something to learn waits for him, and he walks up to them. who: their names, his own hero not among
     * them (none: only he has); her: how the last one left is spoken of ("her"), or null; night: they wait at tonight's fire, and that is what he is sent to first.
     */
    public static Next learn(int clearing, List<String> who, String her, boolean night, boolean atFire, String mark) {
        if (night && !atFire) return dusk(clearing, mark);
        String all = "Your band has something to show you.", now = switch (who.size()) {
            case 0 -> "You have learned something new.";
            case 1 -> who.getFirst() + " has learned something. " + (her == null ? "Go and see." : "Talk to " + her + ".");
            case 2 -> who.get(0) + " and " + who.get(1) + " have something to show you.";
            default -> all;
        };
        return new Next(Kind.LEARN, clearing, "The band", "The band is", "band", night ? "Go back to the fire." : "Go back to them, or walk on.", words(now) > WORDS ? all : now,
                night ? CAMP : WALKED, 0, true);
    }

    /** What the band says when he has come no nearer for a while: where it is from where he looks. side: below 0 to his left, above 0 to his right; behind: at his back. */
    String call(int side, boolean behind) {
        if (kind == Kind.LEARN) return "One of us has something to show you.";
        if (kind == Kind.CAMP) return near.startsWith("One") ? "One of us is still free tonight." : "So, who does what tonight?";      // somebody says it, no sign
        String s = patient ? null : behind ? "Turn round! " + is + " behind you." : side == 0 ? "Come on! " + is + " right ahead." : is + " to your " + (side < 0 ? "left." : "right.");
        return s == null || words(s) > WORDS ? near : s;
    }

    /** Why the road is shut beyond it, or behind it. */
    String shut(boolean beyond) {
        if (!beyond) return kind.ground() || kind.out() || kind == Kind.LEARN ? "That way is done. Turn round." : "Wrong way. " + is + " behind you.";
        if (kind == Kind.FIRE) return "Too dark! The fire is behind you.";
        if (kind == Kind.CAMP) return "Not yet! Some are still free tonight.";
        return "Not yet! " + is + " behind you.";
    }
}
