package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Transform;
import com.hypixel.hytale.protocol.MovementStates;
import com.hypixel.hytale.protocol.packets.interface_.HudComponent;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.asset.type.item.config.Item;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.entity.entities.player.hud.HudManager;
import com.hypixel.hytale.server.core.entity.movement.MovementStatesComponent;
import com.hypixel.hytale.server.core.inventory.InventoryComponent;
import com.hypixel.hytale.server.core.inventory.ItemStack;
import com.hypixel.hytale.server.core.inventory.container.ItemContainer;
import com.hypixel.hytale.server.core.modules.entity.component.HeadRotation;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.Universe;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.foot.Chart;
import dev.fragment.rpg.foot.Guide;
import dev.fragment.rpg.foot.Leading;
import dev.fragment.rpg.foot.Next;
import dev.fragment.rpg.foot.Questions;
import dev.fragment.rpg.foot.Route;
import dev.fragment.rpg.foot.Row;
import dev.fragment.rpg.foot.Stops;
import dev.fragment.rpg.foot.Telling;
import dev.fragment.rpg.foot.Trailing;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Met;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Asks;
import dev.fragment.rpg.stage.Road;
import org.joml.Vector3d;
import org.joml.Vector3i;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.function.Consumer;

/**
 * A run as it is walked: one a player, ticked on its land's thread. The rules' {@link Journey} is always at one step; this class
 * stands what the step shows on the road ahead, lets the player do just that with his own feet and hands, and hands the rules one
 * call for it. While he walks the camera, the keys and the mouse are the game's own; a question (Asking) and a fight (Battle)
 * take them and give them back. Saved after every call; the land is made again from its seed.
 */
final class OnFoot implements Questions.Host {
    /** WALK: he walks. ASK: the bar asks. TELL: what a choice did is told, the camera still out. FIGHT: a Battle plays. */
    enum State { WALK, ASK, TELL, FIGHT, DONE }

    /** Hytale's own HUD parts that go while a journey is walked: his health is the band's plate, his hotbar one weapon, and one mark leads him, not a compass beside it. */
    static final HudComponent[] HIDDEN = {HudComponent.Compass, HudComponent.Hotbar, HudComponent.Health, HudComponent.Mana, HudComponent.StatusIcons,
            HudComponent.UtilitySlotSelector, HudComponent.AmmoIndicator, HudComponent.InputBindings, HudComponent.Abilities};
    /** What the class's hand carries on the road, so that a first blow can be struck: ours, in the band's step (Heroes.road), or the first of these that the game has. */
    private static final Map<String, List<String>> WEAPONS = Map.of(
            "Mage", List.of("Rpg_Road_Staff_Flame", "Weapon_Staff_Mithril"), "Healer", List.of("Weapon_Staff_Mithril"),
            "Tank", List.of("Weapon_Sword_Steel"), "Warrior", List.of("Weapon_Longsword_Iron"), "Ranger", List.of("Weapon_Shortbow_Combat"));
    /** The lens of a player's own eyes as measured on Angel's PC (check 10): the camera leaves with it and comes back to it. */
    private static final double EYES_LENS = 96;
    /** A pack that cannot be stood (its ground does not live) is met all the same when he has been this near its place for so long, s. */
    private static final double THERE = 9, MISSED = 3;

    final RpgPlugin plugin;
    final PlayerRef player;
    final UUID id;
    final Journey journey;
    final long seed, started = System.currentTimeMillis();
    final Realm realm;
    final World world;
    final Look look;
    final Kit kit;
    final BattleCamera camera;
    /** Who listens to the journey (the band and the keeper speak). */
    final JourneyEar ear;
    final Band band = new Band(this);
    /** Whoever of them has something to learn waits for him (look.json walk.picks). */
    final Learners learners = new Learners(this);
    /** Who stands at the stops and is no enemy: the carter, the trader, the keeper in his chair. */
    final Folk folk;
    final List<Runner> runners = new ArrayList<>();
    private final Tablet tablet = new Tablet(this);
    final TickGate ticks = new TickGate();
    BattleHud hud;
    /** What leads him: where the step is and what is said of it (foot.Guide), its screen, its light, and the band that goes ahead. */
    final Guide guide = new Guide();
    final Leading lead = new Leading();
    final Beacon beacon;
    /** What the way sounds like beside its fights. */
    final SoundWalk heard;
    private WayHud way;
    /** The map of the journey: what was met on it so far, and the sheet it is shown on. */
    private Chart chart = new Chart();
    private MapHud map;
    private List<Clearing> known;
    /** The mouth of the fork he has gone into, on the way to the stop it leads to; -1 on any other way. And whether he has come to tonight's fire. */
    private int mouth = -1;
    private boolean atFire;
    private double missed;
    State state = State.WALK;
    private Set<HudComponent> savedHud;
    private boolean hotbarTaken;
    /** The journey has come to its end, won or lost: it does not go on from where it stands. */
    private boolean ended;

    /** What the rules show ahead (WALK), its site and clearing, and who waits there. */
    private Journey.Ahead ahead;
    private Site site;
    /** The site as Sites made it: what its own calls know it by; and what has been changed at it. */
    private Site raw;
    private final Set<String> changed = new java.util.HashSet<>();
    private int siteAt = -1;
    private Waiting waiting;
    /** The game this place has of its own (the Singing Stones, the Lantern Fox), or null. */
    private PlaceGame game;
    private long standNext;
    private int asked;
    private final Map<String, Ref<EntityStore>> labels = new HashMap<>();
    Asking asking;
    private long barMove;

    /** The server's camera is on; easing back into his eyes, and until when. */
    private boolean out;
    private long easeAt = -1;
    private long last;

    OnFoot(RpgPlugin plugin, PlayerRef player, Realm realm, Journey journey, long seed) {
        this.plugin = plugin;
        this.player = player;
        this.id = player.getUuid();
        this.realm = realm;
        this.world = realm.world();
        this.journey = journey;
        this.seed = seed;
        this.look = plugin.look();
        this.beacon = new Beacon(look.walk("light"), look);
        this.heard = new SoundWalk(player, look);
        this.kit = plugin.kit();
        this.camera = new BattleCamera(player);
        this.ear = Voices.on(player, seed);         // voice
        this.folk = new Folk(world, realm, look.walk("folk"), s -> log("folk: %s", s));
        guide.ground((c, x, z) -> grounds.containsKey(c) && grounds.get(c).own(realm.trail, c, x, z));
    }

    /** The site in hand, or null while it is made; its clearing; whether its enemies stand. */
    Site at() {
        return site;
    }

    int atClearing() {
        return siteAt;
    }

    boolean waits() {
        return waiting != null;
    }

    /** (Trials) How many creatures of this world are ours just now: the band without him, who waits at the stop, the folk. */
    int bodies() {
        int n = 0;
        for (BattleUnit u : band.members) if (!u.player && u.live()) n++;
        if (waiting != null) for (BattleUnit u : waiting.foes) if (u.live()) n++;
        for (Folk.Group g : folk.groups) for (Folk.One w : g.who) if (w.live()) n++;
        return n;
    }

    /** The game of the place he is in, or null (JourneyCheck). */
    PlaceGame game() {
        return game;
    }

    /** The clearing the band stands at for the step in hand (Trials). */
    int startClearing() {
        return startAt();
    }

    /** Whether he has come to tonight's fire (Trials). */
    boolean byFire() {
        return atFire;
    }

    /** The body of the i-th enemy that waits (JourneyCheck). */
    Ref<EntityStore> body(int i) {
        return waiting.foes.get(i).ref;
    }

    void log(String f, Object... a) {
        plugin.info("journey " + Long.toHexString(started) + ": " + f, a);
    }

    String where() {
        Journey.Where w = journey.where();
        return "land " + w.land() + " day " + w.day() + " stop " + w.stop();
    }

    // ================================================================================= beginning and ending

    /** The player has arrived in the land: his hands and his screen are the journey's, the band stands round him, the first stop is ahead. */
    void begin() {
        Store<EntityStore> store = world.getEntityStore().getStore();
        Ref<EntityStore> me = player.getReference();
        if (me == null || !me.isValid() || me.getStore() != store) {
            log("the player is not in the land any more");
            return;
        }
        int from = startAt();
        if (from >= realm.clearings().size()) {         // the far half of the land is still being found: he waits at the gate
            player.sendMessage(Message.raw("The road to your camp is still being laid...").color("#9fe39a"));
            realm.ready(from).whenComplete((v, ex) -> world.execute(() -> {
                if (ex == null) begin();
                else {
                    Quiet.once("the road to clearing " + from, ex);
                    elsewhere();
                    player.sendMessage(Message.raw(NO_ROAD).color("#ffcf7a"));
                    Journeys.told(id);
                    realm.leave(player);
                }
            }));
            return;
        }
        if (!bandComes(store, me, from)) return;
        Journeys.put(this);
        FootSaves.out(id, true);
        String why;
        try {
            why = setUp(store, me);
        } catch (RuntimeException e) {
            Quiet.once("beginning a journey", e);
            why = "The journey could not begin (" + e.getClass().getSimpleName() + "). The server log says more.";
        }
        if (why != null) {
            stop(store, why);
            return;
        }
        log("begins for %s in %s (seed %d), %s, step %s, the band in things of land %d", player.getUsername(), realm.land(), realm.seed(), where(), journey.step(), step());
        carefully("the journey's beginning", () -> {
            piece("the voices at the gate", () -> ear.begins(this));       // voice
            unread = journey.where().passed() == 0 && journey.step() == Journey.Step.WALK && !fresh;
            onward();
            piece("the land's name", this::arrived);
            if (startAt() == 0) piece("the land's gate", between::gate);        // (its two leaves swing open as the name lands)
            long[] busy = {ARRIVES + Moment.LAND};
            arrivedAt = System.currentTimeMillis() + ARRIVES + Moment.LAND + 400;
            if (fresh) piece("the band's better things", () -> busy[0] = Math.max(busy[0], Arms.shows(this)));
            later(busy[0], () -> piece("the map as he comes in", () -> unfold(true, false)));      // (the land's name and what the band has now; then the way before them)
        });
    }

    static final String NO_ROAD = "The road ends too soon in this land, so you are home. The journey is saved: /rpg journey goes on with it in another one like it.";

    /** This land has no road as far as the journey needs: it is saved for another land of the kind, or going on with it would end at the same place for ever. */
    private void elsewhere() {
        FootSaves.write(id, journey, chart, seed, realm.land(), realm.seed() * 31 + 7919 & 0xffff, mouth, mouthWay);
        log("no road as far as clearing %d in %s seed %d: saved for another", startAt(), realm.land(), realm.seed());
    }

    /** Does it once so much time has gone by, if he still walks then; at once for none. */
    void later(long ms, Runnable what) {
        if (ms <= 0) {
            what.run();
            return;
        }
        long when = System.currentTimeMillis() + ms;
        runners.add(now -> {
            if (now < when) return true;
            if (state == State.WALK) what.run();
            return false;
        });
    }

    /** (Trials) What breaks in his next ticks. */
    Runnable trouble;
    private int broken;
    /** So many ticks may break one after another before the journey ends for it: about two seconds. */
    static final int BROKEN = 60;
    static final String BROKE = "Something on this road is broken, so you are home. The journey is saved: /rpg journey tries again, /rpg journey new begins another.";

    /** Does a part of the journey. If it breaks he is not left standing before a road that shows nothing: he goes home, and the journey is saved where it was. */
    private void carefully(String what, Runnable part) {
        try {
            part.run();
        } catch (RuntimeException e) {
            Quiet.once(what, e);
            log("breaks (%s) at %s, step %s: %s", what, where(), journey.step(), e);
            stop(world.getEntityStore().getStore(), BROKE);
        }
    }

    /** What is given back when a journey ends is given back piece by piece: one that breaks keeps none of the others from him. */
    static void piece(String what, Runnable part) {
        try {
            part.run();
        } catch (RuntimeException e) {
            Quiet.once(what, e);
        }
    }

    /** So often the band is asked in again, every half second, where the ground would not take it yet. */
    private static final int ASKED_IN = 20;
    private int askedIn;

    /**
     * The band stands round him where the journey begins or goes on, before anything is taken from him. The world takes no body on ground
     * that does not live yet, and on a slow machine he can be there before it does: then they are asked in again, and he is not sent home.
     * False: not now (begin() is called again), or not at all, and he is on his way home.
     */
    private boolean bandComes(Store<EntityStore> store, Ref<EntityStore> me, int at) {
        try {
            Clearing c = realm.clearings().get(at);
            realm.live(c.middle());
            Vector3d feet = at != 0 ? takeTo(store, me, at) : new Vector3d(store.getComponent(me, TransformComponent.getComponentType()).getPosition());
            if (band.stand(store, feet, c.yawOut())) return true;
        } catch (RuntimeException e) {
            Quiet.once("bringing the band in", e);
        }
        piece("the band goes again", () -> band.remove(store));
        if (++askedIn > ASKED_IN) {
            stop(store, "Your band could not be brought in, so you are home. /rpg journey tries it again.");
            return false;
        }
        if (askedIn == 1) log("the ground at clearing %d takes nobody yet: the band is asked in again", at);
        Compat.after(world, this::begin, 500);
        return false;
    }

    private String setUp(Store<EntityStore> store, Ref<EntityStore> me) {
        Player p = store.getComponent(me, Player.getComponentType());
        if (p == null) return "Could not find you as a player.";
        hotbarTaken = Hotbars.take(store, me, player);
        if (!hotbarTaken) return "Could not keep your hotbar safe, so the journey did not begin.";
        arm(store, me);
        HudManager hm = p.getHudManager();
        savedHud = EnumSet.noneOf(HudComponent.class);
        savedHud.addAll(hm.getVisibleHudComponents());
        Screens.taken(id, savedHud);
        hm.hideHudComponents(player, HIDDEN);
        hud = new BattleHud(player, kit, look.pages());
        hm.addCustomHud(player, hud);
        way = new WayHud(player, look.walk("screen"));
        way.calm(plugin.calm(id));
        if (look.walk("screen")) hm.addCustomHud(player, way);
        map = new MapHud(player, look.walk("map"));
        map.calm(plugin.calm(id));
        if (look.walk("map")) hm.addCustomHud(player, map);
        UICommandBuilder cmd = new UICommandBuilder();
        drawBand(cmd);
        BattleHud.rail(cmd, kit, 0, List.of(), -1, null, look.pics());
        BattleHud.foes(cmd, kit, List.of());
        BattleHud.barShown(cmd, false);
        BattleHud.cardShown(cmd, false);
        BattleHud.ribbon(cmd, kit, null, null, null);
        hud.send(cmd);
        return null;
    }

    /** The clearing the band stands at for the step in hand. */
    private int startAt() {
        int i = index(), n = realm.size();
        if (journey.where().land() != landNo()) return Stops.stop(Stops.LAND - 1, n);           // (the picks after a land's boss: they still stand where it fell)
        return switch (journey.step() == Journey.Step.PICK ? journey.after() : journey.step()) {
            case WALK, FORK -> Stops.before(i, n);
            case NIGHT -> Stops.night(i, n);
            case null, default -> Stops.stop(i, n);
        };
    }

    private int index() {
        return journey.where().passed() % Stops.LAND;
    }

    /** Puts the player at the near edge of a clearing, looking along the road. */
    private Vector3d takeTo(Store<EntityStore> store, Ref<EntityStore> me, int clearing) {
        return takeTo(store, me, clearing, null);
    }

    /** ... or looking at something there. */
    private Vector3d takeTo(Store<EntityStore> store, Ref<EntityStore> me, int clearing, Vector3d looks) {
        Clearing c = realm.clearings().get(clearing);
        double fx = -Math.sin(c.yawIn()), fz = -Math.cos(c.yawIn());
        Vector3d p = new Vector3d(c.middle().x - fx * 4, c.middle().y, c.middle().z - fz * 4);
        double y = Feet.floor(world, p.x, p.y, p.z, 2, 3);
        if (!Double.isNaN(y)) p.y = y;
        Battle.placeFacing(store, me, p, looks == null ? c.yawOut() : Realm.yaw(looks.x - p.x, looks.z - p.z));
        return p;
    }

