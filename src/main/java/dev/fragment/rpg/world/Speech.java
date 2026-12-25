package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Saying;
import dev.fragment.rpg.stage.Story;
import dev.fragment.rpg.stage.Voice;

import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * What anybody says, on one player's screen: one line at a time, with the speaker's face and name, in the fight and on foot
 * ({@link SpeechHud}). The one way in for whoever has something to say is {@link #say}; the story's lines come with times of
 * their own ({@link #lay}). Everything runs on the thread of the world the player is in.
 */
final class Speech {
    private static final Map<UUID, Speech> ALL = new ConcurrentHashMap<>();
    /** The caption comes up from so many units under its place, a step a tick. On the road it is another one, in the road's own hand. */
    private static final int[] RISE = {14, 5, 0};

    private final PlayerRef player;
    private final Saying saying = new Saying();
    private SpeechHud hud;
    /** The world the caption's HUD was put into: another world's client has none. */
    private Store<EntityStore> in;
    private Voice.Said shown;
    private boolean more, foot;
    private int step = RISE.length;

    private Speech(PlayerRef player) {
        this.player = player;
    }

    static Speech of(PlayerRef player) {
        return ALL.computeIfAbsent(player.getUuid(), id -> new Speech(player));
    }

    static Speech get(UUID player) {
        return ALL.get(player);
    }

    /**
     * This one says this: at once, or as soon as whoever is speaking is done. who: one of the band by name, the keeper, or anybody else (then
     * the name alone). ms: how long it stays; 0 for as long as it takes to read. What the story still had to say makes way.
     */
    void say(String who, String line, int ms) {
        long now = System.currentTimeMillis();
        Voice.Said on = saying.at(now);
        saying.cut(now);
        saying.lay(new Voice.Said(Voice.Kind.BARK, who, null, line, null, ms > 0 ? ms : reads(line), "say", on == null ? now : Math.min(on.end(), now + 2500) + 150));
        Voices v = Voices.get(player.getUuid());
        if (v != null) v.voice.takes(who, now, ms > 0 ? ms : reads(line));
    }

    /** A talk of the story's outside a journey, one line after another from now on: how long it takes, ms. What was still to be said makes way; "you" is the player. */
    long talk(List<Story.Speech> lines, String you) {
        long now = System.currentTimeMillis(), at = now + 150;
        saying.cut(now);
        for (Story.Speech l : lines) {
            int ms = reads(l.text());
            saying.lay(new Voice.Said(Voice.Kind.TALK, l.who().equals("you") ? you : l.who(), null, l.text(), null, ms, "talk", at));
            at += ms + 250;
        }
        return at - now;
    }

    private static int reads(String line) {
        Story.Pace p = Story.defaults().pace;
        return p.read() + p.letter() * line.length();
    }

    void lay(List<Voice.Said> all) {
        saying.lay(all);
    }

    void lay(Voice.Said one) {
        saying.lay(one);
    }

    /** What has not begun by now never comes. */
    void cut(long now) {
        saying.cut(now);
    }

    /** A scene of this length was passed over: what waits for its end comes sooner. */
    void sooner(long now, long ms) {
        saying.sooner(now, ms);
    }

    /** Nothing more is said. */
    void clear() {
        saying.clear();
    }

    /** The player has read a line of a talk and wants the next: how much sooner that comes, in ms; 0 if there was none to pass over. */
    long next(long now) {
        Voice.Said on = saying.at(now);
        return on == null || on.kind() != Voice.Kind.TALK ? 0 : saying.next(now);
    }

    /** Does somebody speak, or is a line to come? */
    boolean busy() {
        return !saying.empty();
    }

    /** Who speaks now, by name, or null. */
    Voice.Said speaks(long now) {
        return saying.at(now);
    }

    /** A question is open: a talk waits where it is. ms: since the last call. */
    void hold(long now, long ms) {
        saying.hold(now, ms);
    }

    /** Something else has the screen (the map, a page): no caption stands over it. */
    private boolean hushed;

    /** ... ms: since the last tick. What is said in passing is not heard then; the keeper's word and a talk wait for it ({@link Saying#waits}). */
    void hush(boolean on, long now, long ms) {
        hushed = on;
        if (on) saying.waits(now, Math.max(0, ms));
    }

    /** Every tick: the line whose time has come shows, the one that is over goes. onFoot: the player walks (the caption then keeps clear of what his hand can do). */
    void tick(Store<EntityStore> store, long now, boolean onFoot) {
        Voice.Said s = hushed ? null : saying.at(now);
        boolean on = s != null && saying.goesOn(now) && s.kind() == Voice.Kind.TALK;
        if (s == shown && on == more && step >= RISE.length && (s == null || foot == onFoot)) return;
        boolean moved = foot != onFoot;
        foot = onFoot;
        if (s == null) {
            if (shown == null || hud == null) return;
            shown = null;
            more = false;
            step = RISE.length;
            UICommandBuilder cmd = new UICommandBuilder();
            SpeechHud.shown(cmd, false, foot);
            hud.send(cmd);
            return;
        }
        if (!stands(store)) return;
        UICommandBuilder cmd = new UICommandBuilder();
        if (s != shown || on != more || moved) {
            if (shown == null) step = 0;            // it comes up; one line after another only changes
            if (s != shown && RpgPlugin.get() != null) {
                RpgPlugin.get().info("says %s: %s", s.by(), s.text());
                Look look = RpgPlugin.get().look();
                if (look != null && look.ours()) SoundCue.role(player, look, "says", null, (float) Math.pow(2, look.book().speaks(s.by()) / 12));      // a small note of his own, so that one hears who it is
            }
            shown = s;
            more = on;
            if (foot) SpeechHud.onRoad(cmd, line(s, on));
            else SpeechHud.line(cmd, line(s, on));
            if (step >= RISE.length) {
                SpeechHud.at(cmd, foot, 0);
                if (moved) SpeechHud.shown(cmd, true, foot);
            }
        }
        if (step < RISE.length) {
            SpeechHud.at(cmd, foot, RISE[step]);
            if (step++ == 0) SpeechHud.shown(cmd, true, foot);
        }
        hud.send(cmd);
    }

    /** The caption's HUD is in the world the player is in. */
    private boolean stands(Store<EntityStore> store) {
        if (hud != null && in == store) return true;
        Ref<EntityStore> me = player.getReference();
        Player p = me == null || !me.isValid() || me.getStore() != store ? null : store.getComponent(me, Player.getComponentType());
        if (p == null) return false;
        hud = new SpeechHud(player);
        in = store;
        shown = null;
        p.getHudManager().addCustomHud(player, hud);
        return true;
    }

    private static SpeechHud.Line line(Voice.Said s, boolean more) {
        Story story = Story.defaults();
        Story.Hero h = story.hero(s.by());
        boolean his = s.by().equals(story.keeper) || s.by().equals(story.found);
        RpgPlugin plugin = RpgPlugin.get();
        return new SpeechHud.Line(s.by(), h != null ? h.colour() : his ? story.colour : SpeechHud.INK, h == null ? null : h.cls(), face(s.by(), h, his, plugin == null ? null : plugin.kit(), plugin == null ? null : plugin.look()),
                s.tag(), s.text(), his, h != null && h.name().equals(SLATE), more);
    }

    /** Whoever writes what she says. */
    static final String SLATE = "Linnet";

    /** A speaker's picture: the keeper's own, a hero's portrait where the kit has one, else the mark of their class. */
    static String face(String who, Story.Hero h, boolean his, Kit kit, Look look) {
        if (his || kit == null) return SpeechHud.KEEPER;
        if (kit.has("Face_" + Kit.key(who))) return Kit.path("Face_" + Kit.key(who));
        String mark = h == null || look == null ? null : look.classFace(h.cls());
        return Kit.path(mark != null && kit.has(mark) ? mark : "Face_Mage");
    }

    /** The journey or the fight is over: the caption goes with it. */
    void close(Store<EntityStore> store) {
        ALL.remove(player.getUuid(), this);
        saying.clear();
        SpeechHud was = hud;
        hud = null;
        if (was == null || in != store) return;
        Ref<EntityStore> me = player.getReference();
        Player p = me == null || !me.isValid() || me.getStore() != store ? null : store.getComponent(me, Player.getComponentType());
        if (p == null) return;
        try {
            p.getHudManager().removeCustomHud(player, SpeechHud.KEY);
        } catch (RuntimeException e) {
            Quiet.once("taking the caption away", e);
        }
    }
}
