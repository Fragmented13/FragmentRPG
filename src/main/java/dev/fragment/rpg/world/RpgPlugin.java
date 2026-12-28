package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.protocol.MouseButtonEvent;
import com.hypixel.hytale.protocol.MouseButtonState;
import com.hypixel.hytale.protocol.MouseButtonType;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.event.events.player.PlayerDisconnectEvent;
import com.hypixel.hytale.server.core.event.events.player.PlayerMouseButtonEvent;
import com.hypixel.hytale.server.core.event.events.player.PlayerInputActionEvent;
import com.hypixel.hytale.server.core.event.events.player.PlayerMouseMotionEvent;
import com.hypixel.hytale.server.core.event.events.player.PlayerReadyEvent;
import com.hypixel.hytale.server.core.plugin.JavaPlugin;
import com.hypixel.hytale.server.core.plugin.JavaPluginInit;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/**
 * FragmentRPG: one fight in the world, played by the rules (dev.fragment.rpg.rules) and staged by the stage player
 * (dev.fragment.rpg.stage), with the interface of look A built from the kit's textures (prompt P3.2), and the engine
 * checks (the Motion tab's eight, and 11: what that interface is built from). /rpg fight, /rpg check.
 */
public final class RpgPlugin extends JavaPlugin {
    public static final String VERSION = "0.9.0";
    /** About 30 a second, the server's own tick rate. */
    static final long TICK_MS = 33;

    private static volatile RpgPlugin instance;
    private ScheduledExecutorService ticker;
    private Look look;
    private Kit kit;
    /** Each player's speed and reduced motion for their next fight (/rpg speed, /rpg calm): their own, not the server's. */
    private final java.util.Map<java.util.UUID, Double> speeds = new java.util.concurrent.ConcurrentHashMap<>();
    private final java.util.Map<java.util.UUID, Boolean> calms = new java.util.concurrent.ConcurrentHashMap<>();

    double speed(java.util.UUID player) {
        return speeds.getOrDefault(player, 1.0);
    }

    void speed(java.util.UUID player, double s) {
        speeds.put(player, s);
    }

    boolean calm(java.util.UUID player) {
        return calms.getOrDefault(player, false);
    }

    void calm(java.util.UUID player, boolean on) {
        calms.put(player, on);
    }

    public RpgPlugin(JavaPluginInit init) {
        super(init);
        instance = this;
    }

    static RpgPlugin get() {
        return instance;
    }

    Look look() {
        return look;
    }

    /** The interface kit's manifest (rpg/kit.json): every texture's size, border, pad and face. */
    Kit kit() {
        return kit;
    }

    void info(String fmt, Object... args) {
        getLogger().atInfo().log("%s", String.format(fmt, args));
    }

    @Override
    protected void setup() {
        Quiet.init(s -> getLogger().atWarning().log("FragmentRPG: %s", s));
        Compat.init(this);
        Hotbars.dir = getDataDirectory();
        Modes.dir = getDataDirectory();
        Homes.dir = getDataDirectory();
        Switches.dir = getDataDirectory();
        Switches.load();
        for (String s : Switches.told()) info("rules: %s", s);
        look = Look.load();
        kit = Kit.load();
        getCommandRegistry().registerCommand(new RpgCommand(this));
        getEventRegistry().register(PlayerMouseButtonEvent.class, this::onMouseButton);
        // key bindings of our own (0.8.1: Server/InputActions): every press, the slot in hand or not (check 20)
        getEventRegistry().registerGlobal(PlayerInputActionEvent.Started.class, this::onInputAction);
        getEventRegistry().registerGlobal(PlayerInputActionEvent.Completed.class, this::onInputAction);
        // the fight's camera asks the client for the pointer's moves: an enemy under it opens its mark, a cell shows its card
        getEventRegistry().register(PlayerMouseMotionEvent.class, event -> {
            Checks.moved(event.getPlayerRef(), event.getScreenPoint());
            Battles.moved(event.getPlayerRef(), event.getScreenPoint(), event.getTargetBlock());
        });
        getEventRegistry().registerGlobal(PlayerDisconnectEvent.class, this::onDisconnect);
        getEventRegistry().registerGlobal(PlayerReadyEvent.class, this::onPlayerReady);
        // a player who leaves mid-fight is saved with their own hotbar
        getEntityStoreRegistry().registerSystem(new PlayerGuard());
        getEntityStoreRegistry().registerSystem(new Hands.Keeper());
        // a journey on foot: the first blow on a waiting enemy, F on a block of its sites
        getEntityStoreRegistry().registerSystem(new FirstStrike());
        getEntityStoreRegistry().registerSystem(new UseSpot());
        getLogger().atInfo().log("FragmentRPG %s: /rpg fight starts a fight, /rpg run a whole run, /rpg stage stands a formation, /rpg check 1 to 11, 14, 16 to 25 try the engine, 26 shows the evolutions; %d kit pieces, portraits %s",
                VERSION, kit.size(), switch (look.pics()) {
                    case NONE -> "our marks";
                    case WHOLE -> "the game's own, whole";
                    case HEADS -> "the game's own, cut to the head";
                });
    }

