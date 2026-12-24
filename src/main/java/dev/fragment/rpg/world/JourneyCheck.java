package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.MovementStates;
import com.hypixel.hytale.server.core.HytaleServer;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.inventory.InventoryComponent;
import com.hypixel.hytale.server.core.inventory.ItemStack;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.events.AllWorldsLoadedEvent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.foot.Stops;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Asks;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.TimeUnit;

/**
 * A journey that drives itself, in a boot with no client (the PC's VM): -Dfragment.rpg.journey=&lt;words of /rpg journey&gt;. A
 * Robot joins the world, asks for a journey, walks its road by the client's own packets, strikes, is seen, chooses by the same keys
 * and clicks, spends the night, and goes home; every step is logged by the journey itself. fragment.rpg.until: a day and a stop to
 * reach (2.2; or a land too, 3.1.1), after which it goes home, sees that all of its own is back, and the server stops. fragment.rpg.whole=1: it plays its
 * fights to their end, an evolved spell first (GROWTH). Without the property nothing of this runs.
 */
final class JourneyCheck {
    static final String ASK = "fragment.rpg.journey", UNTIL = "fragment.rpg.until", WHOLE = "fragment.rpg.whole";
    /** -Dfragment.rpg.plays=well, badly, or leave: how it plays a place with a game of its own (the stones, the fox); leave: it walks out at once. */
    private static final String PLAYS = System.getProperty("fragment.rpg.plays", "well");
    /** -Dfragment.rpg.learns=talks, hurry or walks: how it goes to those of the band who have something to learn, every time ({@link #learns}); without it each in turn. */
    private static final List<String> LEARNS = List.of("walks", "talks", "hurry");
    private static final int LEARN = LEARNS.indexOf(System.getProperty("fragment.rpg.learns", ""));
    /** -Dfragment.rpg.stray=true: at every step the robot first walks on past what waits for so long, as a player does who has missed it. */
    private static final boolean STRAYS = Boolean.getBoolean("fragment.rpg.stray");
    /** Where it goes home: a day and a stop (2.2) of the first land, or a land, a day and a stop (3.1.1). */
    private static final int END = java.util.Arrays.stream(System.getProperty(UNTIL, "2.2").split("\\.")).mapToInt(Integer::parseInt).reduce(0, (a, b) -> 100 * a + b)
            + (System.getProperty(UNTIL, "2.2").chars().filter(c -> c == '.').count() < 2 ? 10_000 : 0);
    private static final long STRAY_MS = 7000;
    private static final long TICK = 50, LIMIT_MS = Long.getLong("fragment.rpg.limit", 140_000);

    static final UUID ROBOT = new UUID(0x4652414752504700L, 7L);

    private final RpgPlugin plugin;
    private final Robot bot;
    /** How it fights: whole (an evolved spell first), or two orders of its own and then the fight is won at once; quick: won at the first turn; loses: it only guards, its band at one health. */
    boolean whole = Boolean.getBoolean(WHOLE) || "1".equals(System.getProperty(WHOLE)), quick, loses;
    /** Which answer it gives an event, and which way it goes at a place (Trials); -1: the first that may be taken. */
    int answer = -1;
    /** How much faster than a player it goes where nothing is near (Trials). */
    double pace = 1;
    private final long began = System.currentTimeMillis();
    private OnFoot was;
    private boolean asked, leaving, done;
    private boolean back;
    private long busy, told;
    private int orders, picks;
    /** Every second pack is crept up to, beginning with the first (Trials set it to have the next one walked into). */
    int meets;
    private final Set<String> stations = new HashSet<>();
    private String touched;
    private List<Vector3d> way = List.of();
    private int wayAt;
    private String wayTo = "";
    private World home;
    private String strays = "";
    private long strayUntil;
    private double strayFar;

    private JourneyCheck(RpgPlugin plugin) {
        this(plugin, new Robot(ROBOT, "Robot"));
    }

