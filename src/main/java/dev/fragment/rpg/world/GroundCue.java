package dev.fragment.rpg.world;

import com.hypixel.hytale.math.util.ChunkUtil;
import com.hypixel.hytale.protocol.BlockMaterial;
import com.hypixel.hytale.protocol.packets.world.ServerSetBlocks;
import com.hypixel.hytale.protocol.packets.world.SetBlockCmd;
import com.hypixel.hytale.server.core.asset.type.blocktype.config.BlockType;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.ChunkGrid;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Extras;
import dev.fragment.rpg.stage.Grounds;
import dev.fragment.rpg.stage.Stage;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

/**
 * Shows the players what the ground remembers (stage.Grounds): each cell that is something else now is sent to them as a
 * block change, and each that is itself again as the block that is really there. The world is never written: a change is the
 * packet the server itself sends for one (ServerSetBlocks to whoever has the section loaded; ChunkSystems, 0.8.3 sources),
 * made up here and sent to the fight's players only. So nothing has to be put back by a stopped fight, a stopped server or
 * the next start; a player who leaves the place and comes back is sent the true ground by the game, and what the fight
 * shows with the next refresh.
 *
 * <p>All of it is sent again every {@link #AGAIN} ms: a section the game sends anew (somebody broke a block in it, a
 * player walked back into its range, a second player joined) would show the true ground until then.
 *
 * <p>What the server knows is unchanged: its creatures stand on the true ground, and light falls as it did. A player's own
 * character is moved by their own machine, which takes the shown blocks for real: so the ground under a body stays at its
 * height (Grounds.plan), but for looks that move bodies on purpose.
 */
final class GroundCue implements Runner, Grounds.Floor {
    /** How often everything shown is sent again, ms. */
    static final long AGAIN = 2500;

    final Arena arena;
    private final World world;
    private final Supplier<List<PlayerRef>> viewers;
    private final Grounds.Lane lane;
    private final int floor;
    final Grounds state;
    /** What the players were last shown, by cell: a block's id, and how it is turned. */
    private final Map<Grounds.Cell, int[]> shown = new HashMap<>();
    private Cells cells;
    private long again;
    private boolean changed;
    /** Told every tick, before the ground is shown: what lives over it comes and goes with it (stage.Glows). */
    java.util.function.LongConsumer over;

    GroundCue(World world, Arena a, Grounds state, Supplier<List<PlayerRef>> viewers) {
        this.arena = a;
        this.world = world;
        this.viewers = viewers;
        this.state = state;
        lane = new Grounds.Lane(a.middle.x, a.middle.z, a.fx, a.fz, a.rx, a.rz);
        floor = (int) Math.floor(a.middle.y - 0.01);
    }

    // ---- told by the fight

    /** A GROUND cue: lay (a look, somewhere, so many rows), rows (so many are left), lift. */
    void play(Battle b, Cue c, long now) {
        switch (c.what) {
            case "lay" -> {
                Grounds.Place at = place(b, c);
                if (at != null) lay(c.asset, c.text, at, Double.isNaN(c.to) ? Grounds.rows(state.looks().get(c.text), b.of(c.unit).place.size()) : (int) c.to, Double.isNaN(c.from) ? 1 : c.from, feet(b), now);
            }
            case "rows" -> rows(c.asset, (int) c.to, now);
            case "lift" -> lift(c.asset, now);
            default -> Quiet.note("a ground cue the ground does not know: " + c.what);
        }
    }

    /**
     * Where a cue's look lies: spot (under the cue's unit), around (a ring clear of its body), rank (under its whole rank), side (under both of its side's ranks),
     * before (a line across the lane before its rank), line (from the unit to the other), ahead (a step and a half before the
     * unit), across (a short line there, across the lane), beside (beyond its side's farthest from the camera, between its ranks), front and back (under that rank of its side as it stands now; where nobody is left of it, where it stood).
     */
    static Grounds.Place place(Battle b, Cue c) {
        BattleUnit u = b.of(c.unit), to = b.of(c.other);
        if (u == null || u.place == null) return null;
        List<Stage.Seat> rank = new ArrayList<>(), side = new ArrayList<>(), gone = new ArrayList<>();
        dev.fragment.rpg.rules.UnitDef.Rank which = "front".equals(c.word) ? dev.fragment.rpg.rules.UnitDef.Rank.FRONT : "back".equals(c.word) ? dev.fragment.rpg.rules.UnitDef.Rank.BACK : u.row();
        for (BattleUnit o : b.all()) {
            if (o.place == null || o.unit.side != u.unit.side) continue;
            if (o.row() == which) gone.add(o.place);
            if (!o.live()) continue;
            side.add(o.place);
            if (o.row() == which) rank.add(o.place);
        }
        if (rank.isEmpty()) rank = gone;
        if (rank.isEmpty() && ("front".equals(c.word) || "back".equals(c.word))) return null;
        return place("front".equals(c.word) || "back".equals(c.word) ? "rank" : c.word == null ? "spot" : c.word, u.place, to == null ? null : to.place, rank, side);
    }