    /** A tester's step (/rpg journey here): he stands on the way in, a few steps before what waits for him, and looks at it. Null, or why not. */
    String here(Store<EntityStore> store) {
        Ref<EntityStore> me = player.getReference();
        if (state != State.WALK || guide.next() == null || me == null || !me.isValid()) return "Nothing waits for you just now.";
        int c = guide.next().clearing();
        Vector3d goal = site != null && siteAt == c && !site.kind().equals("fork") ? site.fightAt() : spot(guide.aim());
        float in = realm.clearings().get(c).yawIn();
        for (double back : new double[]{12, 10, 8, 14, 6}) {
            Vector3d p = new Vector3d(goal.x + Math.sin(in) * back, goal.y, goal.z + Math.cos(in) * back);
            double y = Feet.floor(world, p.x, p.y, p.z, 4, 6);
            if (Double.isNaN(y)) continue;
            p.y = y;
            realm.live(p);
            float yaw = Realm.yaw(goal.x - p.x, goal.z - p.z);
            Battle.placeFacing(store, me, p, yaw);
            band.gather(store, p, yaw);
            log("a tester's step to %.0f %.0f %.0f, before clearing %d", p.x, p.y, p.z, c);
            return null;
        }
        return "There is no ground to stand on before what waits.";
    }

    /** The class's weapon in every slot of the emptied hotbar: whichever key was pressed last, it is in his hand. */
    private void arm(Store<EntityStore> store, Ref<EntityStore> me) {
        InventoryComponent.Hotbar hb = Hotbars.hotbar(store, me);
        if (hb == null) return;
        ItemContainer inv = hb.getInventory();
        inv.clear();
        List<Unit> party = journey.party();
        String cls = party.get(Battle.playerSeat(party)).def.name;
        List<String> may = new ArrayList<>(WEAPONS.getOrDefault(cls, List.of()));
        if (look.heroes.road(cls, step()) != null) may.addFirst(look.heroes.road(cls, step()));
        for (String w : may) {
            if (Item.getAssetMap().getAsset(w) == null) continue;
            for (short i = 0; i < inv.getCapacity(); i++) inv.setItemStackForSlot(i, new ItemStack(w, 1));
            return;
        }
        Quiet.note("no weapon for the road is in the game: a first strike needs F");
    }

    /** Is this what a hand carries on the road? */
    static boolean carries(ItemStack s) {
        if (s.getItemId().startsWith(Hands.ROAD)) return true;
        for (List<String> w : WEAPONS.values()) if (w.contains(s.getItemId())) return true;
        return false;
    }

    /** The step of what the band holds and wears: this land's (Heroes.step). The picks after a land's boss are still made in it: the better things are the next gate's. */
    int step() {
        return look.heroes.step(landNo());
    }

    private void disarm(Store<EntityStore> store, Ref<EntityStore> me) {
        InventoryComponent.Hotbar hb = Hotbars.hotbar(store, me);
        if (hb != null) hb.getInventory().clear();
    }

    /** A tester's jump: this journey is put away and another begins in the same land. */
    void hand(Store<EntityStore> store, Journey j, long seed) {
        if (state == State.DONE) return;
        state = State.DONE;
        Journeys.remove(this);
        Battle b = Battles.get(id);
        if (b != null && b.foot == this) b.drop(store);
        clear(store);
        giveBack(store, player.getReference());
        log("is put away for another");
        new OnFoot(plugin, player, realm, j, seed).begin();
    }

    /** Ends the walk, saved where it is; everything of the player's is given back and he goes home. */
    void stop(Store<EntityStore> store, String reason) {
        if (state == State.DONE) return;
        state = State.DONE;
        Journeys.remove(this);
        waitsNoMore();
        Battle b = Battles.get(id);
        if (b != null && b.foot == this) piece("letting go of a journey's fight", () -> b.drop(store));
        piece("clearing a journey away", () -> clear(store));
        Ref<EntityStore> me = player.getReference();
        if (me != null && me.isValid() && me.getStore() == store) giveBack(store, me);
        log("ends%s", reason == null ? "" : ": " + reason);
        if (reason != null) player.sendMessage(Message.raw(reason).color("#ffcf7a"));
        if (reason != null && !reason.startsWith(RpgPlugin.STOPS)) FootSaves.out(id, false);        // (one who quits, and a server that ends, leave him out there: Homes.returns)
        if (reason != null && reason.contains("saved")) Journeys.told(id);
        if (beyond != null) beyond.thenAccept(Realm::remove);       // (the next land, made for nobody now)
        Homes.leave(player, realm, ended || homeward);
    }

    private void clear(Store<EntityStore> store) {
        piece("the voices' end", () -> ear.ends(this));             // voice
        for (Runner r : List.copyOf(runners)) piece("what still stands of a moment", r::drop);
        runners.clear();
        piece("the light's end", () -> beacon.stand(null));
        piece("taking who waits away", () -> {
            if (waiting != null) waiting.remove(store);
        });
        waiting = null;
        piece("ending the place's game", () -> play(store, null));
        piece("taking the folk away", () -> folk.remove(store));
        piece("taking the band away", () -> band.remove(store));
        piece("taking the words away", () -> unlabel(store));
    }

    private void giveBack(Store<EntityStore> store, Ref<EntityStore> me) {
        if (hotbarTaken) piece("giving the hotbar back", () -> Hotbars.giveBack(store, me, id));
        hotbarTaken = false;
        piece("letting his body go", () -> ClipCue.release(store, me));
        piece("giving the camera back", camera::reset);
        piece("giving the light back", () -> Light.clear(player));
        piece("giving the screen back", () -> {
            Player p = store.getComponent(me, Player.getComponentType());
            if (p == null) return;
            if (hud != null) p.getHudManager().removeCustomHud(player, BattleHud.KEY);
            if (way != null) p.getHudManager().removeCustomHud(player, WayHud.KEY);
            if (map != null) p.getHudManager().removeCustomHud(player, MapHud.KEY);
            if (savedHud == null) return;
            p.getHudManager().setVisibleHudComponents(player, savedHud);
            Screens.free(id);
        });
    }

    /** His entity leaves the land by no doing of ours (he quits, the game closes, another world): his hotbar goes onto it before it is saved. */
    void leftWorld(Holder<EntityStore> holder) {
        if (state == State.DONE) return;
        state = State.DONE;
        Journeys.remove(this);
        waitsNoMore();
        piece("giving the hotbar back", () -> Hotbars.giveBack(holder, id));       // first of all: whatever breaks after this, his things are his
        piece("giving the hands back", () -> Hands.giveBack(holder, id));
        Battle b = Battles.get(id);
        if (b != null && b.foot == this) {
            b.state = Battle.State.DONE;
            Battles.remove(b);
        }
        piece("letting a leaving player go", () -> {
            if (b != null && b.foot == this) b.gone();
            else Tempo.client(player, 1f);
        });
        log("the player has left the land; the journey is saved at %s", where());
        if (beyond != null) beyond.thenAccept(Realm::remove);
        if (world.isAlive()) world.execute(() -> clear(world.getEntityStore().getStore()));
    }

    void save() {
        FootSaves.write(id, journey, chart, seed, realm.land(), realm.seed(), mouth, mouthWay);
    }

    // ================================================================================= the step in hand

    /** Looks at the step the rules are at and stands it: the one place where the journey goes on. */
    void onward() {
        if (state != State.DONE) carefully("the next step", this::stepOn);
    }

    private void stepOn() {
        Store<EntityStore> store = world.getEntityStore().getStore();
        learners.begins();
        chart.sees(journey);
        save();
        Journey.Purse p = journey.purse();
        log("step %s, %s, stop %d of %d, gold %d food %d potions %d dice %d", journey.step(), where(), journey.where().passed() + 1, journey.where().stops(), p.gold(), p.food(), p.potions(), p.dice());
        if (journey.step() != Journey.Step.OVER && journey.where().land() != landNo()) {
            boolean home = Homecoming.leads(journey, landNo());
            if (home) Homecoming.ahead(this, store);
            else beyond();                              // it is made while the band still picks
            if (journey.step() != Journey.Step.PICK) {
                if (home) goesHome();
                else nextLand();
                return;
            }
        }
        if (journey.step() != Journey.Step.WALK) mouth = -1;
        if (journey.step() != Journey.Step.NIGHT && !(learners.here() && learners.night())) {
            if (atFire) piece("the lamps go out", between::dawn);
            atFire = false;
        }
        hint(null, null, true);
        follow();
        piece("the voices at a step", () -> ear.step(this));               // voice
        piece("the evening's plates", this::evenings);
        switch (journey.step()) {
            case WALK -> walk(store);
            case FORK -> fork(store);
            case FIGHT -> fight(store);
            case PLACE -> place(store);
            case EVENT -> {
                unlabel(store);
                ask(Questions.event(journey, this));
            }
            case PICK -> {
                if (!learners.here()) picks(-1);
                else if (!learners.night() || camp(store, () -> learners.stand(world.getEntityStore().getStore()))) learners.stand(store);
            }
            case NIGHT -> night(store);
            case OVER -> over();
        }
    }

    // ---- what leads him

    /** The guide is told what waits now: at every step, and whenever the same step has something new to say. A question or a fight has nobody walking. */
    private void follow() {
        String mark = SitePlans.mark(realm.land());
        Next was = guide.next(), n = stall() ? null : learners.here() ? learners.next(startAt(), mark) : Next.of(journey, realm.size(), atFire, mark);
        roads();
        guide.step(n, n == null || mouth < 0 ? 0 : mouthWay);
        if (n == null) {
            beacon.stand(null);
            return;
        }
        if (was != null && was.kind() == n.kind() && was.clearing() == n.clearing()) return;
        log("leads to clearing %d, %s: \"%s\", open to step %.0f of the road", n.clearing(), n.what(), n.far(), guide.aimSteps());
        opened = true;
        if (n.kind() == Next.Kind.LEARN) chat(n.near());
        else if (journey.step() != Journey.Step.PICK) chat(journey.todo());         // the screen has it in eight words; the chat keeps it whole
        // the way to it opens; a place's own way on is open while he is in it, and the camp's when all have had their night
        Opens.next(realm, n.kind() == Next.Kind.FORK || n.kind() == Next.Kind.LEARN || n.kind().out() ? Math.min(realm.size() - 1, n.clearing() + 1) : n.clearing(), mouth);
    }

    /** The way of the route that the mouth he went into opens to. */
    private int mouthWay;
    /** When the map comes out by itself, for a new day; -1: not now. */
    private long dawns = -1;

    /** The map comes out: draws, with the day's road being lit; asked, to stand until he folds it. Only while he walks. */
    private void unfold(boolean draws, boolean asked) {
        if (map == null || state != State.WALK || out || crossing || journey.step() == Journey.Step.OVER) return;
        List<Unit> party = journey.party();
        BattleUnit mine = band.members.get(Battle.playerSeat(party));
        BattleHud.Face f = Faces.of(look, kit, mine);
        String round = f == null || f.piece() == null ? null : f.piece().replace("Face_", "FaceR_");
        openedAt = new Vector3d(mine.pos);
        openedOn = System.currentTimeMillis();
        Chart.Sheet sheet = chart.sheet(journey);
        map.open(sheet, Chart.line(journey), round != null && kit.has(round) ? Kit.path(round) : null, along(), draws, asked, System.currentTimeMillis());
        log("the map is out%s: %s Behind him: %s", asked ? " (asked for)" : "", Chart.line(journey), Chart.behind(sheet));
    }

    /** Where it came out, and when: it is folded as soon as he walks off with it before his eyes, once he has had a look (his game, Dec 24: it stood over the road for seven steps). */
    private Vector3d openedAt;
    private long openedOn;
    private static final double WALKS_OFF = 2.5;
    private static final long LOOKED = 1600;
    private boolean mapOut;

    /** Key 2 on the road, or /rpg map: it comes out, or he folds it. */
    void map() {
        if (map == null || state != State.WALK || out) return;
        if (map.up()) map.close(System.currentTimeMillis());
        else unfold(false, true);
    }

    /** Where on the land's road he is, counted in places of the map (a clearing each); between two of them by the steps he has gone. */
    private double along() {
        dev.fragment.rpg.foot.Route r = guide.road();
        int i = startAt();
        if (r == null || guide.at() == null) return Math.min(i, Chart.END);
        double s = guide.at().steps();
        for (int c = 0; c + 1 < r.size(); c++) {
            double a = r.steps(c), b = r.steps(c + 1);
            if (s < b || c + 2 == r.size()) return Math.max(0, Math.min(Chart.END, c + Math.max(0, Math.min(1, (s - a) / Math.max(1e-6, b - a)))));
        }
        return i;
    }

    /** One tick of the map: it stands, is walked with, sinks; and what stood in its way comes back. */
    private void mapped(Vector3d at, long now) {
        if (dawns >= 0 && now >= dawns && state == State.WALK && !out && !crossing) {
            dawns = -1;
            unfold(true, false);
        }
        if (map.up()) {
            if (state != State.WALK || out || crossing || openedAt != null && now - openedOn > LOOKED && flat(at, openedAt) > WALKS_OFF) map.close(now);
            else map.here(along());
        }
        if (map.up() != mapOut) heard.map(map.up(), map.stones(), runners, now);
        mapOut = map.up();
        map.send(now);
    }

    /** The camps and places that stand, by their clearing: what ground they have beyond it. */
    private final java.util.Map<Integer, PlacePlan> grounds = new java.util.HashMap<>();

    /** He has just walked out of the land before this one: what the band has got for it is shown at the gate (Arms). */
    private boolean fresh;

    OnFoot crossed() {
        fresh = true;
        return this;
    }

    /** Come back to on the way of a fork that was taken before. */
    OnFoot on(int mouth, int way) {
        this.mouth = mouth;
        this.mouthWay = way;
        return this;
    }

    /** What the map had of the journey when it was kept, or in the land before this one. */
    OnFoot with(Chart c) {
        chart = c;
        return this;
    }

    /** What waits has just opened: the next tick shows it (its light rises and flares, it is heard). */
    private boolean opened;

    /** A cart or a shrine: asked on the bar, nobody walks about in it. */
    private boolean stall() {
        return journey.step() == Journey.Step.PLACE && (journey.place().id().equals("trader") || journey.place().id().equals("shrine"));
    }

    /** The road as it is known now; it grows once, while the first of it is walked. */
    private void roads() {
        List<Clearing> c = realm.clearings();
        if (c == known) return;
        known = c;
        guide.road(Route.of(realm.trail, c.size()));
        if (guide.next() != null) opened = true;            // what waits may have a place only now
    }

    /** Where what waits really stands, now that its clearing is dressed. */
    private void aim(Vector3d at) {
        aim(at, false);
    }

    /** itself: the light and the count of steps are at it, not at what is raised over its clearing: "3 enemies: 7 steps" stood at a totem ten steps before them (his game, Dec 24). */
    private void aim(Vector3d at, boolean itself) {
        Vector3d tall = itself || guide.next() == null ? null : Opens.tall(realm, guide.next().clearing());
        guide.aim(tall != null ? tall.x : at.x, at.y, tall != null ? tall.z : at.z);
        // the walk's own light moves with it, without another flare
        if (!opened) beacon.move(spot(guide.aim()));
    }

    private static Vector3d spot(Trailing.Point p) {
        return new Vector3d(p.x(), p.y(), p.z());
    }

