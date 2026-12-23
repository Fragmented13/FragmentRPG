package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.asset.type.itemanimation.config.ItemPlayerAnimations;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.foot.Folks;
import dev.fragment.rpg.land.Trail;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.function.BooleanSupplier;

/**
 * Stands everybody of the road on a real server with nobody there (LandCheck, -Dfragment.rpg.land=woods:21:folk): every stop of
 * rpg/folk.json is dressed, its people come in, somebody who is not there walks up to them, asks and answers in every way there
 * is, and all of it is looked at: who stands and in what model, whether each clip is one that body has, whether they stand on
 * ground and in no block, what each answer makes of them, and that nobody is left when the clearing is taken away. Time runs ten
 * times as fast as it does for a player. Lines "FOLKCHECK"; a line with a ! is a fault.
 */
final class FolkCheck {
    private FolkCheck() { }

    private static final long STEP = 100;

    private static void say(String f, Object... a) {
        RpgPlugin.get().info("FOLKCHECK " + f, a);
    }

    static CompletableFuture<Void> all(Realm r) {
        CompletableFuture<Void> all = CompletableFuture.completedFuture(null);
        int free = 1;
        while (Trail.CAMPS.contains(free) || Trail.FORKS.contains(free)) free++;
        for (Folks.Stop s : Folk.BOOK.stops()) {
            if (s.rows().isEmpty()) {
                say("%s: nobody. %s", s.key(), s.nobody());
                continue;
            }
            int at = s.key().equals("camp") ? Trail.CAMPS.getFirst() : free;
            all = all.thenCompose(v -> new One(r, s, at).run());
        }
        return all.thenRun(() -> say("DONE, %d stops", count()));
    }

    private static int count() {
        int n = 0;
        for (Folks.Stop s : Folk.BOOK.stops()) n++;
        return n;
    }

    /** One stop, from its dressing to its clearing. */
    private static final class One {
        final Realm r;
        final Folks.Stop stop;
        final int at;
        final List<String> said = new ArrayList<>(), wrong = new ArrayList<>();
        final Map<String, Integer> sounds = new java.util.TreeMap<>();
        long now = 1_000_000;
        Folk folk;
        Site site;
        Vector3d him = new Vector3d(), about;

        One(Realm r, Folks.Stop stop, int at) {
            this.r = r;
            this.stop = stop;
            this.at = at;
        }

        CompletableFuture<Void> run() {
            String[] k = stop.key().split(" ");
            return Sites.dress(r, at, k[0], k.length > 1 ? k[1] : null, null, List.of()).thenComposeAsync(s -> {
                site = SiteGaps.fill(r, r.clearings().get(at), s);
                folk = new Folk(r.world(), r, true, said::add, () -> now);
                Set<String> moods = new LinkedHashSet<>();
                for (Map.Entry<String, List<String>> e : stop.ends().entrySet()) moods.addAll(e.getValue());
                for (Folks.Row w : stop.rows()) for (String m : w.does().keySet()) if (!Set.of("wait", "near", "ask").contains(m)) moods.add(m);
                CompletableFuture<Void> all = meet();
                for (String m : moods) all = all.thenComposeAsync(v -> mood(m), r.world());
                return all;
            }, r.world()).thenComposeAsync(v -> {
                List<Folk.One> were = new ArrayList<>();
                for (Folk.Group g : folk.groups) were.addAll(g.who);
                folk.leave(at);
                for (Folk.One w : were) if (w.live()) wrong.add(w.row.who() + " is left behind");
                if (!sounds.isEmpty()) said.add("heard: " + sounds);
                say("%s: %s%s", stop.key(), String.join("; ", said), wrong.isEmpty() ? "" : " ! " + String.join(" ! ", wrong));
                return Sites.clear(r, at);
            }, r.world()).exceptionally(ex -> {
                say("%s ! %s", stop.key(), ex);
                return null;
            });
        }

        /** They come in, are looked at, see him come and are asked. */
        private CompletableFuture<Void> meet() {
            return in().thenComposeAsync(v -> {
                for (Folk.Group g : folk.groups) for (Folk.One w : g.who) look(w);
                return ticks(30);
            }, r.world()).thenComposeAsync(v -> {
                near(8);
                return ticks(12);
            }, r.world()).thenComposeAsync(v -> {
                List<String> m = new ArrayList<>();
                for (Folk.Group g : folk.groups) for (Folk.One w : g.who) {
                    m.add(w.row.who() + " " + w.does.mood());
                    if (OnFoot.flat(him, w.pos) > w.row.see()) continue;                      // the trader of a camp, from the fire
                    if (w.row.of("near") != null && !w.does.mood().equals("near")) wrong.add(w.row.who() + " did not see him come");
                    double side = Math.abs(Math.IEEEremainder(Realm.yaw(him.x - w.pos.x, him.z - w.pos.z) - w.yaw, 2 * Math.PI));
                    if (w.row.of("near") != null && w.row.turns().equals("body") && Double.isNaN(w.held) && side > 0.3) wrong.add(String.format("%s looks %.1f past him", w.row.who(), side));
                }
                said.add("he comes: " + String.join(", ", m));
                about = site.things().containsKey("speaker") ? site.things().get("speaker").at() : site.stations().containsKey("trader") ? site.stations().get("trader").at() : him;
                return ticks(12);
            }, r.world()).thenRunAsync(() -> {
                for (Folk.Group g : folk.groups) for (Folk.One w : g.who) if (w.row.of("ask") != null && stop.key().startsWith("event") && !w.does.mood().equals("ask")) wrong.add(w.row.who() + " does not know that he is asked");
                about = null;
            }, r.world());
        }

