package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.foot.Song;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.RoadBook;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;

/**
 * The Singing Stones as they are played (foot.Song has the rules of it). Five tall stones, each with a colour and a note of its own
 * and a sign of so many marks as it has in the row, so that neither ears nor eyes for colours are needed; before each a broad plate.
 * A stone that sings burns: its marks and its plate turn from clay to crystal, a short light of its colour stands over it, and its note
 * comes from where it stands. What a tune was worth rises out of the ground in the middle.
 */
final class Ring extends PlaceGame {
    /** The colours, stone by stone: how its marks look while it is silent and while it sings (both whole blocks of the game's), its light and its note. */
    static final String[] SILENT = {"Soil_Clay_Red", "Soil_Clay_Green", "Rock_Runic_Blue_Brick", "Soil_Clay_Pink", "Soil_Clay_White"},
            SINGING = {"Rock_Crystal_Red_Block", "Rock_Crystal_Green_Block", "Rock_Crystal_Cyan_Block", "Rock_Crystal_Pink_Block", "Rock_Crystal_White_Block"},
            LIGHT = {"Rpg_Stone_Red", "Rpg_Stone_Green", "Rpg_Stone_Blue", "Rpg_Stone_Pink", "Rpg_Stone_White"},
            STEP = {"Rpg_Stone_Step_Red", "Rpg_Stone_Step_Green", "Rpg_Stone_Step_Blue", "Rpg_Stone_Step_Pink", "Rpg_Stone_Step_White"};
    static final String NOTE = "SFX_Rpg_Stone_Note_", ALL = "SFX_Rpg_Stone_All", WRONG = "SFX_Rpg_Stone_Wrong", RISE = "SFX_Rpg_Stone_Rise",
            HUM = "Rpg_Stone_Hum", GIFT = "Rpg_Stone_Gift", CHEST = "Furniture_Human_Ruins_Chest_Small";
    /** Half a plate, blocks. How long a note burns, and all of them at once, ms. From a tune's last note to the answer, and from that to what it was worth. */
    private static final double HALF = 1.5;
    private static final long BURNS = 620, TOGETHER = 1500, ANSWER = 520, GIVES = 1250, LIES = 4200, CALLS = 1700;

    final Song song;
    private final Spot round, gift;
    private final Spot[] plates = new Spot[Song.STONES];
    /** The marks in each stone, and the middle of each plate: {x, y, z} each. */
    private final List<List<int[]>> marks = new ArrayList<>();
    private final long[] until = new long[Song.STONES];
    private final boolean[] burns = new boolean[Song.STONES], under = new boolean[Song.STONES];
    private int verse = -1;
    /** Something is on its way (the answer, the hum): nothing is asked of him until then. */
    private long busy, calls;
    private boolean wrong, high;
    private Runner lies;

    Ring(OnFoot o, Site site, Site raw) {
        super(o, site, raw);
        song = new Song(o.seed * 31 + o.journey.where().passed());
        round = site.things().get("round");
        gift = site.things().get("gift");
        Cells c = new Cells(o.world);
        for (int i = 0; i < plates.length; i++) {
            plates[i] = site.things().get("plate:" + (i + 1));
            marks.add(plates[i] == null || raw == null ? List.of() : find(c, plates[i], SILENT[i], SINGING[i]));
        }
    }

    /** The cells of a colour within a few steps of a plate: the marks of its stone and the middle of the plate itself. */
    private static List<int[]> find(Cells c, Spot plate, String silent, String singing) {
        List<int[]> out = new ArrayList<>();
        int a = Cells.find(silent), b = Cells.find(singing), px = (int) Math.floor(plate.at().x), py = (int) Math.floor(plate.at().y + 0.01), pz = (int) Math.floor(plate.at().z);
        for (int x = px - 5; x <= px + 5; x++) for (int z = pz - 5; z <= pz + 5; z++) for (int y = py - 1; y <= py + 12; y++) {
            int id = c.id(x, y, z);
            if (id > 0 && (id == a || id == b)) out.add(new int[]{x, y, z});
        }
        return out;
    }

    @Override
    void step(Store<EntityStore> store, Journey.Place p) {
        int open = 0;
        while (open < p.things().size() && p.things().get(open).open()) open++;
        if (open == verse) return;
        verse = open;
        if (open >= p.things().size()) song.of(0);
        else song.of(RoadBook.defaults().places.get("stones").things().get(open).notes());
        bandWaits();
    }