    /** One tick of being led: the line and the mark, the light and its call, the road's end, and what coming there does. False when the step has moved on. */
    private boolean led(Store<EntityStore> store, Ref<EntityStore> me, Vector3d at, boolean moving, long now, double dt) {
        roads();
        Vector3d from = Wander.thrown(id, at, now);
        if (from != null) {                                 // a hand that threw him: back where it took him
            Wander.stand(store, me, from, (float) headYaw(store, me));
            return true;
        }
        if (guide.next() == null) {
            way.hide();
            return true;
        }
        HeadRotation h = store.getComponent(me, HeadRotation.getComponentType());
        Guide.Out g = guide.tick(at.x, at.y, at.z, headYaw(store, me), h == null ? 0 : h.getRotation().pitch(), moving, dt);
        if (opened) {
            opened = false;
            beacon.stand(spot(guide.aim()));
            if (g.light()) {                                // into a place, at the fire: he is there, nothing calls him
                beacon.flare(store, me);
                SoundCue.sound(player, beacon.sound("wayOpens", Beacon.OPENS), look.ours() ? 1f : 0.8f, 1f);
            }
        }
        beacon.burn(g.light() && !close(at));
        beacon.tick(store, me, now);
        if (g.wisp() != null) beacon.wisp(store, me, spot(g.wisp()));
        if (g.chime() > 0) beacon.call(store, me, at, spot(guide.aim()), g.chime());
        String scene = ear.goal(this);              // voice: the meeting at the gate says what to do while it lasts
        if (scene == null && game != null && journey.step() == Journey.Step.PLACE) scene = game.line(journey.place());
        String about = scene != null && game != null ? Next.picture(Journey.Kind.PLACE, journey.place().id()) : guide.next().picture();
        if (g.call() != null && scene == null) {
            int s = band.calls(store, g.call(), now);
            voiced = s >= 0 && !taken() && ear.calls(this, s, g.call()) ? g.call() : null;       // voice
            log("%s calls: \"%s\"", s < 0 ? "nobody" : name(s), g.call());
            beacon.flare(store, me);
            beacon.call(store, me, at, spot(guide.aim()), 1);
        }
        String does = scene != null ? scene : g.line();
        way.line(does != null && does.equals(voiced) ? null : does, about, now);           // (what somebody says aloud does not stand on the strip as well)
        way.mark(g.mark());
        way.ways(g.ways());
        if (g.carried()) {
            if (now < fetched) return true;
            fetched = now + 4000;
            log("is %s off this step's road at %.0f %.0f %.0f: the band finds him", g.mark() == null ? "far" : g.mark().steps() + " steps", at.x, at.y, at.z);
            Vector3d to = takeTo(store, me, startAt());
            band.gather(store, to, realm.clearings().get(startAt()).yawOut());
            say("The band has found you.", null);
            return true;
        }
        Guide.Turn t = g.turn();
        if (t != null) {
            if (t.why() != null) log("turned round at %.0f %.0f %.0f: \"%s\"", at.x, at.y, at.z, t.why());
            if (t.back() && now >= fetched) {
                fetched = now + 700;
                double y = Feet.floor(world, t.x(), t.y(), t.z(), 2, 3);
                Wander.stand(store, me, new Vector3d(t.x(), Double.isNaN(y) ? t.y() : y, t.z()), Realm.yaw(t.dx(), t.dz()));
                log("set back on the road at %.0f %.0f", t.x(), t.z());
            } else if (Math.hypot(t.dx(), t.dz()) > 0.5) Wander.push(store, me, t.dx() * 6, 3.0, t.dz() * 6);
        }
        return !came(g);
    }

    /** What one of the band has called to him last, aloud. */
    private String voiced;

    /** Something else than the road has the screen: the map, a page to be answered, the first page. Nobody speaks over it. */
    boolean taken() {
        return state == State.ASK || map != null && map.up() || firstPage();
    }

    /** Until when he is not set back or fetched again: a teleport takes a moment. */
    private long fetched;

    /** So near that the thing itself is before him: no tall light in its middle any more. */
    private boolean close(Vector3d at) {
        double d = Math.hypot(at.x - guide.aim().x(), at.z - guide.aim().z());
        return d < switch (guide.next().kind()) {
            case FOES, QUIET -> 15;
            case MEET, FIRE -> 10;
            default -> 7;
        };
    }

    /** He has come to what waits: true if that moved the journey on. What asks for more than coming (enemies, a chest) is walking's. */
    private boolean came(Guide.Out g) {
        if (g.way() >= 0 && journey.step() == Journey.Step.FORK && site != null && g.way() < journey.fork().ways().size()) {     // its signs stand: a mouth is a way
            way.fork(List.of(), -1);
            log("takes way %d, %s", g.way() + 1, journey.fork().ways().get(g.way()).sign());
            mouthWay = guide.routeWay(g.way());
            note(journey.take(g.way()));
            mouth = g.way();
            onward();
            return true;
        }
        if (!g.there()) return false;
        switch (guide.next().kind()) {
            case QUIET -> meet(Met.CAUGHT, -1);
            case MEET -> {
                log("reaches %s", ahead.name());
                note(journey.arrive());
                onward();
            }
            case FIRE -> {
                log("reaches the fire");
                atFire = true;
                piece("the fire wakes", between::fire);
                onward();
            }
            case DAWN -> {
                log("walks out of the camp");
                note(journey.dawn());
                onward();
            }
            case LEARN -> {
                return learners.walksOn();
            }
            case INSIDE, OUT -> {
                log("leaves %s", journey.place().id());
                note(journey.leave());
                onward();
            }
            default -> {
                return false;
            }
        }
        return true;
    }

    /** The land this realm is, by its place in rpg/lands.json: 1, 2, 3. */
    private int landNo() {
        return Math.max(1, Lands.keys().indexOf(realm.land()) + 1);
    }

    /** The next land, once this one is behind them: being made, or made. */
    private CompletableFuture<Realm> beyond;
    private boolean crossing;

    /** Begins to make the next land, with the way home this one has: leaving it leads to where the player came from, not back into this one. */
    private void beyond() {
        if (beyond != null) return;
        World home = Universe.get().getDefaultWorld();
        Transform back = null;
        Ref<EntityStore> me = player.getReference();
        if (me != null && me.isValid() && me.getStore() == world.getEntityStore().getStore()) {
            Homes.Outside o = Homes.outside(me.getStore(), me);
            home = o.world();
            back = o.at();
        }
        String land = Journeys.landOf(journey);
        long asked = System.nanoTime();
        beyond = Realm.make(land, Journeys.landSeed(journey, seed), home, back, s -> { });
        beyond.whenComplete((r, ex) -> log("the next land (%s) %s after %.1f s", land, ex == null ? "stands" : "could not be made: " + ex, (System.nanoTime() - asked) / 1e9));
    }

    /** This land is behind them: as soon as the next one stands they walk out of the one into the other. */
    private void nextLand() {
        if (crossing) return;
        crossing = true;
        guide.step(null, 0);
        beacon.stand(null);
        shut();
        String next = Journeys.landOf(journey), name = Lands.get(next).name();
        say("Behind you: " + Lands.get(realm.land()).name() + ". Ahead", name);
        if (!beyond.isDone()) player.sendMessage(Message.raw("The road goes on into " + name + ". A moment: it is still being made.").color("#9fe39a"));
        Journeys.waits(id, true);
        Runnable goes = () -> beyond.whenComplete((r, ex) -> world.execute(() -> cross(r, ex)));
        boolean[] stands = {false};
        piece("the gate of the next land", () -> stands[0] = between.farewell(next, goes));      // once a land; it holds nobody's feet
        if (!stands[0]) goes.run();
    }

    /** This land is behind them, and home lies before the next one: the gate that comes up leads there. */
    private void goesHome() {
        if (crossing) return;
        crossing = true;
        guide.step(null, 0);
        beacon.stand(null);
        shut();
        say("Behind you: " + Lands.get(realm.land()).name() + ". Ahead", "Home");
        Homecoming.goes(this);
    }

    /** He is through the gate that leads home: the journey stands saved at the next land's gate, and everything of his is his again. */
    void homeward() {
        if (state == State.DONE) return;
        log("goes home with land %d behind him", landNo());
        homeward = true;
        FootSaves.out(id, false);
        Journeys.told(id);
        stop(world.getEntityStore().getStore(), null);
    }

    /** Through the gate home: whoever set out from anywhere goes there. */
    private boolean homeward;

    /**
     * He leaves while the next land is still being made for him: nobody waits for it any more. Said here and not when that land stands, for this one may
     * have closed behind him by then and does nothing more: he was refused every other journey for ever (seen in a trial, Dec 22).
     */
    private void waitsNoMore() {
        if (crossing) Journeys.waits(id, false);
    }

    private void cross(Realm r, Throwable ex) {
        if (state == State.DONE) {                      // he has gone home meanwhile, or quit: the journey is saved at the next land's gate
            if (r != null) r.remove();
            return;
        }
        Journeys.waits(id, false);
        Store<EntityStore> store = world.getEntityStore().getStore();
        if (ex != null) {
            Quiet.once("making the next land", ex);
            stop(store, "The next land could not be made. The journey is saved: /rpg journey tries again.");
            return;
        }
        state = State.DONE;
        Journeys.remove(this);
        Journeys.waits(id, true);
        clear(store);
        Ref<EntityStore> me = player.getReference();
        if (me != null && me.isValid() && me.getStore() == store) giveBack(store, me);
        log("goes on into %s", r.land());
        r.enter(player).whenComplete((v, x) -> {
            Journeys.waits(id, false);
            if (x != null) {                        // he still stands in the old land, or nowhere: home it is
                Quiet.once("walking into the next land", x);
                r.remove();
                player.sendMessage(Message.raw("The way into the next land did not open, so you are home. The journey is saved: /rpg journey goes on with it.").color("#ffcf7a"));
                realm.leave(player).whenComplete((q, xx) -> realm.remove());
                return;
            }
            realm.remove();
            r.world().execute(() -> {
                if (!Journeys.homeward(id)) {
                    new OnFoot(plugin, player, r, journey, seed).with(chart).crossed().begin();
                    return;
                }
                log("he asked to go home on the way over");           // (the journey is saved at this land's gate already, and his things are his)
                player.sendMessage(Message.raw("The journey is saved: /rpg journey goes on with it.").color("#ffcf7a"));
                Journeys.told(id);
                Homes.leave(player, r, false);
            });
        });
    }

    /** The stop in sight: dressed on its clearing, its enemies standing there; a fork is reached at once, its ways being at the way out of here. */
    private void walk(Store<EntityStore> store) {
        ahead = journey.ahead();
        shut();
        if (hourTo >= 0 && hourTo < 30) {               // the night is over
            hourTo = 30.1;
            band.call(store);
            dawns = System.currentTimeMillis() + 900;
        }
        if (ahead.kind() == Journey.Kind.FORK) {
            note(journey.arrive());
            onward();
            return;
        }
        int c = Stops.stop(index(), realm.size());
        log("ahead at clearing %d: %s%s, %s", c, ahead.kind(), ahead.id() == null ? "" : " " + ahead.id(), ahead.hidden() ? "hidden" : ahead.foes().isEmpty() ? ahead.look() : names(ahead.foes()) + " " + ahead.doing());
        clearSite(store);
        dress(c, ahead.kind().pack() ? ahead.kind().word : ahead.kind() == Journey.Kind.PLACE ? "place" : ahead.kind().word, ahead.id(), ahead.doing(), ahead.foes(), s -> {
            if (!ahead.foes().isEmpty()) stand(ahead.foes(), ahead.doing(), ahead.may(), ahead.unseen());
            Vector3d mid = new Vector3d();
            for (Spot f : s.foes()) mid.add(f.at());
            if (!ahead.foes().isEmpty() && !s.foes().isEmpty()) aim(mid.mul(1.0 / s.foes().size()), true);
            else aim(s.things().containsKey("speaker") ? s.things().get("speaker").at() : s.fightAt());
            Opens.next(realm, c, mouth);
        });
    }

    private static String names(List<Unit> foes) {
        List<String> out = new ArrayList<>();
        for (Unit u : foes) out.add((u.affix == null ? "" : u.affix.word + " ") + u.name);
        return String.join(", ", out);
    }

    private void clearSite(Store<EntityStore> store) {
        site = null;
        siteAt = -1;
        raw = null;
        changed.clear();
        trodden.clear();
        missed = 0;
        guide.alarm(false);
        if (waiting != null) waiting.remove(store);
        waiting = null;
        play(store, null);
        unlabel(store);
        piece("the camp's lamps", between::out);
    }

    /** The place's own game begins, or the one that was is put away. */
    private void play(Store<EntityStore> store, PlaceGame next) {
        PlaceGame was = game;
        game = next;
        if (was != null && was != next) was.remove(store);
    }

    /** Has a clearing dressed and says so when it stands. What was asked for later wins over what comes late. */
    private void dress(int clearing, String kind, String id, String doing, List<Unit> foes, Consumer<Site> then) {
        int n = ++asked;
        List<double[]> sizes = new ArrayList<>();
        for (Unit u : foes) {
            Look.UnitLook l = look.unit(u.name);
            double k = l == null || l.scale() <= 0 ? 1 : l.scale();           // (the lands' bosses are drawn larger than their boxes, Dec 24)
            sizes.add(l == null ? new double[]{1, 2} : new double[]{2 * k * l.box().halfWide(), k * l.box().tall()});
        }
        if (!realm.stands(clearing)) Compat.after(world, () -> {              // (the far part of the land is still being made: he is quicker than the game)
            if (state != State.DONE && n == asked && !realm.stands(clearing)) chat("The road ahead is still being laid: a moment.");
        }, 1500);
        realm.ready(clearing).thenComposeAsync(v -> Sites.dress(realm, clearing, kind, id, doing, sizes), world).whenComplete((s, ex) -> world.execute(() -> {
            if (state == State.DONE || n != asked) return;
            if ((ex != null || s == null) && clearing >= realm.clearings().size()) {         // no ground at all: there is no road there
                Quiet.once("dressing clearing " + clearing + " for " + kind, ex);
                elsewhere();
                stop(world.getEntityStore().getStore(), NO_ROAD);
                return;
            }
            if (ex != null || s == null) {                  // its things could not be put up: the stop is played on the bare ground, nobody is sent home for it
                Quiet.once("dressing clearing " + clearing + " for " + kind + ": bare ground", ex);
                log("clearing %d stays bare for %s", clearing, kind);
            }
            raw = ex != null ? null : s;
            site = SiteGaps.fill(realm, realm.clearings().get(clearing), raw != null ? raw : SiteGaps.bare(realm, realm.clearings().get(clearing), kind, id, sizes.size(), guide.mouths()));
            siteAt = clearing;
            PlacePlan drawn = PlacePlan.of(realm.land(), kind, id);          // the ground it has beyond the clearing is his to walk on (a fork's signs later stand beside it)
            if (raw != null && drawn != null && drawn.fits(realm.trail, clearing)) grounds.put(clearing, drawn);
            piece("the folk at a stop", () -> folk.stand(site, clearing));
            carefully("what stands at clearing " + clearing, () -> then.accept(site));
        }));
    }

    private List<Unit> dueFoes = List.of();
    private String dueDoing;
    private List<Met> dueMay = List.of();
    private boolean dueUnseen;

    /** Stands a pack at the site; where the ground there does not live yet (nobody near), it is tried again until it does. */
    private void stand(List<Unit> foes, String doing, List<Met> may, boolean unseen) {
        dueFoes = foes;
        dueDoing = doing;
        dueMay = may;
        dueUnseen = unseen;
        standNext = 0;
    }

    private void standDue(Store<EntityStore> store, long now) {
        if (dueFoes.isEmpty() || site == null || now < standNext) return;
        Waiting w = Waiting.stand(this, store, dueFoes, site, dueDoing, dueMay, dueUnseen);
        if (w.foes.size() < dueFoes.size()) {
            w.remove(store);
            standNext = now + 1000;
            Quiet.note("the enemies ahead cannot stand yet: tried again");
            return;
        }
        waiting = w;
        dueFoes = List.of();
        log("%d wait at clearing %d, %s", w.foes.size(), siteAt, w.doing);
        Battle.foresee(look, kit, store, band.members, w.foes);
    }

    /** They are met: the rules hear how, and the fight begins (or they scatter). */
    private void meet(Met how, int foe) {
        Store<EntityStore> store = world.getEntityStore().getStore();
        if (waiting != null && how != Met.AMBUSH) waiting.wake(store, band.members.get(band.mine).pos);
        log("met %s%s", how, foe >= 0 ? ", foe " + foe + " struck" : "");
        note(journey.arrive(how, foe, foe >= 0 ? band.mine : -1));
        onward();
    }

    /** A blow has landed on a body that waits. */
    void struck(Ref<EntityStore> body) {
        if (state != State.WALK || waiting == null) return;
        if (journey.step() == Journey.Step.WALK) {
            int foe = waiting.index(body, ahead.foes());
            if (foe < 0) return;
            if (waiting.met.mayStrike()) meet(Met.AMBUSH, foe);
            else meet(ahead.may().contains(Met.SEEN) ? Met.SEEN : ahead.may().getFirst(), -1);
        } else if (journey.step() == Journey.Step.PLACE && journey.place().mayStrike()) {
            int foe = waiting.index(body, journey.place().foes());
            if (foe < 0) return;
            log("strikes foe %d of the place", foe);
            note(journey.strike(foe, band.mine));
            onward();
        }
    }

    // ---- a fight

