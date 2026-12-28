package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.NonSerialized;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.protocol.AnimationSlot;
import com.hypixel.hytale.protocol.MovementStates;
import com.hypixel.hytale.server.core.entity.AnimationUtils;
import com.hypixel.hytale.protocol.packets.interface_.HudComponent;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.asset.type.gameplay.DeathConfig;
import com.hypixel.hytale.server.core.entity.Frozen;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.entity.movement.MovementStatesComponent;
import com.hypixel.hytale.server.core.modules.entity.teleport.Teleport;
import com.hypixel.hytale.server.core.entity.entities.player.hud.HudManager;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.inventory.InventoryComponent;
import com.hypixel.hytale.server.core.inventory.ItemStack;
import com.hypixel.hytale.server.core.inventory.container.ItemContainer;
import com.hypixel.hytale.server.core.modules.entity.component.HeadRotation;
import com.hypixel.hytale.server.core.modules.entity.damage.Damage;
import com.hypixel.hytale.server.core.modules.entity.damage.DamageCause;
import com.hypixel.hytale.server.core.modules.entity.damage.DeathComponent;
import com.hypixel.hytale.server.core.modules.entity.component.Intangible;
import com.hypixel.hytale.server.core.modules.entity.component.ProjectilePassthrough;
import com.hypixel.hytale.server.core.asset.type.model.config.Model;
import com.hypixel.hytale.server.npc.components.NPCComponent;
import com.hypixel.hytale.server.core.asset.type.model.config.ModelAsset;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.entitystats.EntityStatMap;
import com.hypixel.hytale.server.core.modules.entitystats.asset.DefaultEntityStatTypes;
import com.hypixel.hytale.server.core.modules.entitystats.modifier.Modifier;
import com.hypixel.hytale.server.core.modules.entitystats.modifier.StaticModifier;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.hypixel.hytale.server.npc.NPCPlugin;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.growth.Grown;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Beat;
import dev.fragment.rpg.stage.Road;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Stage;
import dev.fragment.rpg.stage.CueSchedule;
import dev.fragment.rpg.stage.Held;
import dev.fragment.rpg.stage.Idles;
import dev.fragment.rpg.stage.Moments;
import dev.fragment.rpg.stage.Pace;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.StagePlayer;
import dev.fragment.rpg.stage.Takes;
import it.unimi.dsi.fastutil.Pair;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * One fight in the world for one player (prompt P2, point 7): the rules decide, the stage player turns what they
 * decided into timed cues, and this class plays the cues tick by tick on the world thread, then waits for the player's
 * order. The player stands in the first party seat as the hero; everyone else is an NPC the fight spawns, holds still
 * ({@link Frozen}), never saves and removes again. When it ends, or the player stops it, leaves or the server stops,
 * everything is put back: the camera, the hotbar, Hytale's own HUD.
 */
final class Battle {
    enum State { PLAYING, CHOOSING, ENDING, ROAD, DONE }

    /** A seat's health in the rules says nothing about the NPC's own: it is set this high so that the numbers shown never kill it. */
    static final float NPC_HEALTH = 1_000_000f;
    /** How long a dead enemy's body may lie before the fight takes it away, if the game has not by then. */
    static final long BODY_MS = 4000;
    private static final String HEALTH_MOD = "FragmentRPG_Battle";
    /** Hytale's own HUD parts hidden during a fight (and shown again after). */
    static final HudComponent[] HIDDEN = {HudComponent.Hotbar, HudComponent.Health, HudComponent.Mana, HudComponent.Stamina,
            HudComponent.Reticle, HudComponent.Compass, HudComponent.StatusIcons, HudComponent.UtilitySlotSelector, HudComponent.AmmoIndicator,
            HudComponent.Oxygen, HudComponent.InputBindings, HudComponent.Abilities};

    final RpgPlugin plugin;
    final World world;
    final PlayerRef player;
    final UUID id;
    final Rules k;
    final RulesData data;
    final Actions actions;
    final Look look;
    final Kit kit;
    final Deck deck;
    /** Where the fight stands: set when its units have been laid out (setUp); null before. */
    Arena arena;
    /** The ground this fight may use; no other fight is started on it. */
    ArenaBox box;
    /** The overview: the shot the formation was given, in the world; and where its eye stands in the lane, {f, r, up}. */
    Vector3d overEye, overAt;
    double[] eyeLane;
    /** The formation as it was laid; null in a fight that has not been laid out yet. */
    Lineup lineup;
    private final Vector3d feet;
    private final double facing;
    private boolean lit;
    final long seed;
    /** A tester's fight against one of a run's bosses (/rpg fight brute, chieftain), its blow wound up from the first round; else null. */
    private String against;
    final List<BattleUnit> party = new ArrayList<>(), foes = new ArrayList<>();
    private final Map<Unit, BattleUnit> byUnit = new IdentityHashMap<>();
    final Supplies supplies;
    final BattleCamera camera;
    final StagePlayer.Options options = new StagePlayer.Options();
    Fight fight;
    StagePlayer stage;
    BattleHud hud;
    private Set<HudComponent> savedHud;
    final List<Runner> runners = new ArrayList<>();
    /** What the fight sounds like. */
    final SoundDesk desk;
    private GroundCue ground;
    private WornCue worn;
    private dev.fragment.rpg.stage.Marked marks;
    private MoteCue motes;
    private dev.fragment.rpg.stage.Waves waves;
    private FormCue forms;
    private CueSchedule schedule;
    Segment playing;
    /** The last move that helped a friend and whose giver has been seen (EffectCue): once a move, however many it helps. */
    Beat gave;
    private long segmentStart;
    State state = State.PLAYING;
    /** One tick at most waits on the world's thread (RpgPlugin.tickAll). */
    final TickGate ticks = new TickGate();
    private long endAt = -1;
    /**
     * /rpg stop hit: the fight stops itself a quarter of a second after its next hit's picture is stood, while that
     * picture, a bolt or a shove may still be running. It is how a stop in the middle of a hit is seen for sure: by
     * hand the stop came too late three times (Dec 5). armed: waiting for that hit; stopAt: when to stop, or -1.
     */
    boolean stopOnHit;
    private long stopAt = -1;
    static final int STOP_AFTER_HIT_MS = 250;
    private boolean hotbarTaken;
    /** What a scene has taken of the player's own, until it is given back (SceneCue). */
    final Held held = new Held();
    /** Who has slowed the player's time and how much (a hit's stop, a boss's fall), and what the client was last told. */
    private final Pace pace = new Pace();
    private double paceSent = 1;
    /** The scenes of the segment in play that have begun, and those of them the run has been told of. */
    private final Set<Beat> begun = java.util.Collections.newSetFromMap(new IdentityHashMap<>()), told = java.util.Collections.newSetFromMap(new IdentityHashMap<>());
    /** What the band does while the player thinks, and what one of them does now. */
    private final Idles idles = new Idles(n -> (int) (Math.random() * n));
    private Idles.Stir stirring;
    private long stirUntil, thinksSince;
    /** The hotbar slot last seen while the player chooses; -1 before the first look. */
    int slot = -1;
    /** A key has chosen a cell in this fight; until then the raised cell is the slot the player had in hand before it. */
    boolean keyed;
    /**
     * With Rules.ELEMENTS: the attack raised on the bar while a member chooses, and whose it is; each enemy's plate says
     * whether it is weak to it or resists it (tag). Null when no attack is raised.
     */
    dev.fragment.rpg.rules.Skill raised;
    /** The raised cell's small print is open (a right-click on it). */
    boolean small;
    /** The marks over the enemies are up, the camera they were laid by, and when they may be laid again. */
    private double[][] marksEye;
    private long marksNext;
    /** Where a blow's number and its word are drawn (look.json kit.numbers "hud"). */
    final Pops pops = new Pops(this);
    /** A boss falls: what lasts of the fight is not seen for as long (SceneCue.bare). */
    boolean bare;
    /** The die in its dish, under the turn rail. */
    final Throws dice = new Throws(this);
    Unit raisedBy;
    /** The hotbar slot the client last had in hand: a click on a cell raises that cell without moving the client's slot. */
    int handHeld = -1;
    /** The die a hero may turn over, while the fight waits for that answer (Fight.Ask.FLIP); -1 when it does not. */
    int flipDie = -1;
    /** The skill bar is up (slid in), so a member that chooses again (an Onrush's second action) finds it there. */
    boolean barUp;
    /** Each party member's last order, which a right-click repeats while the rules still allow it. */
    final Map<Unit, Order> lastOrders = new IdentityHashMap<>();
    /**
     * What the turn rail shows: the round and its order as the rules set it when the round began, who is acting, who has
     * acted. And the enemy a party member's order was aimed at, whose plate stands out while the order plays.
     */
    List<Unit> roundOrder = List.of();
    int roundNo;
    Unit acting, aimed;
    final Set<Unit> done = java.util.Collections.newSetFromMap(new IdentityHashMap<>());
    String note;
    /** The banner's latest show, so an older one's timer does not hide a newer one; the skill bar's latest slide. */
    long bannerUntil, barMove;
    /** The great moment the fight ends with (PanelCue), and since when: the road plays it to its end, he walks on under it. */
    Moment.Show crest;
    long crestAt;
    /** Which of the things a scene tells of an enemy is the newest, by when it ends (Title); 0: none. */
    long titled;
    long startedAt;
    int segments;

    /** /rpg fight coop: four heroes (you the Mage; the others the stage's stand-ins) against four creatures. */
    final boolean coop;

    /**
     * /rpg fight with an elite's word: one enemy has that affix, drawn as a run's door draws it (Run.affix), from the
     * seed, so the same seed gives the same elite. Null: no elite, as the fights before 0.1.34.
     */
    final Unit.Affix elite;

    /**
     * A run's road (step 4, /rpg run): null for /rpg fight. A run's fights stand one after another on the same arena,
     * the party carried from one to the next; between two the road asks its question on the bar (Roadside).
     */
    final Road road;

    /**
     * A fight met on foot (a journey): who lends it the camera, the interface and every body, and takes them back when it is
     * over; null for the fights that stand by themselves. Its lane's middle and facing are given, and everyone walks to
     * their seats from where they stand.
     */
    final OnFoot foot;
    private Vector3d middleAt;
    /** The road's choice raised on the bar (-1: none yet), and whether a key or a click raised it. */
    int roadRaised = -1;
    /** The card of a page that a second look is taken at (a right click), or -1. */
    int roadTurned = -1;
    /** When it was raised (a page's choice is taken by the same key again). */
    long roadAt;
    /** The page last shown, how often the road was drawn (a motion under way stops when it is drawn anew), and whether a card is on its way to the middle. */
    dev.fragment.rpg.stage.Page roadPage;
    int roadDrawn;
    boolean roadTaking;
    /** /rpg skip was used in this run: its deeds go to no profile. */
    boolean skipped;
    boolean roadKeyed;

    /** An elite's word for /rpg fight (split and armored too), or null if the word is none. */
    static Unit.Affix affix(String word) {
        String w = word.toLowerCase(java.util.Locale.ROOT);
        if (w.equals("split")) return Unit.Affix.SPLITTING;
        if (w.equals("armored")) return Unit.Affix.ARMOURED;
        for (Unit.Affix a : Unit.Affix.values()) if (a.name().toLowerCase(java.util.Locale.ROOT).equals(w)) return a;
        return null;
    }

    private Battle(RpgPlugin plugin, World world, PlayerRef player, Vector3d feet, double facing, Look look, long seed, boolean coop, Unit.Affix elite, Road road) {
        this(plugin, world, player, feet, facing, look, seed, coop, elite, road, null);
    }

    private Battle(RpgPlugin plugin, World world, PlayerRef player, Vector3d feet, double facing, Look look, long seed, boolean coop, Unit.Affix elite, Road road, OnFoot foot) {
        this.foot = foot;
        this.plugin = plugin;
        this.world = world;
        this.player = player;
        this.id = player.getUuid();
        this.road = road;
        this.k = foot != null ? foot.journey.k : road != null ? road.run().k : Rules.play();
        this.data = foot != null ? foot.journey.data : road != null ? road.run().data : RulesData.defaults();
        this.actions = Actions.defaults();
        this.look = look;
        this.kit = plugin.kit();
        this.deck = new Deck(k, actions, look, kit);
        this.feet = new Vector3d(feet);
        this.facing = facing;
        this.seed = seed;
        this.coop = coop;
        this.elite = elite;
        this.supplies = foot != null ? foot.journey.run().supplies : road != null ? road.run().supplies : new Supplies(2);
        this.camera = foot != null ? foot.camera : new BattleCamera(player);
        this.options.speed = plugin.speed(player.getUuid());
        this.options.reduced = plugin.calm(player.getUuid());
        this.desk = new SoundDesk(this);
    }

    // ================================================================================= starting

    /**
     * Sets up the P2 fight in front of the player: a mage (the player) and a bear against a wolf, a skeleton archer and a
     * trork warrior, all at level 3. Returns why it could not start, or null.
     */
    static String start(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, long seed) {
        return start(plugin, store, ref, player, world, seed, false, null);
    }

    static String start(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, long seed, boolean coop, Unit.Affix elite) {
        return start(plugin, store, ref, player, world, seed, coop, elite, null, null);
    }

    /**
     * /rpg run: a whole run of the rules (Run, through the road) in front of the player, its party the model's own
     * (coop: the Tank, the Warrior, you the Mage and the Healer; else you the Mage with a Bear, a Wolf and an Owl), two
     * losses allowed as the simulator plays it. The first question is the first stage's doors.
     */
    static String startRun(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, long seed, boolean coop) {
        if (Battles.get(player.getUuid()) != null) return "You are in a fight already (/rpg stop ends it).";
        Rules k = Rules.play();
        RulesData data = RulesData.defaults();
        List<UnitDef> heroes = new ArrayList<>(), allies = new ArrayList<>();
        if (coop) {
            for (String n : new String[]{"Tank", "Warrior", "Mage", "Healer"}) heroes.add(data.hero(n));
        } else {
            heroes.add(data.hero("Mage"));
            for (String n : new String[]{"Bear", "Wolf", "Owl"}) allies.add(data.ally(n));
        }
        Run run = new Run(k, data, heroes, allies, new Rng(seed), RUN_LOSSES);
        // the run's first question by stage.json's firstQuestion: 0 never; 1 only "start as" (0.2.0 and 0.2.1: with the
        // cards no style is offered mid-run, so this is the way into a subclass); 2 class, start as and companions
        // (shipped since 0.3.0, when each class alone was measured to the Mage's clear rate with each company)
        Road road = Road.first(run, unlocked(plugin, player.getUuid()), (int) plugin.look().num("firstQuestion", 1));
        Profiles.begins(plugin, player.getUuid(), roadKey(seed));
        return start(plugin, store, ref, player, world, seed, coop, null, road, null);
    }

    /** The styles a player's profile has unlocked, for the run's first question. */
    static java.util.Set<UnitDef.Style> unlocked(RpgPlugin plugin, java.util.UUID player) {
        java.util.Set<UnitDef.Style> out = java.util.EnumSet.noneOf(UnitDef.Style.class);
        if (Hotbars.dir == null) return out;
        for (String w : Profiles.load(plugin, player).styles()) {
            for (UnitDef.Style st : UnitDef.Style.values()) if (st.word.equals(w)) out.add(st);
        }
        return out;
    }

    /** The loss with this number ends a run, as the simulator plays it (Run's failsAllowed). */
    static final int RUN_LOSSES = 2;

    /** A saved run, laid where the player stands and going on from the question it was saved at (RunSaves). */
    static String continueRun(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, RunSaves.Saved saved) {
        return start(plugin, store, ref, player, world, saved.seed(), saved.coop(), null, saved.road(), null);
    }

    private static String start(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, long seed, boolean coop,
                                Unit.Affix elite, Road road, String against) {
        return start(plugin, store, ref, player, world, seed, coop, elite, road, against, null);
    }

    private static String start(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, long seed, boolean coop,
                                Unit.Affix elite, Road road, String against, List<String> reelOf) {
        return start(plugin, store, ref, player, world, seed, coop, elite, road, against, reelOf, null);
    }

    private static String start(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, long seed, boolean coop,
                                Unit.Affix elite, Road road, String against, List<String> reelOf, List<Takes.Take> film) {
        if (Battles.get(player.getUuid()) != null) return "You are in a fight already (/rpg stop ends it).";
        if (Journeys.get(player.getUuid()) != null) return "You are on a journey: /rpg journey back goes home first.";
        String away = Journeys.away(player.getUuid());
        if (away != null) return away;
        TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
        if (tc == null) return "Could not find where you stand.";
        Look look = plugin.look();
        Vector3d feet = new Vector3d(tc.getPosition());
        double yaw = tc.getRotation().yaw();
        HeadRotation head = store.getComponent(ref, HeadRotation.getComponentType());
        if (head != null) yaw = head.getRotation().yaw();
        yaw = Math.round(yaw / (Math.PI / 4)) * (Math.PI / 4);          // square to the world's eight directions
        // two fights never stand one inside the other (review F8): the ground each may use is a square round the feet
        ArenaBox box = ArenaBox.around(world.getName(), feet.x, feet.z);
        List<ArenaBox> running = new ArrayList<>();
        for (Battle o : Battles.all()) if (o.box != null) running.add(o.box);
        if (ArenaBox.firstCrossed(box, running) != null) {
            return "Another fight stands too near: move at least " + (int) (2 * ArenaBox.REACH) + " blocks from it and try again.";
        }
        Battle b = new Battle(plugin, world, player, feet, yaw, look, seed, coop, elite, road);
        b.box = box;
        b.against = against;
        b.reelOf = reelOf;
        if (film != null) {
            b.film = new java.util.ArrayDeque<>(film);
            b.k.set("GROWTH", 2);
            if (film.get(0).names() != null) b.k.lay("foes");       // (/rpg check 21 foes) the plates say tricks and wounds
        }
        String why;
        try {
            why = b.setUp(store, ref);
        } catch (RuntimeException e) {
            // whatever went wrong, nothing of a fight that did not start stays behind: tearDown takes its units away
            // and gives back the camera, the hotbar and the game's own interface
            plugin.info("a fight for %s could not be set up: %s", player.getUsername(), e);
            Quiet.once("setting a fight up", e);
            why = "The fight could not start (" + e.getClass().getSimpleName() + "). The server log says more; nothing was left behind.";
        }
        if (why != null) {
            b.tearDown(store);
            return why;
        }
        Battles.put(b);
        return null;
    }