    /** The one who plays a journey for this robot, a step at a call (drive): what the trials walk with. */
    JourneyCheck(RpgPlugin plugin, Robot bot) {
        this.plugin = plugin;
        this.bot = bot;
    }

    private static void say(String f, Object... a) {
        RpgPlugin.get().info("JOURNEYCHECK " + f, a);
    }

    static void start(RpgPlugin plugin) {
        plugin.getEventRegistry().register(AllWorldsLoadedEvent.class, e -> plugin.getTaskRegistry().schedule(() -> new JourneyCheck(plugin).run(), 2, TimeUnit.SECONDS));
    }

    private void run() {
        plugin.speed(bot.id, 2);
        // the server's hub would take a newcomer in: the robot stays in the world that is the default
        plugin.getEventRegistry().registerGlobal(com.hypixel.hytale.event.EventPriority.LAST, com.hypixel.hytale.server.core.event.events.player.PlayerConnectEvent.class,
                e -> e.setWorld(com.hypixel.hytale.server.core.universe.Universe.get().getDefaultWorld()));
        bot.join().whenComplete((p, ex) -> {
            if (ex != null || p == null) {
                say("FAILED: the robot could not join: %s %s", ex, bot.closed);
                for (Throwable t = ex; t != null; t = t.getCause()) for (int i = 0; i < Math.min(2, t.getStackTrace().length); i++) say("  at %s", t.getStackTrace()[i]);
                finish();
                return;
            }
            say("the robot has joined after %d ms", System.currentTimeMillis() - began);
            plugin.getTaskRegistry().scheduleAtFixedRate(this::turn, 1500, TICK, TimeUnit.MILLISECONDS);
        });
    }

    private void finish() {
        if (done) return;
        done = true;
        synchronized (bot.sent) {
            say("packets it was sent: %s", bot.sent);
        }
        say("quiet: %s", Quiet.report().replace('\n', ';'));
        plugin.getTaskRegistry().schedule(() -> HytaleServer.get().shutdownServer(), 1500, TimeUnit.MILLISECONDS);
    }

    private void turn() {
        if (done) return;
        if (bot.closed != null) {
            say("FAILED: the robot was sent away: %s", bot.closed);
            finish();
            return;
        }
        if (System.currentTimeMillis() - began > LIMIT_MS) {
            say("the time is up at %s", was == null ? "no journey" : was.where() + ", step " + was.journey.step() + ", " + was.state);
            finish();
            return;
        }
        Ref<EntityStore> ref = bot.ref.getReference();
        if (ref == null || !ref.isValid()) return;
        World w = ref.getStore().getExternalData().getWorld();
        w.execute(() -> {
            try {
                if (!done && ref.isValid()) act(ref.getStore(), ref, w);
            } catch (RuntimeException e) {
                say("FAILED: %s", e);
                e.printStackTrace();
                finish();
            }
        });
    }

