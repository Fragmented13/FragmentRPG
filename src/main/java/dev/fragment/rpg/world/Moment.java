package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;

import java.util.List;
import java.util.Map;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;

/**
 * The great moments (Dec 24): a victory, a defeat, a level gained, a new land. The world's corners go dark and a band of dark opens across the upper third; the
 * moment's own crest falls into it, and as it lands light bursts from behind it and stays, turning, while sparks rise beside it (after a defeat the stone in the
 * crest breaks, and ash comes down). A level's number is on the crest's die: the one the band had, and then the new one falls on it. A victory looked like a
 * line of text before that. Nothing of it stands over the band, which is in the middle and below, and all of it is gone in two seconds and a half.
 * A boss comes in with one too ({@link #boss}), in the enemies' colours: his head before a sun of iron, his name, what is told of him on a strip as wide as its words. It
 * stands at the picture's foot, because he is what is to be seen over it.
 *
 * <p>It belongs to the picture, and is drawn a little larger than the interface ({@link Zoom#MOMENT}): its places are on a screen of that zoom's own units.
 *
 * <p>The drawing says what the screen shows at an instant and nothing of how it got there, so a step that is missed costs nothing; the clock is a runner.
 * Reduced motion: the crest stands there, without the fall, the wheel and the sparks.
 */
final class Moment {
    private Moment() { }

    /**
     * @param crest what is written on it (kit6.py CRESTS)
     * @param veil  the colour of the dark behind it, or null for none
     * @param rays  the colour of the light that turns behind it, or null
     * @param motes what drifts beside it, or null
     * @param from  a level's number before, and after it: 0 for a moment that has none
     * @param line  a line under it, or null
     * @param top   where its crest hangs, and how large it is
     * @param told  what is told of a boss who comes in, in its colours, or null; foe: it is an enemy's
     */
    record Show(String crest, String veil, String rays, String motes, int from, int to, String line, int top, int w, int h, List<Lines.Run> told, boolean foe) {
        Show(String crest, String veil, String rays, String motes, int from, int to, String line, int top, int w, int h) {
            this(crest, veil, rays, motes, from, to, line, top, w, h, null, false);
        }

        boolean level() {
            return to > 0;
        }

        /** It is over badly: what is in its middle breaks. */
        boolean broken() {
            return "Ash".equals(motes);
        }

        /** The middle of its light: the stone in its middle. */
        int y() {
            return top + (int) Math.round(h * (foe ? 0.434 : 0.415));
        }
    }

    /** How long a step is, when the crest lands, how long its light bursts, when a level's number changes, and how long it goes, ms. */
    static final int STEP = 45, LANDS = 4 * STEP, BURST = 8, TURNS = LANDS + 8 * STEP, GOES = 4 * STEP;
    /** How long each stands. */
    static final long LONG = 2500, LEVEL = 2600, LAND = 3600;
    private static final double[] FALL = {1.55, 1.24, 1.0, 0.95, 1.02, 1.0}, POP = {1.7, 1.25, 0.94, 1.0};
    private static final int VEIL = 3, SHATTER = 6;
    private static final String[][] WHEELS = {{"Gold", "#RpgRaysGold"}, {"Plum", "#RpgRaysPlum"}, {"Pale", "#RpgRaysPale"}, {"Blood", "#RpgRaysBlood"}},
            MOTES = {{"Gold", "#RpgMotesGold"}, {"Ash", "#RpgMotesAsh"}, {"Ember", "#RpgMotesEmber"}};
    /** The strip under a boss's name: how much of it is there from step to step as his crest lands, how far its words keep from its ends, how far it lies over the crest's foot. */
    private static final double[] OPENS = {0.40, 0.86, 1.0};
    private static final int ENDS = 32, UNDER = 36;
    /** What is said in more than one word, and what its crest is called. */
    private static final Map<String, String> SAID = Map.of("Carried back", "CarriedBack", "The road ends here", "TheRoadEndsHere", "The road is yours", "RoadIsYours", "Carried home", "CarriedHome");

    // ---- which moment it is