    static Grounds.Place place(String where, Stage.Seat u, Stage.Seat to, List<Stage.Seat> rank, List<Stage.Seat> side) {
        double f = Grounds.Foot.of(u).f();
        return switch (where) {
            case "around" -> {
                Grounds.Foot o = Grounds.Foot.of(u);
                yield new Grounds.Place(f, u.r(), f, u.r(), Math.max(o.along(), o.across()) + 1.1, 0);
            }
            case "rank" -> Grounds.Place.under(rank);
            case "side" -> Grounds.Place.under(side);
            case "ahead" -> Grounds.Place.spot(u.f() + (u.enemy() ? -1 : 1) * (u.size().nose() + 0.9), u.r());
            case "across" -> {
                double at = u.f() + (u.enemy() ? -1 : 1) * (u.size().nose() + 1.1), wide = u.size().halfWide() + 0.8;
                yield Grounds.Place.line(at, u.r() - wide, at, u.r() + wide);
            }
            case "beside" -> {
                double[] at = Extras.beside(side);
                yield Grounds.Place.spot(at[0], at[1]);
            }
            case "line" -> to == null ? null : Grounds.Place.line(f, u.r(), Grounds.Foot.of(to).f(), to.r());
            case "before" -> {                          // across the lane, a block and a half before the rank's foremost
                Grounds.Place all = Grounds.Place.under(rank);
                double at = u.enemy() ? all.f() - all.along() - 0.7 : all.f() + all.along() + 0.7;
                yield Grounds.Place.line(at, all.r() - all.across(), at, all.r() + all.across());
            }
            default -> Grounds.Place.spot(f, u.r());
        };
    }

    /** Who stands there; and of the band whoever has fallen as well, for it may be raised, and stood behind a wall that had not counted it (Dec 24). */
    static List<Grounds.Foot> feet(Battle b) {
        List<Grounds.Foot> out = new ArrayList<>();
        for (BattleUnit o : b.all()) if (o.place != null && (o.live() || !o.place.enemy())) out.add(Grounds.Foot.of(o.place));
        return out;
    }

    /** What a status leaves under whoever wears it, for as long as it is worn. */
    void left(Battle b, BattleUnit u, String word, long now) {
        String look = state.left(word);
        if (look != null && u.place != null) lay(key(b, u, word), look, Grounds.Place.spot(Grounds.Foot.of(u.place).f(), u.place.r()), 0, feet(b), now);
    }

    /** It stands in another seat now: what its statuses leave under it is there, and no longer where it stood. */
    void stands(Battle b, BattleUnit u, long now) {
        for (String word : List.copyOf(u.marks)) {
            String look = state.left(word);
            if (look == null || u.place == null) continue;
            if (!lay(key(b, u, word), look, Grounds.Place.spot(Grounds.Foot.of(u.place).f(), u.place.r()), 0, feet(b), now)) lift(key(b, u, word), now);
        }
    }

    void gone(Battle b, BattleUnit u, String word, long now) {
        if (state.left(word) != null) lift(key(b, u, word), now);
    }

    private static String key(Battle b, BattleUnit u, String word) {
        return word + "/" + (u.unit.side == 0 ? "party" : "foes") + b.all().indexOf(u);
    }

    // ---- the state, changed and shown

    boolean lay(String key, String look, Grounds.Place at, int rows, List<Grounds.Foot> feet, long now) {
        return lay(key, look, at, rows, 1, feet, now);
    }

    boolean lay(String key, String look, Grounds.Place at, int rows, double size, List<Grounds.Foot> feet, long now) {
        cells = new Cells(world);
        changed = true;
        return state.lay(key, look, at, rows, size, now, lane, this, feet);
    }

    void rows(String key, int rows, long now) {
        state.rows(key, rows, now);
        changed = true;
    }

    void lift(String key, long now) {
        state.lift(key, now);
        changed = true;
    }

    /** The fight is over: what stands up from the ground goes down for good. */
    void over(long now) {
        state.over(now);
        changed = true;
    }

    /** A scene's own eye looks (or not any more): what stands up from the ground is out of its way. */
    void scene(boolean on, long now) {
        if (on) state.low(now);
        else state.high(now);
        changed = true;
    }

    @Override
    public boolean run(long now) {
        if (over != null) over.accept(now);
        boolean all = now >= again;
        if (!changed && !all && !state.moving(now)) return true;
        changed = false;
        if (all) again = now + AGAIN;
        show(hidden ? Map.of() : state.at(now), all);
        return true;
    }