    private void act(Store<EntityStore> store, Ref<EntityStore> ref, World w) {
        long now = System.currentTimeMillis();
        if (now < busy) return;
        OnFoot o = Journeys.get(bot.id);
        if (o != null && now > told) {
            told = now + 10_000;
            Vector3d p = store.getComponent(ref, TransformComponent.getComponentType()).getPosition();
            say("at %.1f %.1f %.1f, clearing %d, %s, step %s, %d teleports unanswered", p.x, p.y, p.z, o.atClearing(), o.state, o.journey.step(), bot.ref.getTeleportAckTracker().isEmpty() ? 0 : 1);
        }
        if (!asked) {
            asked = true;
            home = w;
            Hotbars.hotbar(store, ref).getInventory().setItemStackForSlot((short) 2, new ItemStack("Weapon_Sword_Iron", 1));
            String[] words = System.getProperty(ASK).isBlank() || System.getProperty(ASK).equals("1") ? new String[0] : System.getProperty(ASK).split("[ ,]+");
            say("at home in %s, mode %s; asks /rpg journey %s", w.getName(), store.getComponent(ref, Player.getComponentType()).getGameMode(), String.join(" ", words));
            String why = Journeys.go(plugin, store, ref, bot.ref, w, words);
            if (why != null) {
                say("FAILED: refused: %s", why);
                finish();
            }
            return;
        }
        if (leaving) {
            Home end = Homes.of(w);                 // with home open a journey ends there: from there the robot asks the way back
            if (end != null && !back && end.has(bot.id)) {
                back = true;
                say("the journey ended at the Near End; asks /rpg home back: %s", Homes.go(plugin, store, ref, bot.ref, w, new String[]{"back"}, true));
            }
            if (w != home) return;
            leaving = false;
            busy = now + 1500;
            plugin.getTaskRegistry().schedule(() -> home.execute(() -> {
                InventoryComponent.Hotbar hb = Hotbars.hotbar(store, ref);
                ItemStack s = hb == null ? null : hb.getInventory().getItemStack((short) 2), first = hb == null ? null : hb.getInventory().getItemStack((short) 0);
                say("home again: slot 3 holds %s, slot 1 %s, mode %s, a journey saved: %s, lands open %d", s == null ? "nothing" : s.getItemId(), first == null || first.isEmpty() ? "nothing" : first.getItemId(),
                        store.getComponent(ref, Player.getComponentType()).getGameMode(), FootSaves.any(bot.id), Realm.all().size());
                say("DONE after %.1f s", (System.currentTimeMillis() - began) / 1000.0);
                finish();
            }), 1500, TimeUnit.MILLISECONDS);
            return;
        }
        if (o == null) {
            if (Journeys.waits(bot.id)) return;         // between two lands
            if (was != null) {
                say("the journey has ended by itself");
                leaving = true;
            }
            return;
        }
        if (was != o) say("on foot after %.1f s, mode %s", (now - began) / 1000.0, store.getComponent(ref, Player.getComponentType()).getGameMode());
        was = o;
        Journey.Where at = o.journey.where();
        if (o.state == OnFoot.State.WALK && 10_000 * at.land() + 100 * at.day() + at.stop() >= END) {
            say("reached %s after %.1f s: goes home", o.where(), (now - began) / 1000.0);
            leaving = true;
            o.stop(store, "The robot goes home.");
            return;
        }
        drive(o, store, ref, now);
    }

    /** One look at the journey and what a player would do now: a step on the road, an order, a choice. On the land's thread. */
    void drive(OnFoot o, Store<EntityStore> store, Ref<EntityStore> ref, long now) {
        if (now < busy) return;
        switch (o.state) {
            case FIGHT -> fights(now);
            case ASK -> chooses(o, now);
            case TELL -> {                          // what came of it is on the screen: a click says it is read, as a player's does
                busy = now + 450;
                o.click(true, null);
            }
            case WALK -> walks(o, store, ref, now);
            default -> { }
        }
    }

    /** Two orders of its own in every fight, the first aimed by a real order, then the fight is won at once. */
    private void fights(long now) {
        Battle b = Battles.get(bot.id);
        if (b == null || b.state != Battle.State.CHOOSING || b.fight == null) return;
        if (b.flipDie >= 0) {
            b.flip(false);
            return;
        }
        if (b.fight.asks() == Fight.Ask.CHOICE) {       // (GROWTH)
            b.choice(b.fight.choice().wise());
            return;
        }
        busy = now + 150;
        if (loses) {
            for (Unit u : b.fight.party) if (u.hp > 1) u.hp = 1;
            if (b.fight.asks() == Fight.Ask.ONRUSH) b.fight.onrush(false);
            b.order(Order.guard());
            return;
        }
        if (whole && !quick) {
            whole(b);
            return;
        }
        if (++orders % 3 == 0 || quick) {
            String why = b.winNow();
            if (why != null) say("could not win now: %s", why);
            return;
        }
        Unit u = b.fight.waiting();
        if (b.fight.asks() == Fight.Ask.ONRUSH) b.fight.onrush(false);
        for (int i = 0; i < 5; i++) {
            Skill s = Input.skillAt(u, i);
            if (s == null || s.kind != Skill.Kind.ATTACK) continue;
            Unit aim = null;
            for (Unit f : b.fight.foes) if (f.hp > 0 && b.fight.problem(Order.skill(s, s.target == Skill.Target.ALL ? null : f)) == null) aim = f;
            if (aim == null) continue;
            String why = b.order(Order.skill(s, s.target == Skill.Target.ALL ? null : aim));
            say("%s orders %s on %s%s", u.name, s.name, aim.name, why == null ? "" : ": " + why);
            if (why == null) return;
        }
        b.order(Order.guard());
    }

