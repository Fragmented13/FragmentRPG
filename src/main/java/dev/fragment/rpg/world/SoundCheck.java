package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Blow;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * /rpg check 24 [group]: every sound of ours one after another, its name and what it is for on the ribbon and in the chat,
 * so that one sitting hears them all. "hits" plays whole blows as a fight puts them together (the swing, the contact, the
 * weight, what was hit, how it came out); every other group is the list's own (rpg/sounds.json), one event at a time.
 */
final class SoundCheck {
    private SoundCheck() { }

    /** One thing to hear: its name, what it is for, its sounds and when each plays (ms), and how long it takes. */
    record Line(String name, String what, List<SoundBook.Part> parts, List<Integer> at, int ms) { }

    /** The weapons in the order the check strikes with them, and what a voice would call each. */
    private static final Map<String, String> WEAPONS = new LinkedHashMap<>();

    static {
        WEAPONS.put("blade", "A blade");
        WEAPONS.put("axe", "An axe");
        WEAPONS.put("club", "A club");
        WEAPONS.put("fist", "A fist");
        WEAPONS.put("shield", "A shield");
        WEAPONS.put("claw", "Claws");
        WEAPONS.put("bite", "Teeth");
        WEAPONS.put("arrow", "An arrow");
    }

    private static final int GAP = 550;

    /** The groups there are: the whole blows first, then the list's own in its order. */
    static List<String> groups(SoundBook book) {
        List<String> out = new ArrayList<>(List.of("hits"));
        for (String id : book.order()) {
            String g = book.known(id).group();
            if (g.equals("hits")) g = "parts";
            if (!out.contains(g)) out.add(g);
        }
        return out;
    }

    /** What a group plays. */
    static List<Line> lines(SoundBook book, String group) {
        List<Line> out = new ArrayList<>();
        if (group.equals("hits")) {
            for (Map.Entry<String, String> w : WEAPONS.entrySet()) {
                boolean flies = w.getKey().equals("arrow");
                for (Blow.Result r : Blow.Result.values()) {
                    out.add(blow(book, Blow.sample("plain", r, r.ordinal() >= Blow.Result.HEAVY.ordinal(), !flies), w.getKey(), "flesh", w.getValue() + ", " + result(r), "on flesh"));
                }
            }
            for (String stuff : book.keys("stuffs")) {
                out.add(blow(book, Blow.sample("plain", Blow.Result.HEAVY, true, true), "axe", stuff, "On " + stuff, "an axe, a hard hit"));
            }
            for (String element : book.keys("elements")) {
                for (Blow.Result r : new Blow.Result[]{Blow.Result.LIGHT, Blow.Result.HEAVY, Blow.Result.CRIT}) {
                    out.add(blow(book, Blow.sample(element, r, r != Blow.Result.LIGHT, false), "spell", "flesh", element.substring(0, 1).toUpperCase(java.util.Locale.ROOT) + element.substring(1) + ", " + result(r), "a spell lands"));
                }
            }
            return out;
        }
        for (String id : book.order()) {
            SoundBook.Known k = book.known(id);
            if (!(k.group().equals("hits") ? "parts" : k.group()).equals(group)) continue;
            out.add(new Line(id.substring("SFX_Rpg_".length()).replace('_', ' '), k.what(), List.of(book.alone(id)), List.of(0), k.ms()));
        }
        return out;
    }

    private static String result(Blow.Result r) {
        return switch (r) {
            case MISS -> "a miss";
            case GRAZE -> "a graze";
            case LIGHT -> "a light hit";
            case HEAVY -> "a hard hit";
            case CRIT -> "a critical";
            case KILL -> "the last blow";
        };
    }

    /** A blow as a fight plays it: what comes before it, then it lands. */
    private static Line blow(SoundBook book, Blow x, String weapon, String stuff, String name, String what) {
        SoundBook.Make by = new SoundBook.Make(weapon, "flesh", false), to = new SoundBook.Make("fist", stuff, false);
        List<SoundBook.Part> parts = new ArrayList<>();
        List<Integer> at = new ArrayList<>();
        int hit = 260;
        SoundBook.Part swing = book.swing(x, by), past = x.result == Blow.Result.MISS ? book.past(x) : null, flies = book.flies(x, by);
        if (swing != null) {
            parts.add(swing);
            at.add(hit - book.lead(swing.event()));
        }
        if (flies != null) {
            parts.add(flies);
            at.add(0);
        }
        if (past != null) {
            parts.add(past);
            at.add(Math.max(0, hit - book.lead(past.event())));
        }
        int end = hit + 300;
        for (SoundBook.Part p : book.hit(x, by, to, 1)) {
            parts.add(p);
            at.add(hit);
            end = Math.max(end, hit + book.known(p.event()).ms());
        }
        return new Line(name, what, parts, at, end);
    }

    static String start(Checks.Run r, Store<EntityStore> store, Ref<EntityStore> ref, String arg) {
        SoundBook book = RpgPlugin.get().look().book();
        List<String> all = groups(book);
        String g = arg == null || arg.isBlank() ? "all" : arg.trim().toLowerCase(java.util.Locale.ROOT);
        if (!g.equals("all") && !all.contains(g)) return "/rpg check 24 [" + String.join(" | ", all) + "]: the sounds of a group one after another, or all of them.";
        Player p = store.getComponent(ref, Player.getComponentType());
        if (p == null) return "Could not find you as a player.";
        Kit kit = RpgPlugin.get().kit();
        BattleHud hud = new BattleHud(r.player, kit);
        r.hud = Checks.CheckHud.battle(p, r.player, hud);
        long t = 600;
        int n = 0;
        for (String group : g.equals("all") ? all : List.of(g)) {
            List<Line> lines = lines(book, group);
            r.at(t, () -> Checks.ask(r, group + ": " + lines.size() + " sounds"));
            t += 500;
            for (Line l : lines) {
                int no = ++n;
                long at = t;
                r.at(at, () -> {
                    UICommandBuilder cmd = new UICommandBuilder();
                    BattleHud.ribbon(cmd, kit, l.name(), l.what().length() > BattleHud.RIBBON_DIE ? l.what().substring(0, BattleHud.RIBBON_DIE) : l.what());
                    hud.send(cmd);
                    Checks.log(24, "%d %s: %s (%s)", no, l.name(), l.what(), l.parts());
                });
                for (int i = 0; i < l.parts().size(); i++) {
                    SoundBook.Part s = l.parts().get(i);
                    r.at(at + 200 + l.at().get(i), () -> SoundCue.sound(r.player, s.event(), s.volume(), s.pitch()));
                }
                t += 200 + Math.max(500, l.ms()) + GAP;
            }
        }
        int heard = n;
        r.at(t, () -> Checks.ask(r, heard + " sounds played. Which felt wrong, too loud, too quiet, or too often alike?"));
        return null;
    }
}
