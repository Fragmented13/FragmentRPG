package dev.fragment.rpg.world;

import org.joml.Vector3d;
import org.joml.Vector3i;

/** A place at a site: where one stands (feet) and which way one looks. reach: how near one must stand to use it. block: the block to press F on, or null for a zone. */
record Spot(String id, Vector3d at, float yaw, double reach, Vector3i block) { }
