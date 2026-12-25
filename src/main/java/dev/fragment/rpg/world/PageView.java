package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.foot.Questions;
import dev.fragment.rpg.foot.Telling;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.stage.Page;
import dev.fragment.rpg.stage.Pages;
import dev.fragment.rpg.stage.Road;
import dev.fragment.rpg.stage.Throw;
import dev.fragment.rpg.stage.Words;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.IntFunction;

/**
 * Draws a question as a page ({@link Page}): a pick as large cards over the dimmed world, anything else as rows at the right, where the
 * place stays in sight. The pieces are the markup's own (Pick.ui, Panel.ui), moved, filled and hidden by the seven properties the code
 * sets, as the bar's are. A page is as tall as what it says, so where its choices lie is worked out here, once, for the drawing and
 * for a click ({@link #rects}).
 */
final class PageView {
    private PageView() { }

    /** One of the band as a page shows them: their name, a word for what they are, their picture in the kit. */
    record Seat(String name, String kind, String piece) { }

    /** A member of the band as a page shows it: always one of the kit's own pictures, never the game's. */
    static Seat seat(Look look, Kit kit, BattleUnit u) {
        return new Seat(u.shown(), u.person != null ? u.person.cls() : u.unit.def.name, Faces.mark(look, kit, u));
    }

    /** The sizes the texts are set at and how high their lines are (tools/hud_ui.py). */
    static final int SAY_PX = 23, SAY_LINE = 30, WHY_PX = 20, WHY_LINE = 26, OTHER_PX = 18, OTHER_LINE = 24, BIG_FACT_PX = 19, ROW_PX = 18, ROW_LINE = 23, SAID_PX = 19, SAID_LINE = 25;
    /** How many of each the markup has. */
    static final int PICKS = 3, TABS = 6, HELD = 8, ROWS = 9, SAYS = 4, WHYS = 6, OTHERS = 2, OTHER_LINES = 4, SAID = 5, ROW_LINES = 4, PIPS = 3;
    /** How far a raised card stands up. */
    static final int UP = 16;

    private static final int SPREAD = 46, SPREAD_TWO = 72, UNDER_TABS = 324, NARROW = 1;
    /** Under the cloth with its name: how high the row of its steps is, and the word on what it changes; how far a card's frame stands in. */
    private static final int STEPS_HIGH = 32, FROM_HIGH = 34, FRAME = 24;
    private static final Map<String, String> BAKED = Map.of(Pages.PICK, "Big_PickACard", Pages.EVOLVE, "Big_Evolve");

    // ================================================================================= any page

    static void draw(UICommandBuilder cmd, Kit kit, Look look, Page page, int raised, String note, IntFunction<Seat> seats) {
        BattleHud.show(cmd, "#RpgPick", large(page));
        BattleHud.show(cmd, "#RpgStn", page instanceof Page.Rows);
        BattleHud.show(cmd, "#RpgParty", !large(page));        // (behind large cards the four plates would only be in the way)
        switch (page) {
            case Page.Cards c -> cards(cmd, kit, look, c, raised, note, seats);
            case Page.Learn l -> learn(cmd, kit, look, l, raised, note, seats);
            case Page.Rows r -> rows(cmd, kit, look, r, raised, note, seats);
        }
    }

    /** Large cards in the middle of the dimmed world: a pick, or a new spell and those it may take the place of. */
    static boolean large(Page page) {
        return page instanceof Page.Cards || page instanceof Page.Learn;
    }

    /** The question's page goes (the die's tablet and the run's end have their own time). */
    static void hide(UICommandBuilder cmd) {
        BattleHud.show(cmd, "#RpgPick", false);
        BattleHud.show(cmd, "#RpgStn", false);
        BattleHud.show(cmd, "#RpgParty", true);
    }

    /** Where each choice of a page lies on the screen (in units of ours), in the order of the question's choices: {left, top, width, height}. */
    static List<int[]> rects(Kit kit, Page page) {
        return switch (page) {
            case Page.Cards c -> new Table(kit, c).rects();
            case Page.Learn l -> new Known(kit, l).rects();
            case Page.Rows r -> new Sheet(kit, r).rects();
        };
    }

    /** What of a page there is no room for: a text of more lines than the markup has, more parts than it holds. Empty for every page there is (PageTest). */
    static List<String> cut(Kit kit, Page page) {
        List<String> out = new ArrayList<>();
        switch (page) {
            case Page.Cards c -> {
                Table t = new Table(kit, c);
                if (c.cards().size() > PICKS || c.tabs().size() > TABS || c.held().size() > HELD) out.add(c.title() + ": " + c.tabs().size() + " spells, " + c.cards().size() + " cards, " + c.held().size() + " held");
                for (int i = 0; i < c.cards().size(); i++) {
                    String who = c.cards().get(i).name();
                    if (t.says.get(i).size() > SAYS) out.add(who + ": its first sentence takes " + t.says.get(i).size() + " lines");
                    if (t.whys.get(i).size() > WHYS) out.add(who + ": what explains it takes " + t.whys.get(i).size() + " lines");
                    if (t.others.get(i).size() > OTHERS || t.others.get(i).stream().anyMatch(l -> l.size() > OTHER_LINES)) out.add(who + ": its other steps take " + t.others.get(i).stream().map(List::size).toList() + " lines");
                }
            }
            case Page.Learn l -> {
                Known t = new Known(kit, l);
                if (l.has().size() > KNOWN) out.add(l.title() + ": " + l.has().size() + " spells");
                out.addAll(cut(kit, t.big.page));
                for (int i = 0; i < l.has().size(); i++) if (t.says.get(i).size() > KNOWN_SAYS) out.add(l.title() + ", " + l.has().get(i).name() + ": " + t.says.get(i).size() + " lines");
            }
            case Page.Rows r -> {
                Sheet t = new Sheet(kit, r);
                if (r.rows().size() > ROWS) out.add(r.title() + ": " + r.rows().size() + " rows");
                if (t.says.size() > SAID) out.add(r.title() + ": what is said takes " + t.says.size() + " lines");
                for (int i = 0; i < t.lines.size(); i++) if (t.lines.get(i).size() > ROW_LINES) out.add(r.title() + ", " + r.rows().get(i).name() + ": " + t.lines.get(i).size() + " lines");
            }
        }
        return out;
    }

    /** Places on the sheet a page of large cards is laid on, on the screen: the sheet hangs in its middle. */
    private static List<int[]> onScreen(Kit kit, List<int[]> sheet) {
        int[] all = kit.places.screen("RpgPickAll");
        for (int[] r : sheet) {
            r[0] += all[0];
            r[1] += all[1];
        }
        return sheet;
    }

    /** The choice a point of that screen is on, or -1. */
    static int at(Kit kit, Page page, double px, double py) {
        List<int[]> all = rects(kit, page);
        for (int i = 0; i < all.size(); i++) if (Input.in(all.get(i), px, py)) return i;
        return -1;
    }

    /** The kit's piece for a page's picture at a size ("Art_", "Skill_", "Mini_"); a cell's where the kit has none so large. */
    static String piece(Kit kit, Look look, String size, String picture) {
        if (picture == null) return "Skill_Lock";
        if (picture.startsWith(Page.FORM) || picture.startsWith(Page.CARD)) {
            String k = Kit.key(picture.substring(Page.FORM.length()));
            return kit.has(size + k) ? size + k : "Skill_Strike";
        }
        if (picture.startsWith(Road.SKILL)) {
            String k = look.moveKey(picture.substring(Road.SKILL.length()));
            return k != null && kit.has(size + k) ? size + k : k != null && kit.has("Skill_" + k) ? "Skill_" + k : "Skill_Strike";
        }
        String p = look.roadPiece(picture);
        return kit.has(p) ? p : "Skill_Lock";
    }

    /** n things w wide with a gap between them, in the middle of w0: where the i-th begins. */
    private static int spread(int i, int n, int w, int gap, int w0) {
        return (w0 - (n * w + (n - 1) * gap)) / 2 + i * (w + gap);
    }

    // ================================================================================= large cards

    /** A page of cards laid out: how high its cards are, and where in each its foot begins, the same in all so that they can be compared. */
    private static final class Table {
        final Page.Cards page;
        final Kit kit;
        final int top, high, foot, first;
        /** Where its one card stands, or -1: in the middle; how far to the side. */
        private final int x;
        /** Whether one of its cards has steps, and one a word on what it changes: then all leave room for it, so that their texts begin at the same height. */
        final boolean steps, from;
        final List<List<List<Lines.Run>>> says = new ArrayList<>(), whys = new ArrayList<>();
        final List<List<List<String>>> others = new ArrayList<>();

        Table(Kit kit, Page.Cards page) {
            this(kit, page, 0, -1);
        }

        /** least: how high its cards are at least; x: where its one card stands, or -1. */
        Table(Kit kit, Page.Cards page, int least, int x) {
            this.kit = kit;
            this.page = page;
            this.x = x;
            Places p = kit.places;
            top = page.tabs().isEmpty() ? p.at("RpgC0").top() : UNDER_TABS;
            steps = page.cards().stream().anyMatch(c -> c.steps() > 0);
            from = page.cards().stream().anyMatch(c -> c.from() != null);
            first = p.at("RpgC0From").top() + (steps ? STEPS_HIGH : 0) + (from ? FROM_HIGH : 0) - (steps && !from ? 6 : 0);
            int w = p.at("RpgC0S0").w(), text = first, under = 0;
            for (Page.Big c : page.cards()) {
                String[] half = Words.halves(c.say() == null ? "" : c.say());
                var tint = BattleHud.tints(BattleHud.tint(c.tint()));
                List<List<Lines.Run>> say = Lines.of(p, half[0], SAY_PX, w, BattleHud.BRIGHT, tint), why = Lines.of(p, half[1], WHY_PX, w, BattleHud.CALM, tint);
                says.add(say);
                whys.add(why);
                text = Math.max(text, first + say.size() * SAY_LINE + (why.isEmpty() ? 0 : 4 + why.size() * WHY_LINE));
                List<List<String>> small = new ArrayList<>();
                int h = c.facts().isEmpty() ? 0 : p.at("RpgC0Cost").h() + 4;
                for (Page.Step more : c.others()) {
                    List<String> l = p.wrap(more.say(), OTHER_PX, (int) (p.at("RpgC0N0L0").w() / 1.04));
                    small.add(l);
                    h += l.size() * OTHER_LINE + 6;
                }
                others.add(small);
                under = Math.max(under, h);
            }
            int low = under == 0 ? 6 : 12 + under + 4;
            high = Math.max(least, text + 10 + low + FRAME);
            foot = high - FRAME - low;
        }