    /** A word that has a crest (Victory, Defeat, a land's name), with a line under it; null for every other. */
    static Show of(Kit kit, String word, String line) {
        String key = SAID.getOrDefault(word, Kit.key(word)), c = "Crest_" + key;
        if (word == null || !kit.has(c)) return null;
        boolean won = key.equals("Victory") || key.equals("RoadIsYours"), land = key.startsWith("The") && !key.startsWith("TheRoad");
        Kit.Piece p = kit.get(c);
        return new Show(c, won ? "VeilGold" : land ? "VeilNight" : "VeilWine", won ? "Gold" : land ? "Pale" : null, won || land ? "Gold" : "Ash", 0, 0, line, kit.places.at("RpgCrest").top(), p.w(), p.h());
    }

    /** The band has reached a level: its crest is smaller, and hangs over the tablet that says what else there was. */
    static Show level(Kit kit, int to) {
        if (to < 2 || !kit.has("Crest_Level")) return null;
        Kit.Piece p = kit.get("Crest_Level");
        return new Show("Crest_Level", null, "Plum", "Gold", to - 1, to, null, 18, p.w(), p.h());
    }

    /** A boss comes in: his crest, and what is told of him (Title.lines), or null. Null where the kit has no crest for him. */
    static Show boss(Kit kit, String name, String said) {
        String c = "Crest_" + Kit.key(name);
        if (!kit.has(c)) return null;
        Kit.Piece p = kit.get(c);
        List<Lines.Run> told = said == null ? null : Title.lines(kit.places, said, Title.PX, Integer.MAX_VALUE, 1).getFirst();
        return new Show(c, "VeilFoe", "Blood", "Ember", 0, 0, null, kit.places.at("RpgMomentStrip").top() + UNDER - p.h(), p.w(), p.h(), told, true);
    }

    /** How wide the strip under his name is: as wide as its words. */
    static int strip(Kit kit, Show s) {
        return (int) Math.ceil(Lines.drawn(kit.places, s.told(), Title.PX)) + 2 * ENDS;
    }

    // ---- the drawing

    static void none(UICommandBuilder cmd) {
        BattleHud.show(cmd, "#RpgMoment", false);
    }

    /** Which step of it this is: it changes only while something moves. */
    static int step(long since, long ms) {
        if (since < 0) return 0;
        long left = ms - since;
        int last = (TURNS + BURST * STEP) / STEP + 1;
        return left <= 0 ? last + 1 + GOES / STEP : left < GOES ? last + 1 + (int) ((GOES - left) / STEP) : (int) Math.min(last, since / STEP);
    }

