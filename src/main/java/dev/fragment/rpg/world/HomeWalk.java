package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.GameMode;
import com.hypixel.hytale.protocol.MovementStates;
import com.hypixel.hytale.server.core.HytaleServer;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.inventory.InventoryComponent;
import com.hypixel.hytale.server.core.inventory.ItemStack;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.Universe;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.events.AllWorldsLoadedEvent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.home.HomeBook;
import dev.fragment.rpg.home.HomePlan;
import dev.fragment.rpg.rules.Unit;
import org.joml.Vector3d;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.TimeUnit;

/**
 * Home lived in by a player with no client, on a boot of the real server (tools/boot/boot_here.py homewalk). With
 * -Dfragment.rpg.homewalk=1 the robot goes home, walks to everything and everybody, falls off the edge, goes out through the gate,
 * loses a journey, and is home again with a stone on the path and the ship nearer; then it goes back to its own world. With =2, on
 * the same world after the server was started again, it finds the home as it left it, wins a journey, and sees the ship tied up and
 * the first thing on the shelf. Without the property nothing of this runs.
 */
final class HomeWalk {
    static final String ASK = "fragment.rpg.homewalk";
    private static final long TICK = 50, LIMIT_MS = Long.getLong("fragment.rpg.limit", 420_000);
    private static final double SPEED = 7;

    private final RpgPlugin plugin;
    private final Robot bot = new Robot(new UUID(0x4652414752504700L, 8L), "Homer");
    private final JourneyCheck legs;
    private final boolean second = "2".equals(System.getProperty(ASK));
    private final long began = System.currentTimeMillis();
    private World own;
    private int step, reached, wanted, lost;
    private long since = began, busy;
    private boolean done;
    private final Deque<String> goals = new ArrayDeque<>();
    private String goal;
    private List<Vector3d> way = List.of();
    private int wayAt;

    private HomeWalk(RpgPlugin plugin) {
        this.plugin = plugin;
        legs = new JourneyCheck(plugin, bot);
    }

    private static void say(String f, Object... a) {
        RpgPlugin.get().info("HOMECHECK " + f, a);
    }

    static void start(RpgPlugin plugin) {
        plugin.getEventRegistry().register(AllWorldsLoadedEvent.class, e -> plugin.getTaskRegistry().schedule(() -> new HomeWalk(plugin).run(), 2, TimeUnit.SECONDS));
    }

    private void run() {
        plugin.speed(bot.id, 2);
        plugin.getEventRegistry().registerGlobal(com.hypixel.hytale.event.EventPriority.LAST, com.hypixel.hytale.server.core.event.events.player.PlayerConnectEvent.class,
                e -> e.setWorld(Universe.get().getDefaultWorld()));
        bot.join().whenComplete((p, ex) -> {
            if (ex != null || p == null) {
                say("FAILED: the robot could not join: %s %s", ex, bot.closed);
                finish();
                return;
            }
            plugin.getTaskRegistry().scheduleAtFixedRate(this::turn, 1500, TICK, TimeUnit.MILLISECONDS);
        });
    }

    private void finish() {
        if (done) return;
        done = true;
        say("quiet: %s", Quiet.report().replace('\n', ';'));
        plugin.getTaskRegistry().schedule(() -> HytaleServer.get().shutdownServer(), 1500, TimeUnit.MILLISECONDS);
    }

    private void fail(String f, Object... a) {
        say("FAILED at step " + step + ": " + f, a);
        finish();
    }

    private void turn() {
        if (done) return;
        if (bot.closed != null || System.currentTimeMillis() - began > LIMIT_MS) {
            fail("%s", bot.closed != null ? "sent away: " + bot.closed : "the time is up");
            return;
        }
        Ref<EntityStore> ref = bot.ref.getReference();
        if (ref == null || !ref.isValid()) return;
        World w = ref.getStore().getExternalData().getWorld();
        w.execute(() -> {
            try {
                if (!done && ref.isValid()) act(ref.getStore(), ref, w, System.currentTimeMillis());
            } catch (RuntimeException e) {
                e.printStackTrace();
                fail("%s", e);
            }
        });
    }

    private void next(long now) {
        step++;
        since = now;
    }

    private String hands(Store<EntityStore> store, Ref<EntityStore> ref) {
        InventoryComponent.Hotbar hb = Hotbars.hotbar(store, ref);
        StringBuilder s = new StringBuilder();
        for (short i = 0; hb != null && i < hb.getInventory().getCapacity(); i++) {
            ItemStack k = hb.getInventory().getItemStack(i);
            if (k != null && !k.isEmpty()) s.append(i + 1).append(' ').append(k.getItemId()).append("; ");
        }
        return "holds " + (s.isEmpty() ? "nothing" : s) + " mode " + store.getComponent(ref, Player.getComponentType()).getGameMode();
    }