    /** (GROWTH) One order of a fight played whole: an evolved spell it has cast least, where the rules let it go, else any move, else a guard. */
    private void whole(Battle b) {
        Fight f = b.fight;
        Unit u = f.waiting();
        if (f.asks() == Fight.Ask.ONRUSH) f.onrush(false);
        if (f.asks() != Fight.Ask.ORDER) return;        // (what that set off asks something first)
        List<Skill> moves = new ArrayList<>(u.kit);
        if (u.sig != null) moves.add(u.sig);
        moves.sort(java.util.Comparator.comparingInt(s -> (s.label().equals(s.name) ? 1000 : 0) + cast.getOrDefault(u.name + s.label(), 0)));
        List<Unit> aims = new ArrayList<>();
        aims.add(null);
        aims.addAll(f.foes);
        aims.addAll(f.party);
        for (Skill s : moves) {
            for (Unit t : aims) {
                Order o = Order.skill(s, t);
                if (f.quickProblem(o) != null && f.problem(o) != null) continue;
                cast.merge(u.name + s.label(), 1, Integer::sum);
                String why = b.order(o);
                say("%s casts %s%s%s%s", u.name, s.label(), s.label().equals(s.name) ? "" : " (" + s.name + ")", t == null ? "" : " on " + t.name, why == null ? "" : ": " + why);
                return;
            }
        }
        b.order(Order.guard());
    }

    private final java.util.Map<String, Integer> cast = new java.util.HashMap<>();

    private void chooses(OnFoot o, long now) {
        busy = now + 450;
        picks++;
        boolean page = Roadside.page(o.look, o.asking.what) != null;
        int n = o.asking.what.choices().size(), c = first(o.asking.what);
        if (answer >= 0 && o.journey.step() == Journey.Step.EVENT && o.asking.what.choices().get(answer % n).open()) c = answer % n;
        o.key(c);
        if (!page) o.click(true, null);         // on the bar a click takes what is raised; on a page the same key does, the next time round
    }

    /** The first choice that answers the question and may be taken: an evolution's first ones only turn its page to another spell. */
    static int first(Asks what) {
        int n = what.choices().size(), i = 0;
        while (i < n && (!what.choices().get(i).open() || Roadside.turns(what.page(), i))) i++;
        return Math.min(i, n - 1);
    }

