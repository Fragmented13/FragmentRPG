package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

import java.util.LinkedHashSet;
import java.util.Set;

/** A fighter in the world: the rules' unit, the entity that plays it, its seat, and what its plate shows. */
final class BattleUnit {
    final Unit unit;
    /** The player's own character, in the first party seat. Everyone else is an NPC the fight spawns and holds. */
    final boolean player;
    /** How it looks and moves. A hero whose person could not be brought in gets the stand-in's (Battle.bringInOr). */
    Look.UnitLook look;
    /** Which of the band's people stands here; null for the player's own character, a creature, a stand-in. */
    Heroes.Person person;
    final Vector3d seat;
    /** The way it faces in its seat; a journey's bodies turn from the road to the fight and back. */
    float yaw;
    Ref<EntityStore> ref;
    /** Where it is drawn now: its seat, or on its way somewhere (a dash, a knock-back). */
    final Vector3d pos;
    /** Its seat in the lane, with its box at the scale the game gave it: what the camera, a stance and a step back are worked out from. */
    Stage.Seat place;
    /** Standing back for an attacker: it goes home when the attacker does. */
    boolean madeWay;
    /** What burns on over a hero who lies there (Fallen); null while they stand. */
    PieceCue spark;
    /** It has dug itself in (MOVE under): it stands as deep under the floor as it is tall. */
    boolean under;
    /** The rank it stands in on the stage once a form has moved it (MOVE cues; the rules are ahead of the stage), or null: its own. */
    dev.fragment.rpg.rules.UnitDef.Rank row;
    /** The way of a form it goes, or hangs or stands at the end of (MoveCue.Way); null: it is a body in its seat. */
    MoveCue.Way way;
    /** Where it is being slid to (MoveCue.Slide), the last one begun; null when it stands. */
    MoveCue.Slide slide;
    /** It turns about itself (MoveCue.Spin); null: it does not. */
    MoveCue.Spin spin;
    /** (FOES) How it comes in, till its seat is worked out: seat, runs; null: from the place of whoever brought it. */
    String comes;
    /** It has run or leapt to a target and has not gone home yet. */
    boolean struckOut;

    /** Its seat as the formation has it, where that is not {@link #place}: it stands somewhere else for now, or is not its own size. */
    Stage.Seat laid;
    /** Where it stands for now, {f, r}, or null for its seat; and how many times its own size it is. */
    double[] elsewhere;
    double grown = 1;

    /** It stands somewhere else for now ({f, r}; null: in its seat again), or is so many times its own size: its place is worked out anew. */
    void stands(double[] now, double size) {
        if (place == null) return;
        if (laid == null) laid = place;
        elsewhere = now;
        grown = size;
        if (now == null && size == 1) {
            place = laid;
            laid = null;
        } else {
            place = new Stage.Seat(now == null ? laid.f() : now[0], now == null ? laid.r() : now[1], laid.size().scaled(size), laid.enemy());
        }
    }

    /** Its side stands again: this is its seat now. */
    void seated(Stage.Seat s) {
        place = s;
        if (laid == null) return;
        laid = null;
        stands(elsewhere, grown);
    }

    /** The rank it stands in as the stage has it. */
    dev.fragment.rpg.rules.UnitDef.Rank row() {
        return row != null ? row : unit.rank;
    }

    // what its plate shows (PLATE cues keep it up to date)
    boolean plateShown = true;
    int shownHp;
    /** The party panel's lost part of the health bar, which drains down to shownHp. */
    double lossShown;
    /** What is drawn of that lost part right now, on its way down (an enemy's docked plate is redrawn whole). */
    double lossNow;
    double shownShield;
    /** The move an enemy has shown and whom it is aimed at (their names in the rules; null for none), and whether it is firing. */
    String intent, intentAt;
    boolean firing;
    final Set<String> marks = new LinkedHashSet<>();
    boolean down;
    /** When it last stood up again, by the server's clock: what is given to it then is seen as that (EffectCue). */
    long rose = -10_000;
    /** When a picture of what it is given was last stood round it (EffectCue): one at a time. */
    long given = -10_000;
    /** An enemy that has fallen: its docked plate is gone for good. */
    boolean fallen;
    /** It lies there dead, and will break into what it was made of when its body is taken away. */
    boolean dies;
    long removeAt = -1;

    BattleUnit(Unit unit, boolean player, Look.UnitLook look, Vector3d seat, float yaw) {
        this.unit = unit;
        this.player = player;
        this.look = look;
        this.seat = new Vector3d(seat);
        this.yaw = yaw;
        this.pos = new Vector3d(seat);
        this.shownHp = unit.hp;
        this.lossShown = unit.hp;
        this.lossNow = unit.hp;
    }

    /** The same body for another unit of the rules: the party's after a level, a night or a lost fight. */
    BattleUnit as(Unit now) {
        BattleUnit u = new BattleUnit(now, player, look, seat, yaw);
        u.person = person;
        u.ref = ref;
        u.pos.set(pos);
        u.place = place;
        u.down = down;
        u.clipped = clipped;
        return u;
    }

