package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/** The journeys walked now, one a player, and /rpg journey, which begins them. */
final class Journeys {
    private Journeys() { }

    private static final Map<UUID, OnFoot> ACTIVE = new ConcurrentHashMap<>();
    /** For whom a land is being made. */
    private static final Set<UUID> WAITING = ConcurrentHashMap.newKeySet();

    static OnFoot get(UUID player) {
        return player == null ? null : ACTIVE.get(player);
    }

    /** Whether a land is being made for him: before a journey, or the next one of a journey under way. */
    static boolean waits(UUID player) {
        return WAITING.contains(player);
    }

    static final String MAKING = "A land is being made for you already: a moment (/rpg journey back if you would rather stay here).";
    /** Who has asked for a journey from home and waits for its land; and who of them has changed his mind meanwhile. */
    private static final Set<UUID> ASKED = ConcurrentHashMap.newKeySet(), STAYS = ConcurrentHashMap.newKeySet();

    /** He would rather stay at home: the land under way is taken away as soon as it stands. False if none is being made for him. */
    static boolean stays(UUID player) {
        return ASKED.contains(player) && STAYS.add(player);
    }

    /** Why nothing else may begin for him now: a land is being made for him, or the way home opens, and he would be torn out of it. Null: it may. */
    static String away(UUID player) {
        if (waits(player) || Walk.waits(player)) return MAKING;
        return Homes.waits(player) ? "The way home is opening: a moment." : null;
    }

    static void waits(UUID player, boolean on) {
        if (on) HOMEWARD.remove(player);
        if (on) WAITING.add(player);
        else WAITING.remove(player);
    }

    /** Who asked to go home in the moment the road took him over into the next land: he goes as soon as that land has let him in. */
    private static final Set<UUID> HOMEWARD = ConcurrentHashMap.newKeySet();

    /** He asks to go home. On the way over he is told that it will be done, and it is remembered; null if he is not on the way over. */
    static String turnsBack(UUID player) {
        if (get(player) != null || !WAITING.contains(player) || ASKED.contains(player)) return null;
        HOMEWARD.add(player);
        return "A moment: the next land is opening. You go home as soon as it lets you in.";
    }

    /** Whether he asked for that on the way over. Told once, then forgotten. */
    static boolean homeward(UUID player) {
        return HOMEWARD.remove(player);
    }

    /** The land a journey stands in, by its place in rpg/lands.json. */
    static String landOf(Journey j) {
        return Lands.keys().get(Math.min(Lands.keys().size(), Math.max(1, j.where().land())) - 1);
    }

    /** What the land a journey stands in is made from: always the same one for the same journey. */
    static long landSeed(Journey j, long seed) {
        return seed + 7919L * (j.where().land() - 1) & 0xffff;
    }

    static void put(OnFoot o) {
        ACTIVE.put(o.id, o);
    }

    static void remove(OnFoot o) {
        ACTIVE.remove(o.id, o);
    }

    static Collection<OnFoot> all() {
        return ACTIVE.values();
    }

    /** When somebody was last told that a journey of theirs is saved. */
    private static final Map<UUID, Long> TOLD = new ConcurrentHashMap<>();

    static void told(UUID player) {
        TOLD.put(player, System.currentTimeMillis());
    }

    /** He has left the game: whoever comes back is told again, his chat is empty. */
    static void left(UUID player) {
        TOLD.remove(player);
    }

    /** Whoever comes home, or logs in there, with a journey saved is told how to go on with it: quitting in the middle of one looks like losing it. */
    static void remind(PlayerRef player, World world) {
        UUID id = player.getUuid();
        if (Realm.of(world) != null || get(id) != null || WAITING.contains(id) || !FootSaves.any(id)) return;
        Long t = TOLD.get(id);
        if (t != null && System.currentTimeMillis() - t < 60_000) return;
        told(id);
        tell(player, Homes.of(world) != null ? "Your journey is saved where you left it: walk out through the gate to go on with it." : "Your journey is saved where you left it: /rpg journey goes on with it.", false);
    }

    static final String USAGE = "/rpg journey [new] [seed], /rpg journey jump <land> <day> <stop>, /rpg journey night <land> <day>, /rpg journey here, /rpg journey back.";