    private String go(Store<EntityStore> store, Ref<EntityStore> ref, World w, String... words) {
        return Homes.go(plugin, store, ref, bot.ref, w, words, true);
    }

    private void act(Store<EntityStore> store, Ref<EntityStore> ref, World w, long now) {
        if (now < busy) return;
        Vector3d me = new Vector3d(store.getComponent(ref, TransformComponent.getComponentType()).getPosition());
        Home in = Homes.of(w);
        HomeBook book = Homes.book(bot.id);
        switch (step) {
            case 0 -> {                                         // in its own world, with its own things and its own mode
                own = w;
                Hotbars.hotbar(store, ref).getInventory().setItemStackForSlot((short) 2, new ItemStack("Weapon_Sword_Iron", 1));
                Player.setGameMode(ref, GameMode.Creative, store);
                say("in its own world %s at %.1f %.1f %.1f: %s; home open: %s, runs in the book: %d", w.getName(), me.x, me.y, me.z, hands(store, ref), Homes.on(), book.runs().size());
                if (second && (!Homes.on() || book.runs().size() != 1)) {
                    fail("the server was started again: home should be open, with one run in the book");
                    return;
                }
                go(store, ref, w, "on");
                String why = go(store, ref, w);
                if (why != null) fail("refused: %s", why);
                next(now);
            }
            case 1 -> {                                         // home: everything it shows, then a walk to all of it
                if (in == null || now - since < 4000) return;
                say("home after %.1f s: stage %d, %d steps to go, %d stones, %d people, %s; at %.1f %.1f %.1f", (now - since) / 1000.0, in.stage(), in.left(), in.laid(), in.people.all().size(), hands(store, ref), me.x, me.y - HomeBlocks.GROUND, me.z);
                HomeCheck.look(in, second ? "again" : "first");
                if (second) {
                    step = 6;
                    since = now;
                    return;
                }
                for (HomePeople.Body b : in.people.all()) goals.add("person:" + b.is.who());
                goals.add("fire");
                goals.addAll(in.plan.goals(in.stage()).keySet());
                goals.add("arrive");
                wanted = goals.size();
                next(now);
            }
            case 2 -> {
                if (in == null) {
                    fail("no longer at home");
                    return;
                }
                if (goal == null) {
                    if (goals.isEmpty()) {
                        say("walked to %d of %d places and people", reached, wanted);
                        synchronized (bot.at) {                 // over the edge
                            bot.at.set(40, HomeBlocks.GROUND - Home.DEEP - 4, 6);
                        }
                        bot.move(new MovementStates(), null);
                        busy = now + 2500;
                        next(now);
                        return;
                    }
                    goal = goals.poll();
                    way = HomeCheck.way(in, new Cells(w), me, place(in, goal));
                    wayAt = 0;
                    if (way.isEmpty()) {
                        say("FAILED: no way to %s from %.1f %.1f %.1f", goal, me.x, me.y - HomeBlocks.GROUND, me.z);
                        goal = null;
                    }
                    return;
                }
                if (walk(me)) {
                    reached++;
                    busy = now + (goal.startsWith("person:") ? 1500 : 600);
                    HomePeople.Body b = goal.startsWith("person:") ? in.people.of(goal.substring(7)) : null;
                    goal = null;
                    if (b != null && (b.is.who().equals("Cobb") || b.is.who().equals("Barnaby"))) ask(in, b, me);
                }
            }
            case 3 -> {                                         // it fell: is it back at the gate?
                double d = Math.hypot(me.x - 0.5, me.z + 13.5);
                if (d > 4 || me.y < HomeBlocks.GROUND) {
                    if (now - since > 8000) fail("fell and was not put back: at %.1f %.1f %.1f", me.x, me.y, me.z);
                    return;
                }
                say("fell off the edge and stands at the gate again");
                way = List.of(new Vector3d(0.5, 0, -16), new Vector3d(0.5, 0, -20), new Vector3d(1, 0, -24));
                wayAt = 0;
                next(now);
            }
            case 4 -> {                                         // out through the gate, and on along the road until the land is made
                OnFoot o = Journeys.get(bot.id);
                if (o != null) {
                    say("through the gate and on a journey after %.1f s: %s", (now - since) / 1000.0, o.where());
                    next(now);
                    return;
                }
                if (in != null) walk(me);
                if (now - since > 120_000) fail("no journey began");
            }
            case 5 -> {                                         // a journey lost
                OnFoot o = Journeys.get(bot.id);
                if (o != null) {
                    if (o.state == OnFoot.State.FIGHT) loses(now);
                    else legs.drive(o, store, ref, now);
                    return;
                }
                if (in == null) {
                    if (Realm.of(w) == null && now - since > 3000) fail("the journey ended somewhere else: %s", w.getName());
                    return;
                }
                step = 7;
                since = now;
                say("the journey is over and it is home: at %.1f %.1f %.1f, %s", me.x, me.y - HomeBlocks.GROUND, me.z, hands(store, ref));
            }
            case 6 -> {                                         // the second time: near the last stop at once, and won
                OnFoot o = Journeys.get(bot.id);
                if (o == null && in != null && !sent) {
                    if (!met) {                                 // somebody who only stands about is asked along: they walk to the fire and sit down
                        HomePeople.Body b = asks == null ? null : in.people.of(asks);
                        if (b == null) for (HomePeople.Body x : in.people.all()) if (!x.still() && !x.walks() && HomePeople.line(x.is, "asked") != null) b = x;
                        if (b == null) {
                            say("nobody stands about to be asked along");
                            met = true;
                            return;
                        }
                        if (asks == null) {
                            asks = b.is.who();
                            way = HomeCheck.way(in, new Cells(w), me, place(in, "person:" + asks));
                            wayAt = 0;
                        }
                        if (now - since > 90_000) fail("%s was asked along and never sat down: %s at %s, walks %s", asks, b.is.does(), b.at, b.walks());
                        if (!said && walk(me)) {
                            said = true;
                            ask(in, b, me);
                        }
                        if (!said || b.walks() || !b.is.does().equals("sit")) return;
                        say("%s was asked along and sits at the fire at %.1f %.1f after %.1f s; %d people here, the four: %s", asks, b.at.x, b.at.z, (now - since) / 1000.0, in.people.all().size(), in.people.all().stream().filter(x -> x.is.does().equals("sit")).map(x -> x.is.who()).toList());
                        met = true;
                    }
                    sent = true;
                    String why = Journeys.go(plugin, store, ref, bot.ref, w, new String[]{"jump", "3", "3", "3"});
                    if (why != null) {
                        fail("refused: %s", why);
                        return;
                    }
                    since = now;
                    return;
                }
                if (o != null) {
                    if (o.state == OnFoot.State.FIGHT) wins(now);
                    else legs.drive(o, store, ref, now);
                    lost = -1;
                    return;
                }
                if (in == null || lost == 0) return;
                since = now;
                step = 7;
                say("the journey is won and it is home: at %.1f %.1f %.1f, %s", me.x, me.y - HomeBlocks.GROUND, me.z, hands(store, ref));
            }
            case 7 -> {                                         // what the run has brought
                if (in == null) {
                    fail("no longer at home");
                    return;
                }
                if (now - since < 20_000 || in.building()) return;
                if (second && shelf == 0) {                         // whoever has their lost thing back stands at the shelf with the keeper
                    if (book.waits() == null) {
                        fail("a won run and nobody at the shelf");
                        return;
                    }
                    shelf = now;
                    whose = book.waits();
                    way = HomeCheck.way(in, new Cells(w), me, place(in, "person:" + whose));
                    wayAt = 0;
                    say("to the shelf, where %s stands: %d steps", whose, way.size());
                }
                if (second && whose != null) {
                    walk(me);
                    if (book.waits() != null && now - shelf > 40_000) fail("nobody spoke at the shelf");
                    if (book.waits() != null || now - shelf < 35_000) return;
                    say("%s was listened to at the shelf", whose);
                    whose = null;
                }
                if (!second) say("walked: %s, asked were %s", book.band(), book.asked());
                say("settled: stage %d, %d steps to go, %d stones, on the shelf %s, hour %.1f, %d people", in.stage(), in.left(), in.laid(), book.brought(), in.hour(), in.people.all().size());
                HomeCheck.look(in, second ? "won" : "lost");
                boolean right = second ? in.stage() == 2 && in.laid() == 2 && book.brought().size() == 1 : in.stage() == 1 && in.left() == 1 && in.laid() == 1 && !book.runs().getFirst().won() && book.band().containsAll(book.asked()) && book.asked().size() == 2;
                if (!right) {
                    fail("that is not what one run %s should leave", second ? "lost and one won" : "lost");
                    return;
                }
                String why = go(store, ref, w, "back");
                if (why != null) fail("refused: %s", why);
                next(now);
            }
            case 8 -> {                                         // its own world, its own things, and nothing left behind
                if (w != own) {
                    if (now - since > 20_000) fail("the way back did not open");
                    return;
                }
                if (now - since < 4000) return;
                say("back in %s at %.1f %.1f %.1f: %s", w.getName(), me.x, me.y, me.z, hands(store, ref));
                next(now);
            }
            case 9 -> {
                if (now - since < (long) (Home.EMPTY_S * 1000) + 12_000 && !(Homes.all().isEmpty() && Realm.all().isEmpty() && Universe.get().getWorlds().size() == 1)) return;
                say("after %.0f s: %d homes and %d lands open, worlds: %s, a journey saved: %s", (now - since) / 1000.0, Homes.all().size(), Realm.all().size(), Universe.get().getWorlds().keySet(), FootSaves.any(bot.id));
                say("DONE after %.0f s", (now - began) / 1000.0);
                finish();
            }
            default -> { }
        }
    }