        int left(int i) {
            if (x >= 0) return x;
            int n = page.cards().size();
            return spread(i, n, kit.places.at("RpgC0").w(), n == 2 ? SPREAD_TWO : SPREAD, Sight.W);
        }

        int[] tab(int i) {
            Places.At t = kit.places.at("RpgV0");
            int pitch = kit.places.at("RpgV1").left() - t.left();
            return new int[]{spread(i, Math.min(TABS, page.tabs().size()), t.w(), pitch - t.w(), Sight.W), t.top(), t.w(), t.h()};
        }

        int[] side() {
            Places.At t = kit.places.at("RpgSideText"), all = kit.places.at("RpgSide");
            int w = t.left() + BattleHud.roomy(kit, page.side(), 19) + 14;
            return new int[]{(Sight.W - w) / 2, top + high + 12, w, all.h()};
        }

        List<int[]> rects() {
            List<int[]> out = new ArrayList<>();
            for (int i = 0; i < page.tabs().size(); i++) out.add(tab(i));
            for (int i = 0; i < page.cards().size(); i++) out.add(new int[]{left(i), top - UP, kit.places.at("RpgC0").w(), high + UP});
            if (page.side() != null) out.add(side());
            return onScreen(kit, out);
        }
    }

    private static void cards(UICommandBuilder cmd, Kit kit, Look look, Page.Cards p, int raised, String note, IntFunction<Seat> seats) {
        Places at = kit.places;
        Table t = new Table(kit, p);
        BattleHud.show(cmd, "#RpgDim", true);
        BattleHud.show(cmd, "#RpgBurst", false);
        BattleHud.show(cmd, "#RpgBits", false);
        for (int i = 0; i < KNOWN; i++) BattleHud.show(cmd, "#RpgL" + i, false);
        Seat s = p.seat() < 0 ? null : seats.apply(p.seat());
        head(cmd, kit, "#RpgHead", s, s == null ? "" : s.name() + ", level " + p.level(), p.title());
        int tabs = Math.min(TABS, p.tabs().size());
        for (int i = 0; i < TABS; i++) {
            String id = "#RpgV" + i;
            BattleHud.show(cmd, id, i < tabs);
            if (i >= tabs) continue;
            Page.Tab b = p.tabs().get(i);
            int[] r = t.tab(i);
            boolean on = i == p.tab();
            BattleHud.place(cmd, id, r[0], r[1], r[2], r[3]);
            BattleHud.show(cmd, id + "Slot", on);
            BattleHud.tex(cmd, id + "Shadow", on ? "CellShadowUp" : "CellShadow");
            BattleHud.tex(cmd, id + "Pic", piece(kit, look, "Skill_", b.picture()));
            BattleHud.tex(cmd, id + "Key", (on ? "KeyOn_" : "Key_") + (i + 1));
            BattleHud.text(cmd, id + "Name", b.name());
            BattleHud.colour(cmd, id + "Name", on ? BattleHud.NUM : BattleHud.DIM);
        }
        int n = Math.min(PICKS, p.cards().size());
        int up = raised - tabs;
        light(cmd, kit, t, up >= 0 && up < n ? t.left(up) + at.at("RpgC0").w() / 2 : Sight.W / 2, up >= 0 && up < n || p.title().equals(Pages.EVOLVE));
        for (int i = 0; i < PICKS; i++) {
            BattleHud.show(cmd, "#RpgC" + i, i < n);
            if (i < n) card(cmd, kit, look, t, i, tabs + i + 1, up == i, s == null ? null : s.kind());
        }
        side(cmd, kit, p.side(), p.side() == null ? null : t.side(), tabs + n + 1, raised == tabs + n);
        held(cmd, kit, look, p.held(), s);
        BattleHud.text(cmd, "#RpgPickDo", note != null ? note : raised < 0 ? p.hint() : raised == tabs + n && p.side() != null ? "Press or click it again for that" : "Press or click it again to take it");
        BattleHud.colour(cmd, "#RpgPickDo", note != null ? BattleHud.RED : BattleHud.GOLD);
    }

    /** The small button under the cards: what it says, or null for none. */
    private static void side(UICommandBuilder cmd, Kit kit, String says, int[] r, int key, boolean on) {
        BattleHud.show(cmd, "#RpgSide", says != null);
        if (says == null) return;
        Places.At text = kit.places.at("RpgSideText");
        BattleHud.place(cmd, "#RpgSide", r[0], r[1], r[2], r[3]);
        BattleHud.slab(cmd, kit, "#RpgSidePlate", "Slab", 0, 0, r[2], r[3]);
        BattleHud.slab(cmd, kit, "#RpgSideOn", "SlabGold", 0, 0, r[2], r[3]);
        BattleHud.show(cmd, "#RpgSideOn", on);
        BattleHud.tex(cmd, "#RpgSideKey", (on ? "KeyOn_" : "Key_") + key);
        BattleHud.place(cmd, "#RpgSideText", text.left(), text.top(), r[2] - text.left() - 8, text.h());
        BattleHud.text(cmd, "#RpgSideText", says);
    }

    // ================================================================================= a new spell, and the bar is full

    static final int KNOWN = 4, KNOWN_SAYS = 4, KNOWN_PX = 20, KNOWN_LINE = 26;

    /** A page of a new spell laid out: it, large, at the left; at the right the spells the hero has, two by two, as high together as it is; the whole in the middle. */
    private static final class Known {
        final Page.Learn page;
        final Kit kit;
        final Table big;
        final int n, w, h, gap, left;
        final List<List<List<Lines.Run>>> says = new ArrayList<>();

        Known(Kit kit, Page.Learn page) {
            this.kit = kit;
            this.page = page;
            Places p = kit.places;
            Places.At one = p.at("RpgL0"), beside = p.at("RpgL1"), line = p.at("RpgL0S0"), rule = p.at("RpgL0Rule");
            n = Math.min(KNOWN, page.has().size());
            w = one.w();
            gap = beside.left() - one.left() - w;
            int most = 0;
            for (Page.Big b : page.has()) {
                var tint = BattleHud.tints(BattleHud.tint(b.tint()));
                List<List<Lines.Run>> say = Lines.of(p, Words.halves(b.say() == null ? "" : b.say())[0], KNOWN_PX, line.w(), BattleHud.BRIGHT, tint);
                says.add(say);
                most = Math.max(most, say.size());
            }
            int rows = Math.max(1, (n + 1) / 2), least = Math.max(line.top() + most * KNOWN_LINE + 10 + one.h() - rule.top(), one.h() - 40), across = n > 1 ? 2 : 1;
            int bw = p.at("RpgC0").w(), wide = bw + 2 * gap + across * w + (across - 1) * gap, x = (Sight.W - wide) / 2;
            Page.Cards alone = new Page.Cards(page.seat(), page.level(), page.title(), List.of(), -1, List.of(page.learned()), null, List.of(), page.hint());
            big = new Table(kit, alone, rows * least + (rows - 1) * gap, x);
            h = (big.high - (rows - 1) * gap) / rows;
            left = x + bw + 2 * gap;
        }

        int[] small(int i) {
            return new int[]{left + (i % 2) * (w + gap), big.top + (i / 2) * (h + gap), w, h};
        }

        /** To keep them all: under what is kept. */
        int[] keep() {
            Places.At t = kit.places.at("RpgSideText"), all = kit.places.at("RpgSide");
            int wide = t.left() + BattleHud.roomy(kit, page.keep(), 19) + 14, across = n > 1 ? 2 * w + gap : w;
            return new int[]{left + (across - wide) / 2, big.top + big.high + 16, wide, all.h()};
        }

        List<int[]> rects() {
            List<int[]> out = new ArrayList<>();
            for (int i = 0; i < n; i++) out.add(small(i));
            out.add(keep());
            return onScreen(kit, out);
        }
    }

    private static void learn(UICommandBuilder cmd, Kit kit, Look look, Page.Learn p, int raised, String note, IntFunction<Seat> seats) {
        Known t = new Known(kit, p);
        BattleHud.show(cmd, "#RpgDim", true);
        BattleHud.show(cmd, "#RpgBurst", false);
        BattleHud.show(cmd, "#RpgBits", false);
        BattleHud.show(cmd, "#RpgHeld", false);
        for (int i = 0; i < TABS; i++) BattleHud.show(cmd, "#RpgV" + i, false);
        Seat s = p.seat() < 0 ? null : seats.apply(p.seat());
        String cls = s == null ? null : s.kind();
        head(cmd, kit, "#RpgHead", s, s == null ? "" : s.name() + ", level " + p.level(), p.title());
        light(cmd, kit, t.big, t.big.left(0) + kit.places.at("RpgC0").w() / 2, true);
        for (int i = 0; i < PICKS; i++) BattleHud.show(cmd, "#RpgC" + i, i == 0);
        card(cmd, kit, look, t.big, 0, 1, false, cls);
        BattleHud.show(cmd, "#RpgC0Key", false);                                             // (it is what is learned, not a choice)
        for (int i = 0; i < KNOWN; i++) {
            BattleHud.show(cmd, "#RpgL" + i, i < t.n);
            if (i < t.n) small(cmd, kit, look, t, i, raised == i, cls);
        }
        side(cmd, kit, p.keep(), t.keep(), t.n + 1, raised == t.n);
        BattleHud.text(cmd, "#RpgPickDo", note != null ? note : raised < 0 ? p.hint() : Pages.comes(p, raised) + ". Press or click it again.");
        BattleHud.colour(cmd, "#RpgPickDo", note != null ? BattleHud.RED : BattleHud.GOLD);
    }

