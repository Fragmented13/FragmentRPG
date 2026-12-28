package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Journey;

import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Home after every land (Dec 25): a land's boss has fallen, and the gate that comes up leads home and not into the next land. There he builds, places points and packs, and
 * out through home's gate the same journey goes on into its next land: it was saved at that land's gate, so whoever quits at home has lost nothing. A land that is lost for
 * good ends the journey as ever, and that leads home too.
 *
 * <p>What the rules make of it is asked through {@link Rules}: lane s9-pack's journey has a step of its own for it (Journey.Step.HOME, journey.setsOut, journey.stuff). Until
 * that is here the world goes by the land's number alone, which is the same to him.
 */
final class Homecoming {
    /** Off with -Dfragment.rpg.homeward=false: then one land leads into the next, as before Dec 25. */
    static final String SWITCH = "fragment.rpg.homeward";

    /** What the rules say of a journey between two lands. */
    interface Rules {
        /** Whether it goes home now: the land behind it is won, another is to come. here: the number of the land he stands in. */
        boolean home(Journey j, int here);

        /** He has come home with it: what it brought is laid down in his stores. */
        default void brings(UUID player, Journey j) { }

        /** He walks out through home's gate with it: it stands at the next land's first stop from here on. */
        default void setsOut(UUID player, Journey j) { }
    }

    static volatile Rules rules = (j, here) -> j.step() != Journey.Step.OVER && j.where().land() != here;

    private Homecoming() { }

    /** Who came home between two lands with whom, until that journey is over or another is begun; and after what each one comes home next. */
    private static final Map<UUID, List<String>> WITH = new ConcurrentHashMap<>();
    private static final Map<UUID, String> AFTER = new ConcurrentHashMap<>();

    static boolean leads(Journey j, int here) {
        return Homes.on() && !"false".equals(System.getProperty(SWITCH)) && rules.home(j, here);
    }

    /** Who walks with him on the journey that waits at home's gate; empty: none does. */
    static List<String> with(UUID player) {
        return WITH.getOrDefault(player, List.of());
    }

    /** What he comes home after, asked once: "won", "lost"; "first" where nobody has walked yet, else "any". */
    static String after(UUID player, boolean walked) {
        String a = AFTER.remove(player);
        return a != null ? a : walked ? "any" : "first";
    }

    static void after(UUID player, boolean won, boolean over) {
        AFTER.put(player, won ? "won" : "lost");
        if (over) WITH.remove(player);
    }

    /** Another journey was begun, or this one is put away for good. */
    static void forget(UUID player) {
        WITH.remove(player);
    }

    /** The land's boss has fallen: his home is put up while the band still picks. */
    static void ahead(OnFoot o, Store<EntityStore> store) {
        if (WITH.put(o.id, List.copyOf(o.walked())) != null && Homes.comes(o.id)) return;
        o.log("the land is behind them: home is put up");
        Homes.ahead(o.player, store);
    }

    /** The gate comes up before him, home behind it. */
    static void goes(OnFoot o) {
        rules.brings(o.id, o.journey);
        after(o.id, true, false);
        Runnable through = () -> o.world.execute(() -> o.homeward());
        boolean[] stands = {false};
        OnFoot.piece("the gate home", () -> stands[0] = o.between.farewell(o.realm.land(), through));
        if (!stands[0]) through.run();
    }
}