    private void walks(OnFoot o, Store<EntityStore> store, Ref<EntityStore> ref, long now) {
        if (o.learners.free()) {
            learns(o, store, new Vector3d(store.getComponent(ref, TransformComponent.getComponentType()).getPosition()), now);
            return;
        }
        if (o.cursor() || o.at() == null) return;
        Site s = o.at();
        Vector3d me = new Vector3d(store.getComponent(ref, TransformComponent.getComponentType()).getPosition());
        if (STRAYS && o.guide.next() != null && o.guide.next().kind() != dev.fragment.rpg.foot.Next.Kind.LEARN && !o.guide.next().kind().out() && o.guide.next().kind() != dev.fragment.rpg.foot.Next.Kind.FORK) {
            String step = o.guide.next().kind() + " at clearing " + o.guide.next().clearing();
            Clearing c = o.realm.clearings().get(Math.min(o.realm.clearings().size() - 1, o.guide.next().clearing()));
            double past = o.guide.at() == null ? 0 : o.guide.at().steps() - o.guide.road().steps(c.index()) - c.half();
            if (!step.equals(strays)) {
                strays = step;
                strayUntil = 0;
                strayFar = 0;
            }
            if (past > -6 && strayUntil == 0) strayUntil = now + STRAY_MS;
            if (strayUntil > now) {
                strayFar = Math.max(strayFar, past);
                go(o, store, me, new Vector3d(c.middle().x - Math.sin(c.yawOut()) * 60, c.middle().y, c.middle().z - Math.cos(c.yawOut()) * 60), 6, false);
                return;
            }
            if (strayUntil > 0) {
                say("strayed past %s: never more than %.1f blocks beyond its edge (10 at the most is right)", step, strayFar);
                strayUntil = -1;
            }
        }
        switch (o.journey.step()) {
            case WALK -> {
                Vector3d to = s.fightAt();
                boolean pack = o.journey.ahead().kind().pack() && !o.journey.ahead().hidden();
                double d = OnFoot.flat(me, to);
                if (pack && !o.waits()) {
                    if (d < 22) return;         // they do not stand yet
                }
                boolean creep = pack && meets % 2 == 0;
                if (pack && !s.foes().isEmpty()) {
                    Vector3d foe = s.foes().getFirst().at();
                    if (creep && OnFoot.flat(me, foe) < 2.8) {
                        meets++;
                        if (meets % 4 == 2) {
                            say("strikes (F) from %.1f blocks", OnFoot.flat(me, foe));
                            o.use();
                        } else {                // a real blow, as a weapon's hit is dealt
                            Ref<EntityStore> body = o.body(0);
                            say("strikes with 5 damage from %.1f blocks", OnFoot.flat(me, foe));
                            com.hypixel.hytale.server.core.modules.entity.damage.DamageSystems.executeDamage(body, store, new com.hypixel.hytale.server.core.modules.entity.damage.Damage(
                                    new com.hypixel.hytale.server.core.modules.entity.damage.Damage.EntitySource(ref), com.hypixel.hytale.server.core.modules.entity.damage.DamageCause.PHYSICAL, 5f));
                        }
                        busy = now + 300;
                        return;
                    }
                    if (d < 9) to = foe;
                }
                go(o, store, me, to, creep && d < 16 ? 2.6 : 8, creep && d < 16);
                if (pack && !creep && o.state == OnFoot.State.FIGHT) meets++;
            }
            case FORK -> go(o, store, me, s.ways().get(o.journey.where().passed() % s.ways().size()).at(), 5, false);
            case PLACE -> {
                Journey.Place p = o.journey.place();
                if (o.game() != null) {
                    plays(o, store, me, p, s, now);
                    return;
                }
                Journey.Thing next = null;
                if (p.meter() < Math.max(1, p.meterMax() - 1)) for (Journey.Thing t : p.things()) if (next == null && !t.open() && t.may()) next = t;
                if (next == null) {
                    Clearing c = o.realm.clearings().get(o.atClearing());
                    double out = c.half() + 5;             // beyond its edge, whatever a stop's size is
                    go(o, store, me, new Vector3d(c.middle().x - Math.sin(c.yawOut()) * out, c.middle().y, c.middle().z - Math.cos(c.yawOut()) * out), 4, false);
                    return;
                }
                Spot t = s.things().get(next.id());
                if (OnFoot.flat(me, t.at()) < t.reach() - 0.3) {
                    if (Math.abs(t.at().y - me.y) > 2) {            // on another storey, up a stair or a ladder: a robot does not climb, its client says that it stands there
                        synchronized (bot.at) {
                            bot.at.set(t.at());
                        }
                        bot.move(new MovementStates(), null);
                        busy = now + 400;
                        return;
                    }
                    say("uses %s (F)", next.id());
                    o.use();
                    busy = now + 1200;
                } else go(o, store, me, t.at(), 3, true);
            }
            case NIGHT -> {
                String next = null;
                Journey.Night n = o.journey.night();
                for (String x : List.of("cook", "talk", "watch", "sleep", "sleep2")) {
                    if (next == null && !stations.contains(o.journey.where().passed() + x) && !n.free().isEmpty()) next = x;
                }
                String at = next == null ? "road" : next.replace("2", "");
                Spot t = s.stations().get(at);
                if (t == null) {
                    stations.add(o.journey.where().passed() + next);
                    return;
                }
                if (OnFoot.flat(me, t.at()) < t.reach() - 0.3) {
                    if (next != null) stations.add(o.journey.where().passed() + next);
                    say("uses the station %s (F)", at);
                    if (t.block() != null) o.used(t.block());
                    else o.use();
                    busy = now + 700;
                } else go(o, store, me, t.at(), 5, false);
            }
            default -> { }
        }
    }

