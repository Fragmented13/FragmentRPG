package dev.fragment.rpg.world;

/**
 * How large the interface is drawn (Angel, Dec 25: "the ui is too big maybe like 30% smaller"). There are two kinds of units, and the doors of this class are the only places
 * where one becomes the other:
 * <ul>
 * <li><b>ours</b>: what the whole of the Java lays the interface in, and what rpg/hud.json, way.json, speech.json and kit.json are written in. The screen is {@link #WIDE} by
 *     {@link #HIGH} of them: what is drawn smaller has more room round it, and nothing in the code knows of it.</li>
 * <li><b>the client's</b>: what an anchor is sent in: the window's height over 1080.</li>
 * </ul>
 * The number itself stands in tools/zoom.py, which the markup's generators write into rpg/hud.json. Some roots have one of their own (a blow's number over a body, a great
 * moment, an enemy's card, the map): what lies in them is laid on a screen of their own size, 1920 by 1080 over that number ({@link #wide}, {@link #high}). Whoever sends an
 * anchor sends it through {@link BattleHud#place}, {@link BattleHud#barAt}, {@link SpeechHud#at} or {@link Sent}; a click is read on {@link Sight#W} by {@link Sight#H}.
 */
final class Zoom {
    private Zoom() { }

    private static final Places PLACES = Places.load();

    /** The client's screen on a window of 16 to 9, in its own units. */
    static final int SCREEN_W = 1920, SCREEN_H = 1080;
    /** One of ours in the client's units; and the smallest letter there is, in the client's. */
    static final double ALL = PLACES.zoom();
    static final int LEAST = PLACES.least();
    /** The screen in ours. */
    static final int WIDE = wide(ALL), HIGH = high(ALL);
    /** The zooms of those that have their own. */
    static final double POPS = PLACES.zoom("RpgPops"), MOMENT = PLACES.zoom("RpgMoment"), TITLE = PLACES.zoom("RpgTitle"), MAP = WayHud.zoomOf("map");
    /** One unit of the client's, in ours: a hair line. */
    static final double HAIR = 1 / ALL;

    /** The zoom of an element by its id, with or without its #: its root's. What is in no file of the fight's (the road, a caption) has the zoom of everything. */
    static double of(String id) {
        return PLACES.zoom(id.startsWith("#") ? id.substring(1) : id);
    }

    /** How wide and how high the screen is for what is drawn at this zoom. */
    static int wide(double zoom) {
        return (int) Math.round(SCREEN_W / zoom);
    }

    static int high(double zoom) {
        return (int) Math.round(SCREEN_H / zoom);
    }

    /** A place or a size on its way out: whole units of the client's (tools/zoom.py out rounds the same way). */
    static int out(double units, double zoom) {
        return (int) Math.floor(units * zoom + 0.5);
    }

    /** Whole units of ours that come out as so many of the client's. */
    static int units(int client) {
        return (int) Math.round(client / ALL);
    }

    /** The size a letter of px is set at in the client's units: never smaller than the least. */
    static int type(double px, double zoom) {
        return Math.max(LEAST, out(px, zoom));
    }

    /** ... and what that is in ours: what a line is measured by. */
    static double real(double px, double zoom) {
        return type(px, zoom) / zoom;
    }

    static double real(double px) {
        return real(px, ALL);
    }
}
