package dev.fragment.rpg.world;

import org.joml.Vector3d;

import java.util.List;
import java.util.Map;

/**
 * Where everything of a stop is on its clearing. stand, face: where the band stops and looks. foes: where each enemy waits, doing what
 * it does. things: what can be touched (chests, seams, ledges, wares, an event's speaker). stations: by the night's task name, plus
 * "trader", "pack", "dummy", "road". seats: round the fire. ways: the mouths of a fork's ways, left to right. fightAt, fightYaw: where a
 * fight's middle lies and which way the band faces.
 */
record Site(String kind, String id, Vector3d stand, float face, List<Spot> foes, Map<String, Spot> things, Map<String, Spot> stations,
            List<Spot> seats, List<Spot> ways, Vector3d fightAt, float fightYaw) { }