    /** The round of picks it is in, how many there were, and how many of the others it has talked to in this one. */
    private String round = "";
    private int rounds, talked;

    /**
     * Whoever of the band has something to learn waits for it: it walks up to the nearest and presses F, then to the next. In every third round it presses F from where it
     * stands, as one in a hurry does; in every third after that it talks to one of them and walks on, and what is left opens by itself.
     */
    private void learns(OnFoot o, Store<EntityStore> store, Vector3d me, long now) {
        dev.fragment.rpg.foot.Next n = o.guide.next();
        if (n == null) return;
        if (n.kind() != dev.fragment.rpg.foot.Next.Kind.LEARN) {                // to tonight's fire first
            go(o, store, me, o.at() != null ? o.at().fightAt() : new Vector3d(o.guide.aim().x(), o.guide.aim().y(), o.guide.aim().z()), 6, false);
            return;
        }
        List<Integer> who = o.journey.waiting();
        if (who.contains(o.band.mine)) return;                                  // its own page opens by itself
        String at = o.where();
        if (!at.equals(round)) {
            round = at;
            rounds++;
            talked = 0;
            say("%d of the band wait for it: %s (round %d)", who.size(), who.stream().map(o::name).toList(), rounds);
        }
        int how = LEARN >= 0 ? LEARN : rounds % 3;
        if (how == 0 && talked > 0) {
            Clearing c = o.realm.clearings().get(n.clearing());
            double out = c.half() + 22;
            go(o, store, me, new Vector3d(c.middle().x - Math.sin(c.yawOut()) * out, c.middle().y, c.middle().z - Math.cos(c.yawOut()) * out), 5, false);
            return;
        }
        int s = who.stream().filter(i -> o.band.members.get(i).live()).min(java.util.Comparator.comparingDouble(i -> OnFoot.flat(o.band.members.get(i).pos, me))).orElse(who.getFirst());
        double d = OnFoot.flat(o.band.members.get(s).pos, me);
        if (how != 2 && d > 2.2) {
            go(o, store, me, o.band.members.get(s).pos, 4, false);
            return;
        }
        talked++;
        say("presses F %.1f blocks from %s", d, o.name(s));
        o.use();
        busy = now + 500;
    }

    private String said = "";
    private long idle;

    /** How it plays a place with a game of its own: a trial's first answer is well, its second badly, its third to leave at once. */
    private String how() {
        return answer < 0 ? PLAYS : HOW.get(answer % HOW.size());
    }

    static final List<String> HOW = List.of("well", "badly", "leave");