    /** The body a unit of the fight already has, or null. */
    BattleUnit standing(Unit u) {
        return waiting == null ? null : waiting.of(u);
    }

    private void fight(Store<EntityStore> store) {
        int c = Stops.stop(index(), realm.size());
        if (site == null || siteAt != c) {              // come back to in the middle of a fight: its clearing is dressed first
            Journey.Meeting m = journey.meeting();
            clearSite(store);
            dress(c, m.kind().pack() ? m.kind().word : "fight", null, null, m.foes(), s -> fight(world.getEntityStore().getStore()));
            return;
        }
        dueFoes = List.of();
        Ref<EntityStore> me = player.getReference();
        play(store, null);
        if (waiting != null) waiting.release(store);
        unlabel(store);
        signs(store, null);
        asking = null;
        cameraOut(store, me);
        easeAt = -1;
        disarm(store, me);
        way.bare();
        way.send(System.currentTimeMillis());
        map.close(System.currentTimeMillis());
        slate(true);
        tablet.away();
        Player p = store.getComponent(me, Player.getComponentType());
        if (p != null) p.getHudManager().hideHudComponents(player, Battle.HIDDEN);
        band.call(store);
        state = State.FIGHT;
        says.clear();                                   // what was still to be told on the road is old by the time he walks again
        saidUntil = 0;
        String why = Battle.onFoot(this, store, site.fightAt(), site.fightYaw()), opens = opening;
        opening = "";
        if (why != null) stop(store, why + "; the journey is saved before it.");
        else piece("a fight's first words", () -> Battles.get(id).opens(opens));
    }

    /** So long the others cheer on when a fight is won and he is his own again, ms. */
    private static final long CHEERS = 1100;

    /** The Battle is over and has let go: the rules take the fight back, and the journey goes on from where everyone stands. */
    void fought(Battle b, long now) {
        Store<EntityStore> store = world.getEntityStore().getStore();
        Ref<EntityStore> me = player.getReference();
        waiting = null;
        state = State.WALK;
        Journey.Told t = journey.fought(b.fight);
        boolean last = b.fight.result.win && journey.step() == Journey.Step.OVER;       // the last boss: from its picture straight on to the last gate (over)
        if (b.fight.result.win) band.cheersOn(store, CHEERS);
        band.back(store, b.party);
        arm(store, me);
        Player p = store.getComponent(me, Player.getComponentType());
        if (p != null && savedHud != null) {
            p.getHudManager().setVisibleHudComponents(player, savedHud);
            p.getHudManager().hideHudComponents(player, HIDDEN);
        }
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.rail(cmd, kit, 0, List.of(), -1, null, look.pics());
        BattleHud.foes(cmd, kit, List.of());
        BattleHud.ribbon(cmd, kit, null, null, null);
        long goes = now - Moment.LONG + Moment.GOES;
        if (b.crest != null && now < b.crestAt + Moment.LONG && !last) {          // a won fight is over before its crest is: it goes as his own eyes come back, and what was won is said when it has gone (one lay on the other, his game, Dec 24)
            piece("the fight's crest", () -> crest(b.crest, b.fight.result.win ? Math.min(b.crestAt, goes) : b.crestAt));
            if (b.fight.result.win) tablet.after(crestUntil - now + 40);
        } else {
            Moment.none(cmd);
        }
        BattleHud.tab(cmd, kit, null, null, null);
        for (String panel : SceneCue.PANELS) BattleHud.show(cmd, panel, true);          // (a won scene leaves them away to its end)
        victory = b.fight.result.win;
        slated = !victory;
        if (slated) drawBand(cmd);
        else noBand(cmd);
        hud.send(cmd);
        if (last) {
            piece("the last fight's things", () -> bare(t));
            onward();
            return;
        }
        note(t);
        if (b.fight.result.win) {
            piece("he looks along the road", () -> looksOn(store, me));
            piece("what they won", () -> spoils(store, b, t, now));
        }
        if (!b.fight.result.win && journey.step() != Journey.Step.OVER) {      // the band has carried him back to last night's fire, or to the gate
            clearSite(store);
            Clearing back = realm.clearings().get(startAt());
            Vector3d[] ember = {null};
            piece("the fire they are carried to", () -> ember[0] = between.burning(back.middle()));
            Vector3d at = takeTo(store, me, startAt(), ember[0]);
            float way = ember[0] == null ? back.yawOut() : Realm.yaw(ember[0].x - at.x, ember[0].z - at.z);
            band.gather(store, at, way);
            fetched = System.currentTimeMillis() + 3000;
            piece("they are helped up", () -> between.carried(ember[0], way));
        }
        onward();
    }

    /**
     * The last boss is down: what it brought is said in the chat alone, since nobody buys anything any more, and what the band had put up for the picture goes with it. In his
     * game (Dec 24) he stood among them for four seconds with a face before his eyes, and the boss's trophy hid all four of them before the last gate.
     */
    private void bare(Journey.Told t) {
        chart.told(journey, t);
        if (!t.lines().isEmpty()) chat(named(String.join(" ", t.lines())));
        if (!t.changes().isEmpty()) log("changes: %s", t.changes().stream().map(c -> c.what() + (c.seat() < 0 ? "" : " " + c.seat()) + " " + c.from() + ">" + c.to()).toList());
        bind();
        for (int i = runners.size() - 1; i >= 0; i--) {
            if (!(runners.get(i) instanceof PieceCue p)) continue;
            runners.remove(i);
            p.drop();
        }
    }

    /** Where a thing the band has put up stands when he has his own eyes back: so far from them, so far off the way he looks (his picture is 96 degrees wide: its middle half ends at 29, and a thing a block wide at five blocks takes 11 to each side). */
    private static final double[] ASIDE = {5, 5.8, 6.6, 4.5}, OFF = {41, 45, 50, 56};

    /**
     * A won fight's scene is over and he has his own eyes back: he stands where he stood, looks along the way out of here, and the band's standard and what it took of a
     * boss stand at the side of that way (seen Dec 24: the pole right before his eyes, and after the boss he looked at his friends). The picture is cut to: the lens stood before his face.
     */
    private void looksOn(Store<EntityStore> store, Ref<EntityStore> me) {
        int c = siteAt >= 0 && siteAt < realm.clearings().size() ? siteAt : Stops.before(index(), realm.size());
        float yaw = realm.clearings().get(c).yawOut();
        Vector3d at = new Vector3d(band.members.get(band.mine).pos), eye = new Vector3d(at).add(0, 1.6, 0);
        Battle.placeFacing(store, me, at, yaw);
        if (out) easeAt = System.currentTimeMillis() + 120;             // (his head has turned by then)
        List<Vector3d> taken = new ArrayList<>();
        for (int i = 0; i < band.members.size(); i++) if (i != band.mine && band.members.get(i).live()) taken.add(band.members.get(i).pos);
        int nth = 0, stands = 0;
        for (Runner r : runners) {
            if (!(r instanceof PieceCue p) || !p.keep || !p.look.stays() || !p.there()) continue;
            if (!p.ours()) {
                sleeps(p, at, eye, yaw);
                taken.add(p.at);
                continue;
            }
            Vector3d to = aside(at, eye, yaw, nth++ % 2 == 0 ? 1 : -1, taken);
            if (to == null) {
                p.goes(System.currentTimeMillis());                     // no room beside the way: it goes
                continue;
            }
            taken.add(to);
            p.moves(to, PieceCue.toward(to, eye));
            stands++;
        }
        log("he looks along the road out of clearing %d, %d things of the scene beside it, %d had no room", c, stands, nth - stands);
    }

    /** The bear the Void has let go of (SceneCue, "lies") sleeps on where it fell, but so far off the way he will walk that he does not go through it. */
    private void sleeps(PieceCue p, Vector3d at, Vector3d eye, float yaw) {
        double fx = -Math.sin(yaw), fz = -Math.cos(yaw), dx = p.at.x - at.x, dz = p.at.z - at.z;
        double along = dx * fx + dz * fz, off = -dx * fz + dz * fx;
        if (along < 0 || Math.abs(off) >= BESIDE) return;
        for (int side : off < 0 ? new int[]{-1, 1} : new int[]{1, -1}) {
            Vector3d to = new Vector3d(at.x + fx * along - fz * BESIDE * side, at.y, at.z + fz * along + fx * BESIDE * side);
            double y = Feet.floor(world, to.x, at.y, to.z, 1.3, 1.6);
            if (Double.isNaN(y)) continue;
            to.y = y;
            if (Feet.free(world, eye, new Vector3d(to).add(0, 1, 0)) < 0.97) continue;
            p.moves(to, PieceCue.toward(to, eye));
            return;
        }
    }

    /** How far from the middle of his way it sleeps, blocks. */
    private static final double BESIDE = 3.4;

    /** A place at the side of the way he looks, on one side first and then the other, seen from his eyes and with nobody in it; null if there is none. */
    private Vector3d aside(Vector3d at, Vector3d eye, float yaw, int first, List<Vector3d> taken) {
        for (double far : ASIDE) for (int side : new int[]{first, -first}) for (double off : OFF) {
            double a = yaw - side * Math.toRadians(off);
            Vector3d p = new Vector3d(at.x - Math.sin(a) * far, at.y, at.z - Math.cos(a) * far);
            double y = Feet.floor(world, p.x, at.y, p.z, 1.3, 1.6);
            if (Double.isNaN(y)) continue;
            p.y = y;
            boolean free = true;
            for (Vector3d t : taken) free &= Math.hypot(t.x - p.x, t.z - p.z) > 1.7;
            if (free && Feet.free(world, eye, new Vector3d(p).add(0, 1.2, 0)) > 0.97) return p;
        }
        return null;
    }

    /** What the fight gave bursts up where the last of them lay and flies to the band, while he walks on already (stage.Spoils). */
    private void spoils(Store<EntityStore> store, Battle b, Journey.Told t, long now) {
        if (!SpoilsCue.there()) return;
        BattleUnit lay = b.stage == null || b.stage.fell() == null ? null : b.of(b.stage.fell());
        List<dev.fragment.rpg.stage.Spoils.Bit> all = SpoilsCue.of(t, false, band.members.size());
        if (lay == null || all.isEmpty()) return;
        heard.role("spoils", "burst");
        runners.add(new SpoilsCue(store, all, lay.pos, i -> band.members.get(Math.min(i, band.members.size() - 1)).pos,
                (bit, i) -> heard.role("spoils", bit.piece(), 1 + 0.022f * i), now));           // each as what it is, and every one a little higher
    }

    /** What a lost fight is called: a small story, not a verdict (the lead, Dec 22). The ribbon has it in two lines. */
    String[] lost() {
        if (journey.lossesLeft() <= 0) return new String[]{"The road ends here", null};
        return new String[]{"Carried back", journey.where().day() <= 1 ? "to the gate" : "to the fire"};
    }

    // ---- a fork

    private Journey.Fork fork;
    private int wayShown = -1;

    private void fork(Store<EntityStore> store) {
        shut();
        fork = journey.fork();
        wayShown = -1;
        int c = Stops.before(index(), realm.size());
        StringBuilder b = new StringBuilder();
        for (Journey.Way w : fork.ways()) b.append(b.isEmpty() ? "" : " | ").append(w.sign()).append(": ").append(String.join(", ", w.lines()));
        log("a fork at the way out of clearing %d: %s", c, b);
        clearSite(store);
        dress(c, "fork", String.valueOf(fork.ways().size()), null, List.of(), s -> {
            for (int i = 0; i < fork.ways().size() && i < s.ways().size(); i++) {
                Journey.Way w = fork.ways().get(i);
                if (raw != null) Sites.way(realm, raw, i, w.sign(), w.mouth(), w.kind().word);
                else label("way" + i, new Vector3d(s.ways().get(i).at()).add(0, 2.4, 0), w.sign());
            }
            List<Trailing.Point> mouths = new ArrayList<>();
            for (int i = 0; i < fork.ways().size() && i < s.ways().size(); i++) mouths.add(new Trailing.Point(s.ways().get(i).at().x, s.ways().get(i).at().y, s.ways().get(i).at().z));
            if (!mouths.isEmpty()) guide.mouths(mouths, fork.ways().stream().map(Journey.Way::sign).toList(), fork.ways().stream().map(w -> Next.picture(w.kind(), w.id())).toList());
            Opens.next(realm, Math.min(realm.size() - 1, c + 1), -1);
        });
    }

    /** The sheets of its ways while he is near a fork, that of the mouth he stands before lit; walking into it takes it (came). */
    private void atFork(Vector3d at) {
        int near = -1;
        double d = 7, all = Double.MAX_VALUE;
        for (int i = 0; i < site.ways().size() && i < fork.ways().size(); i++) {
            double x = flat(at, site.ways().get(i).at());
            all = Math.min(all, x);
            if (x < d) {
                d = x;
                near = i;
            }
        }
        if (all > SIGNS) {                              // too far off to read a sign
            way.fork(List.of(), -1);
            wayShown = -1;
            return;
        }
        if (near != wayShown && near >= 0) heard.role("wayLifts");
        wayShown = near;
        List<WayHud.Way> ways = new ArrayList<>();
        for (Journey.Way w : fork.ways()) ways.add(new WayHud.Way(Next.picture(w.kind(), w.id()), w.sign(), String.join(" ", w.lines())));
        way.fork(ways, near);
    }

    /** So near a fork's mouths the ways' sheets are before him: as near as the marks stand over them (foot.Guide). */
    private static final double SIGNS = 26;

    // ---- a place

    private long quietUntil;
    /** The branches of this place that have snapped already, and how high he stood before his feet left the ground. */
    private final Set<String> trodden = new java.util.HashSet<>();
    private double highest = Double.NEGATIVE_INFINITY;

    private void place(Store<EntityStore> store) {
        Journey.Place p = journey.place();
        int c = Stops.stop(index(), realm.size());
        boolean stall = p.id().equals("trader") || p.id().equals("shrine");
        if (site == null || siteAt != c) {              // come back to
            clearSite(store);
            dress(c, stall ? p.id() : "place", stall ? null : p.id(), "asleep", p.foes(), s -> place(world.getEntityStore().getStore()));
            return;
        }
        if (stall) {
            ask(Questions.wares(journey, this));
            return;
        }
        boolean feet = site.things().containsKey("short") && site.things().containsKey("long");
        if (p.choosesWay() && !feet) {
            ask(Questions.wayUp(journey, this));
            return;
        }
        if (p.choosesWay()) {
            label("short", new Vector3d(site.things().get("short").at()).add(0, 2.2, 0), "The short way");
            label("long", new Vector3d(site.things().get("long").at()).add(0, 2.2, 0), "The long way");
        } else {
            label("short", new Vector3d(), "");
            label("long", new Vector3d(), "");
        }
        shut();
        if (game == null) play(store, PlaceGame.of(this, store, p, site, raw));
        if (game != null) game.step(store, p);
        if (site.things().containsKey("out") && guide.next().kind() == Next.Kind.OUT) aim(site.things().get("out").at());
        if (waiting == null && dueFoes.isEmpty() && game == null && !p.id().equals("seam") && !p.foes().isEmpty()) stand(p.foes(), "asleep", List.of(Met.SEEN), true);
        if (game == null) for (Journey.Thing t : p.things()) {
            Spot s = site.things().get(t.id());
            if (s != null) label(t.id(), new Vector3d(s.at()).add(0, 1.4, 0), t.open() ? "" : t.name() + (t.need() > 0 ? " " + t.have() + "/" + t.need() : ""));
        }
        for (Journey.Thing t : p.things()) if (t.open()) change(t.id(), p.id().equals("seam") ? "Off" : "OpenWindow");
    }

    /** Shows once that something here was used: its block takes one of its own states. */
    private void change(String id, String state) {
        if (raw == null || !changed.add(id + state)) return;
        for (Map<String, Spot> all : List.of(raw.things(), raw.stations())) {
            for (String k : all.keySet()) if (k.equalsIgnoreCase(id) && all.get(k).block() != null) {
                Sites.changed(realm, raw, k, state);
                return;
            }
        }
    }