    /** A spell the hero has, as it is now. up: it is the one whose place is taken. */
    private static void small(UICommandBuilder cmd, Kit kit, Look look, Known t, int i, boolean up, String cls) {
        Places p = kit.places;
        String id = "#RpgL" + i, bare = "RpgL" + i, band = cls != null && CLASSES.contains(cls) ? cls : "Band";
        Page.Big c = t.page.has().get(i);
        int[] r = t.small(i);
        BattleHud.place(cmd, id, r[0], r[1], r[2], r[3]);
        BattleHud.slab(cmd, kit, id + "On", "HaloEdge", 0, 0, r[2], r[3]);
        BattleHud.show(cmd, id + "On", up);
        for (String b : CLASSES) {
            BattleHud.show(cmd, id + b, b.equals(band));
            if (b.equals(band)) BattleHud.slab(cmd, kit, id + b, "Board_" + b, 0, 0, r[2], r[3]);
        }
        BattleHud.tex(cmd, id + "Pic", piece(kit, look, "Skill_", c.picture()));
        BattleHud.show(cmd, id + "Evo", c.picture().startsWith(Page.FORM));
        BattleHud.tex(cmd, id + "Key", (up ? "KeyOn_" : "Key_") + (i + 1));
        String word = "Word_" + Kit.key(c.name());
        boolean baked = kit.has(word);
        Places.At name = p.at(bare + "Word"), rule = p.at(bare + "Rule");
        BattleHud.show(cmd, id + "Word", baked);
        BattleHud.show(cmd, id + "Title", !baked);
        if (baked) BattleHud.word(cmd, kit, id + "Word", word, name.left(), name.top(), name.w(), name.h(), false);
        else BattleHud.text(cmd, id + "Title", c.name());
        BattleHud.show(cmd, id + "From", c.from() != null);
        if (c.from() != null) BattleHud.text(cmd, id + "From", c.from());
        Places.At line = p.at(bare + "S0");
        List<List<Lines.Run>> say = t.says.get(i);
        for (int k = 0; k < KNOWN_SAYS; k++) Lines.draw(cmd, id + "S" + k, k < say.size() ? say.get(k) : null, line.left(), line.top() + k * KNOWN_LINE, line.w(), KNOWN_LINE);
        int foot = r[3] - (p.at(bare).h() - rule.top());
        BattleHud.place(cmd, id + "Rule", rule.left(), foot, rule.w(), NARROW);
        BattleHud.facts(cmd, kit, id, c.facts().stream().map(PageView::fact).toList(), foot + 8, 18, 14);
    }

    // ---- the motions a page has (PageCue sends them step by step)

    /** How far below its place a card, or beside it a page of rows, begins as the page opens; how much later each card comes than the one before. */
    static final int RISE = 46, BESIDE = 90;
    private static final double LATER = 0.35;

    /** A page on its way in, t from 0 to 1 (it lies where draw put it): its cards come up one after the other, its rows from the right. */
    static void enter(UICommandBuilder cmd, Kit kit, Page page, double t) {
        switch (page) {
            case Page.Cards c -> {
                Table at = new Table(kit, c);
                int n = Math.min(PICKS, c.cards().size()), w = kit.places.at("RpgC0").w();
                for (int i = 0; i < n; i++) {
                    double mine = Math.clamp(t * (1 + LATER * (n - 1)) - LATER * i, 0, 1);
                    BattleHud.show(cmd, "#RpgC" + i, mine > 0);
                    BattleHud.place(cmd, "#RpgC" + i, at.left(i), at.top + (int) Math.round(RISE * (1 - ease(mine))), w, at.high);
                }
            }
            case Page.Learn l -> {
                Known at = new Known(kit, l);
                for (int i = 0; i <= at.n; i++) {                       // the new spell first, then those it may take the place of
                    double mine = Math.clamp(t * (1 + LATER * at.n) - LATER * i, 0, 1);
                    int down = (int) Math.round(RISE * (1 - ease(mine)));
                    String id = i == 0 ? "#RpgC0" : "#RpgL" + (i - 1);
                    int[] r = i == 0 ? new int[]{at.big.left(0), at.big.top, kit.places.at("RpgC0").w(), at.big.high} : at.small(i - 1);
                    BattleHud.show(cmd, id, mine > 0);
                    BattleHud.place(cmd, id, r[0], r[1] + down, r[2], r[3]);
                }
            }
            case Page.Rows r -> {
                Sheet at = new Sheet(kit, r);
                Places.At all = kit.places.at("RpgStnAll");
                BattleHud.place(cmd, "#RpgStnAll", all.left() + (int) Math.round(BESIDE * (1 - ease(Math.clamp(t, 0, 1)))), at.top, all.w(), at.high);
            }
        }
    }

    /** How much later each choice shows itself than the one before it, of the time one takes. */
    private static final double NEXT = 0.45;

    /**
     * What is asked for shows itself, t from 0 to 1, while nothing is raised: card after card is lifted into its gold frame and set down
     * again, its number lit; on a page of rows the numbers that can be pressed light one after the other. At 0 and at 1 it lies where draw put it.
     */
    static void point(UICommandBuilder cmd, Kit kit, Page page, double t) {
        switch (page) {
            case Page.Cards c -> {
                Table at = new Table(kit, c);
                int n = Math.min(PICKS, c.cards().size()), w = kit.places.at("RpgC0").w();
                for (int i = 0; i < n; i++) {
                    double up = wave(t, i, n);
                    BattleHud.place(cmd, "#RpgC" + i, at.left(i), at.top - (int) Math.round(UP * up), w, at.high);
                    BattleHud.show(cmd, "#RpgC" + i + "On", up > 0.5);
                    BattleHud.tex(cmd, "#RpgC" + i + "Key", (up > 0.5 ? "KeyOn_" : "Key_") + (c.tabs().size() + i + 1));
                }
            }
            case Page.Learn l -> {
                Known at = new Known(kit, l);
                for (int i = 0; i < at.n; i++) {
                    double up = wave(t, i, at.n);
                    int[] r = at.small(i);
                    BattleHud.place(cmd, "#RpgL" + i, r[0], r[1] - (int) Math.round(UP * up), r[2], r[3]);
                    BattleHud.show(cmd, "#RpgL" + i + "On", up > 0.5);
                    BattleHud.tex(cmd, "#RpgL" + i + "Key", (up > 0.5 ? "KeyOn_" : "Key_") + (i + 1));
                }
            }
            case Page.Rows r -> {
                List<Integer> open = new ArrayList<>();
                for (int i = 0; i < Math.min(ROWS, r.rows().size()); i++) if (r.rows().get(i).open()) open.add(i);
                for (int k = 0; k < open.size(); k++) BattleHud.tex(cmd, "#RpgT" + open.get(k) + "Key", (wave(t, k, open.size()) > 0.5 ? "KeyOn_" : "Key_") + (open.get(k) + 1));
            }
        }
    }

    /** How high the i-th of n stands while a wave goes through them: from 0 up to 1 and back to 0. */
    private static double wave(double t, int i, int n) {
        return Math.sin(Math.PI * Math.clamp(t * (1 + NEXT * (n - 1)) - NEXT * i, 0, 1));
    }

    /** The wheel of light behind the cards, its middle in the window of the card it is for. */
    private static void light(UICommandBuilder cmd, Kit kit, Table t, int x, boolean on) {
        Places.At wheel = kit.places.at("RpgHalo");
        BattleHud.show(cmd, "#RpgHalo", on);
        if (on) BattleHud.place(cmd, "#RpgHalo", x - wheel.w() / 2, window(kit, t) - wheel.h() / 2, wheel.w(), wheel.h());
    }

    /** How high on the screen the middle of a raised card's window is. */
    private static int window(Kit kit, Table t) {
        Places.At w = kit.places.at("RpgC0Mat");
        return t.top - UP + w.top() + w.h() / 2;
    }

    /** How long a spell's old picture stands before it breaks, how long it breaks, how long the light of it flies, ms. */
    static final int WAITS = 180, BREAKS = 390, FLIES = 360;
    private static final int RIFTS = 3, FRAMES = 8, FRAME_MS = 45;
    private static final int[][] SHAKE = {{0, 0}, {-3, 2}, {4, -2}, {-4, -3}, {5, 2}, {-5, 3}, {4, -4}, {-3, 4}, {3, 1}};

    /** Which card of a page goes to the middle when this choice is taken, or -1: the page only closes (a small button, a row, keeping what one has). */
    static int goes(Page page, int raised) {
        return switch (page) {
            case Page.Cards c -> raised >= c.tabs().size() && raised < c.tabs().size() + c.cards().size() ? raised - c.tabs().size() : -1;
            case Page.Learn l -> raised >= 0 && raised < l.has().size() ? raised : -1;
            case null, default -> -1;
        };
    }

    static long moves(Page page, boolean calm) {
        return page instanceof Page.Cards c ? moves(c, calm) : PageCue.GO + (calm ? 0 : FLIES);
    }

    static void taken(UICommandBuilder cmd, Kit kit, Look look, Page page, int card, long ms, boolean calm) {
        if (page instanceof Page.Cards c) taken(cmd, kit, look, c, card, ms, calm);
        else if (page instanceof Page.Learn l) learned(cmd, kit, l, card, ms, calm);
    }

    /** A new spell taken: the one whose place it takes bursts and is gone, the others with it, and the new one goes to the middle in its light. The line under it says what came of it. */
    private static void learned(UICommandBuilder cmd, Kit kit, Page.Learn p, int gone, long ms, boolean calm) {
        Known at = new Known(kit, p);
        for (int i = 0; i < KNOWN; i++) BattleHud.show(cmd, "#RpgL" + i, i == gone && ms < 2 * FRAME_MS);
        BattleHud.show(cmd, "#RpgSide", false);
        int w = kit.places.at("RpgC0").w(), from = at.big.left(0), to = (Sight.W - w) / 2, x = from + (int) Math.round((to - from) * ease(Math.clamp(ms / (double) PageCue.GO, 0, 1)));
        BattleHud.place(cmd, "#RpgC0", x, at.big.top - UP, w, at.big.high);
        BattleHud.show(cmd, "#RpgC0On", true);
        light(cmd, kit, at.big, x + w / 2, true);
        int f = (int) (ms / FRAME_MS);
        boolean flies = !calm && f < FRAMES;
        BattleHud.show(cmd, "#RpgBurst", false);
        BattleHud.show(cmd, "#RpgBits", flies);
        if (flies) {
            Places.At b = kit.places.at("RpgBits");
            int[] r = at.small(gone);
            BattleHud.tex(cmd, "#RpgBits", "TwentyOurs_" + f);
            BattleHud.place(cmd, "#RpgBits", r[0] + r[2] / 2 - b.w() / 2, r[1] + r[3] / 2 - b.h() / 2, b.w(), b.h());
        }
        BattleHud.text(cmd, "#RpgPickDo", Pages.comes(p, gone));
        BattleHud.colour(cmd, "#RpgPickDo", BattleHud.GOLD);
    }