    /** Where a goal of the walk lies. */
    private static Vector3d place(Home h, String goal) {
        if (goal.startsWith("person:")) for (HomePeople.Body b : h.people.all()) if (b.is.who().equals(goal.substring(7))) return new Vector3d(b.at);
        HomePlan.Goal g = h.plan.goals(h.stage()).get(goal);
        if (g != null) return new Vector3d(g.x(), g.y() + HomeBlocks.GROUND, g.z());
        HomePlan.Spot s = h.plan.spot(goal);
        return new Vector3d(s.x(), s.y() + HomeBlocks.GROUND, s.z());
    }

    /** Since when it is on its way to the shelf, and who stands there with something. */
    private long shelf;
    private String whose;
    /** The second journey was asked for: once, however long a look at everything took; and before it somebody was asked along. */
    private boolean sent, met, said;
    private String asks;

    /** Turns to somebody and presses F. */
    private void ask(Home in, HomePeople.Body b, Vector3d me) {
        bot.yaw = Realm.yaw(b.at.x - me.x, b.at.z - me.z);
        bot.move(new MovementStates(), null);
        in.later(700, () -> {
            in.use(bot.ref);
            say("F before %s: asked along are now %s", b.is.who(), in.book.asked());
        });
    }

    /** One step along its way; true at its end. */
    private boolean walk(Vector3d me) {
        while (wayAt < way.size() && OnFoot.flat(me, way.get(wayAt)) < 0.35) wayAt++;
        if (wayAt >= way.size()) return true;
        Vector3d to = way.get(wayAt);
        double dx = to.x - me.x, dz = to.z - me.z, d = Math.hypot(dx, dz), n = Math.min(d, SPEED * TICK / 1000.0);
        double x = me.x + dx / d * n, z = me.z + dz / d * n, y = Feet.floor(bot.ref.getReference().getStore().getExternalData().getWorld(), x, me.y, z, 1.3, 3);
        synchronized (bot.at) {
            bot.at.set(x, Double.isNaN(y) ? me.y : y, z);
        }
        bot.yaw = Realm.yaw(dx, dz);
        MovementStates m = new MovementStates();
        m.walking = true;
        m.running = true;
        bot.move(m, null);
        return false;
    }