    /** (WOUNDS) How much of its health cannot come back in this fight, as its plate has been told ("wound 12"). */
    int wound() {
        for (String m : marks) if (m.startsWith(dev.fragment.rpg.stage.StagePlayer.WOUND)) return Integer.parseInt(m.substring(dev.fragment.rpg.stage.StagePlayer.WOUND.length()));
        return 0;
    }

    /** (FOES) The word of its trick, as its plate has been told ("Door: 3 hits"): the one word that starts with a capital; "" for none. */
    String trick() {
        for (String m : marks) if (!m.isEmpty() && Character.isUpperCase(m.charAt(0))) return m;
        return "";
    }

    boolean live() {
        return ref != null && ref.isValid();
    }

    /** Where its entity is to stand for its feet to be here: some bodies hang below their own origin (clips.json "lift"). */
    Vector3d origin(Vector3d feet) {
        return new Vector3d(feet).add(0, player ? 0 : look.lift(), 0);
    }

    /** Where its feet are at a spot of the arena, whose floor is so high: on it or, dug in, as far below it as the body is tall. */
    Vector3d feet(Vector3d spot, double floor) {
        return new Vector3d(spot.x, under ? floor - (place != null ? place.size() : look.box()).tall() - 0.2 : floor, spot.z);
    }

    /**
     * The nameplate over the unit: its name alone, so the eye can match it to its plate in the interface (P3.2: health,
     * the shown move and what is on it are on the docked plate now).
     */
    /** A clip of the fight has been played on it: its slots are the fight's (Battle.settleSoon). */
    boolean clipped;

    /** What hangs over it in a fight: a word for a moment, never its name, which stands on its plate at the screen's side (Dec 23). */
    String plate() {
        return !plateShown || down || word == null ? "" : word;
    }

    /** What hangs over it on the road, seen from some steps off (Signs): its name once they have met, a stranger's "?". */
    String sign;

    /** What it is called where the player reads it: a hero of the band by their own name, everyone else by the rules'. */
    String shown() {
        return person != null ? person.name() : unit.name;
    }

    /** What stands beside its name on its row: You, on the player's own; its style once it has one; one of the band's class; else Hero or Ally. */
    String calling() {
        if (player) return "You";
        if (unit.style != null) return unit.style.label;
        if (person != null) return person.cls();
        return unit.def.seat == dev.fragment.rpg.rules.UnitDef.Seat.HERO ? "Hero" : "Ally";
    }

    /**
     * A word that stands in the nameplate's place for a moment (NumberCue.over: "Miss" over an enemy, which the game
     * has no number for), and until when; null: its name.
     */
    String word;
    long wordUntil;

    /** An elite's affix as its plate's tag says it: Armoured, Swift, Regenerating, Vengeful, Splitting. */
    static String affix(dev.fragment.rpg.rules.Unit.Affix a) {
        String w = a.name().toLowerCase(java.util.Locale.ROOT);
        return Character.toUpperCase(w.charAt(0)) + w.substring(1);
    }

    /**
     * What is on it, for its plate's tag, with up to names of them by name: (2) Burn; Rally, Burn; Rally, Burn +1.
     * (1) Burn; Rally +1. A shield counts as one, with its size when it stands alone (Shield 8). Null for nothing.
     */
    String status(int names) {
        return status(names, null);
    }

    /** The words the stage gives an Omen on its maker's plate: "winds up 3", "winds up", "broken" (StagePlayer.tells). */
    static boolean omenWord(String mark) {
        return mark.startsWith("winds up") || mark.equals("broken");
    }

    /** status, leaving out one mark (Grudge's where the plate has no room for it). */
    String status(int names, String without) {
        java.util.List<String> all = new java.util.ArrayList<>();
        if (unit.affix != null) all.add(affix(unit.affix));          // an elite says what it is first (0.1.34)
        // an Omen's words come before the statuses, so the pips are never the part a short tag leaves out ("+1")
        for (String m : marks) if (!m.equals(without) && omenWord(m)) all.add(Character.toUpperCase(m.charAt(0)) + m.substring(1));
        // (R6) the Skald's pool leads her tag ("Verses 2"), so a short tag never leaves it out ("+1")
        for (String m : marks) if (!m.equals(without) && m.startsWith("verses ")) all.add(Character.toUpperCase(m.charAt(0)) + m.substring(1));
        for (String m : marks) if (!m.equals(without) && !omenWord(m) && !m.startsWith("verses ")) all.add(Character.toUpperCase(m.charAt(0)) + m.substring(1));
        if (shownShield >= 1) all.add(all.isEmpty() ? "Shield " + Math.round(shownShield) : "Shield");
        if (all.isEmpty()) return null;
        int shown = Math.min(Math.max(1, names), all.size());
        String text = String.join(", ", all.subList(0, shown));
        return all.size() > shown ? text + " +" + (all.size() - shown) : text;
    }
}