    /**
     * The fight a journey has met (Journey's step FIGHT): on the ground round middle, the band facing yaw, with the bodies
     * that already stand there. They walk to their seats while the camera leaves the player's eyes for the shot; when it
     * is over everything is the journey's again (handBack). Null if it plays, or why it cannot.
     */
    static String onFoot(OnFoot o, Store<EntityStore> store, Vector3d middle, double yaw) {
        Battle b = new Battle(o.plugin, o.world, o.player, middle, yaw, o.look, o.seed, true, null, null, o);
        b.middleAt = new Vector3d(middle);
        b.box = ArenaBox.around(o.world.getName(), middle.x, middle.z);
        b.runStarted = o.started;
        b.hud = o.hud;
        for (BattleUnit u : o.band.members) {
            u.yaw = (float) yaw;
            b.party.add(u);
            b.byUnit.put(u.unit, u);
        }
        b.arm(store, o.player.getReference());
        Battles.put(b);
        try {
            b.beginFight(store, System.currentTimeMillis());
        } catch (RuntimeException e) {
            Quiet.once("starting a fight on foot", e);
            b.letGo(store);
            return "The fight could not start (" + e.getClass().getSimpleName() + ")";
        }
        return b.state == State.DONE ? "The fight could not start" : null;
    }

    /** The first words of a fight met on the road, on its own ribbon: who strikes first, and what that did. Not where somebody makes an entrance, who has a title of their own. */
    void opens(String said) {
        if (said == null || said.isBlank() || hud == null) return;
        String[] s = said.trim().split("(?<=[.!?])\\s+", 2);
        long now = System.currentTimeMillis(), from = now + 250;
        runners.add(t -> {
            if (t < from || meeting(t)) return true;
            if (state != State.DONE && !entrance()) PanelCue.ribbon(this, null, s[0], s.length > 1 ? s[1] : null, t, 2600);
            return false;
        });
    }

    /** Whether somebody makes an entrance in the beginning of this fight. */
    private boolean entrance() {
        Unit star = fight == null ? null : Moments.starOf(fight.foes);
        return star != null && !options.seen.contains(Moments.key(star, Moments.ENTERS));
    }

    /** Whether an enemy he has never met is being shown to him, or will be before the first round: the panels are away until then. */
    private boolean meeting(long now) {
        if (state != State.PLAYING || playing == null) return false;
        for (Beat x : playing.beats) if (x.once != null && x.once.endsWith("/" + Moments.MEETS) && now < segmentStart + x.end()) return true;
        return false;
    }

    /** The journey ends while this fight of it still plays. */
    void drop(Store<EntityStore> store) {
        if (state != State.DONE) letGo(store);
    }

    /** What still runs of the fight goes, and the enemies' bodies with it; the band, the camera and the interface are the journey's. */
    private void letGo(Store<EntityStore> store) {
        state = State.DONE;
        if (fight != null) fight.close();       // (GROWTH)
        Battles.remove(this);
        long over = System.currentTimeMillis();
        for (BattleUnit u : party) if (u.spark != null && u.spark.there() && foot != null) {        // (they are helped up: what burned over them goes up)
            foot.runners.add(u.spark);
            runners.remove(u.spark);
            Fallen.rises(u, over);
        }
        for (Runner r : runners) {
            if (foot != null && r instanceof PieceCue p && p.keep && p.look.stays() && p.there()) {       // the band's standard goes on standing while he walks on (beside his way: OnFoot.looksOn)
                foot.runners.add(p);
                continue;
            }
            try {
                r.drop();
            } catch (RuntimeException e) {
                Quiet.once("dropping a running cue", e);
            }
        }
        runners.clear();
        OnFoot.piece("a scene's end", () -> SceneCue.handOver(this));
        OnFoot.piece("giving the time back", () -> timeRuns(System.currentTimeMillis()));
        for (BattleUnit u : foes) {
            if (u.live()) {
                try {
                    store.removeEntity(u.ref, RemoveReason.REMOVE);
                } catch (RuntimeException e) {
                    Quiet.once("removing an enemy after a fight on foot", e);
                }
            }
            u.ref = null;
        }
        Ref<EntityStore> me = player.getReference();
        Hands.giveBack(store, me, id);              // the road has a weapon of its own for him (OnFoot.arm)
        for (BattleUnit u : party) {
            u.madeWay = false;
            if (u.pos.distanceSquared(u.seat) < 1e-4) continue;
            u.pos.set(u.seat);
            u.yaw = (float) facing;             // (after a won scene they looked into its lens)
            if (u.player) placeFacing(store, me, u.seat, u.yaw);
            else if (u.live()) {
                TransformComponent tc = store.getComponent(u.ref, TransformComponent.getComponentType());
                if (tc != null) tc.setPosition(u.origin(u.seat));
                turn(store, u.ref, u.yaw);
                pose(store, u.ref, false);
            }
        }
    }

    /** The fight's level: the P2 fight's, a stage of act 1 by the d20 rules' own plan. */
    static final int LEVEL = 3;

    /** The first normal stage of a run at this level (its enemies are made for it), or the first stage of all. */
    static dev.fragment.rpg.rules.Stage stageAt(Rules k, int level) {
        List<dev.fragment.rpg.rules.Stage> plan = Run.plan(k);
        for (dev.fragment.rpg.rules.Stage st : plan) {
            if (st.level == level && st.kind == dev.fragment.rpg.rules.Stage.Kind.NORMAL) return st;
        }
        return plan.get(0);
    }

    /** The party member the player plays: the Mage, the hero whose model is the player's own; else the first. */
    static int playerSeat(List<Unit> party) {
        for (int i = 0; i < party.size(); i++) if (party.get(i).hero && party.get(i).def.name.equals("Mage")) return i;
        return 0;
    }

    /** /rpg fight brute, or chieftain: from the seed on, the first whose opening round shows the boss's wound-up blow. */
    static String start(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, long seed, String against) {
        long from = woundUp(against, seed);
        return start(plugin, store, ref, player, world, from >= 0 ? from : seed, false, null, null, against);
    }

    /** The first seed from this one whose fight against this boss waits for its first order with the boss's blow wound up; -1 for none near. */
    static long woundUp(String against, long seed) {
        Rules k = Rules.play();
        RulesData data = RulesData.defaults();
        dev.fragment.rpg.rules.Stage here = stageAt(k, LEVEL);
        for (long s = seed; s < seed + 200; s++) {
            Unit boss = Unit.enemy(k, data.enemy(against), here, k.NORMAL, false, 1);
            List<Unit> foes = List.of(boss, Unit.enemy(k, data.enemy(against.equals(Unit.BRUTE) ? "Zombie" : "Wolf"), here, k.NORMAL, false, 1));
            Fight f = new Fight(k, data, List.of(Unit.hero(k, data.hero("Mage"), LEVEL), Unit.ally(k, data.ally("Bear"), LEVEL)), foes, new Rng(s), new Supplies(1),
                    new dev.fragment.rpg.rules.FightLog() { });
            boss.burstDue = against.equals(Unit.BRUTE);
            f.advance();
            f.close();                      // (GROWTH) a fight that is left ends its thread
            if (dev.fragment.rpg.rules.Intent.omenOf(boss) != null) return s;
        }
        return -1;
    }

