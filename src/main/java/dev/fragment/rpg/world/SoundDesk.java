package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Segment;

import java.util.List;

/**
 * Plays what one fight sounds like. As a segment begins, all its sounds are written down in time ({@link SoundSheet}); from
 * then on every tick plays those whose moment has come. A player's own choices are heard by what they change (the raised cell,
 * the road's step), so the interface's code does not have to say them.
 *
 * <p>While look.json's sounds.ours is false, or where the server has not taken our events in, none of this is played: each cue
 * plays the game's own sound for its role, as it did until Dec 22, 2026 ({@link SoundCue#before}).
 */
final class SoundDesk {
    private final Battle b;
    private final SoundBook book;
    private final SoundSheet sheet;
    /** Ours are played; else the game's own, a cue at a time. */
    final boolean ours;

    private List<SoundSheet.Note> notes = List.of();
    private int next;

    private Battle.State state;
    private int slot = -1, raised = -1;
    private Object step;
    private boolean asked;

    SoundDesk(Battle b) {
        this.b = b;
        this.book = b.look.book();
        if (b.look.ours() && !SoundCue.has(book.order())) b.look.before();
        this.ours = b.look.ours();
        this.sheet = new SoundSheet(book, new SoundSheet.Ask() {
            @Override
            public SoundBook.Make make(Unit u, String move) {
                BattleUnit bu = b.of(u);
                return book.make(bu == null || bu.person == null ? null : bu.person.name(), u == null ? null : u.name, move);
            }

            @Override
            public String voice(Unit u, String beat) {
                BattleUnit bu = b.of(u);
                return bu == null || bu.look == null ? null : bu.look.sounds().get(beat);
            }

            @Override
            public double tone(Unit u) {
                BattleUnit bu = b.of(u);
                return book.tone(bu == null || bu.person == null ? null : bu.person.name(), u == null ? null : u.name);
            }

            @Override
            public int seat(Unit u) {
                return b.partyIndex(b.of(u));
            }

            @Override
            public String sound(String role, String key) {
                return b.look.sound(role, key);
            }

            @Override
            public Look look() {
                return b.look;
            }

            /** As everybody stands while the segment begins: near enough, for a row is as long on its way wherever it is seen. */
            @Override
            public List<Integer> rows(Segment seg, Cue wave) {
                List<Integer> out = new java.util.ArrayList<>();
                for (dev.fragment.rpg.stage.Waves.Cell c : WaveCue.cells(b, seg, wave, 0)) out.add((int) c.at());
                return out.isEmpty() ? null : out;
            }
        });
    }

    // ---- the fight as it plays

    /** A segment begins: what it will sound like is written down. A fault in that costs the sounds of a segment, never the fight. */
    void begins(Segment seg) {
        next = 0;
        notes = List.of();
        if (!ours) return;
        try {
            notes = sheet.write(seg);
        } catch (RuntimeException e) {
            Quiet.once("the sounds of a segment", e);
        }
    }

    /** A scene is cut short: what it would still have sounded like goes with it. */
    void cut(int until) {
        while (next < notes.size() && notes.get(next).at() < until) next++;
    }

    /** A SOUND cue, as it plays: heard already where ours are played. */
    void play(Cue c) {
        if (!ours) SoundCue.before(b, c);
    }

    /** A creature cries out on a beat of its body: in the sheet already where ours are played. */
    void voice(String event) {
        if (!ours) SoundCue.sound(b, event, 1f);
    }

    /** Every tick: the sounds whose moment has come, and what the player changed since the last one. */
    void tick(long now) {
        while (next < notes.size()) {               // (what rings on past a segment's end is still played, until the next one begins)
            SoundSheet.Note n = notes.get(next);
            long when = b.when(n.at());
            if (when > now) break;
            next++;
            if (now - when <= SoundSheet.LATE) one(n.part());
        }
        if (ours) choices(now);
    }

    // ---- the player's own choices

    private void choices(long now) {
        Battle.State was = state;
        state = b.state;
        int s = b.slot, r = b.roadRaised;
        boolean flip = b.flipDie >= 0;
        if (flip && !asked) offered(now);
        asked = flip;
        if (state == Battle.State.CHOOSING && was == Battle.State.CHOOSING && s != slot && slot >= 0 && s >= 0 && b.keyed) role("raise");
        if (state == Battle.State.PLAYING && was == Battle.State.CHOOSING && !flip) role("choose");
        if (state == Battle.State.ROAD) {
            Object here = b.road == null ? null : b.road.step();
            if (was == Battle.State.ROAD && here != step) role("choose");
            else if (was == Battle.State.ROAD && r != raised && r >= 0) role("raise");
            step = here;
        }
        slot = s;
        raised = r;
    }

    /** A flip is on offer: the die has been thrown and lies there, and is not heard again when the move goes on. */
    private void offered(long now) {
        SoundBook.Part air = book.die("far"), land = book.die("land");
        SoundBook.Known k = air == null ? null : book.known(air.event());
        long lands = now + (k == null ? 0 : k.go());
        one(air);
        b.runners.add(t -> {
            if (t < lands) return true;
            one(land);
            return false;
        });
        sheet.lies();
    }

    /** The die was turned over. */
    void flipped() {
        if (ours) one(book.die("flip"));
    }

    /** When a body broke up last, ms: of several at once one is heard. */
    private long went;

    /** A fallen body breaks up, a second and a half after it fell, and a small light leaves it (stage.Waves, gone). */
    void goes(String name, long now) {
        if (!ours || now - went < 150) return;
        went = now;
        one(book.alone(book.event("goes", b.waves().stuff(name), null)));
    }

    /** The interface says no: an order that cannot be given. */
    void refused() {
        if (ours) role("no");
        else SoundCue.sound(b, b.look.sound("miss", null), 0.8f);
    }

    private void role(String role) {
        one(book.role(b.look.sound(role, null), role, 1f));
    }

    private void one(SoundBook.Part p) {
        if (p != null) SoundCue.sound(b.player, p.event(), p.volume(), p.pitch());
    }
}
