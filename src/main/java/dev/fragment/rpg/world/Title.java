package dev.fragment.rpg.world;

import com.hypixel.hytale.protocol.packets.interface_.EventTitleStyle;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.util.EventTitleUtil;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Held;
import dev.fragment.rpg.stage.Moments;

import java.util.ArrayList;
import java.util.List;

/**
 * What a scene tells of an enemy (rpg/moments.json, "title"), which is how the game teaches: what it does, and what to do about it. An ordinary enemy he meets for the first
 * time has a card: its head in a ring before the red pennant that stands for it in the turn rail, its name, a line for what it does and one, partly gold, for what to do. A
 * boss comes in with a crest as great as a victory's ({@link Moment#boss}); the lines of its other moments (it changes, it kneels, it is free) stand on the smaller card. All of
 * it stands at the picture's foot, where the skill bar is in a fight, and whom it is about is seen over it. Until Dec 24 all this was the game's own event title: a strip
 * shorter than its sentence, gold letters on snow, the name too small to read. That is the way out where look.json's kit.titles is off or the kit has no face for somebody.
 *
 * <p>As with every moment, the drawing says what the screen shows at an instant and nothing of how it got there. Reduced motion: it is simply there, and gone.
 */
final class Title {
    private Title() { }

    /** A card: its picture in the kit, its name (cut in ivory if the kit has it), its lines, how wide its plate is. */
    record Card(String face, String name, String named, List<List<Lines.Run>> lines, int wide) { }

    /** How large its sentence is set (tools/hud_ui.py TOLD_PX), its colour, and the colour of what to do. */
    static final int PX = 36;
    static final String SAYS = BattleHud.BRIGHT, DO = "#ffce60";
    /** The plate (design/render/foe6.py): how long each of its two pictures is without its room, that room, and how far from its far end the words end. */
    private static final int END = 560, PAD = 8, FAR = 50, LONGEST = 1120;
    /** No plate is shorter than this: the left picture would be seen through the notch cut into the right one's end. */
    static final int SHORTEST = END + 36;
    /** Where the middle of a medal's ring lies in its picture. */
    private static final int[] RING = {112, 143};

    /** A step, ms; how it comes up from the picture's foot and goes down there again, units; its medal's leap; in which step its name and its two lines are there. */
    static final int STEP = Moment.STEP, GOES = 3 * STEP;
    private static final int[] COMES = {214, 92, 20, -10, -3}, LEAVES = {14, 78, 214}, THERE = {3, 4, 9};
    private static final double[] LEAPS = {0, 0, 0.72, 1.24, 0.95, 1.03};
    private static final int LAST = 10;
    /** How long it stands after its beat's own time is up: until just before stage.Held asks for it. */
    static final int AFTER = Held.TITLE_OUT - 100;

    // ---- what stands on it

    /** The card of an enemy with this name that says this; null where the kit has no face for it. */
    static Card of(Kit kit, String name, String said) {
        String key = Kit.key(name), face = "Foe_" + key, cut = "Name_" + key;
        if (!kit.has(face)) return null;
        int room = LONGEST - in(kit) - FAR;
        List<List<Lines.Run>> lines = said == null ? List.of() : lines(kit.places, said, PX, room, 2);
        double words = kit.has(cut) ? kit.get(cut).w() - 8 : kit.places.width(name, 36) * Lines.CLIENT;
        for (List<Lines.Run> l : lines) words = Math.max(words, Lines.drawn(kit.places, l, PX));
        return new Card(face, name, kit.has(cut) ? cut : null, lines, Math.clamp((int) Math.ceil(words) + in(kit) + FAR, SHORTEST, LONGEST));
    }

    /** How far into its plate its words begin. */
    private static int in(Kit kit) {
        return kit.places.at("RpgTitleS0").left() - kit.places.at("RpgTitleLeft").left() - PAD;
    }

    private record Word(String text, boolean gold, boolean ends) { }

    private static List<Word> words(String said) {
        List<Word> out = new ArrayList<>();
        boolean gold = false;
        for (String w : said.trim().split("\\s+")) {
            if (w.startsWith("*")) {
                gold = true;
                w = w.substring(1);
            }
            boolean over = w.endsWith("*");
            if (over) w = w.substring(0, w.length() - 1);
            out.add(new Word(w, gold, w.endsWith(".") || w.endsWith("!") || w.endsWith("?")));
            if (over) gold = false;
        }
        return out;
    }