    /** What a foot has done here that is heard: a dry branch stepped on, sleepers run past, a fall in the ruin. Null for nothing. */
    private String careless(Journey.Place p, Vector3d at, boolean crouched, boolean sprinting, boolean ground, long now) {
        double fell = highest - at.y;
        if (ground) highest = at.y;
        else highest = Math.max(highest, at.y);
        if (now < quietUntil || p.id().equals("seam") || p.foes().isEmpty()) return null;
        if (p.id().equals("ruin")) return ground && fell > 2.6 && !p.choosesWay() ? "a fall of " + Math.round(fell) + " blocks" : null;
        if (ground && fell > 2.6) return "a fall of " + Math.round(fell) + " blocks";                  // from the bones over the sleepers
        for (Map.Entry<String, Spot> e : site.things().entrySet()) {
            if (!e.getKey().startsWith("twig:") && !e.getKey().startsWith("noise:") || trodden.contains(e.getKey())) continue;
            if (crouched || flat(at, e.getValue().at()) > 0.8) continue;
            trodden.add(e.getKey());
            return "a branch (" + e.getKey() + ")";
        }
        return sprinting && waiting != null && waiting.within(at, 6.5) >= 0 ? "running past sleepers" : null;
    }

    /** (A place's game) The next thing here is his. */
    void takes(String thing) {
        told(journey.touch(thing, band.mine));
    }

    /** (A place's game) It went wrong: the rules count it. */
    void slips() {
        told(journey.slip(band.mine));
    }

    /** (A place's game) Those who live here stand at their places from now on, awake, and leave him alone until he goes in to them. */
    void lair(Journey.Place p) {
        if (waiting == null && dueFoes.isEmpty()) stand(p.foes(), "watching", List.of(Met.SEEN), true);
        for (Journey.Thing t : p.things()) {
            Spot s = t.open() ? null : site.things().get(t.id());
            if (s != null) label(t.id(), new Vector3d(s.at()).add(0, 1.9, 0), t.name());
        }
    }

    private void inPlace(Store<EntityStore> store, double dt, Vector3d at, boolean crouched, boolean sprinting, boolean ground, long now) {
        Journey.Place p = journey.place();
        if (game != null) {
            PlaceGame g = game;
            g.tick(store, player.getReference(), p, now, dt, at);
            if (g != game || state != State.WALK || out || journey.step() != Journey.Step.PLACE) return;         // it has moved the journey on
            p = journey.place();
            String[] h = game.hint(p, at);
            Journey.Thing near = h != null ? null : thing(p, at);
            if (h != null) hint(h[0], h[1], false);
            else if (near != null && game.may(near)) hint(near.name(), near.touch(), true);
            else hint(null, null, true);
            return;
        }
        if (p.choosesWay()) {
            for (String way : new String[]{"short", "long"}) {
                Spot s = site.things().get(way);
                if (flat(at, s.at()) > Math.max(1.6, s.reach())) continue;
                hint(way.equals("short") ? "The short way" : "The long way", way.equals("short") ? "Up over broken ledges. A fall is heard below." : "Round by the old stair. Safe, but you come late to your fire.", true);
                return;
            }
        }
        String heard = careless(p, at, crouched, sprinting, ground, now);
        if (heard != null) {
            quietUntil = now + 4000;
            log("careless: %s", heard);
            told(journey.slip(band.mine));
            return;
        }
        Journey.Thing near = thing(p, at);
        if (near != null) hint(near.name(), near.may() ? near.touch() : near.why(), near.may());
        else if (p.mayStrike() && waiting != null && waiting.within(at, 2.6) >= 0) hint("Strike first", "Hit it, or press F. Your band acts first.", true);
        else hint(null, null, true);
    }

    /** What lies farther above or below him than this is on another storey (a tower's loft, a deck over the beds). */
    private static final double STOREY = 2.4;

    private Journey.Thing thing(Journey.Place p, Vector3d at) {
        Journey.Thing best = null;
        double d = Double.MAX_VALUE;
        for (Journey.Thing t : p.things()) {
            Spot s = site.things().get(t.id());
            if (s == null || t.open() || Math.abs(s.at().y - at.y) > STOREY) continue;
            double x = flat(at, s.at());
            if (x <= s.reach() && x < d) {
                d = x;
                best = t;
            }
        }
        return best;
    }

    // ---- the picks

    /** The picks on the bar: of the one hero in this seat, who was put first; -1: whatever the rules ask next (a lesson; one hero after another, look.json walk.picks "row"). */
    void picks(int seat) {
        Road r = Road.picks(journey, seat);
        List<String> forms = new ArrayList<>();
        ask(new Asks() {
            @Override
            public List<Road.Choice> choices() {
                return r.choices();
            }

            @Override
            public String where() {
                return r.where();
            }

            @Override
            public String ask() {
                return r.ask();
            }

            @Override
            public String carried() {
                return r.carried();
            }

            @Override
            public dev.fragment.rpg.stage.Page page() {
                return r.page();
            }

            @Override
            public String pick(int i) {
                boolean turns = Roadside.turns(Roadside.page(look, this), i);       // a spell's forms are looked at: the question stands
                String becomes = r.step() == Road.Step.EVOLVE && i >= 0 && i < r.choices().size() ? r.choices().get(i).name() : null;
                String why = r.pick(i);
                if (why != null || turns) return why;
                if (becomes != null) forms.add(becomes);
                learners.changed();
                // the page has said it already ("Fireball is Meteor now"); in the chat it lay over the next page's lower left (Dec 23): to the log alone
                for (String l : r.news()) log("says: %s", seat < 0 ? l : learners.named(seat, l));
                bind();
                save();
                boolean over = r.step() == Road.Step.OVER || seat < 0 && learners.here();      // (the lesson is given: from here on each hero is asked for their own)
                if (over && seat >= 0) learners.through(world.getEntityStore().getStore(), seat, !forms.isEmpty());
                if (over && seat >= 0 && shows(seat, forms)) return null;               // (the page is closed: what the spell has become is seen, then the journey goes on)
                if (over) onward();
                else if (asking != null) {
                    asking.raised = -1;
                    asking = new Asking(OnFoot.this, this);
                    if (seat >= 0) picture(world.getEntityStore().getStore(), this);       // (a spell to let go is asked on a tablet, not on cards: they stand elsewhere beside it)
                    asking.show();
                }
                return null;
            }
        });
    }

    // ---- the night

    /** The hour the player sees at camp: where the sky stands now and where it goes; below 0 the land's own. */
    private double hour = -1, hourTo = -1;
    private int seated = -1;

    private void night(Store<EntityStore> store) {
        if (!camp(store, () -> night(world.getEntityStore().getStore()))) return;
        Journey.Night n = journey.night();
        shut();
        int free = n.free().size();
        for (Journey.Station st : n.stations()) {
            Spot s = site.stations().get(st.task().word);
            if (s != null) label(st.task().word, new Vector3d(s.at()).add(0, 1.9, 0), st.name());
        }
        word("sleep", "The beds");
        word("trader", "The trader");
        word("pack", "The pack");
        word("road", "The road out");
        hourTo = 19.4 + 7.5 * n.done().size() / Math.max(1.0, n.done().size() + free);
        settle(store, n.done());
    }

    /** Whether tonight's camp stands. If not, it is put up while the evening comes, and then the step goes on. */
    private boolean camp(Store<EntityStore> store, Runnable then) {
        int c = Stops.night(index(), realm.size());
        if (site != null && siteAt == c && site.kind().equals("camp")) return true;
        clearSite(store);
        seated = -1;
        shut();
        hour = 18.2;
        hourTo = 19.4;
        dress(c, "camp", null, null, List.of(), s -> {
            aim(s.fightAt());
            if (raw != null) piece("the camp made theirs", () -> {
                List<Camp.Put> theirs = Camp.furnish(raw, journey.party().stream().map(u -> u.def.name).toList(), journey.beaten());
                log("the camp is theirs: %d of %d things stand, %d creatures beaten", Sites.furnish(realm, raw, theirs), theirs.size(), journey.beaten().size());
            });
            Opens.next(realm, c, -1);
            piece("the evening at the camp", () -> between.camp(s));
            then.run();
        });
        return false;
    }

    private void word(String station, String text) {
        Spot s = site.stations().get(station);
        if (s != null) label(station, new Vector3d(s.at()).add(0, 1.9, 0), text);
    }

    /** What each does tonight, beside their plates; it goes with the night. */
    private void evenings() {
        if (!hud.pages) return;
        UICommandBuilder cmd = new UICommandBuilder();
        PageView.evenings(cmd, kit, journey.step() == Journey.Step.NIGHT ? PageView.evenings(kit, look, journey.night(), band.members.size(), this::name) : null);
        hud.send(cmd);
    }

    /** Everyone where the night has them: at their station, asleep, or on a seat by the fire. */
    private void settle(Store<EntityStore> store, List<Journey.Done> done) {
        if (!atFire && !lead.home(guide) && seated < 0) return;
        seated = done.size();
        int seat = 0;
        Set<Integer> busy = new java.util.HashSet<>();
        for (Journey.Done d : done) {
            Spot s = site.stations().get(d.task().word);
            if (s == null) continue;
            busy.add(d.seat());
            if (d.task() == Journey.Task.COOK) change("cook", "On");
            if (d.task() == Journey.Task.SLEEP) {
                Spot bed = site.things().get("bed:" + (d.seat() + 1));              // each in their own corner
                if (bed != null) s = bed;
            }
            band.send(d.seat(), s, d.task() == Journey.Task.SLEEP ? band.clip(d.seat(), "lie") : d.task() == Journey.Task.WATCH || d.task() == Journey.Task.SCOUT ? band.clip(d.seat(), "watch") : band.clip(d.seat(), "talk"));
            if (d.other() >= 0) {
                busy.add(d.other());
                band.send(d.other(), new Spot(s.id(), new Vector3d(s.at()).add(1.2, 0, 0.6), s.yaw(), 0, null), band.clip(d.other(), "talk"));
            }
        }
        for (int i = 0; i < band.members.size(); i++) {
            if (i == band.mine || busy.contains(i) || seat >= site.seats().size()) continue;
            band.send(i, site.seats().get(seat++), band.clip(i, "sit"));
        }
    }

    private void atCamp(Vector3d at) {
        if (seated < 0) settle(world.getEntityStore().getStore(), journey.night().done());      // near enough to the fire they go and sit down
        int friend = friend(at);
        String s = friend < 0 ? station(at) : null;
        if (s == null) {
            hint(friend < 0 ? null : name(friend), friend < 0 ? null : "Say hello.", true);
            return;
        }
        switch (s) {
            case "sleep" -> hint("The beds", "Send a hero to sleep until dawn.", true);
            case "trader" -> hint("The trader", "Buy something for the road.", true);
            case "pack" -> hint("The pack", "Drink a potion.", true);
            case "road" -> hint("The road out", journey.night().free().isEmpty() ? "Break camp, or just walk on." : "Break camp. Whoever has nothing to do sleeps.", true);
            default -> {
                for (Journey.Station st : journey.night().stations()) {
                    if (st.task().word.equals(s)) hint(st.name(), st.open() ? st.line() : st.why(), st.open());
                }
            }
        }
    }

    /** So near one of the band F at the fire is for them, blocks. */
    private static final double FRIEND = 2.6;

    /** Whoever of the band he stands before at the camp, awake, and nearer to him than what there is to do there; -1: nobody. */
    int friend(Vector3d at) {
        int best = -1;
        double d = FRIEND;
        for (int i = 0; i < band.members.size(); i++) {
            BattleUnit u = band.members.get(i);
            double x = u.live() && !u.player && u.unit.hp > 0 && Math.abs(u.pos.y - at.y) <= STOREY ? flat(at, u.pos) : 1e6;
            if (x > d || sleeps(i)) continue;
            d = x;
            best = i;
        }
        String s = best < 0 ? null : station(at);
        return s != null && flat(at, site.stations().get(s).at()) < d ? -1 : best;
    }

    private boolean sleeps(int seat) {
        for (Journey.Done done : journey.night().done()) if (done.seat() == seat && done.task() == Journey.Task.SLEEP) return true;
        return false;
    }

    private String station(Vector3d at) {
        String best = null;
        double d = Double.MAX_VALUE;
        for (Map.Entry<String, Spot> e : site.stations().entrySet()) {
            double x = flat(at, e.getValue().at());
            if (x <= e.getValue().reach() && x < d && Math.abs(e.getValue().at().y - at.y) <= STOREY) {
                d = x;
                best = e.getKey();
            }
        }
        return best;
    }

    /** The station he used last: by its block it is his from whichever side he stands. */
    private String usedAt;

    private void useStation(String s) {
        heard.role("stations", s);
        usedAt = s;
        switch (s) {
            case "sleep" -> ask(Questions.station(journey, this, Journey.Task.SLEEP));
            case "trader" -> ask(Questions.goods(journey, this));
            case "pack" -> ask(Questions.pack(journey, this));
            case "road" -> {
                if (journey.night().free().isEmpty()) told(journey.dawn());         // everyone has had their night: nothing left to ask
                else ask(Questions.dawn(journey, this));
            }
            default -> {
                for (Journey.Task t : Journey.Task.values()) if (t.word.equals(s)) ask(Questions.station(journey, this, t));
            }
        }
    }

    // ---- the end

    /** Who walked with the player, by name, in the band's order. */
    List<String> walked() {
        List<String> out = new ArrayList<>();
        for (BattleUnit u : band.members) {
            Heroes.Person p = u.player ? null : look.heroes.pick(u.unit.name, seed);
            if (p != null) out.add(p.name());
        }
        return out;
    }

    /** A page with the four on it is laid and comes in. still: it is open yet. */
    private void opens(UICommandBuilder cmd, PageView.Four page, java.util.function.BooleanSupplier still) {
        PageView.four(cmd, kit, look, page);
        long now = System.currentTimeMillis();
        if (!calm()) PageView.fourth(cmd, kit, page, -1, 0);
        hud.send(cmd);
        if (!calm()) runners.add(PageCue.opens(kit, page, now, hud::send, still));
    }

    // ---- the first page: who walks it

    /** The first page is still to come: the journey has just begun, and it waits until the band is together (the meeting at the gate). */
    private boolean unread;
    /** Since when it is open, and where he stood then; since when nothing has been in its way. 0: not. */
    private long bandSince, bandFree;
    private Vector3d bandAt;
    /** So long it stays at most, so long it cannot be walked out of, and how far he walks to have it gone; how long all must be quiet before it comes, ms. */
    private static final long BAND_ON = 14_000, BAND_READ = 4200, BAND_QUIET = 700;
    private static final double BAND_OFF = 5;

    /** Whether the first page is open: the road's own screen is put away for it, and nobody begins to speak. */
    private boolean firstPage() {
        return bandSince > 0;
    }

    private void first(Vector3d at, long now) {
        if (firstPage()) {
            long on = now - bandSince;
            if (state != State.WALK || out || crossing || on > BAND_ON || on > BAND_READ && flat(at, bandAt) > BAND_OFF) firstOff();
            return;
        }
        if (!unread) return;
        if (journey.where().passed() > 0 || journey.step() != Journey.Step.WALK) {         // the road has begun without it
            unread = false;
            return;
        }
        if (state != State.WALK || out || crossing || map.up() || telling() || tablet() || now < arrivedAt || ear.goal(this) != null || ear.speaks(this)) {
            bandFree = 0;
            return;
        }
        if (bandFree == 0) bandFree = now;
        if (now - bandFree < BAND_QUIET) return;
        unread = false;
        if (!hud.pages || !kit.has("Crest_YourBand")) return;
        bandSince = now;
        bandAt = new Vector3d(at);
        List<PageView.Walker> four = new ArrayList<>();
        for (BattleUnit u : band.members) {
            dev.fragment.rpg.stage.Story.Hero h = u.player ? null : dev.fragment.rpg.stage.Story.defaults().hero(u.shown());
            four.add(PageView.starts(PageView.seat(look, kit, u), u.unit, u.player ? PageView.YOURS : h == null ? null : h.line()));
        }
        way.bare();
        way.send(now);
        long mine = bandSince;
        opens(new UICommandBuilder(), PageView.begins(four, band.members.get(band.mine).unit.def.name, dev.fragment.rpg.rules.RoadBook.defaults().lands.size(), journey.where().stops(), journey.lossesLeft()), () -> bandSince == mine);
        log("the first page: %s", four.stream().map(w -> w.seat().name() + " (" + w.seat().kind() + ")").toList());
    }

    private void firstOff() {
        bandSince = 0;
        bandAt = null;
        UICommandBuilder cmd = new UICommandBuilder();
        PageView.unfour(cmd);
        hud.send(cmd);
    }

