package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.stage.Held;
import dev.fragment.rpg.stage.Moments;
import org.junit.jupiter.api.Test;

import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * What a scene tells of an enemy ({@link Title}, {@link Moment#boss}) is read: every sentence there is stands whole on its card or its strip, by the letters' own widths and the
 * room the client takes beyond them (in his game of Dec 24 the game's own title cut them all). Everybody has a face and a name; nothing is left behind.
 */
class TitleTest {
    private final Kit kit = Kit.load();
    private static final List<TitleScenes.Told> ALL = TitleScenes.all();

    private Title.Card card(TitleScenes.Told t) {
        return Title.of(kit, t.name(), t.said());
    }

    @Test
    void everyEnemyHasACardAndEveryBossACrest() {
        Moments m = Moments.defaults();
        Set<String> cards = new TreeSet<>(), crests = new TreeSet<>();
        for (TitleScenes.Told t : ALL) {
            assertNotNull(t.said(), t.name() + ", " + t.moment() + ": a name without a word");
            if (t.great()) {
                Moment.Show s = Moment.boss(kit, t.name(), t.said());
                assertNotNull(s, t.name() + " has no crest");
                assertTrue(kit.has("VeilFoe_0") && kit.has("VeilFoe_2"));
                crests.add(t.name());
            } else {
                Title.Card c = card(t);
                assertNotNull(c, t.name() + " has no face");
                assertNotNull(c.named(), t.name() + "'s name is not cut (design/render/foe6.py)");
                if (!t.star()) cards.add(t.name());
            }
        }
        assertEquals(m.meets().keySet(), cards);
        assertEquals(m.stars().keySet(), crests);
        // whom the kit does not know has the game's own title (Title.show)
        assertNull(Title.of(kit, "Somebody", "Says something."));
        assertNull(Moment.boss(kit, "Somebody", "Says something."));
    }

    /** At 26 units or more, in two lines at most, each whole on its plate; a boss's sentence whole on its strip, and that inside the smallest window. */
    @Test
    void everySentenceStandsWhole() throws Exception {
        assertTrue(Title.PX >= 26);
        for (String f : List.of("Title.ui", "Moment.ui")) assertTrue(Files.readString(UiCommands.UI.resolve(f)).contains("(FontSize: " + Zoom.type(Title.PX, Zoom.TITLE) + ", TextColor: " + Title.SAYS), f + " sets it at another size than it is measured at");
        Places p = kit.places;
        double longest = 0, strip = 0;
        String who = null, whose = null;
        for (TitleScenes.Told t : ALL) {
            String where = t.name() + ", " + t.moment();
            List<List<Lines.Run>> lines;
            if (t.great()) {
                Moment.Show s = Moment.boss(kit, t.name(), t.said());
                lines = List.of(s.told());
                double w = Lines.drawn(p, s.told(), Title.PX);
                assertTrue(w + 50 <= Moment.strip(kit, s), where + ": its strip is too short");
                assertTrue(Moment.strip(kit, s) <= 1100, where + ": its strip is " + Moment.strip(kit, s) + " long");
                if (w > strip) {
                    strip = w;
                    whose = where;
                }
            } else {
                Title.Card c = card(t);
                lines = c.lines();
                assertTrue(!lines.isEmpty() && lines.size() <= 2, where + ": " + lines.size() + " lines");
                assertTrue(c.wide() >= Title.SHORTEST && c.wide() <= 1120, where + ": its plate is " + c.wide() + " long");
                for (List<Lines.Run> l : lines) {
                    double w = Lines.drawn(p, l, Title.PX);
                    assertTrue(w <= c.wide() - 162 - 50 + 1, where + ": \"" + l + "\" is " + w + " wide on a plate of " + c.wide());
                    if (w > longest) {
                        longest = w;
                        who = where;
                    }
                }
                assertTrue(kit.get(c.named()).w() <= c.wide() - 162 - 40, where + ": its name is longer than its plate");
            }
            // nothing of the sentence is lost on the way, the stars are gone, and no line has more colours than there are labels
            StringBuilder b = new StringBuilder();
            for (List<Lines.Run> l : lines) {
                assertTrue(l.size() <= Lines.RUNS, where + ": " + l.size() + " runs");
                for (Lines.Run r : l) b.append(b.isEmpty() ? "" : " ").append(r.text());
            }
            assertEquals(Moments.plain(t.said()), b.toString());
            assertFalse(b.toString().contains("*"));
        }
        System.out.printf("TitleTest: %d titles; the longest line %.0f units (%s), the longest strip %.0f (%s)%n", ALL.size(), longest, who, strip, whose);
    }

    /** What to do about an ordinary enemy is gold, and only that is. */
    @Test
    void whatToDoIsGold() {
        for (TitleScenes.Told t : ALL) {
            if (t.star()) continue;
            int gold = 0;
            for (List<Lines.Run> l : card(t).lines()) for (Lines.Run r : l) if (r.hex().equals(Title.DO)) gold++;
            assertEquals(1, gold, t.name() + ": " + t.said());
            assertTrue(card(t).lines().getLast().stream().anyMatch(r -> r.hex().equals(Title.DO)), t.name() + ": what to do stands in the last line");
        }
    }

    /** From its first step to its last, with motion and without: only what the markup and the kit have, whole on the screen of every window he may have. */
    @Test
    void theyAreDrawnFromWhatTheMarkupAndTheKitHave() throws Exception {
        Set<String> ids = new HashSet<>(UiCommands.ids(BattleHud.FILES));
        List<String> wrong = new ArrayList<>();
        int n = 0;
        for (TitleScenes.Told t : ALL) {
            for (boolean calm : new boolean[]{false, true}) for (long at = -45; at <= t.ms() + 45; at += 45) n += UiCommands.check(kit, TitleScenes.draw(kit, t, at, calm), ids, t.file() + " at " + at);
            UICommandBuilder stands = TitleScenes.draw(kit, t, 1200, false);
            for (int[] w : UiScreen.WINDOWS) for (String f : new UiScreen(kit, stands).faults(w[0], w[1])) wrong.add(t.file() + " at " + w[0] + "x" + w[1] + ": " + f);
        }
        assertTrue(n > 50000, "only " + n + " commands");
        assertEquals("", String.join("\n", wrong.subList(0, Math.min(12, wrong.size()))), wrong.size() + " faults");
    }

    /** It is gone before stage.Held asks for it, which is before the fight's panels are back (MomentsTest); its steps are few; and its last words are read for longer than a second. */
    @Test
    void itIsGoneInTimeAndReadLongEnough() {
        assertTrue(Title.AFTER + 66 <= Held.TITLE_OUT);
        java.util.Map<String, long[]> stand = new java.util.TreeMap<>();
        for (TitleScenes.Told t : ALL) {
            Set<Integer> steps = new HashSet<>();
            long reads = 0;
            for (long at = 0; at < t.ms(); at += 33) {
                steps.add(t.great() ? Moment.step(at, t.ms()) : Title.step(at, t.ms()));
                if (says(TitleScenes.draw(kit, t, at, false), t)) reads += 33;
            }
            assertTrue(steps.size() <= (t.great() ? 28 : 16), t.file() + " has " + steps.size() + " steps");
            assertTrue(reads >= 1200, t.file() + ": its words stand " + reads + " ms");
            long stands = reads;
            stand.merge(t.great() ? "a boss's crest" : t.star() ? "a boss's line" : "an ordinary enemy's card", new long[]{stands, stands}, (a, b) -> new long[]{Math.min(a[0], b[0]), Math.max(a[1], b[1])});
            assertEquals(t.ms() / 33 * 33 + 33, readsCalm(t), 33, t.file() + ": with motion reduced it is there from beginning to end");
        }
        stand.forEach((n, w) -> System.out.println("TitleTest: all the words of " + n + " stand " + w[0] + " to " + w[1] + " ms"));
    }

    private long readsCalm(TitleScenes.Told t) {
        long reads = 0;
        for (long at = 0; at < t.ms(); at += 33) if (says(TitleScenes.draw(kit, t, at, true), t)) reads += 33;
        return reads;
    }

    /** Whether all of its words are on the screen. */
    private static boolean says(UICommandBuilder cmd, TitleScenes.Told t) {
        java.util.Map<String, String> last = new java.util.HashMap<>();
        for (var c : cmd.getCommands()) if (c.selector != null && c.data != null) last.put(c.selector, c.data);
        StringBuilder b = new StringBuilder();
        for (String row : t.great() ? List.of("#RpgMomentSay") : List.of("#RpgTitleS0", "#RpgTitleS1")) {
            if (!last.getOrDefault(row + ".Visible", "false").contains("true")) continue;
            for (char r = 'A'; r < 'A' + Lines.RUNS; r++) b.append(' ').append(com.google.gson.JsonParser.parseString(last.getOrDefault(row + r + ".Text", "{\"0\": \"\"}")).getAsJsonObject().get("0").getAsString());
        }
        boolean shown = last.getOrDefault((t.great() ? "#RpgMoment" : "#RpgTitle") + ".Visible", "false").contains("true");
        return shown && b.toString().trim().replaceAll(" +", " ").equals(Moments.plain(t.said()));
    }

    /** The caption of whoever speaks stands where the card does: that is why nobody speaks meanwhile (Voices.tick). If the two never met, the hush would be for nothing. */
    @Test
    void theCaptionWouldLieOnTheCard() {
        double[] plate = kit.places.real("RpgTitleLeft"), strip = kit.places.real("RpgMomentStrip");
        double top = SpeechHud.M.top() * Zoom.ALL, foot = top + SpeechHud.M.h() * Zoom.ALL, crest = Moment.boss(kit, "Hedera", null).top() * Zoom.MOMENT;
        assertTrue(foot > crest && top < strip[1] + strip[3], "the caption is clear of a crest");
        assertTrue(foot > plate[1] - 60 && top < plate[1] + plate[3], "the caption is clear of a card");
    }
}