    /** What is told in at most so many lines: a sentence has a line of its own; a line that would not fit is parted where its two halves are most alike. What stands between two stars is gold. */
    static List<List<Lines.Run>> lines(Places p, String said, int px, int room, int most) {
        List<List<Word>> by = new ArrayList<>();
        List<Word> line = new ArrayList<>();
        for (Word w : words(said)) {
            line.add(w);
            if (!w.ends() || by.size() >= most - 1) continue;
            by.add(line);
            line = new ArrayList<>();
        }
        if (!line.isEmpty()) by.add(line);
        if (by.size() < most && Lines.drawn(p, runs(by.getLast()), px) > room) {
            List<Word> all = by.removeLast();
            int at = 1;
            double best = Double.MAX_VALUE;
            for (int i = 1; i < all.size(); i++) {
                double widest = Math.max(Lines.drawn(p, runs(all.subList(0, i)), px), Lines.drawn(p, runs(all.subList(i, all.size())), px));
                if (widest >= best) continue;
                best = widest;
                at = i;
            }
            by.add(all.subList(0, at));
            by.add(all.subList(at, all.size()));
        }
        return by.stream().map(Title::runs).toList();
    }

    private static List<Lines.Run> runs(List<Word> words) {
        List<Lines.Run> out = new ArrayList<>();
        for (Word w : words) {
            String hex = w.gold() ? DO : SAYS;
            Lines.Run last = out.isEmpty() ? null : out.getLast();
            if (last != null && last.hex().equals(hex)) out.set(out.size() - 1, new Lines.Run(last.text() + " " + w.text(), hex));
            else out.add(new Lines.Run(w.text(), hex));
        }
        return out;
    }

    // ---- the drawing

    static void none(UICommandBuilder cmd) {
        BattleHud.show(cmd, "#RpgTitle", false);
    }

    /** Which step of it this is: it changes only while something moves. */
    static int step(long since, long ms) {
        long left = ms - since;
        return since < 0 ? 0 : left <= 0 ? LAST + 1 + GOES / STEP : left < GOES ? LAST + 1 + (int) ((GOES - left) / STEP) : (int) Math.min(LAST, since / STEP);
    }

    /** The card since ms after it began, of the ms it takes. */
    static void draw(UICommandBuilder cmd, Kit kit, Card c, long since, long ms, boolean calm) {
        long left = ms - since;
        boolean on = since >= 0 && left > 0;
        BattleHud.show(cmd, "#RpgTitle", on);
        if (!on) return;
        int k = calm ? LAST : (int) Math.min(LAST, since / STEP), out = left < GOES && !calm ? (int) ((GOES - left) / STEP) : -1;
        Places at = kit.places;
        Places.At all = at.at("RpgTitleAll"), plate = at.at("RpgTitleLeft"), medal = at.at("RpgTitleFace"), shade = at.at("RpgTitleShade");
        BattleHud.place(cmd, "#RpgTitleAll", 0, out >= 0 ? LEAVES[Math.min(LEAVES.length - 1, out)] : k < COMES.length ? COMES[k] : 0, all.w(), all.h());
        // the plate, as long as its words, and with its medal in the middle of the picture
        int over = plate.left() + PAD - medal.left(), x = (all.w() - c.wide() - over) / 2 + over, by = x - plate.left() - PAD;
        BattleHud.place(cmd, "#RpgTitleShade", shade.left() + by, shade.top(), c.wide() + 2 * (plate.left() + PAD - shade.left()), shade.h());
        BattleHud.place(cmd, "#RpgTitleLeft", x - PAD, plate.top(), plate.w(), plate.h());
        BattleHud.place(cmd, "#RpgTitleRight", x + c.wide() - END, plate.top(), plate.w(), plate.h());
        // its head, which leaps out of the ring as the plate has come to its place
        double size = k < LEAPS.length ? LEAPS[k] : 1;
        Kit.Piece face = kit.get(c.face());
        int mx = medal.left() + RING[0] + by, my = medal.top() + RING[1];
        BattleHud.show(cmd, "#RpgTitleFace", size > 0);
        if (size > 0) {
            BattleHud.tex(cmd, "#RpgTitleFace", c.face());
            BattleHud.place(cmd, "#RpgTitleFace", mx - (int) Math.round(RING[0] * size), my - (int) Math.round(RING[1] * size), (int) Math.round(face.w() * size), (int) Math.round(face.h() * size));
        }
        // its name; what it does; a moment later what to do about it
        int one = c.lines().size() < 2 ? 12 : 0;
        Places.At name = at.at("RpgTitleName"), line = at.at("RpgTitleS0"), next = at.at("RpgTitleS1");
        boolean named = k >= THERE[0];
        BattleHud.show(cmd, "#RpgTitleName", named && c.named() != null);
        BattleHud.show(cmd, "#RpgTitleNamed", named && c.named() == null);
        if (c.named() != null) {
            Kit.Piece p = kit.get(c.named());
            BattleHud.tex(cmd, "#RpgTitleName", c.named());
            BattleHud.place(cmd, "#RpgTitleName", name.left() + by - 8, name.top() + one, p.w(), p.h());
        } else {
            Places.At l = at.at("RpgTitleNamed");
            BattleHud.text(cmd, "#RpgTitleNamed", c.name());
            BattleHud.place(cmd, "#RpgTitleNamed", l.left() + by, l.top() + one, l.w(), l.h());
        }
        for (int i = 0; i < 2; i++) {
            List<Lines.Run> l = i < c.lines().size() && k >= THERE[i + 1] ? c.lines().get(i) : null;
            Lines.draw(cmd, "#RpgTitleS" + i, l, line.left() + by, line.top() + one + i * (next.top() - line.top()), c.wide() - in(kit) - FAR + 30, line.h());
        }
    }

