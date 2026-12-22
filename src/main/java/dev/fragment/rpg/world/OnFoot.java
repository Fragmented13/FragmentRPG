package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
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
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.foot.Questions;
import dev.fragment.rpg.foot.Stops;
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

    /** Hytale's own HUD parts that go while a journey is walked: his health is the band's plate, his hotbar one weapon. */
    static final HudComponent[] HIDDEN = {HudComponent.Hotbar, HudComponent.Health, HudComponent.Mana, HudComponent.StatusIcons,
            HudComponent.UtilitySlotSelector, HudComponent.AmmoIndicator, HudComponent.InputBindings};
    /** What the class's hand carries on the road, so that a first blow can be struck; the first that the game has. */
    private static final Map<String, List<String>> WEAPONS = Map.of(
            "Mage", List.of("Weapon_Staff_Crystal_Flame", "Weapon_Staff_Mithril"), "Healer", List.of("Weapon_Staff_Mithril"),
            "Tank", List.of("Weapon_Sword_Steel"), "Warrior", List.of("Weapon_Longsword_Iron"), "Ranger", List.of("Weapon_Shortbow_Combat"));
    /** The lens of a player's own eyes as measured on Angel's PC (check 10): the camera leaves with it and comes back to it. */
    private static final double EYES_LENS = 96;
    /** How near the middle of a clearing a stop without enemies begins, and how near an ambush lies in wait. */
    private static final double REACHED = 7.5, SPRUNG = 6.5;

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
    final Band band = new Band(this);
    final List<Runner> runners = new ArrayList<>();
    final TickGate ticks = new TickGate();
    BattleHud hud;
    State state = State.WALK;
    private Set<HudComponent> savedHud;
    private boolean hotbarTaken;

    /** What the rules show ahead (WALK), its site and clearing, and who waits there. */
    private Journey.Ahead ahead;
    private Site site;
    /** The site as Sites made it: what its own calls know it by; and what has been changed at it. */
    private Site raw;
    private final Set<String> changed = new java.util.HashSet<>();
    private int siteAt = -1;
    private Waiting waiting;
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
        this.kit = plugin.kit();
        this.camera = new BattleCamera(player);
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
                    player.sendMessage(Message.raw("The road could not be laid; the journey is saved. /rpg walk back goes home.").color("#ff8a7a"));
                }
            }));
            return;
        }
        Journeys.put(this);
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
        log("begins for %s in %s (seed %d), %s, step %s", player.getUsername(), realm.land(), realm.seed(), where(), journey.step());
        onward();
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
        hm.hideHudComponents(player, HIDDEN);
        hud = new BattleHud(player, kit);
        hm.addCustomHud(player, hud);
        int at = startAt();
        Clearing c = realm.clearings().get(at);
        Vector3d feet = new Vector3d(store.getComponent(me, TransformComponent.getComponentType()).getPosition());
        float yaw = c.yawOut();
        if (at != 0) feet = takeTo(store, me, at);
        if (!band.stand(store, feet, yaw)) return "The band could not be brought in.";
        UICommandBuilder cmd = new UICommandBuilder();
        for (int i = 0; i < BattleHud.PARTY_ROWS; i++) {
            if (i >= band.members.size()) BattleHud.partyRow(cmd, kit, i, band.members.size(), false, false, null, null, 0, null, false, look.pics());
        }
        drawBand(cmd);
        BattleHud.rail(cmd, kit, 0, List.of(), -1, null, look.pics());
        BattleHud.foes(cmd, kit, List.of());
        BattleHud.barShown(cmd, false);
        BattleHud.cardShown(cmd, false);
        BattleHud.ribbon(cmd, kit, null);
        hud.send(cmd);
        return null;
    }

    /** The clearing the band stands at for the step in hand. */
    private int startAt() {
        int i = index(), n = realm.size();
        return switch (journey.step()) {
            case WALK, FORK -> Stops.before(i, n);
            case NIGHT -> Stops.night(i, n);
            default -> Stops.stop(i, n);
        };
    }

    private int index() {
        return journey.where().passed() % Stops.LAND;
    }

    /** Puts the player at the near edge of a clearing, looking along the road. */
    private Vector3d takeTo(Store<EntityStore> store, Ref<EntityStore> me, int clearing) {
        Clearing c = realm.clearings().get(clearing);
        double fx = -Math.sin(c.yawIn()), fz = -Math.cos(c.yawIn());
        Vector3d p = new Vector3d(c.middle().x - fx * 4, c.middle().y, c.middle().z - fz * 4);
        double y = Feet.floor(world, p.x, p.y, p.z, 2, 3);
        if (!Double.isNaN(y)) p.y = y;
        Battle.placeFacing(store, me, p, c.yawOut());
        return p;
    }

    /** The class's weapon in every slot of the emptied hotbar: whichever key was pressed last, it is in his hand. */
    private void arm(Store<EntityStore> store, Ref<EntityStore> me) {
        InventoryComponent.Hotbar hb = Hotbars.hotbar(store, me);
        if (hb == null) return;
        ItemContainer inv = hb.getInventory();
        inv.clear();
        List<Unit> party = journey.party();
        for (String w : WEAPONS.getOrDefault(party.get(Battle.playerSeat(party)).def.name, List.of())) {
            if (Item.getAssetMap().getAsset(w) == null) continue;
            for (short i = 0; i < inv.getCapacity(); i++) inv.setItemStackForSlot(i, new ItemStack(w, 1));
            return;
        }
        Quiet.note("no weapon for the road is in the game: a first strike needs F");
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
        Battle b = Battles.get(id);
        if (b != null && b.foot == this) b.drop(store);
        clear(store);
        Ref<EntityStore> me = player.getReference();
        if (me != null && me.isValid() && me.getStore() == store) giveBack(store, me);
        log("ends%s", reason == null ? "" : ": " + reason);
        if (reason != null) player.sendMessage(Message.raw(reason).color("#ffcf7a"));
        realm.leave(player).whenComplete((v, ex) -> {
            if (ex != null) Quiet.once("going home from a journey", ex);
        });
    }

    private void clear(Store<EntityStore> store) {
        runners.clear();
        if (waiting != null) waiting.remove(store);
        waiting = null;
        band.remove(store);
        unlabel(store);
    }

    private void giveBack(Store<EntityStore> store, Ref<EntityStore> me) {
        ClipCue.release(store, me);
        try {
            camera.reset();
            Light.clear(player);
            Player p = store.getComponent(me, Player.getComponentType());
            if (p != null) {
                if (hud != null) p.getHudManager().removeCustomHud(player, BattleHud.KEY);
                if (savedHud != null) p.getHudManager().setVisibleHudComponents(player, savedHud);
            }
        } catch (RuntimeException e) {
            Quiet.once("giving the screen back", e);
        }
        if (hotbarTaken) Hotbars.giveBack(store, me, id);
        hotbarTaken = false;
    }

    /** His entity leaves the land by no doing of ours (he quits, the game closes, another world): his hotbar goes onto it before it is saved. */
    void leftWorld(Holder<EntityStore> holder) {
        if (state == State.DONE) return;
        state = State.DONE;
        Journeys.remove(this);
        Battle b = Battles.get(id);
        if (b != null && b.foot == this) {
            b.state = Battle.State.DONE;
            Battles.remove(b);
        }
        Tempo.client(player, 1f);
        InventoryComponent.Hotbar hb = holder.getComponent(InventoryComponent.Hotbar.getComponentType());
        ItemStack[] saved = Hotbars.load(id);
        if (hb != null && saved != null) {
            ItemContainer inv = hb.getInventory();
            inv.clear();
            for (short i = 0; i < saved.length && i < inv.getCapacity(); i++) {
                if (saved[i] != null && !saved[i].isEmpty()) inv.setItemStackForSlot(i, saved[i]);
            }
            Hotbars.delete(id);
        }
        log("the player has left the land; the journey is saved at %s", where());
        if (world.isAlive()) world.execute(() -> clear(world.getEntityStore().getStore()));
    }

    private void save() {
        FootSaves.write(id, journey, seed, realm.land(), realm.seed());
    }

    // ================================================================================= the step in hand

    /** Looks at the step the rules are at and stands it: the one place where the journey goes on. */
    void onward() {
        if (state == State.DONE) return;
        Store<EntityStore> store = world.getEntityStore().getStore();
        save();
        Journey.Purse p = journey.purse();
        log("step %s, %s, stop %d of %d, gold %d food %d potions %d dice %d", journey.step(), where(), journey.where().passed() + 1, journey.where().stops(), p.gold(), p.food(), p.potions(), p.dice());
        if (journey.step() != Journey.Step.OVER && journey.where().land() != landNo() && journey.step() != Journey.Step.PICK) {
            nextLand();
            return;
        }
        switch (journey.step()) {
            case WALK -> walk(store);
            case FORK -> fork(store);
            case FIGHT -> fight(store);
            case PLACE -> place(store);
            case EVENT -> {
                unlabel(store);
                ask(Questions.event(journey, this));
            }
            case PICK -> picks();
            case NIGHT -> night(store);
            case OVER -> over();
        }
    }

    /** The land this realm is, by its place in rpg/lands.json: 1, 2, 3. */
    private int landNo() {
        return Math.max(1, Lands.keys().indexOf(realm.land()) + 1);
    }

    private void nextLand() {
        stop(world.getEntityStore().getStore(), "The first land is behind you. The next one is still being made: /rpg journey goes on there soon.");
    }

    /** The stop in sight: dressed on its clearing, its enemies standing there; a fork is reached at once, its ways being at the way out of here. */
    private void walk(Store<EntityStore> store) {
        ahead = journey.ahead();
        shut();
        if (hourTo >= 0 && hourTo < 30) {               // the night is over
            hourTo = 30.1;
            band.call(store);
            say("Dawn", journey.where().line());
        }
        if (ahead.kind() == Journey.Kind.FORK) {
            note(journey.arrive());
            onward();
            return;
        }
        goal(ahead.look());
        int c = Stops.stop(index(), realm.size());
        log("ahead at clearing %d: %s%s, %s", c, ahead.kind(), ahead.id() == null ? "" : " " + ahead.id(), ahead.hidden() ? "hidden" : ahead.foes().isEmpty() ? ahead.look() : names(ahead.foes()) + " " + ahead.doing());
        clearSite(store);
        dress(c, ahead.kind().pack() ? ahead.kind().word : ahead.kind() == Journey.Kind.PLACE ? "place" : ahead.kind().word, ahead.id(), ahead.doing(), ahead.foes(), s -> {
            if (!ahead.foes().isEmpty()) stand(ahead.foes(), ahead.doing(), ahead.may(), ahead.unseen());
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
        if (waiting != null) waiting.remove(store);
        waiting = null;
        unlabel(store);
    }

    /** Has a clearing dressed and says so when it stands. What was asked for later wins over what comes late. */
    private void dress(int clearing, String kind, String id, String doing, List<Unit> foes, Consumer<Site> then) {
        int n = ++asked;
        List<double[]> sizes = new ArrayList<>();
        for (Unit u : foes) {
            Look.UnitLook l = look.unit(u.name);
            sizes.add(l == null ? new double[]{1, 2} : new double[]{2 * l.box().halfWide(), l.box().tall()});
        }
        realm.ready(clearing).thenComposeAsync(v -> Sites.dress(realm, clearing, kind, id, doing, sizes), world).whenComplete((s, ex) -> world.execute(() -> {
            if (state == State.DONE || n != asked) return;
            if (ex != null || s == null) {
                Quiet.once("dressing clearing " + clearing + " for " + kind, ex);
                stop(world.getEntityStore().getStore(), "The road ahead could not be made; the journey is saved.");
                return;
            }
            raw = s;
            site = SiteGaps.fill(realm, realm.clearings().get(clearing), s);
            siteAt = clearing;
            then.accept(site);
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
        if (waiting != null) waiting.release(store);
        unlabel(store);
        asking = null;
        cameraOut(store, me);
        easeAt = -1;
        disarm(store, me);
        Player p = store.getComponent(me, Player.getComponentType());
        if (p != null) p.getHudManager().hideHudComponents(player, Battle.HIDDEN);
        band.call(store);
        state = State.FIGHT;
        String why = Battle.onFoot(this, store, site.fightAt(), site.fightYaw());
        if (why != null) stop(store, why + "; the journey is saved before it.");
    }

    /** The Battle is over and has let go: the rules take the fight back, and the journey goes on from where everyone stands. */
    void fought(Battle b, long now) {
        Store<EntityStore> store = world.getEntityStore().getStore();
        Ref<EntityStore> me = player.getReference();
        waiting = null;
        state = State.WALK;
        Journey.Told t = journey.fought(b.fight);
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
        drawBand(cmd);
        hud.send(cmd);
        shown = null;
        note(t);
        if (!b.fight.result.win && journey.step() != Journey.Step.OVER) {      // they wake at last night's fire, or at the gate
            clearSite(store);
            Vector3d at = takeTo(store, me, startAt());
            band.gather(store, at, realm.clearings().get(startAt()).yawOut());
            say(index() == 0 ? "You wake at the gate." : "You wake at last night's fire.", null);
        }
        onward();
    }

    // ---- a fork

    private Journey.Fork fork;
    private int wayShown = -1;

    private void fork(Store<EntityStore> store) {
        shut();
        fork = journey.fork();
        wayShown = -1;
        int c = Stops.before(index(), realm.size());
        goal("Walk into the way you choose");
        StringBuilder b = new StringBuilder();
        for (Journey.Way w : fork.ways()) b.append(b.isEmpty() ? "" : " | ").append(w.sign()).append(": ").append(String.join(", ", w.lines()));
        log("a fork at the way out of clearing %d: %s", c, b);
        clearSite(store);
        dress(c, "fork", String.valueOf(fork.ways().size()), null, List.of(), s -> {
            for (int i = 0; i < fork.ways().size() && i < s.ways().size(); i++) {
                Journey.Way w = fork.ways().get(i);
                Sites.way(realm, raw, i, w.sign(), w.mouth(), w.kind().word);
            }
        });
    }

    private void atFork(Vector3d at) {
        int near = -1;
        double d = 7;
        for (int i = 0; i < site.ways().size() && i < fork.ways().size(); i++) {
            double x = flat(at, site.ways().get(i).at());
            if (x < d) {
                d = x;
                near = i;
            }
        }
        if (near >= 0 && d <= site.ways().get(near).reach()) {
            card(null);
            log("takes way %d, %s", near + 1, fork.ways().get(near).sign());
            note(journey.take(near));
            onward();
            return;
        }
        if (near != wayShown) {
            wayShown = near;
            card(near < 0 ? null : Questions.way(fork.ways().get(near)));
        }
    }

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
        goal(p.meterMax() > 0 ? p.ask() + "  " + p.meterWord() + " " + p.meter() + " of " + p.meterMax() : p.ask());
        if (waiting == null && dueFoes.isEmpty() && !p.id().equals("seam") && !p.foes().isEmpty()) stand(p.foes(), "asleep", List.of(Met.SEEN), true);
        for (Journey.Thing t : p.things()) {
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

    /** Out by the road: at the site's own way out, or past the clearing's far edge where it names none. */
    private boolean out(Vector3d at) {
        Spot s = site.things().get("out");
        if (s != null) return flat(at, s.at()) <= Math.max(1.5, s.reach());
        Clearing c = realm.clearings().get(siteAt);
        double fx = -Math.sin(c.yawOut()), fz = -Math.cos(c.yawOut()), dx = at.x - c.middle().x, dz = at.z - c.middle().z;
        return Math.hypot(dx, dz) > c.half() + 1.5 && dx * fx + dz * fz > 0;
    }

    /** What a foot has done here that is heard: a dry branch stepped on, sleepers run past, a fall in the ruin. Null for nothing. */
    private String careless(Journey.Place p, Vector3d at, boolean crouched, boolean sprinting, boolean ground, long now) {
        double fell = highest - at.y;
        if (ground) highest = at.y;
        else highest = Math.max(highest, at.y);
        if (now < quietUntil || p.id().equals("seam") || p.foes().isEmpty()) return null;
        if (p.id().equals("ruin")) return ground && fell > 2.6 && !p.choosesWay() ? "a fall of " + Math.round(fell) + " blocks" : null;
        for (Map.Entry<String, Spot> e : site.things().entrySet()) {
            if (!e.getKey().startsWith("twig:") && !e.getKey().startsWith("noise:") || trodden.contains(e.getKey())) continue;
            if (crouched || flat(at, e.getValue().at()) > 0.8) continue;
            trodden.add(e.getKey());
            return "a branch (" + e.getKey() + ")";
        }
        return sprinting && waiting != null && waiting.within(at, 6.5) >= 0 ? "running past sleepers" : null;
    }

    private void inPlace(Vector3d at, boolean crouched, boolean sprinting, boolean ground, long now) {
        Journey.Place p = journey.place();
        if (p.choosesWay()) {
            for (String way : new String[]{"short", "long"}) {
                Spot s = site.things().get(way);
                if (flat(at, s.at()) > Math.max(1.6, s.reach())) continue;
                hint(way.equals("short") ? "The short way" : "The long way", way.equals("short") ? "F: broken ledges, a fall is heard" : "F: safe, but you come late");
                return;
            }
        }
        if (out(at)) {            log("leaves %s", p.id());
            note(journey.leave());
            onward();
            return;
        }
        String heard = careless(p, at, crouched, sprinting, ground, now);
        if (heard != null) {
            quietUntil = now + 4000;
            log("careless: %s", heard);
            told(journey.slip(band.mine));
            return;
        }
        Journey.Thing near = thing(p, at);
        if (near != null) hint(near.name(), near.may() ? "F: " + near.touch() : near.why());
        else if (p.mayStrike() && waiting != null && waiting.within(at, 2.6) >= 0) hint("Strike first", "F, or hit it");
        else hint(null, null);
    }

    private Journey.Thing thing(Journey.Place p, Vector3d at) {
        Journey.Thing best = null;
        double d = Double.MAX_VALUE;
        for (Journey.Thing t : p.things()) {
            Spot s = site.things().get(t.id());
            if (s == null || t.open()) continue;
            double x = flat(at, s.at());
            if (x <= s.reach() && x < d) {
                d = x;
                best = t;
            }
        }
        return best;
    }

    // ---- the picks

    private void picks() {
        Road r = Road.picks(journey);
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
            public String pick(int i) {
                String why = r.pick(i);
                if (why != null) return why;
                for (String l : r.news()) chat(l);
                bind();
                save();
                if (r.step() == Road.Step.OVER) onward();
                else if (asking != null) {
                    asking.raised = -1;
                    asking = new Asking(OnFoot.this, this);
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
        Journey.Night n = journey.night();
        int c = Stops.night(index(), realm.size());
        if (site == null || siteAt != c || !site.kind().equals("camp")) {
            clearSite(store);
            seated = -1;
            shut();
            goal("The fire is lit");
            hour = 18.2;
            hourTo = 19.4;
            dress(c, "camp", null, null, List.of(), s -> night(world.getEntityStore().getStore()));
            return;
        }
        shut();
        int free = n.free().size();
        goal(free == 0 ? "All have had their night. The road out waits" : free == 1 ? "One is still free tonight" : free + " are still free tonight");
        for (Journey.Station st : n.stations()) {
            Spot s = site.stations().get(st.task().word);
            if (s != null) label(st.task().word, new Vector3d(s.at()).add(0, 1.9, 0), st.name());
        }
        word("sleep", "The beds");
        word("trader", "The trader");
        word("pack", "The pack");
        word("road", "The road out");
        hourTo = 19.4 + 7.5 * n.done().size() / Math.max(1.0, n.done().size() + free);
        settle(store, n);
    }

    private void word(String station, String text) {
        Spot s = site.stations().get(station);
        if (s != null) label(station, new Vector3d(s.at()).add(0, 1.9, 0), text);
    }

    /** Everyone where the night has them: at their station, asleep, or on a seat by the fire. */
    private void settle(Store<EntityStore> store, Journey.Night n) {
        boolean near = flat(band.members.get(band.mine).pos, site.fightAt()) < 14;
        if (!near && seated < 0) return;
        seated = n.done().size();
        int seat = 0, beds = 0;
        Set<Integer> busy = new java.util.HashSet<>();
        for (Journey.Done d : n.done()) {
            Spot s = site.stations().get(d.task().word);
            if (s == null) continue;
            busy.add(d.seat());
            if (d.task() == Journey.Task.COOK) change("cook", "On");
            if (d.task() == Journey.Task.SLEEP) {
                Spot bed = site.things().get("bed:" + ++beds);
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
        if (seated < 0 && flat(at, site.fightAt()) < 14) {
            settle(world.getEntityStore().getStore(), journey.night());
        }
        String s = station(at);
        if (s == null) {
            hint(null, null);
            return;
        }
        switch (s) {
            case "sleep" -> hint("The beds", "F: who sleeps until dawn?");
            case "trader" -> hint("The trader", "F: buy something");
            case "pack" -> hint("The pack", "F: drink a potion");
            case "road" -> hint("The road out", "F: break camp");
            default -> {
                for (Journey.Station st : journey.night().stations()) {
                    if (st.task().word.equals(s)) hint(st.name(), st.open() ? "F: " + st.line() : st.why());
                }
            }
        }
    }

    private String station(Vector3d at) {
        String best = null;
        double d = Double.MAX_VALUE;
        for (Map.Entry<String, Spot> e : site.stations().entrySet()) {
            double x = flat(at, e.getValue().at());
            if (x <= e.getValue().reach() && x < d) {
                d = x;
                best = e.getKey();
            }
        }
        return best;
    }

    private void useStation(String s) {
        switch (s) {
            case "sleep" -> ask(Questions.station(journey, this, Journey.Task.SLEEP));
            case "trader" -> ask(Questions.goods(journey, this));
            case "pack" -> ask(Questions.pack(journey, this));
            case "road" -> ask(Questions.dawn(journey, this));
            default -> {
                for (Journey.Task t : Journey.Task.values()) if (t.word.equals(s)) ask(Questions.station(journey, this, t));
            }
        }
    }

    // ---- the end

    private void over() {
        Journey.End e = journey.end();
        shut();
        for (String l : e.lines()) chat(l);
        log("over: %s, %d stops, %d losses, %.0f minutes by the rules' clock", e.won() ? "won" : "lost", e.stops(), e.losses(), e.minutes());
        say(e.won() ? "Victory" : "Defeat", e.lines().isEmpty() ? null : e.lines().getFirst());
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
        if (state == State.DONE) return;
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
        band.lead(at, m == null || m.onGround);
        band.tick(store, now, dt);
        light(store, dt);
        standDue(store, now);
        switch (state) {
            case WALK -> {
                if (site != null && !out) walking(store, now, dt, at, m != null && m.crouching, m != null && m.sprinting, m == null || !m.horizontalIdle, m == null || m.onGround);
            }
            case ASK -> {
                if (asking != null) asking.poll(store);
            }
            default -> { }
        }
        if (state != State.DONE && state != State.ASK && state != State.FIGHT) ribbon(now);
    }

    private void walking(Store<EntityStore> store, long now, double dt, Vector3d at, boolean crouched, boolean sprinting, boolean moving, boolean ground) {
        switch (journey.step()) {
            case WALK -> {
                double off = flat(at, site.fightAt());
                if (ahead.kind().pack()) {
                    if (ahead.hidden()) {
                        if (off < SPRUNG) meet(Met.CAUGHT, -1);
                        return;
                    }
                    if (waiting == null) return;
                    double fx = -Math.sin(site.fightYaw()), fz = -Math.cos(site.fightYaw());
                    double past = (at.x - site.fightAt().x) * fx + (at.z - site.fightAt().z) * fz - 3;
                    Met how = waiting.tick(store, dt, at, crouched, sprinting, moving, past);
                    if (how != null) {
                        meet(how, -1);
                        return;
                    }
                    if (waiting.met.mayStrike() && waiting.within(at, 3.2) >= 0) hint("Strike first", "F, or hit it");
                    else hint(null, null);
                } else if (off < REACHED) {
                    log("reaches %s", ahead.name());
                    note(journey.arrive());
                    onward();
                }
            }
            case FORK -> atFork(at);
            case PLACE -> inPlace(at, crouched, sprinting, ground, now);
            case NIGHT -> atCamp(at);
            default -> { }
        }
    }

    static double flat(Vector3d a, Vector3d b) {
        return Math.hypot(a.x - b.x, a.z - b.z);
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
        if (state != State.WALK || out || site == null || !pressed()) return;
        Vector3d at = band.members.get(band.mine).pos;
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
                if (t != null) touch(t);
                else {
                    int foe = p.mayStrike() && waiting != null ? waiting.within(at, 3.0) : -1;
                    if (foe >= 0) struck(waiting.foes.get(foe).ref);
                }
            }
            case NIGHT -> {
                String s = station(at);
                if (s != null) useStation(s);
            }
            default -> { }
        }
    }

    private void touch(Journey.Thing t) {
        if (!t.may()) {
            log("refused %s: %s", t.id(), t.why());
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

    private Spot spot(Vector3i b) {
        if (site == null) return null;
        for (Spot s : site.things().values()) if (b.equals(s.block())) return s;
        for (Spot s : site.stations().values()) if (b.equals(s.block())) return s;
        return null;
    }

    /** F on a block of the site: as walking up to it and using it, whichever side he stands on. */
    void used(Vector3i b) {
        Spot s = spot(b);
        if (s == null || state != State.WALK || out || !pressed()) return;
        if (journey.step() == Journey.Step.NIGHT && site.stations().containsKey(s.id())) useStation(s.id());
        else if (journey.step() == Journey.Step.PLACE) {
            for (Journey.Thing t : journey.place().things()) if (t.id().equals(s.id()) && !t.open()) touch(t);
        }
    }

    void key(int cell) {
        if (state == State.ASK && asking != null) asking.key(cell);
        else if (cell == 0) use();
    }

    /** Whether the cursor is the journey's now, so that a click is not the game's. */
    boolean cursor() {
        return out;
    }

    void click(boolean left, float[] point) {
        if (state == State.ASK && asking != null) asking.click(left, point);
    }

    // ================================================================================= the questions' host

    @Override
    public String name(int seat) {
        return band.members.get(seat).shown();
    }

    /** The bar asks: his camera goes out to see what it is about, his keys and clicks are the bar's. */
    @Override
    public void ask(Asks q) {
        Store<EntityStore> store = world.getEntityStore().getStore();
        boolean fresh = state != State.ASK;
        hint(null, null);
        card(null);
        state = State.ASK;
        asking = new Asking(this, q);
        if (fresh) {
            boolean was = out;
            cameraOut(store, player.getReference());
            easeAt = -1;
            frame(store, was);
            slideBar(true);
        }
        shown = null;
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
        long ms = note(t);
        if (state != State.ASK || ms == 0) {
            onward();
            return;
        }
        save();
        state = State.TELL;
        asking = null;
        slideBar(false);
        long at = System.currentTimeMillis() + Math.min(5200, ms);
        runners.add(now -> {
            if (now < at) return true;
            if (state == State.TELL) {
                state = State.WALK;
                onward();
            }
            return false;
        });
    }

    /** The bar goes, and the camera comes back into his eyes, if they were out. */
    private void shut() {
        if (state == State.ASK || state == State.TELL) {
            if (asking != null) slideBar(false);
            asking = null;
            state = State.WALK;
        }
        shown = null;
        cameraIn();
    }

    // ================================================================================= the camera

    private Vector3d eyes(Store<EntityStore> store, Ref<EntityStore> me) {
        return new Vector3d(store.getComponent(me, TransformComponent.getComponentType()).getPosition()).add(0, 1.6, 0);
    }

    private double headYaw(Store<EntityStore> store, Ref<EntityStore> me) {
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
            if (out && state != State.FIGHT) camera.shot(e, at, 0.1f);
        }, 100);
    }

    private Vector3d subject() {
        Vector3d me = band.members.get(band.mine).pos;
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

    private String goal, hintA, hintB;
    /** What the ribbon shows now, so that nothing is sent twice. */
    private String shown;

    private record Say(String a, String b, long ms) { }

    private final Deque<Say> says = new ArrayDeque<>();
    private long saidUntil;

    private void goal(String s) {
        goal = s;
    }

    private void hint(String a, String b) {
        hintA = a;
        hintB = b;
    }

    /** A line of its own on the ribbon for a moment, before the goal comes back. */
    private void say(String a, String b) {
        says.add(new Say(a, b, 1500 + 45L * ((a == null ? 0 : a.length()) + (b == null ? 0 : b.length()))));
    }

    private void ribbon(long now) {
        String a, b;
        if (now >= saidUntil) {
            Say s = says.poll();
            if (s != null) {
                saidUntil = now + s.ms();
                put(s.a(), s.b());
                return;
            }
        } else {
            return;
        }
        if (hintA != null) {
            a = hintA;
            b = hintB;
        } else {
            a = journey.where().line();
            b = goal;
        }
        put(a, b);
    }

    private void put(String a, String b) {
        String key = a + "|" + b;
        if (key.equals(shown)) return;
        shown = key;
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.ribbon(cmd, kit, a, b == null ? null : b.length() > BattleHud.RIBBON_DIE ? b.substring(0, BattleHud.RIBBON_DIE - 1).stripTrailing() + "\u2026" : b);
        hud.send(cmd);
    }

    private void chat(String s) {
        player.sendMessage(Message.raw(s).color("#ffcf7a"));
        log("says: %s", s);
    }

    /** Shows what a call did: the die first, then its lines; the band's plates as they are now. How long that takes, ms. */
    private long note(Journey.Told t) {
        long ms = 0;
        if (t.die() != null) {
            Journey.Die d = t.die();
            String faces = String.join(" and ", d.faces().stream().map(String::valueOf).toList());
            int total = d.kept() + d.bonus() + d.help();
            String b = d.needs() > 0 ? (total == d.kept() ? "" : "makes " + total + ", ") + "needs " + d.needs() + ": " + d.degree() : d.degree();
            say(name(d.seat()) + " rolls " + faces, b);
            log("die: %s", d);
        }
        for (String told : t.lines()) {
            String l = named(told);
            chat(l);
            say(l.length() <= BattleHud.RIBBON_LINE ? l : null, l.length() <= BattleHud.RIBBON_LINE ? null : l);
        }
        for (Say s : says) ms += s.ms();
        if (!t.changes().isEmpty()) log("changes: %s", t.changes().stream().map(c -> c.what() + (c.seat() < 0 ? "" : " " + c.seat()) + " " + c.from() + ">" + c.to()).toList());
        bind();
        return ms;
    }

    /** The rules' words with the band's own names in them: "The Tank cooks." is "Otto cooks." */
    private String named(String s) {
        for (BattleUnit u : band.members) {
            if (u.person == null) continue;
            s = s.replace("The " + u.unit.name + " ", u.person.name() + " ").replace("the " + u.unit.name + " ", u.person.name() + " ").replace("the " + u.unit.name + ".", u.person.name() + ".");
        }
        return s;
    }

    private void bind() {
        Store<EntityStore> store = world.getEntityStore().getStore();
        if (state == State.FIGHT || band.members.isEmpty()) return;
        band.bind(store);
        UICommandBuilder cmd = new UICommandBuilder();
        drawBand(cmd);
        hud.send(cmd);
    }

    private void drawBand(UICommandBuilder cmd) {
        for (int i = 0; i < BattleHud.PARTY_ROWS && i < band.members.size(); i++) {
            BattleUnit u = band.members.get(i);
            BattleHud.partyRow(cmd, kit, i, band.members.size(), true, false, u.shown(), u.calling(), u.unit.level, BattleHud.Face.piece(faceOf(u)), u.unit.sig != null, look.pics());
            BattleHud.partyLoss(cmd, kit, i, u.unit.hp, u.unit.maxHp);
            BattleHud.partyHp(cmd, kit, i, u.unit.hp, u.unit.maxHp);
            BattleHud.partyMana(cmd, kit, i, u.unit.mana, u.unit.maxMana);
            BattleHud.partyTag(cmd, kit, i, null);
        }
    }

    private String faceOf(BattleUnit u) {
        String f = look.classFace(u.unit.def.name);
        return kit.has(f) ? f : "Face_Mage";
    }

    /** A card at the side while he walks (a fork's way he stands before), or none. */
    private void card(Road.Choice c) {
        UICommandBuilder cmd = new UICommandBuilder();
        if (c != null) {
            List<BattleHud.Line> lines = new ArrayList<>();
            for (Road.Line l : c.lines()) lines.add(new BattleHud.Line(l.name(), l.value(), null));
            BattleHud.card(cmd, kit, new BattleHud.Card(Roadside.piece(kit, look, c), c.title(), c.kind(), lines, c.todo(), ""));
        }
        BattleHud.cardShown(cmd, c != null);
        hud.send(cmd);
    }

    /** The bar with its card slides in or out, as it does in a fight. */
    private void slideBar(boolean in) {
        long id = ++barMove, from = System.currentTimeMillis();
        int steps = 5, ms = 200, a = in ? BattleHud.BAR_OUT : BattleHud.BAR_IN, z = in ? BattleHud.BAR_IN : BattleHud.BAR_OUT;
        UICommandBuilder first = new UICommandBuilder();
        BattleHud.barAt(first, a);
        if (in) BattleHud.barShown(first, true);
        BattleHud.cardShown(first, in);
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
                BattleHud.barAt(cmd, a + (z - a) * done / steps);
                if (!in && done == steps) {
                    BattleHud.barShown(cmd, false);
                    Roadside.hide(cmd);
                }
                hud.send(cmd);
                return done < steps;
            }
        });
    }

    // ---- words in the world

    private void label(String key, Vector3d at, String text) {
        Store<EntityStore> store = world.getEntityStore().getStore();
        Ref<EntityStore> old = labels.get(key);
        if (old != null && old.isValid()) {
            Label.say(store, old, text);
            return;
        }
        if (text == null || text.isEmpty()) return;
        Ref<EntityStore> r = Label.hang(store, at, text);
        if (r != null) labels.put(key, r);
    }

    private void unlabel(Store<EntityStore> store) {
        for (Ref<EntityStore> r : labels.values()) Label.take(store, r);
        labels.clear();
    }
}
