package dev.fragment.rpg.world;

import org.joml.Vector3d;

import java.util.List;
import java.util.Map;

/**
 * What stands at a clearing and where everything is. stand, face: where the band stops and looks. foes: where each enemy
 * waits, doing what it does. things: what can be touched (chests, seams, ledges, wares, an event's speaker), and "noise:1"
 * and on: branches that snap underfoot. stations: by the night's task name, plus "trader", "pack", "dummy", "road".
 * seats: round the fire. ways: the mouths of a fork's ways, left to right, with what shows at each set by Sites.way.
 * fightAt, fightYaw: where a fight's middle lies and which way the band faces; its right, where the camera stands, is kept clear.
 * rooms: where what is the band's own goes in a camp (Camp.furnish); nobody walks there and nothing is touched there.
 */
record Site(String kind, String id, Vector3d stand, float face, List<Spot> foes, Map<String, Spot> things, Map<String, Spot> stations,
            List<Spot> seats, List<Spot> ways, Vector3d fightAt, float fightYaw, Map<String, Spot> rooms) {
    Site(String kind, String id, Vector3d stand, float face, List<Spot> foes, Map<String, Spot> things, Map<String, Spot> stations, List<Spot> seats, List<Spot> ways, Vector3d fightAt, float fightYaw) {
        this(kind, id, stand, face, foes, things, stations, seats, ways, fightAt, fightYaw, Map.of());
    }
}