    private String setUp(Store<EntityStore> store, Ref<EntityStore> ref) {
        startedAt = System.currentTimeMillis();
        List<Unit> heroes = new ArrayList<>();
        String[] foesNamed;
        if (film != null) {         // evolutions on film: each take has its own band and its own enemies
            take = film.removeFirst();
            heroes.addAll(castOf(k, data, take, false));
            foesNamed = new String[0];
        } else if (road != null) {   // a run: its own party, and no enemy until a door is taken
            heroes.addAll(road.run().party);
            foesNamed = new String[0];
        } else if (coop) {         // the d20 rules' four classes, each power and reaction in play; the Mage is you
            for (String name : new String[]{"Mage", "Tank", "Warrior", "Healer"}) heroes.add(Unit.hero(k, data.hero(name), LEVEL));
            foesNamed = new String[]{"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"};
        } else {
            heroes.add(Unit.hero(k, data.hero("Mage"), LEVEL));
            heroes.add(Unit.ally(k, data.ally("Bear"), LEVEL));
            foesNamed = new String[]{"Wolf", "Skeleton Archer", "Trork Warrior"};
        }
        if (against != null) foesNamed = new String[]{against, against.equals(Unit.BRUTE) ? "Zombie" : "Wolf"};
        if (reelOf != null) foesNamed = against.equals(Unit.BRUTE) ? new String[]{against, "Zombie", "Zombie"} : new String[]{against, "Trork Warrior", "Trork Doctor Witch"};
        int heroCount = 0;
        for (Unit u : heroes) if (u.hero) heroCount++;
        List<Unit> enemies = new ArrayList<>();
        dev.fragment.rpg.rules.Stage here = stageAt(k, LEVEL);
        for (String name : foesNamed) enemies.add(Unit.enemy(k, data.enemy(name), here, k.NORMAL, false, heroCount));
        if (take != null) enemies.addAll(there(castOf(k, data, take, true)));
        if (elite != null) {            // one enemy an elite, as a run's door makes one: the affix, then whom, from the seed
            dev.fragment.rpg.rules.Run.affix(k, enemies, new dev.fragment.rpg.rules.Rng(seed ^ 0x5EEDE11EL), elite.ordinal() + 1);
        }
        int mine = take != null ? 0 : playerSeat(heroes);
        for (int i = 0; i < heroes.size(); i++) {
            Unit u = heroes.get(i);
            boolean me = i == mine;
            // a hero no player plays is one of the band, picked by the run's seed; a class with nobody has the stand-in
            Heroes.Person who = me || !u.hero ? null : look.heroes.pick(u.name, seed, step(heroes));
            Look.UnitLook l = me ? look.player : who != null ? who.look() : look.unit(u.name);
            if (l == null && u.hero) l = look.standInLook(u.name);
            if (l == null) return "clips.json has no look for " + u.name + ".";
            // each stands where the player does until the formation is worked out (lay): a creature's size is known
            // only once the game has spawned it
            BattleUnit bu = new BattleUnit(u, me, l, feet, (float) facing);
            bu.person = who;
            if (me) bu.ref = ref;
            party.add(bu);
            byUnit.put(u, bu);
        }
        for (int i = 0; i < enemies.size(); i++) {
            Unit u = enemies.get(i);
            Look.UnitLook l = look.unit(u.name);
            if (l == null) return "clips.json has no look for " + u.name + ".";
            BattleUnit bu = new BattleUnit(u, false, l, feet, (float) (facing + Math.PI));
            foes.add(bu);
            byUnit.put(u, bu);
        }
        for (BattleUnit u : all()) {
            if (u.player) continue;
            if (!bringInOr(look, store, u)) return "Could not bring in " + u.unit.name + " (its role " + u.look.role() + " did not spawn).";
        }
        lay(store);
        String seat = seated();
        if (seat != null) return seat;
        remembers();
        for (BattleUnit u : all()) {
            if (u.player) continue;
            TransformComponent tc = store.getComponent(u.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(u.origin(u.seat));
            if (u.unit.side == Unit.ENEMIES) enter(u, System.currentTimeMillis() + 300);
            else settleSoon(u);
        }
        camera.lens((float) look.fov());
        if (look.lightHour() > 0) {
            try {
                Light.hold(store, player, look.lightHour());
                lit = true;
            } catch (RuntimeException e) {
                Quiet.once("lighting the fight", e);
            }
        }
        Player p = store.getComponent(ref, Player.getComponentType());
        if (p == null) return "Could not find you as a player.";
        hotbarTaken = Hotbars.take(store, ref, player);
        if (!hotbarTaken) return "Could not keep your hotbar safe, so the fight did not start.";
        arm(store, ref);
        HudManager hm = p.getHudManager();
        savedHud = EnumSet.noneOf(HudComponent.class);
        savedHud.addAll(hm.getVisibleHudComponents());
        Screens.taken(id, savedHud);
        hm.hideHudComponents(player, HIDDEN);
        hud = new BattleHud(player, kit, road != null && look.pages());        // the pages are the road's: a single fight has none (one on foot plays on the journey's HUD)
        hm.addCustomHud(player, hud);
        UICommandBuilder cmd = new UICommandBuilder();
        for (int i = 0; i < BattleHud.PARTY_ROWS; i++) {
            BattleUnit u = i < party.size() ? party.get(i) : null;
            if (u == null) {
                BattleHud.partyRow(cmd, kit, i, party.size(), false, false, false, null, false, look.pics());
                continue;
            }
            BattleHud.partyRow(cmd, kit, i, party.size(), true, false, u.player, face(u), u.unit.sig != null, look.pics());
            partyBars(cmd, i, u);
        }
        drawRail(cmd);                                              // nothing of it shows until the first round is called
        drawFoes(cmd);
        BattleHud.barShown(cmd, false);
        BattleHud.cardShown(cmd, false);
        dice.away();
        Moment.none(cmd);
        Title.none(cmd);
        BattleHud.ribbon(cmd, kit, null, null, null);
        hud.send(cmd);
        // the camera starts in front of the eyes and glides out to the battle
        camera.launch(new Vector3d(feet).add(0, 1.6, 0), arena.partyYaw);
        Compat.after(world, () -> {
            if (state != State.DONE) CameraCue.overview(this, look.camera().get("glide").getAsFloat());
        }, 120);
        if (road != null) {             // a run starts on the road: the first stage's doors
            plugin.info("run %s for %s: seed %d, %s, %d stages", Long.toHexString(startedAt), player.getUsername(), seed,
                    coop ? "four heroes" : "a hero and three allies", road.run().stages.size());
            toRoad(System.currentTimeMillis() + 900);
            return null;
        }
        List<Unit> rulesParty = new ArrayList<>(), rulesFoes = new ArrayList<>();
        for (BattleUnit u : party) rulesParty.add(u.unit);
        for (BattleUnit u : foes) rulesFoes.add(u.unit);
        stage = new StagePlayer(k, actions, clips(), options);
        fight = new Fight(k, data, rulesParty, rulesFoes, new Rng(seed), supplies, take != null ? new Tee() : Voices.hears(this, new Tee()));     // voice (nobody talks over a film)
        if (Unit.BRUTE.equals(against)) rulesFoes.get(0).burstDue = true;       // his first showing is the Burst
        if (take == null) Voices.opens(this);       // voice
        stage.watch(fight.party, fight.foes);
        if (k.GROWTH != 0) forms();                 // it sees every body as it came in: one of them may stand up again as a friend
        apart();
        String elites = "";
        for (BattleUnit u : foes) if (u.unit.affix != null) elites += ", " + BattleUnit.affix(u.unit.affix).toLowerCase(java.util.Locale.ROOT) + " " + u.unit.name;
        plugin.info("fight %s for %s: seed %d%s%s", Long.toHexString(startedAt), player.getUsername(), seed, coop ? ", coop" : "", elites);
        if (take != null) {
            rolls(System.currentTimeMillis() + 1700);           // its enemies have run in by then
            return null;
        }
        if (reelOf != null) {
            reel = new java.util.ArrayDeque<>(stage.reel(reelOf));
            if (reel.isEmpty()) return "Say which: enters, meets, told, half, falls, won, lost, opens.";
            play(reel.removeFirst(), System.currentTimeMillis() + 500);
            return null;
        }
        fight.advance();
        play(stage.take(), System.currentTimeMillis() + 500);
        return null;
    }

    /** The player's own hero holds its class's weapon (Hands), and the camera shows what is in the hand. */
    private boolean armed;

    /** The step of what the band holds and wears (Heroes.step): the land's on a journey, elsewhere the act's a party of this level would be in. */
    private int step() {
        return foot != null ? foot.step() : step(party.stream().map(u -> u.unit).toList());
    }

    private int step(List<Unit> heroes) {
        int level = heroes.stream().mapToInt(u -> u.level).max().orElse(1);
        return look.heroes.step(Run.plan(k).stream().filter(s -> s.level <= level).mapToInt(s -> s.act).max().orElse(1));
    }

    /** Puts the class's weapon into the player's hand for as long as the fight lasts; where there is none for it the hand stays empty. */
    private void arm(Store<EntityStore> store, Ref<EntityStore> me) {
        armed = false;
        for (BattleUnit u : party) {
            List<String> hands = u.player && u.unit.hero ? Hands.of(look.heroes, u.unit.def.name, step()) : null;
            if (hands != null) armed = Hands.arm(store, me, id, hands.get(0), hands.size() > 1 ? hands.get(1) : null);
        }
        camera.armed = armed || foot != null;       // on the road he has the road's weapon in it
    }

    /** The clips of a fight: the band's own, and for the hero the player's character is, its class's with its weapon in the hand, or by hand. */
    private dev.fragment.rpg.stage.Clips clips() {
        dev.fragment.rpg.stage.Clips all = dev.fragment.rpg.stage.Clips.defaults();
        for (BattleUnit u : party) if (u.player && u.unit.hero) return armed ? all.armed(u.unit.def.name) : all.barehanded(u.unit.def.name);
        return all;
    }

    /** No two of the band stand alike: whoever would stand as another does takes a stance of its own (stage.Idles.apart). */
    private void apart() {
        dev.fragment.rpg.stage.Clips clips = dev.fragment.rpg.stage.Clips.defaults();
        Map<Unit, String> idle = new java.util.LinkedHashMap<>();
        Map<Unit, List<String>> may = new IdentityHashMap<>();
        Set<Unit> own = java.util.Collections.newSetFromMap(new IdentityHashMap<>());
        for (BattleUnit u : party) {
            String as = u.player ? armed ? Hands.idle(Hands.of(look.heroes, u.unit.def.name, step()).get(0)) : null : u.person == null ? null : u.person.idle();
            if (as == null) continue;               // an ally, a stand-in, bare hands: nobody else stands so
            idle.put(u.unit, as);
            if (u.player) own.add(u.unit);
            else may.put(u.unit, clips.choice(u.unit, "stand").stream().map(dev.fragment.rpg.stage.Clips.Clip::name).toList());
        }
        stage.stand(Idles.apart(idle, own, may));
    }

    /** The fight's listener: the stage player, and the round's order kept for the turn strip. */
    private final class Tee implements FightLog {
        @Override
        public void begins(List<Unit> order, boolean ambush) {
            stage.begins(order, ambush);
        }

        @Override
        public void round(int number) {
            stage.round(number);
            orders.put(number, fight.orderOf(number));
        }

        @Override
        public void shows(Unit enemy, Intent intent) {
            stage.shows(enemy, intent);
        }

        @Override
        public void turn(Unit unit, boolean first) {
            stage.turn(unit, first);
        }

        @Override
        public void regenerates(Unit unit) {
            stage.regenerates(unit);
        }

        @Override
        public void burn(Unit unit, int damage) {
            stage.burn(unit, damage);
        }

        @Override
        public void cowers(Unit unit) {
            stage.cowers(unit);
        }

        @Override
        public void potion(Unit member) {
            stage.potion(member);
        }

        @Override
        public void power(Unit member, UnitDef.Power power) {
            stage.power(member, power);
        }

        @Override
        public void guard(Unit member) {
            stage.guard(member);
        }

        @Override
        public void action(Unit actor, Skill skill, Unit target) {
            stage.action(actor, skill, target);
        }

        @Override
        public void rolled(Roll roll) {
            stage.rolled(roll);
        }

        @Override
        public void miss(Roll roll, Roll.Reading reading) {
            stage.miss(roll, reading);
        }

        @Override
        public void hit(Roll roll, Roll.Reading reading, int damage, double soaked, boolean sidestepped) {
            stage.hit(roll, reading, damage, soaked, sidestepped);
        }

        @Override
        public void hit(Roll roll, Roll.Reading reading, int damage, double soaked, boolean sidestepped, boolean smitten) {
            stage.hit(roll, reading, damage, soaked, sidestepped, smitten);
        }

        @Override
        public void hit(Roll roll, Roll.Reading r, int damage, double soaked, boolean sidestepped, boolean smitten, boolean paintedCrit,
                        double more, boolean reactedCrit, boolean guarded) {
            stage.hit(roll, r, damage, soaked, sidestepped, smitten, paintedCrit, more, reactedCrit, guarded);
        }

        @Override
        public void frozen(Roll roll) {
            stage.frozen(roll);
        }

        @Override
        public void placed(Unit seer, int die, Unit enemy, Intent shown) {
            stage.placed(seer, die, enemy, shown);
        }

        @Override
        public void spreads(Unit from, Unit to) {
            stage.spreads(from, to);
        }

        @Override
        public void byFace(Unit caster, Unit target, Skill.Keyword keyword, int face) {
            stage.byFace(caster, target, keyword, face);
        }

        @Override
        public void held(Roll roll, Roll.Reading reading, boolean cowers) {
            stage.held(roll, reading, cowers);
        }

        @Override
        public void keyword(Unit target, Skill.Keyword keyword, boolean applied) {
            stage.keyword(target, keyword, applied);
        }

        @Override
        public void numbed(Unit member) {
            stage.numbed(member);
        }

        @Override
        public void standsBack(Unit unit) {
            stage.standsBack(unit);
        }

        @Override
        public void vigil(Unit healer, Unit member, int amount) {
            stage.vigil(healer, member, amount);
        }

        @Override
        public void afterglow(Unit mage, Unit target, int damage) {
            stage.afterglow(mage, target, damage);
        }

        // (R5) a card's Afterglow with its name, a card's Burn tick with its number, a mark a card lifted
        @Override
        public void afterglow(Unit mage, Unit target, int damage, String card) {
            stage.afterglow(mage, target, damage, card);
        }

        @Override
        public void ticked(Unit holder, String card, Unit target, int damage) {
            stage.ticked(holder, card, target, damage);
        }

        @Override
        public void unmarked(Unit holder, String card, Unit target) {
            stage.unmarked(holder, card, target);
        }

        @Override
        public void payback(Unit warrior, Unit attacker) {
            stage.payback(warrior, attacker);
        }

        // (R4) Every event the stage player tells is forwarded (TeeTest holds it): until R4 the ones below reached the
        // stage in the tests, which listen with the stage player itself, and never in the game.

        @Override
        public void freeStrike(Unit striker, String card) {
            stage.freeStrike(striker, card);
        }

        @Override
        public void followShot(Unit ranger) {
            stage.followShot(ranger);
        }

        @Override
        public void quarry(Unit ranger, Skill skill, Unit target) {
            stage.quarry(ranger, skill, target);
        }

        @Override
        public void steady(Unit ranger) {
            stage.steady(ranger);
        }

        @Override
        public void killDraw(Unit ranger, double back) {
            stage.killDraw(ranger, back);
        }

        // (R6) the Skald's: a Refrain (and S1's d4), a Verse her hit fed, War Chant, Anthem and Encore
        @Override
        public void refrainAgain(Unit skald, int die, boolean stands, int left) {
            stage.refrainAgain(skald, die, stands, left);
        }

        @Override
        public void refrain(Unit skald, int d4, boolean hit, int left) {
            stage.refrain(skald, d4, hit, left);
        }

        @Override
        public void verseFed(Unit skald, int verses) {
            stage.verseFed(skald, verses);
        }

        @Override
        public void verses(Unit skald, String what, int verses) {
            stage.verses(skald, what, verses);
        }

        @Override
        public void omenBroken(Unit enemy, Intent omen) {
            stage.omenBroken(enemy, omen);
        }

        @Override
        public void bloats(Unit brute) {
            stage.bloats(brute);
        }

        @Override
        public void omenFizzles(Unit enemy, Intent omen) {
            stage.omenFizzles(enemy, omen);
        }

        @Override
        public void windsUp(Unit enemy, Intent omen) {
            stage.windsUp(enemy, omen);
        }

        @Override
        public void chants(Unit witch, Skill chant) {
            stage.chants(witch, chant);
        }

        @Override
        public void chantCut(Unit witch, Skill chant) {
            stage.chantCut(witch, chant);
        }

        @Override
        public void tricked(dev.fragment.rpg.rules.foes.Tricked e) {
            stage.tricked(e);
        }

        @Override
        public void painted(Unit holder, String card, String what) {
            stage.painted(holder, card, what);
        }

        @Override
        public void skips(Unit unit) {
            stage.skips(unit);
        }

        @Override
        public void reaction(dev.fragment.rpg.rules.React rx, String laid, Unit striker, Unit target) {
            stage.reaction(rx, laid, striker, target);
        }

        @Override
        public void element(Unit attacker, Unit target, int w) {
            stage.element(attacker, target, w);
        }

        @Override
        public void burst(Unit target, int damage) {
            stage.burst(target, damage);
        }

        @Override
        public void dazzled(Unit target) {
            stage.dazzled(target);
        }

        @Override
        public void fell(Unit unit) {
            stage.fell(unit);
        }

        @Override
        public void vengeance(Unit dying, Unit killer, int damage) {
            stage.vengeance(dying, killer, damage);
        }

        @Override
        public void split(Unit dying, List<Unit> left) {
            stage.split(dying, left);
            plugin.info("fight %s: the %s splits in two", Long.toHexString(startedAt), dying.name);
        }

        @Override
        public void stoodUp(Unit member) {
            stage.stoodUp(member);
        }

        @Override
        public void heal(Unit member, Skill skill, int amount) {
            stage.heal(member, skill, amount);
        }

        @Override
        public void shield(Unit member, Skill skill, Unit target) {
            stage.shield(member, skill, target);
        }

        @Override
        public void used(Unit unit, Skill skill) {
            stage.used(unit, skill);
        }

        @Override
        public void enemyHeal(Unit enemy, Skill skill, Unit target) {
            stage.enemyHeal(enemy, skill, target);
        }

        @Override
        public void grew(dev.fragment.rpg.rules.growth.Grew e) {
            stage.grew(e);
        }

        @Override
        public void ended(boolean win) {
            stage.ended(win);
        }
    }

    /** The middle nearest to the one given round which every seat has ground under it and nothing in it; the one given if none within three blocks has. */
    private Vector3d clearMiddle(List<Stage.Seat> seats, double fx, double fz, double rx, double rz) {
        List<int[]> tries = new ArrayList<>();
        for (int f = -3; f <= 3; f++) for (int r = -3; r <= 3; r++) tries.add(new int[]{f, r});
        tries.sort(java.util.Comparator.comparingInt(t -> t[0] * t[0] + t[1] * t[1]));
        for (int[] t : tries) {
            Vector3d m = new Vector3d(middleAt.x + fx * t[0] + rx * t[1], middleAt.y, middleAt.z + fz * t[0] + rz * t[1]);
            boolean ok = true;
            for (Stage.Seat s : seats) {
                double x = m.x + fx * s.f() + rx * s.r(), z = m.z + fz * s.f() + rz * s.r();
                ok &= Feet.stands(world, x, m.y, z);
                if (!ok) break;
            }
            if (!ok) continue;
            if (t[0] != 0 || t[1] != 0) plugin.info("the fight stands %d ahead and %d to the right of its place, where every seat is free", t[0], t[1]);
            return m;
        }
        return middleAt;
    }

    private static List<Stage.Size> sizes(Store<EntityStore> store, List<BattleUnit> units) {
        List<Stage.Size> out = new ArrayList<>();
        for (BattleUnit u : units) out.add(u.look.box().scaled(u.player ? 1 : Lineup.scale(store, u.ref)));
        return out;
    }

    private static List<Boolean> backs(List<BattleUnit> units) {
        List<Boolean> out = new ArrayList<>();
        for (BattleUnit u : units) out.add(u.unit.rank == UnitDef.Rank.BACK);
        return out;
    }

    /** Where the plates of these enemies lie on the screen at their largest. */
    private static Stage.Corner corner(Kit kit, List<BattleUnit> foes) {
        List<Unit> all = new ArrayList<>();
        for (BattleUnit u : foes) all.add(u.unit);
        return BattleHud.corner(Moments.starOf(all) != null, foes.size());
    }

    /** A band and those who wait for it on the road: how they will stand is worked out before they meet. */
    static void foresee(Look look, Kit kit, Store<EntityStore> store, List<BattleUnit> band, List<BattleUnit> foes) {
        List<Double> threat = new ArrayList<>();
        for (BattleUnit u : band) threat.add(u.unit.def.threat);
        Lineup.ahead(look, sizes(store, band), backs(band), threat, sizes(store, foes), backs(foes), corner(kit, foes));
    }

    /**
     * Works the formation out for the units that are there, each at the size the game gave it, and gives every unit
     * its seat; the arena and the overview shot come with it (Lineup, Stage). The player is not moved.
     */
    private void lay(Store<EntityStore> store) {
        List<Stage.Size> mine = sizes(store, party), theirs = sizes(store, foes);
        List<Boolean> mineBack = backs(party), theirsBack = backs(foes);
        List<Double> threat = new ArrayList<>();
        int hero = 0;
        for (int i = 0; i < party.size(); i++) {
            threat.add(party.get(i).unit.def.threat);
            if (party.get(i).player) hero = i;
        }
        Stage.Corner corner = corner(kit, foes);
        if (middleAt != null) {         // on foot the middle is given: the hero's seat, which the lane is laid from, follows from it
            Lineup first = Lineup.lay(look, world, middleAt, facing, mine, mineBack, threat, hero, theirs, theirsBack, look.ranks(), corner);
            Stage.Seat h = first.party.get(hero);
            double fx = -Math.sin(facing), fz = -Math.cos(facing), rx = Math.cos(facing), rz = -Math.sin(facing);
            middleAt = clearMiddle(first.all(), fx, fz, rx, rz);
            feet.set(middleAt.x + fx * h.f() + rx * h.r(), middleAt.y, middleAt.z + fz * h.f() + rz * h.r());
        }
        // the d20 rules' two ranks, stood as Angel picked them on Dec 11 (stage.json seats.ranks: columns)
        Lineup l = Lineup.lay(look, world, feet, facing, mine, mineBack, threat, hero, theirs, theirsBack, look.ranks(), corner);
        lineup = l;
        arena = l.arena;
        overEye = l.eye;
        overAt = l.at;
        eyeLane = l.shot.eye().clone();
        for (int i = 0; i < party.size(); i++) seat(party.get(i), l.party.get(i), arena.partySeats);
        for (int i = 0; i < foes.size(); i++) seat(foes.get(i), l.enemies.get(i), arena.enemySeats);
        StringBuilder line = new StringBuilder();
        for (BattleUnit u : all()) line.append(String.format(" %s %.2f %.2f", u.unit.name, u.place.f(), u.place.r()));
        plugin.info("formation (f r):%s; eye %.1f %.1f %.1f, %.2f times back, lens %.0f", line, l.shot.eye()[0], l.shot.eye()[1], l.shot.eye()[2], l.shot.back(), look.fov());
    }

    /**
     * One of the two a splitting elite leaves comes in where the elite fell (MOVE arrive, 0.1.34): spawned at its
     * place, held and dressed as every unit is, facing the party. The enemies' side stands again a tick later, once
     * both of a split are in (regroup), so the two arrive in one move.
     */
    void arrive(Unit child, Unit from, int ms, long now) {
        arrive(child, from, ms, now, null);
    }

    /** ... or, by how it comes (tricks.json "comes"): seat, it is there in its own seat (it grows out of the ground there); runs, it runs in from behind its side. */
    void arrive(Unit child, Unit from, int ms, long now, String how) {
        if (child == null) return;
        BattleUnit known = byUnit.get(child);
        Vector3d lay = null;
        if (known != null) {
            if (!known.fallen) return;                      // it stands
            lay = new Vector3d(known.pos);                  // it rises where it lies
            if (known.live()) store().removeEntity(known.ref, RemoveReason.REMOVE);         // (FOES) one that fell is called back: a new body for the old
            known.ref = null;
            known.removeAt = -1;
            known.dies = false;
            foes.remove(known);
            byUnit.remove(child);
        }
        BattleUnit elite = of(from);
        Vector3d at = lay != null ? lay : elite != null ? new Vector3d(elite.pos) : new Vector3d(arena.middle);
        if (how != null) at.y = arena.middle.y - 8;                 // until its seat is known, a tick from now, it is nowhere to be seen
        BattleUnit bu = new BattleUnit(child, false, lookOf(look, child), at, (float) (facing + Math.PI));
        bu.place = elite != null ? elite.place : null;
        bu.comes = how;
        bu.plateShown = false;
        if (!bringInAny(look, store(), bu)) {           // without a body nobody could aim at it, and the fight would wait for its fall for ever
            Quiet.note("could not bring in " + child.name + " (its role " + bu.look.role() + " did not spawn)");
            return;
        }
        foes.add(bu);
        byUnit.put(child, bu);
        dev.fragment.rpg.stage.Clips.Clip rises = dev.fragment.rpg.stage.Clips.defaults().of(child, "spawn", null, 0);     // the client plays its Spawn by itself
        long up = rises == null || rises.longest() <= 0 ? SETTLE_MS : rises.longest();
        settleSoon(bu, up, up + 700);
        plugin.info("fight %s: %s comes in where the %s %s", Long.toHexString(startedAt), child.name, from == null ? "elite" : from.name, from == null || from.hp <= 0 ? "fell" : "stands");
        if (regroupMs >= 0) return;
        regroupMs = ms;
        runners.add(t -> {
            regroup(regroupMs, t);
            regroupMs = -1;
            return false;
        });
    }

    /** (FOES) How far behind its seat one that runs in is first seen, blocks. */
    private static final double COMES_FROM = 5;

    /** A regroup waiting for its tick, and how long its slide takes; -1 for none. */
    private int regroupMs = -1;

    /**
     * The enemies' side stands again with those that stand on it (0.1.34: a splitting elite fell and its two came in):
     * Stage works their seats out as it laid the fight, the party's seats kept (Lineup.again), and each slides to its
     * own over ms, facing the party when it is there; the overview is fitted to the new formation. A seat over a hole
     * cannot end a fight that is under way: it is noted, and the unit stands at the arena's height as every seat does.
     */
    void regroup(int ms, long now) {
        regroup(ms, now, java.util.Set.of());
    }

    /** ... but for those who come to their new seats on a way of their own (MoveCue.Way): their seats are given and they are left alone. */
    void regroup(int ms, long now, java.util.Set<BattleUnit> own) {
        regroup(ms, now, own, false);
    }

    /** How much nearer the eye must come for it to be worth their walk, of its distance to a whole formation. */
    static final double WORTH = 0.04;

    /** Some of them have fallen: those that are left stand in the middle of their side, if the picture comes nearer to everybody by it. */
    void closeUp(int ms, long now) {
        regroup(ms, now, java.util.Set.of(), true);
    }

    private void regroup(int ms, long now, java.util.Set<BattleUnit> own, boolean nearer) {
        if (lineup == null || arena == null) return;
        List<BattleUnit> standing = new ArrayList<>();
        List<Stage.Size> sizes = new ArrayList<>();
        List<Boolean> back = new ArrayList<>();
        List<Stage.Seat> was = new ArrayList<>();
        for (BattleUnit u : foes) {
            if (!u.live() || u.down || u.unit.hp <= 0 || u.removeAt >= 0) continue;
            standing.add(u);
            sizes.add(u.look.box().scaled(Lineup.scale(store(), u.ref)));
            back.add(u.row() == UnitDef.Rank.BACK);
            was.add(u.comes != null ? null : u.laid != null ? u.laid : u.place);
        }
        if (standing.isEmpty()) return;
        Lineup l = lineup.again(look, sizes, back, was, corner(kit, standing));
        if (nearer && l.shot.back() > lineup.shot.back() - WORTH) return;
        lineup = l;
        arena.enemySeats.clear();
        StringBuilder line = new StringBuilder();
        List<BattleUnit> moved = new ArrayList<>();
        for (int i = 0; i < standing.size(); i++) {
            BattleUnit u = standing.get(i);
            Stage.Seat s = l.enemies.get(i);
            u.seated(s);
            u.seat.set(arena.at(s.f(), s.r(), 0));
            u.seat.y = arena.middle.y;
            arena.enemySeats.add(new Vector3d(u.seat));
            String why = arena.floor(u.seat);
            if (why != null) Quiet.note("a regrouped seat of the " + u.unit.name + " " + why);
            Vector3d to = u.feet(u.seat, arena.middle.y);
            if (u.comes != null) {                          // (FOES) it comes in its own way: there in its seat, or from behind its side
                u.pos.set(to);
                if (u.comes.equals("runs")) u.pos.add(arena.fx * COMES_FROM, 0, arena.fz * COMES_FROM);
                u.comes = null;
                TransformComponent tc = store().getComponent(u.ref, TransformComponent.getComponentType());
                if (tc != null) tc.setPosition(u.origin(u.pos));
            }
            if (u.way != null || own.contains(u) || u.pos.distanceSquared(to) < 1e-4) continue;    // on a form's way it goes to its seat, or back to it, by itself
            Battle.pose(store(), u.ref, true);
            if (u.pos.distanceSquared(to) > 0.01) Battle.turn(store(), u.ref, Battle.yawToward(u.pos, to));
            MoveCue.slide(this, new MoveCue.Slide(this, u, new Vector3d(u.pos), to, now, Math.max(1, ms), false, true, null));
            moved.add(u);
            line.append(String.format(" %s %.2f %.2f", u.unit.name, s.f(), s.r()));
        }
        reframe();
        if (!moved.isEmpty()) runners.add(t -> {                // what burns or freezes the ground under one goes with it, once it is there
            if (t < now + ms) return true;
            if (state != State.DONE) for (BattleUnit u : moved) if (u.live() && !u.down) ground().stands(this, u, t);
            return false;
        });
        plugin.info("fight %s: the enemies stand again (f r):%s; eye %.1f %.1f %.1f", Long.toHexString(startedAt), line,
                l.shot.eye()[0], l.shot.eye()[1], l.shot.eye()[2]);
    }

    /**
     * Fits the overview again when one of the party falls or stands up: lying, a person is as long as it was tall,
     * and the shot that held it standing does not hold it lying (Lineup.shot). The camera takes the new shot with its
     * next cue that asks for the overview; stances are worked out from the eye that is then in use. Enemies that fall
     * are taken away, so only the party counts.
     */
    void reframe() {
        if (lineup == null || arena == null) return;
        List<Stage.Seat> was = new ArrayList<>(), is = new ArrayList<>(), more = new ArrayList<>();
        for (BattleUnit u : party) {
            if (!u.live() || u.place == null) continue;
            if (u.laid == null && !u.down) continue;
            was.add(u.laid != null ? u.laid : u.place);         // behind the enemies, or a giant: the shot holds it so
            is.add(u.down ? Stage.lying(u.place) : u.place);
        }
        if (k.FOES != 0) for (BattleUnit u : foes) {                // one that stands among the band is in the picture there
            if (!u.live() || u.place == null || u.way == null) continue;
            if (u.way.going.way.equals("crosses") && u.way.elsewhere()) more.add(u.place);      // the giant that has come over to us
            if (u.laid == null || !u.way.going.way.equals("among")) continue;
            was.add(u.laid);
            is.add(u.place);
        }
        Stage.Shot s = lineup.shot(look, was, is, more);
        overEye = arena.at(s.eye()[0], s.eye()[1], s.eye()[2]);
        overAt = arena.at(s.at()[0], s.at()[1], s.at()[2]);
        eyeLane = s.eye().clone();
    }

    private void seat(BattleUnit u, Stage.Seat s, List<Vector3d> seats) {
        u.place = s;
        u.seat.set(arena.at(s.f(), s.r(), 0));
        u.pos.set(u.seat);
        seats.add(new Vector3d(u.seat));
    }

    /**
     * Every unit's seat stands at the floor the player stands on: why the fight cannot stand here, or null. The seats
     * are at that floor's height (P2's arena had put each on whatever ground lay under it, a hole included).
     */
    private String seated() {
        for (BattleUnit u : all()) {
            if (u.player) continue;
            String why = arena.floor(u.seat);
            if (why != null) {
                double ahead = 0, mine = 0;
                for (BattleUnit o : all()) {
                    ahead = Math.max(ahead, o.place.f1());
                    if (o.player) mine = o.place.f();
                }
                return "This spot will not hold the fight: the seat of the " + u.unit.name + " " + why
                        + ". Stand where the ground is flat and clear for " + (int) Math.ceil(ahead - mine + 1) + " blocks ahead of you.";
            }
            u.seat.y = arena.middle.y;
            u.pos.y = arena.middle.y;
        }
        return null;
    }

    /** The hotbar slot the player's hand was on at the last tick; -1 before the first. */
    private int handSlot = -1;

    /**
     * A hero that has fallen stays down whatever key is pressed. Its lying pose is a clip on its Action slot, and the
     * client drops that clip when the hand changes to another hotbar slot: in the first fight on 0.1.5 the hero lay at 0
     * health for two rounds and stood up the moment 1 was pressed for the bear's Strike. So the pose is played again
     * when the slot changes, and twice more shortly after, for the client's own change of stance to have passed.
     */
    private void keepDown(Store<EntityStore> store, Ref<EntityStore> me, long now) {
        int s = Hotbars.activeSlot(store, me);
        if (s == handSlot) return;
        boolean first = handSlot < 0;
        handSlot = s;
        if (first) return;
        for (BattleUnit u : party) {
            if (!u.player || !u.down) continue;
            ClipCue.lie(this, u);
            for (long after : new long[]{250, 700}) {
                long at = now + after;
                runners.add(t -> {
                    if (t < at) return true;
                    if (u.down && u.live()) ClipCue.lie(this, u);
                    return false;
                });
            }
        }
    }

    /** Each round's order as the rules set it when it began; the strip takes it when that round's cue plays. */
    final Map<Integer, List<Unit>> orders = new java.util.HashMap<>();

    /** One of the party as a body to be: how it looks, the player's own character or somebody else; null for a unit nobody can stand for. */
    static BattleUnit member(Look look, Unit u, boolean me, long seed, int step, Vector3d at, float yaw) {
        Heroes.Person who = me || !u.hero ? null : look.heroes.pick(u.name, seed, step);
        Look.UnitLook l = me ? look.player : who != null ? who.look() : look.unit(u.name);
        if (l == null && u.hero) l = look.standInLook(u.name);
        if (l == null) return null;
        BattleUnit b = new BattleUnit(u, me, l, at, yaw);
        b.person = who;
        return b;
    }

    /** One of the party comes in as whoever it is, or as the stage's stand-in where that person cannot. */
    static boolean bringInOr(Look look, Store<EntityStore> store, BattleUnit u) {
        if (bringIn(store, u)) return true;
        if (u.person == null) return false;
        Quiet.note("the hero " + u.person.name() + " could not be brought in (role " + u.look.role() + "): a stand-in takes the seat");
        u.person = null;
        u.look = look.standInLook(u.unit.name);
        return bringIn(store, u);
    }

    /** How a creature looks; one that nobody has given a look has the stand-in's. */
    static Look.UnitLook lookOf(Look look, Unit u) {
        Look.UnitLook l = look.unit(u.name);
        if (l != null) return l;
        Quiet.note("clips.json has no look for " + u.name + ": a stand-in takes its place");
        return look.standInLook();
    }

    /** One of the enemies comes in as what it is. Where the game does not know it, somebody else's body takes its place, and the log names it: the fight, and the journey behind it, go on. */
    static boolean bringInAny(Look look, Store<EntityStore> store, BattleUnit u) {
        if (bringIn(store, u)) return true;
        String role = u.look.role();
        Heroes.Person one = look.heroes.pick("Warrior", 0);
        for (Look.UnitLook l : new Look.UnitLook[]{look.standInLook(), one == null ? null : one.look()}) {        // the last a body of our own, which no update of the game can take away
            if (l == null) continue;
            u.look = l;
            if (!bringIn(store, u)) continue;
            Quiet.note("no " + u.unit.name + " (role " + role + ") could be brought in: a stand-in (" + l.role() + ") takes its place");
            return true;
        }
        return false;
    }

    /** Spawns a unit's NPC at its seat and holds it: no AI, no saving, and health the shown numbers cannot use up. */
    private boolean spawn(Store<EntityStore> store, BattleUnit u) {
        return bringIn(store, u);
    }

    /** (Trials) So many bodies more are not taken by the world, as on ground that does not live yet. */
    static volatile int refused;

    static boolean bringIn(Store<EntityStore> store, BattleUnit u) {
        if (refused > 0) {
            refused--;
            return false;
        }
        Ref<EntityStore> ref;
        try {
            ref = spawnAs(store, u.look.role(), u.look.model(), u.look.scale(), u.origin(u.seat), new Rotation3f(0f, u.yaw, 0f));
        } catch (RuntimeException e) {
            Quiet.once("spawning " + u.look.role(), e);
            return false;
        }
        if (ref == null) return false;
        u.ref = ref;
        hold(store, ref);
        // the game's pointer is to pass through a fight's units, a click being read against the picture (Input.unitAt,
        // Input.plateAt). It does not: the game still names the creature under the pointer (0.1.44's log). Kept,
        // since nothing in a fight touches a unit, and the same is done for a prop and a bolt
        store.putComponent(ref, Intangible.getComponentType(), Intangible.INSTANCE);
        face(store, u);
        Nameplate plate = store.ensureAndGetComponent(ref, Nameplate.getComponentType());
        plate.setText(u.plate());
        return true;
    }

    /**
     * Spawns a creature of a role, wearing a model of ours if one is named (clips.json "model"; none: its role's own).
     * The model is given to the spawn itself (NPCPlugin.spawnEntity with a Model, 0.8.1: the holder gets that
     * ModelComponent before it is added, and RoleBuilderSystem keeps a model that is there), at a scale drawn as the
     * role's would be. Put on after the spawn (0.1.34, as the game's /model set does), the model reached the client
     * but its idle did not: the Ghoul kept its crawl until its first move changed its legs' state (seen Dec 12).
     */
    static Ref<EntityStore> spawnAs(Store<EntityStore> store, String role, String model, Vector3d at, Rotation3f rot) {
        return spawnAs(store, role, model, 0, at, rot);
    }

    /** The same, the model drawn at a size of our choosing (clips.json "scale"); 0: as the game would draw it. */
    static Ref<EntityStore> spawnAs(Store<EntityStore> store, String role, String model, double scale, Vector3d at, Rotation3f rot) {
        if (!Realm.lives(store, at)) return null;           // it would come back later, by itself and with nobody holding it
        NPCPlugin npc = NPCPlugin.get();
        if (model != null) {
            ModelAsset asset = ModelAsset.getAssetMap().getAsset(model);
            int index = npc.getIndex(role);
            if (asset != null && index >= 0) {
                Model m = Model.createScaledModel(asset, scale > 0 ? (float) scale : asset.generateRandomScale());
                Pair<Ref<EntityStore>, NPCComponent> res = npc.spawnEntity(store, index, at, rot, m,
                        (com.hypixel.hytale.function.consumer.TriConsumer<NPCComponent, Ref<EntityStore>, Store<EntityStore>>) null);
                return res == null ? null : res.first();
            }
            Quiet.note("no model named " + model + " or no role " + role + ": the creature wears its own");
        }
        Pair<Ref<EntityStore>, ?> res = npc.spawnNPC(store, role, null, at, rot);
        return res == null ? null : res.first();
    }

    /**
     * Holds an NPC for the fight: Frozen (no AI and no motion of its own: the fight moves it), shots fly through it, it is
     * never written to the world save, and its health is too high for a shown number to use up. A fight's own units are
     * made Intangible as well (spawn, since 0.1.42; the game still names them under the pointer); a check's are not.
     */
    static void hold(Store<EntityStore> store, Ref<EntityStore> ref) {
        store.putComponent(ref, Frozen.getComponentType(), Frozen.get());
        pose(store, ref, false);
        settle(store, ref);
        store.putComponent(ref, ProjectilePassthrough.getComponentType(), ProjectilePassthrough.INSTANCE);
        store.putComponent(ref, EntityStore.REGISTRY.getNonSerializedComponentType(), NonSerialized.get());
        EntityStatMap stats = store.getComponent(ref, EntityStatMap.getComponentType());
        if (stats == null) return;
        int idx = DefaultEntityStatTypes.getHealth();
        if (stats.get(idx) == null) return;
        stats.removeModifier(idx, HEALTH_MOD);
        float base = stats.get(idx).getMax();
        stats.putModifier(idx, HEALTH_MOD, new StaticModifier(Modifier.ModifierTarget.MAX, StaticModifier.CalculationType.ADDITIVE, NPC_HEALTH - base));
        stats.maximizeStatValue(idx);
    }

    /**
     * Whatever its role set playing as it was spawned is stopped, so that a held creature shows its idle. A role's
     * instructions play animations of their own on the NPC slots (Status, Action and Face: NPCAnimationSlot, 0.8.1;
     * the predators' template has day and night flavours), and a creature frozen as it spawns never ends one: the
     * Ghoul lay flat or crawled until its first move stopped its Action slot, then stood in its idle (Dec 12).
     */
    static void settle(Store<EntityStore> store, Ref<EntityStore> ref) {
        if (ref == null || !ref.isValid()) return;
        for (AnimationSlot slot : new AnimationSlot[]{AnimationSlot.Action, AnimationSlot.Status}) {
            try {
                AnimationUtils.stopAnimation(ref, slot, true, store);
            } catch (RuntimeException e) {
                Quiet.once("letting a held creature stand", e);
            }
        }
    }

    /**
     * settle again once the client has the creature: the client plays a creature's Spawn set itself when it first
     * shows it, and a Ghoul's loops (it climbs out of the ground again and again) until its Action slot is stopped
     * (seen Dec 12 in 0.1.36: a stop sent with the spawn came before it). So the slots are stopped a third of a
     * second and a second after the spawn, while the overview is still coming in.
     */
    void settleSoon(BattleUnit u) {
        settleSoon(u, SETTLE_MS, 1000);
    }

    /** How far behind its seat an enemy that runs in begins, blocks, and how long it takes. */
    private static final double STEP_IN = 4.5;
    private static final int STEP_MS = 850;

    /**
     * An enemy comes into the fight: what lies in the ground climbs out of it (clips.json enter: climb: the client plays its
     * Spawn by itself, and it is let play), the rest run in from behind their seats, one after another. A boss whose own scene
     * walks it in waits behind its seat for that ({@link #waits}). Where there is no floor behind a seat, it stands there.
     */
    private void enter(BattleUnit u, long from) {
        double walks = walksIn(u);
        if (walks > 0) {
            settleSoon(u);
            if (!hides(u)) waits(u, walks);
            return;
        }
        if ("climb".equals(look.enter(u.unit.name))) {
            dev.fragment.rpg.stage.Clips.Clip rises = dev.fragment.rpg.stage.Clips.defaults().of(u.unit, "spawn", null, 0);
            long up = rises == null || rises.longest() <= 0 ? SETTLE_MS : rises.longest();
            settleSoon(u, up, up + 700);
            return;
        }
        settleSoon(u);
        Vector3d back = opening(u) != null ? null : behind(u, STEP_IN);
        if (back == null) return;
        stands(u, back);
        long at = from + 110L * foes.indexOf(u);
        runners.add(t -> {
            if (t < at) return true;
            if (u.live()) {
                pose(store(), u.ref, true);
                runners.add(new MoveCue.Slide(this, u, new Vector3d(back), new Vector3d(u.seat), at, STEP_MS, false, true, null));
            }
            return false;
        });
    }

    /** The scene of its own this one opens the fight with (stage.Moments); null for anyone but a boss that has not come in yet in this run. */
    private Moments.Scene opening(BattleUnit u) {
        List<Unit> all = new ArrayList<>();
        for (BattleUnit f : foes) all.add(f.unit);
        if (Moments.starOf(all) != u.unit || options.seen.contains(Moments.key(u.unit, Moments.ENTERS)) || reelOf != null && !reelOf.contains(Moments.ENTERS)) return null;
        return Moments.defaults().of(u.unit, Moments.ENTERS);
    }

    /** How many blocks behind its seat this one begins because that scene walks it in; 0: it does not. */
    private double walksIn(BattleUnit u) {
        Moments.Scene sc = opening(u);
        return sc == null ? 0 : sc.from();
    }

    /**
     * A boss that comes out of something its scene stands there (a hole in the air, a bud of roots: moments.json comes, hidden) is nowhere to be seen until then: it
     * waits as deep under the floor as it is tall, so far behind its seat as the scene says, and is due in its seat by the same clock. False: it is no such one.
     */
    private boolean hides(BattleUnit u) {
        Moments.Scene sc = opening(u);
        if (sc == null || !sc.hidden()) return false;
        Vector3d at = behind(u, sc.from());
        at = new Vector3d(at == null ? u.seat : at);
        at.y = u.seat.y - (u.place != null ? u.place.size() : u.look.box()).tall() - 1.5;
        stands(u, at);
        held.take(Held.Thing.BODY, System.currentTimeMillis());
        return true;
    }

    /** A boss waits behind its seat until its scene brings it (MOVE comes); if that never comes, its place is due by the clock (stage.Held). */
    private void waits(BattleUnit u, double blocks) {
        for (double by = blocks; by > 1; by -= 1) {
            Vector3d back = behind(u, by);
            if (back == null) continue;
            stands(u, back);
            held.take(Held.Thing.BODY, System.currentTimeMillis());
            return;
        }
    }

    /** The place so many blocks behind a unit's seat, away from the lane's middle; null if it cannot be stood on. */
    private Vector3d behind(BattleUnit u, double blocks) {
        if (u.place == null) return null;
        Vector3d back = arena.at(u.place.f() + (u.unit.side == Unit.ENEMIES ? blocks : -blocks), u.place.r(), 0);
        back.y = u.seat.y;
        return arena.floor(back) == null ? back : null;
    }

    /** Puts a unit somewhere at once. */
    private void stands(BattleUnit u, Vector3d at) {
        u.pos.set(at);
        TransformComponent tc = store().getComponent(u.ref, TransformComponent.getComponentType());
        if (tc != null) tc.setPosition(u.origin(at));
    }

    /** settleSoon at times of its own: one that comes in mid-fight is let climb out of the ground first. */
    void settleSoon(BattleUnit u, long... when) {
        long now = System.currentTimeMillis();
        for (long after : when) {
            long at = now + after;
            runners.add(t -> {
                if (t < at) return true;
                if (u.live() && !u.down && !u.clipped && u.unit.hp > 0) settle(store(), u.ref);
                return false;
            });
        }
    }

    /** How long after a spawn its slots are stopped first (settleSoon). */
    static final long SETTLE_MS = 300;

    /**
     * What a held unit's legs do: stand (idle, on the ground) or run while it is slid somewhere. Hytale works out an
     * NPC's movement state from its AI every tick, but its system skips Frozen NPCs (0.7.7: MovementStatesSystem is a
     * SteppableTickingSystem), so a held unit keeps the state it had when it was frozen: a wolf that meant to chase the
     * player ran on the spot for ever in the first play session. So the state is set here, and nothing overwrites it;
     * the system that sends a changed state to the viewers does include Frozen units (MovementStatesSystems.TickingSystem).
     */
    static void pose(Store<EntityStore> store, Ref<EntityStore> ref, boolean running) {
        if (ref == null || !ref.isValid()) return;
        MovementStatesComponent m = store.getComponent(ref, MovementStatesComponent.getComponentType());
        if (m == null) return;
        MovementStates s = new MovementStates();
        s.onGround = true;
        s.idle = !running;
        s.horizontalIdle = !running;
        s.running = running;
        m.setMovementStates(s);
    }

    static void face(Store<EntityStore> store, BattleUnit u) {
        if (!u.live() || u.player) return;
        turn(store, u.ref, u.yaw);
    }

    /**
     * An enemy dies Hytale's own death: let go, then killed a tick later (Angel's pick in check 2, Nov 29), so the game
     * plays its fall and takes the body away. Its loot stays where it is: NPCDamageSystems.DropDeathItems drops an NPC's
     * items only when its death's items-loss mode is ALL, the mode a DeathComponent starts with (0.7.7), and this one is
     * set to NONE as soon as it is added (Store.addComponent adds it at once; only player deaths change the mode later).
     * Its plate goes with it. If the body still lies there after BODY_MS, the fight takes it away.
     */
    static void die(Battle b, BattleUnit u, long now) {
        if (u.player || !u.live()) return;
        Store<EntityStore> store = b.store();
        Ref<EntityStore> ref = u.ref;
        store.tryRemoveComponent(ref, Frozen.getComponentType());
        Nameplate plate = store.getComponent(ref, Nameplate.getComponentType());
        if (plate != null) plate.setText("");
        long at = now + RpgPlugin.TICK_MS;
        b.runners.add(t -> {
            if (t < at) return true;
            if (ref.isValid()) kill(store, ref);
            return false;
        });
        u.dies = true;
        u.removeAt = now + (dev.fragment.rpg.stage.Moments.star(u.unit) ? BODY_MS : dev.fragment.rpg.stage.Waves.LIES);
    }

    /** A death with no loot (see die). */
    static void kill(Store<EntityStore> store, Ref<EntityStore> ref) {
        DeathComponent.tryAddComponent(store, ref, new Damage(Damage.NULL_SOURCE, DamageCause.COMMAND, 1e7f));
        DeathComponent d = store.getComponent(ref, DeathComponent.getComponentType());
        if (d != null) d.setItemsLossMode(DeathConfig.ItemsLossMode.NONE);
    }

    /** Turns an NPC, body and head, to a yaw. */
    static void turn(Store<EntityStore> store, Ref<EntityStore> ref, float yaw) {
        if (ref == null || !ref.isValid()) return;
        Rotation3f r = new Rotation3f(0f, yaw, 0f);
        TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
        if (tc != null) tc.setRotation(r);
        HeadRotation head = store.getComponent(ref, HeadRotation.getComponentType());
        if (head != null) head.setRotation(r);
    }

    /** The yaw that faces from one point toward another (forward is -sin yaw, -cos yaw). */
    static float yawToward(Vector3d from, Vector3d to) {
        return (float) Math.atan2(-(to.x - from.x), -(to.z - from.z));
    }

    // ================================================================================= playing

    List<BattleUnit> all() {
        List<BattleUnit> out = new ArrayList<>(party);
        out.addAll(foes);
        return out;
    }

    BattleUnit of(Unit u) {
        return u == null ? null : byUnit.get(u);
    }

    BattleUnit at(Ref<EntityStore> ref) {
        if (ref == null) return null;
        for (BattleUnit u : all()) if (ref.equals(u.ref)) return u;
        return null;
    }

    int partyIndex(BattleUnit u) {
        return party.indexOf(u);
    }

    Store<EntityStore> store() {
        return world.getEntityStore().getStore();
    }

    /** The segment that plays, and when one of its moments comes, by the server's clock. */
    Segment segment() {
        return playing;
    }

    long when(int at) {
        return segmentStart + at;
    }

    /** The hour of the player's sky while a scene holds one of its own; NaN: the fight's, the journey's or the world's. */
    private double sky = Double.NaN;

    /** The hour the player sees without a scene: the fight's (stage.json light), the night a journey is in, or the world's clock. */
    double ownHour() {
        if (look.lightHour() > 0) return look.lightHour();
        double night = foot == null ? Double.NaN : foot.skyHour();
        if (!Double.isNaN(night)) return night;
        com.hypixel.hytale.server.core.modules.time.WorldTimeResource t = store().getResource(com.hypixel.hytale.server.core.modules.time.WorldTimeResource.getResourceType());
        return t.getDayProgress() * com.hypixel.hytale.server.core.modules.time.WorldTimeResource.HOURS_PER_DAY;
    }

    /** The hour the player sees now. */
    double hourNow() {
        return Double.isNaN(sky) ? ownHour() : sky;
    }

    void showHour(double hour) {
        sky = hour;
        lit = true;
        Light.hold(store(), player, hour);
    }

    /** The sky is the player's own again: the hour the fight or the journey holds, else the world's. */
    void worldsHour() {
        sky = Double.NaN;
        if (look.lightHour() > 0) Light.hold(store(), player, look.lightHour());
        else if (foot != null) foot.sky(store());
        else Light.restore(store(), player);
    }

    /** Time runs at this speed for the player for as long as who asks for it; the slowest of those who ask holds (stage.Pace). False if the client could not be told. */
    boolean slower(Object who, float speed, long now) {
        pace.ask(who, speed);
        if (runs(now)) return true;
        pace.done(who);
        return false;
    }

    /** who has had its slow time. */
    void faster(Object who, long now) {
        pace.done(who);
        runs(now);
    }

    /** Nobody slows time any more, whoever asked for it; the client is told, whatever it was told last. */
    void timeRuns(long now) {
        pace.clear();
        paceSent = Double.NaN;
        runs(now);
    }

    private boolean runs(long now) {
        double speed = pace.speed();
        if (speed == paceSent) return true;
        if (!Tempo.client(player, (float) speed)) return false;
        paceSent = speed;
        camera.pace(now, speed <= Tempo.STOPPED ? 0 : speed);
        return true;
    }

    /** Which run this fight is of, for what it has shown already: a journey's seed, or a road's; null for a fight that stands by itself. */
    private String runKey() {
        return foot != null ? footKey(foot.seed) : road != null ? roadKey(seed) : null;
    }

    static String footKey(long seed) {
        return "journey " + Long.toHexString(seed);
    }

    static String roadKey(long seed) {
        return "run " + Long.toHexString(seed);
    }

    /** The enemies this player had met before this fight, in any run: a boss among them may have its coming in cut short, an ordinary one is not shown to him again. */
    private Set<String> met = Set.of();

    /** What the player's profile knows of enemies, read as a fight begins: whom he has met, and what of the bosses this run has shown. */
    private void remembers() {
        dev.fragment.rpg.stage.Profile p = Profiles.load(plugin, id);
        met = p.met();
        options.seen = p.shown(runKey());
        options.walks = foot != null;
        options.won = foot != null ? foot.journey.where().passed() : road != null ? road.run().cleared() : (int) (seed & 0x7fffffff);
        Set<String> known = new java.util.HashSet<>(met);
        // whoever has met one of the first land's two big ones has fought the other six beside them (his journeys before 0.8.3 kept no list of those)
        if (met.contains(Unit.BRUTE) || met.contains(Unit.CHIEFTAIN)) for (dev.fragment.rpg.rules.UnitDef d : dev.fragment.rpg.rules.RulesData.defaults().enemies()) known.add(d.name);
        options.met = known;
    }

    /** A boss's scene is over: the run will not show it again, and from the next fight on a click may cut its coming in short. */
    private void shown(Beat scene) {
        if (scene.once == null || !told.add(scene) || reelOf != null) return;
        boolean stranger = scene.once.endsWith("/" + Moments.MEETS);        // whom he has met holds for every run: no run needs to keep it
        Profiles.shown(plugin, id, stranger ? null : runKey(), scene.once, scene.unit.def.name);
    }

    /** The scene of a won fight, by the beginning of its name. */
    private static final String WON = dev.fragment.rpg.stage.StagePlayer.SCENE + "won";
    /** A fight on the road is won and its picture stands: the fight's own panels do not come back into it, the road has a screen of its own (OnFoot.fought). */
    boolean parting;

    /** Which scenes have begun and which are over by this moment of the segment: the clock's word, whatever became of their cues. */
    private void scenes(long t) {
        for (Beat s : playing.beats) {
            if (!s.scene()) continue;
            if (t >= s.start && begun.add(s)) {
                held.window(segmentStart + s.end());
                if (foot != null && s.name.startsWith(WON)) parting = true;
                if (s.unit != null) plugin.info("fight %s: %s, %.1f s", Long.toHexString(startedAt), s.name, s.length / 1000.0);
            }
            if (t >= s.end()) shown(s);
        }
    }

    /**
     * A click while a scene plays cuts it short: what the scene had taken is back at once, what it would still have shown is not
     * shown, and what the fight itself did meanwhile (another falls under the same blow, a plate goes) is done. Not a boss's
     * coming in the first time a player meets it. False if there is no scene to cut.
     */
    boolean skipScene() {
        if (state != State.PLAYING || playing == null) return false;
        long now = System.currentTimeMillis(), t = now - segmentStart;
        Beat scene = playing.scene(t);
        if (scene == null || scene.once != null && scene.once.endsWith("/" + Moments.ENTERS) && !met.contains(scene.unit.def.name)) return false;
        for (Cue c : schedule.due(scene.end() - 1)) if (!c.scene) play(c, now);
        boolean won = false;            // (a boss's fall that won the fight: the picture goes straight on to the band)
        for (Beat b : playing.beats) won |= b != scene && b.start == scene.end() && b.name.startsWith(WON);
        SceneCue.cut(this, won);
        segmentStart = now - scene.end();
        desk.cut(scene.end());
        Voices.skips(this, scene.end() - t);        // voice
        shown(scene);
        plugin.info("fight %s: %s cut short after %d ms", Long.toHexString(startedAt), scene.name, t - scene.start);
        return true;
    }

    /** Plays one cue; whatever it takes of the player's own is kept in mind, all the more if it failed half way. */
    private void play(Cue c, long now) {
        try {
            CuePlayer.play(this, c, now);
        } catch (RuntimeException e) {
            held.failed(c, now);
            Quiet.once("cue " + c.kind + " " + c.what, e);
            return;
        }
        held.cue(c, now);
    }

    /** Scenes to play in place of a fight (/rpg check 25), one after another; null for a fight. */
    private java.util.ArrayDeque<Segment> reel;
    private List<String> reelOf;

    /** /rpg check 25: these moments of a boss's fight (moments.json), without the fight, before the whole band. */
    static String moments(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, String against, List<String> which) {
        return start(plugin, store, ref, player, world, 7, true, null, null, against, which);
    }

    /** Starts playing a segment at the given time (now, or a little later for the opening). */
    void play(Segment seg, long at) {
        restsNoMore();
        begun.clear();
        told.clear();
        playing = seg;
        schedule = new CueSchedule(seg);
        if (take == null) Voices.plays(this, seg, at);      // voice
        segmentStart = at;
        desk.begins(seg);
        dice.begins(seg);
        segments++;
        state = State.PLAYING;
        if (marksEye != null && hud != null) {      // the moves play: nothing stands over the bodies any more
            UICommandBuilder cmd = new UICommandBuilder();
            drawMarks(cmd, false);
            hud.send(cmd);
        }
    }

    /** While a member chooses, the marks follow the camera to where it comes to rest. */
    private void followMarks(long now) {
        if (marksEye == null || now < marksNext || hud == null) return;
        double[][] eye = Sight.eye(this, now);
        double off = 0;
        if (eye != null) for (int i = 0; i < 2; i++) for (int j = 0; j < 3; j++) off = Math.max(off, Math.abs(eye[i][j] - marksEye[i][j]));
        if (off < 0.004) return;
        UICommandBuilder cmd = new UICommandBuilder();
        drawMarks(cmd, true);
        hud.send(cmd);
    }

    /** (Trials) What breaks in its next ticks. */
    Runnable trouble;
    private int broken;

    /** Every tick, on the world thread. One that breaks is passed over; when they break for two seconds on end the fight is stopped, and nobody sits before a picture that does nothing. */
    void tick() {
        ticks.release();
        try {
            looks();
            broken = 0;
        } catch (RuntimeException e) {
            Quiet.once("a fight's tick", e);
            if (state == State.DONE || ++broken < OnFoot.BROKEN) return;
            plugin.info("fight %s: %d ticks have broken one after another: %s", Long.toHexString(startedAt), broken, e);
            stop(store(), foot != null ? OnFoot.BROKE : BROKE);
        }
    }

    /**
     * A key or a click of his does something. What breaks at it is passed over as long as the rules still wait for his answer; a fight whose
     * rules broke off would take no order ever again: it is stopped, and says so.
     */
    void hands(Runnable what) {
        if (state == State.DONE) return;
        try {
            what.run();
        } catch (RuntimeException e) {
            Quiet.once("a key or a click in a fight", e);
            if (state != State.CHOOSING || fight == null || fight.asks() != Fight.Ask.NONE) return;
            plugin.info("fight %s: its rules broke off at an order: %s", Long.toHexString(startedAt), e);
            stop(store(), foot != null ? OnFoot.BROKE : BROKE);
        }
    }

    private static final String BROKE = "Something in this fight is broken, so it is stopped. Everything of yours is back.";

    private void looks() {
        if (state == State.DONE) return;
        if (trouble != null) trouble.run();
        Store<EntityStore> store = store();
        Ref<EntityStore> me = player.getReference();
        if (me == null || !me.isValid()) {
            if (foot != null) letGo(store);
            else stop(store, null);
            return;
        }
        if (store.getComponent(me, DeathComponent.getComponentType()) != null && died(store)) return;
        long now = System.currentTimeMillis();
        if (stopAt >= 0 && now >= stopAt) {
            plugin.info("fight %s: stopped %d ms after a hit's picture was stood, as asked, with %d cues still running", Long.toHexString(startedAt),
                    now - stopAt + STOP_AFTER_HIT_MS, runners.size());
            stop(store, "The fight is stopped, a quarter of a second after a hit landed.");
            return;
        }
        camera.tick(now);
        // what only adorns the fight may break without holding it up
        OnFoot.piece("the voices in a fight", () -> Voices.tick(this, now));                     // voice
        OnFoot.piece("a fallen hero's pose", () -> keepDown(store, me, now));
        OnFoot.piece("a fight's sounds", () -> desk.tick(now));
        for (int i = runners.size() - 1; i >= 0; i--) {
            boolean more;
            try {
                more = runners.get(i).run(now);
            } catch (RuntimeException e) {
                Quiet.once("a running cue", e);
                more = false;
            }
            if (!more) runners.remove(i);
        }
        for (BattleUnit u : foes) removeIfDue(store, u, now);
        for (BattleUnit u : party) removeIfDue(store, u, now);
        switch (state) {
            case PLAYING -> {
                if (now >= segmentStart) {
                    scenes(now - segmentStart);
                    for (Cue c : schedule.due(now - segmentStart)) play(c, now);
                    if (schedule.done(now - segmentStart)) afterSegment(now);
                }
            }
            case CHOOSING -> {
                Input.poll(this, store);
                OnFoot.piece("the marks over the enemies", () -> followMarks(now));
                OnFoot.piece("what is under the pointer", () -> followPointer(now));
                OnFoot.piece("the health of whoever was hit", () -> followStruck(now));
                if (state == State.CHOOSING) OnFoot.piece("a body that stirs", () -> stirs(now));
            }
            case ROAD -> Roadside.poll(this, store);
            case ENDING -> {
                if (now < endAt) return;
                // a run's fight is over and the run goes on: the road takes it back; else (a fight, a run's end) all ends
                if (foot != null) {
                    letGo(store);
                    foot.fought(this, now);
                } else if (road != null && road.step() == Road.Step.FIGHT && fight != null && fight.over()) afterFight(store, now);
                else stop(store, null);
            }
            default -> { }
        }
        if (state != State.DONE) SceneCue.due(this, now);
    }

    /**
     * The player's own character has died in the world (nothing of a fight does that; something wild may, or a command): what a
     * scene holds is given back, and a fight that stands by itself ends, so that the game's own screen for it has the camera, the
     * keys and the hotbar. On a journey nothing can hurt him; the fight waits for him there. True if the fight is over.
     */
    private boolean died(Store<EntityStore> store) {
        if (foot != null) {
            SceneCue.cut(this);
            return false;
        }
        stop(store, "You died. The fight is stopped.");
        return true;
    }

    /** While the player thinks: whoever has a stance of its own takes it up again, and now and then one of them stirs (stage.Idles). */
    private void stirs(long now) {
        if (flipDie >= 0 || fight.over()) return;
        Store<EntityStore> store = store();
        long since = now - thinksSince;
        for (BattleUnit u : party) {
            if (u.player || !u.live()) continue;
            String stance = stage.takesUp(u.unit, since);
            if (stance != null) ClipCue.play(store, u.ref, Look.Clip.parse(stance));
        }
        if (stirring != null && now >= stirUntil) restsNoMore();
        List<Idles.Body> resting = new ArrayList<>();
        for (BattleUnit u : all()) {
            if (u.player || !u.live() || u.down || u.place == null || u.unit == fight.waiting() || !stage.rests(u.unit, since)) continue;
            resting.add(new Idles.Body(u.unit, u.place.f(), u.place.r(), stirsOf(u)));
        }
        Idles.Stir s = idles.next(now, resting);
        if (s == null) return;
        BattleUnit u = of(s.who());
        stirring = s;
        stirUntil = now + s.ms();
        ClipCue.play(store, u.ref, Look.Clip.parse(s.clip().name()));
    }

    /** What a body can do now and then: its clips for it that are there for the model it wears. */
    private List<dev.fragment.rpg.stage.Clips.Clip> stirsOf(BattleUnit u) {
        List<dev.fragment.rpg.stage.Clips.Clip> out = new ArrayList<>();
        for (dev.fragment.rpg.stage.Clips.Clip c : dev.fragment.rpg.stage.Clips.defaults().choice(u.unit, "stir")) {
            if (c.name().contains(":") || ClipCue.worn(store(), u.ref, c.name())) out.add(c);
        }
        return out;
    }

    /** Whoever stirred is as it was: a loop is let go, and one with a stance of its own stands in it again. */
    private void restsNoMore() {
        if (stirring == null) return;
        BattleUnit u = of(stirring.who());
        boolean loops = stirring.loops();
        stirring = null;
        if (u == null || !u.live() || u.down) return;
        String stance = stage == null ? null : stage.stance(u.unit);
        if (stance != null) ClipCue.play(store(), u.ref, Look.Clip.parse(stance));
        else if (loops) settle(store(), u.ref);
    }

    private void removeIfDue(Store<EntityStore> store, BattleUnit u, long now) {
        if (u.removeAt < 0 || now < u.removeAt) return;
        u.removeAt = -1;
        if (u.dies) {                                       // it breaks into what it was made of
            WaveCue.goes(this, u, now);
            desk.goes(u.unit.name, now);
        }
        u.dies = false;
        if (u.player || !u.live()) return;
        store.removeEntity(u.ref, RemoveReason.REMOVE);
        u.ref = null;
    }

    private void afterSegment(long now) {
        if (fight.asks() != Fight.Ask.NONE) {
            choose(now);
            return;
        }
        if (reel != null) {             // a reel of moments (/rpg check 25): the next one, then all is put back
            if (!reel.isEmpty()) play(reel.removeFirst(), now + (take == null ? 400 : 200));
            else if (take == null) stop(store(), null);
            else nextTake(store(), now);
            return;
        }
        if (fight.over()) {
            state = State.ENDING;
            endAt = now + 200;          // the stage's last scene was the moment to see it (moments.json won, lost)
            boolean won = fight.result.win;
            player.sendMessage(Message.raw(won ? "The fight is won." : "The fight is lost.").color(won ? "#9fe39a" : "#ff8a7a"));
            plugin.info("fight %s for %s: %s in %d rounds, %d segments, %d s", Long.toHexString(startedAt), player.getUsername(),
                    won ? "won" : "lost", fight.result.rounds, segments, (now - startedAt) / 1000);
            return;
        }
        // not waiting and not over can only mean the rules have more to tell: play on
        fight.advance();
        play(stage.take(), now);
    }

    /**
     * The fight waits for the party (Fight.asks): an order, an Onrush declared or not, or a flip. A flip is offered only
     * when turning a die over reads better (Flips.worth); otherwise the dice are kept at once and the fight plays on.
     */
    private void choose(long now) {
        Unit w = fight.waiting();
        BattleUnit m = of(w);
        if (fight.asks() == Fight.Ask.CHOICE) {         // (GROWTH) something in the middle of a move: a click answers it
            flipDie = -1;
            state = State.CHOOSING;
            if (m != null) Input.offerChoice(this, m, fight.choice());
            else choice(fight.choice().wise());
            return;
        }
        if (fight.asks() == Fight.Ask.FLIP) {
            Roll r = fight.roll();
            boolean other = fight.turning() != Fight.Turning.OWN;      // (C3) Second Sight or Thread Turner: the rules offer it
            int die = other ? fight.turnDie() : Flips.worth(k, r);      // only when the model's player would turn that die
            if (die < 0 || m == null) {
                fight.flip(-1);
                fight.advance();
                play(stage.take(), now);
                return;
            }
            flipDie = die;
            state = State.CHOOSING;
            if (other) Input.offerTurn(this, m, r, die, fight.turning() == Fight.Turning.FOE);
            else Input.offerFlip(this, m, r, die);
            return;
        }
        flipDie = -1;
        state = State.CHOOSING;
        thinksSince = now;
        idles.begins(now);
        slot = -1;
        if (m != null) {
            if (!barUp) PanelCue.barUp(this, m, now);       // an Onrush's second action, or the turn's action after a flip
            else Input.showBar(this, m);
            if (Grown.actsNow(m.unit)) PanelCue.ribbon(this, null, Input.again(m), null, now, AGAIN);           // out of its turn: "Barnaby acts again!"
        }
        Input.poll(this, store());
    }

    /** How long it is said that somebody acts again, ms. */
    private static final long AGAIN = 1700;

    /** What the pointer was seen on last (Pointer), and the cell it lies on: its move is on the card while it does. */
    volatile Hand hand;
    private Hand read;
    int overCell = -1;
    private long leftAt;

    /** A point of the player's window (x, y from -1 to +1) and the block of the world under it, or null. */
    record Hand(float x, float y, int[] block) { }

    /** The pointer moved (its event), or something was clicked: read in the next tick, on the world's thread. */
    void points(float x, float y, int[] block) {
        hand = new Hand(x, y, block);
    }

    /** A point of the window as the interface reads it, for the shape this player's window has. */
    float[] point(float x, float y) {
        return Pointer.read(x, y, Pointer.shape(id));
    }

    /** How long an enemy stays open after the pointer has left it, ms: between two bodies it would close and open again. */
    private static final long LINGERS = 180;

    /** Every tick: what lies under the pointer while somebody chooses. An enemy opens its mark, a cell shows its card. */
    private void followPointer(long now) {
        Hand h = hand;
        if (h == null || hud == null) return;
        if (h != read && h.block() != null && camera.lens() != null && now > marksNext) Pointer.sees(id, h.x(), h.y(), camera.picture(now), camera.lens(), h.block());
        if (marksEye == null || !barUp || asking()) {
            if (overCell >= 0) overCell = -1;
            read = h;
            return;
        }
        if (h == read && leftAt == 0) return;
        read = h;
        float[] p = point(h.x(), h.y());
        int cell = Input.cellAt(kit, p);
        BattleUnit on = cell >= 0 ? null : Input.enemyAt(this, p);
        if (on == null && pointed != null && cell < 0) {
            if (leftAt == 0) leftAt = now;
            if (now - leftAt < LINGERS) on = pointed;
        }
        if (on != null && on != pointed || on == null || cell >= 0) leftAt = 0;
        if (on == pointed && cell == overCell) return;
        pointed = on;
        overCell = cell;
        BattleUnit m = of(fight.waiting());
        if (m == null) return;
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.card(cmd, kit, Input.shown(this, m), small && overCell < 0);
        drawMarks(cmd, true);
        hud.send(cmd);
    }

    /** (R3) The Ranger's Steady, armed for the order this turn (Battle.power); the order carries it if it is a shot. */
    boolean steadyNext;

    /** Is the answer waited for a die's or a card's, not an order? */
    boolean asking() {
        return flipDie >= 0 || fight != null && fight.asks() == Fight.Ask.CHOICE;
    }

    /** (GROWTH) The answer to a choice in the middle of a move: 0 no, 1 yes, or which of its bodies (-1: none of them). */
    void choice(int with) {
        if (state != State.CHOOSING || fight.asks() != Fight.Ask.CHOICE) return;
        fight.choose(with);
        fight.advance();
        state = State.PLAYING;
        play(stage.take(), System.currentTimeMillis());
    }

    /** (GROWTH) Does this as the turn's quick action, if it may be one now: a spell with a quick use left, a quick Daybreak, a thrown potion. */
    boolean quick(Order o) {
        if (!k.grows() || state != State.CHOOSING || fight.asks() != Fight.Ask.ORDER || fight.quickProblem(o) != null) return false;
        fight.quick(o);
        fight.advance();
        state = State.PLAYING;
        play(stage.take(), System.currentTimeMillis());
        return true;
    }

    /** (GROWTH) A potion thrown at this one, if a card lets the waiting member throw one; false: it is no throw. */
    boolean throwAt(Unit target) {
        if (!k.grows() || state != State.CHOOSING || target == null || target == fight.waiting()) return false;
        for (Order q : fight.quicks()) if (q.skill != null && q.skill.name.equals(Fight.THROWN)) return quick(Order.skill(q.skill, target));
        return false;
    }

    /** The waiting member's order, from the player's input. Null if it was carried out, or the reason it was not. */
    String order(Order o) {
        if (state != State.CHOOSING || asking()) return "Wait for your turn.";
        if (quick(o)) return null;
        String problem = fight.problem(o);
        if (problem != null) {
            String why = k.FOES == 0 ? null : deck.outOfReach(fight.waiting(), o.skill, o.target);        // (FOES) a trick is in the way: which
            return why != null ? why : problem;
        }
        if (fight.asks() == Fight.Ask.ONRUSH) fight.onrush(false);     // anything else ordered: no Onrush this turn
        aimed = o.target != null && o.target.side == Unit.ENEMIES ? o.target : null;
        boolean wasRaised = raised != null;
        raised = null;                  // the move is played: the plates say what they said before it was raised
        raisedBy = null;
        if ((aimed != null || wasRaised) && hud != null) {
            UICommandBuilder cmd = new UICommandBuilder();
            drawFoes(cmd);
            hud.send(cmd);
        }
        if (steadyNext && o.kind == Order.Kind.SKILL && o.skill.kind == dev.fragment.rpg.rules.Skill.Kind.ATTACK) o = o.steadied();
        steadyNext = false;             // (R3) Steady rides on this turn's shot, or on nothing
        lastOrders.put(fight.waiting(), o);
        fight.act(o);
        fight.advance();
        state = State.PLAYING;
        play(stage.take(), System.currentTimeMillis());
        return null;
    }

    /** A quick potion for the waiting member: it plays, and then the member still chooses its action. */
    String sip() {
        if (state != State.CHOOSING || asking()) return "Wait for your turn.";
        if (supplies.potions <= 0) return "No potions left.";
        if (fight.asks() == Fight.Ask.ONRUSH) fight.onrush(false);
        if (!fight.sip()) return "One quick action a turn: a potion or a quick power.";
        play(stage.take(), System.currentTimeMillis());
        return null;
    }

    /**
     * The waiting member's class power. Grit and Draw Deep are quick (the member still acts); a Daybreak is the action;
     * an Onrush is declared as the Warrior's turn starts, and his turn then has two actions.
     */
    String power() {
        if (state != State.CHOOSING || asking()) return "Wait for your turn.";
        Unit u = fight.waiting();
        if (u == null || u.classPower == null) return "No class power.";
        if (u.classPower == UnitDef.Power.ONRUSH) {
            if (fight.asks() != Fight.Ask.ONRUSH) return u.uses > 0 ? "An Onrush is declared as the turn starts." : "No Onrush left until the next camp.";
            fight.onrush(true);
            play(stage.take(), System.currentTimeMillis());
            return null;
        }
        if (u.classPower == UnitDef.Power.DAYBREAK) return order(Order.power());
        if (u.classPower == UnitDef.Power.STEADY) {     // (R3) quick, and taken with the shot: armed now, spent by the order
            if (u.uses <= 0) return "No use of Steady is left until the next camp.";
            if (!fight.quickLeft()) return "One quick action a turn: a potion or a quick power.";
            steadyNext = !steadyNext;
            return steadyNext ? "Steady: your shot this turn keeps the higher of two" : "Steady put back";
        }
        if (fight.asks() == Fight.Ask.ONRUSH) fight.onrush(false);
        if (!fight.power()) {
            if (u.uses <= 0) return "No use of " + u.classPower.label + " is left until the next camp.";
            return "One quick action a turn: a potion or a quick power.";
        }
        play(stage.take(), System.currentTimeMillis());
        // (R6) the Skald's Encore: quick, her pool full; the note says so, as Steady's does
        if (u.classPower == UnitDef.Power.ENCORE) return "Encore: your Verses are full (" + u.verses + "), and you still act";
        return null;
    }

    /**
     * /rpg win, a tester's tool: the fight in hand is won at once. Every enemy is put at 0 health with no affix left (a
     * splitting elite would leave two), the waiting member guards, and the rules end the fight; nothing of the enemies'
     * fall is shown, and the road takes them away. Null, or why not now.
     */
    String winNow() {
        if (state != State.CHOOSING || fight == null || fight.over()) return "Wait for a turn of yours.";
        if (asking()) return "Answer the question first.";
        skipped = true;                  // a fight won by command earns no unlock
        for (Unit e : fight.foes) {
            e.affix = null;
            e.hp = 0;
        }
        if (fight.asks() == Fight.Ask.ONRUSH) fight.onrush(false);
        String problem = order(Order.guard());
        return problem;
    }

    /** Guards every turn and asks for nothing: what /rpg skip answers the rules' fights with, their enemies already down. */
    private static final dev.fragment.rpg.rules.Player GUARDS = new dev.fragment.rpg.rules.Player() {
        @Override
        public Quick quick(Fight f, Unit member) {
            return Quick.NONE;
        }

        @Override
        public Order order(Fight f, Unit member) {
            return Order.guard();
        }

        @Override
        public int flip(Fight f, dev.fragment.rpg.rules.Roll roll) {
            return -1;
        }

        @Override
        public boolean onrush(Fight f, Unit member) {
            return false;
        }
    };

    /**
     * A tester's tool (/rpg skip): from the road's question, every stage before stage {@code to} is won by the rules
     * alone, with no creature in the world: the first door, the fight won, going on (an act's boss feasts), no potion.
     * It stops at the first question on the way to that stage (the rest after the stage before it), or earlier where a
     * hero has a skill to let go or a style offered, or at the run's end.
     */
    String skipTo(int to, long now) {
        if (road == null) return "Not in a run: /rpg run starts one.";
        if (state != State.ROAD) return "Wait for the road's question.";
        skipped = true;                  // a run skipped through earns no unlock (review F9)
        int steps = 0;
        while (road.step() != Road.Step.OVER && road.step() != Road.Step.LEARN && road.step() != Road.Step.STYLE
                && road.step() != Road.Step.CARDS && road.step() != Road.Step.EVOLVE
                && road.step() != Road.Step.CLASS && road.step() != Road.Step.START && road.step() != Road.Step.COMPANIONS
                && road.run().stage().stage < to && ++steps < 2000) {
            switch (road.step()) {
                case DOORS -> road.pick(0);
                case FIGHT -> {
                    Fight f = road.enter(null);
                    for (Unit e : f.foes) {
                        e.affix = null;
                        e.hp = 0;
                    }
                    f.play(GUARDS);
                    road.done(f);
                }
                case REST -> road.pick(2);
                case DRINKS -> road.pick(road.choices().size() - 1);
                default -> { }
            }
        }
        roadStepped(now);
        return null;
    }

    /** The answer to a flip: turn the offered die over, or keep the dice as they lie. */
    void flip(boolean turn) {
        if (state != State.CHOOSING || flipDie < 0 || fight.asks() != Fight.Ask.FLIP) return;
        int die = turn ? flipDie : -1;
        if (turn) desk.flipped();
        flipDie = -1;
        fight.flip(die);
        fight.advance();
        state = State.PLAYING;
        play(stage.take(), System.currentTimeMillis());
    }

    // ================================================================================= the road (a run, step 4)

    /** A line in the chat for the player: what the road says (a level, a camp, a feast, a checkpoint, the end). */
    void say(String s) {
        player.sendMessage(Message.raw(s).color("#ffcf7a"));
        plugin.info("run %s for %s: %s", Long.toHexString(runStarted), player.getUsername(), s);
    }

    /** When the run began (its log lines' id); each fight of it has its own startedAt. */
    long runStarted;

    /**
     * Between two fights of a run (and before its first): the party stands on the arena, the turn rail and the enemies'
     * plates are gone, and the road's question takes the bar (Roadside). The camera looks at the party.
     */
    void toRoad(long now) {
        boolean first = runStarted == 0;
        if (first) runStarted = startedAt;
        state = State.ROAD;
        roadTaking = false;
        roadPage = null;
        roadRaised = roadTurned = -1;
        roadKeyed = false;
        note = null;
        acting = null;
        aimed = null;
        roundOrder = List.of();
        for (String line : road.news()) say(line);
        RunSaves.write(plugin, player.getUuid(), road, seed, coop);
        Profiles.record(plugin, player.getUuid(), road.run(), skipped);
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.rail(cmd, kit, 0, List.of(), -1, look.pics());
        BattleHud.boss(cmd, kit, null);
        drawActing(cmd);
        hud.send(cmd);
        Roadside.show(this);
        Voices.road(this);                          // voice
        PanelCue.slideBar(this, now, true);
        if (!first) CameraCue.overview(this, look.camera().get("glide").getAsFloat());     // the first: the launch's glide
    }

    /**
     * The road's choice was taken (Roadside): whatever it changed is shown (a member's health, a level, the fallen up),
     * and then the next question, the fight behind the door, or the run's end.
     */
    void roadStepped(long now) {
        Store<EntityStore> store = store();
        if (road.takeRecast()) {            // the run's first question changed who is in the party: lay it out again
            recast(store);
            return;
        }
        for (String line : road.news()) say(line);
        Profiles.record(plugin, player.getUuid(), road.run(), skipped);
        rebind(store, now);
        switch (road.step()) {
            case FIGHT -> beginFight(store, now);
            case OVER -> endRun(now);
            default -> {
                RunSaves.write(plugin, player.getUuid(), road, seed, coop);
                roadRaised = -1;
                roadKeyed = false;
                Roadside.show(this);
                Voices.road(this);                  // voice
            }
        }
    }

    /**
     * The fight behind the door taken: the rules draw its enemies (Road.enter), they are spawned and the formation is
     * laid again for everyone there (the player does not move; the others walk to their new seats), and the fight plays
     * as a fight of /rpg fight does.
     */
    private void beginFight(Store<EntityStore> store, long now) {
        PanelCue.slideBar(this, now, false);
        long out = now + (long) actions.steps * actions.stepMs + 60;
        runners.add(t -> {                  // once the bar is down, its cells go back to the fight's places and all show
            if (t < out) return true;
            UICommandBuilder back = new UICommandBuilder();
            Roadside.hide(back, kit);
            hud.send(back);
            return false;
        });
        startedAt = now;
        segments = 0;
        roundNo = 0;
        roundOrder = List.of();
        acting = null;
        aimed = null;
        done.clear();
        orders.clear();
        lastOrders.clear();
        flipDie = -1;
        note = null;
        slot = -1;
        keyed = false;
        raised = null;
        raisedBy = null;
        remembers();
        stage = new StagePlayer(k, actions, clips(), options);
        fight = foot != null ? foot.journey.fight(Voices.hears(this, new Tee())) : road.enter(Voices.hears(this, new Tee()));        // voice
        if (road != null) for (String line : road.news()) say(line);           // a trap, a shrine, the Dungeon's dice spent here
        rebind(store, now);
        for (BattleUnit u : party) {                            // a trap or a shrine changed the party's health
            u.shownHp = u.unit.hp;
            u.lossShown = u.unit.hp;
            u.lossNow = u.unit.hp;
        }
        for (Unit u : fight.foes) {
            BattleUnit there = foot == null ? null : foot.standing(u);
            if (there != null) {            // it has stood here since before the fight: held as a fight's unit is, its name over it
                there.yaw = (float) (facing + Math.PI);
                foes.add(there);
                byUnit.put(u, there);
                hold(store, there.ref);
                store.putComponent(there.ref, Intangible.getComponentType(), Intangible.INSTANCE);
                store.ensureAndGetComponent(there.ref, Nameplate.getComponentType()).setText(there.plate());
                continue;
            }
            BattleUnit bu = new BattleUnit(u, false, lookOf(look, u), feet, (float) (facing + Math.PI));
            if (!bringInAny(look, store, bu)) {
                stop(store, "Could not bring in " + u.name + " (its role " + bu.look.role() + " did not spawn); the run is stopped.");
                return;
            }
            foes.add(bu);
            byUnit.put(u, bu);
        }
        List<Vector3d> were = new ArrayList<>(), stood = new ArrayList<>();
        for (BattleUnit u : party) were.add(new Vector3d(u.pos));
        for (BattleUnit u : foes) stood.add(foot != null && foot.standing(u.unit) != null ? new Vector3d(u.pos) : null);
        lay(store);
        String why = seated();
        if (why != null) {                  // a fight of a run cannot be refused: it stands at the arena's height
            Quiet.note("a seat of a run's fight " + why);
            for (BattleUnit u : all()) {
                if (u.player) continue;
                u.seat.y = arena.middle.y;
                u.pos.y = arena.middle.y;
            }
        }
        for (int i = 0; i < party.size(); i++) {
            BattleUnit u = party.get(i);
            if (foot != null && u.player) {     // the player's own character walks to its seat too, and faces them
                Vector3d from = were.get(i);
                u.pos.set(from);
                runners.add(new Walked(u, from, now));
                continue;
            }
            if (u.player || !u.live()) continue;
            Vector3d from = were.get(i);
            if (u.down || from.distanceSquared(u.seat) < 0.01) {
                u.pos.set(u.seat);
                TransformComponent tc = store.getComponent(u.ref, TransformComponent.getComponentType());
                if (tc != null) tc.setPosition(u.origin(u.seat));
                if (!u.down) face(store, u);
                continue;
            }
            u.pos.set(from);
            pose(store, u.ref, true);
            turn(store, u.ref, yawToward(from, u.seat));
            runners.add(new MoveCue.Slide(this, u, new Vector3d(from), new Vector3d(u.seat), now, WALK_MS, false, true, null));
        }
        for (int i = 0; i < foes.size(); i++) {
            BattleUnit u = foes.get(i);
            Vector3d from = stood.get(i);
            if (from != null && walksIn(u) > 0) {       // a boss stays where it was met until its scene walks it to its seat
                if (hides(u)) continue;
                stands(u, from);
                turn(store, u.ref, u.yaw);
                held.take(Held.Thing.BODY, now);
                continue;
            }
            if (from != null && from.distanceSquared(u.seat) > 0.01) {      // it comes to its seat from where it was met
                u.pos.set(from);
                pose(store, u.ref, true);
                turn(store, u.ref, yawToward(from, u.seat));
                runners.add(new MoveCue.Slide(this, u, new Vector3d(from), new Vector3d(u.seat), now, WALK_MS, false, true, null));
                continue;
            }
            TransformComponent tc = store.getComponent(u.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(u.origin(u.seat));
            enter(u, now + 200);
        }
        UICommandBuilder cmd = new UICommandBuilder();
        drawParty(cmd);
        drawRail(cmd);
        drawFoes(cmd);
        BattleHud.cardShown(cmd, false);
        dice.away();
        Moment.none(cmd);
        Title.none(cmd);
        BattleHud.ribbon(cmd, kit, null, null, null);
        hud.send(cmd);
        Voices.opens(this);                         // voice
        stage.watch(fight.party, fight.foes);
        if (k.GROWTH != 0) forms();
        apart();
        String elites = "";
        for (BattleUnit u : foes) if (u.unit.affix != null) elites += ", " + BattleUnit.affix(u.unit.affix).toLowerCase(java.util.Locale.ROOT) + " " + u.unit.name;
        dev.fragment.rpg.rules.Stage st = foot != null ? null : road.run().stage();
        if (foot != null) {
            plugin.info("fight %s for %s: journey %s, %s, met %s%s; middle %.1f %.1f %.1f", Long.toHexString(startedAt), player.getUsername(), Long.toHexString(runStarted),
                    foot.where(), fight.met.word, elites, arena.middle.x, arena.middle.y, arena.middle.z);
        } else plugin.info("fight %s for %s: run %s, stage %d, level %d, door %s%s%s", Long.toHexString(startedAt), player.getUsername(),
                Long.toHexString(runStarted), st.stage, st.level, road.door().word, fight.ambush ? ", an ambush" : "", elites);
        CameraCue.overview(this, look.camera().get("glide").getAsFloat());
        fight.advance();
        play(stage.take(), now + WALK_MS + 300);
    }

    /** The player's own character on its way to its seat: a teleport a tick, turned to face the enemies as it arrives (a journey's fight). */
    private final class Walked implements Runner {
        private final BattleUnit u;
        private final Vector3d from;
        private final long start;

        Walked(BattleUnit u, Vector3d from, long start) {
            this.u = u;
            this.from = new Vector3d(from);
            this.start = start;
        }

        @Override
        public boolean run(long now) {
            double p = Math.max(0, Math.min(1, (now - start) / (double) WALK_MS));
            u.pos.set(from).lerp(u.seat, 1 - (1 - p) * (1 - p));
            placeFacing(store(), u.ref, u.pos, arena.partyYaw);
            return p < 1;
        }
    }

    /** How long the party takes to walk to its seats of a new fight. */
    static final int WALK_MS = 900;

    /**
     * A run's fight is over (its Victory or Defeat has been shown): the rules take it back (Road.done), the enemies'
     * bodies and whatever still runs of the fight go, the party is shown as the rules now have it (a feast stands
     * everyone up; a loss puts the checkpoint's party in place), and the road asks its next question, or the run ends.
     */
    private void afterFight(Store<EntityStore> store, long now) {
        road.done(fight);
        clearStage(store, now);
        rebind(store, now);
        if (road.step() == Road.Step.OVER) {
            for (String line : road.news()) say(line);
            endRun(now);
            return;
        }
        toRoad(now);
    }

    /** What still runs of a fight goes, and its enemies with it; the band stays. */
    private void clearStage(Store<EntityStore> store, long now) {
        for (Runner r : runners) {
            try {
                r.drop();
            } catch (RuntimeException e) {
                Quiet.once("dropping a running cue", e);
            }
        }
        runners.clear();
        SceneCue.cut(this);                         // whatever a scene had not given back; the road goes on with the same screen
        timeRuns(now);
        for (BattleUnit u : party) if (u.person != null && u.live() && !u.down) settle(store, u.ref);      // the cheer is over
        for (BattleUnit u : foes) {
            if (u.live()) {
                try {
                    store.removeEntity(u.ref, RemoveReason.REMOVE);
                } catch (RuntimeException e) {
                    Quiet.once("removing an enemy after a run's fight", e);
                }
            }
            u.ref = null;
            byUnit.remove(u.unit);
        }
        foes.clear();
    }

    // ---- the evolutions on film (/rpg check 26)

    /** The takes that are still to come, and the one that plays; null for a fight. */
    private java.util.ArrayDeque<Takes.Take> film;
    private Takes.Take take;

    /** /rpg check 26: these evolutions, each in a short take on bodies that stand there for it, one after another (stage.Takes). */
    static String film(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, List<Takes.Take> which) {
        return start(plugin, store, ref, player, world, 7, true, null, null, null, null, which);
    }

    /** The bodies of a take as the rules make them, with the health it begins with: its band, or its enemies. */
    static List<Unit> castOf(Rules k, RulesData data, Takes.Take t, boolean enemies) {
        List<Unit> out = new ArrayList<>();
        dev.fragment.rpg.rules.Stage here = stageAt(k, LEVEL);
        int first = enemies ? t.party().size() : 0, n = enemies ? t.foes().length() : t.party().size();
        for (int i = 0; i < n; i++) {
            Unit u = enemies ? Unit.enemy(k, data.enemy(t.names() == null ? "Trork Warrior" : t.names().get(i)), here, k.NORMAL, false, 1) : Unit.hero(k, data.hero(t.party().get(i)), LEVEL);
            if (enemies) u.rank = t.foes().charAt(i) == 'b' ? UnitDef.Rank.BACK : UnitDef.Rank.FRONT;
            u.maxHp = t.hp()[first + i][1];
            u.hp = t.hp()[first + i][0];
            out.add(u);
        }
        return out;
    }

    /** Those of a take's enemies who are not there as it begins: its cues bring them in. */
    private List<Unit> later = List.of();

    /** The enemies of a take that stand there as it begins; the rest are kept for its cues. */
    private List<Unit> there(List<Unit> cast) {
        int n = cast.size() - take.later();
        later = List.copyOf(cast.subList(n, cast.size()));
        return cast.subList(0, n);
    }

    /** How long a creature's line is read before its take plays, ms. */
    private static final int READS = 1500;

    /** The take that is set up plays from here on; the chat says which it is, and of a creature's trick the ribbon too. */
    private void rolls(long at) {
        List<Unit> mine = new ArrayList<>(), theirs = new ArrayList<>();
        for (BattleUnit u : party) mine.add(u.unit);
        for (BattleUnit u : foes) theirs.add(u.unit);
        theirs.addAll(later);
        reel = new java.util.ArrayDeque<>(take.segments(mine, theirs, options.reduced));
        boolean creature = take.names() != null;
        player.sendMessage(Message.raw(take.form() + (creature ? "" : " (" + take.of() + ")") + ": " + take.tells() + (film.isEmpty() ? "" : " " + film.size() + " to come.")).color("#ffcf7a"));
        if (creature) {
            PanelCue.ribbon(this, null, take.form(), take.tells(), at, 3200);
            at += READS;
        }
        Checks.log(26, "%s, %s of %s, %d ms: %s against %s, %d steps", take.form(), take.cls(), take.of(), take.ms(), take.party(), take.foes(), reel.size() - 1);
        play(reel.removeFirst(), at);
    }

    /** The next evolution: what stood of the last one goes, its own band and enemies take their places, and it plays. After the last one all is put back. */
    private void nextTake(Store<EntityStore> store, long now) {
        if (film.isEmpty()) {
            Checks.log(26, "the film is over");
            stop(store, "The film is over.");
            return;
        }
        if (!film.peekFirst().party().get(0).equals(take.party().get(0))) {           // the player's own character plays another class: all of it is laid out again
            Ref<EntityStore> ref = player.getReference();
            List<Takes.Take> rest = List.copyOf(film);
            stop(store, null);
            if (ref == null || !ref.isValid()) return;
            String why = film(plugin, store, ref, player, world, rest);
            if (why != null) player.sendMessage(Message.raw(why).color("#ff8a7a"));
            return;
        }
        take = film.removeFirst();
        clearStage(store, now);
        List<Unit> band = castOf(k, data, take, false);
        List<BattleUnit> was = new ArrayList<>(party);
        party.clear();
        for (Unit u : band) {
            BattleUnit b = null;
            for (BattleUnit x : was) if (b == null && x.unit.name.equals(u.name)) b = x;
            if (b != null) was.remove(b);
            else if ((b = joins(store, u)) == null) {
                party.addAll(was);              // (so that they are taken away with the rest)
                stop(store, "Could not bring in the " + u.name + ", so the film ends here.");
                return;
            }
            party.add(b);
        }
        for (BattleUnit x : was) {
            byUnit.remove(x.unit);
            if (x.live()) store.removeEntity(x.ref, RemoveReason.REMOVE);
            x.ref = null;
        }
        rebind(store, now, band);
        for (Unit u : there(castOf(k, data, take, true))) {
            BattleUnit b = new BattleUnit(u, false, look.unit(u.name), feet, (float) (facing + Math.PI));
            if (!spawn(store, b)) {
                stop(store, "Could not bring in the " + u.name + ", so the film ends here.");
                return;
            }
            foes.add(b);
            byUnit.put(u, b);
        }
        lay(store);
        String why = seated();
        if (why != null) Quiet.note("a seat of the film " + why);           // (it held the take before: whoever has no floor there stands at the arena's height)
        for (BattleUnit u : all()) {
            if (!u.player) u.seat.y = arena.middle.y;
            u.pos.set(u.seat);
            if (u.player) {
                placeFacing(store, player.getReference(), u.seat, arena.partyYaw);
                continue;
            }
            TransformComponent tc = store.getComponent(u.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(u.origin(u.seat));
            face(store, u);
            settleSoon(u);                      // (they stand there at once: only the first take's enemies run in)
        }
        startedAt = now;
        segments = 0;
        roundOrder = List.of();
        acting = null;
        aimed = null;
        done.clear();
        UICommandBuilder cmd = new UICommandBuilder();
        for (int i = party.size(); i < BattleHud.PARTY_ROWS; i++) BattleHud.partyRow(cmd, kit, i, party.size(), false, false, false, null, false, look.pics());
        drawParty(cmd);
        drawRail(cmd);
        drawFoes(cmd);
        dice.away();
        Moment.none(cmd);
        Title.none(cmd);
        BattleHud.ribbon(cmd, kit, null, null, null);
        hud.send(cmd);
        fight.close();
        stage = new StagePlayer(k, actions, clips(), options);
        List<Unit> theirs = new ArrayList<>();
        for (BattleUnit u : foes) theirs.add(u.unit);
        fight = new Fight(k, data, band, theirs, new Rng(seed), supplies, new Tee());
        stage.watch(fight.party, fight.foes);
        forms();
        apart();
        CameraCue.overview(this, look.camera().get("glide").getAsFloat());
        rolls(now + 900);
    }

    /** One of the band who was not there for the take before; null if its body did not come. */
    private BattleUnit joins(Store<EntityStore> store, Unit u) {
        Heroes.Person who = look.heroes.pick(u.name, seed, step());
        BattleUnit b = new BattleUnit(u, false, who != null ? who.look() : look.standInLook(u.name), feet, (float) facing);
        b.person = who;
        if (!bringInOr(look, store, b)) return null;
        byUnit.put(u, b);
        return b;
    }

    /**
     * The party the run's first question made is not the one standing (a class, companions): this fight setting is put
     * back and a new one laid where the player stands, with the road as it is (its news are told there).
     */
    private void recast(Store<EntityStore> store) {
        Ref<EntityStore> ref = player.getReference();
        plugin.info("run %s for %s: the party is laid out again for the first question's answers", Long.toHexString(seed), player.getUsername());
        stop(store, null);
        if (ref == null || !ref.isValid()) return;
        String why = start(plugin, store, ref, player, world, seed, coop, null, road, null);
        if (why != null) player.sendMessage(Message.raw(why).color("#ff8a7a"));
    }

    /** The run is over, won or lost: a moment to read it, then everything is put back. */
    private void endRun(long now) {
        Run r = road.run();
        Voices.road(this);                          // voice
        RunSaves.delete(plugin, player.getUuid());
        plugin.info("run %s for %s: %s, %d stages cleared, %d losses, level %d", Long.toHexString(runStarted), player.getUsername(),
                r.won() ? "won" : "lost", r.cleared(), r.fails(), r.level());
        UICommandBuilder cmd = new UICommandBuilder();
        if (hud.pages) {
            List<PageView.Walker> four = new ArrayList<>();
            for (int i = 0; i < party.size() && i < r.party.size(); i++) {
                boolean hero = party.get(i).unit.def.seat == dev.fragment.rpg.rules.UnitDef.Seat.HERO;
                four.add(PageView.walker(PageView.seat(look, kit, party.get(i)), r.party.get(i), hero && k.CARDS != 0 ? r.cards(i).size() : 0));
            }
            dice.away();
            Moment.none(cmd);
            BattleHud.ribbon(cmd, kit, null, null, null);
            PageView.Four last = PageView.ending(new PageView.Ending(r.won(), r.won() ? "Every stage lies behind you." : "The road was too much this time.", four,
                    List.of(new String[]{String.valueOf(r.cleared()), "stages cleared"}, new String[]{String.valueOf(r.fails()), r.fails() == 1 ? "fight lost" : "fights lost"},
                            new String[]{String.valueOf(Math.max(1, (now - runStarted) / 60000)), "minutes played"}), "You go home in a moment"));
            PageView.four(cmd, kit, look, last);
            if (!plugin.calm(player.getUuid())) {
                PageView.fourth(cmd, kit, last, -1, 0);
                runners.add(PageCue.opens(kit, last, now, hud::send, () -> state == State.ENDING));
            }
        } else {
            BattleHud.ribbon(cmd, kit, null, r.won() ? "Victory" : "Defeat", null);
        }
        bannerUntil = -1;
        hud.send(cmd);
        PanelCue.slideBar(this, now, false);
        state = State.ENDING;
        endAt = now + (hud.pages ? 15000 : 6000);
    }

    /**
     * The party as the rules have it now: a level-up, a camp's growth and a lost fight's checkpoint each give the run a
     * new party (Run.party), so each member's place in the world is handed to its new unit; and whoever the rules
     * stood up stands, whoever is down lies. The party's plates are drawn again.
     */
    void rebind(Store<EntityStore> store, long now) {
        rebind(store, now, foot != null ? foot.journey.party() : road.run().party);
    }

    private void rebind(Store<EntityStore> store, long now, List<Unit> now_) {
        for (int i = 0; i < party.size() && i < now_.size(); i++) {
            BattleUnit old = party.get(i);
            Unit u = now_.get(i);
            if (old.unit != u) {
                BattleUnit nu = new BattleUnit(u, old.player, old.look, old.seat, old.yaw);
                nu.ref = old.ref;
                nu.pos.set(old.pos);
                nu.place = old.place;
                nu.down = old.down;
                nu.clipped = old.clipped;
                nu.person = old.person;
                party.set(i, nu);
                byUnit.remove(old.unit);
                byUnit.put(u, nu);
            }
            BattleUnit b = party.get(i);
            b.shownHp = b.unit.hp;
            b.lossShown = b.unit.hp;
            b.lossNow = b.unit.hp;
            b.shownShield = 0;
            b.marks.clear();
            if (b.unit.hp > 0 && b.down) {          // up again: a camp, a breather, a feast, the checkpoint
                b.down = false;
                if (b.player) {
                    ClipCue.release(store, player.getReference());
                } else if (b.live()) {
                    AnimationUtils.stopAnimation(b.ref, AnimationSlot.Action, true, store);
                    pose(store, b.ref, false);
                    face(store, b);
                }
            } else if (b.unit.hp <= 0 && !b.down) {   // down at the checkpoint
                b.down = true;
                ClipCue.lie(this, b);
            }
        }
        reframe();
        UICommandBuilder cmd = new UICommandBuilder();
        drawParty(cmd);
        hud.send(cmd);
    }

    /** Every party row as it stands: who, the level, health, mana, the Signature's charge and what is on it. */
    void drawParty(UICommandBuilder cmd) {
        for (int i = 0; i < BattleHud.PARTY_ROWS; i++) {
            BattleUnit u = i < party.size() ? party.get(i) : null;
            if (u == null) continue;
            BattleHud.partyRow(cmd, kit, i, party.size(), true, false, u.player, face(u), u.unit.sig != null, look.pics());
            partyBars(cmd, i, u);
        }
    }

    // ================================================================================= ending

    /** Ends the fight now and puts everything back. reason: told to the player, or null. */
    void stop(Store<EntityStore> store, String reason) {
        if (state == State.DONE) return;
        if (fight != null) fight.close();       // (GROWTH) a fight that is left ends its thread
        if (foot != null) {                 // the journey ends with it, saved where it was before this fight
            letGo(store);
            foot.stop(store, reason);
            return;
        }
        state = State.DONE;
        tearDown(store);
        Battles.remove(this);
        if (reason != null) player.sendMessage(Message.raw(reason).color("#ffcf7a"));
    }

    /**
     * Puts a player's own character at a point, turned as it is: a Teleport (0.7.7), which
     * TeleportSystems.PlayerMoveSystem carries out when the component is added or set and takes off again. The
     * body's and the head's turn are sent as they stand, and the velocity is left alone. The client takes each at
     * once: a step a tick reads as a move (check 18 hero, Dec 5).
     */
    static void place(Store<EntityStore> store, Ref<EntityStore> me, Vector3d to) {
        try {
            if (me == null || !me.isValid()) return;
            TransformComponent tc = store.getComponent(me, TransformComponent.getComponentType());
            if (tc == null) return;
            HeadRotation head = store.getComponent(me, HeadRotation.getComponentType());
            Rotation3f body = new Rotation3f(tc.getRotation());
            Teleport tp = Teleport.createExact(new Vector3d(to), body, head != null ? new Rotation3f(head.getRotation()) : body).withoutVelocityReset();
            store.putComponent(me, Teleport.getComponentType(), tp);
        } catch (RuntimeException e) {
            Quiet.once("moving the player's character", e);
        }
    }

    /** Puts a player's own character at a point and turns it, body and head, to a yaw. */
    static void placeFacing(Store<EntityStore> store, Ref<EntityStore> me, Vector3d to, float yaw) {
        try {
            if (me == null || !me.isValid()) return;
            store.putComponent(me, Teleport.getComponentType(), Teleport.createExact(new Vector3d(to), new Rotation3f(0f, yaw, 0f), new Rotation3f(0f, yaw, 0f)).withoutVelocityReset());
        } catch (RuntimeException e) {
            Quiet.once("moving the player's character", e);
        }
    }

    /** A hit's picture has just been stood: if /rpg stop hit is waiting for one, the fight's stop is set. */
    void hitStood(long now) {
        if (!stopOnHit) return;
        stopOnHit = false;
        stopAt = now + STOP_AFTER_HIT_MS;
    }

    /** Every enemy turns to whoever stands behind them, and to the band again (null) when that one is gone. */
    void turnFoes(BattleUnit to) {
        for (BattleUnit u : foes) {
            if (!u.live() || u.down) continue;
            u.yaw = to == null ? (float) (facing + Math.PI) : yawToward(u.seat, to.way != null ? to.way.place() : to.pos);
            if (!u.struckOut) face(store(), u);
        }
    }

    /** The cues of the segment in play that come within ms after this one, for what has to know who else moves with it. */
    List<Cue> soon(Cue c, int ms) {
        List<Cue> out = new ArrayList<>();
        if (playing != null) for (Cue o : playing.cues) if (o != c && o.at >= c.at && o.at <= c.at + ms) out.add(o);
        return out;
    }

    /**
     * The action a cue of the segment in play belongs to: whose blow a hit is, and with which move. Null between
     * actions (a Burn's tick, a turn's start).
     */
    Beat action(Cue c) {
        return playing == null ? null : playing.action(c.at);
    }

    /** What each body wears: made when it is first asked for, run and dropped with the fight's runners. */
    WornCue worn() {
        if (worn == null) worn = new WornCue(dev.fragment.rpg.stage.Wear.load(options.reduced), this::store, () -> arena, () -> overEye, look.hit());
        if (!runners.contains(worn)) runners.add(worn);
        return worn;
    }

    /** Whose turn it is, whom a move is aimed at, whom a told blow will reach: worn, as a status is. */
    dev.fragment.rpg.stage.Marked marks() {
        WornCue w = worn();
        if (marks == null) marks = new dev.fragment.rpg.stage.Marked(w.state, u -> w.known(of(u)), options.reduced);
        return marks;
    }

    /** What flies from body to body: made when it is first asked for, run and dropped with the fight's runners. */
    MoteCue motes() {
        if (motes == null) {
            motes = new MoteCue(dev.fragment.rpg.stage.Motes.load(), this::store, () -> arena, () -> overEye, who -> {
                BattleUnit u = (BattleUnit) who;
                if (!u.live() || arena == null) return null;
                Stage.Size box = u.place != null ? u.place.size() : Look.PERSON;
                double[] at = arena.lane(u.pos);
                return new double[]{at[0] + (u.unit.side == Unit.ENEMIES ? -1 : 1) * Stage.middle(box), at[1], u.pos.y - arena.middle.y + Stage.want(box, look.hit())};
            });
        }
        if (!runners.contains(motes)) runners.add(motes);
        return motes;
    }

    /** What runs along the ground: which looks there are, and how a wave of one is laid out. */
    dev.fragment.rpg.stage.Waves waves() {
        if (waves == null) waves = dev.fragment.rpg.stage.Waves.load();
        return waves;
    }

    /** What the forms bring onto the stage: made when it is first asked for, run and dropped with the fight's runners. */
    FormCue forms() {
        if (forms == null) forms = new FormCue(this);
        if (!runners.contains(forms)) runners.add(forms);
        return forms;
    }

    /** What the ground of this arena is shown as: made when it is first asked for (a run's next fight has its own), run and dropped with the fight's runners. */
    GroundCue ground() {
        if (ground == null || ground.arena != arena) {
            GroundCue g = ground = new GroundCue(world, arena, dev.fragment.rpg.stage.Grounds.load(), () -> List.of(player));
            dev.fragment.rpg.stage.Glows glows = dev.fragment.rpg.stage.Glows.load();
            g.over = now -> glows.tick(g.state, worn().state, now);
        }
        if (!runners.contains(ground)) runners.add(ground);
        return ground;
    }

    private void tearDown(Store<EntityStore> store) {
        state = State.DONE;
        Ref<EntityStore> his = player.getReference();
        if (hotbarTaken && his != null && his.isValid()) {      // first of all: whatever breaks after this, his things are his
            hotbarTaken = false;
            OnFoot.piece("giving the hotbar back", () -> Hotbars.giveBack(store, his, id));
            OnFoot.piece("giving the hands back", () -> Hands.giveBack(store, his, id));
        }
        OnFoot.piece("taking a fight away", () -> takeAway(store));
    }

    private void takeAway(Store<EntityStore> store) {
        OnFoot.piece("the voices' end", () -> Voices.lets(this, store));       // voice
        for (Runner r : runners) {                  // a prop with its lamp lit, a bolt on its way: gone with the fight
            try {
                r.drop();
            } catch (RuntimeException e) {
                Quiet.once("dropping a running cue", e);
            }
        }
        runners.clear();
        OnFoot.piece("a scene's end", () -> SceneCue.leave(this));             // a title on the screen, a scene's sky
        OnFoot.piece("giving the time back", () -> timeRuns(System.currentTimeMillis()));      // whatever a stop was doing: the player's time runs
        for (BattleUnit u : all()) {
            if (u.player || !u.live()) continue;
            try {
                store.removeEntity(u.ref, RemoveReason.REMOVE);
            } catch (RuntimeException e) {
                Quiet.once("removing a unit", e);
            }
            u.ref = null;
        }
        Ref<EntityStore> me = player.getReference();
        if (me == null || !me.isValid()) return;
        for (BattleUnit u : party) {                // a hero in the middle of a shove stands where it stood
            if (!u.player || u.pos.distanceSquared(u.seat) < 1e-4) continue;
            u.pos.set(u.seat);
            place(store, me, u.seat);
        }
        OnFoot.piece("letting his body go", () -> ClipCue.release(store, me));                 // a hero that fell stands up again
        if (lit) {
            lit = false;
            try {
                Light.restore(store, player);
            } catch (RuntimeException e) {
                Quiet.once("giving the light back", e);
            }
        }
        try {
            camera.reset();
        } catch (RuntimeException e) {
            Quiet.once("resetting the camera", e);
        }
        Player p = store.getComponent(me, Player.getComponentType());
        if (p != null) {
            HudManager hm = p.getHudManager();
            try {
                if (hud != null) hm.removeCustomHud(player, BattleHud.KEY);
                if (savedHud != null) {
                    hm.setVisibleHudComponents(player, savedHud);
                    Screens.free(id);
                }
            } catch (RuntimeException e) {
                Quiet.once("putting Hytale's HUD back", e);
            }
        }
    }

    /**
     * Nothing of a fight stays on the machine of a player who goes in the middle of it, by whatever way: the scene's sky and
     * title, a stop or a slow fall, the camera. Packets only: his entity and the fight's world may be gone already.
     */
    void gone() {
        SceneCue.leave(this);
        timeRuns(System.currentTimeMillis());
        try {
            if (lit) Light.clear(player);
            camera.reset();
        } catch (RuntimeException e) {
            Quiet.once("giving a leaving player the camera back", e);
        }
    }

    /**
     * The player's entity is leaving the world mid-fight (quitting, a crash on their side, another world): their own
     * hotbar goes back onto the entity before Hytale saves it, and the fight's NPCs go a moment later.
     */
    void leftWorld(Holder<EntityStore> holder) {
        if (state == State.DONE) return;
        state = State.DONE;
        OnFoot.piece("giving the hotbar back", () -> Hotbars.giveBack(holder, id));        // first of all: whatever breaks after this, his things are his
        OnFoot.piece("giving the hands back", () -> Hands.giveBack(holder, id));
        if (fight != null) fight.close();       // (GROWTH)
        Battles.remove(this);
        OnFoot.piece("letting a leaving player go", this::gone);
        world.execute(() -> {
            Store<EntityStore> store = store();
            for (BattleUnit u : all()) {
                if (!u.player && u.live()) store.removeEntity(u.ref, RemoveReason.REMOVE);
                u.ref = null;
            }
        });
    }

    // ================================================================================= what the interface shows

    void partyBars(UICommandBuilder cmd, int i, BattleUnit u) {
        Unit r = u.unit;
        BattleHud.partyLoss(cmd, kit, i, u.lossNow, r.maxHp);
        BattleHud.partyHp(cmd, kit, i, u.shownHp, r.maxHp);
        if (k.WOUNDS != 0) BattleHud.partyWound(cmd, kit, i, u.wound(), r.maxHp);
        BattleHud.partyMana(cmd, kit, i, r.mana, r.maxMana);
        if (r.sig != null) BattleHud.partyCharge(cmd, i, Math.max(0, r.sigc));
        BattleHud.partyStatuses(cmd, i, Statuses.of(kit, u));
    }

    /** A unit's picture in the turn order and on its plate (Faces). */
    BattleHud.Face face(BattleUnit u) {
        return Faces.of(look, kit, u);
    }

    /** A move's picture in the kit (the Strike's for a move with none yet). */
    String skillPiece(String move) {
        return deck.skillPiece(move);
    }

    /** The turn rail as it stands: the round, the order, who is acting, who has acted or fallen. */
    void drawRail(UICommandBuilder cmd) {
        List<BattleHud.Pennant> list = new ArrayList<>();
        int at = -1;
        for (Unit x : roundOrder) {
            BattleUnit u = of(x);
            if (u == null || u.shownHp <= 0) continue;          // the fallen leave the row, and come back to it if they are stood up
            if (x == acting) at = list.size();
            list.add(new BattleHud.Pennant(face(u), x.side == Unit.ENEMIES, done.contains(x)));
        }
        BattleHud.rail(cmd, kit, roundNo, list, at, look.pics());
    }

    /** The plate of a boss or a mini boss, if one stands there; nobody else of the enemies has one. */
    void drawFoes(UICommandBuilder cmd) {
        BattleUnit star = star();
        BattleHud.boss(cmd, kit, star == null ? null : Star.of(deck, star, star.unit == acting || star.unit == aimed));
    }

    /** The enemy who has a plate of his own, or null. */
    BattleUnit star() {
        for (BattleUnit u : foes) if (!u.fallen && u.unit.hp > 0 && Star.has(deck, u)) return u;
        return null;
    }

    /** (FOES) A trick's word names a hero by the class, as the rules do ("Holds: Warrior"): the player reads the name on that hero's plate, or "you". */
    String called(String word) {
        int cut = word.indexOf(": ");
        if (cut < 0) return word;
        String whom = word.substring(cut + 2);
        for (BattleUnit p : party) if (p.unit.name.equals(whom)) return word.substring(0, cut + 2) + (p.player ? "you" : p.shown());
        return word;
    }

    /** Who has a mark over it now, and where that lies ({left, top, width, height}); the one under the pointer, whose mark is open, and where it opened. What a click is read against. */
    List<BattleUnit> marked = List.of();
    int[][] markAt = {};
    BattleUnit pointed;
    int[] lookAt;

    /**
     * What each enemy has shown stands over it while a member of the party waits for an order, with what is coming at each of us
     * on our plates; when the moves play it is gone (off).
     */
    void drawMarks(UICommandBuilder cmd, boolean on) {
        if (!on) {
            marksEye = null;
            marked = List.of();
            pointed = null;
            lookAt = null;
            Marks.hide(cmd);
            for (int i = 0; i < party.size(); i++) {
                BattleHud.partyIncoming(cmd, kit, i, 0);
                BattleHud.partyGain(cmd, kit, i, 0, false, party.get(i).shownHp, party.get(i).unit.maxHp);
            }
            return;
        }
        long now = System.currentTimeMillis();
        double[][] eye = Sight.eye(this, now);
        struck.clear();
        marksEye = eye;
        marksNext = now + 90;
        List<Marks.Mark> list = new ArrayList<>();
        List<BattleUnit> who = new ArrayList<>();
        List<int[]> faces = new ArrayList<>(), own = new ArrayList<>();
        for (BattleUnit u : foes) {
            if (u.fallen || u.unit.hp <= 0) continue;
            double[] box = look.intentsOverHeads() ? Sight.body(this, u, eye, 0) : null;
            if (box == null) continue;
            int[] face = Sight.face(this, u, eye);
            if (face != null) faces.add(face);
            if (list.size() >= Marks.SLOTS) continue;
            list.add(Marks.of(deck, party, u, box, raisedBy, raised).aimed(aims(u)));
            who.add(u);
            own.add(face);
        }
        List<int[]> panels = Marks.panels(kit, star() != null);
        int[][] at = Marks.settle(kit, list, panels, faces);
        int open = pointed == null ? -1 : who.indexOf(pointed);
        Marks.Look l = open < 0 ? null : look(pointed, list.get(open));
        if (l != null) {
            List<int[]> others = new ArrayList<>(faces);
            others.remove(own.get(open));
            for (int i = 0; i < at.length; i++) if (i != open) others.add(at[i]);
            lookAt = Marks.beside(at[open], Marks.size(kit, l), panels, own.get(open), others);
        } else lookAt = null;
        marked = who;
        markAt = at;
        Marks.draw(cmd, kit, list, at, open, l, lookAt);
        int[] coming = Marks.incoming(k, party, foes);
        for (int i = 0; i < coming.length; i++) BattleHud.partyIncoming(cmd, kit, i, party.get(i).unit.hp > 0 ? coming[i] : 0);
    }

    /** The enemies whose line of health shows while the moves play, and until when: nobody but a boss has a plate, so what a blow left of it is seen over its head for a moment. */
    private final Map<BattleUnit, Long> struck = new java.util.LinkedHashMap<>();
    private static final long STRUCK = 900;

    /** Its health has just changed: the line shows, or goes on showing. */
    void struck(UICommandBuilder cmd, BattleUnit u, long now) {
        if (marksEye != null || u.unit.side != Unit.ENEMIES || Star.has(deck, u)) return;
        struck.put(u, now + STRUCK);
        drawStruck(cmd, now);
    }

    private void drawStruck(UICommandBuilder cmd, long now) {
        double[][] eye = Sight.eye(this, now);
        List<Marks.Struck> list = new ArrayList<>();
        for (Map.Entry<BattleUnit, Long> e : struck.entrySet()) {
            BattleUnit u = e.getKey();
            double[] box = e.getValue() <= now || eye == null || u.unit.maxHp <= 0 ? null : Sight.body(this, u, eye, 0);
            if (box != null && list.size() < Marks.SLOTS) list.add(new Marks.Struck((box[0] + box[2]) / 2, box[1], Math.max(0, u.shownHp) / (double) u.unit.maxHp, Math.max(0, u.lossNow) / u.unit.maxHp));
        }
        struck.values().removeIf(t -> t <= now);
        Marks.struck(cmd, kit, list);
    }

    /** Every tick while the moves play: such a line follows the camera, and goes. */
    private void followStruck(long now) {
        if (struck.isEmpty() || marksEye != null || hud == null) return;
        UICommandBuilder cmd = new UICommandBuilder();
        drawStruck(cmd, now);
        hud.send(cmd);
    }

    /** What the enemy under the pointer shows beside its mark: what the raised move would do to it, if it gets there, and what is on it. */
    private Marks.Look look(BattleUnit u, Marks.Mark m) {
        Marks.Cast c = raised == null || raisedBy == null || m.aim() < 0 ? null : Marks.cast(k, raisedBy, u, raised);
        double share = u.unit.maxHp <= 0 ? 0 : u.shownHp / (double) u.unit.maxHp;
        return new Marks.Look(u.shown(), u.shownHp, share, m, c, Statuses.ills(kit, u), k.FOES == 0 ? "" : called(u.trick()));
    }

    /** Whether the move somebody has raised can hit this enemy: 1 it can, -1 it cannot (behind the front row, tied to another), 0: no move is raised that is aimed at one. */
    private int aims(BattleUnit e) {
        if (raised == null || raisedBy == null || fight == null) return 0;
        boolean in = raised.target == Skill.Target.ONE ? dev.fragment.rpg.rules.Dice.cands(k, raisedBy, raised, fight.foes).contains(e.unit) : fight.area(raisedBy, raised, e.unit).contains(e.unit);
        return in && deck.outOfReach(raisedBy, raised, e.unit) == null ? 1 : -1;
    }

    /** Which party member's plate stands out: the one acting. */
    void drawActing(UICommandBuilder cmd) {
        for (int r = 0; r < party.size(); r++) BattleHud.partyActing(cmd, kit, r, party.size(), party.get(r).unit == acting);
    }
}