    // ---- the clock

    /** What a title cue asks for, on this fight's screen. */
    static void show(Battle b, BattleUnit u, Cue c, long now) {
        if (u == null) return;
        String said = c.text == null || c.text.isBlank() ? null : c.text;
        boolean ours = b.look.titles() && b.hud != null;
        Moment.Show crest = ours && c.from > 0 ? Moment.boss(b.kit, u.unit.def.name, said) : null;
        Card card = ours && crest == null ? of(b.kit, u.unit.def.name, said) : null;
        long ms = c.lasts + AFTER, mine = now + ms;
        b.titled = mine;
        if (crest != null) b.runners.add(Moment.play(b.kit, crest, now, ms, b.options.reduced, b.hud::send, () -> b.titled == mine));
        else if (card != null) b.runners.add(play(b, card, now, ms, mine));
        else {
            // the coming in is counted into its time, so that it is gone when Held says. What to know about it stands large and its name small over that: the game writes the
            // second line so small that nobody read it (his game, Dec 24)
            String tells = Moments.plain(said);
            EventTitleUtil.showEventTitleToPlayer(b.player, Message.raw(tells != null ? tells : u.shown()), tells != null ? Message.raw(u.shown()) : Message.empty(), c.to > 0 ? EventTitleStyle.Default : EventTitleStyle.Major, null,
                    Math.max(0, c.lasts - Held.TITLE_IN) / 1000f, Held.TITLE_IN / 1000f, Held.TITLE_OUT / 1000f);
        }
    }

    private static Runner play(Battle b, Card c, long from, long ms, long mine) {
        return new Runner() {
            int done = -1;

            @Override
            public boolean run(long now) {
                if (b.titled != mine) return false;             // a newer one has the screen, or it was taken away
                UICommandBuilder cmd = new UICommandBuilder();
                if (now - from >= ms) {
                    none(cmd);
                    b.hud.send(cmd);
                    return false;
                }
                int k = step(now - from, ms);
                if (k == done) return true;
                done = k;
                draw(cmd, b.kit, c, now - from, ms, b.options.reduced);
                b.hud.send(cmd);
                return true;
            }
        };
    }

    /** Whatever a scene tells of an enemy goes at once: it was cut short, its time is up, or the fight is over. */
    static void hide(Battle b) {
        b.titled = 0;
        if (b.look.titles() && b.hud != null) {
            UICommandBuilder cmd = new UICommandBuilder();
            none(cmd);
            if (b.crest == null || System.currentTimeMillis() > b.crestAt + Moment.LONG) Moment.none(cmd);      // (a won fight's own crest is left where it stands)
            b.hud.send(cmd);
        }
        leaves(b);
    }

    /** The player goes, or the fight's screen does, and our own cards with it: only the game's title could stay behind. */
    static void leaves(Battle b) {
        EventTitleUtil.hideEventTitleFromPlayer(b.player, 0.1f);
    }
}