    private void over() {
        if (readFirst(this::over)) return;
        Journey.End e = journey.end();
        ended = true;
        String gives = e.won() ? Homes.brings(id, walked()) : "";                       // (asked before it is written down: after that it is on the shelf)
        Homes.over(player, world.getEntityStore().getStore(), e.won(), e.stops(), seed, walked());
        for (String l : e.lines()) chat(l);
        log("over: %s, %d stops, %d losses, %.0f minutes by the rules' clock", e.won() ? "won" : "lost", e.stops(), e.losses(), e.minutes());
        boolean[] shown = {false};
        if (e.won()) piece("the journey's end", () -> shown[0] = between.ends(gives, () -> lastPage(e)));
        if (shown[0]) tells();                                  // it is looked at first, then the page comes over it; the run is written down already, whoever leaves in the middle of it
        else lastPage(e);
    }

    /** The page at the end of a journey; from there he goes home by himself. */
    private void lastPage(Journey.End e) {
        if (!e.won() || !out) shut();                           // (won: the band before the last gate goes on standing behind the page)
        if (hud.pages) {
            List<PageView.Walker> four = new ArrayList<>();
            for (int i = 0; i < band.members.size(); i++) four.add(PageView.walker(PageView.seat(look, kit, band.members.get(i)), band.members.get(i).unit, journey.run().cards(i).size()));
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.ribbon(cmd, kit, null, null, null);
            opens(cmd, PageView.ending(new PageView.Ending(e.won(), PageView.line(e), four, PageView.numbers(e), "You go home in a moment")), () -> state != State.DONE);
            says.clear();                       // the page says it
            long home = System.currentTimeMillis() + 15000;
            runners.add(now -> {
                if (now < home) return true;
                stop(world.getEntityStore().getStore(), e.won() ? "The journey is won." : "The journey is over.");
                return false;
            });
            return;
        }
        say(e.won() ? "Victory" : "The road ends here", e.lines().isEmpty() ? null : e.lines().getFirst());
        long at = System.currentTimeMillis() + 7000;
        runners.add(now -> {
            if (now < at) return true;
            stop(world.getEntityStore().getStore(), e.won() ? "The journey is won." : "The journey is over.");
            return false;
        });
    }

    // ================================================================================= every tick

    void tick() {
        ticks.release();
        try {
            looks();
            broken = 0;
        } catch (RuntimeException e) {
            Quiet.once("a journey's tick", e);
            if (state == State.DONE || ++broken < BROKEN) return;
            log("%d ticks have broken one after another at %s: %s", broken, where(), e);
            stop(world.getEntityStore().getStore(), BROKE);
        }
    }

    private void looks() {
        if (state == State.DONE) return;
        if (trouble != null) trouble.run();
        Store<EntityStore> store = world.getEntityStore().getStore();
        Ref<EntityStore> me = player.getReference();
        if (me == null || !me.isValid() || me.getStore() != store) return;
        long now = System.currentTimeMillis();
        double dt = last == 0 ? 0.033 : Math.min(0.15, (now - last) / 1000.0);
        last = now;
        for (int i = runners.size() - 1; i >= 0; i--) {
            boolean more;
            try {
                more = runners.get(i).run(now);
            } catch (RuntimeException e) {
                Quiet.once("a journey's running part", e);
                more = false;
            }
            if (state == State.DONE) return;
            if (!more && i < runners.size()) runners.remove(i);
        }
        if (state == State.FIGHT) return;
        camera.tick(now);
        if (easeAt >= 0 && now >= easeAt) {
            easeAt = -1;
            out = false;
            camera.reset();
        }
        TransformComponent tc = store.getComponent(me, TransformComponent.getComponentType());
        MovementStatesComponent mc = store.getComponent(me, MovementStatesComponent.getComponentType());
        MovementStates m = mc == null ? null : mc.getMovementStates();
        Vector3d at = new Vector3d(tc.getPosition());
        boolean moving = m == null || !m.horizontalIdle;
        // what only adorns the road may break without holding him up: the rest of the tick is his way on
        piece("the band's steps", () -> {
            band.lead(at, m == null || m.onGround);
            band.tick(store, now, dt);
        });
        piece("the folk's steps", () -> folk.tick(store, now, dt, at, state == State.ASK ? subject() : null, (id, from, loud) -> heard.at(store, me, id, from, loud)));
        piece("the evening's light", () -> light(store, dt));
        piece("the camp's lamps", () -> between.tick(now, at));
        piece("the road's sounds", () -> heard.tick(store, me, at, fire(), skyHour(), now));
        standDue(store, now);
        piece("the voices on the road", () -> ear.tick(this, store, now, at, state == State.WALK && !out && !taken() && (waiting == null || site == null || flat(at, site.fightAt()) > 24)));      // voice
        piece("the first page", () -> first(at, now));
        switch (state) {
            case WALK -> {
                if (crossing || out || !led(store, me, at, moving, now, dt) || state != State.WALK || out) break;
                if (learners.here()) {
                    if (learners.night() && seated < 0 && site != null && site.kind().equals("camp")) settle(store, List.of());
                    learners.tick(store, now, dt, at);
                } else if (site != null) {
                    walking(store, now, dt, at, m != null && m.crouching, m != null && m.sprinting, moving, m == null || m.onGround);
                }
            }
            case ASK -> {
                if (asking != null) asking.poll(store);
            }
            default -> { }
        }
        if (state == State.DONE || state == State.FIGHT) return;
        piece("the names in the world", () -> signs(store, state == State.WALK && !out && !crossing ? at : null));
        nobodyAsks(now);
        boolean walks = state == State.WALK && !out;
        mapped(at, now);
        if (!walks || map.up() || firstPage()) way.hide();
        else way.hand(hintA, hintB, hintKey);
        boolean crest = now < crestUntil;                       // (a land's name or a level stands where the strip does)
        way.quiet(crest, now);
        if (crest && saidUntil > now) saidUntil += (long) (dt * 1000);
        if (state != State.ASK && !firstPage() && !crest) tell(now);
        if (walks || state == State.ASK) victory = false;
        slate(!walks && !victory);
        carries(walks && !firstPage(), now);
        way.send(now);
        if (!look.walk("screen") && state != State.ASK) plainly(way.now());
    }

    private long alone;

    /** A step that asks or fights has nobody walking about in it. Should it ever be so (something broke between two steps), he is not left there: it is begun again. */
    private void nobodyAsks(long now) {
        Journey.Step s = journey.step();
        boolean asks = s == Journey.Step.PICK && !learners.free() || s == Journey.Step.EVENT;
        if (state != State.WALK || crossing || !asks && s != Journey.Step.FIGHT && !stall()) {
            alone = 0;
            return;
        }
        if (alone == 0) alone = now;
        if (now - alone < (asks ? 5000 : 25_000)) return;           // (a fight's or a stall's clearing may still have to be dressed)
        alone = 0;
        log("nothing is asked at %s, step %s: it is begun again", where(), s);
        onward();
    }

    private String plain;

    /** Without the walk's own screen the fight's ribbon says what to do, as in 0.7.0. */
    private void plainly(String s) {
        if (java.util.Objects.equals(s, plain)) return;
        plain = s;
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.ribbon(cmd, kit, null, s == null ? null : journey.where().name(), s);
        hud.send(cmd);
    }

    private void walking(Store<EntityStore> store, long now, double dt, Vector3d at, boolean crouched, boolean sprinting, boolean moving, boolean ground) {
        switch (journey.step()) {
            case WALK -> {
                if (!ahead.kind().pack() || ahead.hidden()) return;             // walked up to, or into: the guide knows when
                double off = flat(at, site.fightAt());
                if (waiting == null) {                      // they could not be stood: he is not left to look for them
                    missed = off < THERE ? missed + dt : 0;
                    if (missed > MISSED) meet(ahead.may().contains(Met.SEEN) ? Met.SEEN : ahead.may().getFirst(), -1);
                    return;
                }
                double fx = -Math.sin(site.fightYaw()), fz = -Math.cos(site.fightYaw());
                double past = (at.x - site.fightAt().x) * fx + (at.z - site.fightAt().z) * fz - 3;
                Met how = waiting.tick(store, dt, at, crouched, sprinting, moving, past);
                guide.alarm(!waiting.met.mayStrike() && ahead.may().contains(Met.AMBUSH));
                if (how != null) {
                    meet(how, -1);
                    return;
                }
                if (waiting.met.mayStrike() && waiting.within(at, 3.2) >= 0) hint("Strike first", "Hit it, or press F. Your band acts first.", true);
                else hint(null, null, true);
            }
            case FORK -> atFork(at);
            case PLACE -> inPlace(store, dt, at, crouched, sprinting, ground, now);
            case NIGHT -> atCamp(at);
            default -> { }
        }
    }

    /** Where the camp's fire burns: known once he is on his way to it, and kept while he is at the camp; null on the rest of the road. */
    private Vector3d fire() {
        dev.fragment.rpg.foot.Next.Kind k = guide.next() == null ? null : guide.next().kind();
        if (k == dev.fragment.rpg.foot.Next.Kind.FIRE) burns = site != null && site.kind().equals("camp") ? site.fightAt() : spot(guide.aim());        // (the fire itself, not the mast over it)
        else if (k != null && k != dev.fragment.rpg.foot.Next.Kind.CAMP && k != dev.fragment.rpg.foot.Next.Kind.LEARN) burns = null;
        return burns;
    }

    private Vector3d burns;

    static double flat(Vector3d a, Vector3d b) {
        return Math.hypot(a.x - b.x, a.z - b.z);
    }

    /** The hour the journey holds the player's sky at (a night at camp, the dawn after it); NaN: the land's own. */
    double skyHour() {
        return hourTo < 0 || hour < 0 ? Double.NaN : hour % 24;
    }

    /** The sky as the journey has it: a fight's scene gives it back so. */
    void sky(Store<EntityStore> store) {
        double h = skyHour();
        if (Double.isNaN(h)) Light.restore(store, player);
        else Light.hold(store, player, h);
    }

    /** The sky at camp moves on toward its hour, a little every tick, and is the land's own again on the road. */
    private void light(Store<EntityStore> store, double dt) {
        if (hourTo < 0) return;
        double was = hour;
        hour = hour < hourTo ? Math.min(hourTo, hour + dt * 0.9) : hourTo;
        if (Math.abs(hour - was) > 1e-6 && (int) (hour * 20) != (int) (was * 20)) Light.hold(store, player, hour % 24);
        if (hour >= 30) {                   // dawn has come up: the day's own light from here
            hourTo = -1;
            Light.clear(player);
        }
    }

    // ================================================================================= hands

    /** F, or key 1 on the road: what is near is used. */
    void use() {
        if (firstPage()) {
            key(0);
            return;
        }
        if (state != State.WALK || out || !pressed()) return;
        if (hintA == null && ear.use(this)) return;     // voice
        Vector3d at = band.members.get(band.mine).pos;
        if (learners.here()) {
            learners.use(at);
            return;
        }
        if (site == null) return;
        switch (journey.step()) {
            case WALK -> {
                int foe = waiting == null ? -1 : waiting.within(at, 3.4);
                if (foe >= 0) struck(waiting.foes.get(foe).ref);
            }
            case PLACE -> {
                Journey.Place p = journey.place();
                if (p.choosesWay() && site.things().containsKey("short")) {
                    for (String way : new String[]{"short", "long"}) {
                        if (flat(at, site.things().get(way).at()) > Math.max(1.6, site.things().get(way).reach())) continue;
                        log("takes the %s way up", way);
                        told(journey.wayUp(way.equals("long")));
                        return;
                    }
                }
                Journey.Thing t = thing(p, at);
                if (t != null && game != null && !game.may(t)) return;
                if (t != null) touch(t);
                else {
                    int foe = p.mayStrike() && waiting != null ? waiting.within(at, 3.0) : -1;
                    if (foe >= 0) struck(waiting.foes.get(foe).ref);
                }
            }
            case NIGHT -> {
                int friend = friend(at);
                String s = friend < 0 ? station(at) : null;
                if (friend >= 0) ear.asked(this, friend);                // voice: the one time somebody speaks
                else if (s != null) useStation(s);
            }
            default -> { }
        }
    }

    private void touch(Journey.Thing t) {
        if (!t.may()) {
            log("refused %s: %s", t.id(), t.why());
            heard.role("no");
            say(t.name(), t.why());
            return;
        }
        log("touches %s", t.id());
        told(journey.touch(t.id(), band.mine));
    }

    private long pressedAt;

    /** One press is one use: F on a block of ours comes twice, as the game's own use of the block and as our key. */
    private boolean pressed() {
        long now = System.currentTimeMillis();
        if (now - pressedAt < 350) return false;
        pressedAt = now;
        return true;
    }

    /** Whether a block is one of this site's to use. */
    boolean owns(Vector3i b) {
        return spot(b) != null;
    }

    /** The thing or station nearest a block, no farther than a corner of the same room. */
    private Spot beside(Vector3i b) {
        if (site == null) return null;
        Spot best = null;
        double most = 3.6;
        for (var all : List.of(site.things().values(), site.stations().values())) for (Spot s : all) {
            double d = s.at().distance(b.x + 0.5, b.y, b.z + 0.5);
            if (d >= most) continue;
            most = d;
            best = s;
        }
        return best;
    }

    private Spot spot(Vector3i b) {
        if (site == null) return null;
        for (Spot s : site.things().values()) if (b.equals(s.block())) return s;
        for (Spot s : site.stations().values()) if (b.equals(s.block())) return s;
        return null;
    }

    /** F on a block: on one of the site's as walking up to it and using it, whichever side he stands on; on a furnace, a bed or a chest that only stands there as on the nearest of the site's, if one is near. */
    void used(Vector3i b) {
        Spot s = spot(b);
        if (s == null) s = beside(b);
        if (learners.here()) {                          // whatever stands there: F is for whoever waits for him
            if (state == State.WALK && !out && pressed()) learners.use(band.members.get(band.mine).pos);
            return;
        }
        if (s == null || state != State.WALK || out || !pressed()) return;
        if (journey.step() == Journey.Step.NIGHT && site.stations().containsKey(s.id())) useStation(s.id());
        else if (journey.step() == Journey.Step.PLACE) {
            for (Journey.Thing t : journey.place().things()) if (t.id().equals(s.id()) && !t.open()) touch(t);
        }
    }

    private int fumbles;

    /** A key, a click or a blow of his does something. What breaks at it is passed over; when nothing else has come of five of them he is brought home, not left before a question that takes no answer. */
    void hands(Runnable what) {
        if (state == State.DONE) return;
        try {
            what.run();
            fumbles = 0;
        } catch (RuntimeException e) {
            Quiet.once("a key or a click on a journey", e);
            if (state == State.DONE || ++fumbles < 5) return;
            log("%d keys have broken one after another at %s: %s", fumbles, where(), e);
            stop(world.getEntityStore().getStore(), BROKE);
        }
    }

    void key(int cell) {
        if (firstPage()) {                                  // any key has read it
            if (System.currentTimeMillis() - bandSince > 900) firstOff();
        } else if (state == State.ASK && asking != null) asking.key(cell);
        else if (state == State.TELL) seen();
        else if (cell == 0) use();
        else if (cell == 1) map();
    }

    /** Whether the cursor is the journey's now, so that a click is not the game's. */
    boolean cursor() {
        return out;
    }

    void click(boolean left, float[] point) {
        if (state == State.ASK && asking != null) asking.click(left, point);
        else if (state == State.TELL && left) seen();
    }

    /** What is told, or shown on a hero, has been seen. */
    private void seen() {
        if (!grows.seen() && !between.seen()) tablet.read();
    }

    /** The heroes' levels and what their spells become, seen on them (Grows). */
    private final Grows grows = new Grows(this);
    /** Gates, a camp's lamps and fire, the journey's end. */
    final Between between = new Between(this);

    /** Whether the lens is somewhere else than in his eyes, on the road. */
    boolean away() {
        return out && state != State.FIGHT && state != State.DONE;
    }

    /** A page is closed on which spells of theirs have become others: the camera is on that hero while it is shown, and then the journey goes on. False: nothing to show. */
    private boolean shows(int seat, List<String> forms) {
        if (forms.isEmpty()) return false;
        boolean[] shown = {false};
        piece("what a spell has become", () -> shown[0] = grows.forms(seat, forms, this::onward));
        if (!shown[0]) return false;
        asking = null;
        slideBar(false);
        tells();
        return true;
    }