    private boolean hidden;

    /** What lies there is not seen (or again): the ground is shown as it is under it (SceneCue.bare). */
    void hides(boolean on) {
        hidden = on;
        changed = true;
    }

    /** The fight is stopped, or over: everybody is shown the ground that is there. */
    @Override
    public void drop() {
        state.clear();
        show(Map.of(), false);
    }

    /** Sends what differs from what was last sent (all: everything that is shown, for whoever has missed it). */
    private void show(Map<Grounds.Cell, String> now, boolean all) {
        cells = new Cells(world);
        Map<Grounds.Cell, List<SetBlockCmd>> bySection = new HashMap<>();
        for (Map.Entry<Grounds.Cell, String> e : now.entrySet()) {
            Grounds.Cell c = e.getKey();
            int[] block = block(e.getValue());
            int[] was = shown.get(c);
            if (block == null || !all && was != null && was[0] == block[0] && was[1] == block[1]) continue;
            shown.put(c, block);
            put(bySection, c, block[0], 0, block[1]);
        }
        shown.keySet().removeIf(c -> {
            if (now.containsKey(c)) return false;
            int id = cells.id(c.x(), c.y(), c.z());
            if (id >= 0) put(bySection, c, id, cells.filler(c.x(), c.y(), c.z()), cells.turned(c.x(), c.y(), c.z()));
            return true;
        });
        if (bySection.isEmpty()) return;
        for (Map.Entry<Grounds.Cell, List<SetBlockCmd>> e : bySection.entrySet()) {
            Grounds.Cell s = e.getKey();
            ServerSetBlocks packet = new ServerSetBlocks(ChunkGrid.MAIN_CHUNK_GRID_NETWORK_ID, s.x(), s.y(), s.z(), e.getValue().toArray(new SetBlockCmd[0]));
            for (PlayerRef p : viewers.get()) {
                if (p == null || !p.isValid() || !p.getChunkTracker().isLoaded(s.x(), s.y(), s.z())) continue;
                try {
                    p.getPacketHandler().writeNoCache(packet);
                } catch (RuntimeException ex) {
                    Quiet.once("showing the ground", ex);
                }
            }
        }
    }

    private static void put(Map<Grounds.Cell, List<SetBlockCmd>> to, Grounds.Cell c, int id, int filler, int turned) {
        to.computeIfAbsent(new Grounds.Cell(c.x() >> 5, c.y() >> 5, c.z() >> 5), k -> new ArrayList<>())
                .add(new SetBlockCmd((short) ChunkUtil.indexBlock(c.x(), c.y(), c.z()), id, (short) filler, (byte) turned));
    }

    /** A name of a look as a block: "" is air, "=x,y,z" the block that is really in that cell. Null if the game has none of that name. */
    private int[] block(String name) {
        if (name.isEmpty()) return new int[]{0, 0};
        if (name.charAt(0) == '=') {
            String[] w = name.substring(1).split(",");
            int x = Integer.parseInt(w[0]), y = Integer.parseInt(w[1]), z = Integer.parseInt(w[2]), id = cells.id(x, y, z);
            return id < 0 ? null : new int[]{id, cells.turned(x, y, z)};
        }
        int id = Cells.find(name);
        return id < 0 ? null : new int[]{id, 0};
    }

    // ---- the arena's own ground

    private static BlockType type(int id) {
        return id <= 0 ? null : BlockType.getAssetMap().getAsset(id);
    }

    /** A full block with nothing in it: no chest, no door, no part of something larger. */
    private boolean plain(int x, int y, int z) {
        BlockType t = type(cells.id(x, y, z));
        return t != null && t.isCubeDrawType() && t.getMaterial() == BlockMaterial.Solid && t.getBlockEntity() == null && cells.filler(x, y, z) == 0;
    }

    /** Nothing in the way: air, or what grows there and holds nothing. */
    private boolean open(int x, int y, int z) {
        int id = cells.id(x, y, z);
        if (id == 0) return true;
        BlockType t = type(id);
        return t != null && t.getMaterial() != BlockMaterial.Solid && t.getBlockEntity() == null && cells.filler(x, y, z) == 0 && !cells.wet(x, y, z);
    }

    @Override
    public int top(int x, int z) {
        for (int y = floor + 1; y >= floor - 1; y--) {
            if (plain(x, y, z)) return open(x, y + 1, z) ? y : NONE;
            if (!open(x, y, z)) return NONE;
        }
        return NONE;
    }

    @Override
    public boolean plant(int x, int z) {
        int y = top(x, z);
        return y != NONE && cells.id(x, y + 1, z) > 0;
    }
}