    /** /rpg journey: goes on with the saved one or begins another; jump and night put a fresh one at a stop or a camp; back goes home. Null, or why not. */
    static String go(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, String[] w) {
        UUID id = player.getUuid();
        OnFoot on = get(id);
        String first = w.length == 0 ? "" : w[0].toLowerCase(java.util.Locale.ROOT);
        if (first.equals("back") || first.equals("home") || first.equals("stop")) {
            String over = turnsBack(id);
            if (over != null) return over;
            if (on == null) return stays(id) ? "All right, you stay here." : Realm.of(world) != null ? Walk.go(store, ref, player, world, new String[]{"back"}) : "You are on no journey.";
            on.stop(store, "The journey is saved: /rpg journey goes on with it.");
            return null;
        }
        if (first.equals("here")) return on == null ? "You are on no journey." : on.here(store);            // a tester's: he stands a few steps before what waits
        if (first.isEmpty() && waits(id) && STAYS.remove(id)) return "All right, you go after all: your land is still being made, a moment.";
        boolean jump = first.equals("jump"), night = first.equals("night"), fresh = first.equals("new") || jump || night;
        int[] at = new int[3];
        long seed = System.nanoTime() & 0xffffffffL;
        try {
            if (jump || night) for (int i = 0; i < (jump ? 3 : 2); i++) at[i] = Integer.parseInt(w[i + 1]);
            int s = jump ? 4 : night ? 3 : first.equals("new") ? 1 : 0;
            if (w.length > s) {
                seed = Long.parseLong(w[s]);
                fresh = true;
            }
        } catch (RuntimeException e) {
            return USAGE;
        }
        if (Battles.get(id) != null && on == null) return "Stop the fight first (/rpg stop).";
        if (Checks.running(id)) return "A check is running: /rpg stop ends it first.";
        if (on != null && !fresh) return "You are on a journey: /rpg journey back goes home, it is saved.";
        if (on == null && Realm.of(world) != null) return "You are in a land already: /rpg walk back goes home first.";
        Journey j;
        dev.fragment.rpg.foot.Chart chart = new dev.fragment.rpg.foot.Chart();
        String land = Lands.keys().getFirst();
        long landSeed = seed & 0xffff;
        int mouth = -1, way = 0;
        boolean saved = !fresh && FootSaves.any(id);
        if (saved) {
            FootSaves.Saved s = FootSaves.read(id);
            if (s == null) return "The saved journey could not be read (the server's log says why): /rpg journey new begins another.";
            j = s.journey();
            chart = s.chart();
            seed = s.seed();
            Homecoming.rules.setsOut(id, j);
            if (landOf(j).equals(s.land())) {
                land = s.land();
                landSeed = s.landSeed();
                mouth = s.mouth();
                way = s.way();
            } else {                        // saved on the way from one land into the next
                land = landOf(j);
                landSeed = landSeed(j, seed);
            }
        } else {
            j = fresh(seed);
            Homecoming.forget(id);
            Profiles.begins(plugin, id, Battle.footKey(seed));
            try {
                if (jump) j.jump(at[0], at[1], at[2]);
                if (night) j.jumpNight(at[0], at[1]);
            } catch (RuntimeException e) {
                return "No such place: " + e.getMessage() + ". " + USAGE;
            }
            land = landOf(j);
        }
        long of = seed, seedOf = landSeed;
        dev.fragment.rpg.foot.Chart map = chart;
        int by = mouth, along = way;
        String made = land;
        if (on != null && on.realm.land().equals(land)) {           // a tester's jump in the land he stands in: no new land for it
            on.hand(store, j, of);
            return null;
        }
        if (on != null) return "That is another land: /rpg journey back first.";
        String away = away(id);
        if (away != null) return away;
        if (!WAITING.add(id)) return MAKING;
        ASKED.add(id);
        Homes.Outside out = Homes.outside(store, ref);              // where he stands; from home, where he came home from
        Lands.Def d = Lands.get(land);
        tell(player, d.name() + " is being made: some ten seconds. Your band is waiting there. Your hotbar and your bag stay shut until you are home again.", false);
        long asked = System.nanoTime();
        Realm.make(land, landSeed, out.world(), out.at(), s -> tell(player, s, false)).thenCompose(r -> {
            plugin.info("journey: %s made for %s in %.1f s", d.name(), player.getUsername(), (System.nanoTime() - asked) / 1e9);
            if (STAYS.remove(id)) {
                r.remove();
                throw new java.util.concurrent.CancellationException("he stays at home");
            }
            return r.enter(player).whenComplete((v, ex) -> {
                if (ex != null) r.remove();             // he is gone meanwhile: nobody will ever walk in it
            }).thenApply(v -> r);
        }).whenComplete((r, ex) -> {
            ASKED.remove(id);
            WAITING.remove(id);
            boolean stayed = STAYS.remove(id);
            if (ex != null) {
                Throwable why = ex instanceof java.util.concurrent.CompletionException && ex.getCause() != null ? ex.getCause() : ex;
                if (stayed || why instanceof java.util.concurrent.CancellationException) return;
                Quiet.once("a journey into " + d.name(), ex);
                if (saved && FootSaves.any(id)) FootSaves.write(id, j, map, of, made, seedOf * 31 + 7919 & 0xffff, by, along);       // the same land would fail again, and again
                tell(player, "That land could not be made. /rpg journey tries another one.", true);
                return;
            }
            r.world().execute(() -> new OnFoot(plugin, player, r, j, of).on(by, along).with(map).begin());
        });
        return null;
    }

    /** The band of four, as /rpg run coop has it; the player is the Mage. */
    static final List<String> BAND = List.of("Tank", "Warrior", "Mage", "Healer");
    static final String PLAYS = "Mage";

    /**
     * A seed for a journey on which these people walk along: who is in a band is drawn by its seed (Heroes.pick), so one is looked for that
     * draws them. A saved journey needs no more than its seed, as ever.
     */
    static long seedWith(Heroes heroes, java.util.Collection<String> asked) {
        java.util.Random r = new java.util.Random();
        for (int i = 0; i < 5000; i++) {
            long s = r.nextInt() & 0xffffffffL;
            if (asked.stream().map(heroes::named).allMatch(p -> p == null || p.equals(heroes.pick(p.cls(), s)))) return s;
        }
        return System.nanoTime() & 0xffffffffL;
    }

    static Journey fresh(long seed) {
        RulesData data = RulesData.defaults();
        List<UnitDef> heroes = new ArrayList<>();
        for (String n : BAND) heroes.add(data.hero(n));
        return new Journey(Rules.play(), data, heroes, List.of(), new Rng(seed), Battle.RUN_LOSSES);
    }

    private static void tell(PlayerRef player, String s, boolean bad) {
        player.sendMessage(Message.raw(s).color(bad ? "#ff8a7a" : "#9fe39a"));
    }
}