    @Override
    void tick(Store<EntityStore> store, Ref<EntityStore> me, Journey.Place p, long now, double dt, Vector3d at) {
        for (int i = 0; i < burns.length; i++) if (burns[i] && now >= until[i]) burn(i, false);
        if (now < busy) return;
        if (song.state() == Song.State.REST && verse < p.things().size() && round != null && now >= calls && !over(at, round, 1.9)) {
            calls = now + CALLS;                                    // a ring runs out over the round plate: this is where one stands
            shows(store, me, STEP[4], round.at().x, round.at().y + 0.03, round.at().z);
        }
        int plate = -1;
        for (int i = 0; i < plates.length; i++) if (over(at, plates[i], HALF)) plate = i;
        int was = song.on();
        Song.Out out = song.tick(dt, plate, over(at, round, 1.9));
        if (song.on() != was) {                                     // the plate he stands on burns, whatever is asked of him
            if (was >= 0) under(was, false);
            if (song.on() >= 0) under(song.on(), true);
        }
        if (out.sings() >= 0) {
            wrong = false;
            sing(store, me, out.sings(), now);
        }
        if (out.turn()) {
            for (int i = 0; i < plates.length; i++) ring(store, me, i);
            o.heard.role("raise");
            o.log("the stones have sung %d notes: his turn", song.notes());
        }
        if (out.right()) sing(store, me, out.steps(), now);
        if (out.wrong()) hum(store, me, out.steps(), now);
        else if (out.whole()) answer(store, me, p, now);
    }

    /** One stone sings. */
    private void sing(Store<EntityStore> store, Ref<EntityStore> me, int i, long now) {
        burn(i, true);
        until[i] = now + BURNS;
        Vector3d head = head(i);
        shows(store, me, LIGHT[i], head.x, plates[i] == null ? head.y : plates[i].at().y, head.z);
        ring(store, me, i);
        sounds(store, me, NOTE + (i + 1), head.x, head.y, head.z, 1f);
    }

    /** Its colour runs out over its plate. */
    private void ring(Store<EntityStore> store, Ref<EntityStore> me, int i) {
        if (plates[i] != null) shows(store, me, STEP[i], plates[i].at().x, plates[i].at().y + 0.03, plates[i].at().z);
    }

    /** The middle of a stone's marks, or over its plate where it has none. */
    private Vector3d head(int i) {
        Vector3d m = new Vector3d();
        int n = 0;
        for (int[] c : marks.get(i)) if (plates[i] != null && c[1] >= plates[i].at().y) {
            m.add(c[0] + 0.5, c[1] + 0.5, c[2] + 0.5);
            n++;
        }
        return n > 0 ? m.mul(1.0 / n) : plates[i] == null ? new Vector3d(site.fightAt()) : new Vector3d(plates[i].at()).add(0, 1.5, 0);
    }

    /** A wrong plate: a low hum, everything goes dark and the snow slides; the rules count it. */
    private void hum(Store<EntityStore> store, Ref<EntityStore> me, int i, long now) {
        o.log("the wrong stone (%d) after %d of %d", i + 1, song.walked(), song.notes());
        song.again();
        wrong = true;
        for (int k = 0; k < burns.length; k++) {
            if (burns[k]) burn(k, false);
            Vector3d h = head(k);
            shows(store, me, HUM, h.x, h.y, h.z);
        }
        Vector3d mid = middle();
        sounds(store, me, WRONG, mid.x, mid.y + 1, mid.z, 1f);
        later(now, 700, () -> {
            busy = 0;
            o.slips();
        });
    }

    /** The tune was walked back whole: they all answer at once, and what it was worth comes up in the middle. */
    private void answer(Store<EntityStore> store, Ref<EntityStore> me, Journey.Place p, long now) {
        Journey.Thing t = p.things().get(verse);
        o.log("the tune of %d notes is walked back whole", song.notes());
        later(now, ANSWER, () -> {
            long then = System.currentTimeMillis();
            Vector3d mid = middle();
            for (int k = 0; k < burns.length; k++) {
                burn(k, true);
                until[k] = then + TOGETHER;
                Vector3d h = head(k);
                shows(store, me, LIGHT[k], h.x, plates[k] == null ? h.y : plates[k].at().y, h.z);
                ring(store, me, k);
            }
            sounds(store, me, ALL, mid.x, mid.y + 1.5, mid.z, 1f);
            sounds(store, me, RISE, mid.x, mid.y + 0.5, mid.z, 1f);
            shows(store, me, GIFT, mid.x, mid.y, mid.z);
            rise(true);
            later(then, GIVES, () -> {
                busy = 0;
                o.takes(t.id());
            });
        });
    }

    /** Does something in so many ms, and asks nothing of him until then; not at all when the place is left before. */
    private void later(long now, long ms, Runnable what) {
        busy = now + 60_000;
        o.runners.add(t -> {
            if (gone) return false;
            if (t < now + ms) return true;
            what.run();
            return false;
        });
    }