        /** They stand anew and are put in a mood. */
        private CompletableFuture<Void> mood(String m) {
            return in().thenComposeAsync(v -> {
                near(8);
                return ticks(4);
            }, r.world()).thenComposeAsync(v -> {
                for (Folk.Group g : folk.groups) for (Folk.One w : g.who) w.does.ends(m, now);
                return ticks(80);
            }, r.world()).thenRunAsync(() -> {
                List<String> s = new ArrayList<>();
                for (Folk.Group g : folk.groups) for (Folk.One w : g.who) {
                    List<Folks.Step> does = w.row.of(m);
                    if (does == null) continue;
                    boolean leaves = does.stream().anyMatch(q -> q.is().leaves());
                    s.add(w.row.who() + (w.live() ? String.format(" stands %.1f off", OnFoot.flat(w.home, w.pos)) : " has left"));
                    if (leaves == w.live()) wrong.add(m + ": " + w.row.who() + (leaves ? " should have left" : " should be there"));
                }
                if (!s.isEmpty()) said.add(m + ": " + String.join(", ", s));
            }, r.world());
        }

        private void near(double off) {
            Vector3d s = site.things().containsKey("speaker") ? site.things().get("speaker").at() : site.things().containsKey("keeper") ? site.things().get("keeper").at() : r.clearings().get(at).middle();
            him.set(s.x, s.y, s.z + off);
        }

        private CompletableFuture<Void> in() {
            him.set(r.clearings().get(at).middle()).add(-40, 0, 0);
            folk.stand(site, at);
            return until(() -> folk.standing() == stop.rows().size(), 120).thenAcceptAsync(ok -> {
                if (!ok) wrong.add(folk.standing() + " of " + stop.rows().size() + " could be stood");
            }, r.world());
        }

        private CompletableFuture<Void> ticks(int n) {
            int[] left = {n};
            return until(() -> left[0]-- <= 0, n + 5).thenAccept(v -> { });
        }

        /** Ticks until something holds: true; or so many times at most: false. */
        private CompletableFuture<Boolean> until(BooleanSupplier holds, int most) {
            CompletableFuture<Boolean> out = new CompletableFuture<>();
            tick(holds, most, out);
            return out;
        }

        private void tick(BooleanSupplier holds, int most, CompletableFuture<Boolean> out) {
            Compat.after(r.world(), () -> {
                try {
                    if (holds.getAsBoolean() || most <= 0) {
                        out.complete(most > 0);
                        return;
                    }
                    now += STEP;
                    folk.tick(r.world().getEntityStore().getStore(), now, STEP / 1000.0, him, about, (id, from, loud) -> sounds.merge(id.replace("SFX_Rpg_", ""), 1, Integer::sum));
                    tick(holds, most - 1, out);
                } catch (RuntimeException e) {
                    out.completeExceptionally(e);
                }
            }, 10);
        }

        /** Whether one stands as they should: on ground, in no block, in their own model, every clip one they have. */
        private void look(Folk.One w) {
            Store<EntityStore> store = r.world().getEntityStore().getStore();
            String who = w.row.who();
            if (!w.live()) return;
            ModelComponent m = store.getComponent(w.ref, ModelComponent.getComponentType());
            String model = m == null || m.getModel() == null ? "none" : m.getModel().getModelAssetId();
            said.add(String.format("%s in %s at %.1f %.1f, %.2f up", who, model, w.pos.x - r.clearings().get(at).middle().x, w.pos.z - r.clearings().get(at).middle().z, w.pos.y - r.clearings().get(at).middle().y));
            Cells c = new Cells(r.world());
            int x = (int) Math.floor(w.pos.x), y = (int) Math.floor(w.home.y + 0.01), z = (int) Math.floor(w.pos.z);
            if (!solid(c, x, y - 1, z)) wrong.add(who + " has no ground");
            if (!w.row.on() && (solid(c, x, y, z) || solid(c, x, y + 1, z))) wrong.add(who + " stands in " + Cells.name(solid(c, x, y, z) ? c.id(x, y, z) : c.id(x, y + 1, z)));
            if (m != null && m.getModel() != null && (m.getModel().getAnimationSetMap() == null || m.getModel().getAnimationSetMap().size() < 3) && !model.startsWith("Rpg_")) {
                said.add("(a stand-in without clips)");                                // tools/boot: the game's own models are not here
                return;
            }
            Set<String> clips = new LinkedHashSet<>();
            for (List<Folks.Step> does : w.row.does().values()) for (Folks.Step s : does) if (s.clip() != null) clips.add(s.clip());
            for (Folks.Step s : w.row.stir()) clips.add(s.clip());
            for (String q : clips) {
                Look.Clip k = Look.Clip.parse(q);
                ItemPlayerAnimations set = k.set() == null ? null : ItemPlayerAnimations.getAssetMap().getAsset(k.set());
                if (k.set() == null ? !ClipCue.worn(store, w.ref, k.name()) : set == null || !set.getAnimations().containsKey(k.name())) wrong.add(who + " has no clip " + q);
            }
        }

        private static boolean solid(Cells c, int x, int y, int z) {
            int id = c.id(x, y, z);
            return id > 0 && (c.kind(id) & Blocks.BODY) != 0;
        }
    }
}