    /** Something is shown to him now: a click ends it, and nothing of the way is on the screen. */
    private void tells() {
        state = State.TELL;
        ribbonOff();
        hint(null, null, true);
        way.hide();
    }

    /** It has been shown, or clicked away. */
    void shownOver(Runnable then) {
        if (state != State.TELL) return;
        state = State.WALK;
        carefully("what comes after it was shown", then);
    }

    /** The camera on one of the band alone, with room over their head for what they show; where its eye is, or null if no picture can be had. */
    Vector3d looksAt(int seat) {
        Vector3d me = band.members.get(band.mine).pos, on = seat == band.mine ? me : band.goes(seat);
        double yaw = seat == band.mine ? headYaw(world.getEntityStore().getStore(), player.getReference()) : band.yaw(seat);
        Shot.Box room = Shot.Box.body(on, 0.95, 3.5);
        List<Shot.Box> near = new ArrayList<>();
        for (int i = 0; i < band.members.size(); i++) if (i != seat && i != band.mine && band.members.get(i).live()) near.add(Shot.Box.body(band.goes(i), 0.45, 1.9));
        return pictureOf(new Shot.Scene(name(seat), room, room.wider(0.3), List.of(), List.copyOf(near), seat == band.mine ? null : Shot.Box.body(me, 0.45, 1.9), yaw, new double[]{me.x, me.y + 1.6, me.z}, false));
    }

    /** The whole band in one picture, with what stands up behind them. */
    Vector3d looksAtAll() {
        Vector3d me = band.members.get(band.mine).pos, mid = middle();
        double yaw = headYaw(world.getEntityStore().getStore(), player.getReference());
        Shot.Box room = Shot.Box.body(mid, 2.6, 3.9);
        for (BattleUnit u : band.members) if (u.live() && flat(u.pos, mid) < 5) room = room.with(Shot.Box.body(u.pos, 0.5, 1.9));
        return pictureOf(new Shot.Scene("the band at the end", room, room.wider(0.5), List.of(), List.of(), null, yaw, new double[]{me.x, me.y + 1.6, me.z}, false));
    }

    /** All of them stand side by side before an eye and look into it, each on the side it stood on (Row). */
    void abreast(Vector3d eye) {
        Store<EntityStore> store = world.getEntityStore().getStore();
        Ref<EntityStore> me = player.getReference();
        if (me == null || !me.isValid()) return;
        Vector3d mid = middle();
        List<Integer> who = new ArrayList<>();
        List<double[]> at = new ArrayList<>();
        for (int i = 0; i < band.members.size(); i++) {
            BattleUnit u = band.members.get(i);
            if (!u.live()) continue;
            Vector3d p = flat(u.pos, mid) < 8 ? u.pos : mid;                    // who is still far off comes into the row too
            who.add(i);
            at.add(new double[]{p.x, p.z});
        }
        List<double[]> to = Row.before(eye.x, eye.z, at, (x, z) -> !Double.isNaN(Feet.floor(world, x, mid.y, z, 1.6, 2.2)));
        if (to == at) return;
        for (int k = 0; k < who.size(); k++) {
            int seat = who.get(k);
            double x = to.get(k)[0], z = to.get(k)[1];
            Vector3d p = new Vector3d(x, Feet.floor(world, x, mid.y, z, 1.6, 2.2), z);
            float yaw = Realm.yaw(eye.x - x, eye.z - z);
            if (seat != band.mine) band.wait(store, seat, new Spot("row" + k, p, yaw, 1, null), null);
            else {
                Battle.placeFacing(store, me, p, yaw);
                band.members.get(seat).pos.set(p);
            }
        }
    }

    /** For a trial: who of the band stands in another of them, or has something of a fight's picture right beside them; null when each has a place of their own. */
    String crowd() {
        for (int i = 0; i < band.members.size(); i++) {
            Vector3d p = band.members.get(i).pos;
            for (int j = 0; j < i; j++) if (flat(p, band.members.get(j).pos) < 0.8) return String.format(java.util.Locale.ROOT, "%s stands %.2f from %s", name(i), flat(p, band.members.get(j).pos), name(j));
            for (Runner r : runners) if (r instanceof PieceCue c && c.keep && c.there() && flat(p, c.at) < 1.0) return name(i) + " stands in what a won fight has left there";
        }
        return null;
    }

    /** The middle of the band as it stands now. */
    Vector3d middle() {
        Vector3d mid = new Vector3d();
        int n = 0;
        for (BattleUnit u : band.members) if (u.live() && flat(u.pos, band.members.get(band.mine).pos) < 8) {
            mid.add(u.pos);
            n++;
        }
        return n == 0 ? new Vector3d(band.members.get(band.mine).pos) : mid.mul(1.0 / n);
    }

    /** What a won journey brings home, said once: "Barnaby's temper" stands there in a jar, and nobody would know. */
    void broughtBack(String who) {
        dev.fragment.rpg.stage.Story.Hero h = dev.fragment.rpg.stage.Story.defaults().hero(who);
        chat(h == null || h.lost() == null ? "Something that was lost goes home with you." : "What " + who + " had lost was at the far end: " + h.lost() + ". It goes home with you.");
    }

    /** All of them lift what they carry. */
    void cheers() {
        Store<EntityStore> store = world.getEntityStore().getStore();
        for (int i = 0; i < band.members.size(); i++) if (i != band.mine) band.rejoices(store, i, 4200);
        Look.Clip joy = band.clip(band.mine, "victory");
        Ref<EntityStore> me = player.getReference();
        if (joy != null && me != null && me.isValid()) ClipCue.play(store, me, joy);
    }

    /** The camera goes to the best picture of something, by a cut, with its last half step glided; where its eye is, or null if none can be had. */
    private Vector3d pictureOf(Shot.Scene s) {
        Shot.View v;
        try {
            v = Shot.best(new Cells(world).seen(), s, Shot.Frame.open(look.fov()));
        } catch (RuntimeException e) {
            Quiet.once("a picture of " + s.what(), e);
            return null;
        }
        out = true;
        easeAt = -1;
        pictured = null;
        int n = ++pictures;
        boolean still = plugin.calm(id);
        camera.cut(still ? v.eye() : v.from(), still ? v.at() : new Vector3d(v.at()).sub(v.eye()).add(v.from()), (float) look.fov());
        if (!still) Compat.after(world, () -> {
            if (out && n == pictures && state != State.FIGHT && state != State.DONE) camera.shot(v.eye(), v.at(), 0.12f);
        }, 100);
        return v.eye();
    }

    // ================================================================================= the questions' host

    @Override
    public String name(int seat) {
        return band.members.get(seat).shown();
    }

    /** What was found, or how a die went, is read to its end before a question or the run's end takes the screen. True: it is done then, not now. */
    private boolean readFirst(Runnable then) {
        if (System.currentTimeMillis() >= read()) return false;
        state = State.TELL;
        runners.add(now -> {
            if (now < read()) return true;
            if (state == State.TELL) {
                state = State.WALK;
                carefully("what is asked after it was read", then);
            }
            return false;
        });
        return true;
    }

    /** The bar asks: his camera goes out to see what it is about, his keys and clicks are the bar's. */
    @Override
    public void ask(Asks q) {
        if (state != State.ASK && readFirst(() -> ask(q))) return;
        Store<EntityStore> store = world.getEntityStore().getStore();
        boolean fresh = state != State.ASK;
        hint(null, null, true);
        way.hide();
        way.bare();
        way.send(System.currentTimeMillis());
        map.close(System.currentTimeMillis());
        slate(true);
        state = State.ASK;
        asking = new Asking(this, q);
        if (fresh || learners.open() >= 0) {           // (one hero's page after another's: another picture)
            if (!picture(store, q)) {
                boolean was = out;
                cameraOut(store, player.getReference());
                easeAt = -1;
                frame(store, was);
            }
        }
        if (fresh) slideBar(true);
        asking.show();
        StringBuilder b = new StringBuilder();
        for (Road.Choice c : q.choices()) b.append(b.isEmpty() ? "" : " | ").append(c.name()).append(c.open() ? "" : " (closed)");
        log("asks \"%s\", \"%s\": %s", q.where(), q.ask(), b);
    }

    @Override
    public void close() {
        log("not now");
        onward();
    }

    /** What a call did is told, the die first; if the bar had asked, the camera stays for it, then the journey goes on. */
    @Override
    public void told(Journey.Told t) {
        hears();
        long ms = note(t);
        if (state != State.ASK || ms == 0) {
            onward();
            return;
        }
        save();
        state = State.TELL;
        asking = null;
        slideBar(false);
        ribbonOff();
        boolean shows = System.currentTimeMillis() < tablet.until();         // a click or a number says it is read
        long at = System.currentTimeMillis() + Math.min(shows ? Tablet.ROLL + Tablet.MOST : 5200, ms);
        runners.add(now -> {
            if (shows ? now < tablet.until() : now < at) return true;
            if (state == State.TELL) {
                state = State.WALK;
                onward();
            }
            return false;
        });
    }

    /** The last answer that whoever stands there has heard. */
    private Journey.Answered heardAnswer;

    /** Whoever it was about hears what was done: the answer of an event, something bought of the trader. */
    private void hears() {
        if (atFire && journey.step() != Journey.Step.NIGHT) folk.does("Tally", "thumps", null, 0);        // dawn: his stick on the ground, up with all of them
        Journey.Answered a = journey.answered();
        if (a != null && a != heardAnswer) {
            heardAnswer = a;
            folk.ends("event " + a.event(), a.answer(), a.degree());
        } else if (state == State.ASK && (journey.step() == Journey.Step.PLACE || journey.step() == Journey.Step.NIGHT)) folk.does(null, "gives", subject(), 4.5);
    }

    /** The question's words go from the ribbon. */
    private void ribbonOff() {
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.ribbon(cmd, kit, null, null, null);
        hud.send(cmd);
    }

    /** The bar goes, and the camera comes back into his eyes, if they were out. */
    void shut() {
        if (state == State.ASK || state == State.TELL) {
            if (asking != null) slideBar(false);
            asking = null;
            state = State.WALK;
            ribbonOff();
        }
        cameraIn();
    }

    // ================================================================================= the camera

    private Vector3d eyes(Store<EntityStore> store, Ref<EntityStore> me) {
        return new Vector3d(store.getComponent(me, TransformComponent.getComponentType()).getPosition()).add(0, 1.6, 0);
    }

    static double headYaw(Store<EntityStore> store, Ref<EntityStore> me) {
        HeadRotation h = store.getComponent(me, HeadRotation.getComponentType());
        return h != null ? h.getRotation().yaw() : store.getComponent(me, TransformComponent.getComponentType()).getRotation().yaw();
    }

    private void cameraOut(Store<EntityStore> store, Ref<EntityStore> me) {
        easeAt = -1;
        if (out) return;
        out = true;
        camera.lens((float) EYES_LENS);
        camera.launch(eyes(store, me), headYaw(store, me));
        camera.lens((float) look.fov(), 850);
    }

    /** The eye of the picture he sees, and the middle of what it is of. */
    private Vector3d pictured, picturedOf;
    /** Whether it was made for a page of large cards, and how many there were. */
    private boolean picturedCards;
    private int pictures;

    /**
     * The picture of a question: what it is about large and whole beside the tablet, nothing before it (Motif, Shot). It is cut to, with its lens, and
     * only its last half step is glided: a glide out of his eyes, or back into them, shows him the inside of his own head. False: the way it was before
     * (look.json "walk" "shot").
     */
    private boolean picture(Store<EntityStore> store, Asks q) {
        if (!look.walk("shot")) return false;
        Shot.View v;
        boolean cards;
        try {
            Vector3d me = band.members.get(band.mine).pos;
            double yaw = headYaw(store, player.getReference());
            cards = PageView.large(Roadside.page(look, q));
            List<Motif.Who> others = new ArrayList<>();
            for (int i = 0; i < band.members.size(); i++) if (i != band.mine && band.members.get(i).live()) others.add(Motif.Who.hero(name(i), band.members.get(i).pos, band.goes(i)));
            int whose = learners.open();
            Shot.Scene s = whose == band.mine ? Motif.one(name(whose), me, yaw, false, null, new double[]{me.x, me.y + 1.6, me.z}, others)
                    : whose >= 0 && band.members.get(whose).live() ? Motif.one(name(whose), band.goes(whose), band.yaw(whose), band.sits(whose), me, new double[]{me.x, me.y + 1.6, me.z},
                    others.stream().filter(w -> !w.who().equals(name(whose))).toList())
                    : cards || journey.step() == Journey.Step.PICK ? Motif.band(me, yaw, others) : Motif.of(new Cells(world).seen(), site, journey.step() == Journey.Step.NIGHT ? usedAt : null, me, yaw, folk.there(siteAt), others);
            Vector3d of = new Vector3d(s.main().mid());
            if (out && pictured != null && camera.eye() != null && camera.eye().distance(pictured) < 0.01 && picturedOf.distance(of) < 1 && picturedCards == cards) return true;          // one question after another about the same
            picturedOf = of;
            picturedCards = cards;
            long t = System.nanoTime();
            v = Shot.best(new Cells(world).seen(), s, cards && whose >= 0 ? Shot.Frame.aside(look.fov(), cardsEnd()) : cards ? Shot.Frame.open(look.fov()) : Shot.Frame.beside(look.fov(), kit.places.screen("RpgStnPaper")[0]));
            log("a picture of %s from %s, %d of %d with it, in %d ms%s", s.what(), Shot.words(s, v), v.seen(), s.also().size(), (System.nanoTime() - t) / 1_000_000, v.good() ? "" : "; no good place: " + String.join(", ", v.wrong()));
        } catch (RuntimeException e) {
            Quiet.once("the picture of a question", e);
            return false;
        }
        out = true;
        easeAt = -1;
        pictured = v.eye();
        int n = ++pictures;
        boolean still = cards || plugin.calm(id);
        camera.cut(still ? v.eye() : v.from(), still ? v.at() : new Vector3d(v.at()).sub(v.eye()).add(v.from()), (float) look.fov());
        if (!still) Compat.after(world, () -> {
            if (out && n == pictures && state != State.FIGHT && state != State.DONE) camera.shot(v.eye(), v.at(), 0.12f);
        }, 100);
        return true;
    }

    /** The right edge of three large cards on the interface's screen. */
    private double cardsEnd() {
        int[] c = kit.places.screen("RpgC2");
        return c[0] + c[2];
    }

    /** The shot of a question: over the player's shoulder at what it is about (a station, a speaker, the band), clear of what stands between. */
    private void frame(Store<EntityStore> store, boolean was) {
        Vector3d me = band.members.get(band.mine).pos, on = subject();
        double yaw = headYaw(store, player.getReference()), dx = on.x - me.x, dz = on.z - me.z, d = Math.hypot(dx, dz);
        if (d < 0.5) {
            dx = -Math.sin(yaw);
            dz = -Math.cos(yaw);
            d = 1;
        }
        dx /= d;
        dz /= d;
        Vector3d at = new Vector3d(on.x, on.y + 1.0, on.z);
        Vector3d eye = new Vector3d(on.x - dx * 7.5 - dz * 3.2, on.y + 3.4, on.z - dz * 7.5 + dx * 3.2);
        eye = new Vector3d(at).lerp(eye, Math.max(0.35, Feet.free(world, at, eye)));
        Vector3d e = eye;
        if (was) camera.shot(e, at, 0.1f);
        else Compat.after(world, () -> {
            if (out && state != State.FIGHT && state != State.DONE) camera.shot(e, at, 0.1f);       // (gone home in between, he has his own eyes back)
        }, 100);
    }

    private Vector3d subject() {
        Vector3d me = band.members.get(band.mine).pos;
        if (learners.open() >= 0) return new Vector3d(band.members.get(learners.open()).pos);
        if (site != null) {
            if (journey.step() == Journey.Step.NIGHT) {
                String s = station(me);
                if (s != null) return site.stations().get(s).at();
            }
            if ((journey.step() == Journey.Step.EVENT || journey.step() == Journey.Step.PLACE) && !site.things().isEmpty()) return site.things().values().iterator().next().at();
        }
        Vector3d mid = new Vector3d();                      // the picks: the band itself
        for (BattleUnit u : band.members) mid.add(u.pos);
        return mid.mul(1.0 / band.members.size());
    }