    private Vector3d middle() {
        return new Vector3d(gift != null ? gift.at() : site.fightAt());
    }

    /** A plinth comes up in the middle of the ring, in two steps, with a chest on it; or it goes down again. */
    private void rise(boolean up) {
        if (raw == null || gift == null || up == high) return;
        high = up;
        int x = (int) Math.floor(gift.at().x), y = (int) Math.floor(gift.at().y + 0.01), z = (int) Math.floor(gift.at().z);
        String stone = Cells.name(Math.max(0, new Cells(o.world).id(x, y - 1, z)));
        if (!up) {
            Sites.put(o.realm, raw, List.of(new int[]{x, y + 1, z}, new int[]{x, y, z}), "", null);
            return;
        }
        long from = System.currentTimeMillis();
        o.runners.add(new Runner() {
            int done;

            @Override
            public boolean run(long now) {
                if (gone || !high) return false;
                if (done < 2 && OnFoot.flat(o.band.members.get(o.band.mine).pos, gift.at()) < 1.3) return true;       // not under his feet
                int step = (int) Math.min(3, (now - from) / 260);
                while (done < step) {
                    done++;
                    if (done == 1) Sites.put(o.realm, raw, List.of(new int[]{x, y, z}), stone, null);
                    if (done == 2) Sites.put(o.realm, raw, List.of(new int[]{x, y + 1, z}), CHEST, null);
                    if (done == 3) Sites.put(o.realm, raw, List.of(new int[]{x, y + 1, z}), CHEST, "OpenWindow");
                }
                return done < 3;
            }
        });
        lies = now -> {                                             // it lies there for a while, then the ground has it back
            if (gone || lies == null) return false;
            if (now < from + LIES) return true;
            rise(false);
            return false;
        };
        o.runners.add(lies);
    }

    private void burn(int i, boolean on) {
        burns[i] = on;
        paint(i, false, on);
        if (!under[i]) paint(i, true, on);
    }

    private void under(int i, boolean on) {
        under[i] = on;
        if (!burns[i]) paint(i, true, on);
    }

    /** A stone's marks, or the middle of its plate, take the colour that burns or the one that does not. */
    private void paint(int i, boolean plate, boolean on) {
        if (raw == null || plates[i] == null) return;
        List<int[]> cells = new ArrayList<>();
        for (int[] c : marks.get(i)) if (c[1] < Math.floor(plates[i].at().y + 0.01) == plate) cells.add(c);
        if (!cells.isEmpty()) Sites.put(o.realm, raw, cells, on ? SINGING[i] : SILENT[i], null);
    }

    @Override
    String line(Journey.Place p) {
        if (verse >= p.things().size()) return null;
        if (System.currentTimeMillis() < busy) return wrong ? "That was the wrong stone." : "They answer!";
        return switch (song.state()) {
            case SINGS -> "Listen and look: the stones sing.";
            case HIS -> "Your turn: walk the tune. " + song.walked() + " of " + song.notes();
            case REST -> wrong ? "The round plate sings it to you again." : verse == 0 ? "Stand on the round plate: they will sing." : p.ask();
        };
    }

    @Override
    String status(Journey.Place p) {
        if (p.meter() > 0) return p.meter() + " of " + p.meterMax() + " wrong notes. One more wakes the dead.";
        return null;
    }

    @Override
    String[] hint(Journey.Place p, Vector3d at) {
        if (verse >= p.things().size() || song.state() != Song.State.REST || round == null || OnFoot.flat(at, round.at()) > 5) return null;
        Journey.Thing t = p.things().get(verse);
        return new String[]{t.name() + ", " + song.notes() + " notes", t.touch()};
    }

    @Override
    Vector3d goes(Journey.Place p, Vector3d at, boolean well) {
        if (System.currentTimeMillis() < busy) return null;
        if (song.state() == Song.State.REST) return round == null ? null : round.at();
        if (song.state() != Song.State.HIS) return null;
        int to = song.wants();
        if (!well) to = (to + 1) % plates.length == song.on() ? (to + 2) % plates.length : (to + 1) % plates.length;
        return plates[to] == null ? null : plates[to].at();
    }

    /** The place is over: what is still on its way does nothing any more. */
    private boolean gone;

    @Override
    void remove(Store<EntityStore> store) {
        for (int i = 0; i < burns.length; i++) {
            if (burns[i] || under[i]) {
                paint(i, false, false);
                paint(i, true, false);
            }
            burns[i] = under[i] = false;
        }
        if (high) rise(false);
        gone = true;
        o.band.call(store);
    }
}