    /** A place with a game of its own: it goes where the game says one goes who plays it well, or badly, until nothing is left there for it. */
    private void plays(OnFoot o, Store<EntityStore> store, Vector3d me, Journey.Place p, Site s, long now) {
        String line = o.game().line(p), how = how();
        if (line != null && !line.equals(said)) say("%s, wrong %d, at %.1f %.1f %.1f: \"%s\"", p.id(), p.meter(), me.x - s.fightAt().x, me.y - s.fightAt().y, me.z - s.fightAt().z, line);
        said = line == null ? "" : line;
        boolean left = false;
        for (Journey.Thing t : p.things()) left |= t.may() && !t.open();
        Vector3d to = how.equals("leave") || !left ? null : o.game().goes(p, me, how.equals("well"));
        if (to != null || idle == 0) idle = now;
        if (how.equals("leave") || !left || now - idle > 30_000) {
            Clearing c = o.realm.clearings().get(o.atClearing());
            double out = c.half() + 5;
            go(o, store, me, new Vector3d(c.middle().x - Math.sin(c.yawOut()) * out, c.middle().y, c.middle().z - Math.cos(c.yawOut()) * out), 5, false);
            return;
        }
        if (to == null) return;                             // it listens, or waits
        Spot den = s.things().get("den");
        if (den != null && to.equals(den.at()) && OnFoot.flat(me, to) < den.reach() - 0.3) {
            say("goes into the den (F)");
            o.use();
            busy = now + 1200;
        } else if (OnFoot.flat(me, to) > 0.3) go(o, store, me, to, 5.4, false);
    }

    /** One step toward a point, along the road where that is far. */
    private void go(OnFoot o, Store<EntityStore> store, Vector3d me, Vector3d to, double speed, boolean crouch) {
        Vector3d next = to;
        // once he is in the clearing the road that led there lies behind him: straight ahead from then on, also past its edge as he leaves. (A line drawn
        // anywhere, straight inside and by the road outside, had him stand to and fro on it: at 10 blocks from the middle, then at the edge. Dec 22)
        Clearing here = o.at() == null ? null : o.realm.clearings().get(o.atClearing());
        String key = o.realm.land() + " " + o.atClearing();
        if (here != null && OnFoot.flat(me, here.middle()) < here.half()) {
            wayTo = key;
            way = List.of();
            wayAt = 0;
        }
        if (OnFoot.flat(me, to) > 11) {
            if (!key.equals(wayTo)) {
                wayTo = key;
                List<Vector3d> all = new ArrayList<>();
                int goal = o.atClearing();
                int from = 0;
                double best = Double.MAX_VALUE;
                List<Clearing> c = o.realm.clearings();
                for (int i = 0; i < c.size(); i++) if (OnFoot.flat(me, c.get(i).middle()) < best) {
                    best = OnFoot.flat(me, c.get(i).middle());
                    from = i;
                }
                for (int i = from; i < goal; i++) all.addAll(o.realm.leg(i));
                way = all;
                wayAt = 0;
                double near = Double.MAX_VALUE;
                for (int i = 0; i < all.size(); i++) if (OnFoot.flat(me, all.get(i)) < near) {
                    near = OnFoot.flat(me, all.get(i));
                    wayAt = i;
                }
            }
            while (wayAt < way.size() && OnFoot.flat(me, way.get(wayAt)) < 1.2) wayAt++;
            if (wayAt < way.size()) next = way.get(wayAt);
        }
        double dx = next.x - me.x, dz = next.z - me.z, d = Math.hypot(dx, dz), step = Math.min(d, speed * (crouch ? 1 : pace) * TICK / 1000.0);
        if (d < 1e-6) return;
        double x = me.x + dx / d * step, z = me.z + dz / d * step, y = Feet.floor(o.world, x, me.y, z, 1.6, 4);
        synchronized (bot.at) {
            bot.at.set(x, Double.isNaN(y) ? me.y : y, z);
        }
        bot.yaw = Realm.yaw(dx, dz);
        MovementStates legs = new MovementStates();
        legs.walking = !crouch;
        legs.running = !crouch;
        legs.crouching = crouch;
        bot.move(legs, null);
    }
}