    /** How long taking a card lasts until all has moved, ms: a form's old picture breaks into the new one. calm: without that. */
    static long moves(Page.Cards p, boolean calm) {
        return PageCue.GO + (calm ? 0 : p.tabs().isEmpty() ? FLIES : WAITS + BREAKS + FLIES);
    }

    /**
     * A card taken, ms after it was: the others and all that was asked go, it goes to the middle, and light bursts from behind it. A spell's new form begins as the
     * spell he knew: its old picture and its old name; light runs through it in cracks, it breaks, and the new one stands there. The line under it says what
     * the hero has now. What stands on the screen at that moment, whatever was drawn before: a step that is missed costs nothing.
     */
    static void taken(UICommandBuilder cmd, Kit kit, Look look, Page.Cards p, int card, long ms, boolean calm) {
        Table at = new Table(kit, p);
        boolean form = !p.tabs().isEmpty() && !calm;
        int breaks = (int) PageCue.GO + WAITS, bursts = form ? breaks + BREAKS : (int) PageCue.GO;
        boolean old = form && ms < bursts;
        for (int i = 0; i < TABS; i++) BattleHud.show(cmd, "#RpgV" + i, false);
        for (int i = 0; i < PICKS; i++) BattleHud.show(cmd, "#RpgC" + i, i == card);
        BattleHud.show(cmd, "#RpgSide", false);
        BattleHud.show(cmd, "#RpgHeld", false);
        String id = "#RpgC" + card, bare = "RpgC" + card;
        BattleHud.show(cmd, id + "On", true);
        BattleHud.show(cmd, id + "Key", false);
        int w = kit.places.at("RpgC0").w(), from = at.left(card), to = (Sight.W - w) / 2;
        int rift = !old || ms < breaks ? -1 : (int) Math.min(RIFTS - 1, (ms - breaks) * RIFTS / BREAKS);
        int[] off = rift < 0 ? SHAKE[0] : SHAKE[(int) ((ms - breaks) / FRAME_MS) % SHAKE.length];
        BattleHud.place(cmd, id, from + (int) Math.round((to - from) * ease(Math.clamp(ms / (double) PageCue.GO, 0, 1))) + off[0], at.top - UP + off[1], w, at.high);
        // the picture and the name it has now
        Page.Big c = p.cards().get(card);
        Page.Tab was = p.tabs().isEmpty() ? null : p.tabs().get(p.tab());
        picture(cmd, kit, look, id, bare, old ? was.picture() : c.picture());
        name(cmd, kit, id, bare, old ? was.name() : c.name());
        BattleHud.show(cmd, id + "From", !old && c.from() != null);
        BattleHud.show(cmd, id + "Crack", rift >= 0);
        if (rift >= 0) BattleHud.tex(cmd, id + "Crack", "Rift_" + rift);
        for (int k = 0; k < PIPS; k++) if (k < c.steps()) BattleHud.tex(cmd, id + "P" + k, stepPiece(k, c.step(), ms >= bursts));
        // the light: a burst behind it and what flies off before it, and the wheel that stays
        light(cmd, kit, at, Sight.W / 2, ms >= bursts || rift > 0);
        int f = (int) ((ms - bursts) / FRAME_MS);
        boolean flies = !calm && ms >= bursts && f < FRAMES;
        BattleHud.show(cmd, "#RpgBurst", flies);
        BattleHud.show(cmd, "#RpgBits", flies && form && f < 3);
        if (flies) {
            Places.At b = kit.places.at("RpgBurst");
            for (String x : new String[]{"#RpgBurst", "#RpgBits"}) {
                BattleHud.tex(cmd, x, "TwentyOurs_" + f);
                BattleHud.place(cmd, x, Sight.W / 2 - b.w() / 2, window(kit, at) - b.h() / 2, b.w(), b.h());
            }
        }
        BattleHud.text(cmd, "#RpgPickDo", old ? "" : now(p, card));
        BattleHud.colour(cmd, "#RpgPickDo", BattleHud.GOLD);
    }

    /** What the hero has now: "Fireball is Meteor now", "Twin Flame is yours", "Twin Flame goes a step further". */
    static String now(Page.Cards p, int card) {
        Page.Big b = p.cards().get(card);
        if (!p.tabs().isEmpty()) return p.tabs().get(p.tab()).name() + " is " + b.name() + " now";
        return b.step() > 1 ? b.name() + " goes a step further" : b.name() + " is yours";
    }

    private static double ease(double t) {
        return 1 - (1 - t) * (1 - t) * (1 - t);
    }

    /** Whose moment it is, over what is asked, in the middle of the screen. */
    private static void head(UICommandBuilder cmd, Kit kit, String id, Seat s, String who, String title) {
        Places p = kit.places;
        Places.At all = p.at(id.substring(1)), small = p.at(id.substring(1) + "Who"), live = p.at(id.substring(1) + "Title"), word = p.at(id.substring(1) + "Word");
        String baked = BAKED.get(title), own = "Big_" + Kit.key(title);
        if (baked == null && title.startsWith(Pages.LEARN) && kit.has(own)) baked = own;
        int text = Math.max(BattleHud.roomy(kit, who, 20), baked != null ? kit.get(baked).w() : BattleHud.roomy(kit, title, 40)), left = s == null ? 0 : small.left();
        BattleHud.show(cmd, id, true);
        BattleHud.place(cmd, id, (Sight.W - left - text) / 2, all.top(), left + text, all.h());
        BattleHud.show(cmd, id + "Pic", s != null);
        BattleHud.show(cmd, id + "Lip", s != null);
        if (s != null) BattleHud.tex(cmd, id + "Pic", s.piece());
        BattleHud.place(cmd, id + "Who", left, small.top(), text, small.h());
        BattleHud.text(cmd, id + "Who", who);
        BattleHud.show(cmd, id + "Word", baked != null);
        BattleHud.show(cmd, id + "Title", baked == null);
        if (baked != null) BattleHud.word(cmd, kit, id + "Word", baked, left, word.top(), text, word.h(), false);
        else {
            BattleHud.place(cmd, id + "Title", left, live.top(), text, live.h());
            BattleHud.text(cmd, id + "Title", title);
        }
    }

    /** The metal of a card's frame: copper for a first step, silver for a second, gold for the last; its own for a pair and for a spell's new form. */
    static String metal(Page.Big c) {
        return c.steps() == 0 ? "Rare" : c.step() >= c.steps() ? "Gold" : c.step() == 1 ? "Copper" : "Silver";
    }

    /** The stone of a card's k-th step: one the hero has, the one this card sets, one still to come. */
    private static String stepPiece(int k, int step, boolean set) {
        return k < step - 1 || set && k < step ? "Step_Has" : k == step - 1 ? "Step_Now" : "Step_None";
    }

    /** The figure in a card's window, before the light of its own colour; a picture that is only a cell's is shown as large as it is good for. */
    private static void picture(UICommandBuilder cmd, Kit kit, Look look, String id, String bare, String what) {
        Places.At pic = kit.places.at(bare + "Pic"), mat = kit.places.at(bare + "Mat");
        String art = piece(kit, look, "Art_", what), under = kit.mat(art);
        BattleHud.tex(cmd, id + "Mat", under == null ? "Mat_Steel" : under);
        BattleHud.tex(cmd, id + "Pic", art);
        if (under != null) BattleHud.place(cmd, id + "Pic", pic.left(), pic.top(), pic.w(), pic.h());
        else BattleHud.place(cmd, id + "Pic", mat.left() + (mat.w() - 150) / 2, mat.top() + 28, 150, 150);
    }

    /** A card's name in the middle of its cloth. */
    private static void name(UICommandBuilder cmd, Kit kit, String id, String bare, String name) {
        String word = "Word_" + Kit.key(name);
        boolean baked = kit.has(word);
        BattleHud.show(cmd, id + "Word", baked);
        BattleHud.show(cmd, id + "Title", !baked);
        Places.At at = kit.places.at(bare + "Word");
        if (baked) BattleHud.word(cmd, kit, id + "Word", word, at.left(), at.top(), at.w(), at.h(), true);
        else BattleHud.text(cmd, id + "Title", name);
    }

    /** A card's frame: its head and its foot as they are, its middle as long as the card needs it (and a unit under both, so that no line shows between them). */
    private static void board(UICommandBuilder cmd, Kit kit, String id, String bare, String which, int high) {
        Places.At head = kit.places.at(bare + "Head"), side = kit.places.at(bare + "Side"), foot = kit.places.at(bare + "Foot");
        BattleHud.tex(cmd, id + "Head", "BoardHead_" + which);
        BattleHud.tex(cmd, id + "Side", "BoardSide_" + which);
        BattleHud.tex(cmd, id + "Foot", "BoardFoot_" + which);
        int low = high - (kit.places.at(bare).h() - foot.top());
        BattleHud.place(cmd, id + "Foot", foot.left(), low, foot.w(), foot.h());
        BattleHud.place(cmd, id + "Side", side.left(), side.top(), side.w(), low - side.top() + 1);
    }

    /** The inks of the road's paper (tools/hud_ui.py): a name, what is said, what stands in red, what cannot be had, what heals or is won, what went best. */
    static final String WRIT = "#3a1a14", SCRIPT = "#5f3824", RUBRIC = "#a02418", FADED = "#8c6a48", WON = "#2a6424", BEST = "#a85400";
    /** A sheet's shadow lies so far round it. */
    private static final int PAPER = 8;

    /** A sheet of the road's paper so long: its head and its foot as they are, its side drawn out between them (a unit under both). At least as long as the two. */
    private static int leaf(UICommandBuilder cmd, Kit kit, String id, int want) {
        String bare = id.substring(1);
        Places.At all = kit.places.at(bare), side = kit.places.at(bare + "Side"), head = kit.places.at(bare + "Head"), foot = kit.places.at(bare + "Foot");
        int high = Math.max(want, head.h() + foot.h() - 2 * PAPER), tall = high + 2 * PAPER, low = tall - foot.h();
        BattleHud.place(cmd, id, all.left(), all.top(), all.w(), tall);
        BattleHud.place(cmd, id + "Side", side.left(), side.top(), side.w(), low - side.top() + 1);
        BattleHud.place(cmd, id + "Foot", foot.left(), low, foot.w(), foot.h());
        return high;
    }

    /** The classes whose own frame the end of a run has. */
    private static final List<String> CLASSES = List.of("Tank", "Warrior", "Mage", "Healer", "Ranger", "Skald", "Band");