    @Override
    protected void start() {
        ticker = Executors.newSingleThreadScheduledExecutor(r -> {
            Thread t = new Thread(r, "FragmentRPG");
            t.setDaemon(true);
            return t;
        });
        ticker.scheduleAtFixedRate(this::tickAll, TICK_MS, TICK_MS, TimeUnit.MILLISECONDS);
        ticker.scheduleAtFixedRate(Realm::sweep, 10, 10, TimeUnit.SECONDS);
        ticker.scheduleAtFixedRate(Homes::sweep, 10, 10, TimeUnit.SECONDS);
        if (System.getProperty(LandCheck.ASK) != null) LandCheck.start(this);
        if (System.getProperty(HomeCheck.ASK) != null) HomeCheck.start(this);
        if (System.getProperty(HomeWalk.ASK) != null) HomeWalk.start(this);
        if (System.getProperty(JourneyCheck.ASK) != null) JourneyCheck.start(this);
        if (System.getProperty(Trials.ASK) != null) Trials.start(this);
        if (System.getProperty(FormsCheck.ASK) != null) FormsCheck.start(this);
        if (System.getProperty(FilmCheck.ASK) != null) FilmCheck.start(this);
    }

    @Override
    protected void shutdown() {
        if (ticker != null) ticker.shutdownNow();
        Checks.stopAll();
        for (OnFoot o : Journeys.all()) {
            if (o.world.isAlive()) o.world.execute(() -> o.stop(o.world.getEntityStore().getStore(), STOPS + ": the journey is saved."));
        }
        for (Battle b : Battles.all()) {
            if (b.world.isAlive()) b.world.execute(() -> b.stop(b.store(), "The server is stopping: the fight ends."));
        }
    }

    private void tickAll() {
        for (Battle b : Battles.all()) {
            try {
                if (b.world.isAlive() && b.ticks.claim()) b.world.execute(b::tick);
            } catch (RuntimeException e) {
                b.ticks.release();
                Quiet.once("a fight's tick", e);
            }
        }
        for (OnFoot o : Journeys.all()) {
            try {
                if (o.world.isAlive() && o.ticks.claim()) o.world.execute(o::tick);
            } catch (RuntimeException e) {
                o.ticks.release();
                Quiet.once("a journey's tick", e);
            }
        }
        try {
            Wander.tickAll();
        } catch (RuntimeException e) {
            Quiet.once("a walk's tick", e);
        }
        try {
            Homes.tickAll();
        } catch (RuntimeException e) {
            Quiet.once("a tick at home", e);
        }
        try {
            Checks.tickAll();
        } catch (RuntimeException e) {
            Quiet.once("a check's tick", e);
        }
    }

    /** Clicks while a fight waits for an order (or a check listens): the fight owns the mouse, so nobody punches a bear. */
    private void onMouseButton(PlayerMouseButtonEvent event) {
        MouseButtonEvent mb = event.getMouseButton();
        PlayerRef pref = event.getPlayerRefComponent();
        if (mb == null || pref == null) return;
        boolean left = mb.mouseButtonType == MouseButtonType.Left;
        if (!left && mb.mouseButtonType != MouseButtonType.Right) return;
        boolean pressed = mb.state == MouseButtonState.Pressed;
        Ref<EntityStore> target = event.getTargetEntityRef();
        if (pressed && Checks.click(pref.getUuid(), left, target, event.getScreenPoint(), event.getClientUseTime())) {
            event.setCancelled(true);
            return;
        }
        Battle b = Battles.get(pref.getUuid());
        org.joml.Vector2fc sp = event.getScreenPoint();
        float[] point = sp == null ? null : Pointer.read(sp.x(), sp.y(), Pointer.shape(pref.getUuid()));
        OnFoot o = b == null ? Journeys.get(pref.getUuid()) : null;
        if (o != null && o.cursor()) {                  // a question of a journey has the cursor; on the road the click is the game's
            event.setCancelled(true);
            if (pressed) o.world.execute(() -> o.hands(() -> o.click(left, point)));
            return;
        }
        if (b == null) return;
        event.setCancelled(true);
        if (!pressed) return;
        b.world.execute(() -> b.hands(() -> {
            if (!Input.listens(b.state)) return;            // the fight stopped while the click waited (F6)
            // every click a fight is sent, while clicks on far creatures go missing (0.1.45): which ones reach us
            BattleUnit on = b.at(target);
            info("fight %s: %s click at %s on %s, slot %d in hand, %s", Long.toHexString(b.startedAt), left ? "left" : "right",
                    point == null ? "no point" : String.format("%.3f %.3f", point[0], point[1]), on != null ? on.unit.name : target == null ? "nothing" : "another entity",
                    Hotbars.activeSlot(b.store(), pref.getReference()), b.state);
            Input.click(b, left, target, b.store(), point);
        }));
    }

