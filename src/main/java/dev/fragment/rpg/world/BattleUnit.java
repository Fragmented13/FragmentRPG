package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Unit;
import org.joml.Vector3d;

import java.util.LinkedHashSet;
import java.util.Set;

/** A fighter in the world: the rules' unit, the entity that plays it, its seat, and what its plate shows. */
final class BattleUnit {
    final Unit unit;
    /** The player's own character, in the first party seat. Everyone else is an NPC the fight spawns and holds. */
    final boolean player;
    final Look.UnitLook look;
    final Vector3d seat;
    final float yaw;
    Ref<EntityStore> ref;
    /** Where it is drawn now: its seat, or on its way somewhere (a dash, a knock-back). */
    final Vector3d pos;

    // what its plate shows (PLATE cues keep it up to date)
    boolean plateShown = true;
    int shownHp;
    /** The party panel's lost part of the health bar, which drains down to shownHp. */
    double lossShown;
    double shownShield;
    String intent;
    final Set<String> marks = new LinkedHashSet<>();
    boolean down;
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
    }

    boolean live() {
        return ref != null && ref.isValid();
    }

    /** The plate's one line: name, health, the shown move, what is on it. */
    String plate() {
        if (!plateShown || down) return "";
        StringBuilder b = new StringBuilder(unit.name).append("  ").append(shownHp).append('/').append(unit.maxHp);
        if (shownShield >= 1) b.append(" +").append(Math.round(shownShield));
        if (intent != null) b.append("  [").append(intent).append(']');
        for (String m : marks) b.append("  ").append(Character.toUpperCase(m.charAt(0))).append(m.substring(1));
        return b.toString();
    }
}