    /** One large card. up: it is raised; cls: whose it is, by the class. */
    private static void card(UICommandBuilder cmd, Kit kit, Look look, Table t, int i, int key, boolean up, String cls) {
        Places p = kit.places;
        Page.Big c = t.page.cards().get(i);
        String id = "#RpgC" + i, bare = "RpgC" + i, band = cls != null && kit.has("Sash_" + cls) ? cls : "Band";
        Places.At all = p.at(bare);
        BattleHud.place(cmd, id, t.left(i), t.top - (up ? UP : 0), all.w(), t.high);
        board(cmd, kit, id, bare, band + metal(c), t.high);
        BattleHud.slab(cmd, kit, id + "On", "HaloEdge", 0, 0, all.w(), t.high);
        BattleHud.show(cmd, id + "On", up);
        BattleHud.show(cmd, id + "Crack", false);
        BattleHud.show(cmd, id + "Key", true);
        BattleHud.tex(cmd, id + "Key", (up ? "KeyOn_" : "Key_") + key);
        BattleHud.tex(cmd, id + "Sash", "Sash_" + band);
        picture(cmd, kit, look, id, bare, c.picture());
        name(cmd, kit, id, bare, c.name());
        // new, a step further, or two cards become one
        BattleHud.show(cmd, id + "Tag", c.tag() != null);
        BattleHud.show(cmd, id + "TagText", c.tag() != null);
        if (c.tag() != null) {
            BattleHud.tex(cmd, id + "Tag", "Flag_" + (c.steps() == 0 ? "Pair" : c.step() == 1 ? "New" : "Step"));
            BattleHud.text(cmd, id + "TagText", c.tag());
        }
        // under its name a stone for each step, and a word on what it changes
        Places.At from = p.at(bare + "From");
        BattleHud.show(cmd, id + "From", c.from() != null);
        if (c.from() != null) {
            BattleHud.text(cmd, id + "From", c.from());
            BattleHud.place(cmd, id + "From", from.left(), from.top() + (t.steps ? STEPS_HIGH - 8 : 0), from.w(), from.h());
        }
        int steps = Math.min(PIPS, c.steps());
        for (int k = 0; k < PIPS; k++) {
            Places.At stone = p.at(bare + "P" + k);
            BattleHud.show(cmd, id + "P" + k, k < steps);
            if (k >= steps) continue;
            BattleHud.place(cmd, id + "P" + k, all.w() / 2 - steps * stone.w() / 2 + k * stone.w(), stone.top(), stone.w(), stone.h());
            BattleHud.tex(cmd, id + "P" + k, stepPiece(k, c.step(), false));
        }
        // what it does, then what explains it
        Places.At line = p.at(bare + "S0");
        int y = t.first;
        List<List<Lines.Run>> say = t.says.get(i), why = t.whys.get(i);
        for (int k = 0; k < SAYS; k++) {
            Lines.draw(cmd, id + "S" + k, k < say.size() ? say.get(k) : null, line.left(), y, line.w(), SAY_LINE);
            if (k < say.size()) y += SAY_LINE;
        }
        y += 4;
        for (int k = 0; k < WHYS; k++) {
            Lines.draw(cmd, id + "W" + k, k < why.size() ? why.get(k) : null, line.left(), y, line.w(), WHY_LINE);
            if (k < why.size()) y += WHY_LINE;
        }
        // at the foot, the same height in every card: what it costs and reaches, or its other steps
        Places.At rule = p.at(bare + "Rule");
        List<List<String>> small = t.others.get(i);
        boolean foot = !c.facts().isEmpty() || !small.isEmpty();
        BattleHud.show(cmd, id + "Rule", foot);
        if (foot) BattleHud.place(cmd, id + "Rule", rule.left(), t.foot, rule.w(), NARROW);
        y = t.foot + 12;
        BattleHud.facts(cmd, kit, id, c.facts().stream().map(PageView::fact).toList(), y, BIG_FACT_PX, 14);
        if (!c.facts().isEmpty()) y += p.at(bare + "Cost").h() + 4;
        for (int k = 0; k < OTHERS; k++) {
            String x = id + "N" + k;
            BattleHud.show(cmd, x, k < small.size());
            if (k >= small.size()) continue;
            Places.At row = p.at(bare + "N" + k);
            Page.Step step = c.others().get(k);
            List<String> l = small.get(k);
            BattleHud.place(cmd, x, row.left(), y, row.w(), l.size() * OTHER_LINE);
            BattleHud.text(cmd, x + "Step", step.has() ? "Has" : "Step " + step.number());
            BattleHud.colour(cmd, x + "Step", step.has() ? BattleHud.GREEN : BattleHud.DIM);
            for (int q = 0; q < OTHER_LINES; q++) {
                BattleHud.show(cmd, x + "L" + q, q < l.size());
                if (q < l.size()) BattleHud.text(cmd, x + "L" + q, l.get(q));
            }
            y += l.size() * OTHER_LINE + 6;
        }
    }

    /** A page's plain fact as the card's row shows it: its picture, its words, their colour. */
    static BattleHud.Fact fact(Page.Fact f) {
        return switch (f.kind()) {
            case "cost" -> f.word().equals("Full charge") ? new BattleHud.Fact("Charge", f.word(), BattleHud.SIG) : new BattleHud.Fact("Drop", f.word(), f.word().equals("Free") ? BattleHud.INK : BattleHud.BLUE);
            case "reach" -> Deck.reach(f.word());
            default -> new BattleHud.Fact("El_" + Deck.cap(f.word()), Deck.cap(f.word()), BattleHud.tint(Skill.Element.valueOf(f.word().toUpperCase(java.util.Locale.ROOT))));
        };
    }

    /** What the hero holds already, in the middle under it all: each card small, with its name and how far it has come. */
    private static void held(UICommandBuilder cmd, Kit kit, Look look, List<Page.Held> held, Seat s) {
        Places p = kit.places;
        int n = Math.min(HELD, held.size());
        BattleHud.show(cmd, "#RpgHeld", n > 0);
        if (n == 0) return;
        String word = (s == null ? "The band" : s.name()) + " has";
        Places.At w = p.at("RpgHeldWord"), one = p.at("RpgH0");
        Places.At all = p.at("RpgHeld");
        int words = BattleHud.roomy(kit, word, 19), pitch = p.at("RpgH1").left() - one.left(), wide = words + 10 + n * pitch;
        BattleHud.place(cmd, "#RpgHeld", (Sight.W - wide) / 2, all.top(), wide, all.h());
        BattleHud.place(cmd, "#RpgHeldWord", 0, w.top(), words, w.h());
        BattleHud.text(cmd, "#RpgHeldWord", word);
        for (int i = 0; i < HELD; i++) {
            String id = "#RpgH" + i;
            BattleHud.show(cmd, id, i < n);
            if (i >= n) continue;
            Page.Held h = held.get(i);
            BattleHud.place(cmd, id, words + 10 + i * pitch, one.top(), one.w(), one.h());
            BattleHud.tex(cmd, id + "Pic", piece(kit, look, "Mini_", h.picture()));
            BattleHud.text(cmd, id + "Name", h.name());
            for (int k = 0; k < PIPS; k++) {
                BattleHud.show(cmd, id + "P" + k, k < h.steps());
                if (k < h.steps()) BattleHud.tex(cmd, id + "P" + k, k < h.step() ? "PipOn" : "PipOff");
            }
        }
    }

    // ================================================================================= rows

    /** A page of rows laid out: its lines broken, each row as tall as what it says, the whole in the middle of the screen's height. */
    private static final class Sheet {
        final Page.Rows page;
        final Kit kit;
        final int top, high, said, ask, rule;
        final List<String> says;
        final List<List<String>> lines = new ArrayList<>();
        final int[] rowTop, rowHigh;

        Sheet(Kit kit, Page.Rows page) {
            this.kit = kit;
            this.page = page;
            Places p = kit.places;
            Places.At l = p.at("RpgStnL0"), a = p.at("RpgStnAsk"), r = p.at("RpgT0");
            int y = page.from() == null ? p.at("RpgStnFrom").top() + 4 : l.top();        // (under the board its title is on)
            says = page.say().isEmpty() ? List.of() : p.wrap(String.join(" ", page.say()), SAID_PX, (int) (l.w() / 1.04));
            said = y;
            y += says.size() * SAID_LINE + (says.isEmpty() ? 0 : 6);
            ask = y;
            if (page.ask() != null) y += a.h() + 4;
            y += 4;
            int n = Math.min(ROWS, page.rows().size());
            rowTop = new int[n];
            rowHigh = new int[n];
            for (int i = 0; i < n; i++) {
                Page.Row row = page.rows().get(i);
                String s = row.open() || row.why() == null ? row.say() : row.why();
                List<String> broken = s == null || s.isEmpty() ? List.of() : p.wrap(s, ROW_PX, (int) (p.at("RpgT0L0").w() / 1.04));
                lines.add(broken);
                rowTop[i] = y;
                rowHigh[i] = Math.max(r.h(), p.at("RpgT0L0").top() + broken.size() * ROW_LINE + 10);
                y += rowHigh[i] + 7;
            }
            rule = y + 5;
            high = rule + 48 + 16;
            top = Math.max(16, (Sight.H - high) / 2 - 30);
        }

        List<int[]> rects() {
            Places.At all = kit.places.at("RpgStnAll"), r = kit.places.at("RpgT0");
            List<int[]> out = new ArrayList<>();
            for (int i = 0; i < rowTop.length; i++) out.add(new int[]{all.left() + r.left(), top + rowTop[i], r.w(), rowHigh[i]});
            return out;
        }
    }

    /** A page by the fire: its board is as blue as the night. */
    private static boolean tonight(String s) {
        return s != null && s.toLowerCase(java.util.Locale.ROOT).contains("tonight");
    }