    /** Its band hardly stands and only guards. */
    private void loses(long now) {
        Battle b = Battles.get(bot.id);
        if (b == null || b.state != Battle.State.CHOOSING || b.fight == null) return;
        if (b.flipDie >= 0) {
            b.flip(false);
            return;
        }
        if (b.fight.asks() == dev.fragment.rpg.rules.Fight.Ask.CHOICE) {
            b.choice(b.fight.choice().wise());
            return;
        }
        if (b.fight.asks() == dev.fragment.rpg.rules.Fight.Ask.ONRUSH) b.fight.onrush(false);
        for (Unit u : b.fight.party) if (u.hp > 1) u.hp = 1;
        b.order(dev.fragment.rpg.rules.Order.guard());
        if (++lost % 8 == 1) say("loses: order %d, %s", lost, b.fight.party.stream().map(u -> u.name + " " + u.hp).toList());
        busy = now + 150;
    }

    private void wins(long now) {
        Battle b = Battles.get(bot.id);
        if (b == null || b.state != Battle.State.CHOOSING || b.fight == null) return;
        if (b.flipDie >= 0) {
            b.flip(false);
            return;
        }
        if (b.fight.asks() == dev.fragment.rpg.rules.Fight.Ask.CHOICE) {
            b.choice(b.fight.choice().wise());
            return;
        }
        String why = b.winNow();
        if (why != null) say("could not win now: %s", why);
        busy = now + 400;
    }
}
