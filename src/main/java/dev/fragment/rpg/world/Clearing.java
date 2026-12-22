package dev.fragment.rpg.world;

import org.joml.Vector3d;

/** One stop on a land's road. yawIn: the way one faces coming in; yawOut: the way on. half: level blocks from the middle to the edge. */
record Clearing(int index, Vector3d middle, float yawIn, float yawOut, int half) { }