    private static void rows(UICommandBuilder cmd, Kit kit, Look look, Page.Rows page, int raised, String note, IntFunction<Seat> seats) {
        Places p = kit.places;
        Sheet t = new Sheet(kit, page);
        Places.At all = p.at("RpgStnAll"), line = p.at("RpgStnL0"), ask = p.at("RpgStnAsk"), rule = p.at("RpgStnRule"), foot = p.at("RpgStnDo"), good = p.at("RpgGood0");
        BattleHud.place(cmd, "#RpgStnAll", all.left(), t.top, all.w(), t.high);
        leaf(cmd, kit, "#RpgStnPaper", t.high);
        BattleHud.tex(cmd, "#RpgStnPlank", tonight(page.from()) || tonight(page.title()) || tonight(page.ask()) ? "Plank_Night" : "Plank_Road");
        BattleHud.show(cmd, "#RpgStnFrom", page.from() != null);
        if (page.from() != null) BattleHud.text(cmd, "#RpgStnFrom", page.from());
        BattleHud.text(cmd, "#RpgStnTitle", page.title());
        for (int i = 0; i < SAID; i++) {
            BattleHud.show(cmd, "#RpgStnL" + i, i < t.says.size());
            if (i >= t.says.size()) continue;
            BattleHud.place(cmd, "#RpgStnL" + i, line.left(), t.said + i * SAID_LINE, line.w(), line.h());
            BattleHud.text(cmd, "#RpgStnL" + i, t.says.get(i));
        }
        BattleHud.show(cmd, "#RpgStnAsk", page.ask() != null);
        if (page.ask() != null) {
            BattleHud.place(cmd, "#RpgStnAsk", ask.left(), t.ask, ask.w(), ask.h());
            BattleHud.text(cmd, "#RpgStnAsk", page.ask());
        }
        for (int i = 0; i < ROWS; i++) {
            BattleHud.show(cmd, "#RpgT" + i, i < t.rowTop.length);
            if (i < t.rowTop.length) row(cmd, kit, look, page.rows().get(i), i, t.rowTop[i], t.rowHigh[i], t.lines.get(i), i == raised, seats);
        }
        BattleHud.place(cmd, "#RpgStnRule", rule.left(), t.rule, rule.w(), rule.h());
        int down = t.rule - rule.top();
        boolean purse = page.purse() != null;
        int[] has = purse ? new int[]{page.purse().gold(), page.purse().food(), page.purse().potions()} : new int[3];
        int x = good.left();
        for (int i = 0; i < has.length; i++) {
            String id = "#RpgGood" + i;
            Places.At g = p.at("RpgGood" + i), no = p.at("RpgGood" + i + "N");
            BattleHud.show(cmd, id, purse);
            BattleHud.show(cmd, id + "N", purse);
            if (!purse) continue;
            String s = String.valueOf(has[i]);
            int w = BattleHud.roomy(kit, s, 21);
            BattleHud.place(cmd, id, x, g.top() + down, g.w(), g.h());
            BattleHud.place(cmd, id + "N", x + g.w() + 6, no.top() + down, w, no.h());
            BattleHud.text(cmd, id + "N", s);
            x += g.w() + 6 + w + 16;
        }
        BattleHud.place(cmd, "#RpgStnDo", foot.left(), foot.top() + down, foot.w(), foot.h());
        boolean shut = raised >= 0 && raised < page.rows().size() && !page.rows().get(raised).open();
        BattleHud.text(cmd, "#RpgStnDo", note != null ? note : raised < 0 ? "Press a number, or click" : shut ? "Pick another one" : page.doing());
        BattleHud.colour(cmd, "#RpgStnDo", note != null || shut ? RUBRIC : WRIT);
    }

    private static void row(UICommandBuilder cmd, Kit kit, Look look, Page.Row row, int i, int top, int high, List<String> lines, boolean raised, IntFunction<Seat> seats) {
        Places p = kit.places;
        String id = "#RpgT" + i, bare = "RpgT" + i;
        Places.At r = p.at(bare), pic = p.at(bare + "Pic"), lip = p.at(bare + "Lip"), veil = p.at(bare + "Veil"), key = p.at(bare + "Key"), name = p.at(bare + "Name");
        int off = (high - lip.h()) / 2 - lip.top();
        BattleHud.place(cmd, id, r.left(), top, r.w(), high);
        BattleHud.slab(cmd, kit, id + "Row", "LeafRow", 0, 0, r.w(), high);
        BattleHud.slab(cmd, kit, id + "On", "LeafOn", 0, 0, r.w(), high);
        BattleHud.show(cmd, id + "On", raised);
        BattleHud.place(cmd, id + "Pic", pic.left(), pic.top() + off, pic.w(), pic.h());
        BattleHud.place(cmd, id + "Lip", lip.left(), lip.top() + off, lip.w(), lip.h());
        BattleHud.place(cmd, id + "Veil", veil.left(), veil.top() + off, veil.w(), veil.h());
        BattleHud.show(cmd, id + "Veil", !row.open() && row.why() != null);
        BattleHud.place(cmd, id + "Key", key.left(), (high - key.h()) / 2, key.w(), key.h());
        BattleHud.tex(cmd, id + "Key", (raised ? "KeyOn_" : row.open() ? "Key_" : "KeyOff_") + (i + 1));
        Seat s = row.seat() < 0 ? null : seats.apply(row.seat());
        BattleHud.tex(cmd, id + "Pic", s != null ? BattleHud.small(kit, s.piece()) : piece(kit, look, "Skill_", row.picture()));
        // at the right end what it costs, or what a die must reach and whose die it is
        Places.At cost = p.at(bare + "Cost"), costPic = p.at(bare + "CostPic"), costText = p.at(bare + "CostText"), by = p.at(bare + "By");
        boolean priced = row.price() != Page.Price.NONE && row.word() != null, icon = priced && row.price() != Page.Price.WORD;
        int x = r.w() - 12;
        BattleHud.show(cmd, id + "Cost", priced);
        if (priced) {
            int words = BattleHud.roomy(kit, row.word(), ROW_PX), at = icon ? costText.left() : 10, w = at + words + 10;
            x -= w;
            BattleHud.place(cmd, id + "Cost", x, cost.top(), w, cost.h());
            BattleHud.slab(cmd, kit, id + "CostPlate", "PillWood", 0, 0, w, cost.h());
            BattleHud.show(cmd, id + "CostPic", icon);
            if (icon) BattleHud.tex(cmd, id + "CostPic", row.price() == Page.Price.GOLD ? "Coin" : row.price() == Page.Price.DIE ? "Dice" : "Heart");
            BattleHud.place(cmd, id + "CostText", at, costText.top(), words, costText.h());
            BattleHud.text(cmd, id + "CostText", row.word());
            BattleHud.colour(cmd, id + "CostText", row.price() == Page.Price.HEAL ? BattleHud.GREEN : row.open() ? BattleHud.NUM : BattleHud.DIM);
        }
        Seat rolls = row.by() < 0 ? null : seats.apply(row.by());
        BattleHud.show(cmd, id + "By", rolls != null);
        if (rolls != null) {
            x -= by.w() + 6;
            BattleHud.place(cmd, id + "By", x, by.top(), by.w(), by.h());
            BattleHud.tex(cmd, id + "By", round(kit, rolls.piece()));
        }
        BattleHud.place(cmd, id + "Name", name.left(), name.top(), x - 8 - name.left(), name.h());
        BattleHud.text(cmd, id + "Name", row.name());
        BattleHud.colour(cmd, id + "Name", row.open() ? WRIT : FADED);
        for (int k = 0; k < ROW_LINES; k++) {
            BattleHud.show(cmd, id + "L" + k, k < lines.size());
            if (k >= lines.size()) continue;
            BattleHud.text(cmd, id + "L" + k, lines.get(k));
            BattleHud.colour(cmd, id + "L" + k, row.open() ? SCRIPT : row.why() == null ? FADED : RUBRIC);
        }
    }

    // ================================================================================= the die in sight, and what came of it

    static final int CHIPS = 6, TELLS = 4, TOLD_PX = 20;
    private static final int WORD_PX = 36, SUM_PX = 21, CHIP = 20, CHIP_GAP = 8;

    /** So little under what it needed, a die still does something (Rules.GRAZE). */
    static final int NEAR = 4;

    /** A telling's die as it is thrown ({@link Throws}): the one it kept, the other beside it, and what each face would have done; null where no die was thrown. */
    static Throw thrown(Telling t) {
        if (t.faces().isEmpty()) return null;
        List<Throw.Stone> l = new ArrayList<>();
        l.add(new Throw.Stone(t.kept(), t.kept() == 20 ? Throw.How.GOLD : t.kept() == 1 ? Throw.How.BROKEN : Throw.How.PLAIN, false));
        if (t.faces().size() > 1) l.add(new Throw.Stone(t.faces().get(1), Throw.How.LESS, false));
        if (t.needs() <= 0) return new Throw(Throw.Way.ONE, l, null, false);
        StringBuilder ring = new StringBuilder();           // (read as a blow's die is: rules/Dice.degree)
        for (int f = 1; f <= 20; f++) ring.append(f == 20 ? Throw.CRIT : f == 1 ? Throw.ONE : f + t.help() >= t.needs() ? Throw.HIT : t.needs() - f - t.help() <= NEAR ? Throw.HALF : Throw.MISS);
        return new Throw(Throw.Way.ONE, l, ring.toString(), false);
    }