    /** The screen since ms after it began, of the ms it takes. */
    static void draw(UICommandBuilder cmd, Kit kit, Show s, long since, long ms, boolean calm) {
        long left = ms - since;
        boolean on = since >= 0 && left > 0;
        BattleHud.show(cmd, "#RpgMoment", on);
        if (!on) return;
        int k = (int) (since / STEP), out = left < GOES && !calm ? (int) ((GOES - left) / STEP) : -1, fell = k - LANDS / STEP;
        boolean stands = calm || fell >= 0 && out < 1;
        // the dark opens from its middle line, and closes on it
        BattleHud.show(cmd, "#RpgMomentVeil", s.veil() != null);
        if (s.veil() != null) BattleHud.tex(cmd, "#RpgMomentVeil", s.veil() + "_" + (calm ? VEIL - 1 : out >= 0 ? Math.max(0, VEIL - 1 - out) : Math.min(VEIL - 1, k)));
        // the crest falls out of the light to its place
        int mid = Zoom.wide(Zoom.MOMENT) / 2, cy = s.top() + s.h() / 2, y = s.y();
        double size = calm ? 1 : out >= 2 ? 0 : out >= 0 ? 1.06 : k < 2 ? 0 : FALL[Math.min(FALL.length - 1, k - 2)];
        BattleHud.show(cmd, "#RpgCrest", size > 0);
        if (size > 0) {
            int w = (int) Math.round(s.w() * size), h = (int) Math.round(s.h() * size);
            BattleHud.tex(cmd, "#RpgCrest", s.crest());
            BattleHud.place(cmd, "#RpgCrest", mid - w / 2, cy - h / 2, w, h);
        }
        // its light: a burst, and a wheel that stays
        Places.At wheel = kit.places.at("RpgRaysGold");
        for (String[] c : WHEELS) {
            boolean lit = c[0].equals(s.rays()) && stands && !calm;
            BattleHud.show(cmd, c[1], lit);
            if (lit) BattleHud.place(cmd, c[1], mid - wheel.w() / 2, y - wheel.h() / 2, wheel.w(), wheel.h());
        }
        for (String[] c : MOTES) BattleHud.show(cmd, c[1], c[0].equals(s.motes()) && stands && !calm);
        int turned = k - TURNS / STEP, burst = s.level() && turned >= 0 ? turned : fell;
        boolean blaze = !calm && !s.broken() && burst >= 0 && burst < BURST && out < 0;
        BattleHud.show(cmd, "#RpgMomentBlaze", blaze);
        if (blaze) {
            int side = (int) Math.round(kit.get("TwentyOurs_0").w() * (s.level() ? 1.15 : 1.7));
            BattleHud.tex(cmd, "#RpgMomentBlaze", (s.foe() ? "TwentyFoe_" : "TwentyOurs_") + burst);
            BattleHud.place(cmd, "#RpgMomentBlaze", mid - side / 2, y - side / 2, side, side);
        }
        boolean breaks = !calm && s.broken() && fell >= 0 && fell < SHATTER && out < 0;
        BattleHud.show(cmd, "#RpgMomentShard", breaks);
        if (breaks) {
            int side = (int) Math.round(kit.get("Shatter_0").w() * 1.9);
            BattleHud.tex(cmd, "#RpgMomentShard", "Shatter_" + fell);
            BattleHud.place(cmd, "#RpgMomentShard", mid - side / 2, y - side / 2, side, side);
        }
        // a level's number, on the stone: the one before, and the new one drops onto it
        String n = !s.level() ? "" : String.valueOf(calm || turned >= 0 ? s.to() : s.from());
        double pop = calm ? 1 : turned >= 0 ? POP[Math.min(POP.length - 1, turned)] : size;
        if (n.length() > 1) pop *= 0.8;
        for (int i = 0; i < 2; i++) {
            boolean there = i < n.length() && size > 0;
            BattleHud.show(cmd, "#RpgCrestD" + i, there);
            if (!there) continue;
            String piece = (calm || turned >= 0 ? "DieNoBest_" : "DieNoOurs_") + n.charAt(i);
            Kit.Piece p = kit.get(piece);
            int w = (int) Math.round(p.w() * pop), h = (int) Math.round(p.h() * pop);
            BattleHud.tex(cmd, "#RpgCrestD" + i, piece);
            BattleHud.place(cmd, "#RpgCrestD" + i, mid + (int) Math.round((i - n.length() / 2.0) * w * 0.9 + (n.length() == 1 ? -w * 0.05 : 0)), y - h / 2, w, h);
        }
        BattleHud.show(cmd, "#RpgMomentLine", s.line() != null && (calm || fell >= 2) && out < 0);
        if (s.line() != null) BattleHud.text(cmd, "#RpgMomentLine", s.line());
        // what is told of a boss: the strip opens from its middle as his crest lands, and then its words are there
        double open = s.told() == null || out >= 2 ? 0 : calm ? 1 : fell < 0 ? 0 : OPENS[Math.min(OPENS.length - 1, fell)];
        Places.At strip = kit.places.at("RpgMomentStrip"), say = kit.places.at("RpgMomentSay");
        BattleHud.show(cmd, "#RpgMomentStrip", open > 0);
        if (open > 0) {
            int w = (int) Math.round(strip(kit, s) * open + 2 * kit.get("SlabFoe").pad());
            BattleHud.place(cmd, "#RpgMomentStrip", mid - w / 2, strip.top(), w, strip.h());
        }
        boolean said = open > 0 && (calm || fell >= OPENS.length - 1);
        int wide = s.told() == null ? 0 : strip(kit, s) - 2 * ENDS;
        Lines.draw(cmd, "#RpgMomentSay", said ? s.told() : null, mid - (int) Math.round(wide / Lines.CLIENT / 2), say.top(), wide + ENDS, say.h());
    }

    // ---- the clock

    /** It plays from then on for ms. still: it is the newest there is; what comes after it takes it away. */
    static Runner play(Kit kit, Show s, long from, long ms, boolean calm, Consumer<UICommandBuilder> send, BooleanSupplier still) {
        return new Runner() {
            int done = -1;

            @Override
            public boolean run(long now) {
                UICommandBuilder cmd = new UICommandBuilder();
                if (!still.getAsBoolean() || now - from >= ms) {
                    none(cmd);
                    send.accept(cmd);
                    return false;
                }
                int k = step(now - from, ms);
                if (k == done) return true;
                done = k;
                draw(cmd, kit, s, now - from, ms, calm);
                send.accept(cmd);
                return true;
            }
        };
    }
}