    /** The camera goes back into his eyes and is the game's own again. */
    private void cameraIn() {
        if (!out || easeAt >= 0) return;
        if (look.walk("shot")) {                            // a cut, as the way out is one (picture)
            out = false;
            camera.reset();
            return;
        }
        Store<EntityStore> store = world.getEntityStore().getStore();
        Ref<EntityStore> me = player.getReference();
        if (me == null || !me.isValid()) return;
        Vector3d e = eyes(store, me);
        double yaw = headYaw(store, me);
        e.add(-Math.sin(yaw) * 0.5, 0, -Math.cos(yaw) * 0.5);
        camera.shot(e, new Vector3d(e).add(-Math.sin(yaw), 0, -Math.cos(yaw)), 0.16f);
        camera.lens((float) EYES_LENS, 620);
        easeAt = System.currentTimeMillis() + 700;
    }

    // ================================================================================= the screen

    private String hintA, hintB;
    private boolean hintKey = true;

    private record Say(String text, long ms) { }

    private final Deque<Say> says = new ArrayDeque<>();
    private long saidUntil;

    /** What F does where he stands (key), or why it does nothing there; null for nothing near. */
    void hint(String name, String does, boolean key) {
        hintA = name;
        hintB = does;
        hintKey = key;
    }

    /** Something has happened: it is told for a moment, in its own place under what to do. */
    void say(String a, String b) {
        String s = a == null ? b : b == null ? a : a + ": " + b;
        if (s != null && !s.isBlank()) says.add(new Say(s, 1400 + 48L * s.length()));
    }

    /** What led into the fight that begins now ("You strike first. ..."), or empty. */
    private String opening = "";

    /** What has happened, one thing after another, then nothing. */
    private void tell(long now) {
        if (now < saidUntil) return;
        Say s = says.poll();
        if (s != null) saidUntil = now + s.ms();
        way.told(s != null ? s.text() : null);
    }

    /** What is counted in the place he is in, on its own small tag; the band as heads (whole plates at a camp); what they carry. */
    private void carries(boolean walks, long now) {
        way.status(!walks || map.up() || journey.step() != Journey.Step.PLACE ? null : game != null ? game.status(journey.place()) : Questions.status(journey));
        if (!walks || band.members.isEmpty()) {
            way.band(List.of(), false, now);
            way.purse(null, now);
            return;
        }
        boolean night = journey.step() == Journey.Step.NIGHT;
        List<PageView.Evening> eves = night ? PageView.evenings(kit, look, journey.night(), band.members.size(), this::name) : null;
        List<WayHud.Member> four = new ArrayList<>();
        for (int i = 0; i < band.members.size(); i++) {
            BattleUnit u = band.members.get(i);
            BattleHud.Face f = Faces.of(look, kit, u);
            String piece = f == null || f.piece() == null ? "Face_Mage" : BattleHud.small(kit, f.piece());
            four.add(new WayHud.Member(Kit.path(piece), u.unit.def.name, u.shown(), u.unit.hp, u.unit.maxHp, eves == null || eves.get(i) == null ? null : eves.get(i).text()));
        }
        way.band(four, night, now);
        Journey.Purse p = journey.purse();
        way.purse(new int[]{p.gold(), p.food(), p.potions()}, now);
    }

    /** Whether the fight's own slate shows the band (a page, a fight, a scene of the camera's), or the road's paper does (he walks). */
    private boolean slated = true;

    private void slate(boolean on) {
        if (on == slated || state == State.FIGHT) return;
        slated = on;
        UICommandBuilder cmd = new UICommandBuilder();
        if (on) drawBand(cmd);
        else noBand(cmd);
        hud.send(cmd);
    }

    /** A fight is won and its picture still stands: nobody's plate comes into it until he walks or is asked something. */
    private boolean victory;

    private void noBand(UICommandBuilder cmd) {
        for (int i = 0; i < BattleHud.PARTY_ROWS; i++) BattleHud.partyRow(cmd, kit, i, band.members.size(), false, false, null, null, null, false, look.pics());
    }

    /** What has come of a step nobody was asked for (dusk, a level): whole in the chat, one line after another on the screen. The tablet keeps what it shows. */
    void tells(Journey.Told t) {
        chart.told(journey, t);
        if (t.lines().isEmpty() && t.changes().isEmpty()) return;
        String all = named(String.join(" ", t.lines()));
        if (!all.isBlank()) {
            chat(all);
            for (String s : Telling.sentences(all)) say(s, null);
        }
        if (!t.changes().isEmpty()) log("changes: %s", t.changes().stream().map(c -> c.what() + (c.seat() < 0 ? "" : " " + c.seat()) + " " + c.from() + ">" + c.to()).toList());
        bind();
        long up = level(t);
        if (up >= 0) runners.add(now -> {
            if (now < up) return true;
            heard.role("level");
            return false;
        });
    }

    // ---- the great moments of the road (Moment)

    /** The moment that shows: a newer one takes its place. */
    private long moment;

    /** He has asked for less motion (/rpg motion). */
    boolean calm() {
        return plugin.calm(id);
    }

    /** Until when the crest that shows is on the screen: the next one waits for it. */
    private long crestUntil;

    /** The crest a fight has ended with goes on over the road, while he walks on. */
    private void crest(Moment.Show s, long from) {
        long mine = ++moment;
        crestUntil = from + Moment.LONG;
        runners.add(Moment.play(kit, s, from, Moment.LONG, calm(), hud::send, () -> moment == mine && state != State.FIGHT));
    }

    private void moment(Moment.Show s, long wait, long ms) {
        if (s == null) return;
        long mine = ++moment;
        crestUntil = System.currentTimeMillis() + wait + ms;
        runners.add(Moment.play(kit, s, System.currentTimeMillis() + wait, ms, calm(), hud::send, () -> moment == mine && state != State.FIGHT));
    }

    /**
     * The band has reached a level: its crest, over whatever the tablet says of it, and as it lands the light runs up everybody (Grows). A victory's crest is seen to its end
     * first. When it begins, or -1 for no level.
     */
    private long level(Journey.Told t) {
        for (Journey.Change c : t.changes()) {
            if (c.what() != Journey.What.LEVEL || c.to() <= c.from()) continue;
            long now = System.currentTimeMillis(), wait = Math.max(120, crestUntil - now);
            Moment.Show s = Moment.level(kit, c.to());
            if (s != null) later(wait, moment, s);
            piece("a level gained", () -> grows.level(now + wait + Moment.LANDS));
            return now + wait;
        }
        return -1;
    }

    private static boolean levels(Journey.Told t) {
        return t.changes().stream().anyMatch(c -> c.what() == Journey.What.LEVEL && c.to() > c.from());
    }

    /** A crest that waits until the one before it has gone: until then that one is the newest there is. */
    private void later(long wait, long before, Moment.Show s) {
        long when = System.currentTimeMillis() + wait;
        runners.add(now -> {
            if (now < when && state != State.FIGHT) return true;
            if (moment == before && state != State.FIGHT) moment(s, 0, Moment.LEVEL);
            return false;
        });
    }

    /** The land's own crest, as the band stands at its gate and the first look goes down the road (Realm shows the game's title where the kit has no crest). */
    private void arrived() {
        moment(Moment.of(kit, realm.def.name(), realm.def.line()), ARRIVES, Moment.LAND);
    }

    /** So long he looks down the road before the land's name comes, ms; when that is gone again. */
    static final int ARRIVES = 900;
    private long arrivedAt;

    /** Something stands on the tablet to be read; something is being told under what to do. */
    boolean tablet() {
        return System.currentTimeMillis() < tablet.until();
    }

    /** A great moment's crest hangs over the world: his own page does not open under it. */
    boolean crested() {
        return System.currentTimeMillis() < crestUntil;
    }

    boolean telling() {
        return !says.isEmpty() || System.currentTimeMillis() < saidUntil;
    }

    private void chat(String s) {
        player.sendMessage(Message.raw(s).color("#ffcf7a"));
        log("says: %s", s);
    }

    /** Something found while he walks: the thing itself hops up beside its number (WayHud), and he walks on. */
    private long finds(Telling big) {
        List<Telling.Chip> won = big.chips().stream().filter(c -> c.seat() < 0 && c.gain() && !c.each() && !c.what().equals("dice")).toList();
        Telling.Chip first = won.getFirst();
        List<String> rest = new ArrayList<>();
        for (Telling.Chip c : won.subList(1, won.size())) rest.add(said(c));
        String line = !rest.isEmpty() ? String.join(", ", rest) : big.word() != null ? big.word() : big.lines().isEmpty() ? "" : big.lines().getFirst();
        foundUntil = System.currentTimeMillis() + way.found(first.what(), said(first), line, System.currentTimeMillis());
        return foundUntil - System.currentTimeMillis();
    }

    /** "+8 gold", "+1 potion", "Level 3". */
    private static String said(Telling.Chip c) {
        String t = c.text();
        return switch (c.what()) {
            case "gold", "food" -> t + " " + c.what();
            case "potions" -> t + (c.by() == 1 ? " potion" : " potions");
            case "redraws" -> t + (c.by() == 1 ? " torn page" : " torn pages");
            default -> t;
        };
    }

    /** Until when what was found on the way is read: a question or the run's end waits for it. */
    private long foundUntil;

    private long read() {
        return Math.max(tablet.until(), foundUntil);
    }

    /** Shows what a call did: the die first, then its lines; the band's plates as they are now. How long that takes, ms. */
    private long note(Journey.Told t) {
        chart.told(journey, t);
        long ms = 0;
        Telling big = hud.pages ? Telling.of(t, this::name, this::named) : null;
        heard.told(t, big != null && big.big() ? Tablet.ROLL : 0, runners, levels(t) ? Math.max(System.currentTimeMillis(), crestUntil) : System.currentTimeMillis());
        if (big != null && big.big()) {         // the die in sight, and what the band won, on the tablet (look.json kit.pages)
            if (t.die() != null) log("die: %s", t.die());
            if (!t.lines().isEmpty()) chat(named(String.join(" ", t.lines())));
            if (!t.changes().isEmpty()) log("changes: %s", t.changes().stream().map(c -> c.what() + (c.seat() < 0 ? "" : " " + c.seat()) + " " + c.from() + ">" + c.to()).toList());
            bind();
            level(t);
            if (state == State.WALK && !out && big.faces().isEmpty()) return finds(big);
            return tablet.show(big, i -> i < band.members.size() ? PageView.seat(look, kit, band.members.get(i)) : null);
        }
        if (t.die() != null) {
            Journey.Die d = t.die();
            String faces = String.join(" and ", d.faces().stream().map(String::valueOf).toList());
            int total = d.kept() + d.bonus() + d.help();
            String b = d.needs() > 0 ? (total == d.kept() ? "" : "makes " + total + ", ") + "needs " + d.needs() + ": " + d.degree() : d.degree();
            say(name(d.seat()) + " rolls " + faces, b);
            log("die: %s", d);
        }
        if (!t.lines().isEmpty()) chat(named(String.join(" ", t.lines())));       // the rules cut their lines for the screen; the chat has them whole
        String all = t.lines().isEmpty() ? "" : named(String.join(" ", t.lines()));
        if (journey.step() == Journey.Step.FIGHT) opening = all;                  // it opens the fight, on the fight's own ribbon
        else for (String told : Telling.sentences(all)) say(told, null);
        for (Say s : says) ms += s.ms();
        if (!t.changes().isEmpty()) log("changes: %s", t.changes().stream().map(c -> c.what() + (c.seat() < 0 ? "" : " " + c.seat()) + " " + c.from() + ">" + c.to()).toList());
        bind();
        return ms;
    }

    /** The rules' words with the band's own names in them: "The Tank cooks." is "Otto cooks." */
    private String named(String s) {
        return Questions.named(journey, this::name, s);
    }

    private void bind() {
        Store<EntityStore> store = world.getEntityStore().getStore();
        if (state == State.FIGHT || band.members.isEmpty()) return;
        band.bind(store);
        if (!slated) return;                                // (on paper: carries)
        UICommandBuilder cmd = new UICommandBuilder();
        drawBand(cmd);
        hud.send(cmd);
    }

    private void drawBand(UICommandBuilder cmd) {
        for (int i = 0; i < BattleHud.PARTY_ROWS && i < band.members.size(); i++) {
            BattleUnit u = band.members.get(i);
            BattleHud.partyRow(cmd, kit, i, band.members.size(), true, false, u.shown(), u.calling(), Faces.of(look, kit, u), u.unit.sig != null, look.pics());
            if (u.unit.sig != null) BattleHud.partyCharge(cmd, i, Math.max(0, u.unit.sigc));
            BattleHud.partyLoss(cmd, kit, i, u.unit.hp, u.unit.maxHp);
            BattleHud.partyHp(cmd, kit, i, u.unit.hp, u.unit.maxHp);
            if (journey.k.WOUNDS != 0) BattleHud.partyWound(cmd, kit, i, 0, u.unit.maxHp);         // what a fight left of a deep wound is over with it
            BattleHud.partyMana(cmd, kit, i, u.unit.mana, u.unit.maxMana);
            BattleHud.partyStatuses(cmd, kit, i, List.of());
        }
    }

    /** The bar with its card slides in or out, as it does in a fight. */
    private void slideBar(boolean in) {
        long id = ++barMove, from = System.currentTimeMillis();
        int steps = 5, ms = 200, a = in ? BattleHud.BAR_OUT : BattleHud.BAR_IN, z = in ? BattleHud.BAR_IN : BattleHud.BAR_OUT;
        UICommandBuilder first = new UICommandBuilder();
        BattleHud.barAt(first, kit, a);
        if (in) BattleHud.barShown(first, true);
        BattleHud.cardShown(first, in);
        if (!in && hud.pages) PageView.hide(first);
        hud.send(first);
        runners.add(new Runner() {
            int done;

            @Override
            public boolean run(long now) {
                if (barMove != id || state == State.FIGHT) return false;
                int want = (int) Math.min(steps, 1 + (now - from) * steps / ms);
                if (want <= done) return true;
                done = want;
                UICommandBuilder cmd = new UICommandBuilder();
                BattleHud.barAt(cmd, kit, a + (z - a) * done / steps);
                if (!in && done == steps) {
                    BattleHud.barShown(cmd, false);
                    Roadside.hide(cmd, kit);
                }
                hud.send(cmd);
                return done < steps;
            }
        });
    }

    // ---- words in the world

    /** A word that hangs at a place of the site: shown from some steps off (Signs). */
    private void label(String key, Vector3d at, String text) {
        Store<EntityStore> store = world.getEntityStore().getStore();
        Ref<EntityStore> old = labels.get(key);
        if (old != null && old.isValid()) {
            words.put(key, text);
            return;
        }
        if (text == null || text.isEmpty()) return;
        labels.put(key, Label.hang(store, at, ""));         // null where the ground does not live yet (Realm.lives): it is hung as he comes near (signs)
        words.put(key, text);
        hung.put(key, new Vector3d(at));
    }

    private void unlabel(Store<EntityStore> store) {
        for (Ref<EntityStore> r : labels.values()) Label.take(store, r);
        labels.clear();
        words.clear();
        hung.clear();
    }

    /** What the words over the things say, and where they hang. */
    private final Map<String, String> words = new HashMap<>();
    private final Map<String, Vector3d> hung = new HashMap<>();

    /** Every name in the world as it is seen from here; eye null: he looks through another camera, and there is none. */
    private void signs(Store<EntityStore> store, Vector3d eye) {
        for (Map.Entry<String, Ref<EntityStore>> e : labels.entrySet()) {
            Vector3d at = hung.get(e.getKey());
            if ((e.getValue() == null || !e.getValue().isValid()) && eye != null && eye.distance(at) < Signs.FAR + 6) e.setValue(Label.hang(store, at, ""));
            Signs.put(store, e.getValue(), at, words.get(e.getKey()), eye);
        }
        for (int i = 0; i < band.members.size(); i++) {
            BattleUnit u = band.members.get(i);
            boolean waits = learners.waits(i);
            if (!u.player && u.live()) Signs.put(store, u.ref, u.pos, waits ? Learners.MARK : u.sign, eye, waits || ear.holds(this, i) ? 0.5 : 1);     // (at the gate their names are all they say)
        }
        for (Folk.Group g : folk.groups) for (Folk.One w : g.who) if (w.live()) Signs.put(store, w.ref, w.pos, w.row.plate(), eye);
    }
}