    /**
     * What a call did: the die, large, in its dish; who rolled, how it went, how the number was made, what came of it, and a chip for
     * each thing won or lost. turns: the die is still in the air, and only it, whose it is and what it has to show are to be seen.
     */
    static void tell(UICommandBuilder cmd, Kit kit, Telling t, boolean turns, IntFunction<Seat> seats) {
        Places p = kit.places;
        boolean die = !t.faces().isEmpty();
        turns &= die;
        Places.At all = p.at("RpgTellAll"), d = p.at("RpgTellDish"), who = p.at("RpgTellWho"), word = p.at("RpgTellWord"), sum = p.at("RpgTellSum"), line = p.at("RpgTellL0"), chip = p.at("RpgTk0");
        int left = die ? who.left() : 30, w = all.w() - left - 24;
        BattleHud.show(cmd, "#RpgTell", true);
        if (!die) Throws.none(cmd, Throws.TABLET);
        int y = who.top();
        y = line(cmd, "#RpgTellWho", t.who(), t.who() != null, left, y, w, who.h());
        y = line(cmd, "#RpgTellWord", t.word(), t.word() != null && !turns, left, y, w, word.h());
        if (t.word() != null) BattleHud.colour(cmd, "#RpgTellWord", t.mood() == Telling.Mood.BEST ? BEST : t.mood() == Telling.Mood.WORST ? RUBRIC : WRIT);
        y = line(cmd, "#RpgTellSum", t.sum() == null ? null : turns ? "Needs " + t.needs() + " or more" : t.sum(), t.sum() != null, left, y, w, sum.h());
        // (while the die turns everything keeps its place, unseen: the slab does not jump when it lands)
        List<String> said = t.lines().isEmpty() ? List.of() : p.wrap(String.join(" ", t.lines()), TOLD_PX, (int) (w / 1.04));
        if (!said.isEmpty()) y += 6;
        for (int k = 0; k < TELLS; k++) y = line(cmd, "#RpgTellL" + k, k < said.size() ? said.get(k) : null, k < said.size() && !turns, left, y, w, line.h());
        int n = Math.min(CHIPS, t.chips().size()), x = left;
        if (n > 0) y += 10;
        for (int k = 0; k < CHIPS; k++) {
            String id = "#RpgTk" + k;
            BattleHud.show(cmd, id, k < n && !turns);
            if (k >= n) continue;
            Telling.Chip c = t.chips().get(k);
            Places.At text = p.at("RpgTk0Text"), pic = p.at("RpgTk0Pic");
            String s = c.text();
            int words = BattleHud.roomy(kit, s, CHIP), cw = text.left() + words + 12;
            if (x > left && x + cw > left + w) {
                x = left;
                y += chip.h() + CHIP_GAP;
            }
            BattleHud.place(cmd, id, x, y, cw, chip.h());
            BattleHud.slab(cmd, kit, id + "Plate", "PillWood", 0, 0, cw, chip.h());
            Seat s0 = c.seat() < 0 ? null : seats.apply(c.seat());
            BattleHud.tex(cmd, id + "Pic", s0 != null ? round(kit, s0.piece()) : thing(c.what()));
            BattleHud.place(cmd, id + "Pic", pic.left(), pic.top(), pic.w(), pic.h());
            BattleHud.place(cmd, id + "Text", text.left(), text.top(), words, text.h());
            BattleHud.text(cmd, id + "Text", s);
            BattleHud.colour(cmd, id + "Text", c.gain() ? c.seat() >= 0 || c.each() ? BattleHud.GREEN : BattleHud.NUM : BattleHud.RED);
            x += cw + CHIP_GAP;
        }
        if (n > 0) y += chip.h();
        int high = leaf(cmd, kit, "#RpgTellPaper", Math.max(die ? d.top() + d.h() + 26 : 0, y + 20));
        BattleHud.place(cmd, "#RpgTellAll", all.left(), all.top(), all.w(), high);
    }

    /** A line of the tablet at y, shown or only given its place; where the next one begins. */
    private static int line(UICommandBuilder cmd, String id, String s, boolean shown, int left, int y, int w, int h) {
        BattleHud.show(cmd, id, shown);
        if (s == null) return y;
        BattleHud.place(cmd, id, left, y, w, h);
        BattleHud.text(cmd, id, s);
        return y + h;
    }

    /** What of a telling there is no room for on the tablet; empty for every one there is (PageTest). */
    static List<String> cut(Kit kit, Telling t) {
        Places p = kit.places;
        int left = t.faces().isEmpty() ? 30 : p.at("RpgTellWho").left(), w = p.at("RpgTellAll").w() - left - 24;
        int lines = t.lines().isEmpty() ? 0 : p.wrap(String.join(" ", t.lines()), TOLD_PX, (int) (w / 1.04)).size();
        List<String> out = new ArrayList<>();
        if (lines > TELLS) out.add(t.lines() + ": " + lines + " lines");
        if (t.chips().size() > CHIPS) out.add(t.chips().size() + " chips");
        return out;
    }

    static void untell(UICommandBuilder cmd) {
        BattleHud.show(cmd, "#RpgTell", false);
    }

    /** The small picture of a thing the band shares. */
    private static String thing(String what) {
        return switch (what) {
            case "gold" -> "Coin";
            case "food" -> "Food";
            case "potions" -> "Flask";
            case "redraws" -> "Cards";
            case "dice" -> "RoadDie";
            case "level" -> "Star";
            case "flips" -> "Flip";
            default -> "Heart";
        };
    }

    // ================================================================================= the night, beside each plate

    /** What each of the band does tonight, on a pill beside their plate: a picture and a few words; null for a seat with nothing to say, a null list for none. */
    record Evening(String piece, String text, boolean free) { }

    static void evenings(UICommandBuilder cmd, Kit kit, List<Evening> all) {
        Places p = kit.places;
        Places.At e = p.at("RpgP0Eve"), t = p.at("RpgP0EveText");
        for (int i = 0; i < BattleHud.PARTY_ROWS; i++) {
            String id = "#RpgP" + i + "Eve";
            Evening x = all == null || i >= all.size() ? null : all.get(i);
            BattleHud.show(cmd, id, x != null);
            if (x == null) continue;
            int words = BattleHud.roomy(kit, x.text(), 17), left = x.piece() == null ? 14 : t.left(), w = left + words + 14;
            BattleHud.place(cmd, id, e.left(), e.top(), w, e.h());
            BattleHud.slab(cmd, kit, id + "Plate", "Pill", 0, 0, w, e.h());
            BattleHud.show(cmd, id + "Pic", x.piece() != null);
            if (x.piece() != null) BattleHud.tex(cmd, id + "Pic", x.piece());
            BattleHud.place(cmd, id + "Text", left, t.top(), words, t.h());
            BattleHud.text(cmd, id + "Text", x.text());
            BattleHud.colour(cmd, id + "Text", x.free() ? BattleHud.GOLD : BattleHud.INK);
        }
    }

    /** The night as it stands: what each has done, and who is still free. name: what a hero is called. */
    static List<Evening> evenings(Kit kit, Look look, Journey.Night n, int seats, IntFunction<String> name) {
        List<Evening> out = new ArrayList<>(java.util.Collections.nCopies(seats, null));
        for (Journey.Sleeper s : n.free()) if (s.seat() < seats) out.set(s.seat(), new Evening(null, "Still free", true));
        for (Journey.Done d : n.done()) {
            String piece = piece(kit, look, "Skill_", "foot-" + d.task().word);
            if (d.seat() < seats) out.set(d.seat(), new Evening(piece, Questions.doing(d, d.other(), name), false));
            if (d.other() >= 0 && d.other() < seats) out.set(d.other(), new Evening(piece, Questions.doing(d, d.seat(), name), false));
        }
        return out;
    }

    // ================================================================================= the four who walk it: a journey's first page and its last

    static final int BECAME = 5, NUMBERS = 4, SAYS_OF = 3, OF_PX = 18, OF_LINE = 24;

    /** A spell and what it became; on the first page a move and what it costs. */
    record Became(String picture, String form, String spell) { }

    /** One who walks it: how far they came, how many cards they hold, what their spells became; said: what is said of them, on the first page (null: nothing). */
    record Walker(Seat seat, int level, int cards, List<Became> became, String said) {
        Walker(Seat seat, int level, int cards, List<Became> became) {
            this(seat, level, cards, became, null);
        }
    }

    /** How a run ended: the line under its title, the four, and up to four numbers with a word each. */
    record Ending(boolean won, String line, List<Walker> walkers, List<String[]> numbers, String doing) { }

    /** A page with the four on it: the crest over its head, whether the wheel of light turns behind that, and the rest as above. */
    record Four(String crest, boolean light, String line, List<Walker> walkers, List<String[]> numbers, String doing) { }

    /** A hero as the run's end shows it: its spells that have a form now. */
    static Walker walker(Seat seat, dev.fragment.rpg.rules.Unit u, int cards) {
        List<Became> became = new ArrayList<>();
        List<Skill> all = new ArrayList<>(u.kit);
        if (u.sig != null) all.add(u.sig);
        for (Skill s : all) if (Deck.form(s) != null) became.add(new Became(Page.FORM + Deck.form(s), Deck.form(s), s.name));
        return new Walker(seat, u.level, cards, List.copyOf(became));
    }

    /** What is said of the player's own hero on the first page: the keeper's word for what the road is about. */
    static final String YOURS = "What you lost is at the far end of the road.";

    /** A hero as the first page shows it: who they are, in the story's own words, and what they can do already. */
    static Walker starts(Seat seat, dev.fragment.rpg.rules.Unit u, String said) {
        List<Became> knows = new ArrayList<>();
        for (Skill s : u.kit) if (knows.isEmpty() && s.cost > 0) knows.add(new Became(Road.SKILL + s.name, s.name, s.cost + " mana"));     // (a plain blow everybody has)
        if (u.classPower != null) knows.add(new Became("Mini_" + Kit.key(u.classPower.label), u.classPower.label, u.usesMax == 1 ? "Once a day" : u.usesMax == 2 ? "Twice a day" : u.usesMax + " times a day"));     // (until the next camp, and a day ends at one)
        if (u.sig != null) knows.add(new Became(Road.SKILL + u.sig.name, u.sig.name, "At full charge"));
        return new Walker(seat, u.level, -1, List.copyOf(knows), said);
    }

    /** The first page of a journey: who walks it, and what lies before them. lands and stops: how many there are; left: how many fights may be lost and the road goes on. */
    static Four begins(List<Walker> four, String mine, int lands, int stops, int left) {
        String line = "You play the " + mine + ". " + List.of("Nobody", "One", "Two", "Three", "Four", "Five").get(Math.max(0, Math.min(5, four.size() - 1))) + (four.size() <= 2 ? " walks" : " walk") + " with you.";
        return new Four("Crest_YourBand", false, line, four, List.of(new String[]{String.valueOf(lands), lands == 1 ? "land to cross" : "lands to cross"},
                new String[]{String.valueOf(stops), "stops on the way"}, new String[]{String.valueOf(left), left == 1 ? "fight you may lose" : "fights you may lose"}), "Walk on when you are ready");
    }

    /** What the end's title says already, where the journey's own last line ends with it. */
    static String line(Journey.End e) {
        String s = e.lines().isEmpty() ? "" : e.lines().getFirst(), title = e.won() ? "The road is yours." : "Carried home.";
        return s.endsWith(title) ? s.substring(0, s.length() - title.length()).strip() : s;
    }

    /** A journey in four numbers. */
    static List<String[]> numbers(Journey.End e) {
        return List.of(new String[]{String.valueOf(e.stops()), e.stops() == 1 ? "stop behind you" : "stops behind you"}, new String[]{String.valueOf(e.losses()), e.losses() == 1 ? "fight lost" : "fights lost"},
                new String[]{String.valueOf(Math.round(e.minutes())), "minutes on the road"});
    }

    static Four ending(Ending e) {
        return new Four(e.won() ? "Crest_RoadIsYours" : "Crest_CarriedHome", e.won(), e.line(), e.walkers(), e.numbers(), e.doing());
    }

    static void end(UICommandBuilder cmd, Kit kit, Look look, Ending e) {
        four(cmd, kit, look, ending(e));
    }