    /**
     * A key binding of ours (0.8.1's input actions, Server/InputActions): FragmentRPG_Cell1 to 9 are the number row,
     * sent on every press whether or not the hotbar slot changes, where the game reports a number key only when it
     * changes the slot in hand. The server hands the action to us on the world's thread (its packet handler is a
     * world packet handler). A check listens (20); a fight raises that cell of its bar (Input.key).
     */
    private void onInputAction(PlayerInputActionEvent event) {
        String id = event.getActionId();
        PlayerRef pref = event.getPlayerRefComponent();
        if (id == null || pref == null || !id.startsWith(INPUT)) return;
        boolean started = event.getTrigger() == com.hypixel.hytale.protocol.InputActionTrigger.Started;
        Checks.inputAction(pref.getUuid(), id, event.getTrigger().name());
        if (!started) return;
        int cell = cell(id);
        Battle b = Battles.get(pref.getUuid());
        OnFoot o = b == null ? Journeys.get(pref.getUuid()) : null;
        if (o != null) {
            o.world.execute(() -> o.hands(() -> {
                if (id.equals(INPUT + "Use")) o.use();
                else if (cell >= 0) o.key(cell);
            }));
            return;
        }
        if (b == null && id.equals(INPUT + "Use")) Homes.use(pref);
        if (b == null || cell < 0) return;
        b.world.execute(() -> b.hands(() -> {
            if (!Input.listens(b.state)) return;            // the fight stopped while the key waited (F6)
            info("fight %s: key %d, slot %d in hand, %s", Long.toHexString(b.startedAt), cell + 1, Hotbars.activeSlot(b.store(), pref.getReference()), b.state);
            Input.key(b, cell, b.store());
        }));
    }

    /** The prefix of our key bindings' ids. */
    static final String INPUT = "FragmentRPG_";

    /** The bar's cell an action of ours picks (FragmentRPG_Cell1 is cell 0), or -1. */
    static int cell(String id) {
        if (id == null || !id.startsWith(INPUT + "Cell")) return -1;
        try {
            int n = Integer.parseInt(id.substring((INPUT + "Cell").length()));
            return n >= 1 && n <= BattleHud.KEYS ? n - 1 : -1;
        } catch (NumberFormatException e) {
            return -1;
        }
    }

    /** How a journey ends that the server ends and not its player. */
    static final String STOPS = "The server is stopping";
    /** Who is in the game and has been ready in a world of it. */
    private static final java.util.Set<java.util.UUID> HERE = java.util.concurrent.ConcurrentHashMap.newKeySet();

    private void onDisconnect(PlayerDisconnectEvent event) {
        PlayerRef pref = event.getPlayerRef();
        if (pref == null) return;
        // whoever quits in the loading picture is let go of by the game only 30 s later (0.8.3: World.addPlayer); he may be back and play by then
        PlayerRef now = com.hypixel.hytale.server.core.universe.Universe.get().getPlayer(pref.getUuid());
        if (now != null && now != pref) return;
        HERE.remove(pref.getUuid());
        Checks.stop(pref.getUuid());
        Journeys.left(pref.getUuid());
        Screens.free(pref.getUuid());
        Homes.left(pref.getUuid());
        Realm.lost(pref.getUuid(), "he has quit on the way");
        Battle b = Battles.get(pref.getUuid());
        if (b != null && b.world.isAlive()) b.world.execute(() -> b.stop(b.store(), null));
    }

    /** A hotbar still on disk at login means a fight never ended (a crash): it goes back. */
    private void onPlayerReady(PlayerReadyEvent event) {
        Ref<EntityStore> ref = event.getPlayerRef();
        if (ref == null || !ref.isValid()) return;
        World world = ref.getStore().getExternalData().getWorld();
        world.execute(() -> {
            if (!ref.isValid()) return;
            PlayerRef pref = ref.getStore().getComponent(ref, PlayerRef.getComponentType());
            if (pref != null) {
                boolean comes = HERE.add(pref.getUuid());                      // (the first world since he came into the game)
                if (!Homes.ready(ref.getStore(), ref, pref)) Realm.ready(ref.getStore(), ref, pref);
                if (!comes || !FootSaves.wasOut(pref.getUuid()) || !Homes.returns(pref, world)) Journeys.remind(pref, world);
            }
            if (pref == null || Battles.get(pref.getUuid()) != null || Journeys.get(pref.getUuid()) != null) return;      // (never in the middle of one: what lies on disk is owed at its end)
            boolean back = Hotbars.giveBack(ref.getStore(), ref, pref.getUuid());
            Hands.giveBack(ref.getStore(), ref, pref.getUuid());        // and nothing a fight had put in their hand is left about them
            FormCue.mend(ref.getStore(), ref);                          // nor a size an evolution had given them
            if (Screens.tidy(ref.getStore(), ref, pref)) info("%s left by a door that is not ours: the screen, the camera and the light are their own again", pref.getUsername());
            if (back) {
                pref.sendMessage(Message.raw("FragmentRPG: your hotbar from a fight that never ended is back.").color("#ffcf7a"));
                info("gave %s back the hotbar from a fight that never ended", pref.getUsername());
            }
        });
    }
}