    static void unfour(UICommandBuilder cmd) {
        BattleHud.show(cmd, "#RpgEnd", false);
        BattleHud.show(cmd, "#RpgParty", true);
    }

    /** Where everything of such a page stands: the four frames are as tall as the fullest of them needs, and the page as long as they are. */
    private static final class Leaves {
        final Four e;
        final Places p;
        final List<List<String>> says = new ArrayList<>();
        /** How many of the four; from one frame to the next; how tall a frame is, where its rows begin, and by how much less the page is than the markup keeps room for. */
        final int n, pitch, high, rows, up;
        final Places.At page, one, crest, rays, number;

        Leaves(Kit kit, Four e) {
            this.e = e;
            p = kit.places;
            page = p.at("RpgEndPage");
            one = p.at("RpgE0");
            crest = p.at("RpgEndCrest");
            rays = p.at("RpgEndRays");
            number = p.at("RpgEn0");
            n = Math.min(BattleHud.PARTY_ROWS, e.walkers().size());
            pitch = p.at("RpgE1").left() - one.left();
            int most = 0, lines = 0;
            for (Walker w : e.walkers()) {
                List<String> broken = w.said() == null ? List.of() : p.wrap(w.said(), OF_PX, (int) (p.at("RpgE0Say0").w() / 1.04));
                says.add(broken);
                lines = Math.max(lines, broken.size());
                most = Math.max(most, Math.min(BECAME, w.became().size()));
            }
            Places.At form = p.at("RpgE0F0");
            rows = lines == 0 ? form.top() : p.at("RpgE0Say0").top() + lines * OF_LINE + 8;
            high = rows + Math.max(1, most) * (p.at("RpgE0F1").top() - form.top()) + FRAME;
            up = one.h() - high;
        }

        int x(int i) {
            return spread(i, n, one.w(), pitch - one.w(), page.w());
        }

        int numbers() {
            return Math.min(NUMBERS, e.numbers().size());
        }

        int numberAt(int i) {
            return spread(i, numbers(), number.w(), pitch - number.w(), page.w());
        }
    }

    /** What of such a page there is no room for; empty for every one there is (PageTest). */
    static List<String> cut(Kit kit, Four e) {
        Leaves l = new Leaves(kit, e);
        List<String> out = new ArrayList<>();
        for (int i = 0; i < l.says.size(); i++) if (l.says.get(i).size() > SAYS_OF) out.add(e.walkers().get(i).said() + ": " + l.says.get(i).size() + " lines");
        if (l.page.h() - l.up > l.page.h()) out.add("a page " + -l.up + " too long");
        return out;
    }

    static void four(UICommandBuilder cmd, Kit kit, Look look, Four e) {
        Leaves l = new Leaves(kit, e);
        Places p = kit.places;
        BattleHud.show(cmd, "#RpgEnd", true);
        BattleHud.show(cmd, "#RpgParty", false);
        BattleHud.show(cmd, "#RpgEndDim", true);
        BattleHud.tex(cmd, "#RpgEndCrest", e.crest());
        BattleHud.show(cmd, "#RpgEndRays", e.light());
        BattleHud.text(cmd, "#RpgEndLine", e.line());
        BattleHud.text(cmd, "#RpgEndDo", e.doing());
        Places.At form = p.at("RpgE0F0"), rule = p.at("RpgEndRule"), foot = p.at("RpgEndDo"), say = p.at("RpgE0Say0");
        int up = l.up;
        BattleHud.place(cmd, "#RpgEndPage", l.page.left(), l.page.top() + up / 2, l.page.w(), l.page.h() - up);
        BattleHud.place(cmd, "#RpgEndCrest", l.crest.left(), l.crest.top() + up / 2, l.crest.w(), l.crest.h());
        BattleHud.place(cmd, "#RpgEndRays", l.rays.left(), l.rays.top() + up / 2, l.rays.w(), l.rays.h());
        leaf(cmd, kit, "#RpgEndPaper", l.page.h() - up);
        BattleHud.place(cmd, "#RpgEndRule", rule.left(), rule.top() - up, rule.w(), rule.h());
        BattleHud.place(cmd, "#RpgEndDo", foot.left(), foot.top() - up, foot.w(), foot.h());
        int pitch = p.at("RpgE0F1").top() - form.top();
        for (int i = 0; i < BattleHud.PARTY_ROWS; i++) {
            String id = "#RpgE" + i;
            BattleHud.show(cmd, id, i < l.n);
            if (i >= l.n) continue;
            Walker w = e.walkers().get(i);
            BattleHud.place(cmd, id, l.x(i), l.one.top(), l.one.w(), l.high);
            String cls = CLASSES.contains(w.seat().kind()) ? w.seat().kind() : "Band";
            for (String c : CLASSES) {
                BattleHud.show(cmd, id + c, c.equals(cls));
                if (c.equals(cls)) BattleHud.slab(cmd, kit, id + c, "Board_" + c, 0, 0, l.one.w(), l.high);
            }
            BattleHud.tex(cmd, id + "Pic", w.seat().piece());
            BattleHud.text(cmd, id + "Name", w.seat().name());
            boolean first = w.cards() < 0, same = w.seat().kind().equals(w.seat().name());
            BattleHud.text(cmd, id + "Kind", first ? same ? "You" : w.seat().kind() : (same ? "Level " : w.seat().kind() + ", level ") + w.level());
            BattleHud.text(cmd, id + "Cards", first ? "Level " + w.level() : w.cards() == 0 ? "No cards" : w.cards() == 1 ? "1 card" : w.cards() + " cards");
            for (int k = 0; k < SAYS_OF; k++) {
                List<String> said = l.says.get(i);
                BattleHud.show(cmd, id + "Say" + k, k < said.size());
                if (k < said.size()) BattleHud.text(cmd, id + "Say" + k, said.get(k));
            }
            BattleHud.show(cmd, id + "None", !first && w.became().isEmpty());
            for (int k = 0; k < BECAME; k++) {
                String f = id + "F" + k;
                BattleHud.show(cmd, f, k < w.became().size());
                if (k >= w.became().size()) continue;
                Became b = w.became().get(k);
                BattleHud.place(cmd, f, form.left(), l.rows + k * pitch, form.w(), form.h());
                String pic = b.picture().startsWith("Mini_") && kit.has(b.picture()) ? b.picture() : piece(kit, look, "Mini_", b.picture());
                BattleHud.tex(cmd, f + "Pic", pic.startsWith("Mini_") ? pic : piece(kit, look, "Mini_", Road.SKILL + b.spell()));
                BattleHud.text(cmd, f + "Name", b.form());
                BattleHud.text(cmd, f + "From", b.spell());
            }
        }
        for (int i = 0; i < NUMBERS; i++) {
            String id = "#RpgEn" + i;
            BattleHud.show(cmd, id, i < l.numbers());
            if (i >= l.numbers()) continue;
            BattleHud.place(cmd, id, l.numberAt(i), l.number.top() - up, l.number.w(), l.number.h());
            BattleHud.text(cmd, id + "No", e.numbers().get(i)[0]);
            BattleHud.text(cmd, id + "Word", e.numbers().get(i)[1]);
        }
    }

    /** How such a page comes in, ms: the sheet rises, its crest falls to its place, the four stand up one after another with what they have, the numbers count up. */
    static final long FOUR_IN = 2350;
    private static final long SHEET = 240, CREST_AT = 160, CREST = 240, STANDS = 420, APART = 170, STAND_IN = 220, THING = 110, COUNT_AT = 1300, COUNT_APART = 170, COUNTS = 560;

    /**
     * The page so many ms after it was opened, over what {@link #four} has laid: only what moves then is sent. was: when it was drawn last (-1: never), so that what stands is left alone.
     */
    static void fourth(UICommandBuilder cmd, Kit kit, Four e, long was, long ms) {
        Leaves l = new Leaves(kit, e);
        int up = l.up / 2;
        if (was < SHEET) BattleHud.place(cmd, "#RpgEndPage", l.page.left(), l.page.top() + up + rise(ms, 0, SHEET, 70), l.page.w(), l.page.h() - l.up);
        if (was < CREST_AT + CREST) {
            BattleHud.show(cmd, "#RpgEndCrest", ms >= CREST_AT);
            BattleHud.place(cmd, "#RpgEndCrest", l.crest.left(), l.crest.top() + up - rise(ms, CREST_AT, CREST, 90), l.crest.w(), l.crest.h());
            BattleHud.show(cmd, "#RpgEndRays", e.light() && ms >= CREST_AT + CREST);
        }
        for (int i = 0; i < l.n; i++) {
            long from = STANDS + i * APART;
            String id = "#RpgE" + i;
            if (was < from + STAND_IN) {
                BattleHud.show(cmd, id, ms >= from);
                if (ms >= from) BattleHud.place(cmd, id, l.x(i), l.one.top() + rise(ms, from, STAND_IN, 54), l.one.w(), l.high);
            }
            int m = Math.min(BECAME, e.walkers().get(i).became().size());
            for (int k = 0; k < m; k++) {
                long at = from + STAND_IN + k * THING;
                if (was < at) BattleHud.show(cmd, id + "F" + k, ms >= at);
            }
        }
        for (int i = 0; i < l.numbers(); i++) {
            long from = COUNT_AT + i * COUNT_APART;
            if (was >= from + COUNTS) continue;
            BattleHud.show(cmd, "#RpgEn" + i, ms >= from);
            if (ms >= from) BattleHud.text(cmd, "#RpgEn" + i + "No", counted(e.numbers().get(i)[0], (ms - from) / (double) COUNTS));
        }
    }

    /** How far something still is from its place: far when it begins, 0 once it is there. */
    private static int rise(long ms, long from, long takes, int far) {
        return (int) Math.round(far * (1 - ease(Math.max(0, Math.min(1, (ms - from) / (double) takes)))));
    }

    /** A number on its way up to what it is; what is no number stands at once. */
    private static String counted(String s, double t) {
        if (t >= 1 || !s.chars().allMatch(Character::isDigit) || s.isEmpty()) return s;
        return String.valueOf(Math.round(Long.parseLong(s) * ease(Math.max(0, t))));
    }

    /** The same face small and round in its ring, if the kit has it so. */
    private static String round(Kit kit, String piece) {
        String r = piece.startsWith("Face_") ? "FaceR_" + piece.substring(5) : piece;
        return kit.has(r) ? r : BattleHud.small(kit, piece);
    }
}
